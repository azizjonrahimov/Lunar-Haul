"""E77: faults that can be foreseen (docs/phase10/PREREG10.md section C, written before any run of this file).

    python tools/phase10/run_e77.py calib        seeds 4001-4030: set `calib`, freeze it (results/phase10/wear_calib.json)
    python tools/phase10/run_e77.py data         seeds 4101-4250 and 4301-4330: job logs, wear and control (.cache/phase10/)
    python tools/phase10/run_e77.py fit          the risk models (tuning 4201-4250) -> results/phase10/fault_risk.json
    python tools/phase10/run_e77.py tune-sr      p* of the risk-aware safe-return arm on seeds 4201-4250
    python tools/phase10/run_e77.py sr           seeds 5001-6000, arms base, rule, blanket, risk -> results/E77_sr_runs.csv
    python tools/phase10/run_e77.py table        results/E77_wear.json (H40-H42)

Engine revision 8 throughout. The wear model: lunarsim/wear.py; its constants are wear.DEFAULTS (fixed in PREREG10 C).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
import warnings
from typing import Any, Dict, List, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
for p in (os.path.join(TOOLS, "phase8"), os.path.join(TOOLS, "moonbase")):
    sys.path.insert(0, p)
import h8common as H  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = H.ROOT
OUTDIR = os.path.join(ROOT, "results", "phase10")
CACHE = os.path.join(ROOT, ".cache", "phase10")
CALIB = os.path.join(OUTDIR, "wear_calib.json")
RISK = os.path.join(OUTDIR, "fault_risk.json")
SR_CSV = os.path.join(ROOT, "results", "E77_sr_runs.csv")
TUNE_CSV = os.path.join(CACHE, "E77_sr_tune.csv")
OUT = os.path.join(ROOT, "results", "E77_wear.json")

CELLS = (("MB-1", 1), ("MB-2", 1), ("MB-3", 1), ("MB-3", 16))
RULES = ("marketplace", "random")
S_CAL, S_TRAIN, S_TUNE, S_EVAL = range(4001, 4031), range(4101, 4201), range(4201, 4251), range(4301, 4331)
S_SR = range(5001, 6001)
WEAR = {"beta": 2.0, "f_random": 0.3}
CONTROL = {"beta": 2.0, "f_random": 1.0}
SR_PACKS = ("MB-1", "MB-2", "MB-3")
SR_ARMS = ("base", "rule", "blanket", "risk")
P_GRID = (0.005, 0.01, 0.02, 0.03, 0.05, 0.08, 0.12, 0.2)
N_BOOT, BOOT_SEED = 20000, 20261216
PROCS = max(1, (os.cpu_count() or 2) - 2)
FEATS = ("log_exposure", "log_rate", "age", "age2", "load_share")   # the class enters through exposure (its MTBF)


def scenario(fam: str, m: int, wear: Optional[dict]):
    sc = H.scenario(fam, m)                       # rev8
    return sc.with_(wear=wear) if wear is not None else sc


def frozen_calib() -> float:
    return float(json.load(open(CALIB, encoding="utf-8"))["calib"])


# ------------------------------------------------------------------------------------------------ one logged run
def run_log(task):
    fam, m, rule, seed, wear = task
    warnings.simplefilter("ignore")
    from lunarsim import Simulation
    sim = Simulation(scenario(fam, m, wear), H.rule(rule), seed=seed)
    sim.p8_job_log = []
    t0 = time.time()
    s = sim.run()
    rows = []
    for r in sim.p8_job_log:
        w = r.get("wear")
        if w is None:
            continue
        rows.append({"seed": seed, "cell": f"{fam}x{m}", "rule": rule, "fault": int(bool(r["fault"])), **w})
    drive = float(sum(v.hours_driving for v in sim.vehicles))
    return {"seed": seed, "cell": f"{fam}x{m}", "rule": rule, "faults": int(s.get("faults", 0)), "driving_h": drive,
            "seconds": round(time.time() - t0, 2)}, rows


def pool_map(fn, tasks):
    import multiprocessing as mp
    with mp.Pool(PROCS) as pool:
        return list(pool.imap_unordered(fn, tasks, chunksize=2))


# ------------------------------------------------------------------------------------------------ step 1: calibration
def rate(results) -> float:
    return sum(r[0]["faults"] for r in results) / max(1e-9, sum(r[0]["driving_h"] for r in results))


def cmd_calib() -> None:
    base = [(f, m, r, s, None) for f, m in CELLS for r in RULES for s in S_CAL]
    target = rate(pool_map(run_log, base))
    print(f"published faults: {1000 * target:.4f} per 1,000 driving hours")
    lo, hi, hist = 0.2, 5.0, []
    for it in range(14):
        c = math.sqrt(lo * hi)
        got = rate(pool_map(run_log, [(f, m, r, s, {**WEAR, "calib": c}) for f, m in CELLS for r in RULES for s in S_CAL]))
        hist.append({"calib": c, "per_1000_h": 1000 * got})
        print(f"  calib {c:.4f}: {1000 * got:.4f} per 1,000 h ({100 * (got / target - 1):+.2f} %)", flush=True)
        if abs(got / target - 1) <= 0.02:
            break
        if got > target:
            lo = c          # too many faults: longer lives
        else:
            hi = c
    os.makedirs(OUTDIR, exist_ok=True)
    doc = {"calib": c, "target_per_1000_h": 1000 * target, "got_per_1000_h": hist[-1]["per_1000_h"],
           "within": abs(hist[-1]["per_1000_h"] / (1000 * target) - 1), "seeds": [S_CAL[0], S_CAL[-1]],
           "cells": [f"{f}x{m}" for f, m in CELLS], "rules": list(RULES), "wear": WEAR, "history": hist,
           "registered": "docs/phase10/PREREG10.md section C, step 1"}
    with open(CALIB, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, indent=1)
    print(f"frozen: calib = {c:.4f}")


# ------------------------------------------------------------------------------------------------ step 2: data
def cmd_data() -> None:
    c = frozen_calib()
    os.makedirs(CACHE, exist_ok=True)
    for name, wear in (("wear", {**WEAR, "calib": c}), ("control", {**CONTROL, "calib": c})):
        for split, seeds in (("train", S_TRAIN), ("tune", S_TUNE), ("eval", S_EVAL)):
            path = os.path.join(CACHE, f"jobs_{name}_{split}.csv")
            if os.path.isfile(path):
                continue
            t0 = time.time()
            res = pool_map(run_log, [(f, m, r, s, wear) for f, m in CELLS for r in RULES for s in seeds])
            d = pd.DataFrame([row for _, rows in res for row in rows])
            d.to_csv(path, index=False)
            print(f"{name} {split}: {len(d)} jobs, {int(d['fault'].sum())} with a fault, {time.time() - t0:.0f} s", flush=True)


# ------------------------------------------------------------------------------------------------ step 3: the models
def design(d: pd.DataFrame, which: str) -> np.ndarray:
    x = {"log_exposure": np.log(np.maximum(d["exposure"].to_numpy(float), 1e-6)),
         "log_rate": np.log(np.maximum(d["wear_rate"].to_numpy(float), 1e-6)),
         "age": d["wear_age_rel"].to_numpy(float), "age2": d["wear_age_rel"].to_numpy(float) ** 2,
         "load_share": d["load_share"].to_numpy(float)}
    cols = ["log_exposure"] if which == "exposure" else list(FEATS)
    return np.column_stack([np.ones(len(d))] + [x[k] for k in cols])


def fit_logit(X, y, lam: float, iters: int = 60):
    """L2-penalised logistic regression by Newton's method (the intercept is not penalised)."""
    mu, sd = X[:, 1:].mean(0), X[:, 1:].std(0) + 1e-9
    Z = np.column_stack([X[:, :1], (X[:, 1:] - mu) / sd])
    w = np.zeros(Z.shape[1])
    w[0] = math.log(max(y.mean(), 1e-6) / max(1 - y.mean(), 1e-6))
    P = np.diag([0.0] + [lam] * (Z.shape[1] - 1))
    for _ in range(iters):
        p = 1 / (1 + np.exp(-(Z @ w)))
        g = Z.T @ (p - y) + P @ w
        Hs = (Z * (p * (1 - p))[:, None]).T @ Z + P
        step = np.linalg.solve(Hs, g)
        w -= step
        if np.max(np.abs(step)) < 1e-9:
            break
    return {"w": w.tolist(), "mu": mu.tolist(), "sd": sd.tolist(), "lam": lam}


def predict(model, X) -> np.ndarray:
    Z = np.column_stack([X[:, :1], (X[:, 1:] - np.asarray(model["mu"])) / np.asarray(model["sd"])])
    return 1 / (1 + np.exp(-(Z @ np.asarray(model["w"]))))


def auroc(p, y) -> float:
    p, y = np.asarray(p, float), np.asarray(y, int)
    pos, neg = y.sum(), len(y) - y.sum()
    if pos == 0 or neg == 0:
        return float("nan")
    r = pd.Series(p).rank().to_numpy()
    return float((r[y == 1].sum() - pos * (pos + 1) / 2) / (pos * neg))


def logloss(p, y) -> float:
    p = np.clip(p, 1e-9, 1 - 1e-9)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def load_jobs(name, split) -> pd.DataFrame:
    return pd.read_csv(os.path.join(CACHE, f"jobs_{name}_{split}.csv"))


def cmd_fit() -> None:
    out = {"registered": "docs/phase10/PREREG10.md section C, step 3", "features": list(FEATS), "models": {}}
    for name in ("wear", "control"):
        tr, tu = load_jobs(name, "train"), load_jobs(name, "tune")
        for which in ("full", "exposure"):
            best = None
            for lam in (0.01, 0.1, 1.0, 10.0, 100.0):
                m = fit_logit(design(tr, which), tr["fault"].to_numpy(float), lam)
                ll = logloss(predict(m, design(tu, which)), tu["fault"].to_numpy(float))
                if best is None or ll < best[0]:
                    best = (ll, m)
            m = best[1]
            m.update({"tune_logloss": best[0], "tune_auroc": auroc(predict(m, design(tu, which)), tu["fault"]),
                      "train_jobs": int(len(tr)), "train_faults": int(tr["fault"].sum())})
            out["models"][f"{name}_{which}"] = m
            print(f"{name} {which}: lambda {m['lam']}, tune AUROC {m['tune_auroc']:.3f}, log-loss {m['tune_logloss']:.5f}")
    os.makedirs(OUTDIR, exist_ok=True)
    with open(RISK, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1)


# ------------------------------------------------------------------------------------------------ safe return
def risk_of(sim, job, est_drive_h: float) -> float:
    """The full wear model's fault probability of a job about to start (lead vehicle), from what a dispatcher sees."""
    mdl = sim.__dict__.get("_risk_model")
    if mdl is None:
        mdl = sim._risk_model = json.load(open(RISK, encoding="utf-8"))["models"]["wear_full"]
    v = job.vehicles[0]
    cap = max(v.cls.capacity_kg, 1.0)
    share = sum(c.mass_kg for c in job.items) / len(job.vehicles) / cap
    stops, num, den = list(job.route), 0.0, 0.0
    legs = [(v.location, job.items[0].origin if job.items else v.location, 0.0)]   # the empty drive to the pick-up
    cur, kg = (job.items[0].origin if job.items else v.location), share
    for s in stops:
        legs.append((cur, s, kg))
        kg = max(0.0, kg - sum(c.mass_kg for c in job.items if c.dest == s) / len(job.vehicles) / cap)
        cur = s
    for a, b, k in legs:
        if a == b:
            continue
        d = sim.world.distance_km(a, b) if hasattr(sim.world, "distance_km") else 1.0
        num += d * sim.wear.leg_rate(a, b, k)
        den += d
    a_rate = num / den if den > 0 else sim.wear.rate(2.5, 0.0)
    f = sim.wear.features(v, sim.sc.mtbf_mult)
    row = pd.DataFrame([{"exposure": est_drive_h / max(v.cls.mtbf_h * sim.sc.mtbf_mult, 1e-9), "wear_rate": a_rate,
                         "wear_age_rel": f["wear_age_rel"], "load_share": share, "cls": v.cls.name}])
    return float(predict(mdl, design(row, "full"))[0])


def risk_safe_return(rule, p_star: float):
    import safe_return as S

    def mech(sim, waiting, free, **kw):
        log = sim.__dict__.setdefault("refusals", [])
        cand = list(waiting)
        for _ in range(len(cand) + 1):
            jobs = rule(sim, cand, free, **kw)
            bad = []
            for j in jobs:
                est = sim.safe_plan(j, sim.t)
                if est["refuse"] is None and risk_of(sim, j, est["drive_h"]) >= p_star:
                    est = sim.safe_plan(j, sim.t, repair=True)
                if est["refuse"] is not None:
                    bad.append((j, est))
            if not bad:
                return jobs
            gone = set()
            for j, est in bad:
                items = list(j.items) + list(j.backhaul)
                gone.update(id(c) for c in items)
                log.append({"t": sim.t, "why": est["refuse"], "items": [[c.id, c.mass_kg, c.priority] for c in items]})
            cand = [c for c in cand if id(c) not in gone]
        return []

    mech.__name__ = f"marketplace_safe_return_risk_{p_star}"
    for a in ("supports_team", "anticipates", "regime"):
        if hasattr(rule, a):
            setattr(mech, a, getattr(rule, a))
    return mech


def run_sr(task):
    pack, arm, seed, p_star = task
    warnings.simplefilter("ignore")
    import run_e63 as M
    import safe_return as S
    base = M.R.RULES["marketplace"]
    mech = {"base": lambda: base, "rule": lambda: S.safe_return(base), "blanket": lambda: S.safe_return(base, repair=True),
            "risk": lambda: risk_safe_return(base, p_star)}[arm]()
    from lunarsim import p8 as P8
    sc = P8.all_on(M.scenario({"exp": "E63", "pack": pack, "rule": "marketplace"})).with_(wear={**WEAR, "calib": frozen_calib()})
    t0 = time.time()
    sim = S.SafeSim(sc, mech, seed=seed)
    s = sim.run()
    o = M.outcomes(sim, s)
    return {"pack": pack, "arm": arm, "seed": seed, "p_star": p_star,
            "urgent_delay_cens_h": o.get("urgent_delay_cens_h", np.nan), "strandings": int(s.get("night_strandings", 0)),
            "fault_strandings": int(sum(1 for j in sim.job_log if j["stranded"] and j["faults"])),
            "faults": int(s.get("faults", 0)), "refused": len(getattr(sim, "refusals", [])), "seconds": round(time.time() - t0, 2)}


def cmd_tune_sr() -> None:
    tasks = [(p, a, s, 0.0) for p in SR_PACKS for a in ("base", "blanket") for s in S_TUNE]
    tasks += [(p, "risk", s, q) for p in SR_PACKS for q in P_GRID for s in S_TUNE]
    d = pd.DataFrame(pool_map(run_sr, tasks))
    os.makedirs(CACHE, exist_ok=True)
    d.to_csv(TUNE_CSV, index=False)
    cost = lambda x: x.groupby("pack")["urgent_delay_cens_h"].mean()
    base, blanket = cost(d[d.arm == "base"]), cost(d[d.arm == "blanket"])
    choice = None
    for q in P_GRID:
        r = cost(d[(d.arm == "risk") & (d.p_star == q)])
        ok = all((r[p] - base[p]) <= 0.5 * (blanket[p] - base[p]) for p in SR_PACKS)
        fs = int(d[(d.arm == "risk") & (d.p_star == q)]["fault_strandings"].sum())
        print(f"p* {q}: cost {[round(r[p] - base[p], 3) for p in SR_PACKS]} vs blanket {[round(blanket[p] - base[p], 3) for p in SR_PACKS]}, fault strandings {fs}, ok {ok}")
        if ok and choice is None:
            choice = q
    choice = choice if choice is not None else P_GRID[-1]
    doc = json.load(open(RISK, encoding="utf-8"))
    doc["p_star"] = choice
    doc["p_star_rule"] = "the smallest p* whose urgent-delay cost on seeds 4201-4250 is at most half of the blanket arm's in every pack"
    with open(RISK, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, indent=1)
    print(f"frozen: p* = {choice}")


def cmd_sr() -> None:
    p_star = json.load(open(RISK, encoding="utf-8"))["p_star"]
    done = set()
    if os.path.isfile(SR_CSV):
        d = pd.read_csv(SR_CSV)
        done = set(zip(d["pack"], d["arm"], d["seed"]))
    tasks = [(p, a, s, p_star) for p in SR_PACKS for a in SR_ARMS for s in S_SR if (p, a, s) not in done]
    print(f"E77 safe return: {len(tasks)} runs", flush=True)
    import multiprocessing as mp
    rows, t0 = [], time.time()
    with mp.Pool(PROCS) as pool:
        for i, r in enumerate(pool.imap_unordered(run_sr, tasks, chunksize=4), 1):
            rows.append(r)
            if i % 200 == 0 or i == len(tasks):
                pd.DataFrame(rows).to_csv(SR_CSV, mode="a", header=not os.path.isfile(SR_CSV), index=False)
                rows = []
                print(f"  {i}/{len(tasks)}, {time.time() - t0:.0f} s", flush=True)


# ------------------------------------------------------------------------------------------------ table
def cmd_table() -> None:
    rng = np.random.default_rng(BOOT_SEED)
    risk = json.load(open(RISK, encoding="utf-8"))
    out = {"experiment": "E77", "registered": "docs/phase10/PREREG10.md section C", "engine": "rev8",
           "calib": json.load(open(CALIB, encoding="utf-8")), "p_star": risk.get("p_star"), "risk": {}, "safe_return": {}}
    # H40, H41: AUROC on the evaluation seeds; bootstrap over seeds
    for name in ("wear", "control"):
        ev = load_jobs(name, "eval")
        y = ev["fault"].to_numpy(int)
        pf = predict(risk["models"][f"{name}_full"], design(ev, "full"))
        pe = predict(risk["models"][f"{name}_exposure"], design(ev, "exposure"))
        seeds = ev["seed"].to_numpy()
        us = np.unique(seeds)
        idx = {s: np.where(seeds == s)[0] for s in us}
        diffs, fulls = [], []
        for _ in range(2000):
            pick = np.concatenate([idx[s] for s in rng.choice(us, len(us), replace=True)])
            a, b = auroc(pf[pick], y[pick]), auroc(pe[pick], y[pick])
            diffs.append(a - b); fulls.append(a)
        out["risk"][name] = {"jobs": int(len(ev)), "faults": int(y.sum()), "auroc_full": auroc(pf, y), "auroc_exposure": auroc(pe, y),
                             "auroc_full_ci": [float(np.percentile(fulls, 2.5)), float(np.percentile(fulls, 97.5))],
                             "full_minus_exposure_ci": [float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))],
                             "brier_full": float(np.mean((pf - y) ** 2)), "brier_base_rate": float(np.mean((y.mean() - y) ** 2))}
    W, C = out["risk"]["wear"], out["risk"]["control"]
    hyp = {"H40": {"claim": "with wear, full AUROC >= 0.70 and (full minus exposure) interval above zero",
                   "auroc_full": W["auroc_full"], "diff_ci": W["full_minus_exposure_ci"],
                   "supported": bool(W["auroc_full"] >= 0.70 and W["full_minus_exposure_ci"][0] > 0)},
           "H41": {"claim": "control (f_random = 1): full AUROC below 0.60", "auroc_full": C["auroc_full"],
                   "supported": bool(C["auroc_full"] < 0.60)}}
    # H42: safe return
    if os.path.isfile(SR_CSV):
        d = pd.read_csv(SR_CSV)
        sr = {}
        for p in SR_PACKS:
            x = d[d.pack == p]
            by = {a: x[x.arm == a].set_index("seed") for a in SR_ARMS}
            cell = {a: {"fault_strandings": int(by[a]["fault_strandings"].sum()), "strandings": int(by[a]["strandings"].sum()),
                        "urgent_delay_mean_h": float(by[a]["urgent_delay_cens_h"].mean())} for a in SR_ARMS}
            for a in ("rule", "blanket", "risk"):
                common = by[a].index.intersection(by["base"].index)
                dd = (by[a].loc[common, "urgent_delay_cens_h"] - by["base"].loc[common, "urgent_delay_cens_h"]).to_numpy()
                b = rng.choice(dd, (N_BOOT, len(dd)), replace=True).mean(axis=1)
                cell[a]["cost_h"] = {"mean": float(dd.mean()), "lo": float(np.percentile(b, 2.5)), "hi": float(np.percentile(b, 97.5))}
            sr[p] = cell
        out["safe_return"] = sr
        fr = sum(sr[p]["risk"]["fault_strandings"] for p in SR_PACKS)
        fl = sum(sr[p]["rule"]["fault_strandings"] for p in SR_PACKS)
        cost_ok = {p: sr[p]["risk"]["cost_h"]["mean"] <= 0.5 * sr[p]["blanket"]["cost_h"]["mean"] for p in SR_PACKS}
        hyp["H42"] = {"claim": "risk arm leaves at most 70 % of the rule arm's fault strandings, at most half the blanket arm's cost in each pack",
                      "fault_strandings_risk": fr, "fault_strandings_rule": fl, "cost_ok": cost_ok,
                      "supported": bool(fr <= 0.7 * fl and all(cost_ok.values()))}
    out["hypotheses"] = hyp
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1)
    for k, v in hyp.items():
        print(k, "supported" if v["supported"] else "NOT supported", "-", {kk: vv for kk, vv in v.items() if kk not in ("claim", "supported")})


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python tools/phase10/run_e77.py")
    ap.add_argument("cmd", choices=["calib", "data", "fit", "tune-sr", "sr", "table"])
    a = ap.parse_args(argv)
    {"calib": cmd_calib, "data": cmd_data, "fit": cmd_fit, "tune-sr": cmd_tune_sr, "sr": cmd_sr, "table": cmd_table}[a.cmd]()
    return 0


if __name__ == "__main__":
    sys.exit(main())
