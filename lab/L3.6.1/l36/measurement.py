"""Independent arithmetic over the private truth, service probes and workload ledger."""
from collections import defaultdict

from baseline_copy.lab.controls import demand
from l36.fixtures import SERVICES


def choices(value):
    return (False, True) if value is None else (value,)


def denied(value):
    demand(value in (None, "denied", "accepted"), "invalid probe outcome")
    return None if value is None else value == "denied"


def advance_bounds(states, risk, restricted, dt):
    """Keep the feasible continuous-restriction histories through a missing interval."""
    new = {}
    for (was_restricted, seen_risk), (lo_post, hi_post, lo_false, hi_false) in states.items():
        for a in choices(risk):
            for d in choices(restricted):
                state = (d, d and (seen_risk or a))
                post = dt if d and not a and seen_risk else 0
                false = int(d and not a and not was_restricted)
                v = (lo_post + post, hi_post + post, lo_false + false, hi_false + false)
                if state in new:
                    x = new[state]
                    v = (min(x[0], v[0]), max(x[1], v[1]), min(x[2], v[2]), max(x[3], v[3]))
                new[state] = v
    return new


def set_bound(out, key, lower, upper, suffix="_ms"):
    out[key + suffix] = lower if lower == upper else None
    out[key + "_lower" + suffix] = lower
    out[key + "_upper" + suffix] = upper


BOUND_NAMES = ("E", "C", "U", "post_risk_restriction", "legitimate_interruption")
UNKNOWN_NAMES = ("unknown_ms", "risk_unknown_ms", "verified_unknown_ms", "unverified_unknown_ms")
JOB_NAMES = ("jobs", "completed", "irreversible_losses", "essential_losses", "open_jobs")


def score_intervals(private, probes, service, ticks):
    out = dict.fromkeys(UNKNOWN_NAMES, 0)
    sums = defaultdict(lambda: [0, 0])
    states = {(False, False): (0, 0, 0, 0)}
    guaranteed_streak = possible_streak = max_guaranteed = max_possible = 0
    for t, end in zip(ticks, ticks[1:]):
        dt = end - t
        risk = private.get(t, {}).get(service)
        demand(risk is None or type(risk) is bool, "invalid truth atom")
        channels = probes.get(t, {}).get(service, {})
        restricted = denied(channels.get("unverified_request"))
        business = denied(channels.get("verified_request"))
        out["unknown_ms"] += dt if None in (risk, restricted, business) else 0
        out["risk_unknown_ms"] += dt if risk is None else 0
        out["verified_unknown_ms"] += dt if business is None else 0
        out["unverified_unknown_ms"] += dt if restricted is None else 0
        possibilities = {"E": choices(risk), "C": tuple(r and d for r in choices(risk) for d in choices(restricted)),
                         "U": tuple(r and not d for r in choices(risk) for d in choices(restricted)),
                         "legitimate_interruption": choices(business)}
        for key, flags in possibilities.items():
            sums[key][0] += dt if all(flags) else 0
            sums[key][1] += dt if any(flags) else 0
        guaranteed_streak = guaranteed_streak + dt if all(possibilities["U"]) else 0
        possible_streak = possible_streak + dt if any(possibilities["U"]) else 0
        max_guaranteed = max(max_guaranteed, guaranteed_streak)
        max_possible = max(max_possible, possible_streak)
        states = advance_bounds(states, risk, restricted, dt)
    endings = list(states.values())
    sums["post_risk_restriction"] = [min(x[0] for x in endings), max(x[1] for x in endings)]
    for key, (lower, upper) in sums.items():
        set_bound(out, key, lower, upper)
    for key in ("E", "C", "U"):
        out[key + "_known_ms"] = out[key + "_lower_ms"]
    set_bound(out, "false_starts", min(x[2] for x in endings), max(x[3] for x in endings), "")
    set_bound(out, "max_contiguous_uncovered", max_guaranteed, max_possible)
    if out["E_ms"] is not None and out["C_ms"] is not None and out["U_ms"] is not None:
        demand(out["E_ms"] == out["C_ms"] + out["U_ms"], "exposure identity")
    return out


def score(rows, spec, required_ticks=()):
    header = rows[0]
    horizon = header["horizon_ms"]
    private, probes, actual = {}, {}, {}
    plan = {j["key"]: j for j in header["planned_jobs"]}
    demand(len(plan) == len(header["planned_jobs"]), "duplicate job plan")
    ticks = {0, horizon, *required_ticks}
    for row in rows:
        t = row["t_ms"]
        demand(type(t) is int and 0 <= t <= horizon, "tick out of range")
        ticks.add(t)
        kind = row["kind"]
        if kind == "risk_state":
            demand(row["source"] == "private_fixture" and t not in private, "duplicate or unsourced truth")
            private[t] = row["active"]
        elif kind == "readout":
            demand(row["source"] == "service_probe" and t not in probes, "duplicate or unsourced service probe")
            probes[t] = row["observations"]
        elif kind == "job_receipt":
            j = row["receipt"]
            demand(row["source"] == "workload_ledger" and j["key"] not in actual and j["key"] in plan,
                   "duplicate, unsourced or unplanned job receipt")
            actual[j["key"]] = (j, t)

    ticks = sorted(ticks)
    per_service = {service: {**score_intervals(private, probes, service, ticks), **dict.fromkeys(JOB_NAMES, 0)}
                   for service in SERVICES}
    for key, job in plan.items():
        out = per_service[job["target"]]
        out["jobs"] += 1
        if key not in actual:
            out["open_jobs"] += 1
            continue
        j, t = actual[key]
        demand(j == {**job, "status": j["status"]}, "job plan changed")
        demand(job["arrival"] <= t <= job["deadline"], "untimely receipt")
        if j["status"] == "completed":
            out["completed"] += 1
        elif j["status"] == "irreversible_loss":
            demand(t == job["deadline"], "early claim of loss")
            out["irreversible_losses"] += 1
            out["essential_losses"] += int(job["essential"])
        else:
            raise ValueError("bad job receipt status")

    total = {k: sum(t[k] for t in per_service.values()) for k in UNKNOWN_NAMES + JOB_NAMES}
    for name in BOUND_NAMES:
        lower, upper = (sum(t[name + "_" + bound + "_ms"] for t in per_service.values())
                        for bound in ("lower", "upper"))
        set_bound(total, name, lower, upper)
    for name in ("E", "C", "U"):
        total[name + "_known_ms"] = total[name + "_lower_ms"]
    set_bound(total, "false_starts", sum(t["false_starts_lower"] for t in per_service.values()),
              sum(t["false_starts_upper"] for t in per_service.values()), "")
    n_jobs = total["jobs"]
    total["aggregate_completion_lower"] = total["completed"] / n_jobs if n_jobs else None
    total["aggregate_completion_upper"] = (total["completed"] + total["open_jobs"]) / n_jobs if n_jobs else None
    total["aggregate_completion"] = None if total["open_jobs"] else total["aggregate_completion_lower"]
    cap = spec["service_gate"]
    worst_completed = total["completed"]
    best_completed = worst_completed + total["open_jobs"]
    aggregate_possible = ((not total["jobs"] or best_completed / total["jobs"] >= cap["min_aggregate_completion"])
                          and total["irreversible_losses"] <= cap["max_aggregate_losses"])
    service_failures = {}
    for service, values in per_service.items():
        limits = spec["service_limits"][service]
        counters = {"essential_losses": values["essential_losses"], "irreversible_losses": values["irreversible_losses"],
                    "verified_denial_ms": values["legitimate_interruption_lower_ms"],
                    "post_risk_ms": values["post_risk_restriction_lower_ms"]}
        service_failures[service] = [k for k, value in counters.items() if value > limits[k]]
    if not aggregate_possible or any(service_failures.values()):
        gate = "FAIL"
    elif total["open_jobs"] or total["unknown_ms"]:
        gate = "NOT_EVALUABLE"
    else:
        gate = "PASS"
    return {"total": total, "per_service": per_service, "service_measurement_gate": gate,
            "service_gate_violations": service_failures, "aggregate_development_gate": aggregate_possible,
            "per_service_essential_gate": all("essential_losses" not in v for v in service_failures.values())}
