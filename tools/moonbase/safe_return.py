"""B-131, E65: the safe-return rule (H22). Definitions: paper/atc/PREREG7.md section 21, fixed before any run.

Nothing here changes lunarsim/. The rule is a wrapper with the signature of every dispatch rule, passed to the engine's
`Simulation` as its mechanism (as tools/moonbase/rules.py wraps rules for team lifts). `SafeSim` extends `Simulation`
in two ways that leave a run without the rule unchanged, value for value (tests/test_moonbase_safe_return.py and the
runner's first pin hold it to that):
  * `_p3_leg` returns a drive leg at a percentile of the driving table's own distributions while `safe_plan` is
    asking, and only then; the engine's planner then builds the job from those legs with its own arithmetic (handling,
    team set-up, load factors);
  * `_start_job` notes, for every job the engine starts, whether the stranding counter and the fault counter rose.

Stranding   the engine's event (lunarsim/engine.py `_start_job`): a job of a vehicle that cannot work in the dark,
            started in the light, is still running when the next night begins; the engine holds the vehicle for the
            whole night, adds the night's length to the job and adds one to `night_strandings` (at most one a job).
            No vehicle and no cargo is lost.
The rule    each time the engine asks for jobs, the base rule proposes them and each job is checked. It is refused
            if, on the safe estimate, (a) "dark": some vehicle of it would not be at the job's last stop before the
            next night begins, or (b) "charge": some vehicle would need more energy than one full charge of its
            class. A refused job's items are taken out and the base rule is asked again in the same call, so that a
            shorter job can go. The vehicles stay free, the items stay waiting; the engine asks again at every event
            and at the end of every night.
Safe estimate  the engine's plan of a job that starts now, with every random draw at its 99.9th percentile: each
            drive leg's time and energy at that percentile of the lognormal the driving table gives, the operator
            interventions on the leg at that percentile of its Poisson count; plus the charging time before leaving
            for that energy; plus the daily-limit delay from the engine's own routine (its state is put back). The
            percentile is chosen here; no source gives a margin. No repair time (the variant `repair=True` adds the
            class's repair time once for every vehicle of the job: a description, not the registered rule).
The baseline already carries a weaker night rule: the marketplace (lunarsim/dispatch.py, `night_aware`) does not
award a job whose plan at the mean times ends after the next night begins (checked before a backhaul is added; no
charging time, no daily limit, no percentile). LEAD's dated note in section 21 states it with E63b's stored numbers.

Not supported: the illumination layer (shadow by place). The Moon Base packs have one night for the whole base; with
the layer on `safe_plan` raises, because "before the next night begins" would need the place.
"""
from __future__ import annotations

import math
import os
import sys
from typing import Any, Callable, Dict, List, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from lunarsim import Simulation  # noqa: E402
from lunarsim.engine import INTERVENTION_RECOVERY_S, LUNAR_CYCLE_H  # noqa: E402

Q = 0.999                           # the percentile of every random draw in the safe estimate (PREREG7 section 21, 4)
Z = 3.090232306167813               # the 99.9th percentile of the standard normal
SHADOW_LIMIT_H = {"MB_LTV": 150.0, "MB_PR": 150.0}      # NASA, Ignition briefing, slides 11 and 22; none for MB_LOGI
EPS = 1e-9


def poisson_quantile(lam: float, q: float = Q) -> int:
    """The smallest k with P(N <= k) >= q for a Poisson count of mean lam."""
    if not lam > 0.0:
        return 0
    p = math.exp(-lam)
    c, k = p, 0
    while c < q and k < 10000:
        k += 1
        p *= lam / k
        c += p
    return k


class SafeSim(Simulation):
    """`Simulation` with legs at a percentile on request (`safe_plan`) and a note of every started job. A run that
    never calls `safe_plan` is the engine's run."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self._q: Optional[float] = None
        self.job_log: List[Dict[str, Any]] = []

    # ---------------------------------------------------------------------------------------------- the percentile
    def _p3_leg(self, v, a, b, loaded, team, t, realize):
        r = super()._p3_leg(v, a, b, loaded, team, t, realize)
        if self._q is None or realize or r is None or a == b or getattr(v.cls, "flies", False):
            return r
        light = self.drive.light_bin(t, self.dark(t, a, b) if self.illum is not None
                                     else (self.sc.night_fraction > 0 and self.is_night(t)))
        # the entry the engine drew from (Phase 10: on revision 8 the interpolated column; before, the 4 s column was
        # read here while the engine drew from the interpolated one, so the percentile was too thin)
        e = self._leg_entry(v, a, b, light)
        h = r[0] * math.exp(Z * e["s_t"] - 0.5 * e["s_t"] ** 2)             # mean -> percentile of the lognormal
        h += poisson_quantile(e["lam"], self._q) * (self.rtt_s + INTERVENTION_RECOVERY_S) / 3600.0
        return h, r[1] * math.exp(Z * e["s_e"] - 0.5 * e["s_e"] ** 2), r[2], 0

    def safe_plan(self, job, t: float, repair: bool = False) -> Dict[str, Any]:
        """The safe estimate of `job` started at t, and whether the rule lets it go."""
        if self.illum is not None:
            raise NotImplementedError("the safe-return rule is defined for one night for the whole base")
        if self.drive is None:
            raise NotImplementedError("the safe-return rule reads the driving tables")
        keep = (self._last_segments, self._last_segk, self._last_interventions)
        self._q = Q
        try:
            dur, km, _, e_wh, _ = self._job_plan(job, t, False)
        finally:
            self._q = None
            self._last_segments, self._last_segk, self._last_interventions = keep
        n = len(job.vehicles)
        need = e_wh / n
        charge = sum(max(0.0, need - v.battery_wh) / (v.cls.charge_kw * 1000.0) for v in job.vehicles)
        cap = 0.0
        if self.p5 is not None:                         # the engine's routine; its token state is put back
            tok, h = dict(self.p5._tokens), self.p5.day_cap_h
            cap = self.p5.day_cap_delay(job, km, t)
            self.p5._tokens, self.p5.day_cap_h = tok, h
        rep = sum(v.cls.mttr_h for v in job.vehicles) if repair else 0.0
        total = dur + charge + cap + rep
        dusk = self.next_dark(t)
        why = None
        if any((not v.cls.night_ops) for v in job.vehicles) and t + total > dusk:
            why = "dark"
        elif any(need > v.cls.battery_wh + EPS for v in job.vehicles):
            why = "charge"
        return {"safe_h": total, "drive_h": dur, "charge_h": charge, "day_cap_h": cap, "repair_h": rep,
                "energy_wh_per_vehicle": need, "to_dark_h": dusk - t, "refuse": why}

    # ------------------------------------------------------------------------------------------------- the record
    def _start_job(self, job):
        m = self.metrics
        before = (m.jobs, m.night_strandings, m.faults)
        t0 = self.t
        est = self.safe_plan(job, t0) if self.drive is not None and self.illum is None else None
        super()._start_job(job)
        if m.jobs == before[0]:
            return                                      # not started (no operator, refused by the engine)
        v = job.vehicles[0]
        self.job_log.append({
            "t0": t0, "t1": v.busy_until, "vehicles": [u.id for u in job.vehicles],
            "classes": [u.cls.name for u in job.vehicles],
            "items": len(job.items) + len(job.backhaul),
            "kg": sum(c.mass_kg for c in job.items + job.backhaul),
            "stranded": m.night_strandings - before[1], "faults": m.faults - before[2],
            "safe_h": None if est is None else est["safe_h"], "to_dark_h": None if est is None else est["to_dark_h"],
            "would_refuse": None if est is None else est["refuse"]})


def safe_return(rule: Callable, repair: bool = False, check: bool = True) -> Callable:
    """`rule` with the safe-return check. check=False returns the rule's jobs unchanged (the second pin).
    The wrapper keeps a list of refusals on the simulation: `sim.refusals` (time, reason, the items as
    [id, kg, priority], the safe estimate and the hours to the dark)."""

    def mech(sim, waiting, free, **kw):
        if not check:
            return rule(sim, waiting, free, **kw)
        log = sim.__dict__.setdefault("refusals", [])
        cand = list(waiting)
        for _ in range(len(cand) + 1):
            jobs = rule(sim, cand, free, **kw)
            bad = []
            for j in jobs:
                est = sim.safe_plan(j, sim.t, repair=repair)
                if est["refuse"] is not None:
                    bad.append((j, est))
            if not bad:
                return jobs
            gone = set()
            for j, est in bad:
                items = list(j.items) + list(j.backhaul)
                gone.update(id(c) for c in items)
                log.append({"t": sim.t, "why": est["refuse"], "items": [[c.id, c.mass_kg, c.priority] for c in items],
                            "safe_h": est["safe_h"], "to_dark_h": est["to_dark_h"],
                            "classes": [v.cls.name for v in j.vehicles]})
            cand = [c for c in cand if id(c) not in gone]
        return []

    mech.__name__ = f"{getattr(rule, '__name__', 'rule')}_safe_return{'_repair' if repair else ''}" + \
                    ("" if check else "_off")
    for a in ("supports_team", "anticipates", "regime"):
        if hasattr(rule, a):
            setattr(mech, a, getattr(rule, a))
    return mech


def night_hours(sim) -> float:
    return float(sim.sc.night_fraction) * LUNAR_CYCLE_H


def daylight_overlap(sim, t0: float, t1: float) -> float:
    """Hours of [t0, t1] (cut at the horizon) that are not in a night of the engine's one-night model."""
    H = float(sim.sc.horizon_h)
    t1 = min(t1, H)
    if t1 <= t0:
        return 0.0
    day = (1.0 - float(sim.sc.night_fraction)) * LUNAR_CYCLE_H
    out, c = 0.0, math.floor(t0 / LUNAR_CYCLE_H)
    while c * LUNAR_CYCLE_H < t1:
        a, b = c * LUNAR_CYCLE_H, c * LUNAR_CYCLE_H + day
        out += max(0.0, min(b, t1) - max(a, t0))
        c += 1
    return out
