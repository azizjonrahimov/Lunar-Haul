"""HaulNet step 2: train, calibrate, set the gate, export (docs/phase8/BACKEND_PLAN.md sections 4.3-4.4).

    python tools/phase8/haulnet_train.py [--members 4] [--epochs 60]

Reads .cache/haulnet/{decisions,jobs}_{train,tune}.npz (haulnet_data.py). Trains the ensemble on the training seeds;
on the tuning seeds it (1) fits the risk heads' calibration (a, b of sigmoid(a x logit + b), by maximum likelihood),
(2) widens the time band until it holds 80 % of the tuning jobs (split-conformal), (3) chooses the gate's margin, and
(4) measures everything it reports. No evaluation seed (1-30) is read here.

Writes results/haulnet/haulnet-v1.json (the model, with check vectors) and results/haulnet/training.json (curves,
tuning-set measures, the ablation without attention).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h8common as H  # noqa: E402

import numpy as np  # noqa: E402
import torch  # noqa: E402

from lunarsim.haulnet import features as F  # noqa: E402
from lunarsim.haulnet import infer as I  # noqa: E402
from lunarsim.haulnet import train as T  # noqa: E402

GATE_Z = 1.0
MARGINS = (0.0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.6, 0.8, 1.0)


def load(split):
    d = dict(np.load(os.path.join(H.DATA_DIR, f"decisions_{split}.npz"), allow_pickle=False))
    j = dict(np.load(os.path.join(H.DATA_DIR, f"jobs_{split}.npz"), allow_pickle=False))
    return d, j


def auroc(p, y):
    y = y.astype(bool)
    if y.all() or not y.any():
        return None
    order = np.argsort(p, kind="mergesort")
    ranks = np.empty(len(p))
    ranks[order] = np.arange(1, len(p) + 1)
    for v in np.unique(p):                  # mean ranks for ties
        m = p == v
        if m.sum() > 1:
            ranks[m] = ranks[m].mean()
    n1, n0 = y.sum(), (~y).sum()
    return float((ranks[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def ece(p, y, bins=10):
    edges = np.quantile(p, np.linspace(0, 1, bins + 1))
    edges[-1] += 1e-12
    tot, rows = 0.0, []
    for a, b in zip(edges[:-1], edges[1:]):
        m = (p >= a) & (p < b)
        if m.sum():
            tot += m.sum() / len(p) * abs(p[m].mean() - y[m].mean())
            rows.append({"n": int(m.sum()), "predicted": float(p[m].mean()), "observed": float(y[m].mean())})
    return float(tot), rows


def platt(logit, y, iters=400):
    """a, b of sigmoid(a logit + b) by maximum likelihood (gradient descent with a line of fixed steps is enough
    for two numbers)."""
    a = torch.tensor(1.0, requires_grad=True, dtype=torch.float64)
    b = torch.tensor(0.0, requires_grad=True, dtype=torch.float64)
    x, t = torch.as_tensor(logit, dtype=torch.float64), torch.as_tensor(y, dtype=torch.float64)
    opt = torch.optim.LBFGS([a, b], lr=0.5, max_iter=iters, line_search_fn="strong_wolfe")

    def closure():
        opt.zero_grad()
        loss = torch.nn.functional.binary_cross_entropy_with_logits(a * x + b, t)
        loss.backward()
        return loss
    opt.step(closure)
    return float(a.detach()), float(b.detach())


def ensemble_outputs(model: I.HaulNet, dec, jobs):
    """Raw ensemble outputs on a split (numpy inference, the code that ships)."""
    n = len(dec["y"])
    rel_mean = np.full(dec["y"].shape, np.nan)
    rel_std = np.full(dec["y"].shape, np.nan)
    agree = np.zeros(dec["y"].shape, dtype=bool)
    for i in range(n):
        k = int(dec["mask"][i].sum())
        out = model.forward(dec["ctx"][i], dec["X"][i, :k])
        rel = out["adv_members"] - out["adv_members"][:, :1]
        rel_mean[i, :k], rel_std[i, :k], agree[i, :k] = rel.mean(axis=0), rel.std(axis=0), np.all(rel < 0, axis=0)
    eta = np.zeros((len(jobs["ratio"]), 3))
    logit = np.zeros((len(jobs["ratio"]), 2))
    for i in range(len(jobs["ratio"])):
        outs = [I.member_forward(p, model.heads, jobs["ctx"][i], jobs["x"][i][None, :]) for p in model.members]
        eta[i] = np.sort(np.mean([o["eta"][0] for o in outs], axis=0))
        logit[i] = np.mean([o["risk_logit"][0] for o in outs], axis=0)
    return rel_mean, rel_std, agree, eta, logit


def policy_value(dec, rel_mean, rel_std, agree, z, margin, gated=True, need_agree=True):
    """Mean label (teacher's cost change against the marketplace) of the offer the rule would take, per decision."""
    y, mask = dec["y"], dec["mask"]
    rm = np.where(mask, rel_mean, np.inf)
    k = rm.argmin(axis=1)
    idx = np.arange(len(y))
    if gated:
        sure = (rel_mean[idx, k] + z * rel_std[idx, k] < -margin) & (k != 0)
        if need_agree:
            sure &= agree[idx, k]
        k = np.where(sure, k, 0)
    chosen = y[idx, k]
    changed = k != 0
    return {"mean_change": float(chosen.mean()), "changed_share": float(changed.mean()),
            "harmful_share_of_changed": float((chosen[changed] > 1e-9).mean()) if changed.any() else 0.0,
            "helpful_share_of_changed": float((chosen[changed] < -1e-9).mean()) if changed.any() else 0.0}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--members", type=int, default=4)
    ap.add_argument("--epochs", type=int, default=30)
    ap.add_argument("--batch", type=int, default=512)
    a = ap.parse_args(argv)
    torch.set_num_threads(max(1, (os.cpu_count() or 4) - 2))
    t0 = time.time()
    dec, jobs = load("train")
    vdec, vjobs = load("tune")
    nz = np.abs(dec["y"][dec["mask"] & (np.abs(dec["y"]) > 1e-9)])
    scale = float(np.median(nz)) if len(nz) else 1.0
    print(f"train: {len(dec['y'])} decisions, {len(jobs['ratio'])} jobs | tune: {len(vdec['y'])} decisions, "
          f"{len(vjobs['ratio'])} jobs | label scale {scale:.2f}", flush=True)

    logs, members = [], []
    for m in range(a.members):
        log = []
        net = T.train_member(dec, jobs, vdec, vjobs, scale, seed=8100 + m, epochs=a.epochs, batch=a.batch, log=log)
        members.append(T.export_member(net))
        logs.append(log)
        print(f"  member {m}: best val {min(e['val']['total'] for e in log):.4f} ({time.time() - t0:.0f} s)", flush=True)
    solo_log = []
    solo = T.train_member(dec, jobs, vdec, vjobs, scale, seed=8100, epochs=a.epochs, batch=a.batch, log=solo_log, rank_arch="solo")

    doc = {"format": I.FORMAT, "version": I.VERSION, "name": "haulnet-v1", "written": time.strftime("%Y-%m-%d"),
           "arch": {"d": 48, "heads": 4, "hidden": 64, "members": a.members, "k_max": 6,
                    "params_per_member": int(sum(np.asarray(v).size for v in members[0].values()))},
           "features": {"offer": list(F.OFFER_FEATURES), "context": list(F.CONTEXT_FEATURES)},
           "label": {"what": "teacher's priority-weighted waiting hours over the next 168 h, this offer minus the marketplace's pick",
                     "scale": scale, "compress": "z = sign(y) log(1 + |y| / scale)", "horizon_h": 168.0,
                     "priority_weights": {"1": 5.0, "2": 1.0, "3": 0.1}},
           "members": members, "calibration": {}, "gate": {"z": GATE_Z, "margin": 0.0, "agree": True}}
    model = I.HaulNet(doc)
    rel_mean, rel_std, agree, eta, logit = ensemble_outputs(model, vdec, vjobs)

    # --- risk calibration and the time band, on the tuning jobs
    y_r = np.stack([vjobs["night"], vjobs["fault"]], axis=1)
    cal, risk_report = {"risk_a": [], "risk_b": []}, {}
    for i, name in enumerate(("night", "fault")):
        raw = 1 / (1 + np.exp(-logit[:, i]))
        if 0 < y_r[:, i].sum() < len(y_r):
            aa, bb = platt(logit[:, i], y_r[:, i])
        else:
            aa, bb = 1.0, 0.0
        p = 1 / (1 + np.exp(-(aa * logit[:, i] + bb)))
        e0, _ = ece(raw, y_r[:, i])
        e1, rel = ece(p, y_r[:, i])
        cal["risk_a"].append(aa)
        cal["risk_b"].append(bb)
        risk_report[name] = {"base_rate": float(y_r[:, i].mean()), "auroc": auroc(p, y_r[:, i]),
                             "brier_before": float(((raw - y_r[:, i]) ** 2).mean()), "brier_after": float(((p - y_r[:, i]) ** 2).mean()),
                             "ece_before": e0, "ece_after": e1, "reliability": rel, "n": int(len(p)), "positives": int(y_r[:, i].sum())}
    lr = np.log(np.maximum(vjobs["ratio"], 1e-6))
    cover0 = float(((lr >= eta[:, 0]) & (lr <= eta[:, 2])).mean())
    score = np.maximum(eta[:, 0] - lr, lr - eta[:, 2])                 # conformal score of a two-sided band
    widen = float(max(0.0, np.quantile(score, min(1.0, 0.8 * (1 + 1 / len(score))))))
    cover1 = float(((lr >= eta[:, 0] - widen) & (lr <= eta[:, 2] + widen)).mean())
    cal["eta_widen"] = widen
    doc["calibration"] = cal

    # --- the gate: the margin with the lowest mean cost change on the tuning decisions
    sweep = [dict(margin=m, **policy_value(vdec, rel_mean, rel_std, agree, GATE_Z, m)) for m in MARGINS]
    best = min(sweep, key=lambda r: (r["mean_change"], r["margin"]))
    doc["gate"] = {"z": GATE_Z, "margin": best["margin"], "agree": True}
    ungated = policy_value(vdec, rel_mean, rel_std, agree, 0.0, 0.0, gated=False)
    expert = float(np.where(vdec["mask"], vdec["y"], np.inf).min(axis=1).mean())
    rm = np.where(vdec["mask"], rel_mean, np.inf)
    top1 = float((rm.argmin(axis=1) == np.where(vdec["mask"], vdec["y"], np.inf).argmin(axis=1)).mean())

    # --- ablation: the rank tower without sight of the other offers (torch, same tuning decisions)
    with torch.no_grad():
        Tn = lambda x, dt=torch.float32: torch.as_tensor(x, dtype=dt)        # noqa: E731
        adv = solo.rank(Tn(vdec["ctx"]), Tn(vdec["X"]), Tn(vdec["mask"], torch.bool)).numpy()
        one = T.Net(vdec["X"].shape[2], vdec["ctx"].shape[1])
        one.load_state_dict({k.replace(".w", ".weight").replace(".b", ".bias").replace(".g", ".weight"): torch.as_tensor(np.asarray(v), dtype=torch.float32)
                             for k, v in members[0].items()})
        adv_full = one.rank(Tn(vdec["ctx"]), Tn(vdec["X"]), Tn(vdec["mask"], torch.bool)).numpy()

    def one_member_value(advm):
        rel = np.where(vdec["mask"], advm - advm[:, :1], np.inf)
        k = rel.argmin(axis=1)
        return float(vdec["y"][np.arange(len(k)), k].mean())
    ablation = {"attention_member_0": one_member_value(adv_full), "no_attention_member": one_member_value(adv),
                "note": "mean teacher cost change of the offer one ungated member would take, tuning decisions"}

    # --- check vectors: inputs with the outputs every copy of the forward pass must reproduce
    model = I.HaulNet(doc)
    checks = []
    for i in np.linspace(0, len(vdec["y"]) - 1, 4).astype(int):
        k = int(vdec["mask"][i].sum())
        ctx, X = vdec["ctx"][i], vdec["X"][i, :k]
        out = model.forward(ctx, X)
        pick, info = model.decide(ctx, X)
        checks.append({"ctx": ctx.tolist(), "X": X.tolist(), "adv_mean": out["adv_mean"].tolist(), "adv_std": out["adv_std"].tolist(),
                       "eta": out["eta"].tolist(), "risk": out["risk"].tolist(), "pick": int(pick), "wanted": int(info["wanted"]),
                       "handed_back": bool(info["handed_back"])})
    doc["check"] = checks
    doc["params"] = model.n_params
    os.makedirs(H.HN_DIR, exist_ok=True)
    with open(H.MODEL, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, separators=(",", ":"))

    report = {"written": time.strftime("%Y-%m-%d"), "seconds": round(time.time() - t0), "params": model.n_params,
              "params_per_member": doc["arch"]["params_per_member"], "members": a.members, "epochs": a.epochs, "batch": a.batch,
              "data": {"train_decisions": int(len(dec["y"])), "train_jobs": int(len(jobs["ratio"])),
                       "tune_decisions": int(len(vdec["y"])), "tune_jobs": int(len(vjobs["ratio"])), "label_scale": scale,
                       "share_with_a_better_candidate_tune": float((np.where(vdec["mask"], vdec["y"], np.inf).min(axis=1) < -1e-6).mean())},
              "curves": logs, "curves_no_attention": solo_log,
              "tuning": {"top1_agreement_with_teacher": top1, "teacher_mean_change": expert, "marketplace_mean_change": 0.0,
                         "ungated": ungated, "gate_sweep": sweep, "gate_chosen": doc["gate"], "gated": best,
                         "risk": risk_report, "eta": {"coverage_before": cover0, "coverage_after": cover1, "widen_log": widen,
                                                      "target": 0.8, "median_ratio": float(np.exp(np.median(lr)))},
                         "ablation": ablation},
              "model_bytes": os.path.getsize(H.MODEL)}
    with open(os.path.join(H.HN_DIR, "training.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=1)
    print(json.dumps({k: v for k, v in report["tuning"].items() if k not in ("gate_sweep", "risk")}, indent=1))
    for name, r in risk_report.items():
        print(name, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k != "reliability"})
    print("wrote", H.MODEL, f"({report['model_bytes'] / 1e6:.2f} MB, {model.n_params} parameters, {report['seconds']} s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
