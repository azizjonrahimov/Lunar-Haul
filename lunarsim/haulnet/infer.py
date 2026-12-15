"""HaulNet's forward pass in numpy, from the exported model file (no torch needed to use the network).

The file (results/haulnet/haulnet-v1.json, format "lunarsim-haulnet" v1) holds, for each of the ensemble's members,
the weights as nested lists; the feature lists; the label scale; the calibration of the risk heads and of the time
band; the gate's settings; and check vectors (inputs with the outputs this code must reproduce).
site/src/intelligence/haulnet.js is the same arithmetic in JavaScript, held to the same check vectors.

One decision = one context row and K offer rows (K <= 6). Two towers:

  rank tower   offer row -> 64 -> d;  context row -> d;  one self-attention layer over [context, offers] (4 heads),
               a feed-forward block, then one number per offer: the predicted change in the week's cost against the
               marketplace's pick (in the compressed unit z = sign(y) log(1 + |y| / scale); below zero = better).
  job tower    (offer row without the two bid columns, context row) -> 64 -> 64 -> a time band (10 %, 50 %, 90 %
               quantiles of log(real hours / planned hours)) and two risks (caught by the night, a fault on the job).
               It sees one offer at a time, so it does not depend on which other offers happen to be on the table.
"""
from __future__ import annotations

import json
import math
import os
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

FORMAT, VERSION = "lunarsim-haulnet", 1
DEFAULT_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                            "results", "haulnet", "haulnet-v1.json")
JOB_SKIP = 2            # the job tower does not see the first two offer features (bid_gap, bid_rank)


def _lin(p: Dict[str, np.ndarray], name: str, x: np.ndarray) -> np.ndarray:
    return x @ p[name + ".w"].T + p[name + ".b"]


def _ln(p: Dict[str, np.ndarray], name: str, x: np.ndarray) -> np.ndarray:
    mu = x.mean(axis=-1, keepdims=True)
    var = ((x - mu) ** 2).mean(axis=-1, keepdims=True)
    return (x - mu) / np.sqrt(var + 1e-5) * p[name + ".g"] + p[name + ".b"]


def _relu(x: np.ndarray) -> np.ndarray:
    return np.maximum(x, 0.0)


def member_forward(p: Dict[str, np.ndarray], heads: int, ctx: np.ndarray, X: np.ndarray) -> Dict[str, np.ndarray]:
    """One member on one decision. ctx (C,), X (K, F). Returns adv (K,), eta (K, 3), risk_logit (K, 2)."""
    K = X.shape[0]
    h = _lin(p, "offer2", _relu(_lin(p, "offer1", X)))                 # (K, d)
    c = _lin(p, "ctx1", ctx[None, :])                                  # (1, d)
    tok = np.concatenate([c, h], axis=0)                               # (K + 1, d)
    d = tok.shape[1]
    dh = d // heads
    q = _lin(p, "attn_q", tok).reshape(K + 1, heads, dh).transpose(1, 0, 2)
    k = _lin(p, "attn_k", tok).reshape(K + 1, heads, dh).transpose(1, 0, 2)
    v = _lin(p, "attn_v", tok).reshape(K + 1, heads, dh).transpose(1, 0, 2)
    s = q @ k.transpose(0, 2, 1) / math.sqrt(dh)                       # (heads, T, T)
    s = s - s.max(axis=-1, keepdims=True)
    a = np.exp(s)
    a = a / a.sum(axis=-1, keepdims=True)
    o = (a @ v).transpose(1, 0, 2).reshape(K + 1, d)
    tok = _ln(p, "ln1", tok + _lin(p, "attn_o", o))
    tok = _ln(p, "ln2", tok + _lin(p, "ff2", _relu(_lin(p, "ff1", tok))))
    adv = _lin(p, "adv", tok[1:])[:, 0]
    j = np.concatenate([X[:, JOB_SKIP:], np.repeat(ctx[None, :], K, axis=0)], axis=1)
    j = _relu(_lin(p, "job2", _relu(_lin(p, "job1", j))))
    return {"adv": adv, "eta": _lin(p, "eta", j), "risk_logit": _lin(p, "risk", j), "attn": a.mean(axis=0)}


def _sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-x))


class HaulNet:
    def __init__(self, doc: Dict[str, Any]):
        if doc.get("format") != FORMAT or doc.get("version") != VERSION:
            raise ValueError(f"not a {FORMAT} v{VERSION} model file")
        self.doc = doc
        self.heads = int(doc["arch"]["heads"])
        self.members = [{k: np.asarray(v, dtype=np.float64) for k, v in m.items()} for m in doc["members"]]
        self.offer_features = list(doc["features"]["offer"])
        self.context_features = list(doc["features"]["context"])
        cal = doc.get("calibration", {})
        self.risk_a = np.asarray(cal.get("risk_a", [1.0, 1.0]), dtype=np.float64)
        self.risk_b = np.asarray(cal.get("risk_b", [0.0, 0.0]), dtype=np.float64)
        self.eta_widen = float(cal.get("eta_widen", 0.0))              # conformal widening of the band, in log units
        g = doc.get("gate", {})
        self.gate_z = float(g.get("z", 1.0))
        self.gate_margin = float(g.get("margin", 0.0))
        self.gate_agree = bool(g.get("agree", True))

    @classmethod
    def load(cls, path: Optional[str] = None) -> "HaulNet":
        with open(path or DEFAULT_PATH, encoding="utf-8") as fh:
            return cls(json.load(fh))

    @property
    def n_params(self) -> int:
        return int(sum(v.size for m in self.members for v in m.values()))

    def forward(self, ctx: np.ndarray, X: np.ndarray) -> Dict[str, np.ndarray]:
        """Ensemble outputs for one decision: adv_mean, adv_std (K,), adv_members (M, K), eta (K, 3) as ratios real /
        planned hours (calibrated band), risk (K, 2) calibrated probabilities [night, fault]."""
        ctx = np.asarray(ctx, dtype=np.float64)
        X = np.asarray(X, dtype=np.float64)
        outs = [member_forward(p, self.heads, ctx, X) for p in self.members]
        adv = np.stack([o["adv"] for o in outs])
        eta = np.mean([o["eta"] for o in outs], axis=0)
        eta = np.sort(eta, axis=1)                                     # quantiles in order
        eta[:, 0] -= self.eta_widen
        eta[:, 2] += self.eta_widen
        logit = np.mean([o["risk_logit"] for o in outs], axis=0)
        return {"adv_mean": adv.mean(axis=0), "adv_std": adv.std(axis=0), "adv_members": adv,
                "eta": np.exp(eta), "risk": _sigmoid(self.risk_a * logit + self.risk_b),
                "attn": np.mean([o["attn"] for o in outs], axis=0)}

    def decide(self, ctx: np.ndarray, X: np.ndarray, gated: bool = True) -> Tuple[int, Dict[str, Any]]:
        """(index of the offer to take, details). Index 0 is the marketplace's pick. Gated: another offer is taken
        only if the ensemble's mean predicted change, plus gate_z standard deviations, is below -gate_margin, and
        (gate_agree) every member puts that offer below the marketplace's pick. Otherwise the decision is handed
        back: index 0."""
        out = self.forward(ctx, X)
        if X.shape[0] < 2:
            return 0, {"out": out, "handed_back": False, "wanted": 0}
        rel = out["adv_members"] - out["adv_members"][:, :1]           # each member's view, against its own offer 0
        mean, std = rel.mean(axis=0), rel.std(axis=0)
        k = int(np.argmin(mean))
        if k == 0:
            return 0, {"out": out, "handed_back": False, "wanted": 0}
        if not gated:
            return k, {"out": out, "handed_back": False, "wanted": k}
        sure = mean[k] + self.gate_z * std[k] < -self.gate_margin
        if self.gate_agree:
            sure = sure and bool(np.all(rel[:, k] < 0))
        return (k if sure else 0), {"out": out, "handed_back": not sure, "wanted": k}
