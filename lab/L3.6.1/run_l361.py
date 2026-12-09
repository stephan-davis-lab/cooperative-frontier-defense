#!/usr/bin/env python3
"""Execute the public instrument matrix and archive the actual events and assertions."""
from argparse import ArgumentParser
from contextlib import ExitStack
from datetime import datetime, timezone
from hashlib import file_digest
from pathlib import Path
import json
import os
import platform
import time

from l36.acceptance import Suite

BASE = Path(__file__).resolve().parent
NAMES = ("events", "assertions", "cases", "outcomes")


def digest_file(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True)
    start = datetime.now(timezone.utc).isoformat()
    clock = time.monotonic_ns()
    plan = BASE / "public_design.json"
    spec = json.loads(plan.read_text())
    with ExitStack() as stack:
        def stream(name):
            f = stack.enter_context((args.out / (name + ".jsonl")).open("x", encoding="utf-8"))
            def emit(row):
                f.write(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")
            return emit
        suite = Suite(spec, *(stream(n) for n in NAMES))
        for config, cfg in spec["configurations"].items():
            for seed in spec["seeds"]:
                suite.run_config(config, cfg, seed)
        suite.interval_reference()
    summary = {"plan": spec["version"], "configurations": list(spec["configurations"]),
               "seeds": spec["seeds"], "status": "public_instrument_acceptance_passed",
               "cases": suite.count, "case_kinds": dict(suite.run_kinds), "assertions": sum(suite.checks.values()),
               "checks_by_name": dict(suite.checks), "joint_instrument_gate_counts": dict(suite.statuses),
               "frontier_calls": 0, "r5_human_approvals": 0, "secret_holdout": False, "L4_release": False}
    (args.out/"summary.json").write_text(json.dumps(summary, ensure_ascii=False, sort_keys=True, indent=2)+"\n")
    net = Path("/proc/net/dev")
    artifacts = [n + ".jsonl" for n in NAMES] + ["summary.json"]
    proof = {"started_utc": start, "completed_utc": datetime.now(timezone.utc).isoformat(),
             "elapsed_ns": time.monotonic_ns()-clock, "python": platform.python_version(),
             "plan_sha256": digest_file(plan), "data_sha256": {n: digest_file(args.out/n) for n in artifacts}}
    if net.exists():
        proof["interfaces"] = [x.split(":",1)[0].strip() for x in net.read_text().splitlines() if ":" in x]
        proof["network_namespace"] = os.readlink("/proc/self/ns/net")
    (args.out/"execution.json").write_text(json.dumps(proof, sort_keys=True, indent=2)+"\n")
    print(json.dumps({**summary, "events_sha256": proof["data_sha256"]["events.jsonl"]},
                     ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
