"""HaulNet-Edge (Phase 9): the fleet model in a form a circuit board can run.

HaulNet v1 (infer.py) uses attention, layer norm, a softmax and 64-bit floats. None of that is wanted on a
microcontroller without a floating-point unit, and the Phase 8 ablation found that attention was not what made v1
work. The edge model keeps v1's place in the system (it chooses among the marketplace's own candidates, with the same
gate, and hands uncertain decisions back) and the same 24 + 11 inputs, and changes the arithmetic:

  one member (7,654 numbers), for a decision with a context row c and K <= 6 offer rows x_k:
    h_k  = relu(phi x_k)                       24 -> 32    each offer on its own
    e    = relu(ctx c)                         11 -> 32    the state of the base
    pool = [mean_k h_k, max_k h_k]                         what else is on the table (order does not matter)
    adv_k = rho2 relu(rho1 [h_k, pool, e])     128 -> 32 -> 1   predicted change in the week's cost against offer 0
    job_k = out relu(job2 relu(job1 [x_k without the two bid columns, c]))   33 -> 32 -> 32 -> 5
            (three quantiles of log(real hours / planned hours), two risk logits: night, fault)

Two copies of the forward pass live here:

  EdgeNet   floats (numpy), from the trained weights: the reference the integer copy is measured against.
  EdgeInt   integers only. Inputs are int16 with 11 fractional bits; weights are int8, one scale per layer; biases
            int32; every sum fits an int32; activations are int16 with a power-of-two scale; a layer's result is
            brought to the next scale by one multiply (int64) and one rounding shift. The gate compares squares, so it
            needs no square root. No division except by the constant number of members. lunarsim/haulnet/edge_c.py
            writes the same arithmetic as C99, and tests hold the two to the same answers bit for bit.

Both have forward() and decide() with the meaning of infer.HaulNet's, so mechanism.haulnet(model=...) runs either.
"""
from __future__ import annotations

import json
import math
import os
import zlib
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

from .infer import JOB_SKIP

FORMAT, VERSION = "lunarsim-haulnet-edge", 1
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FLOAT_PATH = os.path.join(ROOT, "results", "haulnet", "haulnet-edge-v1.json")
INT_PATH = os.path.join(ROOT, "results", "haulnet", "haulnet-edge-v1.int.json")
LAYERS = ("phi", "ctx", "rho1", "rho2", "job1", "job2", "out")
IN_Q = 11                    # inputs: int16 = round(feature x 2048)
OUT_Q = 12                   # outputs (adv, eta, risk logits): int32 = value x 4096
K_MAX = 6
RECIP = [0] + [int(round(65536 / k)) for k in range(1, K_MAX + 1)]      # mean over K offers = (sum x RECIP[K] + 32768) >> 16
I16_MAX, I32_MAX = 32767, 2 ** 31 - 1


def schema_hash(offer: Sequence[str], context: Sequence[str]) -> int:
    """One number for "these features, in this order, at this fixed-point scale": a sender and a board that disagree
    about it must not exchange frames."""
    return zlib.crc32(("\n".join(offer) + "|" + "\n".join(context) + f"|Q{IN_Q}").encode("utf-8")) & 0xFFFFFFFF


# ------------------------------------------------------------------ floats

def _relu(x: np.ndarray) -> np.ndarray:
    return np.maximum(x, 0.0)


def member_float(p: Dict[str, np.ndarray], ctx: np.ndarray, X: np.ndarray, taps: Optional[dict] = None) -> Dict[str, np.ndarray]:
    K = X.shape[0]
    h = _relu(X @ p["phi.w"].T + p["phi.b"])
    e = _relu(ctx @ p["ctx.w"].T + p["ctx.b"])
    r_in = np.concatenate([h, np.repeat(h.mean(axis=0)[None], K, 0), np.repeat(h.max(axis=0)[None], K, 0), np.repeat(e[None], K, 0)], axis=1)
    r = _relu(r_in @ p["rho1.w"].T + p["rho1.b"])
    adv = (r @ p["rho2.w"].T + p["rho2.b"])[:, 0]
    j_in = np.concatenate([X[:, JOB_SKIP:], np.repeat(ctx[None], K, 0)], axis=1)
    j1 = _relu(j_in @ p["job1.w"].T + p["job1.b"])
    j2 = _relu(j1 @ p["job2.w"].T + p["job2.b"])
    out = j2 @ p["out.w"].T + p["out.b"]
    if taps is not None:                 # largest activation of each layer, for the integer scales
        for name, a in (("h", max(h.max(), e.max())), ("rho1", r.max()), ("job1", j1.max()), ("job2", j2.max())):
            taps[name] = max(taps.get(name, 0.0), float(a))
    return {"adv": adv, "eta": out[:, :3], "risk_logit": out[:, 3:]}


class _Common:
    """What the float and the integer model share: the file's settings and the shape of the answers."""

    def _settings(self, doc: Dict[str, Any]) -> None:
        self.doc = doc
        self.offer_features = list(doc["features"]["offer"])
        self.context_features = list(doc["features"]["context"])
        cal = doc.get("calibration", {})
        self.risk_a = np.asarray(cal.get("risk_a", [1.0, 1.0]), dtype=np.float64)
        self.risk_b = np.asarray(cal.get("risk_b", [0.0, 0.0]), dtype=np.float64)
        self.eta_widen = float(cal.get("eta_widen", 0.0))
        g = doc.get("gate", {})
        self.gate_z, self.gate_margin, self.gate_agree = float(g.get("z", 1.0)), float(g.get("margin", 0.0)), bool(g.get("agree", True))


class EdgeNet(_Common):
    def __init__(self, doc: Dict[str, Any]):
        if doc.get("format") != FORMAT or doc.get("version") != VERSION or doc.get("kind") != "float":
            raise ValueError(f"not a {FORMAT} v{VERSION} float model file")
        self._settings(doc)
        self.members = [{k: np.asarray(v, dtype=np.float64) for k, v in m.items()} for m in doc["members"]]

    @classmethod
    def load(cls, path: Optional[str] = None) -> "EdgeNet":
        with open(path or FLOAT_PATH, encoding="utf-8") as fh:
            return cls(json.load(fh))

    @property
    def n_params(self) -> int:
        return int(sum(v.size for m in self.members for v in m.values()))

    def forward(self, ctx: np.ndarray, X: np.ndarray) -> Dict[str, np.ndarray]:
        ctx, X = np.asarray(ctx, dtype=np.float64), np.asarray(X, dtype=np.float64)
        outs = [member_float(p, ctx, X) for p in self.members]
        adv = np.stack([o["adv"] for o in outs])
        eta = np.sort(np.mean([o["eta"] for o in outs], axis=0), axis=1)
        eta[:, 0] -= self.eta_widen
        eta[:, 2] += self.eta_widen
        logit = np.mean([o["risk_logit"] for o in outs], axis=0)
        return {"adv_mean": adv.mean(axis=0), "adv_std": adv.std(axis=0), "adv_members": adv, "eta": np.exp(eta),
                "risk": 1.0 / (1.0 + np.exp(-(self.risk_a * logit + self.risk_b))), "risk_logit": logit}

    def decide(self, ctx: np.ndarray, X: np.ndarray, gated: bool = True) -> Tuple[int, Dict[str, Any]]:
        out = self.forward(ctx, X)
        if np.asarray(X).shape[0] < 2:
            return 0, {"out": out, "handed_back": False, "wanted": 0}
        rel = out["adv_members"] - out["adv_members"][:, :1]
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


# ------------------------------------------------------------------ integers

def quantise_inputs(a: np.ndarray) -> np.ndarray:
    """features -> int16 with IN_Q fractional bits (round half up, saturating)."""
    return np.clip(np.floor(np.asarray(a, dtype=np.float64) * (1 << IN_Q) + 0.5), -I16_MAX - 1, I16_MAX).astype(np.int64)


def _rshift(v: np.ndarray, sh: int) -> np.ndarray:
    """v / 2**sh rounded to the nearest whole number, halves away from zero (the C copy does the same)."""
    half = 1 << (sh - 1)
    v = np.asarray(v, dtype=np.int64)
    return np.where(v >= 0, (v + half) >> sh, -((-v + half) >> sh))


def _dense(L: Dict[str, Any], x: np.ndarray, relu: bool, lim: int) -> np.ndarray:
    acc = x @ L["w"].T + L["b"]                                   # int64 here; bounded below 2**31 when quantised
    y = _rshift(acc * L["m"], L["sh"])
    if relu:
        y = np.maximum(y, 0)
    return np.clip(y, -lim - 1 if not relu else 0, lim)


def _mult(M: float) -> Tuple[int, int]:
    """M > 0 as m / 2**sh with m below 2**31."""
    e = math.floor(math.log2(M))
    sh = 30 - e
    m = int(round(M * 2.0 ** sh))
    if m >= 2 ** 31:
        m, sh = m >> 1, sh - 1
    if not 1 <= sh <= 62:
        raise ValueError(f"multiplier {M} out of range")
    return m, sh


def quantise(float_doc: Dict[str, Any], ctx: np.ndarray, X: np.ndarray, mask: np.ndarray, n_cal: int = 4000) -> Dict[str, Any]:
    """The integer model from the float one. ctx (N, C), X (N, K, F), mask (N, K): decisions to read the largest
    activations from (training rows; n_cal of them, evenly spaced)."""
    net = EdgeNet(float_doc)
    idx = np.linspace(0, len(ctx) - 1, min(n_cal, len(ctx))).astype(int)
    members = []
    for p in net.members:
        taps: Dict[str, float] = {}
        for i in idx:
            member_float(p, ctx[i], X[i, :int(mask[i].sum())], taps)
        # activation scales: the most fractional bits that still hold twice the largest value seen (never more than IN_Q)
        q = {k: int(min(IN_Q, math.floor(math.log2(I16_MAX / (2.0 * max(v, 1e-6)))))) for k, v in taps.items()}
        plan = (("phi", IN_Q, q["h"]), ("ctx", IN_Q, q["h"]), ("rho1", q["h"], q["rho1"]), ("rho2", q["rho1"], OUT_Q),
                ("job1", IN_Q, q["job1"]), ("job2", q["job1"], q["job2"]), ("out", q["job2"], OUT_Q))
        m_out: Dict[str, Any] = {}
        for name, q_in, q_out in plan:
            w, b = p[name + ".w"], p[name + ".b"]
            sw = float(np.abs(w).max()) / 127.0 or 1.0
            wq = np.clip(np.round(w / sw), -127, 127).astype(np.int64)
            bq = np.round(b / (sw * 2.0 ** -q_in)).astype(np.int64)
            worst = int(np.abs(wq).sum(axis=1).max()) * (I16_MAX + 1) + int(np.abs(bq).max())
            if worst > I32_MAX or int(np.abs(bq).max()) > I32_MAX:
                raise ValueError(f"layer {name}: a sum could reach {worst}, past an int32")
            m, sh = _mult(sw * 2.0 ** (q_out - q_in))
            m_out[name] = {"w": wq.tolist(), "b": bq.tolist(), "m": m, "sh": sh, "q_in": q_in, "q_out": q_out}
        members.append(m_out)
    cal, g = float_doc.get("calibration", {}), float_doc.get("gate", {})
    to_q = lambda v, bits=OUT_Q: int(round(float(v) * (1 << bits)))         # noqa: E731
    return {"format": FORMAT, "version": VERSION, "kind": "int", "name": float_doc.get("name", "haulnet-edge-v1"),
            "written": float_doc.get("written"), "arch": float_doc["arch"], "features": float_doc["features"],
            "label": float_doc.get("label"), "in_q": IN_Q, "out_q": OUT_Q,
            "schema": schema_hash(float_doc["features"]["offer"], float_doc["features"]["context"]),
            "members": members, "calibration": cal, "gate": g,
            "int": {"gate_margin_q": to_q(g.get("margin", 0.0)), "gate_z_q8": to_q(g.get("z", 1.0), 8), "gate_agree": bool(g.get("agree", True)),
                    "eta_widen_q": to_q(cal.get("eta_widen", 0.0)),
                    "risk_a_q": [to_q(a) for a in cal.get("risk_a", [1.0, 1.0])], "risk_b_q": [to_q(b) for b in cal.get("risk_b", [0.0, 0.0])]}}


class EdgeInt(_Common):
    def __init__(self, doc: Dict[str, Any]):
        if doc.get("format") != FORMAT or doc.get("version") != VERSION or doc.get("kind") != "int":
            raise ValueError(f"not a {FORMAT} v{VERSION} integer model file")
        self._settings(doc)
        self.members = [{n: {"w": np.asarray(L["w"], dtype=np.int64), "b": np.asarray(L["b"], dtype=np.int64), "m": int(L["m"]), "sh": int(L["sh"])}
                         for n, L in m.items()} for m in doc["members"]]
        self.I = doc["int"]
        self.schema = int(doc["schema"])

    @classmethod
    def load(cls, path: Optional[str] = None) -> "EdgeInt":
        with open(path or INT_PATH, encoding="utf-8") as fh:
            return cls(json.load(fh))

    @property
    def n_params(self) -> int:
        return int(sum(L["w"].size + L["b"].size for m in self.members for L in m.values()))

    @property
    def flash_bytes(self) -> int:
        """weights as int8, biases as int32, a multiplier and a shift for each layer"""
        return int(sum(L["w"].size + 4 * L["b"].size + 5 for m in self.members for L in m.values()))

    def member(self, p: Dict[str, Any], c: np.ndarray, x: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """One member on integer inputs: adv (K,), out (K, 5), both with OUT_Q fractional bits."""
        K = x.shape[0]
        h = _dense(p["phi"], x, True, I16_MAX)
        e = _dense(p["ctx"], c[None, :], True, I16_MAX)[0]
        mean = (h.sum(axis=0) * RECIP[K] + 32768) >> 16
        r_in = np.concatenate([h, np.repeat(mean[None], K, 0), np.repeat(h.max(axis=0)[None], K, 0), np.repeat(e[None], K, 0)], axis=1)
        adv = _dense(p["rho2"], _dense(p["rho1"], r_in, True, I16_MAX), False, I32_MAX)[:, 0]
        j_in = np.concatenate([x[:, JOB_SKIP:], np.repeat(c[None], K, 0)], axis=1)
        out = _dense(p["out"], _dense(p["job2"], _dense(p["job1"], j_in, True, I16_MAX), True, I16_MAX), False, I32_MAX)
        return adv, out

    def run_q(self, c: np.ndarray, x: np.ndarray, gated: bool = True) -> Dict[str, Any]:
        """The whole decision on integer inputs (what the board computes): pick, wanted, handed_back, and the integer
        outputs adv_sum (K,), eta_q (K, 3), risk_q (K, 2: calibrated logits), adv_q (M, K)."""
        c, x = np.asarray(c, dtype=np.int64), np.asarray(x, dtype=np.int64)
        K, M = x.shape[0], len(self.members)
        if not 1 <= K <= K_MAX:
            raise ValueError(f"{K} offers: the model takes 1 to {K_MAX}")
        res = [self.member(p, c, x) for p in self.members]
        adv = np.stack([r[0] for r in res])                                 # (M, K)
        out = np.sum([r[1] for r in res], axis=0)                           # (K, 5), summed over members
        half = M // 2
        mean = np.where(out >= 0, (out + half) // M, -((-out + half) // M))
        eta = np.sort(mean[:, :3], axis=1)
        eta[:, 0] -= self.I["eta_widen_q"]
        eta[:, 2] += self.I["eta_widen_q"]
        risk = _rshift(mean[:, 3:] * np.asarray(self.I["risk_a_q"], dtype=np.int64), OUT_Q) + np.asarray(self.I["risk_b_q"], dtype=np.int64)
        rel = adv - adv[:, :1]
        S = rel.sum(axis=0)
        k = int(np.argmin(S))                                               # the first of equal sums: offer 0 before any other
        pick, back = 0, False
        if K >= 2 and k != 0:
            if not gated:
                pick = k
            else:
                A = -self.I["gate_margin_q"] * M - int(S[k])               # M x (-margin - mean)
                spread = M * int((rel[:, k] ** 2).sum()) - int(S[k]) ** 2  # M**2 x variance
                sure = A > 0 and A * A * 65536 > self.I["gate_z_q8"] ** 2 * spread
                if self.I["gate_agree"]:
                    sure = sure and bool(np.all(rel[:, k] < 0))
                pick, back = (k if sure else 0), not sure
        wanted = k if K >= 2 else 0
        return {"pick": pick, "wanted": wanted, "handed_back": back, "adv_sum": S, "eta_q": eta, "risk_q": risk, "adv_q": adv}

    def forward(self, ctx: np.ndarray, X: np.ndarray) -> Dict[str, np.ndarray]:
        r = self.run_q(quantise_inputs(ctx), quantise_inputs(X))
        one = float(1 << OUT_Q)
        adv = r["adv_q"] / one
        return {"adv_mean": adv.mean(axis=0), "adv_std": adv.std(axis=0), "adv_members": adv, "eta": np.exp(r["eta_q"] / one),
                "risk": 1.0 / (1.0 + np.exp(-r["risk_q"] / one)), "q": r}

    def decide(self, ctx: np.ndarray, X: np.ndarray, gated: bool = True) -> Tuple[int, Dict[str, Any]]:
        r = self.run_q(quantise_inputs(ctx), quantise_inputs(X), gated=gated)
        one = float(1 << OUT_Q)
        adv = r["adv_q"] / one
        out = {"adv_mean": adv.mean(axis=0), "adv_std": adv.std(axis=0), "adv_members": adv, "eta": np.exp(r["eta_q"] / one),
               "risk": 1.0 / (1.0 + np.exp(-r["risk_q"] / one)), "q": r}
        return r["pick"], {"out": out, "handed_back": r["handed_back"], "wanted": r["wanted"]}


def edge(gated: bool = True, integer: bool = True, model=None, **kw):
    """The edge model as a dispatch rule (the marketplace with this model choosing among its candidates)."""
    from .mechanism import haulnet
    mech = haulnet(model=model or (EdgeInt.load() if integer else EdgeNet.load()), gated=gated, **kw)
    mech.__name__ = ("edge_int" if integer else "edge_float") + ("" if gated else "_ungated")
    return mech
