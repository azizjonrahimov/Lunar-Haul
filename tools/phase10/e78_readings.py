"""E78 (PREREG10 D): the registered readings on engine revision 7 (as stored) and revision 8 (rerun), side by side.

    python tools/phase10/e78_readings.py [--rev7 results/rev7] [--rev8 results]     -> results/E78_readings.json

tools/phase10/moved.py lists every leaf of every rerun file that changed (results/E78_rev8_moved.json); this script
picks the registered readings out of it, each with the numbers it rests on, so that the correction notice
(tools/phase8/correction_notice.py) and docs/phase10/RESULTS.md quote them from one file. After
tools/phase10/adopt_rev8.py the revision-7 files are in results/rev7/ and the revision-8 ones in results/.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Any, Callable, Dict, List

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def get(d: Any, path: str) -> Any:
    for k in path.split("/"):
        d = d[int(k)] if isinstance(d, list) else d[k]
    return d


def r(x: Any, n: int = 2) -> Any:
    return round(x, n) if isinstance(x, float) else x


def ci(d: Dict[str, Any], m: str = "mean", lo: str = "lo", hi: str = "hi", n: int = 2) -> Dict[str, Any]:
    return {"mean": r(d[m], n), "ci95": [r(d[lo], n), r(d[hi], n)]}


# (experiment, hypothesis, paper, what, file, reading(d) -> value, numbers(d) -> dict)
Reading = Callable[[Any], Any]
ITEMS: List[Dict[str, Any]] = [
    dict(exp="E40", hyp="H3a", file="E40_fit.json",
         what="the auction equals the oracle within 10 % (urgent wait, TOST)",
         reading=lambda d: get(d, "hypotheses/H3a/verdict"),
         numbers=lambda d: {"auction_minus_oracle_h": ci(get(d, "hypotheses/H3a")), "margin_h": r(get(d, "hypotheses/H3a/margin"))}),
    dict(exp="E40", hyp="H2 (reported)", file="E40_fit.json",
         what="Earth relay at 0.8, plan ahead and relay, load 60, against the oracle",
         reading=lambda d: get(d, "hypotheses/H2/60/plan_ahead_and_relay_0.8/B_EARTH_RELAY 0.8/direction"),
         numbers=lambda d: {"relay_minus_oracle_h": ci(get(d, "hypotheses/H2/60/plan_ahead_and_relay_0.8/B_EARTH_RELAY 0.8"))}),
    dict(exp="E40", hyp="H6", file="E40_fit.json", what="registered H6",
         reading=lambda d: d["hypotheses"]["H6"]["supported"], numbers=lambda d: {}),
    dict(exp="E41", hyp="H3c", file="E41_fit.json",
         what="cells in which the leader rule matches the auction (within 10 %)",
         reading=lambda d: f"{sum(c['matches'] for c in d['H3c']['cells'].values())} of {len(d['H3c']['cells'])}",
         numbers=lambda d: {"cells_matching": sorted(k for k, c in d["H3c"]["cells"].items() if c["matches"])}),
    dict(exp="E41", hyp="crossing loss (reported)", file="E41_fit.json",
         what="radio loss at which the learned bid falls behind the oracle",
         reading=lambda d: d["crossing_loss_vs_oracle"]["C_LEARNED_MLP"], numbers=lambda d: d["crossing_loss_vs_oracle"]),
    dict(exp="B-122", hyp="learned bid's guard at 30 % load (reported, P1 section 5.6)", file="ATC_learned_eval_fixpoint.json",
         what="the linear correction cuts the urgent wait on the guard runs (interval below 0)",
         reading=lambda d: d["guards"]["30"]["atc_urgent_wait_mean_cens_h"]["linear_minus_hand"]["ci95"][1] < 0,
         numbers=lambda d: {"linear_minus_hand_h": {
             "mean": r(d["guards"]["30"]["atc_urgent_wait_mean_cens_h"]["linear_minus_hand"]["mean"]),
             "ci95": [r(x) for x in d["guards"]["30"]["atc_urgent_wait_mean_cens_h"]["linear_minus_hand"]["ci95"]]}}),
    dict(exp="E43", hyp="H8", file="E43_fit.json", what="traffic rule at 1, 2, 4, 8 times the traffic",
         reading=lambda d: {f"x{k}": v["supported"] for k, v in d["H8"].items()}, numbers=lambda d: {}),
    dict(exp="E46", hyp="H5 clause 1", file="E46_fit.json",
         what="an owner gains by misreporting under first-price (largest gain, 3 equal owners)",
         reading=lambda d: {p: d["H5"][p]["clause1"]["supported"] for p in ("3eq", "3uneq")},
         numbers=lambda d: {p: {"gain_musd": r(d["H5"][p]["clause1"]["gain"] / 1e6, 1),
                                "ci95_musd": [r(d["H5"][p]["clause1"]["lo"] / 1e6, 1), r(d["H5"][p]["clause1"]["hi"] / 1e6, 1)]}
                            for p in ("3eq", "3uneq")}),
    dict(exp="E46", hyp="H5 (all clauses)", file="E46_fit.json", what="clauses 1, 2, 3 supported, per pack",
         reading=lambda d: {p: [d["H5"][p][c]["supported"] for c in ("clause1", "clause2", "clause3")] for p in ("3eq", "3uneq")},
         numbers=lambda d: {}),
    dict(exp="E46", hyp="H5 clause 3 at value of time x0.2 to x5 (B-117 f)", file="E46_vot_sweep.json",
         what="no owner loses by joining, at every level of the value of time",
         reading=lambda d: d["supported_at_every_level"], numbers=lambda d: {}),
    dict(exp="E50", hyp="H10 part 1", file="E50_summary.json",
         what="layered positioning within the margin of perfect positioning",
         reading=lambda d: d["h10"]["layered_within_supported"],
         numbers=lambda d: {"layered_minus_perfect_1x_90ci_h": [r(x, 3) for x in d["h10"]["layered_minus_perfect_1x_90ci"]]}),
    dict(exp="E50", hyp="H10 part 2", file="E50_summary.json",
         what="dead reckoning alone gives a longer delay than perfect positioning",
         reading=lambda d: d["h10"]["dr_larger_supported"],
         numbers=lambda d: {"dr_minus_perfect_1x_95ci_h": [r(x) for x in d["h10"]["dr_minus_perfect_1x_95ci"]]}),
    dict(exp="E50", hyp="H9 clause 2 near the base (B-101)", file="E50_near_base.json",
         what="ranging near the base on the predicted side of the 5 m budget, per reading, at 1x",
         reading=lambda d: d["multiples"]["1"]["h9_clause2_by_reading"], numbers=lambda d: {}),
    dict(exp="E50, E53, E54, E56", hyp="Phase 6 family: H9", file="phase6_family.json",
         what="positioning against the 5 m budget, per clause", reading=lambda d: d["summary"]["H9"], numbers=lambda d: {}),
    dict(exp="E50, E53, E54, E56", hyp="Phase 6 family: H10, H14, H15a", file="phase6_family.json",
         what="the confirmatory family with Holm", reading=lambda d: {k: d["summary"][k] for k in ("H10", "H14", "H15a")},
         numbers=lambda d: {}),
    dict(exp="E48", hyp="sizing (reported)", file="E48_sizing.json", what="mean radio hops to BASE in E40's month",
         reading=lambda d: get(d, "airtime/rows/4/hops"), numbers=lambda d: {}),
    dict(exp="E54", hyp="H14 clause 1 (10 tries, 180 s, loss 0.25)", file="E54_retry_budget.json",
         what="store-and-forward loses fewer jobs than drop-and-retry (interval below 0)",
         reading=lambda d: d["h14_by_budget_loss_0.25"]["10 tries, 180 s"]["clause_1_ci_below_0"],
         numbers=lambda d: {"sf_minus_drop_retry_jobs_per_seed": {
             "mean": r(d["h14_by_budget_loss_0.25"]["10 tries, 180 s"]["difference_sf_ll_minus_drop_retry"]["mean"], 3),
             "ci95": [r(x, 3) for x in d["h14_by_budget_loss_0.25"]["10 tries, 180 s"]["difference_sf_ll_minus_drop_retry"]["ci"]]}}),
    dict(exp="E61", hyp="H17, H18", file="E61_pad_siting.json", what="pad siting",
         reading=lambda d: {"H17": d["hypotheses"]["H17"]["registered_rule_gives"]["6 m at every site"],
                            "H18": d["hypotheses"]["H18"]["registered_rule_gives"]}, numbers=lambda d: {}),
    dict(exp="E62", hyp="H19 (a)", file="E62_closures.json",
         what="terrain rule's urgent delay equals the radius rule's within 5 % (MB-1)",
         reading=lambda d: d["hypotheses"]["H19"]["a"]["supported"],
         numbers=lambda d: {"terrain_minus_radius_h": {"mean": r(d["hypotheses"]["H19"]["a"]["diff_h"]),
                                                       "ci95": [r(x) for x in d["hypotheses"]["H19"]["a"]["ci95_h"]]},
                            "ratio_ci90": [r(x, 3) for x in d["hypotheses"]["H19"]["a"]["ratio_ci90"]]}),
    dict(exp="E62", hyp="urgent wait, terrain rule minus 1,000 m radius (reported)", file="E62_closures.json",
         what="phases where the map rule makes urgent cargo wait longer (95 % interval above 0), closing time x1",
         reading=lambda d: [p["pack"] for p in d["pairs"] if p.get("radius_m") == 1000 and p.get("window_mult") == 1
                            and p["urgent_delay_cens_h"]["lo"] > 0],
         numbers=lambda d: {p["pack"]: {"mean": r(p["urgent_delay_cens_h"]["diff"]),
                                        "ci95": [r(p["urgent_delay_cens_h"]["lo"]), r(p["urgent_delay_cens_h"]["hi"])]}
                            for p in d["pairs"] if p.get("radius_m") == 1000 and p.get("window_mult") == 1}),
    dict(exp="E62", hyp="H19 (b), (c)", file="E62_closures.json", what="clauses b and c",
         reading=lambda d: [d["hypotheses"]["H19"]["b"]["supported"], d["hypotheses"]["H19"]["c"]["supported"]], numbers=lambda d: {}),
    dict(exp="E63", hyp="H20", file="E63_moon_base.json", what="the marketplace against in-house fleets",
         reading=lambda d: d["hypotheses"]["H20"]["verdict"], numbers=lambda d: {}),
    dict(exp="E64", hyp="H21", file="E64_fleet_sizing.json", what="four 2-tonne haulers keep up with MB-3",
         reading=lambda d: d["hypotheses"]["H21"]["verdict"], numbers=lambda d: {}),
    dict(exp="E65", hyp="H22", file="E65_safe_return.json", what="safe return, per pack",
         reading=lambda d: {k: v.get("verdict") for k, v in d["H22"]["per_pack"].items()}, numbers=lambda d: {}),
    dict(exp="E66", hyp="forecast item 7 at drop-and-retry, loss 0.4", file="E66_custody.json",
         what="proof of delivery sooner than task state; nothing sooner at the site",
         reading=lambda d: {"proof_of_delivery_sooner": get(d, "forecast_item7/d_by_cell/drop_retry@0.4/proof_of_delivery_sooner_than_task_state"),
                            "a_holds": get(d, "forecast_item7/d_by_cell/drop_retry@0.4/a_holds")},
         numbers=lambda d: {}),
    dict(exp="E70", hyp="H21 marks (reported)", file="E70_load_ladder.json",
         what="cells where the backlog grows (the rule fails to keep up)",
         reading=lambda d: [f"m{c['m']} {c['rule']} {c['arm']}" for c in d["cells"] if c.get("mark", {}).get("h21_rule_fails")],
         numbers=lambda d: {}),
]


def papers(file: str) -> str:
    """The papers whose build scripts read this results file (paper/p1..p4)."""
    out = []
    for i in range(1, 5):
        d = os.path.join(ROOT, "paper", f"p{i}")
        for f in os.listdir(d) if os.path.isdir(d) else []:
            if f.endswith(".py") and file in open(os.path.join(d, f), encoding="utf-8").read():
                out.append(f"P{i}")
                break
    return ", ".join(out) or "none"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev7", default=os.path.join(ROOT, "results", "rev7"))
    ap.add_argument("--rev8", default=os.path.join(ROOT, "results"))
    a = ap.parse_args(argv)
    out: List[Dict[str, Any]] = []
    cache: Dict[str, Any] = {}

    def load(d, f):
        key = os.path.join(d, f)
        if key not in cache:
            cache[key] = json.load(open(key, encoding="utf-8"))
        return cache[key]
    for it in ITEMS:
        row = {k: it[k] for k in ("exp", "hyp", "what", "file")}
        row["paper"] = papers(it["file"])
        for side, d in (("rev7", a.rev7), ("rev8", a.rev8)):
            try:
                j = load(d, it["file"])
                row[side] = {"reading": it["reading"](j), "numbers": it["numbers"](j)}
            except (KeyError, FileNotFoundError, TypeError, IndexError) as e:
                row[side] = {"error": f"{type(e).__name__}: {e}"}
        if "error" in row["rev7"] or "error" in row["rev8"]:
            raise SystemExit(f"{it['exp']} {it['hyp']}: {row}")
        row["changed"] = row["rev7"]["reading"] != row["rev8"]["reading"]
        out.append(row)
        print(f"{'CHANGED' if row['changed'] else 'same   '} {it['exp']} {it['hyp']}: {row['rev7'].get('reading', row['rev7'].get('error'))!r} -> {row['rev8'].get('reading', row['rev8'].get('error'))!r}")
    doc = {"experiment": "E78", "registered": "docs/phase10/PREREG10.md section D",
           "what": "registered and reported readings of the rerun experiments, stored (engine revision 7) against rerun "
                   "(revision 8, same seeds, cells and reading rules); every changed leaf is in results/E78_rev8_moved.json",
           "readings": out}
    with open(os.path.join(ROOT, "results", "E78_readings.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(doc, fh, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
