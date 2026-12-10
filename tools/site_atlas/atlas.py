"""B-133 / E67: the south-pole site atlas ("where could a base stand, and when is there light and Earth").

    python tools/site_atlas/atlas.py layers     # the map layers on the web grid          -> data/site_atlas/
    python tools/site_atlas/atlas.py values     # per-site values, score, region values   -> .cache/site_atlas/values.json
    python tools/site_atlas/atlas.py robust     # 40,000 scenarios, rank probabilities    -> .cache/site_atlas/robust.json
    python tools/site_atlas/atlas.py when       # skylines and hour-by-hour Sun and Earth -> .cache/site_atlas/when.json
    python tools/site_atlas/atlas.py pack       # sites.json, regions.json, when files, README -> data/site_atlas/

Data (all public NASA products, downloaded once into .cache; nothing is taken from another tool's files):
  DEM      LOLA LDEM_80S_80MPP_ADJ.TIF, 80 m, south polar stereographic on the 1737.4 km sphere, to 80 S
           (PGDA product 90, https://pgda.gsfc.nasa.gov/data/LOLA_20mpp/; Barker et al. 2023, PSJ 4:183,
           doi:10.3847/PSJ/acf3e1; heights in m above the sphere). The 5 m site tiles are another product, 78
           (Barker et al. 2021, PSS 203:105119); tools/site_atlas/checks.py reads their slope maps.
  far DEM  LOLA LDEM_60S_240MPP_ADJ.TIF, 240 m, to 60 S (same product 90): the skyline beyond the 80 m grid's edge.
  slope    LOLA LDSM_80S_80MPP_ADJ.TIF, the slope of that model, degrees, same grid (same product).
  Sun      AVGVISIB_75S_120M_201608.IMG: share of time steps in which any part of the solar disc is visible, 120 m,
           to 75 S, from LDEM_75S_120M (LOLA PDS node, http://imbrium.mit.edu/EXTRAS/ILLUMINATION/IMG/; Mazarico et al.
           2011, Icarus 211, 1066-1081, doi:10.1016/j.icarus.2010.10.030; PGDA product 69).
  Earth    AVGVISIB_75S_120M_201608_EARTH.IMG: the same for the Earth disc.
  SPICE    naif0012.tls, pck00011.tpc, de440s.bsp, moon_pa_de440_200625.bpc, moon_de440_250416.tf (NAIF), frame
           MOON_ME, as tools/comms/earth_link.py and tools/illumination/sun_link.py, whose functions are reused.

Definitions (PREREG7 section 8 and its change of 4 Dec 2026; set beside Duyar's NEURON Lunar Navigator, note 12):
  flat     c1 = share (%) of the 80 m slope pixels whose centre lies within 1,000 m of the point with slope below the
           limit (default 8 deg; 5, 10, 15 too); pixels without data are left out. Also within 2,000 m.
  sun, earth  c2, c3 = the two AVGVISIB maps (%), read at the exact coordinate by bilinear interpolation.
  score    S = (w1 c1 + w2 c2 + w3 c3) / (w1 + w2 + w3), default weights 4 : 3 : 3; 0 to 100.
  The score uses long-term averages only ("where"). The hour-by-hour series ("when") never rank a site.
  when     a body is UP when its centre is above our skyline at its azimuth. Skyline: tools/comms/earth_link.py
           horizon_wedge on the 80 m model, every 0.5 deg of grid bearing, out to 250 km, from 2.5 m above the
           ground (ASSUMED height, as all our link work); where a sight line leaves the 80 m grid (a square of
           +-304 km: 80 S on the axes) the 240 m model carries on (cut 2; cut 1 stopped at the edge). Sun and
           Earth: SPICE spkcpo from the point, LT+S, DE440, MOON_ME, hourly. Also given: the Sun by visible disc
           fraction (any part; at least half), and the 2 m variant, for comparison with the reference (DE421, 2 m,
           150 km, 1 deg azimuth steps, centre of disc).
  80 m slopes understate roughness at lander scale: one pixel cannot show a boulder or a 20 m crater (IM-2).

The web grid: the 80 m grid in blocks of FACTOR x FACTOR pixels (default 10: 760 x 760 pixels of 800 m, the whole
cap to 80 S, 608 km across). Flat ground on it is c1 at each web pixel's centre (the same 1 km disc as for a site);
Sun and Earth are the mean of 16 bilinear samples inside each web pixel; slope is the block mean; relief is a
hillshade of the block-mean heights.
"""
from __future__ import annotations

import argparse
import base64
import faulthandler
import hashlib
import json
import math
import os
import sys
import time
from typing import Dict, List, Tuple

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools", "comms"), os.path.join(ROOT, "tools", "illumination")]

CACHE = os.path.join(ROOT, ".cache", "site_atlas")
OUT = os.path.join(ROOT, "data", "site_atlas")
# The three full-size pictures of cut 1. Since the page draws the south cap from the light pictures (`light_pack`), they
# are working files: `layers` writes them into the cache, and data/site_atlas holds only what is shipped.
CUT1 = ("flat_5_8_10.png", "flat15_sun_earth.png", "slope_relief.png")
CUT1_DIR = os.path.join(ROOT, ".cache", "site_atlas", "cut1")


def cut1_path(name: str) -> str:
    """Where a cut-1 picture is: the cache, or data/site_atlas in a checkout that still holds the files `layers` wrote
    there before."""
    p = os.path.join(CUT1_DIR, name)
    return p if os.path.isfile(p) else os.path.join(OUT, name)
DEM = os.path.join(ROOT, ".cache", "comms", "LDEM_80S_80MPP_ADJ.TIF")
SLOPE = os.path.join(CACHE, "LDSM_80S_80MPP_ADJ.TIF")
SUN = os.path.join(CACHE, "AVGVISIB_75S_120M_201608.IMG")
EARTH = os.path.join(CACHE, "AVGVISIB_75S_120M_201608_EARTH.IMG")
DEM240 = os.path.join(CACHE, "pgda", "LDEM_60S_240MPP_ADJ.TIF")
HALF240, PX240 = 931200.0, 240.0     # the 240 m grid: 7760 x 7760, +-931.2 km (file header)
SITES_SRC = os.path.join(HERE, "sites_src.json")
AVG = {"lines": 7624, "samples": 7624, "scale": 0.00004, "px_m": 120.0, "offset_px": 3811.5}     # the two .LBL files
SOURCES = {
    "dem": {"file": "LDEM_80S_80MPP_ADJ.TIF", "url": "https://pgda.gsfc.nasa.gov/data/LOLA_20mpp/LDEM_80S_80MPP_ADJ.TIF",
            "what": "LOLA elevation model, 80 m, south pole to 80 S, heights above the 1737.4 km sphere"},
    "slope": {"file": "LDSM_80S_80MPP_ADJ.TIF", "url": "https://pgda.gsfc.nasa.gov/data/LOLA_20mpp/LDSM_80S_80MPP_ADJ.TIF",
              "what": "slope of that model, degrees, 80 m"},
    "sun": {"file": "AVGVISIB_75S_120M_201608.IMG",
            "url": "http://imbrium.mit.edu/EXTRAS/ILLUMINATION/IMG/AVGVISIB_75S_120M_201608.IMG",
            "what": "average visibility of the solar disc (any part), 120 m, to 75 S; Mazarico et al. 2011, "
                    "doi:10.1016/j.icarus.2010.10.030; product version V1.05 of 15 Sep 2016"},
    "earth": {"file": "AVGVISIB_75S_120M_201608_EARTH.IMG",
              "url": "http://imbrium.mit.edu/EXTRAS/ILLUMINATION/IMG/AVGVISIB_75S_120M_201608_EARTH.IMG",
              "what": "the same for the Earth disc"},
    "dem240": {"file": "LDEM_60S_240MPP_ADJ.TIF", "url": "https://pgda.gsfc.nasa.gov/data/LOLA_20mpp/LDEM_60S_240MPP_ADJ.TIF",
               "what": "LOLA elevation model, 240 m, south pole to 60 S (PGDA product 90, Barker et al. 2023); used only "
                       "for the skyline where a sight line leaves the 80 m grid"},
}
PRODUCTS = {"dem": 90, "slope": 90, "dem240": 90, "sun": 69, "earth": 69}       # PGDA product numbers (product pages)
SHA256 = {  # of the files as downloaded on 4 Dec 2026
    "dem": "82030dcbdd7c4bb0c7d858e9b4b293b9f2cda5a543ba31ec0f42784bd6beee5a",
    "slope": "d1270c4a69d01a8e4eb5503bd25713f0b2251dbb4ffee6c3161ef7a792c8f059",
    "sun": "a354543b62871227a5066077f5ac61ed7e8dabd5268eb5a5aa4b147aa5bba61e",
    "earth": "443ad251a480dea19e96417dfcfe1cb87a91eb02ee158b262d78abe899258fff",
    "dem240": "3f9663257b63022f2b0d5a623482ff3cadddceb91594a4e4ca14a94d8cec8b34",
}
for _k, _v in SHA256.items():
    SOURCES[_k]["sha256"] = _v
    SOURCES[_k]["downloaded"] = "2026-12-05" if _k == "dem240" else "2026-12-04"
    SOURCES[_k]["pgda_product"] = PRODUCTS[_k]
PX = 80.0
N80 = 7600
HALF = 304000.0                      # the 80 m grid spans -304 km .. +304 km in X (east at lon 90 E) and Y (lon 0)
LIMITS = (5.0, 8.0, 10.0, 15.0)
DEFAULT_LIMIT = 8.0
WEIGHTS = (4.0, 3.0, 3.0)
R_FLAT = (1000.0, 2000.0)
FACTOR = 10
START_UTC = "2026-11-14 00:00"       # LEAD, 4 Dec 2026: the window starts on 14 Nov 2026
SYNODIC_H = 29.530588853 * 24.0      # mean synodic month (Meeus, Astronomical Algorithms, ch. 49), hours
N_MONTHS = 12
H_OBS = 2.5                          # ASSUMED observer height, m (as tools/comms and tools/illumination)
H_REF = 2.0                          # the reference tool's height, for the comparison variant
H_MAP = 0.0                          # the long-term maps are at surface level: the variant the checks compare with them
BEARING_STEP = 0.5
FAR_MAX_M = 250_000.0


def free_gb() -> float:
    sys.path.insert(0, os.path.join(ROOT, "tools", "atc"))
    try:
        from b123_ll_engine import free_gb as f
        return f()
    except Exception:
        return float("nan")


def peak_mb() -> float:
    try:
        from b123_ll_engine import peak_mb as f
        return f()
    except Exception:
        return float("nan")


def need_memory(gb: float = 0.8, wait_s: float = 300.0):
    t = time.time()
    g = free_gb()
    while g < gb and time.time() - t < wait_s:
        time.sleep(5.0)
        g = free_gb()
    if g < gb:
        raise SystemExit(f"{g:.2f} GB free, under {gb} GB: not started")


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ------------------------------------------------------------------------------------------------ map geometry
def xy_of(lat_deg: float, lon_deg: float, R: float = 1_737_400.0) -> Tuple[float, float]:
    """South polar stereographic map coordinates (m), true at the pole, of a point on the sphere (lon east)."""
    r = 2.0 * R * math.tan(math.radians(90.0 + lat_deg) / 2.0)
    return r * math.sin(math.radians(lon_deg)), r * math.cos(math.radians(lon_deg))


def px80(x: float, y: float) -> Tuple[float, float]:
    """Fractional (col, row) of the 80 m grid, pixel centres at integers."""
    return (x + HALF) / PX - 0.5, (HALF - y) / PX - 0.5


def avg_map(path: str) -> np.memmap:
    return np.memmap(path, dtype="<i2", mode="r", shape=(AVG["lines"], AVG["samples"]))


def avg_at(m, x, y) -> np.ndarray:
    """The AVGVISIB map (0..1) at map points, bilinear between pixel centres (centre (i, j) at x = (i - 3811.5) * 120 m,
    y = (3811.5 - j) * 120 m)."""
    u = np.asarray(x, float) / AVG["px_m"] + AVG["offset_px"]
    v = AVG["offset_px"] - np.asarray(y, float) / AVG["px_m"]
    i0 = np.clip(np.floor(u).astype(np.int64), 0, AVG["samples"] - 2)
    j0 = np.clip(np.floor(v).astype(np.int64), 0, AVG["lines"] - 2)
    fu, fv = u - i0, v - j0
    a = (m[j0, i0] * (1 - fu) + m[j0, i0 + 1] * fu) * (1 - fv) + (m[j0 + 1, i0] * (1 - fu) + m[j0 + 1, i0 + 1] * fu) * fv
    return a * AVG["scale"]


def disc_offsets(radius_m: float, half_pixel: bool):
    """Row offsets and half-widths of the 80 m pixels whose centres lie within radius_m of a centre that sits on a
    pixel centre (half_pixel False) or on a pixel corner (True). Returns [(dy, a, b)]: columns centre+a .. centre+b
    (integers, relative to floor(centre))."""
    r = radius_m / PX
    out = []
    if half_pixel:                                 # centre at k + 0.5: pixel centres at k + 0.5 +- (n + 0.5)
        n = int(math.floor(r + 0.5))
        for j in range(-n, n + 1):                 # row j relative to floor(centre): its centre is j - 0.5 away
            dy = j - 0.5
            if abs(dy) > r:
                continue
            w = math.sqrt(r * r - dy * dy)
            k = int(math.floor(w + 0.5))           # columns with |c - 0.5| <= w  ->  c in [1 - k, k]
            if k >= 1:
                out.append((j, 1 - k, k))
    else:
        n = int(math.floor(r))
        for j in range(-n, n + 1):
            w = int(math.floor(math.sqrt(r * r - j * j)))
            out.append((j, -w, w))
    return out


def flat_share_at(slope: np.ndarray, col: float, row: float, radius_m: float, limits=LIMITS) -> Dict[str, float]:
    """c1 at one point from the 80 m slope grid: every pixel whose centre is within radius_m of the exact point."""
    r = radius_m / PX
    c0, c1 = int(math.floor(col - r)), int(math.ceil(col + r))
    r0, r1 = int(math.floor(row - r)), int(math.ceil(row + r))
    sub = slope[max(r0, 0):r1 + 1, max(c0, 0):c1 + 1]
    rr, cc = np.mgrid[max(r0, 0):r1 + 1, max(c0, 0):c1 + 1]
    inside = (rr - row) ** 2 + (cc - col) ** 2 <= r * r
    v = sub[inside]
    v = v[np.isfinite(v)]
    out = {"pixels": int(v.size), "mean_slope_deg": float(v.mean()), "median_slope_deg": float(np.median(v)),
           "p90_slope_deg": float(np.quantile(v, 0.9))}
    for L in limits:
        out[f"flat_{L:g}"] = float(100.0 * (v < L).mean())
    return out


# ------------------------------------------------------------------------------------------------ layers
def step_layers(factor: int = FACTOR, log=print) -> Dict:
    import rasterio
    from PIL import Image
    need_memory()
    t0 = time.time()
    n = N80 // factor
    os.makedirs(OUT, exist_ok=True)
    centre_half = factor % 2 == 0                  # web pixel centre falls on a pixel corner when factor is even
    offs = disc_offsets(R_FLAT[0], centre_half)
    # web pixel k covers 80 m pixels k*factor .. k*factor + factor - 1. Odd factor: its centre is the centre of pixel
    # k*factor + factor//2. Even factor: its centre is the corner between pixels k*factor + factor/2 - 1 and
    # k*factor + factor/2, and disc_offsets(half) counts rows and columns from the first of the two
    base = np.arange(n, dtype=np.int64) * factor + (factor // 2 - 1 if centre_half else factor // 2)
    bits = np.zeros((N80, N80), dtype=np.uint8)    # bit i: slope < LIMITS[i]; bit 7: has data
    slope_sum = np.zeros((n, n), dtype=np.float64)
    slope_cnt = np.zeros((n, n), dtype=np.int32)
    with rasterio.open(SLOPE) as ds:
        assert (ds.width, ds.height) == (N80, N80) and abs(ds.transform.a - PX) < 1e-9
        for r in range(0, N80, 400):
            s = ds.read(1, window=rasterio.windows.Window(0, r, N80, 400))
            ok = np.isfinite(s)
            b = (ok.astype(np.uint8) << 7)
            for i, L in enumerate(LIMITS):
                b |= ((ok & (s < L)).astype(np.uint8) << i)
            bits[r:r + 400] = b
            s0 = np.where(ok, s, 0.0).reshape(400 // factor, factor, n, factor)
            slope_sum[r // factor:(r + 400) // factor] = s0.sum(axis=(1, 3))
            slope_cnt[r // factor:(r + 400) // factor] = ok.reshape(400 // factor, factor, n, factor).sum(axis=(1, 3))
            del s, ok, b, s0

    def disc_count(bit: int) -> np.ndarray:
        m = ((bits >> bit) & 1).astype(np.uint16)
        C = np.zeros((N80, N80 + 1), dtype=np.uint16)
        np.cumsum(m, axis=1, out=C[:, 1:])
        del m
        out = np.zeros((n, n), dtype=np.int32)
        for j, a, b in offs:
            rows = base + j
            okr = (rows >= 0) & (rows < N80)
            ca = np.clip(base + a, 0, N80)
            cb = np.clip(base + b + 1, 0, N80)
            part = C[np.clip(rows, 0, N80 - 1)][:, cb].astype(np.int32) - C[np.clip(rows, 0, N80 - 1)][:, ca].astype(np.int32)
            out += part * okr[:, None]
        return out

    valid = disc_count(7)
    full = sum(b - a + 1 for _, a, b in offs)
    has = valid >= full // 2
    layers = {}
    for i, L in enumerate(LIMITS):
        c = disc_count(i)
        layers[f"flat_{L:g}"] = np.where(has, 100.0 * c / np.maximum(valid, 1), np.nan)
    del bits
    slope_mean = np.where(slope_cnt >= factor * factor // 2, slope_sum / np.maximum(slope_cnt, 1), np.nan)
    # Sun and Earth: 16 bilinear samples inside each web pixel
    wpx = PX * factor
    xc = -HALF + (np.arange(n) + 0.5) * wpx
    yc = HALF - (np.arange(n) + 0.5) * wpx
    sub = (np.arange(4) + 0.5) / 4.0 - 0.5
    for name, path in (("sun", SUN), ("earth", EARTH)):
        m = avg_map(path)
        acc = np.zeros((n, n))
        for dy in sub:
            for dx in sub:
                X, Y = np.meshgrid(xc + dx * wpx, yc + dy * wpx)
                acc += avg_at(m, X, Y)
        layers[name] = np.where(has, 100.0 * acc / 16.0, np.nan)
        del m
    with rasterio.open(DEM) as ds:
        z = ds.read(1, out_shape=(n, n), resampling=rasterio.enums.Resampling.average)
    zf = np.where(np.isfinite(z), z, np.nan)
    gy, gx = np.gradient(np.nan_to_num(zf, nan=float(np.nanmean(zf))), wpx)
    zfac, az, alt = 3.0, math.radians(315.0), math.radians(45.0)
    slope_r = np.arctan(zfac * np.hypot(gx, gy))
    aspect = np.arctan2(gy, -gx)                   # rows grow southward on the map (y decreases)
    shade = np.sin(alt) * np.cos(slope_r) + np.cos(alt) * np.sin(slope_r) * np.cos((math.pi / 2 - az) - aspect)
    shade = np.clip(shade, 0, 1)

    def u8(a, hi):                                 # 0..hi -> 1..255; 0 = no data
        q = np.clip(np.rint(a / hi * 254.0), 0, 254) + 1
        return np.where(np.isfinite(a), q, 0).astype(np.uint8)
    files = {}

    cut1 = {}
    os.makedirs(CUT1_DIR, exist_ok=True)

    def save(name, arr, mode):                     # a cut-1 picture: into the cache, the light pack is cut from it
        p = os.path.join(CUT1_DIR, name)
        Image.fromarray(arr, mode).save(p, optimize=True)
        cut1[name] = {"bytes": os.path.getsize(p), "sha256": sha256(p)[:16]}
    save("flat_5_8_10.png", np.dstack([u8(layers["flat_5"], 100), u8(layers["flat_8"], 100), u8(layers["flat_10"], 100)]), "RGB")
    save("flat15_sun_earth.png", np.dstack([u8(layers["flat_15"], 100), u8(layers["sun"], 100), u8(layers["earth"], 100)]), "RGB")
    save("slope_relief.png", np.dstack([u8(slope_mean, 50.8), np.where(np.isfinite(zf), np.rint(shade * 254) + 1, 0).astype(np.uint8),
                                        np.where(has, 255, 0).astype(np.uint8)]), "RGB")
    z_lo, z_step = -8000.0, 0.25
    h16 = np.where(np.isfinite(zf), np.clip(np.rint((zf - z_lo) / z_step), 1, 65535), 0).astype(np.uint16)
    p = os.path.join(OUT, "height_u16.png")
    Image.fromarray(h16).save(p, optimize=True)
    files["height_u16.png"] = {"bytes": os.path.getsize(p), "sha256": sha256(p)[:16]}
    np.savez_compressed(os.path.join(CACHE, "web_layers.npz"), slope=slope_mean.astype(np.float32),
                        **{k: v.astype(np.float32) for k, v in layers.items()})
    meta = {
        "grid": {"size": [n, n], "pixel_m": wpx, "projection": "south polar stereographic on the 1737.4 km sphere, true "
                 "at the pole; x = 2R tan((90 + lat)/2) sin(lon), y = 2R tan((90 + lat)/2) cos(lon), lon east; pixel "
                 "(col, row) centre at x = -304000 + (col + 0.5) * pixel_m, y = 304000 - (row + 0.5) * pixel_m",
                 "extent_m": [-HALF, -HALF, HALF, HALF], "covers": "the cap the LOLA 80 m model covers: to 80 S at the "
                 "edge midpoints (303 km from the pole); the corners beyond 80 S have no data"},
        "encoding": "8-bit channels: 0 = no data, else value = (v - 1) / 254 * full_scale",
        "files": {
            "height_u16.png": {"encoding": "16-bit grey: 0 = no data, else height_m = -8000 + 0.25 * value",
                               "unit": "m above the 1737.4 km sphere, block mean of the 80 m model"}},
        "bytes": files,
        "not_shipped": {
            "note": "the three full-size pictures of cut 1, written to .cache/site_atlas/cut1 and not to this folder: "
                    "the light pictures (key light, added by the pack step) hold the same pixels regrouped, all but "
                    "the block-mean slope, which no page draws",
            "files": {
                "flat_5_8_10.png": {"channels": ["flat_5", "flat_8", "flat_10"], "full_scale": 100, "unit": "% of 80 m "
                                    "pixels within 1 km of the web pixel's centre with slope below 5 / 8 / 10 deg"},
                "flat15_sun_earth.png": {"channels": ["flat_15", "sun", "earth"], "full_scale": 100,
                                         "unit": "%; sun and earth: long-term average visibility (Mazarico et al. 2011), "
                                                 "mean of 16 bilinear samples of the 120 m map inside the web pixel"},
                "slope_relief.png": {"channels": ["slope_mean_deg", "hillshade", "has_data"], "full_scale": [50.8, 1, 1],
                                     "unit": "block-mean 80 m slope, deg (0.2 deg steps); hillshade of the block-mean "
                                             "heights (light from the upper left of the map, 45 deg high, heights x3); "
                                             "255 where the pixel has data"}},
            "bytes": cut1},
        "limits_deg": list(LIMITS), "default_limit_deg": DEFAULT_LIMIT, "default_weights": list(WEIGHTS),
        "score": "S = (w1 flat + w2 sun + w3 earth) / (w1 + w2 + w3), each in %",
        "caution": "80 m slopes understate roughness at lander scale; the map is a reduced copy (800 m pixels) of "
                   "the layers the site values are read from",
        "sources": SOURCES, "seconds": round(time.time() - t0, 1), "peak_mb": peak_mb()}
    with open(os.path.join(OUT, "layers.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(meta, f, indent=1)
    log(f"layers: {n} x {n} at {wpx:g} m; " + ", ".join(f"{k} {v['bytes'] / 1024:.0f} kB" for k, v in files.items())
        + f"; {time.time() - t0:.0f} s, peak {peak_mb()} MB")
    return meta


# ------------------------------------------------------------------------------------------------ regions
USGS = {"citation": "McClernan, M.T., 2024, Down Selected Artemis III Candidate Landing Site Navigational Grids: U.S. "
                    "Geological Survey data release, https://doi.org/10.5066/P1MEQ6UK",
        "record": "https://www.sciencebase.gov/catalog/item/671a6fa8d34efed5620f89f8",
        "projection": "Lunar Polar Stereographic, south (the files' .prj): stereographic at the south pole on the "
                      "1737.4 km sphere, central meridian 0, scale factor 0.994, false easting and northing 500,000 m; "
                      "so map x = (E - 500000) / 0.994, y = (N - 500000) / 0.994 in our true-at-the-pole metres",
        "false_m": 500000.0, "k0": 0.994}
USGS_DIR = os.path.join(CACHE, "usgs_regions")
REGION_NAMES = {"Peak_Near_Cabeus_B": "Peak near Cabeus B", "Haworth": "Haworth", "Malapert_Massif": "Malapert Massif",
                "Mons_Mouton_Plateau": "Mons Mouton Plateau", "Mons_Mouton": "Mons Mouton", "Nobile_Rim_1": "Nobile Rim 1",
                "Nobile_Rim_2": "Nobile Rim 2", "de_Gerlache_Rim_2": "de Gerlache Rim 2", "Slater_Plain": "Slater Plain"}


def read_dbf(path: str) -> List[Dict]:
    """A dBase III table (the attribute table of a shapefile): list of {field: value}; numbers as float."""
    import struct
    b = open(path, "rb").read()
    nrec, hlen, rlen = struct.unpack("<IHH", b[4:12])
    fields, p = [], 32
    while b[p] != 0x0D:
        fields.append((b[p:p + 11].split(b"\0")[0].decode("ascii"), chr(b[p + 11]), b[p + 16]))
        p += 32
    rows = []
    for i in range(nrec):
        rec = b[hlen + i * rlen:hlen + (i + 1) * rlen]
        q, row = 1, {}
        for name, typ, ln in fields:
            raw = rec[q:q + ln].decode("ascii", "replace").strip()
            row[name] = float(raw) if typ in "NF" and raw else raw
            q += ln
        rows.append(row)
    return rows


def lps_to_map(E, N):
    return (np.asarray(E, float) - USGS["false_m"]) / USGS["k0"], (np.asarray(N, float) - USGS["false_m"]) / USGS["k0"]


def latlon_of(x, y, R: float = 1_737_400.0):
    r = np.hypot(x, y)
    return -90.0 + 2.0 * np.degrees(np.arctan(r / (2.0 * R))), np.degrees(np.arctan2(x, y)) % 360.0


def read_region(key: str) -> Dict:
    """One region's USGS 1 km grid: the cells (centres, corners) and the grid's extent, in our map metres."""
    d = os.path.join(USGS_DIR, key)
    stem = os.path.join(d, f"{key}_PolarLGRS_ACC_1km_S_Grid")
    prj = open(stem + ".prj", encoding="ascii").read()
    for need in ('PROJECTION["Stereographic"]', '"False_Easting",500000.0', '"False_Northing",500000.0',
                 '"Scale_Factor",0.994', '"Latitude_Of_Origin",-90.0', '"Central_Meridian",0.0', "1737400.0"):
        if need not in prj:
            raise SystemExit(f"{key}: the .prj is not the Lunar Polar Stereographic this tool expects ({need})")
    rows = read_dbf(stem + ".dbf")
    cx, cy = lps_to_map([r["centX"] for r in rows], [r["centY"] for r in rows])
    E0, E1 = min(r["ULX"] for r in rows), max(r["LRX"] for r in rows)
    N0, N1 = min(r["LRY"] for r in rows), max(r["ULY"] for r in rows)
    if abs((E1 - E0) * (N1 - N0) / 1e6 - len(rows)) > 1e-6:
        raise SystemExit(f"{key}: the 1 km cells do not fill their bounding rectangle")
    (x0, x1), (y0, y1) = lps_to_map([E0, E1], [N0, N1])
    return {"key": key, "cells_xy_m": np.column_stack([cx, cy]), "rect_xy_m": [float(x0), float(y0), float(x1), float(y1)],
            "rect_lps_m": [E0, N0, E1, N1], "cells": len(rows), "labels": [r["LGRS_ACC"] for r in rows]}


A3_ZIP = "A3_9regions-lonlat-simplified.zip"     # NASA's nine outlines in lon/lat; downloaded by hand (captcha)


def read_outlines() -> Dict[str, np.ndarray]:
    """NASA's region outlines from the record's A3 file: {region key: ring of (lon, lat) deg}; {} if the file is absent."""
    import zipfile
    p = os.path.join(USGS_DIR, A3_ZIP)
    if not os.path.isfile(p):
        return {}
    with zipfile.ZipFile(p) as z:
        g = json.loads(z.read(A3_ZIP.replace(".zip", ".geojson")).decode("utf-8"))
    by_name = {v.lower(): k for k, v in REGION_NAMES.items()}
    out = {}
    for f in g["features"]:
        key = by_name.get(f["properties"]["Region"].lower())
        if key is None:
            raise SystemExit(f"{A3_ZIP}: unknown region {f['properties']['Region']!r}")
        out[key] = np.asarray(f["geometry"]["coordinates"][0], float)
    return out


def grid_from_outline(ring: np.ndarray) -> Dict:
    """The 1 km grid USGS would cut for an outline (PREREG7 section 27): the outline taken into the Lunar Polar
    Stereographic grid and its extent extended outward to whole kilometres. Reproduces all eight USGS grids exactly."""
    x, y = np.array([xy_of(la, lo) for lo, la in ring]).T
    E, N = x * USGS["k0"] + USGS["false_m"], np.asarray(y) * USGS["k0"] + USGS["false_m"]
    E0, N0 = math.floor(E.min() / 1000.0) * 1000.0, math.floor(N.min() / 1000.0) * 1000.0
    E1, N1 = math.ceil(E.max() / 1000.0) * 1000.0, math.ceil(N.max() / 1000.0) * 1000.0
    ce = np.arange(E0 + 500.0, E1, 1000.0)
    cn = np.arange(N1 - 500.0, N0, -1000.0)                    # north to south, west to east in each row
    CE, CN = np.meshgrid(ce, cn)
    cx, cy = lps_to_map(CE.ravel(), CN.ravel())
    (x0, x1), (y0, y1) = lps_to_map([E0, E1], [N0, N1])
    return {"cells_xy_m": np.column_stack([cx, cy]), "rect_xy_m": [float(x0), float(y0), float(x1), float(y1)],
            "rect_lps_m": [E0, N0, E1, N1], "cells": int(CE.size), "labels": None}


def step_regions(log=print) -> Dict:
    """NASA's nine regions as USGS grids them. Writes .cache/site_atlas/regions.json."""
    out = {"source": USGS, "regions": [], "missing": []}
    dl = {}
    p = os.path.join(USGS_DIR, "downloads.json")
    if os.path.isfile(p):
        dl = json.load(open(p, encoding="utf-8"))
    outlines = read_outlines()
    if outlines:                                                  # the rule must give every USGS grid we hold
        out["grid_rule_check"] = []
        for key in REGION_NAMES:
            if key in outlines and os.path.isfile(os.path.join(USGS_DIR, key, f"{key}_PolarLGRS_ACC_1km_S_Grid.dbf")):
                ours, theirs = grid_from_outline(outlines[key]), read_region(key)
                same = ours["rect_lps_m"] == theirs["rect_lps_m"] and ours["cells"] == theirs["cells"]
                out["grid_rule_check"].append({"id": key.lower(), "same_corners_and_cells": same, "cells": theirs["cells"]})
                if not same:
                    raise SystemExit(f"{key}: the grid rebuilt from NASA's outline differs from USGS's "
                                     f"({ours['rect_lps_m']} against {theirs['rect_lps_m']}); stop (PREREG7 section 27)")
        log(f"grid rule: reproduces {len(out['grid_rule_check'])} of {len(out['grid_rule_check'])} USGS grids exactly")
    for key, name in REGION_NAMES.items():
        rebuilt = False
        if not os.path.isfile(os.path.join(USGS_DIR, key, f"{key}_PolarLGRS_ACC_1km_S_Grid.dbf")):
            if key not in outlines:
                out["missing"].append({"id": key.lower(), "name": name, "why": "USGS serves this archive only behind a "
                                       "captcha (an automated client is not meant to pass it); to add it, download "
                                       f"{key}.zip or {A3_ZIP} by hand from the record"})
                log(f"region {name}: no grid file, left out")
                continue
            rebuilt = True
        g = {"key": key, **grid_from_outline(outlines[key])} if rebuilt else read_region(key)
        x0, y0, x1, y1 = g["rect_xy_m"]
        ring = []
        for (ax, ay), (bx, by) in (((x0, y1), (x1, y1)), ((x1, y1), (x1, y0)), ((x1, y0), (x0, y0)), ((x0, y0), (x0, y1))):
            for t in np.linspace(0.0, 1.0, 8, endpoint=False):
                ring.append((ax + t * (bx - ax), ay + t * (by - ay)))
        ring.append(ring[0])
        la, lo = latlon_of(np.array([q[0] for q in ring]), np.array([q[1] for q in ring]))
        cla, clo = latlon_of(np.array([(x0 + x1) / 2]), np.array([(y0 + y1) / 2]))
        z = dl.get(A3_ZIP if rebuilt else key + ".zip", {})
        out["regions"].append({
            "id": key.lower(), "name": name, "cells": g["cells"], "rect_xy_m": [round(v, 1) for v in g["rect_xy_m"]],
            "rect_lps_m": g["rect_lps_m"], "size_km": [round((x1 - x0) / 1000.0, 2), round((y1 - y0) / 1000.0, 2)],
            "centre": {"lat": round(float(cla[0]), 4), "lon": round(float(clo[0]), 4)},
            "outline_xy_m": [[round(a, 1), round(b, 1)] for a, b in ring],
            "outline_latlon": [[round(float(a), 5), round(float(b), 5)] for a, b in zip(la, lo)],
            "outline_kind": "the extent of the USGS 1 km navigational grid made for this region (a rectangle in the "
                            "lunar polar stereographic grid), not NASA's own outline of the region",
            "source": ({"cited": USGS["citation"], "file": f"{A3_ZIP} (NASA's outline of the region)", "url": z.get("url"),
                        "sha256": z.get("sha256"), "confirmed": True,
                        "grid": "rebuilt by this tool from NASA's outline with the rule that gives each of the eight USGS "
                                "grids exactly (PREREG7 section 27); USGS's own grid file for this region was not "
                                "downloaded"} if rebuilt else
                       {"cited": USGS["citation"], "file": f"{key}.zip / {key}_PolarLGRS_ACC_1km_S_Grid", "url": z.get("url"),
                        "sha256": z.get("sha256"), "confirmed": True}),
            "cells_xy_m": [[round(float(a), 1), round(float(b), 1)] for a, b in g["cells_xy_m"]]})
        log(f"region {name}: {g['cells']} cells, {out['regions'][-1]['size_km']} km, centre {out['regions'][-1]['centre']}")
    with open(os.path.join(CACHE, "regions.json"), "w", encoding="utf-8") as f:
        json.dump(out, f)
    return out


# ------------------------------------------------------------------------------------------------ sites
def load_sites() -> Dict:
    with open(SITES_SRC, encoding="utf-8") as f:
        d = json.load(f)
    p = os.path.join(CACHE, "regions.json")
    if os.path.isfile(p):
        r = json.load(open(p, encoding="utf-8"))
        d["regions"], d["regions_missing"], d["regions_source"] = r["regions"], r["missing"], r["source"]
    return d


def all_points(src: Dict) -> List[Dict]:
    return list(src["points"]) + ([src["our_base"]] if src.get("our_base") else [])


def score(c1, c2, c3, w=WEIGHTS):
    return (w[0] * c1 + w[1] * c2 + w[2] * c3) / (w[0] + w[1] + w[2])


def step_values(log=print) -> Dict:
    import rasterio
    t0 = time.time()
    src = load_sites()
    sun, earth = avg_map(SUN), avg_map(EARTH)
    out = {"points": {}, "regions": {}, "landings": {}}
    with rasterio.open(SLOPE) as ds, rasterio.open(DEM) as dz:
        def window(col, row, half):
            c0, r0 = int(math.floor(col)) - half, int(math.floor(row)) - half
            w = rasterio.windows.Window(c0, r0, 2 * half + 2, 2 * half + 2)
            return ds.read(1, window=w, boundless=True, fill_value=np.nan), c0, r0
        for pnt in all_points(src) + [dict(L, _landing=True) for L in src.get("landings", [])]:
            x, y = xy_of(pnt["lat"], pnt["lon"])
            col, row = px80(x, y)
            sub, c0, r0 = window(col, row, 30)
            v = {"xy_m": [round(x, 1), round(y, 1)], "lat": pnt["lat"], "lon": pnt["lon"]}
            for R in R_FLAT:
                v[f"within_{R:g}m"] = flat_share_at(sub, col - c0, row - r0, R)
            zs, zc0, zr0 = (dz.read(1, window=rasterio.windows.Window(int(math.floor(col)), int(math.floor(row)), 2, 2)),
                            int(math.floor(col)), int(math.floor(row)))
            fu, fv = col - zc0, row - zr0
            v["height_m"] = float((zs[0, 0] * (1 - fu) + zs[0, 1] * fu) * (1 - fv) + (zs[1, 0] * (1 - fu) + zs[1, 1] * fu) * fv)
            v["slope_at_point_deg"] = float(sub[int(round(row - r0)), int(round(col - c0))])
            v["sun"] = float(100.0 * avg_at(sun, x, y))
            v["earth"] = float(100.0 * avg_at(earth, x, y))
            v["flat"] = {f"{L:g}": v[f"within_{R_FLAT[0]:g}m"][f"flat_{L:g}"] for L in LIMITS}
            v["score"] = {f"{L:g}": score(v["flat"][f"{L:g}"], v["sun"], v["earth"]) for L in LIMITS}
            out["landings" if pnt.get("_landing") else "points"][pnt["id"]] = v
            log(f"{pnt['id']:18s} flat<8 {v['flat']['8']:5.1f} % (2 km {v['within_2000m']['flat_8']:5.1f}), mean slope "
                f"{v['within_1000m']['mean_slope_deg']:4.1f} deg, sun {v['sun']:5.1f}, earth {v['earth']:5.1f}, "
                f"score {v['score']['8']:5.1f}, height {v['height_m']:7.1f} m")
        for reg in src.get("regions", []):
            x0, y0, x1, y1 = reg["rect_xy_m"]
            (ca, ra), (cb, rb) = px80(x0, y1), px80(x1, y0)             # fractional pixel coordinates of the corners
            c0, c1_, r0, r1 = int(math.ceil(ca)), int(math.floor(cb)), int(math.ceil(ra)), int(math.floor(rb))
            sl = ds.read(1, window=rasterio.windows.Window(c0, r0, c1_ - c0 + 1, r1 - r0 + 1))
            ok = np.isfinite(sl)
            xs = -HALF + (np.arange(c0, c1_ + 1) + 0.5) * PX
            ys = HALF - (np.arange(r0, r1 + 1) + 0.5) * PX
            Xg, Yg = np.meshgrid(xs, ys)
            rv = {"cells": reg["cells"], "pixels_80m": int(ok.sum()),
                  "flat": {f"{L:g}": float(100.0 * (sl[ok] < L).mean()) for L in LIMITS},
                  "mean_slope_deg": float(sl[ok].mean()), "median_slope_deg": float(np.median(sl[ok])),
                  "sun": float(100.0 * avg_at(sun, Xg, Yg).mean()), "earth": float(100.0 * avg_at(earth, Xg, Yg).mean())}
            rv["score"] = {k: score(rv["flat"][k], rv["sun"], rv["earth"]) for k in rv["flat"]}
            cells = np.asarray(reg["cells_xy_m"], float)
            cs = 100.0 * avg_at(sun, cells[:, 0], cells[:, 1])
            ce = 100.0 * avg_at(earth, cells[:, 0], cells[:, 1])
            cf = np.empty(len(cells))
            for i, (x, y) in enumerate(cells):
                col, row = px80(x, y)
                sub, cc0, rr0 = window(col, row, 16)
                cf[i] = flat_share_at(sub, col - cc0, row - rr0, R_FLAT[0])[f"flat_{DEFAULT_LIMIT:g}"]
            sc = score(cf, cs, ce)
            i = int(np.argmax(sc))
            la, lo = latlon_of(cells[i, 0], cells[i, 1])
            rv["cell_scores"] = {"min": float(sc.min()), "median": float(np.median(sc)), "max": float(sc.max())}
            rv["best_cell"] = {"xy_m": [float(cells[i, 0]), float(cells[i, 1])], "lat": round(float(la), 5),
                               "lon": round(float(lo), 5), "flat": float(cf[i]), "sun": float(cs[i]), "earth": float(ce[i]),
                               "score": float(sc[i])}
            rv["cell_values"] = {"flat": np.round(cf, 1).tolist(), "sun": np.round(cs, 1).tolist(),
                                 "earth": np.round(ce, 1).tolist()}
            out["regions"][reg["id"]] = rv
            log(f"region {reg['id']:20s} {reg['cells']:4d} cells, flat<8 {rv['flat']['8']:5.1f}, sun {rv['sun']:5.1f}, "
                f"earth {rv['earth']:5.1f}, score {rv['score']['8']:5.1f}; cells' scores {sc.min():.0f} to {sc.max():.0f}, "
                f"best cell at {la:.3f}, {lo:.3f}")
    out["seconds"] = round(time.time() - t0, 1)
    os.makedirs(CACHE, exist_ok=True)
    with open(os.path.join(CACHE, "values.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    return out


ROBUST_SEED = 67
N_WEIGHTS = 10_000


def rank_table(names: List[str], c1_by_limit: Dict[str, List[float]], c2: List[float], c3: List[float]) -> Dict:
    """10,000 weightings uniform on the simplex (Dirichlet(1, 1, 1), numpy default_rng(67)) x the four slope limits =
    40,000 scenarios; per site the probability of each rank (1 = best)."""
    rng = np.random.default_rng(ROBUST_SEED)
    W = rng.dirichlet([1.0, 1.0, 1.0], N_WEIGHTS)
    n = len(names)
    counts = np.zeros((n, n), dtype=np.int64)
    by_limit = {}
    for L in LIMITS:
        C = np.array([c1_by_limit[f"{L:g}"], c2, c3], float)          # (3, n)
        S = W @ C                                                    # (N, n)
        order = np.argsort(-S, axis=1, kind="stable")
        ranks = np.empty_like(order)
        ranks[np.arange(N_WEIGHTS)[:, None], order] = np.arange(n)[None, :]
        cl = np.zeros((n, n), dtype=np.int64)
        for i in range(n):
            cl[i] = np.bincount(ranks[:, i], minlength=n)
        counts += cl
        by_limit[f"{L:g}"] = {names[i]: round(float(cl[i, 0]) / N_WEIGHTS, 4) for i in range(n)}
    tot = N_WEIGHTS * len(LIMITS)
    return {"scenarios": int(tot), "weightings": N_WEIGHTS, "limits_deg": list(LIMITS), "seed": ROBUST_SEED,
            "rank_probability": {names[i]: [round(float(counts[i, k]) / tot, 4) for k in range(n)] for i in range(n)},
            "first_by_limit": by_limit,
            "worst_rank": {names[i]: int(np.max(np.nonzero(counts[i])[0])) + 1 for i in range(n)}}


def step_robust(log=print) -> Dict:
    src = load_sites()
    with open(os.path.join(CACHE, "values.json"), encoding="utf-8") as f:
        V = json.load(f)
    ids = [p["id"] for p in src["points"]]
    out = {"points": rank_table(ids, {k: [V["points"][i]["flat"][k] for i in ids] for k in V["points"][ids[0]]["flat"]},
                                [V["points"][i]["sun"] for i in ids], [V["points"][i]["earth"] for i in ids])}
    rids = [r["id"] for r in src.get("regions", []) if r["id"] in V["regions"]]
    if rids:
        out["regions"] = rank_table(rids, {k: [V["regions"][i]["flat"][k] for i in rids] for k in V["regions"][rids[0]]["flat"]},
                                    [V["regions"][i]["sun"] for i in rids], [V["regions"][i]["earth"] for i in rids])
    for grp, t in out.items():
        log(grp + ": first in " + ", ".join(f"{k} {100 * v[0]:.1f} %" for k, v in t["rank_probability"].items()))
    # PREREG7 section 7: every ranking and robustness table in two versions, "all five" and "confirmed only"
    def table(sel, what):
        t = rank_table(sel, {k: [V["points"][i]["flat"][k] for i in sel] for k in V["points"][sel[0]]["flat"]},
                       [V["points"][i]["sun"] for i in sel], [V["points"][i]["earth"] for i in sel]) if len(sel) > 1 else None
        key = f"{DEFAULT_LIMIT:g}"
        return {"what": what, "points": sel, "ranking_default": sorted(sel, key=lambda i: -V["points"][i]["score"][key]),
                "score_default": {i: round(V["points"][i]["score"][key], 1) for i in sel}, "robustness": t}
    conf = [p["id"] for p in src["points"] if str(p["source"].get("confirmed")).lower() == "true"]
    out["tables"] = {
        "all_five": table(ids, "the five published points, whether or not we could confirm each position at its primary source"),
        "confirmed_only": table(conf, "only the points whose position we read ourselves in its primary source"),
        "not_confirmed": [i for i in ids if i not in conf],
        "note": "Our own base is not ranked in either table; it is a separate row."}
    log("confirmed only: " + ", ".join(conf) + (": first in " + ", ".join(
        f"{k} {100 * v[0]:.1f} %" for k, v in out["tables"]["confirmed_only"]["robustness"]["rank_probability"].items())
        if out["tables"]["confirmed_only"]["robustness"] else ""))
    with open(os.path.join(CACHE, "robust.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    return out


# ------------------------------------------------------------------------------------------------ when
WIDE_HALF = 600000.0                 # the part of the 240 m model read: +-600 km covers 250 km beyond the 80 m grid


def wide_sampler(E):
    """Sampler of the 240 m model over +-600 km (a window of 5000 x 5000 pixels, 100 MB), and the array."""
    import rasterio
    off = int(round((HALF240 - WIDE_HALF) / PX240))
    n = int(round(2 * WIDE_HALF / PX240))
    with rasterio.open(DEM240) as ds:
        z240 = ds.read(1, window=rasterio.windows.Window(off, off, n, n))
    return E.GridSampler(z240, -WIDE_HALF, WIDE_HALF, PX240), z240


def ray_steps() -> np.ndarray:
    """40 m steps to 4 km, then the larger of 80 m and 0.5 % to 250 km (the 80 m model is the only terrain here)."""
    d, out = 40.0, []
    while d <= FAR_MAX_M + 1e-6:
        out.append(d)
        d = d + 40.0 if d < 4000.0 else max(d * 1.005, d + 80.0)
    return np.array(out)


def longest_run(mask: np.ndarray) -> Dict:
    """Longest run of True (hours) and whether it touches an end of the series (then it is a lower bound)."""
    best, cur, start, bs = 0, 0, 0, 0
    for i, m in enumerate(mask):
        if m:
            if cur == 0:
                start = i
            cur += 1
            if cur > best:
                best, bs = cur, start
        else:
            cur = 0
    return {"hours": int(best), "start_hour": int(bs), "cut_by_series_end": bool(best and (bs == 0 or bs + best == len(mask)))}


def bits_b64(mask: np.ndarray) -> str:
    return base64.b64encode(np.packbits(np.asarray(mask, bool)).tobytes()).decode()


def step_when(log=print) -> Dict:
    import rasterio
    import earth_link as E
    import sun_link as SL
    need_memory()
    t0 = time.time()
    src = load_sites()
    pts = all_points(src)
    with rasterio.open(DEM) as ds:
        z = ds.read(1)
    far = E.GridSampler(z, -HALF, HALF, PX)
    wide, z240 = wide_sampler(E)
    brg = np.arange(0.0, 360.0, BEARING_STEP)
    XY = np.array([xy_of(p["lat"], p["lon"]) for p in pts])
    zs = far(XY[:, 0], XY[:, 1]).astype(float)
    steps = ray_steps()
    sky = {}
    for h in (H_OBS, H_REF, H_MAP):
        sky[h] = E.horizon_wedge(XY[:, 0], XY[:, 1], zs, np.full(len(pts), h), brg, far, wide, steps, near_max=FAR_MAX_M)
    # the same skyline stopped at the 80 m grid's edge (cut 1's rule), to report what the far field changes
    sky_cut = E.horizon_wedge(XY[:, 0], XY[:, 1], zs, np.full(len(pts), H_OBS), brg, far, None, steps, near_max=FAR_MAX_M)
    edge_km = [float(min(HALF - abs(x), HALF - abs(y))) / 1000.0 for x, y in XY]
    log(f"skylines: {len(pts)} points x {len(brg)} bearings x {len(steps)} steps x 3 heights (+1 cut at the grid edge), "
        f"{time.time() - t0:.0f} s")
    del far, z, wide, z240
    E.fetch_kernels()
    sp = E.furnsh_all()
    n = int(math.ceil(N_MONTHS * SYNODIC_H))
    et0 = sp.str2et(START_UTC + " UTC")
    ets = et0 + 3600.0 * np.arange(n)
    month_of = np.minimum((np.arange(n) / SYNODIC_H).astype(int), N_MONTHS - 1)
    n_win = int(math.ceil(SYNODIC_H))
    out = {"start_utc": START_UTC, "hours": n, "step_h": 1, "months": N_MONTHS, "synodic_month_h": SYNODIC_H,
           "window_hours": n_win, "bearing_step_deg": BEARING_STEP, "reach_km": FAR_MAX_M / 1000.0,
           "height_m": H_OBS, "reference_height_m": H_REF, "map_height_m": H_MAP,
           "far_field": "LDEM_60S_240MPP_ADJ where a sight line leaves the 80 m grid", "points": {}}
    for k, p in enumerate(pts):
        lat, lon = p["lat"], p["lon"]
        P = E.stereo_unit(XY[k, 0], XY[k, 1]) * (E.R_MOON_M + zs[k] + H_OBS) / 1000.0
        east, north, up = E.enu(lat, lon)
        topo = {}
        for body, rad_km in (("SUN", SL.R_SUN_KM), ("EARTH", E.R_EARTH_KM)):
            V = np.empty((n, 3))
            for i, et in enumerate(ets):
                st, _ = sp.spkcpo(body, float(et), "MOON_ME", "OBSERVER", "LT+S", P, "MOON", "MOON_ME")
                V[i] = st[:3]
            rng = np.linalg.norm(V, axis=1)
            az = np.degrees(np.arctan2(V @ east, V @ north)) % 360.0
            el = np.degrees(np.arcsin(V @ up / rng))
            topo[body] = (az, el, np.degrees(np.arcsin(rad_km / rng)), (az + lon) % 360.0)

        def horizon(h, gb):                         # the skyline at grid bearings gb (deg), linear between samples
            row = np.where(np.isnan(sky[h][k]), -90.0, sky[h][k])
            return np.interp(gb, np.append(brg, 360.0), np.append(row, row[0]))
        saz, sel, srad, sgb = topo["SUN"]
        eaz, eel, erad, egb = topo["EARTH"]
        hs, he = horizon(H_OBS, sgb), horizon(H_OBS, egb)
        sun_c, earth_c = sel > hs, eel > he
        f = SL.disc_fraction(sel, hs, srad)
        hs0, he0 = horizon(H_MAP, sgb), horizon(H_MAP, egb)
        row_cut = np.where(np.isnan(sky_cut[k]), -90.0, sky_cut[k])
        hs_cut = np.interp(sgb, np.append(brg, 360.0), np.append(row_cut, row_cut[0]))
        he_cut = np.interp(egb, np.append(brg, 360.0), np.append(row_cut, row_cut[0]))
        var = {"sun_centre_2.5m": sun_c, "earth_centre_2.5m": earth_c, "sun_any_part_2.5m": f > 0.0,
               "sun_half_disc_2.5m": f >= 0.5, "earth_any_part_2.5m": eel + erad > he,
               "sun_centre_2m": sel > horizon(H_REF, sgb), "earth_centre_2m": eel > horizon(H_REF, egb),
               "sun_any_part_2m": sel + srad > horizon(H_REF, sgb), "earth_any_part_2m": eel + erad > horizon(H_REF, egb),
               "sun_centre_0m": sel > hs0, "earth_centre_0m": eel > he0,
               "sun_any_part_0m": sel + srad > hs0, "earth_any_part_0m": eel + erad > he0,
               "sun_centre_2.5m_80m_grid_only": sel > hs_cut, "earth_centre_2.5m_80m_grid_only": eel > he_cut,
               "sun_smooth_moon": sel > 0.0, "earth_smooth_moon": eel > 0.0}

        def until(mask):                            # hours from hour 0 until the state changes (None: never in the series)
            ch = np.nonzero(mask != mask[0])[0]
            return {"up_at_start": bool(mask[0]), "hours_to_change": int(ch[0]) if len(ch) else None}
        sky_row, cut_row = sky[H_OBS][k], sky_cut[k]
        dsk = np.where(np.isnan(sky_row) | np.isnan(cut_row), 0.0, sky_row - np.where(np.isnan(cut_row), sky_row, cut_row))
        both = sun_c & earth_c
        months = []
        for m in range(N_MONTHS):
            sel_m = month_of == m
            months.append({"hours": int(sel_m.sum()), "sun_h": int(sun_c[sel_m].sum()), "earth_h": int(earth_c[sel_m].sum()),
                           "both_h": int(both[sel_m].sum())})
        w = slice(0, n_win)
        rec = {"lat": lat, "lon": lon, "height_m": float(zs[k]),
               "share_pct": {name: round(100.0 * float(v.mean()), 2) for name, v in var.items()},
               "both_pct": round(100.0 * float(both.mean()), 2),
               "both_smooth_moon_pct": round(100.0 * float((var["sun_smooth_moon"] & var["earth_smooth_moon"]).mean()), 2),
               "longest": {"night": longest_run(~sun_c), "earth_blackout": longest_run(~earth_c), "both_up": longest_run(both),
                           "sun_up": longest_run(sun_c)},
               "at_start": {"sun": until(sun_c), "earth": until(earth_c)},
               "far_field": {"grid_edge_km": round(edge_km[k], 1),
                             "bearings_raised": int((dsk > 1e-9).sum()), "largest_rise_deg": round(float(dsk.max()), 3),
                             "bearings_without_terrain_on_80m_grid": int(np.isnan(cut_row).sum()),
                             "sun_pct_change": round(100.0 * float(sun_c.mean() - var["sun_centre_2.5m_80m_grid_only"].mean()), 3),
                             "earth_pct_change": round(100.0 * float(earth_c.mean() - var["earth_centre_2.5m_80m_grid_only"].mean()), 3)},
               "window": {"sun_pct": round(100.0 * float(sun_c[w].mean()), 2), "earth_pct": round(100.0 * float(earth_c[w].mean()), 2),
                          "both_pct": round(100.0 * float(both[w].mean()), 2),
                          "both_smooth_moon_pct": round(100.0 * float((var["sun_smooth_moon"][w] & var["earth_smooth_moon"][w]).mean()), 2),
                          "longest": {"night": longest_run(~sun_c[w]), "earth_blackout": longest_run(~earth_c[w]),
                                      "both_up": longest_run(both[w])},
                          "sun_el": np.round(sel[w], 2).tolist(), "sun_az": np.round(saz[w], 1).tolist(),
                          "sun_skyline": np.round(hs[w], 2).tolist(), "earth_el": np.round(eel[w], 2).tolist(),
                          "earth_az": np.round(eaz[w], 1).tolist(), "earth_skyline": np.round(he[w], 2).tolist()},
               "months": months,
               "bits": {"sun": bits_b64(sun_c), "earth": bits_b64(earth_c)},
               "sun_radius_deg": [round(float(srad.min()), 4), round(float(srad.max()), 4)],
               "sun_el_range_deg": [round(float(sel.min()), 3), round(float(sel.max()), 3)],
               "earth_el_range_deg": [round(float(eel.min()), 3), round(float(eel.max()), 3)],
               # the skyline by azimuth from north (eastward), every 0.5 deg: grid bearing = azimuth + longitude
               "skyline_deg": np.round(np.interp((np.arange(0.0, 360.0, BEARING_STEP) + lon) % 360.0,
                                                 np.append(brg, 360.0), np.append(np.where(np.isnan(sky[H_OBS][k]), -90.0, sky[H_OBS][k]),
                                                                                  sky[H_OBS][k][0])), 2).tolist(),
               "skyline_no_data_bearings": int(np.isnan(sky[H_OBS][k]).sum())}
        out["points"][p["id"]] = rec
        L = rec["longest"]
        log(f"{p['id']:18s} sun {rec['share_pct']['sun_centre_2.5m']:5.1f} % earth {rec['share_pct']['earth_centre_2.5m']:5.1f} % "
            f"both {rec['both_pct']:5.1f} % (smooth Moon {rec['both_smooth_moon_pct']:5.1f}); longest night {L['night']['hours']} h, "
            f"blackout {L['earth_blackout']['hours']} h, both up {L['both_up']['hours']} h; window: sun "
            f"{rec['window']['sun_pct']:.1f} earth {rec['window']['earth_pct']:.1f} both {rec['window']['both_pct']:.1f} %")
    out["seconds"] = round(time.time() - t0, 1)
    out["peak_mb"] = peak_mb()
    with open(os.path.join(CACHE, "when.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh)
    log(f"when: {n} hours from {START_UTC} UTC, {time.time() - t0:.0f} s, peak {peak_mb()} MB")
    return out


# ------------------------------------------------------------------------------------------------ pack
README = """# data/site_atlas: the south-pole site atlas (B-133, E67)

Made by `tools/site_atlas/atlas.py` (layers, regions, values, robust, when, pack) and `tools/site_atlas/checks.py`
(the checks, the 5 m values, the disc sweep). The full record, with every definition, source and check, is
`results/E67_site_atlas.json`. FRONTEND: stage this folder with one line in `site/scripts/prepare-data.mjs`.

## Files
- `layers.json` + four PNGs: the map layers, 760 x 760 pixels of 800 m, south polar stereographic, the whole cap the
  LOLA 80 m model covers (to 80 S). `layers.json` has the grid (how a pixel maps to metres and to lat / lon), the
  channel list and scale of every PNG, the sources and the caution. 8-bit channels: 0 = no data, else
  value = (v - 1) / 254 * full_scale. `height_u16.png`: 0 = no data, else height_m = -8000 + 0.25 * value.
  `layers.json` `light.files`: the three pictures the page draws: `light_flat8_sun_earth.png` (RGB: flat below 8 deg,
  Sun, Earth), `light_relief_mask.png` (grey + alpha: hillshade, has-data) and `light_flat_5_10_15.png` (RGB: the
  other three slope limits). Load the first two, and the third only when the reader changes the slope limit.
  The three full-size pictures of cut 1 (`flat_5_8_10.png`, `flat15_sun_earth.png`, `slope_relief.png`) are no longer
  written here: `atlas.py layers` keeps them in `.cache/site_atlas/cut1`, the light pictures are cut from them with
  the same pixels, and `layers.json` `not_shipped` describes them. The folders under `global/` keep their own.
- `sites.json`: `points[]` (the five published points and our own base), `regions[]`, `landings[]`, `score`,
  `robustness`, `sources`, `definitions`, and since cut 2 `tables`, `regions_table`, `checks`. Per point:
  `id, name, short_name, reference_name, what, what_detail, lat, lon` (lon east), `xy_m` (map metres),
  `source {cited, url, via, confirmed}`, `confirmed` (true / false), `in_regions[]` (the USGS grids that hold it),
  `flat_5m` (the 5 m slope inside the same 1 km disc: `tile`, `"5","8","10","15"`, mean and median slope; or
  `tile: null` and a note where no 5 m tile exists), `flat_by_radius_km {"1".."5": {...}}`,
  `height_m`, `flat {"5","8","10","15"}` (% within 1 km), `flat_2km {...}`, `mean_slope_deg`, `median_slope_deg`,
  `sun`, `earth` (%, long-term, Mazarico et al. 2011), `score {"5","8","10","15"}` at the default weights,
  `rank_probability[]` (index 0 = rank 1) and `worst_rank` over the 40,000 scenarios,
  `when` (summary: shares, longest night / blackout / both-up window in hours, the first window's shares,
  `at_start {sun, earth: {up_at_start, hours_to_change}}`: hours from the start until the body sets, or rises).
  `what` is one plain sentence for the page; `what_detail` keeps the exact wording. The point with id `mons_mouton`
  is now named "IM-2 landing position (Mons Mouton Plateau region)" (`short_name` "IM-2 landing position");
  `reference_name` keeps the reference tool's name for the comparison table. The id did not change.
  `tables {all_five, confirmed_only}`: each `points[]`, `ranking_default[]`, `score_default {}`, `robustness`
  (`rank_probability {id: [..]}`, `first_by_limit`, `worst_rank`); `not_confirmed[]`. Show both tables, or the
  first with the unconfirmed points marked. Our own base is in neither.
  `regions_table[]`: the regions in order of default score: `id, name, score, flat, sun, earth, best_cell_score,
  first_pct, top3_pct, median_rank, worst_rank` (the last four from the 40,000 scenarios among the regions).
  `checks[]`: `id, title, plain` (one plain sentence), `tolerance`, `set` (when the tolerance was written), `run`,
  `pass` (true / false). Checks that fail are part of the result: show them.
  The page recomputes the score from `flat`, `sun`, `earth` when a slider moves:
  S = (w1 flat + w2 sun + w3 earth) / (w1 + w2 + w3).
  Per region (`regions[]`): `id, name, centre {lat, lon}, size_km, outline_latlon[]` (closed ring, 33 points, lat and
  east lon), `outline_xy_m[]`, `outline_kind`, `cells`, `flat {..}`, `sun`, `earth`, `score {..}` (means over the whole
  extent), `cell_scores {min, median, max}`, `best_cell {lat, lon, flat, sun, earth, score}`, `rank_probability[]`
  among the regions present, `source`. `regions_missing[]` names a region we could not load and why.
  The outline is the extent of the USGS 1 km grid made for the region (a rectangle), not NASA's own outline: say so.
  Per landing (`landings[]`): `id, name, what, date, lat, lon, xy_m, published {..}` (what the source states),
  `source {cited, url, quote, confirmed}`, and our ground values there (`height_m`, `slope_at_point_deg`,
  `mean_slope_deg`, `flat`, `sun`, `earth`). Both landers listed ended tipped over on ground the 80 m map calls
  gentle: the plain example of what an 80 m slope cannot see.
- `regions_cells.json`: for each region, the 1 km cells: `xy_m[]` (centres), `flat[]`, `sun[]`, `earth[]`; for
  colouring a region cell by cell at the current weights (flat here is at the 8 degree limit only).
- `points_detail.json`: per point `discs {"1000".."5000"}` (flat shares, mean, median, 90th percentile slope, pixel
  count), `score_by_radius`, `histogram {"1000","2000"}` (41 counts of 80 m pixels: bin k = slope in [k, k + 1) deg,
  the last = 40 deg or more), `fine_5m` (`m5` and `m80` for the 1 km and 2 km discs, the tile, how far inside it).
- `when/<id>.json`: the hour-by-hour series of one point, hourly from `start_utc` for 12 lunar months (`hours`):
  `bits.sun`, `bits.earth`: base64 of packed bits, most significant bit first, one bit an hour (1 = the centre of
  the body is above our skyline); `months[]`: hours with Sun, Earth, both, per lunar month of `synodic_month_h`;
  `window`: the first lunar month hour by hour: `sun_el`, `sun_az`, `sun_skyline`, `earth_el`, `earth_az`,
  `earth_skyline` (degrees; the body is up when el > skyline); `skyline_deg[]`: our skyline every 0.5 deg of azimuth
  from north, eastward; `share_pct`: the same shares under other rules (any part of the disc, half the disc, the
  2 m height, ground level, a smooth Moon), for the "how sure" view; `at_start`; `far_field` (what the 240 m model
  beyond the 80 m grid changed: nothing at any of the six points).

## Where and when are kept apart
The score uses long-term averages only. The hourly series never rank a point.

## What to say on the page
- 80 m slopes understate roughness at lander scale: one pixel cannot show a boulder or a small crater.
- This is not NASA's site selection. NASA has not named the Moon Base site in the documents we read.
- A point whose `confirmed` is false carries a position transcribed by a third party and not yet checked by us at
  its primary source; label it so.
- The long-term maps are for ground level. On a crest, a mast of 2 m changes the hours of sunlight by tens of
  points (our base: 65 % at ground level, 91 % at 2 m, any part of the disc). Say which height a number is for.
- The 5 m slope is the slope of a surface that is about 90 % interpolated between laser tracks (Barker et al.
  2021); it shows more roughness than the 80 m slope, not all of it.
"""

DEFS = {
    "flat": "share (%) of the 80 m slope pixels (LDSM_80S_80MPP_ADJ) whose centre lies within 1,000 m of the point "
            "with slope below the limit (5, 8, 10 or 15 deg; default 8). flat_2km: the same within 2,000 m.",
    "sun": "long-term average visibility of the Sun (% of time steps with any part of the disc visible), "
           "AVGVISIB_75S_120M_201608, Mazarico et al. 2011, bilinear at the exact coordinate",
    "earth": "the same for the Earth, AVGVISIB_75S_120M_201608_EARTH",
    "score": "S = (w1 flat + w2 sun + w3 earth) / (w1 + w2 + w3); default weights 4 : 3 : 3; 0 to 100. Long-term "
             "averages only.",
    "robustness": "10,000 weightings drawn uniformly on the simplex (Dirichlet(1, 1, 1), numpy default_rng(67)) x "
                  "slope limits 5, 8, 10, 15 deg = 40,000 scenarios; rank_probability[k] = share of scenarios in "
                  "which the point has rank k + 1 among the five published points (our own base is not ranked).",
    "when": "hourly from start_utc for 12 mean synodic months. A body is up when its centre is above our skyline at "
            "its azimuth. Skyline: the LOLA 80 m model, every 0.5 deg, out to 250 km, seen from 2.5 m above the "
            "ground (ASSUMED height); where a sight line leaves the 80 m grid the 240 m model carries on (it raised "
            "no bearing at any of the six points). Sun and Earth: SPICE, DE440, MOON_ME, light time and aberration corrected, from the "
            "point. longest.*.cut_by_series_end marks a run that touches the start or end of the series (a lower "
            "bound).",
    "regions": "NASA's nine candidate landing regions for Artemis III (announced 28 October 2024) as the USGS grids "
               "them: each region's value is taken over the extent of its USGS 1 km navigational grid (McClernan 2024, "
               "doi:10.5066/P1MEQ6UK), which is a rectangle of 17 to 31 km, not NASA's own outline. flat = share of "
               "all 80 m pixels in that extent below the limit; sun, earth = mean of the long-term maps at those "
               "pixels' centres; score as for a point. best_cell = the 1 km cell with the highest default score "
               "(flat within 1 km of the cell's centre). A region's mean hides its best ground: compare regions with "
               "regions and points with points, never a region's mean with a point. rank_probability is among the "
               "regions present (see regions_missing).",
    "flat_5m": "the same share from the 5 m slope map of the LOLA site tile that covers the point (PGDA product 78, Barker "
               "et al. 2021): every 5 m pixel whose centre is within 1,000 m. About 90 % of 5 m pixels are interpolated.",
    "at_start": "hours from start_utc until the Sun (or the Earth) sets if it is up at the start, or rises if it is not",
    "reference": "values are set beside A. Duyar, NEURON Lunar Navigator (NASA Space Apps 2026), which uses DE421, "
                 "a 2 m height, 150 km reach and 1 deg azimuth steps; ours is an independent implementation from "
                 "the same NASA products (research note 12). No code or data of that tool is used.",
}


def light_pack(log=print) -> Dict:
    """A lighter set of map pictures cut from the ones `layers` wrote into the cache (same pixels, same encoding,
    regrouped): the five channels the page draws in two files, and the three other slope limits in a third."""
    from PIL import Image
    missing = [n for n in CUT1 if not os.path.isfile(cut1_path(n))]
    if missing:
        raise SystemExit(f"light pack: {', '.join(missing)} not found in {CUT1_DIR}; run `atlas.py layers` first")
    a, b, c = (np.asarray(Image.open(cut1_path(n))) for n in CUT1)
    files = {}

    def save(name, arr, mode, channels, unit):
        p = os.path.join(OUT, name)
        Image.fromarray(np.ascontiguousarray(arr), mode).save(p, optimize=True)
        files[name] = {"channels": channels, "full_scale": 100 if "relief" not in name else [1, 1], "unit": unit,
                       "bytes": os.path.getsize(p), "sha256": sha256(p)[:16]}
    save("light_flat8_sun_earth.png", np.dstack([a[..., 1], b[..., 1], b[..., 2]]), "RGB", ["flat_8", "sun", "earth"],
         "%: flat ground below 8 deg within 1 km; long-term Sun; long-term Earth")
    save("light_relief_mask.png", np.dstack([c[..., 1], c[..., 2]]), "LA", ["hillshade", "has_data"],
         "grey = hillshade (0 = no data, else (v - 1) / 254); alpha = 255 where the pixel has data")
    save("light_flat_5_10_15.png", np.dstack([a[..., 0], a[..., 2], b[..., 0]]), "RGB", ["flat_5", "flat_10", "flat_15"],
         "%: flat ground below 5 / 10 / 15 deg within 1 km")
    log("light pack: " + ", ".join(f"{k} {v['bytes'] / 1024:.0f} kB" for k, v in files.items()))
    return files


def regions_holding(src: Dict, x: float, y: float) -> List[str]:
    return [r["name"] for r in src.get("regions", []) if r["rect_xy_m"][0] <= x <= r["rect_xy_m"][2]
            and r["rect_xy_m"][1] <= y <= r["rect_xy_m"][3]]


def _cached(name: str):
    p = os.path.join(CACHE, "checks", name + ".json")
    return json.load(open(p, encoding="utf-8")) if os.path.isfile(p) else None


PLAIN_CHECK = {  # one plain sentence per check for the page (the tolerance and numbers are in the same entry)
    "1_sun_named": "At the six named points we counted the hours of sunlight ourselves, from ground level, and compared with NASA's long-term map.",
    "2_earth_named": "The same for hours with the Earth in view.",
    "1b_sun_sample": "The same sunlight comparison at 500 points picked at random round the pole.",
    "2b_earth_sample": "The same Earth-in-view comparison at the 500 random points.",
    "3_horizons": "Where the Sun and the Earth stand in the sky, ours against NASA JPL's Horizons service.",
    "4_published_slope": "Twenty spots a published study chose as gentle ground: is the ground gentle there on the 5 m maps we read?",
    "5_height": "The height of the ground where the IM-1 lander stands, ours against the published figure.",
    "6_pin": "Does the IM-1 pin sit in the right place on our map?",
    "7_inside_outside": "Does ground inside NASA's candidate regions score higher than ground outside them?",
    "8_landing_slope": "The slope of the ground where the IM-1 lander stands, ours against the published figure.",
    "9_table4": "Our numbers for the five points beside those of the published tool that inspired this page.",
    "10_earth_map_published": "The Earth-in-view map against the numbers a published study printed for twenty spots.",
}


def step_pack(log=print) -> Dict:
    src = load_sites()
    V = json.load(open(os.path.join(CACHE, "values.json"), encoding="utf-8"))
    Rb = json.load(open(os.path.join(CACHE, "robust.json"), encoding="utf-8"))
    W = json.load(open(os.path.join(CACHE, "when.json"), encoding="utf-8"))
    os.makedirs(os.path.join(OUT, "when"), exist_ok=True)
    fine, sweep = _cached("fine"), _cached("sweep")
    res_path = os.path.join(ROOT, "results", "E67_site_atlas.json")
    res = json.load(open(res_path, encoding="utf-8")) if os.path.isfile(res_path) else {}
    light = light_pack(log)
    detail = {"note": "per point: flat ground and score for discs of 1 to 5 km (80 m slope), the slope histogram within 1 and "
                      "2 km (counts of 80 m pixels in 1 deg bins, last bin = 40 deg or more), and the 5 m slope inside the "
                      "same discs where a LOLA 5 m site tile exists", "points": {}}
    pts = []
    for p in all_points(src):
        v, w = V["points"][p["id"]], W["points"][p["id"]]
        ranked = p["id"] in Rb["points"]["rank_probability"]
        f5 = ((fine or {}).get("points") or {}).get(p["id"])
        sw = ((sweep or {}).get("points") or {}).get(p["id"])
        if f5 or sw:
            detail["points"][p["id"]] = {"discs": sw and sw["discs"], "score_by_radius": sw and sw["score_by_radius"],
                                         "histogram": sw and sw["histogram"], "fine_5m": f5}
        m5 = f5 and f5.get("m5") and f5["m5"]["1000"]
        pts.append({
            "id": p["id"], "name": p["name"], "short_name": p.get("short_name", p["name"]),
            "reference_name": p.get("reference_name"), "what": p.get("what"), "what_detail": p.get("what_detail"),
            "lat": p["lat"], "lon": p["lon"], "xy_m": v["xy_m"],
            "in_regions": regions_holding(src, v["xy_m"][0], v["xy_m"][1]),
            "confirmed": str(p["source"].get("confirmed")).lower() == "true",
            "flat_5m": ({"tile": f5["tile"], **{f"{L:g}": round(m5[f"flat_{L:g}"], 1) for L in LIMITS},
                         "mean_slope_deg": round(m5["mean_slope_deg"], 2), "median_slope_deg": round(m5["median_slope_deg"], 2)}
                        if m5 else ({"tile": None, "note": "80 m only: no 5 m site tile covers this point"} if f5 else None)),
            "flat_by_radius_km": ({str(int(float(k) / 1000)): {f"{L:g}": round(d[f"flat_{L:g}"], 1) for L in LIMITS}
                                   for k, d in sw["discs"].items()} if sw else None),
            "source": p["source"], "ranked": ranked, "height_m": round(v["height_m"], 1),
            "slope_at_point_deg": round(v["slope_at_point_deg"], 1),
            "flat": {k: round(x, 1) for k, x in v["flat"].items()},
            "flat_2km": {f"{L:g}": round(v["within_2000m"][f"flat_{L:g}"], 1) for L in LIMITS},
            "mean_slope_deg": round(v["within_1000m"]["mean_slope_deg"], 2),
            "median_slope_deg": round(v["within_1000m"]["median_slope_deg"], 2),
            "slope_pixels_1km": v["within_1000m"]["pixels"],
            "sun": round(v["sun"], 1), "earth": round(v["earth"], 1),
            "score": {k: round(x, 1) for k, x in v["score"].items()},
            "rank_probability": Rb["points"]["rank_probability"].get(p["id"]),
            "worst_rank": Rb["points"]["worst_rank"].get(p["id"]),
            "when": {"sun_pct": w["share_pct"]["sun_centre_2.5m"], "earth_pct": w["share_pct"]["earth_centre_2.5m"],
                     "both_pct": w["both_pct"], "both_smooth_moon_pct": w["both_smooth_moon_pct"],
                     "longest_night_h": w["longest"]["night"], "longest_earth_blackout_h": w["longest"]["earth_blackout"],
                     "longest_both_up_h": w["longest"]["both_up"],
                     "at_start": w.get("at_start"),
                     "window": {k: w["window"][k] for k in ("sun_pct", "earth_pct", "both_pct", "both_smooth_moon_pct", "longest")},
                     "file": f"when/{p['id']}.json"}})
        one = {"id": p["id"], "name": p["name"], "start_utc": W["start_utc"], "hours": W["hours"], "step_h": 1,
               "months_n": W["months"], "synodic_month_h": W["synodic_month_h"], "window_hours": W["window_hours"],
               "height_m_above_ground": W["height_m"], "bit_order": "most significant bit first; bit i = hour i",
               **{k: w[k] for k in ("share_pct", "both_pct", "both_smooth_moon_pct", "longest", "at_start", "far_field", "months",
                                    "bits", "window", "skyline_deg", "skyline_no_data_bearings", "sun_el_range_deg",
                                    "earth_el_range_deg")}}
        with open(os.path.join(OUT, "when", f"{p['id']}.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(one, f, separators=(",", ":"))
    regs, cells = [], {}
    rr = Rb.get("regions") or {}
    for r in src.get("regions", []):
        v = V["regions"][r["id"]]
        regs.append({**{k: x for k, x in r.items() if k != "cells_xy_m"},
                     "flat": {k: round(x, 1) for k, x in v["flat"].items()}, "sun": round(v["sun"], 1),
                     "earth": round(v["earth"], 1), "score": {k: round(x, 1) for k, x in v["score"].items()},
                     "mean_slope_deg": round(v["mean_slope_deg"], 2), "median_slope_deg": round(v["median_slope_deg"], 2),
                     "pixels_80m": v["pixels_80m"],
                     "cell_scores": {k: round(x, 1) for k, x in v["cell_scores"].items()},
                     "best_cell": {k: (round(x, 1) if isinstance(x, float) and k in ("flat", "sun", "earth", "score") else x)
                                   for k, x in v["best_cell"].items()},
                     "rank_probability": rr.get("rank_probability", {}).get(r["id"]),
                     "worst_rank": rr.get("worst_rank", {}).get(r["id"])})
        cells[r["id"]] = {"xy_m": r["cells_xy_m"], **v["cell_values"]}
    with open(os.path.join(OUT, "regions_cells.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"note": "per 1 km cell of each region's USGS grid: centre (map metres), flat = % of 80 m pixels within "
                           "1 km of the centre below 8 deg, sun and earth = the long-term maps at the centre (%)",
                   "cell_size_m": 1000.0 / USGS["k0"], "regions": cells}, f, separators=(",", ":"))
    with open(os.path.join(OUT, "points_detail.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(detail, f, separators=(",", ":"), allow_nan=False)
    key = f"{DEFAULT_LIMIT:g}"
    rp = rr.get("rank_probability", {})
    regions_table = []
    for r in sorted(regs, key=lambda r: -r["score"][key]):
        pr = rp.get(r["id"]) or []
        cum = np.cumsum(pr) if pr else []
        regions_table.append({"id": r["id"], "name": r["name"], "score": r["score"][key], "flat": r["flat"][key], "sun": r["sun"],
                              "earth": r["earth"], "best_cell_score": r["best_cell"]["score"],
                              "first_pct": round(100.0 * pr[0], 1) if pr else None,
                              "top3_pct": round(100.0 * float(sum(pr[:3])), 1) if pr else None,
                              "median_rank": (int(np.argmax(cum >= 0.5)) + 1) if pr else None,
                              "worst_rank": r["worst_rank"]})
    checks = [{"id": c["id"], "title": c["title"], "plain": PLAIN_CHECK.get(c["id"]), "tolerance": c["tolerance"], "set": c["set"],
               "run": c["run"], "pass": c.get("pass")} for c in res.get("checks", [])]
    lj = json.load(open(os.path.join(OUT, "layers.json"), encoding="utf-8"))
    lj["light"] = {"note": "the same pixels and encoding as the files above, regrouped so the page can load less: the five "
                           "channels it draws are in the first two files (the third holds the other slope limits)",
                   "files": light}
    with open(os.path.join(OUT, "layers.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(lj, f, indent=1)
    order = sorted([p for p in pts if p["ranked"]], key=lambda p: -p["score"][f"{DEFAULT_LIMIT:g}"])
    doc = {"task": "B-133 / E67, cut 2", "made": time.strftime("%Y-%m-%d"),
           "tables": Rb.get("tables"), "regions_table": regions_table,
           "checks": checks, "checks_file": "results/E67_site_atlas.json",
           "checks_summary": {"passed": res.get("checks_passed"), "failed": res.get("checks_failed")},
           "definitions": DEFS, "default_limit_deg": DEFAULT_LIMIT, "limits_deg": list(LIMITS),
           "default_weights": {"flat": WEIGHTS[0], "sun": WEIGHTS[1], "earth": WEIGHTS[2]},
           "ranking_default": [p["id"] for p in order],
           "points": pts,
           "regions": regs, "regions_missing": src.get("regions_missing", []),
           "regions_source": src.get("regions_source"),
           "landings": [dict(L, xy_m=V["landings"][L["id"]]["xy_m"], height_m=round(V["landings"][L["id"]]["height_m"], 1),
                             slope_at_point_deg=round(V["landings"][L["id"]]["slope_at_point_deg"], 1),
                             mean_slope_deg=round(V["landings"][L["id"]]["within_1000m"]["mean_slope_deg"], 2),
                             flat={k: round(x, 1) for k, x in V["landings"][L["id"]]["flat"].items()},
                             sun=round(V["landings"][L["id"]]["sun"], 1), earth=round(V["landings"][L["id"]]["earth"], 1))
                        for L in src.get("landings", [])],
           "landings_note": src.get("landings_note"), "regions_names_source": src.get("regions_names_source"),
           "robustness": {"points": {k: Rb["points"][k] for k in ("scenarios", "weightings", "limits_deg", "seed", "first_by_limit")},
                          "regions": ({k: rr[k] for k in ("scenarios", "weightings", "limits_deg", "seed", "first_by_limit")}
                                      if rr else None)},
           "when": {"start_utc": W["start_utc"], "hours": W["hours"], "months": W["months"],
                    "synodic_month_h": W["synodic_month_h"], "window_hours": W["window_hours"]},
           "status": {"regions": "present" if src.get("regions") else "not yet in this build",
                      "landings": "present" if src.get("landings") else "not yet in this build",
                      "positions": "see each point's source.confirmed"},
           "sources": SOURCES, "source_note": src["note"]}
    with open(os.path.join(OUT, "sites.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, indent=1, allow_nan=False)
    with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(README)
    tot = sum(os.path.getsize(os.path.join(dp, x)) for dp, _, fs in os.walk(OUT) for x in fs
              if os.path.relpath(dp, OUT).split(os.sep)[0] in (".", "when"))        # not the whole-Moon folder (B-136)
    log(f"pack: {len(pts)} points, {len(doc['regions'])} regions, {len(doc['landings'])} landings; folder {tot / 1024:.0f} kB; "
        f"ranking {doc['ranking_default']}")
    return doc


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["layers", "regions", "values", "robust", "when", "pack"])
    ap.add_argument("--max-seconds", type=float, default=520.0)
    a = ap.parse_args()
    faulthandler.dump_traceback_later(a.max_seconds, exit=True)
    {"layers": step_layers, "regions": step_regions, "values": step_values, "robust": step_robust, "when": step_when,
     "pack": lambda: step_pack()}[a.cmd]()
