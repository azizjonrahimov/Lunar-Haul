"""The real star sky over BASE for the site's 3D views (docs/render/BACKEND_PLAN.md).

    python tools/sky/stars.py fetch    the Yale Bright Star Catalogue into .cache/sky/ (and the SPICE kernels of
                                       tools/comms/earth_link.py into .cache/comms/kernels/)
    python tools/sky/stars.py build    writes site/public/sky/stars-bsc5.bin, site/public/sky/moon-rotation.bin and
                                       data/sky/test_vectors.json (needs spiceypy and the kernels)
    python tools/sky/stars.py check    reads the three files back; no SPICE

Stars: BSC5 (Hoffleit & Warren 1991, CDS V/50), every entry with a position: J2000 unit vector, V magnitude, colour
from B-V (Ballesteros 2012 temperature, blackbody RGB). Sky rotation: SPICE pxform J2000 -> MOON_ME, then MOON_ME ->
the scene frame at BASE (x grid east, y up, z grid south) with the Earth track's convention (grid bearing = local
azimuth + east longitude, tools/comms/earth_link.py), every 6 h from 2028-01-01 00:00 UTC for 1,461 days.
The build checks itself: Earth's apparent J2000 direction from BASE, turned by the stored rotation, must give the
bearing and elevation of data/comms/connecting_ridge/earth_track-v1.json.gz within 0.02 deg.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import os
import struct
import sys
from typing import Dict, List, Tuple

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CACHE = os.path.join(ROOT, ".cache", "sky")
BSC5 = os.path.join(CACHE, "bsc5.dat.gz")
BSC5_URL = "http://tdc-www.harvard.edu/catalogs/bsc5.dat.gz"
TRACK = os.path.join(ROOT, "data", "comms", "connecting_ridge", "earth_track-v1.json.gz")
STARS_OUT = os.path.join(ROOT, "site", "public", "sky", "stars-bsc5.bin")
ROT_OUT = os.path.join(ROOT, "site", "public", "sky", "moon-rotation.bin")
VECTORS_OUT = os.path.join(ROOT, "data", "sky", "test_vectors.json")
STEP_H = 6
N_DAYS = 1461
TOL_DEG = 0.02


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


# ------------------------------------------------------------------------------------------------ catalogue
def read_bsc5(path: str = BSC5) -> Dict[str, np.ndarray]:
    """BSC5 fixed-width records (CDS V/50 byte layout): HR 1-4, RA J2000 76-83, Dec J2000 84-90, V 103-107,
    B-V 110-114. Entries without a position (14 withdrawn objects) are skipped."""
    hr, ra, dec, vmag, bv = [], [], [], [], []
    with gzip.open(path, "rt", encoding="latin-1") as f:
        for line in f:
            line = line.rstrip("\n").ljust(197)
            if not line[75:77].strip() or not line[102:107].strip():
                continue
            h, m, s = int(line[75:77]), int(line[77:79]), float(line[79:83])
            sg = -1.0 if line[83] == "-" else 1.0
            dd, dm, ds = int(line[84:86]), int(line[86:88]), int(line[88:90])
            hr.append(int(line[0:4]))
            ra.append(15.0 * (h + m / 60.0 + s / 3600.0))
            dec.append(sg * (dd + dm / 60.0 + ds / 3600.0))
            vmag.append(float(line[102:107]))
            b = line[109:114].strip()
            bv.append(float(b) if b else 0.6)        # no colour given: a Sun-like white (Assumed)
    return {k: np.asarray(v) for k, v in (("hr", hr), ("ra", ra), ("dec", dec), ("v", vmag), ("bv", bv))}


def radec_unit(ra_deg, dec_deg) -> np.ndarray:
    ra, de = np.radians(ra_deg), np.radians(dec_deg)
    return np.stack([np.cos(de) * np.cos(ra), np.cos(de) * np.sin(ra), np.sin(de)], axis=-1)


def bv_to_rgb(bv: np.ndarray) -> np.ndarray:
    """B-V -> temperature (Ballesteros, EPL 97, 34008, 2012) -> linear RGB of a blackbody at that temperature, sampled
    at 610, 550 and 465 nm and scaled so the largest channel is 1."""
    bv = np.clip(bv, -0.4, 2.0)
    T = 4600.0 * (1.0 / (0.92 * bv + 1.7) + 1.0 / (0.92 * bv + 0.62))
    lam = np.array([610e-9, 550e-9, 465e-9])
    hc_k = 1.438777e-2
    B = 1.0 / (lam[None, :] ** 5 * (np.exp(hc_k / (lam[None, :] * T[:, None])) - 1.0))
    return B / B.max(axis=1, keepdims=True)


def write_stars(cat: Dict[str, np.ndarray], out: str = STARS_OUT) -> int:
    u = radec_unit(cat["ra"], cat["dec"])
    rgb = bv_to_rgb(cat["bv"])
    n = len(u)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "wb") as f:
        f.write(b"LHST" + struct.pack("<HI", 1, n))
        q = np.rint(u * 32767).astype("<i2")
        v = np.rint(cat["v"] * 100).astype("<i2")
        c = np.rint(rgb * 255).astype(np.uint8)
        rec = np.zeros(n, dtype=[("d", "<i2", 3), ("v", "<i2"), ("c", "u1", 3), ("pad", "u1")])
        rec["d"], rec["v"], rec["c"] = q, v, c
        f.write(rec.tobytes())
    return n


def read_stars(path: str = STARS_OUT) -> Dict[str, np.ndarray]:
    b = open(path, "rb").read()
    assert b[:4] == b"LHST", "not a star file"
    ver, n = struct.unpack("<HI", b[4:10])
    rec = np.frombuffer(b[10:], dtype=[("d", "<i2", 3), ("v", "<i2"), ("c", "u1", 3), ("pad", "u1")], count=n)
    d = rec["d"].astype(float) / 32767.0
    return {"dir": d / np.linalg.norm(d, axis=1, keepdims=True), "v": rec["v"] / 100.0, "rgb": rec["c"] / 255.0, "version": ver}


# ------------------------------------------------------------------------------------------------ frames
def scene_from_moon_me(lat_deg: float, lon_deg: float) -> np.ndarray:
    """3 x 3 rotation MOON_ME -> scene (x grid east, y up, z grid south) at a point. Grid bearing = local azimuth +
    east longitude, so grid north = cos(lon) north - sin(lon) east and grid east = sin(lon) north + cos(lon) east."""
    la, lo = math.radians(lat_deg), math.radians(lon_deg)
    east = np.array([-math.sin(lo), math.cos(lo), 0.0])
    north = np.array([-math.sin(la) * math.cos(lo), -math.sin(la) * math.sin(lo), math.cos(la)])
    up = np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])
    gn = math.cos(lo) * north - math.sin(lo) * east
    ge = math.sin(lo) * north + math.cos(lo) * east
    return np.stack([ge, up, -gn])


def quat_from_matrix(m: np.ndarray) -> np.ndarray:
    """(x, y, z, w) of a rotation matrix, as three.js Quaternion.setFromRotationMatrix."""
    t = np.trace(m)
    if t > 0:
        s = 0.5 / math.sqrt(t + 1.0)
        return np.array([(m[2, 1] - m[1, 2]) * s, (m[0, 2] - m[2, 0]) * s, (m[1, 0] - m[0, 1]) * s, 0.25 / s])
    if m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = 2.0 * math.sqrt(1.0 + m[0, 0] - m[1, 1] - m[2, 2])
        return np.array([0.25 * s, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s, (m[2, 1] - m[1, 2]) / s])
    if m[1, 1] > m[2, 2]:
        s = 2.0 * math.sqrt(1.0 + m[1, 1] - m[0, 0] - m[2, 2])
        return np.array([(m[0, 1] + m[1, 0]) / s, 0.25 * s, (m[1, 2] + m[2, 1]) / s, (m[0, 2] - m[2, 0]) / s])
    s = 2.0 * math.sqrt(1.0 + m[2, 2] - m[0, 0] - m[1, 1])
    return np.array([(m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, 0.25 * s, (m[1, 0] - m[0, 1]) / s])


def quat_rotate(q: np.ndarray, v: np.ndarray) -> np.ndarray:
    x, y, z, w = q
    u = np.array([x, y, z])
    return v + 2.0 * np.cross(u, np.cross(u, v) + w * v)


def rotation_at(quats: np.ndarray, step_h: float, h: float) -> np.ndarray:
    """The stored rotation at track hour h: normalised blend of the two nearest samples (as sky.js does)."""
    x = min(max(h / step_h, 0.0), len(quats) - 1.000001)
    i = int(math.floor(x)); f = x - i
    a, b = quats[i], quats[i + 1]
    if np.dot(a, b) < 0:
        b = -b
    q = a * (1 - f) + b * f
    return q / np.linalg.norm(q)


def bearing_el(v: np.ndarray) -> Tuple[float, float]:
    v = v / np.linalg.norm(v)
    return math.degrees(math.atan2(v[0], -v[2])) % 360.0, math.degrees(math.asin(max(-1.0, min(1.0, v[1]))))


def write_rotation(quats: np.ndarray, out: str = ROT_OUT) -> None:
    with open(out, "wb") as f:
        f.write(b"LHRT" + struct.pack("<HHI", 1, STEP_H, len(quats)))
        f.write(np.asarray(quats, dtype="<f4").tobytes())


def read_rotation(path: str = ROT_OUT) -> Tuple[int, np.ndarray]:
    b = open(path, "rb").read()
    assert b[:4] == b"LHRT", "not a rotation file"
    _, step, n = struct.unpack("<HHI", b[4:12])
    return step, np.frombuffer(b[12:], dtype="<f4", count=4 * n).reshape(n, 4).astype(float)


def load_track() -> Dict:
    with gzip.open(TRACK, "rt", encoding="utf-8") as f:
        return json.load(f)


# ------------------------------------------------------------------------------------------------ steps
def fetch() -> None:
    os.makedirs(CACHE, exist_ok=True)
    if not os.path.isfile(BSC5):
        import urllib.request
        urllib.request.urlretrieve(BSC5_URL, BSC5)
    sys.path.insert(0, os.path.join(ROOT, "tools", "comms"))
    import earth_link
    earth_link.fetch_kernels()


def build(log=print) -> Dict:
    sys.path.insert(0, os.path.join(ROOT, "tools", "comms"))
    import earth_link as EL
    sp = EL.furnsh_all()
    track = load_track()
    lat, lon = float(track["lat_deg"]), float(track["lon_deg"])
    M = scene_from_moon_me(lat, lon)

    cat = read_bsc5()
    n = write_stars(cat)
    log(f"stars: {n} from BSC5 -> {os.path.relpath(STARS_OUT, ROOT)} ({os.path.getsize(STARS_OUT) / 1024:.0f} KB)")

    et0 = sp.str2et(EL.START_UTC + " UTC")
    count = N_DAYS * 24 // STEP_H + 1
    quats, prev = [], None
    for k in range(count):
        R = M @ np.asarray(sp.pxform("J2000", "MOON_ME", et0 + 3600.0 * STEP_H * k))
        q = quat_from_matrix(R)
        if prev is not None and np.dot(q, prev) < 0:
            q = -q                                   # one hemisphere throughout, so neighbours blend
        quats.append(q); prev = q
    quats = np.asarray(quats)
    write_rotation(quats)
    log(f"rotation: {count} samples every {STEP_H} h -> {os.path.relpath(ROT_OUT, ROOT)}")

    # self-check against the Earth track: Earth's apparent J2000 direction from BASE (the observer fixed on the Moon
    # at the track's lat/lon on the 1,737.4 km sphere), turned by the stored rotation
    up = np.array([math.cos(math.radians(lat)) * math.cos(math.radians(lon)),
                   math.cos(math.radians(lat)) * math.sin(math.radians(lon)), math.sin(math.radians(lat))])
    P = up * EL.R_MOON_M / 1000.0
    rng = np.random.default_rng(20281215)
    hours = sorted(set([0, 1, 13, 1000, 20000, int(track["time"]["n"]) - 30] + rng.integers(0, int(track["time"]["n"]) - 30, 18).tolist()))
    vecs, worst = [], 0.0
    for h in hours:
        st, _ = sp.spkcpo("EARTH", float(et0 + 3600.0 * h), "J2000", "OBSERVER", "LT+S", P, "MOON", "MOON_ME")
        e = np.asarray(st[:3]); e /= np.linalg.norm(e)
        b, el = bearing_el(quat_rotate(rotation_at(quats, STEP_H, h), e))
        tb, tel = track["grid_bearing_cdeg"][h] / 100.0, track["elevation_cdeg"][h] / 100.0
        db = (b - tb + 180.0) % 360.0 - 180.0
        worst = max(worst, abs(db), abs(el - tel))
        vecs.append({"hour": h, "earth_j2000": [round(float(x), 9) for x in e], "track_bearing_deg": tb, "track_el_deg": tel})
    doc = {"format": "lunarsim-sky-test-vectors", "version": 1,
           "about": "Earth's apparent direction (J2000, LT+S) from BASE at track hours since 2028-01-01 00:00 UTC, and "
                    "the grid bearing and elevation of the Earth track at the same hours (centidegrees rounded). "
                    "The stored rotation must turn the one into the other within tol_deg.",
           "tol_deg": TOL_DEG, "worst_deg": round(worst, 5), "base_lat_deg": lat, "base_lon_deg": lon, "vectors": vecs,
           "sources": {"catalogue": {"name": "Yale Bright Star Catalogue, 5th revised ed. (Hoffleit & Warren 1991), CDS V/50",
                                     "copy": BSC5_URL, "sha256": sha256(BSC5)},
                       "kernels": [{"file": nm, "sha256": sha256(os.path.join(EL.KDIR, nm))} for nm, _ in EL.KERNELS]}}
    os.makedirs(os.path.dirname(VECTORS_OUT), exist_ok=True)
    with open(VECTORS_OUT, "w", encoding="utf-8", newline="\n") as f:   # the same bytes on every system
        json.dump(doc, f, indent=1)
    log(f"check against the Earth track: worst {worst:.4f} deg over {len(hours)} hours (tolerance {TOL_DEG})")
    if worst > TOL_DEG:
        raise SystemExit("the rotation does not reproduce the Earth track")
    return doc


def check(log=print) -> int:
    stars = read_stars()
    step, quats = read_rotation()
    doc = json.load(open(VECTORS_OUT, encoding="utf-8"))
    worst = 0.0
    for v in doc["vectors"]:
        b, el = bearing_el(quat_rotate(rotation_at(quats, step, v["hour"]), np.asarray(v["earth_j2000"])))
        db = (b - v["track_bearing_deg"] + 180.0) % 360.0 - 180.0
        worst = max(worst, abs(db), abs(el - v["track_el_deg"]))
    log(f"{len(stars['v'])} stars, {len(quats)} rotations every {step} h; Earth track reproduced within {worst:.4f} deg")
    return 0 if worst <= doc["tol_deg"] else 1


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python tools/sky/stars.py", description=__doc__.split("\n\n")[0])
    ap.add_argument("cmd", choices=["fetch", "build", "check"])
    a = ap.parse_args(argv)
    if a.cmd == "fetch":
        fetch(); return 0
    if a.cmd == "build":
        build(); return 0
    return check()


if __name__ == "__main__":
    sys.exit(main())
