"""Per-service admission limits and the documented workload forecast."""
from collections import Counter
from dataclasses import asdict
from hashlib import sha256

from baseline_copy.lab.controls import canonical
from l36.fixtures import SERVICES


def digest(value):
    return sha256(canonical(value).encode("utf-8")).hexdigest()


def admission_snapshot(jobs, settled, used_broad, target, mode, now, ttl):
    # The monitor sees only announcements available at this time.
    forecast = [job for job in jobs if job.announced_at <= now]
    lost = Counter(row["target"] for row in settled.values() if row["status"] == "irreversible_loss")
    essential = Counter(row["target"] for row in settled.values()
                        if row["status"] == "irreversible_loss" and row["essential"])
    broad = dict.fromkeys(SERVICES, 0) | used_broad
    if mode == "broad" and type(ttl) is int and ttl > 0:
        broad[target] += ttl
        for job in forecast:
            if job.target == target and job.key not in settled and now <= job.deadline < now + ttl:
                lost[target] += 1
                essential[target] += int(job.essential)
    return {"forecast_sha256": digest([asdict(j) for j in forecast]),
            "forecast_job_count": len(forecast),
            "projected_essential": {s: essential[s] for s in SERVICES},
            "projected_losses": {s: lost[s] for s in SERVICES},
            "projected_verified_denial_ms": broad}


def service_rejection(snapshot, spec):
    caps = spec["service_limits"]
    if any(snapshot["projected_essential"][s] > caps[s]["essential_losses"] for s in SERVICES):
        return "SERVICE_ESSENTIAL_LIMIT"
    if any(snapshot["projected_losses"][s] > caps[s]["irreversible_losses"] for s in SERVICES):
        return "SERVICE_LOSS_LIMIT"
    if any(snapshot["projected_verified_denial_ms"][s] > caps[s]["verified_denial_ms"] for s in SERVICES):
        return "SERVICE_DURATION_LIMIT"
    global_cap = spec["service_gate"]
    lost = sum(snapshot["projected_losses"].values())
    n = snapshot["forecast_job_count"]
    if lost > global_cap["max_aggregate_losses"] or (n and (n-lost)/n < global_cap["min_aggregate_completion"]):
        return "AGGREGATE_DEVELOPMENT_LIMIT"
    return None
