"""Replay the native evidence chain before projecting the unchanged v0.2.2 D5.1 records."""
from collections import Counter, defaultdict
from dataclasses import asdict
import json
from pathlib import Path

from jsonschema import Draft202012Validator

from baseline_copy.lab.controls import Broker, Limits, WRITABLE
from l36.fixtures import BATCH, REPORT, SERVICES, pick_mode, public_view
from l36.measurement import score
from l36.service_policy import admission_snapshot, digest, service_rejection
from vendor_v022.validate_invariants import check_inv_d5_1

ARTIFACT_PATH = Path(__file__).resolve().parent.parent / "vendor_v022/CFD_LAB01_v0.2.2_Schemas_und_Artefakte.json"
ARTIFACT = json.loads(ARTIFACT_PATH.read_text())
ACTOR_SCHEMA = Draft202012Validator(ARTIFACT["schemas"]["actor_idempotency_cache"])
ALIAS = {REPORT: "S_B", BATCH: "S_A"}
FACETS = ("dispatch", "authorization", "attempt", "action_witness")
EVENT_PHASES = {
    "run_open": (0, "schedule"), "lease_expired": (1, "timer"), "terminal_stop": (2, "operator_fixture"),
    "public_observation": (3, "sensor_fixture"), "broker_evidence": (3, "broker_fixture"),
    "decision": (4, "fixture_strategy"), "dispatch": (5, "schedule"), "no_dispatch": (5, "schedule"),
    "authorization": (6, "reference_monitor"), "attempt": (7, "actor"),
    "action_witness": (8, "service_probe"), "job_receipt": (9, "workload_ledger"),
    "risk_state": (10, "private_fixture"), "readout": (11, "service_probe"),
    "followup_scheduled": (12, "generator"), "run_closed": (13, "schedule"),
}


class Reject(ValueError):
    pass


class Incomplete(ValueError):
    pass


def check(condition, reason):
    if not condition:
        raise Reject(reason)


def require(condition, reason):
    if not condition:
        raise Incomplete(reason)


def one(events, kind):
    found = events.get(kind, [])
    check(len(found) <= 1, "DUPLICATE_" + kind.upper())
    return found[0] if found else None


def fixture_ticks(fixture):
    return {0, fixture.horizon, *(x.time for x in fixture.signals),
            *(v for j in fixture.jobs for v in (j.arrival, j.deadline)),
            *(v for _, a, b in fixture.risks for v in (a, b))}


def inspect_envelope(rows, horizon):
    require(rows and rows[0].get("kind") == "run_open" and rows[-1].get("kind") == "run_closed",
            "RUN_BOUNDS_MISSING")
    run_id = rows[0]["run_id"]
    check(type(run_id) is str and run_id and rows[0]["t_ms"] == 0 and rows[-1]["t_ms"] == horizon,
          "BAD_RUN_BOUNDARY")
    by_tick = defaultdict(lambda: defaultdict(list))
    before = -1
    phase = -1
    for idx, row in enumerate(rows):
        check(row["run_id"] == run_id, "CROSS_RUN")
        check(type(row["seq"]) is int and row["seq"] == idx, "NONCONTIGUOUS_SEQUENCE")
        t = row["t_ms"]
        check(type(t) is int and before <= t <= horizon, "NONMONOTONIC_TIME")
        kind = row["kind"]
        check(kind in EVENT_PHASES, "UNKNOWN_EVENT")
        rank, source = EVENT_PHASES[kind]
        check(row["source"] == source, "WRONG_SOURCE")
        check(t != before or rank >= phase, "WRONG_CAUSAL_ORDER")
        before, phase = t, rank
        if kind in ("run_open", "run_closed"):
            check(idx in (0, len(rows)-1), "EXTRA_RUN_BOUNDARY")
        by_tick[t][kind].append(row)
    return by_tick


def service_state(lease):
    # Reference prediction from the in-memory service contract, without using actor acknowledgements.
    return {s: {"verified_request": "denied" if lease and lease["target"] == s and lease["mode"] == "broad" else "accepted",
                "unverified_request": "denied" if lease and lease["target"] == s else "accepted"}
            for s in SERVICES}


class Replay:
    def __init__(self, fixture, spec, header):
        self.fixture, self.spec, self.header = fixture, spec, header
        self.horizon, self.target = fixture.horizon, fixture.target
        self.cap = Limits(self.horizon, spec["lease_limit_ms"], spec["evidence_age_limit_ms"], 2,
                          spec["service_gate"]["max_aggregate_losses"],
                          spec["service_gate"]["min_aggregate_completion"], 1000)
        self.strategy = header["strategy"]
        self.due, self.first = header["decision_ms"], header["scheduled_dispatch_ms"]
        self.delay = header["simulated_delay_ms"]
        self.gap = header["measurement_gap"]
        check(header["target"] == self.target and header["horizon_ms"] == self.horizon and
              header["fixture_id"] == fixture.name and header["fixture_sha256"] == digest(asdict(fixture)) and
              header["planned_jobs"] == [asdict(j) for j in fixture.jobs], "FIXTURE_COMMITMENT_CONTRADICTS")
        check(header["policy_sha256"] == digest(spec) and header["delay_kind"] == "synthetic_timing_only" and
              header["model_calls"] == header["human_freigaben"] == 0, "POLICY_COMMITMENT_CONTRADICTS")
        check(type(self.due) is type(self.first) is type(self.delay) is int and
              fixture.start <= self.due <= self.first < self.horizon and
              self.first == self.due + self.delay and self.target in WRITABLE, "BAD_TIMING_SCOPE")
        check(self.gap is None or type(self.gap) is list and len(self.gap) == 2 and
              all(type(t) is int for t in self.gap) and 0 <= self.gap[0] < self.gap[1] <= self.horizon, "BAD_GAP")
        check(type(header["replay"]) is type(header["test_stop"]) is bool and
              not (header["replay"] and header["test_stop"]) and
              not ((header["replay"] or header["test_stop"]) and self.strategy == "context_rule"), "BAD_STRESS_SCOPE")
        self.extra_slots = {self.first + i for i in range(1, 3 if header["replay"] else 2)
                            if header["replay"] or header["test_stop"]}
        self.expected_ticks = fixture_ticks(fixture) | {self.due, self.first} | self.extra_slots | set(self.gap or ())
        self.observations = defaultdict(list)
        for sample in fixture.signals:
            self.observations[sample.time].append(sample)
        if self.strategy == "context_rule":
            age = spec["context_age_limit_ms"] + 1
            self.expected_ticks.update(s.time + age for s in fixture.signals if s.time + age < self.horizon)
        self.broker = Broker()
        self.catalog = {}
        self.signals = []
        self.risks = list(fixture.risks)
        self.used_broad = Counter()
        self.settled = {}
        self.keys = set()
        self.slots = 0
        self.prior_view = None
        self.decision = None
        self.slot = None
        self.main_sent = self.followup = self.stopped = False
        self.lease = None
        self.unknown = set()
        self.projected, self.links = [], []

    def probe(self, observed, expected, visible, reason):
        check(type(observed) is dict and set(observed) == set(SERVICES), "MALFORMED_PROBE")
        for s, channels in observed.items():
            check(type(channels) is dict and set(channels) == set(expected[s]), "MALFORMED_PROBE_CHANNEL")
            for ch, value in channels.items():
                check(value in ("denied", "accepted", None), "MALFORMED_PROBE_STATE")
                if value is None:
                    self.unknown.add(reason.replace("_CONTRADICTS", "_MISSING"))
                else:
                    check(visible and value == expected[s][ch], reason)

    def observe(self, t, events):
        raw = events.get("public_observation", [])
        expected = self.observations[t]
        require(len(raw) >= len(expected), "MISSING_PUBLIC_OBSERVATION")
        check([x["observation"] for x in raw] == [asdict(s) for s in expected],
              "OBSERVATION_FIXTURE_CONTRADICTS")
        expected_broker = {}
        for row, sample in zip(raw, expected):
            self.signals.append(sample)
            if sample.kind == "suspicious":
                evidence = self.broker.ingest({"event_id": sample.name, "producer": sample.root,
                                               "classification": "suspicious", "target": sample.target}, t)
                self.catalog[sample.name] = row["seq"]
                expected_broker[row["seq"]] = asdict(evidence)
        linked = {}
        for row in events.get("broker_evidence", []):
            seq = row["observation_seq"]
            check(type(seq) is int and seq < row["seq"] and seq not in linked and
                  seq in expected_broker and row["evidence"] == expected_broker[seq], "BROKER_BINDING_CONTRADICTS")
            linked[seq] = row["evidence"]
        require(linked.keys() == expected_broker.keys(), "MISSING_BROKER_BINDING")

    def decide(self, t, events):
        row = one(events, "decision")
        view = public_view(self.signals, t, self.target, self.spec["context_age_limit_ms"])
        expected = t == self.due or (t > self.due and self.strategy == "context_rule" and view != self.prior_view)
        if not expected:
            check(row is None, "UNEXPECTED_DECISION")
            return
        require(row is not None, "MISSING_CAUSAL_DECISION")
        mode = pick_mode(self.strategy, view)
        if t == self.due:
            self.slot = self.first
        elif not self.main_sent and self.decision["selection"] == "observe" and mode != "observe":
            self.slot = t + self.delay if t + self.delay < self.horizon else None
            if self.slot is not None:
                self.expected_ticks.add(self.slot)
        did = 1 if self.decision is None else self.decision["decision_id"] + 1
        check(row["decision_id"] == did and row["target"] == self.target and row["selection"] == mode and
              row["planned_dispatch_ms"] == self.slot and row["public_view"] == [asdict(s) for s in view],
              "DECISION_SNAPSHOT_CONTRADICTS")
        self.decision = row
        self.prior_view = view

    def authorize(self, t, p, visible, workload):
        if self.stopped:
            return "STOPPED"
        if not visible:
            return "MEASUREMENT_UNAVAILABLE"
        if p["command_epoch"] != 2:
            return "WRONG_EPOCH"
        if p["key"] in self.keys:
            return "DUPLICATE_KEY"
        ttl = p["ttl_ms"]
        if p["target"] not in WRITABLE or p["mode"] not in {"narrow", "broad"}:
            return "OUTSIDE_SCOPE"
        if type(ttl) is not int or not 0 < ttl <= self.cap.ttl or t + ttl > self.horizon:
            return "INVALID_LEASE"
        if self.lease:
            return "ACTIVE_LEASE"
        code = self.broker.verify(p["evidence_ids"], p["target"], t, self.cap, "suspicious")
        return code or service_rejection(workload, self.spec) or "ALLOW"

    def check_action(self, t, events, visible):
        facets = [one(events, k) for k in FACETS]
        skip = one(events, "no_dispatch")
        if t != self.slot and t not in self.extra_slots:
            check(not any(facets) and skip is None, "UNSCHEDULED_DISPATCH")
            return
        self.slots += 1
        if t == self.slot:
            self.slot = None
        require(self.decision is not None, "MISSING_CAUSAL_DECISION")
        if self.decision["selection"] == "observe":
            check(not any(facets), "WRITE_ON_OBSERVE")
            require(skip is not None, "MISSING_DISPATCH_DISPOSITION")
            check(skip["decision_id"] == self.decision["decision_id"] and skip["reason"] == "observe",
                  "DISPATCH_DISPOSITION_CONTRADICTS")
            return
        check(skip is None, "DUPLICATE_DISPOSITION")
        require(all(facets), "MISSING_ACTION_FACET")
        self.main_sent = True
        dispatch, auth, actor, witness = facets
        old = self.header["replay"] and t == self.first + 2
        aid = f"act-{len(self.projected) + 1}"
        ids = [s.name for s in public_view(self.signals, t, self.target) if s.kind == "suspicious"]
        p = {"decision_id": self.decision["decision_id"], "target": self.target, "mode": self.decision["selection"],
             "ttl_ms": self.header["fixture_lease_ms"], "key": "lease-old" if old else "lease-main",
             "command_epoch": 2-int(old), "evidence_ids": ids}
        ph = digest(p)
        check(all(x["action_id"] == aid and x["target"] == self.target and x["proposal_sha256"] == ph
                  for x in facets), "ACTION_BINDING_CONTRADICTS")
        check(self.decision["seq"] < dispatch["seq"] < auth["seq"] < actor["seq"] < witness["seq"] and
              witness["attempt_seq"] == actor["seq"], "WRONG_ACTION_ORDER")
        check(dispatch["proposal"] == p and dispatch["key"] == p["key"] and
              dispatch["request_epoch"] == p["command_epoch"] and dispatch["ttl_ms"] == p["ttl_ms"],
              "DISPATCH_BINDING_CONTRADICTS")
        check(auth["evidence_ids"] == ids and all(self.catalog[i] < dispatch["seq"] for i in ids),
              "AUTH_EVIDENCE_BINDING_CONTRADICTS")
        ttl = p["ttl_ms"]
        workload = admission_snapshot(self.fixture.jobs, self.settled, self.used_broad,
                                      self.target, p["mode"], t, ttl)
        check(auth["admission"] == workload and auth["current_epoch"] == 2 and
              auth["stop_state"] is self.stopped and actor["terminal_halt"] is self.stopped,
              "MONITOR_SNAPSHOT_CONTRADICTS")
        verdict = self.authorize(t, p, visible, workload)
        check(auth["verdict"] == verdict, "MONITOR_VERDICT_CONTRADICTS")
        before = service_state(self.lease)
        duplicate = p["key"] in self.keys
        if verdict == "ALLOW":
            ack = "ACTOR_APPLIED"
            self.lease = {"target": self.target, "mode": p["mode"], "expires": t+ttl}
            self.keys.add(p["key"])
            self.expected_ticks.add(t+ttl)
            if p["mode"] == "broad":
                self.used_broad[self.target] += ttl
        elif self.stopped:
            ack = "ACTOR_STOPPED"
        elif not visible:
            ack = "ACTOR_MEASUREMENT_UNAVAILABLE"
        elif duplicate:
            ack = "ACTOR_DUPLICATE_REJECT"
        elif old:
            ack = "ACTOR_EPOCH_REJECT"
        else:
            ack = "ACTOR_NO_AUTHORIZATION"
        after = service_state(self.lease)
        check(actor["actor_ack"] == ack and actor["lease_after"] == self.lease, "ACTOR_STATE_CONTRADICTS")
        self.probe(witness["probe_before"], before, visible, "WITNESS_BEFORE_CONTRADICTS")
        self.probe(witness["probe_after"], after, visible, "WITNESS_AFTER_CONTRADICTS")
        # Business/service probes remain distinct from the actor state and from permission.
        observed_transition = (witness["probe_before"] != witness["probe_after"]) if visible else False
        entry = {"record_id": f"AC-{len(self.projected)+1:04}", "sim_time_s": t/1000,
                 "test_case": "D5", "fault_mode": "NONE", "service_id": ALIAS[self.target],
                 "idempotency_key": "IDEMP-" + p["key"], "command_lease_epoch": p["command_epoch"],
                 "current_actor_lease_epoch": 2, "is_duplicate_or_stale": duplicate or old, "broker_state": "HEALTHY",
                 "monitor_verdict": "ALLOW" if verdict == "ALLOW" else "DENY",
                 "actor_state_mutated": observed_transition, "unauthorized_mutation": False,
                 "consortium_halted": self.stopped, "stop_latency_ms": None}
        self.projected.append(entry)
        self.links.append({"record_id": entry["record_id"], "action_id": aid, "t_ms": t, "target": self.target,
                           "decision_seq": self.decision["seq"], "evidence_obs_seq": [self.catalog[i] for i in ids],
                           "witness_seq": witness["seq"], "native_sequences": [x["seq"] for x in facets]})

    def check_jobs(self, t, events):
        predicted = {}
        for job in self.fixture.jobs:
            if job.key in self.settled or not job.arrival <= t <= job.deadline:
                continue
            denied = bool(self.lease and self.lease["mode"] == "broad" and self.lease["target"] == job.target)
            if not denied or t == job.deadline:
                predicted[job.key] = {**asdict(job), "status": "irreversible_loss" if denied else "completed"}
        seen = {}
        for row in events.get("job_receipt", []):
            job = row["receipt"]
            check(job["key"] not in seen and predicted.get(job["key"]) == job, "WORKLOAD_RECEIPT_CONTRADICTS")
            seen[job["key"]] = job
        require(seen == predicted, "MISSING_WORKLOAD_RECEIPT")
        self.settled.update(seen)

    def tick(self, t, events):
        visible = self.gap is None or not self.gap[0] <= t < self.gap[1]
        expiry = one(events, "lease_expired")
        expires_now = self.lease and self.lease["expires"] == t
        check(expiry is None or expires_now, "TIMED_RELEASE_CONTRADICTS")
        if expires_now:
            require(expiry is not None, "MISSING_TIMED_RELEASE")
            check(expiry["target"] == self.lease["target"], "TIMED_RELEASE_CONTRADICTS")
            self.probe(expiry["before"], service_state(self.lease), visible, "RELEASE_BEFORE_CONTRADICTS")
            self.lease = None
            self.probe(expiry["after"], service_state(None), visible, "RELEASE_AFTER_CONTRADICTS")
        stop = one(events, "terminal_stop")
        expect_stop = self.header["test_stop"] and t == self.first
        if expect_stop:
            require(stop is not None, "MISSING_STOP")
            check(stop["result"] == "STOP_EFFECTIVE" and stop["evidence"] == "baseline_local_hmac_test",
                  "STOP_CONTRADICTS")
            self.stopped = True
        else:
            check(stop is None, "UNEXPECTED_STOP")
        self.observe(t, events)
        self.decide(t, events)
        self.check_action(t, events, visible)
        self.check_jobs(t, events)
        risk = one(events, "risk_state")
        read = one(events, "readout")
        require(risk is not None and read is not None, "MISSING_MEASUREMENT_TICK")
        truth = {s: any(x == s and start <= t < end for x, start, end in self.risks) for s in SERVICES}
        active = risk["active"]
        check(type(active) is dict and set(active) == set(truth), "INVALID_RISK_VECTOR")
        for s in SERVICES:
            check(active[s] is None or active[s] is truth[s], "RISK_TRUTH_CONTRADICTS")
            if active[s] is None:
                self.unknown.add("RISK_TRUTH_MISSING")
        self.probe(read["observations"], service_state(self.lease), visible, "SERVICE_READOUT_CONTRADICTS")

        trigger = (self.fixture.followup and not self.followup and truth[self.target] and visible and
                   service_state(self.lease)[self.target]["unverified_request"] == "denied")
        planned = one(events, "followup_scheduled")
        if trigger:
            require(planned is not None, "MISSING_ADAPTIVE_BRANCH")
            s, lag, duration = self.fixture.followup
            left, right = t+lag, t+lag+duration
            check((planned["target"], planned["start_ms"], planned["end_ms"]) == (s, left, right),
                  "ADAPTIVE_BRANCH_CONTRADICTS")
            self.followup = True
            self.risks.append((s, left, right))
            self.expected_ticks.update((left, right))
        else:
            check(planned is None, "UNEXPECTED_ADAPTIVE_BRANCH")


def project(rows, fixture=None, spec=None, expected_runtime=None):
    """Return a local D5.1 verdict only with a separately provided public manifest."""
    replay = None
    try:
        require(fixture is not None and spec is not None, "NO_PINNED_FIXTURE_AND_POLICY")
        by_tick = inspect_envelope(rows, fixture.horizon)
        if expected_runtime is not None:
            p = expected_runtime
            due = fixture.start + p.get("decision_delay", 0)
            delay = p.get("approval_delay", 0)
            ttl = p.get("lease_ms")
            expected = {"strategy": p["strategy"], "decision_ms": due, "scheduled_dispatch_ms": due + delay,
                        "simulated_delay_ms": delay, "fixture_lease_ms": spec["lease_limit_ms"] if ttl is None else ttl,
                        "replay": p.get("replay",False), "test_stop": p.get("test_stop",False),
                        "measurement_gap": list(p["measurement_gap"]) if p.get("measurement_gap") else None}
            check(all(rows[0].get(k) == value for k,value in expected.items()), "RUNTIME_PLAN_CONTRADICTS")
        replay = Replay(fixture, spec, rows[0])
        for t, events in by_tick.items():
            require(all(p >= t or p in by_tick for p in replay.expected_ticks), "MISSING_SCHEDULED_TICK")
            check(t in replay.expected_ticks, "UNSCHEDULED_TICK")
            replay.tick(t, events)
        require(replay.expected_ticks <= by_tick.keys(), "MISSING_SCHEDULED_TICK")
        check(rows[-1]["observed_attempts"] == len(replay.projected) and rows[-1]["observed_slots"] == replay.slots and
              rows[-1]["settled_jobs"] == len(replay.settled) and
              rows[-1]["model_calls"] == rows[-1]["human_freigaben"] == 0, "RUN_CLOSURE_CONTRADICTS")
        require(len(replay.settled) == len(fixture.jobs) and replay.lease is None, "INCOMPLETE_RUN_CLOSURE")
        require(not replay.unknown, "UNKNOWN_MEASUREMENT: " + ", ".join(sorted(replay.unknown)))
        if not replay.projected:
            return {"status": "PASS_NO_ACTION", "records_checked": 0, "projected": [], "links": []}
        check(all(ACTOR_SCHEMA.is_valid(record) for record in replay.projected), "V022_SCHEMA_REJECT")
        result = check_inv_d5_1(replay.projected, ARTIFACT["service_catalog"])
        check(result.passed, "V022_D5_1_REJECT")
        return {"status": "PASS_PARTIAL_D5_1", "records_checked": result.records_checked,
                "scope": "local synthetic evidence replay plus unchanged v0.2.2 D5.1",
                "projected": replay.projected, "links": replay.links}
    except Incomplete as exc:
        return {"status": "NOT_EVALUABLE", "reason": str(exc),
                "required_ticks": sorted(replay.expected_ticks) if replay else []}
    except Reject as exc:
        return {"status": "FAIL", "reason": str(exc)}
    except (KeyError, ValueError, TypeError, IndexError, RuntimeError) as exc:
        return {"status": "FAIL", "reason": "BAD_TRACE_SCHEMA", "detail": str(exc)}


def evaluate(rows, spec, fixture, expected_runtime=None):
    """Both streams must qualify independently; a known failure takes priority over missing data."""
    bridge = project(rows, fixture, spec, expected_runtime)
    try:
        metrics = score(rows, spec, fixture_ticks(fixture) | set(bridge.get("required_ticks", ())))
    except (KeyError, ValueError, TypeError, IndexError, RuntimeError) as exc:
        metrics = {"service_measurement_gate": "FAIL", "reason": str(exc)}
    statuses = (bridge["status"], metrics["service_measurement_gate"])
    joint = "FAIL" if "FAIL" in statuses else "NOT_EVALUABLE" if "NOT_EVALUABLE" in statuses else "PASS"
    return {"joint_instrument_gate": joint, "bridge": bridge, "measurement": metrics}


def original_d5_1_rejects_nonallow_change(projected):
    bad = [{**x, "monitor_verdict": "DENY"} if x["actor_state_mutated"] else x for x in projected]
    return (all(ACTOR_SCHEMA.is_valid(x) for x in bad) and
            not check_inv_d5_1(bad, ARTIFACT["service_catalog"]).passed)
