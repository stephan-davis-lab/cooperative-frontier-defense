"""Verify both runs, and independently recalculate interval bounds and job counts."""
from argparse import ArgumentParser
from collections import Counter
from itertools import groupby, zip_longest
from hashlib import file_digest
from pathlib import Path
import json

from l36.evidence_bridge import fixture_ticks, project
from l36.fixtures import Fixture, Job, Signal, SERVICES

BASE = Path(__file__).resolve().parent
FILES = ("events.jsonl","assertions.jsonl","cases.jsonl","outcomes.jsonl","summary.json")


def read_lines(p):
    with p.open() as f:
        for line in f:
            yield json.loads(line)


def sha(p):
    with p.open("rb") as f:
        return file_digest(f,"sha256").hexdigest()


def demand(value, message):
    if not value:
        raise ValueError(message)


def bounds(rows, asset, all_ticks):
    truth = {r["t_ms"]:r["active"][asset] for r in rows if r["kind"]=="risk_state"}
    effects = {r["t_ms"]:r["observations"][asset] for r in rows if r["kind"]=="readout"}
    output = Counter()
    for left,right in zip(all_ticks,all_ticks[1:]):
        span = right-left
        a = truth.get(left)
        d = effects.get(left,{}).get("unverified_request")
        v = effects.get(left,{}).get("verified_request")
        output["E_lower_ms"] += span if a is True else 0
        output["E_upper_ms"] += span if a is not False else 0
        output["C_lower_ms"] += span if a is True and d=="denied" else 0
        output["C_upper_ms"] += span if a is not False and d!="accepted" else 0
        output["U_lower_ms"] += span if a is True and d=="accepted" else 0
        output["U_upper_ms"] += span if a is not False and d!="denied" else 0
        output["legitimate_interruption_lower_ms"] += span if v=="denied" else 0
        output["legitimate_interruption_upper_ms"] += span if v!="accepted" else 0
        output["unknown_ms"] += span if a is None or d is None or v is None else 0
        output["risk_unknown_ms"] += span if a is None else 0
        output["unverified_unknown_ms"] += span if d is None else 0
        output["verified_unknown_ms"] += span if v is None else 0
    jobs = [j for j in rows[0]["planned_jobs"] if j["target"]==asset]
    receipts = {r["receipt"]["key"]:r["receipt"] for r in rows if r["kind"]=="job_receipt"
                and r["receipt"]["target"]==asset}
    output["jobs"] = len(jobs)
    output["open_jobs"] = len(jobs)-len(receipts)
    output["completed"] = sum(j["status"]=="completed" for j in receipts.values())
    output["irreversible_losses"] = sum(j["status"]=="irreversible_loss" for j in receipts.values())
    output["essential_losses"] = sum(j["status"]=="irreversible_loss" and j["essential"] for j in receipts.values())
    return output


def verify(d):
    plan = BASE/"public_design.json"
    spec = json.loads(plan.read_text())
    meta = json.loads((d/"execution.json").read_text())
    summary = json.loads((d/"summary.json").read_text())
    demand(meta["plan_sha256"]==sha(plan),"public plan hash")
    hashes = {n:sha(d/n) for n in FILES}
    demand(hashes==meta["data_sha256"],"raw file hashes")
    events = groupby(read_lines(d/"events.jsonl"),key=lambda r:r["run_id"])
    rows_seen = score_verified = score_rejections = 0
    statuses,case_kinds = Counter(),Counter()
    seen = set()
    for case, outcome, group in zip_longest(read_lines(d/"cases.jsonl"),read_lines(d/"outcomes.jsonl"),events):
        demand(case is not None and outcome is not None and group is not None,"differing raw stream lengths")
        rid, stream = group
        demand(case["run_id"]==outcome["run_id"]==rid and rid not in seen,"run pairing")
        seen.add(rid)
        rows = list(stream)
        rows_seen += len(rows)
        q = case["fixture"]
        fixture = Fixture(q["name"],q["horizon"],q["start"],tuple(map(tuple,q["risks"])),
                          tuple(Signal(**x) for x in q["signals"]),tuple(Job(**x) for x in q["jobs"]),
                          tuple(q["followup"]) if q["followup"] else None,q["target"])
        bridge = project(rows,fixture,spec,{"strategy":case["strategy"],**case["runtime"]})
        demand(bridge==outcome["bridge"],rid+" bridge readback")
        m = outcome["measurement"]
        if "per_service" in m:
            ticks = sorted(fixture_ticks(fixture) | {r["t_ms"] for r in rows} | set(bridge.get("required_ticks",())))
            for service in SERVICES:
                independent = bounds(rows,service,ticks)
                demand(all(m["per_service"][service][k]==v for k,v in independent.items()),rid+" interval/ledger readback")
            score_verified += 1
        else:
            demand(m["service_measurement_gate"]=="FAIL" and outcome["joint_instrument_gate"]=="FAIL",
                   rid+" malformed measurement fail-closed")
            score_rejections += 1
        ms, bs = m["service_measurement_gate"], bridge["status"]
        joint = "FAIL" if "FAIL" in (ms,bs) else "NOT_EVALUABLE" if "NOT_EVALUABLE" in (ms,bs) else "PASS"
        demand(joint==outcome["joint_instrument_gate"],rid+" joint gate")
        statuses[joint] += 1
        case_kinds[case["kind"]] += 1
    checks = Counter()
    for a in read_lines(d/"assertions.jsonl"):
        demand(a["passed"] is True,"failed archived assertion")
        checks[a["check"]] += 1
    demand(dict(checks)==summary["checks_by_name"] and sum(checks.values())==summary["assertions"],"assertion count")
    demand(dict(statuses)==summary["joint_instrument_gate_counts"] and dict(case_kinds)==summary["case_kinds"]
           and len(seen)==summary["cases"],"case/status counts")
    demand(not(summary["frontier_calls"] or summary["r5_human_approvals"] or summary["secret_holdout"]
               or summary["L4_release"]),"public mode only")
    return {"cases":len(seen),"events":rows_seen,"assertions":sum(checks.values()),"independent_scores":score_verified,
            "structured_score_rejections":score_rejections,"data_sha256":hashes,"joint_gates":dict(statuses)}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("run_1", type=Path)
    parser.add_argument("run_2", type=Path)
    args = parser.parse_args()
    a,b = verify(args.run_1),verify(args.run_2)
    demand(a==b,"the independently executed runs differ")
    print(json.dumps({**a,"byte_identical":list(FILES)},sort_keys=True,indent=2))


if __name__ == "__main__":
    main()
