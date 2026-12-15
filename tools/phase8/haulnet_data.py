"""HaulNet step 1: the training data (docs/phase8/BACKEND_PLAN.md section 4.2).

    python tools/phase8/haulnet_data.py --split train [--procs 12]
    python tools/phase8/haulnet_data.py --split tune

decisions   the marketplace runs a year; at each decision with two or more candidates the teacher rolls every
            candidate a week forward (lunarsim/haulnet/expert.py). With probability EPSILON the run then takes a
            random candidate instead of the marketplace's, so that states off the marketplace's own path are seen.
jobs        four rules (marketplace, random allocation, pooled greedy, the night-blind marketplace) run a year with
            the engine's job log on; each committed job gives the features at commitment and what became of it.

Writes .cache/haulnet/{decisions,jobs}_{split}.npz and results/haulnet/data_{split}.json (the counts).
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

K = 6
EPSILON = 0.15
# (family, multiplier, share of decisions labelled): the busier the base, the more decisions a year holds
DECISION_CELLS = (("MB-3", 8, 1.0), ("MB-3", 16, 1.0), ("MB-3", 32, 1.0), ("MB-3", 64, 1.0), ("MB-3", 128, 0.5),
                  ("MB-2", 32, 1.0), ("MB-2", 96, 1.0), ("P3", 1, 1.0), ("P3", 2, 1.0), ("P3", 4, 0.6))
JOB_CELLS = (("MB-3", 1), ("MB-3", 16), ("MB-3", 64), ("MB-3", 128), ("MB-2", 32), ("P3", 1), ("P3", 4))
JOB_RULES = ("marketplace", "random", "pooled_greedy", "marketplace_no_night")
N_SEEDS = {"train": (12, 3), "tune": (4, 2)}        # (seeds per decision cell, seeds per job cell and rule)


def run_decisions(task):
    fam, m, p, seed = task
    warnings.simplefilter("ignore")
    from lunarsim import Simulation
    from lunarsim.haulnet import expert as X
    store = []
    t0 = time.time()
    mech = X.collector(store, np.random.default_rng([seed, 8]), p_label=p, epsilon=EPSILON)
    Simulation(H.scenario(fam, m), mech, seed=seed).run()
    n = len(store)
    ctx = np.zeros((n, len(store[0]["ctx"]) if n else 0))
    Xa = np.zeros((n, K, store[0]["X"].shape[1] if n else 0))
    mask = np.zeros((n, K), dtype=bool)
    y = np.zeros((n, K))
    cost0 = np.zeros(n)
    for i, d in enumerate(store):
        k = len(d["y"])
        ctx[i], Xa[i, :k], mask[i, :k], y[i, :k], cost0[i] = d["ctx"], d["X"], True, d["y"], d["cost"][0]
    return {"kind": "decisions", "fam": fam, "m": m, "seed": seed, "n": n, "seconds": round(time.time() - t0, 1),
            "ctx": ctx, "X": Xa, "mask": mask, "y": y, "cost0": cost0}


def run_jobs(task):
    fam, m, rule, seed = task
    warnings.simplefilter("ignore")
    from lunarsim import Simulation
    from lunarsim.haulnet import expert as X
    rows = []
    t0 = time.time()
    sim = Simulation(H.scenario(fam, m), X.job_recorder(rows, H.rule(rule)), seed=seed)
    sim.p8_job_log = []
    sim.run()
    out = X.join_outcomes(rows, sim.p8_job_log)
    n = len(out)
    return {"kind": "jobs", "fam": fam, "m": m, "rule": rule, "seed": seed, "n": n, "seconds": round(time.time() - t0, 1),
            "ctx": np.array([o["ctx"] for o in out]).reshape(n, -1), "x": np.array([o["x"] for o in out]).reshape(n, -1),
            "ratio": np.array([o["ratio"] for o in out]), "night": np.array([o["night"] for o in out]),
            "fault": np.array([o["fault"] for o in out])}


def _run(task):
    return run_decisions(task[1:]) if task[0] == "d" else run_jobs(task[1:])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", choices=("train", "tune"), required=True)
    ap.add_argument("--procs", type=int, default=12)
    a = ap.parse_args(argv)
    import multiprocessing as mp
    base = (H.TRAIN_SEEDS if a.split == "train" else H.TUNE_SEEDS)[0]
    nd, nj = N_SEEDS[a.split]
    tasks = [("d", fam, m, p, base + s) for fam, m, p in DECISION_CELLS for s in range(nd)]
    tasks += [("j", fam, m, r, base + 500 + s) for fam, m in JOB_CELLS for r in JOB_RULES for s in range(nj)]
    tasks.sort(key=lambda t: -(t[2] * (10 if t[0] == "d" else 1)))        # the long runs first
    print(f"{a.split}: {len(tasks)} runs, {a.procs} processes", flush=True)
    t0, dec, jobs, counts = time.time(), [], [], []
    with mp.Pool(a.procs) as pool:
        for i, r in enumerate(pool.imap_unordered(_run, tasks), 1):
            (dec if r["kind"] == "decisions" else jobs).append(r)
            counts.append({k: r[k] for k in ("kind", "fam", "m", "seed", "n", "seconds")} | ({"rule": r["rule"]} if "rule" in r else {}))
            if i % 20 == 0 or i == len(tasks):
                print(f"  {i}/{len(tasks)} runs, {time.time() - t0:.0f} s", flush=True)
    os.makedirs(H.DATA_DIR, exist_ok=True)
    os.makedirs(H.HN_DIR, exist_ok=True)
    dec = [d for d in dec if d["n"]]
    jobs = [j for j in jobs if j["n"]]
    cat = lambda rows, k: np.concatenate([r[k] for r in rows])          # noqa: E731
    tag = lambda rows, k: np.concatenate([np.full(r["n"], r[k]) for r in rows])     # noqa: E731
    np.savez_compressed(os.path.join(H.DATA_DIR, f"decisions_{a.split}.npz"),
                        **{k: cat(dec, k) for k in ("ctx", "X", "mask", "y", "cost0")},
                        fam=tag(dec, "fam"), m=tag(dec, "m"), seed=tag(dec, "seed"))
    np.savez_compressed(os.path.join(H.DATA_DIR, f"jobs_{a.split}.npz"),
                        **{k: cat(jobs, k) for k in ("ctx", "x", "ratio", "night", "fault")},
                        fam=tag(jobs, "fam"), m=tag(jobs, "m"), seed=tag(jobs, "seed"), rule=tag(jobs, "rule"))
    y = cat(dec, "y")
    mk = cat(dec, "mask")
    best = np.where(mk, y, np.inf).min(axis=1)
    summary = {"split": a.split, "written": time.strftime("%Y-%m-%d"), "seconds": round(time.time() - t0),
               "decisions": int(len(y)), "candidates_mean": float(mk.sum(axis=1).mean()),
               "share_with_a_better_candidate": float((best < -1e-6).mean()),
               "jobs": int(sum(j["n"] for j in jobs)), "night_share": float(cat(jobs, "night").mean()),
               "fault_share": float(cat(jobs, "fault").mean()), "epsilon": EPSILON, "k": K, "runs": counts}
    with open(os.path.join(H.HN_DIR, f"data_{a.split}.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=1)
    print({k: v for k, v in summary.items() if k != "runs"})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
