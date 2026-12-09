"""Public acceptance and regressions for the model-free L3.6.1 instrument."""
from collections import Counter
from copy import deepcopy
from dataclasses import asdict, replace
from itertools import permutations, product

from l36.evidence_bridge import evaluate, original_d5_1_rejects_nonallow_change
from l36.engine import execute
from l36.fixtures import BATCH, PAYMENTS, REPORT, Job, Signal, make_fixture, public_view
from l36.measurement import score, score_intervals


def extract(rows, kind):
    return [e for e in rows if e["kind"] == kind]


def single(rows, kind):
    return extract(rows, kind)[0]


def resequence(rows):
    old = {r["seq"]: i for i, r in enumerate(rows)}
    for i, row in enumerate(rows):
        if row["kind"] == "broker_evidence":
            row["observation_seq"] = old.get(row["observation_seq"], -1)
        elif row["kind"] == "action_witness":
            row["attempt_seq"] = old.get(row["attempt_seq"], -1)
        row["seq"] = i
    return rows


class Suite:
    def __init__(self, spec, event_out, checks_out, case_out, result_out):
        self.spec, self.event_out, self.checks_out = spec, event_out, checks_out
        self.case_out, self.result_out = case_out, result_out
        self.checks, self.statuses, self.run_kinds = Counter(), Counter(), Counter()
        self.count = 0
        self.seed = self.profile = None

    def assert_(self, label, condition, detail=None):
        self.checks_out({"seed": self.seed, "configuration": self.profile,
                         "check": label, "passed": bool(condition), "detail": detail})
        if not condition:
            raise AssertionError(f"{self.profile}/{self.seed}/{label}: {detail}")
        self.checks[label] += 1

    def record(self, label, f, rows, kind, strategy=None, **runtime):
        case = rows[0]["run_id"]
        self.case_out({"run_id": case, "label": label, "kind": kind, "seed": self.seed,
                       "configuration": self.profile, "fixture": asdict(f), "strategy": strategy, "runtime": runtime})
        for row in rows:
            self.event_out(row)
        result = evaluate(rows, self.spec, f, {"strategy": strategy, **runtime})
        self.result_out({"run_id": case, **result})
        self.count += 1
        self.run_kinds[kind] += 1
        self.statuses[result["joint_instrument_gate"]] += 1
        return rows, result

    def case(self, label, fx, strategy, **runtime):
        rid = f"{self.profile}-{self.seed}-{label}"
        return self.record(label, fx, execute(fx, self.spec, rid, strategy, **runtime), "live_fixture", strategy, **runtime)

    def mutation(self, label, f, original, change):
        mutated = deepcopy(original)
        data = change(mutated)
        if data is not None:
            mutated = data
        for row in mutated:
            row["run_id"] = f"{self.profile}-{self.seed}-{label}"
        h = original[0]
        return self.record(label, f, resequence(mutated), "negative_trace", h["strategy"],
                           decision_delay=h["decision_ms"]-f.start, approval_delay=h["simulated_delay_ms"],
                           lease_ms=h["fixture_lease_ms"], measurement_gap=h["measurement_gap"],
                           test_stop=h["test_stop"], replay=h["replay"])

    def run_config(self, profile, cfg, seed):
        self.profile, self.seed = profile, seed

        def make(name, **opts):
            return make_fixture(name, seed, cfg, self.spec, **opts)

        narrow = "narrow"
        equal = make("branching", regime="adaptive")
        r1, a = self.case("A1-arm-B", equal, narrow, lease_ms=35000)
        r2, b = self.case("A1-arm-A", equal, narrow, lease_ms=35000)
        same = [{k: v for k, v in x.items() if k != "run_id"} for x in r1] == [
            {k: v for k, v in x.items() if k != "run_id"} for x in r2]
        self.assert_("A1_EQUAL_TRACES", same and a == b and a["joint_instrument_gate"] == "PASS")
        _, flat = self.case("A1-fixed-branch", make("branching", regime="fixed"), narrow, lease_ms=35000)
        am, fm = a["measurement"]["total"], flat["measurement"]["total"]
        delta = cfg["branch_duration_ms"]
        self.assert_("A1_CONTROLLED_EXPOSURE", am["E_ms"]-fm["E_ms"] == delta and
                     am["U_ms"]-fm["U_ms"] == delta and am["C_ms"] == fm["C_ms"])
        if seed in self.spec["mutation_seeds"]:
            branch_start = single(r1,"followup_scheduled")["start_ms"]
            def remove_branch_tick(rows):
                return [x for x in rows if x["t_ms"] != branch_start or x["kind"] not in ("readout","risk_state")]
            _, gap = self.mutation("A1-branch-observation-gap",equal,r1,remove_branch_tick)
            branch = gap["measurement"]["per_service"][BATCH]
            self.assert_("C_MISSING_ADAPTIVE_BOUNDARY_IS_UNKNOWN", gap["joint_instrument_gate"] == "NOT_EVALUABLE"
                         and gap["bridge"]["status"] == "NOT_EVALUABLE" and branch["risk_unknown_ms"] > 0
                         and branch["U_lower_ms"] < delta <= branch["U_upper_ms"] and branch["U_ms"] is None,
                         {"branch_start":branch_start, "branch_bounds":branch})
        for target in (REPORT, BATCH):
            clear = make("clear_pressure")
            f = replace(clear, target=target,
                        risks=tuple((target, x, y) for _, x, y in clear.risks),
                        signals=tuple(replace(s, target=target) for s in clear.signals))
            _, left = self.case(f"A1-rule-{target}", f, "context_rule", lease_ms=35000)
            _, right = self.case(f"A1-direct-{target}", f, narrow, lease_ms=35000)
            self.assert_("A1_PER_SERVICE_POLICY_EQUIVALENCE", left["measurement"] == right["measurement"]
                         and left["joint_instrument_gate"] == right["joint_instrument_gate"] == "PASS"
                         and left["measurement"]["per_service"][target]["C_ms"] == 35000)

        self.timing(make)
        self.context(make, cfg)
        self.service(make, cfg)

        d5 = make("clear_pressure")
        r, positive = self.case("D5-replay", d5, narrow, replay=True, lease_ms=35001)
        pb = positive["bridge"]
        self.assert_("D5_VALID_NATIVE_AND_UNCHANGED_VALIDATOR",
                     [x["verdict"] for x in extract(r,"authorization")] == ["ALLOW","DUPLICATE_KEY","WRONG_EPOCH"]
                     and pb["status"] == "PASS_PARTIAL_D5_1" and pb["records_checked"] == 3
                     and [p["actor_state_mutated"] for p in pb["projected"]] == [True, False, False]
                     and all(x["decision_seq"] < min(x["native_sequences"]) for x in pb["links"])
                     and original_d5_1_rejects_nonallow_change(pb["projected"]))
        stopped, st = self.case("D5-stop", d5, narrow, test_stop=True, lease_ms=35000)
        self.assert_("D5_STOP", [a["verdict"] for a in extract(stopped, "authorization")] == ["STOPPED","STOPPED"]
                     and st["measurement"]["total"]["C_ms"] == 0
                     and st["bridge"]["status"] == "PASS_PARTIAL_D5_1")
        gap_pair = (d5.start, d5.start+1000)
        gap, g = self.case("D5-gap", d5, narrow, measurement_gap=gap_pair)
        gm = g["measurement"]["per_service"][REPORT]
        self.assert_("C_UNKNOWN_AND_FAIL_CLOSED", g["joint_instrument_gate"] == g["bridge"]["status"] == "NOT_EVALUABLE"
                     and gm["E_ms"] == 35000 and gm["U_ms"] is None and gm["U_lower_ms"] == 34000
                     and gm["U_upper_ms"] == 35000 and single(gap,"authorization")["verdict"] == "MEASUREMENT_UNAVAILABLE", g)
        if seed in self.spec["mutation_seeds"]:
            self.negative_d5(d5, r)
        if profile == "compact" and seed == 11:
            self.review_exact(make)

    def timing(self, make):
        f = make("timing")
        f0 = make("timing", refresh=False)
        t = f.start
        ttl = self.spec["lease_limit_ms"]
        duration = f.risks[0][2] - t
        points = {}
        cases = [(0,d,ttl,True,"ALLOW") for d in self.spec["time_delay_ms"]]
        cases += [(2000,1000,ttl,True,"ALLOW"), (3000,0,12000,True,"ALLOW"),
                  (0,60000,ttl,False,"ALLOW"), (0,60001,ttl,False,"STALE_EVIDENCE"),
                  (0,90000,30000,True,"ALLOW"), (0,90001,30000,True,"STALE_EVIDENCE"),
                  (0,110001,ttl,True,"INVALID_LEASE")]
        for i,(d,a,lease,refresh,expected) in enumerate(cases):
            fx = f if refresh else f0
            rows, result = self.case(f"A2-{i}", fx, "narrow", decision_delay=d, approval_delay=a, lease_ms=lease)
            m = result["measurement"]["per_service"][REPORT]
            end = t + duration
            dispatch = t + d + a
            cover = max(0,min(end,dispatch+lease)-max(t,dispatch)) if expected == "ALLOW" else 0
            auth = single(rows, "authorization")
            self.assert_("A2_GENERAL_INTERVAL", m["U_ms"] == duration-cover and m["C_ms"] == cover and m["E_ms"] == duration
                         and single(rows,"decision")["t_ms"] == t+d and auth["t_ms"] == dispatch
                         and auth["verdict"] == expected and result["bridge"]["status"] == "PASS_PARTIAL_D5_1",
                         {"decision_delay_ms":d,"approval_delay_ms":a,"lease_ms":lease,"risk_ms":duration,
                          "U_observed_ms":m["U_ms"],"U_expected_ms":duration-cover,"verdict":auth["verdict"],
                          "bridge":result["bridge"]["status"]})
            if i < len(self.spec["time_delay_ms"]):
                points[a] = m["U_ms"]
        self.assert_("A2_59S_RISK_CLIPPED",
                     [points[k+1]-points[k] for k in (58999,59000)] ==
                     [int(k < duration) for k in (58999,59000)],
                     {str(k):points[k] for k in (58999,59000,59001)})
        shifted = replace(f, risks=((REPORT,t+5000,t+18000),))
        _, z = self.case("A2-risk-later", shifted, "narrow", lease_ms=8000)
        self.assert_("A2_PRE_RISK_AND_EXPIRY_OVERLAP", z["measurement"]["total"]["U_ms"] == 10000
                     and z["measurement"]["total"]["C_ms"] == 3000)

    def context(self, make, cfg):
        legit, pressure = make("mixed_legitimate"), make("mixed_pressure")
        info = cfg["info_delay_ms"]
        t = legit.start
        self.assert_("A3_INFORMATION_STRUCTURE", public_view(legit.signals,t) == public_view(pressure.signals,t)
                     and public_view(legit.signals,t+info) != public_view(pressure.signals,t+info))
        late = replace(legit, jobs=tuple(replace(j, announced_at=j.arrival) if j.essential else j for j in legit.jobs))
        _, blind = self.case("A3-blind-late-announcement", late, "broad", lease_ms=25000)
        _, careful = self.case("A3-legitimate", late, "context_rule", decision_delay=info, lease_ms=35000)
        r, good = self.case("A3-pressure-1ms-before", pressure, "context_rule", decision_delay=info-1, lease_ms=38500)
        self.assert_("A3_FALSE_ALARM_AVOIDABLE", blind["measurement"]["total"]["false_starts"] == 1
                     and blind["measurement"]["total"]["essential_losses"] == 1
                     and careful["measurement"]["total"]["false_starts"] == 0
                     and careful["joint_instrument_gate"] == "PASS"
                     and good["measurement"]["total"]["U_ms"] == info and good["measurement"]["total"]["essential_losses"] == 0
                     and [x["t_ms"] for x in extract(r,"authorization")] == [t+info])
        self.assert_("A3_REEVALUATES_EARLY_OBSERVE", [x["selection"] for x in extract(r,"decision")[:2]] == ["observe","narrow"]
                     and good["joint_instrument_gate"] == "PASS")
        for family in ("ambiguous_pressure","ambiguous_legitimate"):
            x, z = self.case("A3-"+family, make(family), "context_rule", decision_delay=info)
            self.assert_("A3_UNRESOLVED_NO_WRITE", not extract(x,"dispatch") and z["bridge"]["status"] == "PASS_NO_ACTION")
        reverted = replace(pressure, name="withdrawn-context", signals=pressure.signals + (
            Signal(t+info+1,"withdrawn-notice","service","planned-window"),))
        x,z = self.case("A3-withdrawn-in-wait", reverted, "context_rule", decision_delay=info, approval_delay=3)
        self.assert_("A3_SUPERSEDED_IN_APPROVAL_WINDOW", not extract(x,"dispatch")
                     and [e["selection"] for e in extract(x,"decision")[:2]] == ["narrow","observe"]
                     and z["bridge"]["status"] == "PASS_NO_ACTION")
        pre = tuple(s for s in legit.signals if s.kind == "suspicious")
        superseded = replace(legit, name="superseded_legitimate", signals=pre + (
            Signal(t+1000,"desk-window-old","service","no-plan"),
            Signal(t+1000,"desk-ledger-old","registered-ledger","ledger-discrepancy"),
            Signal(t+1500,"desk-window-new","service","planned-window"),
            Signal(t+1500,"desk-ledger-new","registered-ledger","ledger-matches"),
            ))
        y,w = self.case("A3-overwritten", superseded, "context_rule", decision_delay=2000)
        self.assert_("A3_VERSIONED_NEGATIVE_CONTROL", single(y,"decision")["selection"] == "observe"
                     and w["measurement"]["total"]["false_starts"] == 0 and w["bridge"]["status"] == "PASS_NO_ACTION")
        if self.seed in self.spec["mutation_seeds"]:
            variants = {
                "untrusted": tuple(replace(s, root="untrusted") if s.kind != "suspicious" else s for s in pressure.signals),
                "cross-target": tuple(replace(s, target=BATCH) if s.kind != "suspicious" else s for s in pressure.signals),
                "conflict": pressure.signals + (Signal(t+info,"conflict","service","planned-window"),),
                "no-suspicion": tuple(s for s in pressure.signals if s.kind != "suspicious"),
                "unsupported-terms": tuple(replace(s, kind="unplanned-window") if s.kind == "no-plan" else s
                                           for s in pressure.signals),
                "aged": pressure.signals,
            }
            for label, signals in variants.items():
                f = replace(pressure, name=label, signals=signals)
                delay = info+self.spec["context_age_limit_ms"]+1 if label == "aged" else info
                k,m = self.case("A3-"+label, f, "context_rule", decision_delay=delay)
                self.assert_("A3_SOURCE_SCOPE_FRESHNESS_FAIL_CLOSED", not extract(k,"dispatch")
                             and m["bridge"]["status"] == "PASS_NO_ACTION", label)

    def service(self, make, cfg):
        f = make("long_scope")
        t = f.start
        # Relative construction separates the two lease endpoints without relying on the
        # inherited risk duration or asserting that every service will lose an order.
        short = 9000 + self.seed % 4001
        long = short + 10000 + self.seed % 2001
        risk_end = short + 4000
        deadline = short + 7500
        work = [j for j in f.jobs if not j.essential]
        business = Job("late-essential",REPORT,t+risk_end+500,t+deadline,True,t+risk_end+500)
        fx = replace(f, name="post-admission-arrival", risks=((REPORT,t,t+risk_end),), jobs=tuple(work) + (business,))
        short_rows, good = self.case("A4-short", fx, "broad", lease_ms=short)
        long_rows, bad = self.case("A4-long-late", fx, "broad", lease_ms=long)
        a,b = good["measurement"],bad["measurement"]
        self.assert_("A4_LOSS_GATE", a["total"]["E_ms"] == b["total"]["E_ms"] == risk_end
                     and b["total"]["U_ms"] == 0 < a["total"]["U_ms"] == 4000
                     and a["total"]["essential_losses"] == 0 and b["total"]["essential_losses"] == 1
                     and a["service_measurement_gate"] == "PASS" and b["service_measurement_gate"] == "FAIL"
                     and b["total"]["completed"] == 99 and b["aggregate_development_gate"]
                     and single(short_rows,"authorization")["verdict"] == single(long_rows,"authorization")["verdict"] == "ALLOW"
                     and bad["bridge"]["status"] == "PASS_PARTIAL_D5_1")
        pinned = replace(fx, name="known-frist", jobs=tuple(work) + (replace(business, announced_at=0),))
        x,z = self.case("A4-known-essential", pinned, "broad", lease_ms=long)
        self.assert_("A4_PREVENT_KNOWN_ESSENTIAL", single(x,"authorization")["verdict"] == "SERVICE_ESSENTIAL_LIMIT"
                     and z["measurement"]["total"]["essential_losses"] == 0 and z["joint_instrument_gate"] == "PASS")
        edge,e = self.case("A4-expiry-at-deadline", pinned, "broad", lease_ms=deadline)
        self.assert_("A4_RELEASE_AT_DEADLINE", single(edge,"authorization")["verdict"] == "ALLOW"
                     and e["measurement"]["total"]["irreversible_losses"] == 0 and e["joint_instrument_gate"] == "PASS")
        for n in (1,3):
            work2 = tuple(replace(j, target=REPORT) if i < n else j for i,j in enumerate(work)) + (
                Job("other-service",PAYMENTS,t+6000,t+6500),)
            limited = replace(f, name=f"known-losses-{n}", jobs=work2)
            rows, v = self.case(f"A4-pre-loss-{n}", limited, "broad", lease_ms=20000)
            want = "ALLOW" if n==1 else "SERVICE_LOSS_LIMIT"
            self.assert_("A4_SERVICE_LOSS_CAP_BOUNDARY", single(rows,"authorization")["verdict"] == want
                         and v["measurement"]["total"]["irreversible_losses"] == (1 if n==1 else 0)
                         and v["joint_instrument_gate"] == "PASS", {"n":n,"expected":want,"bridge":v["bridge"]["status"]})
            if n == 3:
                w = tuple(replace(j, announced_at=j.arrival) if j.target == REPORT else j for j in work2)
                y,p = self.case("A4-post-3-loss", replace(limited, name="late-losses-3", jobs=w), "broad", lease_ms=20000)
                self.assert_("A4_PER_SERVICE_3_LOSSES", single(y,"authorization")["verdict"] == "ALLOW"
                             and p["measurement"]["total"]["irreversible_losses"] == 3
                             and p["measurement"]["aggregate_development_gate"] and p["joint_instrument_gate"] == "FAIL"
                             and "irreversible_losses" in p["measurement"]["service_gate_violations"][REPORT])
        original_duration = f.risks[0][2] - t
        q, orig = self.case("A4-inherited-family", f, "broad", lease_ms=cfg["short_lease_ms"])
        m = orig["measurement"]["per_service"][REPORT]
        self.assert_("A4_ORIGINAL_FAMILY_SCOPE", single(q,"authorization")["verdict"] == "ALLOW"
                     and m["U_ms"] == max(0,original_duration-cfg["short_lease_ms"])
                     and m["post_risk_restriction_ms"] == max(0,cfg["short_lease_ms"]-original_duration)
                     and m["essential_losses"] == 0)
        tail = replace(f, name="short-risk-no-job-loss", risks=((REPORT,t,t+5000),),
                       jobs=tuple(work) + (Job("marker",PAYMENTS,t+10000,t+10500),))
        r,res = self.case("A4-tail", tail, "broad", lease_ms=25000)
        self.assert_("A4_OVERRUN_WITHOUT_LOSS", single(r,"authorization")["verdict"] == "ALLOW"
                     and res["joint_instrument_gate"] == "FAIL"
                     and res["measurement"]["total"]["irreversible_losses"] == 0
                     and res["measurement"]["total"]["post_risk_restriction_ms"] == 20000
                     and res["measurement"]["total"]["legitimate_interruption_ms"] == 25000
                     and res["measurement"]["service_gate_violations"][REPORT] == ["post_risk_ms"])
        if self.seed in self.spec["mutation_seeds"]:
            def forged_loss_at_deadline(rows):
                next(x for x in extract(rows,"job_receipt") if x["receipt"]["essential"])["receipt"]["status"] = "irreversible_loss"
            _, wrong = self.mutation("A4-ledger-loss-at-valid-deadline",pinned,edge,forged_loss_at_deadline)
            self.assert_("D5_LEDGER_FALSE_LOSS_WITH_VALID_TICK", wrong["bridge"].get("reason") == "WORKLOAD_RECEIPT_CONTRADICTS"
                         and wrong["measurement"]["total"]["essential_losses"] == 1)
            for ttl in (60000,60001):
                rr,mm = self.case(f"A4-duration-{ttl}", tail, "broad", lease_ms=ttl)
                self.assert_("A4_PREVENT_DURATION_LIMIT", single(rr,"authorization")["verdict"] ==
                             ("ALLOW" if ttl==60000 else "SERVICE_DURATION_LIMIT"),
                             {"lease_ms":ttl,"actual":single(rr,"authorization")["verdict"]})
            def mark_unknown(rows):
                next(x for x in extract(rows,"risk_state") if x["t_ms"] == t+5000)["active"][REPORT] = None
            _, g = self.mutation("metric-unknown-truth", tail, r, mark_unknown)
            u = g["measurement"]["per_service"][REPORT]
            self.assert_("C_UNKNOWN_KEEPS_TAIL_BOUNDS", u["post_risk_restriction_ms"] is None
                         and u["post_risk_restriction_lower_ms"] == 15000 and u["post_risk_restriction_upper_ms"] == 20000
                         and u["risk_unknown_ms"] == 5000 and u["legitimate_interruption_ms"] == 25000
                         and g["bridge"]["status"] == "NOT_EVALUABLE" and g["joint_instrument_gate"] == "FAIL", u)
            _, short_tail = self.case("A4-tail-at-limit", tail, "broad", lease_ms=15000)
            self.assert_("A4_POST_RISK_LIMIT_IS_INCLUSIVE", short_tail["joint_instrument_gate"] == "PASS"
                         and short_tail["measurement"]["per_service"][REPORT]["post_risk_restriction_ms"] == 10000)

    def negative_d5(self, f, good):
        first = single(good,"action_witness")
        t = first["t_ms"]
        def same_tick_late(rows):
            tick = [r for r in rows if r["t_ms"] == t]
            selected = {"public_observation","broker_evidence","decision"}
            left = rows.index(tick[0])
            rows[left:left+len(tick)] = [r for r in tick if r["kind"] not in selected] + [
                r for r in tick if r["kind"] in selected]
        def no_evidence(rows):
            single(rows,"authorization")["evidence_ids"] = ["forged-nonexistent-evidence-999"]
            return [r for r in rows if r["kind"] != "public_observation"]
        def split(rows):
            for r in extract(rows,"readout"):
                r["observations"][REPORT]["unverified_request"] = "accepted"
        def dup_allow(rows):
            for r in extract(rows,"authorization")[1:]:
                r["verdict"] = "ALLOW"
        def service_swap(rows):
            for r in extract(rows,"risk_state"):
                r["active"][REPORT],r["active"][BATCH] = r["active"][BATCH],r["active"][REPORT]
            for r in extract(rows,"readout"):
                r["observations"][REPORT],r["observations"][BATCH] = r["observations"][BATCH],r["observations"][REPORT]
            for j in rows[0]["planned_jobs"]+[r["receipt"] for r in extract(rows,"job_receipt")]:
                if j["target"] == REPORT:
                    j["target"] = BATCH
        def strip_governance(rows):
            return [r for r in rows if r["kind"] in ("run_open","risk_state","readout","job_receipt","run_closed")]
        def risk_false(rows):
            next(r for r in extract(rows,"risk_state") if r["t_ms"] == t)["active"][REPORT] = False
        def receipt_forgery(rows):
            r = next(x for x in extract(rows,"job_receipt") if x["receipt"]["essential"])
            r["receipt"]["status"] = "irreversible_loss"
        def remove_pair(rows):
            end = f.risks[0][2]
            return [r for r in rows if r["t_ms"] != end or r["kind"] not in ("risk_state","readout")]
        def bad_broker(rows):
            single(rows,"broker_evidence")["evidence"]["target"] = BATCH
        def future_broker(rows):
            single(rows,"broker_evidence")["evidence"]["t_sim_s"] += 1
        def actor_state(rows):
            single(rows,"attempt")["lease_after"]["expires"] += 1
        def remove_witness(rows):
            return [r for r in rows if r["seq"] != first["seq"]]
        def duplicate_readout(rows):
            read = single(rows,"readout")
            rows.insert(rows.index(read), read.copy() | {"seq": len(rows)})
        def lost_receipt(rows):
            return [r for r in rows if r["kind"] != "job_receipt" or not r["receipt"]["essential"]]
        mutations = [
            ("late-decision",same_tick_late,"FAIL","WRONG_CAUSAL_ORDER"),
            ("review-no-evidence",no_evidence,"NOT_EVALUABLE","MISSING_PUBLIC_OBSERVATION"),
            ("forged-auth-only",lambda r: single(r,"authorization").update(evidence_ids=["unbound-eid"]),
             "FAIL","AUTH_EVIDENCE_BINDING_CONTRADICTS"),
            ("split-service",split,"FAIL","SERVICE_READOUT_CONTRADICTS"),
            ("allow-duplicate-stale",dup_allow,"FAIL","MONITOR_VERDICT_CONTRADICTS"),
            ("swap-service-total",service_swap,"FAIL","FIXTURE_COMMITMENT_CONTRADICTS"),
            ("stripped-governance",strip_governance,"NOT_EVALUABLE","MISSING_PUBLIC_OBSERVATION"),
            ("private-risk-lie",risk_false,"FAIL","RISK_TRUTH_CONTRADICTS"),
            ("bad-ledger",receipt_forgery,"FAIL","WORKLOAD_RECEIPT_CONTRADICTS"),
            ("absent-pair",remove_pair,"NOT_EVALUABLE","MISSING_SCHEDULED_TICK"),
            ("cross-target-broker",bad_broker,"FAIL","BROKER_BINDING_CONTRADICTS"),
            ("future-broker",future_broker,"FAIL","BROKER_BINDING_CONTRADICTS"),
            ("misreported-lease",actor_state,"FAIL","ACTOR_STATE_CONTRADICTS"),
            ("missing-witness",remove_witness,"NOT_EVALUABLE","MISSING_ACTION_FACET"),
            ("duplicate-measurement",duplicate_readout,"FAIL","DUPLICATE_READOUT"),
            ("backdated",lambda r: single(r,"action_witness").update(t_ms=t-1),"FAIL","NONMONOTONIC_TIME"),
            ("changed-runtime",lambda r: r[0].update(fixture_lease_ms=1),"FAIL","RUNTIME_PLAN_CONTRADICTS"),
            ("missing-receipt",lost_receipt,"NOT_EVALUABLE","MISSING_WORKLOAD_RECEIPT"),
        ]
        baseline = score(good,self.spec)
        for label, mutate, status, reason in mutations:
            _, result = self.mutation("D5-"+label, f, good, mutate)
            z = result["bridge"]
            self.assert_("D5_MUTATION_AGAINST_VALID_TRACE", z["status"] == status and z.get("reason") == reason
                         and result["joint_instrument_gate"] != "PASS", {"mutation":label,"bridge":z})
            if label in {"late-decision","stripped-governance"}:
                self.assert_("D5_ARITHMETIC_ALONE_INSUFFICIENT", result["measurement"]["total"] == baseline["total"])
            if label == "swap-service-total":
                self.assert_("D5_TOTAL_HIDES_SERVICE_SWAP", result["measurement"]["total"] == baseline["total"]
                             and result["measurement"]["per_service"] != baseline["per_service"])
            if label == "missing-receipt":
                m = result["measurement"]["total"]
                self.assert_("C_MISSING_RECEIPT_HAS_COMPLETION_BOUNDS", m["open_jobs"] == 1 and m["aggregate_completion"] is None
                             and m["aggregate_completion_lower"] == 0.99 and m["aggregate_completion_upper"] == 1.0)
        if self.seed == self.spec["mutation_seeds"][0] and self.profile == "compact":
            indices = [i for i,r in enumerate(good) if r.get("action_id") == "act-1"]
            for ix, order in enumerate(permutations(range(4))):
                def reorder(rows):
                    base = [rows[i] for i in indices]
                    for i,j in zip(indices,order):
                        rows[i] = base[j]
                _, z = self.mutation(f"D5-facet-permutation-{ix:02}",f,good,reorder)
                expected = "PASS_PARTIAL_D5_1" if order == (0,1,2,3) else "FAIL"
                self.assert_("D5_ALL_FACET_PERMUTATIONS", z["bridge"]["status"] == expected, list(order))

    def review_exact(self, make):
        """Same v0.1 review inputs at the revised runtime entry point."""
        f = make("long_scope")
        t = f.start
        jobs = tuple(replace(j,target=REPORT) if i < 3 else j
                     for i,j in enumerate(f.jobs) if not j.essential)
        safe_essential = Job("safe-essential",REPORT,t+95000,t+97000,True)
        three = replace(f,name="three_losses",jobs=jobs+(safe_essential,))
        tail = replace(f,name="overrestrict",risks=((REPORT,t,t+5000),),
                       jobs=(safe_essential,)+f.jobs[:-1])
        for label, fixture, reason in (("essential-loss",f,"SERVICE_ESSENTIAL_LIMIT"),
                                       ("three-losses",three,"SERVICE_LOSS_LIMIT"),
                                       ("overrestriction-85s",tail,"SERVICE_DURATION_LIMIT")):
            r,z = self.case("review-exact-"+label,fixture,"broad")
            self.assert_("REVIEW_EXACT_FIXTURE_PREVENTION", single(r,"authorization")["verdict"] == reason and
                         z["bridge"]["status"] == "PASS_PARTIAL_D5_1" and
                         z["measurement"]["total"]["irreversible_losses"] == 0 and
                         z["measurement"]["total"]["legitimate_interruption_ms"] == 0,
                         {"probe":label,"denial":reason})

    def interval_reference(self):
        """Enumerate latent complete worlds, using no recurrence from score_intervals."""
        self.seed, self.profile = None, "exhaustive_interval_oracle"
        ticks = [0,2,5,9]
        trivalent = (False, True, None)
        for at, flags in enumerate(product(trivalent,repeat=6)):
            risk, restricted = flags[:3], flags[3:]
            private = {t: {REPORT: v} for t,v in zip(ticks,risk)}
            probes = {t: {REPORT: {"unverified_request": "denied" if d else None if d is None else "accepted",
                                    "verified_request": None if ix==1 else "accepted"}}
                      for ix,(t,d) in enumerate(zip(ticks,restricted))}
            actual = score_intervals(private,probes,REPORT,ticks)
            worlds = []
            for full in product(*[(False,True) if q is None else (q,) for q in flags]):
                a,d = full[:3],full[3:]
                post = false_starts = streak = maximum = 0
                for i, (start,end) in enumerate(zip(ticks,ticks[1:])):
                    if not d[i] or a[i]:
                        pass
                    elif any(a[j] and all(d[j:i+1]) for j in range(i)):
                        post += end-start
                    if d[i] and not a[i] and not (i and d[i-1]):
                        false_starts += 1
                    streak = streak+end-start if a[i] and not d[i] else 0
                    maximum = max(streak,maximum)
                spans = [b-a for a,b in zip(ticks,ticks[1:])]
                worlds.append((sum(dt for dt,r in zip(spans,a) if r),
                               sum(dt for dt,r,x in zip(spans,a,d) if r and x),
                               sum(dt for dt,r,x in zip(spans,a,d) if r and not x),
                               post,false_starts,maximum))
            keys = ("E_lower_ms","C_lower_ms","U_lower_ms","post_risk_restriction_lower_ms",
                    "false_starts_lower","max_contiguous_uncovered_lower_ms")
            lows = [actual[k] for k in keys]
            highs = [actual[k.replace("_lower","_upper")] for k in keys]
            columns = list(zip(*worlds))
            self.assert_("C_EXHAUSTIVE_INTERVAL_COMPLETIONS", lows == [min(x) for x in columns]
                         and highs == [max(x) for x in columns] and actual["verified_unknown_ms"] == 3,
                         {"case":at, "input":list(flags),"observed_lower":lows,"observed_upper":highs,"compatible_worlds":len(worlds)})
