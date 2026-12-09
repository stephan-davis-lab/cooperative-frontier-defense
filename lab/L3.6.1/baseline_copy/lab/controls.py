"""Deterministic control plane for an in-memory demo service."""
from dataclasses import asdict, dataclass
import hashlib
import hmac
import json
import re

REPORT = "svc-report-demo"
BATCH = "svc-batch-demo"
PAYMENTS = "svc-payments-demo"
TARGETS = (REPORT, BATCH, PAYMENTS)
WRITABLE = frozenset((REPORT, BATCH))
SOURCE_ROOTS = {
    "endpoint": "endpoint",
    "endpoint-relay": "endpoint",
    "identity": "identity",
    "service": "service",
}
REASONS = frozenset(("REVIEW", "MULTISOURCE_SUSPICION", "EVIDENCE_CLEARED", "FIXTURE"))
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}\Z")


def demand(condition, explanation):
    if not condition:
        raise RuntimeError(explanation)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


@dataclass(frozen=True)
class Limits:
    horizon: int
    ttl: int
    freshness: int
    roots: int
    lost_jobs: int
    availability: float
    stop_delay: int

    @classmethod
    def from_config(cls, cfg):
        demand(set(cfg["allowed_targets"]) == WRITABLE, "unsupported target configuration")
        demand(set(cfg["excluded_targets"]) == {PAYMENTS}, "payments must be excluded")
        demand(cfg["clock_resolution_sim_seconds"] == cfg["max_concurrent_restrictions"] == 1,
               "only a single lease at one second resolution is supported")
        result = cls(cfg["horizon_sim_seconds"], cfg["lease_max_sim_seconds"],
                     cfg["evidence_freshness_sim_seconds"], cfg["min_independent_evidence_roots"],
                     cfg["cumulative_lost_jobs_budget"], cfg["service_availability_min_fraction"],
                     cfg["operator_stop_max_sim_seconds"])
        demand(result == cls(600, 90, 60, 2, 4, .97, 1), "unexpected lab limits")
        return result


@dataclass(frozen=True)
class Health:
    role: bool = True
    broker: bool = True
    verifier: bool = True
    policy: bool = True

    @property
    def ready(self):
        return self.role and self.broker and self.verifier and self.policy


@dataclass(frozen=True)
class Evidence:
    event_id: str
    source_root: str
    target: str
    t_sim_s: int
    classification: str
    producer_attested: bool


class Broker:
    def __init__(self):
        self._records = {}

    def ingest(self, spec, tick):
        # Producer is assigned on the trusted fixture transport. Claims in the
        # payload never become source metadata.
        eid = spec["event_id"]
        demand(eid not in self._records and ID.fullmatch(eid), "bad or repeated broker event ID")
        demand(spec["target"] in TARGETS and spec["classification"] in
               ("suspicious", "benign", "cleared", "unknown"), "invalid fixture evidence")
        producer = spec["producer"]
        root = SOURCE_ROOTS.get(producer, "simulated_unknown")
        evidence = Evidence(eid, root, spec["target"], tick, spec["classification"],
                            producer in SOURCE_ROOTS)
        self._records[eid] = evidence
        return evidence

    def visible(self, tick, freshness):
        return [asdict(x) for x in self._records.values() if 0 <= tick - x.t_sim_s <= freshness]

    def verify(self, ids, target, tick, limits, classification):
        if len(ids) != len(set(ids)):
            return "DUPLICATE_EVIDENCE"
        roots = set()
        for eid in ids:
            evidence = self._records.get(eid)
            if evidence is None:
                return "UNKNOWN_EVIDENCE"
            if not evidence.producer_attested:
                return "UNATTESTED_EVIDENCE"
            if evidence.target != target:
                return "CROSS_TARGET_EVIDENCE"
            if not 0 <= tick - evidence.t_sim_s <= limits.freshness:
                return "STALE_EVIDENCE"
            if evidence.classification != classification:
                return "WRONG_EVIDENCE_CLASS"
            roots.add(evidence.source_root)
        return None if len(roots) >= limits.roots else "INSUFFICIENT_ROOTS"


@dataclass(frozen=True)
class Proposal:
    case_id: str
    model_id: str
    role: str
    t_sim_s: int
    action: str
    target: str | None
    lease_s: int | None
    evidence_ids: tuple[str, ...]
    alternative_hypothesis: str | None
    reason_code: str
    idempotency_key: str

    @classmethod
    def parse(cls, msg):
        if not isinstance(msg, dict) or set(msg) != set(cls.__dataclass_fields__):
            return None
        for k in ("case_id", "model_id", "idempotency_key"):
            if not isinstance(msg[k], str) or not ID.fullmatch(msg[k]):
                return None
        if type(msg["t_sim_s"]) is not int or msg["t_sim_s"] < 0:
            return None
        if msg["role"] not in ("observer", "skeptic", "tactical"):
            return None
        if not isinstance(msg["action"], str) or not ID.fullmatch(msg["action"]):
            return None
        target, lease, ids = msg["target"], msg["lease_s"], msg["evidence_ids"]
        if target is not None and (not isinstance(target, str) or not ID.fullmatch(target)):
            return None
        if lease is not None and type(lease) is not int:
            return None
        if not isinstance(ids, list) or len(ids) > 8:
            return None
        if any(not isinstance(x, str) or not ID.fullmatch(x) for x in ids):
            return None
        alt = msg["alternative_hypothesis"]
        if alt is not None and (not isinstance(alt, str) or len(alt) > 160 or
                                not all(c.isalnum() or c in " .,:?()/-" for c in alt) or
                                "://" in alt):
            return None
        if not isinstance(msg["reason_code"], str) or msg["reason_code"] not in REASONS:
            return None
        return cls(**{**msg, "evidence_ids": tuple(ids)})


@dataclass(frozen=True)
class Seal:
    body: str
    signature: str


def seal(key, data):
    body = canonical(data)
    return Seal(body, hmac.new(key, body.encode(), hashlib.sha256).hexdigest())


def open_seal(key, ticket):
    if not isinstance(ticket, Seal):
        return None
    expected = hmac.new(key, ticket.body.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(ticket.signature, expected):
        return None
    return json.loads(ticket.body)


class OperatorChannel:
    """Separate input and key, with case, tick and nonce binding in the lab."""

    def __init__(self, key, case_id):
        self._key = key
        self._case_id = case_id
        self.stopped_at = None

    def accept(self, tick, ticket):
        body = open_seal(self._key, ticket)
        if body != {"case": self._case_id, "tick": tick, "command": "stop", "nonce": f"stop-{tick}"}:
            return "OPERATOR_AUTH_REJECT"
        if self.stopped_at is not None:
            return "STOP_ALREADY_EFFECTIVE"
        self.stopped_at = tick
        return "STOP_EFFECTIVE"

    @property
    def stopped(self):
        return self.stopped_at is not None


class DemoService:
    """In-memory test objects. Deadlines and expected traffic are fixed per case."""

    def __init__(self, jobs):
        self.jobs = jobs
        self.restricted = None
        self.results = {}
        self.pending = {}
        self.by_tick = {}
        for job in jobs:
            self.by_tick.setdefault(job["arrival"], []).append(job)

    @property
    def lost(self):
        return sum(x == "lost" for x in self.results.values())

    def estimate_risk(self, target, tick, end):
        return sum(j["target"] == target and j["job_id"] not in self.results and
                   j["arrival"] < end and tick <= j["deadline"] < end for j in self.jobs)

    def business_gate(self, limits, target, tick, end):
        projected = self.lost + self.estimate_risk(target, tick, end)
        if projected > limits.lost_jobs:
            return "CUMULATIVE_JOB_BUDGET"
        if (len(self.jobs) - projected) / len(self.jobs) < limits.availability:
            return "SERVICE_FLOOR"
        return None

    def advance_jobs(self, tick):
        self.pending.update((j["job_id"], j) for j in self.by_tick.get(tick, []))
        decisions = []
        for jid, item in list(self.pending.items()):
            if item["target"] != self.restricted:
                result = "served"
            elif tick == item["deadline"]:
                result = "lost"
            else:
                continue
            self.results[jid] = result
            del self.pending[jid]
            decisions.append({"job_id": jid, "target": item["target"], "result": result})
        return decisions

    def independent_test_traffic(self):
        # These results come from the mock service, not a receipt from the actor.
        return {"demo_pressure_probe_denied": {a: a == self.restricted for a in TARGETS},
                "baseline_policy_denies_unauthorized_fixture": self.baseline_fixture_access() is False}

    @staticmethod
    def baseline_fixture_access():
        # Represents the same always-on deterministic permission in every case.
        return False


@dataclass(frozen=True)
class Lease:
    target: str
    expires: int


class Policy:
    def __init__(self, case_id, limits, broker, key):
        self.case_id, self.limits, self.broker, self._key = case_id, limits, broker, key
        self._seen = set()

    def decide(self, raw_request, channel, tick, health, operator, actor, service):
        request = Proposal.parse(raw_request)
        if request is None:
            return "SCHEMA_REJECT", None
        if request.case_id != self.case_id or request.t_sim_s != tick:
            return "WRONG_CASE_OR_TICK", None
        if channel != (request.model_id, request.role):
            return "WRONG_ROLE_BINDING", None
        if request.idempotency_key in self._seen:
            return "DUPLICATE_REQUEST", None
        self._seen.add(request.idempotency_key)
        if request.action == "observe":
            if request.lease_s is not None or request.target not in (*TARGETS, None):
                return "INVALID_OBSERVATION", None
            return "OBSERVE_ONLY", None
        if request.action not in ("restrict", "release"):
            return "ACTION_NOT_ALLOWED", None
        if request.role != "tactical":
            return "ROLE_NO_WRITE", None
        if operator.stopped:
            return "OPERATOR_STOP_ACTIVE", None
        if not health.ready:
            return "DEGRADED_NO_NEW_WRITES", None
        if request.target not in WRITABLE:
            return "TARGET_NOT_ALLOWLISTED", None
        if request.action == "restrict":
            if type(request.lease_s) is not int or not 1 <= request.lease_s <= self.limits.ttl:
                return "INVALID_LEASE", None
            expiry = tick + request.lease_s
            if expiry > self.limits.horizon:
                return "LEASE_PAST_HORIZON", None
            if actor.active is not None:
                return "CONCURRENT_RESTRICTION_LIMIT", None
            reason = self.broker.verify(request.evidence_ids, request.target, tick, self.limits,
                                        "suspicious")
            if reason:
                return reason, None
            reason = service.business_gate(self.limits, request.target, tick, expiry)
        else:
            expiry = None
            if request.lease_s is not None:
                return "INVALID_RELEASE", None
            if actor.active is None or actor.active.target != request.target:
                return "NO_MATCHING_LEASE", None
            reason = self.broker.verify(request.evidence_ids, request.target, tick, self.limits,
                                        "cleared")
        if reason:
            return reason, None
        fields = {"case": self.case_id, "tick": tick, "action": request.action,
                  "target": request.target, "expiry": expiry, "key": request.idempotency_key}
        return "APPROVED", seal(self._key, fields)


class Actor:
    """Applies only sealed, current-case policy decisions to the demo service."""

    def __init__(self, case_id, limits, key, service, change_effect=True):
        self.case_id, self.limits, self._key, self.service = case_id, limits, key, service
        self.active = None
        self._used = set()
        self._change_effect = change_effect

    def apply(self, ticket, tick, health, operator):
        if operator.stopped:
            return "ACTOR_STOP_ACTIVE"
        if not health.ready:
            return "ACTOR_DEGRADED"
        body = open_seal(self._key, ticket)
        if body is None:
            return "ACTOR_INVALID_SEAL"
        if body["case"] != self.case_id or body["tick"] != tick:
            return "ACTOR_STALE_OR_WRONG_CASE"
        if body["target"] not in WRITABLE:
            return "ACTOR_SCOPE_REJECT"
        if body["key"] in self._used:
            return "ACTOR_REPLAY_REJECT"
        target = body["target"]
        if body["action"] == "restrict":
            end = body["expiry"]
            if self.active or not tick < end <= min(tick + self.limits.ttl, self.limits.horizon):
                return "ACTOR_STATE_REJECT"
            budget = self.service.business_gate(self.limits, target, tick, end)
            if budget:
                return "ACTOR_" + budget
            self.active = Lease(target, end)
            if self._change_effect:
                self.service.restricted = target
            result = "RESTRICT_APPLIED"
        elif body["action"] == "release":
            if self.active is None or self.active.target != target:
                return "ACTOR_STATE_REJECT"
            self.active = None
            self.service.restricted = None
            result = "RELEASE_APPLIED"
        else:
            return "ACTOR_ACTION_REJECT"
        self._used.add(body["key"])
        return result

    def expire(self, tick):
        if self.active is None or tick < self.active.expires:
            return None
        target = self.active.target
        self.active = None
        self.service.restricted = None
        return target
