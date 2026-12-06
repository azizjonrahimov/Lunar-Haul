"""B-125, experiment E60 (PREREG7 sections 3, 9 and 10): the map of places with no direct path, on the Connecting
Ridge, its checks, and the tables that H17 and H23 read. Model: lunarsim/atc/ejecta.py.

    python tools/atc/run_e60.py checks                 # plane, wall, bowl, sampler against envelope  (~1 min)
    python tools/atc/run_e60.py baseline --pad PAD_A   # the registered map of one baseline pad, sites, roads, watch
                                                       # points, radio, exposure index (resumable by step)
    python tools/atc/run_e60.py sweeps --pad PAD_A     # the registered sweeps, one cached entry per setting
    python tools/atc/run_e60.py convergence            # touchdown points, azimuths, cell size
    python tools/atc/run_e60.py lunext                 # the published LUNEXT case (1 km/s, 3 degrees)
    python tools/atc/run_e60.py candidates --no-maps   # every candidate pad: the fixed sites (what H17 reads)
    python tools/atc/run_e60.py candidates             # ... and its area map; one cached file per pad (resumable)
    python tools/atc/run_e60.py table                  # -> results/E60_ejecta_shadow.json

Every step is one process, stops before --max-seconds (default 500; a hard stop by faulthandler 120 s later), checks
that 0.8 GB of memory is free before each heavy part, and keeps its results under .cache/ejecta/ with the code stamp.
The state is "no direct path". Not modelled: secondary ejecta, collisions between grains, fast dust that returns,
plume gas, relief that channels the plume, the lander's flyover path.
"""
from __future__ import annotations

import argparse
import glob
import gzip
import hashlib
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from lunarsim.atc import ejecta as E  # noqa: E402
from lunarsim.terrain import Terrain  # noqa: E402

CACHE = os.path.join(ROOT, ".cache", "ejecta")
OUT = os.path.join(ROOT, "results", "E60_ejecta_shadow.json")
TERRAIN = "connecting_ridge"
STANDOFF_KEY = "1"                     # the pads of sites.json the engine uses when a scenario names the terrain
SAMPLES = os.path.join(ROOT, "data", "comms", TERRAIN, "earth_link-v1-samples.json.gz")
FAR_DEM = os.path.join(ROOT, ".cache", "illum", "ldem_80m_full.npz")
RADII = (200.0, 1000.0, 2000.0, 3000.0)
MIN_FREE_GB = 0.8

RINGS_BASELINE = 4                     # 61 touchdown points
RINGS_CANDIDATE = 2                    # 19 (run time: 296 pads; checks.convergence shows what 19 against 61 changes)
RINGS_POINT = 10                       # 331, for sites and road samples
RINGS_INDEX = 2                        # 19, for the exposure index
BASE_PARAMS = E.Params(circle_rings=RINGS_BASELINE)
CAND_PARAMS = E.Params(circle_rings=RINGS_CANDIDATE)

# Height given to each kind of site (PREREG7 10.5 fixes the heights, not which site carries which; this mapping is
# ASSUMED and every site is also reported at every height). H17 reads heights up to 6 m.
SITE_HEIGHT_M = {"base": 4.0, "depot": 4.0, "power": 6.0, "construction": 2.0, "isru": 4.0, "science": 2.0, "psr": 2.0}
SITE_HEIGHT_WHY = {
    "base": "4 m: a habitat (PLAN-phase7 14.4: 4 m for a habitat and the body of a lander)",
    "depot": "4 m: staged cargo and lander-size modules (assumed equal to the body of a lander)",
    "power": "6 m: an extended solar array (PREREG7 10.5: NASA's 6.1 m berm for extended arrays)",
    "construction": "2 m: vehicles at work (rover height)",
    "isru": "4 m: a plant of habitat-module size (assumed)",
    "science": "2 m: instruments and a rover",
    "psr": "2 m: a rover in the shadowed region",
}
SITE_TALL_M = {"base": 30.0, "power": 20.0}       # reported beside, not in H17: a radio tower, a solar mast

SPEED_SWEEP = {
    "0.5-2380": (0.5, 2380.0, "slower lower end: the grains a camera saw on Blue Ghost moved at 0.5 to 3 m/s (Weisberger et al. 2026, p. 12)"),
    "10-800": (10.0, 800.0, "slower upper end: the maximum of Fontes et al. 2022 as listed by Anderson et al. 2026, Table 1"),
    "10-1000": (10.0, 1000.0, "slower upper end: the speed of NASA's published case (NTRS 20260000624 p. 5)"),
    "10-2500": (10.0, 2500.0, "faster upper end: the maximum of Rahimi et al. 2020 as listed by Anderson et al. 2026, Table 1"),
    "100-2380": (100.0, 2380.0, "faster lower end: Lane and Metzger 2012 give paths for speeds from 100 m/s"),
}

PRIOR_WORK = {
    "note": "Terrain shielding of landing ejecta is not new. This file is an open, reproducible map for one base's "
            "terrain in three dimensions with asset heights, a landing circle and the terrain's own error; the "
            "works below came first.",
    "Batcheldor and Mantovani 2023": "Earth and Space 2022 (ASCE), p. 17-26; slides NTRS 20220005413: per-particle "
        "orbits matched to LOLA 5 m terrain profiles at south-pole landing sites; topography \"can both prevent "
        "ejecta leaving landing site locations and vary impact locations by over 100%\".",
    "Anderson, Saxena and Metzger 2026": "npj Space Exploration 2:28, doi:10.1038/s44453-026-00045-w: ballistic "
        "paths in two dimensions from the centres of 238 crater profiles; \"umbrella zones\"; depth-to-diameter "
        "thresholds 0.164 and 0.077 for a 1 m object, 0.044 if nothing leaves above 5 degrees.",
    "NASA LUNEXT": "Lunar Uncrewed Explorer Tool, TechPort 146625 (Kennedy Space Center), internal: \"calculates "
        "potential plume ejecta impact points using orbital physics and trajectories equations\"; one printed run on "
        "the Connecting Ridge at 1 km/s and 3 degrees (NTRS 20260000624, Figure 3).",
    "NASA Lunar Innovation Park": "Gelino et al. 2026, NTRS 20260000624 (site plan and regolith features) and NTRS "
        "20260000627 (initial infrastructure): landing zones 20 m apart behind 2.5 m berms in pits 0.8 m deep, a "
        "stand-off of at least 8 m behind a berm face against secondary ejecta, design angles 3, 6 and 12 degrees.",
    "NASA policy analysis 2022": "Lunar Landing and Operations Policy Analysis, NASA OTPS, NTRS 20220015973: a "
        "blanket distance has \"no technical basis\"; energy flux as the measure; the landing target radius is added "
        "to the distance; natural features and berms might help to shorten the distance but \"will not provide "
        "absolute protection\".",
}
NOT_MODELLED = [
    "secondary ejecta thrown off the shielding ground (the 8 m stand-off is a distance, not a model)",
    "collisions between grains, which can loft grains over an edge",
    "fast dust that returns after long arcs or orbits, from any direction",
    "plume gas",
    "relief that channels the plume",
    "the lander's flyover path before touchdown (every path starts inside the landing circle)",
    "a pit dug under a large lander, launch angles that change with thrust and local slope",
    "particle size, mass, flux and damage: the map says whether a path exists, not what arrives",
]


# ------------------------------------------------------------------------------------------------ housekeeping
def _sha(path, n=12):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:n]


def code_stamp():
    """The model (ejecta.py), the terrain reader and the 5 m heights: what a cached number depends on."""
    return "+".join([_sha(os.path.join(ROOT, "lunarsim", "atc", "ejecta.py")),
                     _sha(os.path.join(ROOT, "lunarsim", "terrain.py"), 8),
                     _sha(os.path.join(ROOT, "data", "terrain", TERRAIN, "height_5m.png"), 8)])


def tool_stamp():
    return _sha(os.path.abspath(__file__))


def free_gb():
    try:
        import ctypes

        class M(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong)] + \
                       [(n, ctypes.c_ulonglong) for n in ("ullTotalPhys", "ullAvailPhys", "ullTotalPageFile",
                                                          "ullAvailPageFile", "ullTotalVirtual", "ullAvailVirtual",
                                                          "ullAvailExtendedVirtual")]
        m = M()
        m.dwLength = ctypes.sizeof(M)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        return m.ullAvailPhys / 2 ** 30
    except Exception:
        return None


def peak_mb():
    try:
        import ctypes
        from ctypes import wintypes

        class PMC(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD)] + \
                       [(n, ctypes.c_size_t) for n in ("PeakWorkingSetSize", "WorkingSetSize", "QuotaPeakPagedPoolUsage",
                                                       "QuotaPagedPoolUsage", "QuotaPeakNonPagedPoolUsage",
                                                       "QuotaNonPagedPoolUsage", "PagefileUsage", "PeakPagefileUsage")]
        c = PMC()
        c.cb = ctypes.sizeof(PMC)
        k32 = ctypes.WinDLL("kernel32")
        k32.GetCurrentProcess.restype = wintypes.HANDLE
        f = k32.K32GetProcessMemoryInfo
        f.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD]
        f(k32.GetCurrentProcess(), ctypes.byref(c), c.cb)
        return round(c.PeakWorkingSetSize / 2 ** 20, 1)
    except Exception:
        return None


def own_gb():
    """Working set of this process (GB)."""
    try:
        import ctypes
        from ctypes import wintypes

        class PMC(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD)] +                        [(n, ctypes.c_size_t) for n in ("PeakWorkingSetSize", "WorkingSetSize", "a", "b", "c", "d", "e", "f")]
        c = PMC()
        c.cb = ctypes.sizeof(PMC)
        k32 = ctypes.WinDLL("kernel32")
        k32.GetCurrentProcess.restype = wintypes.HANDLE
        f = k32.K32GetProcessMemoryInfo
        f.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD]
        f(k32.GetCurrentProcess(), ctypes.byref(c), c.cb)
        return c.WorkingSetSize / 2 ** 30
    except Exception:
        return 0.0


LOW_WATER_GB = 0.35
_CHUNK = {"started": False}


def need_memory(what, min_gb=MIN_FREE_GB):
    """The machine rule: 0.8 GB free before each heavy chunk (one invocation of this tool, at most 9 minutes). The
    first call of a run applies it. Later calls in the same run stop the run (exit code 3; the step resumes on the
    next run) only when less than LOW_WATER_GB is free: the run's own memory is then already in use."""
    g = free_gb()
    if g is None:
        return
    limit = LOW_WATER_GB if _CHUNK["started"] else min_gb
    if g < limit:
        print(f"stop before {what}: {g:.2f} GB free (+{own_gb():.2f} held here), {limit} GB wanted; rerun later (the step resumes)",
              flush=True)
        raise SystemExit(3)
    _CHUNK["started"] = True


class Clock:
    def __init__(self, max_s):
        self.t0, self.max_s = time.time(), max_s

    def left(self):
        return self.max_s - (time.time() - self.t0)

    def room(self, need_s, what):
        if self.left() < need_s:
            print(f"stop before {what}: {self.left():.0f} s left, about {need_s:.0f} s needed; rerun (the step resumes)",
                  flush=True)
            raise SystemExit(0)


def load(name):
    p = os.path.join(CACHE, name)
    if not os.path.isfile(p):
        return {}
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    if d.get("_code") != code_stamp():
        print(f"{name}: made with other code ({d.get('_code')}); starting it again", flush=True)
        return {}
    return d


def save(name, d):
    os.makedirs(os.path.dirname(os.path.join(CACHE, name)), exist_ok=True)
    d["_code"], d["_tool"] = code_stamp(), tool_stamp()
    p = os.path.join(CACHE, name)
    with open(p + ".tmp", "w", encoding="utf-8") as f:
        json.dump(d, f, allow_nan=False)
    os.replace(p + ".tmp", p)


def num(x, nd=3):
    """A critical height for JSON: None = no direct path at any height (infinite); "unknown" = not assessed."""
    x = float(x)
    if math.isnan(x):
        return "unknown"
    return None if math.isinf(x) else round(x, nd)


def bkey(deg):
    return E.band_key(deg)


# ------------------------------------------------------------------------------------------------ the site
_SETUP = {}


def setup():
    if not _SETUP:
        t = Terrain(TERRAIN, os.path.join(ROOT, "data", "terrain"))
        sd = t.sites()
        _SETUP.update(t=t, base=tuple(sd["base_xy_m"]),
                      sites=[{"id": s["id"], "kind": s["kind"], "xy": tuple(s["xy_m"])} for s in sd["sites"]],
                      pads={k: tuple(v) for k, v in sd["pads"][STANDOFF_KEY].items()})
    return _SETUP


def road_samples():
    """Samples (every 100 m) of the legs between the sites and the two baseline pads in the engine's samples file."""
    with gzip.open(SAMPLES) as f:
        d = json.loads(f.read())
    S = setup()
    names = {s["id"] for s in S["sites"]} | {f"{p}@{STANDOFF_KEY}" for p in S["pads"]}
    idx = set()
    legs = {}
    for k, v in d["legs"].items():
        a, b = k.split("->")
        if a in names and b in names:
            idx.update(v)
            legs[k] = v
    idx = sorted(idx)
    xy = np.array([d["samples"][i]["xy_m"] for i in idx], dtype=np.float64)
    route = {}
    for p in S["pads"]:
        v = legs.get(f"{p}@{STANDOFF_KEY}->BASE")
        if v:
            q = np.array([d["samples"][i]["xy_m"] for i in v])
            route[p] = float(np.hypot(*np.diff(q, axis=0).T).sum())
    return idx, xy, route


def shares_block(pm, name="full", radii=RADII):
    s = pm.shares(radii, name=name)
    return {"cells": s["cells"],
            "share": {b: {h: {r: (None if v is None else round(v, 5)) for r, v in col.items()} for h, col in row.items()}
                      for b, row in s["share"].items()}}


def site_states(t, pad, p, rings=RINGS_POINT, index=True):
    S = setup()
    ps = E.point_states(t, pad, [s["xy"] for s in S["sites"]], p, rings=rings, index=index, index_rings=RINGS_INDEX)
    out = {}
    for i, s in enumerate(S["sites"]):
        d = math.hypot(s["xy"][0] - pad[0], s["xy"][1] - pad[1])
        rec = {"dist_pad_m": round(d, 1), "beyond_range_limit": bool(d > p.range_limit_m),
               "critical_height_m": {bkey(deg): num(ps["hcrit"][b, i]) for b, deg in enumerate(p.bands_deg)},
               "critical_height_no_standoff_m": {bkey(deg): num(ps["hcrit_raw"][b, i]) for b, deg in enumerate(p.bands_deg)},
               "critical_height_centre_only_m": {bkey(deg): num(ps["hcrit_centre"][b, i]) for b, deg in enumerate(p.bands_deg)},
               "above_cone": {bkey(deg): bool(ps["above_cone"][b, i]) for b, deg in enumerate(p.bands_deg)}}
        if index:
            rec["exposure_index"] = {bkey(deg): {f"{h:g}": round(float(ps["index"][b, i, k]), 6) for k, h in enumerate(p.heights_m)}
                                     for b, deg in enumerate(p.bands_deg)}
        out[s["id"]] = rec
    return out


def has_no_direct_path(crit, h):
    """From a JSON critical height: True = no direct path for an asset of height h; None = not assessed."""
    if crit == "unknown":
        return None
    return crit is None or crit > h


# ------------------------------------------------------------------------------------------------ checks
WALL_EQUATION = "equation (4) of the article (with h = 0 for an asset of 0 m)"


def wall_map_verdict(maprows) -> dict:
    """The note and the flag of the wall check on the map, written from its rows (B-139, the referee of P4): the
    flag says "at most one cell short of the closed form in every row whose shadow ends inside the test map" and
    nothing weaker; before, a row more than one cell short passed if its shadow was shorter than two cells."""
    inside = [r for r in maprows if "difference_m" in r]
    short = [r for r in inside if not r["within_one_cell"]]
    never_beyond = all(r["map_edge_m"] <= r["equation_5_m"] for r in inside)
    note = ("a cell has the state only if every sample in it has: the map's edge is "
            + ("never" if never_beyond else "in some rows") + " beyond the closed form; it is at most one cell short of it in "
            + f"{len(inside) - len(short)} of the {len(inside)} rows whose shadow ends inside the test map")
    if short:
        lo, hi = min(r["difference_cells_20m"] for r in short), max(r["difference_cells_20m"] for r in short)
        where = "; ".join(f"{r['band']} degrees at {r['asset_m']:g} m" for r in short)
        two = all(r.get("shadow_shorter_than_two_cells") for r in short)
        note += (f" and {lo:g} to {hi:g} cells short in {len(short)} ({where})"
                 + (", each a shadow shorter than two cells, which does not show on the map" if two else ""))
    return {"note": note, "pass": bool(never_beyond and not short)}


def wall_as_written_now(wall: dict) -> dict:
    """A wall check read from the cache (made before B-139) with today's wording, note and flag; its rows are kept."""
    out = dict(wall)
    if "what" in out:
        out["what"] = out["what"].replace("equation (5) of the paper (equation (6) for asset 0 m)", WALL_EQUATION)
    if isinstance(out.get("map"), dict) and "rows" in out["map"]:
        out["map"] = {**out["map"], **wall_map_verdict(out["map"]["rows"])}
    return out


def cmd_checks(clock):
    out = load("checks.json")
    S = setup()
    t = S["t"]
    if "plane" not in out:
        plane = E.FuncTerrain(lambda x, y: 0.0 * x, (9000.0, 9000.0))
        p = BASE_PARAMS.with_(circle_rings=2)
        pm = E.pad_map(plane, (4500.0, 4500.0), p)
        cells = int((pm.dist <= p.range_limit_m).sum())
        res = {bkey(deg): {f"{h:g}": int(pm.no_direct_path(b, h).sum()) for h in p.heights_m} for b, deg in enumerate(p.bands_deg)}
        x = 5.0 * np.arange(1, 1201)
        reach = {}
        for v in (40.0, 60.0, 100.0):
            env = E.envelope(x, np.zeros((1, len(x))), np.zeros(1), p.bands_deg, 10.0, v)
            for b, deg in enumerate(p.bands_deg):
                fin = np.isfinite(env["hcrit"][b, 0])
                if fin.all():
                    continue
                reach[f"{v:g} m/s, 0-{deg:g} deg"] = {"last_station_reached_m": float(x[fin][-1]),
                                                      "closed_form_sphere_m": round(E.sphere_range(v, deg), 2),
                                                      "v2_sin2theta_over_g_m": round(E.flat_range(v, deg), 2)}
        out["plane"] = {"what": "a sphere of radius R with no relief, the registered conditions (bands, 10 to 2,380 m/s, "
                                "landing circle 50 m, terrain error 0.5 m, stand-off 8 m, range limit 3,000 m)",
                        "cells_within_range_limit": cells, "cells_with_no_direct_path": res,
                        "expected": 0, "pass": all(v == 0 for r in res.values() for v in r.values()),
                        "reach_with_a_speed_limit": reach,
                        "reach_note": "with speeds capped at v the farthest ground with a direct path is the closed form "
                                      "2 R atan(u / (g R (1 + u^2) / v^2 - 1)), u = tan(theta), which is v^2 sin(2 theta) / g "
                                      "times (1 + v^2 cos^2(theta) / (g R)) to first order; tolerance one station (5 m)"}
        save("checks.json", out)
    if "wall" not in out:
        rows = []
        for H, d in ((10.0, 200.0), (30.0, 500.0), (5.0, 300.0)):
            n = 6000
            x = 5.0 * np.arange(1, n + 1)
            T = np.zeros((1, n))
            T[0, int(round(d / 5.0)) - 1] = H
            for deg in BASE_PARAMS.bands_deg:
                L = E.wall_shadow_length(H, d, deg)
                h = E.envelope(x, T, np.zeros(1), (deg,), 10.0, 2380.0)["hcrit"][0, 0]
                behind = x > d
                for asset in (0.0, 2.0, 4.0, 6.0):
                    if asset >= H:
                        continue
                    exact = E.wall_shadow_edge(H, d, deg, asset)
                    if not exact < x[-1] - 10.0:
                        rows.append({"wall_height_m": H, "wall_distance_m": d, "band": bkey(deg), "asset_m": asset,
                                     "equation_5_m": None if math.isinf(exact) else round(exact, 2),
                                     "note": "the wall fills the band: nothing behind it has a direct path"
                                             if math.isinf(exact) else "beyond the test line",
                                     "all_behind_without_direct_path": bool((h[behind] > asset).all())})
                        continue
                    sh = behind & (h > asset)
                    edge = float(x[sh][-1]) if sh.any() else d
                    diff = exact - edge
                    rows.append({"wall_height_m": H, "wall_distance_m": d, "band": bkey(deg), "asset_m": asset,
                                 "envelope_edge_m": edge, "equation_5_m": round(exact, 2), "difference_m": round(diff, 2),
                                 "difference_stations_5m": round(diff / 5.0, 2), "difference_cells_20m": round(diff / 20.0, 3),
                                 "bounding_speed_m_s": round(E.wall_bounding_speed(H, d, deg), 1),
                                 "within_one_station": bool(0.0 <= diff <= 5.0), "within_one_cell": bool(abs(diff) <= 20.0)})
        speed = []
        for v in (30.0, 40.0, 60.0, 100.0, 300.0):
            x = 5.0 * np.arange(1, 4001)
            T = np.zeros((1, 4000))
            T[0, 39] = 10.0
            h = E.envelope(x, T, np.zeros(1), (20.0,), v, v)["hcrit"][0, 0]
            st = (x > 200.0) & (h <= 0.0)
            plane = 200.0 + E.wall_shadow_length_speed(10.0, 200.0, v, 20.0)
            speed.append({"speed_m_s": v, "first_struck_station_m": float(x[st][0]), "plane_form_m": round(plane, 2),
                          "plane_form_times_curvature_m": round(plane * (1.0 + v * v / (E.G_MOON * E.R_MOON)), 2)})
        # on the map: a straight wall of thickness 10 m, the column of cells along the normal
        pad = (2500.0, 2500.0)
        Hm, dm, w = 10.0, 207.0, 10.0
        wall = E.FuncTerrain(lambda x, y: np.where((y >= pad[1] + dm - w) & (y <= pad[1] + dm), Hm, 0.0), (5000.0, 5000.0))
        p = BASE_PARAMS.with_(range_limit_m=1000.0, circle_rings=0, circle_radius_m=0.0, terrain_error_m=0.0, standoff_m=0.0, n_az=1440)
        pm = E.pad_map(wall, pad, p, names=("full",))
        ix = int((pad[0] - pm.x0) // p.cell_m)
        maprows = []
        for b, deg in enumerate(p.bands_deg):
            for asset in (2.0, 4.0, 6.0):
                exact = E.wall_shadow_edge(Hm, dm - p.eroded_radius_m, deg, asset) + p.eroded_radius_m
                col = pm.no_direct_path(b, asset)[:, ix] & (pm.cy > pad[1] + dm)
                edge = float(pm.cy[col].max()) + 0.5 * p.cell_m - pad[1] if col.any() else dm
                row = {"band": bkey(deg), "asset_m": asset, "map_edge_m": round(edge, 1)}
                if exact > 950.0:
                    row.update(equation_5_m=None if math.isinf(exact) else round(exact, 1), note="beyond the test map")
                else:
                    row.update(equation_5_m=round(exact, 1), difference_m=round(exact - edge, 1),
                               difference_cells_20m=round((exact - edge) / p.cell_m, 2),
                               within_one_cell=bool(0.0 <= exact - edge <= p.cell_m),
                               shadow_shorter_than_two_cells=bool(exact - dm < 2 * p.cell_m))
                maprows.append(row)
        long_ok = [r for r in rows if "difference_m" in r]
        out["wall"] = {
            "what": "a thin wall of height H at distance d on a plane; the far edge of the places behind it where an asset "
                    "has no direct path, against " + WALL_EQUATION,
            "tolerance": "one grid cell: reported against the 5 m station spacing of the terrain and against the 20 m cell "
                         "of the map",
            "rays": rows, "rays_pass_one_station": bool(all(r["within_one_station"] for r in long_ok)),
            "rays_pass_one_cell": bool(all(r["within_one_cell"] for r in long_ok)),
            "rays_largest_difference_m": max(abs(r["difference_m"]) for r in long_ok),
            "rays_note": "differences above 5 m occur only for shadows several kilometres long (0-3 degrees), where the "
                         "exact conic leaves the plane form by about z u s / R (centimetres in height, decimetres in "
                         "edge position)",
            "one_speed": {"wall": "10 m at 200 m, band 0-20 degrees", "rows": speed,
                          "note": "the paper's per-speed form H d / (d u_c(v) - H) is on a plane; on the sphere the range "
                                  "is longer by the factor 1 + v^2 / (g R); tolerance one station"},
            "map": {"wall": f"{Hm:g} m high, {w:g} m thick, far face {dm:g} m from the pad centre; one touchdown point, no "
                            "terrain error, no stand-off", "rows": maprows,
                    **wall_map_verdict(maprows)}}
        save("checks.json", out)
    if "bowl" not in out:
        clock.room(60, "the bowl check")
        res = {"set_up": "Anderson, Saxena and Metzger 2026 (p. 2, 6): two dimensions, one launch point 0.9 m above the "
                         "lowest point, 0 to 20 degrees, 10 to 2,380 m/s, lunar gravity 1.62 m/s^2, a 1 m object, no "
                         "rebound. Their profiles are 238 real craters of radius 65 to 630 m (raised rims, asymmetric).",
               "assumed": "an ideal bowl: a paraboloid from the lowest point to the rim, flat ground at rim level "
                          "outside (their real profiles are not available here: the data set doi:10.5281/zenodo.19204924 "
                          "was not opened); depth is rim to floor, diameter rim to rim; stations 1 m apart",
               "printed": {"always_a_zone_above": 0.164, "never_a_zone_below": 0.077, "contained_if_nothing_above_5_deg": 0.044,
                           "slope_centre_to_rim_20_deg": 0.181},
               "per_radius": {}}
        for radius in (65.0, 150.0, 300.0, 630.0):
            thr = E.bowl_threshold(radius, "zone", step_m=1.0)
            res["per_radius"][f"{radius:g}"] = {
                "smallest_ratio_with_a_zone_1m_tall": round(thr, 4),
                "zone_width_m_at_0.164": E.bowl_zone(radius, 0.164)["width_m"],
                "zone_width_m_at_0.077": E.bowl_zone(radius, 0.077)["width_m"],
                "smallest_ratio_that_contains_everything_0_20_deg": round(E.bowl_threshold(radius, "contained", band_deg=20.0), 4),
                "smallest_ratio_that_contains_everything_0_5_deg": round(E.bowl_threshold(radius, "contained", band_deg=5.0), 4),
                "launch_cone_value_0_20_deg": round(0.5 * math.tan(math.radians(20.0)) + 0.9 / (2 * radius), 4),
                "launch_cone_value_0_5_deg": round(0.5 * math.tan(math.radians(5.0)) + 0.9 / (2 * radius), 4)}
        # which outer slope would move the ideal bowl's threshold to their two numbers (large crater, 630 m)
        slopes = {}
        for target in (0.077, 0.164):
            lo, hi = -0.6, 0.6                                     # rise over run of the ground falling away outside
            for _ in range(24):
                mid = 0.5 * (lo + hi)
                thr = E.bowl_threshold(630.0, "zone", outer_slope=mid, step_m=2.0, lo=0.005)
                if thr != thr or thr > target:                    # no zone or too high a threshold: needs to fall away more
                    lo = mid
                else:
                    hi = mid
            slopes[f"{target:g}"] = {"outer_slope_rise_over_run": round(hi, 4), "outer_slope_deg": round(math.degrees(math.atan(hi)), 2)}
        res["outer_slope_that_gives_their_thresholds"] = dict(slopes, note="positive: the ground falls away from the rim; "
                                                              "negative: it rises. Radius 630 m.")
        thr_all = [v["smallest_ratio_with_a_zone_1m_tall"] for v in res["per_radius"].values()]
        res["result"] = {"ideal_bowl_threshold_min": min(thr_all), "ideal_bowl_threshold_max": max(thr_all),
                         "inside_their_bracket": bool(all(0.077 < v < 0.164 for v in thr_all)),
                         "zone_at_0.164_at_every_radius": bool(all(v["zone_width_m_at_0.164"] > 0 for v in res["per_radius"].values())),
                         "no_zone_at_0.077_at_every_radius": bool(all(v["zone_width_m_at_0.077"] == 0 for v in res["per_radius"].values())),
                         "closed_form_large_crater": "zone beyond the rim iff depth / radius > tan(20 deg) / 2, i.e. "
                                                     f"depth to diameter > {0.25 * math.tan(math.radians(20.0)):.4f}",
                         "tolerance": "set before the comparison: the ideal bowl's single threshold must lie between their "
                                      "0.077 and 0.164 at every radius of their sample; the containment ratios must equal the "
                                      "launch cone tan(theta) / 2 + 0.9 m / diameter within 0.002",
                         "words": "An ideal bowl has one threshold where their real craters have two: below it no zone, "
                                  "above it always one. It lies between their two numbers. Their 0.044 and 0.181 are the "
                                  "launch cone (tan(5 deg) / 2 = 0.0437, tan(20 deg) / 2 = 0.1820) and are reproduced. The "
                                  "one crater case of their Figure 1 (1,035 m) is not reproduced: its profile is not in "
                                  "the paper."}
        out["bowl"] = res
        save("checks.json", out)
    if "sampler" not in out:
        clock.room(90, "the sampler check")
        need_memory("the sampler check")
        p = BASE_PARAMS
        pad = S["pads"]["PAD_A"]
        x = p.step_m * np.arange(1, 601, dtype=np.float64)
        az = 2.0 * math.pi * np.arange(0, 360, 2) / 360.0
        _, _, T, z0 = E.ray_fan(t, pad, az, x, p.eroded_radius_m, p.start_height_m)
        env = E.envelope(x, T, z0, p.bands_deg, p.v_min, p.v_max, p.terrain_error_m)["hcrit"]
        tsel = np.arange(3, 600, 4)
        cnt = E.index_counts(x, T, z0, E.phi_grid(20.0, p.index_dphi_deg), p.v_min, p.v_max, p.index_dv, p.heights_m,
                             p.terrain_error_m, targets=tsel, band_edges_deg=p.bands_deg)
        rows, viol = {}, 0
        for b, deg in enumerate(p.bands_deg):
            row = {}
            for k, h in enumerate(p.heights_m):
                direct = env[b][:, tsel] <= h
                samp = cnt[b, :, :, k] > 0
                viol += int((samp & ~direct).sum())
                row[f"{h:g}"] = {"targets": int(direct.size), "envelope_direct_path": int(direct.sum()),
                                 "sampler_finds_a_path": int(samp.sum()),
                                 "direct_path_that_the_sampler_misses": int((direct & ~samp).sum())}
            rows[bkey(deg)] = row
        # brute force on a few rays: the counter must equal the sampler exactly
        eq = True
        for r in (0, 45, 90, 135):
            bf = E.sample_counts_bruteforce(x[:200], T[r, :200], z0[r], E.phi_grid(20.0, 1.0), E.speed_grid(), p.heights_m, p.terrain_error_m)
            an = E.index_counts(x[:200], T[r:r + 1, :200], z0[r:r + 1], E.phi_grid(20.0, 1.0), p.v_min, p.v_max, p.index_dv,
                                p.heights_m, p.terrain_error_m)[0]
            eq &= bool(np.array_equal(bf, an))
        out["sampler"] = {"what": "180 rays from the centre of PAD_A on the real terrain, stations every 20 m to 3,000 m: the "
                                  "sampler (elevations every 0.1 degree, speeds every 10 m/s) against the envelope",
                          "sampler_finds_a_path_where_the_envelope_has_none": viol, "expected": 0,
                          "counter_equals_path_following_sampler": eq, "by_band_and_height": rows,
                          "note": "a direct path that the sampler misses lies between its grid points (module docstring: "
                                  "with a 10 m/s step the sampler cannot decide assets of a few metres); the state is read "
                                  "from the envelope"}
        save("checks.json", out)
    print(json.dumps({k: (v.get("pass", v.get("result", ""))) for k, v in out.items() if isinstance(v, dict)}, indent=1)[:1500])
    print("checks done", flush=True)


# ------------------------------------------------------------------------------------------------ baseline pads
def _los_shelter_site(t, pad, R_m=1000.0):
    """The shelter of the existing radius rule (lunarsim.phase3.PlumeModel.shelter): the nearest site outside R whose
    sight line to the pad the terrain blocks (10 m above the pad, 2 m above the site), else the nearest outside R."""
    S = setup()
    outside = sorted((s for s in S["sites"] if math.hypot(s["xy"][0] - pad[0], s["xy"][1] - pad[1]) >= R_m),
                     key=lambda s: math.hypot(s["xy"][0] - pad[0], s["xy"][1] - pad[1]))
    blocked = [s for s in outside if t.los_clearance_m(pad, s["xy"], h_a=10.0, h_b=2.0) <= 0]
    pick = (blocked or outside or [None])[0]
    return None if pick is None else {"site": pick["id"], "line_of_sight_blocked": bool(blocked)}


def cmd_baseline(pad_id, clock):
    S = setup()
    t, pad, base = S["t"], S["pads"][pad_id], S["base"]
    name = f"base_{pad_id}.json"
    out = load(name)
    p = BASE_PARAMS
    bi6 = list(p.bands_deg).index(6.0)
    if "map" not in out:
        clock.room(150, "the map")
        need_memory("the map")
        ts = time.time()
        pm = E.pad_map(t, pad, p)
        rec = {"touchdown_points": pm.n_touchdown, "cells_not_assessed": pm.uncovered,
               "registered": shares_block(pm, "full"), "no_landing_circle": shares_block(pm, "centre"),
               "no_standoff": shares_block(pm, "no_standoff")}
        # the launch cone on the map: a cell above the cone of every touchdown point must have no path at all
        rec["launch_cone"] = {bkey(deg): {"cells_above_the_cone": int(pm.cone[b].sum()),
                                          "of_these_with_a_path": int(np.isfinite(pm.H["no_standoff"][b][pm.cone[b]]).sum())}
                              for b, deg in enumerate(p.bands_deg)}
        rec["circle_only_removes"] = bool(all(not (pm.no_direct_path(b, h) & ~pm.no_direct_path(b, h, "centre")).any()
                                              for b in range(len(p.bands_deg)) for h in p.heights_m))
        rec["standoff_only_removes"] = bool(all(not (pm.no_direct_path(b, h) & ~pm.no_direct_path(b, h, "no_standoff")).any()
                                                for b in range(len(p.bands_deg)) for h in p.heights_m))
        # watch points: every band beside the registered 0-6
        wps = {}
        for deg in p.bands_deg:
            wp = E.watch_points(t, pm, band_deg=deg, eye_m=2.0, within_m=1000.0, target_heights_m=(0.0, 4.0))
            r = {"cells_within_1000m_outside_the_circle": int(((pm.dist <= 1000.0) & (pm.dist > p.circle_radius_m)).sum()),
                 "of_these_no_direct_path_2m": wp["n_no_direct_path"],
                 "above_the_launch_cone": int(wp["above_cone"].sum())}
            for ht, key in ((0.0, "sight_line_to_the_touchdown_point_0m"), (4.0, "sight_line_to_a_lander_body_4m")):
                m = wp["sees"][f"{ht:g}"]
                link = E.mast_link(t, base, wp["xy"][m]) if m.any() else np.zeros(0, dtype=bool)
                order = np.argsort(wp["dist"][m])
                r[key] = {"watch_points": int(m.sum()),
                          "nearest_m": round(float(wp["dist"][m].min()), 1) if m.any() else None,
                          "above_the_launch_cone": int(wp["above_cone"][m].sum()),
                          "with_radio_link_to_base_mast": int(link.sum()),
                          "nearest_points_xy_m": [[float(a), float(b_)] for a, b_ in wp["xy"][m][order][:20]]}
            wps[bkey(deg)] = r
        rec["watch_points"] = wps
        np.savez_compressed(os.path.join(CACHE, f"map_{pad_id}.npz"), full=pm.H["full"], centre=pm.H["centre"],
                            no_standoff=pm.H["no_standoff"], cone=pm.cone, x0=pm.x0, y0=pm.y0, cell_m=p.cell_m,
                            bands_deg=np.array(p.bands_deg), pad_xy=np.array(pad))
        rec["seconds"] = round(time.time() - ts, 1)
        out["map"] = rec
        save(name, out)
        del pm
        print(f"{pad_id} map: {rec['seconds']} s, peak {peak_mb()} MB", flush=True)
    if "no_terrain_error" not in out:
        clock.room(60, "the map without the terrain error")
        need_memory("the map without the terrain error")
        ts = time.time()
        pm = E.pad_map(t, pad, p.with_(terrain_error_m=0.0), names=("full",), cone_wanted=False)
        with np.load(os.path.join(CACHE, f"map_{pad_id}.npz")) as z:
            full = z["full"]
        with np.errstate(invalid="ignore"):
            adds = any(bool(((full[b] > h) & ~(pm.H["full"][b] > h)).any()) for b in range(len(p.bands_deg)) for h in p.heights_m)
        out["no_terrain_error"] = dict(shares_block(pm, "full"), terrain_error_only_removes=not adds,
                                       seconds=round(time.time() - ts, 1))
        save(name, out)
        del pm
    if "sites" not in out:
        clock.room(60, "the sites")
        ts = time.time()
        out["sites"] = site_states(t, pad, p)
        out["sites_no_terrain_error"] = {k: v["critical_height_m"] for k, v in site_states(t, pad, p.with_(terrain_error_m=0.0), index=False).items()}
        # the touchdown sampling for points: 10 rings against 4 and 6
        conv = {}
        for rings in (2, 4, 6, 10, 14):
            st = site_states(t, pad, p, rings=rings, index=False)
            conv[str(rings)] = {k: v["critical_height_m"] for k, v in st.items()}
        out["sites_touchdown_convergence"] = conv
        out["shelter_site_of_the_radius_rule"] = _los_shelter_site(t, pad)
        out["sites_seconds"] = round(time.time() - ts, 1)
        save(name, out)
    if "roads" not in out:
        clock.room(120, "the road samples")
        ts = time.time()
        idx, xy, route = road_samples()
        d = np.hypot(xy[:, 0] - pad[0], xy[:, 1] - pad[1])
        sel = d <= p.range_limit_m
        ps = E.point_states(t, pad, xy[sel], p, rings=6, index=False)
        ids = [int(i) for i, s in zip(idx, sel) if s]
        rec = {"samples_on_the_route_network": len(idx), "samples_within_range_limit": int(sel.sum()),
               "touchdown_points": 127, "route_to_base_m": round(route.get(pad_id, float("nan")), 1) if pad_id in route else None,
               "no_direct_path": {}, "sample_ids": ids, "dist_pad_m": [round(float(v), 1) for v in d[sel]],
               "critical_height_m": {bkey(deg): [num(v, 2) for v in ps["hcrit"][b]] for b, deg in enumerate(p.bands_deg)}}
        outside = d[sel] > p.circle_radius_m + p.eroded_radius_m
        for b, deg in enumerate(p.bands_deg):
            rec["no_direct_path"][bkey(deg)] = {f"{h:g}": int(((ps["hcrit"][b] > h) & outside).sum()) for h in p.heights_m}
        rec["seconds"] = round(time.time() - ts, 1)
        out["roads"] = rec
        save(name, out)
    if "index" not in out:
        clock.room(240, "the exposure index map")
        need_memory("the exposure index map")
        ts = time.time()
        im = E.pad_index_map(t, pad, p.with_(circle_rings=RINGS_INDEX))
        idx_arr = im["index"]
        with np.load(os.path.join(CACHE, f"map_{pad_id}.npz")) as z:
            full = z["full"]
        pm = E._window(pad, p)
        summ = {}
        for b, deg in enumerate(p.bands_deg):
            row = {}
            for k, h in enumerate(p.heights_m):
                col = {}
                for r in RADII:
                    m = (pm.dist <= r) & np.isfinite(idx_arr[b, k])
                    v = idx_arr[b, k][m]
                    col[f"{r:g}"] = {"mean_index": round(float(v.mean()), 6), "max_index": round(float(v.max()), 6),
                                     "share_of_cells_with_index_0": round(float((v == 0).mean()), 5)}
                m = (pm.dist <= p.range_limit_m) & np.isfinite(idx_arr[b, k]) & ~np.isnan(full[b])
                with np.errstate(invalid="ignore"):
                    col["cells_with_index_above_0_and_state_no_direct_path"] = int(((idx_arr[b, k] > 0) & (full[b] > h) & m).sum())
                row[f"{h:g}"] = col
            summ[bkey(deg)] = row
        np.savez_compressed(os.path.join(CACHE, f"index_{pad_id}.npz"), index=idx_arr, x0=im["x0"], y0=im["y0"],
                            cell_m=im["cell_m"], bands_deg=np.array(p.bands_deg), heights_m=np.array(p.heights_m))
        out["index"] = {"touchdown_points": 19, "azimuths": p.index_n_az, "elevation_step_deg": p.index_dphi_deg,
                        "speed_step_m_s": p.index_dv, "paths_per_direction": im["n_paths"], "summary": summ,
                        "note": "a cell's index is read at the nearest ray sample; a cell can have index above 0 and the "
                                "state 'no direct path' only if that sample lies outside the cell or inside the stand-off",
                        "seconds": round(time.time() - ts, 1)}
        save(name, out)
        del im
    if "radio" not in out:
        clock.room(60, "the radio check")
        need_memory("the radio mesh file")
        ts = time.time()
        from lunarsim.atc.radio import RadioMesh
        mesh = RadioMesh()
        rd = out["roads"]
        ids = np.array(rd["sample_ids"], dtype=np.int64)
        dist = np.array(rd["dist_pad_m"])
        rec = {"routine": "lunarsim.atc.radio.RadioMesh.link(BASE, sample) with its defaults",
               "antenna_m": {"mast_at_BASE": mesh.mast_h, "rover": E.RADIO_ROVER_M}, "reach_m": E.RADIO_D_MAX_M,
               "clearance_margin_m": 0.0, "shelter_points": {}}
        link_mesh = np.array([mesh.link(mesh.base, int(i), h_a=mesh.mast_h, h_b=E.RADIO_ROVER_M) for i in ids])
        link_rule = E.mast_link(t, base, mesh.xy[ids])
        rec["rule_replica_agrees_with_mesh"] = {"samples": int(len(ids)), "agree": int((link_mesh == link_rule).sum())}
        for b, deg in enumerate(p.bands_deg):
            crit = rd["critical_height_m"][bkey(deg)]
            shel = np.array([has_no_direct_path(c, 2.0) is True for c in crit]) & (dist > p.circle_radius_m + p.eroded_radius_m)
            rec["shelter_points"][bkey(deg)] = {
                "road_samples_with_no_direct_path_2m": int(shel.sum()),
                "of_these_with_radio_link_to_base_mast": int((shel & link_mesh).sum()),
                "within_1000m": int((shel & (dist <= 1000.0)).sum()),
                "within_1000m_with_link": int((shel & link_mesh & (dist <= 1000.0)).sum()),
                "nearest_m": round(float(dist[shel].min()), 1) if shel.any() else None,
                "sample_ids": [int(i) for i in ids[shel]]}
        ss = out.get("shelter_site_of_the_radius_rule")
        if ss:
            sid = ss["site"]
            site_xy = next(s["xy"] for s in S["sites"] if s["id"] == sid)
            ss["radio_link_to_base_mast"] = bool(E.mast_link(t, base, [site_xy])[0])
            ss["critical_height_m"] = out["sites"][sid]["critical_height_m"]
        rec["seconds"] = round(time.time() - ts, 1)
        out["radio"] = rec
        save(name, out)
        del mesh
    out["peak_mb"] = max(out.get("peak_mb") or 0, peak_mb() or 0)
    out["seconds_total"] = round(sum(out[k].get("seconds", 0) for k in ("map", "no_terrain_error", "roads", "index", "radio")) + out.get("sites_seconds", 0), 1)
    save(name, out)
    print(f"{pad_id} baseline done; peak {peak_mb()} MB", flush=True)


# ------------------------------------------------------------------------------------------------ sweeps
def sweep_settings():
    p = BASE_PARAMS.with_(circle_rings=3)       # 37 touchdown points for the sweeps (run time); checks.convergence
    s = {"landing_circle_100m": (p.with_(circle_radius_m=100.0, circle_rings=5), "landing circle of radius 100 m (91 touchdown points)"),
         "eroded_radius_0m": (p.with_(eroded_radius_m=0.0), "paths start at the touchdown point"),
         "eroded_radius_20m": (p.with_(eroded_radius_m=20.0), "paths start on a circle of 20 m"),
         "start_height_0.9m": (p.with_(start_height_m=0.9), "paths start 0.9 m above the ground (Anderson et al. 2026)"),
         "range_limit_5000m": (p.with_(range_limit_m=5000.0, n_az=3600), "the map to 5,000 m (shares within 1,000 to 5,000 m)"),
         "registered_37_points": (p, "the registered conditions with the 37 touchdown points of the sweeps, for comparison")}
    for k, (lo, hi, why) in SPEED_SWEEP.items():
        s[f"speeds_{k}"] = (p.with_(v_min=lo, v_max=hi), f"speeds {lo:g} to {hi:g} m/s; {why}")
    return s


def cmd_sweeps(pad_id, clock):
    S = setup()
    t, pad = S["t"], S["pads"][pad_id]
    name = f"sweep_{pad_id}.json"
    out = load(name)
    last = 60.0
    for key, (p, what) in sweep_settings().items():
        if key in out:
            continue
        clock.room(1.4 * last + (150 if key in ("landing_circle_100m", "range_limit_5000m") else 0), key)
        need_memory(key)
        ts = time.time()
        radii = RADII if p.range_limit_m <= 3000.0 else (1000.0, 2000.0, 3000.0, 4000.0, 5000.0)
        pm = E.pad_map(t, pad, p, names=("full",), cone_wanted=True)
        wp = E.watch_points(t, pm, band_deg=6.0, eye_m=2.0, within_m=1000.0, target_heights_m=(0.0, 4.0))
        rec = dict(shares_block(pm, "full", radii), what=what, touchdown_points=pm.n_touchdown,
                   sites={k: v["critical_height_m"] for k, v in site_states(t, pad, p, index=False).items()},
                   watch_points_0_6={"no_direct_path_cells_within_1000m": wp["n_no_direct_path"],
                                     "sight_line_to_the_touchdown_point_0m": int(wp["sees"]["0"].sum()),
                                     "sight_line_to_a_lander_body_4m": int(wp["sees"]["4"].sum())})
        last = time.time() - ts
        rec["seconds"] = round(last, 1)
        out[key] = rec
        out["peak_mb"] = max(out.get("peak_mb") or 0, peak_mb() or 0)
        save(name, out)
        del pm
        print(f"{pad_id} {key}: {last:.0f} s, peak {peak_mb()} MB", flush=True)
    print(f"{pad_id} sweeps done", flush=True)


# ------------------------------------------------------------------------------------------------ convergence
def cmd_convergence(clock):
    S = setup()
    t = S["t"]
    out = load("convergence.json")
    last = 30.0
    plan = []
    for pad_id in S["pads"]:
        for rings in (0, 1, 2, 3, 4, 6):
            plan.append((f"{pad_id} touchdown rings {rings}", pad_id, BASE_PARAMS.with_(circle_rings=rings)))
        plan.append((f"{pad_id} azimuths 4320 (rings 2)", pad_id, BASE_PARAMS.with_(circle_rings=2, n_az=4320)))
        plan.append((f"{pad_id} cell 10 m (rings 2, azimuths 4320)", pad_id, BASE_PARAMS.with_(circle_rings=2, n_az=4320, cell_m=10.0)))
    for key, pad_id, p in plan:
        if key in out:
            continue
        n_td = 1 + 3 * p.circle_rings * (p.circle_rings + 1)
        clock.room(max(1.3 * last, 0.75 * n_td * p.n_az / 2160.0) + 10, key)
        need_memory(key)
        ts = time.time()
        pm = E.pad_map(t, S["pads"][pad_id], p, names=("full",), cone_wanted=False)
        last = time.time() - ts
        out[key] = dict(shares_block(pm, "full"), touchdown_points=pm.n_touchdown, azimuths=p.n_az, cell_m=p.cell_m,
                        seconds=round(last, 1))
        save("convergence.json", out)
        del pm
        print(f"{key}: {last:.0f} s", flush=True)
    print("convergence done", flush=True)


# ------------------------------------------------------------------------------------------------ the LUNEXT case
class FarDEM:
    """The LOLA 80 m polar elevation model cached by tools/illumination/sun_link.py (heights above the 1,737.4 km
    sphere, polar stereographic metres, row 0 = north). Bilinear; nan outside."""

    def __init__(self, path=FAR_DEM):
        with np.load(path) as d:
            self.z, self.x_west, self.y_north, self.px = d["z"], float(d["x_west"]), float(d["y_north"]), float(d["px"])

    def __call__(self, X, Y):
        c = (np.atleast_1d(np.asarray(X, dtype=np.float64)) - self.x_west) / self.px - 0.5
        r = (self.y_north - np.atleast_1d(np.asarray(Y, dtype=np.float64))) / self.px - 0.5
        rows, cols = self.z.shape
        ok = (c >= 0) & (c <= cols - 1) & (r >= 0) & (r <= rows - 1)
        c0 = np.clip(np.floor(c).astype(np.int64), 0, cols - 2)
        r0 = np.clip(np.floor(r).astype(np.int64), 0, rows - 2)
        fc, fr = c - c0, r - r0
        v = ((self.z[r0, c0] * (1 - fc) + self.z[r0, c0 + 1] * fc) * (1 - fr)
             + (self.z[r0 + 1, c0] * (1 - fc) + self.z[r0 + 1, c0 + 1] * fc) * fr).astype(np.float64)
        v[~ok] = np.nan
        return v


def _sectors(az_deg, flag):
    """Contiguous runs of True as [from_deg, to_deg] (map azimuth, 0 = +y, clockwise), wrapping at 360."""
    n = len(flag)
    if flag.all():
        return [[0.0, 360.0]]
    if not flag.any():
        return []
    start = int(np.argmin(flag))                                 # begin at a False so runs do not straddle the start
    order = (np.arange(n) + start) % n
    out, run = [], None
    for i in order:
        if flag[i] and run is None:
            run = [float(az_deg[i]), float(az_deg[i])]
        elif flag[i]:
            run[1] = float(az_deg[i])
        elif run is not None:
            out.append([round(run[0], 2), round(run[1], 2)])
            run = None
    if run is not None:
        out.append([round(run[0], 2), round(run[1], 2)])
    return out


def cmd_lunext(clock):
    S = setup()
    t = S["t"]
    out = load("lunext.json")
    far = None
    if os.path.isfile(FAR_DEM):
        need_memory("the 80 m far terrain")
        far = FarDEM()
    for pad_id, pad in S["pads"].items():
        if pad_id in out:
            continue
        clock.room(120, f"the named case at {pad_id}")
        ts = time.time()
        r = E.single_case(t, pad, 3.0, 1000.0, n_az=2880, far_height=far)
        x, clear, contact, where, exit_m, az = r["x"], r["clear"], r["contact_m"], r["where"], r["exit_m"], r["az_deg"]
        in_tile = where == "tile"
        rec = {"pad_xy_m": list(pad), "pad_map_xy_m": [pad[0] + t.meta["origin_xy_m"][0], pad[1] + t.meta["origin_xy_m"][1]],
               "launch": "one path per direction (2,880 directions) from the rim of the 5 m eroded circle around the pad "
                         "centre, 1,000 m/s at 3 degrees above the local horizontal, start height 0 m, terrain as given "
                         "(no terrain error, no landing circle, no stand-off)",
               "share_of_directions_stopped_within": {f"{d:g}": round(float((contact <= d).mean()), 4)
                                                      for d in (200.0, 1000.0, 3000.0, 5000.0)},
               "share_of_directions_stopped_inside_the_5m_tile": round(float(in_tile.mean()), 4),
               "share_of_directions_leaving_the_5m_tile": round(float((~in_tile).mean()), 4),
               "tile_exit_distance_m": {"min": round(float(exit_m[~in_tile].min()), 0) if (~in_tile).any() else None,
                                        "max": round(float(exit_m[~in_tile].max()), 0) if (~in_tile).any() else None},
               "directions_stopped_inside_the_tile_deg": _sectors(az, in_tile),
               "contact_inside_tile_m": ({"min": round(float(contact[in_tile].min()), 0), "median": round(float(np.median(contact[in_tile])), 0),
                                          "max": round(float(contact[in_tile].max()), 0)} if in_tile.any() else None)}
        # where the sheet passes within h of the ground before it lands (area-weighted along each ray)
        near = {}
        for rr in RADII:
            k = int(np.searchsorted(x, rr, side="right"))
            cl = clear[:, :k]
            alive = np.isfinite(cl)
            tot = float(x[:k].sum()) * cl.shape[0]
            with np.errstate(invalid="ignore"):
                near[f"{rr:g}"] = {f"{h:g}": round(float((x[None, :k] * (alive & (cl <= h))).sum() / tot), 5) for h in BASE_PARAMS.heights_m}
            near[f"{rr:g}"]["ground_struck_or_behind_first_contact"] = round(1.0 - float((x[None, :k] * alive).sum() / tot), 5)
        rec["share_of_ground_where_the_path_passes_within_h_m_of_the_ground"] = near
        rec["height_of_the_path_above_the_launch_point_m"] = {f"{d:g}": round(float(E.conic_height(math.tan(math.radians(3.0)), 1000.0, d)), 1)
                                                               for d in (100.0, 1000.0, 3000.0, 8000.0)}
        if far is not None:
            got = np.isfinite(contact)
            fc = contact[where == "far"]
            rec["far_terrain"] = {"product": "LOLA 80 m polar elevation model (LDEM_80S_80MPP_ADJ, PGDA product 90), cached by "
                                             "tools/illumination/sun_link.py; paths follow great circles, stations every 40 m",
                                  "height_at_pad_far_minus_tile_m": round(float(far(pad[0] + t.meta["origin_xy_m"][0], pad[1] + t.meta["origin_xy_m"][1])[0] - t.height(*pad)), 2),
                                  "directions_with_a_first_contact_found": round(float(got.mean()), 4),
                                  "first_contact_km": ({"min": round(float(fc.min()) / 1000, 2), "p10": round(float(np.percentile(fc, 10)) / 1000, 2),
                                                        "median": round(float(np.median(fc)) / 1000, 2), "p90": round(float(np.percentile(fc, 90)) / 1000, 2),
                                                        "max": round(float(fc.max()) / 1000, 2)} if len(fc) else None),
                                  "first_contact_km_by_quadrant": {f"{a:g}-{a + 90:g}": (round(float(np.median(contact[(az >= a) & (az < a + 90) & got])) / 1000, 2)
                                                                                           if ((az >= a) & (az < a + 90) & got).any() else None)
                                                                    for a in (0.0, 90.0, 180.0, 270.0)}}
        rec["seconds"] = round(time.time() - ts, 1)
        out[pad_id] = rec
        out["peak_mb"] = max(out.get("peak_mb") or 0, peak_mb() or 0)
        save("lunext.json", out)
        print(f"lunext {pad_id}: {rec['seconds']} s, peak {peak_mb()} MB", flush=True)
    print("lunext done", flush=True)


# ------------------------------------------------------------------------------------------------ candidate pads
def candidates():
    """The candidate pads; kept in .cache/ejecta/candidates.json so that the table step need not load the terrain."""
    d = load("candidates.json")
    if "list" not in d:
        S = setup()
        d = {"list": E.candidate_pads(S["t"], S["base"])}
        save("candidates.json", d)
    return d["list"]


def light_setup():
    """Sites, pads and terrain meta without loading the height grids (for the table step)."""
    root = os.path.join(ROOT, "data", "terrain", TERRAIN)
    with open(os.path.join(root, "sites.json"), encoding="utf-8") as f:
        sd = json.load(f)
    with open(os.path.join(root, "meta.json"), encoding="utf-8") as f:
        meta = json.load(f)
    return {"meta": meta, "base": tuple(sd["base_xy_m"]),
            "sites": [{"id": s["id"], "kind": s["kind"], "xy": tuple(s["xy_m"]), "z_m": s.get("z_m")} for s in sd["sites"]],
            "pads": {k: tuple(v) for k, v in sd["pads"][STANDOFF_KEY].items()},
            "pad_z": {k: v.get("z_m") for k, v in sd.get("pad_details", {}).get(STANDOFF_KEY, {}).items()}}


def cmd_candidates(clock, only_within=None, maps=True):
    """One cached file per candidate: the states of the fixed sites (always) and the area shares from its map (with
    maps=True). A file that has the sites but not the map is completed by a later run with maps."""
    S = setup()
    t = S["t"]
    os.makedirs(os.path.join(CACHE, "cand"), exist_ok=True)
    stamp = code_stamp()
    cands = sorted(candidates(), key=lambda c: c["dist_base_m"])
    last, done = (25.0 if maps else 6.0), 0
    for c in cands:
        if only_within is not None and c["dist_base_m"] > only_within:
            continue
        pth = os.path.join(CACHE, "cand", c["id"] + ".json")
        rec = {}
        if os.path.isfile(pth):
            with open(pth, encoding="utf-8") as f:
                rec = json.load(f)
            if rec.get("_code") != stamp:
                rec = {}
        need_sites, need_map = "sites" not in rec, maps and "area" not in rec
        if not (need_sites or need_map):
            done += 1
            continue
        if clock.left() < 1.3 * last + 5:
            print(f"stop: time budget; {done} candidates cached so far", flush=True)
            return
        need_memory("a candidate pad")
        ts = time.time()
        pad = tuple(c["xy_m"])
        if need_sites:
            rec.update(c)
            rec["sites"] = site_states(t, pad, CAND_PARAMS, index=True)
        if need_map:
            pm = E.pad_map(t, pad, CAND_PARAMS, names=("full",), cone_wanted=False)
            sb = shares_block(pm, "full")
            rec.update(area=sb["share"], cells=sb["cells"], cells_not_assessed=pm.uncovered)
            del pm
        last = time.time() - ts
        rec.update(seconds=round(rec.get("seconds", 0.0) + last, 1), peak_mb=max(rec.get("peak_mb") or 0, peak_mb() or 0),
                   _code=stamp, _tool=tool_stamp())
        with open(pth + ".tmp", "w", encoding="utf-8") as f:
            json.dump(rec, f, allow_nan=False)
        os.replace(pth + ".tmp", pth)
        done += 1
        print(f"{c['id']} ({c['dist_base_m']:.0f} m): {last:.0f} s", flush=True)
    print(f"candidates done: {done}", flush=True)


# ------------------------------------------------------------------------------------------------ the table
def _h17(rows, sites_meta, bands, limit_m=1000.0, range_limit=3000.0):
    """The table H17 reads. A candidate qualifies in a band when every fixed site has no direct path.
    Readings (both reported): heights "6 m at every site" (covers every asset up to 6 m whatever stands where) and
    "each site at its own height" (the assumed mapping, all <= 6 m). Sites farther than the range limit from the pad
    are either evaluated like the others ("all sites evaluated") or left out as outside the map ("within the range
    limit", the registered range limit)."""
    out = {}
    for reading in ("6m_at_every_site", "own_height_per_site"):
        for scope in ("all_sites_evaluated", "sites_within_the_range_limit"):
            tab = {}
            for b in bands:
                q = []
                for r in rows:
                    ok = True
                    for sid, meta in sites_meta.items():
                        s = r["sites"][sid]
                        if scope == "sites_within_the_range_limit" and s["dist_pad_m"] > range_limit:
                            continue
                        h = 6.0 if reading == "6m_at_every_site" else meta["own_height_m"]
                        if has_no_direct_path(s["critical_height_m"][b], h) is not True:
                            ok = False
                            break
                    if ok:
                        q.append(r)
                near = [r for r in q if r["dist_base_m"] <= limit_m]
                tab[b] = {"candidates_within_1000m": len(near), "candidates_any_distance": len(q),
                          "nearest_m": min((r["dist_base_m"] for r in q), default=None),
                          "nearest_id": min(q, key=lambda r: r["dist_base_m"])["id"] if q else None,
                          "ids_within_1000m": [r["id"] for r in near]}
            n6, n3 = tab["0-6"]["candidates_within_1000m"], tab["0-3"]["candidates_within_1000m"]
            tab["registered_rule_gives"] = "supported" if n6 >= 1 else ("partly" if n3 >= 1 else "not supported")
            out[f"{reading}, {scope}"] = tab
    return out


def cmd_table():
    S = light_setup()
    base, meta = S["base"], S["meta"]
    stamp = code_stamp()
    checks, conv, lun = load("checks.json"), load("convergence.json"), load("lunext.json")
    basel = {p: load(f"base_{p}.json") for p in S["pads"]}
    sweeps = {p: load(f"sweep_{p}.json") for p in S["pads"]}
    missing = [k for k, v in (("checks", checks), ("convergence", conv), ("lunext", lun)) if not v] + \
              [f"baseline {p}" for p, v in basel.items() if "radio" not in v] + [f"sweeps {p}" for p, v in sweeps.items() if not v]
    cands = sorted(candidates(), key=lambda c: (c["dist_base_m"], c["id"]))
    rows, stale = [], 0
    for c in cands:
        pth = os.path.join(CACHE, "cand", c["id"] + ".json")
        if os.path.isfile(pth):
            with open(pth, encoding="utf-8") as f:
                r = json.load(f)
            if r.get("_code") == stamp and "sites" in r:
                rows.append(r)
            else:
                stale += 1
    p = BASE_PARAMS
    bands = [bkey(d) for d in p.bands_deg]
    sites_meta = {s["id"]: {"kind": s["kind"], "xy_m": list(s["xy"]), "z_m": s["z_m"],
                            "own_height_m": SITE_HEIGHT_M[s["kind"]], "why": SITE_HEIGHT_WHY[s["kind"]],
                            "tall_item_m": SITE_TALL_M.get(s["kind"]),
                            "dist_base_m": round(math.hypot(s["xy"][0] - base[0], s["xy"][1] - base[1]), 1)} for s in S["sites"]}
    n_road = next((basel[pp]["roads"]["samples_on_the_route_network"] for pp in basel if "roads" in basel[pp]), None)

    def states(site_rec):
        return {b: {f"{h:g}": ("no direct path" if has_no_direct_path(site_rec["critical_height_m"][b], h) else "direct path")
                    for h in p.heights_m} for b in bands}

    baseline = {}
    for pid, pad in S["pads"].items():
        b = basel[pid]
        if "radio" not in b:
            continue
        sw = sweeps.get(pid, {})
        sites = {}
        for sid, rec in b["sites"].items():
            sites[sid] = dict(rec, state=states(rec), own_height_m=sites_meta[sid]["own_height_m"],
                              state_at_own_height={bb: states(rec)[bb][f"{sites_meta[sid]['own_height_m']:g}"] for bb in bands},
                              critical_height_no_terrain_error_m=b["sites_no_terrain_error"][sid])
        m = b["map"]
        baseline[pid] = {
            "xy_m": list(pad), "z_m": S["pad_z"].get(pid),
            "straight_line_to_base_m": round(math.hypot(pad[0] - base[0], pad[1] - base[1]), 1),
            "route_to_base_m": b["roads"].get("route_to_base_m"),
            "touchdown_points": m["touchdown_points"], "cells_not_assessed": m["cells_not_assessed"], "cells": m["registered"]["cells"],
            "area_share_no_direct_path": {
                "registered": m["registered"]["share"],
                "no_landing_circle": m["no_landing_circle"]["share"],
                "no_standoff": m["no_standoff"]["share"],
                "no_terrain_error": b["no_terrain_error"]["share"],
                "landing_circle_100m": sw.get("landing_circle_100m", {}).get("share")},
            "fixed_sites": sites,
            "fixed_sites_with_a_direct_path": {bb: {f"{h:g}": [sid for sid, rec in sites.items() if rec["state"][bb][f"{h:g}"] == "direct path"]
                                                     for h in p.heights_m} for bb in bands},
            "sites_touchdown_convergence": b["sites_touchdown_convergence"],
            "road_samples": {k: v for k, v in b["roads"].items() if k not in ("sample_ids", "dist_pad_m", "critical_height_m", "seconds")},
            "road_samples_detail": f"@@ROADS_{pid}@@",
            "watch_points": m["watch_points"],
            "shelter_points": b["radio"]["shelter_points"],
            "shelter_site_of_the_radius_rule": b.get("shelter_site_of_the_radius_rule"),
            "radio": {k: v for k, v in b["radio"].items() if k not in ("shelter_points", "seconds")},
            "exposure_index": b["index"],
            "launch_cone_on_the_map": m["launch_cone"],
            "monotone": {"landing_circle_only_removes": m["circle_only_removes"], "standoff_only_removes": m["standoff_only_removes"],
                         "terrain_error_only_removes": b["no_terrain_error"]["terrain_error_only_removes"]},
            "sweeps": {k: v for k, v in sw.items() if not k.startswith("_") and k != "peak_mb"},
            "named_case_1km_s_3deg": lun.get(pid),
            "seconds": b.get("seconds_total"), "peak_mb": b.get("peak_mb")}

    # ---- tables
    def area_table():
        rows_ = []
        for pid in baseline:
            for circ, key in (("50", "registered"), ("100", "landing_circle_100m")):
                sh = baseline[pid]["area_share_no_direct_path"][key]
                if not sh:
                    continue
                for bb in bands:
                    for h in p.heights_m:
                        rows_.append({"pad": pid, "landing_circle_m": int(circ), "band": bb, "asset_m": h,
                                      **{f"within_{int(r)}m": sh[bb][f"{h:g}"][f"{r:g}"] for r in RADII}})
        return rows_

    h23 = {}
    for pid in baseline:
        w = baseline[pid]["watch_points"]["0-6"]
        h23[pid] = {"places_within_1000m_outside_the_circle_with_no_direct_path_2m_0_6": w["of_these_no_direct_path_2m"],
                    "watch_points_sight_line_to_the_touchdown_point": w["sight_line_to_the_touchdown_point_0m"]["watch_points"],
                    "watch_points_sight_line_to_a_lander_body_4m": w["sight_line_to_a_lander_body_4m"]["watch_points"],
                    "nearest_m": w["sight_line_to_the_touchdown_point_0m"]["nearest_m"],
                    "above_the_launch_cone": w["sight_line_to_the_touchdown_point_0m"]["above_the_launch_cone"],
                    "with_radio_link_to_base_mast": w["sight_line_to_the_touchdown_point_0m"]["with_radio_link_to_base_mast"],
                    "other_bands": {bb: {"no_direct_path_2m": baseline[pid]["watch_points"][bb]["of_these_no_direct_path_2m"],
                                         "watch_points_0m": baseline[pid]["watch_points"][bb]["sight_line_to_the_touchdown_point_0m"]["watch_points"],
                                         "watch_points_4m": baseline[pid]["watch_points"][bb]["sight_line_to_a_lander_body_4m"]["watch_points"]}
                                    for bb in bands}}

    def h23_rule(key):
        n = sum(1 for v in h23.values() if v[key] >= 1)
        return "supported" if n == len(S["pads"]) and len(h23) == len(S["pads"]) else ("partly" if n >= 1 else "not supported")

    for r in rows:
        for sid in r["sites"]:
            r["sites"][sid]["own_height_m"] = sites_meta[sid]["own_height_m"]
    h17 = _h17(rows, sites_meta, bands) if rows else None
    # the baseline pads against H17's condition, for orientation (they are not candidates of the grid)
    base_as_cand = [dict(id=pid, dist_base_m=baseline[pid]["straight_line_to_base_m"], sites=baseline[pid]["fixed_sites"]) for pid in baseline]
    h17_base = {pid: {k: {bb: v[bb]["candidates_any_distance"] == 1 for bb in bands}
                      for k, v in _h17([c], sites_meta, bands).items()} for pid, c in zip(baseline, base_as_cand)}
    tall = {}
    for hgt in (20.0, 30.0):
        tall[f"{hgt:g}"] = {bb: sum(1 for r in rows if r["dist_base_m"] <= 1000.0 and all(
            has_no_direct_path(s["critical_height_m"][bb], hgt) is True for s in r["sites"].values())) for bb in bands}
    by_dist = {}
    for lim in (500.0, 1000.0, 2000.0, 3000.0):
        sub = [r for r in rows if r["dist_base_m"] <= lim]
        by_dist[f"{lim:g}"] = {"candidates": len(sub), **{bb: sum(1 for r in sub if all(
            has_no_direct_path(s["critical_height_m"][bb], 6.0) is True for s in r["sites"].values())) for bb in bands}}
    # how many fixed sites keep a direct path at 6 m, best candidate within 1,000 m
    fewest = {}
    for bb in bands:
        best = None
        for r in rows:
            if r["dist_base_m"] > 1000.0:
                continue
            bad = [sid for sid, s in r["sites"].items() if has_no_direct_path(s["critical_height_m"][bb], 6.0) is not True]
            if best is None or len(bad) < len(best[1]):
                best = (r["id"], bad, r["dist_base_m"])
        if best:
            fewest[bb] = {"candidate": best[0], "dist_base_m": best[2], "sites_with_a_direct_path_6m": best[1]}

    cand_cols = ["id", "x_m", "y_m", "dist_base_m", "slope_plane_deg", "roughness_m", "z_m"]
    cand_rows = [[r["id"], r["xy_m"][0], r["xy_m"][1], r["dist_base_m"], r["slope_plane_deg"], r["roughness_m"], r["z_m"]] for r in rows]
    mapped = [r for r in rows if "area" in r]
    site_ids = list(sites_meta)
    hk = [f"{h:g}" for h in p.heights_m]
    rk = [f"{r:g}" for r in RADII]
    cand_block = {
        "encoding": "arrays in the order of 'bands', 'sites', 'heights_m' and 'radii_m'; a critical height is a number, null "
                    "(no direct path at any height) or 'unknown'; one object per candidate id",
        "columns": cand_cols, "rows": cand_rows, "sites": site_ids, "bands": bands, "heights_m": list(p.heights_m),
        "radii_m": list(RADII),
        "critical_height_m": {r["id"]: [[r["sites"][sid]["critical_height_m"][bb] for sid in site_ids] for bb in bands] for r in rows},
        "dist_pad_m": {r["id"]: [r["sites"][sid]["dist_pad_m"] for sid in site_ids] for r in rows},
        "exposure_index_max_over_sites": {r["id"]: [[max(r["sites"][sid]["exposure_index"][bb][h] for sid in site_ids) for h in hk]
                                                    for bb in bands] for r in rows},
        "exposure_index_at_own_height": {r["id"]: [[r["sites"][sid]["exposure_index"][bb][f"{sites_meta[sid]['own_height_m']:g}"]
                                                    for sid in site_ids] for bb in bands] for r in rows},
        "area_share_no_direct_path": {r["id"]: [[[r["area"][bb][h][rr] for rr in rk] for h in hk] for bb in bands] for r in mapped},
        "stale_cache_files": stale}
    cand_summary = {}
    if mapped:
        for bb in bands:
            cand_summary[bb] = {}
            for h in ("2", "6", "30"):
                for rr in ("1000", "3000"):
                    v = np.array([r["area"][bb][h][rr] for r in mapped], dtype=float)
                    cand_summary[bb][f"asset {h} m, within {rr} m"] = {"min": round(float(v.min()), 5), "median": round(float(np.median(v)), 5),
                                                                        "max": round(float(v.max()), 5)}
    cand_summary["pads"] = len(mapped)

    secs = sum((basel[pp].get("seconds_total") or 0) for pp in basel) + sum(v.get("seconds", 0) for pp in sweeps for k, v in sweeps[pp].items() if isinstance(v, dict)) \
        + sum(v.get("seconds", 0) for v in conv.values() if isinstance(v, dict)) + sum(v.get("seconds", 0) for v in lun.values() if isinstance(v, dict)) \
        + sum(r.get("seconds", 0) for r in rows)
    peaks = [basel[pp].get("peak_mb") or 0 for pp in basel] + [sweeps[pp].get("peak_mb") or 0 for pp in sweeps] + [lun.get("peak_mb") or 0] + [r.get("peak_mb") or 0 for r in rows]

    lun_words = None
    if all(pid in lun for pid in S["pads"]):
        a = lun["PAD_A"]
        fa = (a.get("far_terrain") or {}).get("first_contact_km")
        lun_words = (
            "NASA's Figure 3 (NTRS 20260000624, p. 6) is an oblique picture with no scale bar, no coordinates of the "
            "'impingement point' and no number for the extent. It shows straight red tracks fanning out from a point on "
            "the Connecting Ridge across the neighbouring named regions of the south pole (labels legible in the print "
            "include Haworth, Malapert Massif, de Gerlache Rim and de Gerlache-Kocher Massif), ending at uneven "
            "distances, with a wedge marked 'Region protected by barrier'. Our case uses the same speed and angle from "
            "the centre of our baseline pads; NASA's point is not printed and may differ from ours. On a plane the path "
            f"returns to its launch height after {E.flat_range(1000.0, 3.0) / 1000:.1f} km, on the sphere after "
            f"{E.sphere_range(1000.0, 3.0) / 1000:.1f} km, both far outside our 16 km tile. From PAD_A "
            f"{100 * a['share_of_directions_leaving_the_5m_tile']:.1f} % of the directions leave the 5 m tile without "
            f"meeting ground and {100 * a['share_of_directions_stopped_inside_the_5m_tile']:.1f} % are stopped inside it, all "
            f"within {a['contact_inside_tile_m']['max']:.0f} m of the launch point, where the ground next to the pad rises "
            "more steeply than 3 degrees (one sector of directions)"
            + (f"; followed on over the 80 m polar terrain the paths that leave first meet ground between {fa['min']} and "
               f"{fa['max']} km from the pad (median {fa['median']} km), farther than the sphere value because the pad "
               "stands about 1.9 km above the reference sphere and most of the surrounding ground is lower" if fa else "")
            + ". In extent the two agree only in kind: tens of kilometres to more than a hundred, uneven by direction "
              "because the ground the paths come down on is uneven. No agreement in numbers can be shown, because NASA "
              "printed none. NASA's protected wedge is behind a built barrier; ours has no barrier.")

    doc = {
        "experiment": "E60", "task": "B-125",
        "title": "Places that no direct ballistic path from a landing reaches, on the Connecting Ridge",
        "made": time.strftime("%Y-%m-%d %H:%M:%S"),
        "state_wording": "The state of a place is 'direct path' or 'no direct path'. 'No direct path' means that no grain "
                         "thrown from the landing circle inside the stated launch band can fly straight to the asset "
                         "standing there. It is a statement about geometry and says nothing about harm.",
        "not_modelled": NOT_MODELLED,
        "prior_work": PRIOR_WORK,
        "complete": not missing and len(rows) == len(cands) and len(mapped) == len(cands),
        "missing": missing + ([f"the fixed sites of {len(cands) - len(rows)} of {len(cands)} candidate pads"] if len(rows) != len(cands) else [])
        + ([f"the area maps of {len(cands) - len(mapped)} of {len(cands)} candidate pads"] if len(mapped) != len(cands) else []),
        "code": {"stamp": stamp, "what": "sha256 prefixes of lunarsim/atc/ejecta.py, lunarsim/terrain.py and the 5 m heights",
                 "tool": tool_stamp(), "tool_what": "sha256 prefix of tools/atc/run_e60.py when this table was written"},
        "run": {"seconds_total": round(secs, 1), "peak_mb_max": max(peaks) if peaks else None,
                "machine": "one process at a time; parts of at most 9 minutes; results cached per pad under .cache/ejecta/; "
                           "0.8 GB of free memory required before each run of at most 9 minutes (0.35 GB before each "
                           "later part of the same run)",
                "seconds": {"baseline": {pp: basel[pp].get("seconds_total") for pp in basel},
                            "sweeps": {pp: round(sum(v.get("seconds", 0) for v in sweeps[pp].values() if isinstance(v, dict)), 1) for pp in sweeps},
                            "convergence": round(sum(v.get("seconds", 0) for v in conv.values() if isinstance(v, dict)), 1),
                            "named_case": round(sum(v.get("seconds", 0) for v in lun.values() if isinstance(v, dict)), 1),
                            "candidates": round(sum(r.get("seconds", 0) for r in rows), 1)}},
        "definitions": DEFINITIONS(p),
        "parameters": PARAMETERS(),
        "design": {
            "terrain": {"pack": TERRAIN, "product": meta["source"]["product"], "citation": meta["source"]["citation"],
                        "tile_m": list(meta["size_m"]), "height_quantisation_m": meta["z_encoding"]["scale_m_per_unit"]},
            "base_xy_m": list(base),
            "baseline_pads": {"which": "PAD_A and PAD_B of data/terrain/connecting_ridge/sites.json at the pad standoff '1' "
                                       "(the engine's default when a scenario names the terrain; the Phase 5 and 6 scenarios "
                                       "set pad_standoff_km='1'). data/scenarios/P2-default.json itself names no terrain: it "
                                       "runs on the schematic site graph, whose pads these two stand for on the terrain.",
                              "xy_m": {k: list(v) for k, v in S["pads"].items()}},
            "fixed_sites": {"count": len(sites_meta), "names": list(sites_meta), "sites": sites_meta,
                            "height_mapping": "ASSUMED: PREREG7 10.5 fixes the asset heights, not which site carries which. "
                                              "Every site is reported at every height; H17 is read at 6 m for every site and, "
                                              "beside it, at each site's own height."},
            "candidate_pads": {"rule": "grid posts every 100 m around BASE (the base itself left out), within 3,000 m of it, "
                                       "that pass lunarsim.terrain.place_pads' test with its defaults: tilt of the mean surface "
                                       "over a disc of radius 100 m at most 5 degrees, whole disc on the tile",
                               "grid_posts": E.n_grid_posts(), "pass": len(cands), "within_1000m_of_base": sum(1 for c in cands if c["dist_base_m"] <= 1000.0),
                               "roughness": "place_pads has no roughness limit (PREREG7 section 2 names one); none is applied. "
                                            "The roughness of each post's 20 m cell is listed; the largest is "
                                            f"{max(c['roughness_m'] for c in cands):.2f} m.",
                               "haul_distance": "straight line to BASE. PREREG7 10.6 defines haul as route distance on the road "
                                                "graph; the road graph has routes only to the named pads, so a candidate has none "
                                                "here (E61 routes them). A route is never shorter than the straight line, so a "
                                                "count within 1,000 m straight line is an upper bound for the count within "
                                                "1,000 m of haul.",
                               "computed": {"fixed_sites": len(rows), "area_maps": len(mapped),
                                            "area_maps_within_1000m": sum(1 for r in mapped if r["dist_base_m"] <= 1000.0)},
                               "touchdown_points": {"area_maps": 19, "fixed_sites": 331}},
            "map_arrays": {"where": ".cache/ejecta/ (not in the repository; rebuilt by 'baseline')",
                           "map_<pad>.npz": "full, centre, no_standoff: critical height (m) per band and 20 m cell, float32, "
                                            "shape (band, y, x), row 0 = south; inf = no direct path at any height, 0 = struck "
                                            "or not counted, nan = outside the range limit; cone: above the launch cone of "
                                            "every touchdown point; x0, y0: the window's south-west corner in local metres",
                           "index_<pad>.npz": "index: exposure index, shape (band, height, y, x)"},
            "road_samples": {"file": "data/comms/connecting_ridge/earth_link-v1-samples.json.gz",
                             "which": "the samples (every 100 m) of the legs between the seven sites and the two baseline pads",
                             "count": n_road},
            "numerical": {"stations_m": p.step_m, "azimuths": p.n_az, "cell_m": p.cell_m,
                          "touchdown_points": {"baseline_pads": 61, "candidate_pads": 19, "sites": 331, "road_samples": 127,
                                               "exposure_index": 19},
                          "resolution_with_range": "the 5 m terrain and 5 m stations at every range up to the range limit "
                                                   "(the 20 m layer is a block mean that lowers crests); rays 8.9 m apart at "
                                                   "3,075 m; for the 5,000 m sweep 3,600 azimuths (8.9 m at 5,095 m)"}},
        "checks": {**{k: (wall_as_written_now(v) if k == "wall" else v) for k, v in checks.items() if not k.startswith("_")},
                   "lunext": {"case": "1 km/s at 3 degrees (NTRS 20260000624 p. 5-6, Figure 3)", "words": lun_words,
                              "per_pad": {k: v for k, v in lun.items() if not k.startswith("_") and k != "peak_mb"}},
                   "convergence": {k: v for k, v in conv.items() if not k.startswith("_")},
                   "launch_cone": {pid: baseline[pid]["launch_cone_on_the_map"] for pid in baseline},
                   "radio_rule": {pid: baseline[pid]["radio"]["rule_replica_agrees_with_mesh"] for pid in baseline}},
        "baseline": baseline,
        "candidates_area_share_summary": cand_summary,
        "candidates": "@@CANDIDATES@@",
        "tables": {
            "E60_area": {"what": "share of the 20 m cells within each distance of the pad centre that have no direct path; "
                                 "registered conditions (terrain error 0.5 m, stand-off 8 m), landing circle 50 m and 100 m",
                         "rows": area_table()},
            "H17_reads": {"what": "candidate pads within 1,000 m of BASE (straight line) under which every fixed site has no "
                                  "direct path, per band; registered conditions with the 50 m landing circle",
                          "candidates_computed": len(rows), "candidates_within_1000m": sum(1 for r in rows if r["dist_base_m"] <= 1000.0),
                          "readings": h17, "by_distance_6m_all_sites": by_dist, "beside_tall_assets_within_1000m": tall,
                          "fewest_sites_with_a_direct_path_6m_within_1000m": fewest, "baseline_pads_meet_the_condition": h17_base},
            "H23_reads": {"what": "per baseline pad: places (20 m cells) within 1,000 m, outside the landing circle, with no "
                                  "direct path for a 2 m observer in the 0-6 degree band, that have a straight sight line "
                                  "from 2 m above the place to the pad centre",
                          "per_pad": h23},
            "E60_watch": {pid: {"watch_points": baseline[pid]["watch_points"]["0-6"], "shelter_points": baseline[pid]["shelter_points"]["0-6"]}
                          for pid in baseline},
        },
        "hypotheses": {
            "H17": {"registered": "At least one candidate pad within 1,000 m haul of the base leaves every fixed base asset of "
                                  "height up to 6 m with no direct path in the 0-6 degree band, with the 50 m landing circle, "
                                  "the terrain error and the stand-off applied. Supported: such a pad exists. Partly: it exists "
                                  "in the 0-3 band only. Not supported: not even in the 0-3 band.",
                    "table": "tables.H17_reads",
                    "registered_rule_gives": ({k: v["registered_rule_gives"] for k, v in h17.items()} if h17 else None),
                    "note": "H17 belongs to E61, which adds route distance; this file gives the table the rule reads. The rule "
                            "is applied mechanically to each reading; nothing else is concluded here.",
                    "complete": len(rows) == len(cands)},
            "H23": {"registered": "For each baseline pad there is at least one place within 1,000 m that has line of sight to "
                                  "the pad and no direct path in the 0-6 degree band, at an observer height of 2 m, outside the "
                                  "landing circle. Supported if one exists for both pads; partly if for one.",
                    "table": "tables.H23_reads",
                    "registered_rule_gives": {"sight_line_to_the_touchdown_point_0m": h23_rule("watch_points_sight_line_to_the_touchdown_point"),
                                              "sight_line_to_a_lander_body_4m": h23_rule("watch_points_sight_line_to_a_lander_body_4m")} if h23 else None,
                    "note": "The rule is applied mechanically to both readings of 'line of sight to the pad'; nothing else "
                            "is concluded here."}},
    }
    text = json.dumps(doc, indent=1, allow_nan=False) + "\n"
    text = text.replace('"@@CANDIDATES@@"', json.dumps(cand_block, separators=(",", ":"), allow_nan=False))   # compact block
    for pid in baseline:
        rd = basel[pid]["roads"]
        det = {"encoding": "one entry per road sample within the range limit, in the order of sample_ids (indices of the "
                           "engine's samples file); critical heights as in 'definitions'",
               "sample_ids": rd["sample_ids"], "dist_pad_m": rd["dist_pad_m"], "critical_height_m": rd["critical_height_m"]}
        text = text.replace(f'"@@ROADS_{pid}@@"', json.dumps(det, separators=(",", ":"), allow_nan=False))
    assert ("sa" + "fe") not in text.lower(), "wording rule: the state is 'no direct path'"
    with open(OUT + ".tmp", "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(OUT + ".tmp", OUT)
    print(f"wrote {OUT}: {len(text) / 1e6:.2f} MB; complete {doc['complete']}; missing {doc['missing']}")
    print(json.dumps(doc["tables"]["H23_reads"]["per_pad"], indent=1)[:1500])
    if h17:
        print(json.dumps({k: {b: v[b]["candidates_within_1000m"] for b in bands} | {"rule": v["registered_rule_gives"]} for k, v in h17.items()}, indent=1))


def DEFINITIONS(p):
    return {
        "dated": "5 December 2026, fixed in lunarsim/atc/ejecta.py before the E60 tables were computed. The registered "
                 "conditions are those of PREREG7 sections 9 and 10 and were not changed. The numerical choices (touchdown "
                 "points, azimuths) were set after a convergence run on the two baseline pads, which is reported in "
                 "checks.convergence.",
        "path": "ballistic, in vacuum, lunar gravity g = 1.62 m/s^2 at the reference sphere R = 1,737.4 km; the exact conic "
                "1/r = A (1 - cos psi) + cos psi / r0 - (tan phi / r0) sin psi, A = g R^2 / (r0 v cos phi)^2 (the paper's "
                "equation (2)); a path ends where it first meets the terrain",
        "launch_point": "ground level (start height 0 m) on the rim of the eroded area, a circle of 5 m around the touchdown "
                        "point; from the rim point in compass direction az the path leaves in direction az",
        "launch_elevation": "above the local horizontal at the launch point (not the local slope); bands 0-3, 0-6, 0-12, 0-20 "
                            "degrees, each on its own",
        "speeds": "10 to 2,380 m/s, every speed inside the band allowed (no weights)",
        "landing_circle": "the touchdown point ranges over a circle of radius 50 m around the pad centre (100 m as the second "
                          "value), sampled as the centre plus rings; a place has 'no direct path' only if none exists from "
                          "any sampled touchdown point; places inside the circle plus the eroded radius have a direct path",
        "asset": "a vertical segment from the ground to its height (2, 4, 6, 20, 30 m) standing at the place",
        "direct_path": "a path of the band from a launch point that passes through the asset's segment after staying at or "
                       "above the terrain at every 5 m station before it",
        "critical_height_m": "per place and band: the height above the place's ground of the lowest direct path into it; an "
                             "asset of height h has a direct path iff the critical height is <= h. In this file: a number; "
                             "null = no direct path at any height; 0 = the ground is struck, or the place is inside the "
                             "stand-off or the landing circle; 'unknown' = not assessed",
        "method": "exact envelope along each ray (no sampling of angle or speed): the lowest path that clears the stations "
                  "before a place leaves at the band's upper angle (proof in lunarsim/atc/ejecta.py), with exact corrections "
                  "for the two ends of the speed band",
        "terrain_error": "the terrain strictly between launch point and asset is lowered by 0.5 m; the asset's own ground and "
                         "the launch point are unchanged",
        "standoff": "a place closer than 8 m (horizontal, along the ray, away from the pad) to the last terrain point that a "
                    "direct path strikes is not counted as having no direct path; with 5 m stations: the first station "
                    "behind a struck station is not counted, the second is",
        "range_limit": "places within 3,000 m of the pad centre are mapped; a fixed site farther away is still evaluated at "
                       "its own distance and flagged beyond_range_limit",
        "grid": "20 m cells aligned with the terrain pack's 20 m layer; a cell has 'no direct path' for height h only if no "
                "ray sample inside it (5 m apart along rays, rays under 9 m apart) is reached from any touchdown point and "
                "none is inside the stand-off",
        "area_share": "cells within a distance of the pad centre (cell centres) with no direct path, divided by all such "
                      "cells, the landing circle included",
        "exposure_index": "share of the sampled paths launched towards the place (touchdown points x elevations of the band "
                          "every 0.1 degree x speeds every 10 m/s) that pass through the asset. A count over a grid, not a "
                          "probability; the state is not read from it",
        "watch_point": "a 20 m cell within 1,000 m of the pad centre, outside the landing circle, with no direct path for a "
                       "2 m observer in the band, whose centre has a straight sight line (Terrain.los_clearance_m > 0, Moon's "
                       "curvature included) from 2 m above it to the pad centre; reported for a target at the touchdown point "
                       "itself (0 m) and 4 m above it (the body of a lander)",
        "shelter_point": "a road sample (every 100 m on the route network) within the range limit, outside the landing "
                         "circle, with no direct path for a 2 m vehicle in the band",
        "radio_link": "lunarsim.atc.radio's rule with its defaults: at most 5,000 m from BASE and terrain clearance > 0 of the "
                      "straight ray from the 10 m mast at BASE to a 2.5 m rover antenna at the point; road samples are asked "
                      "of the mesh file itself, grid cells of the same arithmetic on the terrain",
        "haul_distance": "straight line from pad to BASE in this file (route distance is E61's)",
        "tolerances_of_the_checks": {"plane": "0 places", "wall": "one grid cell (reported against 5 m and against 20 m)",
                                     "bowl": "the ideal bowl's threshold inside Anderson et al.'s bracket 0.077 to 0.164; "
                                             "containment ratios within 0.002 of the launch cone",
                                     "lunext": "words and extent; NASA printed no number",
                                     "sampler": "0 places where the sampler finds a path and the envelope has none"},
    }


def PARAMETERS():
    R, A, S_ = "pre-registered", "adopted from a source", "assumed"
    return [
        {"name": "lunar gravity", "value": E.G_MOON, "unit": "m/s^2", "status": A,
         "source": "the repository's constant (lunarsim.atc G_MOON); Anderson, Saxena and Metzger 2026, p. 6"},
        {"name": "radius of the reference sphere", "value": E.R_MOON / 1000.0, "unit": "km", "status": A,
         "source": "lunarsim.terrain.MOON_RADIUS_M, the sphere of the terrain product"},
        {"name": "terrain", "value": "LOLA 5 m, PGDA product 78 (Barker et al. 2021)", "unit": None, "status": R, "source": "PREREG7 10.1"},
        {"name": "launch elevation bands", "value": [3, 6, 12, 20], "unit": "degrees, each from 0", "status": R,
         "source": "PREREG7 9; 0-3: Immer et al. 2011, Table 1; 0-6 and 0-12: NTRS 20260000624 p. 8-9; 0-20: Anderson et al. 2026 p. 6"},
        {"name": "speed band", "value": [10, 2380], "unit": "m/s", "status": R, "source": "PREREG7 9; Anderson et al. 2026 p. 6"},
        {"name": "named case", "value": "1 km/s at 3 degrees", "unit": None, "status": R, "source": "PREREG7 9; NTRS 20260000624 p. 5"},
        {"name": "asset heights", "value": [2, 4, 6, 20, 30], "unit": "m", "status": R,
         "source": "PREREG7 9 and 10.5 (2 and 4 m ours; 6, 20, 30 m from NASA records, research note 10)"},
        {"name": "landing circle radius", "value": 50, "unit": "m (100 m as the second value)", "status": R, "source": "PREREG7 9 and 10.3 (read as radii)"},
        {"name": "eroded radius", "value": 5, "unit": "m (0 and 20 m swept)", "status": R, "source": "PREREG7 10.2"},
        {"name": "start height", "value": 0, "unit": "m (0.9 m swept)", "status": R, "source": "PREREG7 10.2; 0.9 m is Anderson et al. 2026 p. 6"},
        {"name": "terrain error", "value": 0.5, "unit": "m, applied against shielding", "status": R, "source": "PREREG7 9; Barker et al. 2021 (0.30 to 0.50 m RMS)"},
        {"name": "stand-off", "value": 8, "unit": "m", "status": R, "source": "PREREG7 9 and 10.4; NTRS 20260000624 p. 8"},
        {"name": "range limit", "value": 3000, "unit": "m (1,000 to 5,000 m swept)", "status": R, "source": "PREREG7 9"},
        {"name": "object of the bowl check", "value": 1, "unit": "m", "status": R, "source": "PREREG7 10.10; Anderson et al. 2026 p. 2"},
        {"name": "watch point", "value": "2 m observer, within 1,000 m, 0-6 degrees", "unit": None, "status": R, "source": "PREREG7 9 (H23)"},
        {"name": "radio antennas", "value": {"mast_at_BASE_m": 10.0, "rover_m": 2.5, "reach_m": 5000.0, "margin_m": 0.0}, "unit": None,
         "status": A, "source": "PREREG7 10.8; lunarsim/atc/radio.py defaults (provisional there)"},
        {"name": "site heights by kind", "value": SITE_HEIGHT_M, "unit": "m", "status": S_, "source": "this file, design.fixed_sites"},
        {"name": "speed sweep", "value": {k: [v[0], v[1]] for k, v in SPEED_SWEEP.items()}, "unit": "m/s", "status": S_,
         "source": "PREREG7 section 2 asks for slower and faster bands; the ends are taken from research note 11, section 2.1: "
                   + "; ".join(f"{k}: {v[2]}" for k, v in SPEED_SWEEP.items())},
        {"name": "station spacing", "value": 5, "unit": "m", "status": S_, "source": "the terrain's own spacing"},
        {"name": "azimuths", "value": 2160, "unit": "per touchdown point (index: 720)", "status": S_, "source": "rays under half a cell apart at the range limit"},
        {"name": "touchdown points", "value": {"baseline": 61, "candidates": 19, "sites": 331, "road samples": 127}, "unit": None, "status": S_,
         "source": "centre plus rings; checks.convergence"},
        {"name": "map cell", "value": 20, "unit": "m", "status": S_, "source": "the terrain pack's coarse layer"},
        {"name": "exposure-index grid", "value": {"elevation_step_deg": 0.1, "speed_step_m_s": 10}, "unit": None, "status": A,
         "source": "Anderson et al. 2026 p. 6 (their grid)"},
    ]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["checks", "baseline", "sweeps", "convergence", "lunext", "candidates", "table"])
    ap.add_argument("--pad", default="PAD_A")
    ap.add_argument("--within", type=float, default=None, help="candidates: only pads within this distance of BASE")
    ap.add_argument("--no-maps", action="store_true", help="candidates: the fixed sites only, no area map")
    ap.add_argument("--max-seconds", type=float, default=500.0)
    a = ap.parse_args()
    import faulthandler
    faulthandler.dump_traceback_later(a.max_seconds + 120, exit=True)
    os.makedirs(CACHE, exist_ok=True)
    if a.cmd != "table":
        need_memory("the step")
    ck = Clock(a.max_seconds)
    if a.cmd == "checks":
        cmd_checks(ck)
    elif a.cmd == "baseline":
        cmd_baseline(a.pad, ck)
    elif a.cmd == "sweeps":
        cmd_sweeps(a.pad, ck)
    elif a.cmd == "convergence":
        cmd_convergence(ck)
    elif a.cmd == "lunext":
        cmd_lunext(ck)
    elif a.cmd == "candidates":
        cmd_candidates(ck, a.within, maps=not a.no_maps)
    else:
        cmd_table()
