"""B-126: E61, pad siting on the Connecting Ridge (PREREG7 sections 3, 4, 9 and 10; H17, H18).

    python tools/moonbase/run_e61.py routes  [--max-seconds 480]   route distance of every candidate pad of E60 to BASE
    python tools/moonbase/run_e61.py pads                          the engine's own pad sets: route and state per site
    python tools/moonbase/run_e61.py berm    [--max-seconds 480]   the berm height each fixed asset needs (resumable)
    python tools/moonbase/run_e61.py engine  [--max-seconds 480]   MB-2 on the engine's five pad distances, 30 seeds
    python tools/moonbase/run_e61.py table                         results/E61_pad_siting.json
Stages are cached in .cache/moonbase/e61/ and in results/E61_runs.csv; every stage can be run again.

What E60 left for E61 (LEAD, 5 Dec 2026, "EJECTA FINAL"): H17 comes out "partly" (one candidate, C+03-08, in the 0-3
degree band only), so by its registered rule H18 is NOT TESTABLE. E61 then gives what the registration asks for
that case and what it asks in every case:

Routes    Haul distance is route distance, as the engine drives it (PREREG7 10.6): the route the expert planner
          (lunarsim.rover.expert.plan, the planner behind data/driving/routes-v1.json) finds from the pad to BASE,
          for each of the engine's five lighting cases (sun azimuth 0, 90, 180, 270 degrees, night). The table
          gives the mean over the five and the shortest and longest; the straight line is beside it. H17 is read
          again with route distance.
Siting    For every candidate of E60 (296 posts of a 100 m grid within 3,000 m of BASE that pass the pad slope
          test): route distance, the state of every fixed site per band (from E60's critical heights: an asset of
          height h has a direct path iff the critical height is <= h; null = no direct path at any height), and
          the largest exposure index among the fixed sites (E60's count over a grid; the state is never read from
          it). Two readings of "every fixed asset", as E60: every site with a 6 m asset; every site with its own
          height. Counts of candidates with no direct path at any site by route-distance band; the nearest ones;
          the Pareto front of route distance against the largest exposure index (0-6 degrees, 6 m asset).
Used up   A lander left in place takes its pad out of the candidate set (PREREG7 10.9; reported, not tested):
          the route distance of the k-th nearest candidate that meets the condition, k = the landers that stay
          (every lander but the crewed ones, which leave) in one year of each pack and in the three years together.
Berm      For each fixed asset and band: the height of a berm at the pad edge that leaves the asset with no direct
          path. OUR GEOMETRY (assumed, fixed here before any berm number was computed): a ring wall around the pad
          whose inner face stands 8 m outside the landing circle (NASA's distance from a berm face to a medium
          lander, NTRS 20260000624 p. 8, the same 8 m as the registered stand-off), 5 m thick (one station of the
          terrain), with vertical faces, standing on the terrain as it is. Its top is treated as terrain: the
          registered 0.5 m terrain error lowers it like every obstacle, and the 8 m stand-off behind it applies.
          The berm is added to the 5 m terrain and E60's own routine (lunarsim.atc.ejecta.point_states, 331
          touchdown points) is asked again for heights 0, 0.25, ... 20 m and then every metre to 120 m; the height
          a 2, 4, 6, 20 or 30 m asset needs is the lowest from which its critical height stays above it. Beside
          the registered 50 m landing circle: a 100 m circle (E60's second value) and a landing at the pad centre
          (circle 0 m), which is what a berm 8 m from a lander means in NASA's layout.
Engine    A DESCRIPTION, not a test of H18 (H18 is not testable). The engine has route tables for pads at five
          distances from BASE (data/terrain/connecting_ridge/sites.json "pads": 0.5, 1, 2, 3 and 5 km). MB-2 is run
          on each with the marketplace rule of E63, 30 seeds, paired by seed against the 1 km pads: mean delay of
          urgent cargo (censored, as E63), kilometres and energy. The landings and the landed cargo of a seed are
          the same in every set; which landing fails is not (the landing model draws from the run's own random
          stream, and a failed landing loses its cargo), so a second pairing keeps the seeds without a failed
          landing in either run. The candidate C+03-08 (854 m straight, between the 0.5 km and the 1 km sets) has
          no route table, so the engine cannot drive to it: where its effect lies between those two sets is not
          measured.
"""
from __future__ import annotations

import argparse
import faulthandler
import json
import math
import os
import sys
import time
import warnings
from typing import Any, Dict, List, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "tools", "atc"))

import numpy as np  # noqa: E402

RESULTS = os.path.join(ROOT, "results")
E60 = os.path.join(RESULTS, "E60_ejecta_shadow.json")
OUT = os.path.join(RESULTS, "E61_pad_siting.json")
CACHE = os.path.join(ROOT, ".cache", "moonbase", "e61")
TERRAIN = "connecting_ridge"
LIGHTS = ("0", "90", "180", "270", "night")
STANDOFFS = ("0.5", "1", "2", "3", "5")
BASELINE = "1"
SEEDS = tuple(range(1, 31))
BERM_FACE_BEYOND_CIRCLE_M = 8.0          # ASSUMED: NASA's berm face to lander distance (NTRS 20260000624 p. 8)
BERM_THICK_M = 5.0                       # ASSUMED: one station of the 5 m terrain
BERM_HEIGHTS = tuple([round(0.25 * k, 2) for k in range(0, 81)] + [float(h) for h in range(21, 121)])
CIRCLES = (50.0, 100.0, 0.0)             # the registered landing circle first
NASA_BERMS = {"2.5": "the berm of NASA's Lunar Innovation Park layout (NTRS 20260000624, 20260000627; PLAN-phase7 "
                     "section 9: pads about 20 m apart behind 2.5 m berms in pits 0.8 m deep)",
              "3.3": "the same berm seen from the floor of its 0.8 m pit (2.5 + 0.8 m; our reading, assumed)",
              "6.1": "NASA's berm for extended solar arrays (PREREG7 10.5, research note 10)"}
ROUTE_BANDS_M = (500.0, 1000.0, 1500.0, 2000.0, 3000.0)
RINGS_SITES = 10                         # 331 touchdown points, as E60 used for the fixed sites
N_BOOT = 20000
BOOT_SEED = 20261205


def free_gb() -> float:
    import run_e63 as E3
    return E3.free_gb()


def peak_mb() -> float:
    from b123_ll_engine import peak_mb as p
    return p()


def _load(name: str) -> Optional[Dict[str, Any]]:
    p = os.path.join(CACHE, name)
    if not os.path.isfile(p):
        return None
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def _save(name: str, d: Dict[str, Any]) -> None:
    os.makedirs(CACHE, exist_ok=True)
    tmp = os.path.join(CACHE, name + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f)
    os.replace(tmp, os.path.join(CACHE, name))


def e60() -> Dict[str, Any]:
    with open(E60, encoding="utf-8") as f:
        d = json.load(f)
    if not d.get("complete"):
        raise SystemExit("results/E60_ejecta_shadow.json is not complete")
    return d


_T: Dict[str, Any] = {}


def terrain():
    if not _T:
        from lunarsim.terrain import Terrain
        t = Terrain(TERRAIN, os.path.join(ROOT, "data", "terrain"))
        sd = t.sites()
        _T.update(t=t, base=tuple(sd["base_xy_m"]), sites={s["id"]: tuple(s["xy_m"]) for s in sd["sites"]},
                  pads={k: {p: tuple(xy) for p, xy in v.items()} for k, v in sd["pads"].items()})
    return _T


def _sun(key: str):
    from lunarsim.rover import physics as R
    return R.NIGHT if key == "night" else float(key)


def route_m(a, b, light: str) -> Optional[float]:
    """Length of the expert planner's route from a to b under one lighting case; None if it finds none."""
    from lunarsim.rover.expert import plan
    poly = plan(terrain()["t"], a, b, _sun(light))
    return None if poly is None else float(np.hypot(*np.diff(poly, axis=0).T).sum())


def route_summary(by_light: Dict[str, Optional[float]]) -> Dict[str, Any]:
    v = [x for x in by_light.values() if x is not None]
    if len(v) < len(by_light):
        return {"mean_m": None, "min_m": None, "max_m": None, "by_light_m": by_light}
    return {"mean_m": round(float(np.mean(v)), 1), "min_m": round(min(v), 1), "max_m": round(max(v), 1),
            "by_light_m": {k: round(x, 1) for k, x in by_light.items()}}


# ------------------------------------------------------------------------------------------------------- stages
def cmd_routes(max_s: float) -> bool:
    t0 = time.time()
    d = e60()["candidates"]
    ids = [r[0] for r in d["rows"]]
    xy = {r[0]: (r[1], r[2]) for r in d["rows"]}
    got = _load("routes.json") or {"routes": {}}
    base = terrain()["base"]
    n_new = 0
    for cid in ids:
        if cid in got["routes"]:
            continue
        if time.time() - t0 > max_s - 20:
            _save("routes.json", got)
            print(f"routes: time limit, {len(got['routes'])} of {len(ids)} done; run again")
            return False
        got["routes"][cid] = {k: route_m(xy[cid], base, k) for k in LIGHTS}
        n_new += 1
        if n_new % 40 == 0:
            _save("routes.json", got)
    got["seconds"] = round(got.get("seconds", 0.0) + time.time() - t0, 1)
    got["peak_mb"] = max(got.get("peak_mb", 0.0), peak_mb())
    _save("routes.json", got)
    print(f"routes: {len(got['routes'])} of {len(ids)} candidates ({n_new} new), {time.time() - t0:.0f} s, peak {peak_mb()} MB")
    return True


def site_states(pad_xy, circle_m: float = 50.0, terr=None) -> Dict[str, Any]:
    """E60's routine at the fixed sites for one pad: critical heights per band and site (None = no direct path at any
    height; 'unknown' = a ray leaves the tile)."""
    from lunarsim.atc import ejecta as EJ
    T = terrain()
    p = EJ.Params().with_(circle_radius_m=float(circle_m))
    ps = EJ.point_states(T["t"] if terr is None else terr, pad_xy, [T["sites"][s] for s in T["sites"]], p,
                         rings=RINGS_SITES if circle_m > 0 else 0)
    return {"bands": [EJ.band_key(b) for b in p.bands_deg], "sites": list(T["sites"]), "hcrit": ps["hcrit"]}


def _js(h: float):
    return "unknown" if h != h else (None if math.isinf(h) else round(float(h), 3))


def cmd_pads() -> bool:
    T = terrain()
    out = {}
    with open(os.path.join(ROOT, "data", "driving", "driving-v1.json"), encoding="utf-8") as f:
        legs = json.load(f)["legs"]
    for key in STANDOFFS:
        out[key] = {}
        for pid, xy in T["pads"][key].items():
            st = site_states(xy)
            tab = (legs.get(f"{pid}@{key}->BASE") or {}).get("route") or {}
            out[key][pid] = {"xy_m": list(xy), "straight_m": round(math.hypot(xy[0] - T["base"][0], xy[1] - T["base"][1]), 1),
                             "route": route_summary({k: route_m(xy, T["base"], k) for k in LIGHTS}),
                             "driving_table_route_m": {k: tab[k]["length_m"] for k in LIGHTS if k in tab},
                             "dist_site_m": [round(math.hypot(xy[0] - T["sites"][s][0], xy[1] - T["sites"][s][1]), 1)
                                             for s in st["sites"]],
                             "critical_height_m": [[_js(h) for h in row] for row in st["hcrit"]]}
    c0308 = next(r for r in e60()["candidates"]["rows"] if r[0] == "C+03-08")
    _save("pads.json", {"sets": out, "bands": st["bands"], "sites": st["sites"], "peak_mb": peak_mb(),
                        "C+03-08_xy_m": [c0308[1], c0308[2]]})
    print(f"pads: {len(out)} sets, peak {peak_mb()} MB")
    return True


class BermTerrain:
    """The terrain with a ring wall added around a pad: inner face at r_in, r_in + thick the outer face."""

    def __init__(self, t, centre, r_in: float, thick: float, height: float):
        self.t, self.c, self.r_in, self.thick, self.h = t, centre, float(r_in), float(thick), float(height)
        self.size_m = t.size_m

    def height(self, x, y):
        x, y = np.asarray(x, dtype=np.float64), np.asarray(y, dtype=np.float64)
        r = np.hypot(x - self.c[0], y - self.c[1])
        return self.t.height(x, y) + np.where((r >= self.r_in) & (r <= self.r_in + self.thick), self.h, 0.0)


def needed_height(hs: List[float], hc: np.ndarray, asset_m: float) -> Optional[float]:
    """hs: berm heights tried (increasing); hc: the asset's critical height at each (nan unknown). The lowest berm
    from which the critical height stays above the asset; None if the highest berm tried does not do it."""
    ok = np.array([(c == c) and c > asset_m for c in hc])
    if not ok[-1]:
        return None
    bad = np.nonzero(~ok)[0]
    return float(hs[0] if len(bad) == 0 else hs[bad[-1] + 1])


def berm_scan(pad_xy, circle_m: float, t0: float, max_s: float, part: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Critical heights of the fixed sites behind berms of rising height, until no path arrives anywhere."""
    T = terrain()
    part = part or {"heights": [], "hcrit": [], "done": False}
    r_in = circle_m + BERM_FACE_BEYOND_CIRCLE_M          # 8 m from the nearest touchdown point; the eroded rim is 3 m short of it
    for h in BERM_HEIGHTS[len(part["heights"]):]:
        if time.time() - t0 > max_s - 10:
            return part
        st = site_states(pad_xy, circle_m, BermTerrain(T["t"], pad_xy, r_in, BERM_THICK_M, h))
        part["heights"].append(h)
        part["hcrit"].append([[_js(x) for x in row] for row in st["hcrit"]])
        part["bands"], part["sites"], part["face_m"] = st["bands"], st["sites"], r_in
        if np.isinf(st["hcrit"]).all():
            break
    part["done"] = True
    return part


def cmd_berm(max_s: float) -> bool:
    t0 = time.time()
    T = terrain()
    c0308 = next(r for r in e60()["candidates"]["rows"] if r[0] == "C+03-08")
    jobs = [(f"{BASELINE}:{pid}", xy, c) for c in CIRCLES for pid, xy in T["pads"][BASELINE].items()]
    jobs += [(f"0.5:{pid}", xy, 50.0) for pid, xy in T["pads"]["0.5"].items()]
    jobs += [("C+03-08", (c0308[1], c0308[2]), 50.0)]
    got = _load("berm.json") or {"scans": {}}
    for name, xy, circle in jobs:
        key = f"{name};circle={circle:g}"
        part = got["scans"].get(key)
        if part and part.get("done") and "nasa" in part:
            continue
        part = berm_scan(xy, circle, t0, max_s, part)
        part["pad_xy_m"], part["circle_m"] = list(xy), circle
        if part["done"] and "nasa" not in part:
            part["nasa"] = {h: [[_js(x) for x in row] for row in
                                site_states(xy, circle, BermTerrain(T["t"], xy, part["face_m"], BERM_THICK_M, float(h)))["hcrit"]]
                            for h in NASA_BERMS}
        got["scans"][key] = part
        got["peak_mb"] = max(got.get("peak_mb", 0.0), peak_mb())
        _save("berm.json", got)
        if not part["done"]:
            print(f"berm: time limit inside {key} ({len(part['heights'])} heights); run again")
            return False
        print(f"  berm {key}: {len(part['heights'])} heights, up to {part['heights'][-1]} m", flush=True)
    print(f"berm: {len(jobs)} scans done, {time.time() - t0:.0f} s, peak {peak_mb()} MB")
    return True


def cmd_engine(max_s: float) -> bool:
    import build_pack as B
    import rules as R
    import run_e63 as E3
    from lunarsim import Simulation
    t0 = time.time()
    d = E3.load_runs("E61")
    done = set(zip(d["cell"].astype(str), d["seed"])) if len(d) else set()
    base = B.build(2)[0]
    n_new = 0
    for key in STANDOFFS:
        sc = base.with_(pad_standoff_km=key)
        for seed in SEEDS:
            cell = f"MB-2;pads={key}"
            if (cell, seed) in done:
                continue
            if time.time() - t0 > max_s - 30:
                print(f"engine: time limit after {n_new} new runs; run again")
                return False
            t1 = time.time()
            sim = Simulation(sc, R.RULES["marketplace"], seed=seed)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                s = sim.run()
            row = {"exp": "E61", "pack": "MB-2", "rule": "marketplace", "pads": key, "cell": cell, "seed": seed,
                   "vehicles": len(sim.vehicles), "landings": len(sim.landing_schedule)}
            row.update({k: s[k] for k in E3.KEEP if k in s and np.isscalar(s[k])})
            row.update(E3.outcomes(sim, s))
            row["run_s"] = round(time.time() - t1, 2)
            E3._append("E61", row)
            n_new += 1
    print(f"engine: {len(STANDOFFS)} pad sets x {len(SEEDS)} seeds done ({n_new} new), {time.time() - t0:.0f} s, peak {peak_mb()} MB")
    return True


# -------------------------------------------------------------------------------------------------------- table
def no_path(crit, h: float) -> Optional[bool]:
    """E60's rule: None (null) = no direct path at any height; a number: a direct path iff it is <= h."""
    if crit == "unknown":
        return None
    return True if crit is None else bool(crit > h)


def lander_counts() -> Dict[str, Dict[str, int]]:
    import build_pack as B
    out = {}
    for ph, pack in ((1, "MB-1"), (2, "MB-2"), (3, "MB-3")):
        L = B.build(ph)[0].mb["landers"]
        out[pack] = {"landings": sum(int(v["count"]) for v in L.values()),
                     "stay": sum(int(v["count"]) for k, v in L.items() if k != "CREW")}
    return out


def pareto(points: List[Dict[str, Any]], x: str, y: str) -> List[Dict[str, Any]]:
    """Points no other point beats on both x and y (smaller is better); ties on x keep the smaller y."""
    out, best = [], math.inf
    for p in sorted(points, key=lambda p: (p[x], p[y])):
        if p[y] < best:
            out.append(p)
            best = p[y]
    return out


def table() -> Dict[str, Any]:
    import run_e63 as E3
    E = e60()
    c = E["candidates"]
    bands, sites, heights = c["bands"], c["sites"], c["heights_m"]
    own = {s: v["own_height_m"] for s, v in E["design"]["fixed_sites"]["sites"].items()}
    routes, pads, berm = _load("routes.json"), _load("pads.json"), _load("berm.json")
    missing = [n for n, v in (("routes", routes), ("pads", pads), ("berm", berm)) if v is None]
    rows = []
    rl = float(next(p["value"] for p in E["parameters"] if p["name"] == "range limit"))
    for r in c["rows"]:
        cid = r[0]
        rt = route_summary((routes or {"routes": {}})["routes"].get(cid) or {k: None for k in LIGHTS})
        crit = c["critical_height_m"][cid]
        dist = c["dist_pad_m"][cid]
        st = {}
        for bi, b in enumerate(bands):
            six = [no_path(crit[bi][si], 6.0) for si in range(len(sites))]
            ownh = [no_path(crit[bi][si], own[s]) for si, s in enumerate(sites)]
            near = [si for si in range(len(sites)) if dist[si] <= rl]
            st[b] = {"sites_with_a_direct_path_6m": [s for s, v in zip(sites, six) if v is not True],
                     "every_site_6m": all(v is True for v in six),
                     "every_site_own_height": all(v is True for v in ownh),
                     "every_site_within_range_limit_6m": all(six[si] is True for si in near)}
        ix = c["exposure_index_max_over_sites"][cid]
        rows.append({"id": cid, "xy_m": [r[1], r[2]], "straight_m": r[3], "route_m": rt["mean_m"],
                     "route_min_m": rt["min_m"], "route_max_m": rt["max_m"], "slope_deg": r[4],
                     "exposure_index_max_6m": {b: ix[bi][heights.index(6.0)] for bi, b in enumerate(bands)},
                     "state": st})
    have = [r for r in rows if r["route_m"] is not None]

    def reading(key: str) -> Dict[str, Any]:
        out = {}
        for b in bands:
            ok = sorted((r for r in have if r["state"][b][key]), key=lambda r: r["route_m"])
            edges = [0.0] + list(ROUTE_BANDS_M) + [math.inf]
            out[b] = {"candidates": len(ok),
                      "by_route_band": {(f"up to {hi:,.0f} m" if lo == 0 else f"over {lo:,.0f} m" if math.isinf(hi)
                                         else f"{lo:,.0f} to {hi:,.0f} m"): sum(lo < r["route_m"] <= hi for r in ok)
                                        for lo, hi in zip(edges[:-1], edges[1:])},
                      "within_1000m_route_under_every_lighting": [r["id"] for r in ok if r["route_max_m"] <= 1000.0],
                      "within_1000m_route_mean": [r["id"] for r in ok if r["route_m"] <= 1000.0],
                      "nearest": [{"id": r["id"], "route_m": r["route_m"], "straight_m": r["straight_m"]} for r in ok[:5]]}
        return out
    readings = {"6 m at every site": reading("every_site_6m"), "own height at every site": reading("every_site_own_height"),
                "6 m at every site within the range limit": reading("every_site_within_range_limit_6m")}

    def h17(rd) -> str:
        if rd["0-6"]["within_1000m_route_mean"]:
            return "supported"
        return "partly" if rd["0-3"]["within_1000m_route_mean"] else "not supported"
    verdicts = {k: h17(v) for k, v in readings.items()}
    front = {b: [{"id": p["id"], "route_m": p["route_m"], "exposure_index": p["ix"], "straight_m": p["straight_m"]}
                 for p in pareto([{"id": r["id"], "route_m": r["route_m"], "straight_m": r["straight_m"],
                                   "ix": r["exposure_index_max_6m"][b]} for r in have], "route_m", "ix")] for b in bands}
    # the planner here against the lengths stored with the engine's driving table
    gaps = [abs(v["route"]["by_light_m"][k] - x) for st_ in ((pads or {}).get("sets") or {}).values() for v in st_.values()
            for k, x in (v.get("driving_table_route_m") or {}).items()]
    route_check = {"what": "route lengths planned here for the engine's ten pads against route.length_m of "
                           "data/driving/driving-v1.json (the table the engine draws its drive times from), per lighting",
                   "compared": len(gaps), "largest_difference_m": round(max(gaps), 2) if gaps else None,
                   "equal_within_0.1_m": bool(gaps) and max(gaps) <= 0.1}
    # pads used up
    lc = lander_counts()
    ks = sorted({1, 2, 5} | {v["stay"] for v in lc.values()} | {sum(v["stay"] for v in lc.values())})
    used = {"landers": lc, "what": "route distance (m) of the k-th nearest candidate with no direct path at any site (6 m "
            "asset); k = landers that stay in place. null: fewer than k such candidates among the 296",
            "k": ks, "by_band": {}}
    for b in bands:
        ok = sorted(r["route_m"] for r in have if r["state"][b]["every_site_6m"])
        used["by_band"][b] = [ok[k - 1] if k <= len(ok) else None for k in ks]
    alln = sorted(r["route_m"] for r in have)
    used["any_candidate"] = [alln[k - 1] if k <= len(alln) else None for k in ks]
    # berm
    berm_out = {}
    for key, sc in ((berm or {}).get("scans") or {}).items():
        if not sc.get("done"):
            missing.append(f"berm {key}")
            continue
        hs = sc["heights"]
        H = np.array([[[np.nan if x == "unknown" else (np.inf if x is None else x) for x in row] for row in h] for h in sc["hcrit"]])
        need = {}
        for bi, b in enumerate(sc["bands"]):
            need[b] = {}
            for si, s in enumerate(sc["sites"]):
                need[b][s] = {"own_height_m": own[s],
                              "berm_m": {f"{h:g}": needed_height(hs, H[:, bi, si], h) for h in (2.0, 4.0, 6.0, 20.0, 30.0)},
                              "berm_m_own_height": needed_height(hs, H[:, bi, si], own[s]),
                              "without_berm_critical_height_m": _js(H[0, bi, si]),
                              "monotone": bool(np.all(np.diff(np.nan_to_num(H[:, bi, si], nan=-1.0, posinf=1e9)) >= -1e-9))}
            vals = [need[b][s]["berm_m_own_height"] for s in sc["sites"]]
            six = [need[b][s]["berm_m"]["6"] for s in sc["sites"]]
            need[b]["every_site_own_height_berm_m"] = None if any(v is None for v in vals) else max(vals)
            need[b]["every_site_6m_berm_m"] = None if any(v is None for v in six) else max(six)
        nasa = {}
        for h, rows_h in (sc.get("nasa") or {}).items():
            nasa[h] = {}
            for bi, b in enumerate(sc["bands"]):
                st = [no_path(rows_h[bi][si], own[s]) for si, s in enumerate(sc["sites"])]
                st6 = [no_path(rows_h[bi][si], 6.0) for si in range(len(sc["sites"]))]
                nasa[h][b] = {"sites_with_a_direct_path_own_height": [s for s, v in zip(sc["sites"], st) if v is not True],
                              "sites_with_a_direct_path_6m": [s for s, v in zip(sc["sites"], st6) if v is not True]}
        if "nasa" not in sc:
            missing.append(f"berm {key}: NASA's heights")
        berm_out[key] = {"pad_xy_m": sc["pad_xy_m"], "landing_circle_m": sc["circle_m"], "inner_face_from_centre_m": sc["face_m"],
                         "heights_tried": len(hs), "highest_tried_m": hs[-1], "need": need, "with_nasa_berms": nasa}
    tan = lambda deg: math.tan(math.radians(deg))  # noqa: E731
    te = float(next(p["value"] for p in E["parameters"] if p["name"] == "terrain error"))
    flat = {"what": "flat ground, for comparison only: a path that leaves the far rim of the landing circle at the top "
                    "of the band must be stopped, so the wall is (2 x circle radius + face distance beyond the circle) "
                    "x tan(band) + terrain error high; read the other way, the landing circle a wall of a given "
                    "height serves. The scans above are on the real terrain and differ from this where the ground "
                    "slopes; with a landing at the pad centre the wall is met at the first 5 m station (5 m from the "
                    "eroded rim), so the rule there is 5 m x tan(band) + terrain error",
            "wall_m": {f"{c:g}": {b: round(((2 * c + BERM_FACE_BEYOND_CIRCLE_M) if c > 0 else 5.0) * tan(float(b.split("-")[1])) + te, 2)
                                 for b in bands} for c in CIRCLES},
            "largest_landing_circle_radius_m": {h: {b: round(max(0.0, ((float(h) - te) / tan(float(b.split("-")[1]))
                                                                        - BERM_FACE_BEYOND_CIRCLE_M) / 2.0), 1) for b in bands}
                                                for h in NASA_BERMS}}
    # engine description
    d = E3.load_runs("E61")
    eng = {"complete": False}
    if len(d):
        rng = np.random.default_rng(BOOT_SEED)
        metrics = ("urgent_delay_cens_h", "urgent_within24", "urgent_items", "km_total", "km_empty", "energy_kwh",
                   "cost_per_kg_usd", "delivered_kg", "lost_kg", "jobs")
        piv = lambda col: d.pivot(index="seed", columns="pads", values=col).round(6)  # noqa: E731
        base = d[d["pads"].astype(float) == float(BASELINE)]             # the CSV reader gives the pad set as a number
        PAIRED = ("urgent_delay_cens_h", "km_total", "energy_kwh")
        ok_base = set(base.loc[base["failed_landings"] == 0, "seed"])
        clean = lambda g: ok_base & set(g.loc[g["failed_landings"] == 0, "seed"])  # noqa: E731
        cells = []
        for key in STANDOFFS:
            g = d[d["pads"].astype(float) == float(key)]
            if len(g) < len(SEEDS):
                missing.append(f"engine pads {key}")
                continue
            rt = [pads["sets"][key][p]["route"]["mean_m"] for p in pads["sets"][key]] if pads else []
            cells.append({"pads_km": key, "route_to_base_m": rt, "n": int(len(g)),
                          **{m: E3.boot_mean(g[m].to_numpy(float), rng) for m in metrics if m in g},
                          "minus_1km_pads": {m: E3.paired(g, base, m, rng) for m in PAIRED} if key != BASELINE else None,
                          "minus_1km_pads_seeds_without_a_failed_landing_in_either":
                              {m: E3.paired(g[g["seed"].isin(clean(g))], base[base["seed"].isin(clean(g))], m, rng)
                               for m in PAIRED} if key != BASELINE else None})
        eng = {"complete": len(cells) == len(STANDOFFS), "pack": "MB-2", "rule": "marketplace (E63's)", "seeds": len(SEEDS),
               "statistics": f"paired by seed; percentile bootstrap, {N_BOOT} resamples, generator seed {BOOT_SEED}; 95 %",
               "same_demand": {"seeds_where_the_landed_kg_differs_between_pad_sets": int((piv("landed_kg").nunique(axis=1) > 1).sum()),
                               "seeds_where_the_lost_kg_differs": int((piv("lost_kg").nunique(axis=1) > 1).sum()),
                               "seeds_where_the_number_of_urgent_items_differs": int((piv("urgent_items").nunique(axis=1) > 1).sum()),
                               "note": "the landings and the landed cargo of a seed are the same in every pad set; "
                                       "which landing fails (the landing model draws each landing from its "
                                       "episodes with the run's own random stream, and a failed landing loses its "
                                       "cargo) and the return items the engine creates as deliveries complete depend "
                                       "on the run; E63's urgent set (kept here unchanged) leaves lost items out and "
                                       "counts urgent return items. The second pairing keeps only the seeds in which "
                                       "neither run had a failed landing",
                               "seeds_with_a_failed_landing": {k: int((d[d["pads"].astype(float) == float(k)]["failed_landings"] > 0).sum())
                                                               for k in STANDOFFS}},
               "the_1km_cell_is": "E63's MB-2 marketplace cell, run again (the same 30 rows)",
               "cells": cells}
    else:
        missing.append("engine")
    doc = __doc__
    para = lambda a, b: (a + doc.split("\n" + a, 1)[1].split("\n" + b, 1)[0]).strip() if b else (a + doc.split("\n" + a, 1)[1]).strip()  # noqa: E731
    return {
        "experiment": "E61", "task": "B-126", "title": "Pad siting on the Connecting Ridge: haul distance against direct paths",
        "made": time.strftime("%Y-%m-%d %H:%M:%S"), "complete": not missing, "missing": missing,
        "state_wording": E["state_wording"], "not_modelled": E["not_modelled"], "prior_work": E["prior_work"],
        "from": {"E60": {"file": "results/E60_ejecta_shadow.json", "made": E["made"], "code": E["code"]}},
        "code": E3._code() | {"run_e61.py": _sha(os.path.join(HERE, "run_e61.py"))},
        "definitions": {"routes": para("Routes ", "Siting "), "siting": para("Siting ", "Used up "),
                        "used_up": para("Used up ", "Berm "), "berm": para("Berm ", "Engine "), "engine": para("Engine ", None),
                        "dated": "5 December 2026: the berm geometry and the engine description were fixed in "
                                 "tools/moonbase/run_e61.py before any engine run of E61 and after one timing probe "
                                 "of the berm at PAD_A (inner face at 55 m, heights 0 to 14 m in steps of 2 m), which "
                                 "showed that a face at the eroded rim puts the nearest launch point on the wall; no "
                                 "other berm number existed"},
        "hypotheses": {
            "H17": {"registered": E["hypotheses"]["H17"]["registered"],
                    "read_with": "route distance (mean of the five lighting cases); the candidates that count are "
                                 "within 1,000 m by route", "registered_rule_gives": verdicts,
                    "readings": {k: {b: {"within_1000m_route_mean": v[b]["within_1000m_route_mean"],
                                         "within_1000m_route_under_every_lighting": v[b]["within_1000m_route_under_every_lighting"]}
                                     for b in bands} for k, v in readings.items()}},
            "H18": {"registered": "In MB-2, pads at the nearest sites that meet H17's condition give a mean delay of "
                                  "urgent cargo at least 15 % below pads at 1,000 m, paired by seed, interval below 0. "
                                  "Not testable if H17 is not supported at 0-6 degrees.",
                    "registered_rule_gives": "not testable" if all(v != "supported" for v in verdicts.values()) else "testable",
                    "instead": "the berm heights (berm) and the engine description (engine_description)"}},
        "checks": {"routes": route_check,
                   "berm_scans_monotone": all(v["monotone"] for sc_ in berm_out.values() for b in sc_["need"].values()
                                              for v in b.values() if isinstance(v, dict))},
        "candidates": {"count": len(rows), "with_route": len(have), "bands": bands, "sites": sites, "rows": rows},
        "counts": readings, "pareto_front_route_against_exposure_index_6m": front, "pads_used_up": used,
        "engine_pad_sets": pads, "berm": {"geometry": {"inner_face_beyond_landing_circle_m": BERM_FACE_BEYOND_CIRCLE_M,
                                                       "thickness_m": BERM_THICK_M, "status": "assumed (ours)",
                                                       "stations": "the routine samples a path every 5 m from the eroded "
                                                                   "rim, so the wall acts at the station that falls on "
                                                                   "it: up to 5 m beyond its inner face",
                                                       "height_steps_m": "0.25 m up to 20 m, then 1 m"},
                                          "nasa_berm_heights": NASA_BERMS, "flat_ground_rule": flat, "scans": berm_out},
        "engine_description": eng,
    }


def _sha(path: str) -> str:
    import hashlib
    with open(path, "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()[:12]


def cmd_table() -> bool:
    out = table()
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(f"{os.path.relpath(OUT, ROOT)}: complete {out['complete']}, missing {out['missing']}; "
          f"H17 {out['hypotheses']['H17']['registered_rule_gives']}; H18 {out['hypotheses']['H18']['registered_rule_gives']}")
    return True


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["routes", "pads", "berm", "engine", "table"])
    ap.add_argument("--max-seconds", type=float, default=480.0)
    ap.add_argument("--floor-gb", type=float, default=0.8)
    a = ap.parse_args(argv)
    faulthandler.dump_traceback_later(a.max_seconds + 60.0, exit=True)
    if a.cmd != "table" and free_gb() < a.floor_gb:
        print(f"not started: {free_gb():.2f} GB free, the floor is {a.floor_gb} GB")
        return 2
    ok = {"routes": lambda: cmd_routes(a.max_seconds), "pads": cmd_pads, "berm": lambda: cmd_berm(a.max_seconds),
          "engine": lambda: cmd_engine(a.max_seconds), "table": cmd_table}[a.cmd]()
    return 0 if ok else 3


if __name__ == "__main__":
    sys.exit(main())
