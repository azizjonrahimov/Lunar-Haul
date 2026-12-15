"""Training HaulNet (PyTorch; needed only to make a new model, not to use one).

The torch module below is the same arithmetic as infer.member_forward, with parameter names chosen so that the
export is a plain rename. Two data sets feed it (tools/phase8/haulnet_data.py):

  decisions  ctx (N, C), X (N, K, F), mask (N, K), y (N, K): the teacher's cost of each offer minus the cost of
             the marketplace's pick (offer 0), priority-weighted hours over the next week.
  jobs       ctx (M, C), x (M, F), ratio (M,), night (M,), fault (M,): what became of each committed job.

Losses: rank tower, Huber on z = sign(y) log(1 + |y| / scale) plus a listwise cross-entropy against the teacher's
soft ranking; job tower, pinball loss at the 10/50/90 % quantiles of log(ratio) and binary cross-entropy on the two
risks. Members differ by initial weights and by a bootstrap resample of the training rows.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as Fn

from .infer import JOB_SKIP

QUANTILES = (0.1, 0.5, 0.9)


class Net(nn.Module):
    def __init__(self, n_offer: int, n_ctx: int, d: int = 48, heads: int = 4, hidden: int = 64):
        super().__init__()
        self.d, self.heads, self.solo = d, heads, False
        self.offer1, self.offer2 = nn.Linear(n_offer, hidden), nn.Linear(hidden, d)
        self.ctx1 = nn.Linear(n_ctx, d)
        self.attn_q, self.attn_k, self.attn_v, self.attn_o = (nn.Linear(d, d) for _ in range(4))
        self.ln1, self.ln2 = nn.LayerNorm(d), nn.LayerNorm(d)
        self.ff1, self.ff2 = nn.Linear(d, 2 * d), nn.Linear(2 * d, d)
        self.adv = nn.Linear(d, 1)
        self.job1, self.job2 = nn.Linear(n_offer - JOB_SKIP + n_ctx, hidden), nn.Linear(hidden, hidden)
        self.eta, self.risk = nn.Linear(hidden, 3), nn.Linear(hidden, 2)

    def rank(self, ctx: torch.Tensor, X: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
        """ctx (B, C), X (B, K, F), mask (B, K) True where an offer is present -> adv (B, K)."""
        B, K, _ = X.shape
        h = self.offer2(torch.relu(self.offer1(X)))
        tok = torch.cat([self.ctx1(ctx)[:, None, :], h], dim=1)                      # (B, K + 1, d)
        T, dh = K + 1, self.d // self.heads
        split = lambda z: z.view(B, T, self.heads, dh).transpose(1, 2)               # noqa: E731
        q, k, v = split(self.attn_q(tok)), split(self.attn_k(tok)), split(self.attn_v(tok))
        s = q @ k.transpose(-1, -2) / math.sqrt(dh)                                  # (B, heads, T, T)
        key_ok = torch.cat([torch.ones(B, 1, dtype=torch.bool, device=X.device), mask], dim=1)
        s = s.masked_fill(~key_ok[:, None, None, :], float("-inf"))
        if self.solo:                       # ablation: an offer sees the context and itself, never the other offers
            eye = torch.eye(T, dtype=torch.bool, device=X.device)
            eye[:, 0] = True
            s = s.masked_fill(~eye[None, None, :, :], float("-inf"))
        o =(torch.softmax(s, dim=-1) @ v).transpose(1, 2).reshape(B, T, self.d)
        tok = self.ln1(tok + self.attn_o(o))
        tok = self.ln2(tok + self.ff2(torch.relu(self.ff1(tok))))
        return self.adv(tok[:, 1:, :]).squeeze(-1)

    def job(self, ctx: torch.Tensor, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """ctx (B, C), x (B, F) -> eta (B, 3), risk logits (B, 2)."""
        j = torch.relu(self.job2(torch.relu(self.job1(torch.cat([x[:, JOB_SKIP:], ctx], dim=1)))))
        return self.eta(j), self.risk(j)


def export_member(net: Net) -> Dict[str, list]:
    sd = {k: v.detach().cpu().double().numpy() for k, v in net.state_dict().items()}
    out = {}
    for name in ("offer1", "offer2", "ctx1", "attn_q", "attn_k", "attn_v", "attn_o", "ff1", "ff2", "adv", "job1",
                 "job2", "eta", "risk"):
        out[name + ".w"] = np.round(sd[name + ".weight"], 6).tolist()
        out[name + ".b"] = np.round(sd[name + ".bias"], 6).tolist()
    for name in ("ln1", "ln2"):
        out[name + ".g"] = np.round(sd[name + ".weight"], 6).tolist()
        out[name + ".b"] = np.round(sd[name + ".bias"], 6).tolist()
    return out


def compress(y: np.ndarray, scale: float) -> np.ndarray:
    return np.sign(y) * np.log1p(np.abs(y) / scale)


def _pinball(pred: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
    loss = 0.0
    for i, q in enumerate(QUANTILES):
        e = target - pred[:, i]
        loss = loss + torch.maximum(q * e, (q - 1) * e).mean()
    return loss


def train_member(dec: Dict[str, np.ndarray], jobs: Dict[str, np.ndarray], val_dec: Dict[str, np.ndarray],
                 val_jobs: Dict[str, np.ndarray], scale: float, seed: int, epochs: int = 60, d: int = 48,
                 heads: int = 4, lr: float = 2e-3, batch: int = 256, tau: float = 0.5, bootstrap: bool = True,
                 log: Optional[List[dict]] = None, rank_arch: str = "attention") -> Net:
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    net = Net(dec["X"].shape[2], dec["ctx"].shape[1], d=d, heads=heads)
    net.solo = rank_arch == "solo"          # ablation: each offer scored with the context only, blind to the others
    opt =torch.optim.AdamW([p for p in net.parameters() if p.requires_grad], lr=lr, weight_decay=1e-4)
    T = lambda a, dt=torch.float32: torch.as_tensor(a, dtype=dt)        # noqa: E731
    n_d, n_j = len(dec["y"]), len(jobs["ratio"])
    idx_d = rng.integers(0, n_d, n_d) if bootstrap else np.arange(n_d)
    idx_j = rng.integers(0, n_j, n_j) if bootstrap else np.arange(n_j)
    D = {"ctx": T(dec["ctx"][idx_d]), "X": T(dec["X"][idx_d]), "mask": T(dec["mask"][idx_d], torch.bool),
         "z": T(compress(dec["y"][idx_d], scale))}
    J = {"ctx": T(jobs["ctx"][idx_j]), "x": T(jobs["x"][idx_j]), "lr": T(np.log(np.maximum(jobs["ratio"][idx_j], 1e-6))),
         "risk": T(np.stack([jobs["night"][idx_j], jobs["fault"][idx_j]], axis=1))}
    VD = {"ctx": T(val_dec["ctx"]), "X": T(val_dec["X"]), "mask": T(val_dec["mask"], torch.bool),
          "z": T(compress(val_dec["y"], scale))}
    VJ = {"ctx": T(val_jobs["ctx"]), "x": T(val_jobs["x"]), "lr": T(np.log(np.maximum(val_jobs["ratio"], 1e-6))),
          "risk": T(np.stack([val_jobs["night"], val_jobs["fault"]], axis=1))}
    pos = J["risk"].mean(dim=0).clamp(1e-4, 0.5)
    pos_w = ((1 - pos) / pos).clamp(max=20.0)       # rare events: weight positives (calibrated again afterwards)
    steps = max(1, n_d // batch)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=lr, total_steps=epochs * steps)

    def losses(Dd, Jj):
        adv = net.rank(Dd["ctx"], Dd["X"], Dd["mask"])
        m = Dd["mask"]
        hub = Fn.huber_loss(adv[m], Dd["z"][m], delta=1.0)
        tgt = torch.softmax((-Dd["z"] / tau).masked_fill(~m, float("-inf")), dim=1)
        lsm = torch.log_softmax((-adv / tau).masked_fill(~m, float("-inf")), dim=1)
        ce = -(tgt * lsm.masked_fill(~m, 0.0)).sum(dim=1).mean()
        eta, rl = net.job(Jj["ctx"], Jj["x"])
        pin = _pinball(eta, Jj["lr"])
        bce = Fn.binary_cross_entropy_with_logits(rl, Jj["risk"], pos_weight=pos_w)
        return hub, ce, pin, bce

    best, best_state = math.inf, None
    for ep in range(epochs):
        net.train()
        perm = torch.randperm(n_d)
        tot = np.zeros(4)
        for s in range(steps):
            b = perm[s * batch:(s + 1) * batch]
            jb = torch.randint(0, n_j, (batch,))
            hub, ce, pin, bce = losses({k: v[b] for k, v in D.items()}, {k: v[jb] for k, v in J.items()})
            loss = hub + 0.5 * ce + pin + 0.5 * bce
            opt.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(), 1.0)
            opt.step()
            sched.step()
            tot += np.array([hub.item(), ce.item(), pin.item(), bce.item()])
        net.eval()
        with torch.no_grad():
            vh, vc, vp, vb = (x.item() for x in losses(VD, VJ))
        v = vh + 0.5 * vc + vp + 0.5 * vb
        if log is not None:
            tr = tot / steps
            log.append({"epoch": ep + 1, "train": {"huber": tr[0], "rank_ce": tr[1], "pinball": tr[2], "risk_bce": tr[3]},
                        "val": {"huber": vh, "rank_ce": vc, "pinball": vp, "risk_bce": vb, "total": v}})
        if v < best:
            best, best_state = v, {k: t.clone() for k, t in net.state_dict().items()}
    net.load_state_dict(best_state)
    net.eval()
    return net
