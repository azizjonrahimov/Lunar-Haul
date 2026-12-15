"""E75 (marketplace against random, on seeds nothing has read) and E76 (the integer model's gap against divergence
alone). Cells, arms, seeds, outcome, bootstrap and reading rule: docs/phase10/PREREG10.md sections A and B, written
before this file was run.

    python tools/phase10/run_e75_e76.py run e75 [--procs 12]     results/E75_runs.csv
    python tools/phase10/run_e75_e76.py run e76 [--procs 12]     results/E76_runs.csv
    python tools/phase10/run_e75_e76.py table e75|e76            results/E75_marketplace_random.json, results/E76_divergence.json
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
TOOLS = os.path.dirname(HERE)
for p in (os.path.join(TOOLS, "phase8"), os.path.join(TOOLS, "moonbase")):
    sys.path.insert(0, p)
import h8common as H  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

N_BOOT, BOOT_SEED = 20000, 20261216
PRIMARY = "urgent_delay_cens_h"
FLIP_P = 0.0049          # gated picks that differ between the integer and float edge models (edge_training.json)

EXP = {
    "e75": {"seeds": tuple(range(3101, 3131)),
            "cells": (("MB-1", 1), ("MB-2", 1), ("MB-3", 1), ("MB-3", 2), ("MB-3", 4), ("MB-3", 8), ("MB-3", 16),
                      ("MB-3", 32), ("MB-3", 64), ("MB-3", 128)),
            "arms": ("marketplace", "random"), "ref": "random",
            "csv": "E75_runs.csv", "out": "E75_marketplace_random.json"},
    "e76": {"seeds": tuple(range(3201, 3231)),
            "cells": (("MB-3", 64), ("MB-3", 128), ("MB-2", 64)),
            "arms": ("edge_float", "edge_int", "edge_float_flip"), "ref": "edge_float",
            "csv": "E76_runs.csv", "out": "E76_divergence.json"},
}


def cell_id(fam, m):
    return f"{fam}x{m}"


class FlipNet:
    """The float edge model, except that each decision with a choice is changed with probability p to another pick:
    the marketplace's offer (0) becomes the network's wanted offer (or the second offer if it wanted none); any other
    pick becomes 0. Its own generator: no stream of the engine is touched."""

    def __init__(self, net, p: float, seed: int):
        self.net, self.p = net, p
        self.rng = np.random.default_rng([20261216, int(seed)])
        self.flips = 0

    def decide(self, ctx, X, gated=True):
        k, info = self.net.decide(ctx, X, gated=gated)
        if np.asarray(X).shape[0] >= 2 and self.rng.random() < self.p:
            k = (info["wanted"] if info["wanted"] != 0 else 1) if k == 0 else 0
            self.flips += 1
        return k, info


def run_one(task):
    exp, fam, m, arm, seed = task
    warnings.simplefilter("ignore")
    from lunarsim import Simulation
    from lunarsim.haulnet import edge as E
    from lunarsim.haulnet.mechanism import haulnet
    t0, stats, flip = time.time(), {}, None
    if arm in ("marketplace", "random"):
        mech = H.rule(arm)
    elif arm == "edge_float":
        mech = E.edge(integer=False, stats=stats)
    elif arm == "edge_int":
        mech = E.edge(integer=True, gated=True, stats=stats)
    elif arm == "edge_float_flip":
        flip = FlipNet(E.EdgeNet.load(), FLIP_P, seed)
        mech = haulnet(model=flip, gated=True, stats=stats)
    else:
        raise ValueError(arm)
    sim = Simulation(H.scenario(fam, m), mech, seed=seed)
    s = sim.run()
    row = {"cell": cell_id(fam, m), "family": fam, "m": m, "arm": arm, "seed": seed, "seconds": round(time.time() - t0, 2)}
    row.update(H.summarise(sim, s))
    for k in ("decisions", "with_choice", "changed", "handed_back"):
        row[k] = stats.get(k, np.nan)
    row["flips"] = flip.flips if flip else np.nan
    return row


def frozen_int() -> str:
    from lunarsim.haulnet import edge as E
    got = hashlib.sha256(open(E.INT_PATH, "rb").read()).hexdigest()
    if got != open(E.INT_PATH + ".sha256", encoding="utf-8").read().strip():
        raise SystemExit("the integer model is not the frozen one")
    return got


def cmd_run(exp: str, procs: int) -> None:
    import multiprocessing as mp
    X = EXP[exp]
    if exp == "e76":
        frozen_int()
    csv = os.path.join(H.ROOT, "results", X["csv"])
    done = set()
    if os.path.isfile(csv):
        d = pd.read_csv(csv)
        done = set(zip(d["cell"], d["arm"], d["seed"]))
    tasks = [(exp, f, m, a, s) for f, m in X["cells"] for a in X["arms"] for s in X["seeds"] if (cell_id(f, m), a, s) not in done]
    tasks.sort(key=lambda t: -t[2])   # the busiest cells first
    print(f"{exp}: {len(tasks)} runs to do, {procs} processes", flush=True)
    t0, rows = time.time(), []
    with mp.Pool(procs) as pool:
        for i, r in enumerate(pool.imap_unordered(run_one, tasks), 1):
            rows.append(r)
            if i % 20 == 0 or i == len(tasks):
                pd.DataFrame(rows).to_csv(csv, mode="a", header=not os.path.isfile(csv), index=False)
                rows = []
                print(f"  {i}/{len(tasks)} runs, {time.time() - t0:.0f} s", flush=True)


def boot(x, rng):
    x = np.asarray(x, dtype=float)
    x = x[np.isfinite(x)]
    if len(x) == 0:
        return {"mean": None, "lo": None, "hi": None, "n": 0}
    b = rng.choice(x, (N_BOOT, len(x)), replace=True).mean(axis=1)
    return {"mean": float(x.mean()), "lo": float(np.percentile(b, 2.5)), "hi": float(np.percentile(b, 97.5)), "n": int(len(x))}


def reading(ci):
    if ci["lo"] is None:
        return "no data"
    return "sooner" if ci["hi"] < 0 else "slower" if ci["lo"] > 0 else "no difference shown"


def cmd_table(exp: str) -> dict:
    X = EXP[exp]
    d = pd.read_csv(os.path.join(H.ROOT, "results", X["csv"]))
    rng = np.random.default_rng(BOOT_SEED)
    out = {"experiment": exp.upper(), "registered": f"docs/phase10/PREREG10.md section {'A' if exp == 'e75' else 'B'}",
           "engine": "rev8", "seeds": [X["seeds"][0], X["seeds"][-1]], "runs": int(len(d)),
           "summed_run_seconds": round(float(d["seconds"].sum()), 1), "reference": X["ref"], "cells": {}}
    for f, m in X["cells"]:
        c = d[d["cell"] == cell_id(f, m)]
        by = {a: c[c["arm"] == a].set_index("seed") for a in X["arms"]}
        cell = {"family": f, "m": m, "arms": {}, "minus_" + X["ref"]: {}}
        for a in X["arms"]:
            cell["arms"][a] = {k: boot(by[a][k].to_numpy(), rng) for k in (PRIMARY, "utilisation", "faults", "night_strandings") if k in by[a]}
            if exp == "e76":
                cell["arms"][a]["changed_share"] = float((by[a]["changed"] / by[a]["with_choice"]).mean()) if "changed" in by[a] else None
                if a == "edge_float_flip":
                    cell["arms"][a]["flips_per_run"] = float(by[a]["flips"].mean())
        for a in X["arms"]:
            if a == X["ref"]:
                continue
            common = by[a].index.intersection(by[X["ref"]].index)
            ci = boot((by[a].loc[common, PRIMARY] - by[X["ref"]].loc[common, PRIMARY]).to_numpy(), rng)
            ci["reading"] = reading(ci)
            cell["minus_" + X["ref"]][a] = ci
        out["cells"][cell_id(f, m)] = cell
    D = lambda cid, a: out["cells"][cid]["minus_" + X["ref"]][a]
    if exp == "e75":
        h35 = {c: D(c, "marketplace")["reading"] for c in ("MB-1x1", "MB-2x1", "MB-3x1")}
        h36 = {c: D(c, "marketplace")["reading"] for c in ("MB-3x4", "MB-3x16", "MB-3x32")}
        h37 = D("MB-3x128", "marketplace")["reading"]
        out["hypotheses"] = {
            "H35": {"claim": "at m = 1 in every pack, marketplace minus random: no difference shown", "readings": h35,
                    "supported": all(r == "no difference shown" for r in h35.values())},
            "H36": {"claim": "marketplace minus random not slower at m = 4, 16, 32", "readings": h36,
                    "supported": all(r != "slower" for r in h36.values())},
            "H37": {"claim": "marketplace minus random sooner at m = 128", "reading": h37, "supported": h37 == "sooner"}}
    else:
        f128 = D("MB-3x128", "edge_float_flip")
        h39 = {c: D(c, "edge_int") for c in ("MB-3x64", "MB-3x128", "MB-2x64")}
        out["hypotheses"] = {
            "H38": {"claim": "at MB-3 x 128 the interval of (flip minus float) reaches 0.25 h or beyond", "interval": [f128["lo"], f128["hi"]],
                    "supported": bool(f128["hi"] >= 0.25 or f128["lo"] <= -0.25)},
            "H39": {"claim": "in each cell the interval of (int minus float) contains zero",
                    "intervals": {c: [v["lo"], v["hi"]] for c, v in h39.items()},
                    "supported": all(v["lo"] <= 0 <= v["hi"] for v in h39.values())}}
    path = os.path.join(H.ROOT, "results", X["out"])
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1)
    for cid, cell in out["cells"].items():
        print(cid.ljust(10), "  ".join(f"{a} {v['mean']:+.3f} [{v['lo']:+.3f}, {v['hi']:+.3f}] {v['reading']}" for a, v in cell["minus_" + X["ref"]].items()))
    for h, v in out["hypotheses"].items():
        print(h, "supported" if v["supported"] else "NOT supported", "-", v["claim"])
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python tools/phase10/run_e75_e76.py")
    ap.add_argument("cmd", choices=["run", "table"])
    ap.add_argument("exp", choices=list(EXP))
    ap.add_argument("--procs", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    a = ap.parse_args(argv)
    if a.cmd == "run":
        cmd_run(a.exp, a.procs)
    else:
        cmd_table(a.exp)
    return 0


if __name__ == "__main__":
    sys.exit(main())
