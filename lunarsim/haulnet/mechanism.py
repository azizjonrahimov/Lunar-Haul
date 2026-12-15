"""HaulNet as a dispatch rule: the marketplace, with the network choosing among the marketplace's own candidates.

Everything the marketplace checks stays checked: capacity, cargo standards, team lifts, the night, links, reach.
The network sees only offers that passed. With the gate on (the default) it moves away from the marketplace's pick
only when its four members agree; otherwise that decision is handed back and is exactly the marketplace's.

    from lunarsim.haulnet.mechanism import haulnet
    Simulation(scenario, haulnet(), seed=1).run()

stats (the dict passed in, or mech.stats) counts decisions, those with a choice (two or more candidates), those where
the network wanted another offer, and those handed back.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional

from . import expert as X
from . import features as F
from .infer import HaulNet


def haulnet(model: Optional[HaulNet] = None, gated: bool = True, stats: Optional[Dict[str, int]] = None,
            log: Optional[List[dict]] = None, **base) -> Callable:
    """model: a loaded HaulNet (default: results/haulnet/haulnet-v1.json). log: a list to which every decision with a
    choice is appended (features, outputs, pick), for the site's replay and for the evaluation of the heads."""
    net = model or HaulNet.load()
    st = stats if stats is not None else {}
    for k in ("decisions", "with_choice", "wanted_other", "handed_back", "changed"):
        st.setdefault(k, 0)

    def choose(sim, cands, state):
        st["decisions"] += 1
        if len(cands) < 2:
            return 0
        st["with_choice"] += 1
        waiting = [c for c in sim.waiting if not c.stranded and c.id not in state["taken"]]
        free = list({o[1].id: o[1] for o in cands}.values())
        ctx, feats = F.decision_features(sim, cands, waiting, free)
        k, info = net.decide(ctx, feats, gated=gated)
        st["wanted_other"] += int(info["wanted"] != 0)
        st["handed_back"] += int(info["handed_back"])
        st["changed"] += int(k != 0)
        if log is not None:
            o = info["out"]
            log.append({"t": sim.t, "ctx": ctx, "X": feats, "pick": k, "wanted": info["wanted"],
                        "handed_back": info["handed_back"], "adv_mean": o["adv_mean"], "adv_std": o["adv_std"],
                        "eta": o["eta"], "risk": o["risk"],
                        "offers": [{"veh": c[1].id, "owner": c[1].owner, "cls": c[1].cls.name, "at": c[1].location,
                                    "items": [i.id for i in c[2]],
                                    "kg": round(sum(i.mass_kg for i in c[2]), 1), "route": list(c[3]),
                                    "from": c[2][0].origin, "bid": round(float(c[0]), 2),
                                    "urgent": int(sum(1 for i in c[2] if i.priority == 1))} for c in cands]})
        return k

    mech = X.with_selector(choose, **base)
    mech.stats = st
    mech.__name__ = "haulnet" if gated else "haulnet_ungated"
    return mech
