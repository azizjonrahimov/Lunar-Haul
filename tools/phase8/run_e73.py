"""E73: the Moon Base comparison (E63) and the load ladder (E70) again, on the corrected engine.

    python tools/phase8/run_e73.py run [--procs 14]      results/E73_runs.csv
    python tools/phase8/run_e73.py table                  results/E73_corrected_readings.json

Why: E71 showed that three published readings of "marketplace against random allocation" change when the engine's
accounting is corrected (Scenario.p8, lunarsim/p8.py), but E71 ran only four of E70's nine rungs and did not keep
E70's own outcome columns. The dated correction notes in the papers and on the site need the whole of both
experiments on the corrected engine, read by the same rules as the originals.

What is run, seeds 1-30, paired by seed, on both engines ("rev7" = as published, Scenario.p8 unset; "rev8" = every
correction on):
  packs    MB-1, MB-2, MB-3 (tools/moonbase/build_pack.py, as E63)  x  inhouse, random, pooled_greedy, batched,
           marketplace (tools/moonbase/rules.py)
  ladder   MB-3 with the landings x 1, 2, 4, 8, 16, 32, 64, 128, 256 (tools/moonbase/run_e70.py scenario)  x
           marketplace, random

Outcomes, statistics and the reading are E63's and E70's own code, imported, not copied: run_e63.outcomes and
run_e63.paired (percentile bootstrap, 20,000 resamples), run_e70.mark ("cannot keep up": PREREG7 section 25 item 6)
and E70's rule for the crossover (item 7). The rev7 arm is compared with the stored E63 and E70 files; it must give
their numbers.

This is a correction run, not a new experiment with hypotheses: nothing was predicted before it. The stored E63 and
E70 files are not touched.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import warnings
from typing import Any, Dict, List

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in (ROOT, os.path.join(ROOT, "tools", "moonbase"), os.path.join(ROOT, "tools", "atc")):
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

CSV = os.path.join(ROOT, "results", "E73_runs.csv")
OUT = os.path.join(ROOT, "results", "E73_corrected_readings.json")
SEEDS = tuple(range(1, 31))
PACKS = {"MB-1": 1, "MB-2": 2, "MB-3": 3}
PACK_RULES = ("inhouse", "random", "pooled_greedy", "batched", "marketplace")
RUNGS = (1, 2, 4, 8, 16, 32, 64, 128, 256)
LADDER_RULES = ("marketplace", "random")
ENGINES = ("rev7", "rev8")
KEEP = ("urgent_delay_cens_h", "urgent_delay_h", "urgent_within24", "utilisation", "delivered_share",
        "backlog_slope_kg_day", "backlog_end_kg", "night_strandings", "jobs", "km_total", "energy_kwh", "operator_hours",
        "urgent_items", "urgent_undelivered", "delay_mean_h")


def tasks_all() -> List[tuple]:
    t = [("pack", pk, 1, r, e, s) for pk in PACKS for r in PACK_RULES for e in ENGINES for s in SEEDS]
    t += [("ladder", "MB-3", m, r, e, s) for m in RUNGS for r in LADDER_RULES for e in ENGINES for s in SEEDS]
    return t


def run_one(task) -> Dict[str, Any]:
    group, pack, m, rule, engine, seed = task
    warnings.simplefilter("ignore")
    import build_pack as B
    import rules as R
    import run_e63 as M
    import run_e70 as E70
    from lunarsim import Simulation
    t0 = time.time()
    sc = B.build(PACKS[pack])[0] if group == "pack" else E70.scenario(m)
    sc = sc.with_(p8={"fixes": "all" if engine == "rev8" else []})   # p8 unset is revision 8 since Phase 10
    sim = Simulation(sc, R.RULES[rule], seed=seed)
    s = sim.run()
    o = dict(s)
    o.update(M.outcomes(sim, s))
    row = {"group": group, "pack": pack, "m": int(m), "rule": rule, "engine": engine, "seed": int(seed),
           "surface_kg_day": E70.surface_kg(sim) / (float(sim.sc.horizon_h) / 24.0), "run_s": round(time.time() - t0, 2)}
    row.update({k: float(o[k]) for k in KEEP if k in o and np.isscalar(o[k])})
    return row


def cmd_run(procs: int) -> None:
    import multiprocessing as mp
    done = set()
    if os.path.isfile(CSV):
        d = pd.read_csv(CSV)
        done = set(zip(d["group"], d["pack"], d["m"], d["rule"], d["engine"], d["seed"]))
    todo = [t for t in tasks_all() if t not in done]
    todo.sort(key=lambda t: -t[2])
    print(f"E73: {len(todo)} runs to do ({len(done)} stored), {procs} processes", flush=True)
    if not todo:
        return
    t0, rows = time.time(), []
    with mp.Pool(procs) as pool:
        for i, r in enumerate(pool.imap_unordered(run_one, todo, chunksize=2), 1):
            rows.append(r)
            if i % 200 == 0 or i == len(todo):
                pd.DataFrame(rows).to_csv(CSV, mode="a", header=not os.path.isfile(CSV), index=False)
                rows = []
                print(f"  {i}/{len(todo)} runs, {time.time() - t0:.0f} s", flush=True)


def _word(p: Dict[str, Any]) -> str:
    """The reading of a paired difference a - b (delay): which of the two is faster, or none shown."""
    return "a faster" if p["hi"] < 0 else "b faster" if p["lo"] > 0 else "no difference shown"


def cmd_table() -> None:
    import run_e63 as M
    import run_e70 as E70
    d = pd.read_csv(CSV)
    rng = lambda: np.random.default_rng(20261213)            # noqa: E731
    out: Dict[str, Any] = {
        "experiment": "E73", "title": "E63 and E70 again on the corrected engine (a correction run, no hypotheses)",
        "written": time.strftime("%Y-%m-%d"), "seeds": [SEEDS[0], SEEDS[-1]], "runs": int(len(d)),
        "engines": {"rev7": "as published (Scenario.p8 unset)", "rev8": "every correction of lunarsim/p8.py on"},
        "statistics": "run_e63.paired and run_e63.boot_mean (percentile bootstrap, 20,000 resamples), run_e70.mark; paired by seed",
        "packs": {}, "ladder": {}, "checks": {}}

    def pair(a, b, metric="urgent_delay_cens_h"):
        p = M.paired(a, b, metric, rng())
        return {"diff": p["diff"], "lo": p["lo"], "hi": p["hi"], "n": p["n"]}

    # ---- the three packs (E63)
    for pk in PACKS:
        P: Dict[str, Any] = {}
        for e in ENGINES:
            x = d[(d["group"] == "pack") & (d["pack"] == pk) & (d["engine"] == e)]
            cells = {r: {k: M.boot_mean(x[x["rule"] == r][k].to_numpy(float), rng()) for k in ("urgent_delay_cens_h", "urgent_delay_h", "utilisation", "delivered_share", "night_strandings")}
                     for r in PACK_RULES}
            mk = x[x["rule"] == "marketplace"]
            pairs = {f"marketplace_minus_{r}": pair(mk, x[x["rule"] == r]) for r in PACK_RULES if r != "marketplace"}
            for k, p in pairs.items():
                p["reading"] = {"a faster": "marketplace faster", "b faster": f"{k.split('_minus_')[1]} faster"}.get(_word(p), "no difference shown")
            P[e] = {"cells": cells, "pairs": pairs}
        P["reading_changed"] = {k: P["rev7"]["pairs"][k]["reading"] != P["rev8"]["pairs"][k]["reading"] for k in P["rev7"]["pairs"]}
        out["packs"][pk] = P

    # ---- the ladder (E70), read by E70's own rule
    for e in ENGINES:
        x = d[(d["group"] == "ladder") & (d["engine"] == e)]
        rows, read, below, above = {}, [], {}, {}
        for m in RUNGS:
            a, b = x[(x["m"] == m) & (x["rule"] == "marketplace")], x[(x["m"] == m) & (x["rule"] == "random")]
            marks = {"marketplace": E70.mark(a), "random": E70.mark(b)}
            p = pair(a, b)
            is_read = not (marks["marketplace"]["cannot_keep_up"] or marks["random"]["cannot_keep_up"])
            rows[str(m)] = {"marketplace_minus_random_h": p, "read": is_read,
                            "reading": ("not read: a rule cannot keep up" if not is_read else
                                        {"a faster": "marketplace faster", "b faster": "random faster"}.get(_word(p), "no difference shown")),
                            "busy_pct": {r: 100 * float((a if r == "marketplace" else b)["utilisation"].mean()) for r in LADDER_RULES},
                            "urgent_delay_cens_h": {r: float((a if r == "marketplace" else b)["urgent_delay_cens_h"].mean()) for r in LADDER_RULES},
                            "cannot_keep_up": {r: bool(marks[r]["cannot_keep_up"]) for r in LADDER_RULES}}
            if is_read:
                read.append(m)
                below[m], above[m] = p["hi"] < 0, p["lo"] > 0
        cross = next((m for m in read if all(below[k] for k in read if k >= m)), None)
        out["ladder"][e] = {
            "rows": rows, "rungs_read": read, "rungs_not_read": [m for m in RUNGS if m not in read],
            "marketplace_ahead_at": [m for m in read if below[m]], "random_ahead_at": [m for m in read if above[m]],
            "no_difference_at": [m for m in read if not below[m] and not above[m]],
            "crossover_m": cross,
            "busy_pct_at_crossover": None if cross is None else rows[str(cross)]["busy_pct"]["marketplace"],
            "hours_saved_at_crossover": None if cross is None else -rows[str(cross)]["marketplace_minus_random_h"]["diff"],
            "first_rung_that_cannot_keep_up": next((m for m in RUNGS if m not in read), None)}

    # ---- the rev7 arm against the stored files (it must be the published experiment)
    e70 = json.load(open(os.path.join(ROOT, "results", "E70_load_ladder.json")))
    st = e70["reading"]["difference_h_by_rung"]
    out["checks"]["rev7_against_stored_E70_max_abs_h"] = max(
        abs(out["ladder"]["rev7"]["rows"][str(m)]["marketplace_minus_random_h"]["diff"] - st[str(m)]["diff"]) for m in RUNGS)
    out["checks"]["rev7_crossover_equals_stored"] = out["ladder"]["rev7"]["crossover_m"] == e70["reading"]["crossover_m"]
    out["checks"]["rev7_rungs_read_equal_stored"] = out["ladder"]["rev7"]["rungs_read"] == e70["reading"]["rungs_read"]
    try:
        site = json.load(open(os.path.join(ROOT, "data", "site", "moon_base_runs.json")))
        worst = 0.0
        for c in site["dispatch"]["cells"]:
            if c.get("rule") in PACK_RULES and c.get("pack") in PACKS:
                # the site file's "urgent_delay_h" is the censored delay (undelivered urgent cargo counts with its wait
                # to the end of the year), rounded to 0.1 h
                worst = max(worst, abs(out["packs"][c["pack"]]["rev7"]["cells"][c["rule"]]["urgent_delay_cens_h"]["mean"] - c["urgent_delay_h"]["mean"]))
        out["checks"]["rev7_against_site_file_E63_max_abs_h"] = worst
        out["checks"]["rev7_against_site_file_E63_within_rounding"] = bool(worst <= 0.05 + 1e-9)
    except Exception as ex:                                             # the site file's layout is not ours to assume
        out["checks"]["rev7_against_site_file_E63_max_abs_h"] = None
        out["checks"]["site_file_note"] = f"not compared ({type(ex).__name__})"

    # ---- what changes, in one place
    L7, L8 = out["ladder"]["rev7"], out["ladder"]["rev8"]
    out["summary"] = {
        "ladder_readings_that_change": [m for m in RUNGS if L7["rows"][str(m)]["reading"] != L8["rows"][str(m)]["reading"]],
        "crossover_m": {"rev7": L7["crossover_m"], "rev8": L8["crossover_m"]},
        "pack_readings_marketplace_minus_random": {pk: {e: out["packs"][pk][e]["pairs"]["marketplace_minus_random"]["reading"] for e in ENGINES} for pk in PACKS},
        "pack_readings_marketplace_minus_inhouse": {pk: {e: out["packs"][pk][e]["pairs"]["marketplace_minus_inhouse"]["reading"] for e in ENGINES} for pk in PACKS},
        "phases_marketplace_faster_than_random_rev8": sum(1 for pk in PACKS if out["packs"][pk]["rev8"]["pairs"]["marketplace_minus_random"]["reading"] == "marketplace faster"),
        "phases_random_faster_than_marketplace_rev8": sum(1 for pk in PACKS if out["packs"][pk]["rev8"]["pairs"]["marketplace_minus_random"]["reading"] == "random faster"),
        "phases_sharing_faster_than_each_owner_alone_rev8": sum(1 for pk in PACKS if out["packs"][pk]["rev8"]["pairs"]["marketplace_minus_inhouse"]["reading"] == "marketplace faster"),
    }
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print("wrote", OUT)
    print("checks", out["checks"])
    for e in ENGINES:
        L = out["ladder"][e]
        print(e, "crossover", L["crossover_m"], "| marketplace ahead at", L["marketplace_ahead_at"], "| random ahead at", L["random_ahead_at"], "| not read", L["rungs_not_read"])
        print("   ", {m: round(L["rows"][str(m)]["marketplace_minus_random_h"]["diff"], 2) for m in RUNGS})
    for pk in PACKS:
        for e in ENGINES:
            p = out["packs"][pk][e]["pairs"]
            print(pk, e, {k.replace("marketplace_minus_", "mk-"): (round(v["diff"], 2), v["reading"]) for k, v in p.items()})


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("run", "table"))
    ap.add_argument("--procs", type=int, default=14)
    a = ap.parse_args(argv)
    cmd_run(a.procs) if a.cmd == "run" else cmd_table()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
