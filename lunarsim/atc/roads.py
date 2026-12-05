"""Roads and rules of the road inside the logistics engine (B-77, paper P2 at logistics resolution).

Scenario.p5["roads"] (opt-in) = {mode, single_share, bay_km, apron_slots, t_hand, eva, start_year}. At every job
commit (after the plume hold) the road layer walks each vehicle's planned legs over the route samples
(earth_link-v1-samples legs, 100 m apart) and applies, in time order:
- R3 single-lane segments with exclusive reservations: the single-lane samples (single_share of the route samples,
  ASSUMED: the 5 m DEM shows no corridor narrower than 10 m at the 15-20 deg limits, so the narrowest places at
  10 deg are marked first; data/atc/connecting_ridge/roads-v1.json, results/ATC_roads_narrow.json) form physical
  segments (consecutive along any leg), split by passing bays every bay_km. A vehicle enters a (sub)segment only with
  the whole segment reserved for its traversal window; a reservation in the opposite direction that overlaps is a
  conflict (vehicles in the same direction may follow). Reservations end at a bay or junction, so the exit-bay rule
  holds by construction and no vehicle waits inside a segment; the reservation table is filled one job at a time,
  so circular waits (deadlock) cannot arise.
- R4 / R8 priority among requests of the same dispatch call: urgent cargo, then loaded before empty, then the earlier
  filed request, then the lower vehicle id (owner identity never matters); earlier commits keep their reservations.
- R10 pad apron slots: at most apron_slots vehicles load or unload at a pad at once.
- R6 crew zones: an EVA schedule (Assumed: 2 a week, 6 h, at the habitat, BASE); a leg that starts or ends at BASE
  inside an EVA crosses the slow zone (R_crew,slow 50 m) at v_crew = 1 km/h.
- R5 landing closures: the engine's plume model (Scenario.plume keepout_km / standdown_h), unchanged.
- Modes: "atc": one shared reservation table; a conflict means waiting at the bay until the segment is free (granted
  in milliseconds when linked). A robot that cannot reach the base computer when it files (its position not seen by
  the BASE mast; R7) cannot have an unconfirmed reservation assumed: its conflict goes to Earth like an uncoordinated
  one. By default (r7 False) the reservation travels with the job assignment, which reached the robot, so every robot
  files at commit; r7 True files only from the start site or the first route sample the BASE mast sees. "uncoordinated": each owner sees only its own vehicles' reservations; a conflict with another owner's vehicle
  stops both at the conflict time until it is settled by hand from Earth (t_hand, only while BASE sees Earth).
  The other vehicle's stop extends its busy time; its already recorded deliveries are not moved (stated limitation).
- B-90 (opt-in, off by default): pos_margin = {"k": 1.0, "bound_m": metres, or {vehicle id: [[t_h, bound_m], ...]}}
  widens each vehicle's single-lane reservation window at both ends by k x bound / speed (research note 01 E6, via
  safety.reservation_margin_h), so two windows on one segment are separated by >= sigma_A / v_A + sigma_B / v_B; the
  bound series is a step function (the value of the last entry at or before t). log_reservations = True keeps every
  single-lane reservation as (resource, t_in, t_out, margin_h, direction, vehicle id, leg key, f_in, f_out) in
  self.res_log (nominal window, without the margin) for E50's true-occupancy check.
- B-90b (opt-in, off by default): fix_stops = {"stop_s": 120, "t_from_h": hours, "defer_in_single": True,
  "legs": {leg key: {"per_traversal": c, "fractions": [f, ...]}}} inserts terrain-fix stops into drive legs that
  start at or after t_from_h: each traversal of a leg adds c to that leg's running count, and every whole step of the
  count is one stop of stop_s, placed at the quantiles of the leg's observed fix positions (fraction of the leg); a
  stop that falls inside a single-lane segment is taken just after the segment's exit (a rover does not hold a single
  lane for a fix). The stops lengthen the leg (job delay) and shift the single-lane reservation windows after them.
  Deterministic (no random draws). Counted in road_fix_stops / road_fix_stop_h, keys present only with the option.
- B-123 (opt-in, off by default; PR #6, the lost-link ladder of research note 03 C7 driven in the engine):
  lost_link = {"mode": "unplanned" | "replay_retry", "t_hold_s": 600, "return_speed_factor": 0.5, "lease_h": 1.0}
  (the values of lunarsim.atc.dtn.DEFAULTS). At commit, after the waits above are known, each driving vehicle's plan
  is walked in time; it is LINKED when its route sample (the bins ATCState.position uses) or its site is seen by the
  BASE mast at its antenna height (the R7 coverage, _mast_seen: direct view only; relays through other vehicles
  are not counted, their later positions being unknown at commit, so the engine counts at least as much isolation
  as E54's contact plan). An isolation is a maximal unlinked stretch of the plan.
    replay_retry  E54's rule (dtn.lost_link_plan, rule "papers"): an isolation longer than T_hold triggers the
                  return, unless the job carries an item that was already returned once (the one authorised retry:
                  its second attempt is not interrupted; without it a route with a gap longer than T_hold could never
                  be served).
    unplanned     only a loss the vehicle did not file: the same isolation in the plan before the road layer's
                  waits and stops is its filed length; the return triggers when the actual isolation is longer than
                  the filed length + T_hold (the vehicle is still unheard T_hold after its filed exit). An
                  isolation that runs to the end of the plan (the job ends at a site out of view) has no filed
                  exit and never triggers; the idle robot's rally (regimes.py) takes over there.
  The return: the vehicle carries on for T_hold (after the filed exit in "unplanned"), then retraces what it drove
  since the loss at return_speed_factor x its speed, back to its last linked route sample. ASSUMED / approximations:
  the engine keeps vehicles at sites, so the vehicle then drives on to the origin site of the leg that sample is on
  (at its outbound speed, time added) and is free there; an isolation that is under way when the job starts counts
  from the commit, with the start site as the return point; hoppers (no route samples) are exempt; the return drive
  makes no reservation and the reservations of the cut job stay in the table until they run out (the base does not
  release them, dtn.py); empty repositioning drives are outside the road layer and so outside the ladder. The job is
  cut (Simulation._abort_job): items unloaded before the decision are delivered, the others go back to the pool at
  loss + filed length + lease_h (an item on board not before the vehicle is back; it is then treated as waiting at
  its origin again, exact when the return site is its origin pad, counted in road_ll_items_not_at_origin otherwise).
  Counters, present only with the option: road_ll_returns (vehicles turned back), road_ll_return_h (vehicle-hours
  from the decision to turn back until free at the return site), road_ll_reauctioned_items, road_ll_aborted_jobs,
  road_ll_aborted_job_h (vehicle-hours of the cut jobs, commit to free), road_ll_delivered_before_abort,
  road_ll_authorised_jobs (replay_retry: jobs that crossed a gap on their authorised retry),
  road_ll_items_not_at_origin, road_ll_unmatched_jobs (unplanned: plans whose isolations could not be paired with
  the filed ones; never cut). self.ll_log keeps one record per cut job, self.ll_authorised_t the commit times of
  the jobs let through on their authorised retry.
"""
from __future__ import annotations

import gzip
import json
import math
import os
from collections import deque
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from .safety import Reserve, reservation_margin_h, safety_check

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ROADS_FILE = os.path.join(ROOT, "data", "atc", "connecting_ridge", "roads-v1.json")
SAMPLES_FILE = os.path.join(ROOT, "data", "comms", "connecting_ridge", "earth_link-v1-samples.json.gz")
DEFAULTS = {"r7": False, "mode": "atc", "single_share": 0.15, "bay_km": 1.0, "apron_slots": 2, "t_hand": 2.0,
            "eva": {"per_week": 2, "duration_h": 6.0, "first_h": 30.0, "zone_km": 0.05, "v_crew_kmh": 1.0},
            "start_year": None, "planet": "moon", "mars": None, "pos_margin": None, "log_reservations": False,
            "lost_link": None}
LOST_LINK_DEFAULTS = {"mode": "unplanned", "t_hold_s": 600.0, "return_speed_factor": 0.5, "lease_h": 1.0}
LOST_LINK_MODES = ("unplanned", "replay_retry")
# Mars (B-82, E47): Earth contact for hand-resolution of an uncoordinated conflict. Flags: S = Spec, A = Assumed.
MARS_DEFAULTS = {
    "rtt_min": 20.0,                  # one of 6, 20, 44 min; S (light time 3-22 min each way)
    "relay": False,                   # base: direct to Earth only; variant: one areostationary relay (continuous); A
    "sol_h": 24.6597,                 # S (mean solar day)
    "dte_fraction": 0.5,              # share of each sol with Earth above the horizon at the base; A
    "conjunction_start_d": 200.0,     # day of the year the solar-conjunction blackout starts; A (fixed date)
    "conjunction_days": 14.0,         # S/A (~2 weeks of no contact per conjunction; a conjunction comes about once in
                                      # 26 months, but the simulated year holds one: a conservative choice)
    "storms": [[90.0, 5.0], [270.0, 5.0]],   # [start day, days] dust storms as comms-loss bursts; A (B-82 spec)
}
SINGLE_SHARE_FLAG = ("ASSUMED: the 5 m DEM cannot see boulders, crater rims, shadows or graded one-lane roads; "
                     "the narrowest places at a 10 deg slope limit are marked first")
_CACHE: Dict[str, Any] = {}


def _load():
    if "roads" not in _CACHE:
        with open(ROADS_FILE, encoding="utf-8") as f:
            _CACHE["roads"] = json.load(f)
        with open(SAMPLES_FILE, "rb") as f:
            _CACHE["samples"] = json.loads(gzip.decompress(f.read()))
    return _CACHE["roads"], _CACHE["samples"]


def single_lane_set(share: float) -> np.ndarray:
    """The first round(share x samples) route samples by corridor width at 10 deg (then 8 deg, then id); never a
    junction (site or pad)."""
    roads, sdoc = _load()
    n = len(sdoc["samples"])
    w10, w8 = np.array(roads["width_m"]["10"]), np.array(roads["width_m"]["8"])
    junc = set(roads["junctions"])
    order = sorted((i for i in range(n) if i not in junc), key=lambda i: (w10[i], w8[i], i))
    k = int(round(float(share) * n))
    mask = np.zeros(n, bool)
    mask[order[:k]] = True
    return mask


def build_segments(single: np.ndarray, bay_km: float) -> Tuple[np.ndarray, Dict[int, bool], Dict[str, list]]:
    """(resource id per sample or -1, branched per segment, per-leg traversals [(res, f_in, f_out, dir)])."""
    _, sdoc = _load()
    xy = np.array([s["xy_m"] for s in sdoc["samples"]], float)
    adj: Dict[int, set] = {}
    for ids in sdoc["legs"].values():
        for a, b in zip(ids[:-1], ids[1:]):
            if single[a] and single[b] and a != b:
                adj.setdefault(a, set()).add(b)
                adj.setdefault(b, set()).add(a)
    seg = np.full(len(xy), -1, int)
    pos = np.zeros(len(xy))
    branched: Dict[int, bool] = {}

    def bfs(src, comp):
        dist, dq = {src: 0.0}, deque([src])
        while dq:
            u = dq.popleft()
            for w in adj.get(u, ()):
                if w not in dist:
                    dist[w] = dist[u] + float(np.hypot(*(xy[w] - xy[u])))
                    dq.append(w)
        return dist

    nseg = 0
    for i in np.flatnonzero(single):
        if seg[i] >= 0:
            continue
        d0 = bfs(int(i), None)
        end = min(d0, key=lambda u: (-d0[u], u))
        dd = bfs(end, None)
        for u, d in dd.items():
            seg[u] = nseg
            pos[u] = d
        branched[nseg] = any(len(adj.get(u, ())) > 2 for u in dd)
        nseg += 1
    bay_m = max(1.0, float(bay_km) * 1000.0)
    res = np.full(len(xy), -1, int)
    rid: Dict[Tuple[int, int], int] = {}
    for u in np.flatnonzero(seg >= 0):
        key = (int(seg[u]), int(pos[u] // bay_m))
        res[u] = rid.setdefault(key, len(rid))
    res_branched = {r: branched[k[0]] for k, r in rid.items()}
    # direction of a traversal: the leg's heading against the resource's axis (its lowest- to highest-position sample;
    # for a one-sample resource, the first heading seen), so a one-sample traversal still has a direction
    members: Dict[int, List[int]] = {}
    for u in np.flatnonzero(res >= 0):
        members.setdefault(int(res[u]), []).append(int(u))
    axis: Dict[int, np.ndarray] = {}
    for r, us in members.items():
        if len(us) > 1:
            lo, hi = min(us, key=lambda u: pos[u]), max(us, key=lambda u: pos[u])
            axis[r] = xy[hi] - xy[lo]
    legs: Dict[str, list] = {}
    for leg in sorted(sdoc["legs"]):
        ids = sdoc["legs"][leg]
        out, n = [], len(ids)
        k = 0
        while k < n:
            r = res[ids[k]]
            if r < 0:
                k += 1
                continue
            j = k
            while j + 1 < n and res[ids[j + 1]] == r:
                j += 1
            f_in, f_out = (k / (n - 1), (j + 1) / (n - 1)) if n > 1 else (0.0, 1.0)
            heading = xy[ids[min(j + 1, n - 1)]] - xy[ids[max(k - 1, 0)]]
            ax = axis.setdefault(int(r), heading)
            d = 1 if float(np.dot(heading, ax)) >= 0 else -1
            out.append((int(r), f_in, min(1.0, f_out), d))
            k = j + 1
        legs[leg] = out
    return res, res_branched, legs


class RoadLayer:
    def __init__(self, sim):
        c = dict(DEFAULTS)
        c.update(sim.sc.p5.get("roads") or {})
        eva = dict(DEFAULTS["eva"])
        eva.update(c.get("eva") or {})
        c["eva"] = eva
        if c["mode"] not in ("atc", "uncoordinated"):
            raise ValueError("roads mode must be 'atc' or 'uncoordinated'")
        self.cfg = c
        self.sim = sim
        self.standoff = str(sim.sc.pad_standoff_km) if sim.sc.pad_standoff_km is not None else "1"
        self.pads = set(sim.world.pads)
        self.single = single_lane_set(c["single_share"])
        self.res_of, self.branched, self.legs = build_segments(self.single, c["bay_km"])
        self.table: Dict[Any, List[Tuple[float, float, int, str, int]]] = {}
        self.m = {"wait_h": 0.0, "apron_wait_h": 0.0, "eva_slow_h": 0.0, "conflicts": 0, "hand_conflicts": 0,
                  "hand_wait_h": 0.0, "other_stop_h": 0.0, "r7_fallbacks": 0, "jobs": 0, "traversals": 0,
                  "deadlocks": 0}
        self.wait_by_owner: Dict[str, float] = {}
        H = float(sim.sc.horizon_h)
        e = c["eva"]
        step = 168.0 / max(1e-9, float(e["per_week"]))
        self.eva = [(t, t + float(e["duration_h"])) for t in np.arange(float(e["first_h"]), H, step)] if e["per_week"] else []
        if c["planet"] == "mars":
            m = dict(MARS_DEFAULTS)
            m.update(c.get("mars") or {})
            c["mars"] = m
            self.dte = None
        else:
            y = c["start_year"] if c["start_year"] is not None else int(sim.mech_kwargs.get("start_year", 2028))
            from .regimes import LINK_V1, LINK_V3, _earth_link
            from ..comms import _Windows, file_year_start_h
            el = _earth_link(LINK_V1 if y <= 2031 else LINK_V3)
            self.dte = _Windows(el, "BASE", "any_part", "dte", file_year_start_h(el.doc["time"]["start_utc"], el.horizon_h, int(y)))
        self._covered = None
        self._cover_memo: Dict[Tuple[str, float], float] = {}
        self._mast_seen = None
        self.res_log: List[tuple] = []
        self._leg_len: Dict[str, float] = {}
        pm = c.get("pos_margin")
        self._pm = None
        if pm is not None:
            bm = pm.get("bound_m", 0.0)
            series = None
            if isinstance(bm, dict):
                series = {int(k): (np.array([float(x[0]) for x in v]), np.array([float(x[1]) for x in v]))
                          for k, v in bm.items()}
            self._pm = {"k": float(pm.get("k", 1.0)), "const": float(bm) if series is None else 0.0, "series": series}
        fs = c.get("fix_stops")
        self._fs = None
        if fs is not None:
            self._fs = {"stop_h": float(fs.get("stop_s", 120.0)) / 3600.0, "t_from": float(fs.get("t_from_h", 0.0)),
                        "defer": bool(fs.get("defer_in_single", True)),
                        "legs": {str(k): (float(v["per_traversal"]), np.sort(np.asarray(v.get("fractions") or [], float)))
                                 for k, v in (fs.get("legs") or {}).items()}}
            self._fs_acc: Dict[str, float] = {}
        ll = c.get("lost_link")
        self._ll = None
        if ll is not None:                                     # B-123 opt-in: the lost-link ladder
            unknown = set(ll) - set(LOST_LINK_DEFAULTS)
            if unknown:
                raise ValueError(f"roads lost_link: unknown keys {sorted(unknown)}")
            q = dict(LOST_LINK_DEFAULTS, **ll)
            if q["mode"] not in LOST_LINK_MODES:
                raise ValueError(f"roads lost_link mode must be one of {LOST_LINK_MODES}")
            if not 0.0 < float(q["return_speed_factor"]) <= 1.0:
                raise ValueError("roads lost_link return_speed_factor must be in (0, 1]")
            if sim.comms is not None and sim.comms.active:
                raise ValueError("roads lost_link is not combined with Scenario.comms link rules")
            self._ll = {"mode": q["mode"], "t_hold": float(q["t_hold_s"]) / 3600.0,
                        "factor": float(q["return_speed_factor"]), "lease": float(q["lease_h"])}
            self._ll_filed: Dict[int, list] = {}
            self._ll_flags: Dict[Tuple[str, float], Any] = {}
            self.ll_log: List[Dict[str, Any]] = []
            self.ll_authorised_t: List[float] = []            # commit times of the jobs let through on their retry
            self.m.update({"ll_returns": 0, "ll_return_h": 0.0, "ll_reauctioned_items": 0, "ll_aborted_jobs": 0,
                           "ll_aborted_job_h": 0.0, "ll_delivered_before_abort": 0, "ll_authorised_jobs": 0,
                           "ll_items_not_at_origin": 0, "ll_unmatched_jobs": 0})

    # --------------------------------------------------------------------------------------------- helpers
    def _bound(self, vid: int, t: float) -> float:
        pm = self._pm
        if pm["series"] is None:
            return pm["const"]
        ts, bs = pm["series"].get(int(vid), (None, None))
        if ts is None or not len(ts):
            return 0.0
        i = int(np.searchsorted(ts, t, side="right")) - 1
        return float(bs[max(i, 0)])

    def _fix_stops(self, key: str, t0: float) -> List[float]:
        """B-90b: positions (fraction of the leg) of the fix stops on this traversal of leg `key`, sorted."""
        fs = self._fs
        if t0 < fs["t_from"] or key not in fs["legs"]:
            return []
        c, fr = fs["legs"][key]
        prev = self._fs_acc.get(key, 0.0)
        acc = prev + c
        self._fs_acc[key] = acc
        j = int(math.floor(acc + 1e-9)) - int(math.floor(prev + 1e-9))
        if j <= 0:
            return []
        q = [(i + 0.5) / j for i in range(j)]
        gs = [float(np.quantile(fr, x)) for x in q] if len(fr) else q
        if fs["defer"]:
            segs = self.legs.get(key, ())
            for n, g in enumerate(gs):
                moved = True
                while moved:
                    moved = False
                    for _, f_in, f_out, _d in segs:
                        if f_in <= g <= f_out:
                            g = f_out + 1e-9
                            moved = True
                gs[n] = min(g, 1.0)
        return sorted(gs)

    def leg_length_m(self, key: str) -> float:
        if key not in self._leg_len:
            _, sdoc = _load()
            ids = sdoc["legs"].get(key, [])
            xy = np.array([sdoc["samples"][i]["xy_m"] for i in ids], float)
            self._leg_len[key] = float(np.hypot(*np.diff(xy, axis=0).T).sum()) if len(ids) > 1 else 0.0
        return self._leg_len[key]

    def name(self, site: str) -> str:
        return f"{site}@{self.standoff}" if site in self.pads else site

    def priority_key(self, job):
        """R4 / R8 within a dispatch call: urgent cargo first, loaded before empty, earlier filed, lower vehicle id."""
        items = job.items + job.backhaul
        prio = min((c.priority for c in items), default=9)
        ready = min((c.t_ready for c in items), default=math.inf)
        return (prio, 0 if items else 1, ready, min(v.id for v in job.vehicles))

    def _linked(self, v) -> bool:
        """R7: can the robot reach the base computer when it files? (its site seen by the BASE mast)"""
        if self._covered is None:
            from .regimes import _mesh, _samples, ANT_MAST_M, antenna_m
            rm = _mesh()
            ids = _samples()["ids"]
            self._covered = {}
            for h in (1.0, 2.5):
                self._covered[h] = {s for s in self.sim.world.names
                                    if s == "BASE" or rm.link(0, ids[self.name(s)], ANT_MAST_M, h)}
        from .regimes import antenna_m
        return v.location in self._covered[antenna_m(v)]

    def _leg_cover(self, key: str, v) -> float:
        """Leg fraction of the first route sample whose position sees the BASE mast (R7 filing point); inf if none."""
        from .regimes import antenna_m
        h = antenna_m(v)
        k = (key, h)
        if k not in self._cover_memo:
            if self._mast_seen is None:
                from .radio import DEFAULT_D_MAX_M
                from .regimes import _mesh
                rm = _mesh()
                self._mast_seen = {}
                for hh, c in ((2.5, 0), (1.0, 1)):
                    ok = (rm.mast_clear_dm[c] >= 0) & (rm.mast_d <= DEFAULT_D_MAX_M)
                    self._mast_seen[hh] = set(rm.mast_j[ok].tolist()) | {rm.base}
            _, sdoc = _load()
            ids = sdoc["legs"].get(key, [])
            seen = self._mast_seen[h]
            f = next((i / (len(ids) - 1) if len(ids) > 1 else 0.0 for i, sid in enumerate(ids) if sid in seen), math.inf)
            self._cover_memo[k] = f
        return self._cover_memo[k]

    def _hand_until(self, t: float) -> float:
        if self.dte is None:                                   # Mars: contact, then staff time and the round trip
            m = self.cfg["mars"]
            return self._mars_next_contact(t) + float(self.cfg["t_hand"]) + float(m["rtt_min"]) / 60.0
        up, dt = self.dte.next_change(t)
        return t + (0.0 if up else dt) + float(self.cfg["t_hand"])

    def _mars_next_contact(self, t: float) -> float:
        """First time >= t with Earth contact from the Mars base: not in the conjunction blackout or a dust storm, and
        (without relay) Earth above the horizon (the first dte_fraction of each sol)."""
        m = self.cfg["mars"]
        blocks = [(float(m["conjunction_start_d"]) * 24.0, float(m["conjunction_days"]) * 24.0)]
        blocks += [(float(a) * 24.0, float(d) * 24.0) for a, d in m["storms"]]
        sol = float(m["sol_h"])
        for _ in range(1000):
            moved = False
            for a, d in blocks:
                yr = 8766.0
                tt = t % yr
                if a <= tt < a + d:                            # repeats every year
                    t += a + d - tt
                    moved = True
            if not m["relay"]:
                ph = t % sol
                if ph >= sol * float(m["dte_fraction"]):
                    t += sol - ph
                    moved = True
            if not moved:
                return t
        return t

    def _eva_extra(self, a: str, b: str, t0: float, t1: float) -> float:
        e = self.cfg["eva"]
        if "BASE" not in (a, b) or a == b:
            return 0.0
        tb = t0 if a == "BASE" else t1
        if any(s <= tb < s2 for s, s2 in self.eva):
            return float(e["zone_km"]) / float(e["v_crew_kmh"])
        return 0.0

    def _conflicts(self, res, t_in, t_out, d, v, mine_only: bool):
        """R3 via the safety program (lunarsim/atc/safety.py, the single source of truth)."""
        return safety_check(self.table, Reserve(res, t_in, t_out, v.id, v.owner, d=d, kind="segment",
                                                branched=self.branched.get(res, False), mine_only=mine_only)).conflicts

    def _apron_conflicts(self, pad, t_in, t_out, v, mine_only: bool):
        """R10 via the safety program."""
        return safety_check(self.table, Reserve(("apron", pad), t_in, t_out, v.id, v.owner, kind="slots",
                                                slots=int(self.cfg["apron_slots"]), mine_only=mine_only)).conflicts

    # --------------------------------------------------------------------------------------------- commit
    def _hand(self, sim, v, t_req: float, hidden, key) -> float:
        """A conflict nobody planned for: both stop at the conflict, Earth settles it (t_hand, while BASE sees
        Earth); the vehicle already holding the reservation goes first. Returns when this vehicle may go."""
        self.m["hand_conflicts"] += 1
        tc = max(t_req, min(x[0] for x in hidden))
        tr = self._hand_until(tc)
        stop = max(0.0, tr - tc)
        go = t_req
        table = self.table.get(key, [])
        for x in hidden:                                  # the other vehicle stops too, then goes first
            u = sim.vehicles[x[4]]
            u.busy_until = max(u.busy_until, x[1] + stop)
            sim._push(u.busy_until, "FREE", None)
            self.m["other_stop_h"] += stop
            self.wait_by_owner[u.owner] = self.wait_by_owner.get(u.owner, 0.0) + stop
            if x in table:
                table[table.index(x)] = (x[0] + stop, x[1] + stop) + tuple(x[2:])
            go = max(go, x[1] + stop)
        go = max(go, tr)
        self.m["hand_wait_h"] += go - t_req
        self.wait_by_owner[v.owner] = self.wait_by_owner.get(v.owner, 0.0) + go - t_req
        return go

    def apply(self, sim, job, t_start: float) -> float:
        """Extra hours for the job under the road rules; reserves its traversals; updates sim._last_segments."""
        self.m["jobs"] += 1
        atc = self.cfg["mode"] == "atc"
        worst = 0.0
        pmc = getattr(self, "_pm", None)                 # B-90 opt-ins; absent on a layer built without __init__
        logr = bool(self.cfg.get("log_reservations", False))
        if getattr(self, "_ll", None) is not None:       # B-123 opt-in: the plan as filed, before this layer's waits
            self._ll_filed = {v.id: [list(x) for x in (sim._last_segments.get(v.id) or [])] for v in job.vehicles}
        for v in job.vehicles:
            segs = sim._last_segments.get(v.id) or []
            shift = 0.0
            new_segs: List[list] = []
            linked = (self._linked(v) if self.cfg["r7"] else True) if atc else False   # R7 variant: filing needs the mast
            sees_all = atc and linked
            if atc and not linked:
                self.m["r7_unlinked_jobs"] = self.m.get("r7_unlinked_jobs", 0) + 1
            for a, b, t0, t1, load in segs:
                t0s, t1s = t0 + shift, t1 + shift
                if a == b:
                    if a in self.pads and t1 > t0:                       # R10 apron slot while loading / unloading
                        key = ("apron", a)
                        while True:
                            occ = self._apron_conflicts(a, t0s, t1s, v, mine_only=not sees_all)
                            if occ:                                      # known: wait for the first slot to free
                                w = min(x[1] for x in occ) - t0s
                                self.m["apron_wait_h"] += w
                            else:
                                hid = self._apron_conflicts(a, t0s, t1s, v, mine_only=False)
                                if not hid:
                                    break
                                if atc:
                                    self.m["r7_fallbacks"] += 1
                                full = [x for x in self.table[key] if x[4] in {h[3] for h in hid}]
                                w = self._hand(sim, v, t0s, [x for x in full if x[0] < t1s and x[1] > t0s][:1], key) - t0s
                            new_segs.append([a, a, t0s, t0s + w, 0.0])
                            shift += w
                            t0s, t1s = t0s + w, t1s + w
                        self.table.setdefault(key, []).append((t0s, t1s, 0, v.owner, v.id))
                    new_segs.append([a, b, t0s, t1s, load])
                    continue
                ev = self._eva_extra(a, b, t0s, t1s)                     # R6 crew zone at BASE
                if ev > 0:
                    self.m["eva_slow_h"] += ev
                    t1s += ev
                    shift += ev
                dur = t1s - t0s
                key = f"{self.name(a)}->{self.name(b)}"
                stops = None
                fsc = getattr(self, "_fs", None)                  # B-90b opt-in; absent on a layer built without __init__
                if fsc is not None:
                    stops = self._fix_stops(key, t0s)
                    if stops:
                        st_h = fsc["stop_h"] * len(stops)
                        self.m["fix_stops"] = self.m.get("fix_stops", 0) + len(stops)
                        self.m["fix_stop_h"] = self.m.get("fix_stop_h", 0.0) + st_h
                        t1s += st_h
                        shift += st_h
                cov = self._leg_cover(key, v) if atc and not linked else None
                for res, f_in, f_out, d in self.legs.get(key, ()):        # R3 single-lane segments
                    self.m["traversals"] += 1
                    if cov is not None and cov <= f_in:                   # passes a covered point before entering
                        linked = sees_all = True
                    mh = 0.0
                    while True:
                        t_in, t_out = t0s + f_in * dur, t0s + f_out * dur
                        if stops:                                         # B-90b: stops taken before entry / exit
                            t_in += fsc["stop_h"] * sum(1 for g in stops if g < f_in)
                            t_out += fsc["stop_h"] * sum(1 for g in stops if g < f_out)
                        if pmc is not None:                               # B-90: k x bound / speed at each end
                            v_ms = self.leg_length_m(key) / max(dur * 3600.0, 1e-9)
                            mh = float(reservation_margin_h(self._bound(v.id, t_in), v_ms, pmc["k"]))
                            t_in, t_out = t_in - mh, t_out + mh
                        known = self._conflicts(res, t_in, t_out, d, v, mine_only=not sees_all)
                        if known:                                         # wait at the bay before the segment
                            self.m["conflicts"] += 1
                            w = max(x[1] for x in known) - t_in
                            self.m["wait_h"] += w
                            self.wait_by_owner[v.owner] = self.wait_by_owner.get(v.owner, 0.0) + w
                        else:
                            hidden = self._conflicts(res, t_in, t_out, d, v, mine_only=False)
                            if not hidden:
                                break
                            if atc:
                                self.m["r7_fallbacks"] += 1          # unlinked: no reservation assumed (R7)
                            w = self._hand(sim, v, t_in, hidden, res) - t_in
                        new_segs.append([a, a, t0s, t0s + w, load])
                        shift += w
                        t0s, t1s = t0s + w, t1s + w
                    self.table.setdefault(res, []).append((t_in, t_out, d, v.owner, v.id))
                    if logr:
                        self.res_log.append((res, t_in + mh, t_out - mh, mh, d, v.id, key, f_in, f_out))
                new_segs.append([a, b, t0s, t1s, load])
                if atc and not linked and self._leg_cover(key, v) <= 1.0:   # heard the base somewhere on this leg
                    linked = sees_all = True
            sim._last_segments[v.id] = new_segs
            worst = max(worst, shift)
        return worst

    # --------------------------------------------------------------------------------------------- lost link (B-123)
    def _ll_seen(self, h: float) -> set:
        """Route samples from which an antenna h m up sees the BASE mast (the table _leg_cover builds)."""
        if self._mast_seen is None:
            from .radio import DEFAULT_D_MAX_M
            from .regimes import _mesh
            rm = _mesh()
            self._mast_seen = {}
            for hh, c in ((2.5, 0), (1.0, 1)):
                ok = (rm.mast_clear_dm[c] >= 0) & (rm.mast_d <= DEFAULT_D_MAX_M)
                self._mast_seen[hh] = set(rm.mast_j[ok].tolist()) | {rm.base}
        return self._mast_seen[h]

    def _ll_site_linked(self, site: str, h: float) -> bool:
        from .regimes import _samples
        k = ("site:" + site, h)
        if k not in self._ll_flags:
            sid = _samples()["ids"].get(self.name(site))
            self._ll_flags[k] = site == "BASE" or (sid is not None and sid in self._ll_seen(h))
        return self._ll_flags[k]

    def _ll_leg_flags(self, key: str, h: float):
        """Link flag per route sample of a leg (None when the leg has no samples)."""
        k = (key, h)
        if k not in self._ll_flags:
            _, sdoc = _load()
            ids = sdoc["legs"].get(key) or []
            seen = self._ll_seen(h)
            self._ll_flags[k] = [sid in seen for sid in ids] if ids else None
        return self._ll_flags[k]

    def _ll_pieces(self, v, segs) -> List[tuple]:
        """A vehicle's plan as pieces (t0, t1, linked, moving, a, b, f0, f1, load) in time order: a stop at a site,
        or a stretch of a leg between two fractions over which the link state does not change (bins of len(ids) equal
        parts, the sample ATCState.position gives). A pause the plan does not list (team coupling) is a stop at the
        last site. A leg without route samples (a hopper's flight) is taken as linked."""
        from .regimes import antenna_m
        h = antenna_m(v)
        out: List[tuple] = []
        t_prev, site_prev = None, None
        for sg in segs:
            a, b, t0, t1, load = sg[0], sg[1], float(sg[2]), float(sg[3]), float(sg[4])
            if t_prev is not None and t0 > t_prev + 1e-12:
                out.append((t_prev, t0, self._ll_site_linked(site_prev, h), False, site_prev, site_prev, 0.0, 0.0, load))
            if t1 > t0 + 1e-12:
                if a == b:
                    out.append((t0, t1, self._ll_site_linked(a, h), False, a, a, 0.0, 0.0, load))
                else:
                    fl = self._ll_leg_flags(f"{self.name(a)}->{self.name(b)}", h)
                    if not fl:
                        out.append((t0, t1, True, True, a, b, 0.0, 1.0, load))
                    else:
                        n, i = len(fl), 0
                        while i < n:
                            j = i
                            while j + 1 < n and fl[j + 1] == fl[i]:
                                j += 1
                            f0, f1 = i / n, (j + 1) / n
                            out.append((t0 + f0 * (t1 - t0), t0 + f1 * (t1 - t0), fl[i], True, a, b, f0, f1, load))
                            i = j + 1
            t_prev, site_prev = max(t1, t0), b
        return out

    @staticmethod
    def _ll_runs(pieces) -> List[Tuple[int, int]]:
        """Index ranges (first, last) of the maximal unlinked stretches of a plan."""
        out, cur = [], None
        for k, p in enumerate(pieces):
            if not p[2]:
                cur = [k, k] if cur is None else [cur[0], k]
            elif cur is not None:
                out.append((cur[0], cur[1]))
                cur = None
        if cur is not None:
            out.append((cur[0], cur[1]))
        return out

    def _ll_unload_ends(self, job, segs, filed) -> Dict[str, float]:
        """When each route stop's unloading ends in the plan `segs`: the first stop segment after the arrival whose
        length is the filed unloading time (the road layer's waits have other lengths); else the departure."""
        def stops(ss):
            out, k = [], 0
            for i, sg in enumerate(ss):
                if sg[0] != sg[1] and k < len(job.route) and sg[1] == job.route[k]:
                    out.append(i)
                    k += 1
            return out
        want = {}
        for k, i in enumerate(stops(filed)):
            if i + 1 < len(filed) and filed[i + 1][0] == filed[i + 1][1]:
                want[job.route[k]] = float(filed[i + 1][3]) - float(filed[i + 1][2])
        ends: Dict[str, float] = {}
        for k, i in enumerate(stops(segs)):
            stop, t_end = job.route[k], None
            j = i + 1
            while j < len(segs) and segs[j][0] == segs[j][1]:
                if stop in want and abs((float(segs[j][3]) - float(segs[j][2])) - want[stop]) <= 1e-9:
                    t_end = float(segs[j][3])
                    break
                j += 1
            if t_end is None:                                  # no match: when the vehicle leaves the stop
                while j < len(segs) and segs[j][0] == segs[j][1]:
                    j += 1
                t_end = float(segs[j][2]) if j < len(segs) else float(segs[-1][3])
            ends[stop] = t_end
        return ends

    def lost_link(self, sim, job, t_start: float) -> Optional[Dict[str, Any]]:
        """B-123: None, or the cut of this job by the lost-link ladder (module docstring). Call after apply()."""
        ll = self._ll
        retry = ll["mode"] == "replay_retry"
        pieces: Dict[int, List[tuple]] = {}
        trig = None
        for v in job.vehicles:
            pc = pieces[v.id] = self._ll_pieces(v, sim._last_segments.get(v.id) or [])
            if getattr(v.cls, "flies", False):
                continue
            runs = self._ll_runs(pc)
            if not runs:
                continue
            if retry:
                allow = [0.0] * len(runs)
            else:
                fp = self._ll_pieces(v, self._ll_filed.get(v.id) or [])
                allow = [fp[b][1] - fp[a][0] for a, b in self._ll_runs(fp)]
                if len(allow) != len(runs):
                    self.m["ll_unmatched_jobs"] += 1
                    continue
            for (ia, ib), al in zip(runs, allow):
                t_loss = pc[ia][0]
                if not retry and ib == len(pc) - 1:           # unplanned: the plan ends out of view: no filed exit
                    continue
                if pc[ib][1] - t_loss > al + ll["t_hold"] + 1e-9:
                    t_dec = t_loss + al + ll["t_hold"]
                    if trig is None or t_dec < trig[0]:
                        trig = (t_dec, v.id, t_loss, al)
                    break
        if trig is None:
            return None
        items = list(job.items) + list(job.backhaul)
        if retry and any(getattr(c, "ll_returns", 0) > 0 for c in items):
            self.m["ll_authorised_jobs"] += 1                 # the one authorised retry: not interrupted
            self.ll_authorised_t.append(float(t_start))
            return None
        t_dec, trig_vid, t_loss, allow_h = trig
        fac = ll["factor"]
        info: Dict[int, Dict[str, Any]] = {}
        for v in job.vehicles:
            pc = pieces[v.id]
            segs = [list(x) for x in (sim._last_segments.get(v.id) or [])]
            km = lambda p, f0, f1: abs(f1 - f0) * sim._leg_km(v, p[4], p[5])
            if not pc or t_dec >= pc[-1][1] - 1e-12 or getattr(v.cls, "flies", False):   # its own plan is not cut
                d = sum(km(p, p[6], p[7]) for p in pc if p[3])
                info[v.id] = {"t_free": float(segs[-1][3]) if segs else t_start, "site": segs[-1][1] if segs else v.location,
                              "segments": segs, "returned": False, "return_h": 0.0, "km": d,
                              "km_empty": sum(km(p, p[6], p[7]) for p in pc if p[3] and p[8] <= 0.0)}
                continue
            kd = next(k for k, p in enumerate(pc) if p[0] <= t_dec < p[1])
            new, d_km, d_empty = [], 0.0, 0.0
            cut = []                                          # the plan up to the decision, piece by piece
            for p in pc[:kd + 1]:
                t1 = min(p[1], t_dec)
                if p[3]:
                    g1 = p[6] + (t1 - p[0]) / (p[1] - p[0]) * (p[7] - p[6])
                    new.append([p[4], p[5], p[0], t1, p[8], (p[6], g1)])
                    cut.append((p, t1, g1))
                    d = km(p, p[6], g1)
                    d_km += d
                    d_empty += d if p[8] <= 0.0 else 0.0
                else:
                    new.append([p[4], p[4], p[0], t1, p[8]])
                    cut.append((p, t1, 0.0))
            load = pc[kd][8]
            ia = kd                                           # first piece of the isolation the vehicle is in
            while not pc[kd][2] and ia > 0 and not pc[ia - 1][2]:
                ia -= 1
            tau = t_dec
            if not pc[kd][2]:                                 # isolated: retrace what it drove since the loss
                for p, t1, g1 in reversed(cut[ia:]):
                    if p[3] and t1 > p[0]:
                        dt = (t1 - p[0]) / fac
                        new.append([p[4], p[5], tau, tau + dt, load, (g1, p[6])])
                        tau += dt
                        d = km(p, p[6], g1)
                        d_km += d
                        d_empty += d if load <= 0.0 else 0.0
                first, f_at = pc[ia], pc[ia][6]
            else:                                             # linked (a team partner): it stops where it is
                first, f_at = pc[kd], (cut[-1][2] if pc[kd][3] else 0.0)
            site = first[4]
            if first[3] and f_at > 0.0:                       # from the last linked sample on to the leg's origin site
                dt = f_at * (first[1] - first[0]) / (first[7] - first[6])
                new.append([first[4], first[5], tau, tau + dt, load, (f_at, 0.0)])
                tau += dt
                d = km(first, 0.0, f_at)
                d_km += d
                d_empty += d if load <= 0.0 else 0.0
            info[v.id] = {"t_free": tau, "site": site, "segments": new, "returned": True, "return_h": tau - t_dec,
                          "km": d_km, "km_empty": d_empty}
        v0 = job.vehicles[0]
        segs0 = sim._last_segments.get(v0.id) or []
        ends = self._ll_unload_ends(job, segs0, self._ll_filed.get(v0.id) or [])
        delivered = [(c, ends[c.dest]) for c in job.items if ends.get(c.dest, math.inf) <= t_dec + 1e-9]
        done = {id(c) for c, _ in delivered}
        loaded = any(sg[0] != sg[1] and float(sg[4]) > 0.0 and float(sg[2]) < t_dec for sg in segs0)
        bh_on = False
        if job.backhaul:
            last = [sg for sg in segs0 if sg[0] != sg[1]]
            bh_on = bool(last) and float(last[-1][2]) < t_dec
        returned = [(c, loaded) for c in job.items if id(c) not in done] + [(c, bh_on) for c in job.backhaul]
        n_ret = sum(1 for i in info.values() if i["returned"])
        self.m["ll_returns"] += n_ret
        self.m["ll_return_h"] += sum(i["return_h"] for i in info.values())
        self.m["ll_aborted_jobs"] += 1
        self.m["ll_reauctioned_items"] += len(returned)
        self.m["ll_delivered_before_abort"] += len(delivered)
        self.m["ll_items_not_at_origin"] += sum(1 for c, on in returned if on and info[v0.id]["site"] != c.origin)
        self.ll_log.append({"t_commit": float(t_start), "t_loss": float(t_loss), "t_decide": float(t_dec),
                            "filed_h": float(allow_h), "vehicle": int(trig_vid), "returns": int(n_ret),
                            "sites": [info[v.id]["site"] for v in job.vehicles],
                            "return_h": float(sum(i["return_h"] for i in info.values())),
                            "items_returned": len(returned), "items_delivered": len(delivered),
                            "start": str(segs0[0][0] if segs0 else v0.location),
                            "pad": str(items[0].origin), "route": [str(x) for x in job.route]})
        return {"t_decide": t_dec, "t_loss": t_loss, "t_release": max(t_dec, t_loss + allow_h + ll["lease"]),
                "vehicles": info, "delivered": delivered, "returned": returned}

    def summary(self) -> Dict[str, float]:
        out = {f"road_{k}": float(v) for k, v in self.m.items()}
        out.update({"road_single_share": float(self.cfg["single_share"]), "road_bay_km": float(self.cfg["bay_km"]),
                    "road_single_km": float(self.single.sum()) * 0.1,
                    "road_resources": int(self.res_of.max() + 1) if (self.res_of >= 0).any() else 0})
        for o, w in sorted(self.wait_by_owner.items()):
            out[f"road_wait_h_owner_{o}"] = w
        return out
