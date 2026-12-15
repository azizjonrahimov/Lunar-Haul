"""Training HaulNet-Edge (PyTorch; needed only to make a new model). The module is the same arithmetic as
edge.member_float. The data, the labels and the losses are HaulNet v1's (train.py): the teacher's week-ahead cost of
each offer against the marketplace's pick, and what became of each committed job. Nothing is distilled from v1: the
edge model learns from the teacher directly, so its errors are its own.
"""
from __future__ import annotations

import math
from typing import Dict, List, Optional

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as Fn

from .infer import JOB_SKIP
from .train import _pinball, compress

H = 32


class EdgeModule(nn.Module):
    def __init__(self, n_offer: int, n_ctx: int, h: int = H):
        super().__init__()
        self.phi, self.ctx = nn.Linear(n_offer, h), nn.Linear(n_ctx, h)
        self.rho1, self.rho2 = nn.Linear(4 * h, h), nn.Linear(h, 1)
        self.job1, self.job2, self.out = nn.Linear(n_offer - JOB_SKIP + n_ctx, h), nn.Linear(h, h), nn.Linear(h, 5)

    def rank(self, ctx: torch.Tensor, X: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
        """ctx (B, C), X (B, K, F), mask (B, K) -> adv (B, K). Offers that are not there take no part in the pool."""
        K = X.shape[1]
        h = torch.relu(self.phi(X))
        m = mask[:, :, None].to(h.dtype)
        mean = (h * m).sum(dim=1) / m.sum(dim=1).clamp(min=1.0)
        mx = h.masked_fill(~mask[:, :, None], 0.0).max(dim=1).values          # h >= 0, so 0 never wins over a real offer
        e = torch.relu(self.ctx(ctx))
        tile = lambda z: z[:, None, :].expand(-1, K, -1)                      # noqa: E731
        r = torch.relu(self.rho1(torch.cat([h, tile(mean), tile(mx), tile(e)], dim=2)))
        return self.rho2(r).squeeze(-1)

    def job(self, ctx: torch.Tensor, x: torch.Tensor):
        j = torch.relu(self.job2(torch.relu(self.job1(torch.cat([x[:, JOB_SKIP:], ctx], dim=1)))))
        o = self.out(j)
        return o[:, :3], o[:, 3:]


def export_member(net: EdgeModule) -> Dict[str, list]:
    sd = {k: v.detach().cpu().double().numpy() for k, v in net.state_dict().items()}
    out = {}
    for name in ("phi", "ctx", "rho1", "rho2", "job1", "job2", "out"):
        out[name + ".w"] = np.round(sd[name + ".weight"], 6).tolist()
        out[name + ".b"] = np.round(sd[name + ".bias"], 6).tolist()
    return out


def train_member(dec, jobs, val_dec, val_jobs, scale: float, seed: int, epochs: int = 30, lr: float = 3e-3,
                 batch: int = 512, tau: float = 0.5, log: Optional[List[dict]] = None) -> EdgeModule:
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    net = EdgeModule(dec["X"].shape[2], dec["ctx"].shape[1])
    # weight decay keeps the weights of a layer within one order of size, which an 8-bit scale per layer needs
    opt = torch.optim.AdamW(net.parameters(), lr=lr, weight_decay=1e-3)
    T = lambda a, dt=torch.float32: torch.as_tensor(a, dtype=dt)        # noqa: E731
    n_d, n_j = len(dec["y"]), len(jobs["ratio"])
    idx_d, idx_j = rng.integers(0, n_d, n_d), rng.integers(0, n_j, n_j)   # a bootstrap resample: the members differ
    D = {"ctx": T(dec["ctx"][idx_d]), "X": T(dec["X"][idx_d]), "mask": T(dec["mask"][idx_d], torch.bool), "z": T(compress(dec["y"][idx_d], scale))}
    J = {"ctx": T(jobs["ctx"][idx_j]), "x": T(jobs["x"][idx_j]), "lr": T(np.log(np.maximum(jobs["ratio"][idx_j], 1e-6))),
         "risk": T(np.stack([jobs["night"][idx_j], jobs["fault"][idx_j]], axis=1))}
    VD = {"ctx": T(val_dec["ctx"]), "X": T(val_dec["X"]), "mask": T(val_dec["mask"], torch.bool), "z": T(compress(val_dec["y"], scale))}
    VJ = {"ctx": T(val_jobs["ctx"]), "x": T(val_jobs["x"]), "lr": T(np.log(np.maximum(val_jobs["ratio"], 1e-6))),
          "risk": T(np.stack([val_jobs["night"], val_jobs["fault"]], axis=1))}
    pos = J["risk"].mean(dim=0).clamp(1e-4, 0.5)
    pos_w = ((1 - pos) / pos).clamp(max=20.0)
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
        return hub, ce, _pinball(eta, Jj["lr"]), Fn.binary_cross_entropy_with_logits(rl, Jj["risk"], pos_weight=pos_w)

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
