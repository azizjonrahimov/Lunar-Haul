"""What HaulNet sees: one row per offer, one row for the state of the base.

Every feature can be read by a dispatcher at the moment of the decision: the offer itself, the vehicle's own state,
the published landing schedule and the calendar of the night. Nothing hidden inside the simulator is used (the fault
clock, for example, is not: only the exposure, planned hours over the mean hours between faults).

All features are scaled here by fixed constants to the order of one, so the exported model needs no fitted scaler.
The lists OFFER_FEATURES and CONTEXT_FEATURES are written into the model file; site/src/intelligence/haulnet.js reads
them from there.
"""
from __future__ import annotations

import math
from typing import List, Sequence, Tuple

import numpy as np

from ..engine import Job

OFFER_FEATURES = (
    "bid_gap",            # (this bid - the lowest bid) / (|lowest bid| + 1000 USD)
    "bid_rank",           # 0 = the marketplace's pick ... 1 = the last candidate
    "plan_h",             # planned job hours / 24
    "approach_h",         # empty drive to the pickup / 24
    "n_items",            # items in the bundle / 10
    "load_frac",          # bundle mass / vehicle capacity
    "urgent_share",       # share of the bundle's items that are priority 1
    "has_urgent",         # 1 if any item is priority 1
    "oldest_age",         # hours the oldest item has waited / 48 (capped at 4)
    "mean_age",           # mean hours waited / 48 (capped at 4)
    "energy_frac",        # energy the job needs / energy in the pack now (capped at 4)
    "battery_frac",       # pack now / pack full
    "to_dark",            # hours until dark at the vehicle / 100 (capped at 7)
    "dark_slack",         # (hours until dark - planned hours) / 24, clipped to [-3, 3]
    "night_ops",          # 1 if the vehicle can work in the dark
    "teleop",             # 1 if driven from Earth
    "supervised",         # 1 if supervised
    "n_stops",            # stops on the route / 4
    "capacity",           # vehicle capacity / 10 t
    "fault_exposure",     # planned hours / mean hours between faults
    "own_cargo",          # share of the bundle owned by the vehicle's owner's customers
    "landing_soon",       # 1 if a landing is due at the pickup pad within 48 h
    "route_km",           # km of the loaded route / 10
    "left_behind",        # items left waiting at the pickup pad after this bundle / 10 (capped at 4)
)
CONTEXT_FEATURES = (
    "n_waiting",          # waiting items / 40 (capped at 4)
    "urgent_kg",          # waiting priority-1 mass / 5 t (capped at 4)
    "waiting_kg",         # waiting mass / 50 t (capped at 4)
    "free_share",         # free vehicles / fleet
    "fleet",              # fleet size / 10
    "to_night",           # hours until the next night / 100
    "landings_48h",       # landings due in 48 h / 5 (capped at 4)
    "operators",          # operators free / operators
    "n_candidates",       # candidates in this decision / 8
    "mean_age",           # mean waiting age / 48 (capped at 4)
    "is_night",           # 1 if it is night now
)
N_OFFER, N_CONTEXT = len(OFFER_FEATURES), len(CONTEXT_FEATURES)
Offer = Tuple[float, object, list, list]        # (bid, vehicle, bundle, route), as dispatch.marketplace builds them


def _clip(x: float, lo: float, hi: float) -> float:
    return lo if x < lo else hi if x > hi else x


def offer_key(offer: Offer) -> Tuple[int, Tuple[int, ...]]:
    return (offer[1].id, tuple(c.id for c in offer[2]))


def context_features(sim, waiting: Sequence, free: Sequence, n_cand: int) -> np.ndarray:
    t = sim.t
    kg = sum(c.mass_kg for c in waiting)
    kg1 = sum(c.mass_kg for c in waiting if c.priority == 1)
    ages = [t - c.t_ready for c in waiting]
    n_ops = max(sim.sc.n_operators, 1)
    night_now = sim.is_night(t) if sim.illum is None else False
    to_night = (sim.next_night_start(t) - t) if (sim.illum is None and sim.sc.night_fraction > 0) else 700.0
    return np.array([
        _clip(len(waiting) / 40.0, 0, 4), _clip(kg1 / 5000.0, 0, 4), _clip(kg / 50000.0, 0, 4),
        len(free) / max(len(sim.vehicles), 1), len(sim.vehicles) / 10.0, _clip(to_night / 100.0, 0, 7),
        _clip(len(sim.upcoming_landings(48.0)) / 5.0, 0, 4), _clip(sim.operators_available() / n_ops, 0, 1),
        n_cand / 8.0, _clip((sum(ages) / len(ages) if ages else 0.0) / 48.0, 0, 4), 1.0 if night_now else 0.0,
    ], dtype=np.float64)


def offer_features(sim, offer: Offer, rank: int, n_cand: int, best_bid: float, waiting: Sequence) -> np.ndarray:
    bid, v, bundle, route = offer
    t = sim.t
    job = Job([v], list(bundle), list(route))
    plan_h, km, km_empty, e_wh, _ = sim.job_plan(job, t)
    origin = bundle[0].origin
    approach_h = sim.travel_h(v, v.location, origin, False, False, t)
    mass = sum(c.mass_kg for c in bundle)
    n = len(bundle)
    n1 = sum(1 for c in bundle if c.priority == 1)
    ages = [t - c.t_ready for c in bundle]
    to_dark = sim.next_dark(t, v.location) - t
    if not math.isfinite(to_dark):
        to_dark = 700.0
    mtbf = max(v.cls.mtbf_h * sim.sc.mtbf_mult, 1e-6)
    own = sum(1 for c in bundle if sim.carrier_of.get(c.owner, c.owner) == v.owner) / n
    soon = any(pad == origin for _, _, pad in sim.upcoming_landings(48.0))
    ids = {c.id for c in bundle}
    left = sum(1 for c in waiting if c.origin == origin and c.id not in ids)
    if not math.isfinite(plan_h):
        plan_h = 240.0
    return np.array([
        _clip((bid - best_bid) / (abs(best_bid) + 1000.0), 0, 10), rank / max(n_cand - 1, 1), _clip(plan_h / 24.0, 0, 10),
        _clip(approach_h / 24.0, 0, 10), n / 10.0, mass / max(v.cls.capacity_kg, 1.0), n1 / n, 1.0 if n1 else 0.0,
        _clip(max(ages) / 48.0, 0, 4), _clip(sum(ages) / n / 48.0, 0, 4),
        _clip(e_wh / max(v.battery_wh, 1.0), 0, 4), v.battery_wh / max(v.cls.battery_wh, 1.0),
        _clip(to_dark / 100.0, 0, 7), _clip((to_dark - plan_h) / 24.0, -3, 3),
        1.0 if v.cls.night_ops else 0.0, 1.0 if v.autonomy == "teleop" else 0.0,
        1.0 if v.autonomy == "supervised" else 0.0, len(route) / 4.0, v.cls.capacity_kg / 10000.0,
        _clip(plan_h / mtbf, 0, 4), own, 1.0 if soon else 0.0, _clip((km - km_empty) / 10.0, 0, 10),
        _clip(left / 10.0, 0, 4),
    ], dtype=np.float64)


def decision_features(sim, cands: List[Offer], waiting: Sequence, free: Sequence) -> Tuple[np.ndarray, np.ndarray]:
    """(context (N_CONTEXT,), offers (len(cands), N_OFFER)) for one decision; cands sorted by bid, lowest first."""
    best = cands[0][0]
    ctx = context_features(sim, waiting, free, len(cands))
    X = np.stack([offer_features(sim, o, k, len(cands), best, waiting) for k, o in enumerate(cands)])
    return ctx, X
