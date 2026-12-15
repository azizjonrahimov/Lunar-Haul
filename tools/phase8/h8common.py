"""Shared by the Phase 8 HaulNet tools: the scenario families, the seed splits, the outcome summary.

Seed splits (PREREG8 section 3): training 1000-1999, tuning and calibration 2000-2999, evaluation 1-30. No tool
here reads an evaluation seed before run_e72.py does.

Families (every run on engine revision 8, Scenario.p8 = all):
  MB-3   the third-phase Moon Base pack with the landings multiplied by m (tools/moonbase/run_e70.py scenario)
  MB-2   the second-phase pack, landings x m (a different fleet and cargo mix)
  P3     the library's P3-default with the landings a year x m (mixed fleet: LTV, heavy hauler, micro rover)
  P2     the library's P2-default x m (held out of training: the out-of-family test)
"""
from __future__ import annotations

import copy
import os
import sys
from typing import Any, Dict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in (ROOT, os.path.join(ROOT, "tools", "moonbase"), os.path.join(ROOT, "tools", "atc")):
    if p not in sys.path:
        sys.path.insert(0, p)

TRAIN_SEEDS = (1000, 1999)
TUNE_SEEDS = (2000, 2999)
EVAL_SEEDS = tuple(range(1, 31))
HN_DIR = os.path.join(ROOT, "results", "haulnet")
DATA_DIR = os.path.join(ROOT, ".cache", "haulnet")          # training arrays: rebuilt by haulnet_data.py, not stored
MODEL = os.path.join(HN_DIR, "haulnet-v1.json")
KEYS = ("urgent_delay_cens_h", "delay_mean_h", "delay_prio1_mean_h", "delay_prio1_p90_h", "delivered_share",
        "night_strandings", "utilisation", "energy_kwh", "operator_hours", "jobs", "bundled_jobs", "faults",
        "backlog_kg", "km_total")


def scenario(fam: str, m: int):
    from lunarsim import p8 as P8
    if fam in ("MB-3", "MB-2", "MB-1"):
        import build_pack as B
        sc, _ = B.build(int(fam[-1]))
        mb = copy.deepcopy(sc.mb)
        for c in mb["landers"].values():
            c["count"] = int(c["count"]) * int(m)
        sc = sc.with_(mb=mb)
    elif fam in ("P1", "P2", "P3"):
        from lunarsim.config import library
        sc = library()[f"{fam}-default"]
        sc = sc.with_(landings_per_year={k: v * m for k, v in sc.landings_per_year.items()})
    else:
        raise ValueError(f"unknown family {fam}")
    return P8.all_on(sc)


def rule(name: str):
    """The comparison rules, as the Moon Base experiments ran them (tools/moonbase/rules.py), plus the night-blind
    marketplace."""
    from lunarsim import dispatch as D
    import rules as R
    if name == "marketplace_no_night":
        return D.MECHANISMS[name]
    return R.RULES[name]


def summarise(sim, s: Dict[str, Any]) -> Dict[str, float]:
    from lunarsim.haulnet import expert as X
    o = dict(s)
    try:
        import run_e63 as M
        o.update(M.outcomes(sim, s))
    except Exception:
        o["urgent_delay_cens_h"] = float("nan")
    if not (o.get("urgent_delay_cens_h") == o.get("urgent_delay_cens_h")):          # no Moon Base block: censored
        H = sim.sc.horizon_h                                                         # mean delay of urgent cargo
        d = [((c.t_delivered if c.t_delivered is not None else H) - c.t_ready) for c in sim.all_cargo
             if c.priority == 1 and not c.stranded and not getattr(c, "lost", False) and c.t_ready < H]
        o["urgent_delay_cens_h"] = float(sum(d) / len(d)) if d else float("nan")
    r = {k: float(o.get(k, float("nan"))) for k in KEYS}
    r["week_cost"] = X.window_cost(sim, 0.0, sim.sc.horizon_h)
    owners = sorted({c.owner for c in sim.all_cargo})
    per = []
    H = sim.sc.horizon_h
    for ow in owners:
        d = [((c.t_delivered if c.t_delivered is not None else H) - c.t_ready) for c in sim.all_cargo
             if c.owner == ow and c.priority == 1 and not c.stranded and not getattr(c, "lost", False) and c.t_ready < H]
        if d:
            per.append(sum(d) / len(d))
    r["owner_spread_h"] = float(max(per) - min(per)) if len(per) > 1 else 0.0      # fairness: worst - best owner
    return r
