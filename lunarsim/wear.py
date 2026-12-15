"""Phase 10, opt-in: faults that can be foreseen (Scenario.wear; research_notes/phase10/R2_wear_faults.md).

The published engine draws a vehicle's next fault from an exponential in driving hours: memoryless, the same on a
level road empty as up a 15 degree slope fully loaded (engine.py, `next_fault_h`). Nothing a dispatcher can see
predicts it. Under Scenario.wear (None = unchanged, byte-identical results) faults come from two causes instead:

- **wear**: at each repair a vehicle draws a wear life W ~ Weibull(beta, eta) in wear-hours and its wear age is reset
  to 0. Driving adds wear age at a rate a per driving hour (an accelerated-failure-time "wear age"):
      a = w_b (N/N0)^3 + w_d (T/T0)^3.38, capped at `cap`
  N = normal load on the wheels (bearings, ISO 281: life ~ load^-3), T = drive torque (gears, Townsend, Coy and Zaretsky,
  NASA: life ~ load^-3.38). With the payload share r = load / capacity and an empty mass equal to the rated payload
  (Assumed: the engine has no vehicle masses), N/N0 = (1 + r)/2 cos(theta) and T/T0 = (1 + r)/2 (C_rr cos(theta) +
  sin(theta)) / C_rr, so a = 1 at rated payload on level ground. theta per edge from the world's slope class (flat
  2.5, moderate 7.5, steep 15 degrees: the middles of world.SLOPE_FACTORS' bands).
- **random**: a share f_r of faults stays memoryless (electronics, causes never found, as Opportunity's actuators), at
  rate f_r / MTBF per driving hour, on its own clock.

eta = calib x MTBF x mtbf_mult / ((1 - f_r) Gamma(1 + 1/beta)): with calib = 1 a vehicle always at a = 1 fails as
often as today. `calib` is set (PREREG10 section C) so that faults per driving hour on the calibration runs match the
published model within 2 %.

Its random draws come from its own generator (seed + 700_001), so with the switch off nothing changes. With it on,
the engine's own streams are still seeded as before (the cargo stream is the same), but the operations stream also
serves driving times and landings, and those draws follow a different course of events once a fault falls elsewhere.
With f_r = 1 the model is the published one in distribution (a regression check, tests/test_wear.py).
"""
from __future__ import annotations

import math
from typing import Any, Dict, Iterable, List, Optional, Sequence

import numpy as np

DEFAULTS: Dict[str, Any] = {
    "beta": 2.0,          # Weibull shape (MIL-HDBK-217F motor bearings: 3; ISO 281 bearings: ~1.1; mixed modes: 2)
    "f_random": 0.3,      # share of faults that stay memoryless (Assumed)
    "w_bearing": 0.4,     # weight of the normal-load (bearing) term (Assumed)
    "w_drive": 0.6,       # weight of the torque (gear) term (Assumed)
    "p_bearing": 3.0,     # ISO 281 ball bearings
    "p_drive": 3.38,      # Townsend, Coy and Zaretsky (NASA): automotive transmission gears
    "crr": 0.1,           # rolling resistance on regolith (Assumed)
    "cap": 10.0,          # largest wear rate (Assumed: gear life follows a cube-mean load, not peaks)
    "empty_to_payload": 1.0,   # empty mass / rated payload (Assumed)
    "slope_deg": {"flat": 2.5, "moderate": 7.5, "steep": 15.0},
    "calib": 1.0,         # set by calibration (PREREG10 section C)
}


def params(sc) -> Optional[Dict[str, Any]]:
    w = getattr(sc, "wear", None)
    if w is None:
        return None
    p = dict(DEFAULTS)
    p.update({k: v for k, v in dict(w).items() if k != "note"})
    p["slope_deg"] = {**DEFAULTS["slope_deg"], **dict(p.get("slope_deg") or {})}
    return p


class WearModel:
    def __init__(self, p: Dict[str, Any], world, seed: int):
        self.p = p
        self.world = world
        self.rng = np.random.default_rng(int(seed) + 700_001)
        self._edge_a: Dict[Any, float] = {}
        b = float(p["beta"])
        self._gamma = math.gamma(1.0 + 1.0 / b)

    # ---- the wear rate ----
    def rate(self, theta_deg: float, load_share: float) -> float:
        p = self.p
        th = math.radians(theta_deg)
        m = (p["empty_to_payload"] + max(0.0, load_share)) / (p["empty_to_payload"] + 1.0)
        n = m * math.cos(th)
        t = m * (p["crr"] * math.cos(th) + math.sin(th)) / p["crr"]
        return min(p["cap"], p["w_bearing"] * n ** p["p_bearing"] + p["w_drive"] * t ** p["p_drive"])

    def leg_rate(self, a: str, b: str, load_share: float) -> float:
        """Time-weighted wear rate of driving from site a to b along the world's path, with this share of the payload."""
        if a == b:
            return self.rate(0.0, load_share)
        path = self.world.path(a, b) if hasattr(self.world, "path") else [a, b]
        num = den = 0.0
        for u, v in zip(path, path[1:]):
            e = self.world.edges.get((u, v))
            if e is None:
                continue
            w = e.get("time_cost", e.get("dist", 1.0))
            num += w * self.rate(self.p["slope_deg"].get(e.get("slope", "flat"), 2.5), load_share)
            den += w
        return num / den if den > 0 else self.rate(self.p["slope_deg"]["flat"], load_share)

    def job_rate(self, v, segments: Optional[Sequence[Sequence[Any]]]) -> float:
        """Mean wear rate over a job's driving segments ([from, to, t0, t1, kg on board], from != to)."""
        cap = max(float(v.cls.capacity_kg), 1.0)
        num = den = 0.0
        for s in segments or ():
            if s[0] == s[1]:
                continue
            h = max(0.0, float(s[3]) - float(s[2]))
            num += h * self.leg_rate(s[0], s[1], float(s[4]) / cap)
            den += h
        return num / den if den > 0 else self.rate(self.p["slope_deg"]["flat"], 0.0)

    # ---- the clocks of one vehicle ----
    def eta(self, v, mtbf_mult: float) -> float:
        return self.p["calib"] * v.cls.mtbf_h * mtbf_mult / (max(1e-9, 1.0 - self.p["f_random"]) * self._gamma)

    def init(self, v, mtbf_mult: float) -> None:
        v.wear_age = 0.0
        v.wear_life = float(self.eta(v, mtbf_mult) * self.rng.weibull(self.p["beta"])) if self.p["f_random"] < 1 else math.inf
        v.wear_rand_h = self._rand(v, 0.0, mtbf_mult)
        v.wear_repairs = 0

    def _rand(self, v, at_h: float, mtbf_mult: float) -> float:
        f = self.p["f_random"]
        return at_h + (float(self.rng.exponential(v.cls.mtbf_h * mtbf_mult / f)) if f > 0 else math.inf)

    def check(self, v, driving_h: float, a: float):
        """Does a drive of driving_h hours at wear rate a fault this vehicle? -> (hours into the drive, cause) or None."""
        to_wear = (v.wear_life - v.wear_age) / a if a > 0 else math.inf
        to_rand = v.wear_rand_h - v.hours_driving
        first = min(to_wear, to_rand)
        if first >= driving_h:
            return None
        return max(0.0, first), ("wear" if to_wear <= to_rand else "random")

    def after(self, v, driving_h: float, a: float, hit, mtbf_mult: float) -> None:
        """Advance the clocks over a drive (hit: the result of check, or None). A wear fault is repaired: wear age 0,
        a new life; a random fault leaves the wear as it is. The rest of the drive after a fault is not counted."""
        if hit is None:
            v.wear_age += a * driving_h
            return
        at, cause = hit
        v.wear_repairs += 1
        if cause == "wear":
            v.wear_age = 0.0
            v.wear_life = float(self.eta(v, mtbf_mult) * self.rng.weibull(self.p["beta"]))
        else:
            v.wear_age += a * at
        v.wear_rand_h = self._rand(v, v.hours_driving + driving_h, mtbf_mult)

    def features(self, v, mtbf_mult: float) -> Dict[str, float]:
        """What a dispatcher can see of a vehicle's wear: its wear age as a share of its class's scale."""
        return {"wear_age_h": float(getattr(v, "wear_age", 0.0)), "wear_age_rel": float(getattr(v, "wear_age", 0.0)) / self.eta(v, mtbf_mult)}
