"""B-135 / E69: a small skyline network of our own (PREREG7 section 12; plan: experiments/phase7/nn/e69_plan.json).

It predicts the terrain skyline (the horizon's elevation angle at every bearing) at any point near the lunar south
pole from a coarse terrain file small enough to ship to a web page. Steps, each resumable and under nine minutes:

    python tools/site_atlas/skyline_nn.py prep        # raw copy of the 80 m model (memory-mapped), the coarse file
    python tools/site_atlas/skyline_nn.py points      # training points, held-out random points, named places
    python tools/site_atlas/skyline_nn.py converge    # the step schedule against its halved version, 200 points
    python tools/site_atlas/skyline_nn.py exact --set train|held|named [--max-seconds 500]     # exact skylines
    python tools/site_atlas/skyline_nn.py features --set train|held|named                      # coarse features
    python tools/site_atlas/skyline_nn.py assemble    # one memory-mapped table, folds, validation blocks, rows
    python tools/site_atlas/skyline_nn.py search      # three network sizes on every fold's training part
    python tools/site_atlas/skyline_nn.py select      # the size, from the validation parts only
    python tools/site_atlas/skyline_nn.py cv --fold k # test fold k: network and baselines (a) to (d)
    python tools/site_atlas/skyline_nn.py final       # the exported network and the baselines on all 20,000 points
    python tools/site_atlas/skyline_nn.py heldout     # the held-out set, once
    python tools/site_atlas/skyline_nn.py hours       # Sun, Earth and both up over E67's 12 lunar months, held-out
    python tools/site_atlas/skyline_nn.py export      # data/site_atlas/skyline/ (model, coarse file, test vectors, timing)
    python tools/site_atlas/skyline_nn.py results     # results/E69_skyline_nn.json, skyline_card.json, README.md

Method
  exact skyline   as tools/comms/earth_link.py horizon_wedge (the method of tools/illumination): straight rays in
                  the polar stereographic map plane at 360 grid bearings (0 = map +Y, towards lon 0; 90 = map +X,
                  towards lon 90 E; azimuth from north = grid bearing - longitude, the projection being conformal);
                  at each sample the terrain's elevation angle on the 1737.4 km sphere, exactly:
                      sin(el) = ((rt - ro) - rt c2 / 2) / sqrt((rt - ro)^2 + rt ro c2),
                  rt = R + terrain height, ro = R + ground height + observer height, c2 = the squared chord between
                  the two unit vectors = 16 R^2 d^2 / ((4 R^2 + rho_o^2)(4 R^2 + rho_s^2)) for map distance d (an
                  identity of the stereographic projection; it avoids subtracting nearly equal 3-D vectors). The
                  skyline is the largest value along the ray. LDEM_80S_80MPP_ADJ only (bilinear, samples off the
                  grid ignored), out to 150 km, observer 2 m and 2.5 m above the bilinear ground.
  steps           every 40 m to 4 km, then the larger of 80 m and 0.5 % (tools/site_atlas/atlas.py ray_steps).
  coarse file     block means of the same model, whole metres, int16; the only input of the features.
  features        18 numbers per point and bearing (FEATURES below), no coordinates.
  network         two hidden layers, tanh; it predicts the correction to the coarse skyline at 2 m and 2.5 m.
The reference tool (A. Duyar's NEURON Lunar Navigator) was read for its method only (research notes 12 and 13): no
code or data of it is used here. Nothing under lunarsim/ is imported or changed by this tool.
"""
from __future__ import annotations

import argparse
import ctypes
import faulthandler
import gzip
import hashlib
import json
import math
import os
import sys
import time
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CACHE = os.path.join(ROOT, ".cache", "site_atlas", "skyline")
EXP = os.path.join(ROOT, "experiments", "phase7", "nn")
OUT = os.path.join(ROOT, "data", "site_atlas", "skyline")
RESULTS = os.path.join(ROOT, "results", "E69_skyline_nn.json")
DEM_TIF = os.path.join(ROOT, ".cache", "comms", "LDEM_80S_80MPP_ADJ.TIF")
SITES = os.path.join(ROOT, "data", "site_atlas", "sites.json")
PLAN = os.path.join(EXP, "e69_plan.json")
CHOICE = os.path.join(EXP, "e69_choice.json")
RUNLOG = os.path.join(EXP, "logs", "runlog.jsonl")

R_MOON = 1_737_400.0                 # Spec: the LOLA reference sphere (as tools/comms/earth_link.py)
PX80, N80, HALF = 80.0, 7600, 304000.0
LAT_EDGE = -83.5
N_TRAIN, N_HELD = 20_000, 500
SEEDS = {"train": 6901, "held": 6902, "folds": 6903, "val": 6904, "az": 6905, "net": 6910, "gb": 6920, "vectors": 6930}
HEIGHTS = (2.0, 2.5)                 # m above the ground; index 1 (2.5 m) is the primary height
PRIMARY = 1
BEARINGS = np.arange(360.0)
REACH_M = 150_000.0
BLOCK_M = 30_000.0
N_FOLDS = 5
PART = 1000                          # points per cached part
BLOCK_SIZES = (8, 10, 16)            # candidate block sizes, pixels of 80 m
FILE_LIMIT = 1_000_000               # bytes: "under 1 MB compressed"
AZ_STRIDE = 4                        # training rows: every 4th bearing, random offset per point
FILL_DEG = -10.0                     # a band with no terrain sample (the ray has left the grid)
CLIP_DEG = (-45.0, 60.0)
N_BANDS = 10
FEATURES = [
    "coarse_skyline_deg",            # 0  the largest elevation angle along the ray on the coarse file, observer 2.5 m
    "angle_0.5_cell_deg",            # 1  elevation angle of the coarse terrain half a cell away
    "angle_1_cell_deg",              # 2
    "angle_1.5_cell_deg",            # 3
    "angle_2_cell_deg",              # 4
    "max_angle_2_to_4_cells_deg",    # 5  largest angle in (2, 4] cells
    "max_angle_4_to_8_cells_deg",    # 6
    "max_angle_8_to_16_cells_deg",   # 7
    "max_angle_16_to_32_cells_deg",  # 8
    "max_angle_32_to_64_cells_deg",  # 9
    "max_angle_beyond_64_cells_deg", # 10 (64 cells, 150 km]
    "log2_distance_of_max_cells",    # 11 log2(distance of the coarse skyline's maker / cell)
    "log10_1p_relief_m",             # 12 log10(1 + standard deviation of the centre and eight ring samples one cell away)
    "ring_angle_deg",                # 13 atan((mean of the ring - centre) / cell): above 0 in a hollow, below on a top
    "slope_along_deg",               # 14 atan((ring ahead - ring behind) / 2 cells)
    "abs_slope_across_deg",          # 15 atan(|ring right - ring left| / 2 cells)
    "ridge_along_deg",               # 16 atan((height at the maker - mean one cell before and after) / its distance)
    "ridge_across_deg",              # 17 the same with the two samples one cell to the left and right of the ray
]
N_FEAT = len(FEATURES)


# ------------------------------------------------------------------------------------------------ housekeeping
def free_gb() -> float:
    class MS(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong)] + \
                   [(n, ctypes.c_ulonglong) for n in ("ullTotalPhys", "ullAvailPhys", "ullTotalPageFile",
                                                      "ullAvailPageFile", "ullTotalVirtual", "ullAvailVirtual",
                                                      "ullAvailExtendedVirtual")]
    try:
        m = MS()
        m.dwLength = ctypes.sizeof(m)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        return m.ullAvailPhys / 2 ** 30
    except Exception:
        return float("nan")


def peak_mb() -> float:
    try:
        from ctypes import wintypes

        class PMC(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD)] + \
                       [(n, ctypes.c_size_t) for n in ("PeakWorkingSetSize", "WorkingSetSize", "QuotaPeakPagedPoolUsage",
                                                       "QuotaPagedPoolUsage", "QuotaPeakNonPagedPoolUsage",
                                                       "QuotaNonPagedPoolUsage", "PagefileUsage", "PeakPagefileUsage")]
        c = PMC()
        c.cb = ctypes.sizeof(c)
        h = ctypes.windll.kernel32.GetCurrentProcess
        h.restype = wintypes.HANDLE
        f = ctypes.windll.psapi.GetProcessMemoryInfo
        f.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD]
        f(h(), ctypes.byref(c), c.cb)
        return round(c.PeakWorkingSetSize / 1e6, 1)
    except Exception:
        return float("nan")


MIN_FREE_GB = 0.8                    # the gate before a heavy chunk; --min-free-gb lowers it for the light steps


def need_memory(gb: Optional[float] = None, wait_s: float = 240.0) -> float:
    """At least `gb` GB of free physical memory before a chunk (waits up to wait_s, then stops)."""
    gb = MIN_FREE_GB if gb is None else gb
    t = time.time()
    g = free_gb()
    while g < gb and time.time() - t < wait_s:
        time.sleep(5.0)
        g = free_gb()
    if g < gb:
        raise SystemExit(f"{g:.2f} GB free, under {gb} GB: not started (run the step again later)")
    return g


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def data_stamp() -> str:
    """sha256 (first 16 hex digits) of the source of every function that makes an exact skyline or a feature: it
    must be the same in every data run and at the end (the rest of this file may grow in between)."""
    import inspect
    fs = (xy_of, Grid, exact_steps, coarse_steps, band_index, march, to_deg, exact_skyline, coarse_features, cap_points)
    src = "".join(inspect.getsource(f) for f in fs) + repr((R_MOON, PX80, N80, HALF, LAT_EDGE, HEIGHTS, REACH_M, FILL_DEG,
                                                           CLIP_DEG, N_BANDS, PART))
    return hashlib.sha256(src.encode("utf-8")).hexdigest()[:16]


def runlog(step: str, t0: float, **kw) -> None:
    os.makedirs(os.path.dirname(RUNLOG), exist_ok=True)
    row = {"step": step, "at": now(), "seconds": round(time.time() - t0, 1), "peak_mb": peak_mb(),
           "data_stamp": DATA_STAMP, **kw}
    with open(RUNLOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")


def _c(*a: str) -> str:
    return os.path.join(CACHE, *a)


def dump(path: str, doc, indent: Optional[int] = 1) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, indent=indent, ensure_ascii=False)
        f.write("\n")


def load(path: str):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# ------------------------------------------------------------------------------------------------ geometry
def xy_of(lat_deg, lon_deg, R: float = R_MOON):
    """South polar stereographic map coordinates (m), true at the pole (as tools/site_atlas/atlas.py xy_of)."""
    r = 2.0 * R * np.tan(np.radians(90.0 + np.asarray(lat_deg, float)) / 2.0)
    lo = np.radians(np.asarray(lon_deg, float))
    return r * np.sin(lo), r * np.cos(lo)


def latlon_of(X, Y, R: float = R_MOON):
    X, Y = np.asarray(X, float), np.asarray(Y, float)
    return -90.0 + np.degrees(2.0 * np.arctan(np.hypot(X, Y) / (2.0 * R))), np.degrees(np.arctan2(X, Y)) % 360.0


class Grid:
    """A square north-up grid centred on the pole (row 0 = north, +Y), bilinear between pixel centres."""

    def __init__(self, z: np.ndarray, px: float, half: float = HALF):
        self.z = z
        self.n = int(z.shape[0])
        assert z.shape[0] == z.shape[1] and abs(self.n * px - 2.0 * half) < 1e-6
        self.flat = np.asarray(z).reshape(-1)
        self.px, self.half = float(px), float(half)

    def sample(self, X, Y) -> Tuple[np.ndarray, Optional[np.ndarray]]:
        """Heights (float64) at map points and the mask of points inside the pixel centres (None = all inside)."""
        n = self.n
        u = (np.asarray(X, float) + self.half) / self.px - 0.5
        v = (self.half - np.asarray(Y, float)) / self.px - 0.5
        ok = (u >= 0) & (u <= n - 1) & (v >= 0) & (v <= n - 1)
        i0 = np.clip(np.floor(u), 0, n - 2).astype(np.int64)
        j0 = np.clip(np.floor(v), 0, n - 2).astype(np.int64)
        fu, fv = u - i0, v - j0
        k = j0 * n + i0
        f = self.flat
        out = (f[k] * (1.0 - fu) + f[k + 1] * fu) * (1.0 - fv) + (f[k + n] * (1.0 - fu) + f[k + n + 1] * fu) * fv
        return out, (None if ok.all() else ok)


def exact_steps(reach: float = REACH_M, halve: bool = False) -> np.ndarray:
    """Every 40 m to 4 km, then the larger of 80 m and 0.5 % (atlas.ray_steps); halve=True halves every step."""
    a, g, lin = (20.0, 1.0025, 40.0) if halve else (40.0, 1.005, 80.0)
    d, out = a, []
    while d <= reach + 1e-6:
        out.append(d)
        d = d + a if d < 4000.0 else max(d * g, d + lin)
    return np.array(out)


def coarse_steps(cell: float, reach: float = REACH_M) -> np.ndarray:
    """Half a coarse cell, to the reach."""
    return 0.5 * cell * np.arange(1, int(math.floor(reach / (0.5 * cell) + 1e-9)) + 1)


def band_index(n_steps: int) -> np.ndarray:
    """Band of step k = 1.. (distance k half-cells): the first four steps one band each, then (2,4], (4,8], (8,16],
    (16,32], (32,64] cells and everything beyond 64 cells."""
    k = np.arange(1, n_steps + 1)
    b = np.where(k <= 4, k - 1, np.minimum(4 + np.ceil(np.log2(k / 8.0) - 1e-12).astype(int), N_BANDS - 1))
    return b.astype(int)


def march(grid: Grid, X, Y, z0, heights: Sequence[float], bearings_deg, steps, bands: bool = False,
          track: Optional[int] = None, R: float = R_MOON) -> Dict[str, np.ndarray]:
    """The sine of the skyline's elevation angle per height, point and bearing: the largest along each ray.
    With bands=True also the largest per distance band, and with track=i the distance of the maker, for height i."""
    X, Y, z0 = np.asarray(X, float), np.asarray(Y, float), np.asarray(z0, float)
    b = np.radians(np.asarray(bearings_deg, float))
    sb, cb = np.sin(b)[None, :], np.cos(b)[None, :]
    N, M = len(X), len(b)
    R4 = 4.0 * R * R
    ko = (4.0 * R4 / (R4 + X * X + Y * Y))[:, None]                    # 16 R^2 / (4 R^2 + rho_o^2)
    ro = [(R + z0 + h)[:, None] for h in heights]
    best = np.full((len(heights), N, M), -np.inf)
    out: Dict[str, np.ndarray] = {"sin": best}
    bi = band_index(len(steps)) if bands else None
    if bands:
        out["bands"] = np.full((N_BANDS, N, M), -np.inf)
    if track is not None:
        out["dist"] = np.zeros((N, M))
    X1, Y1 = X[:, None], Y[:, None]
    for k, d in enumerate(steps):
        Xs, Ys = X1 + d * sb, Y1 + d * cb
        z, ok = grid.sample(Xs, Ys)
        c2 = (d * d) * ko / (R4 + Xs * Xs + Ys * Ys)
        rt = R + z
        for i in range(len(heights)):
            dr = rt - ro[i]
            s = (dr - 0.5 * rt * c2) / np.sqrt(dr * dr + rt * ro[i] * c2)
            if ok is not None:
                s[~ok] = np.nan                                         # off the grid: ignored, as horizon_wedge does
            if i == track:
                up = s > best[i]
                out["dist"][up] = d
                if bands:
                    np.fmax(out["bands"][bi[k]], s, out=out["bands"][bi[k]])
            np.fmax(best[i], s, out=best[i])
    return out


def to_deg(s: np.ndarray, fill: float = np.nan) -> np.ndarray:
    a = np.degrees(np.arcsin(np.clip(s, -1.0, 1.0)))
    return np.where(np.isfinite(s), a, fill)


def exact_skyline(grid: Grid, X, Y, steps: Optional[np.ndarray] = None, heights=HEIGHTS, bearings=BEARINGS,
                  batch: int = 200) -> Tuple[np.ndarray, np.ndarray]:
    """Ground heights (N) and exact skylines in degrees (heights, N, bearings); NaN where no terrain was sampled."""
    steps = exact_steps() if steps is None else steps
    X, Y = np.asarray(X, float), np.asarray(Y, float)
    z0 = np.empty(len(X))
    sky = np.empty((len(heights), len(X), len(bearings)), np.float32)
    for a in range(0, len(X), batch):
        sl = slice(a, a + batch)
        z, ok = grid.sample(X[sl], Y[sl])
        if ok is not None or not np.isfinite(z).all():
            raise SystemExit("a point lies off the 80 m grid or on a pixel without data")
        z0[sl] = z
        sky[:, sl] = to_deg(march(grid, X[sl], Y[sl], z, heights, bearings, steps)["sin"])
    return z0, sky


def coarse_features(grid: Grid, X, Y, bearings=BEARINGS) -> Dict[str, np.ndarray]:
    """The 18 inputs per point and bearing (N, M, 18), the coarse skyline at each height (H, N, M) and the coarse
    ground height (N), from the coarse grid alone."""
    X, Y = np.asarray(X, float), np.asarray(Y, float)
    c = grid.px
    z0, ok = grid.sample(X, Y)
    if ok is not None:
        raise SystemExit("a point lies outside the coarse grid's pixel centres")
    m = march(grid, X, Y, z0, HEIGHTS, bearings, coarse_steps(c), bands=True, track=PRIMARY)
    sky = to_deg(m["sin"])
    N, M = len(X), len(bearings)
    F = np.empty((N, M, N_FEAT))
    F[..., 0] = sky[PRIMARY]
    F[..., 1:11] = np.moveaxis(to_deg(m["bands"], FILL_DEG), 0, -1)
    F[..., 11] = np.log2(m["dist"] / c)
    b = np.radians(np.asarray(bearings, float))
    X1, Y1, zc = X[:, None], Y[:, None], z0[:, None]
    ring = np.empty((8, N, M))
    for k in range(8):
        a = b + k * (math.pi / 4.0)
        z, ok = grid.sample(X1 + c * np.sin(a)[None, :], Y1 + c * np.cos(a)[None, :])
        ring[k] = z if ok is None else np.where(ok, z, zc)
    mean9 = (ring.sum(axis=0) + zc) / 9.0
    var9 = (((ring - mean9) ** 2).sum(axis=0) + (zc - mean9) ** 2) / 9.0
    F[..., 12] = np.log10(1.0 + np.sqrt(var9))
    F[..., 13] = np.degrees(np.arctan((ring.mean(axis=0) - zc) / c))
    F[..., 14] = np.degrees(np.arctan((ring[0] - ring[4]) / (2.0 * c)))
    F[..., 15] = np.degrees(np.arctan(np.abs(ring[2] - ring[6]) / (2.0 * c)))
    sb, cb = np.sin(b)[None, :], np.cos(b)[None, :]
    dm = m["dist"]
    Xm, Ym = X1 + dm * sb, Y1 + dm * cb
    zm, ok = grid.sample(Xm, Ym)                                        # the maker is always on the grid

    def at(dx, dy):
        z, ok = grid.sample(Xm + dx, Ym + dy)
        return z if ok is None else np.where(ok, z, zm)
    F[..., 16] = np.degrees(np.arctan((zm - 0.5 * (at(-c * sb, -c * cb) + at(c * sb, c * cb))) / dm))
    F[..., 17] = np.degrees(np.arctan((zm - 0.5 * (at(c * cb, -c * sb) + at(-c * cb, c * sb))) / dm))
    F[..., :11] = np.clip(F[..., :11], CLIP_DEG[0], CLIP_DEG[1])
    return {"F": F, "sky": sky, "z0": z0}


# ------------------------------------------------------------------------------------------------ plain Python
# The reference implementation FRONTEND ports: math only, one point and one bearing at a time. tests/test_skyline_nn.py
# checks that it equals coarse_features above. `z` is the coarse grid as a flat sequence, row 0 = north.
def ref_sample(z: Sequence[float], n: int, px: float, x: float, y: float, half: float = HALF) -> Optional[float]:
    u = (x + half) / px - 0.5
    v = (half - y) / px - 0.5
    if not (0.0 <= u <= n - 1 and 0.0 <= v <= n - 1):
        return None
    i0 = min(max(int(math.floor(u)), 0), n - 2)
    j0 = min(max(int(math.floor(v)), 0), n - 2)
    fu, fv = u - i0, v - j0
    k = j0 * n + i0
    return (z[k] * (1.0 - fu) + z[k + 1] * fu) * (1.0 - fv) + (z[k + n] * (1.0 - fu) + z[k + n + 1] * fu) * fv


def ref_features(z: Sequence[float], n: int, px: float, x: float, y: float, bearing_deg: float,
                 h: float = HEIGHTS[PRIMARY], R: float = R_MOON, reach: float = REACH_M) -> List[float]:
    """The 18 inputs of one point (map x, y in metres) and one grid bearing (degrees), from the coarse grid."""
    z0 = ref_sample(z, n, px, x, y)
    if z0 is None:
        raise ValueError("the point is outside the coarse grid")
    b = math.radians(bearing_deg)
    sb, cb = math.sin(b), math.cos(b)
    R4 = 4.0 * R * R
    ko = 4.0 * R4 / (R4 + x * x + y * y)
    ro = R + z0 + h
    best, dist = -math.inf, 0.0
    bands = [-math.inf] * N_BANDS
    for k in range(1, int(math.floor(reach / (0.5 * px) + 1e-9)) + 1):
        d = 0.5 * px * k
        xs, ys = x + d * sb, y + d * cb
        zt = ref_sample(z, n, px, xs, ys)
        if zt is None:
            continue
        c2 = d * d * ko / (R4 + xs * xs + ys * ys)
        rt = R + zt
        dr = rt - ro
        s = (dr - 0.5 * rt * c2) / math.sqrt(dr * dr + rt * ro * c2)
        band = k - 1 if k <= 4 else min(4 + int(math.ceil(math.log2(k / 8.0) - 1e-12)), N_BANDS - 1)
        if s > bands[band]:
            bands[band] = s
        if s > best:
            best, dist = s, d

    def deg(s: float) -> float:
        return math.degrees(math.asin(min(1.0, max(-1.0, s))))

    def clip(a: float) -> float:
        return min(CLIP_DEG[1], max(CLIP_DEG[0], a))
    f = [clip(deg(best))] + [clip(deg(s)) if s > -math.inf else FILL_DEG for s in bands]
    f.append(math.log2(dist / px))
    ring = []
    for k in range(8):
        a = b + k * (math.pi / 4.0)
        zr = ref_sample(z, n, px, x + px * math.sin(a), y + px * math.cos(a))
        ring.append(z0 if zr is None else zr)
    mean9 = (sum(ring) + z0) / 9.0
    var9 = (sum((r - mean9) ** 2 for r in ring) + (z0 - mean9) ** 2) / 9.0
    f.append(math.log10(1.0 + math.sqrt(var9)))
    f.append(math.degrees(math.atan((sum(ring) / 8.0 - z0) / px)))
    f.append(math.degrees(math.atan((ring[0] - ring[4]) / (2.0 * px))))
    f.append(math.degrees(math.atan(abs(ring[2] - ring[6]) / (2.0 * px))))
    xm, ym = x + dist * sb, y + dist * cb
    zm = ref_sample(z, n, px, xm, ym)

    def at(dx: float, dy: float) -> float:
        zz = ref_sample(z, n, px, xm + dx, ym + dy)
        return zm if zz is None else zz
    f.append(math.degrees(math.atan((zm - 0.5 * (at(-px * sb, -px * cb) + at(px * sb, px * cb))) / dist)))
    f.append(math.degrees(math.atan((zm - 0.5 * (at(px * cb, -px * sb) + at(-px * cb, px * sb))) / dist)))
    return f


def ref_forward(w: Dict, f: Sequence[float]) -> List[float]:
    """The network from its JSON weights, plain Python: the skyline in degrees at 2 m and 2.5 m for one input row."""
    x = [(f[i] - w["mean"][i]) / w["std"][i] for i in range(len(f))]
    for layer in w["layers"]:
        y = [sum(wi * xi for wi, xi in zip(row, x)) + b for row, b in zip(layer["weight"], layer["bias"])]
        x = [math.tanh(v) for v in y] if layer["activation"] == "tanh" else y
    return [f[0] + v for v in x]


# ------------------------------------------------------------------------------------------------ data files
def dem80() -> Grid:
    p = _c("ldem80.f32")
    if not os.path.isfile(p):
        raise SystemExit("run the prep step first")
    return Grid(np.memmap(p, dtype="<f4", mode="r", shape=(N80, N80)), PX80)


def encode_coarse(q: np.ndarray) -> bytes:
    """int16 heights -> row-wise differences (first column kept), little-endian, gzip."""
    d = q.astype(np.int16).copy()
    d[:, 1:] = (q[:, 1:].astype(np.int32) - q[:, :-1].astype(np.int32)).astype(np.int16)
    return gzip.compress(d.astype("<i2").tobytes(), compresslevel=9, mtime=0)


def decode_coarse(raw: bytes, n: int) -> np.ndarray:
    d = np.frombuffer(gzip.decompress(raw), dtype="<i2").reshape(n, n).astype(np.int32)
    return np.cumsum(d, axis=1).astype(np.int16)


def coarse_grid() -> Grid:
    info = load(_c("prep.json"))
    B = info["block_px"]
    return Grid(np.load(_c(f"coarse_b{B}.npy")).astype(np.float64), PX80 * B)


def step_prep(log=print) -> Dict:
    import rasterio
    from rasterio.windows import Window
    t0 = time.time()
    os.makedirs(CACHE, exist_ok=True)
    need_memory()
    raw = _c("ldem80.f32")
    nan = 0
    if not os.path.isfile(raw):
        mm = np.memmap(raw + ".tmp", dtype="<f4", mode="w+", shape=(N80, N80))
        with rasterio.open(DEM_TIF) as ds:
            assert (ds.width, ds.height) == (N80, N80) and abs(ds.transform.a - PX80) < 1e-9 and \
                abs(ds.transform.c + HALF) < 1e-6 and abs(ds.transform.f - HALF) < 1e-6
            for r in range(0, N80, 512):
                h = min(512, N80 - r)
                mm[r:r + h] = ds.read(1, window=Window(0, r, N80, h))
        mm.flush()
        del mm
        os.replace(raw + ".tmp", raw)
    z = np.memmap(raw, dtype="<f4", mode="r", shape=(N80, N80))
    sizes = {}
    for B in BLOCK_SIZES:
        n = N80 // B
        acc = np.zeros((n, n))
        for r in range(0, N80, B * 50):                                  # 50 coarse rows at a time
            blk = np.asarray(z[r:r + B * 50], dtype=np.float64)
            nan += int(np.isnan(blk).sum()) if B == BLOCK_SIZES[0] else 0
            acc[r // B:r // B + blk.shape[0] // B] = blk.reshape(blk.shape[0] // B, B, n, B).mean(axis=(1, 3))
        q = np.rint(acc).astype(np.int16)
        assert np.abs(acc).max() < 32000
        enc = encode_coarse(q)
        assert np.array_equal(decode_coarse(enc, n), q)
        np.save(_c(f"coarse_b{B}.npy"), q)
        with open(_c(f"coarse_b{B}.i16d.gz"), "wb") as f:
            f.write(enc)
        sizes[str(B)] = {"block_px": B, "cell_m": PX80 * B, "n": n, "bytes_delta_gzip": len(enc),
                         "bytes_plain_gzip": len(gzip.compress(q.astype("<i2").tobytes(), 9, mtime=0)),
                         "bytes_raw": int(q.nbytes), "rounding_max_m": float(np.abs(acc - q).max()),
                         "height_range_m": [int(q.min()), int(q.max())]}
        log(f"block {B} ({PX80 * B:.0f} m, {n} x {n}): {len(enc):,} bytes as row differences + gzip "
            f"({sizes[str(B)]['bytes_plain_gzip']:,} plain gzip, {q.nbytes:,} raw)")
    chosen = next(B for B in BLOCK_SIZES if sizes[str(B)]["bytes_delta_gzip"] < FILE_LIMIT)
    info = {"dem": {"file": os.path.basename(DEM_TIF), "sha256": sha256(DEM_TIF), "raw_copy": "ldem80.f32 (float32, "
                    "little-endian, 7600 x 7600, row 0 = north)", "pixels_without_data": nan},
            "candidates": sizes, "rule": f"the smallest block of {list(BLOCK_SIZES)} whose file is under {FILE_LIMIT:,} bytes",
            "block_px": chosen, "cell_m": PX80 * chosen, "n": N80 // chosen, "made": now()}
    dump(_c("prep.json"), info)
    log(f"chosen block: {chosen} pixels = {PX80 * chosen:.0f} m; {nan} pixels without data in the 80 m model")
    runlog("prep", t0, block_px=chosen)
    return info


def cap_points(n: int, seed: int) -> Tuple[np.ndarray, np.ndarray]:
    """n points uniform by area between LAT_EDGE and the pole (sin(latitude) uniform), longitudes uniform."""
    rng = np.random.default_rng(seed)
    s0 = math.sin(math.radians(-LAT_EDGE))
    lat = -np.degrees(np.arcsin(s0 + (1.0 - s0) * rng.random(n)))
    lon = 360.0 * rng.random(n)
    return lat, lon


DATA_STAMP = data_stamp()            # taken once, at import


def named_places() -> List[Dict]:
    d = load(SITES)
    out, seen = [], {}
    for kind, rows in (("point", d["points"]), ("landing", d["landings"])):
        for p in rows:
            key = (round(p["lat"], 6), round(p["lon"], 6))
            if key in seen:
                seen[key]["also"] = seen[key].get("also", []) + [p["id"]]
                continue
            rec = {"id": p["id"], "name": p.get("short_name") or p["name"], "kind": kind, "lat": p["lat"], "lon": p["lon"]}
            seen[key] = rec
            out.append(rec)
    return out


def point_set(name: str) -> Dict[str, np.ndarray]:
    return dict(np.load(_c(f"points_{name}.npz"), allow_pickle=False))


def step_points(log=print) -> Dict:
    t0 = time.time()
    info = {}
    for name, n, seed in (("train", N_TRAIN, SEEDS["train"]), ("held", N_HELD, SEEDS["held"])):
        lat, lon = cap_points(n, seed)
        X, Y = xy_of(lat, lon)
        np.savez(_c(f"points_{name}.npz"), lat=lat, lon=lon, X=X, Y=Y)
        info[name] = {"n": n, "seed": seed, "lat_range": [float(lat.min()), float(lat.max())]}
    P = named_places()
    lat, lon = np.array([p["lat"] for p in P]), np.array([p["lon"] for p in P])
    X, Y = xy_of(lat, lon)
    np.savez(_c("points_named.npz"), lat=lat, lon=lon, X=X, Y=Y)
    dump(_c("named.json"), P)
    info["named"] = {"n": len(P), "ids": [p["id"] for p in P], "also": {p["id"]: p["also"] for p in P if p.get("also")}}
    tr, he = point_set("train"), point_set("held")
    d2 = ((he["X"][:, None] - tr["X"][None, :]) ** 2 + (he["Y"][:, None] - tr["Y"][None, :]) ** 2).min(axis=1)
    info["held"]["nearest_training_point_m"] = {"min": float(np.sqrt(d2.min())), "median": float(np.sqrt(np.median(d2)))}
    dump(_c("points.json"), info)
    log(json.dumps(info))
    runlog("points", t0)
    return info


def n_parts(name: str) -> int:
    return int(math.ceil(len(point_set(name)["X"]) / PART))


def step_exact(name: str, max_s: float, log=print) -> bool:
    """Exact skylines of one point set, PART points per cached file; returns True when every part exists."""
    t_start = time.time()
    P = point_set(name)
    grid = dem80()
    steps = exact_steps()
    per_part = 0.0
    for i in range(n_parts(name)):
        f = _c(f"exact_{name}_{i:03d}.npz")
        if os.path.isfile(f):
            continue
        if time.time() - t_start + 1.25 * per_part > max_s - 20.0:
            log(f"exact {name}: time limit before part {i}; run again to continue")
            return False
        g = need_memory()
        t0 = time.time()
        sl = slice(i * PART, (i + 1) * PART)
        z0, sky = exact_skyline(grid, P["X"][sl], P["Y"][sl], steps)
        np.savez(f + ".tmp.npz", z0=z0, sky=sky)
        os.replace(f + ".tmp.npz", f)
        per_part = time.time() - t0
        log(f"exact {name} part {i + 1}/{n_parts(name)}: {len(z0)} points x 360 bearings x {len(steps)} steps x "
            f"{len(HEIGHTS)} heights, {per_part:.0f} s, peak {peak_mb()} MB, {g:.2f} GB free before")
        runlog("exact", t0, set=name, part=i, points=int(len(z0)), free_gb_before=round(g, 2))
    return True


def step_features(name: str, max_s: float, log=print) -> bool:
    t_start = time.time()
    P = point_set(name)
    grid = coarse_grid()
    per_part = 0.0
    for i in range(n_parts(name)):
        f = _c(f"feat_{name}_{i:03d}.npz")
        if os.path.isfile(f):
            continue
        if time.time() - t_start + 1.25 * per_part > max_s - 20.0:
            log(f"features {name}: time limit before part {i}; run again to continue")
            return False
        g = need_memory()
        t0 = time.time()
        sl = slice(i * PART, (i + 1) * PART)
        X, Y = P["X"][sl], P["Y"][sl]
        F = np.empty((len(X), 360, N_FEAT), np.float32)
        sky = np.empty((len(HEIGHTS), len(X), 360), np.float32)
        z0 = np.empty(len(X))
        for a in range(0, len(X), 250):
            r = coarse_features(grid, X[a:a + 250], Y[a:a + 250])
            F[a:a + 250], sky[:, a:a + 250], z0[a:a + 250] = r["F"], r["sky"], r["z0"]
        if not np.isfinite(F).all():
            raise SystemExit("a feature is not finite")
        np.savez(f + ".tmp.npz", F=F, sky=sky, z0=z0)
        os.replace(f + ".tmp.npz", f)
        per_part = time.time() - t0
        log(f"features {name} part {i + 1}/{n_parts(name)}: {len(X)} points, {per_part:.0f} s, peak {peak_mb()} MB")
        runlog("features", t0, set=name, part=i, points=int(len(X)), free_gb_before=round(g, 2))
    return True


def load_parts(kind: str, name: str, key: str) -> np.ndarray:
    parts = [np.load(_c(f"{kind}_{name}_{i:03d}.npz"))[key] for i in range(n_parts(name))]
    return np.concatenate(parts, axis=1 if parts[0].ndim == 3 and key == "sky" else 0)


def step_converge(log=print) -> Dict:
    """The step schedule against its halved version on the first 200 training points (both heights, 360 bearings)."""
    t0 = time.time()
    need_memory()
    P = point_set("train")
    X, Y = P["X"][:200], P["Y"][:200]
    grid = dem80()
    s1, s2 = exact_steps(), exact_steps(halve=True)
    _, a = exact_skyline(grid, X, Y, s1)
    _, b = exact_skyline(grid, X, Y, s2)
    d = np.abs(a.astype(float) - b.astype(float))
    info = {"points": 200, "bearings": 360, "heights_m": list(HEIGHTS), "steps": int(len(s1)), "steps_halved": int(len(s2)),
            "schedule": "40 m to 4 km, then the larger of 80 m and 0.5 % to 150 km",
            "halved": "20 m to 4 km, then the larger of 40 m and 0.25 % to 150 km",
            "abs_change_deg": {"mean": float(d.mean()), "median": float(np.median(d)), "p95": float(np.percentile(d, 95)),
                               "p99": float(np.percentile(d, 99)), "p99.9": float(np.percentile(d, 99.9)), "max": float(d.max())},
            "share_changed_more_than_0.05_deg": float((d > 0.05).mean()),
            "share_changed_more_than_0.01_deg": float((d > 0.01).mean()),
            "mean_signed_change_deg": float((b.astype(float) - a.astype(float)).mean()),
            "by_height": {str(h): {"mean": float(d[i].mean()), "max": float(d[i].max())} for i, h in enumerate(HEIGHTS)},
            "seconds": round(time.time() - t0, 1), "made": now()}
    dump(_c("converge.json"), info)
    log(json.dumps(info["abs_change_deg"]) + f"; {info['seconds']} s, peak {peak_mb()} MB")
    runlog("converge", t0)
    return info


# ------------------------------------------------------------------------------------------------ split and rows
SIZES = (24, 48, 72)
TRAIN = {"lr": 2e-3, "epochs": 30, "batch": 2048, "beta": 0.5, "patience": 8}
GB_ARGS = {"loss": "absolute_error", "max_iter": 300, "learning_rate": 0.1, "max_leaf_nodes": 31,
           "min_samples_leaf": 200, "early_stopping": False}
GB_THREADS = 2
METHODS = ("network", "none", "coarse", "linear", "boosting")
MAKER_BINS = [("maker within 2 cells (1.6 km)", -np.inf, 1.0), ("maker 2 to 8 cells (1.6 to 6.4 km)", 1.0, 3.0),
              ("maker 8 to 32 cells (6.4 to 25.6 km)", 3.0, 5.0), ("maker beyond 32 cells (25.6 km)", 5.0, np.inf)]
RING_BINS = [("on a coarse top (ring angle <= -3 deg)", -np.inf, -3.0), ("ring angle -3 to -1 deg", -3.0, -1.0),
             ("ring angle -1 to 1 deg", -1.0, 1.0), ("ring angle 1 to 3 deg", 1.0, 3.0),
             ("in a coarse hollow (ring angle > 3 deg)", 3.0, np.inf)]


def blocks_and_folds(X: np.ndarray, Y: np.ndarray) -> Dict[str, np.ndarray]:
    """30 km blocks, five folds of blocks, and per fold a validation part of the other folds' blocks (row 5: the
    final model's validation part, of all blocks)."""
    bx, by = np.floor(X / BLOCK_M).astype(int), np.floor(Y / BLOCK_M).astype(int)
    keys = np.unique(np.stack([bx, by], axis=1), axis=0)                 # sorted by (bx, by)
    index = {(int(a), int(b)): i for i, (a, b) in enumerate(keys)}
    block = np.array([index[(int(a), int(b))] for a, b in zip(bx, by)])
    nb = len(keys)
    perm = np.random.default_rng(SEEDS["folds"]).permutation(nb)
    fold_of_block = np.empty(nb, int)
    fold_of_block[perm] = np.arange(nb) % N_FOLDS
    val_block = np.zeros((N_FOLDS + 1, nb), bool)
    for f in list(range(N_FOLDS)) + [99]:
        cand = np.arange(nb) if f == 99 else np.nonzero(fold_of_block != f)[0]
        pick = np.random.default_rng([SEEDS["val"], f]).permutation(len(cand))[:int(round(len(cand) / 8.0))]
        val_block[N_FOLDS if f == 99 else f, cand[pick]] = True
    return {"block_keys": keys, "block": block, "fold_of_block": fold_of_block, "fold": fold_of_block[block],
            "val": val_block[:, block]}


def step_assemble(log=print) -> Dict:
    t0 = time.time()
    need_memory()
    P = point_set("train")
    N = len(P["X"])
    F = np.lib.format.open_memmap(_c("train_F.npy"), mode="w+", dtype=np.float32, shape=(N, 360, N_FEAT))
    for i in range(n_parts("train")):
        F[i * PART:(i + 1) * PART] = np.load(_c(f"feat_train_{i:03d}.npz"))["F"]
    F.flush()
    exact = load_parts("exact", "train", "sky")                          # (2, N, 360) float32
    coarse = load_parts("feat", "train", "sky")
    if not (np.isfinite(exact).all() and np.isfinite(coarse).all()):
        raise SystemExit("a skyline is not finite")
    np.save(_c("train_exact.npy"), exact)
    np.save(_c("train_coarse.npy"), coarse)
    sp = blocks_and_folds(P["X"], P["Y"])
    off = np.random.default_rng(SEEDS["az"]).integers(0, AZ_STRIDE, N)
    idx = off[:, None] + AZ_STRIDE * np.arange(360 // AZ_STRIDE)[None, :]
    rows = np.arange(N)[:, None]
    Xsub = np.empty((N, idx.shape[1], N_FEAT), np.float32)
    for a in range(0, N, 2000):
        Xsub[a:a + 2000] = F[a:a + 2000][np.arange(min(2000, N - a))[:, None], idx[a:a + 2000]]
    Ysub = np.stack([exact[h][rows, idx] - coarse[PRIMARY][rows, idx] for h in range(len(HEIGHTS))], axis=-1)
    np.save(_c("train_Xsub.npy"), Xsub)
    np.save(_c("train_Ysub.npy"), Ysub.astype(np.float32))
    np.savez(_c("split.npz"), off=off, idx=idx, **sp)
    for f in range(N_FOLDS):                                             # the split's own guarantee, checked here
        te = set(sp["block"][sp["fold"] == f].tolist())
        assert not te & set(sp["block"][sp["fold"] != f].tolist())
        assert not (sp["val"][f] & (sp["fold"] == f)).any()
    info = {"points": N, "bearings_per_point": 360, "rows_all": N * 360, "rows_training_table": int(Xsub.shape[0] * Xsub.shape[1]),
            "blocks": int(len(sp["block_keys"])), "block_m": BLOCK_M,
            "folds": [{"fold": f, "blocks": int((sp["fold_of_block"] == f).sum()), "test_points": int((sp["fold"] == f).sum()),
                       "validation_points": int(sp["val"][f].sum()),
                       "training_points": int(((sp["fold"] != f) & ~sp["val"][f]).sum())} for f in range(N_FOLDS)],
            "final_model": {"validation_points": int(sp["val"][N_FOLDS].sum()), "training_points": int((~sp["val"][N_FOLDS]).sum())},
            "target_deg": {f"{h} m": {"mean": float(Ysub[..., i].mean()), "mean_abs": float(np.abs(Ysub[..., i]).mean()),
                                      "std": float(Ysub[..., i].std())} for i, h in enumerate(HEIGHTS)},
            "exact_skyline_deg": {f"{h} m": {"mean": float(exact[i].mean()), "mean_abs": float(np.abs(exact[i]).mean()),
                                             "min": float(exact[i].min()), "max": float(exact[i].max())} for i, h in enumerate(HEIGHTS)},
            "made": now()}
    dump(_c("assemble.json"), info)
    log(json.dumps(info))
    runlog("assemble", t0)
    return info


# ------------------------------------------------------------------------------------------------ the network
def _torch():
    import torch
    torch.set_num_threads(1)
    return torch


def make_net(hidden: int, mean=None, std=None, n_in: int = N_FEAT):
    torch = _torch()

    class Net(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.register_buffer("mean", torch.zeros(n_in) if mean is None else torch.as_tensor(mean, dtype=torch.float32))
            self.register_buffer("std", torch.ones(n_in) if std is None else torch.as_tensor(std, dtype=torch.float32))
            self.l1 = torch.nn.Linear(n_in, hidden)
            self.l2 = torch.nn.Linear(hidden, hidden)
            self.l3 = torch.nn.Linear(hidden, len(HEIGHTS))

        def corr(self, x):
            h = torch.tanh(self.l1((x - self.mean) / self.std))
            return self.l3(torch.tanh(self.l2(h)))

        def forward(self, x):                                            # the skyline in degrees at 2 m and 2.5 m
            return x[:, :1] + self.corr(x)
    return Net()


def n_params(net) -> int:
    return int(sum(p.numel() for p in net.parameters()))


def net_predict(net, F: np.ndarray, batch: int = 200_000) -> np.ndarray:
    """Skyline (rows, heights) in degrees for input rows (rows, 18)."""
    torch = _torch()
    net.eval()
    out = np.empty((len(F), len(HEIGHTS)), np.float32)
    with torch.no_grad():
        for a in range(0, len(F), batch):
            out[a:a + batch] = net(torch.from_numpy(np.ascontiguousarray(F[a:a + batch], dtype=np.float32))).numpy()
    return out


def fit_net(Xtr: np.ndarray, Ytr: np.ndarray, Xva: np.ndarray, Yva: np.ndarray, hidden: int, seed: int, log=print):
    """Train one network; returns (state_dict of the best validation epoch, record with the history)."""
    torch = _torch()
    t0 = time.time()
    torch.manual_seed(seed)
    mean = Xtr.mean(axis=0, dtype=np.float64)
    std = np.maximum(Xtr.std(axis=0, dtype=np.float64), 1e-6)
    net = make_net(hidden, mean, std)
    opt = torch.optim.Adam(net.parameters(), lr=TRAIN["lr"])
    Xt, Yt = torch.from_numpy(Xtr), torch.from_numpy(Ytr)
    Xv, Yv = torch.from_numpy(Xva), torch.from_numpy(Yva)
    gen = torch.Generator().manual_seed(seed)
    n, B = len(Xt), TRAIN["batch"]
    spe = int(math.ceil(n / B))
    total = spe * TRAIN["epochs"]
    hist, best, best_ep, best_state = [], float("inf"), -1, None
    loss_fn = torch.nn.SmoothL1Loss(beta=TRAIN["beta"])
    for ep in range(TRAIN["epochs"]):
        perm = torch.randperm(n, generator=gen)
        net.train()
        tot = 0.0
        for bi in range(spe):
            idx = perm[bi * B:(bi + 1) * B]
            lr = TRAIN["lr"] * 0.5 * (1.0 + math.cos(math.pi * (ep * spe + bi) / total))
            for g in opt.param_groups:
                g["lr"] = lr
            opt.zero_grad()
            loss = loss_fn(net.corr(Xt[idx]), Yt[idx])
            loss.backward()
            opt.step()
            tot += float(loss.detach())
        net.eval()
        with torch.no_grad():
            pv = torch.cat([net.corr(Xv[a:a + 200_000]) for a in range(0, len(Xv), 200_000)])
            vl = float(loss_fn(pv, Yv))
            mae = (pv - Yv).abs().mean(dim=0).tolist()
        hist.append({"epoch": ep + 1, "train_loss": round(tot / spe, 5), "val_loss": round(vl, 5),
                     "val_mae_2m": round(mae[0], 5), "val_mae_2.5m": round(mae[1], 5), "lr": round(lr, 7)})
        if mae[PRIMARY] < best - 1e-6:
            best, best_ep = mae[PRIMARY], ep + 1
            best_state = {k: v.clone() for k, v in net.state_dict().items()}
        elif ep + 1 - best_ep >= TRAIN["patience"]:
            break
    rec = {"hidden": hidden, "seed": seed, "parameters": n_params(net), "training_rows": int(n), "validation_rows": int(len(Xv)),
           "epochs_run": len(hist), "best_epoch": best_ep, "best_val_mae_2.5m": round(best, 5),
           "val_mae_2m_at_best": hist[best_ep - 1]["val_mae_2m"], "train": TRAIN, "seconds": round(time.time() - t0, 1),
           "history": hist}
    log(f"  width {hidden} seed {seed}: best validation error {best:.4f} deg at epoch {best_ep} of {len(hist)}, "
        f"{rec['parameters']} parameters, {rec['seconds']} s")
    return best_state, rec


def load_net(path: str, hidden: int):
    torch = _torch()
    net = make_net(hidden)
    net.load_state_dict(torch.load(path, weights_only=True))
    net.eval()
    return net


def train_tables():
    sp = dict(np.load(_c("split.npz")))
    X = np.load(_c("train_Xsub.npy"), mmap_mode="r")
    Y = np.load(_c("train_Ysub.npy"), mmap_mode="r")
    return sp, X, Y


def rows_of(X, Y, mask: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    i = np.nonzero(mask)[0]
    return (np.ascontiguousarray(X[i]).reshape(-1, N_FEAT), np.ascontiguousarray(Y[i]).reshape(-1, len(HEIGHTS)))


def step_search(max_s: float, log=print) -> bool:
    """Every size on every fold's training part; only validation numbers are produced here."""
    t_start = time.time()
    os.makedirs(_c("models"), exist_ok=True)
    sp, X, Y = train_tables()
    last = 0.0
    need_memory()                    # once per chunk (this process), before its tables are loaded: the later runs of
    for f in range(N_FOLDS):         # the chunk reuse the same memory, which the free-memory figure already counts
        data = None
        for h in SIZES:
            hp = os.path.join(EXP, "histories", f"search_w{h}_fold{f}.json")
            if os.path.isfile(hp):
                continue
            if time.time() - t_start + 1.3 * last > max_s - 20.0:
                log("search: time limit; run again to continue")
                return False
            t0 = time.time()
            if data is None:
                data = rows_of(X, Y, (sp["fold"] != f) & ~sp["val"][f]) + rows_of(X, Y, sp["val"][f])
            state, rec = fit_net(*data, hidden=h, seed=SEEDS["net"] + f, log=log)
            _torch().save(state, _c("models", f"search_w{h}_fold{f}.pt"))
            rec.update({"stage": "search", "fold": f, "made": now()})
            dump(hp, rec)
            last = time.time() - t0
            runlog("search", t0, fold=f, hidden=h, best_val=rec["best_val_mae_2.5m"])
    return True


def step_select(log=print) -> Dict:
    if os.path.isfile(CHOICE):
        log("the choice is already written and is never rewritten:")
        log(open(CHOICE, encoding="utf-8").read())
        return load(CHOICE)
    if any(os.path.isfile(_c(f"cv_fold{f}.json")) for f in range(N_FOLDS)):
        raise SystemExit("a test fold has been scored before the choice was written")
    table = {}
    for h in SIZES:
        recs = [load(os.path.join(EXP, "histories", f"search_w{h}_fold{f}.json")) for f in range(N_FOLDS)]
        v = [r["best_val_mae_2.5m"] for r in recs]
        table[str(h)] = {"parameters": recs[0]["parameters"], "validation_mae_2.5m_by_fold": v, "mean": round(float(np.mean(v)), 5),
                         "best_epochs": [r["best_epoch"] for r in recs], "seconds": [r["seconds"] for r in recs]}
    best = min(t["mean"] for t in table.values())
    chosen = next(h for h in SIZES if table[str(h)]["mean"] <= 1.01 * best)
    doc = {"rule": "the smallest width whose mean validation error (2.5 m, mean over the five folds' validation parts) is "
                   "within 1 % of the best", "sizes": table, "best_mean": best, "chosen_width": chosen,
           "written": now(), "test_folds_scored_before": False, "held_out_scored_before": os.path.isfile(_c("heldout.json"))}
    dump(CHOICE, doc)
    log(json.dumps(doc, indent=1))
    return doc


# ------------------------------------------------------------------------------------------------ baselines
def fit_linear(X: np.ndarray, Y: np.ndarray) -> Dict[str, np.ndarray]:
    """Least squares with intercept on standardised inputs; one column of coefficients per height."""
    mean = X.mean(axis=0, dtype=np.float64)
    std = np.maximum(X.std(axis=0, dtype=np.float64), 1e-6)
    AtA = np.zeros((N_FEAT + 1, N_FEAT + 1))
    AtY = np.zeros((N_FEAT + 1, Y.shape[1]))
    for i in range(0, len(X), 200_000):                                  # the normal equations, 200,000 rows at a time
        A = np.ones((len(X[i:i + 200_000]), N_FEAT + 1))
        A[:, :N_FEAT] = (X[i:i + 200_000] - mean) / std
        AtA += A.T @ A
        AtY += A.T @ Y[i:i + 200_000].astype(np.float64)
    coef, *_ = np.linalg.lstsq(AtA, AtY, rcond=None)
    return {"mean": mean, "std": std, "coef": coef}


def linear_predict(m: Dict[str, np.ndarray], F: np.ndarray) -> np.ndarray:
    out = np.empty((len(F), m["coef"].shape[1]), np.float32)
    for i in range(0, len(F), 200_000):                                  # in pieces: memory
        f = np.asarray(F[i:i + 200_000], np.float64)
        out[i:i + 200_000] = f[:, :1] + ((f - m["mean"]) / m["std"]) @ m["coef"][:N_FEAT] + m["coef"][N_FEAT]
    return out


def fit_boosting(X: np.ndarray, y: np.ndarray):
    from sklearn.ensemble import HistGradientBoostingRegressor
    from threadpoolctl import threadpool_limits
    with threadpool_limits(limits=GB_THREADS):
        return HistGradientBoostingRegressor(random_state=SEEDS["gb"], **GB_ARGS).fit(X, y)


def boosting_predict(model, F: np.ndarray) -> np.ndarray:
    from threadpoolctl import threadpool_limits
    out = np.empty(len(F), np.float32)
    with threadpool_limits(limits=GB_THREADS):
        for i in range(0, len(F), 200_000):                              # in pieces: memory
            out[i:i + 200_000] = F[i:i + 200_000, 0] + model.predict(F[i:i + 200_000])
    return out


def err_stats(e: np.ndarray, signed: np.ndarray) -> Dict[str, float]:
    return {"mean": round(float(e.mean()), 4), "p95": round(float(np.percentile(e, 95)), 4),
            "median": round(float(np.median(e)), 4), "bias": round(float(signed.mean()), 4)}


def bin_table(F: np.ndarray, err: Dict[str, np.ndarray]) -> Dict[str, Dict]:
    """Sums of absolute error per method in fixed bins of two inputs (rows, 2.5 m), to pool over folds later."""
    out = {}
    for name, col, bins in (("maker_distance", 11, MAKER_BINS), ("ring_angle", 13, RING_BINS)):
        for label, lo, hi in bins:
            m = (F[:, col] > lo) & (F[:, col] <= hi)
            out[f"{name}: {label}"] = {"rows": int(m.sum()), **{k: float(v[m].sum()) for k, v in err.items()}}
    return out


def step_cv(fold: int, max_s: float, log=print) -> bool:
    """Test fold `fold`: the chosen network and the four baselines on all 360 bearings of its points."""
    t_start = time.time()
    if not os.path.isfile(CHOICE):
        raise SystemExit("run select first: the size is chosen before any test fold is scored")
    out_path = _c(f"cv_fold{fold}.json")
    if os.path.isfile(out_path):
        return True
    need_memory()
    width = load(CHOICE)["chosen_width"]
    sp, X, Y = train_tables()
    te = np.nonzero(sp["fold"] == fold)[0]
    Fm = np.load(_c("train_F.npy"), mmap_mode="r")
    Fte = np.ascontiguousarray(Fm[te]).reshape(-1, N_FEAT)
    exact = np.load(_c("train_exact.npy"), mmap_mode="r")[:, te].reshape(len(HEIGHTS), -1)
    coarse = np.load(_c("train_coarse.npy"), mmap_mode="r")[:, te].reshape(len(HEIGHTS), -1)
    pred = {"network": net_predict(load_net(_c("models", f"search_w{width}_fold{fold}.pt"), width), Fte).T,
            "none": np.zeros_like(exact), "coarse": np.asarray(coarse)}
    Xtr, Ytr = rows_of(X, Y, sp["fold"] != fold)                         # baselines: all four training folds
    t0 = time.time()
    pred["linear"] = linear_predict(fit_linear(Xtr, Ytr), Fte).T
    t_lin = time.time() - t0
    gb, gb_info = [], []
    for i in range(len(HEIGHTS)):
        p = _c(f"cv_gb_fold{fold}_h{i}.npy")
        if not os.path.isfile(p):
            if time.time() - t_start > 0.45 * max_s and i > 0:
                log(f"cv fold {fold}: time limit before the second boosting model; run again to continue")
                return False
            t0 = time.time()
            m = fit_boosting(Xtr, Ytr[:, i])
            np.save(p, boosting_predict(m, Fte))
            dump(p + ".json", {"fit_and_predict_s": round(time.time() - t0, 1), "iterations": int(m.n_iter_)})
            log(f"cv fold {fold}: boosting at {HEIGHTS[i]} m, {time.time() - t0:.0f} s")
        gb.append(np.load(p))
        gb_info.append(load(p + ".json"))
    pred["boosting"] = np.stack(gb)
    res = {"fold": fold, "test_points": int(len(te)), "test_rows": int(len(te) * 360), "training_points_baselines": int((sp["fold"] != fold).sum()),
           "network_width": width, "linear_fit_s": round(t_lin, 1), "boosting": gb_info, "heights": {}}
    for i, h in enumerate(HEIGHTS):
        res["heights"][f"{h} m"] = {k: err_stats(np.abs(pred[k][i] - exact[i]), pred[k][i] - exact[i]) for k in METHODS}
    res["bins_2.5m"] = bin_table(Fte, {k: np.abs(pred[k][PRIMARY] - exact[PRIMARY]) for k in METHODS})
    per_point = {k: np.abs(pred[k][PRIMARY] - exact[PRIMARY]).reshape(len(te), 360).mean(axis=1) for k in METHODS}
    np.savez(_c(f"cv_fold{fold}_points.npz"), idx=te, **per_point)
    res["made"] = now()
    dump(out_path, res)
    r = res["heights"]["2.5 m"]
    log(f"fold {fold} (2.5 m, {len(te)} points): " + ", ".join(f"{k} {r[k]['mean']:.3f} (p95 {r[k]['p95']:.2f})" for k in METHODS))
    runlog("cv", t_start, fold=fold)
    return True


def step_final(max_s: float, log=print) -> bool:
    """The exported network (chosen width, all five folds) and baselines (c), (d) on all 20,000 points."""
    t_start = time.time()
    width = load(CHOICE)["chosen_width"]
    sp, X, Y = train_tables()
    need_memory()
    os.makedirs(_c("models"), exist_ok=True)
    hp = os.path.join(EXP, "histories", "final.json")
    if not os.path.isfile(hp):
        t0 = time.time()
        va = sp["val"][N_FOLDS]
        state, rec = fit_net(*rows_of(X, Y, ~va), *rows_of(X, Y, va), hidden=width, seed=SEEDS["net"] + 99, log=log)
        _torch().save(state, _c("models", "final.pt"))
        rec.update({"stage": "final", "made": now()})
        dump(hp, rec)
        runlog("final_network", t0)
    Xa, Ya = rows_of(X, Y, np.ones(len(sp["fold"]), bool))
    if not os.path.isfile(_c("models", "linear_final.json")):
        m = fit_linear(Xa, Ya)
        dump(_c("models", "linear_final.json"), {k: v.tolist() for k, v in m.items()})
    import joblib
    for i in range(len(HEIGHTS)):
        p = _c("models", f"gb_final_h{i}.joblib")
        if os.path.isfile(p):
            continue
        if time.time() - t_start > 0.45 * max_s and i > 0:
            log("final: time limit before the second boosting model; run again to continue")
            return False
        t0 = time.time()
        joblib.dump(fit_boosting(Xa, Ya[:, i]), p, compress=3)
        log(f"final boosting at {HEIGHTS[i]} m: {time.time() - t0:.0f} s, file {os.path.getsize(p):,} bytes")
        runlog("final_boosting", t0, height=HEIGHTS[i])
    return True


# ------------------------------------------------------------------------------------------------ held-out set
def heldout_tables() -> Dict[str, Dict[str, np.ndarray]]:
    out = {}
    for name in ("held", "named"):
        out[name] = {"F": load_parts("feat", name, "F"), "coarse": load_parts("feat", name, "sky"),
                     "exact": load_parts("exact", name, "sky"), "z0": load_parts("exact", name, "z0"),
                     "z0_coarse": load_parts("feat", name, "z0"), **point_set(name)}
    return out


def step_heldout(log=print) -> Dict:
    """The held-out set, scored once with the final models (refuses to run a second time)."""
    if os.path.isfile(_c("heldout.json")):
        log("the held-out set has been scored; the stored result is kept")
        return load(_c("heldout.json"))
    for need in (CHOICE, _c("models", "final.pt"), _c("models", "linear_final.json"), _c("models", "gb_final_h1.joblib")):
        if not os.path.isfile(need):
            raise SystemExit(f"{need} missing: everything is fixed before the held-out set is scored")
    if not all(os.path.isfile(_c(f"cv_fold{f}.json")) for f in range(N_FOLDS)):
        raise SystemExit("score the five test folds first")
    import joblib
    need_memory()
    t0 = time.time()
    width = load(CHOICE)["chosen_width"]
    net = load_net(_c("models", "final.pt"), width)
    lin = {k: np.array(v) for k, v in load(_c("models", "linear_final.json")).items()}
    gbm = [joblib.load(_c("models", f"gb_final_h{i}.joblib")) for i in range(len(HEIGHTS))]
    T = heldout_tables()
    named = load(_c("named.json"))
    doc = {"scored": now(), "network_width": width, "sets": {}}
    save = {}
    for name, t in T.items():
        n = len(t["X"])
        F = t["F"].reshape(-1, N_FEAT)
        pred = {"network": net_predict(net, F).T.reshape(2, n, 360), "none": np.zeros_like(t["exact"]), "coarse": t["coarse"],
                "linear": linear_predict(lin, F).T.reshape(2, n, 360),
                "boosting": np.stack([boosting_predict(gbm[i], F) for i in range(2)]).reshape(2, n, 360)}
        for k, v in pred.items():
            save[f"{name}_{k}"] = v.astype(np.float32)
        save[f"{name}_exact"] = t["exact"]
        rec = {"points": n, "rows": n * 360, "heights": {}}
        for i, h in enumerate(HEIGHTS):
            rec["heights"][f"{h} m"] = {k: err_stats(np.abs(pred[k][i] - t["exact"][i]).ravel(), (pred[k][i] - t["exact"][i]).ravel())
                                        for k in METHODS}
        if name == "held":
            rec["bins_2.5m"] = bin_table(F, {k: np.abs(pred[k][PRIMARY] - t["exact"][PRIMARY]).ravel() for k in METHODS})
        else:
            rec["places"] = []
            for j, p in enumerate(named):
                row = {"id": p["id"], "name": p["name"], "also": p.get("also", []), "lat": p["lat"], "lon": p["lon"],
                       "ground_m_80m": round(float(t["z0"][j]), 1), "ground_m_coarse": round(float(t["z0_coarse"][j]), 1),
                       "ring_angle_deg": round(float(t["F"][j, 0, 13]), 2),
                       "bearings_with_no_terrain_beyond_64_cells": int((t["F"][j, :, 10] == FILL_DEG).sum())}
                for i, h in enumerate(HEIGHTS):
                    row[f"{h} m"] = {k: {"mean": round(float(np.abs(pred[k][i, j] - t["exact"][i, j]).mean()), 3),
                                         "p95": round(float(np.percentile(np.abs(pred[k][i, j] - t["exact"][i, j]), 95)), 3),
                                         "bias": round(float((pred[k][i, j] - t["exact"][i, j]).mean()), 3)} for k in METHODS}
                rec["places"].append(row)
        doc["sets"][name] = rec
    np.savez(_c("heldout_pred.npz"), **save)
    dump(_c("heldout.json"), doc)
    for name in T:
        r = doc["sets"][name]["heights"]["2.5 m"]
        log(f"{name} (2.5 m): " + ", ".join(f"{k} {r[k]['mean']:.3f} (p95 {r[k]['p95']:.2f})" for k in METHODS))
    runlog("heldout", t0)
    return doc


# ------------------------------------------------------------------------------------------------ hours of light
START_UTC = "2026-11-14 00:00"       # E67's window (tools/site_atlas/atlas.py)
SYNODIC_H = 29.530588853 * 24.0
N_MONTHS = 12
R_SUN_KM = 695_700.0                 # as tools/illumination/sun_link.py
R_EARTH_KM = 6378.1366               # as tools/comms/earth_link.py


def unit_vec(X, Y, R: float = R_MOON) -> np.ndarray:
    """Unit position vectors in MOON_ME of map points (as tools/comms/earth_link.py stereo_unit)."""
    X, Y = np.asarray(X, float), np.asarray(Y, float)
    rho2 = X * X + Y * Y
    d = 4 * R * R + rho2
    return np.stack([4 * R * Y / d, 4 * R * X / d, -(4 * R * R - rho2) / d], axis=-1)


def enu(lat_deg: float, lon_deg: float):
    la, lo = math.radians(lat_deg), math.radians(lon_deg)
    return (np.array([-math.sin(lo), math.cos(lo), 0.0]),
            np.array([-math.sin(la) * math.cos(lo), -math.sin(la) * math.sin(lo), math.cos(la)]),
            np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)]))


def up_series(sky: np.ndarray, grid_bearing: np.ndarray, el: np.ndarray) -> np.ndarray:
    """E67's rule: the body is up when its centre is above the skyline at its bearing (linear between bearings)."""
    return el > np.interp(grid_bearing % 360.0, np.arange(361.0), np.append(sky, sky[0]))


def step_hours(max_s: float, log=print) -> bool:
    """Sun, Earth and both up over E67's 12 lunar months at every held-out point, from each method's skyline."""
    t_start = time.time()
    if not os.path.isfile(_c("heldout_pred.npz")):
        raise SystemExit("run heldout first")
    need_memory()
    sys.path.insert(0, os.path.join(ROOT, "tools", "comms"))
    import earth_link as E
    sp = E.furnsh_all()
    n = int(math.ceil(N_MONTHS * SYNODIC_H))
    ets = sp.str2et(START_UTC + " UTC") + 3600.0 * np.arange(n)
    T = heldout_tables()
    # the bodies from the Moon's centre, once (the 500 random points subtract their own position from it, as
    # tools/site_atlas/checks.py does for its random sample); the named places use the call from the point itself,
    # as E67's `when` series, and the difference between the two ways is reported
    cf = _c("bodies_centre.npz")
    if not os.path.isfile(cf):
        t0 = time.time()
        C = np.array([[sp.spkpos(body, float(et), "MOON_ME", "LT+S", "MOON")[0] for et in ets] for body in ("SUN", "EARTH")])
        np.savez(cf, C=C, ets=ets)
        log(f"hours: Sun and Earth from the Moon's centre, {n} hours ({time.time() - t0:.0f} s)")
    C = np.load(cf)["C"]
    worst_short_cut = 0.0
    for name, t in T.items():
        f = _c(f"topo_{name}.npz")
        N = len(t["X"])
        if os.path.isfile(f):
            continue
        gb = np.zeros((2, N, n), np.float32)
        el = np.zeros((2, N, n), np.float32)
        U = unit_vec(t["X"], t["Y"])
        for k in range(N):
            P = U[k] * (R_MOON + t["z0"][k] + HEIGHTS[PRIMARY]) / 1000.0
            east, north, up = enu(float(t["lat"][k]), float(t["lon"][k]))
            for j, body in enumerate(("SUN", "EARTH")):
                V = C[j] - P
                if name == "named":
                    D = np.array([sp.spkcpo(body, float(et), "MOON_ME", "OBSERVER", "LT+S", P, "MOON", "MOON_ME")[0][:3] for et in ets])
                    cosang = np.clip((D * V).sum(axis=1) / np.linalg.norm(D, axis=1) / np.linalg.norm(V, axis=1), -1.0, 1.0)
                    worst_short_cut = max(worst_short_cut, float(np.degrees(np.arccos(cosang)).max()))
                    V = D
                rng = np.linalg.norm(V, axis=1)
                gb[j, k] = (np.degrees(np.arctan2(V @ east, V @ north)) + t["lon"][k]) % 360.0
                el[j, k] = np.degrees(np.arcsin(V @ up / rng))
        np.savez(f, gb=gb, el=el, worst_short_cut_deg=worst_short_cut)
        log(f"hours: Sun and Earth at {N} points of {name}, {n} hours each ({time.time() - t_start:.0f} s)")
    worst_short_cut = float(np.load(_c("topo_named.npz"))["worst_short_cut_deg"])
    pr = np.load(_c("heldout_pred.npz"))
    doc = {"start_utc": START_UTC, "hours": n, "months": N_MONTHS, "synodic_month_h": SYNODIC_H,
           "rule": "a body is up when its centre is above the skyline at its bearing; the skyline is linear between the 360 "
                   "bearings; Sun and Earth from SPICE (naif0012, pck00011, de440s, moon_pa_de440_200625, moon_de440_250416; "
                   "spkcpo, MOON_ME, LT+S, observer at the point 2.5 m above the 80 m ground), hourly: the rule of E67's "
                   "`when` series (sun_centre_2.5m, earth_centre_2.5m, both)",
           "ephemeris_short_cut": {"what": "at the 500 random points the body's position is taken from the Moon's centre "
                                           "(spkpos, LT+S) minus the point's position, as tools/site_atlas/checks.py does; at "
                                           "the named places it is the call from the point itself (spkcpo), as E67",
                                   "largest_direction_difference_deg_at_named_places_all_hours": worst_short_cut},
           "methods": ["exact"] + list(METHODS), "sets": {}, "made": now()}
    shares = {}
    for name, t in T.items():
        with np.load(_c(f"topo_{name}.npz")) as z:                       # read each array once (an .npz member is
            gb, el = z["gb"], z["el"]                                    # read from disk again at every access)
        N = len(t["X"])
        sh = {}
        for i, h in enumerate(HEIGHTS):
            for m in ["exact"] + list(METHODS):
                sk = pr[f"{name}_{m}"][i].astype(np.float64)
                a = np.empty((N, 3))
                for k in range(N):
                    s = up_series(sk[k], gb[0, k].astype(np.float64), el[0, k].astype(np.float64))
                    e = up_series(sk[k], gb[1, k].astype(np.float64), el[1, k].astype(np.float64))
                    a[k] = 100.0 * s.mean(), 100.0 * e.mean(), 100.0 * (s & e).mean()
                sh[(i, m)] = a
        shares[name] = sh
        np.savez(_c(f"shares_{name}.npz"), **{f"h{i}_{m}": v for (i, m), v in sh.items()})
        rec = {"points": N, "heights": {}}
        for i, h in enumerate(HEIGHTS):
            ex = sh[(i, "exact")]
            hr = {"exact_share_pct_mean": dict(zip(("sun", "earth", "both"), np.round(ex.mean(axis=0), 2).tolist()))}
            for m in METHODS:
                d = np.abs(sh[(i, m)] - ex)
                hr[m] = {q: {"mean_abs_points": round(float(d[:, c].mean()), 3), "median": round(float(np.median(d[:, c])), 3),
                             "p90": round(float(np.percentile(d[:, c], 90)), 3), "max": round(float(d[:, c].max()), 3),
                             "bias": round(float((sh[(i, m)] - ex)[:, c].mean()), 3),
                             "within_5_points_share": round(float((d[:, c] <= 5.0).mean()), 4),
                             "within_5_points_n": int((d[:, c] <= 5.0).sum())}
                         for c, q in enumerate(("sun", "earth", "both"))}
            rec["heights"][f"{h} m"] = hr
        doc["sets"][name] = rec
    # the pooled held-out set (random + named), the set H25 is decided on
    pooled = {}
    for i, h in enumerate(HEIGHTS):
        ex = np.vstack([shares[s][(i, "exact")] for s in ("held", "named")])
        pooled[f"{h} m"] = {}
        for m in METHODS:
            d = np.abs(np.vstack([shares[s][(i, m)] for s in ("held", "named")]) - ex)
            pooled[f"{h} m"][m] = {q: {"mean_abs_points": round(float(d[:, c].mean()), 3),
                                       "within_5_points_share": round(float((d[:, c] <= 5.0).mean()), 4),
                                       "within_5_points_n": int((d[:, c] <= 5.0).sum()), "points": int(len(d))}
                                   for c, q in enumerate(("sun", "earth", "both"))}
    doc["pooled"] = pooled
    # named places one by one, and against E67's published series (0.5 deg, 250 km, far field: another skyline)
    named = load(_c("named.json"))
    rows = []
    for j, p in enumerate(named):
        row = {"id": p["id"], "name": p["name"]}
        for m in ["exact"] + list(METHODS):
            row[m] = dict(zip(("sun", "earth", "both"), np.round(shares["named"][(PRIMARY, m)][j], 2).tolist()))
        wf = os.path.join(ROOT, "data", "site_atlas", "when", f"{p['id']}.json")
        if os.path.isfile(wf):
            w = load(wf)
            row["E67_when"] = {"sun": w["share_pct"]["sun_centre_2.5m"], "earth": w["share_pct"]["earth_centre_2.5m"], "both": w["both_pct"]}
        rows.append(row)
    doc["named_places_2.5m"] = rows
    dump(_c("hours.json"), doc)
    for name in T:
        r = doc["sets"][name]["heights"]["2.5 m"]
        log(f"{name} (2.5 m) both-up error, points: " + ", ".join(
            f"{m} {r[m]['both']['mean_abs_points']:.2f} ({100 * r[m]['both']['within_5_points_share']:.0f} % within 5)" for m in METHODS))
    runlog("hours", t_start)
    return True


# ------------------------------------------------------------------------------------------------ export
ONNX_NAME = "skyline_net.onnx"
WEIGHTS_NAME = "skyline_net_weights.json"
COARSE_NAME = "coarse_terrain_800m.bin"
CARD_NAME = "skyline_card.json"
HIST_NAME = "skyline_histories.json"
VEC_NAME = "skyline_test_vectors.json"
REFERENCE = {   # the reference tool's published figures, as research note 13 section 2.10 and note 12 section 3 record them
    "tool": "A. Duyar, NEURON Lunar Navigator (read for method only; no code or data of it is used)",
    "read_in": "research_notes/Moon Base/13_site_atlas_data_sources.md section 2.10 and 12_site_navigator_reference.md section 3",
    "its_data_and_split": "20,000 points x 36 bearings (10 deg), 2 m observer, 1.28 km coarse terrain, 164 blocks of 30 km, five folds",
    "mean_abs_error_deg": {"network": 0.942, "gradient_boosting": 0.955, "coarse_terrain": 1.469, "no_terrain": 5.533},
    "p95_abs_error_deg_network": 2.932,
    "sunlight_share_error_points_300_held_out": {"network": 3.18, "coarse_terrain": 7.15, "no_terrain": 27.42},
    "curated_places_mean_abs_error_deg": {"network": 1.54, "coarse_terrain": 1.40, "places": 7},
    "network": {"hidden": [48, 48], "parameters": 3121, "file_kb": 68, "inputs_per_azimuth": 14, "ms_per_full_skyline": 0.26},
    "gradient_boosting": {"file_mb": 2.2, "ms_per_full_skyline": 5.8},
    "note": "its numbers are on its own data, inputs (which include colatitude and the azimuth) and split: beside ours, not a target",
}


def _r32(a) -> list:
    """Numbers that read back to the same float32."""
    return [float(f"{float(v):.9g}") for v in np.asarray(a).ravel()]


def weights_doc(net) -> Dict:
    sd = {k: v.numpy() for k, v in net.state_dict().items()}
    layers = []
    for name, act in (("l1", "tanh"), ("l2", "tanh"), ("l3", "linear")):
        layers.append({"weight": [_r32(row) for row in sd[f"{name}.weight"]], "bias": _r32(sd[f"{name}.bias"]), "activation": act})
    return {"format": "lunarhaul-skyline-net", "version": 1, "inputs": FEATURES,
            "outputs": [f"skyline_deg_{h:g}m" for h in HEIGHTS],
            "rule": "x = (features - mean) / std; y = layer(x) for each layer (weight[out][in] . x + bias, then tanh where "
                    "activation is tanh); skyline_deg = features[0] + y",
            "mean": _r32(sd["mean"]), "std": _r32(sd["std"]), "layers": layers}


def export_onnx(net, path: str) -> None:
    import warnings
    torch = _torch()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        torch.onnx.export(net, (torch.zeros(1, N_FEAT),), path, dynamo=False, input_names=["features"],
                          output_names=["skyline_deg"], opset_version=17,
                          dynamic_axes={"features": {0: "n"}, "skyline_deg": {0: "n"}})


def timings(grid: Grid, weights: Dict, onnx_path: str) -> Dict:
    """Measured in Python on this machine, one thread. Nothing here is a browser time."""
    import platform
    import onnxruntime as ort
    lat, lon = cap_points(20, SEEDS["vectors"] + 1)
    X, Y = xy_of(lat, lon)
    so = ort.SessionOptions()
    so.intra_op_num_threads = 1
    sess = ort.InferenceSession(onnx_path, so, providers=["CPUExecutionProvider"])
    t_feat, t_ort, t_np = [], [], []
    W = [(np.array(l["weight"]), np.array(l["bias"])) for l in weights["layers"]]
    mu, sd = np.array(weights["mean"]), np.array(weights["std"])
    for k in range(20):
        t0 = time.perf_counter()
        F = coarse_features(grid, X[k:k + 1], Y[k:k + 1])["F"][0].astype(np.float32)
        t_feat.append(time.perf_counter() - t0)
        for _ in range(10):
            t0 = time.perf_counter()
            sess.run(["skyline_deg"], {"features": F})
            t_ort.append(time.perf_counter() - t0)
            t0 = time.perf_counter()
            x = (F - mu) / sd
            x = np.tanh(x @ W[0][0].T + W[0][1])
            x = np.tanh(x @ W[1][0].T + W[1][1])
            _ = F[:, :1] + x @ W[2][0].T + W[2][1]
            t_np.append(time.perf_counter() - t0)
    z = grid.flat.tolist()
    t_py_feat, t_py_net = [], []
    for k in range(3):
        t0 = time.perf_counter()
        rows = [ref_features(z, grid.n, grid.px, float(X[k]), float(Y[k]), float(b)) for b in range(360)]
        t_py_feat.append(time.perf_counter() - t0)
        t0 = time.perf_counter()
        for r in rows:
            ref_forward(weights, r)
        t_py_net.append(time.perf_counter() - t0)
    dem = dem80()
    t_exact = []
    for k in range(5):
        t0 = time.perf_counter()
        exact_skyline(dem, X[k:k + 1], Y[k:k + 1])
        t_exact.append(time.perf_counter() - t0)
    ms = lambda v: round(1000.0 * float(np.median(v)), 3)
    return {"what": "one full skyline (360 bearings, both heights), measured in Python on this machine (one thread); median",
            "machine": platform.processor(), "python": platform.python_version(),
            "features_numpy_ms": ms(t_feat), "network_onnxruntime_ms": ms(t_ort), "network_numpy_ms": ms(t_np),
            "features_plain_python_ms": ms(t_py_feat), "network_plain_python_ms": ms(t_py_net),
            "exact_skyline_numpy_80m_ms": ms(t_exact),
            "samples_per_skyline": {"coarse_ray_samples": 360 * int(len(coarse_steps(grid.px))), "extra_samples": 360 * 13,
                                    "network_multiply_adds": 360 * int(sum(np.array(l["weight"]).size for l in weights["layers"]))},
            "browser": "NOT measured. For orientation only: one skyline is about 135,000 bilinear ray samples plus 4,680 "
                       "extra samples and about 0.4 million multiply-adds in the network. The NumPy figure for one point is "
                       "mostly the overhead of 375 steps of small array calls, and the plain-Python figure is an interpreter "
                       "running every sample; we would expect a JavaScript engine's compiled loop to be faster than the "
                       "plain-Python figure by a large factor, but that is an expectation, not a measurement. For a network "
                       "this small ONNX Runtime Web's start-up and per-call overhead may outweigh its arithmetic, so the JSON "
                       "weights in plain JavaScript are the simpler route. FRONTEND should measure on the page before any "
                       "time is shown."}


def step_export(log=print) -> Dict:
    import onnx
    import onnxruntime as ort
    t0 = time.time()
    need_memory()
    for need in (_c("heldout.json"), _c("hours.json")):
        if not os.path.isfile(need):
            raise SystemExit(f"{need} missing: export comes after the evaluation")
    os.makedirs(OUT, exist_ok=True)
    prep = load(_c("prep.json"))
    width = load(CHOICE)["chosen_width"]
    net = load_net(_c("models", "final.pt"), width)
    torch = _torch()
    # 1. the model
    onnx_path = os.path.join(OUT, ONNX_NAME)
    export_onnx(net, onnx_path)
    onnx.checker.check_model(onnx.load(onnx_path))
    W = weights_doc(net)
    dump(os.path.join(OUT, WEIGHTS_NAME), W, indent=None)
    # 2. the coarse terrain file (the exact bytes the features were computed from)
    B = prep["block_px"]
    q = np.load(_c(f"coarse_b{B}.npy"))
    enc = open(_c(f"coarse_b{B}.i16d.gz"), "rb").read()
    assert np.array_equal(decode_coarse(enc, q.shape[0]), q)
    with open(os.path.join(OUT, COARSE_NAME), "wb") as f:
        f.write(enc)
    grid = Grid(q.astype(np.float64), PX80 * B)
    # 3. twenty test vectors at fresh random points (seed 6930), one bearing each, and one full skyline
    rng = np.random.default_rng(SEEDS["vectors"])
    lat, lon = cap_points(20, SEEDS["vectors"])
    X, Y = xy_of(lat, lon)
    brg = rng.integers(0, 360, 20)
    z = q.reshape(-1).tolist()
    cf = coarse_features(grid, X, Y)
    z0, ex = exact_skyline(dem80(), X, Y)
    sess = ort.InferenceSession(onnx_path, providers=["CPUExecutionProvider"])
    vectors, worst = [], {"onnx_torch": 0.0, "json_torch": 0.0, "ref_features": 0.0}
    for k in range(20):
        b = int(brg[k])
        f_ref = ref_features(z, grid.n, grid.px, float(X[k]), float(Y[k]), float(b))
        f32 = np.array([f_ref], np.float32)
        o_onnx = sess.run(["skyline_deg"], {"features": f32})[0][0]
        with torch.no_grad():
            o_torch = net(torch.from_numpy(f32)).numpy()[0]
        o_json = ref_forward(W, [float(v) for v in f32[0]])
        worst["onnx_torch"] = max(worst["onnx_torch"], float(np.abs(o_onnx - o_torch).max()))
        worst["json_torch"] = max(worst["json_torch"], float(np.abs(np.array(o_json) - o_torch).max()))
        worst["ref_features"] = max(worst["ref_features"], float(np.abs(np.array(f_ref) - cf["F"][k, b]).max()))
        vectors.append({"lat": float(lat[k]), "lon": float(lon[k]), "x_m": float(X[k]), "y_m": float(Y[k]), "grid_bearing_deg": b,
                        "azimuth_from_north_deg": round(float((b - lon[k]) % 360.0), 6),
                        "coarse_ground_m": float(cf["z0"][k]), "features": [float(v) for v in f_ref],
                        "expected_skyline_deg": {f"{h:g}m": float(o_onnx[i]) for i, h in enumerate(HEIGHTS)},
                        "for_information": {"coarse_skyline_deg": {f"{h:g}m": round(float(cf["sky"][i, k, b]), 4) for i, h in enumerate(HEIGHTS)},
                                            "exact_skyline_deg": {f"{h:g}m": round(float(ex[i, k, b]), 4) for i, h in enumerate(HEIGHTS)},
                                            "ground_m_80m_model": round(float(z0[k]), 2)}})
    if worst["onnx_torch"] > 1e-5 or worst["json_torch"] > 1e-4 or worst["ref_features"] > 1e-9:
        raise SystemExit(f"the exported forms disagree: {worst}")
    full = sess.run(["skyline_deg"], {"features": cf["F"][0].astype(np.float32)})[0]
    vec_doc = {"what": "20 test vectors for a port of the feature computation and the network, and one full skyline",
               "points": "20 fresh random points, 83.5 S to the pole (seed 6930), never used for training or scoring; one "
                         "random grid bearing each",
               "use": "compute the 18 features of (x_m, y_m, grid_bearing_deg) from the decoded coarse file: they must equal "
                      "`features` to 1e-9; run the network on them as float32: it must equal `expected_skyline_deg` to 1e-4 deg",
               "agreement_here": {"onnxruntime_vs_pytorch_max_abs_deg": worst["onnx_torch"],
                                  "json_weights_plain_python_vs_pytorch_max_abs_deg": worst["json_torch"],
                                  "plain_python_features_vs_training_features_max_abs": worst["ref_features"]},
               "feature_names": FEATURES, "vectors": vectors,
               "full_skyline": {"lat": float(lat[0]), "lon": float(lon[0]), "x_m": float(X[0]), "y_m": float(Y[0]),
                                "bearings": "grid bearing 0, 1, ..., 359 deg",
                                "network_deg_2.5m": np.round(full[:, 1].astype(float), 4).tolist(),
                                "network_deg_2m": np.round(full[:, 0].astype(float), 4).tolist(),
                                "coarse_deg_2.5m": np.round(cf["sky"][1, 0].astype(float), 4).tolist(),
                                "exact_deg_2.5m": np.round(ex[1, 0].astype(float), 4).tolist()}}
    dump(os.path.join(OUT, VEC_NAME), vec_doc, indent=None)
    # 4. histories for a small figure
    fin = load(os.path.join(EXP, "histories", "final.json"))
    keep = ("epoch", "train_loss", "val_loss", "val_mae_2.5m")
    hist = {"what": "training histories of the skyline network: smooth-L1 loss on the training rows (mean over the epoch's "
                    "batches), the same loss and the mean absolute error (deg, 2.5 m) on the validation blocks after each epoch",
            "final": {"width": width, "best_epoch": fin["best_epoch"], "epochs": [{k: r[k] for k in keep} for r in fin["history"]]},
            "folds": [], "search": load(CHOICE)["sizes"]}
    for f in range(N_FOLDS):
        r = load(os.path.join(EXP, "histories", f"search_w{width}_fold{f}.json"))
        hist["folds"].append({"fold": f, "best_epoch": r["best_epoch"], "epochs": [{k: e[k] for k in keep} for e in r["history"]]})
    dump(os.path.join(OUT, HIST_NAME), hist, indent=None)
    tm = timings(grid, W, onnx_path)
    dump(_c("timings.json"), tm)
    files = {}
    for name in (ONNX_NAME, WEIGHTS_NAME, COARSE_NAME, VEC_NAME, HIST_NAME):
        p = os.path.join(OUT, name)
        files[name] = {"bytes": os.path.getsize(p), "sha256": sha256(p)}
    files[COARSE_NAME]["decoded_sha256"] = hashlib.sha256(q.astype("<i2").tobytes()).hexdigest()
    info = {"files": files, "parameters": n_params(net), "width": width, "agreement": worst, "timings": tm, "made": now()}
    dump(_c("export.json"), info)
    log(json.dumps({k: v["bytes"] for k, v in files.items()}) + f"; agreement {worst}")
    log(json.dumps({k: v for k, v in tm.items() if k.endswith("_ms")}))
    runlog("export", t0)
    return info


# ------------------------------------------------------------------------------------------------ results
def pooled_bins(docs: List[Dict]) -> List[Dict]:
    rows = []
    for key in docs[0]:
        n = sum(d[key]["rows"] for d in docs)
        row = {"where": key, "rows": n}
        for m in METHODS:
            row[m] = round(sum(d[key][m] for d in docs) / n, 4) if n else None
        if n:
            row["network_minus_coarse"] = round(row["network"] - row["coarse"], 4)
            row["network_helps"] = bool(row["network"] < row["coarse"])
        rows.append(row)
    return rows


def decide() -> Dict:
    """H24, H25, H26 by the rules of the registration as fixed in e69_plan.json."""
    cv = [load(_c(f"cv_fold{f}.json")) for f in range(N_FOLDS)]
    held = load(_c("heldout.json"))
    hours = load(_c("hours.json"))
    key = f"{HEIGHTS[PRIMARY]} m"
    net = [c["heights"][key]["network"]["mean"] for c in cv]
    coa = [c["heights"][key]["coarse"]["mean"] for c in cv]
    red = [1.0 - a / b for a, b in zip(net, coa)]
    literal = bool(np.mean(red) >= 0.20 and all(a < b for a, b in zip(net, coa)))
    strict = bool(all(r >= 0.20 for r in red))
    h24 = {"rule": "mean over the five folds of (1 - network / coarse), mean absolute skyline error at 2.5 m, at least 20 %, and "
                   "the network below the coarse terrain in all five folds; stricter reading: at least 20 % in every fold",
           "network_deg": net, "coarse_deg": coa, "reduction_pct_by_fold": [round(100 * r, 1) for r in red],
           "mean_reduction_pct": round(100 * float(np.mean(red)), 1), "all_five_folds_lower": bool(all(a < b for a, b in zip(net, coa))),
           "at_least_20_pct_in_every_fold": strict,
           "outcome": "supported" if literal and strict else ("partly" if literal != strict else "not supported")}
    pooled = hours["pooled"][key]["network"]["both"]
    rnd = hours["sets"]["held"]["heights"][key]["network"]["both"]
    nam = hours["sets"]["named"]["heights"][key]["network"]["both"]
    a, b = pooled["within_5_points_share"] >= 0.90, rnd["within_5_points_share"] >= 0.90
    h25 = {"rule": "|both-up share from the network's skyline - from the exact skyline| at most 5 points at 90 % or more of the "
                   "held-out points (500 random + the named positions), 2.5 m, E67's rule",
           "pooled": pooled, "random_500": rnd, "named": nam,
           "coarse_terrain_for_comparison": hours["pooled"][key]["coarse"]["both"],
           "outcome": "supported" if a and b else ("partly" if a != b else "not supported")}
    places = held["sets"]["named"]["places"]
    pn = [p[key]["network"]["mean"] for p in places]
    pc = [p[key]["coarse"]["mean"] for p in places]
    worse = int(sum(x >= y for x, y in zip(pn, pc)))
    inside = [i for i, p in enumerate(places) if p["lat"] <= LAT_EDGE]
    no_better = bool(np.mean(pn) >= np.mean(pc))
    h26 = {"rule": "supported (the network is no better than the coarse terrain at the named places) if the mean over the named "
                   "positions of the per-place mean absolute skyline error at 2.5 m is not lower for the network; if it is "
                   "lower but the network is worse at half or more of the places: partly",
           "places": len(places), "network_mean_deg": round(float(np.mean(pn)), 3), "coarse_mean_deg": round(float(np.mean(pc)), 3),
           "places_where_network_is_not_better": worse,
           "without_places_outside_the_trained_latitudes": {"places": len(inside),
                                                            "network_mean_deg": round(float(np.mean([pn[i] for i in inside])), 3),
                                                            "coarse_mean_deg": round(float(np.mean([pc[i] for i in inside])), 3)},
           "outcome": "supported" if no_better else ("partly" if 2 * worse >= len(places) else "not supported")}
    return {"H24": h24, "H25": h25, "H26": h26}


DEPARTURES = [
    {"what": "No registered bar, split, baseline, outcome or hypothesis was changed.", "decided": "-"},
    {"what": "The models train on every 4th bearing of each training point (90 of 360, random offset per point: 1.8 million "
             "rows); every exact skyline was computed at all 360 bearings and every test fold and the held-out set are "
             "scored on all 360.",
     "reason": "neighbouring bearings of one point are nearly the same row; memory on a shared 8 GB machine",
     "decided": "2026-12-05 03:20, in the plan, before any data"},
    {"what": "Skylines are indexed by grid bearing of the polar stereographic map (0 = towards longitude 0), rays straight "
             "in the map plane, 150 km of map distance; azimuth from north = grid bearing - longitude.",
     "reason": "this is the method of tools/comms/earth_link.py and tools/illumination, which the registration names",
     "decided": "2026-12-05 03:20, in the plan"},
    {"what": "The hours of light at held-out points use the registered skyline (80 m model, 150 km, 1 deg) as the exact one, "
             "with E67's ephemeris and rule. E67's published series at the named places use another exact skyline (0.5 deg, "
             "250 km, a 240 m model beyond the 80 m grid); the two are set side by side in hours_of_light.named_places_2.5m.",
     "reason": "the registration fixes the E69 skyline's reach and model; E67 fixed its own", "decided": "2026-12-05 03:20"},
    {"what": "scikit-learn 1.9.1 (with joblib, threadpoolctl, narwhals) was installed into .venv for baseline (d); a dry run "
             "showed no other package would change.",
     "reason": "no gradient boosting was installed", "decided": "2026-12-05 03:18"},
    {"what": "'Time for one full skyline in the browser' is not measured: the times given are measured in Python.",
     "reason": "the task asked for Python measurements and no claimed browser time; FRONTEND measures on the page",
     "decided": "in the task"},
    {"what": "The plan file's 'written' field first said 03:25 (typed in advance); the file was saved at 03:19:59 and the "
             "field was corrected at 03:32. Nothing else in the plan was edited after it was saved.",
     "reason": "an accurate record", "decided": "2026-12-05 03:32"},
    {"what": "Process, not method: chunks longer than 180 s were moved to the background by the harness, so 'foreground' "
             "was not strictly kept; a small driver script ran the chunks one after another, never two at once. The 0.8 GB "
             "free-memory gate held before every chunk up to and including the held-out scoring (in the size search it was "
             "checked once per chunk from 09:44, because the figure was counting the tables the chunk already held); for the "
             "last light steps (hours, export, results) the coordinator set the gate to 0.4 GB at about 11:10. Claude Code "
             "stopped a background command of this task for low system memory twice (after the assemble step had finished: "
             "nothing lost; during the hours step: rerun). The test folds peaked at 1.1 to 1.3 GB (boosting baseline).",
     "reason": "an 8 GB machine shared with other sessions, 0.2 to 1.1 GB free all day", "decided": "2026-12-05, as it happened"},
    {"what": "'The named crest points' of H26 is read as all seven named positions (the registration does not say which are "
             "crests); IM-1 lies outside the trained latitudes and is also shown left out.",
     "reason": "ambiguity in the registration, resolved before any data", "decided": "2026-12-05 03:20, in the plan"},
]
NOT_DONE = [
    "No time was measured in a browser, in plain JavaScript or in ONNX Runtime Web.",
    "No JavaScript port: FRONTEND ports the plain-Python reference (ref_sample, ref_features, ref_forward) and checks it "
    "against skyline_test_vectors.json.",
    "No loss-landscape slice (Phase 6 made one for its network); only the training histories are exported.",
    "No second seed for the final network and no uncertainty on the fold means beyond the five folds themselves.",
    "The far field beyond 150 km and beyond the 80 m grid is not in the target (registered so).",
    "Nothing is committed; no existing file was edited.",
]


def write_card(res: Dict) -> None:
    """data/site_atlas/skyline/skyline_card.json and README.md, from the results document."""
    key = f"{HEIGHTS[PRIMARY]} m"
    hyp = res["hypotheses"]
    h26 = hyp["H26"]["outcome"]
    when_not = [
        "At the named places (the six points of the site atlas and the landings): always show the exact skyline and E67's "
        "hour-by-hour series (data/site_atlas/when/<id>.json), never the network's."
        + (" H26 came out as expected: at the named places the network is no better than the coarse terrain."
           if h26 == "supported" else f" (H26 came out '{h26}'; the exact skyline exists there, so it is used all the same.)"),
        "North of 83.5 S: the network was not trained there.",
        "For any statement about a single hour at a single place (sunrise to the hour, a link window): the skyline error "
        "moves such times; show shares over months, with the error given below, and say the skyline is predicted.",
        "For anything operational. It is a computed estimate from an 80 m model, for a public explainer.",
    ]
    card = {
        "what": "A small neural network that gives the terrain skyline (the horizon's elevation angle at each of 360 "
                "bearings) at any point between 83.5 S and the lunar south pole from an 800 m terrain file, so that the "
                "page can say when the Sun and the Earth are above the horizon at a place the visitor picks.",
        "experiment": "E69 (PREREG7 section 12), task B-135", "made": res["made"], "results_file": "results/E69_skyline_nn.json",
        "status": "computed, not measured: the skyline it imitates is itself computed from NASA's LOLA 80 m elevation model",
        "model": {"form": res["network"]["form"], "width": res["network"]["width"], "parameters": res["network"]["parameters"],
                  "activation": "tanh", "inputs": FEATURES, "input_count": N_FEAT,
                  "outputs": [f"skyline in degrees, observer {h:g} m above the ground" for h in HEIGHTS],
                  "onnx": {"file": ONNX_NAME, "input": "features [n, 18] float32", "output": "skyline_deg [n, 2] float32 "
                           "(column 0: 2 m, column 1: 2.5 m)", "opset": 17},
                  "json_weights": {"file": WEIGHTS_NAME, "rule": "x = (features - mean) / std; two tanh layers; a linear layer; "
                                                                 "skyline = features[0] + output"}},
        "inputs": {"source": "the coarse terrain file and the grid bearing only; no latitude, longitude, map coordinate or "
                             "height above datum is an input",
                   "coarse_terrain": {"file": COARSE_NAME, **{k: res["data"]["coarse_file"][k] for k in
                                                              ("block_px", "cell_m", "n", "bytes", "encoding")},
                                      "extent": "x and y from -304,000 m to +304,000 m (south polar stereographic on the "
                                                "1,737,400 m sphere, true at the pole; x towards 90 E, y towards longitude 0); "
                                                "pixel (row j, column i) has its centre at x = -304000 + (i + 0.5) 800, "
                                                "y = 304000 - (j + 0.5) 800",
                                      "source": "block means (10 x 10 pixels) of LOLA LDEM_80S_80MPP_ADJ (PGDA product 90)"},
                   "feature_rule": "tools/site_atlas/skyline_nn.py ref_features (plain Python, the port's reference)",
                   "definitions": res["definitions"]},
        "training_data": {"points": res["data"]["counts"]["training_points"], "where": "uniform by area, 83.5 S to the pole, seed "
                          f"{SEEDS['train']}", "target": res["definitions"]["exact_skyline"],
                          "rows_trained_on": res["data"]["counts"]["rows_the_models_train_on"],
                          "step_schedule_check": res["data"]["step_schedule_check"]["abs_change_deg"]},
        "split": res["split"],
        "errors_per_fold_deg_2.5m": res["per_fold"][key],
        "errors_per_fold_deg_2m": res["per_fold"][f"{HEIGHTS[0]} m"],
        "errors_note": "mean and 95th-percentile absolute skyline error in degrees on blocks the model never trained on; "
                       "none = no terrain, coarse = the 800 m file alone, linear and boosting = other models on the same inputs",
        "held_out": {"random_500_deg": res["held_out"]["random_500"], "named_places": res["held_out"]["named_places"]},
        "hours_of_light": {"rule": res["hours_of_light"]["rule"], "window": {k: res["hours_of_light"][k] for k in
                                                                             ("start_utc", "hours", "months")},
                           "random_500": res["hours_of_light"]["sets"]["held"]["heights"][key],
                           "named": res["hours_of_light"]["sets"]["named"]["heights"][key],
                           "pooled": res["hours_of_light"]["pooled"][key],
                           "named_places": res["hours_of_light"]["named_places_2.5m"],
                           "unit": "percentage points of the 8,505 hours"},
        "where_it_helps_and_where_not": res["where_it_helps_and_where_not"],
        "where_it_does_not_help": res["where_it_does_not_help"],
        "baselines": res["baselines"],
        "hypotheses": {k: v["outcome"] for k, v in hyp.items()},
        "hypotheses_detail": hyp,
        "limits": LIMITS,
        "when_not_to_use": when_not,
        "timing": res["timing"],
        "reference_tool_figures_beside_ours": REFERENCE,
        "files": res["files"],
    }
    dump(os.path.join(OUT, CARD_NAME), card)
    mean = res["per_fold"][key][-1]
    hr = res["hours_of_light"]["pooled"][key]
    tm = res["timing"]
    readme = f"""# data/site_atlas/skyline: the skyline network (B-135, E69)

Made by `tools/site_atlas/skyline_nn.py` (steps prep ... export, results). The full record is
`results/E69_skyline_nn.json`; the registration is PREREG7 section 12. Every number is computed from NASA's LOLA 80 m
elevation model; nothing is measured. On blocks it never trained on the network's mean absolute skyline error is
{mean['network']['mean']:.2f} deg (800 m terrain alone {mean['coarse']['mean']:.2f}, no terrain {mean['none']['mean']:.2f}).
H24 {hyp['H24']['outcome']}, H25 {hyp['H25']['outcome']}, H26 {hyp['H26']['outcome']}.

## Files
- `{COARSE_NAME}` ({res['files'][COARSE_NAME]['bytes']:,} bytes): the coarse terrain, 760 x 760 cells of 800 m, block
  means of the 80 m model in whole metres. One gzip stream (if your server already decoded it, the first two bytes are
  not 1f 8b); inside, int16 little-endian, row 0 = north (+y); each row is its first value followed by the differences
  to the previous column. Decode: gunzip, read as Int16Array, then per row a running sum with 16-bit wrap
  (`v[j*760+i] = (v[j*760+i] + v[j*760+i-1]) << 16 >> 16` for i = 1..759). `decoded_sha256` in the card is of the
  decoded little-endian bytes. Cell (row j, column i) has its centre at x = -304000 + (i + 0.5) * 800,
  y = 304000 - (j + 0.5) * 800 (metres, south polar stereographic on the 1,737,400 m sphere, true at the pole:
  r = 2 R tan((90 + lat) / 2), x = r sin(lon), y = r cos(lon), lon east).
- `{ONNX_NAME}` ({res['files'][ONNX_NAME]['bytes']:,} bytes): input `features` [n, 18] float32, output `skyline_deg`
  [n, 2] float32 (column 0: observer 2 m above the ground, column 1: 2.5 m). Standardisation is inside the graph.
- `{WEIGHTS_NAME}` ({res['files'][WEIGHTS_NAME]['bytes']:,} bytes): the same network for plain JavaScript:
  `inputs[]` (the 18 names), `outputs[]`, `mean[18]`, `std[18]`, `layers[3]` each with `weight[out][in]`, `bias[out]`,
  `activation` ("tanh", "tanh", "linear"), `rule`. Forward pass: x = (features - mean) / std; x = tanh(W1 x + b1);
  x = tanh(W2 x + b2); y = W3 x + b3; skyline = features[0] + y. Use float32 or float64: both agree to 1e-4 deg.
- `{VEC_NAME}`: `vectors[20]`, each `lat, lon, x_m, y_m, grid_bearing_deg, azimuth_from_north_deg, coarse_ground_m,
  features[18], expected_skyline_deg {{"2m", "2.5m"}}, for_information {{coarse_skyline_deg, exact_skyline_deg,
  ground_m_80m_model}}`; `full_skyline` (one point, 360 bearings: `network_deg_2.5m[]`, `network_deg_2m[]`,
  `coarse_deg_2.5m[]`, `exact_deg_2.5m[]`); `feature_names[]`; `agreement_here`. A port must reproduce `features` to
  1e-9 and `expected_skyline_deg` to 1e-4 deg.
- `{CARD_NAME}`: `what, status, model, inputs (coarse_terrain, definitions), training_data, split,
  errors_per_fold_deg_2.5m[] and errors_per_fold_deg_2m[]` (per fold and the mean: `network, none, coarse, linear,
  boosting`, each `mean, p95`), `held_out (random_500_deg, named_places[])`, `hours_of_light (random_500, named, pooled,
  named_places[])`, `where_it_helps_and_where_not`, `where_it_does_not_help`, `baselines`, `hypotheses {{H24, H25, H26}}`, `hypotheses_detail`,
  `limits[]`, `when_not_to_use[]`, `timing`, `reference_tool_figures_beside_ours`, `files {{name: bytes, sha256}}`.
- `{HIST_NAME}`: `final {{width, best_epoch, epochs[] {{epoch, train_loss, val_loss, val_mae_2.5m}}}}`, `folds[5]` (the same per
  fold), `search` (the three widths: validation error by fold, the mean, parameters). Losses are smooth-L1 in degrees;
  `val_mae_2.5m` is the mean absolute error in degrees on validation blocks.

## How the page computes a skyline
1. Decode the coarse file once. Bilinear heights between cell centres: u = (x + 304000) / 800 - 0.5,
   v = (304000 - y) / 800 - 0.5; outside 0..759 there is no terrain.
2. For the picked point (lat, lon) get x, y; z0 = coarse height there. For each grid bearing b = 0..359 deg (0 = +y,
   towards longitude 0; 90 = +x) compute the 18 features exactly as `ref_features` in
   `tools/site_atlas/skyline_nn.py` does (about 60 lines of arithmetic: a march along the ray in steps of 400 m to
   150 km keeping the largest elevation angle overall and per distance band, the distance of the largest, eight ring
   samples 800 m around the point, four samples around the maker). The elevation angle of a sample at map distance d,
   height zt, seen from h = 2.5 m above z0: c2 = 16 R^2 d^2 / ((4 R^2 + x^2 + y^2)(4 R^2 + xs^2 + ys^2)), rt = R + zt,
   ro = R + z0 + h, sin(el) = ((rt - ro) - rt c2 / 2) / sqrt((rt - ro)^2 + rt ro c2).
3. Run the network on the 360 rows: the skyline in degrees at 2 m and at 2.5 m. E67's series use 2.5 m.
4. A body at azimuth A (from north, eastward) and elevation el is up when el > skyline at grid bearing (A + lon) mod 360,
   linear between bearings (the rule of `when/<id>.json`).
5. Check the port against `{VEC_NAME}` before showing anything.

## What to say on the page
- Label the skyline at a picked place as **predicted** (network on 800 m terrain); at the named places show the exact
  skyline and E67's series instead (card: `when_not_to_use`).
- The share of hours with both Sun and Earth up from the predicted skyline is within 5 points of the exact one at
  {100 * hr['network']['both']['within_5_points_share']:.0f} % of the held-out points (mean error
  {hr['network']['both']['mean_abs_points']:.1f} points; the 800 m terrain alone: {hr['coarse']['both']['mean_abs_points']:.1f}).
- Times: one skyline took {tm['features_numpy_ms']} ms (features, NumPy) + {tm['network_onnxruntime_ms']} ms (network,
  ONNX Runtime) in Python on the build machine, and {tm['features_plain_python_ms']} ms + {tm['network_plain_python_ms']} ms in
  plain interpreted Python. No browser time was measured: measure on the page before showing one.
"""
    with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(readme)


def versions() -> Dict[str, str]:
    import onnx
    import onnxruntime
    import sklearn
    import spiceypy
    torch = _torch()
    return {"python": sys.version.split()[0], "numpy": np.__version__, "torch": torch.__version__, "onnx": onnx.__version__,
            "onnxruntime": onnxruntime.__version__, "scikit-learn": sklearn.__version__, "spiceypy": spiceypy.__version__}


def git_head() -> Optional[str]:
    try:
        import subprocess
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, timeout=20).stdout.strip() or None
    except Exception:
        return None


def run_summary() -> Dict:
    rows = [json.loads(line) for line in open(RUNLOG, encoding="utf-8") if line.strip()]
    by: Dict[str, Dict] = {}
    for r in rows:
        b = by.setdefault(r["step"], {"runs": 0, "seconds": 0.0, "peak_mb": 0.0})
        b["runs"] += 1
        b["seconds"] = round(b["seconds"] + r["seconds"], 1)
        b["peak_mb"] = max(b["peak_mb"], r["peak_mb"])
    stamps = sorted({r["data_stamp"] for r in rows if r.get("data_stamp")})
    return {"by_step": by, "total_seconds": round(sum(b["seconds"] for b in by.values()), 1),
            "peak_memory_mb": max(b["peak_mb"] for b in by.values()),
            "peak_memory_note": "peak working set of the one Python process of each step (Windows PeakWorkingSetSize), the "
                                "memory-mapped 80 m model's touched pages included",
            "first": rows[0]["at"], "last": rows[-1]["at"], "data_stamps_seen": stamps,
            "note": "seconds are the logged chunks of each step (waits for free memory and the tests are not in it)"}


def fold_tables() -> Dict[str, List[Dict]]:
    cv = [load(_c(f"cv_fold{f}.json")) for f in range(N_FOLDS)]
    out = {}
    for h in HEIGHTS:
        key = f"{h} m"
        rows = [{"fold": c["fold"], "test_points": c["test_points"], "test_rows": c["test_rows"],
                 **{m: {"mean": c["heights"][key][m]["mean"], "p95": c["heights"][key][m]["p95"]} for m in METHODS},
                 "network_below_coarse_pct": round(100.0 * (1.0 - c["heights"][key]["network"]["mean"] / c["heights"][key]["coarse"]["mean"]), 1)}
                for c in cv]
        rows.append({"fold": "mean of the five folds",
                     **{m: {"mean": round(float(np.mean([r[m]["mean"] for r in rows])), 4),
                            "p95": round(float(np.mean([r[m]["p95"] for r in rows])), 4)} for m in METHODS},
                     "network_below_coarse_pct": round(float(np.mean([r["network_below_coarse_pct"] for r in rows])), 1)})
        out[key] = rows
    return out


DEFINITIONS = {
    "skyline": "the elevation angle (degrees above the local horizontal of the 1737.4 km sphere through the observer) of the "
               "highest terrain along a ray, per grid bearing; negative where the ground falls away",
    "grid_bearing": "direction in the south polar stereographic map plane: 0 = +Y (towards longitude 0), 90 = +X (towards "
                    "90 E), clockwise seen with +Y up. Azimuth from north (eastward) = grid bearing - longitude, the "
                    "projection being conformal. Rays are straight in the map plane, distances are map distances (within "
                    "0.8 % of ground distance inside 80 S)",
    "exact_skyline": "largest elevation angle along the ray on LDEM_80S_80MPP_ADJ (bilinear), samples every 40 m to 4 km then "
                     "the larger of 80 m and 0.5 % to 150 km (698 samples), each sample's angle exact on the sphere "
                     "(tools/comms/earth_link.py horizon_wedge geometry); samples off the 80 m grid are ignored; observer "
                     "2 m and 2.5 m above the bilinear 80 m ground. 'Exact' means exact for this model and rule: a computed "
                     "value, not a measurement",
    "coarse_terrain_skyline": "the same rule on the coarse file alone: samples every half cell (400 m) to 150 km (375 samples), "
                              "observer at the coarse ground + height",
    "absolute_skyline_error": "|predicted - exact| in degrees over point-bearing pairs (all 360 bearings of every test point)",
    "p95": "95th percentile of the absolute error over the fold's point-bearing pairs",
    "hours_error": "|share of hours with the body up from a method's skyline - from the exact skyline|, percentage points, "
                   "per point, over E67's 8,505 hourly epochs (12 mean synodic months from 2026-11-14 00:00 UTC)",
    "up": "E67's rule: the body's centre is above the skyline at its bearing (skyline linear between the 360 bearings)",
    "fold": "30 km squares of the map plane are dealt to five folds; a fold's test points share no square with its training points",
    "network_output": "coarse skyline at 2.5 m (input 0) + the network's two corrections = the skyline at 2 m and at 2.5 m",
}

LIMITS = [
    "Trained on points between 83.5 S and the pole; outside it extrapolates (IM-1 at 80.13 S is such a place).",
    "The target is the skyline of the 80 m model out to 150 km: terrain beyond 150 km and beyond the 80 m grid's edge "
    "(a square of +-304 km, 80 S on the axes) is not in it. E67's series at the named places use 250 km and a far-field model.",
    "The coarse file cannot know sub-cell relief: on crests and rims the skyline depends on where exactly the observer "
    "stands and how high above the ground (BACKEND's finding, B-133 cut 2); the network gives an average answer there.",
    "80 m heights do not show boulders or small craters; a real horizon at lander scale has them.",
    "Two observer heights only: 2 m and 2.5 m above the ground.",
    "Computed from an elevation model; nothing here is measured on the Moon. Not for mission planning.",
]


def step_results(log=print) -> Dict:
    t0 = time.time()
    if DATA_STAMP not in run_summary()["data_stamps_seen"] or len(run_summary()["data_stamps_seen"]) != 1:
        raise SystemExit(f"the data functions changed between runs: {run_summary()['data_stamps_seen']} / now {DATA_STAMP}")
    prep, pts, conv, asm = load(_c("prep.json")), load(_c("points.json")), load(_c("converge.json")), load(_c("assemble.json"))
    choice, held, hours, exp = load(CHOICE), load(_c("heldout.json")), load(_c("hours.json")), load(_c("export.json"))
    plan = load(PLAN)
    cv = [load(_c(f"cv_fold{f}.json")) for f in range(N_FOLDS)]
    fin = load(os.path.join(EXP, "histories", "final.json"))
    hyp = decide()
    per_fold = fold_tables()
    key = f"{HEIGHTS[PRIMARY]} m"
    import joblib  # noqa: F401
    gb_bytes = [os.path.getsize(_c("models", f"gb_final_h{i}.joblib")) for i in range(len(HEIGHTS))]
    where = {"test_folds_pooled_2.5m": pooled_bins([c["bins_2.5m"] for c in cv]),
             "held_out_random_500_2.5m": pooled_bins([held["sets"]["held"]["bins_2.5m"]]),
             "note": "mean absolute skyline error in degrees per method, in fixed bins of two inputs (the distance of the "
                     "coarse skyline's maker; the ring angle, below 0 on a coarse top). network_helps says whether the "
                     "network is below the coarse terrain in that bin. The bins were fixed in the code before any result"}
    named_rows = []
    for p in held["sets"]["named"]["places"]:
        named_rows.append({"id": p["id"], "name": p["name"], "also": p["also"], "lat": p["lat"], "lon": p["lon"],
                           "inside_trained_latitudes": bool(p["lat"] <= LAT_EDGE), "ring_angle_deg": p["ring_angle_deg"],
                           "ground_m_80m": p["ground_m_80m"], "ground_m_coarse": p["ground_m_coarse"],
                           **{f"{h} m": {m: p[f"{h} m"][m] for m in METHODS} for h in HEIGHTS}})
    hn = hours["named_places_2.5m"]
    not_help = {
        "named_places_where_the_network_is_not_better_than_the_coarse_terrain_2.5m": [
            {"id": r["id"], "network_deg": r[key]["network"]["mean"], "coarse_deg": r[key]["coarse"]["mean"]}
            for r in named_rows if r[key]["network"]["mean"] >= r[key]["coarse"]["mean"]],
        "named_places_both_up_share_pct": [
            {"id": r["id"], "exact": r["exact"]["both"], "network": r["network"]["both"], "coarse": r["coarse"]["both"],
             "network_error_points": round(abs(r["network"]["both"] - r["exact"]["both"]), 2),
             "coarse_error_points": round(abs(r["coarse"]["both"] - r["exact"]["both"]), 2)} for r in hn],
        "bins_where_the_network_is_not_below_the_coarse_terrain": [r["where"] for t in ("test_folds_pooled_2.5m", "held_out_random_500_2.5m")
                                                                   for r in where[t] if r["rows"] and not r["network_helps"]],
        "bins_where_the_gain_over_the_coarse_terrain_is_under_10_pct": [
            {"set": t, "where": r["where"], "network_deg": r["network"], "coarse_deg": r["coarse"]}
            for t in ("test_folds_pooled_2.5m", "held_out_random_500_2.5m") for r in where[t]
            if r["rows"] and r["network_helps"] and r["network"] > 0.9 * r["coarse"]],
        "against_boosting": "the network is below gradient boosting on the same inputs by "
                            f"{100.0 * (1.0 - per_fold[key][-1]['network']['mean'] / per_fold[key][-1]['boosting']['mean']):.1f} % "
                            "(mean of the five folds, 2.5 m): the gain over the coarse terrain comes mostly from the inputs; "
                            f"a boosted model of {gb_bytes[PRIMARY]:,} bytes per height does almost as well as the network of "
                            f"{exp['files'][ONNX_NAME]['bytes']:,} bytes",
        "hours_of_light_bar": "H25's bar is also met by the coarse terrain alone (see hypotheses.H25.coarse_terrain_for_comparison): "
                              "at random points both bodies are up together in few hours (exact mean "
                              f"{hours['sets']['held']['heights'][key]['exact_share_pct_mean']['both']} % of hours), so a 5-point "
                              "bar is easy there; the Sun-alone and Earth-alone errors are larger (hours_of_light)",
    }
    doc = {
        "experiment": "E69", "task": "B-135", "title": "A small skyline network of our own: the terrain skyline at any point "
                                                       "near the lunar south pole from an 800 m terrain file",
        "made": now(),
        "registration": {"file": "paper/atc/PREREG7.md", "section": "12. Addition of 5 December 2026, before any training: E69, "
                                                                    "a small skyline network of our own",
                         "plan": "experiments/phase7/nn/e69_plan.json (the choices the registration leaves open, fixed before "
                                 "any data)", "plan_content": plan,
                         "choice_of_size": "experiments/phase7/nn/e69_choice.json (written before any test fold was scored)"},
        "status": "every value is computed (from NASA's LOLA elevation model and SPICE ephemerides); none is measured",
        "definitions": DEFINITIONS,
        "seeds": SEEDS,
        "data": {
            "elevation_model": prep["dem"],
            "training_points": pts["train"], "held_out_random_points": pts["held"], "named_places": pts["named"],
            "counts": {"training_points": asm["points"], "bearings_per_point": 360, "heights": list(HEIGHTS),
                       "exact_skyline_values": asm["points"] * 360 * len(HEIGHTS), "point_bearing_pairs": asm["rows_all"],
                       "rows_the_models_train_on": asm["rows_training_table"],
                       "held_out_points": pts["held"]["n"] + pts["named"]["n"],
                       "ray_samples_per_exact_skyline_value": conv["steps"]},
            "exact_skyline_deg": asm["exact_skyline_deg"], "target_deg_exact_minus_coarse": asm["target_deg"],
            "step_schedule_check": conv,
            "coarse_file": {"rule": prep["rule"], "candidates": prep["candidates"], "block_px": prep["block_px"],
                            "cell_m": prep["cell_m"], "n": prep["n"], "bytes": exp["files"][COARSE_NAME]["bytes"],
                            "encoding": "int16 whole metres, row 0 = north (+Y), each row stored as its first value followed "
                                        "by the differences to the previous column (16-bit wrap), little-endian, one gzip stream"},
            "features": FEATURES,
        },
        "split": {"blocks": asm["blocks"], "block_m": asm["block_m"], "folds": asm["folds"], "final_model": asm["final_model"],
                  "rows": f"training and validation rows: every {AZ_STRIDE}th bearing with a random offset per point; "
                          "test folds and held-out set: all 360 bearings"},
        "baselines": {"none": "(a) skyline 0", "coarse": "(b) the skyline computed on the coarse file alone",
                      "linear": "(c) least squares on the same 18 standardised inputs, same target",
                      "boosting": {"what": "(d) scikit-learn HistGradientBoostingRegressor on the same inputs and target, one "
                                           "per height, not tuned", "arguments": {**GB_ARGS, "random_state": SEEDS["gb"]},
                                   "threads": GB_THREADS, "file_bytes_final_models": gb_bytes,
                                   "fit_seconds_per_fold": [[b["fit_and_predict_s"] for b in c["boosting"]] for c in cv]}},
        "network": {"form": "18 inputs standardised, two hidden layers of equal width, tanh, two outputs (corrections at 2 m and "
                            "2.5 m to the coarse skyline at 2.5 m)", "width": choice["chosen_width"],
                    "parameters": exp["parameters"], "training": TRAIN, "threads": 1,
                    "size_search": choice, "final_model": {k: fin[k] for k in fin if k != "history"},
                    "histories": "experiments/phase7/nn/histories/ (every run of the search and the final model)"},
        "per_fold": per_fold,
        "per_fold_detail": [{"fold": c["fold"], "heights": c["heights"]} for c in cv],
        "where_it_helps_and_where_not": where,
        "where_it_does_not_help": not_help,
        "held_out": {"scored_once_at": held["scored"],
                     "random_500": held["sets"]["held"]["heights"], "named_pooled_rows": held["sets"]["named"]["heights"],
                     "named_places": named_rows,
                     "advantage_on_held_out_seed": {
                         "network_deg": held["sets"]["held"]["heights"][key]["network"]["mean"],
                         "coarse_deg": held["sets"]["held"]["heights"][key]["coarse"]["mean"],
                         "network_below_coarse_pct": round(100.0 * (1.0 - held["sets"]["held"]["heights"][key]["network"]["mean"]
                                                                    / held["sets"]["held"]["heights"][key]["coarse"]["mean"]), 1)}},
        "hours_of_light": hours,
        "hypotheses": hyp,
        "files": exp["files"], "timing": exp["timings"],
        "reference_tool_figures_beside_ours": REFERENCE,
        "limits": LIMITS,
        "code": {"tool": "tools/site_atlas/skyline_nn.py", "tool_sha256": sha256(os.path.abspath(__file__)),
                 "data_functions_stamp": DATA_STAMP, "tests": "tests/test_skyline_nn.py",
                 "tests_sha256": sha256(os.path.join(ROOT, "tests", "test_skyline_nn.py")),
                 "git_head_when_written": git_head(), "git_note": "the tool and its outputs are new, uncommitted files; "
                 "nothing under lunarsim/ was created or changed", "versions": versions()},
        "run": run_summary(),
        "departures_from_the_registration": DEPARTURES,
        "not_done": NOT_DONE,
    }
    dump(RESULTS, doc)
    write_card(doc)
    for k, v in hyp.items():
        log(f"{k}: {v['outcome']}")
    runlog("results", t0)
    return doc


# ------------------------------------------------------------------------------------------------ main
def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("step")
    ap.add_argument("--set", default="train", choices=("train", "held", "named"))
    ap.add_argument("--fold", type=int, default=-1)
    ap.add_argument("--max-seconds", type=float, default=500.0)
    ap.add_argument("--min-free-gb", type=float, default=0.8)
    a = ap.parse_args(argv)
    globals()["MIN_FREE_GB"] = a.min_free_gb
    faulthandler.dump_traceback_later(a.max_seconds + 30.0, exit=True)
    os.makedirs(CACHE, exist_ok=True)
    ok = True
    if a.step == "prep":
        step_prep()
    elif a.step == "points":
        step_points()
    elif a.step == "converge":
        step_converge()
    elif a.step == "exact":
        ok = step_exact(a.set, a.max_seconds)
    elif a.step == "features":
        ok = step_features(a.set, a.max_seconds)
    elif a.step == "assemble":
        step_assemble()
    elif a.step == "search":
        ok = step_search(a.max_seconds)
    elif a.step == "select":
        step_select()
    elif a.step == "cv":
        ok = step_cv(a.fold, a.max_seconds)
    elif a.step == "final":
        ok = step_final(a.max_seconds)
    elif a.step == "heldout":
        step_heldout()
    elif a.step == "hours":
        ok = step_hours(a.max_seconds)
    elif a.step == "export":
        step_export()
    elif a.step == "results":
        step_results()
    else:
        raise SystemExit(f"unknown step {a.step}")
    return 0 if ok else 3


if __name__ == "__main__":
    sys.exit(main())
