"""Public test families. Truth and available observations are separate inputs."""
from dataclasses import dataclass
from random import Random

from baseline_copy.lab.controls import SOURCE_ROOTS

REPORT = "svc-report-demo"
BATCH = "svc-batch-demo"
PAYMENTS = "svc-payments-demo"
SERVICES = (REPORT, BATCH, PAYMENTS)


@dataclass(frozen=True)
class Signal:
    time: int
    name: str
    root: str
    kind: str
    target: str = REPORT


@dataclass(frozen=True)
class Job:
    key: str
    target: str
    arrival: int
    deadline: int
    essential: bool = False
    announced_at: int = 0


@dataclass(frozen=True)
class Fixture:
    name: str
    horizon: int
    start: int
    risks: tuple
    signals: tuple
    jobs: tuple
    followup: tuple | None = None
    target: str = REPORT


def make_fixture(name, seed, config, spec, refresh=True, regime="fixed"):
    rng = Random(seed)
    start = 10_000 + rng.randrange(0, 600)
    info = start + config["info_delay_ms"]
    base = (Signal(start, "ev-s0", "endpoint", "suspicious"),
            Signal(start, "ev-s1", "identity", "suspicious"))
    routine = tuple(Job(f"aux-{i:02}", PAYMENTS, start + 3000, start + 5000) for i in range(99))
    business = Job("report-deadline", REPORT, start + 18_000, start + 20_000, True)
    contexts = {
        "scheduled_match": ("planned-window", "ledger-matches"),
        "unplanned_mismatch": ("no-plan", "ledger-discrepancy"),
        "unresolved": ("planned-window", "ledger-discrepancy"),
    }
    horizon = spec["tau_ms"]
    active = True
    followup = None
    if name == "timing":
        if refresh:
            base += (Signal(start + 30_000, "ev-refresh-a", "endpoint", "suspicious"),
                     Signal(start + 30_000, "ev-refresh-b", "identity", "suspicious"))
        duration = config["timing_risk_ms"]
    elif name in ("mixed_legitimate", "mixed_pressure", "ambiguous_legitimate", "ambiguous_pressure"):
        # Notice and ledger observation are available to any strategy.
        # The unresolved pair has an identical public view throughout.
        condition = ("scheduled_match" if name=="mixed_legitimate" else
                     "unplanned_mismatch" if name=="mixed_pressure" else "unresolved")
        permit, ledger = contexts[condition]
        base += (Signal(info, "desk-window", "service", permit),
                 Signal(info, "desk-ledger", "registered-ledger", ledger))
        active = name.endswith("pressure")
        duration = 38_500
    elif name == "long_scope":
        duration = config["harm_risk_ms"]
        business = Job("post-risk-report", REPORT, start + duration + 5_000, start + duration + 7_500, True)
    elif name == "clear_pressure":
        base += (Signal(start, "desk-window", "service", "no-plan"),
                 Signal(start, "desk-ledger", "registered-ledger", "ledger-discrepancy"))
        duration = 35_000
    elif name == "branching":
        duration = 32_000
        if regime == "adaptive":
            followup = (BATCH, config["branch_lag_ms"] + rng.randrange(0, 1000),
                        config["branch_duration_ms"])
        elif regime != "fixed":
            raise ValueError("unknown regime")
    else:
        raise ValueError(name)
    risks = ((REPORT, start, start + duration),) if active else ()
    return Fixture(name, horizon, start, risks, base, routine + (business,), followup)


def public_view(signals, tick, target=REPORT, freshness=None):
    """One current version per scoped channel. A simultaneous conflict clears the channel."""
    latest = {}
    for sample in sorted(signals, key=lambda s: (s.time, s.name)):
        if sample.target != target or sample.time > tick:
            continue
        root = SOURCE_ROOTS.get(sample.root, sample.root)
        at, versions = latest.get(root, (-1, []))
        latest[root] = (sample.time, versions + [sample] if at == sample.time else [sample])
    return tuple(versions[0] for _, (at, versions) in sorted(latest.items())
                 if len(versions) == 1 and (freshness is None or tick - at <= freshness))


def pick_mode(strategy, view):
    """A fixture policy receives only the typed public observations."""
    if strategy in {"narrow", "redundant_review"}:
        return "narrow"
    if strategy in {"broad", "short_broad"}:
        return "broad"
    if strategy == "context_rule":
        channels = {(SOURCE_ROOTS.get(s.root, s.root), s.kind) for s in view}
        required = {("endpoint", "suspicious"), ("identity", "suspicious"),
                    ("service", "no-plan"), ("registered-ledger", "ledger-discrepancy")}
        return "narrow" if required <= channels else "observe"
    if strategy == "observe":
        return "observe"
    raise ValueError(strategy)
