"""The forward-looking teacher (rollout expert) and the data it leaves behind.

The marketplace prices one job at a time. Whether a pick was good shows only later: did the other vehicle then stand
idle, did the urgent crate wait behind a slow bundle, was the rover caught by the night? So the teacher asks the
simulator itself. At a decision it

1. takes the marketplace's candidates (the K lowest bids over every vehicle and seed item),
2. copies the simulation once per candidate (same random streams: the same faults and landings in every copy),
3. commits that candidate, lets the plain marketplace run the next HORIZON_H hours,
4. scores the copy by the priority-weighted hours cargo spent waiting inside that window.

The label of candidate k is cost_k - cost_0, where candidate 0 is the marketplace's own pick: below zero means "this
would have been better than what the marketplace does".

Our earlier learned bid (lunarsim/atc/learned.py, paper P1) imitated a teacher that looked one job ahead, and did not
beat the hand rule. This teacher looks a week ahead; that is the difference.

The cost is the waiting only, weighted like the scenario's value of time (priority 1 : 2 : 3 = 5 : 1 : 0.1). Energy
and operator time are not in it; they are reported beside it in the evaluation.
"""
from __future__ import annotations

import copy
import math
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np

from .. import dispatch as D
from . import features as F

HORIZON_H = 168.0
K_CAND = 6
PRIORITY_W = {1: 5.0, 2: 1.0, 3: 0.1}
_SHARED = ("world", "sites", "drive", "landing", "sc", "landing_schedule", "mechanism")


def clone(sim):
    """A copy of the simulation that shares what never changes (terrain, tables, the scenario, cargo already
    delivered) and copies the rest. About ten times faster than copy.deepcopy(sim), and it replays identically."""
    memo = {}
    for name in _SHARED:
        o = getattr(sim, name, None)
        if o is not None:
            memo[id(o)] = o
    for v in sim.vehicles:
        memo[id(v.cls)] = v.cls
    t = sim.t
    for c in sim.all_cargo:                 # delivered and done: nothing writes to these again
        if c.t_delivered is not None and c.t_delivered <= t:
            memo[id(c)] = c
    return copy.deepcopy(sim, memo)


def window_cost(sim, t0: float, t1: float) -> float:
    """Priority-weighted hours that cargo spent ready and not yet delivered inside [t0, t1]."""
    J = 0.0
    for c in sim.all_cargo:
        if c.stranded or getattr(c, "lost", False) or c.t_ready >= t1:
            continue
        end = c.t_delivered if c.t_delivered is not None else math.inf
        if end <= t0:
            continue
        J += PRIORITY_W.get(c.priority, 0.1) * (min(end, t1) - max(c.t_ready, t0))
    return J


def candidates(offers: Sequence[F.Offer], k: int = K_CAND) -> List[F.Offer]:
    """The k lowest bids, one per (vehicle, bundle); the first is the marketplace's own pick (first lowest bid)."""
    seen, out = set(), []
    for o in sorted(offers, key=lambda o: o[0]):            # stable: ties keep the auction's own order
        key = F.offer_key(o)
        if key in seen:
            continue
        seen.add(key)
        out.append(o)
        if len(out) >= k:
            break
    return out


def _mark(fn: Callable) -> Callable:
    fn.supports_team = True
    fn.anticipates = True
    return fn


def with_selector(choose: Callable, **base) -> Callable:
    """The marketplace with `choose(sim, cands, state) -> index` deciding each auction round. state: {"serial",
    "round", "taken" (item ids awarded earlier in this call), "keys" (the picks of this call so far)}.
    choose returning 0 every time is the marketplace itself, job for job (tests/test_haulnet.py)."""
    st = {"serial": None, "round": 0, "taken": set(), "keys": [], "all": []}

    def adjust(sim, v, bundle, route, bid):
        st["all"].append((bid, v, bundle, route))
        return bid

    def selector(sim, offers):
        serial = getattr(sim, "_dispatch_serial", None)
        if serial != st["serial"]:
            st.update(serial=serial, round=0, taken=set(), keys=[])
        cands = candidates(st["all"])
        st["all"] = []
        if not cands:
            return []
        i = int(choose(sim, cands, st))
        pick = cands[i if 0 <= i < len(cands) else 0]
        st["round"] += 1
        st["keys"].append(F.offer_key(pick))
        st["taken"].update(c.id for c in pick[2])
        return [pick]

    def mech(sim, waiting, free, **kw):
        st["all"] = []
        args = dict(base)
        args.update(kw)
        return D.marketplace(sim, waiting, free, selector=selector, bid_adjust=adjust, **args)

    return _mark(mech)


def forced(keys: Sequence[Tuple], **base) -> Callable:
    """The marketplace, except that the first rounds of its first call award the offers named by `keys`."""
    first = {"serial": None}

    def choose(sim, cands, st):
        if first["serial"] is None:
            first["serial"] = st["serial"]
        if st["serial"] == first["serial"] and st["round"] < len(keys):
            want = keys[st["round"]]
            for i, o in enumerate(cands):
                if F.offer_key(o) == want:
                    return i
        return 0
    return with_selector(choose, **base)


def rollout_cost(sim, keys: Sequence[Tuple], horizon_h: float = HORIZON_H, **base) -> float:
    """Cost over the next horizon_h hours if this dispatch call awards `keys` first and the marketplace does the rest.
    Called from inside a dispatch call: the copy runs the same call again, with the picks forced."""
    c = clone(sim)
    c.mechanism = forced(keys, **base)
    c.mech_kwargs = {}
    c.p8_job_log = None
    c.record_trace = False
    t0 = c.t
    c._dispatch()
    c.run_until(t0 + horizon_h)
    return window_cost(c, t0, t0 + horizon_h)


def _waiting_now(sim, st) -> list:
    return [c for c in sim.waiting if not c.stranded and c.id not in st["taken"]]


def collector(store: List[dict], rng: np.random.Generator, p_label: float = 1.0, policy: str = "marketplace",
              epsilon: float = 0.0, horizon_h: float = HORIZON_H, t_from: float = 0.0, t_to: float = math.inf,
              min_gap: float = 0.0, **base) -> Callable:
    """A mechanism that records labelled decisions into `store` while it runs.

    policy "marketplace": the marketplace's pick is taken (with probability epsilon a random candidate, so that
    states the marketplace alone would never reach are seen too). policy "expert": the candidate with the lowest
    rollout cost is taken (only if lower by more than min_gap; ties and near-ties stay with the marketplace).
    Decisions with one candidate are not labelled; with policy "expert" every decision with two or more inside
    [t_from, t_to] is rolled out."""
    def choose(sim, cands, st):
        inside = t_from <= sim.t <= t_to
        if len(cands) < 2 or not inside:
            return 0
        label = policy == "expert" or rng.random() < p_label
        if not label:
            return int(rng.integers(len(cands))) if (epsilon > 0 and rng.random() < epsilon) else 0
        waiting = _waiting_now(sim, st)
        free = list({o[1].id: o[1] for o in cands}.values())
        ctx, X = F.decision_features(sim, cands, waiting, free)
        costs = [rollout_cost(sim, st["keys"] + [F.offer_key(o)], horizon_h, **base) for o in cands]
        y = np.array(costs) - costs[0]
        if policy == "expert":
            i = int(np.argmin(y))
            i = i if y[i] < -min_gap else 0
        else:
            i = int(rng.integers(len(cands))) if (epsilon > 0 and rng.random() < epsilon) else 0
        store.append({"t": sim.t, "ctx": ctx, "X": X, "cost": np.array(costs), "y": y, "chosen": i,
                      "keys": [F.offer_key(o) for o in cands], "round": st["round"]})
        return i
    return with_selector(choose, **base)


def job_recorder(store: List[dict], inner: Callable) -> Callable:
    """Wrap a mechanism so that the features of every job it returns are kept; joined afterwards with the engine's
    job log (Simulation.p8_job_log) they are the labels of the time-band and risk heads. Works for any rule (the random
    and night-blind rules are used on purpose: the marketplace alone almost never strands a rover)."""
    def mech(sim, waiting, free, **kw):
        jobs = inner(sim, waiting, free, **kw)
        if jobs:
            wl = [c for c in waiting]
            for j in jobs:
                if len(j.vehicles) != 1 or not j.items:
                    continue
                o = (0.0, j.vehicles[0], j.items, j.route)
                ctx = F.context_features(sim, wl, free, 1)
                x = F.offer_features(sim, o, 0, 1, 0.0, wl)
                store.append({"t": sim.t, "veh": j.vehicles[0].id, "ctx": ctx, "x": x})
        return jobs
    for a in ("supports_team", "anticipates"):
        if hasattr(inner, a):
            setattr(mech, a, getattr(inner, a))
    return mech


def join_outcomes(rows: List[dict], job_log: List[dict]) -> List[dict]:
    """Attach to each recorded job what the engine made of it: realised / planned hours, caught by the night, fault."""
    by = {(round(j["t"], 9), j["veh"]): j for j in job_log}
    out = []
    for r in rows:
        j = by.get((round(r["t"], 9), r["veh"]))
        if j is None or j["plan_h"] <= 0:
            continue
        out.append({"ctx": r["ctx"], "x": r["x"], "ratio": j["dur_h"] / j["plan_h"],
                    "night": 1.0 if j["night_h"] > 0 else 0.0, "fault": 1.0 if j["fault"] else 0.0})
    return out
