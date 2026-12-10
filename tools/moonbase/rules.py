"""B-128 (E63): the dispatch rules compared on the Moon Base pack, as plain engine mechanisms.

A mechanism is a function (sim, waiting, free, **kw) -> list of engine Jobs. The four existing rules are in
lunarsim/dispatch.py (inhouse, pooled_greedy, central_assign, marketplace). This file adds, outside lunarsim/ so the
stamped code does not move (LEAD, 5 Dec 2026; it may move into lunarsim/dispatch.py with B-127):

- random_allocation: the baseline of Baima et al. 2024. Each free vehicle, taken in a random order, picks one
  waiting item uniformly at random among the items it can carry alone (any owner's). The draws come from their own
  generator seeded by the run's seed, so the demand and fault streams are the same as under every other rule.
- with_teams(rule, scope): the same rule, plus team lifts for the items no single vehicle of the fleet can carry
  (the 3.5 to 4 t modules of MB-3). After the rule has made its single assignments, each such item, oldest first, is
  given the first pair of still-free vehicles that can lift it (dispatch._team_for, the marketplace's own pairing;
  under Scenario.p5 pairs only). scope "own": both vehicles belong to the item's owner (in-house fleets); "any":
  any owners. Without this the four simple rules could never move a module and their vehicles would have less to
  do than the marketplace's, which would flatter them.
- RULES: the six rules of E63 by name. The sixth, the unlimited-fleet bound, is the marketplace on a fleet no
  demand of the pack can saturate (run_e63.py builds that scenario).
"""
from __future__ import annotations

import math
from typing import Callable, Dict, List

import numpy as np

from lunarsim import dispatch as D
from lunarsim.engine import Job

RNG_TAG = 0x52414E44        # "RAND": the stream of random_allocation, apart from the engine's two streams


def _rng(sim) -> np.random.Generator:
    g = getattr(sim, "_mb_random_rng", None)
    if g is None:
        g = sim._mb_random_rng = np.random.default_rng([int(sim.seed), RNG_TAG])
    return g


def _can_take(sim, v, c) -> bool:
    """The feasibility tests of dispatch._greedy for one vehicle and one item."""
    if not D._feasible_single(v, c) or D._comms_blocked(sim, v, c):
        return False
    if (getattr(sim, "p5", None) is not None and sim.p5.limited(v)
            and not math.isfinite(D._single_job_hours(sim, v, c))):
        return False
    return True


def random_allocation(sim, waiting, free, **kw) -> List[Job]:
    g = _rng(sim)
    left = list(waiting)
    jobs = []
    for i in g.permutation(len(free)):
        v = free[int(i)]
        can = [c for c in left if _can_take(sim, v, c)]
        if not can:
            continue
        c = can[int(g.integers(len(can)))]
        left.remove(c)
        jobs.append(Job([v], [c], [c.dest], note="random"))
    return jobs


def with_teams(rule: Callable, scope: str = "any") -> Callable:
    if scope not in ("any", "own"):
        raise ValueError("scope is 'any' or 'own'")

    def mech(sim, waiting, free, **kw):
        jobs = rule(sim, waiting, free, **kw)
        single_max = max((v.cls.capacity_kg for v in sim.vehicles), default=0.0)
        heavy = [c for c in waiting if c.mass_kg > single_max and not c.stranded]
        if not heavy:
            return jobs
        used = {v.id for j in jobs for v in j.vehicles}
        for c in sorted(heavy, key=lambda c: (c.t_ready, c.id)):
            cands = [v for v in free if scope == "any" or sim.carrier_of.get(c.owner, c.owner) == v.owner]
            team = D._team_for(sim, c, cands, used)
            if team is None:
                continue
            used |= {v.id for v in team}
            jobs.append(Job(team, [c], [c.dest], note="team"))
        return jobs

    mech.__name__ = f"{rule.__name__}_teams_{scope}"
    mech.supports_team = True           # the engine then does not set aside items a pair of the fleet can lift
    return mech


RULES: Dict[str, Callable] = {
    "inhouse": with_teams(D.inhouse, "own"),
    "random": with_teams(random_allocation, "any"),
    "pooled_greedy": with_teams(D.pooled_greedy, "any"),
    "batched": with_teams(D.central_assign, "any"),
    "marketplace": D.marketplace,
    "bound": D.marketplace,
}
