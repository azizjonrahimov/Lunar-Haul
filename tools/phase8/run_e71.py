"""E71, the bug-impact study (Phase 8; docs/phase8/BACKEND_PLAN.md section 3).

    python tools/phase8/run_e71.py run [--seeds 1-30] [--procs 12]     results/E71_runs.csv
    python tools/phase8/run_e71.py table                               results/E71_bug_impact.json

Question: which published numbers move, and by how much, when the engine's accounting is corrected (Scenario.p8,
lunarsim/p8.py), and does any published ranking of the dispatch rules change?

Every cell (scenario x rule) is run on the same seeds under 14 engines: the published one ("rev7", Scenario.p8 = {"fixes": []}),
the corrected one ("rev8", every fix on), and each of the 12 fixes alone. Differences are paired by seed; intervals are
95 % percentile bootstrap intervals of the mean paired difference (20,000 resamples, seed 20261213).

Cells
  library   P1-default, P2-default, P3-default  x  inhouse, pooled_greedy, central_assign, marketplace
  moonbase  MB-1, MB-2, MB-3 (tools/moonbase/build_pack.py, as E63)  x  inhouse, random, pooled_greedy, batched,
            marketplace (tools/moonbase/rules.py)
  load      MB-3 with the landings x 16, 64, 128 (as E70)  x  inhouse, random, pooled_greedy, marketplace

This is a description, not a hypothesis test: no outcome was predicted before the run. The published results files are
not touched; the runs here use the same code paths with Scenario.p8 set.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
import warnings
from typing import Any, Dict, List, Tuple

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in (ROOT, os.path.join(ROOT, "tools", "moonbase"), os.path.join(ROOT, "tools", "atc")):
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

RESULTS = os.path.join(ROOT, "results")
CSV = os.path.join(RESULTS, "E71_runs.csv")
OUT = os.path.join(RESULTS, "E71_bug_impact.json")
N_BOOT, BOOT_SEED = 20000, 20261213
LIB = ("P1-default", "P2-default", "P3-default")
LIB_RULES = ("inhouse", "pooled_greedy", "central_assign", "marketplace")
MB_RULES = ("inhouse", "random", "pooled_greedy", "batched", "marketplace")
LOAD_M = (16, 64, 128)
LOAD_RULES = ("inhouse", "random", "pooled_greedy", "marketplace")
METRICS = ("delay_mean_h", "delay_prio1_mean_h", "urgent_delay_cens_h", "delivered_share", "night_strandings",
           "energy_kwh", "operator_hours", "cost_per_kg_usd", "utilisation", "km_total", "km_reposition", "jobs",
           "bundled_jobs", "backhaul_kg", "faults", "tonne_days_waiting")
HEADLINE = ("delay_mean_h", "urgent_delay_cens_h", "delivered_share", "night_strandings", "energy_kwh",
            "operator_hours", "cost_per_kg_usd")


def arms() -> List[str]:
    from lunarsim import p8 as P8
    return ["rev7", "rev8"] + list(P8.FIXES)


def cells() -> List[Tuple[str, str, str]]:
    """(group, scenario id, rule)."""
    out = [("library", s, r) for s in LIB for r in LIB_RULES]
    out += [("moonbase", f"MB-{k}", r) for k in (1, 2, 3) for r in MB_RULES]
    out += [("load", f"MB-3x{m}", r) for m in LOAD_M for r in LOAD_RULES]
    return out


def _scenario(group: str, sid: str):
    if group == "library":
        from lunarsim.config import library
        return library()[sid]
    import build_pack as B
    import run_e70 as E70
    if group == "moonbase":
        return B.build(int(sid.split("-")[1]))[0]
    return E70.scenario(int(sid.split("x")[1]))


def _mechanism(group: str, rule: str):
    if group == "library":
        from lunarsim import dispatch as D
        return D.MECHANISMS[rule]
    import rules as R
    return R.RULES[rule]


def run_one(task: Tuple[str, str, str, str, int]) -> Dict[str, Any]:
    group, sid, rule, arm, seed = task
    warnings.simplefilter("ignore")
    from lunarsim import Simulation
    import run_e63 as M
    sc = _scenario(group, sid)
    if arm == "rev8":
        sc = sc.with_(p8={"fixes": "all"})
    elif arm == "rev7":
        sc = sc.with_(p8={"fixes": []})     # the published engine (p8 unset is revision 8 since Phase 10)
    else:
        sc = sc.with_(p8={"fixes": [arm]})
    t0 = time.time()
    sim = Simulation(sc, _mechanism(group, rule), seed=seed)
    s = sim.run()
    try:
        s.update({k: v for k, v in M.outcomes(sim, s).items() if k == "urgent_delay_cens_h"})
    except Exception:           # the library scenarios have no Moon Base block
        s["urgent_delay_cens_h"] = s.get("delay_prio1_mean_h", float("nan"))
    m = sim.metrics
    row = {"group": group, "scenario": sid, "rule": rule, "arm": arm, "seed": seed, "seconds": round(time.time() - t0, 3),
           "mass_balance_kg": m.delivered_kg + m.backlog_kg + m.stranded_kg - m.ready_kg,
           "battery_ok": int(all(-1e-9 <= v.battery_wh <= v.cls.battery_wh + 1e-9 for v in sim.vehicles))}
    row.update({k: float(s.get(k, float("nan"))) for k in METRICS})
    return row


def parse_span(spec: str) -> List[int]:
    out: List[int] = []
    for part in spec.split(","):
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


def cmd_run(seeds: List[int], procs: int) -> None:
    import multiprocessing as mp
    done = set()
    if os.path.isfile(CSV):
        d = pd.read_csv(CSV)
        done = set(zip(d["group"], d["scenario"], d["rule"], d["arm"], d["seed"]))
    tasks = [(g, s, r, a, sd) for (g, s, r) in cells() for a in arms() for sd in seeds
             if (g, s, r, a, sd) not in done]
    tasks.sort(key=lambda t: -int(t[1].split("x")[1]) if "x" in t[1] else 0)     # the slow cells first
    print(f"E71: {len(tasks)} runs to do ({len(done)} stored), {procs} processes", flush=True)
    if not tasks:
        return
    t0, rows = time.time(), []
    with mp.Pool(procs) as pool:
        for i, row in enumerate(pool.imap_unordered(run_one, tasks, chunksize=4), 1):
            rows.append(row)
            if i % 2000 == 0 or i == len(tasks):
                pd.DataFrame(rows).to_csv(CSV, mode="a", header=not os.path.isfile(CSV), index=False)
                rows = []
                print(f"  {i}/{len(tasks)} runs, {time.time() - t0:.0f} s", flush=True)


def _boot(x: np.ndarray, rng: np.random.Generator) -> Dict[str, float]:
    x = x[np.isfinite(x)]
    if len(x) == 0:
        return {"mean": None, "lo": None, "hi": None, "n": 0}
    if np.all(x == x[0]):
        return {"mean": float(x[0]), "lo": float(x[0]), "hi": float(x[0]), "n": int(len(x))}
    idx = rng.integers(0, len(x), size=(N_BOOT, len(x)))
    means = x[idx].mean(axis=1)
    return {"mean": float(x.mean()), "lo": float(np.percentile(means, 2.5)), "hi": float(np.percentile(means, 97.5)),
            "n": int(len(x))}


def _excl0(ci: Dict[str, Any]) -> bool:
    return ci["mean"] is not None and (ci["lo"] > 0 or ci["hi"] < 0)


def cmd_table() -> None:
    d = pd.read_csv(CSV)
    rng = np.random.default_rng(BOOT_SEED)
    A = arms()
    fixes = A[2:]
    out: Dict[str, Any] = {
        "experiment": "E71", "title": "Bug impact: the published engine (rev7) against the corrected one (rev8)",
        "written": time.strftime("%Y-%m-%d"), "seeds": sorted(int(s) for s in d["seed"].unique()),
        "runs": int(len(d)), "bootstrap": {"n": N_BOOT, "seed": BOOT_SEED, "interval": "95 % percentile, paired by seed"},
        "arms": A, "metrics": list(METRICS), "headline_metrics": list(HEADLINE),
        "checks": {"max_abs_mass_balance_kg": float(d["mass_balance_kg"].abs().max()),
                   "battery_within_capacity_all_runs": bool(d["battery_ok"].all())},
        "cells": {}, "rankings": {}, "pairs_marketplace_minus_random": {}, "fix_summary": {}}
    piv = {m: d.pivot_table(index=["group", "scenario", "rule", "seed"], columns="arm", values=m) for m in METRICS}
    for (g, s, r) in cells():
        cell: Dict[str, Any] = {"group": g, "scenario": s, "rule": r, "rev7": {}, "rev8": {}, "rev8_minus_rev7": {},
                                "fix_minus_rev7": {}}
        for m in METRICS:
            try:
                x = piv[m].loc[(g, s, r)]
            except KeyError:
                continue
            cell["rev7"][m] = _boot(x["rev7"].to_numpy(), rng)
            cell["rev8"][m] = _boot(x["rev8"].to_numpy(), rng)
            diff = _boot((x["rev8"] - x["rev7"]).to_numpy(), rng)
            base = cell["rev7"][m]["mean"]
            diff["pct"] = (100.0 * diff["mean"] / base) if base not in (None, 0.0) and diff["mean"] is not None else None
            diff["excludes_zero"] = _excl0(diff)
            cell["rev8_minus_rev7"][m] = diff
            if m in HEADLINE:
                cell["fix_minus_rev7"][m] = {}
                for f in fixes:
                    fd = _boot((x[f] - x["rev7"]).to_numpy(), rng)
                    fd["excludes_zero"] = _excl0(fd)
                    cell["fix_minus_rev7"][m][f] = fd
        out["cells"][f"{s};{r}"] = cell
    # rankings of the rules by the delay of urgent cargo, rev7 against rev8
    for (g, s) in sorted({(g, s) for g, s, _ in cells()}):
        rules = [r for gg, ss, r in cells() if (gg, ss) == (g, s)]
        rk = {}
        for arm in ("rev7", "rev8"):
            means = {r: out["cells"][f"{s};{r}"][arm]["urgent_delay_cens_h"]["mean"] for r in rules}
            rk[arm] = sorted(rules, key=lambda r: (math.inf if means[r] is None else means[r]))
            rk[arm + "_mean_h"] = {r: means[r] for r in rk[arm]}
        rk["order_changed"] = rk["rev7"] != rk["rev8"]
        out["rankings"][s] = rk
    # the published reading: marketplace minus random allocation, paired by seed (E63, E70)
    for (g, s) in sorted({(g, s) for g, s, r in cells() if r == "random"}):
        pr = {}
        for arm in ("rev7", "rev8"):
            a = piv["urgent_delay_cens_h"].loc[(g, s, "marketplace")][arm]
            b = piv["urgent_delay_cens_h"].loc[(g, s, "random")][arm]
            ci = _boot((a - b).to_numpy(), rng)
            ci["reading"] = ("marketplace faster" if ci["hi"] < 0 else "random faster" if ci["lo"] > 0
                             else "no difference shown")
            pr[arm] = ci
        pr["reading_changed"] = pr["rev7"]["reading"] != pr["rev8"]["reading"]
        out["pairs_marketplace_minus_random"][s] = pr
    # per fix: in how many cells does it move a headline number (interval excluding zero), and the largest move
    for f in fixes:
        fs: Dict[str, Any] = {}
        for m in HEADLINE:
            moved, biggest = 0, (0.0, None)
            for k, cell in out["cells"].items():
                fd = cell["fix_minus_rev7"].get(m, {}).get(f)
                base = cell["rev7"].get(m, {}).get("mean")
                if not fd or fd["mean"] is None:
                    continue
                if fd["excludes_zero"]:
                    moved += 1
                pct = 100.0 * fd["mean"] / base if base else 0.0
                if abs(pct) > abs(biggest[0]):
                    biggest = (pct, k)
            fs[m] = {"cells_moved": moved, "largest_pct": round(biggest[0], 3), "largest_cell": biggest[1]}
        out["fix_summary"][f] = fs
    out["n_cells"] = len(out["cells"])
    out["headline"] = {
        "rankings_changed": sorted(s for s, rk in out["rankings"].items() if rk["order_changed"]),
        "readings_changed": sorted(s for s, p in out["pairs_marketplace_minus_random"].items() if p["reading_changed"]),
    }
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print(f"wrote {OUT}: {out['n_cells']} cells, {out['runs']} runs")
    print("rankings changed:", out["headline"]["rankings_changed"])
    print("marketplace-vs-random readings changed:", out["headline"]["readings_changed"])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("run", "table"))
    ap.add_argument("--seeds", default="1-30")
    ap.add_argument("--procs", type=int, default=max(1, (os.cpu_count() or 2) - 4))
    a = ap.parse_args(argv)
    if a.cmd == "run":
        cmd_run(parse_span(a.seeds), a.procs)
    else:
        cmd_table()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
