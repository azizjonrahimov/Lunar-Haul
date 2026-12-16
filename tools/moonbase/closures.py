"""B-127: landing and lift-off closures on the Moon Base pack, with the terrain rule R5-T beside the engine's radius rule.

Nothing here changes lunarsim/. `ClosureSim` extends the engine's `Simulation` through hooks the engine already has:
`sim.plume` (which places are inside, the shelter, the staging site), `job_plan` (where the Phase 4 link waits are
inserted too; here the waits on the road), `_reposition`, `_plume_start` and `_schedule_demand`. Two consequences
(LEAD, 5 Dec 2026; PREREG7 section 17):
  * the terrain rule exists only in this class. No scenario file on disk carries it, and the stock engine
    (`python -m lunarsim`, the service) does not know it;
  * the class overrides methods whose names start with an underscore, so tests/test_moonbase_closures.py pins it:
    with rule "radius" and no lift-offs it must give the engine's own summary, value for value.

Definitions (PREREG7 section 17, fixed before any E62 run):
Window    [t - T, t + T] around a touchdown, and around the lift-off of a crewed lander from its pad after the
          crew's stay. T is rule R5 of Phases 5 and 6 (experiments/phase5/run_phase5.py E43_PLUME, imported by the
          runner, not typed here); assumed, no source prints a closing time.
Place     a site of the world, a pad, or one sample (every 100 m) of the engine's road samples
          (data/comms/<terrain>/earth_link-v1-samples.json.gz); a leg's samples are in route order.
Radius    the engine's rule, unchanged: the pad is closed in its window, idle vehicles at sites inside R drive to the
          shelter, jobs are held so that no pad visit falls in a window. It does not stop a vehicle that is driving
          on a road inside R.
Terrain   a place is closed in a window of pad P iff E60's routine gives a 2 m vehicle a direct path from P in the
          band (0-6 degrees registered) and the place is within the range limit; "unknown" counts as closed. The
          shelter of a pad is the nearest site with no direct path from it, the staging site likewise. A job is
          planned so that no vehicle is at a closed place during a window: it waits at the last open place on its
          route until the window ends; if there is no open place before the conflict (the job starts at a closed
          site), or the place it would wait at is closed by another pad's window, the job is not started and its
          vehicles stay free. Idle vehicles at a closed site leave before the window opens (LEAD_FACTOR
          times the longest planned drive to the shelter ahead of it; assumed), and from that moment no job may
          end at a closed site and no reposition may pass through one. A vehicle that was busy then is asked again
          when it is free; one that can no longer reach the shelter before the window opens stays where it is
          (driving through closed road during the window would not take it out of a direct path any sooner), and
          so does one that cannot drive in the dark. Each such case is recorded with its reason.
Counters  road-hours closed: kilometres of road closed (distinct road samples x 0.1 km; where the planner drew
          the two directions of a leg apart both count) x the window's hours, summed over the windows inside the
          horizon; under the radius rule the samples within R of the pad. Vehicle-hours sheltering: the engine's
          stand-down vehicle-hours plus the waits on the road the terrain rule adds. Vehicle-steps with a direct
          path: one step = one vehicle at one place during a window of pad P, the place having a direct path from
          P by the registered definition (0-6 degrees, 2 m) whatever rule is running; a stay counts once per
          window. Beside it the same in vehicle-hours and the vehicles at such a place at the instant of touchdown
          or lift-off. Positions come from the engine's movement records (every job and every reposition); between
          records a vehicle stands where its last record left it. Each step is also sorted by what the vehicle
          was doing: driving on a road; standing at a site because it cannot drive in the dark; standing at a
          site inside a job or a reposition that was in hand as the window opened (loading, unloading, an
          arrival, and the engine's fault recovery or night hibernation, which it books at the job's last stop);
          standing at a site held busy by the engine with no movement record (a block of other duty, a wait for
          an operator); standing at a site free to move. The steps at the pad of the window itself are also
          counted. No rule here moves a vehicle the engine holds busy: the engine's own evacuation skips it.
Sheltering the engine's stand-down vehicle-hours are the drives to the shelter and back and the hours jobs are
          held at their start; the time a vehicle stands at the shelter while the window is open is not in them,
          so the counter hardly moves with the closing time.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from lunarsim import Simulation
from lunarsim import phase3 as P3

BAND = "0-6"                 # registered (PREREG7 section 9, H19 restated)
HEIGHT_M = 2.0               # a rover (PREREG7 10.5)
LEAD_FACTOR = 1.25           # ASSUMED: idle vehicles leave this many planned drive times before the window opens
SLACK_H = 24.0               # a plan is checked when a window lies within this time of it
EPS = 1e-9
PLACES_FORMAT = "lunarhaul-closure-places"
# B-139, PREREG7 section 19 (a description added after the results; it decides nothing). Kept out of the module text
# above, whose paragraphs are copied into the results file as they are.
S2 = "direct_path_steps_sites_by_E60"
SECOND_COUNT = (
    "The second count of vehicle-steps (PREREG7 section 19). The registered count (Counters, c) reads the state of "
    "every place from the places file, where a place beyond the 3,000 m range limit is not assessed and counts as "
    "having no direct path. The second count is the same count with every fixed site judged by E60's own state for "
    "that site and pad (results/E60_ejecta_shadow.json, baseline.<pad>.fixed_sites: a direct path for a 2 m asset "
    "in the 0 to 6 degree band if the critical height is at most 2 m or unknown), whatever the range limit; road "
    "samples and pads keep the state of the places file, so road samples beyond the limit stay not assessed. "
    "'Added' steps are those the second count has and the registered count has not; 'at the shelter' are the added "
    "steps at the site the run's own rule uses as the shelter of the window's pad; 'sent there by the rule' are those "
    "of them made by a vehicle the terrain rule moved to the shelter before that window (its evacuation record; the "
    "radius rule keeps no such record, so the number is 0 there).")


class Places:
    """The places of one terrain and pad set, the legs between them and the critical height of each place from each
    pad (E60's routine). critical_height_m[pad][band][i]: a number (a direct path iff it is <= the asset's height),
    None (no direct path at any height), "unknown" (a ray leaves the tile) or "far" (beyond the range limit)."""

    def __init__(self, doc: Dict[str, Any]):
        if doc.get("format") != PLACES_FORMAT:
            raise ValueError("not a closure places file")
        self.doc = doc
        self.ids: List[str] = list(doc["place_ids"])
        self.xy = {p: (float(x), float(y)) for p, (x, y) in zip(self.ids, doc["place_xy_m"])}
        self.legs: Dict[str, List[str]] = doc["legs"]
        self.pads: Dict[str, Tuple[float, float]] = {k: tuple(v) for k, v in doc["pads"].items()}
        self.sample_km = float(doc["sample_spacing_m"]) / 1000.0
        self.road = frozenset(p for p in self.ids if p.startswith("s:"))
        self._closed: Dict[Tuple[str, str, float], frozenset] = {}
        self._within: Dict[Tuple[str, float], frozenset] = {}

    def closed_set(self, pad: str, band: str = BAND, height_m: float = HEIGHT_M) -> frozenset:
        key = (pad, band, float(height_m))
        if key not in self._closed:
            crit = self.doc["critical_height_m"][pad][band]
            self._closed[key] = frozenset(p for p, c in zip(self.ids, crit)
                                          if c == "unknown" or (c is not None and c != "far" and c <= height_m))
        return self._closed[key]

    def closed(self, pad: str, place: str, band: str = BAND, height_m: float = HEIGHT_M) -> bool:
        return place in self.closed_set(pad, band, height_m)

    def within(self, pad: str, radius_m: float) -> frozenset:
        key = (pad, float(radius_m))
        if key not in self._within:
            px, py = self.pads[pad]
            self._within[key] = frozenset(p for p, (x, y) in self.xy.items() if math.hypot(x - px, y - py) < radius_m)
        return self._within[key]

    def leg(self, a: str, b: str) -> List[str]:
        """The places a vehicle passes from a to b, end points included; the two ends alone if the samples file has
        no such leg."""
        return self.legs.get(f"{a}->{b}") or [a, b]

    def road_km(self, places) -> float:
        return self.sample_km * sum(1 for p in places if p in self.road)


class TerrainPlume(P3.PlumeModel):
    """The engine's closure model with "inside" read from the direct paths, not from a radius."""

    def __init__(self, spec, sites, world, closed_for):
        super().__init__(spec, sites, world)
        self.closed_for = closed_for

    def inside(self, site: str, pad: str) -> bool:
        return site in self.closed_for(pad)

    def _nearest_open(self, pad: str) -> Optional[str]:
        open_ = [s for s in self.world.names if s != pad and not self.inside(s, pad)]
        return min(open_, key=lambda s: self.sites.dist_km(s, pad)) if open_ else None

    def staging_site(self, pad: str) -> Optional[str]:
        if pad not in self._staging:
            self._staging[pad] = self._nearest_open(pad)
        return self._staging[pad]

    def shelter(self, pad: str) -> Optional[str]:
        if pad not in self._shelter:
            self._shelter[pad] = self._nearest_open(pad)
        return self._shelter[pad]


class _Trace(list):
    """The engine's movement records, each with the timeline of every vehicle in it."""

    def __init__(self, sim):
        super().__init__()
        self.sim = sim

    def append(self, rec):
        s = self.sim
        tls = {}
        if rec.get("kind") == "reposition":
            tls[rec["veh"]] = s.timeline(rec["segments"])
        else:
            plan = s._plan if (s._plan and s._plan["veh"] == rec["veh"]) else None
            for vid in rec.get("team") or [rec["veh"]]:
                if plan and vid in plan["by"]:
                    tl = [list(e) for e in plan["by"][vid][0]]
                    s.road_waits.extend((vid,) + tuple(w) for w in plan["by"][vid][1])
                else:
                    tl = s.timeline(s._last_segments.get(vid) or rec["segments"])
                if tl:
                    if tl[0][1] > rec["t0"] + EPS:               # held at the start before the plan began
                        tl.insert(0, [tl[0][0], rec["t0"], tl[0][1], -1])
                    if tl[-1][2] > rec["t1"] + 1e-6:
                        s.plan_mismatches += 1
                    tl[-1][2] = max(tl[-1][2], rec["t1"])        # fault recovery or hibernation at the last stop
                tls[vid] = tl
            s._plan = None
        rec["timelines"] = tls
        super().append(rec)


class ClosureSim(Simulation):
    """The engine with lift-off windows and, for rule "terrain", the terrain closure rule (see the module text)."""

    def __init__(self, sc, mechanism, *, rule: str, places: Places, band: str = BAND, ascents: bool = True,
                 stay_h: Optional[float] = None, lead_factor: float = LEAD_FACTOR, limit_m: Optional[float] = None,
                 seed: Optional[int] = None, mech_kwargs: Optional[dict] = None):
        if rule not in ("radius", "terrain"):
            raise ValueError("rule must be 'radius' or 'terrain'")
        if sc.plume is None:
            raise ValueError("ClosureSim needs Scenario.plume (the closing time, and the radius of the radius rule)")
        if ascents and stay_h is None:
            raise ValueError("lift-offs need the crew's stay in hours")
        self.rule, self.places, self.band, self.ascents = rule, places, band, bool(ascents)
        self.stay_h, self.lead_factor = stay_h, float(lead_factor)
        self.limit_m = None if limit_m is None else float(limit_m)     # a description: the terrain rule cut at a radius
        self._closed_for: Dict[str, frozenset] = {}
        self.ascent_times: List[Tuple[float, str]] = []
        self.lead: Dict[Tuple[float, float, str], float] = {}
        self.road_waits: List[tuple] = []          # (vehicle, place, from, to, pad) of committed jobs
        self.refused_repositions = 0
        self.refused_jobs = 0
        self._last_by: Dict[int, tuple] = {}
        self.evac_log: List[tuple] = []            # (time, pad, vehicle, site, what became of it), terrain rule
        self.window_log: List[tuple] = []          # (time, pad, {vehicle: (busy, cannot drive in the dark)})
        self.plan_mismatches = 0
        self._plan: Optional[dict] = None
        self._evac = False
        self._wins: List[tuple] = []
        mk = dict(mech_kwargs or {})
        mk["trace"] = True
        super().__init__(sc, mechanism, seed=seed, mech_kwargs=mk)
        self.trace = _Trace(self)
        self._home = {v.id: v.location for v in self.vehicles}

    # ---- setup -----------------------------------------------------------------------------------------------
    def closed_for(self, pad: str) -> frozenset:
        """The places the terrain rule closes in a window of this pad."""
        if pad not in self._closed_for:
            c = self.places.closed_set(pad, self.band)
            self._closed_for[pad] = c if self.limit_m is None else c & self.places.within(pad, self.limit_m)
        return self._closed_for[pad]

    def _init_phase3(self):
        super()._init_phase3()
        if self.rule == "terrain":
            self.plume = TerrainPlume(self.sc.plume, self.sites, self.world, self.closed_for)

    def _schedule_demand(self):
        super()._schedule_demand()
        T, H = self.plume.T, float(self.sc.horizon_h)
        if self.ascents:
            for t_land, lt, pad in self.landing_schedule:
                if lt.name == "CREW" and t_land + self.stay_h < H:
                    t_up = t_land + self.stay_h
                    self.plume.add(t_up, pad)
                    self._push(max(0.0, t_up - T), "PLUME", pad)
                    if self.plume.return_after:
                        self._push(t_up + T, "PLUME_END", pad)
                    self.ascent_times.append((t_up, pad))
        if self.rule == "terrain":
            for w in list(self.plume.windows):
                L = self._lead_h(w)
                self.lead[w] = L
                self._wins.append((w[0], w[1], w[2], L, self.closed_for(w[2])))
                if L > 0:
                    self._push(max(0.0, w[0] - L), "PLUME", w[2])

    def _lead_h(self, w) -> float:
        """How long before the window idle vehicles at closed sites start for the shelter."""
        pad = w[2]
        shelter = self.plume.shelter(pad)
        if shelter is None:
            return 0.0
        worst = 0.0
        for s in self.world.names:
            if s == shelter or not self.plume.inside(s, pad):
                continue
            for v in self.vehicles:
                h = self.travel_h(v, s, shelter, False, False, max(0.0, w[0]))
                if math.isfinite(h):
                    worst = max(worst, h)
        return self.lead_factor * worst

    # ---- where a vehicle is --------------------------------------------------------------------------------------
    def timeline(self, segs: Sequence[Sequence]) -> List[list]:
        """[place, t_in, t_out, segment index] for the engine's segments [a, b, t0, t1, load]: on a drive the vehicle
        is at sample i of the leg at t0 + i (t1 - t0) / (n - 1) and holds it for half a step either side."""
        out: List[list] = []
        for k, (a, b, t0, t1, _) in enumerate(segs):
            if a == b or t1 <= t0:
                els = [(b, t0, t1)]
            else:
                pl = self.places.leg(a, b)
                n = len(pl)
                dt = (t1 - t0) / (n - 1)
                els = [(p, max(t0, t0 + (i - 0.5) * dt), min(t1, t0 + (i + 0.5) * dt)) for i, p in enumerate(pl)]
            for p, x, y in els:
                if out and out[-1][2] < x:
                    out[-1][2] = x                               # a gap: the vehicle stays where it was
                if out and out[-1][0] == p and out[-1][3] == k:
                    out[-1][2] = y
                else:
                    out.append([p, x, y, k])
        return out

    def _conflict(self, place: str, a: float, b: float, final: bool):
        for w0, w1, pad, lead, closed in self._wins:
            if a < w1 - EPS and b > (w0 - lead if final else w0) + EPS and place in closed:
                return w0, w1, pad
        return None

    def _avoid(self, tl: List[list]) -> Tuple[List[list], List[tuple]]:
        """The timeline with waits put in so that the vehicle is at no closed place during a window: it waits at the
        last place on its way that is open for that pad (its starting place if there is none) until the window ends.
        The first element is where the vehicle already is and is never moved."""
        out: List[list] = []
        waits: List[tuple] = []
        D, i, n, guard = 0.0, 0, len(tl), 0
        while i < n:
            guard += 1
            if guard > 50 * (n + 1):                             # left as planned; the measurement will show it
                out.extend([p, a + D, b + D, k] for p, a, b, k in tl[i:])
                break
            p, a, b, k = tl[i]
            a, b = a + D, b + D
            w = self._conflict(p, a, b, i == n - 1) if i > 0 else None
            if w is None:
                out.append([p, a, b, k])
                i += 1
                continue
            _, w1, pad = w
            closed = self.closed_for(pad)
            j = len(out) - 1
            while j > 0 and out[j][0] in closed:
                j -= 1
            del out[j + 1:]
            if w1 > out[j][2]:
                waits.append((out[j][0], out[j][2], w1, pad))
                out[j][2] = w1
            i = j + 1
            D = w1 - tl[i][1]
        return out, waits

    def _near_window(self, t0: float, t1: float) -> bool:
        return any(w1 > t0 and w0 - lead < t1 + SLACK_H for w0, w1, _, lead, _ in self._wins)

    # ---- the engine's hooks --------------------------------------------------------------------------------------
    def job_plan(self, job, t_start: float, realize: bool = False):
        r = super().job_plan(job, t_start, realize)
        self._last_by = {}
        if self.rule != "terrain" or not math.isfinite(r[0]) or not self._near_window(t_start, t_start + r[0]):
            if realize:
                self._plan = None
            return r
        d_max, by = 0.0, {}
        for v in job.vehicles:
            segs = self._last_segments.get(v.id)
            if not segs:
                continue
            tl = self.timeline(segs)
            new, waits = self._avoid(tl)
            held = {w[0] for w in waits}
            unresolved = any(self._conflict(p_, a, b, i == len(new) - 1) for i, (p_, a, b, _) in enumerate(new)
                             if i > 0 or p_ in held)
            if waits:
                d_max = max(d_max, new[-1][2] - tl[-1][2])
                first: Dict[int, float] = {}
                last: Dict[int, float] = {}
                for _, a, b, k in new:
                    first.setdefault(k, a)
                    last[k] = b
                for k, s in enumerate(segs):
                    if k in first:
                        s[2], s[3] = first[k], last[k]
            by[v.id] = (new, waits, unresolved)
        self._last_by = by
        if realize:
            self._plan = {"t": t_start, "veh": job.vehicles[0].id, "by": by}
        return (r[0] + d_max,) + tuple(r[1:])

    def _start_job(self, job):
        """Terrain rule: a job whose plan still has a vehicle at a closed place during a window after the waits (it
        starts at a closed site and passes no open place before the conflict, or the place it would wait at is
        closed by another pad's window) is not started. Its vehicles stay free, so they are sent to the shelter
        with the others, and the cargo waits."""
        if self.rule == "terrain":
            self.job_plan(job, self.t)                           # no random draw: the plan with mean leg times
            if any(b[2] for b in self._last_by.values()):
                self.refused_jobs += 1
                return None
        return super()._start_job(job)

    def _plume_start(self, pad: str):
        """The engine's evacuation, and for the terrain rule a record of what became of every vehicle at a closed
        site: it left, it was busy (it is asked again when it is free, if the window has not opened), it could not
        drive in the dark, or it could not reach the shelter before the window opened and stays where it is."""
        self.window_log.append((self.t, pad, {v.id: (v.busy_until > self.t + 1e-9,
                                                     bool(self.dark(self.t, v.location) and not v.cls.night_ops))
                                              for v in self.vehicles if v.alive}))
        if self.rule != "terrain":
            return super()._plume_start(pad)
        shelter = self.plume.shelter(pad)
        nxt = min((w0 for w0, w1, p_, _, _ in self._wins if p_ == pad and w1 > self.t), default=None)
        cand = []
        for v in self.vehicles:
            if not v.alive or v.location == shelter or not self.plume.inside(v.location, pad):
                continue
            why = "busy" if v.busy_until > self.t + 1e-9 else (
                "dark" if self.dark(self.t, v.location) and not v.cls.night_ops else None)
            cand.append((v, v.location, why))
        self._evac = True
        try:
            super()._plume_start(pad)
        finally:
            self._evac = False
        for v, loc, why in cand:
            if why is None:
                why = "left" if v.location != loc else "too late or refused"
            elif why == "busy" and nxt is not None and v.busy_until < nxt:
                self._push(v.busy_until + 1e-6, "PLUME", pad)
            self.evac_log.append((self.t, pad, v.id, loc, why))

    def _reposition(self, v, site: str):
        if self.rule == "terrain" and v.location != site:
            h = self.travel_h(v, v.location, site, False, False, self.t)
            if math.isfinite(h) and self._near_window(self.t, self.t + h):
                tl = self.timeline([[v.location, site, self.t, self.t + h, 0.0]])
                # a drive to the shelter must be over before the window opens; any other move must also not end at
                # a closed site once the vehicles there have been sent away
                if any(self._conflict(p, a, b, not self._evac and i == len(tl) - 1)
                       for i, (p, a, b, _) in enumerate(tl) if i > 0):
                    self.refused_repositions += 1
                    return False
        n, drove = len(self.trace), v.hours_driving
        ok = super()._reposition(v, site)
        if ok and len(self.trace) > n:
            # Engine revision 8 books a fault's repair and a charge on an empty drive into the same record
            # ([from, to, t0, t1] with t1 - t0 = drive + charge + repair); read as one drive it spreads the vehicle
            # over the road for the whole time. As for a job (whose recovery is booked at its last stop), the drive
            # takes its driving hours (the engine's own count) and the rest is spent at the destination.
            rec = self.trace[-1]
            segs = rec["segments"]
            h = v.hours_driving - drove
            if len(segs) == 1 and segs[0][0] != segs[0][1] and segs[0][3] - segs[0][2] > h + 1e-9 and h > 0:
                a, b, t0, t1, load = segs[0]
                rec["timelines"][rec["veh"]] = self.timeline([[a, b, t0, t0 + h, load], [b, b, t0 + h, t1, load]])
        return ok


# ----------------------------------------------------------------------------------------------------- counters
def windows_of(sim) -> List[Tuple[float, float, str, str]]:
    """(from, to, pad, 'landing' or 'liftoff') of every window that begins inside the horizon, cut to it."""
    H = float(sim.sc.horizon_h)
    ups = {(round(t, 9), pad) for t, pad in getattr(sim, "ascent_times", [])}
    out = []
    for w0, w1, pad in sim.plume.windows:
        if w0 < H:
            kind = "liftoff" if (round(0.5 * (w0 + w1), 9), pad) in ups else "landing"
            out.append((max(0.0, w0), min(H, w1), pad, kind))
    return sorted(out)


def whereabouts(sim) -> Dict[int, List[tuple]]:
    """Per vehicle: (place, from, to, what) over the whole run; what = 'job', 'reposition' or 'idle'."""
    H = float(sim.sc.horizon_h)
    per: Dict[int, List[tuple]] = {v.id: [] for v in sim.vehicles}
    for rec in sim.trace:
        what = "reposition" if rec.get("kind") == "reposition" else "job"
        for vid, tl in rec["timelines"].items():
            per[vid].extend((p, a, b, what) for p, a, b, _ in tl)
    full = {}
    for v in sim.vehicles:
        out, t, here = [], 0.0, sim._home[v.id]
        for p, a, b, what in sorted(per[v.id], key=lambda e: (e[1], e[2])):
            if a > t + EPS:
                out.append((here, t, a, "idle"))
            out.append((p, a, b, what))
            t, here = max(t, b), p
        if t < H and v.alive:
            out.append((here, t, H, "idle"))
        full[v.id] = out
    return full


def sites_by_e60(e60: Dict[str, Any], band: str = BAND, height_m: float = HEIGHT_M) -> Dict[str, Dict[str, bool]]:
    """{pad: {site: True if E60 gives an asset of this height a direct path there in this band}} for every fixed site
    E60 evaluated, whatever the range limit (unknown counts as a direct path, as in Places.closed_set)."""
    out: Dict[str, Dict[str, bool]] = {}
    for pad, b in e60["baseline"].items():
        for sid, rec in b.get("fixed_sites", {}).items():
            ch = rec.get("critical_height_m")
            if isinstance(ch, dict) and band in ch:
                c = ch[band]
                out.setdefault(pad, {})[sid] = bool(c == "unknown" or (c is not None and c <= height_m))
    return out


def measure(sim, sites_e60: Optional[Dict[str, Dict[str, bool]]] = None) -> Dict[str, Any]:
    """The three counters of E62 for one finished run (module text, Counters); with `sites_e60` (sites_by_e60) also the
    second count of vehicle-steps (SECOND_COUNT)."""
    P: Places = sim.places
    wins = windows_of(sim)
    where = whereabouts(sim)
    R_m = 1000.0 * float(sim.sc.plume["keepout_km"])
    road_h = 0.0
    steps = {"job": 0, "reposition": 0, "idle": 0}
    why = {"driving": 0, "dark": 0, "at_work": 0, "held": 0, "free": 0}
    at_pad = 0
    state = {(round(t, 6), pad): st for t, pad, st in sim.window_log}      # the vehicles as the window opened
    steps_road = at_instant = 0
    hours = 0.0
    # the second count (B-139)
    why2 = dict.fromkeys(why, 0)
    two = {"steps": 0, "added": 0, "added_at_the_shelter": 0, "added_sent_there_by_the_rule": 0, "removed": 0}
    hours2 = 0.0
    sent: Dict[int, set] = {}
    for t, pad_, vid, _loc, what_ in getattr(sim, "evac_log", []):
        if what_ == "left":                                               # the first window of that pad from then on
            k = next((i for i, w in enumerate(wins) if w[2] == pad_ and w[0] >= t - 1e-6), None)
            if k is not None:
                sent.setdefault(k, set()).add(vid)
    for wi, (w0, w1, pad, _) in enumerate(wins):
        st = state.get((round(w0, 6), pad), {})
        closed_now = sim.closed_for(pad) if sim.rule == "terrain" else P.within(pad, R_m)
        road_h += P.road_km(closed_now) * (w1 - w0)
        truth = P.closed_set(pad, BAND, HEIGHT_M)
        if sites_e60 is not None:
            e = sites_e60.get(pad, {})
            truth2 = (set(truth) - {s for s, v in e.items() if not v}) | {s for s, v in e.items() if v}
            shelter = sim.plume.shelter(pad)
        mid = 0.5 * (w0 + w1)
        for vid, els in where.items():
            prev = None
            for p, a, b, what in els:
                if b < w0 or a >= w1 or (b == w0 and a < b):
                    continue
                if sites_e60 is not None:
                    if p in truth2:
                        hours2 += max(0.0, min(b, w1) - max(a, w0))
                        if p != prev:
                            two["steps"] += 1
                            busy, dark = st.get(vid, (False, False))
                            why2["driving" if p in P.road else "dark" if dark else
                                 ("held" if what == "idle" else "at_work") if busy else "free"] += 1
                            if p not in truth:
                                two["added"] += 1
                                if p == shelter:
                                    two["added_at_the_shelter"] += 1
                                    two["added_sent_there_by_the_rule"] += vid in sent.get(wi, ())
                    elif p in truth and p != prev:
                        two["removed"] += 1
                if p in truth:
                    hours += max(0.0, min(b, w1) - max(a, w0))
                    if p != prev:
                        steps[what] += 1
                        steps_road += p in P.road
                        busy, dark = st.get(vid, (False, False))
                        why["driving" if p in P.road else "dark" if dark else
                            ("held" if what == "idle" else "at_work") if busy else "free"] += 1
                        at_pad += p == pad
                    if a <= mid < b:
                        at_instant += 1
                prev = p
    waits = sum(w[3] - w[2] for w in sim.road_waits)
    m = sim.metrics
    second = {} if sites_e60 is None else {
        S2: two["steps"], S2 + "_driving": why2["driving"], S2 + "_stood_in_the_dark": why2["dark"],
        S2 + "_stood_at_work": why2["at_work"], S2 + "_stood_held": why2["held"], S2 + "_stood_free": why2["free"],
        S2 + "_added": two["added"], S2 + "_added_at_the_shelter": two["added_at_the_shelter"],
        S2 + "_added_sent_there_by_the_rule": two["added_sent_there_by_the_rule"], S2 + "_removed": two["removed"],
        "direct_path_vehicle_h_sites_by_E60": hours2}
    return {"windows": len(wins), "liftoffs": sum(1 for w in wins if w[3] == "liftoff"),
            "window_h": sum(w[1] - w[0] for w in wins), "road_km_h_closed": road_h,
            "sheltering_vehicle_h": float(m.standdown_vehicle_h) + waits, "road_wait_h": waits,
            "road_waits": len(sim.road_waits), "standdown_vehicle_h": float(m.standdown_vehicle_h),
            "direct_path_steps": sum(steps.values()), "direct_path_steps_job": steps["job"],
            "direct_path_steps_reposition": steps["reposition"], "direct_path_steps_idle": steps["idle"],
            "direct_path_steps_on_road": steps_road, "direct_path_vehicle_h": hours,
            "direct_path_steps_driving": why["driving"], "direct_path_steps_stood_in_the_dark": why["dark"],
            "direct_path_steps_stood_at_work": why["at_work"], "direct_path_steps_stood_held": why["held"],
            "direct_path_steps_stood_free": why["free"], "direct_path_steps_at_the_pad_itself": at_pad,
            "lead_h_mean": (sum(sim.lead.values()) / len(sim.lead)) if sim.lead else 0.0,
            "direct_path_at_the_instant": at_instant, "refused_repositions": sim.refused_repositions,
            "refused_jobs": getattr(sim, "refused_jobs", 0),
            "plan_mismatches": sim.plan_mismatches, "evacuations": int(m.plume_standdowns),
            **{"not_evacuated_" + k: sum(1 for e in getattr(sim, "evac_log", []) if e[4] == w)
               for k, w in (("dark", "dark"), ("too_late", "too late or refused"))}, **second}
