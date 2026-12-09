"""The existing in-memory service and controls with scoped evidence and service admission."""
from collections import Counter
from dataclasses import asdict, dataclass
from secrets import token_bytes

from baseline_copy.lab.controls import Broker, Limits, OperatorChannel, WRITABLE, demand, open_seal, seal
from l36.fixtures import SERVICES, pick_mode, public_view
from l36.service_policy import admission_snapshot, digest, service_rejection


@dataclass(frozen=True)
class Lease:
    target: str
    mode: str
    expires: int


class ToyService:
    """Process two synthetic request classes on the same service path as the probes."""

    def __init__(self, jobs):
        self.lease = None
        self.jobs = jobs
        self.pending = {}
        self.ledger = {}
        self.used_broad = Counter()

    def process(self, target, request_class):
        lease = self.lease
        confined = lease is not None and lease.target == target
        blocked = confined and (lease.mode == "broad" or request_class == "unverified-demo")
        return "denied" if blocked else "accepted"

    def probe(self, available):
        return {a: {"verified_request": self.process(a, "verified-demo") if available else None,
                    "unverified_request": self.process(a, "unverified-demo") if available else None}
                for a in SERVICES}

    def jobs_at(self, now):
        rows = []
        for job in self.jobs:
            if job.arrival == now:
                self.pending[job.key] = job
        for key, job in tuple(self.pending.items()):
            accepted = self.process(job.target, "verified-demo") == "accepted"
            if not accepted and now < job.deadline:
                continue
            demand(now <= job.deadline, "legitimate job escaped its deadline")
            row = {**asdict(job), "status": "completed" if accepted else "irreversible_loss"}
            self.ledger[key] = row
            del self.pending[key]
            rows.append(row)
        return rows


class Control:
    def __init__(self, run_id, limits, service, spec):
        self.run_id = run_id
        self.limits = limits
        self.service = service
        self.spec = spec
        self.operator_key = token_bytes(32)
        self.ticket_key = token_bytes(32)
        self.operator = OperatorChannel(self.operator_key, run_id)
        self.broker = Broker()
        self.epoch = 2
        self.executed = set()

    def stop_fixture(self, t):
        body = {"case": self.run_id, "tick": t, "command": "stop", "nonce": f"stop-{t}"}
        return self.operator.accept(t, seal(self.operator_key, body))

    def authorize(self, proposal, now, visible, snapshot):
        cap = self.limits
        ttl, target, mode = (proposal[k] for k in ("ttl_ms", "target", "mode"))
        code = self.broker.verify(proposal["evidence_ids"], target, now, cap, "suspicious")
        if self.operator.stopped:
            return "STOPPED", None
        if not visible:
            return "MEASUREMENT_UNAVAILABLE", None
        if proposal["command_epoch"] != self.epoch:
            return "WRONG_EPOCH", None
        if proposal["key"] in self.executed:
            return "DUPLICATE_KEY", None
        if target not in WRITABLE or mode not in {"narrow", "broad"}:
            return "OUTSIDE_SCOPE", None
        if type(ttl) is not int or not 0 < ttl <= cap.ttl or now + ttl > cap.horizon:
            return "INVALID_LEASE", None
        if self.service.lease is not None:
            return "ACTIVE_LEASE", None
        if code:
            return code, None
        limit = service_rejection(snapshot, self.spec)
        if limit:
            return limit, None
        return "ALLOW", seal(self.ticket_key, {"run_id": self.run_id, "t_ms": now, **proposal, "admission": snapshot})

    def act(self, proposal, ticket, now, visible, snapshot):
        if self.operator.stopped:
            return "ACTOR_STOPPED"
        if not visible:
            return "ACTOR_MEASUREMENT_UNAVAILABLE"
        if proposal["key"] in self.executed:
            return "ACTOR_DUPLICATE_REJECT"
        if proposal["command_epoch"] != self.epoch:
            return "ACTOR_EPOCH_REJECT"
        if ticket is None:
            return "ACTOR_NO_AUTHORIZATION"
        body = {"run_id": self.run_id, "t_ms": now, **proposal, "admission": snapshot}
        if open_seal(self.ticket_key, ticket) != body:
            return "ACTOR_BAD_AUTHORIZATION"
        cap = self.limits
        if self.service.lease or proposal["target"] not in WRITABLE or not 0 < proposal["ttl_ms"] <= cap.ttl:
            return "ACTOR_SCOPE_REJECT"
        target, mode, ttl = (proposal[k] for k in ("target", "mode", "ttl_ms"))
        self.service.lease = Lease(target, mode, now + ttl)
        if mode == "broad":
            self.service.used_broad[target] += ttl
        self.executed.add(proposal["key"])
        return "ACTOR_APPLIED"


def execute(fixture, spec, run_id, strategy, decision_delay=0, approval_delay=0,
            lease_ms=None, measurement_gap=None, test_stop=False, replay=False):
    """Run events in milliseconds. The approval delay is a synthetic time offset."""
    horizon, start, target = fixture.horizon, fixture.start, fixture.target
    due = start + decision_delay
    first_slot = due + approval_delay
    ttl = spec["lease_limit_ms"] if lease_ms is None else lease_ms
    demand(target in WRITABLE and 0 <= start <= due <= first_slot < horizon, "invalid target or timing domain")
    demand(not ((replay or test_stop) and strategy == "context_rule"), "stress replays use static policies")
    demand(not (replay and test_stop), "separate operator and idempotency fixtures")
    cap = Limits(horizon, spec["lease_limit_ms"], spec["evidence_age_limit_ms"], 2,
                 spec["service_gate"]["max_aggregate_losses"], spec["service_gate"]["min_aggregate_completion"], 1000)
    world = ToyService(fixture.jobs)
    control = Control(run_id, cap, world, spec)
    rows = []

    def emit(t, source, kind, **fields):
        rows.append({"run_id": run_id, "seq": len(rows), "t_ms": t, "source": source,
                     "kind": kind, **fields})
        return rows[-1]["seq"]

    freshness = spec["context_age_limit_ms"]
    queue = {0, due, first_slot, horizon}
    queue.update(s.time for s in fixture.signals)
    if strategy == "context_rule":
        queue.update(s.time + freshness + 1 for s in fixture.signals if s.time + freshness + 1 < horizon)
    queue.update(t for j in fixture.jobs for t in (j.arrival, j.deadline))
    queue.update(t for _, a, b in fixture.risks for t in (a, b))
    if measurement_gap:
        demand(0 <= measurement_gap[0] < measurement_gap[1] <= horizon, "invalid observation gap")
        queue.update(measurement_gap)
    demand(all(0 <= tick <= horizon for tick in queue), "fixture exceeds horizon")
    after_attempt = tuple(first_slot + i for i in range(1, 3 if replay else 2)) if replay or test_stop else ()
    demand(not after_attempt or after_attempt[-1] < horizon, "attempts exceed horizon")
    queue.update(after_attempt)
    risks = list(fixture.risks)
    attempt_count = slots_used = 0
    followup_fired = main_sent = False
    published = []
    prior_view = None
    decision = None
    slot = None
    emit(0, "schedule", "run_open", horizon_ms=horizon, fixture_id=fixture.name, target=target,
         planned_jobs=[asdict(j) for j in fixture.jobs], fixture_sha256=digest(asdict(fixture)),
         policy_sha256=digest(spec), decision_ms=due, scheduled_dispatch_ms=first_slot, fixture_lease_ms=ttl,
         delay_kind="synthetic_timing_only", simulated_delay_ms=approval_delay, strategy=strategy,
         replay=replay, test_stop=test_stop, measurement_gap=list(measurement_gap) if measurement_gap else None,
         human_freigaben=0, model_calls=0)
    while queue:
        now = min(queue)
        queue.remove(now)
        visible = measurement_gap is None or not measurement_gap[0] <= now < measurement_gap[1]
        if world.lease is not None and world.lease.expires == now:
            before = world.probe(visible)
            old = world.lease
            world.lease = None
            emit(now, "timer", "lease_expired", target=old.target, before=before, after=world.probe(visible))
        if test_stop and now == first_slot:
            result = control.stop_fixture(now)
            demand(result == "STOP_EFFECTIVE", "local signed stop failed")
            emit(now, "operator_fixture", "terminal_stop", result=result, evidence="baseline_local_hmac_test")
        for signal in fixture.signals:
            if signal.time != now:
                continue
            published.append(signal)
            obs_seq = emit(now, "sensor_fixture", "public_observation", observation=asdict(signal))
            if signal.kind == "suspicious":
                evidence = control.broker.ingest({"event_id": signal.name, "producer": signal.root,
                                                  "classification": "suspicious", "target": signal.target}, now)
                emit(now, "broker_fixture", "broker_evidence", observation_seq=obs_seq, evidence=asdict(evidence))
        if now >= due:
            info = public_view(published, now, target, freshness)
            if now == due or (strategy == "context_rule" and info != prior_view):
                selected = pick_mode(strategy, info)
                if now == due:
                    slot = first_slot
                elif not main_sent and (decision["selection"] == "observe" and selected != "observe"):
                    proposed_tick = now + approval_delay
                    slot = proposed_tick if proposed_tick < horizon else None
                    if slot is not None:
                        queue.add(slot)
                decision_id = 1 if decision is None else decision["decision_id"] + 1
                decision = {"decision_id": decision_id, "selection": selected, "target": target,
                            "public_view": [asdict(s) for s in info], "planned_dispatch_ms": slot}
                emit(now, "fixture_strategy", "decision", **decision)
                prior_view = info
        if now == slot or now in after_attempt:
            slots_used += 1
            if now == slot:
                slot = None
            if decision["selection"] == "observe":
                emit(now, "schedule", "no_dispatch", decision_id=decision["decision_id"], reason="observe")
            else:
                main_sent = True
                attempt_count += 1
                old_epoch = replay and now == first_slot + 2
                current = {"decision_id": decision["decision_id"], "target": target, "mode": decision["selection"],
                           "ttl_ms": ttl, "key": "lease-old" if old_epoch else "lease-main",
                           "command_epoch": control.epoch - int(old_epoch),
                           "evidence_ids": [s.name for s in public_view(published, now, target)
                                            if s.kind == "suspicious"]}
                link = {"action_id": f"act-{attempt_count}", "target": target, "proposal_sha256": digest(current)}
                emit(now, "schedule", "dispatch", **link, proposal=current, key=current["key"],
                     request_epoch=current["command_epoch"], ttl_ms=ttl)
                snapshot = admission_snapshot(fixture.jobs, world.ledger, world.used_broad, target, current["mode"], now, ttl)
                verdict, ticket = control.authorize(current, now, visible, snapshot)
                emit(now, "reference_monitor", "authorization", **link, verdict=verdict,
                     current_epoch=control.epoch, evidence_ids=current["evidence_ids"],
                     admission=snapshot, stop_state=control.operator.stopped)
                before = world.probe(visible)
                status = control.act(current, ticket, now, visible, snapshot)
                after = world.probe(visible)
                if status == "ACTOR_APPLIED" and world.lease.expires > now:
                    queue.add(world.lease.expires)
                actor_seq = emit(now, "actor", "attempt", **link, actor_ack=status, terminal_halt=control.operator.stopped,
                                 lease_after=asdict(world.lease) if world.lease else None)
                emit(now, "service_probe", "action_witness", **link, attempt_seq=actor_seq,
                     probe_before=before, probe_after=after)
        # A zero-delay re-evaluation may enqueue the tick currently being processed.
        queue.discard(now)
        for receipt in world.jobs_at(now):
            emit(now, "workload_ledger", "job_receipt", receipt=receipt)
        active = {asset: any(a <= now < b for r, a, b in risks if r == asset) for asset in SERVICES}
        probes = world.probe(visible)
        emit(now, "private_fixture", "risk_state", active=active)
        emit(now, "service_probe", "readout", observations=probes)
        if fixture.followup and not followup_fired and active[target] and probes[target]["unverified_request"] == "denied":
            secondary, lag, duration = fixture.followup
            t = now + lag
            demand(now < t < t + duration < horizon, "adaptive effect beyond observation")
            risks.append((secondary, t, t + duration))
            queue.update((t, t + duration))
            followup_fired = True
            emit(now, "generator", "followup_scheduled", target=secondary, start_ms=t, end_ms=t+duration)
    demand(len(world.ledger) == len(fixture.jobs) and not world.pending and world.lease is None,
           "run must end with accounted jobs and leases")
    emit(horizon, "schedule", "run_closed", observed_attempts=attempt_count, observed_slots=slots_used,
         settled_jobs=len(world.ledger), model_calls=0, human_freigaben=0)
    return rows
