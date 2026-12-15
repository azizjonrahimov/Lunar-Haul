"""E74: HaulNet-Edge against the marketplace and HaulNet v1, on seeds nothing has read (docs/phase9/PREREG9.md).

    python tools/phase9/run_e74.py run   [--procs 12]      results/E74_runs.csv
    python tools/phase9/run_e74.py table                    results/E74_edge.json

Cells, arms, outcome, bootstrap and the reading rule are those of PREREG9, written before this file was run.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "phase8"))
import h8common as H  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from lunarsim.haulnet import edge as E  # noqa: E402

CSV = os.path.join(H.ROOT, "results", "E74_runs.csv")
OUT = os.path.join(H.ROOT, "results", "E74_edge.json")
SEEDS = tuple(range(3001, 3031))
CELLS = (("MB-3", 1), ("MB-3", 16), ("MB-3", 64), ("MB-3", 128), ("MB-2", 64), ("P2", 4))
ARMS = ("marketplace", "haulnet", "edge_float", "edge_int", "edge_int_ungated")
N_BOOT, BOOT_SEED = 20000, 20261215
PRIMARY = "urgent_delay_cens_h"
METRICS = H.KEYS + ("week_cost", "owner_spread_h")
STATS = ("decisions", "with_choice", "wanted_other", "handed_back", "changed")


def cell_id(fam, m):
    return f"{fam}x{m}"


def frozen() -> str:
    got = hashlib.sha256(open(E.INT_PATH, "rb").read()).hexdigest()
    want = open(E.INT_PATH + ".sha256", encoding="utf-8").read().strip()
    if got != want:
        raise SystemExit(f"{E.INT_PATH} is not the frozen model (sha256 {got[:12]}..., stored {want[:12]}...)")
    return got


def run_one(task):
    fam, m, arm, seed = task
    warnings.simplefilter("ignore")
    from lunarsim import Simulation
    from lunarsim.haulnet.mechanism import haulnet
    t0 = time.time()
    stats = {}
    if arm == "marketplace":
        mech = H.rule("marketplace")
    elif arm == "haulnet":
        mech = haulnet(stats=stats)
    elif arm == "edge_float":
        mech = E.edge(integer=False, stats=stats)
    else:
        mech = E.edge(integer=True, gated=(arm == "edge_int"), stats=stats)
    sim = Simulation(H.scenario(fam, m), mech, seed=seed)
    s = sim.run()
    row = {"cell": cell_id(fam, m), "family": fam, "m": m, "arm": arm, "seed": seed, "seconds": round(time.time() - t0, 2)}
    row.update(H.summarise(sim, s))
    for k in STATS:
        row[k] = stats.get(k, np.nan)
    return row


def cmd_run(procs: int) -> None:
    import multiprocessing as mp
    frozen()
    done = set()
    if os.path.isfile(CSV):
        d = pd.read_csv(CSV)
        done = set(zip(d["cell"], d["arm"], d["seed"]))
    tasks = [(fam, m, arm, s) for fam, m in CELLS for arm in ARMS for s in SEEDS if (cell_id(fam, m), arm, s) not in done]
    tasks.sort(key=lambda t: -(t[1] * (1 if t[2] == "marketplace" else 3)))
    print(f"E74: {len(tasks)} runs to do, {procs} processes", flush=True)
    t0, rows = time.time(), []
    with mp.Pool(procs) as pool:
        for i, r in enumerate(pool.imap_unordered(run_one, tasks), 1):
            rows.append(r)
            if i % 50 == 0 or i == len(tasks):
                pd.DataFrame(rows).to_csv(CSV, mode="a", header=not os.path.isfile(CSV), index=False)
                rows = []
                print(f"  {i}/{len(tasks)} runs, {time.time() - t0:.0f} s", flush=True)


def _boot(x, rng):
    x = np.asarray(x, dtype=float)
    x = x[np.isfinite(x)]
    if len(x) == 0:
        return {"mean": None, "lo": None, "hi": None, "n": 0}
    if np.all(x == x[0]):
        return {"mean": float(x[0]), "lo": float(x[0]), "hi": float(x[0]), "n": int(len(x))}
    means = x[rng.integers(0, len(x), size=(N_BOOT, len(x)))].mean(axis=1)
    return {"mean": float(x.mean()), "lo": float(np.percentile(means, 2.5)), "hi": float(np.percentile(means, 97.5)), "n": int(len(x))}


def _reading(ci):
    if ci["mean"] is None:
        return "no data"
    return "sooner" if ci["hi"] < 0 else "slower" if ci["lo"] > 0 else "no difference shown"


def cmd_table() -> None:
    d = pd.read_csv(CSV)
    rng = np.random.default_rng(BOOT_SEED)
    out = {"experiment": "E74", "title": "HaulNet-Edge against the marketplace and HaulNet v1", "written": time.strftime("%Y-%m-%d"),
           "engine": "rev8", "seeds": [SEEDS[0], SEEDS[-1]], "runs": int(len(d)), "model_sha256": frozen(),
           "bootstrap": {"n": N_BOOT, "seed": BOOT_SEED, "interval": "95 % percentile, paired by seed"}, "primary_metric": PRIMARY,
           "arms": list(ARMS), "cells": {}}
    for fam, m in CELLS:
        cid = cell_id(fam, m)
        c = d[d["cell"] == cid]
        mk = c[c["arm"] == "marketplace"].set_index("seed")
        cell = {"family": fam, "m": m, "arms": {}, "minus_marketplace": {}, "choices": {}}
        by = {arm: c[c["arm"] == arm].set_index("seed") for arm in ARMS}
        for arm, a in by.items():
            cell["arms"][arm] = {k: _boot(a[k].to_numpy(), rng) for k in METRICS if k in a}
            if arm == "marketplace":
                continue
            common = a.index.intersection(mk.index)
            cell["minus_marketplace"][arm] = {}
            for k in METRICS:
                ci = _boot((a.loc[common, k] - mk.loc[common, k]).to_numpy(), rng)
                ci["reading"] = _reading(ci)
                cell["minus_marketplace"][arm][k] = ci
            wc = a["with_choice"].sum()
            cell["choices"][arm] = {"with_choice": int(wc), "changed_share": float(a["changed"].sum() / wc) if wc else None,
                                    "handed_back_share": float(a["handed_back"].sum() / wc) if wc else None,
                                    "seconds_per_year": float(a["seconds"].mean())}
        common = by["edge_int"].index.intersection(by["edge_float"].index)
        ci = _boot((by["edge_int"].loc[common, PRIMARY] - by["edge_float"].loc[common, PRIMARY]).to_numpy(), rng)
        ci["reading"] = _reading(ci)
        cell["int_minus_float"] = ci
        out["cells"][cid] = cell

    P = lambda cid, arm: out["cells"][cid]["minus_marketplace"][arm][PRIMARY]       # noqa: E731
    cells = [cell_id(*c) for c in CELLS]
    h31 = {c: P(c, "edge_int")["reading"] for c in cells}
    h32 = {c: P(c, "edge_int")["reading"] for c in ("MB-3x64", "MB-3x128")}
    h33 = {c: {"reading": out["cells"][c]["int_minus_float"]["reading"], "mean": out["cells"][c]["int_minus_float"]["mean"]} for c in cells}
    e, v = P("MB-3x128", "edge_int")["mean"], P("MB-3x128", "haulnet")["mean"]
    out["hypotheses"] = {
        "H31": {"claim": "edge_int is never shown slower than the marketplace", "readings": h31, "supported": all(r != "slower" for r in h31.values())},
        "H32": {"claim": "edge_int is sooner at MB-3 x 64 and x 128", "readings": h32, "supported": all(r == "sooner" for r in h32.values())},
        "H33": {"claim": "edge_int minus edge_float: no difference shown and within 0.25 h in every cell", "cells": h33,
                "supported": all(x["reading"] == "no difference shown" and abs(x["mean"]) <= 0.25 for x in h33.values())},
        "H34": {"claim": "at MB-3 x 128 edge_int keeps at least half of v1's gain", "edge_int_minus_marketplace_h": e, "haulnet_minus_marketplace_h": v,
                "share_of_v1_gain": (e / v) if v else None, "supported": bool(e < 0 and v < 0 and e <= 0.5 * v)}}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    for c in cells:
        row = "  ".join(f"{arm} {P(c, arm)['mean']:+.2f} [{P(c, arm)['lo']:+.2f}, {P(c, arm)['hi']:+.2f}] {P(c, arm)['reading']}" for arm in ARMS[1:])
        print(f"{c:10s} mkt {out['cells'][c]['arms']['marketplace'][PRIMARY]['mean']:.2f} h | {row}")
    print(json.dumps({k: v["supported"] for k, v in out["hypotheses"].items()}))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("run", "table"))
    ap.add_argument("--procs", type=int, default=12)
    a = ap.parse_args()
    cmd_run(a.procs) if a.cmd == "run" else cmd_table()
