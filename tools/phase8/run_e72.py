"""E72: HaulNet against the dispatch rules, on the evaluation seeds (paper/atc/PREREG8.md).

    python tools/phase8/run_e72.py run   [--procs 12]      results/E72_runs.csv, results/haulnet/e72_jobs.npz
    python tools/phase8/run_e72.py table                    results/E72_haulnet.json

Cells (family x landings multiplier), every run on engine revision 8, seeds 1-30, paired by seed:
  ladder       MB-3 x 1, 16, 64, 128     the family and rungs the network was trained on (different seeds)
  out of family  MB-2 x 64 (trained on x32 and x96 of this family, not x64), P2 x 4 (a family never trained on)

Arms: random, inhouse, pooled_greedy, batched, marketplace (tools/moonbase/rules.py), haulnet (gated, the rule we
propose), haulnet_ungated (the network always followed), and on seeds 1-8 of two rungs the teacher itself (expert),
which is far too slow to use and shows how much there was to gain.

The heads (time band, night risk, fault risk) are scored on evaluation-seed jobs of four rules (marketplace, random,
pooled greedy, night-blind marketplace), because the marketplace alone almost never strands a rover.

Statistics: mean and 95 % percentile bootstrap interval (20,000 resamples, seed 20261214) of each arm and of each
paired difference from the marketplace. Outcomes of H26-H30 are read from these by the rules written in PREREG8
before this file was run.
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
import pandas as pd  # noqa: E402

CSV = os.path.join(H.ROOT, "results", "E72_runs.csv")
OUT = os.path.join(H.ROOT, "results", "E72_haulnet.json")
JOBS = os.path.join(H.HN_DIR, "e72_jobs.npz")
LADDER = (("MB-3", 1), ("MB-3", 16), ("MB-3", 64), ("MB-3", 128))
OOF = (("MB-2", 64), ("P2", 4))
ARMS = ("random", "inhouse", "pooled_greedy", "batched", "marketplace", "haulnet", "haulnet_ungated")
EXPERT_CELLS = (("MB-3", 64), ("MB-3", 128))
EXPERT_SEEDS = tuple(range(1, 9))
JOB_RULES = ("marketplace", "random", "pooled_greedy", "marketplace_no_night")
JOB_CELLS = (("MB-3", 16), ("MB-3", 64), ("MB-3", 128), ("MB-2", 64), ("P2", 4))
JOB_SEEDS = tuple(range(1, 7))
N_BOOT, BOOT_SEED = 20000, 20261214
PRIMARY = "urgent_delay_cens_h"
METRICS = H.KEYS + ("week_cost", "owner_spread_h")


def cell_id(fam, m):
    return f"{fam}x{m}"


def run_one(task):
    kind, fam, m, arm, seed = task
    warnings.simplefilter("ignore")
    from lunarsim import Simulation
    from lunarsim.haulnet import expert as X
    t0 = time.time()
    sc = H.scenario(fam, m)
    if kind == "jobs":
        rows = []
        sim = Simulation(sc, X.job_recorder(rows, H.rule(arm)), seed=seed)
        sim.p8_job_log = []
        sim.run()
        out = X.join_outcomes(rows, sim.p8_job_log)
        n = len(out)
        return {"kind": "jobs", "cell": cell_id(fam, m), "arm": arm, "seed": seed, "n": n,
                "ctx": np.array([o["ctx"] for o in out]).reshape(n, -1), "x": np.array([o["x"] for o in out]).reshape(n, -1),
                "ratio": np.array([o["ratio"] for o in out]), "night": np.array([o["night"] for o in out]),
                "fault": np.array([o["fault"] for o in out])}
    stats = {}
    if arm in ("haulnet", "haulnet_ungated"):
        from lunarsim.haulnet.mechanism import haulnet
        mech = haulnet(gated=(arm == "haulnet"), stats=stats)
    elif arm == "expert":
        mech = X.collector([], np.random.default_rng([seed, 72]), policy="expert", min_gap=1e-6)
    else:
        mech = H.rule(arm)
    sim = Simulation(sc, mech, seed=seed)
    s = sim.run()
    row = {"kind": "run", "cell": cell_id(fam, m), "family": fam, "m": m, "arm": arm, "seed": seed,
           "seconds": round(time.time() - t0, 2)}
    row.update(H.summarise(sim, s))
    for k in ("decisions", "with_choice", "wanted_other", "handed_back", "changed"):
        row[k] = stats.get(k, np.nan)
    return row


def cmd_run(procs: int) -> None:
    import multiprocessing as mp
    done = set()
    if os.path.isfile(CSV):
        d = pd.read_csv(CSV)
        done = set(zip(d["cell"], d["arm"], d["seed"]))
    tasks = [("run", fam, m, arm, s) for fam, m in LADDER + OOF for arm in ARMS for s in H.EVAL_SEEDS
             if (cell_id(fam, m), arm, s) not in done]
    tasks += [("run", fam, m, "expert", s) for fam, m in EXPERT_CELLS for s in EXPERT_SEEDS
              if (cell_id(fam, m), "expert", s) not in done]
    jobs_todo = not os.path.isfile(JOBS)
    if jobs_todo:
        tasks += [("jobs", fam, m, r, s) for fam, m in JOB_CELLS for r in JOB_RULES for s in JOB_SEEDS]
    tasks.sort(key=lambda t: -(t[2] * (40 if t[3] == "expert" else 3 if t[3].startswith("haulnet") else 1)))
    print(f"E72: {len(tasks)} runs to do, {procs} processes", flush=True)
    if not tasks:
        return
    t0, rows, jobs = time.time(), [], []
    with mp.Pool(procs) as pool:
        for i, r in enumerate(pool.imap_unordered(run_one, tasks), 1):
            if r["kind"] == "jobs":
                jobs.append(r)
            else:
                r.pop("kind")
                rows.append(r)
            if (i % 100 == 0 or i == len(tasks)) and rows:
                pd.DataFrame(rows).to_csv(CSV, mode="a", header=not os.path.isfile(CSV), index=False)
                rows = []
            if i % 100 == 0 or i == len(tasks):
                print(f"  {i}/{len(tasks)} runs, {time.time() - t0:.0f} s", flush=True)
    if jobs_todo and jobs:
        jobs = [j for j in jobs if j["n"]]
        cat = lambda k: np.concatenate([j[k] for j in jobs])            # noqa: E731
        tag = lambda k: np.concatenate([np.full(j["n"], j[k]) for j in jobs])       # noqa: E731
        np.savez_compressed(JOBS, **{k: cat(k) for k in ("ctx", "x", "ratio", "night", "fault")},
                            cell=tag("cell"), rule=tag("arm"), seed=tag("seed"))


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
    """lower / higher / no difference shown, for a paired difference (arm minus marketplace)."""
    if ci["mean"] is None:
        return "no data"
    return "lower" if ci["hi"] < 0 else "higher" if ci["lo"] > 0 else "no difference shown"


def heads_report():
    from lunarsim.haulnet.infer import HaulNet, member_forward
    import haulnet_train as HT
    j = dict(np.load(JOBS, allow_pickle=False))
    net = HaulNet.load(H.MODEL)
    n = len(j["ratio"])
    eta, logit = np.zeros((n, 3)), np.zeros((n, 2))
    for i in range(n):
        outs = [member_forward(p, net.heads, j["ctx"][i], j["x"][i][None, :]) for p in net.members]
        eta[i] = np.sort(np.mean([o["eta"][0] for o in outs], axis=0))
        logit[i] = np.mean([o["risk_logit"][0] for o in outs], axis=0)
    out = {"jobs": int(n), "rules": list(JOB_RULES), "seeds": list(JOB_SEEDS), "cells": [cell_id(*c) for c in JOB_CELLS]}
    for i, name in enumerate(("night", "fault")):
        y = j[name]
        p = 1 / (1 + np.exp(-(net.risk_a[i] * logit[:, i] + net.risk_b[i])))
        raw = 1 / (1 + np.exp(-logit[:, i]))
        e, rel = HT.ece(p, y)
        out[name] = {"base_rate": float(y.mean()), "positives": int(y.sum()), "auroc": HT.auroc(p, y),
                     "brier": float(((p - y) ** 2).mean()), "brier_of_base_rate": float(((y.mean() - y) ** 2).mean()),
                     "ece": e, "ece_uncalibrated": HT.ece(raw, y)[0], "reliability": rel}
    lr = np.log(np.maximum(j["ratio"], 1e-6))
    lo, hi = eta[:, 0] - net.eta_widen, eta[:, 2] + net.eta_widen
    out["eta"] = {"coverage": float(((lr >= lo) & (lr <= hi)).mean()), "target": 0.8,
                  "median_abs_error_log": float(np.median(np.abs(lr - eta[:, 1]))),
                  "mean_band_width_ratio": float(np.mean(np.exp(hi) / np.exp(lo))),
                  "share_longer_than_plan": float((j["ratio"] > 1.0001).mean())}
    out["eta"]["by_rule"] = {r: float((((lr >= lo) & (lr <= hi))[j["rule"] == r]).mean()) for r in JOB_RULES if (j["rule"] == r).any()}
    return out


def cmd_table() -> None:
    d = pd.read_csv(CSV)
    rng = np.random.default_rng(BOOT_SEED)
    out = {"experiment": "E72", "title": "HaulNet against the dispatch rules", "written": time.strftime("%Y-%m-%d"),
           "engine": "rev8", "seeds": [int(min(H.EVAL_SEEDS)), int(max(H.EVAL_SEEDS))], "runs": int(len(d)),
           "bootstrap": {"n": N_BOOT, "seed": BOOT_SEED, "interval": "95 % percentile, paired by seed"},
           "primary_metric": PRIMARY, "arms": list(ARMS) + ["expert"], "ladder": [cell_id(*c) for c in LADDER],
           "out_of_family": [cell_id(*c) for c in OOF], "cells": {}}
    for fam, m in LADDER + OOF:
        cid = cell_id(fam, m)
        c = d[d["cell"] == cid]
        cell = {"family": fam, "m": m, "arms": {}, "minus_marketplace": {}, "gate": {}}
        mk = c[c["arm"] == "marketplace"].set_index("seed")
        for arm in list(ARMS) + ["expert"]:
            a = c[c["arm"] == arm].set_index("seed")
            if a.empty:
                continue
            cell["arms"][arm] = {k: _boot(a[k].to_numpy(), rng) for k in METRICS if k in a}
            if arm != "marketplace":
                common = a.index.intersection(mk.index)
                cell["minus_marketplace"][arm] = {}
                for k in METRICS:
                    ci = _boot((a.loc[common, k] - mk.loc[common, k]).to_numpy(), rng)
                    ci["reading"] = _reading(ci)
                    cell["minus_marketplace"][arm][k] = ci
            if arm.startswith("haulnet"):
                wc, ch, hb, wo = (a[k].sum() for k in ("with_choice", "changed", "handed_back", "wanted_other"))
                cell["gate"][arm] = {"decisions_with_a_choice_per_year": float(a["with_choice"].mean()),
                                     "changed_share": float(ch / wc) if wc else 0.0,
                                     "handed_back_share_of_wishes": float(hb / wo) if wo else 0.0,
                                     "wanted_other_share": float(wo / wc) if wc else 0.0}
        out["cells"][cid] = cell
    if os.path.isfile(JOBS) and os.path.isfile(H.MODEL):
        out["heads"] = heads_report()

    # ---- the pre-registered readings (PREREG8 section 5)
    def diff(cid, arm, k=PRIMARY):
        return out["cells"][cid]["minus_marketplace"][arm][k]
    hyp = {}
    d1 = diff("MB-3x1", "haulnet")
    hyp["H26"] = {"claim": "At NASA's landing rate the gated network shows no difference from the marketplace (urgent delay).",
                  "supported": d1["reading"] == "no difference shown", "evidence": d1}
    pre = json.load(open(os.path.join(H.HN_DIR, "prereg8_rungs.json")))["h27_rungs"] if os.path.isfile(os.path.join(H.HN_DIR, "prereg8_rungs.json")) else []
    ev = {r: diff(r, "haulnet") for r in pre}
    hyp["H27"] = {"claim": "At the rungs named before the run, the gated network delivers urgent cargo sooner than the marketplace.",
                  "rungs": pre, "supported": bool(pre) and all(e["reading"] == "lower" for e in ev.values()),
                  "supported_at": [r for r, e in ev.items() if e["reading"] == "lower"], "evidence": ev}
    if "heads" in out:
        h = out["heads"]
        ok = h["night"]["ece"] <= 0.05 and h["fault"]["ece"] <= 0.05 and 0.70 <= h["eta"]["coverage"] <= 0.90
        hyp["H28"] = {"claim": "The risk estimates are calibrated (expected calibration error at most 0.05 each) and the time band holds 70 to 90 % of jobs.",
                      "supported": bool(ok), "evidence": {"night_ece": h["night"]["ece"], "fault_ece": h["fault"]["ece"], "band_coverage": h["eta"]["coverage"]}}
    ev = {cell_id(*c): diff(cell_id(*c), "haulnet") for c in LADDER}
    hyp["H29"] = {"claim": "With the gate, the network is at no rung shown to be slower than the marketplace.",
                  "supported": all(e["reading"] != "higher" for e in ev.values()), "evidence": ev}
    ev = {cell_id(*c): diff(cell_id(*c), "haulnet") for c in OOF}
    hyp["H30"] = {"claim": "Away from its training (another load, another base), the gated network is not shown to be slower than the marketplace.",
                  "supported": all(e["reading"] != "higher" for e in ev.values()), "evidence": ev}
    out["hypotheses"] = hyp
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print("wrote", OUT)
    for cid, cell in out["cells"].items():
        mk = cell["arms"]["marketplace"][PRIMARY]["mean"]
        line = f"  {cid:10s} marketplace {mk:6.2f} h |"
        for arm in ("haulnet", "haulnet_ungated", "random", "expert"):
            if arm in cell["minus_marketplace"]:
                e = cell["minus_marketplace"][arm][PRIMARY]
                line += f" {arm} {e['mean']:+.2f} [{e['lo']:+.2f},{e['hi']:+.2f}]"
        g = cell["gate"].get("haulnet", {})
        print(line + f" | changed {100 * g.get('changed_share', 0):.0f} %, handed back {100 * g.get('handed_back_share_of_wishes', 0):.0f} % of wishes")
    for k, v in hyp.items():
        print(f"  {k}: {'supported' if v['supported'] else 'NOT supported'} - {v['claim']}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("run", "table"))
    ap.add_argument("--procs", type=int, default=12)
    a = ap.parse_args(argv)
    cmd_run(a.procs) if a.cmd == "run" else cmd_table()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
