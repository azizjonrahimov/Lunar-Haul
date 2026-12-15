"""Earth-link windows (``lunarsim-earth-link`` v1, research thread R-1 "Earth in sight"): reader and link queries.

The file ``data/comms/<terrain>/earth_link-v1.json`` is written by ``tools/comms/earth_link.py`` from SPICE
(Earth's topocentric direction in MOON_ME) and terrain horizon masks in Earth's wedge (5 m tile near field,
80 m polar LOLA DEM out to 300 km). This module reads it (EarthLink) and holds the engine's opt-in model of the
Scenario field ``comms`` (CommsModel, B-41; rules below).

Time axis: epochs every ``time.step_min`` minutes from ``time.start_utc``; epoch i covers [i, i + 1) steps.
Windows: the linked intervals of a series as epoch-index pairs [start, end), end exclusive, stored
delta-encoded as ``[s0, l0, g1, l1, g2, l2, ...]``: start0 = s0, end0 = s0 + l0, start1 = end0 + g1, ...

Criteria (Earth's disc against the terrain horizon h at Earth's grid bearing, seen from the antenna):
    any_part        upper limb above the horizon: elevation + apparent radius > h
    centre+0.5deg   centre at least 0.5 deg above the horizon
    centre+2deg     centre at least 2 deg above the horizon
Modes:
    dte             direct to Earth from the rover antenna (2.5 m)
    dte+mast        direct, or line of sight to the mast top at BASE (10 m) within 10 km while the mast sees Earth
Keys: points by site id ("BASE", "PAD_A@1", ...; pads by sites.json standoff key) and legs as in
lunarsim/rover/tables.legs_from_sites ("BASE->DEPOT", "PAD_A@1->BASE"); a leg is linked only when every
sample along its route is linked (teleoperation needs the link for the whole drive).

    from lunarsim.comms import EarthLink
    el = EarthLink.load("data/comms/connecting_ridge/earth_link-v1.json")
    el.linked("BASE->DEPOT", t_h=100.0, criterion="any_part")
    el.next_change("BASE->DEPOT", 100.0)       # (linked now?, hours until that changes)
    python -m lunarsim.comms data/comms/connecting_ridge/earth_link-v1.json --legs
"""
from __future__ import annotations

import json
import math
from bisect import bisect_right
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

EARTH_LINK_FORMAT = "lunarsim-earth-link"
EARTH_LINK_VERSION = 1
EARTH_LINK_SAMPLES_FORMAT = "lunarsim-earth-link-samples"   # per route sample windows (earth_link-v1-samples.json)
CRITERIA = ("any_part", "centre+0.5deg", "centre+2deg")
MODES = ("dte", "dte+mast")


# ---------------------------------------------------------------------------------------------------------
# run-length windows
# ---------------------------------------------------------------------------------------------------------
def runs(mask: np.ndarray) -> np.ndarray:
    """(k, 2) int array of [start, end) index pairs of the True runs of a boolean series."""
    m = np.asarray(mask, dtype=bool)
    if m.size == 0:
        return np.zeros((0, 2), dtype=np.int64)
    d = np.diff(np.concatenate([[0], m.view(np.int8), [0]]))
    return np.stack([np.flatnonzero(d == 1), np.flatnonzero(d == -1)], axis=1).astype(np.int64)


def encode_windows(w: np.ndarray) -> List[int]:
    """[s0, l0, g1, l1, ...] from (k, 2) [start, end) pairs."""
    out: List[int] = []
    prev_end = 0
    for s, e in np.asarray(w, dtype=np.int64).reshape(-1, 2):
        out += [int(s - prev_end), int(e - s)]
        prev_end = e
    return out


def decode_windows(code: Sequence[int]) -> np.ndarray:
    """(k, 2) [start, end) pairs from the delta code."""
    c = np.asarray(code, dtype=np.int64).reshape(-1, 2)
    if c.size == 0:
        return np.zeros((0, 2), dtype=np.int64)
    bounds = np.cumsum(c.reshape(-1))
    return bounds.reshape(-1, 2)


def windows_to_mask(w: np.ndarray, n: int) -> np.ndarray:
    m = np.zeros(n, dtype=bool)
    for s, e in np.asarray(w).reshape(-1, 2):
        m[s:e] = True
    return m


def summarize(w: np.ndarray, n: int, step_h: float) -> Dict[str, float]:
    """Link fraction, window count and mean length, and the unlinked gaps (series ends included)."""
    w = np.asarray(w, dtype=np.int64).reshape(-1, 2)
    on = int((w[:, 1] - w[:, 0]).sum()) if len(w) else 0
    edges = np.concatenate([[0], w.reshape(-1), [n]]).reshape(-1, 2)      # [gap start, gap end) pairs
    gaps = edges[:, 1] - edges[:, 0]
    gaps = gaps[gaps > 0]
    lens = w[:, 1] - w[:, 0] if len(w) else np.zeros(0)
    return {"fraction": round(on / n, 5), "n_windows": int(len(w)),
            "mean_window_h": round(float(lens.mean()) * step_h, 2) if len(lens) else 0.0,
            "mean_gap_h": round(float(gaps.mean()) * step_h, 2) if len(gaps) else 0.0,
            "max_gap_h": round(float(gaps.max()) * step_h, 2) if len(gaps) else 0.0}


def validate(doc: Dict[str, Any]) -> List[str]:
    """Structural check of an Earth-link document ([] = valid): header, time axis, and for every point, leg and the
    mast a window code per mode and criterion that decodes to sorted, non-overlapping windows inside the series,
    with a summary fraction equal to the decoded one."""
    errs: List[str] = []
    if doc.get("format") != EARTH_LINK_FORMAT or doc.get("version") != EARTH_LINK_VERSION:
        return [f"format/version must be {EARTH_LINK_FORMAT} v{EARTH_LINK_VERSION}"]
    try:
        n = int(doc["time"]["n"])
        step_h = float(doc["time"]["step_min"]) / 60.0
    except (KeyError, TypeError, ValueError):
        return ["time.n and time.step_min are required"]

    def check(where, code, summ):
        if not isinstance(code, list) or len(code) % 2 or any(not isinstance(v, int) or v < 0 for v in code):
            errs.append(f"{where}: window code must be an even-length list of non-negative integers")
            return
        w = decode_windows(code)
        # Phase 8 (U3): `<=` rejects touching windows too (a zero gap is one window written as two), as
        # illumination.validate already did; no shipped link file has one (checked over 22,652 window codes)
        if len(w) and (w[0, 0] < 0 or w[-1, 1] > n or np.any(w[:, 1] <= w[:, 0]) or np.any(w[1:, 0] <= w[:-1, 1])):
            errs.append(f"{where}: windows must be sorted, non-empty, non-overlapping and inside [0, {n}]")
            return
        if summ is not None and abs(summarize(w, n, step_h)["fraction"] - summ.get("fraction", -1)) > 1e-5:
            errs.append(f"{where}: summary fraction does not match the windows")

    for kind in ("points", "legs"):
        for key, e in doc.get(kind, {}).items():
            if kind == "legs" and e.get("route", True) is None:
                continue
            for mode in MODES:
                for c in CRITERIA:
                    try:
                        check(f"{kind}.{key}.{mode}.{c}", e["windows"][mode][c], e["summary"][mode][c])
                    except KeyError:
                        errs.append(f"{kind}.{key}: missing windows or summary for {mode} / {c}")
    if doc.get("mast"):
        for c in CRITERIA:
            check(f"mast.{c}", doc["mast"]["windows"].get(c), doc["mast"].get("summary", {}).get(c))
    return errs


def validate_samples(doc: Dict[str, Any]) -> List[str]:
    """Structural check of a samples file, v1 or v2 ([] = valid): every series decodes to sorted windows inside the
    series, every sample names one series per criterion, every leg (and in v2 every route per lighting) lists valid
    sample ids from the leg's first site to its last."""
    errs: List[str] = []
    if doc.get("format") != EARTH_LINK_SAMPLES_FORMAT or doc.get("version") not in (1, 2):
        return [f"format/version must be {EARTH_LINK_SAMPLES_FORMAT} v1 or v2"]
    try:
        n = int(doc["time"]["n"])
        crit = list(doc["criteria"])
        samples, series = doc["samples"], doc["series"]
    except (KeyError, TypeError, ValueError):
        return ["time.n, criteria, samples and series are required"]
    if not crit or crit != list(CRITERIA[:len(crit)]):
        errs.append(f"criteria must be a prefix of {list(CRITERIA)}")
    for k, code in enumerate(series):
        if not isinstance(code, list) or len(code) % 2 or any(not isinstance(v, int) or v < 0 for v in code):
            errs.append(f"series[{k}]: window code must be an even-length list of non-negative integers")
            continue
        w = decode_windows(code)
        if len(w) and (w[-1, 1] > n or np.any(w[:, 1] <= w[:, 0]) or np.any(w[1:, 0] <= w[:-1, 1])):   # U3
            errs.append(f"series[{k}]: windows must be sorted, non-empty, non-overlapping and inside [0, {n}]")
    for i, s in enumerate(samples):
        w = s.get("w")
        if not isinstance(w, list) or len(w) != len(crit) or any(not isinstance(v, int) or not 0 <= v < len(series)
                                                                 for v in w):
            errs.append(f"samples[{i}].w: one series index per criterion")

    def check_ids(where, leg, ids):
        if not isinstance(ids, list) or any(not isinstance(v, int) or not 0 <= v < len(samples) for v in ids):
            errs.append(f"{where}: sample ids out of range")
            return
        a, _, b = leg.partition("->")
        if ids and (samples[ids[0]].get("id") != a or samples[ids[-1]].get("id") != b):
            errs.append(f"{where}: must run from sample {a} to sample {b}")

    for leg, ids in doc.get("legs", {}).items():
        check_ids(f"legs.{leg}", leg, ids)
    if doc["version"] == 2:
        lights = doc.get("lighting") or []
        routes = doc.get("routes") or {}
        if set(routes) != set(doc.get("legs", {})):
            errs.append("routes must list the same legs as legs")
        for leg, per in routes.items():
            if set(per) != set(lights):
                errs.append(f"routes.{leg}: one list per lighting {lights}")
                continue
            for L, ids in per.items():
                check_ids(f"routes.{leg}.{L}", leg, ids)
    return errs


# ---------------------------------------------------------------------------------------------------------
# reader
# ---------------------------------------------------------------------------------------------------------
class EarthLink:
    """Read-only access to a lunarsim-earth-link v1 document. Times are hours since time.start_utc."""

    def __init__(self, doc: Dict[str, Any]):
        if doc.get("format") != EARTH_LINK_FORMAT or doc.get("version") != EARTH_LINK_VERSION:
            raise ValueError(f"not a {EARTH_LINK_FORMAT} v{EARTH_LINK_VERSION} document")
        self.doc = doc
        self.n = int(doc["time"]["n"])
        self.step_h = float(doc["time"]["step_min"]) / 60.0
        self.horizon_h = self.n * self.step_h
        self._cache: Dict[Tuple[str, str, str], np.ndarray] = {}
        self._lists: Dict[Tuple[str, str, str], Tuple[List[int], List[int]]] = {}

    @classmethod
    def load(cls, path: str, samples: bool = False) -> "EarthLink":
        """Read the file; samples=True also reads the per-sample file it names (same folder)."""
        import os
        with open(path, encoding="utf-8") as f:
            el = cls(json.load(f))
        if samples:
            el.load_samples(os.path.join(os.path.dirname(os.path.abspath(path)), el.doc["samples_file"]["file"]))
        return el

    # ---- per route sample (earth_link-v1-samples.json.gz: hourly direct windows) --------------------------
    def load_samples(self, path: str) -> None:
        import gzip
        with open(path, "rb") as f:
            raw = f.read()
        doc = json.loads(gzip.decompress(raw) if raw[:2] == b"\x1f\x8b" else raw)
        if doc.get("format") != EARTH_LINK_SAMPLES_FORMAT:
            raise ValueError(f"{path}: not a {EARTH_LINK_SAMPLES_FORMAT} document")
        if doc["time"].get("start_utc", "2028-01-01 00:00") != self.doc["time"].get("start_utc", "2028-01-01 00:00"):
            raise ValueError(f"{path}: the samples start at {doc['time'].get('start_utc')}, the link file at "
                             f"{self.doc['time'].get('start_utc')}")
        self.samples = doc
        self._s_step_h = float(doc["time"]["step_min"]) / 60.0
        self._s_cache: Dict[int, np.ndarray] = {}

    def leg_samples(self, leg: str) -> List[int]:
        """Sample indices of a leg in route order (end points included)."""
        return self.samples["legs"][leg]

    def _series(self, sid: int) -> np.ndarray:
        if sid not in self._s_cache:
            self._s_cache[sid] = decode_windows(self.samples["series"][sid])
        return self._s_cache[sid]

    def sample_wait_h(self, sample: int, t_h: float, criterion: str = "any_part", mode: str = "dte",
                      wrap: bool = False) -> float:
        """Hours from t until the sample is linked (0 if it is linked now; inf if never again in the series).
        Sample series are hourly; in mode dte+mast the sample is also linked while it sees the mast and the mast is
        linked (the mast's own 10-min series)."""
        s = self.samples["samples"][sample]
        w = self._series(s["w"][CRITERIA.index(criterion)])
        n_s = int(self.samples["time"]["n"])
        x = t_h / self._s_step_h
        if wrap:
            x %= n_s
        elif not 0 <= x < n_s:
            raise ValueError(f"t = {t_h} h outside the sample series")
        i = int(math.floor(x + 1e-9))
        j = int(np.searchsorted(w[:, 0], i, side="right")) - 1
        if j >= 0 and i < w[j, 1]:
            return 0.0
        best = (w[j + 1, 0] - x) * self._s_step_h if j + 1 < len(w) else math.inf
        if mode == "dte+mast" and s.get("mast_los"):
            up, dt = self.next_change("mast", (x * self._s_step_h) % self.horizon_h if wrap else x * self._s_step_h,
                                      criterion, "dte", wrap)
            best = 0.0 if up else min(best, dt)
        return max(0.0, best)

    def points(self) -> List[str]:
        return list(self.doc["points"])

    def legs(self) -> List[str]:
        return list(self.doc["legs"])

    def _entry(self, key: str) -> Dict[str, Any]:
        if key in self.doc["legs"]:
            return self.doc["legs"][key]
        if key in self.doc["points"]:
            return self.doc["points"][key]
        if key == "mast" and self.doc.get("mast"):
            return self.doc["mast"]
        raise KeyError(f"no point or leg {key!r}")

    def windows(self, key: str, criterion: str = "any_part", mode: str = "dte") -> np.ndarray:
        """(k, 2) epoch-index [start, end) pairs when `key` is linked."""
        if criterion not in CRITERIA or mode not in MODES:
            raise ValueError(f"criterion in {CRITERIA}, mode in {MODES}")
        ck = (key, criterion, mode)
        if ck not in self._cache:
            e = self._entry(key)
            wins = e["windows"] if key == "mast" else e["windows"][mode]   # the mast has direct windows only
            self._cache[ck] = decode_windows(wins[criterion])
        return self._cache[ck]

    def _index(self, t_h: float, wrap: bool) -> int:
        i = int(math.floor(t_h / self.step_h + 1e-9))
        if wrap:
            return i % self.n
        if not 0 <= i < self.n:
            raise ValueError(f"t = {t_h} h outside the series (0 to {self.horizon_h} h); pass wrap=True to repeat it")
        return i

    def linked(self, key: str, t_h: float, criterion: str = "any_part", mode: str = "dte", wrap: bool = False) -> bool:
        w = self.windows(key, criterion, mode)
        i = self._index(t_h, wrap)
        j = int(np.searchsorted(w[:, 0], i, side="right")) - 1
        return bool(j >= 0 and i < w[j, 1])

    def next_change(self, key: str, t_h: float, criterion: str = "any_part", mode: str = "dte",
                    wrap: bool = False) -> Tuple[bool, float]:
        """(linked at t, hours from t until the state changes); inf if it never changes again (with wrap=True the
        series repeats, so only a series with no window at all never changes)."""
        ck = (key, criterion, mode)
        lists = self._lists.get(ck)
        if lists is None:
            w = self.windows(key, criterion, mode)
            lists = self._lists[ck] = (w[:, 0].tolist(), w[:, 1].tolist())
        starts, ends = lists
        x = t_h / self.step_h
        if wrap:
            x %= self.n
        elif not 0 <= x < self.n:
            raise ValueError(f"t = {t_h} h outside the series (0 to {self.horizon_h} h); pass wrap=True to repeat it")
        i = int(x + 1e-9)
        j = bisect_right(starts, i) - 1
        if j >= 0 and i < ends[j]:
            return True, (ends[j] - x) * self.step_h
        if j + 1 < len(starts):
            return False, (starts[j + 1] - x) * self.step_h
        if wrap and starts:
            return False, (self.n - x + starts[0]) * self.step_h
        return False, math.inf

    def summary(self, key: str, criterion: str = "any_part", mode: str = "dte") -> Dict[str, float]:
        return summarize(self.windows(key, criterion, mode), self.n, self.step_h)


# ---------------------------------------------------------------------------------------------------------
# engine model (B-41): the opt-in Scenario field `comms`
# ---------------------------------------------------------------------------------------------------------
# Scenario.comms (None = off; the engine never builds this model and runs unchanged):
#   mode               "always" (no link rule: results identical to comms=None) | "dte" | "dte+relay"
#   criterion          one of CRITERIA (default "any_part")
#   link_series        path to earth_link-v1.json (default DEFAULT_LINK_SERIES; its samples file is read too)
#   relay              {"coverage": p in [0, 1], "gap_model": "parametric", "mean_gap_h": g} for dte+relay, or
#                      {"coverage": p, "gap_model": "periodic", "period_h": T}: up p T, down (1 - p) T, random phase
#                      (B-48 sensitivity: an orbit's near-periodic pass, DRM-0 T = 784 min or RC 3.1 T ~ 30 h)
#   intervention_scale strategic policies (B-48 sensitivity): a leg's intervention count k becomes Poisson(s k) (mean
#                      s times the driving table's), or the hazard rate is scaled by s; default 1 = unchanged
#   outcome metrics    summary(cargo) adds, over the cargo ready inside the year: prio1_completion_share (urgent items
#                      delivered inside the year / ready), delay_prio1_p90_censored_h and _mean_censored_h (every
#                      ready urgent item; one not delivered inside the year counts with horizon - ready, a lower
#                      bound on its wait), delay_prio1_p90_censored_is_bound (1 when a censored wait is among the order
#                      statistics the p90 interpolates or below them, so the p90 is a lower bound; always so when
#                      completion < 90 %), completion_share_bulk
#                      and _landed (item shares; landed = neither bulk nor return), delivered_bulk_kg_in_horizon and
#                      delivered_landed_kg_in_horizon
#   mast               {"site": "BASE", "height_m": 10, "range_km": 10} or None (the mast the link file was built for)
#   supervised_policy  "strict" (default) | "strategic" | "strategic+avoid"
#   start_year         2028-2031 (the series year engine hour 0 maps to; default: the series' first year), or start_h
#                      (hours from the series start, 2028-01-01 00:00 UTC for v1); engine times past the series end
#                      wrap around it. B-63: with link_series earth_link-v3.json (2032-2046) start_year 2032-2046;
#                      a year outside the link file's span is rejected
#   defer_wait_h       a job whose planned blackout wait exceeds this is not committed now (the rover stays free
#                      and dispatch wakes up when the link returns); default DEFAULT_DEFER_WAIT_H; null = commit
#                      whatever the wait (the rover parks with the job until the link comes)
# Rules (Modelled; R-1 note "Experiment design in our engine"):
#   teleop             starts a drive or a load/unload only while the leg (every 100 m route sample) or the site is
#                      linked; if the link drops mid-way the rover parks and resumes at the next link-up
#   supervised strict  as teleop
#   supervised         drives without a link, but each intervention (driving tables' count per leg, or
#     strategic        HAZARD_SUPERVISED_PER_KM without tables) sits at a uniformly drawn route sample and waits for
#                      that sample's next link-up (hourly sample series); planning does not foresee these waits
#   supervised         as strategic, with a look-ahead: before committing, every route sample is checked at the time
#     strategic+avoid  the rover would pass it; if an intervention there would wait longer than defer_wait_h the job
#                      is deferred (dispatch wakes up when that link returns), and routes with a never-linked sample
#                      are never taken. (A static rule, each sample's long-run expected wait sum(g^2)/(2 sum g) against
#                      defer_wait_h, is degenerate: 160-1270 h on every leg under DTE, <= the relay gap with any relay;
#                      leg_worst_expected_wait() keeps it as a diagnostic.)
#   supervised         B-57: the look-ahead with its own limit bound_h (hours) in place of defer_wait_h: a job is
#     strategic+bound  deferred when some route sample's forecast wait at the rover's pass exceeds bound_h.
#                      bound_never "refuse" (default): a never-linked sample counts as an infinite wait, so its routes
#                      are never taken (bound_h = defer_wait_h is then the look-ahead exactly); "strategic": only
#                      finite forecasts are checked, and an intervention drawn on a never-linked sample is handled as
#                      under strategic. bound_h null = no limit = strategic. A deferred job's wake-up is rounded up to
#                      the next whole hour (the look-ahead's exact wake times, t_start + w, are all distinct and, with
#                      never-linked routes in play, multiply until dispatch stalls), so bound_h = defer_wait_h with
#                      "refuse" is the look-ahead with hourly wake-ups.
#   never_linked       strategic policies, B-57: "redraw" (default, every earlier run): an intervention drawn on a
#                      never-linked sample makes the committed job impossible; the job is refused and dispatch tries
#                      again later with a new draw (blackout_jobs_refused counts these). "strand": no such second
#                      chance, the rover waits there until the end of the simulated year. "rescue" (B-59, with
#                      rescue_h): help arrives after rescue_h hours (another rover parked as a local relay, a crew,
#                      a tow) and the rover drives on; the helper's own time is not modelled, which is optimistic.
#                      Rescue runs add blackout_rescues_never_linked and blackout_rescue_vehicle_h (inside the year).
#   rescue_scope       with never_linked "rescue" (B-60): "never_linked" (default, B-59): help only at samples that
#                      never see Earth; "any": every strategic intervention wait longer than rescue_h ends after
#                      rescue_h (the counters then count every capped wait, never-linked or not).
#   helpers            B-62, with never_linked "rescue" and rescue_scope "any" (DTE, any_part, no mast): the help of
#                      B-59/B-60 becomes a modelled vehicle. {"n": k, "home": "BASE", "service_h": S, "parking":
#                      file, "from_fleet": bool, "class": "LTV"}. When a strategic intervention wait exceeds rescue_h
#                      (the call threshold), a helper is called at the stop: it leaves home at the first time one of
#                      the k helpers is free for the whole trip (first fit in per-helper interval lists), drives to
#                      the held sample's best parking point (data/comms/connecting_ridge/parking-v1.json, top[0]:
#                      network distance + A* leg from BASE, at the class's nominal speed), waits there for the
#                      point's own hourly DTE link, serves S hours and drives home; the rover is released when the
#                      service ends. Assumed: operators foresee both the natural end of the wait and the release
#                      (ephemeris and terrain are known), so a helper is sent only when it ends the wait sooner;
#                      the helper's own driving needs no link and ignores the dark (still optimistic, much less
#                      so). No working parking point: no help (the natural wait; never-linked samples strand until
#                      the year ends). from_fleet true: the k helpers are taken out of the hauling fleet (the last
#                      k vehicles of their class in Scenario.fleet); false: they are extra vehicles. Adds
#                      helper_* columns (calls, helps, unserved, busy hours split into driving, parked waiting for
#                      Earth and service, utilisation, call -> release delay); blackout_rescues_never_linked then
#                      counts the helps and blackout_rescue_vehicle_h the rover-hours held until release.
#   autonomous         unaffected
#   relay              dte+relay: an alternating up/gap process independent of DTE, availability p, exponential gaps
#                      of mean g (default DEFAULT_RELAY_GAP_H), from its own random stream; a point is linked when
#                      DTE or the relay is up. Assumed: the relay sees every route point (no relay terrain masks; a
#                      relay in an elliptical frozen orbit over the pole is high in the sky)
#   operators          demand counts only while the vehicle's current leg or site is linked: the admission check
#                      at job start sees only the demand linked at that moment, so link-ups can bunch demand;
#                      operator_peak_demand is the largest hourly mean of concurrent linked demand
#   operators_strict   opt-in (B-45): operators are a hard capacity in the linked modes. Every committed job books the
#                      operator demand of its linked driving and stops (waits excluded); a later plan's vehicle that
#                      needs a link may drive a linked part only while the booked demand plus its own fits in
#                      n_operators, else it waits where it is (an "operator" wait; operator_wait_vehicle_h). Operators
#                      therefore go to jobs in commit order, which dispatch sets by priority and age, and the peak of
#                      the booked demand stays <= n_operators for the vehicles planned this way (teleop and supervised
#                      under the strict policy; autonomous attention and strategic interventions are booked unqueued).
#                      No effect in mode "always" (the v2 admission already books whole jobs) or on repositions.
#   legs missing       pad <-> pad has no route in the link file: linked when both end points are linked
# Random streams of their own (seed-derived), so the demand and operations streams are untouched.
import os as _os

COMMS_MODES = ("always", "dte", "dte+relay")
SUPERVISED_POLICIES = ("strict", "strategic", "strategic+avoid", "strategic+bound")
COMMS_KEYS = {"mode", "criterion", "link_series", "relay", "mast", "supervised_policy", "start_year", "start_h",
              "defer_wait_h", "operators_strict", "intervention_scale", "bound_h", "bound_never", "never_linked",
              "rescue_h", "rescue_scope", "helpers"}
RESCUE_SCOPES = ("never_linked", "any")    # never_linked "rescue": which intervention waits the help ends
BOUND_NEVER = ("refuse", "strategic")      # strategic+bound: a never-linked sample refuses the leg, or is ignored
NEVER_LINKED = ("redraw", "strand", "rescue")   # strategic: an intervention drawn on a never-linked sample
HELPER_KEYS = {"n", "home", "service_h", "parking", "from_fleet", "class"}
HELPER_HOMES = ("BASE",)                   # parking-v1.json gives the drive from BASE
# Assumed (B-62): one intervention session through the parked helper (set up the relay, diagnose, resolve) takes an
# hour, twelve times the engine's per-intervention recovery (INTERVENTION_RECOVERY_S = 300 s, Assumed)
DEFAULT_HELPER_SERVICE_H = 1.0
# columns CommsModel.summary() adds to a run (comms set); checks of "always" against the baseline drop these
SUMMARY_PREFIXES = ("blackout", "operator_peak", "operator_wait", "operator_waits", "linked_share",
                    "delivered_kg_in_horizon", "prio1_completion", "delay_prio1_p90_censored",
                    "delay_prio1_mean_censored", "completion_share", "delivered_bulk_kg_in_horizon",
                    "delivered_landed_kg_in_horizon")
_BIG_H = 1e12
DEFAULT_LINK_SERIES = _os.path.join("data", "comms", "connecting_ridge", "earth_link-v1.json")
DEFAULT_PARKING = _os.path.join("data", "comms", "connecting_ridge", "parking-v1.json")
SERIES_YEARS = (2028, 2029, 2030, 2031)
# Modelled: one LCRNS reference relay sees the south pole 324 of every 784 min (DRM-0), i.e. a 460 min gap per orbit;
# Esper et al., NTRS 20250003321, https://ntrs.nasa.gov/api/citations/20250003321/downloads/LCRNS_Esper_257.pdf
DEFAULT_RELAY_GAP_H = 460.0 / 60.0
# Assumed: interventions per km for supervised driving when no driving table is set (lunarsim.rover.tables HAZARD_PER_KM)
HAZARD_SUPERVISED_PER_KM = 0.10
# Assumed: operators do not reserve a rover for a job that must wait more than a day for its link; DTE windows are
# predictable from the ephemeris, so the job is planned for the next link-up instead
DEFAULT_DEFER_WAIT_H = 24.0
_EPS = 1e-9


def file_year_start_h(start_utc: str, horizon_h: float, year: int) -> float:
    """Hours from a series start (a 1 January, 00:00 UTC) to 1 January of `year`; the year must start inside the
    series (B-63: later link files)."""
    import datetime as _dt
    t0 = _dt.datetime.strptime(start_utc, "%Y-%m-%d %H:%M")
    if (t0.month, t0.day, t0.hour, t0.minute) != (1, 1, 0, 0):
        raise ValueError(f"link series start {start_utc} is not 1 January 00:00")
    days = (_dt.date(int(year), 1, 1) - t0.date()).days
    if days < 0 or 24.0 * days >= horizon_h:
        last = (t0 + _dt.timedelta(hours=horizon_h - 1)).year
        raise ValueError(f"comms start_year {year} is outside the link series ({t0.year}-{last})")
    return 24.0 * days


def year_start_h(year: int) -> float:
    """Hours from 2028-01-01 00:00 to 1 January of `year` (2028-2031)."""
    if year not in SERIES_YEARS:
        raise ValueError(f"comms start_year must be one of {SERIES_YEARS}")
    days = {2028: 0, 2029: 366, 2030: 731, 2031: 1096}[year]
    return 24.0 * days


class _Series:
    """A link state in engine hours: next_change(t) -> (up at t, hours until the state changes; inf = never)."""

    def next_change(self, t: float) -> Tuple[bool, float]:
        raise NotImplementedError

    def wait(self, t: float) -> float:
        up, dt = self.next_change(t)
        return 0.0 if up else dt

    def up_until(self, t: float) -> float:
        up, dt = self.next_change(t)
        return t + dt if up else t


class _Windows(_Series):
    def __init__(self, el: "EarthLink", key: str, criterion: str, mode: str, start_h: float):
        self.el, self.key, self.c, self.m, self.t0 = el, key, criterion, mode, start_h
        self._memo: Dict[float, Tuple[bool, float]] = {}

    def next_change(self, t):
        r = self._memo.get(t)
        if r is None:
            if len(self._memo) > 50000:
                self._memo.clear()
            r = self._memo[t] = self.el.next_change(self.key, (self.t0 + t) % self.el.horizon_h, self.c, self.m,
                                                    wrap=True)
        return r


class _Intervals(_Series):
    """Up during sorted disjoint [start, end) intervals (engine hours); down otherwise."""

    def __init__(self, iv: np.ndarray):
        self.iv = iv
        self._s = [float(x) for x in iv[:, 0]] if len(iv) else []      # plain lists: bisect on a scalar is ~10x
        self._e = [float(x) for x in iv[:, 1]] if len(iv) else []      # faster than numpy's searchsorted call

    def next_change(self, t):
        s, e = self._s, self._e
        j = bisect_right(s, t) - 1
        if j >= 0 and t < e[j]:
            return True, float(e[j] - t)
        return False, (float(s[j + 1] - t) if j + 1 < len(s) else math.inf)


class _Memo(_Series):
    """A combinator with a bounded memo of next_change(t) (the series are fixed, so the answer for t is too)."""

    def __init__(self, a: _Series, b: _Series):
        self.a, self.b = a, b
        self._memo: Dict[float, Tuple[bool, float]] = {}

    def next_change(self, t):
        r = self._memo.get(t)
        if r is None:
            if len(self._memo) > 50000:
                self._memo.clear()
            r = self._memo[t] = self._next_change(t)
        return r

    def _next_change(self, t):
        raise NotImplementedError


class _Or(_Memo):
    def _next_change(self, t):
        ua, da = self.a.next_change(t)
        ub, db = self.b.next_change(t)
        if not (ua or ub):
            return False, min(da, db)
        e = t
        for _ in range(100000):                       # the up run ends when both are down
            ua, da = self.a.next_change(e)
            ub, db = self.b.next_change(e)
            ne = max(e + da if ua else e, e + db if ub else e)
            if ne <= e + _EPS or not math.isfinite(ne):
                return True, (ne - t if not math.isfinite(ne) else e - t)
            e = ne
        return True, e - t


class _And(_Memo):
    def _next_change(self, t):
        ua, da = self.a.next_change(t)
        ub, db = self.b.next_change(t)
        if ua and ub:
            return True, min(da, db)
        e = t
        for _ in range(100000):                       # wait until both are up at the same time
            ua, da = self.a.next_change(e)
            ub, db = self.b.next_change(e)
            if ua and ub:
                return False, e - t
            step = max(0.0 if ua else da, 0.0 if ub else db)
            if not math.isfinite(step):
                return False, math.inf
            # Phase 8 (U2): never a zero step. At large e a tiny step can be absorbed (e + step == e), and the loop
            # would spin 100,000 times and report "never linked"; _apply already guards its own steps this way
            e += max(step, _EPS)
        return False, math.inf


class CommsModel:
    """The engine's view of Earth links (see the block comment above). Built only when Scenario.comms is set."""

    def __init__(self, cfg: Dict[str, Any], standoff: str, seed: int, horizon_h: float, pads: Sequence[str],
                 find=None):
        unknown = set(cfg) - COMMS_KEYS
        if unknown:
            raise ValueError(f"unknown comms keys {sorted(unknown)}; known: {sorted(COMMS_KEYS)}")
        self.mode = cfg.get("mode", "dte")
        if self.mode not in COMMS_MODES:
            raise ValueError(f"comms mode {self.mode!r} not in {COMMS_MODES}")
        self.criterion = cfg.get("criterion", "any_part")
        if self.criterion not in CRITERIA:
            raise ValueError(f"comms criterion {self.criterion!r} not in {CRITERIA}")
        self.policy = cfg.get("supervised_policy", "strict")
        if self.policy not in SUPERVISED_POLICIES:
            raise ValueError(f"comms supervised_policy {self.policy!r} not in {SUPERVISED_POLICIES}")
        if ("bound_h" in cfg or "bound_never" in cfg) and self.policy != "strategic+bound":
            raise ValueError("comms bound_h / bound_never need supervised_policy 'strategic+bound'")
        bh = cfg.get("bound_h")
        self.bound_h = math.inf if bh is None else float(bh)
        if self.bound_h < 0:
            raise ValueError("comms bound_h must be >= 0 (or null for no limit)")
        self.bound_never = cfg.get("bound_never", "refuse")
        if self.bound_never not in BOUND_NEVER:
            raise ValueError(f"comms bound_never {self.bound_never!r} not in {BOUND_NEVER}")
        self.never_linked = cfg.get("never_linked", "redraw")
        if self.never_linked not in NEVER_LINKED:
            raise ValueError(f"comms never_linked {self.never_linked!r} not in {NEVER_LINKED}")
        if "never_linked" in cfg and not self.policy.startswith("strategic"):
            raise ValueError("comms never_linked needs a strategic supervised_policy")
        if (self.never_linked == "rescue") != ("rescue_h" in cfg):
            raise ValueError("comms rescue_h is required with never_linked 'rescue' and rejected otherwise")
        self.rescue_h = float(cfg["rescue_h"]) if "rescue_h" in cfg else None
        if self.rescue_h is not None and not (self.rescue_h >= 0 and math.isfinite(self.rescue_h)):
            raise ValueError("comms rescue_h must be a finite number >= 0")
        if "rescue_scope" in cfg and self.never_linked != "rescue":
            raise ValueError("comms rescue_scope needs never_linked 'rescue'")
        self.rescue_scope = cfg.get("rescue_scope", "never_linked")
        if self.rescue_scope not in RESCUE_SCOPES:
            raise ValueError(f"comms rescue_scope {self.rescue_scope!r} not in {RESCUE_SCOPES}")
        self.helpers = self._parse_helpers(cfg)
        self.never_strandings = 0
        self.rescues = 0
        self.rescue_h_booked = 0.0
        sy = cfg.get("start_year")
        if "start_h" in cfg:
            self.start_h: Optional[float] = float(cfg["start_h"])
        elif sy is None or int(sy) in SERIES_YEARS:
            self.start_h = year_start_h(int(sy or 2028))
        else:
            self.start_h = None                  # B-63: a later year, resolved against the link file below
        dw = cfg.get("defer_wait_h", DEFAULT_DEFER_WAIT_H)
        self.defer_wait_h = math.inf if dw is None else float(dw)
        self.wakes: set = set()
        self.jobs_deferred = 0
        self.standoff, self.pads, self.horizon_h = str(standoff), set(pads), float(horizon_h)
        self.active = self.mode != "always"
        self.mast = cfg.get("mast")
        self.link_mode = "dte+mast" if self.mast else "dte"
        self.operators_strict = bool(cfg.get("operators_strict", False))
        self._op: Optional[_Series] = None                                # the plan's operator availability (strict)
        self.op_wait_h = 0.0
        self.op_waits = 0
        self.el: Optional[EarthLink] = None
        self.relay: Optional[_Intervals] = None
        self.rng_iv = np.random.default_rng([int(seed), 41, 1])          # intervention positions
        # metrics
        self.wait_h = {"teleop": 0.0, "supervised": 0.0, "autonomous": 0.0}
        self.jobs_delayed = 0
        self.jobs_refused = 0
        self.missing_legs: set = set()
        self.waits: List[list] = []                                       # [veh, t0, t1, where, kind] for the trace
        self.hour_demand = np.zeros(int(math.ceil(horizon_h)) + 2)
        self.op_segs: List[Tuple[float, float, float]] = []               # linked operator demand (active mode)
        self.leg_uses: Dict[str, int] = {}
        self.linked_share_by_leg: Dict[str, float] = {}
        self._series: Dict[Any, _Series] = {}
        self._last: Dict[int, Dict[str, Any]] = {}
        self._km_of = None
        self._never: Dict[Tuple[str, str], bool] = {}
        self._ew: Dict[Any, float] = {}
        self._pass_cache: Dict[Tuple[int, int], float] = {}
        self._leg_pass: Dict[Tuple, float] = {}
        self._serve: Dict[Tuple, bool] = {}
        self.jobs_avoided = 0
        self.delivered_in_horizon_kg = 0.0
        if not self.active:
            if self.start_h is None:
                raise ValueError(f"comms start_year {sy} needs a link_series file that covers it")
            return
        path = cfg.get("link_series") or DEFAULT_LINK_SERIES
        path = find(path) if find else path
        self.el = EarthLink.load(path, samples=True)
        if sy is not None and "start_h" not in cfg:  # the start year against the file's own span (v1: unchanged)
            self.start_h = file_year_start_h(self.el.doc["time"]["start_utc"], self.el.horizon_h, int(sy))
        if self.helpers is not None:
            self._load_parking(find)
        if self.mast:
            fm = self.el.doc.get("mast") or {}
            want = (fm.get("site"), float(fm.get("height_m", -1)), float(fm.get("range_km", -1)))
            got = (self.mast.get("site", "BASE"), float(self.mast.get("height_m", 10.0)), float(self.mast.get("range_km", 10.0)))
            if got != want:
                raise ValueError(f"comms mast {got} differs from the mast the link file was built for {want}")
        self.iv_scale = float(cfg.get("intervention_scale", 1.0))
        if self.iv_scale < 0:
            raise ValueError("comms intervention_scale must be >= 0")
        if self.mode == "dte+relay":
            r = cfg.get("relay") or {}
            model = r.get("gap_model", "parametric")
            if model not in ("parametric", "periodic"):
                raise ValueError("relay gap_model must be 'parametric' or 'periodic'")
            p = float(r.get("coverage", 0.8))
            rng_r = np.random.default_rng([int(seed), 41, 2])
            if model == "periodic":
                T = float(r.get("period_h", 784.0 / 60.0))
                if not 0.0 <= p <= 1.0 or T <= 0:
                    raise ValueError("relay coverage must be in [0, 1] and period_h > 0")
                self._relay_p, self._relay_g = p, (1.0 - p) * T
                self.relay = _Intervals(self._periodic_intervals(p, T, rng_r))
            else:
                g = float(r.get("mean_gap_h", DEFAULT_RELAY_GAP_H))
                if not 0.0 <= p <= 1.0 or g <= 0:
                    raise ValueError("relay coverage must be in [0, 1] and mean_gap_h > 0")
                self._relay_p, self._relay_g = p, g
                self.relay = _Intervals(self._relay_intervals(p, g, rng_r))

    # ---- helpers (B-62) ------------------------------------------------------------------------------------
    def _parse_helpers(self, cfg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        h = cfg.get("helpers")
        if h is None:
            return None
        if not isinstance(h, dict):
            raise ValueError("comms helpers must be an object")
        unknown = set(h) - HELPER_KEYS
        if unknown:
            raise ValueError(f"unknown comms helpers keys {sorted(unknown)}; known: {sorted(HELPER_KEYS)}")
        if self.never_linked != "rescue" or self.rescue_scope != "any":
            raise ValueError("comms helpers need never_linked 'rescue' and rescue_scope 'any'")
        if cfg.get("mode", "dte") != "dte" or self.criterion != "any_part" or cfg.get("mast"):
            raise ValueError("comms helpers need mode 'dte', criterion 'any_part' and no mast (the parking file's links)")
        from .entities import VEHICLE_CLASSES
        n = h.get("n", 1)
        if not isinstance(n, int) or isinstance(n, bool) or n < 1:
            raise ValueError("comms helpers n must be an integer >= 1")
        if h.get("home", "BASE") not in HELPER_HOMES:
            raise ValueError(f"comms helpers home must be one of {HELPER_HOMES}")
        cls = h.get("class", "LTV")
        if cls not in VEHICLE_CLASSES:
            raise ValueError(f"comms helpers class {cls!r} not in {sorted(VEHICLE_CLASSES)}")
        s = float(h.get("service_h", DEFAULT_HELPER_SERVICE_H))
        if not (s >= 0 and math.isfinite(s)):
            raise ValueError("comms helpers service_h must be a finite number >= 0")
        return {"n": n, "home": h.get("home", "BASE"), "service_h": s, "class": cls,
                "speed_kmh": float(VEHICLE_CLASSES[cls].speed_kmh), "from_fleet": bool(h.get("from_fleet", False)),
                "parking": h.get("parking") or DEFAULT_PARKING}

    def _load_parking(self, find) -> None:
        """Each sample's best parking point (top[0]): hourly DTE windows and the drive from BASE (km)."""
        path = find(self.helpers["parking"]) if find else self.helpers["parking"]
        with open(path, encoding="utf-8") as f:
            doc = json.load(f)
        if doc.get("format") != "lunarsim-parking" or doc.get("version") != 1:
            raise ValueError(f"{path}: not a lunarsim-parking v1 document")
        sf = self.el.doc["samples_file"]
        if (doc["samples_file"]["file"], doc["samples_file"]["sha256"]) != (sf["file"], sf["sha256"]):
            raise ValueError(f"{path} was built for another samples file than the link file's {sf['file']}")
        self._park: Dict[int, Tuple[np.ndarray, float]] = {}
        k = CRITERIA.index("any_part")
        for s, rec in doc["samples"].items():
            if not rec["top"]:
                continue
            p = doc["points"][rec["top"][0]["point"]]
            w = (self.el._series(self.el.samples["samples"][p["sample"]]["w"][k]) if p["kind"] == "route"
                 else decode_windows(p["windows"]))
            self._park[int(s)] = (w, float(p["base_drive_km"]))
        self._helper_segs: List[List[Tuple[float, float]]] = [[] for _ in range(self.helpers["n"])]
        self._hp_pend: List[Dict[str, Any]] = []
        self.hstat = {"calls": 0, "helps": 0, "unserved": 0, "natural_first": 0, "strandings": 0, "drive_h": 0.0,
                      "park_h": 0.0, "service_h": 0.0, "busy_in_year_h": 0.0, "delays": []}
        self.helper_held_h = 0.0

    def _point_wait(self, w: np.ndarray, t: float) -> float:
        """Hours from engine time t until an hourly window series (the link file's years, repeated) is linked; inf if
        never. Serves the v1 (2028-2031) and v3 (2032-2050) files alike."""
        if not len(w):
            return math.inf
        n_s = int(self.el.samples["time"]["n"])
        x = ((self.start_h + t) / self.el._s_step_h) % n_s
        i = int(math.floor(x + 1e-9))
        j = int(np.searchsorted(w[:, 0], i, side="right")) - 1
        if j >= 0 and i < w[j, 1]:
            return 0.0
        nxt = w[j + 1, 0] if j + 1 < len(w) else w[0, 0] + n_s
        return max(0.0, (nxt - x) * self.el._s_step_h)

    def _helper_wait(self, sid: Optional[int], ti: float, w_nat: float) -> float:
        """The held rover's wait at time ti (natural wait w_nat > rescue_h, inf = never linked) with the helpers: books
        the trip (pending until the job commits) and returns the wait."""
        hp = self.helpers
        t_call = ti + self.rescue_h
        rec = {"kind": "call", "ti": ti}
        self._hp_pend.append(rec)
        park = self._park.get(sid) if sid is not None else None
        if park is None:                                          # no working parking point: no help
            rec["kind"] = "unserved"
            if math.isfinite(w_nat):
                return w_nat
            rec["strand"] = True
            return max(self.horizon_h - ti, 0.0) + 1.0
        w, km = park
        drive = km / hp["speed_kmh"]
        busy = [b for b in self._hp_pend if b.get("kind") == "help"]
        best = None
        for h in range(hp["n"]):
            segs = sorted(self._helper_segs[h] + [(b["t0"], b["t1"]) for b in busy if b["helper"] == h])
            t = t_call
            for _ in range(len(segs) + 1):
                lw = self._point_wait(w, t + drive)
                if not math.isfinite(lw):
                    break
                release = t + drive + lw + hp["service_h"]
                end = release + drive
                hit = next(((a, b) for a, b in segs if a < end - _EPS and b > t + _EPS), None)
                if hit is None:
                    if best is None or release < best["release"] - _EPS:
                        best = {"helper": h, "t0": t, "t1": end, "release": release, "drive": 2 * drive, "park": lw}
                    break
                t = hit[1]                    # the trip end never shrinks with a later start: jump past the booking
        if best is None or best["release"] >= ti + w_nat - _EPS:  # the link comes first by itself
            rec["kind"] = "natural_first"
            return w_nat
        rec.update(kind="help", delay=best["release"] - t_call, **best)
        return best["release"] - ti

    def _commit_helpers(self) -> None:
        st, H = self.hstat, self.horizon_h
        for r in self._hp_pend:
            st["calls"] += 1
            if r["kind"] == "unserved":
                st["unserved"] += 1
                st["strandings"] += int(bool(r.get("strand")))
            elif r["kind"] == "natural_first":
                st["natural_first"] += 1
            elif r["kind"] == "help":
                st["helps"] += 1
                self._helper_segs[r["helper"]].append((r["t0"], r["t1"]))
                st["drive_h"] += r["drive"]
                st["park_h"] += r["park"]
                st["service_h"] += self.helpers["service_h"]
                st["busy_in_year_h"] += max(0.0, min(r["t1"], H) - min(r["t0"], H))
                st["delays"].append(r["delay"])
                self.helper_held_h += max(0.0, min(r["release"], H) - r["ti"])
        self._hp_pend = []

    def _helper_summary(self) -> Dict[str, float]:
        st = self.hstat
        d = np.array(st["delays"], dtype=float)
        busy = st["drive_h"] + st["park_h"] + st["service_h"]
        return {"helper_calls": st["calls"], "helper_helps": st["helps"], "helper_unserved": st["unserved"],
                "helper_natural_first": st["natural_first"], "helper_strandings": st["strandings"],
                "helper_busy_h": float(busy), "helper_drive_h": float(st["drive_h"]), "helper_park_h": float(st["park_h"]),
                "helper_service_h": float(st["service_h"]),
                "helper_utilisation": float(st["busy_in_year_h"] / (self.helpers["n"] * self.horizon_h)),
                "helper_call_to_release_mean_h": float(d.mean()) if len(d) else float("nan"),
                "helper_call_to_release_p90_h": float(np.percentile(d, 90)) if len(d) else float("nan")}

    # ---- link series -------------------------------------------------------------------------------------
    def _relay_intervals(self, p: float, g: float, rng) -> np.ndarray:
        if p >= 1.0:
            return np.array([[0.0, math.inf]])
        if p <= 0.0:
            return np.zeros((0, 2))
        up_mean = g * p / (1.0 - p)
        t, up, out = 0.0, bool(rng.random() < p), []
        end = self.horizon_h + 10 * (up_mean + g)
        while t < end:
            d = float(rng.exponential(up_mean if up else g))
            if up:
                out.append([t, t + d])
            t += d
            up = not up
        return np.array(out) if out else np.zeros((0, 2))

    def _periodic_intervals(self, p: float, T: float, rng) -> np.ndarray:
        """Up for p T of every period T from a uniformly random phase (an orbit's pass over the pole)."""
        if p >= 1.0:
            return np.array([[0.0, math.inf]])
        if p <= 0.0:
            return np.zeros((0, 2))
        phase = float(rng.random()) * T
        n = int(math.ceil((self.horizon_h + 10 * T) / T)) + 2
        starts = -phase + T * np.arange(n)
        iv = np.stack([starts, starts + p * T], axis=1)
        return iv[iv[:, 1] > 0.0]

    def name(self, site: str) -> str:
        return f"{site}@{self.standoff}" if site in self.pads else site

    def series(self, a: str, b: Optional[str] = None) -> _Series:
        """Link of a leg a -> b (every route sample), or of a site when b is None or b == a."""
        k = (a, b if b != a else None)
        if k not in self._series:
            if k[1] is None:
                s: _Series = _Windows(self.el, self.name(a), self.criterion, self.link_mode, self.start_h)
            else:
                key = f"{self.name(a)}->{self.name(b)}"
                if key in self.el.doc["legs"] and self.el.doc["legs"][key].get("route", True) is not None:
                    s = _Windows(self.el, key, self.criterion, self.link_mode, self.start_h)
                else:
                    self.missing_legs.add(key)
                    s = _And(self.series(a), self.series(b))
            if self.relay is not None:
                s = _Or(s, self.relay)
            self._series[k] = s
        return self._series[k]

    def _sample_wait(self, a: str, b: str, u: float, t: float) -> float:
        """Wait (h) at engine time t for the route sample at fraction u of leg a -> b (relay counts)."""
        key = f"{self.name(a)}->{self.name(b)}"
        self._last_sid = None
        try:
            ids = self.el.leg_samples(key)
        except KeyError:
            return self.series(a, b).wait(t)
        sid = self._last_sid = ids[min(len(ids) - 1, int(u * len(ids)))]
        w = self.el.sample_wait_h(sid, (self.start_h + t) % self.el.horizon_h, self.criterion, self.link_mode, wrap=True)
        if self.relay is not None and w > 0:
            w = min(w, self.relay.wait(t))
        return w

    def needs_link(self, autonomy: str) -> bool:
        return autonomy == "teleop" or (autonomy == "supervised" and self.policy == "strict")

    def avoids(self, autonomy: str) -> bool:
        """The look-ahead runs for this vehicle (strategic+avoid; strategic+bound with a finite bound)."""
        return autonomy == "supervised" and (self.policy == "strategic+avoid" or
                                             (self.policy == "strategic+bound" and math.isfinite(self.bound_h)))

    def _look_limit(self) -> float:
        return self.bound_h if self.policy == "strategic+bound" else self.defer_wait_h

    def _skips_never(self) -> bool:
        """strategic+bound with bound_never 'strategic': never-linked samples are left out of the look-ahead."""
        return self.policy == "strategic+bound" and self.bound_never == "strategic"

    def restricted(self, autonomy: str) -> bool:
        """True when the link rule can make a job impossible for this vehicle (strict link or route avoidance)."""
        return self.needs_link(autonomy) or self.avoids(autonomy)

    # ---- expected waits (strategic+avoid) ------------------------------------------------------------------
    @staticmethod
    def _expected_residual_wait(w: np.ndarray, n: int, step_h: float) -> float:
        """sum(g^2) / (2 sum(g)) over the gaps of a windows series (the series repeats): inf without any window."""
        if len(w) == 0:
            return math.inf
        gaps = list((w[1:, 0] - w[:-1, 1]).tolist()) + [n - w[-1, 1] + w[0, 0]]
        gaps = np.array([g for g in gaps if g > 0], dtype=float) * step_h
        return float((gaps ** 2).sum() / (2.0 * gaps.sum())) if gaps.size else 0.0

    def _relay_cap(self, e: float) -> float:
        if self.relay is None:
            return e
        p, g = self._relay_p, self._relay_g
        return 0.0 if p >= 1.0 else (min(e, g) if p > 0 else e)

    def _mast_expected(self) -> float:
        if not hasattr(self, "_mast_e"):
            w = self.el.windows("mast", self.criterion, "dte")
            self._mast_e = self._expected_residual_wait(w, self.el.n, self.el.step_h)
        return self._mast_e

    def sample_expected_wait(self, sid: int) -> float:
        k = ("s", sid)
        if k not in self._ew:
            s = self.el.samples["samples"][sid]
            w = self.el._series(s["w"][CRITERIA.index(self.criterion)])
            e = self._expected_residual_wait(w, int(self.el.samples["time"]["n"]), self.el._s_step_h)
            if self.link_mode == "dte+mast" and s.get("mast_los"):
                e = min(e, self._mast_expected())
            self._ew[k] = self._relay_cap(e)
        return self._ew[k]

    def leg_worst_expected_wait(self, a: str, b: str) -> float:
        """Largest expected wait over the route samples of leg a -> b (end points for a leg without a route)."""
        k = ("leg", a, b)
        if k not in self._ew:
            key = f"{self.name(a)}->{self.name(b)}"
            if key in self.el.samples["legs"]:
                e = max(self.sample_expected_wait(i) for i in self.el.leg_samples(key))
            else:
                e = 0.0
                for site in (a, b):
                    w = self.el.windows(self.name(site), self.criterion, self.link_mode)
                    e = max(e, self._relay_cap(self._expected_residual_wait(w, self.el.n, self.el.step_h)))
            self._ew[k] = e
        return self._ew[k]

    def route_worst_wait(self, segs) -> float:
        """Largest wait an intervention would face along the planned drives: each route sample is checked at the time
        the rover passes it (samples spread evenly over the drive); a leg without samples uses its own series."""
        worst = 0.0
        finite_only = self._skips_never()
        for a, b, t0, t1, _ in segs:
            if a == b:
                continue
            lk = (a, b, int(t0 * 4.0), int((t1 - t0) * 4.0))          # quarter-hour memo of a leg's look-ahead
            w_leg = self._leg_pass.get(lk)
            if w_leg is None:
                if len(self._leg_pass) > 200000:
                    self._leg_pass.clear()
                w_leg = self._leg_pass[lk] = self._leg_worst_pass(a, b, t0, t1, finite_only)
            if w_leg > worst:
                worst = w_leg
                if not math.isfinite(worst):
                    return worst
        return worst

    def _leg_worst_pass(self, a, b, t0, t1, finite_only: bool = False) -> float:
        """Worst sample wait along one drive a -> b over [t0, t1] (samples spread evenly in time); finite_only leaves
        never-linked samples out (strategic+bound, bound_never 'strategic')."""
        key = f"{self.name(a)}->{self.name(b)}"
        if key not in self.el.samples["legs"]:
            w = self.series(a, b).wait(t0)
            return 0.0 if finite_only and not math.isfinite(w) else w
        ids = self.el.leg_samples(key)
        n = len(ids)
        worst = 0.0
        for j, sid in enumerate(ids):
            tp = t0 + (j / (n - 1) if n > 1 else 0.0) * (t1 - t0)
            ck = (sid, int(tp))
            w = self._pass_cache.get(ck)
            if w is None:
                if len(self._pass_cache) > 200000:
                    self._pass_cache.clear()
                w = self.el.sample_wait_h(sid, (self.start_h + tp) % self.el.horizon_h, self.criterion,
                                          self.link_mode, wrap=True)
                if self.relay is not None and w > 0:
                    w = min(w, self.relay.wait(tp))
                self._pass_cache[ck] = w
            if finite_only and not math.isfinite(w):
                continue
            if w > worst:
                worst = w
                if not math.isfinite(w):
                    return w
        return worst

    def could_serve(self, autonomy: str, a: str, b: str) -> bool:
        """Static check: can a vehicle of this autonomy ever drive a -> b under the rule?"""
        if self.needs_link(autonomy):
            k = (a, b)
            if k not in self._never:
                self._never[k] = not math.isfinite(self.series(a, b).wait(0.0))
            return not self._never[k]
        if self.avoids(autonomy) and not self._skips_never():     # some sample on the route never links
            return math.isfinite(self.leg_worst_expected_wait(a, b))
        return True

    # ---- job timelines ------------------------------------------------------------------------------------
    def plan(self, sim, job, t_start: float, realize: bool):
        """sim._job_plan with the link rules applied to every vehicle's segment list; inf duration if a needed
        link never comes (the job cannot be done)."""
        sim._last_segk = {}
        if self.helpers is not None:
            self._hp_pend = []                    # helper trips of an uncommitted plan are dropped
        dur, km, km_empty, e_wh, night = sim._job_plan(job, t_start, realize)
        for v in job.vehicles:                                    # strategic+avoid / +bound: look ahead along the route
            if self.avoids(v.autonomy):
                w = self.route_worst_wait(sim._last_segments.get(v.id, []))
                if w > self._look_limit() + _EPS:
                    self._last = {}
                    if math.isfinite(w):
                        if self.policy == "strategic+bound":      # on the hour (the sample series are hourly):
                            self.wakes.add(float(math.ceil(t_start + w - 1e-9)))   # one wake per hour at most
                        else:
                            self.wakes.add(round(t_start + w, 4))
                    if realize:
                        self.jobs_avoided += 1
                    return math.inf, km, km_empty, e_wh, night
        segk = sim._last_segk
        dur_max = 0.0
        any_wait = False
        self._last = {}
        extra: List[Tuple[float, float, float]] = []       # strict operators: this job's vehicles planned so far
        for v in job.vehicles:
            segs = sim._last_segments.get(v.id, [])
            strict = self.operators_strict and self.needs_link(v.autonomy)
            if strict:
                self._op = self._op_series(sim.sc.n_operators, sim.operator_demand(v), extra, t_start)
            new, waits = self._apply(v, segs, segk.get(v.id), realize)
            self._op = None
            if strict and new is not None:
                waits = self._split_op_waits(waits)
                extra += self._linked_parts(new, waits, sim.operator_demand(v))
            if new is None:
                self._last = {}
                return math.inf, km, km_empty, e_wh, night
            planned = sum(w[2] - w[1] for w in waits if w[4] != "intervention")
            if planned > self.defer_wait_h + _EPS:            # not now: plan it for the next link-up
                self.wakes.add(round(min(w[2] for w in waits if w[4] != "intervention"), 4))
                self._last = {}
                if realize:
                    self.jobs_deferred += 1
                return math.inf, km, km_empty, e_wh, night
            sim._last_segments[v.id] = new
            self._last[v.id] = {"waits": waits}
            any_wait = any_wait or bool(waits)
            end = new[-1][3] if new else t_start
            dur_max = max(dur_max, end - t_start)
        return (dur_max if any_wait else dur), km, km_empty, e_wh, night

    def pop_wakes(self, now: float) -> List[float]:
        """Future link-up times at which a deferred job becomes possible (the engine adds WAKE events)."""
        out = sorted(t for t in self.wakes if t > now + _EPS and t < self.horizon_h)
        self._woken = getattr(self, "_woken", set())
        out = [t for t in out if t not in self._woken]
        self._woken.update(out)
        self.wakes.clear()
        return out

    def _apply(self, v, segs, ks, realize):
        need = self.needs_link(v.autonomy)
        strategic = v.autonomy == "supervised" and self.policy in ("strategic", "strategic+avoid", "strategic+bound")
        if not (need or (strategic and realize)):
            return segs, []
        out, waits, shift = [], [], 0.0
        for idx, (a, b, t0, t1, load) in enumerate(segs):
            t0, t1 = t0 + shift, t1 + shift
            dur = t1 - t0
            if dur <= _EPS:
                out.append([a, b, t0, t1, load])
                continue
            if need:
                s = self.series(a, b)
                if self._op is not None:                          # strict operators: link up and an operator free
                    s = _And(s, self._op)
                where = a if a == b else f"{a}->{b}"
                up, dt = s.next_change(t0)
                n_waits = len(waits)
                if not up:                                        # park at a until the link comes up
                    if not math.isfinite(dt):
                        return None, waits
                    out.append([a, a, t0, t0 + dt, load])
                    waits.append([v.id, t0, t0 + dt, where, "start"])
                    t0 += dt
                    up, dt = s.next_change(t0)
                t, rem = t0, dur
                for _ in range(100000):
                    if up:
                        d = min(rem, dt)
                        t += d
                        rem -= d
                        if rem <= _EPS:
                            break
                    else:                                         # the link dropped: park, resume at link-up
                        if not math.isfinite(dt):
                            return None, waits
                        dt = max(dt, _EPS)
                        waits.append([v.id, t, t + dt, where, "midway"])
                        t += dt
                    up, dt = s.next_change(t)
                if len(waits) == n_waits:
                    t = t1                          # no wait in this segment: keep the planned end exactly
                out.append([a, b, t0, t, load])
                shift += (t - t1)
            else:                                                 # strategic: interventions wait at their sample
                if a == b:
                    k = 0
                elif ks is not None and idx < len(ks):            # the driving table's draw for this leg
                    k = int(ks[idx])
                    if self.iv_scale != 1.0:                      # B-48 sensitivity: s times as many, on average
                        k = int(self.rng_iv.poisson(self.iv_scale * k))
                else:                                             # no driving table: draw from the hazard rate
                    km = self._km_of(a, b) if self._km_of else 0.0
                    # U7: both branches of the old conditional gave the same value (1.0 * x * y == x * y exactly)
                    k = int(self.rng_iv.poisson(self.iv_scale * HAZARD_SUPERVISED_PER_KM * km))
                extra = 0.0
                if a != b and k > 0:
                    for u in np.sort(self.rng_iv.random(k)):
                        ti = t0 + u * dur + extra
                        w = self._sample_wait(a, b, float(u), ti)
                        if not math.isfinite(w):
                            if self.never_linked == "redraw":
                                return None, waits                # refused; dispatch tries again with a new draw
                            if self.never_linked == "rescue" and self.helpers is not None:   # B-62: a helper
                                w = self._helper_wait(self._last_sid, ti, w)
                            elif self.never_linked == "rescue":   # help arrives after rescue_h, then it drives on
                                w = self.rescue_h
                                self.rescues += 1
                                self.rescue_h_booked += max(0.0, min(ti + w, self.horizon_h) - ti)
                            else:
                                w = max(self.horizon_h - ti, 0.0) + 1.0   # strand: there until the year is over
                                self.never_strandings += 1
                        elif self.rescue_scope == "any" and w > self.rescue_h and self.helpers is not None:
                            w = self._helper_wait(self._last_sid, ti, w)          # B-62: a modelled helper
                        elif self.rescue_scope == "any" and w > self.rescue_h:   # B-60: help for any long wait
                            w = self.rescue_h
                            self.rescues += 1
                            self.rescue_h_booked += max(0.0, min(ti + w, self.horizon_h) - ti)
                        if w > _EPS:
                            waits.append([v.id, ti, ti + w, f"{a}->{b}", "intervention"])
                            extra += w
                out.append([a, b, t0, t1 + extra, load])
                shift += extra
        return out, waits

    def reposition(self, v, a: str, b: str, t0: float, h: float):
        """An empty drive a -> b under the link rule: (segments, waits) or None when the link never comes."""
        self._op = None
        return self._apply(v, [[a, b, t0, t0 + h, 0.0]], None, True)

    # ---- strict operators (B-45) ----
    def _op_series(self, n_ops: float, dem: float, extra, t_from: float) -> "_Intervals":
        """Up while the booked operator demand (committed jobs + this job's vehicles so far) leaves room for dem."""
        segs = [s for s in self.op_segs if s[1] > t_from + _EPS] + [s for s in extra if s[1] > t_from + _EPS]
        pts = sorted({t_from} | {s[0] for s in segs if s[0] > t_from} | {s[1] for s in segs})
        blocked = []
        for lo, hi in zip(pts[:-1], pts[1:]):
            mid = 0.5 * (lo + hi)
            if sum(d for s0, s1, d in segs if s0 <= mid < s1) + dem > n_ops + 1e-9:
                if blocked and abs(blocked[-1][1] - lo) <= _EPS:
                    blocked[-1][1] = hi
                else:
                    blocked.append([lo, hi])
        iv, prev = [], -_BIG_H
        for lo, hi in blocked:
            if lo > prev:
                iv.append((prev, lo))
            prev = hi
        iv.append((prev, _BIG_H))
        return _Intervals(np.array(iv, dtype=float))

    def _split_op_waits(self, waits):
        """Split link/operator waits: the parts where the link itself was up are operator waits."""
        out = []
        for w in waits:
            if w[4] not in ("start", "midway"):
                out.append(w)
                continue
            a, _, b = w[3].partition("->")
            s = self.series(a, b or None)
            t = w[1]
            for _ in range(100000):
                if t >= w[2] - _EPS:
                    break
                up, dt = s.next_change(t)
                e = min(w[2], t + dt)
                out.append([w[0], t, e, w[3], "operator" if up else w[4]])
                t = e if e > t + _EPS else w[2]
        return out

    def _linked_parts(self, segs, waits, dem: float):
        """(t0, t1, dem) where the vehicle's leg or stop is linked and it is not waiting."""
        wins = sorted((w[1], w[2]) for w in waits if w[4] in ("start", "midway", "operator"))
        out = []
        for a, b, s0, s1, _ in segs:
            if s1 - s0 <= _EPS:
                continue
            s = self.series(a, b)
            t = s0
            for _ in range(100000):
                if t >= s1 - _EPS:
                    break
                up, dt = s.next_change(t)
                e = min(s1, t + dt)
                if up:
                    cur = t
                    for w0, w1 in wins:
                        if w1 <= cur + _EPS or w0 >= e - _EPS:
                            continue
                        if w0 > cur + _EPS:
                            out.append((cur, w0, dem))
                        cur = max(cur, w1)
                    if cur < e - _EPS:
                        out.append((cur, e, dem))
                t = e if e > t + _EPS else s1
        return out

    def book_waits(self, v, waits) -> None:
        """Count waits inside the simulated horizon (the trace keeps them whole)."""
        for w in waits:
            if w[4] == "operator":                       # strict operators: waiting for an operator, not for Earth
                self.op_wait_h += max(0.0, min(w[2], self.horizon_h) - max(w[1], 0.0))
                self.op_waits += 1
            else:
                self.wait_h[v.autonomy] = self.wait_h.get(v.autonomy, 0.0) + max(0.0, min(w[2], self.horizon_h) - max(w[1], 0.0))
            self.waits.append([round(x, 4) if isinstance(x, float) else x for x in w])

    def filter_candidates(self, sim, candidates):
        """When every vehicle needs a link, drop items whose delivery leg is never linked at all (no vehicle could
        ever take them; keeps the mechanisms from re-proposing them at every event)."""
        alive = [v for v in sim.vehicles if v.alive]
        if any(not self.restricted(v.autonomy) for v in alive):
            return candidates
        kinds = tuple(sorted({v.autonomy for v in alive}))
        out = []
        for c in candidates:
            k = (kinds, c.origin, c.dest)
            ok = self._serve.get(k)
            if ok is None:
                ok = self._serve[k] = any(self.could_serve(a, c.origin, c.dest) for a in kinds)
            if ok:
                out.append(c)
        return out

    def note_deliveries(self, items) -> None:
        for c in items:
            if c.t_delivered is not None and c.t_delivered <= self.horizon_h:
                self.delivered_in_horizon_kg += c.mass_kg

    def set_leg_km(self, km_of) -> None:
        """Leg lengths (km) for the strategic hazard draw when there is no driving table."""
        self._km_of = km_of

    # ---- operators, commits, metrics ----------------------------------------------------------------------
    def demand_at(self, t: float) -> float:
        self.op_segs = [s for s in self.op_segs if s[1] > t + _EPS]
        return sum(d for s0, s1, d in self.op_segs if s0 <= t + _EPS)

    def next_demand_drop(self, t: float) -> Optional[float]:
        ends = [s1 for s0, s1, d in self.op_segs if s0 <= t + _EPS < s1]
        return min(ends) if ends else None

    def _log_demand(self, t0: float, t1: float, d: float) -> float:
        """Add demand d over [t0, t1) to the hourly bins; returns demand-hours."""
        if t1 <= t0 or d <= 0:
            return 0.0
        h0, h1 = int(math.floor(t0)), int(math.floor(min(t1, self.horizon_h + 1)))
        for h in range(max(h0, 0), min(h1, len(self.hour_demand) - 1) + 1):
            ov = min(t1, h + 1.0) - max(t0, float(h))
            if ov > 0:
                self.hour_demand[h] += d * ov
        return d * (t1 - t0)

    def log_job_passive(self, t0: float, t1: float, demand: float) -> None:
        """Mode 'always': record operator demand over the whole job (nothing else changes)."""
        self._log_demand(t0, t1, demand)

    def commit(self, sim, job, t0: float, t_end: float) -> float:
        """Book the committed job's waits, linked operator demand and leg use; returns linked demand-hours."""
        if self.helpers is not None:
            self._commit_helpers()
        delayed = False
        dh = 0.0
        for v in job.vehicles:
            rec = self._last.get(v.id, {"waits": []})
            self.book_waits(v, rec["waits"])
            delayed = delayed or bool(rec["waits"])
            dem = sim.operator_demand(v)
            segs = sim._last_segments.get(v.id, [])
            if self.operators_strict:                   # B-45: book exactly the linked, non-waiting parts
                for a, b, s0, s1, _ in segs:
                    if a != b and s1 - s0 > _EPS:
                        key = f"{self.name(a)}->{self.name(b)}"
                        self.leg_uses[key] = self.leg_uses.get(key, 0) + 1
                for t, e, d in self._linked_parts(segs, rec["waits"], dem):
                    self.op_segs.append((t, e, d))
                    dh += self._log_demand(t, e, d)
                continue
            in_wait = [(w[1], w[2]) for w in rec["waits"] if w[4] in ("start", "midway")]
            for a, b, s0, s1, _ in segs:
                if s1 - s0 <= _EPS or (a == b and any(abs(s0 - w0) < 1e-9 and abs(s1 - w1) < 1e-9 for w0, w1 in in_wait)):
                    continue
                if a != b:
                    key = f"{self.name(a)}->{self.name(b)}"
                    self.leg_uses[key] = self.leg_uses.get(key, 0) + 1
                s = self.series(a, b)
                t = s0
                for _ in range(100000):                           # linked parts of the segment only
                    if t >= s1 - _EPS:
                        break
                    up, dt = s.next_change(t)
                    e = min(s1, t + dt)
                    if up and not any(w0 <= t < w1 for w0, w1 in in_wait):
                        self.op_segs.append((t, e, dem))
                        dh += self._log_demand(t, e, dem)
                    t = e if e > t + _EPS else s1
        if delayed:
            self.jobs_delayed += 1
        return dh

    def finalise(self) -> None:
        """Linked share over the simulated horizon for every leg a job drove."""
        if not self.active:
            return
        for key in self.leg_uses:
            a, b = key.split("->")
            base = lambda s: s.split("@")[0]
            s = self.series(base(a), base(b))
            t, on = 0.0, 0.0
            for _ in range(100000):
                if t >= self.horizon_h - _EPS:
                    break
                up, dt = s.next_change(t)
                e = min(self.horizon_h, t + dt)
                if up:
                    on += e - t
                t = e if e > t + _EPS else self.horizon_h
            self.linked_share_by_leg[key] = on / self.horizon_h

    def outcome_metrics(self, cargo) -> Dict[str, float]:
        """Completion and censored urgent delay over the cargo ready inside the year (see the block comment)."""
        H = self.horizon_h
        ready = [c for c in cargo if c.t_ready < H]
        done = lambda c: c.t_delivered is not None and c.t_delivered <= H + 1e-9
        share = lambda xs: float(np.mean([done(c) for c in xs])) if xs else float("nan")
        p1 = [c for c in ready if c.priority == 1]
        waits = np.array([(c.t_delivered - c.t_ready) if done(c) else (H - c.t_ready) for c in p1], dtype=float)
        censored = np.array([not done(c) for c in p1], dtype=bool)
        p90 = float(np.percentile(waits, 90)) if len(waits) else float("nan")
        bound = False
        if censored.any():                    # the p90 interpolates order statistics k and k + 1: it is exact only
            n = len(waits)                    # when no censored wait sits at or below the ones it uses
            k = int(math.floor(0.9 * (n - 1)))
            upper = k + 1 if 0.9 * (n - 1) - k > 1e-12 else k
            order = np.lexsort((~censored, waits))        # ties: censored first (conservative)
            bound = bool(censored[order[:upper + 1]].any())
        bulk = [c for c in ready if c.cls == "bulk"]
        landed = [c for c in ready if c.cls not in ("bulk", "return")]
        kg = lambda xs: float(sum(c.mass_kg for c in xs if done(c)))
        return {"prio1_completion_share": share(p1),
                "delay_prio1_p90_censored_h": p90,
                "delay_prio1_mean_censored_h": float(waits.mean()) if len(waits) else float("nan"),
                "delay_prio1_p90_censored_is_bound": float(bound),
                "completion_share_bulk": share(bulk), "completion_share_landed": share(landed),
                "delivered_bulk_kg_in_horizon": kg(bulk), "delivered_landed_kg_in_horizon": kg(landed)}

    def summary(self, cargo=None) -> Dict[str, float]:
        uses = sum(self.leg_uses.values())
        share = (sum(self.linked_share_by_leg.get(k, 0.0) * n for k, n in self.leg_uses.items()) / uses
                 if uses and self.linked_share_by_leg else (1.0 if not self.active else float("nan")))
        return {
            "blackout_wait_vehicle_h": sum(self.wait_h.values()),
            "blackout_wait_teleop_h": self.wait_h.get("teleop", 0.0),
            "blackout_wait_supervised_h": self.wait_h.get("supervised", 0.0),
            "blackout_wait_autonomous_h": self.wait_h.get("autonomous", 0.0),
            "blackout_jobs_delayed": self.jobs_delayed,
            "blackout_jobs_refused": self.jobs_refused,
            "blackout_jobs_deferred": self.jobs_deferred,
            "blackout_jobs_avoided": self.jobs_avoided,
            "operator_peak_demand": float(self.hour_demand.max()),
            "delivered_kg_in_horizon": self.delivered_in_horizon_kg,
            "linked_share_by_leg_mean": share,
            **({"operator_wait_vehicle_h": self.op_wait_h, "operator_waits": self.op_waits} if self.operators_strict else {}),
            **({"blackout_strandings_never_linked": self.never_strandings} if self.never_linked == "strand" else {}),
            **({"blackout_rescues_never_linked": self.rescues, "blackout_rescue_vehicle_h": self.rescue_h_booked}
               if self.never_linked == "rescue" and self.helpers is None else {}),
            **({"blackout_rescues_never_linked": self.hstat["helps"], "blackout_rescue_vehicle_h": self.helper_held_h,
                **self._helper_summary()} if self.helpers is not None else {}),
            **(self.outcome_metrics(cargo) if cargo is not None else {}),
        }


def main(argv: Optional[List[str]] = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="python -m lunarsim.comms", description="Summarise an Earth-link file.")
    ap.add_argument("path", nargs="?", default="data/comms/connecting_ridge/earth_link-v1.json")
    ap.add_argument("--mode", default="dte", choices=MODES)
    ap.add_argument("--legs", action="store_true", help="also print every leg")
    a = ap.parse_args(argv)
    el = EarthLink.load(a.path)
    keys = el.points() + (el.legs() if a.legs else [])
    print(f"{'key':22s} " + " ".join(f"{c:>34s}" for c in CRITERIA))
    print(f"{'':22s} " + " ".join(f"{'frac  win_d  gap_h  max_gap_h':>34s}" for _ in CRITERIA))
    for k in keys:
        cells = []
        for c in CRITERIA:
            s = el.summary(k, c, a.mode)
            cells.append(f"{s['fraction']:6.3f} {s['mean_window_h'] / 24:6.2f} {s['mean_gap_h']:6.1f} {s['max_gap_h']:10.1f}")
        print(f"{k:22s} " + " ".join(f"{x:>34s}" for x in cells))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
