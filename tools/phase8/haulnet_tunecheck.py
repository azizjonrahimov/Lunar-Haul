"""HaulNet in closed loop on the TUNING seeds (2000-2007), against the marketplace rows of the headroom gate.

    python tools/phase8/haulnet_tunecheck.py [--m 16,64,128] [--model path] [--tag name]

Model selection only: nothing here reads an evaluation seed. Writes results/haulnet/tunecheck_<tag>.json.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import warnings

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h8common as H  # noqa: E402

import numpy as np  # noqa: E402

MODEL_PATH = [H.MODEL]


def run_one(task):
    m, seed, arm, model = task
    warnings.simplefilter("ignore")
    from lunarsim import Simulation, dispatch as D
    from lunarsim.haulnet.infer import HaulNet
    from lunarsim.haulnet.mechanism import haulnet
    t0 = time.time()
    st = {}
    mech = D.marketplace if arm == "marketplace" else haulnet(HaulNet.load(model), gated=(arm == "haulnet"), stats=st)
    sim = Simulation(H.scenario("MB-3", m), mech, seed=seed)
    r = H.summarise(sim, sim.run())
    r.update(m=m, seed=seed, arm=arm, seconds=round(time.time() - t0, 1), **st)
    return r


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--m", default="16,64,128")
    ap.add_argument("--model", default=H.MODEL)
    ap.add_argument("--tag", default="v1")
    ap.add_argument("--procs", type=int, default=14)
    a = ap.parse_args(argv)
    import multiprocessing as mp
    ms = [int(x) for x in a.m.split(",")]
    tasks = [(m, s, arm, a.model) for m in sorted(ms, reverse=True) for s in range(2000, 2008) for arm in ("marketplace", "haulnet", "haulnet_ungated")]
    with mp.Pool(a.procs) as pool:
        rows = pool.map(run_one, tasks, chunksize=1)
    rng = np.random.default_rng(7)
    out = {"model": os.path.relpath(a.model, H.ROOT), "seeds": [2000, 2007], "rungs": {}}
    for m in ms:
        g = lambda arm, k: np.array([r[k] for r in sorted((r for r in rows if r["m"] == m and r["arm"] == arm), key=lambda r: r["seed"])])   # noqa: E731
        rung = {}
        for arm in ("haulnet", "haulnet_ungated"):
            rec = {}
            for k in ("urgent_delay_cens_h", "week_cost", "delay_mean_h"):
                d = g(arm, k) - g("marketplace", k)
                bm = d[rng.integers(0, len(d), size=(20000, len(d)))].mean(axis=1)
                rec[k] = {"marketplace": float(g("marketplace", k).mean()), "diff": float(d.mean()), "lo": float(np.percentile(bm, 2.5)), "hi": float(np.percentile(bm, 97.5))}
            wc, ch = g(arm, "with_choice").sum(), g(arm, "changed").sum()
            rec["changed_share"] = float(ch / max(wc, 1))
            rec["seconds"] = float(g(arm, "seconds").mean())
            rung[arm] = rec
            u, w = rec["urgent_delay_cens_h"], rec["week_cost"]
            print(f"m={m:3d} {arm:16s} urgent {u['diff']:+.2f} h [{u['lo']:+.2f}, {u['hi']:+.2f}] of {u['marketplace']:.2f} | cost {100 * w['diff'] / w['marketplace']:+.1f} % "
                  f"[{100 * w['lo'] / w['marketplace']:+.1f}, {100 * w['hi'] / w['marketplace']:+.1f}] | changed {100 * rec['changed_share']:.0f} % | {rec['seconds']:.0f} s/run", flush=True)
        out["rungs"][str(m)] = rung
    with open(os.path.join(H.HN_DIR, f"tunecheck_{a.tag}.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
