"""HaulNet-Edge: train, calibrate, set the gate, turn into integers, export (docs/phase9/BACKEND_PLAN.md).

    python tools/phase9/edge_train.py [--members 4] [--epochs 30]

Reads the Phase 8 training arrays (.cache/haulnet/{decisions,jobs}_{train,tune}.npz, made by
tools/phase8/haulnet_data.py: training seeds 1000-1999, tuning seeds 2000-2999). No evaluation seed is read here.

Order matters: the float members are trained; the integer model is made from them (activation scales read from
training decisions); and then the risk calibration, the time band and the gate's margin are fitted ON THE INTEGER
MODEL's outputs on the tuning seeds, because the integer model is the one that ships.

Writes results/haulnet/haulnet-edge-v1.json (floats), haulnet-edge-v1.int.json (integers, with check vectors) and
results/haulnet/edge_training.json (curves, tuning measures, float against integer, v1 on the same tuning decisions).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "phase8"))
import h8common as H  # noqa: E402
import haulnet_train as P8  # noqa: E402  (auroc, ece, platt, policy_value, load)

import numpy as np  # noqa: E402
import torch  # noqa: E402

from lunarsim.haulnet import edge as E  # noqa: E402
from lunarsim.haulnet import edge_train as ET  # noqa: E402
from lunarsim.haulnet import features as F  # noqa: E402
from lunarsim.haulnet import infer as I  # noqa: E402

GATE_Z = 1.0


def outputs(model, dec, jobs):
    """rel_mean, rel_std, agree on the decisions; eta (sorted, not widened) and raw risk logits on the jobs."""
    y = dec["y"]
    rel_mean, rel_std, agree = np.full(y.shape, np.nan), np.full(y.shape, np.nan), np.zeros(y.shape, dtype=bool)
    for i in range(len(y)):
        k = int(dec["mask"][i].sum())
        adv = model.forward(dec["ctx"][i], dec["X"][i, :k])["adv_members"]
        rel = adv - adv[:, :1]
        rel_mean[i, :k], rel_std[i, :k], agree[i, :k] = rel.mean(axis=0), rel.std(axis=0), np.all(rel < 0, axis=0)
    n = len(jobs["ratio"])
    eta, logit = np.zeros((n, 3)), np.zeros((n, 2))
    is_int = isinstance(model, E.EdgeInt)
    for i in range(n):
        if is_int:                                  # the integer model's own means, before calibration
            c, x = E.quantise_inputs(jobs["ctx"][i]), E.quantise_inputs(jobs["x"][i][None, :])
            o = np.sum([model.member(p, c, x)[1] for p in model.members], axis=0)[0]
            M = len(model.members)
            o = np.where(o >= 0, (o + M // 2) // M, -((-o + M // 2) // M)) / float(1 << E.OUT_Q)
        else:
            o = np.mean([np.concatenate([r["eta"][0], r["risk_logit"][0]]) for r in
                         (E.member_float(p, jobs["ctx"][i], jobs["x"][i][None, :]) for p in model.members)], axis=0)
        eta[i], logit[i] = np.sort(o[:3]), o[3:]
    return rel_mean, rel_std, agree, eta, logit


def picks(dec, rel_mean, rel_std, agree, z, margin, gated=True):
    rm = np.where(dec["mask"], rel_mean, np.inf)
    k = rm.argmin(axis=1)
    idx = np.arange(len(k))
    if gated:
        k = np.where((rel_mean[idx, k] + z * rel_std[idx, k] < -margin) & (k != 0) & agree[idx, k], k, 0)
    return k


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--members", type=int, default=4)
    ap.add_argument("--epochs", type=int, default=30)
    ap.add_argument("--batch", type=int, default=512)
    a = ap.parse_args(argv)
    torch.set_num_threads(max(1, (os.cpu_count() or 4) - 2))
    t0 = time.time()
    dec, jobs = P8.load("train")
    vdec, vjobs = P8.load("tune")
    nz = np.abs(dec["y"][dec["mask"] & (np.abs(dec["y"]) > 1e-9)])
    scale = float(np.median(nz)) if len(nz) else 1.0
    print(f"train: {len(dec['y'])} decisions, {len(jobs['ratio'])} jobs | tune: {len(vdec['y'])} decisions, {len(vjobs['ratio'])} jobs | label scale {scale:.2f}", flush=True)

    logs, members = [], []
    for m in range(a.members):
        log = []
        net = ET.train_member(dec, jobs, vdec, vjobs, scale, seed=9100 + m, epochs=a.epochs, batch=a.batch, log=log)
        members.append(ET.export_member(net))
        logs.append(log)
        print(f"  member {m}: best val {min(e['val']['total'] for e in log):.4f} ({time.time() - t0:.0f} s)", flush=True)
    train_s = round(time.time() - t0)

    fdoc = {"format": E.FORMAT, "version": E.VERSION, "kind": "float", "name": "haulnet-edge-v1", "written": time.strftime("%Y-%m-%d"),
            "arch": {"h": ET.H, "members": a.members, "k_max": E.K_MAX, "pool": ["mean", "max"],
                     "params_per_member": int(sum(np.asarray(v).size for v in members[0].values()))},
            "features": {"offer": list(F.OFFER_FEATURES), "context": list(F.CONTEXT_FEATURES)},
            "label": {"what": "teacher's priority-weighted waiting hours over the next 168 h, this offer minus the marketplace's pick",
                      "scale": scale, "compress": "z = sign(y) log(1 + |y| / scale)", "horizon_h": 168.0},
            "members": members, "calibration": {}, "gate": {"z": GATE_Z, "margin": 0.0, "agree": True}}
    qdoc = E.quantise(fdoc, dec["ctx"], dec["X"], dec["mask"])
    fnet, qnet = E.EdgeNet(fdoc), E.EdgeInt(qdoc)

    # ---- calibration and the gate, fitted on the integer model's outputs (tuning seeds)
    rel_mean, rel_std, agree, eta, logit = outputs(qnet, vdec, vjobs)
    y_r = np.stack([vjobs["night"], vjobs["fault"]], axis=1)
    cal, risk_report = {"risk_a": [], "risk_b": []}, {}
    for i, name in enumerate(("night", "fault")):
        raw = 1 / (1 + np.exp(-logit[:, i]))
        aa, bb = P8.platt(logit[:, i], y_r[:, i]) if 0 < y_r[:, i].sum() < len(y_r) else (1.0, 0.0)
        p = 1 / (1 + np.exp(-(aa * logit[:, i] + bb)))
        e1, rel = P8.ece(p, y_r[:, i])
        cal["risk_a"].append(aa)
        cal["risk_b"].append(bb)
        risk_report[name] = {"base_rate": float(y_r[:, i].mean()), "auroc": P8.auroc(p, y_r[:, i]), "brier": float(((p - y_r[:, i]) ** 2).mean()),
                             "brier_base_rate": float(((y_r[:, i].mean() - y_r[:, i]) ** 2).mean()), "ece_before": P8.ece(raw, y_r[:, i])[0],
                             "ece_after": e1, "reliability": rel, "n": int(len(p)), "positives": int(y_r[:, i].sum())}
    lr = np.log(np.maximum(vjobs["ratio"], 1e-6))
    score = np.maximum(eta[:, 0] - lr, lr - eta[:, 2])
    widen = float(max(0.0, np.quantile(score, min(1.0, 0.8 * (1 + 1 / len(score))))))
    cal["eta_widen"] = widen
    sweep = [dict(margin=m, **P8.policy_value(vdec, rel_mean, rel_std, agree, GATE_Z, m)) for m in P8.MARGINS]
    best = min(sweep, key=lambda r: (r["mean_change"], r["margin"]))
    gate = {"z": GATE_Z, "margin": best["margin"], "agree": True}
    fdoc["calibration"], fdoc["gate"] = cal, gate
    qdoc = E.quantise(fdoc, dec["ctx"], dec["X"], dec["mask"])
    fnet, qnet = E.EdgeNet(fdoc), E.EdgeInt(qdoc)

    # ---- float against integer, and v1, on the same tuning decisions
    f_out = outputs(fnet, vdec, vjobs)
    q_out = outputs(qnet, vdec, vjobs)
    kf, kq = picks(vdec, *f_out[:3], GATE_Z, gate["margin"]), picks(vdec, *q_out[:3], GATE_Z, gate["margin"])
    kf_u, kq_u = picks(vdec, *f_out[:3], 0, 0, gated=False), picks(vdec, *q_out[:3], 0, 0, gated=False)
    # the integer model's own gate (squares, no square root) against the float formula on its outputs
    kq_own = np.array([qnet.decide(vdec["ctx"][i], vdec["X"][i, :int(vdec["mask"][i].sum())])[0] for i in range(len(vdec["y"]))])
    teacher = np.where(vdec["mask"], vdec["y"], np.inf)
    idx = np.arange(len(kf))
    cmp = {"n_decisions": int(len(kf)),
           "gated_picks_differ_share": float((kf != kq).mean()), "ungated_picks_differ_share": float((kf_u != kq_u).mean()),
           "integer_gate_matches_float_formula_share": float((kq_own == kq).mean()),
           "max_abs_adv_error": float(np.nanmax(np.abs(f_out[0] - q_out[0]))), "mean_abs_adv_error": float(np.nanmean(np.abs(f_out[0] - q_out[0]))),
           "max_abs_eta_error_log": float(np.abs(f_out[3] - q_out[3]).max()), "max_abs_risk_logit_error": float(np.abs(f_out[4] - q_out[4]).max()),
           "mean_change_float_gated": float(vdec["y"][idx, kf].mean()), "mean_change_int_gated": float(vdec["y"][idx, kq_own].mean()),
           "mean_change_float_ungated": float(vdec["y"][idx, kf_u].mean()), "mean_change_int_ungated": float(vdec["y"][idx, kq_u].mean())}
    v1 = None
    if os.path.isfile(H.MODEL):
        m1 = I.HaulNet.load(H.MODEL)
        r1 = P8.ensemble_outputs(m1, vdec, vjobs)
        k1 = picks(vdec, *r1[:3], m1.gate_z, m1.gate_margin)
        k1u = picks(vdec, *r1[:3], 0, 0, gated=False)
        v1 = {"params": m1.n_params, "mean_change_gated": float(vdec["y"][idx, k1].mean()), "mean_change_ungated": float(vdec["y"][idx, k1u].mean()),
              "changed_share_gated": float((k1 != 0).mean()), "top1_agreement_with_teacher": float((k1u == teacher.argmin(axis=1)).mean())}

    # ---- check vectors: integer inputs with the integer outputs every copy of the arithmetic must reproduce
    checks = []
    for i in np.linspace(0, len(vdec["y"]) - 1, 24).astype(int):
        k = int(vdec["mask"][i].sum())
        c, x = E.quantise_inputs(vdec["ctx"][i]), E.quantise_inputs(vdec["X"][i, :k])
        r = qnet.run_q(c, x)
        checks.append({"ctx_q": c.tolist(), "x_q": x.tolist(), "pick": int(r["pick"]), "wanted": int(r["wanted"]), "handed_back": bool(r["handed_back"]),
                       "adv_sum": [int(v) for v in r["adv_sum"]], "eta_q": r["eta_q"].astype(int).tolist(), "risk_q": r["risk_q"].astype(int).tolist()})
    qdoc["check"] = checks
    fdoc["params"], qdoc["params"], qdoc["flash_bytes"] = fnet.n_params, qnet.n_params, qnet.flash_bytes
    os.makedirs(H.HN_DIR, exist_ok=True)
    for path, doc in ((E.FLOAT_PATH, fdoc), (E.INT_PATH, qdoc)):
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(doc, fh, separators=(",", ":"))
        with open(path + ".sha256", "w", encoding="utf-8") as fh:
            fh.write(hashlib.sha256(open(path, "rb").read()).hexdigest() + "\n")

    cover = float(((lr >= q_out[3][:, 0] - widen) & (lr <= q_out[3][:, 2] + widen)).mean())
    report = {"written": time.strftime("%Y-%m-%d"), "train_seconds": train_s, "seconds": round(time.time() - t0),
              "params": qnet.n_params, "params_per_member": fdoc["arch"]["params_per_member"], "flash_bytes": qnet.flash_bytes,
              "members": a.members, "epochs": a.epochs, "batch": a.batch,
              "data": {"train_decisions": int(len(dec["y"])), "train_jobs": int(len(jobs["ratio"])), "tune_decisions": int(len(vdec["y"])),
                       "tune_jobs": int(len(vjobs["ratio"])), "label_scale": scale},
              "activation_bits": {n: [L["q_in"], L["q_out"]] for n, L in qdoc["members"][0].items()},
              "curves": logs,
              "tuning": {"teacher_mean_change": float(teacher.min(axis=1).mean()), "marketplace_mean_change": 0.0,
                         "top1_agreement_with_teacher_int": float((kq_u == teacher.argmin(axis=1)).mean()),
                         "gate_sweep": sweep, "gate_chosen": gate, "gated": best, "risk": risk_report,
                         "eta": {"coverage_after": cover, "widen_log": widen, "target": 0.8},
                         "float_vs_int": cmp, "haulnet_v1_same_decisions": v1}}
    with open(os.path.join(H.HN_DIR, "edge_training.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=1)
    print(json.dumps({"params": report["params"], "flash_bytes": report["flash_bytes"], "gate": gate, "gated": best, "float_vs_int": cmp,
                      "v1": v1, "top1_int": report["tuning"]["top1_agreement_with_teacher_int"], "teacher": report["tuning"]["teacher_mean_change"],
                      "eta_coverage": cover, "risk": {k: {q: (round(v, 4) if isinstance(v, float) else v) for q, v in r.items() if q != "reliability"} for k, r in risk_report.items()}}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
