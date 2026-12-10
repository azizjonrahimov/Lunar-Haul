"""B-133 / E67, cut 2: the checks, the 5 m values, the disc sweep, the flat-ground trace and the results file.

    python tools/site_atlas/checks.py fix        # write the tolerances into results/E67_site_atlas.json (once, never rewritten)
    python tools/site_atlas/checks.py fine       # 5 m slope inside the 1 km and 2 km discs where PGDA has a site tile
    python tools/site_atlas/checks.py sweep      # flat ground for discs of 1 to 5 km; slope histograms
    python tools/site_atlas/checks.py trace      # where the flat-ground difference from the reference's table comes from
    python tools/site_atlas/checks.py sample     # checks 1 and 2 on 500 random points: our skylines against the two maps
    python tools/site_atlas/checks.py horizons   # check 3: our SPICE directions against JPL Horizons (one web request per body)
    python tools/site_atlas/checks.py published  # checks 4, 5, 6, 8 and 10: published slopes, a height, a pin, the Earth map
    python tools/site_atlas/checks.py inout      # check 7: the score inside against outside NASA's regions
    python tools/site_atlas/checks.py results    # assemble results/E67_site_atlas.json

Every step writes one JSON under .cache/site_atlas/checks/; `results` puts them together. A check's tolerance is the
text in TOL below. `fix` writes TOL into the results file with the time; `results` refuses to run if TOL has been
edited since. Each entry says whether its tolerance was written before or after we had seen the numbers it judges
(three were seen in cut 1 and one in the rebuild of the hourly series; they say so).

Data beyond atlas.py's (all NASA, PGDA; downloaded once into .cache/site_atlas/pgda/, one whole file at a time):
  <tile>_final_adj_5mpp_slp.tif   5 m slope of a LOLA site tile, degrees (PGDA product 78; Barker et al. 2021, Planetary and
                                  Space Science 203, 105119, doi:10.1016/j.pss.2020.105119). About 90 % of 5 m pixels are
                                  interpolated between laser tracks (same paper); slope error 1.5 to 2.5 deg RMS.
  AVGVISIB_65S_240M_201608_EARTH.TIF   the 240 m long-term Earth map (PGDA product 69; Mazarico et al. 2011).
  LDEM_60S_240MPP_ADJ.TIF         240 m heights to 60 S (product 90), for sight lines that leave the 80 m grid.
"""
from __future__ import annotations

import argparse
import faulthandler
import json
import math
import os
import sys
import time
import urllib.parse
import urllib.request
from typing import Dict, List

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import atlas as A  # noqa: E402

CK = os.path.join(A.CACHE, "checks")
PGDA = os.path.join(A.CACHE, "pgda")
RESULT = os.path.join(A.ROOT, "results", "E67_site_atlas.json")
PUBLISHED = os.path.join(HERE, "published_points.json")
TILE_OF = {"connecting_ridge": "Site01", "lunarhaul_base": "Site01", "haworth": "Haworth", "nobile_rim_1": "Site06",
           "nobile_rim_2": "DM2", "mons_mouton": None}
TILE_URL = "https://pgda.gsfc.nasa.gov/data/LOLA_5mpp/{t}/{t}_final_adj_5mpp_slp.tif"
TILE_SHA256 = {  # the slope tiles as downloaded on 5 Dec 2026
    "Site01": "3a90035a4946b4a04b7332c52f0b2b1cff71648bd8c105e14d8a7e15c6bcfe8e",
    "Haworth": "e6126acd792247b17109aaa57a0bed941afc37995cc72cc2f26b7a229f1e38de",
    "Site06": "47db26dc18aa8f253a7d281ccf86189bb8dfd2b33b8a5b7c20586e4877c24e0c",
    "DM2": "dc62edf86ae6717eb37aeaf4f9c8fb65e8d3833be7716461fa184012888c7254",
    "Site04": "ec3cfa184b114d95aff498e7452764a8569737ae829e7ff3efd38d5187182579",
    "Site07": "febfe1bf19087f537bba2f7854d40ac83adadba5003f2585b1685cbd90d02219",
    "DM1": "0b781ed17ce8d4dab1063bfa1a5c4f1efba41fd1ec95206f1c728d84ada0c577",
    "LM7": "e226aa0fb106c1a1fbd938b072047cb85d7dd74ae1974a93c47b9758ca800949",
    "SL2": "06d50fd00ec4d0bb00b15c6c4b8c0cff9a11afa0084c1bb4fd42e9486e815f8b",
}
EARTH240_SHA256 = "8a6d5fa8079c83e2159adf58ce33cd1cd9c09be6c19023bf5b6cc304f51568b7"
EARTH240 = os.path.join(PGDA, "AVGVISIB_65S_240M_201608_EARTH.TIF")
SAMPLE_N, SAMPLE_SEED, SAMPLE_LAT = 500, 67, 83.5
HORIZONS_URL = "https://ssd.jpl.nasa.gov/api/horizons.api"

SEEN_CUT1 = "written after the value was seen in cut 1 (4 Dec); not a blind tolerance"
BLIND = "written before the comparison was run"
TOL = {
    "1_sun_named": {
        "what": "hours with any part of the Sun's disc above our own skyline, from ground level (0 m), hourly for 12 lunar "
                "months from 14 Nov 2026, against the long-term Sun map (Mazarico et al. 2011) at the six named points",
        "tolerance": "each point within 5 percentage points; mean absolute difference at most 3",
        "set": "written after the six values were printed in the rebuild of the hourly series (5 Dec); not a blind "
               "tolerance. The fair test is check 1b."},
    "2_earth_named": {
        "what": "the same for the Earth's disc and the long-term Earth map",
        "tolerance": "each point within 5 percentage points; mean absolute difference at most 3",
        "set": "as check 1: seen first; the fair test is check 2b"},
    "1b_sun_sample": {
        "what": f"the same comparison at {SAMPLE_N} random points drawn uniformly by area between {SAMPLE_LAT} S and the pole "
                f"(numpy default_rng({SAMPLE_SEED})), from ground level (0 m), any part of the disc",
        "tolerance": "Pearson r at least 0.97, absolute bias at most 3 points, mean absolute difference at most 4 points",
        "set": BLIND + " (after the six named points had been seen; no random point had been computed)"},
    "2b_earth_sample": {
        "what": "the same for the Earth",
        "tolerance": "Pearson r at least 0.97, absolute bias at most 3 points, mean absolute difference at most 4 points",
        "set": BLIND + " (as 1b)"},
    "3_horizons": {
        "what": "Sun and Earth azimuth and elevation at the Connecting Ridge point from our SPICE set-up (DE440, MOON_ME, "
                "light time and aberration) against JPL Horizons (observer table, airless apparent), four epochs across "
                "the window",
        "tolerance": "every difference in elevation and in azimuth x cos(elevation) at most 0.001 deg",
        "set": BLIND + " (an earlier check of Earth alone at our base, January 2028, agreed to 0.000001 deg)"},
    "4_published_slope": {
        "what": "Peña-Asensio et al. (2025), Table 3: its 20 best points lie on ground it selected as under 5 deg in the 5 m "
                "LOLA site models. We read the 5 m slope map (nearest pixel) at each of the points whose tile we hold "
                "(six tiles: Nobile Rim 2, Amundsen Rim, the Shackleton rim tile, Peak near Shackleton, Faustini Rim A, "
                "de Gerlache Rim 2)",
        "tolerance": "the slope at the point is under 5.0 deg at no fewer than 18 of the 20 points (two may fail: the "
                     "paper took its points on a 50 m grid and prints coordinates to 0.01 arc second)",
        "set": BLIND},
    "5_height": {
        "what": "the LOLA 80 m height (bilinear) at the published IM-1 position against the published elevation, 2,579 m "
                "(LROC featured image 1360)",
        "tolerance": "within 20 m (one 80 m pixel on a 12 deg slope is 17 m of height)",
        "set": SEEN_CUT1 + ": 2,592 m, 13 m high"},
    "6_pin": {
        "what": "the IM-1 pin on our map: (a) latitude and longitude to map metres and back; (b) the distance from the "
                "published position to the centre of the web-map pixel it falls in; (c) the height test of check 5 holds at "
                "the pin and fails at the four positions a mirrored or rotated map would give (longitude -lon, 180 - lon, "
                "lon + 180, 90 - lon)",
        "tolerance": "(a) under 0.000001 deg; (b) at most 566 m (half the diagonal of an 800 m pixel); (c) each of the "
                     "four wrong positions more than 100 m off the published height",
        "set": BLIND + " for (b) and (c); (a) is arithmetic"},
    "7_inside_outside": {
        "what": "the score at equal weights and the 8 deg limit, per web-map pixel (800 m), inside the USGS grids of NASA's "
                "regions against outside, within the latitude band the inside pixels span: area under the curve and the "
                "rank-sum test. Eight of the nine regions (Mons Mouton Plateau could not be downloaded and counts as "
                "outside, which works against the test)",
        "tolerance": "area under the curve at least 0.55 (the reference tool reports 0.60 with all nine regions)",
        "set": BLIND},
    "8_landing_slope": {
        "what": "the 80 m slope at the published IM-1 position (nearest pixel) against the published local slope, 12 deg "
                "(LROC featured image 1360). IM-2 has no published slope: its value is a reading, not a test",
        "tolerance": "within 2.5 deg (the upper end of the slope error Barker et al. 2021 give for the 5 m maps)",
        "set": SEEN_CUT1 + ": 11.2 deg"},
    "9_table4": {
        "what": "our flat-ground, Sun, Earth and score values for the five points against the reference tool's Table 4",
        "tolerance": "reported, each difference listed; called 'agrees' where flat is within 2 points, Sun and Earth "
                     "within 0.5 and the score within 1",
        "set": SEEN_CUT1},
    "10_earth_map_published": {
        "what": "the long-term Earth map at the 20 points of Peña-Asensio et al., Table 3, against the paper's printed "
                "digital numbers (its criterion C4, from the 240 m map): (a) the 240 m map's nearest pixel; (b) our "
                "120 m reading by bilinear interpolation, in percent",
        "tolerance": "(a) the nearest pixel equals the printed number at no fewer than 17 of 20 points; (b) within 2.5 "
                     "points at no fewer than 18 of 20",
        "set": BLIND},
}


# ------------------------------------------------------------------------------------------------ small tools
def dump(name: str, doc: Dict) -> Dict:
    os.makedirs(CK, exist_ok=True)
    with open(os.path.join(CK, name + ".json"), "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=1, allow_nan=False)
    return doc


def load(name: str):
    p = os.path.join(CK, name + ".json")
    return json.load(open(p, encoding="utf-8")) if os.path.isfile(p) else None


def step_fix(log=print) -> Dict:
    """Write the tolerances into the results file, once. An existing block is never rewritten."""
    doc = json.load(open(RESULT, encoding="utf-8")) if os.path.isfile(RESULT) else {}
    if "checks_fixed_before_run" in doc:
        log("tolerances already fixed on " + doc["checks_fixed_before_run"]["written"])
        return doc
    doc = {"experiment": "E67", "task": "B-133", "status": "tolerances fixed; results not yet assembled",
           "checks_fixed_before_run": {"written": time.strftime("%Y-%m-%d %H:%M:%S local"), "tolerances": TOL}}
    with open(RESULT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, indent=1, ensure_ascii=False)
    log("tolerances written to " + RESULT)
    return doc


def tile_path(t: str) -> str:
    return os.path.join(PGDA, f"{t}_final_adj_5mpp_slp.tif")


def disc_values(ds, x: float, y: float, R: float) -> np.ndarray:
    """Values of the raster's pixels whose centres lie within R of (x, y); NaN where the raster has none."""
    import rasterio
    t = ds.transform
    px = t.a
    c, r = (x - t.c) / px - 0.5, (t.f - y) / px - 0.5              # fractional index, pixel centres at integers
    half = int(R / px) + 2
    c0, r0 = int(math.floor(c)) - half, int(math.floor(r)) - half
    w = ds.read(1, window=rasterio.windows.Window(c0, r0, 2 * half + 2, 2 * half + 2), boundless=True, fill_value=np.nan)
    rr, cc = np.mgrid[0:w.shape[0], 0:w.shape[1]]
    return w[(rr + r0 - r) ** 2 + (cc + c0 - c) ** 2 <= (R / px) ** 2].astype(float)


def slope_stats(v: np.ndarray) -> Dict:
    n_all = int(v.size)
    v = v[np.isfinite(v)]
    if v.size == 0:
        return {"pixels": 0, "pixels_in_disc": n_all}
    out = {"pixels": int(v.size), "pixels_in_disc": n_all, "mean_slope_deg": round(float(v.mean()), 3),
           "median_slope_deg": round(float(np.median(v)), 3), "p90_slope_deg": round(float(np.quantile(v, 0.9)), 3),
           "max_slope_deg": round(float(v.max()), 2)}
    for L in A.LIMITS:
        out[f"flat_{L:g}"] = round(float(100.0 * (v < L).mean()), 2)
    return out


def named_points() -> List[Dict]:
    src = A.load_sites()
    return A.all_points(src) + [dict(L, _landing=True) for L in src.get("landings", []) if not L.get("same_as_point")]


# ------------------------------------------------------------------------------------------------ 5 m values
def step_fine(log=print) -> Dict:
    import rasterio
    out = {"note": "slope of the 5 m LOLA site tile (PGDA product 78, Barker et al. 2021) inside the same disc as the 80 m "
                   "value: every 5 m pixel whose centre is within the radius. About 90 % of 5 m pixels are interpolated "
                   "between laser tracks and the slope error is 1.5 to 2.5 deg RMS (Barker et al. 2021): a 5 m slope is "
                   "the slope of that interpolated surface over 5 m, not a measurement of every 5 m of ground.",
           "tiles": {}, "points": {}}
    with rasterio.open(A.SLOPE) as d80:
        for p in named_points():
            x, y = A.xy_of(p["lat"], p["lon"])
            t = TILE_OF.get(p["id"])
            rec = {"tile": t, "m80": {f"{R:g}": slope_stats(disc_values(d80, x, y, R)) for R in A.R_FLAT}}
            if t is None:
                rec["m5"] = None
                rec["why"] = ("no 5 m site tile covers this point (the nearest ends 7 km away); the 10 m map of product 90 "
                              "does (5.1 GB, not downloaded): 80 m only")
            else:
                with rasterio.open(tile_path(t)) as ds:
                    b = ds.bounds
                    rec["inside_tile_km"] = round(min(x - b.left, b.right - x, y - b.bottom, b.top - y) / 1000.0, 2)
                    rec["m5"] = {f"{R:g}": slope_stats(disc_values(ds, x, y, R)) for R in A.R_FLAT}
                    out["tiles"][t] = {"file": os.path.basename(tile_path(t)), "url": TILE_URL.format(t=t),
                                       "sha256": TILE_SHA256.get(t), "pixel_m": ds.transform.a, "size": [ds.width, ds.height],
                                       "extent_xy_m": [b.left, b.bottom, b.right, b.top]}
            out["points"][p["id"]] = rec
            a, m = rec["m80"]["1000"], (rec["m5"] or {}).get("1000")
            log(f"{p['id']:17s} 80 m: flat<8 {a.get('flat_8', float('nan')):5.1f} % mean {a.get('mean_slope_deg', float('nan')):5.2f} | "
                + (f"5 m ({t}): flat<5 {m['flat_5']:5.1f} <8 {m['flat_8']:5.1f} <10 {m['flat_10']:5.1f} <15 {m['flat_15']:5.1f} % "
                   f"mean {m['mean_slope_deg']:5.2f} median {m['median_slope_deg']:5.2f}, {m['pixels']} of {m['pixels_in_disc']} px"
                   if m else "5 m: none"))
    return dump("fine", out)


# ------------------------------------------------------------------------------------------------ disc sweep
def step_sweep(log=print) -> Dict:
    import rasterio
    radii = (1000.0, 2000.0, 3000.0, 4000.0, 5000.0)
    out = {"radii_m": list(radii), "limits_deg": list(A.LIMITS),
           "histogram": "counts of 80 m pixels by slope in 1 deg bins: index k = slope in [k, k + 1) deg, last = 40 deg or more",
           "points": {}}
    sun, earth = A.avg_map(A.SUN), A.avg_map(A.EARTH)
    with rasterio.open(A.SLOPE) as ds:
        for p in named_points():
            x, y = A.xy_of(p["lat"], p["lon"])
            rec = {"discs": {}, "histogram": {}}
            for R in radii:
                v = disc_values(ds, x, y, R)
                rec["discs"][f"{R:g}"] = slope_stats(v)
                if R <= 2000.0:
                    f = v[np.isfinite(v)]
                    rec["histogram"][f"{R:g}"] = np.bincount(np.minimum(f.astype(int), 40), minlength=41).tolist()
            s, e = 100.0 * float(A.avg_at(sun, x, y)), 100.0 * float(A.avg_at(earth, x, y))
            rec["score_by_radius"] = {k: {f"{L:g}": round(A.score(d[f"flat_{L:g}"], s, e), 2) for L in A.LIMITS}
                                      for k, d in rec["discs"].items()}
            out["points"][p["id"]] = rec
            log(f"{p['id']:17s} flat<8 by radius: " + "  ".join(f"{R / 1000:g} km {rec['discs'][f'{R:g}']['flat_8']:5.1f}" for R in radii)
                + "   score: " + " ".join(f"{rec['score_by_radius'][f'{R:g}']['8']:.1f}" for R in radii))
    # the ranking of the five published points at each radius (default weights, 8 deg)
    ids = [p["id"] for p in A.load_sites()["points"]]
    out["ranking_by_radius"] = {f"{R:g}": sorted(ids, key=lambda i: -out["points"][i]["score_by_radius"][f"{R:g}"]["8"]) for R in radii}
    for k, v in out["ranking_by_radius"].items():
        log(f"ranking at {float(k) / 1000:g} km: " + " > ".join(v))
    return dump("sweep", out)


# ------------------------------------------------------------------------------------------------ flat-ground trace
def step_trace(log=print) -> Dict:
    """Why our flat share at a point differs from the reference's 'all pixels' value: each rule that could differ, one
    at a time, at the five points. Nothing here feeds the atlas; it is a report."""
    import rasterio
    from scipy.ndimage import map_coordinates
    pub = json.load(open(PUBLISHED, encoding="utf-8"))["reference_tool"]
    half, R, L = 24, 1000.0, 8.0
    r = R / A.PX
    out = {"what": "share (%) of slope values below 8 deg within 1,000 m of the point under different rules; 'reference' "
                   "quotes the reference tool's two published values (its 40 m lattice; all pixels)", "points": {}}
    with rasterio.open(A.SLOPE) as ds, rasterio.open(A.DEM) as dz:
        for p in A.load_sites()["points"]:
            x, y = A.xy_of(p["lat"], p["lon"])
            col, row = A.px80(x, y)
            c0, r0 = int(math.floor(col)) - half, int(math.floor(row)) - half
            win = rasterio.windows.Window(c0, r0, 2 * half + 2, 2 * half + 2)
            S = ds.read(1, window=win, boundless=True, fill_value=np.nan).astype(float)
            Z = dz.read(1, window=win, boundless=True, fill_value=np.nan).astype(float)
            rr, cc = np.mgrid[0:S.shape[0], 0:S.shape[1]]
            fc, fr = col - c0, row - r0                                 # the point, in window pixels

            def share(mask, grid=S):
                v = grid[mask]
                v = v[np.isfinite(v)]
                return {"pixels": int(v.size), "flat_8": round(float(100.0 * (v < L).mean()), 2)}
            d2 = (rr - fr) ** 2 + (cc - fc) ** 2
            rules = {"ours: pixel centre within 1,000 m of the exact point": share(d2 <= r * r)}
            # the disc centred on the nearest pixel centre, and on each of the four pixel corners round the point
            rules["centre moved to the nearest pixel centre"] = share((rr - round(fr)) ** 2 + (cc - round(fc)) ** 2 <= r * r)
            corner = {}
            for ic in (math.floor(fc) - 0.5, math.floor(fc) + 0.5, math.floor(fc) + 1.5):
                for ir in (math.floor(fr) - 0.5, math.floor(fr) + 0.5, math.floor(fr) + 1.5):
                    dist = math.hypot(ic - fc, ir - fr) * A.PX
                    corner[f"{dist:.0f} m away ({(ic - fc) * A.PX:+.0f}, {-(ir - fr) * A.PX:+.0f})"] = share((rr - ir) ** 2 + (cc - ic) ** 2 <= r * r)
            rules["centre moved to a pixel corner (nine nearest corners; offset in map x, y)"] = corner
            # edge rule: any part of the pixel inside the disc; the whole pixel inside
            near = np.hypot(np.maximum(np.abs(cc - fc) - 0.5, 0), np.maximum(np.abs(rr - fr) - 0.5, 0))
            farc = np.hypot(np.abs(cc - fc) + 0.5, np.abs(rr - fr) + 0.5)
            rules["edge rule: any part of the pixel within 1,000 m"] = share(near <= r)
            rules["edge rule: the whole pixel within 1,000 m"] = share(farc <= r)
            # registration: the grid read half a pixel off. Index offset (+0.5 column, +0.5 row) is what one gets by taking a
            # pixel's coordinates at its upper-left corner instead of its centre (x 40 m too small, y 40 m too large).
            reg = {}
            for sx in (-0.5, 0.0, 0.5):
                for sy in (-0.5, 0.0, 0.5):
                    if sx or sy:
                        reg[f"index offset {sx:+.1f} column, {sy:+.1f} row"] = share((rr - fr - sy) ** 2 + (cc - fc - sx) ** 2 <= r * r)
            rules["registration: the grid read half a pixel off"] = reg
            ul = (rr - fr - 0.5) ** 2 + (cc - fc - 0.5) ** 2 <= r * r
            rules["pixel coordinates taken at the upper-left corner (index offset +0.5, +0.5)"] = {
                **share(ul), "mean_slope_deg": round(float(np.nanmean(S[ul])), 3)}
            # slope from the heights instead of the slope product
            Zf = np.where(np.isfinite(Z), Z, np.nan)
            gx = ((Zf[:-2, 2:] + 2 * Zf[1:-1, 2:] + Zf[2:, 2:]) - (Zf[:-2, :-2] + 2 * Zf[1:-1, :-2] + Zf[2:, :-2])) / (8 * A.PX)
            gy = ((Zf[2:, :-2] + 2 * Zf[2:, 1:-1] + Zf[2:, 2:]) - (Zf[:-2, :-2] + 2 * Zf[:-2, 1:-1] + Zf[:-2, 2:])) / (8 * A.PX)
            horn = np.full_like(S, np.nan)
            horn[1:-1, 1:-1] = np.degrees(np.arctan(np.hypot(gx, gy)))
            cx = (Zf[1:-1, 2:] - Zf[1:-1, :-2]) / (2 * A.PX)
            cy = (Zf[2:, 1:-1] - Zf[:-2, 1:-1]) / (2 * A.PX)
            cen = np.full_like(S, np.nan)
            cen[1:-1, 1:-1] = np.degrees(np.arctan(np.hypot(cx, cy)))
            inside = d2 <= r * r
            rules["slope from the 80 m heights, 3 x 3 (Horn), same pixels"] = share(inside, horn)
            rules["slope from the 80 m heights, central differences, same pixels"] = share(inside, cen)
            both = inside & np.isfinite(horn) & np.isfinite(S)
            rules["slope product against Horn slope, same pixels"] = {
                "mean_product_deg": round(float(S[both].mean()), 3), "mean_horn_deg": round(float(horn[both].mean()), 3),
                "mean_abs_difference_deg": round(float(np.abs(S[both] - horn[both]).mean()), 4),
                "largest_abs_difference_deg": round(float(np.abs(S[both] - horn[both]).max()), 4),
                "pixels_on_opposite_sides_of_8_deg": int(((S[both] < L) != (horn[both] < L)).sum())}
            # the reference's other rule: a 40 m lattice within 1,000 m of the exact point
            ii, jj = np.mgrid[-25:26, -25:26]
            m = ii ** 2 + jj ** 2 <= 25 ** 2
            lc, lr = fc + ii[m] * 0.5, fr + jj[m] * 0.5
            Sn = np.where(np.isfinite(S), S, 0.0)
            bil = map_coordinates(Sn, [lr, lc], order=1, mode="nearest")
            nea = S[np.rint(lr).astype(int), np.rint(lc).astype(int)]
            rules["40 m lattice, slope by bilinear interpolation"] = {"samples": int(m.sum()), "flat_8": round(float(100.0 * (bil < L).mean()), 2),
                                                                         "mean_slope_deg": round(float(bil.mean()), 3)}
            rules["40 m lattice, slope of the nearest pixel"] = {"samples": int(m.sum()), "flat_8": round(float(100.0 * (nea < L).mean()), 2),
                                                                    "mean_slope_deg": round(float(np.nanmean(nea)), 3)}
            # how fast the value changes when the centre moves: every 20 m within +-160 m
            scan = {}
            for dx in range(-160, 161, 20):
                for dy in range(-160, 161, 20):
                    scan[(dx, dy)] = share((rr - (fr - dy / A.PX)) ** 2 + (cc - (fc + dx / A.PX)) ** 2 <= r * r)["flat_8"]
            vals = np.array(list(scan.values()))
            ref = pub["other_values"][p["id"]]
            target = ref["flat8"][1]
            hits = sorted(((math.hypot(dx, dy), dx, dy, v) for (dx, dy), v in scan.items() if abs(v - target) <= 0.25))
            rules["centre moved by up to 160 m (every 20 m)"] = {
                "smallest": float(vals.min()), "largest": float(vals.max()),
                "within_40m": [float(min(v for (dx, dy), v in scan.items() if math.hypot(dx, dy) <= 40.5)),
                               float(max(v for (dx, dy), v in scan.items() if math.hypot(dx, dy) <= 40.5))],
                "nearest_move_that_gives_the_reference_all_pixel_value": (
                    {"metres": round(hits[0][0]), "dx_m": hits[0][1], "dy_m": hits[0][2], "flat_8": hits[0][3]} if hits else None)}
            slope_bil = float(map_coordinates(Sn, [[fr], [fc]], order=1, mode="nearest")[0])
            out["points"][p["id"]] = {"reference": {"lattice": ref["flat8"][0], "all_pixels": ref["flat8"][1],
                                                    "mean_slope_lattice_deg": ref["mean_slope"][0], "mean_slope_all_pixels_deg": ref["mean_slope"][1],
                                                    "slope_at_point_deg": ref["slope_at_point"], "height_m": ref["height_m"]},
                                      "ours": {"slope_at_point_bilinear_deg": round(slope_bil, 2),
                                               "slope_at_point_nearest_pixel_deg": round(float(S[int(round(fr)), int(round(fc))]), 2),
                                               "mean_slope_all_pixels_deg": round(float(np.nanmean(S[inside])), 3)},
                                      "point_in_pixel": {"col_fraction": round(fc - math.floor(fc), 3), "row_fraction": round(fr - math.floor(fr), 3)},
                                      "rules": rules}
            o = rules["ours: pixel centre within 1,000 m of the exact point"]
            log(f"{p['id']:17s} ours {o['flat_8']:6.2f} ({o['pixels']} px) | ref all-pixel {ref['flat8'][1]} lattice {ref['flat8'][0]} | "
                f"our lattice bil {rules['40 m lattice, slope by bilinear interpolation']['flat_8']} near "
                f"{rules['40 m lattice, slope of the nearest pixel']['flat_8']} | nearest centre {rules['centre moved to the nearest pixel centre']['flat_8']} | "
                f"any-part {rules['edge rule: any part of the pixel within 1,000 m']['flat_8']} whole {rules['edge rule: the whole pixel within 1,000 m']['flat_8']} | "
                f"Horn {rules['slope from the 80 m heights, 3 x 3 (Horn), same pixels']['flat_8']} | move<=40 m "
                f"{rules['centre moved by up to 160 m (every 20 m)']['within_40m']} all {vals.min():.1f}..{vals.max():.1f}")
            log(f"{'':17s} corners: " + "; ".join(f"{k}: {v['flat_8']}" for k, v in corner.items()))
            log(f"{'':17s} half-pixel offsets: " + "; ".join(f"{k[13:]}: {v['flat_8']}" for k, v in reg.items()))
            u = rules["pixel coordinates taken at the upper-left corner (index offset +0.5, +0.5)"]
            log(f"{'':17s} upper-left-corner coordinates: flat {u['flat_8']} mean slope {u['mean_slope_deg']} | reference all pixels: "
                f"flat {ref['flat8'][1]} mean slope {ref['mean_slope'][1]} | Horn against product, largest difference "
                f"{rules['slope product against Horn slope, same pixels']['largest_abs_difference_deg']} deg")
    rows = {i: {"ours": v["rules"]["ours: pixel centre within 1,000 m of the exact point"]["flat_8"],
                "ours_on_its_40m_lattice": v["rules"]["40 m lattice, slope by bilinear interpolation"]["flat_8"],
                "reference_lattice": v["reference"]["lattice"],
                "ours_with_upper_left_corner_coordinates": v["rules"]["pixel coordinates taken at the upper-left corner (index offset +0.5, +0.5)"]["flat_8"],
                "reference_all_pixels": v["reference"]["all_pixels"]} for i, v in out["points"].items()}
    out["summary"] = {
        "rows": rows,
        "largest_gap_lattice": round(max(abs(r["ours_on_its_40m_lattice"] - r["reference_lattice"]) for r in rows.values()), 2),
        "largest_gap_upper_left": round(max(abs(r["ours_with_upper_left_corner_coordinates"] - r["reference_all_pixels"]) for r in rows.values()), 2)}
    log("summary: " + json.dumps(out["summary"]))
    return dump("trace", out)


# ------------------------------------------------------------------------------------------------ checks 1b, 2b
def corr(a, b) -> Dict:
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = a - b
    return {"n": int(a.size), "r": round(float(np.corrcoef(a, b)[0, 1]), 4), "bias": round(float(d.mean()), 3),
            "mean_abs_diff": round(float(np.abs(d).mean()), 3), "rms": round(float(np.sqrt((d * d).mean())), 3),
            "largest_abs_diff": round(float(np.abs(d).max()), 2), "share_within_5": round(float((np.abs(d) <= 5).mean()), 3)}


def step_sample(log=print) -> Dict:
    import rasterio
    sys.path.insert(0, os.path.join(A.ROOT, "tools", "comms"))
    sys.path.insert(0, os.path.join(A.ROOT, "tools", "illumination"))
    import earth_link as E
    import sun_link as SL
    A.need_memory()
    t0 = time.time()
    rng = np.random.default_rng(SAMPLE_SEED)
    s0 = math.sin(math.radians(SAMPLE_LAT))
    lat = -np.degrees(np.arcsin(s0 + (1.0 - s0) * rng.random(SAMPLE_N)))
    lon = 360.0 * rng.random(SAMPLE_N)
    XY = np.array([A.xy_of(a, b) for a, b in zip(lat, lon)])
    with rasterio.open(A.DEM) as ds:
        z = ds.read(1)
    near = E.GridSampler(z, -A.HALF, A.HALF, A.PX)
    wide, z240 = A.wide_sampler(E)
    zs = near(XY[:, 0], XY[:, 1]).astype(float)
    brg = np.arange(0.0, 360.0, A.BEARING_STEP)
    steps = A.ray_steps()
    heights = (0.0, 2.0)
    sky = {}
    for h in heights:
        rows = []
        for a in range(0, SAMPLE_N, 125):                               # 125 points at a time keeps the arrays small
            sl = slice(a, a + 125)
            rows.append(E.horizon_wedge(XY[sl, 0], XY[sl, 1], zs[sl], np.full(len(zs[sl]), h), brg, near, wide, steps,
                                        near_max=A.FAR_MAX_M))
        sky[h] = np.where(np.isnan(np.vstack(rows)), -90.0, np.vstack(rows))
        log(f"skylines at {h:g} m: {SAMPLE_N} points, {time.time() - t0:.0f} s, peak {A.peak_mb()} MB")
    del near, wide, z, z240
    E.fetch_kernels()
    sp = E.furnsh_all()
    n = int(math.ceil(A.N_MONTHS * A.SYNODIC_H))
    ets = sp.str2et(A.START_UTC + " UTC") + 3600.0 * np.arange(n)
    body = {}
    for name in ("SUN", "EARTH"):                                       # from the Moon's centre; the point's offset is subtracted below
        body[name] = np.array([sp.spkpos(name, float(et), "MOON_ME", "LT+S", "MOON")[0] for et in ets])
    # how much the short cut (centre of the Moon, then subtract the point) differs from the exact call at a point
    worst = 0.0
    for k in (0, 1, 2):
        P = E.stereo_unit(XY[k, 0], XY[k, 1]) * (E.R_MOON_M + zs[k]) / 1000.0
        for i in range(0, n, 400):
            st, _ = sp.spkcpo("SUN", float(ets[i]), "MOON_ME", "OBSERVER", "LT+S", P, "MOON", "MOON_ME")
            v = body["SUN"][i] - P
            worst = max(worst, math.degrees(math.acos(min(1.0, float(np.dot(st[:3], v) / np.linalg.norm(st[:3]) / np.linalg.norm(v))))))
    sun_m, earth_m = A.avg_map(A.SUN), A.avg_map(A.EARTH)
    maps = {"SUN": 100.0 * A.avg_at(sun_m, XY[:, 0], XY[:, 1]), "EARTH": 100.0 * A.avg_at(earth_m, XY[:, 0], XY[:, 1])}
    rad_km = {"SUN": SL.R_SUN_KM, "EARTH": E.R_EARTH_KM}
    ours = {(b, h, rule): np.empty(SAMPLE_N) for b in body for h in heights for rule in ("any", "centre")}
    smooth = {b: np.empty(SAMPLE_N) for b in body}
    bx = np.append(brg, 360.0)
    for k in range(SAMPLE_N):
        P = E.stereo_unit(XY[k, 0], XY[k, 1]) * (E.R_MOON_M + zs[k]) / 1000.0
        east, north, up = E.enu(float(lat[k]), float(lon[k]))
        for b in body:
            V = body[b] - P
            rg = np.linalg.norm(V, axis=1)
            el = np.degrees(np.arcsin(V @ up / rg))
            gb = (np.degrees(np.arctan2(V @ east, V @ north)) + lon[k]) % 360.0
            rad = np.degrees(np.arcsin(rad_km[b] / rg))
            smooth[b][k] = 100.0 * float((el > 0.0).mean())
            for h in heights:
                hz = np.interp(gb, bx, np.append(sky[h][k], sky[h][k][0]))
                ours[(b, h, "any")][k] = 100.0 * float((el + rad > hz).mean())
                ours[(b, h, "centre")][k] = 100.0 * float((el > hz).mean())
    out = {"points": SAMPLE_N, "seed": SAMPLE_SEED, "latitude_band": f"{SAMPLE_LAT} S to the pole, uniform by area",
           "window": {"start_utc": A.START_UTC, "hours": n}, "bearing_step_deg": A.BEARING_STEP, "reach_km": A.FAR_MAX_M / 1000.0,
           "short_cut": {"what": "Sun and Earth are taken from the Moon's centre (SPICE spkpos, LT+S, MOON_ME) and the point's "
                                 "position is subtracted; the exact per-point call (spkcpo) is used for the named points",
                         "largest_direction_difference_deg": round(worst, 7)},
           "against_the_maps": {}, "smooth_moon": {}, "seconds": None}
    for b in body:
        key = b.lower()
        out["against_the_maps"][key] = {f"{rule}_{h:g}m": corr(ours[(b, h, rule)], maps[b]) for h in heights for rule in ("any", "centre")}
        out["smooth_moon"][key] = corr(smooth[b], maps[b])
        d = ours[(b, 0.0, "any")] - maps[b]
        idx = np.argsort(-np.abs(d))[:8]
        out["against_the_maps"][key]["largest_differences_any_0m"] = [
            {"lat": round(float(lat[i]), 4), "lon": round(float(lon[i]), 4), "ours": round(float(ours[(b, 0.0, "any")][i]), 1),
             "map": round(float(maps[b][i]), 1), "ours_at_2m": round(float(ours[(b, 2.0, "any")][i]), 1)} for i in idx]
        out["against_the_maps"][key]["height_effect"] = {
            "what": "any part of the disc, 2 m minus 0 m, percentage points", "mean": round(float((ours[(b, 2.0, "any")] - ours[(b, 0.0, "any")]).mean()), 2),
            "largest": round(float((ours[(b, 2.0, "any")] - ours[(b, 0.0, "any")]).max()), 1),
            "share_of_points_over_5": round(float(((ours[(b, 2.0, "any")] - ours[(b, 0.0, "any")]) > 5).mean()), 3)}
        for nm, st in out["against_the_maps"][key].items():
            if isinstance(st, dict) and "r" in st:
                log(f"{key:5s} {nm:11s} r {st['r']:.4f} bias {st['bias']:+.2f} mean |d| {st['mean_abs_diff']:.2f} rms {st['rms']:.2f} "
                    f"largest {st['largest_abs_diff']:.1f} within 5: {100 * st['share_within_5']:.0f} %")
        log(f"{key:5s} smooth Moon  r {out['smooth_moon'][key]['r']:.4f} mean |d| {out['smooth_moon'][key]['mean_abs_diff']:.2f}")
    out["seconds"], out["peak_mb"] = round(time.time() - t0, 1), A.peak_mb()
    np.savez_compressed(os.path.join(CK, "sample_points.npz"), lat=lat, lon=lon, map_sun=maps["SUN"], map_earth=maps["EARTH"],
                        **{f"{b.lower()}_{rule}_{h:g}m": ours[(b, h, rule)] for b in body for h in heights for rule in ("any", "centre")})
    log(f"sample: {time.time() - t0:.0f} s, peak {A.peak_mb()} MB; short cut error {worst:.2e} deg")
    return dump("sample", out)


# ------------------------------------------------------------------------------------------------ check 3
def step_horizons(log=print) -> Dict:
    sys.path.insert(0, os.path.join(A.ROOT, "tools", "comms"))
    import earth_link as E
    V = json.load(open(os.path.join(A.CACHE, "values.json"), encoding="utf-8"))["points"]["connecting_ridge"]
    lat, lon, alt_km = V["lat"], V["lon"], round(V["height_m"] / 1000.0, 4)
    E.fetch_kernels()
    sp = E.furnsh_all()
    la, lo = math.radians(lat), math.radians(lon)
    P = np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)]) * (E.R_MOON_M / 1000.0 + alt_km)
    east, north, up = E.enu(lat, lon)
    out = {"site": {"lat": lat, "east_lon": lon, "alt_km_above_1737.4": alt_km}, "bodies": {}, "largest": {}}
    worst_el = worst_az = worst_own = 0.0
    for name, code in (("sun", "10"), ("earth", "399")):
        q = {"format": "text", "COMMAND": f"'{code}'", "OBJ_DATA": "'NO'", "MAKE_EPHEM": "'YES'", "EPHEM_TYPE": "'OBSERVER'",
             "CENTER": "'coord@301'", "COORD_TYPE": "'GEODETIC'", "SITE_COORD": "'%.6f,%.6f,%.4f'" % (lon, lat, alt_km),
             "START_TIME": "'2026-11-14'", "STOP_TIME": "'2027-11-09'", "STEP_SIZE": "'120d'", "QUANTITIES": "'4'",
             "APPARENT": "'AIRLESS'", "ANG_FORMAT": "'DEG'", "CSV_FORMAT": "'YES'"}
        url = HORIZONS_URL + "?" + urllib.parse.urlencode(q, safe="',@")
        raw = os.path.join(CK, f"horizons_{name}.txt")
        if not os.path.isfile(raw):
            os.makedirs(CK, exist_ok=True)
            with urllib.request.urlopen(url, timeout=120) as r:
                open(raw, "wb").write(r.read())
            time.sleep(2.0)
        lines = open(raw, encoding="utf-8", errors="replace").read().splitlines()
        i0, i1 = lines.index("$$SOE"), lines.index("$$EOE")
        header = [h.strip() for h in lines[i0 - 2].split(",")]
        az_k = next(k for k, h in enumerate(header) if h.startswith("Azi"))
        el_k = next(k for k, h in enumerate(header) if h.startswith("Elev"))
        t_k = next(k for k, h in enumerate(header) if h.startswith("Date"))
        rows = []
        for ln in lines[i0 + 1:i1]:
            c = [x.strip() for x in ln.split(",")]
            et = sp.str2et(c[t_k].replace("A.D. ", "") + " UTC")
            st, _ = sp.azlcpo("ELLIPSOID", name.upper(), et, "LT+S", False, True, P, "MOON", "MOON_ME")
            az, el = math.degrees(st[1]) % 360.0, math.degrees(st[2])
            v, _ = sp.spkcpo(name.upper(), et, "MOON_ME", "OBSERVER", "LT+S", P, "MOON", "MOON_ME")
            v = np.asarray(v[:3])
            el2 = math.degrees(math.asin(float(v @ up) / float(np.linalg.norm(v))))          # the atlas's own formula
            az2 = math.degrees(math.atan2(float(v @ east), float(v @ north))) % 360.0
            h_az, h_el = float(c[az_k]), float(c[el_k])
            d_az = ((az - h_az + 180.0) % 360.0 - 180.0) * math.cos(math.radians(h_el))
            rows.append({"utc": c[t_k], "horizons_az": h_az, "horizons_el": h_el, "ours_az": round(az, 6), "ours_el": round(el, 6),
                         "d_az_cos_el_deg": round(d_az, 7), "d_el_deg": round(el - h_el, 7),
                         "atlas_formula_d_el_deg": round(el2 - h_el, 7),
                         "atlas_formula_d_az_cos_el_deg": round(((az2 - h_az + 180.0) % 360.0 - 180.0) * math.cos(math.radians(h_el)), 7)})
            worst_el, worst_az = max(worst_el, abs(el - h_el)), max(worst_az, abs(d_az))
            worst_own = max(worst_own, abs(el2 - h_el), abs(rows[-1]["atlas_formula_d_az_cos_el_deg"]))
        out["bodies"][name] = {"url": url, "rows": rows,
                               "horizons_header": [ln.strip() for ln in lines[:i0] if "Center pole" in ln or "Target body" in ln
                                                   or "Center radii" in ln or "Center geodetic" in ln][:4]}
        log(f"{name}: " + "; ".join(f"{r['utc']} d_el {r['d_el_deg']:+.6f} d_az {r['d_az_cos_el_deg']:+.6f}" for r in rows))
    out["largest"] = {"d_el_deg": round(worst_el, 7), "d_az_cos_el_deg": round(worst_az, 7),
                      "atlas_formula_deg": round(worst_own, 7),
                      "note": "ours: SPICE azlcpo from the point on the 1737.4 km sphere, LT+S, de440s, MOON_ME (the DE440 mean-Earth "
                              "frame); Horizons: DE441, its MEAN_ME pole. 'atlas formula' is the elevation and azimuth as "
                              "atlas.py works them out (spkcpo, then local east, north, up)"}
    log(f"largest: elevation {worst_el:.7f} deg, azimuth x cos(el) {worst_az:.7f} deg; the atlas's own formula {worst_own:.7f} deg")
    return dump("horizons", out)


# ------------------------------------------------------------------------------------------------ checks 4, 5, 6, 8, 10
def step_published(log=print) -> Dict:
    import rasterio
    pub = json.load(open(PUBLISHED, encoding="utf-8"))
    T = pub["pena_asensio_table3"]
    earth = A.avg_map(A.EARTH)
    out = {"table3": {"source": {k: T[k] for k in ("cited", "url", "read")}, "rows": []}}
    with rasterio.open(EARTH240) as e240, rasterio.open(A.SLOPE) as d80:
        out["table3"]["earth_240m_file"] = {"file": os.path.basename(EARTH240), "size": [e240.width, e240.height],
                                            "pixel_m": e240.transform.a, "dtype": e240.dtypes[0],
                                            "sha256": A.sha256(EARTH240)}
        for pid, region, la, lo, dn in T["rows"]:
            lat = -(la[0] + la[1] / 60.0 + la[2] / 3600.0)
            lon = (lo[0] + lo[1] / 60.0 + lo[2] / 3600.0) * (1.0 if lo[3] == "E" else -1.0) % 360.0
            x, y = A.xy_of(lat, lon)
            r240, c240 = e240.index(x, y)
            v240 = float(e240.read(1, window=rasterio.windows.Window(c240, r240, 1, 1))[0, 0])
            nb = e240.read(1, window=rasterio.windows.Window(c240 - 1, r240 - 1, 3, 3)).astype(float)
            e120 = 100.0 * float(A.avg_at(earth, x, y))
            rec = {"id": pid, "region": region, "lat": round(lat, 6), "lon": round(lon, 6), "published_dn": dn,
                   "published_pct": round(dn * 0.004, 2), "map_240m_nearest_pixel": v240, "map_240m_neighbours": nb.ravel().tolist(),
                   "map_120m_bilinear_pct": round(e120, 2), "slope_80m_nearest_deg": None}
            col, row = A.px80(x, y)
            rec["slope_80m_nearest_deg"] = round(float(d80.read(1, window=rasterio.windows.Window(int(round(col)), int(round(row)), 1, 1))[0, 0]), 2)
            tp = tile_path(T["tile_of_region"][region])
            if os.path.isfile(tp):
                with rasterio.open(tp) as ds:
                    rr, cc = ds.index(x, y)
                    inside = 0 <= rr < ds.height and 0 <= cc < ds.width
                    rec["tile"] = T["tile_of_region"][region]
                    if inside:
                        rec["slope_5m_nearest_deg"] = round(float(ds.read(1, window=rasterio.windows.Window(cc, rr, 1, 1))[0, 0]), 2)
                        for R in (25.0, 50.0, 100.0):
                            v = disc_values(ds, x, y, R)
                            rec[f"slope_5m_max_within_{R:g}m_deg"] = round(float(np.nanmax(v)), 2)
                            rec[f"share_under_5deg_within_{R:g}m"] = round(float((v[np.isfinite(v)] < 5.0).mean()), 3)
                    else:
                        rec["slope_5m_nearest_deg"] = None
            else:
                rec["tile"], rec["slope_5m_nearest_deg"] = None, None
            out["table3"]["rows"].append(rec)
            log(f"{pid:5d} {region:7s} Earth: printed {dn:5d} ({rec['published_pct']:5.2f} %), 240 m pixel {v240:8.1f}, 120 m {e120:5.2f} % | "
                f"slope 5 m {rec.get('slope_5m_nearest_deg')} (max in 50 m {rec.get('slope_5m_max_within_50m_deg')}, in 100 m "
                f"{rec.get('slope_5m_max_within_100m_deg')}), 80 m {rec['slope_80m_nearest_deg']}")
    # IM-1: height, slope, the pin
    I = pub["im1"]
    with rasterio.open(A.DEM) as dz, rasterio.open(A.SLOPE) as d80:
        def height(lat, lon):
            x, y = A.xy_of(lat, lon)
            col, row = A.px80(x, y)
            c0, r0 = int(math.floor(col)), int(math.floor(row))
            if not (0 <= c0 < A.N80 - 1 and 0 <= r0 < A.N80 - 1):
                return None
            zs = dz.read(1, window=rasterio.windows.Window(c0, r0, 2, 2)).astype(float)
            fu, fv = col - c0, row - r0
            return float((zs[0, 0] * (1 - fu) + zs[0, 1] * fu) * (1 - fv) + (zs[1, 0] * (1 - fu) + zs[1, 1] * fu) * fv)
        lat, lon = I["lat"], I["lon"]
        x, y = A.xy_of(lat, lon)
        la2, lo2 = A.latlon_of(x, y)
        wpx = A.PX * A.FACTOR
        wc, wr = int(math.floor((x + A.HALF) / wpx)), int(math.floor((A.HALF - y) / wpx))
        cx, cy = -A.HALF + (wc + 0.5) * wpx, A.HALF - (wr + 0.5) * wpx
        col, row = A.px80(x, y)
        near_slope = float(d80.read(1, window=rasterio.windows.Window(int(round(col)), int(round(row)), 1, 1))[0, 0])
        v100 = disc_values(d80, x, y, 100.0)
        wrong = {"longitude -lon": (lat, -lon % 360.0), "longitude 180 - lon": (lat, (180.0 - lon) % 360.0),
                 "longitude lon + 180": (lat, (lon + 180.0) % 360.0), "longitude 90 - lon (x and y swapped)": (lat, (90.0 - lon) % 360.0)}
        h0 = height(lat, lon)
        dlat = 1000.0 / (math.pi * 1737400.0 / 180.0)
        out["im1"] = {"source": {k: I[k] for k in ("cited", "url", "quote", "read")},
                      "published": {"lat": lat, "lon": lon, "elevation_m": I["elevation_m"], "slope_deg": I["slope_deg"]},
                      "height_m": round(h0, 1), "height_minus_published_m": round(h0 - I["elevation_m"], 1),
                      "slope_nearest_pixel_deg": round(near_slope, 2), "slope_max_within_100m_deg": round(float(np.nanmax(v100)), 2),
                      "slope_mean_within_100m_deg": round(float(np.nanmean(v100)), 2),
                      "round_trip_deg": [abs(float(la2) - lat), abs((float(lo2) - lon + 180.0) % 360.0 - 180.0)],
                      "web_pixel": {"col": wc, "row": wr, "centre_to_position_m": round(math.hypot(cx - x, cy - y), 1)},
                      "distance_to_grid_edge_km": round(min(A.HALF - abs(x), A.HALF - abs(y)) / 1000.0, 2),
                      "heights_1km_away_m": {k: (None if (h := height(lat + a, lon + b)) is None else round(h, 1)) for k, (a, b) in
                                             {"north": (dlat, 0.0), "south": (-dlat, 0.0), "east": (0.0, dlat / math.cos(math.radians(lat))),
                                              "west": (0.0, -dlat / math.cos(math.radians(lat)))}.items()},
                      "wrong_positions": {k: {"height_m": (None if (h := height(*ll)) is None else round(h, 1)),
                                              "off_published_m": (None if h is None else round(h - I["elevation_m"], 1))}
                                          for k, ll in wrong.items()}}
        log("IM-1: " + json.dumps({k: out["im1"][k] for k in ("height_m", "height_minus_published_m", "slope_nearest_pixel_deg",
                                                              "slope_max_within_100m_deg", "round_trip_deg", "web_pixel",
                                                              "heights_1km_away_m", "wrong_positions")}))
        # IM-2: a reading
        src = A.load_sites()
        L2 = next(L for L in src["landings"] if L["id"] == "im2_athena")
        x, y = A.xy_of(L2["lat"], L2["lon"])
        col, row = A.px80(x, y)
        v100 = disc_values(d80, x, y, 100.0)
        out["im2"] = {"published": L2["published"], "source": L2["source"],
                      "slope_nearest_pixel_deg": round(float(d80.read(1, window=rasterio.windows.Window(int(round(col)), int(round(row)), 1, 1))[0, 0]), 2),
                      "slope_max_within_100m_deg": round(float(np.nanmax(v100)), 2), "height_m": round(height(L2["lat"], L2["lon"]), 1),
                      "note": "the lander lies in a 20 m crater; one 80 m pixel cannot show it, and no 5 m tile covers the place"}
        log("IM-2: " + json.dumps({k: out["im2"][k] for k in ("slope_nearest_pixel_deg", "slope_max_within_100m_deg", "height_m")}))
    return dump("published", out)


# ------------------------------------------------------------------------------------------------ check 7
def step_inout(log=print) -> Dict:
    from scipy.stats import mannwhitneyu
    d = np.load(os.path.join(A.CACHE, "web_layers.npz"))
    f8, sun, earth = d["flat_8"].astype(float), d["sun"].astype(float), d["earth"].astype(float)
    n = f8.shape[0]
    wpx = A.PX * A.FACTOR
    xc = -A.HALF + (np.arange(n) + 0.5) * wpx
    yc = A.HALF - (np.arange(n) + 0.5) * wpx
    X, Y = np.meshgrid(xc, yc)
    lat = -(90.0 - np.degrees(2.0 * np.arctan(np.hypot(X, Y) / (2.0 * 1_737_400.0))))
    ok = np.isfinite(f8) & np.isfinite(sun) & np.isfinite(earth)
    src = A.load_sites()

    def compare(regions) -> Dict:
        inside = np.zeros_like(ok)
        for reg in regions:
            x0, y0, x1, y1 = reg["rect_xy_m"]
            inside |= (X >= x0) & (X <= x1) & (Y >= y0) & (Y <= y1)
        inside &= ok
        band = (lat[inside].min(), lat[inside].max())
        outside = ok & ~inside & (lat >= band[0]) & (lat <= band[1])
        res = {"regions_used": [r["name"] for r in regions], "latitude_band": [round(float(band[0]), 3), round(float(band[1]), 3)],
               "pixels_inside": int(inside.sum()), "pixels_outside": int(outside.sum()), "scores": {}}
        for name, w in (("equal weights, 8 deg (the reference's check)", (1, 1, 1)), ("default weights 4 : 3 : 3, 8 deg", A.WEIGHTS)):
            S = A.score(f8, sun, earth, w)
            a, b = S[inside], S[outside]
            u = mannwhitneyu(a, b, alternative="two-sided")
            res["scores"][name] = {"auc": round(float(u.statistic) / (a.size * b.size), 4), "rank_sum_p": float(u.pvalue),
                                   "median_inside": round(float(np.median(a)), 2), "median_outside": round(float(np.median(b)), 2),
                                   "share_at_least_50_inside": round(float((a >= 50).mean()), 4),
                                   "share_at_least_50_outside": round(float((b >= 50).mean()), 4)}
            log(f"{len(regions)} regions, {name}: AUC {res['scores'][name]['auc']:.3f}, p {u.pvalue:.2e}; medians {np.median(a):.1f} "
                f"inside, {np.median(b):.1f} outside; >= 50: {100 * (a >= 50).mean():.1f} % against {100 * (b >= 50).mean():.1f} %")
        res["criteria_medians"] = {k: {"inside": round(float(np.median(v[inside])), 2), "outside": round(float(np.median(v[outside])), 2)}
                                   for k, v in (("flat_8", f8), ("sun", sun), ("earth", earth))}
        log(f"inside {inside.sum()} pixels, outside {outside.sum()}, band {band[0]:.2f} to {band[1]:.2f}; criteria medians {res['criteria_medians']}")
        return res

    regions = src.get("regions", [])
    out = {"pixel_m": wpx, **compare(regions),
           "regions_missing": [m.get("name", m) if isinstance(m, dict) else m for m in src.get("regions_missing", [])]}
    if any(r["id"] == "mons_mouton_plateau" for r in regions):    # PREREG7 section 27: also the eight held on 4 December
        out["eight_regions_without_mons_mouton_plateau"] = compare([r for r in regions if r["id"] != "mons_mouton_plateau"])
    out["note"] = ("Neighbouring pixels are not independent (each flat value is taken over a 1 km disc, pixels are 800 m), so "
                   "the rank-sum p-value overstates the evidence; read the area under the curve. 'Inside' is the extent of each "
                   "USGS 1 km grid (a rectangle), not NASA's outline.")
    return dump("inout", out)


# ------------------------------------------------------------------------------------------------ results
def judge() -> Dict:
    """Each check's numbers and its verdict against TOL, from the step files."""
    V = json.load(open(os.path.join(A.CACHE, "values.json"), encoding="utf-8"))
    W = json.load(open(os.path.join(A.CACHE, "when.json"), encoding="utf-8"))
    pub = json.load(open(PUBLISHED, encoding="utf-8"))
    S, H, P, IO = load("sample"), load("horizons"), load("published"), load("inout")
    out = {}
    for key, body in (("1_sun_named", "sun"), ("2_earth_named", "earth")):
        rows = {i: {"map": round(V["points"][i][body], 2), "ours_any_part_0m": w["share_pct"][f"{body}_any_part_0m"],
                    "difference": round(w["share_pct"][f"{body}_any_part_0m"] - V["points"][i][body], 2),
                    "ours_any_part_2m": w["share_pct"][f"{body}_any_part_2m"], "ours_any_part_2.5m": w["share_pct"][f"{body}_any_part_2.5m"],
                    "ours_centre_0m": w["share_pct"][f"{body}_centre_0m"], "ours_centre_2.5m": w["share_pct"][f"{body}_centre_2.5m"]}
                for i, w in W["points"].items()}
        d = [abs(r["difference"]) for r in rows.values()]
        out[key] = {"points": rows, "mean_abs_difference": round(float(np.mean(d)), 2), "largest_abs_difference": max(d),
                    "points_outside_5": [i for i, r in rows.items() if abs(r["difference"]) > 5.0],
                    "pass": bool(max(d) <= 5.0 and np.mean(d) <= 3.0)}
    if S:
        for key, body in (("1b_sun_sample", "sun"), ("2b_earth_sample", "earth")):
            st = S["against_the_maps"][body]["any_0m"]
            out[key] = {"result": st, "also": {k: v for k, v in S["against_the_maps"][body].items() if k != "any_0m"},
                        "smooth_moon": S["smooth_moon"][body], "reference_tool": pub["reference_tool"]["check7"][body],
                        "pass": bool(st["r"] >= 0.97 and abs(st["bias"]) <= 3.0 and st["mean_abs_diff"] <= 4.0)}
    if H:
        out["3_horizons"] = {"result": H["largest"], "site": H["site"], "epochs": {b: [r["utc"] for r in v["rows"]] for b, v in H["bodies"].items()},
                             "horizons_header": H["bodies"]["sun"]["horizons_header"],
                             "pass": bool(H["largest"]["d_el_deg"] <= 0.001 and H["largest"]["d_az_cos_el_deg"] <= 0.001)}
    if P:
        rows = P["table3"]["rows"]
        have = [r for r in rows if r.get("slope_5m_nearest_deg") is not None]
        under = [r for r in have if r["slope_5m_nearest_deg"] < 5.0]
        out["4_published_slope"] = {
            "points_with_a_tile": len(have), "under_5deg_at_the_point": len(under),
            "not_under": [{"id": r["id"], "region": r["region"], "slope_5m_deg": r["slope_5m_nearest_deg"]} for r in have if r not in under],
            "largest_slope_at_a_point_deg": max(r["slope_5m_nearest_deg"] for r in have),
            "points_with_all_ground_within_100m_under_5deg": sum(1 for r in have if r["slope_5m_max_within_100m_deg"] < 5.0),
            "points_with_all_ground_within_50m_under_5deg": sum(1 for r in have if r["slope_5m_max_within_50m_deg"] < 5.0),
            "slope_80m_at_the_same_points_deg": {"median": float(np.median([r["slope_80m_nearest_deg"] for r in have])),
                                                 "largest": max(r["slope_80m_nearest_deg"] for r in have),
                                                 "over_8deg": [r["id"] for r in have if r["slope_80m_nearest_deg"] >= 8.0]},
            "regions": sorted({r["region"] for r in have}),
            "pass": bool(len(have) == 20 and len(under) >= 18)}
        I = P["im1"]
        out["5_height"] = {"ours_m": I["height_m"], "published_m": I["published"]["elevation_m"], "difference_m": I["height_minus_published_m"],
                           "pass": bool(abs(I["height_minus_published_m"]) <= 20.0)}
        wrong_ok = all(w["off_published_m"] is None or abs(w["off_published_m"]) > 100.0 for w in I["wrong_positions"].values())
        out["6_pin"] = {"round_trip_deg": I["round_trip_deg"], "web_pixel": I["web_pixel"], "wrong_positions": I["wrong_positions"],
                        "heights_1km_away_m": I["heights_1km_away_m"], "distance_to_grid_edge_km": I["distance_to_grid_edge_km"],
                        "pass": bool(max(I["round_trip_deg"]) < 1e-6 and I["web_pixel"]["centre_to_position_m"] <= 566.0 and wrong_ok
                                     and abs(I["height_minus_published_m"]) <= 20.0)}
        out["8_landing_slope"] = {"im1": {"ours_nearest_pixel_deg": I["slope_nearest_pixel_deg"], "published_deg": I["published"]["slope_deg"],
                                          "ours_mean_within_100m_deg": I["slope_mean_within_100m_deg"],
                                          "ours_max_within_100m_deg": I["slope_max_within_100m_deg"]},
                                  "im2_reading": P["im2"], "pass": bool(abs(I["slope_nearest_pixel_deg"] - I["published"]["slope_deg"]) <= 2.5)}
        exact = [r for r in rows if r["map_240m_nearest_pixel"] == r["published_dn"]]
        close = [r for r in rows if abs(r["map_120m_bilinear_pct"] - r["published_pct"]) <= 2.5]
        d120 = [r["map_120m_bilinear_pct"] - r["published_pct"] for r in rows]
        out["10_earth_map_published"] = {
            "a_nearest_pixel_equal": len(exact), "a_not_equal": [{"id": r["id"], "printed": r["published_dn"], "pixel": r["map_240m_nearest_pixel"],
                                                                 "printed_among_the_nine_nearest": r["published_dn"] in r["map_240m_neighbours"]}
                                                                for r in rows if r not in exact],
            "b_within_2.5": len(close), "b_mean_abs_difference": round(float(np.mean(np.abs(d120))), 2),
            "b_largest_abs_difference": round(float(np.max(np.abs(d120))), 2),
            "b_r": round(float(np.corrcoef([r["map_120m_bilinear_pct"] for r in rows], [r["published_pct"] for r in rows])[0, 1]), 4),
            "pass": bool(len(exact) >= 17 and len(close) >= 18)}
    if IO:
        st = IO["scores"]["equal weights, 8 deg (the reference's check)"]
        out["7_inside_outside"] = {"result": st, "default_weights": IO["scores"]["default weights 4 : 3 : 3, 8 deg"],
                                   "pixels_inside": IO["pixels_inside"], "pixels_outside": IO["pixels_outside"],
                                   "latitude_band": IO["latitude_band"], "regions_used": IO["regions_used"],
                                   "regions_missing": IO["regions_missing"], "criteria_medians": IO["criteria_medians"],
                                   "reference_tool": pub["reference_tool"]["check5"], "note": IO["note"], "pass": bool(st["auc"] >= 0.55)}
        e8 = IO.get("eight_regions_without_mons_mouton_plateau")
        if e8:
            out["7_inside_outside"]["eight_regions_without_mons_mouton_plateau"] = {
                "result": e8["scores"]["equal weights, 8 deg (the reference's check)"],
                "default_weights": e8["scores"]["default weights 4 : 3 : 3, 8 deg"],
                "pixels_inside": e8["pixels_inside"], "pixels_outside": e8["pixels_outside"], "latitude_band": e8["latitude_band"]}
            out["7_inside_outside"]["update_10_dec_2026"] = (
                "The text of this check was fixed on 4 December, when Mons Mouton Plateau could not be downloaded. On 10 December "
                "the owner downloaded NASA's outlines by hand; the region's 1 km grid was rebuilt from its outline with the rule "
                "that gives each of the eight USGS grids exactly (PREREG7 section 27), and the check now uses all nine regions. "
                "The tolerance is unchanged. The result for the eight regions alone is given beside it; with eight regions the "
                "4 December run gave an area under the curve of 0.4622.")
    ref = pub["reference_tool"]["table4"]
    rows = {}
    for i, r in ref.items():
        v = V["points"][i]
        ours = {"flat": round(v["flat"]["8"], 1), "sun": round(v["sun"], 1), "earth": round(v["earth"], 1), "score": round(v["score"]["8"], 1)}
        diff = {k: round(ours[k] - r[k], 1) for k in r}
        rows[i] = {"ours": ours, "reference": r, "difference": diff,
                   "agrees": bool(abs(diff["flat"]) <= 2 and abs(diff["sun"]) <= 0.5 and abs(diff["earth"]) <= 0.5 and abs(diff["score"]) <= 1)}
    out["9_table4"] = {"points": rows, "order_ours": sorted(rows, key=lambda i: -rows[i]["ours"]["score"]),
                       "order_reference": sorted(rows, key=lambda i: -rows[i]["reference"]["score"]),
                       "pass": bool(all(r["agrees"] for r in rows.values()))}
    return out


CHECK_TITLES = {
    "1_sun_named": "Sunlight at the named points: our skylines against the long-term map",
    "2_earth_named": "Earth in view at the named points: our skylines against the long-term map",
    "1b_sun_sample": "Sunlight at 500 random points: our skylines against the long-term map",
    "2b_earth_sample": "Earth in view at 500 random points: our skylines against the long-term map",
    "3_horizons": "Where the Sun and the Earth stand in the sky: ours against JPL Horizons",
    "4_published_slope": "Published slopes: the 20 best points of Peña-Asensio et al. lie on ground under 5 degrees",
    "5_height": "A published height: the IM-1 landing position",
    "6_pin": "A pin on the map: the IM-1 landing position",
    "7_inside_outside": "The score inside NASA's regions against outside",
    "8_landing_slope": "Slope where IM-1 and IM-2 came down",
    "9_table4": "Our five points beside the reference tool's table",
    "10_earth_map_published": "The Earth map against the numbers printed by Peña-Asensio et al.",
}


def step_results(log=print) -> Dict:
    doc = json.load(open(RESULT, encoding="utf-8")) if os.path.isfile(RESULT) else {}
    fixed = doc.get("checks_fixed_before_run")
    if not fixed:
        raise SystemExit("run `checks.py fix` first: the tolerances must be in the results file before the comparisons")
    if fixed["tolerances"] != json.loads(json.dumps(TOL)):
        raise SystemExit("TOL in checks.py differs from the tolerances fixed in the results file on " + fixed["written"]
                         + ": a tolerance is not edited after the run")
    src = A.load_sites()
    V = json.load(open(os.path.join(A.CACHE, "values.json"), encoding="utf-8"))
    Rb = json.load(open(os.path.join(A.CACHE, "robust.json"), encoding="utf-8"))
    W = json.load(open(os.path.join(A.CACHE, "when.json"), encoding="utf-8"))
    J = judge()
    checks = [{"id": k, "title": CHECK_TITLES[k], **TOL[k], **({"run": True, **J[k]} if k in J else {"run": False})} for k in TOL]
    pts = []
    for p in A.all_points(src):
        v, w = V["points"][p["id"]], W["points"][p["id"]]
        pts.append({"id": p["id"], "name": p["name"], "lat": p["lat"], "lon": p["lon"], "source": p["source"],
                    "confirmed": str(p["source"].get("confirmed")).lower() == "true", "xy_m": v["xy_m"], "height_m": round(v["height_m"], 1),
                    "flat_within_1km": {k: round(x, 2) for k, x in v["flat"].items()},
                    "flat_within_2km": {f"{L:g}": round(v["within_2000m"][f"flat_{L:g}"], 2) for L in A.LIMITS},
                    "mean_slope_deg": round(v["within_1000m"]["mean_slope_deg"], 3), "median_slope_deg": round(v["within_1000m"]["median_slope_deg"], 3),
                    "slope_pixels": v["within_1000m"]["pixels"], "sun": round(v["sun"], 2), "earth": round(v["earth"], 2),
                    "score": {k: round(x, 2) for k, x in v["score"].items()},
                    "hourly": {"share_pct": w["share_pct"], "both_pct": w["both_pct"], "longest": w["longest"], "at_start": w["at_start"],
                               "far_field": w["far_field"], "months": w["months"]}})
    fine, sweep, trace = load("fine"), load("sweep"), load("trace")
    passed = [c["id"] for c in checks if c.get("pass") is True]
    failed = [c["id"] for c in checks if c.get("pass") is False]
    out = {
        "experiment": "E67", "task": "B-133 (cut 2)", "made": time.strftime("%Y-%m-%d %H:%M local"),
        "status": "descriptive (PREREG7 section 8): no hypothesis, decides nothing in sections 4 and 5 of PREREG7",
        "what": "A site atlas of the lunar south pole to 80 S: for a point, how much nearby ground is gentle, how much of the "
                "time the Sun is up and how much of the time the Earth is in view (long-term averages), a score from the "
                "three, and hour-by-hour windows from 14 Nov 2026. It is not NASA's site selection; NASA has not named the "
                "Moon Base site in the documents we read.",
        "prior_work": [
            "Mazarico, E., Neumann, G. A., Smith, D. E., Zuber, M. T., Torrence, M. H., 2011, Illumination conditions of the lunar "
            "polar regions using LOLA topography, Icarus 211, 1066-1081, doi:10.1016/j.icarus.2010.10.030 (the two long-term maps)",
            "Barker, M. K. et al., 2021, Improved LOLA elevation maps for south pole landing sites, Planetary and Space Science 203, "
            "105119, doi:10.1016/j.pss.2020.105119 (the 5 m site tiles, PGDA product 78)",
            "Barker, M. K. et al., 2023, A New View of the Lunar South Pole from LOLA, Planetary Science Journal 4, 183, "
            "doi:10.3847/PSJ/acf3e1 (the 80 m and 240 m models and the 80 m slope, PGDA product 90)",
            "Peña-Asensio, E., Neira-Acosta, A.-S., Sánchez-Lozano, J. M., 2025, Acta Astronautica 226, 469-478, arXiv:2406.19863 "
            "(a multi-criteria ranking of candidate points; the Nobile Rim 2 point and Table 3)",
            "McClernan, M. T., 2024, Down Selected Artemis III Candidate Landing Site Navigational Grids, USGS data release, "
            "doi:10.5066/P1MEQ6UK (the region grids)",
            "A. Duyar, NEURON Lunar Navigator, NASA Space Apps Challenge 2026 (a published tool with the same three criteria and "
            "the same 40,000-scenario table; ours is an independent implementation from the NASA products, set beside it in "
            "check 9; none of its code or data files is used)"],
        "definitions": {**A.DEFS, "confirmed": "a point is 'confirmed' when we opened the primary source of its position ourselves; "
                        "three of the five published points are not (their sources refused our browser) and carry a position "
                        "transcribed by a third party"},
        "sources": {**A.SOURCES, "regions": A.USGS, "tiles_5m": (fine or {}).get("tiles"),
                    "pgda_products": {"69": "Lunar Polar Illumination: the long-term Sun and Earth maps (Mazarico et al. 2011)",
                                      "78": "LOLA 5 m site tiles, 27 tiles (Barker et al. 2021)",
                                      "90": "A New View of the Lunar South Pole from LOLA: 240 m to 10 m models and slope maps (Barker et al. 2023)"}},
        "checks_fixed_before_run": fixed,
        "checks": checks, "checks_passed": passed, "checks_failed": failed,
        "points": pts,
        "tables": Rb.get("tables"),
        "regions": {"values": {k: {kk: vv for kk, vv in v.items() if kk != "cell_values"} for k, v in V["regions"].items()},
                    "robustness": Rb.get("regions"), "missing": src.get("regions_missing", []), "source": src.get("regions_source")},
        "landings": [{**L, **{k: V["landings"][L["id"]][k] for k in ("xy_m", "height_m", "slope_at_point_deg", "sun", "earth")}}
                     for L in src.get("landings", [])],
        "fine_5m": fine, "disc_sweep": sweep, "flat_ground_trace": trace,
        "hourly_window": {k: W[k] for k in ("start_utc", "hours", "months", "synodic_month_h", "window_hours", "bearing_step_deg",
                                            "reach_km", "height_m", "reference_height_m", "map_height_m", "far_field")},
        "limits": [
            "80 m slopes understate roughness at lander scale: one pixel cannot show a boulder or a 20 m crater. Both Intuitive "
            "Machines landers came down on ground the 80 m map calls gentle to moderate and both ended on their sides.",
            "The 5 m slopes are slopes of a surface that is about 90 % interpolated between laser tracks (Barker et al. 2021).",
            "The long-term maps are for ground level; a mast changes the answer on a crest by tens of points (checks 1 and 1b).",
            "The hourly series use the 80 m model only (no 5 m near field) and one year from 14 Nov 2026; the maps average "
            "18.6 years.",
            "Three of the five published points have positions we could not confirm at their primary source.",
            "All nine of NASA's regions are present. USGS's grid file for Mons Mouton Plateau sits behind a captcha; its grid "
            "is rebuilt from NASA's outline (downloaded by hand) with the rule that gives the other eight USGS grids exactly.",
            "A region's extent here is the rectangle of its USGS grid, not NASA's outline."],
        "not_done": ["logistics terms per site (part 6 of the task: after E60 and E61)",
                     "the 2022 list of 13 regions (no primary source for outlines found)",
                     "5 m values for regions as a whole (tiles for Malapert Massif and Mons Mouton not downloaded)"],
    }
    with open(RESULT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1, ensure_ascii=False, allow_nan=False)
    log(f"results: {len(checks)} checks, passed {passed}, failed {failed}, not run {[c['id'] for c in checks if not c['run']]}; "
        f"{os.path.getsize(RESULT) / 1024:.0f} kB")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    steps = {"fix": step_fix, "fine": step_fine, "sweep": step_sweep, "trace": step_trace, "sample": step_sample,
             "horizons": step_horizons, "published": step_published, "inout": step_inout, "results": step_results}
    ap.add_argument("cmd", choices=list(steps))
    ap.add_argument("--max-seconds", type=float, default=520.0)
    a = ap.parse_args()
    faulthandler.dump_traceback_later(a.max_seconds, exit=True)
    steps[a.cmd]()
