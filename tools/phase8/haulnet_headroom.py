"""HaulNet step 0, the headroom gate (docs/phase8/BACKEND_PLAN.md section 4.5; PREREG8 section 2).

    python tools/phase8/haulnet_headroom.py [--m 1,16,64,128] [--seeds 2000-2007] [--procs 12]

Before any network is trained: does the forward-looking teacher itself, used as the dispatch rule for a whole year,
beat the marketplace? Where it does not, no network that imitates it can, and the report says so.

Seeds 2000+ are the tuning seeds (never the evaluation seeds 1-30). Engine revision 8. Paired by seed.
Writes results/haulnet/headroom.json.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import warnings

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in (ROOT, os.path.join(ROOT, "tools", "moonbase"), os.path.join(ROOT, "tools", "atc"), os.path.dirname(os.path.abspath(__file__))):
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np  # noqa: E402

OUT = os.path.join(ROOT, "results", "haulnet", "headroom.json")
KEYS = ("urgent_delay_cens_h", "delay_mean_h", "delay_prio1_mean_h", "delivered_share", "night_strandings",
        "utilisation", "energy_kwh", "jobs")


def scenario(m: int):
    import run_e70 as E70
    from lunarsim import p8 as P8
    return P8.all_on(E70.scenario(m))


def summarise(sim, s):
    import run_e63 as M
    from lunarsim.haulnet import expert as X
    o = dict(s)
    o.update(M.outcomes(sim, s))
    r = {k: float(o.get(k, float("nan"))) for k in KEYS}
    r["week_cost"] = X.window_cost(sim, 0.0, sim.sc.horizon_h)       # the teacher's own measure, over the year
    return r


def run_one(task):
    m, seed, arm = task
    warnings.simplefilter("ignore")
    from lunarsim import Simulation, dispatch as D
    from lunarsim.haulnet import expert as X
    t0 = time.time()
    store = []
    if arm == "marketplace":
        mech = D.marketplace
    else:
        mech = X.collector(store, np.random.default_rng([seed, 71]), policy="expert", min_gap=1e-6)
    sim = Simulation(scenario(m), mech, seed=seed)
    s = sim.run()
    r = summarise(sim, s)
    r.update(m=m, seed=seed, arm=arm, seconds=round(time.time() - t0, 1), decisions=len(store),
             deviated=int(sum(1 for d in store if d["chosen"] != 0)),
             mean_candidates=float(np.mean([len(d["y"]) for d in store])) if store else 0.0)
    return r


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--m", default="1,16,64,128")
    ap.add_argument("--seeds", default="2000-2007")
    ap.add_argument("--procs", type=int, default=12)
    a = ap.parse_args(argv)
    import multiprocessing as mp
    lo, hi = (int(x) for x in a.seeds.split("-"))
    ms = [int(x) for x in a.m.split(",")]
    tasks = [(m, s, arm) for m in sorted(ms, reverse=True) for s in range(lo, hi + 1) for arm in ("expert", "marketplace")]
    t0 = time.time()
    with mp.Pool(a.procs) as pool:
        rows = []
        for i, r in enumerate(pool.imap_unordered(run_one, tasks), 1):
            rows.append(r)
            if r["arm"] == "expert":
                print(f"  m={r['m']:3d} seed={r['seed']} expert: {r['decisions']} decisions, {r['deviated']} changed, "
                      f"{r['seconds']} s ({time.time() - t0:.0f} s elapsed)", flush=True)
    rng = np.random.default_rng(20261213)
    out = {"written": time.strftime("%Y-%m-%d"), "seeds": [lo, hi], "engine": "rev8", "horizon_h": 168.0, "k": 6,
           "note": "expert = the rollout teacher as the dispatch rule for the whole year; paired with the marketplace by seed",
           "rungs": {}, "rows": rows}
    for m in ms:
        e = {r["seed"]: r for r in rows if r["m"] == m and r["arm"] == "expert"}
        k = {r["seed"]: r for r in rows if r["m"] == m and r["arm"] == "marketplace"}
        seeds = sorted(set(e) & set(k))
        rung = {"n": len(seeds), "decisions_mean": float(np.mean([e[s]["decisions"] for s in seeds])),
                "changed_share": float(np.sum([e[s]["deviated"] for s in seeds]) / max(1, np.sum([e[s]["decisions"] for s in seeds]))),
                "expert_seconds_mean": float(np.mean([e[s]["seconds"] for s in seeds])), "metrics": {}}
        for key in KEYS + ("week_cost",):
            d = np.array([e[s][key] - k[s][key] for s in seeds])
            d = d[np.isfinite(d)]
            bm = d[rng.integers(0, len(d), size=(20000, len(d)))].mean(axis=1) if len(d) else np.array([np.nan])
            rung["metrics"][key] = {"marketplace": float(np.nanmean([k[s][key] for s in seeds])),
                                    "expert": float(np.nanmean([e[s][key] for s in seeds])),
                                    "diff": float(d.mean()) if len(d) else None,
                                    "lo": float(np.percentile(bm, 2.5)), "hi": float(np.percentile(bm, 97.5))}
        out["rungs"][str(m)] = rung
        u, w = rung["metrics"]["urgent_delay_cens_h"], rung["metrics"]["week_cost"]
        print(f"m={m:3d}: urgent delay marketplace {u['marketplace']:.2f} h, expert {u['expert']:.2f} h, "
              f"diff {u['diff']:+.2f} [{u['lo']:+.2f}, {u['hi']:+.2f}] | cost diff {100 * w['diff'] / w['marketplace']:+.1f} % "
              f"| changed {100 * rung['changed_share']:.0f} % of {rung['decisions_mean']:.0f} decisions", flush=True)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
