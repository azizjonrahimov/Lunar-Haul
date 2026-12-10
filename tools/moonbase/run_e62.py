"""B-127: E62, landing and lift-off closures on the Moon Base pack: the terrain rule R5-T against the radius rule (H19).

    python tools/moonbase/run_e62.py places                 data/moonbase/closure_places-v1.json (about 1 min)
    python tools/moonbase/run_e62.py list
    python tools/moonbase/run_e62.py run [--max-seconds 480] [--cells 0-5] [--seeds 1-30]     results/E62_runs.csv
    python tools/moonbase/run_e62.py table                  results/E62_closures.json

The rule, the places and the counters are defined in tools/moonbase/closures.py (PREREG7 section 17, committed by
LEAD as 7fd62f4 before any run of this file). What this runner fixes:
Closing   T = rule R5 of Phases 5 and 6, experiments/phase5/run_phase5.py E43_PLUME (imported here, not typed):
          the engine has no default of its own and the Moon Base scenario files carry no closure block. Swept at
          0.5, 1 and 2 times it. Assumed: no source prints a closing time.
Stay      a crewed lander lifts off from its pad after the crew's stay: the midpoint of NASA's 6 to 7 days, read
          from MB-1 (first_crew, IGN1_s18); MB-2 and MB-3 carry no stay and use the same figure, assumed.
Cells     MB-1, MB-2, MB-3 x closing time x {terrain rule at 0-6 degrees; radius rule at 200, 1,000, 2,000 m}, all
          with lift-off windows; 30 seeds, the marketplace rule and the fleets of E63, paired by seed (the landings
          of a seed are the same in every cell). Descriptions at the baseline closing time: the terrain rule at
          0-3 and at 0-12 degrees, the terrain rule cut at 1,000 m from the pad (a place is closed iff it has a
          direct path and lies within 1,000 m), and the radius rule at 1,000 m without lift-off windows (the
          engine as it is).
Pairing   the landing times, landers and pads of a seed are the same in every cell. Whether a landing fails is
          drawn from the run's own random stream at the moment of touchdown, so two cells of one seed can lose
          different landers and then carry different cargo. Every paired difference is therefore given twice: on
          all 30 seeds (the registered reading) and on the seeds where both cells had the same failed landings and
          the same landed mass (a description).
H19       read in MB-1 at the baseline closing time, terrain against the 1,000 m radius: (a) the mean delay of
          urgent cargo is equal within +/-5 % (the 90 % interval of the ratio inside it); (b) road-hours closed are
          lower under the terrain rule (paired 95 % interval below 0); (c) vehicle-steps with a direct path are 0
          under both rules in every seed. All three for "supported"; each clause is reported.
Said in advance (PREREG7 section 17, first lines): from E60 and E61 every base site has a direct path from PAD_A
at 0-6 degrees, so the terrain rule was expected to close more than the 1,000 m radius, and clause (b) to fail.
"""
from __future__ import annotations

import argparse
import faulthandler
import gzip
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
sys.path.insert(0, os.path.join(ROOT, "experiments", "phase5"))

import numpy as np  # noqa: E402

import closures as C  # noqa: E402

RESULTS = os.path.join(ROOT, "results")
OUT = os.path.join(RESULTS, "E62_closures.json")
PLACES = os.path.join(ROOT, "data", "moonbase", "closure_places-v1.json")
TERRAIN = "connecting_ridge"
STANDOFF = "1"
RINGS = 6                                   # 127 touchdown points, as E60 used for road samples
WINDOW_MULT = (0.5, 1.0, 2.0)
RADII_M = (200, 1000, 2000)
PACKS = {"MB-1": 1, "MB-2": 2, "MB-3": 3}
SEEDS = tuple(range(1, 31))
TOST = 0.05


def closing_h() -> float:
    import run_phase5 as RP
    return float(RP.E43_PLUME["standdown_h"])


def stay_h() -> float:
    import build_pack as B
    d = B.build(1)[0].mb["values"]["first_crew"]["value"]["days"]
    return 24.0 * 0.5 * (float(d[0]) + float(d[1]))


_P: Dict[str, C.Places] = {}


def places() -> C.Places:
    if "p" not in _P:
        with open(PLACES, encoding="utf-8") as f:
            _P["p"] = C.Places(json.load(f))
    return _P["p"]


# ------------------------------------------------------------------------------------------------------- places
def build_places(standoff: str = STANDOFF, rings: int = RINGS) -> Dict[str, Any]:
    from lunarsim.atc import ejecta as EJ
    from lunarsim.terrain import Terrain
    t = Terrain(TERRAIN, os.path.join(ROOT, "data", "terrain"))
    sd = t.sites()
    sites = {s["id"]: tuple(s["xy_m"]) for s in sd["sites"]}
    pads = {k: tuple(v) for k, v in sd["pads"][standoff].items()}
    with gzip.open(os.path.join(ROOT, "data", "comms", TERRAIN, "earth_link-v1-samples.json.gz")) as f:
        S = json.loads(f.read())
    world = {**{s: s for s in sites}, **{f"{p}@{standoff}": p for p in pads}}      # name in the samples file -> world name
    ids: List[str] = []
    xy: List[List[float]] = []
    seen: Dict[int, str] = {}

    def place(i: int) -> str:
        if i not in seen:
            smp = S["samples"][i]
            seen[i] = world[smp["id"]] if smp.get("id") in world else f"s:{i}"
            ids.append(seen[i])
            xy.append([float(smp["xy_m"][0]), float(smp["xy_m"][1])])
        return seen[i]
    legs = {}
    for k, v in S["legs"].items():
        a, b = k.split("->")
        if a in world and b in world:
            legs[f"{world[a]}->{world[b]}"] = [place(i) for i in v]
    for name, pxy in {**sites, **pads}.items():                 # a site no leg touches still is a place
        if name not in ids:
            ids.append(name)
            xy.append([float(pxy[0]), float(pxy[1])])
    P = EJ.Params()
    bands = [EJ.band_key(b) for b in P.bands_deg]
    A = np.asarray(xy, dtype=np.float64)
    crit: Dict[str, Dict[str, list]] = {}
    for pad, pxy in pads.items():
        d = np.hypot(A[:, 0] - pxy[0], A[:, 1] - pxy[1])
        near = d <= P.range_limit_m
        ps = EJ.point_states(t, pxy, A[near], P, rings=rings)
        crit[pad] = {}
        for bi, b in enumerate(bands):
            col: list = ["far"] * len(ids)
            for j, i in enumerate(np.nonzero(near)[0]):
                h = float(ps["hcrit"][bi, j])
                col[i] = "unknown" if h != h else (None if math.isinf(h) else round(h, 3))
            crit[pad][b] = col
    doc = {"format": C.PLACES_FORMAT, "version": 1, "task": "B-127", "made_by": "tools/moonbase/run_e62.py places",
           "terrain": TERRAIN, "pad_standoff_km": standoff, "sample_spacing_m": 100.0,
           "note": "places a vehicle can be at (sites, pads, road samples every 100 m of the engine's road samples "
                   "file) and, from each pad, the critical height of each place by E60's routine "
                   "(lunarsim.atc.ejecta.point_states): a number = a direct path iff it is <= the asset's height; "
                   "null = no direct path at any height; 'unknown' = a ray leaves the tile; 'far' = beyond the "
                   "range limit, not assessed",
           "parameters": {"touchdown_points": 1 + 3 * rings * (rings + 1), "landing_circle_m": P.circle_radius_m,
                          "terrain_error_m": P.terrain_error_m, "standoff_m": P.standoff_m,
                          "range_limit_m": P.range_limit_m, "eroded_radius_m": P.eroded_radius_m,
                          "speed_band_m_s": [P.v_min, P.v_max], "source": "PREREG7 sections 9, 10 and 17; results/E60_ejecta_shadow.json"},
           "bands": bands, "pads": {k: list(v) for k, v in pads.items()}, "sites": list(sites),
           "place_ids": ids, "place_xy_m": xy, "legs": legs, "critical_height_m": crit}
    e60 = os.path.join(RESULTS, "E60_ejecta_shadow.json")
    if os.path.isfile(e60):                                     # E60 assessed the sites with 331 touchdown points
        with open(e60, encoding="utf-8") as f:
            E = json.load(f)
        pl = C.Places(doc)
        diff, n = [], 0
        for pad, b in E["baseline"].items():
            for sid, rec in b.get("fixed_sites", {}).items():
                ch = rec.get("critical_height_m")
                if not isinstance(ch, dict) or C.BAND not in ch or sid not in pl.xy or rec.get("beyond_range_limit"):
                    continue
                c = ch[C.BAND]
                e60_closed = c == "unknown" or (c is not None and c <= C.HEIGHT_M)
                far = doc["critical_height_m"][pad][C.BAND][ids.index(sid)] == "far"
                if far:
                    continue
                n += 1
                if e60_closed != pl.closed(pad, sid):
                    diff.append(f"{pad}:{sid}")
        doc["check_against_E60"] = {"what": "sites within the range limit: closed or open for a 2 m asset at 0-6 degrees "
                                            "here (127 touchdown points) against E60's baseline (331)",
                                    "compared": n, "different": diff}
    return doc


def cmd_places() -> bool:
    t0 = time.time()
    doc = build_places()
    os.makedirs(os.path.dirname(PLACES), exist_ok=True)
    with open(PLACES, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, separators=(",", ":"))
        f.write("\n")
    pl = C.Places(doc)
    for pad in pl.pads:
        print(pad, "closed sites (2 m, 0-6):", sorted(p for p in pl.closed_set(pad) if not p.startswith("s:")),
              "| road km closed:", round(pl.road_km(pl.closed_set(pad)), 1), "of", round(pl.road_km(pl.ids), 1),
              "| within 1,000 m:", round(pl.road_km(pl.within(pad, 1000.0)), 1))
    print(f"{os.path.relpath(PLACES, ROOT)}: {len(doc['place_ids'])} places, {len(doc['legs'])} legs, "
          f"{os.path.getsize(PLACES) / 1024:.0f} kB, check {doc.get('check_against_E60')}, {time.time() - t0:.0f} s")
    return True


# -------------------------------------------------------------------------------------------------------- cells
def cell_key(pack, rule, mult, band=C.BAND, radius_m=None, ascents=True, limit_m=None) -> str:
    return (f"{pack};rule={rule};" + (f"band={band}" if rule == "terrain" else f"R={radius_m}")
            + (f";limit={limit_m}" if limit_m else "") + f";T=x{mult:g}" + ("" if ascents else ";no_liftoffs"))


def cells() -> List[Dict[str, Any]]:
    out = []

    def add(pack, rule, mult, band=C.BAND, radius_m=None, ascents=True, test=True, limit_m=None):
        out.append({"exp": "E62", "pack": pack, "rule": rule, "band": band if rule == "terrain" else None,
                    "radius_m": radius_m, "limit_m": limit_m, "window_mult": mult, "ascents": ascents,
                    "registered": test, "key": cell_key(pack, rule, mult, band, radius_m, ascents, limit_m)})
    for pack in PACKS:
        for mult in WINDOW_MULT:
            add(pack, "terrain", mult)
            for r in RADII_M:
                add(pack, "radius", mult, radius_m=r)
    for pack in PACKS:                                           # descriptions
        add(pack, "terrain", 1.0, band="0-3", test=False)
        add(pack, "terrain", 1.0, band="0-12", test=False)
        add(pack, "terrain", 1.0, limit_m=1000, test=False)
        add(pack, "radius", 1.0, radius_m=1000, ascents=False, test=False)
    return out


def scenario(cell: Dict[str, Any]):
    import build_pack as B
    import run_phase5 as RP
    sc = B.build(PACKS[cell["pack"]])[0]
    T = closing_h() * float(cell["window_mult"])
    R_km = cell["radius_m"] / 1000.0 if cell["rule"] == "radius" else places().doc["parameters"]["range_limit_m"] / 1000.0
    return sc.with_(plume=dict(RP.E43_PLUME, keepout_km=R_km, standdown_h=T))


def simulate(cell: Dict[str, Any], seed: int):
    import rules as R
    sim = C.ClosureSim(scenario(cell), R.RULES["marketplace"], rule=cell["rule"], places=places(),
                       band=cell["band"] or C.BAND, ascents=cell["ascents"], stay_h=stay_h(),
                       limit_m=cell.get("limit_m"), seed=seed)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        s = sim.run()
    return sim, s


_E60_SITES: Dict[str, Any] = {}


def sites_e60() -> Dict[str, Dict[str, bool]]:
    """E60's own state of every fixed site per pad, for the second count (closures.SECOND_COUNT)."""
    if not _E60_SITES:
        with open(os.path.join(RESULTS, "E60_ejecta_shadow.json"), encoding="utf-8") as f:
            _E60_SITES.update(C.sites_by_e60(json.load(f)))
    return _E60_SITES


def run_one(cell: Dict[str, Any], seed: int) -> Dict[str, Any]:
    import run_e63 as E3
    t0 = time.time()
    sim, s = simulate(cell, seed)
    row = {"exp": "E62", "pack": cell["pack"], "rule": cell["rule"], "band": cell["band"] or "", "radius_m": cell["radius_m"] or 0,
           "limit_m": cell.get("limit_m") or 0,
           "window_mult": cell["window_mult"], "ascents": int(cell["ascents"]), "cell": cell["key"], "seed": seed,
           "closing_h": float(sim.plume.T), "vehicles": len(sim.vehicles), "landings": len(sim.landing_schedule)}
    row.update({k: s[k] for k in E3.KEEP if k in s and np.isscalar(s[k])})
    row.update(E3.outcomes(sim, s))
    row.update(C.measure(sim, sites_e60()))
    row["run_s"] = round(time.time() - t0, 2)
    return row


def cmd_run(cells_spec: Optional[str], seeds_spec: Optional[str], max_s: float) -> bool:
    import run_e63 as E3
    t0 = time.time()
    cs = cells()
    if cells_spec:
        a, _, b = cells_spec.partition("-")
        cs = cs[int(a): int(b or a) + 1]
    seeds = SEEDS
    if seeds_spec:
        a, _, b = seeds_spec.partition("-")
        seeds = tuple(range(int(a), int(b or a) + 1))
    d = E3.load_runs("E62")
    done = set(zip(d["cell"].astype(str), d["seed"])) if len(d) else set()
    n_new = 0
    for c in cs:
        for seed in seeds:
            if (c["key"], seed) in done:
                continue
            if time.time() - t0 > max_s - 30:
                print(f"run: time limit after {n_new} new runs; run again")
                return False
            E3._append("E62", run_one(c, seed))
            n_new += 1
    from b123_ll_engine import peak_mb
    print(f"run: {len(cs)} cells x {len(seeds)} seeds done ({n_new} new), {time.time() - t0:.0f} s, peak {peak_mb()} MB")
    return True


# -------------------------------------------------------------------------------------------------------- table
METRICS = ("urgent_delay_cens_h", "urgent_within24", "delivered_kg", "km_total", "windows", "liftoffs", "window_h",
           "road_km_h_closed", "sheltering_vehicle_h", "road_wait_h", "standdown_vehicle_h", "evacuations",
           "direct_path_steps", "direct_path_steps_job", "direct_path_steps_reposition", "direct_path_steps_idle",
           "direct_path_steps_on_road", "direct_path_vehicle_h", "direct_path_at_the_instant", "refused_repositions",
           "direct_path_steps_driving", "direct_path_steps_stood_in_the_dark", "direct_path_steps_stood_at_work",
           "direct_path_steps_stood_held", "direct_path_steps_stood_free", "direct_path_steps_at_the_pad_itself",
           "lead_h_mean", "refused_jobs", "not_evacuated_dark", "not_evacuated_too_late",
           "failed_landings", "landed_kg")
PAIRED = ("urgent_delay_cens_h", "road_km_h_closed", "sheltering_vehicle_h", "delivered_kg", "km_total",
          "direct_path_steps", "direct_path_vehicle_h")


def _para(a: str, b: Optional[str], doc: str) -> str:
    rest = doc.split("\n" + a, 1)[1]
    return (a + (rest.split("\n" + b, 1)[0] if b else rest)).strip()


SECOND_SEED_OFFSET = 19                     # the second count has its own generator, so no earlier interval moves


def second_count(by, cs, both, key) -> Dict[str, Any]:
    """B-139, PREREG7 section 19: the second count of vehicle-steps for every cell, a description. Computed after
    everything else and with its own bootstrap generator, so that every number the file had before stays as it was."""
    import run_e63 as E3
    S2 = C.S2
    out: Dict[str, Any] = {
        "what": C.SECOND_COUNT,
        "registered_in": "PREREG7 section 19 (committed 4a68631 on 5 December 2026, after the E62 results and before "
                         "this count was computed); a description: the registered count (c) and H19 stay as they are",
        "state_of_the_fixed_sites_by_E60": {pad: {"direct_path": sorted(s for s, v in d.items() if v),
                                                   "no_direct_path": sorted(s for s, v in d.items() if not v)}
                                            for pad, d in sites_e60().items()},
        "statistics": f"as the rest of the file, with a generator of its own (seed {E3.BOOT_SEED} + {SECOND_SEED_OFFSET})"}
    if not by or any(S2 not in g.columns for g in by.values()):
        out["status"] = "not computed: the stored runs do not carry the second count"
        return out
    gen = np.random.default_rng(E3.BOOT_SEED + SECOND_SEED_OFFSET)
    kinds = ("driving", "stood_in_the_dark", "stood_at_work", "stood_held", "stood_free")
    cells_out = []
    for c in cs:
        g = by.get(c["key"])
        if g is None:
            continue
        cells_out.append({
            "key": c["key"], "pack": c["pack"], "rule": c["rule"], "registered": c["registered"], "n": int(len(g)),
            "steps": E3.boot_mean(g[S2].to_numpy(float), gen),
            "by_what_the_vehicle_was_doing": {k: float(g[f"{S2}_{k}"].mean()) for k in kinds},
            "registered_count_mean": float(g["direct_path_steps"].mean()),
            "added": E3.boot_mean(g[S2 + "_added"].to_numpy(float), gen),
            "added_at_the_shelter": E3.boot_mean(g[S2 + "_added_at_the_shelter"].to_numpy(float), gen),
            "added_sent_there_by_the_rule_mean": float(g[S2 + "_added_sent_there_by_the_rule"].mean()),
            "removed_mean": float(g[S2 + "_removed"].mean()),
            "vehicle_h": E3.boot_mean(g["direct_path_vehicle_h_sites_by_E60"].to_numpy(float), gen),
            "seeds_with_a_step": int((g[S2] > 0).sum())})
    pairs = []
    M = (S2, "direct_path_vehicle_h_sites_by_E60")
    for pack in PACKS:
        for mult in WINDOW_MULT:
            a = by.get(key(pack, "terrain", mult))
            for r in RADII_M:
                b = by.get(key(pack, "radius", mult, r=r))
                if a is not None and b is not None:
                    pairs.append({"pack": pack, "window_mult": mult, "radius_m": r,
                                  "what": f"terrain rule (0-6) minus radius rule at {r:,} m", **both(a, b, M, gen)})
        rad = by.get(key(pack, "radius", 1.0, r=1000))
        base = by.get(key(pack, "terrain", 1.0))
        for band in ("0-3", "0-12"):
            g = by.get(key(pack, "terrain", 1.0, band=band))
            if g is not None and rad is not None:
                pairs.append({"pack": pack, "window_mult": 1.0, "radius_m": 1000, "description": True,
                              "what": f"terrain rule at {band} degrees minus radius rule at 1,000 m", **both(g, rad, M, gen)})
        g = by.get(key(pack, "terrain", 1.0, limit=1000))
        if g is not None and rad is not None:
            pairs.append({"pack": pack, "window_mult": 1.0, "radius_m": 1000, "description": True,
                          "what": "terrain rule (0-6) cut at 1,000 m minus radius rule at 1,000 m", **both(g, rad, M, gen)})
        g = by.get(key(pack, "radius", 1.0, r=1000, asc=False))
        if g is not None and base is not None:
            pairs.append({"pack": pack, "window_mult": 1.0, "radius_m": 1000, "description": True,
                          "what": "terrain rule (0-6) minus radius rule at 1,000 m without lift-off windows (the engine as it is)",
                          **both(base, g, M, gen)})
    out.update({"cells": cells_out, "pairs": pairs})
    a, b = by.get(key("MB-1", "terrain", 1.0)), by.get(key("MB-1", "radius", 1.0, r=1000))
    if a is not None and b is not None:
        pr = next(x for x in pairs if x["pack"] == "MB-1" and x["window_mult"] == 1.0 and x["radius_m"] == 1000
                  and not x.get("description"))[S2]
        ta, tb = float(a[S2].mean()), float(b[S2].mean())
        ra, rb = float(a["direct_path_steps"].mean()), float(b["direct_path_steps"].mean())
        add, shel = float(a[S2 + "_added"].mean()), float(a[S2 + "_added_at_the_shelter"].mean())
        sent = float(a[S2 + "_added_sent_there_by_the_rule"].mean())
        out["MB-1_terrain_against_radius_1000m"] = {
            "terrain": ta, "radius": tb, "diff": pr["diff"], "ci95": [pr["lo"], pr["hi"]],
            "registered_count": {"terrain": ra, "radius": rb},
            "terrain_added": add, "terrain_added_at_the_shelter": shel, "terrain_added_sent_there_by_the_rule": sent,
            "radius_added": float(b[S2 + "_added"].mean()),
            "times_fewer": (tb / ta) if ta > 0 else None, "times_fewer_registered_count": (rb / ra) if ra > 0 else None}
        out["plain"] = (
            f"With every fixed site judged by E60's own state, whatever the range limit, the terrain rule has {ta:.1f} "
            f"vehicle-steps with a direct path a run in the first-phase scenario against {tb:.1f} under the 1,000 m "
            f"radius rule (difference {pr['diff']:+.1f}, 95 % interval {pr['lo']:.1f} to {pr['hi']:.1f}); the registered "
            f"count gives {ra:.1f} against {rb:.1f}. Of the {add:.1f} steps a run that the second count adds under the "
            f"terrain rule, {shel:.1f} are vehicles standing at the rule's own shelter for that pad, {sent:.1f} of them "
            "sent there by the rule before the window. The registered count is a lower bound; this one is a description "
            "and decides no hypothesis.")
    return out


def table() -> Dict[str, Any]:
    import run_e63 as E3
    P = places()
    d = E3.load_runs("E62")
    rng = np.random.default_rng(E3.BOOT_SEED)
    cs = cells()
    missing = []
    by = {}
    out_cells = []
    for c in cs:
        g = d[d["cell"].astype(str) == c["key"]] if len(d) else d
        if len(g) < len(SEEDS):
            missing.append(c["key"])
            continue
        by[c["key"]] = g
        out_cells.append({**{k: c[k] for k in ("pack", "rule", "band", "radius_m", "limit_m", "window_mult", "ascents", "registered", "key")},
                          "closing_h": float(g["closing_h"].iloc[0]), "n": int(len(g)),
                          **{m: E3.boot_mean(g[m].to_numpy(float), rng) for m in METRICS},
                          "seeds_with_a_direct_path_step": int((g["direct_path_steps"] > 0).sum()),
                          "seeds_with_a_vehicle_exposed_at_the_instant": int((g["direct_path_at_the_instant"] > 0).sum()),
                          "plan_mismatches": int(g["plan_mismatches"].sum())})
    key = lambda pack, rule, mult, band=C.BAND, r=None, asc=True, limit=None: cell_key(pack, rule, mult, band, r, asc, limit)  # noqa: E731

    def both(a, b, metrics, gen=None):
        """Paired differences a minus b on all seeds, and on the seeds where the two cells had the same landings."""
        gen = rng if gen is None else gen
        a, b = (x[x["seed"].isin(SEEDS)].sort_values("seed") for x in (a, b))
        same = (a["failed_landings"].to_numpy() == b["failed_landings"].to_numpy()) & \
               np.isclose(a["landed_kg"].to_numpy(float), b["landed_kg"].to_numpy(float))
        out = {m: E3.paired(a, b, m, gen) for m in metrics}
        out["seeds_with_the_same_landings"] = int(same.sum())
        if 2 <= same.sum() < len(same):
            out["on_seeds_with_the_same_landings"] = {m: E3.paired(a[same], b[same], m, gen) for m in metrics}
        return out
    pairs = []
    for pack in PACKS:
        for mult in WINDOW_MULT:
            a = by.get(key(pack, "terrain", mult))
            for r in RADII_M:
                b = by.get(key(pack, "radius", mult, r=r))
                if a is not None and b is not None:
                    pairs.append({"pack": pack, "window_mult": mult, "what": f"terrain rule (0-6) minus radius rule at {r:,} m",
                                  "radius_m": r, **both(a, b, PAIRED)})
    descr = []
    for pack in PACKS:
        base = by.get(key(pack, "terrain", 1.0))
        rad = by.get(key(pack, "radius", 1.0, r=1000))
        for band in ("0-3", "0-12"):
            g = by.get(key(pack, "terrain", 1.0, band=band))
            if g is not None and base is not None:
                descr.append({"pack": pack, "what": f"terrain rule at {band} degrees minus terrain rule at 0-6",
                              **both(g, base, PAIRED)})
        g = by.get(key(pack, "terrain", 1.0, limit=1000))
        if g is not None and rad is not None:
            descr.append({"pack": pack, "what": "terrain rule (0-6) cut at 1,000 m minus radius rule at 1,000 m",
                          **both(g, rad, PAIRED)})
        g = by.get(key(pack, "radius", 1.0, r=1000, asc=False))
        if g is not None and rad is not None:
            descr.append({"pack": pack, "what": "radius rule at 1,000 m with lift-off windows minus the same without (the engine as it is)",
                          **both(rad, g, PAIRED)})
        e63 = E3.load_runs("E63")
        if len(e63) and rad is not None and base is not None:
            ref = e63[(e63["pack"] == pack) & (e63["rule"] == "marketplace")]
            if len(ref) >= len(SEEDS):
                for nm, g in (("terrain rule (0-6)", base), ("radius rule at 1,000 m", rad)):
                    descr.append({"pack": pack, "what": f"{nm} minus no closures at all (E63's marketplace cell)",
                                  **both(g, ref, ("urgent_delay_cens_h", "delivered_kg", "km_total"))})
    # H19
    h19: Dict[str, Any] = {"registered": "In MB-1: (a) the mean delay of urgent cargo under the terrain rule equals that under "
                                         "the radius rule (R = 1,000 m) within +/-5 % (TOST); (b) road-hours closed are lower "
                                         "under the terrain rule (paired CI excludes 0); (c) vehicle-steps with a direct path "
                                         "are 0 under both rules in every seed. All three for 'supported'."}
    a, b = by.get(key("MB-1", "terrain", 1.0)), by.get(key("MB-1", "radius", 1.0, r=1000))
    if a is not None and b is not None:
        pa = E3.paired(a, b, "urgent_delay_cens_h", rng)
        pb = E3.paired(a, b, "road_km_h_closed", rng)
        ca = bool(pa["ratio_lo90"] > -TOST and pa["ratio_hi90"] < TOST)
        cb = bool(pb["hi"] < 0)
        sa, sb = int((a["direct_path_steps"] > 0).sum()), int((b["direct_path_steps"] > 0).sum())
        cc = sa == 0 and sb == 0
        clean = both(a, b, ("urgent_delay_cens_h", "road_km_h_closed", "direct_path_steps"))
        why = {r: {k: float(g["direct_path_steps_" + k].mean()) for k in ("driving", "stood_in_the_dark", "stood_at_work", "stood_held", "stood_free")}
               for r, g in (("terrain", a), ("radius", b))}
        h19.update({"a": {"supported": ca, "ratio": pa["ratio"], "ratio_ci90": [pa["ratio_lo90"], pa["ratio_hi90"]],
                          "diff_h": pa["diff"], "ci95_h": [pa["lo"], pa["hi"]], "terrain_h": pa["a_mean"], "radius_h": pa["b_mean"]},
                    "b": {"supported": cb, "diff_km_h": pb["diff"], "ci95": [pb["lo"], pb["hi"]], "terrain_km_h": pb["a_mean"],
                          "radius_km_h": pb["b_mean"]},
                    "c": {"supported": cc, "seeds_with_steps_terrain": sa, "seeds_with_steps_radius": sb,
                          "mean_steps_terrain": float(a["direct_path_steps"].mean()), "mean_steps_radius": float(b["direct_path_steps"].mean()),
                          "mean_steps_by_what_the_vehicle_was_doing": why,
                          "diff_steps": clean["direct_path_steps"]["diff"],
                          "ci95_steps": [clean["direct_path_steps"]["lo"], clean["direct_path_steps"]["hi"]]},
                    "description_on_seeds_with_the_same_landings": {
                        "seeds": clean["seeds_with_the_same_landings"], **clean.get("on_seeds_with_the_same_landings", {})},
                    "registered_rule_gives": "supported" if (ca and cb and cc) else "not supported",
                    "clauses_supported": [k for k, v in (("a", ca), ("b", cb), ("c", cc)) if v]})
    else:
        h19["registered_rule_gives"] = "not read: runs missing"
    # the places
    R_m = (200.0, 1000.0, 2000.0)
    site_names = [p for p in P.ids if not p.startswith("s:")]
    pl = {"file": os.path.relpath(PLACES, ROOT).replace(os.sep, "/"), "places": len(P.ids), "road_samples": len(P.road),
          "road_km": round(P.road_km(P.ids), 1), "check_against_E60": P.doc.get("check_against_E60"), "per_pad": {}}
    for pad in P.pads:
        open_sites = [s for s in site_names if s != pad and not P.closed(pad, s)]
        px, py = P.pads[pad]
        near = min(open_sites, key=lambda s: math.hypot(P.xy[s][0] - px, P.xy[s][1] - py)) if open_sites else None
        pl["per_pad"][pad] = {
            "sites_with_a_direct_path_2m": {b: sorted(s for s in site_names if P.closed(pad, s, b)) for b in P.doc["bands"]},
            "shelter_0_6": near, "shelter_straight_m": round(math.hypot(P.xy[near][0] - px, P.xy[near][1] - py), 1) if near else None,
            "road_km_closed_terrain": {b: round(P.road_km(P.closed_set(pad, b)), 1) for b in P.doc["bands"]},
            "road_km_closed_radius": {f"{int(r)}": round(P.road_km(P.within(pad, r)), 1) for r in R_m}}
    second = second_count(by, cs, both, key)
    return {
        "experiment": "E62", "task": "B-127", "title": "Landing and lift-off closures: the terrain rule against the radius rule",
        "made": time.strftime("%Y-%m-%d %H:%M:%S"), "complete": not missing, "missing": missing,
        "prior_work": "Batcheldor and Mantovani 2023; Anderson, Saxena and Metzger 2026; NASA's LUNEXT and the Lunar "
                      "Innovation Park papers (NTRS 20260000624, 20260000627); the 2022 policy analysis (NTRS 20220015973)",
        "code": E3._code() | {f: _sha(os.path.join(HERE, f)) for f in ("run_e62.py", "closures.py")},
        "definitions": {
            "registered_in": "PREREG7 section 17 (committed 7fd62f4 on 5 December 2026, before any run of E62)",
            "where_the_rule_lives": "the terrain rule exists only in the tool's class (tools/moonbase/closures.py "
                                    "ClosureSim, which extends the engine's Simulation through its existing hooks); no "
                                    "scenario file on disk carries it and the stock engine does not know it",
            "pinned_by": "tests/test_moonbase_closures.py: with the radius rule and no lift-off windows the class gives "
                         "the engine's own summary, value for value",
            **{k.lower(): _para(k + " ", n, C.__doc__) for k, n in (("Window", "Place "), ("Place", "Radius "), ("Radius", "Terrain "),
                                                                   ("Terrain", "Counters "), ("Counters", "Sheltering "),
                                                                   ("Sheltering", None))},
            **{k.lower(): _para(k + " ", n, __doc__) for k, n in (("Closing", "Stay "), ("Stay", "Cells "), ("Cells", "Pairing "),
                                                                 ("Pairing", "H19 "), ("H19", "Said in advance"))},
            "said_in_advance": _para("Said in advance", None, __doc__),
            "values": {"closing_h": closing_h(), "window_multipliers": list(WINDOW_MULT), "stay_h": stay_h(), "radii_m": list(RADII_M),
                       "band": C.BAND, "vehicle_height_m": C.HEIGHT_M, "lead_factor": C.LEAD_FACTOR, "seeds": len(SEEDS),
                       "tost": TOST},
            "statistics": f"paired by seed; percentile bootstrap, {E3.N_BOOT} resamples, generator seed {E3.BOOT_SEED}; 95 % "
                          "intervals, 90 % for the TOST"},
        "hypotheses": {"H19": h19}, "places": pl, "cells": out_cells, "pairs": pairs, "descriptions_not_tests": descr,
        C.S2: second,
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
    h = out["hypotheses"]["H19"]
    print(f"{os.path.relpath(OUT, ROOT)}: complete {out['complete']}, missing {len(out['missing'])}; H19 "
          f"{h.get('registered_rule_gives')} (clauses supported: {h.get('clauses_supported')})")
    return True


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["places", "list", "run", "table"])
    ap.add_argument("--cells")
    ap.add_argument("--seeds")
    ap.add_argument("--max-seconds", type=float, default=480.0)
    ap.add_argument("--floor-gb", type=float, default=0.8)
    a = ap.parse_args(argv)
    faulthandler.dump_traceback_later(a.max_seconds + 60.0, exit=True)
    if a.cmd == "list":
        for i, c in enumerate(cells()):
            print(i, c["key"], "" if c["registered"] else "(description)")
        return 0
    if a.cmd in ("places", "run"):
        import run_e63 as E3
        if E3.free_gb() < a.floor_gb:
            print(f"not started: {E3.free_gb():.2f} GB free, the floor is {a.floor_gb} GB")
            return 2
    ok = {"places": cmd_places, "run": lambda: cmd_run(a.cells, a.seeds, a.max_seconds), "table": cmd_table}[a.cmd]()
    return 0 if ok else 3


if __name__ == "__main__":
    sys.exit(main())
