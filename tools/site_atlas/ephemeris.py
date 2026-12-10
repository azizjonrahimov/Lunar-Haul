"""B-137: a compact 12-month Sun and Earth ephemeris for the site, with a reference function and test vectors.

    python tools/site_atlas/ephemeris.py write    SPICE (the kernels of tools/comms/earth_link.py): writes
                                                  data/site_atlas/ephemeris_12mo.json and
                                                  data/site_atlas/ephemeris_12mo_test_vectors.json
    python tools/site_atlas/ephemeris.py check    no SPICE: decodes the file and compares it with E67's series in
                                                  data/site_atlas/when/<id>.json (every hour of the first month, both
                                                  bodies, six places) and with its 12-month "up" bits

What the file holds (keys in data/site_atlas/README_ephemeris.md): for every hour of the 12 lunar months from
14 Nov 2026 00:00 UTC (8,505 hours, the window of E67's `when` series), the apparent direction of the Sun and of the
Earth seen from the Moon's CENTRE, as unit vectors in the Moon's mean-Earth frame (MOON_ME, +X towards the mean
Earth, +Z the north pole), and their distances from the Moon's centre. 16-bit fixed point: each component is
offset + scale * q with q an unsigned 16-bit integer, little-endian, base64.

The direction at a surface point is the parallax-corrected vector D * u - P, with P the point's position (E67's
observer: the 1,737.4 km sphere plus the ground height plus 2.5 m). E67 itself asked SPICE for the direction from
the surface point at each place (spkcpo, LT+S); this file gives the same directions for any point to within
0.002 deg (the check prints the largest difference found).

Sources: JPL DE440 (de440s.bsp), the lunar frame kernels moon_pa_de440_200625.bpc and moon_de440_250416.tf, leap
seconds naif0012.tls, radii pck00011.tpc, all from naif.jpl.nasa.gov/pub/naif/generic_kernels (downloaded by
tools/comms/earth_link.py fetch_kernels). Aberration "LT+S" as E67. Solar radius 695,700 km (IAU 2015 Resolution B3),
Earth's equatorial radius 6,378.1366 km (pck00011.tpc), Moon's reference sphere 1,737.4 km (LOLA).
"""
from __future__ import annotations

import argparse
import base64
import json
import math
import os
import sys
import time
from typing import Any, Dict, Optional, Tuple

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT_DIR = os.path.join(ROOT, "data", "site_atlas")
OUT = os.path.join(OUT_DIR, "ephemeris_12mo.json")
VECTORS = os.path.join(OUT_DIR, "ephemeris_12mo_test_vectors.json")
README = os.path.join(OUT_DIR, "README_ephemeris.md")
START_UTC = "2026-11-14 00:00"
SYNODIC_H = 29.530588853 * 24.0          # as tools/site_atlas/atlas.py (Meeus, Astronomical Algorithms, ch. 49)
N_MONTHS = 12
R_MOON_KM = 1737.4
R_SUN_KM = 695_700.0
R_EARTH_KM = 6378.1366
H_OBS_M = 2.5                            # E67's observer height above the ground (ASSUMED there)
BODIES = ("sun", "earth")
RULE = ("E67's rule: a body is up when its CENTRE is above the skyline at its azimuth (elevation > skyline(azimuth)), "
        "the skyline taken 2.5 m above the ground and read linearly between its 0.5 degree bearings. The angular "
        "radius is given for the other rules (any part of the disc: elevation + radius > skyline).")
TOL = {"el_deg": 0.01, "az_deg": 0.1}    # one unit of the last digit E67's series prints
_CACHE: Dict[str, Any] = {}


# ---------------------------------------------------------------------------------------------------- the reference
def enu(lat_deg: float, lon_deg: float) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """East, north and up unit vectors in MOON_ME at a point of the sphere (as tools/comms/earth_link.py)."""
    la, lo = math.radians(lat_deg), math.radians(lon_deg)
    east = np.array([-math.sin(lo), math.cos(lo), 0.0])
    north = np.array([-math.sin(la) * math.cos(lo), -math.sin(la) * math.sin(lo), math.cos(la)])
    up = np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])
    return east, north, up


def decode(d: Dict[str, Any]) -> Dict[str, np.ndarray]:
    """The arrays of the file as float64: sun (n, 3), earth (n, 3) unit vectors, sun_km (n,), earth_km (n,)."""
    def arr(a):
        q = np.frombuffer(base64.b64decode(a["data"]), dtype="<u2").astype(np.float64)
        return a["offset"] + a["scale"] * q
    out = {}
    for b in BODIES:
        v = np.stack([arr(d["arrays"][f"{b}_{c}"]) for c in "xyz"], axis=1)
        out[b] = v / np.linalg.norm(v, axis=1)[:, None]
        out[f"{b}_km"] = arr(d["arrays"][f"{b}_km"])
    return out


def load(path: str = OUT) -> Dict[str, Any]:
    if path not in _CACHE:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        _CACHE[path] = {"head": d, **decode(d)}
    return _CACHE[path]


def _vector_km(eph: Dict[str, Any], body: str, lat: float, lon: float, hour: float, height_m: float) -> np.ndarray:
    """The vector from the surface point to the body's centre, km, MOON_ME. `hour` may be a fraction: the unit
    vector and the distance are read linearly between the two hours around it."""
    n = len(eph[body])
    if not 0.0 <= hour <= n - 1:
        raise ValueError(f"hour {hour} is outside 0..{n - 1}")
    i = min(int(math.floor(hour)), n - 2)
    f = hour - i
    u = (1.0 - f) * eph[body][i] + f * eph[body][i + 1]
    u = u / np.linalg.norm(u)
    dist = (1.0 - f) * eph[f"{body}_km"][i] + f * eph[f"{body}_km"][i + 1]
    up = enu(lat, lon)[2]
    return dist * u - (R_MOON_KM + height_m / 1000.0) * up


def direction_at(lat: float, lon: float, hour: float, body: str = "sun", height_m: float = 0.0,
                 eph: Optional[Dict[str, Any]] = None) -> Tuple[float, float]:
    """(azimuth, elevation) in degrees of the Sun's or the Earth's centre at a point of the Moon.

    lat, lon: degrees (east longitude); hour: hours since start_utc (0 .. hours - 1); height_m: the observer's height
    above the 1,737.4 km sphere (ground height + 2.5 m in E67; 0 changes the Earth's direction by less than 0.001 deg
    for each 5 km). Azimuth from north through east; elevation above the plane tangent to the sphere."""
    eph = load() if eph is None else eph
    v = _vector_km(eph, body, lat, lon, hour, height_m)
    east, north, up = enu(lat, lon)
    az = math.degrees(math.atan2(float(v @ east), float(v @ north))) % 360.0
    el = math.degrees(math.asin(float(v @ up) / float(np.linalg.norm(v))))
    return az, el


def radius_at(lat: float, lon: float, hour: float, body: str = "sun", height_m: float = 0.0,
              eph: Optional[Dict[str, Any]] = None) -> float:
    """The angular radius of the body's disc, degrees, seen from the point."""
    eph = load() if eph is None else eph
    v = _vector_km(eph, body, lat, lon, hour, height_m)
    return math.degrees(math.asin({"sun": R_SUN_KM, "earth": R_EARTH_KM}[body] / float(np.linalg.norm(v))))


# -------------------------------------------------------------------------------------------------------- the file
def _pack(x: np.ndarray) -> Dict[str, Any]:
    lo, hi = float(x.min()), float(x.max())
    scale = (hi - lo) / 65535.0 if hi > lo else 1.0
    q = np.clip(np.rint((x - lo) / scale), 0, 65535).astype("<u2")
    return {"offset": lo, "scale": scale, "data": base64.b64encode(q.tobytes()).decode("ascii")}


def _places() -> Dict[str, Dict[str, float]]:
    """The named places of E67 with the observer height E67 used (ground + 2.5 m), from the cached run."""
    with open(os.path.join(ROOT, ".cache", "site_atlas", "when.json"), encoding="utf-8") as f:
        w = json.load(f)
    return {k: {"lat": p["lat"], "lon": p["lon"], "height_m": round(p["height_m"] + w["height_m"], 3)}
            for k, p in w["points"].items()}


def build(log=print) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    sys.path.insert(0, os.path.join(ROOT, "tools", "comms"))
    import earth_link as E
    t0 = time.time()
    kernels = E.fetch_kernels()
    sp = E.furnsh_all()
    n = int(math.ceil(N_MONTHS * SYNODIC_H))
    et0 = sp.str2et(START_UTC + " UTC")
    ets = et0 + 3600.0 * np.arange(n)
    raw = {}
    for body in BODIES:
        V = np.empty((n, 3))
        for i, et in enumerate(ets):
            V[i] = sp.spkpos(body.upper(), float(et), "MOON_ME", "LT+S", "MOON")[0]
        raw[body] = V
    arrays = {}
    for body in BODIES:
        dist = np.linalg.norm(raw[body], axis=1)
        u = raw[body] / dist[:, None]
        for j, c in enumerate("xyz"):
            arrays[f"{body}_{c}"] = _pack(u[:, j])
        arrays[f"{body}_km"] = _pack(dist)
    head = {
        "format": "lunarhaul-ephemeris", "version": 1, "made_by": "tools/site_atlas/ephemeris.py", "task": "B-137",
        "start_utc": START_UTC, "step_h": 1, "hours": n, "months": N_MONTHS, "synodic_month_h": SYNODIC_H,
        "frame": "MOON_ME (= MOON_ME_DE440_ME421): +X towards the mean Earth, +Z the Moon's north pole, +Y completes "
                 "the right-handed set (east longitude 90 deg)",
        "origin": "the Moon's centre; apparent directions (light time and stellar aberration, SPICE 'LT+S')",
        "encoding": "each array: value = offset + scale * q, q unsigned 16-bit little-endian, base64, one value per "
                    "hour from start_utc. <body>_x/_y/_z: the unit vector's components (normalise after decoding); "
                    "<body>_km: the distance from the Moon's centre, km",
        "radii_km": {"moon": R_MOON_KM, "sun": R_SUN_KM, "earth": R_EARTH_KM},
        "observer_height_m": H_OBS_M,
        "at_a_surface_point": "P = (radii_km.moon + h / 1000) * up(lat, lon), h = ground height above the sphere + "
                              "observer_height_m; V = km * unit - P; azimuth = atan2(V.east, V.north), elevation = "
                              "asin(V.up / |V|), angular radius = asin(radii_km.<body> / |V|); east = (-sin lon, "
                              "cos lon, 0), north = (-sin lat cos lon, -sin lat sin lon, cos lat), up = (cos lat cos "
                              "lon, cos lat sin lon, sin lat)",
        "rule": RULE,
        "kernels": [{"file": k["file"], "url": k["url"], "sha256": k["sha256"]} for k in kernels],
        "arrays": arrays,
    }
    eph = {"head": head, **decode(head)}
    # the decoded file against SPICE asked directly at surface points (E67's call), over the whole year
    places = _places()
    rng = np.random.default_rng(137)
    worst = {"el_deg": 0.0, "az_arc_deg": 0.0}
    n_s = 0
    for pid, p in places.items():
        east, north, up = enu(p["lat"], p["lon"])
        P = (R_MOON_KM + p["height_m"] / 1000.0) * up
        for i in rng.choice(n, size=60, replace=False):
            for body in BODIES:
                st, _ = sp.spkcpo(body.upper(), float(ets[i]), "MOON_ME", "OBSERVER", "LT+S", P, "MOON", "MOON_ME")
                v = np.array(st[:3])
                el0 = math.degrees(math.asin(float(v @ up) / float(np.linalg.norm(v))))
                az0 = math.degrees(math.atan2(float(v @ east), float(v @ north))) % 360.0
                az, el = direction_at(p["lat"], p["lon"], float(i), body, p["height_m"], eph)
                daz = abs((az - az0 + 180.0) % 360.0 - 180.0) * math.cos(math.radians(el0))
                worst["el_deg"] = max(worst["el_deg"], abs(el - el0))
                worst["az_arc_deg"] = max(worst["az_arc_deg"], daz)
                n_s += 1
    head["checked_against_spice"] = {
        "what": "the decoded file through direction_at against SPICE asked for the direction from the surface point "
                "itself (spkcpo, the call E67 made), at 60 random hours of the year at each named place, both bodies",
        "samples": n_s, "largest_elevation_difference_deg": round(worst["el_deg"], 6),
        "largest_azimuth_difference_deg_of_arc": round(worst["az_arc_deg"], 6)}
    vectors = build_vectors(eph, places)
    sp.kclear()
    log(f"ephemeris: {n} hours, {time.time() - t0:.1f} s; against SPICE at {n_s} samples: elevation within "
        f"{worst['el_deg']:.5f} deg, azimuth within {worst['az_arc_deg']:.5f} deg of arc")
    return head, vectors


def _when(pid: str) -> Dict[str, Any]:
    with open(os.path.join(OUT_DIR, "when", f"{pid}.json"), encoding="utf-8") as f:
        return json.load(f)


def build_vectors(eph: Dict[str, Any], places: Dict[str, Dict[str, float]]) -> Dict[str, Any]:
    """Twenty vectors at the named places inside the first month, where E67 prints its series, and four more that
    E67 does not print (a fraction of an hour, the last hour, the far year, a point away from the pole)."""
    ids = list(places)
    hours = [0, 97, 233, 354, 471, 590, 708, 150, 300, 640]
    vec = []
    for k in range(20):
        body = BODIES[k % 2]
        pid = ids[(k + k // len(ids)) % len(ids)]            # every place, with both bodies
        h = hours[k // 2]
        p = places[pid]
        az, el = direction_at(p["lat"], p["lon"], float(h), body, p["height_m"], eph)
        w = _when(pid)["window"]
        vec.append({"place": pid, "lat": p["lat"], "lon": p["lon"], "height_m": p["height_m"], "hour": h, "body": body,
                    "azimuth_deg": round(az, 6), "elevation_deg": round(el, 6),
                    "radius_deg": round(radius_at(p["lat"], p["lon"], float(h), body, p["height_m"], eph), 6),
                    "e67_azimuth_deg": w[f"{body}_az"][h], "e67_elevation_deg": w[f"{body}_el"][h]})
    extra = []
    n = len(eph["sun"])
    for lat, lon, hgt, h, body in ((-89.45, 222.7, 0.0, 1234.5, "sun"), (-84.79, 29.2, 5324.0, float(n - 1), "earth"),
                                   (-75.0, 120.0, 0.0, 6000.25, "earth"), (-88.0, 300.0, -2000.0, 4321.75, "sun")):
        az, el = direction_at(lat, lon, h, body, hgt, eph)
        extra.append({"lat": lat, "lon": lon, "height_m": hgt, "hour": h, "body": body, "azimuth_deg": round(az, 6),
                      "elevation_deg": round(el, 6), "radius_deg": round(radius_at(lat, lon, h, body, hgt, eph), 6)})
    return {"format": "lunarhaul-ephemeris-test-vectors", "version": 1, "made_by": "tools/site_atlas/ephemeris.py",
            "file": "ephemeris_12mo.json",
            "how_to_use": "A port of direction_at passes when, for every vector, its azimuth and elevation equal "
                          "azimuth_deg and elevation_deg within port_tolerance_deg (the arithmetic is the same, in "
                          "double precision). e67_azimuth_deg and e67_elevation_deg are what E67's series in "
                          "when/<place>.json prints for that hour (azimuth to 0.1, elevation to 0.01): the reference "
                          "equals them within e67_tolerance, one unit of the last printed digit.",
            "port_tolerance_deg": 1e-5, "e67_tolerance": TOL,
            "places": {"what": "E67's named places: height_m is the observer's height above the 1,737.4 km sphere "
                       "(ground height + 2.5 m)", **{"by_id": places}},
            "vectors": vec, "extra_not_printed_by_e67": extra}


# ------------------------------------------------------------------------------------------------------- the check
def _bits(b64: str, n: int) -> np.ndarray:
    return np.unpackbits(np.frombuffer(base64.b64decode(b64), dtype=np.uint8))[:n].astype(bool)


def check(log=print) -> Dict[str, Any]:
    """The file on disk against everything E67 published: the first month's series at the six places (every hour,
    both bodies) and the 12-month up/down bits (through the published skyline, which is rounded to 0.01 deg)."""
    eph = load()
    with open(VECTORS, encoding="utf-8") as f:
        tv = json.load(f)
    place = tv["places"]["by_id"]
    n = eph["head"]["hours"]
    out = {"places": {}, "largest": {"el_deg": 0.0, "az_deg": 0.0}, "bits_differ": 0, "bits_compared": 0,
           "bits_differ_beyond_0.02deg": 0}
    ok = True
    for pid, p in place.items():
        w = _when(pid)
        win = w["window"]
        nw = len(win["sun_el"])
        rec = {}
        sky = np.array(w["skyline_deg"], float)
        step = 360.0 / len(sky)
        for body in BODIES:
            ae = np.array([direction_at(p["lat"], p["lon"], float(h), body, p["height_m"], eph) for h in range(n)])
            az, el = ae[:, 0], ae[:, 1]
            d_el = np.abs(el[:nw] - np.array(win[f"{body}_el"]))
            d_az = np.abs((az[:nw] - np.array(win[f"{body}_az"]) + 180.0) % 360.0 - 180.0)
            hz = np.interp(az, np.append(np.arange(len(sky)) * step, 360.0), np.append(sky, sky[0]))
            up = el > hz
            bits = _bits(w["bits"][body], n)
            diff = up != bits
            far = diff & (np.abs(el - hz) > 0.02)
            rec[body] = {"elevation_within_deg": round(float(d_el.max()), 4), "azimuth_within_deg": round(float(d_az.max()), 4),
                         "same_after_rounding_pct": round(100.0 * float(np.mean(np.round(el[:nw], 2) == np.array(win[f"{body}_el"]))), 1),
                         "up_hours_differ": int(diff.sum()), "of_hours": n, "differ_beyond_0.02deg": int(far.sum())}
            out["largest"]["el_deg"] = max(out["largest"]["el_deg"], float(d_el.max()))
            out["largest"]["az_deg"] = max(out["largest"]["az_deg"], float(d_az.max()))
            out["bits_differ"] += int(diff.sum())
            out["bits_compared"] += n
            out["bits_differ_beyond_0.02deg"] += int(far.sum())
            # 0.0051: half a printed digit of E67 plus the 16-bit step; azimuth is printed to 0.1 (0.051)
            ok &= bool(d_el.max() <= TOL["el_deg"] and d_az.max() <= TOL["az_deg"] and far.sum() == 0)
        out["places"][pid] = rec
        log(f"{pid:18s} " + "; ".join(f"{b}: el within {rec[b]['elevation_within_deg']:.4f}, az within "
                                       f"{rec[b]['azimuth_within_deg']:.3f} deg, up/down differs in "
                                       f"{rec[b]['up_hours_differ']} of {n} h" for b in BODIES))
    for v in tv["vectors"] + tv["extra_not_printed_by_e67"]:
        az, el = direction_at(v["lat"], v["lon"], float(v["hour"]), v["body"], v["height_m"], eph)
        ok &= abs(el - v["elevation_deg"]) <= tv["port_tolerance_deg"]
        ok &= abs((az - v["azimuth_deg"] + 180.0) % 360.0 - 180.0) <= tv["port_tolerance_deg"]
        if "e67_elevation_deg" in v:
            ok &= abs(el - v["e67_elevation_deg"]) <= TOL["el_deg"]
            ok &= abs((az - v["e67_azimuth_deg"] + 180.0) % 360.0 - 180.0) <= TOL["az_deg"]
    out["ok"] = bool(ok)
    out["file_kb"] = round(os.path.getsize(OUT) / 1024.0, 1)
    log(f"check: {'PASS' if ok else 'FAIL'}; file {out['file_kb']} kB; elevation within {out['largest']['el_deg']:.4f} deg "
        f"and azimuth within {out['largest']['az_deg']:.3f} deg of E67's first-month series; up/down differs in "
        f"{out['bits_differ']} of {out['bits_compared']} place-hours, {out['bits_differ_beyond_0.02deg']} of them "
        f"more than 0.02 deg from the skyline")
    return out


README_TEXT = """# ephemeris_12mo.json: where the Sun and the Earth are, hour by hour (B-137)

One file for the Site Finder: the directions of the Sun and of the Earth for every hour of the 12 lunar months from
{start} UTC ({hours} hours, the window of E67's `when` series), so a full year of hours can be shown at any picked
point with that point's skyline. Written by `tools/site_atlas/ephemeris.py write`; checked by `... check`.

## Keys
- `start_utc`, `step_h` (1), `hours` ({hours}), `months` (12), `synodic_month_h`: the time axis. Hour i is
  start_utc + i hours; lunar month m holds the hours with floor(i / synodic_month_h) = m, as in `when/<id>.json`.
- `frame`, `origin`: the vectors are in the Moon's mean-Earth frame, from the Moon's centre, apparent (light time
  and stellar aberration included).
- `arrays`: eight arrays, each `{{offset, scale, data}}`: value = offset + scale * q, with q the unsigned 16-bit
  little-endian integers of the base64 `data`, one per hour. `sun_x`, `sun_y`, `sun_z`, `earth_x`, `earth_y`,
  `earth_z`: the components of the unit vectors (normalise after decoding). `sun_km`, `earth_km`: the distance from
  the Moon's centre in km (the Earth's is needed for the parallax at a surface point, up to 0.26 deg).
- `radii_km`: Moon (the reference sphere), Sun and Earth, for the parallax and the angular radii.
- `observer_height_m`: 2.5, the height above the ground E67 used.
- `at_a_surface_point`: the arithmetic in one line. `rule`: E67's rule for "up" (centre above the skyline).
- `kernels`: the SPICE kernels with their addresses and SHA-256. `checked_against_spice`: the decoded file against
  SPICE asked at surface points directly.

## The reference function
`direction_at(lat, lon, hour, body="sun" | "earth", height_m=0.0) -> (azimuth, elevation)` and `radius_at(...)` in
`tools/site_atlas/ephemeris.py`, about 30 lines with `decode` and `_vector_km`. Azimuth from north through east,
elevation above the plane tangent to the sphere, degrees. A fraction of an hour reads linearly between two hours.
`height_m` is the observer's height above the 1,737.4 km sphere; leaving it at 0 moves the Earth by less than
0.001 deg for each 5 km of height and the Sun by nothing visible.

## Test vectors
`ephemeris_12mo_test_vectors.json`: 20 vectors at the six named places inside the first month, each with the
reference's azimuth, elevation and angular radius (6 decimals) and the two values E67's series prints for that hour,
and four more that E67 does not print (a fraction of an hour, the last hour, a point at 75 S, a point below the
sphere). A port passes when it equals the reference within `port_tolerance_deg` (0.00001 deg).

## How close it is
{closeness}

## Precision
The 16-bit step of a component is its range / 65,535: about 0.0017 deg in the Sun's and Earth's east-west position
and far less in the north-south one, which is what sets the elevation near the pole.
"""


def write_readme(head: Dict[str, Any], chk: Dict[str, Any]) -> None:
    c = head["checked_against_spice"]
    close = (f"- Against SPICE asked at the surface points themselves ({c['samples']} samples over the year): elevation "
             f"within {c['largest_elevation_difference_deg']:.5f} deg, azimuth within "
             f"{c['largest_azimuth_difference_deg_of_arc']:.5f} deg of arc.\n"
             f"- Against E67's first-month series at the six places (every hour, both bodies; E67 prints elevation to "
             f"0.01 and azimuth to 0.1 deg): elevation within {chk['largest']['el_deg']:.4f} deg, azimuth within "
             f"{chk['largest']['az_deg']:.3f} deg.\n"
             f"- Against E67's up/down hours over the 12 months, through the published skyline (rounded to 0.01 deg): "
             f"{chk['bits_differ']} of {chk['bits_compared']:,} place-hours differ, "
             f"{chk['bits_differ_beyond_0.02deg']} of them where the body is more than 0.02 deg from the skyline.")
    with open(README, "w", encoding="utf-8", newline="\n") as f:
        f.write(README_TEXT.format(start=head["start_utc"], hours=head["hours"], closeness=close))


def _dump(d: Dict[str, Any]) -> str:
    return json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["write", "check"])
    a = ap.parse_args(argv)
    if a.cmd == "write":
        head, vectors = build()
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write(_dump(head))
        with open(VECTORS, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(vectors, indent=1, ensure_ascii=False) + "\n")
        _CACHE.clear()
        chk = check()
        write_readme(head, chk)
        print(f"{os.path.relpath(OUT, ROOT)}: {os.path.getsize(OUT) / 1024:.1f} kB")
        return 0 if chk["ok"] else 1
    return 0 if check()["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
