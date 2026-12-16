"""Phase 7 verification rows (B-130): the checks behind experiments E60 to E64 and E69, in the row format of
results/vv_phase5.json and results/vv_phase6.json (lunarsim/vv5.py _row; the verification page reads all three).

    python -m lunarsim.vv7          # -> results/vv_phase7.json

Ids:
  J  the ejecta map of E60 (lunarsim/atc/ejecta.py) against closed forms: a sphere with no relief (J1), a wall (J2),
     an ideal bowl in the set-up of Anderson, Saxena and Metzger 2026 (J3)
  D  options off: the engine with every Phase 7 option absent equals the run of the code before Phase 6 (D1); the
     closure tool with the radius rule and no lift-offs equals the engine (D2, the terrain rule R5-T lives in
     tools/moonbase/closures.py)
  S  the Moon Base scenario pack (tools/moonbase/build_pack.py): no entry without a source or an Assumed mark
  T  E61's siting table computed again from E60's stored arrays
  C  E62: the places file against E60, the terrain rule on a run, a stored row computed again
  M  E63 and E64: a stored row of each computed again
  N  E69: the skyline march against closed forms, the shipped network against its test vectors and its file hashes
  R  E65, the safe-return rule (tools/moonbase/safe_return.py): without the rule the run is E63's stored run (R1), the
     leg at the 99.9th percentile against the closed form and against the engine's own draws (R2), no job the rule
     refuses is started (R3), a stored run and the stored reading of H22 computed again (R4)

One row does not pass and is reported so (B-139): J2 "wall, the cases beyond 2,000 m", the three wall cases with a
region several kilometres long, where the largest gap to the plane closed form is 5.49 m against one 5 m station.

Rows J, D1 and N1 call the code with synthetic input; rows T, C1, C4, M, N2, N3, R1 and R4 read results files and the
data files beside them and say so in `basis`. Nothing here is a measurement: every reference is a closed form, a printed
value with its page, a stored value, or zero.

This file is outside the code stamps of B-123 (tools/atc/run_e50.py FP_EXCLUDE has "lunarsim/vv").
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import time
import warnings
from typing import Any, Dict, List

import numpy as np

from .vv5 import _row, write_json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results", "vv_phase7.json")
PRE = "paper/atc/PREREG7.md"
ANDERSON = "Anderson, Saxena and Metzger 2026"
BANDS = (3.0, 6.0, 12.0, 20.0)
BAND_NAMES = ("0-3", "0-6", "0-12", "0-20")


def R(cid, sub, name, ref, sim, tol, unit, basis, src, tol_src, papers=("P4",), mode="abs", technique="analytic",
      factor="code verification", t0=None):
    return _row(cid, sub, name, ref, sim, tol, unit, basis, technique, factor, "V", "P1", list(papers), mode=mode,
                source=src, t0=t0, tol_src=tol_src)


def _tools(*names: str) -> None:
    for n in names:
        p = os.path.join(ROOT, "tools", n)
        if p not in sys.path:
            sys.path.insert(0, p)


def _load(*rel: str) -> Any:
    with open(os.path.join(ROOT, *rel), encoding="utf-8") as f:
        return json.load(f)


def _quiet(fn):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return fn()


def _same(x, y) -> bool:
    """Exact; the only allowance is NaN against NaN or against null (JSON has no NaN)."""
    nan = lambda v: isinstance(v, float) and math.isnan(v)  # noqa: E731
    if x is None or y is None:
        return (x is None or nan(x)) and (y is None or nan(y))
    return x == y or (nan(x) and nan(y))


def _close(x, y, rel=1e-12) -> bool:
    """A value read back from a CSV file against the value computed now."""
    try:
        x, y = float(x), float(y)
    except (TypeError, ValueError):
        return str(x) == str(y)
    if math.isnan(x) or math.isnan(y):
        return math.isnan(x) and math.isnan(y)
    return abs(x - y) <= rel * max(abs(x), abs(y)) + 1e-12


def _numbers(got: Dict[str, Any], row) -> List[str]:
    """The numeric columns of a run's row that the stored row also has, without the wall-clock time of the run."""
    return [k for k in got if k in row.index and k != "run_s" and isinstance(got[k], (int, float))
            and not isinstance(got[k], bool)]


# ------------------------------------------------------------------------------------------------ J: the ejecta map
def check_j() -> List[Dict]:
    from .atc import ejecta as E
    src = "lunarsim/atc/ejecta.py"
    rows = []

    # J1: a sphere with no relief
    t0 = time.time()
    plane = E.FuncTerrain(lambda x, y: 0.0 * x, (4000.0, 4000.0))
    p = E.Params(range_limit_m=600.0, circle_rings=1, n_az=720)
    pm = E.pad_map(plane, (2000.0, 2000.0), p)
    n_no = sum(int(pm.no_direct_path(b, h, name).sum()) for name in ("full", "centre", "no_standoff")
               for b in range(len(BANDS)) for h in p.heights_m)
    rows.append(R("J1", "plane, the map", "A sphere with no relief: no cell of the map is without a direct path", 0.0,
                  float(n_no + pm.uncovered), 0.0, "cells",
                  f"pad_map on level ground, range limit 600 m, {pm.n_touchdown} touchdown points, 720 azimuths: cells "
                  f"with no direct path summed over 4 bands, {len(p.heights_m)} asset heights and 3 map variants, plus "
                  f"cells no ray covers ({pm.uncovered})", src,
                  f"{PRE} section 3 (E60, 'flat plane: no shadow'); exact count", t0=t0))
    t0 = time.time()
    x = 5.0 * np.arange(1, 601)
    T, z0 = np.zeros((1, 600)), np.zeros(1)
    worst, beyond, named = 0.0, 0, {}
    for v in (40.0, 60.0):
        env = E.envelope(x, T, z0, BANDS, 10.0, v)
        for b, deg in enumerate(BANDS):
            reached = np.isfinite(env["hcrit"][b, 0])
            n = int(reached.sum())
            exact = E.sphere_range(v, deg)
            gap = exact - float(x[n - 1])
            worst = max(worst, gap)
            beyond += int(gap < 0.0) + int(not reached[:n].all()) + int(reached[n:].any())
            named[(v, deg)] = (exact, float(x[n - 1]))
    for v in (40.0, 60.0):
        exact, last = named[(v, 6.0)]
        rows.append(R("J1", f"plane, reach at {v:g} m/s", f"Speeds capped at {v:g} m/s, 0 to 6 degrees: the farthest "
                      "station with a direct path against the closed-form reach on a sphere", exact, last, 5.0, "m",
                      "envelope on level ground, stations 5 m apart; closed form 2 R atan(u / (g R (1 + u^2) / v^2 - 1)), "
                      "u = tan(6 deg)", src, "one station (5 m): the station spacing of the terrain", t0=t0))
    rows.append(R("J1", "plane, reach, worst of eight", "The same at 40 and 60 m/s in all four bands: the largest gap "
                  "between the closed-form reach and the last station reached", 0.0, worst, 5.0, "m",
                  "two speed caps x four bands", src, "one station (5 m)", t0=t0))
    rows.append(R("J1", "plane, reach, never beyond", "No station beyond the closed-form reach has a direct path, and "
                  "none inside it is without one", 0.0, float(beyond), 0.0, "cases", "the eight cases above", src,
                  "exact count", t0=t0))

    # J2: a thin wall on a plane
    t0 = time.time()

    def wall(H, d, n=3000):
        xs = 5.0 * np.arange(1, n + 1)
        Tw = np.zeros((1, n))
        Tw[0, int(round(d / 5.0)) - 1] = H
        return xs, Tw, np.zeros(1)

    # The cases are split at WALL_NEAR_M: a region that ends within it is in the row "wall, worst case", a longer one
    # in the row "wall, the cases beyond 2,000 m" (B-139: the first row used to leave the long cases out while its
    # name said "every band"). The limit has no reason fixed before the comparison: see the basis of the first row.
    WALL_NEAR_M = 2000.0
    worst, beyond, cases, named_edge, filled, far = 0.0, 0, 0, None, 0, []
    for H, d in ((10.0, 200.0), (30.0, 500.0), (5.0, 300.0)):
        xs, Tw, zw = wall(H, d)
        for deg in BANDS:
            L = E.wall_shadow_length(H, d, deg)
            if not math.isfinite(L):         # the wall fills the band: the row "wall that fills the band" tests that
                filled += sum(1 for asset in (0.0, 2.0, 4.0) if asset < H)
                continue
            h = E.envelope(xs, Tw, zw, (deg,), 10.0, 2380.0)["hcrit"][0, 0]
            behind = xs > d
            for asset in (0.0, 2.0, 4.0):
                if asset >= H:
                    continue
                shadow = behind & (h > asset)
                edge = float(xs[shadow][-1]) if shadow.any() else d
                exact = E.wall_shadow_edge(H, d, deg, asset)
                beyond += int(exact - edge < 0.0) + int(not shadow[behind][: int(shadow.sum())].all())
                if d + L < WALL_NEAR_M:
                    cases += 1
                    worst = max(worst, exact - edge)
                else:
                    far.append((H, d, deg, asset, exact, edge))
                if (H, d, deg, asset) == (10.0, 200.0, 12.0, 2.0):
                    named_edge = (exact, edge)
    exact, edge = named_edge
    rows.append(R("J2", "wall 10 m at 200 m", "A 10 m wall 200 m from the launch point, 0 to 12 degrees, a 2 m asset: "
                  "the far edge of the ground with no direct path against the closed form for a wall (equation (4) of "
                  "the P4 article)", exact, edge, 5.0, "m",
                  "envelope on a plane with one raised station, speeds 10 to 2,380 m/s", src,
                  f"{PRE} section 3 (E60, 'a wall: the closed-form shadow'); one station (5 m)", t0=t0))
    rows.append(R("J2", "wall, worst case", "Three walls (10 m at 200 m, 30 m at 500 m, 5 m at 300 m), assets of 0, 2 "
                  f"and 4 m, the {cases} cases whose region with no direct path ends within 2,000 m of the launch "
                  "point: the largest gap to the closed form", 0.0, worst, 5.0, "m",
                  f"{cases} of the {cases + len(far)} cases in which the wall does not fill the band (it fills it in "
                  f"{filled} more). The {len(far)} cases with a longer region are the next row. The 2,000 m limit has "
                  "no reason fixed before the comparison: it was written into this file after E60's own wall check "
                  "(results/E60_ejecta_shadow.json, checks.wall.rays) had shown the longer cases, one of them above "
                  "the tolerance", src, "one station (5 m)", t0=t0))
    far_gap = max((ex - ed for _, _, _, _, ex, ed in far), default=0.0)
    far_txt = "; ".join(f"{H:g} m wall at {d:g} m, 0 to {deg:g} degrees, asset of {a:g} m: {ex - ed:.2f} m (closed form "
                        f"{ex:.2f} m, last station {ed:g} m)" for H, d, deg, a, ex, ed in far)
    rows.append(R("J2", "wall, the cases beyond 2,000 m", f"The {len(far)} cases the row above leaves out, whose region "
                  "with no direct path ends more than 2,000 m from the launch point: the largest gap to the closed "
                  "form", 0.0, far_gap, 5.0, "m",
                  f"{far_txt}. In each the gap is below the 20 m cell of the map. E60's file reports the same cases and "
                  "puts what is above one station down to the curvature of the Moon, which the plane closed form "
                  "leaves out; this row does not test that explanation", src,
                  "one station (5 m), the tolerance of the row above, not changed for these cases", t0=t0))
    rows.append(R("J2", "wall, never beyond", f"In none of the {cases + len(far)} cases, the {len(far)} beyond 2,000 m "
                  "among them, does the ground with no direct path reach beyond the closed form, and it is one stretch "
                  "that starts at the wall", 0.0, float(beyond), 0.0, "cases",
                  f"the {cases} cases of the row 'wall, worst case' and the {len(far)} of the row 'wall, the cases beyond "
                  "2,000 m'", src, "exact count", t0=t0))
    xs, Tw, zw = wall(30.0, 200.0, n=400)
    h = E.envelope(xs, Tw, zw, (3.0, 6.0), 10.0, 1600.0)["hcrit"]
    rows.append(R("J2", "wall that fills the band", "A 30 m wall at 200 m fills the 0 to 6 degree band (200 tan 6 deg "
                  "= 21 m): no station behind it has a direct path", 0.0, float(np.isfinite(h[:, 0, xs > 200.0]).sum()),
                  0.0, "stations", "bands 0-3 and 0-6, speeds below the circular speed", src, "exact count", t0=t0))

    # J3: an ideal bowl in the set-up of Anderson et al.
    for radius in (65.0, 630.0):
        t0 = time.time()
        thr = E.bowl_threshold(radius, "zone", step_m=1.0)
        rows.append(R("J3", f"bowl, zone threshold, radius {radius:g} m", "An ideal bowl: the smallest depth-to-diameter "
                      "ratio with a zone 1 m tall that no path reaches lies between the two printed values (0.077: "
                      "never a zone; 0.164: always)", 0.5 * (0.077 + 0.164), thr, 0.5 * (0.164 - 0.077), "depth / diameter",
                      f"a paraboloid of radius {radius:g} m with level ground outside (assumed; their 238 real crater "
                      "profiles were not used), launch 0.9 m above the lowest point, 0 to 20 degrees, 10 to 2,380 m/s; "
                      "the reference is the midpoint of the printed bracket", src,
                      f"{ANDERSON}, p. 2 (0.077 and 0.164); half the width of the bracket", t0=t0))
        w_hi, w_lo = E.bowl_zone(radius, 0.164)["width_m"], E.bowl_zone(radius, 0.077)["width_m"]
        rows.append(R("J3", f"bowl, at the printed values, radius {radius:g} m", "At 0.164 the bowl has a zone, at 0.077 "
                      "it has none", 1.0, float(w_hi > 0.0 and w_lo == 0.0), 0.0, "boolean",
                      f"zone width {w_hi:g} m at 0.164 and {w_lo:g} m at 0.077", src, f"{ANDERSON}, p. 2; exact",
                      t0=t0))
        for deg, printed in ((20.0, 0.181), (5.0, 0.044)):
            cont = E.bowl_threshold(radius, "contained", band_deg=deg, step_m=1.0)
            cone = 0.5 * math.tan(math.radians(deg)) + 0.9 / (2.0 * radius)
            rows.append(R("J3", f"bowl, launch cone {deg:g} deg, radius {radius:g} m", f"The smallest ratio at which "
                          f"nothing launched at 0 to {deg:g} degrees leaves the bowl equals the launch-cone value "
                          "tan(theta) / 2 + 0.9 / (2 r)", cone, cont, 2e-3, "depth / diameter",
                          f"their printed value is {printed} ({abs(cont - printed):.4f} away; the 0.9 m start height adds "
                          f"{0.9 / (2.0 * radius):.4f} at this radius)", src,
                          f"{ANDERSON}, p. 6; 0.002: the 1 m station spacing of the search", t0=t0))
    return rows


# ------------------------------------------------------------------------------------------------ D: options off
def check_d() -> List[Dict]:
    rows = []
    sys.path.insert(0, os.path.join(ROOT, "experiments", "phase5"))
    from . import Simulation
    from .atc import regimes as G, p5 as P5
    t0 = time.time()
    sc = P5.build("3eq", k=2.806, team_lift_share=0.10)
    sc = sc.with_(horizon_h=24.0 * 30, p5=dict(sc.p5, roads={"mode": "atc", "single_share": 0.15, "bay_km": 1.0}))
    sc = sc.with_(p8={"fixes": []})      # the reference was made by the published engine (revision 7), as vv6's G1
    base = dict(sc.p5["roads"], pos_margin=None, log_reservations=False)
    mech = G.mechanism("C_AUCTION")
    ref_doc = _load("results", "vv6_g1_reference_0210c22.json")
    ref = ref_doc["summary"]

    def run(ll="absent"):
        roads = dict(base)
        if ll != "absent":
            roads["lost_link"] = ll
        return _quiet(lambda: Simulation(sc.with_(p5=dict(sc.p5, roads=roads)), mech, seed=2,
                                         mech_kwargs={"loss": 0.1, "capability_filter": None}).run())

    def differ(b):
        return sum(1 for k in ref if k not in b or not _same(ref[k], b[k])) + sum(1 for k in b if k not in ref)

    basis = (f"C_AUCTION, roads atc, 30 days, seed 2: {len(ref)} summary values against "
             f"results/vv6_g1_reference_0210c22.json (commit {ref_doc['commit']}); keys on either side count")
    absent, none = run(), run(None)
    assert sc.mb is None
    rows.append(R("D1", "Phase 7 options absent", "Every Phase 7 engine option absent (the lost-link ladder, the Moon "
                  "Base scenario block) equals the run of the code before Phase 6", 0.0, float(differ(absent)), 0.0,
                  "summary values differing", basis, "lunarsim/engine.py, lunarsim/atc/roads.py",
                  ".team/PLAN-phase7.md (Phase 7: opt-in code paths only); exact", ("P1", "P2", "P3", "P4"), t0=t0))
    rows.append(R("D1", "lost-link option null", "The lost-link option written as null equals the same run", 0.0,
                  float(differ(none)), 0.0, "summary values differing", basis.replace("roads atc", "roads atc with "
                  "lost_link null"), "lunarsim/atc/roads.py", "B-123 (opt-in); exact", ("P2", "P3"), t0=t0))
    t0 = time.time()
    on = run({"mode": "replay_retry"})
    n_on = sum(1 for k in ref if k in on and not _same(ref[k], on[k]))
    extra = sorted(k for k in on if k not in ref)
    rows.append(R("D1", "lost-link option on changes the run", "Switching the lost-link ladder on (mode replay_retry) "
                  "changes the summary, so the two rows above can fail", 1.0, float(n_on > 0 and len(extra) > 0), 0.0,
                  "boolean", f"{n_on} of {len(ref)} summary values differ from the reference and {len(extra)} new keys "
                  f"appear ({extra[0]}, ...)", "lunarsim/atc/roads.py", "the row above must be able to fail; exact",
                  ("P2", "P3"), t0=t0))

    # D2: the closure tool with its terrain rule off
    _tools("moonbase")
    import closures as C
    import rules as RU
    import run_e62 as E62
    t0 = time.time()
    cells = {c["key"]: c for c in E62.cells()}
    empty = {"format": C.PLACES_FORMAT, "place_ids": [], "place_xy_m": [], "legs": {}, "pads": {},
             "sample_spacing_m": 100.0, "critical_height_m": {}}
    sc2 = E62.scenario(cells["MB-1;rule=radius;R=1000;T=x1;no_liftoffs"])
    eng = _quiet(lambda: Simulation(sc2, RU.RULES["marketplace"], seed=1).run())
    sim = C.ClosureSim(sc2, RU.RULES["marketplace"], rule="radius", places=C.Places(empty), ascents=False, seed=1)
    got = _quiet(sim.run)
    mism = sum(1 for k in eng if k not in got or not _same(eng[k], got[k])) + sum(1 for k in got if k not in eng)
    rows.append(R("D2", "radius rule, no lift-offs", "The closure tool with the radius rule and no lift-off windows "
                  "(rule R5 as Phases 5 and 6 ran it) equals the engine value for value", 0.0, float(mism), 0.0,
                  "summary values differing", f"MB-1, marketplace, seed 1, pads closed {sc2.plume['standdown_h']} h "
                  f"before and after within {sc2.plume['keepout_km']} km: {len(eng)} summary values of "
                  "closures.ClosureSim against lunarsim.Simulation", "tools/moonbase/closures.py",
                  f"{PRE} section 17 (the terrain rule is an option of the tool; the engine is not changed); exact",
                  ("P4", "P2"), t0=t0))
    t0 = time.time()
    a = E62.run_one(cells["MB-1;rule=radius;R=1000;T=x1;no_liftoffs"], 1)
    b = E62.run_one(cells["MB-1;rule=terrain;band=0-6;T=x1"], 1)
    keys = [k for k in a if k in b and isinstance(a[k], (int, float)) and k not in ("seed",)]
    n_diff = sum(1 for k in keys if not _same(a[k], b[k]))
    rows.append(R("D2", "terrain rule on changes the run", "Switching the terrain rule on changes the run, so the row "
                  "above can fail", 1.0, float(n_diff > 0), 0.0, "boolean", f"MB-1, seed 1: {n_diff} of {len(keys)} "
                  "numbers of the run's row differ between the two rules", "tools/moonbase/closures.py",
                  "the row above must be able to fail; exact", ("P4",), t0=t0))
    return rows


# ------------------------------------------------------------------------------------------------ S: the scenario pack
def _pack_entries(mb: Dict[str, Any]):
    """Every entry of a pack that carries a number: (where, source ids or source text, flag or None, the entry)."""
    for k, q in mb["values"].items():
        yield f"values.{k}", q.get("sources"), q.get("flag"), q
    for k, q in mb["landers"].items():
        yield f"landers.{k}", q.get("sources"), None, q
    for i, q in enumerate(mb["cargo"]):
        yield f"cargo[{i}]", q.get("sources"), None, q
    for c, cls in mb["vehicles"]["classes"].items():
        for name, q in cls["params"].items():
            yield f"vehicles.{c}.{name}", q.get("source"), q.get("flag"), q


def _unsourced(mb: Dict[str, Any]) -> List[str]:
    """Entries with neither a source that exists nor an Assumed mark."""
    out = []
    for where, s, flag, _ in _pack_entries(mb):
        if isinstance(s, str):
            ok = bool(s.strip())
        else:
            ok = bool(s) and all(x in mb["sources"] for x in s)
        if not ok and flag != "Assumed":
            out.append(where)
    return out


def check_s() -> List[Dict]:
    import copy
    _tools("moonbase")
    import build_pack as B
    from . import moonbase as MB
    from .formats import validate_scenario
    rows, src = [], "tools/moonbase/build_pack.py"
    packs = {ph: B.build(ph) for ph in (1, 2, 3)}
    for ph, (_sc, doc) in packs.items():
        t0 = time.time()
        mb = doc["mb"]
        ent = list(_pack_entries(mb))
        flags: Dict[str, int] = {}
        for _, _, f, _ in ent:
            if f:
                flags[f] = flags.get(f, 0) + 1
        bad = _unsourced(mb)
        quotes = sum(1 for s in mb["sources"].values() if not (s.get("doc") and s.get("where") and s.get("quote")))
        errs = MB.validate(mb)
        rows.append(R("S1", f"pack MB-{ph}", f"Scenario pack MB-{ph}: no entry without a source that exists or an "
                      "Assumed mark, no source without its document, place and quote, and the validator accepts the "
                      "block", 0.0, float(len(bad) + quotes + len(errs)), 0.0, "entries",
                      f"{len(ent)} entries (values, landers, cargo, vehicle parameters) and {len(mb['sources'])} sources; "
                      "marks: " + ", ".join(f"{k} {v}" for k, v in sorted(flags.items())), src,
                      ".team/inbox-backend.md B-130 ('no value without a source or an assumed mark'); exact count",
                      ("P3",), technique="inspection", factor="input validation", t0=t0))
    t0 = time.time()
    no_sweep = [f"MB-{ph}:{w}" for ph, (_sc, doc) in packs.items() for w, _, f, q in _pack_entries(doc["mb"])
                if w.startswith("values.") and f == "Assumed" and "sweep" not in q]
    n_assumed = sum(1 for _sc, doc in packs.values() for w, _, f, _ in _pack_entries(doc["mb"])
                    if w.startswith("values.") and f == "Assumed")
    rows.append(R("S2", "assumed values have a range", "Every value marked Assumed carries the range it is swept over",
                  0.0, float(len(no_sweep)), 0.0, "values", f"{n_assumed} Assumed values in the three packs", src,
                  f"{PRE} section 2 (assumed values are swept); exact count", ("P3",), technique="inspection",
                  factor="input validation", t0=t0))
    t0 = time.time()
    d = copy.deepcopy(packs[1][1])
    k0 = next(iter(d["mb"]["values"]))
    d["mb"]["values"][k0]["sources"] = []
    d["mb"]["values"][k0]["flag"] = "Spec"
    d["mb"]["landers"]["SMALL"]["sources"] = ["NOT_A_SOURCE"]
    caught = len(_unsourced(d["mb"])) == 2 and any("unknown source id" in e for e in validate_scenario(d))
    rows.append(R("S3", "a missing source is caught", "A copy of MB-1 with one value's sources removed and one unknown "
                  "source id is counted by the rows above and refused by the scenario validator", 1.0, float(caught),
                  0.0, "boolean", f"values.{k0} without sources, landers.SMALL naming NOT_A_SOURCE", "lunarsim/formats.py",
                  "the rows above must be able to fail; exact", ("P3",), technique="inspection",
                  factor="input validation", t0=t0))
    return rows


# ------------------------------------------------------------------------------------------------ T: E61 from E60
def check_t() -> List[Dict]:
    rows, src = [], "tools/moonbase/run_e61.py"
    t0 = time.time()
    e60, e61 = _load("results", "E60_ejecta_shadow.json"), _load("results", "E61_pad_siting.json")
    c = e60["candidates"]
    bands, sites, heights = c["bands"], c["sites"], c["heights_m"]
    own = {s: v["own_height_m"] for s, v in e60["design"]["fixed_sites"]["sites"].items()}
    h6 = heights.index(6.0)

    def shielded(crit, h):                   # E60's rule; "unknown" is not "no direct path"
        return crit is None or (not isinstance(crit, str) and crit > h)

    stored = {r["id"]: r for r in e61["candidates"]["rows"]}
    n_state = n_cmp = 0
    d_ix = d_straight = 0.0
    mine: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for r in c["rows"]:
        cid = r[0]
        q = stored.get(cid)
        if q is None:
            n_state += 1
            continue
        d_straight = max(d_straight, abs(q["straight_m"] - r[3]))
        mine[cid] = {}
        for bi, b in enumerate(bands):
            crit = c["critical_height_m"][cid][bi]
            six = all(shielded(crit[si], 6.0) for si in range(len(sites)))
            ownh = all(shielded(crit[si], own[s]) for si, s in enumerate(sites))
            ix = c["exposure_index_max_over_sites"][cid][bi][h6]
            mine[cid][b] = {"six": six, "ix": ix}
            n_cmp += 2
            n_state += int(six != q["state"][b]["every_site_6m"]) + int(ownh != q["state"][b]["every_site_own_height"])
            d_ix = max(d_ix, abs(ix - q["exposure_index_max_6m"][b]))
    n_state += len(stored) - len(mine)
    basis = (f"results/E60_ejecta_shadow.json (candidates: critical heights and exposure index of {len(c['rows'])} "
             f"candidate pads at {len(sites)} fixed sites, {len(bands)} bands) against results/E61_pad_siting.json")
    rows.append(R("T1", "states", "E61's table from E60's arrays: 'no direct path at any fixed site' (a 6 m asset; "
                  "each site's own height) for every candidate and band", 0.0, float(n_state), 0.0, "flags differing",
                  f"{n_cmp} flags; {basis}", src, ".team/inbox-backend.md B-130 ('E61's table reproducible from E60's "
                  "arrays'); exact", technique="recomputation", t0=t0))
    rows.append(R("T1", "exposure index", "The same table: the largest exposure index among the fixed sites (6 m "
                  "asset) per candidate and band", 0.0, d_ix, 0.0, "index", basis, src, "exact (the stored numbers)",
                  technique="recomputation", t0=t0))
    rows.append(R("T1", "straight line", "The same table: the straight-line distance of each candidate to the base",
                  0.0, d_straight, 0.0, "m", basis, src, "exact (the stored numbers)", technique="recomputation",
                  t0=t0))
    t0 = time.time()
    n_front = n_points = 0
    for b in bands:
        pts = sorted(((q["route_m"], mine[cid][b]["ix"], cid) for cid, q in stored.items() if q["route_m"] is not None))
        front, best = [], math.inf
        for route, ix, cid in pts:
            if ix < best:
                front.append(cid)
                best = ix
        want = [p["id"] for p in e61["pareto_front_route_against_exposure_index_6m"][b]]
        n_points += len(want)
        n_front += len(set(front) ^ set(want)) + int(front != want and set(front) == set(want))
    rows.append(R("T2", "front", "The candidates nothing beats on both route distance and exposure index, found again "
                  "per band", 0.0, float(n_front), 0.0, "points differing", f"{n_points} points on the four fronts; route "
                  "distances are E61's own (the planner's), the index is E60's", src, "exact", technique="recomputation",
                  t0=t0))
    near = {b: sorted(cid for cid, q in stored.items() if q["route_m"] is not None and q["route_m"] <= 1000.0
                      and mine[cid][b]["six"]) for b in bands}
    h17 = e61["hypotheses"]["H17"]["registered_rule_gives"]
    rows.append(R("T2", "H17, candidates within 1,000 m", "Candidates within 1,000 m of the base by road that leave "
                  "every fixed site with no direct path: one in the 0 to 3 degree band, none in the registered 0 to 6 "
                  "degree band (the verdict 'partly')", 1.0, float(len(near["0-3"]) + 10 * len(near["0-6"])), 0.0,
                  "candidates (0-3) + 10 x candidates (0-6)", f"0-3: {near['0-3']}; 0-6: {near['0-6']}; stored verdicts "
                  f"{sorted(set(h17.values()))}", src, f"{PRE} section 16 (H17); exact count", technique="recomputation",
                  t0=t0))
    return rows


# ------------------------------------------------------------------------------------------------ C: E62
def check_c() -> List[Dict]:
    _tools("moonbase")
    import closures as C
    import run_e62 as E62
    import run_e63 as E3
    rows, src = [], "tools/moonbase/closures.py"
    cells = {c["key"]: c for c in E62.cells()}
    t0 = time.time()
    P = E62.places()
    e60 = _load("results", "E60_ejecta_shadow.json")
    n, diff = 0, []
    for pad, b in e60["baseline"].items():
        col = P.doc["critical_height_m"][pad][C.BAND]
        for sid, rec in b.get("fixed_sites", {}).items():
            ch = rec.get("critical_height_m")
            if not isinstance(ch, dict) or C.BAND not in ch or sid not in P.xy or rec.get("beyond_range_limit"):
                continue
            if col[P.ids.index(sid)] == "far":
                continue
            v = ch[C.BAND]
            n += 1
            if (v == "unknown" or (v is not None and v <= C.HEIGHT_M)) != P.closed(pad, sid):
                diff.append(f"{pad}:{sid}")
    rows.append(R("C1", "places against E60", "The places file of the closure rule against E60 at the fixed sites: "
                  "direct path or not for a 2 m asset at 0 to 6 degrees", 0.0, float(len(diff) + int(n < 10)), 0.0,
                  "sites differing", f"{n} site-pad pairs within the range limit; the places file used 127 touchdown "
                  f"points, E60 331; {len(P.ids)} places in data/moonbase/closure_places-v1.json", "tools/moonbase/run_e62.py",
                  f"{PRE} section 17 (the rule reads E60's routine); exact", technique="recomputation", t0=t0))
    t0 = time.time()
    a = E62.run_one(cells["MB-1;rule=terrain;band=0-6;T=x1"], 1)
    r = E62.run_one(cells["MB-1;rule=radius;R=1000;T=x1"], 1)
    rows.append(R("C2", "terrain rule, no driving on closed road", "Under the terrain rule no vehicle drives on a "
                  "closed stretch of road during a window", 0.0, float(a["direct_path_steps_driving"]), 0.0,
                  "vehicle-steps", f"MB-1, marketplace, seed 1, {a['windows']} windows: vehicle-steps with a direct path "
                  f"while driving; the radius rule on the same seed has {r['direct_path_steps_driving']:g}", src,
                  f"{PRE} section 17 (definition of the terrain rule); exact count", ("P4", "P2"),
                  technique="trace inspection", t0=t0))
    rows.append(R("C2", "no plan differs from its record", "Every job's stored movement record is the plan the rule "
                  "checked", 0.0, float(a["plan_mismatches"] + r["plan_mismatches"]), 0.0, "jobs",
                  "the two runs above", src, "exact count", technique="trace inspection", t0=t0))
    t0 = time.time()
    a2 = E62.run_one(cells["MB-1;rule=terrain;band=0-6;T=x2"], 1)
    same_windows = a2["windows"] == a["windows"]
    rows.append(R("C3", "closed road-hours double", "Doubling the closing time doubles the kilometre-hours of road "
                  "closed when the same windows open", 2.0, a2["road_km_h_closed"] / a["road_km_h_closed"]
                  if same_windows else float("inf"), 1e-9, "ratio", f"MB-1, terrain rule, seed 1, closing time "
                  f"{E62.closing_h()} h and {2 * E62.closing_h()} h before and after: {a['road_km_h_closed']:.1f} and "
                  f"{a2['road_km_h_closed']:.1f} km h in {a['windows']} and {a2['windows']} windows", src,
                  "the counter is km of closed road x window length; 1e-9 relative", mode="rel", t0=t0))
    t0 = time.time()
    stored = E3.load_runs("E62")
    key, seed = "MB-2;rule=terrain;band=0-6;T=x1", 3
    row = stored[(stored["cell"] == key) & (stored["seed"] == seed)].iloc[0]
    got = E62.run_one(cells[key], seed)
    cols = _numbers(got, row)
    bad = [k for k in cols if not _close(row[k], got[k])]
    rows.append(R("C4", "a stored run again", "One stored run of E62 computed again gives the stored numbers", 0.0,
                  float(len(bad) + int(len(cols) < 40)), 0.0, "numbers differing", f"{key}, seed {seed}: {len(cols)} "
                  "numbers of results/E62_runs.csv against the run now (all but the run's wall-clock time), 1e-12 relative" + (f"; differing: {bad[:5]}"
                  if bad else ""), "tools/moonbase/run_e62.py", "determinism of a seeded run; 1e-12 relative for the "
                  "CSV round trip", technique="recomputation", t0=t0))
    return rows


# ------------------------------------------------------------------------------------------------ M: E63, E64
def check_m() -> List[Dict]:
    _tools("moonbase")
    import run_e63 as E3
    rows = []
    for exp, key, seed, papers in (("E63", "MB-2;rule=marketplace", 3, ("P1", "P3")),
                                   ("E64", "MB-2;payload=2000;n=4", 5, ("P3",))):
        t0 = time.time()
        cells = {c["key"]: c for c in E3.cells(exp)}
        stored = E3.load_runs(exp)
        sel = stored[(stored["cell"] == key) & (stored["seed"] == seed)]
        if key not in cells or len(sel) != 1:
            raise RuntimeError(f"{exp}: cell {key!r}, seed {seed} is not in the stored runs exactly once")
        row = sel.iloc[0]
        got = _quiet(lambda: E3.run_one(cells[key], seed))
        cols = _numbers(got, row)
        bad = [k for k in cols if not _close(row[k], got[k])]
        rows.append(R("M1", f"{exp}, a stored run again", f"One stored run of {exp} computed again gives the stored "
                      "numbers", 0.0, float(len(bad) + int(len(cols) < 30)), 0.0, "numbers differing",
                      f"{key}, seed {seed}: {len(cols)} numbers of results/{exp}_runs.csv against the run now (all but the "
                      "run's wall-clock time), 1e-12 relative" + (f"; differing: {bad[:5]}" if bad else ""), "tools/moonbase/run_e63.py",
                      "determinism of a seeded run; 1e-12 relative for the CSV round trip", papers,
                      technique="recomputation", t0=t0))
    return rows


# ------------------------------------------------------------------------------------------------ N: E69
def check_n() -> List[Dict]:
    _tools("site_atlas")
    import skyline_nn as S
    rows, src = [], "tools/site_atlas/skyline_nn.py"
    Rm = S.R_MOON
    t0 = time.time()
    g = S.Grid(np.zeros((400, 400)), 80.0, half=0.5 * 80.0 * 400)
    steps = S.exact_steps(reach=14_000.0)
    for h in (2.0, 2.5):
        m = S.march(g, [0.0], [0.0], [0.0], [h], S.BEARINGS, steps)
        sky = S.to_deg(m["sin"])[0, 0]
        dip = -math.degrees(math.acos(Rm / (Rm + h)))
        worst = float(sky[np.argmax(np.abs(sky - dip))])
        rows.append(R("N1", f"sphere, observer at {h:g} m", "The skyline march on a smooth sphere gives the dip of the "
                      "horizon, -acos(R / (R + h)), at every bearing", dip, worst, 2e-5, "degrees",
                      f"32 km of level ground on an 80 m grid, {len(S.BEARINGS)} bearings; the bearing farthest from the "
                      "closed form is shown", src, f"{PRE} section 21 (E69); 2e-5 degrees: the step of the march at "
                      "the horizon distance", (), t0=t0))
    t0 = time.time()
    n, px, H, wall_from = 400, 80.0, 300.0, 2000.0
    xs = (np.arange(n) + 0.5) * px - 0.5 * n * px
    g = S.Grid(np.tile(np.where(xs >= wall_from + 0.5 * px, H, 0.0), (n, 1)).astype(np.float64), px, half=0.5 * px * n)
    m = S.march(g, [0.0], [0.0], [0.0], [2.5], [90.0], steps)
    d = wall_from + 0.5 * px
    gam = 2.0 * math.atan(d / (2.0 * Rm))
    want = math.degrees(math.atan2((Rm + H) * math.cos(gam) - (Rm + 2.5), (Rm + H) * math.sin(gam)))
    rows.append(R("N1", "wall on the sphere", "A 300 m wall 2,040 m away: the skyline towards it is the elevation of "
                  "its top edge by spherical geometry", want, float(S.to_deg(m["sin"])[0, 0, 0]), 1e-9, "degrees",
                  "observer 2.5 m above the sphere, bearing 90 degrees", src, "exact geometry; 1e-9 degrees", (), t0=t0))
    t0 = time.time()
    folder = os.path.join(ROOT, "data", "site_atlas", "skyline")
    with open(os.path.join(folder, "skyline_test_vectors.json"), encoding="utf-8") as f:
        vec = json.load(f)
    with open(os.path.join(folder, "skyline_net_weights.json"), encoding="utf-8") as f:
        W = json.load(f)

    def forward(feat):                       # written here, not imported: what a port of the network has to do
        v = [(feat[i] - W["mean"][i]) / W["std"][i] for i in range(len(feat))]
        for layer in W["layers"]:
            y = [sum(a * b for a, b in zip(wrow, v)) + bias for wrow, bias in zip(layer["weight"], layer["bias"])]
            v = [math.tanh(u) for u in y] if layer["activation"] == "tanh" else y
        return [feat[0] + u for u in v]

    worst = 0.0
    for item in vec["vectors"]:
        want_v = [item["expected_skyline_deg"][k] for k in sorted(item["expected_skyline_deg"], key=lambda s: float(s[:-1]))]
        worst = max(worst, max(abs(a - b) for a, b in zip(forward(item["features"]), want_v)))
    rows.append(R("N2", "network against its test vectors", "The shipped network, from its JSON weights in plain "
                  "Python, gives the skyline of its test vectors", 0.0, worst, 1e-4, "degrees",
                  f"{len(vec['vectors'])} vectors x 2 observer heights, {len(W['layers'])} layers; the largest difference",
                  "data/site_atlas/skyline/skyline_net_weights.json", "float32 weights against a float64 pass; 1e-4 "
                  "degrees", (), technique="recomputation", t0=t0))
    t0 = time.time()
    e69 = _load("results", "E69_skyline_nn.json")
    bad = []
    for name, rec in e69["files"].items():
        with open(os.path.join(folder, name), "rb") as f:
            raw = f.read()
        if hashlib.sha256(raw).hexdigest() != rec["sha256"] and \
                hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest() != rec["sha256"]:
            bad.append(name)
    rows.append(R("N3", "shipped files are the scored ones", "The files in data/site_atlas/skyline are the ones the "
                  "results file was written from", 0.0, float(len(bad)), 0.0, "files differing",
                  f"SHA-256 of {len(e69['files'])} files against results/E69_skyline_nn.json" + (f"; differing: {bad}"
                  if bad else ""), src, "exact", (), technique="inspection", factor="configuration control", t0=t0))
    return rows


# ------------------------------------------------------------------------------------------------ R: E65
def check_r() -> List[Dict]:
    """E65 (PREREG7 section 21); rows of P1 and P3, the papers that carry E63 (B-141). The rule sits on top of E63's marketplace, which already carries a weaker night
    rule of its own (lunarsim/dispatch.py night_aware: the plan at the mean times must end before the night)."""
    _tools("moonbase", "atc")
    from scipy import stats
    import run_e63 as E3
    import run_e65 as E5
    import safe_return as SR
    from .engine import INTERVENTION_RECOVERY_S, Simulation
    rows, src, reg = [], "tools/moonbase/safe_return.py", f"{PRE} section 21"
    # R1: the two pins of item 5 on one stored run of each pack
    t0 = time.time()
    stored = E3.load_runs("E63")
    bad, n, bad2, n2 = [], 0, [], 0
    for pack, seed in (("MB-1", 2), ("MB-2", 3), ("MB-3", 26)):
        sel = stored[(stored["cell"] == f"{pack};rule=marketplace") & (stored["seed"] == seed)]
        if len(sel) != 1:
            raise RuntimeError(f"E63: {pack}, marketplace, seed {seed} is not in the stored runs exactly once")
        row = sel.iloc[0]
        got = _quiet(lambda: E5.run_one(pack, "base", seed))
        cols = _numbers(got, row)
        n += len(cols)
        bad += [f"{pack}:{k}" for k in cols if not _close(row[k], got[k])]
        off = _quiet(lambda: E5.run_one(pack, "sr_off", seed))
        keys = [k for k in got if k not in ("arm", "run_s")]
        n2 += len(keys)
        bad2 += [f"{pack}:{k}" for k in keys if not _same(got[k], off[k])]
    rows.append(R("R1", "without the rule, E63's stored run", "The baseline run through E65's runner (the recording "
                  "class, no rule) gives the stored numbers of E63's marketplace", 0.0, float(len(bad) + int(n < 90)),
                  0.0, "numbers differing", f"MB-1 seed 2, MB-2 seed 3, MB-3 seed 26: {n} numbers of "
                  "results/E63_runs.csv against the run now, 1e-12 relative; the runner's own pin holds the same on "
                  "all 90 runs of seeds 1 to 30" + (f"; differing: {bad[:5]}" if bad else ""), "tools/moonbase/run_e65.py",
                  f"{reg} item 5, first pin; 1e-12 relative for the CSV round trip", ("P1", "P3"),
                  technique="recomputation", t0=t0))
    rows.append(R("R1", "the wrapper with the check off", "The rule's wrapper with its check switched off gives the "
                  "base rule's run", 0.0, float(len(bad2) + int(n2 < 120)), 0.0, "values differing",
                  f"the same three runs: {n2} values of the runner's row, exact" + (f"; differing: {bad2[:5]}" if bad2 else ""),
                  src, f"{reg} item 5, second pin; exact", ("P1", "P3"), technique="recomputation", t0=t0))
    # R2: one leg at the percentile, against the closed form and against the engine's draws
    t0 = time.time()
    sim = SR.SafeSim(E5.scenario("MB-1", "base"), E5.mechanism("base"), seed=9001)
    v, a, b = sim.vehicles[0], "PAD_B", "BASE"
    mean = Simulation._p3_leg(sim, v, a, b, True, False, 10.0, False)
    sim._q = SR.Q
    safe = sim._p3_leg(v, a, b, True, False, 10.0, False)
    sim._q = None
    e = sim._leg_entry(v, a, b, sim.drive.light_bin(10.0, False))
    z = float(stats.norm.ppf(SR.Q))
    k = int(stats.poisson.ppf(SR.Q, e["lam"]))
    stop_h = (sim.rtt_s + INTERVENTION_RECOVERY_S) / 3600.0
    f_t, f_e = mean[0] / e["mean_h"], mean[1] / (e["mean_kwh"] * 1000.0)      # the planner's own factors on the leg
    want_h = math.exp(e["mu_t"] + z * e["s_t"]) * f_t + k * stop_h
    want_e = math.exp(e["mu_e"] + z * e["s_e"]) * 1000.0 * f_e
    rows.append(R("R2", "leg time at the percentile", "The drive time the safe estimate uses for one leg against the "
                  "closed form: the 99.9th percentile of the table's lognormal plus that of the Poisson count of "
                  "interventions times the stop of one", want_h, safe[0], 1e-9, "h",
                  f"MB-1, the LTV, {a} to {b} loaded, {e['km']:.3f} km: mu {e['mu_t']:.4f}, sigma {e['s_t']:.4f}, mean "
                  f"{mean[0]:.4f} h, interventions with mean {e['lam']:.3f} (percentile {k}), one stop {stop_h * 3600:.0f} s; "
                  "percentiles from scipy, the rule has its own routine", src,
                  f"{reg} item 4 (the safe estimate); identity, 1e-9 relative", ("P1", "P3"), mode="rel", t0=t0))
    rows.append(R("R2", "leg energy at the percentile", "The energy the safe estimate uses for the same leg against "
                  "the 99.9th percentile of the table's lognormal", want_e, safe[1], 1e-9, "Wh",
                  f"the same leg: mu {e['mu_e']:.4f}, sigma {e['s_e']:.4f}, mean {mean[1]:.1f} Wh", src,
                  f"{reg} item 4; identity, 1e-9 relative", ("P1", "P3"), mode="rel", t0=t0))
    t0 = time.time()
    N = 200000
    d = np.array([sim._p3_leg(v, a, b, True, False, 10.0, True)[:2] for _ in range(N)])
    over_t, over_e = float((d[:, 0] > safe[0]).mean()), float((d[:, 1] > safe[1]).mean())
    rows.append(R("R2", "engine draws slower than the leg", "Share of the engine's own draws of that leg that take "
                  "longer than the safe estimate allows", 0.001, over_t, 0.001, "share",
                  f"{N} draws of the engine's committed leg (time with its interventions), operations stream of seed "
                  f"9001: {int(round(over_t * N))} above. The time and the count are each at their 99.9th percentile, "
                  "so the share is at most 0.002 and may be far below 0.001", src,
                  "each of two parts exceeds its percentile in 0.001 of draws: the sum exceeds in at most 0.002 "
                  "(passes from 0 to 0.002)", ("P1", "P3"), technique="sampling", t0=t0))
    rows.append(R("R2", "engine draws needing more energy", "Share of the same draws that need more energy than the "
                  "safe estimate allows", 0.001, over_e, 0.0003, "share",
                  f"the same {N} draws: {int(round(over_e * N))} above; sampling error of a share of 0.001 over {N} "
                  f"draws is {math.sqrt(0.001 * 0.999 / N):.5f}", src,
                  "the 99.9th percentile is exceeded in 0.001 of draws; 0.0003 is four sampling errors",
                  ("P1", "P3"), technique="sampling", t0=t0))
    # R3: under the rule no started job is one the rule refuses
    t0 = time.time()
    jobs = refused = wrong = late = 0
    for pack, seed in (("MB-1", 9), ("MB-2", 16), ("MB-3", 7)):
        x = SR.SafeSim(E5.scenario(pack, "sr"), E5.mechanism("sr"), seed=seed)
        _quiet(x.run)
        jobs += len(x.job_log)
        refused += len(getattr(x, "refusals", []))
        wrong += sum(j["would_refuse"] is not None for j in x.job_log)
        late += sum(j["safe_h"] > j["to_dark_h"] + 1e-9 for j in x.job_log)
    rows.append(R("R3", "no refused job is started", "Under the rule no job starts whose safe estimate ends after the "
                  "next night begins or needs more than one charge", 0.0, float(wrong + late + int(refused < 1)), 0.0,
                  "jobs", f"MB-1 seed 9, MB-2 seed 16, MB-3 seed 7 with the rule: {jobs} jobs started, each estimated "
                  f"again at its start by the recording class; the rule refused {refused} proposed jobs in these runs",
                  src, f"{reg} item 4 (the rule); exact count", ("P1", "P3"), technique="trace inspection", t0=t0))
    # R4: a stored run of E65 and the stored reading of H22, computed again
    t0 = time.time()
    runs = E5.load()
    pack, arm, seed = "MB-2", "sr", 16
    sel = runs[(runs["pack"] == pack) & (runs["arm"] == arm) & (runs["seed"] == seed)]
    if len(sel) != 1:
        raise RuntimeError(f"E65: {pack}, {arm}, seed {seed} is not in the stored runs exactly once")
    row = sel.iloc[0]
    got = _quiet(lambda: E5.run_one(pack, arm, seed))
    cols = _numbers(got, row)
    bad = [k for k in cols if not _close(row[k], got[k])]
    if got["stranding_detail"] != row["stranding_detail"]:
        bad.append("stranding_detail")
    rows.append(R("R4", "E65, a stored run again", "One stored run of E65 with the rule computed again gives the stored "
                  "numbers", 0.0, float(len(bad) + int(len(cols) < 40)), 0.0, "numbers differing",
                  f"{pack}, the rule, seed {seed} (a run in which the rule refused {int(row['refused_jobs'])} job): "
                  f"{len(cols)} numbers of results/E65_runs.csv against the run now (all but the run's wall-clock "
                  "time), 1e-12 relative, and the list of strandings" + (f"; differing: {bad[:5]}" if bad else ""),
                  "tools/moonbase/run_e65.py", "determinism of a seeded run; 1e-12 relative for the CSV round trip",
                  ("P1", "P3"), technique="recomputation", t0=t0))
    t0 = time.time()
    e65 = _load("results", "E65_safe_return.json")
    d30 = runs[runs["seed"] <= 30]
    diff, per = [], {}
    for pack in E5.PACKS:
        bs = d30[(d30["pack"] == pack) & (d30["arm"] == "base")].set_index("seed").sort_index()
        ru = d30[(d30["pack"] == pack) & (d30["arm"] == "sr")].set_index("seed").sort_index()
        S_ = [int(x) for x in bs.index[bs["night_strandings"] > 0]]
        acted = bool((ru["refused_jobs"] > 0).any())
        cost = float((ru["urgent_delay_cens_h"] - bs["urgent_delay_cens_h"]).mean() / bs["urgent_delay_cens_h"].mean())
        st = e65["H22"]["per_pack"][pack]
        clause1 = all(int(ru.loc[x, "night_strandings"]) == 0 for x in S_) if (S_ and acted) else None
        verdict = ("not testable" if not (S_ and acted) else
                   "supported" if clause1 and st["cost_upper_95"] < 0.05 else "not supported")
        per[pack] = verdict
        if (st["seeds_where_the_baseline_strands"] != S_ or st["the_rule_refused_a_job"] != acted
                or st["clause_no_stranding_where_the_baseline_has_one"] != clause1 or st["verdict"] != verdict
                or not _close(st["cost_relative"], cost, 1e-9) or len(bs) != 30 or len(ru) != 30):
            diff.append(pack)
    t = [x for x in per.values() if x != "not testable"]
    overall = "not testable" if not t else "supported" if all(x == "supported" for x in t) else "not supported"
    if overall != e65["H22"]["overall"]:
        diff.append("overall")
    rows.append(R("R4", "H22, the stored reading again", "The reading of H22 in the results file against the stored "
                  "runs: the seeds where the baseline strands, whether the rule acted, the first clause, the relative "
                  "cost and the verdict of each pack and overall", 0.0, float(len(diff)), 0.0, "entries differing",
                  "results/E65_safe_return.json against results/E65_runs.csv, seeds 1 to 30: " + ", ".join(
                      f"{k} {v}" for k, v in per.items()) + f"; overall {overall}. The interval of the cost is taken "
                  "from the file (the bootstrap is not run again). The baseline already carries a weaker night rule "
                  "of its own" + (f"; differing: {diff}" if diff else ""), "tools/moonbase/run_e65.py",
                  f"{reg} item 7 (how H22 is read); exact, the cost 1e-9 relative", ("P1", "P3"), technique="recomputation", t0=t0))
    return rows


# ------------------------------------------------------------------------------------------------ U: E66
def check_u() -> List[Dict]:
    """E66 (PREREG7 section 23), custody messages in LRIP, a replay and a description; rows of P1 and P3, the papers
    that carry E54. The messages are defined for the replay only and are in no schema."""
    _tools("atc")
    import run_e66 as E6
    from .atc import p5 as P5, regimes as G
    from .atc.lrip import codec as C
    from .engine import Simulation
    rows, src, reg = [], "tools/atc/run_e66.py", f"{PRE} section 23"
    both = ("P1", "P3")
    # U1: the noting subclass against the engine's own run, and pin 2 on its notes
    t0 = time.time()
    sc = P5.build("3eq", k=2.806, team_lift_share=0.10).with_(plume={"keepout_km": 1.0, "standdown_h": 0.75, "shelter": "auto"},
                                                             horizon_h=24.0 * 20)
    sc = sc.with_(p5=dict(sc.p5, dispatch_fixpoint=True, roads={"mode": "atc", "single_share": 0.15, "bay_km": 1.0,
                                                                "log_reservations": True}))
    runs = []
    for cls in (Simulation, E6.NoteSim):
        s = cls(sc, G.mechanism("C_AUCTION"), seed=1, mech_kwargs={"loss": 0.10, "start_year": 2028})
        runs.append((s, _quiet(s.run)))
    (_, a), (ns, b) = runs
    bad = [k for k in sorted(set(a) | set(b)) if not _same(a.get(k), b.get(k))]
    rows.append(R("U1", "the noting subclass changes nothing", "A run with the subclass that notes each job's items and "
                  "segments gives the engine's own run", 0.0, float(len(bad) + int(len(a) < 40)), 0.0, "values differing",
                  f"the scenario of E50 and E54 (three equal owners, the auction, loss 0.10, the road rules), 20 days, "
                  f"seed 1: {len(a)} values of the run's summary, exact; {len(ns.e66_jobs)} jobs noted of "
                  f"{ns.metrics.jobs} started. The runner holds every one of its 30 seeds to E54's stored cells in "
                  "the same way (its first pin)" + (f"; differing: {bad[:5]}" if bad else ""), src,
                  f"{reg} items 3 and 4 (the first pin); exact", both, technique="recomputation", t0=t0))
    t0 = time.time()
    try:
        H = E6.handoffs({"jobs": ns.e66_jobs, "pads": sorted(ns.roads.pads), "nights": []}, 0.0, 24.0 * 20)
        wrong, why = sum(h["bad"] for h in H), ""
    except SystemExit as e:
        H, wrong, why = [], 1, f"; stopped: {e}"
    pods = [h for h in H if h["kind"] == "pod"]
    early = sum(1 for j in ns.e66_jobs for v in j["vehicles"]
                if (E6._pick_times(j["segs"][v])[0] or j["t"]) < j["t"])
    rows.append(R("U1", "one pick-up before each delivery", "Every delivered item of that run has exactly one pick-up, "
                  "before its delivery, at its origin, by the vehicle that delivers it", 0.0,
                  float(wrong + early + int(len(pods) != len({h['item'] for h in pods})) + int(len(pods) < 20)), 0.0,
                  "items", f"the same run: {len(pods)} deliveries, each with its pick-up read from the vehicle's "
                  "segments (the load on board at the origin); no pick-up is before the award" + why, src,
                  f"{reg} item 4 (the second pin); exact count", both, technique="trace inspection", t0=t0))
    # U2: the sizes
    t0 = time.time()
    ov = sorted({v["signed"] - v["payload"] for v in C.size_table().values()})
    bits = 16 + 24 + 16 + 16 + 3 + 4 + 4 + 12 + 16 + 32 + 4 + 5
    rows.append(R("U2", "size of a custody receipt", "The receipt on the air against its fields and the protocol's "
                  "overhead for a signed message", bits / 8.0 + ov[0], float(E6.SIZE["receipt"]), 0.0, "B",
                  f"{bits} bits of fields (section 23, item 2) = {bits // 8} B; the codec's signed size less payload is "
                  f"{ov} B for every message type; the message is in no schema", src, f"{reg} item 2; exact", both, t0=t0))
    rows.append(R("U2", "size of a proof of delivery", "The proof of delivery against the receipt plus a second signature",
                  bits / 8.0 + ov[0] + 64.0, float(E6.SIZE["pod"]), 0.0, "B",
                  "the same fields, signed by the receiver and countersigned by the vehicle (64 B)", src,
                  f"{reg} item 2; exact", both, t0=t0))
    # U3: the Earth leg on a link that is always up, against the arithmetic of a daily bundle
    t0 = time.time()
    td = np.array([100.0, 40000.0, 86400.0 + 50.0, 2.5 * 86400.0])
    M = [{"kind": "pod"}] * len(td)
    E = E6.earth_leg(np.ones(5 * 1440, bool), M, td, 1, 0.0, E6.TRANSPORTS[1], 60.0)
    lat = 0.010
    gap = float(np.max(np.abs(E[("own", "14d")] - (td + lat))))
    want = np.ceil(td / 86400.0) * 86400.0 + lat
    rows.append(R("U3", "an own bundle leaves at once", "With the Earth link up and no loss a bundle of its own reaches "
                  "Earth one hop after the message reaches the base", 0.0, gap, 1e-6, "s",
                  f"four messages at the base at {[float(x) for x in td]} s through lunarsim.atc.dtn.simulate, hop "
                  f"latency {lat} s", src, "closed form (creation plus one hop); 1e-6 s", both, t0=t0))
    rows.append(R("U3", "the ledger waits for the day mark", "The same messages with the daily ledger reach Earth one "
                  "hop after the next 24 h mark", 0.0, float(np.max(np.abs(E[("ledger", "14d")] - want))), 1e-6, "s",
                  f"expected {[float(x) for x in want]} s", src, "closed form (the next multiple of 86,400 s plus one "
                  "hop); 1e-6 s", both, t0=t0))
    # U4: the stored table against itself and against E54's stored rows
    t0 = time.time()
    d = _load("results", "E66_custody.json")
    e54 = _load("results", "E54_dtn.json")
    c, ld = d["counts"], d["load"]
    by = c["messages_receipt"]["mean"] * 103 + c["messages_pod"]["mean"] * 167
    rows.append(R("U4", "bytes a month from the counts", "The stored bytes of custody messages a seed against the "
                  "stored counts of messages times their sizes", by, ld["bytes_item_messages"]["mean"], 1e-9, "B",
                  f"results/E66_custody.json: {c['messages_receipt']['mean']:.2f} receipts of 103 B and "
                  f"{c['messages_pod']['mean']:.2f} proofs of 167 B a seed, {len(d['seeds'])} seeds", src,
                  "identity; 1e-9 relative", both, mode="rel", technique="recomputation", t0=t0))
    diff, n = [], 0
    for cell in d["cells"]:
        row = next(r for r in e54["rows"] if r["protocol"] == cell["transport"] and r["loss"] == cell["loss"])
        got = cell["e54_same_cell"]["task_state"]["delay_mean_s"]["mean"]
        n += 1
        if round(got, 3) != row["task_state_delay_mean_s"]:
            diff.append(f"{cell['transport']}@{cell['loss']}")
        s = cell["site"]["all"]
        if abs(s["share_delivered"]["mean"] + s["share_lost"]["mean"] + s["share_censored"]["mean"] - 1.0) > 1e-9:
            diff.append(f"shares {cell['transport']}@{cell['loss']}")
    ok_pins = d["pins"]["pin1_seeds_equal_to_e54_stored_cells"] == d["pins"]["pin2_seeds_passed"] == len(d["seeds"]) == 30
    rows.append(R("U4", "E54's record beside it is E54's", "The delay of E54's task-state report that the table prints "
                  "beside the proof of delivery against E54's own results file, and the shares of each cell",
                  0.0, float(len(diff) + int(not ok_pins) + int(n != 9)), 0.0, "entries differing",
                  f"{n} cells of transport and loss: results/E66_custody.json against results/E54_dtn.json (three "
                  "decimals), delivered + lost + censored = 1 in each cell, both pins passed on all 30 seeds"
                  + (f"; differing: {diff[:5]}" if diff else ""), src, f"{reg} items 4 and 5; exact", both,
                  technique="recomputation", t0=t0))
    return rows


def check_l() -> List[Dict]:
    """E70 (PREREG7 section 25), the load at which dispatch starts to matter: MB-3 with its landings a year
    multiplied, a description with a forecast; rows of P1 and P3."""
    _tools("moonbase", "atc")
    import pandas as pd
    import run_e63 as M3
    import run_e70 as E7
    rows, src, reg = [], "tools/moonbase/run_e70.py", f"{PRE} section 25"
    both = ("P1", "P3")
    # L1: rung 1 is E63's run, and the multiplier multiplies the landings
    t0 = time.time()
    s63 = M3.load_runs("E63")
    bad, n = [], 0
    for rule in ("marketplace", "random"):
        for seed in (1, 2):
            row = E7.run_one(1, rule, "base", seed)
            b = s63[(s63["pack"] == "MB-3") & (s63["rule"] == rule) & (s63["seed"] == seed)].iloc[0]
            for k in ("urgent_delay_cens_h", "delivered_kg", "km_total", "utilisation", "jobs"):
                n += 1
                if row[k] != float(b[k]):
                    bad.append(f"{rule} s{seed} {k}")
    rows.append(R("L1", "the first rung is E63's run", "The load ladder at one times NASA's landings gives the stored "
                  "rows of E63 for the third phase", 0.0, float(len(bad)), 0.0, "values differing",
                  f"the marketplace and random allocation, seeds 1 and 2, five values each ({n} values), exact; the "
                  "runner holds all 30 seeds of all five rules to E63 and E63b in the same way (its pin)"
                  + (f"; differing: {bad[:5]}" if bad else ""), src, f"{reg} item 10 (the pin); exact", both,
                  technique="recomputation", t0=t0))
    t0 = time.time()
    from .engine import Simulation
    want, got = {}, {}
    for m in (1, 4):
        sim = Simulation(E7.scenario(m), E7.mechanism("random"), seed=3)
        sim._schedule_demand()
        got[m] = len(sim.landing_schedule)
        want[m] = 7 * m
    rows.append(R("L1", "landings a year times the multiplier", "The scenario at four times the load schedules four "
                  "times the landings of each lander class", 0.0, float(sum(abs(got[m] - want[m]) for m in got)), 0.0,
                  "landings", f"scheduled landings {got} against 7 x m {want} (two medium, two heavy and three crew "
                  "landers a year in the pack); the cargo of a landing is unchanged", src, f"{reg} item 2; exact count",
                  both, t0=t0))
    # L2: the stored table against the stored rows
    t0 = time.time()
    d = _load("results", "E70_load_ladder.json")
    runs = pd.read_csv(os.path.join(ROOT, "results", "E70_runs.csv"))
    ut = {(c["m"], c["rule"], c["arm"]): c for c in d["cells"]}
    gap = max(abs(runs[runs["cell"] == E7.key(m, r, a)]["utilisation"].mean() - c["utilisation"]["mean"])
              for (m, r, a), c in ut.items())
    rows.append(R("L2", "utilisation from the rows", "The stored mean utilisation of each cell against the mean of its "
                  "30 stored runs", 0.0, float(gap), 1e-12, "1", f"{len(ut)} cells, results/E70_load_ladder.json "
                  "against results/E70_runs.csv", src, "identity; 1e-12", both, technique="recomputation", t0=t0))
    a = runs[runs["cell"] == E7.key(128, "marketplace")].set_index("seed")["urgent_delay_cens_h"]
    b = runs[runs["cell"] == E7.key(128, "random")].set_index("seed")["urgent_delay_cens_h"]
    p = d["pairs_marketplace_minus"]["random"]["128"]["urgent_delay_cens_h"]
    rows.append(R("L2", "the difference at the crossover from the rows", "The stored mean of the marketplace minus random "
                  "allocation at 128 times the load against the 30 paired seeds", float((a - b.loc[a.index]).mean()),
                  p["diff"], 1e-12, "h", f"urgent delay, censored; {len(a)} seeds; stored interval {p['lo']:.2f} to "
                  f"{p['hi']:.2f} h", src, "identity; 1e-12", both, technique="recomputation", t0=t0))
    # L3: the marks and the reading by the registered rules, from the stored values
    t0 = time.time()
    wrong = 0
    for (m, r, arm), c in ut.items():
        k = c["mark"]
        h21 = k["backlog_slope_kg_day"]["lo"] > 0
        share = k["backlog_slope_kg_day"]["mean"] / k["surface_kg_day"]
        wrong += int(h21 != k["h21_rule_fails"]) + int((h21 and share >= 0.01) != k["cannot_keep_up"])
    rows.append(R("L3", "the saturation marks", "Each cell's mark recomputed from its stored backlog slope interval and "
                  "the cargo landed a day: the interval wholly above zero and the slope at least 1 % of the rate",
                  0.0, float(wrong), 0.0, "marks differing", f"{len(ut)} cells, two flags each", src,
                  f"{reg} item 6; exact", both, technique="recomputation", t0=t0))
    rd = d["reading"]
    read = [int(m) for m in rd["rungs_read"]]
    hi = {int(m): v["hi"] for m, v in rd["difference_h_by_rung"].items()}
    cross = next((m for m in read if all(hi[k] < 0 for k in read if k >= m)), None)
    marked = [m for m in d["rungs"] if all(ut[(m, r, "base")]["mark"]["cannot_keep_up"] for r in E7.READ_RULES)]
    rd_ok = (cross == rd["crossover_m"]) and (read == [m for m in d["rungs"] if m not in marked]
                                              and all(not ut[(m, r, "base")]["mark"]["cannot_keep_up"]
                                                      for m in read for r in E7.READ_RULES))
    rows.append(R("L3", "the crossover by the registered rule", "The smallest rung read from which every rung read has "
                  "the marketplace ahead with an interval excluding zero, recomputed from the stored differences",
                  float(cross if cross is not None else -1), float(rd["crossover_m"] if rd["crossover_m"] else -1)
                  + (0.0 if rd_ok else 0.5), 0.0, "multiplier",
                  f"rungs read {read}; the ladder stops above m = {min(marked) if marked else 'none'}, where both "
                  "rules of the reading are marked", src, f"{reg} items 3 and 7; exact", both,
                  technique="recomputation", t0=t0))
    # L4: below saturation the work grows with the load
    t0 = time.time()
    u1 = ut[(1, "marketplace", "base")]["utilisation"]["mean"]
    u64 = ut[(64, "marketplace", "base")]["utilisation"]["mean"]
    rows.append(R("L4", "utilisation in proportion to the load", "Below saturation the marketplace's utilisation at "
                  "64 times the landings is 64 times that at one", 64.0, u64 / u1, 0.10, "ratio",
                  f"{u1:.5f} at m = 1 and {u64:.5f} at m = 64: the cargo of a landing is the same, so the work a "
                  "landing makes is the same; the interval of the first is wide (13 urgent items a seed)", src,
                  "the cargo a landing makes is fixed (item 2); 10 % relative", both, mode="rel", t0=t0))
    return rows


def run_phase7_checks() -> List[Dict]:
    return (check_j() + check_d() + check_s() + check_t() + check_c() + check_m() + check_n() + check_r()
            + check_u() + check_l())


if __name__ == "__main__":
    import faulthandler
    faulthandler.dump_traceback_later(600, exit=True)
    t = time.time()
    rows = run_phase7_checks()
    p = write_json(rows, OUT)
    for r in rows:
        print(("PASS" if r["passed"] else "FAIL"), r["id"], r["sub"], f"ref={r['reference']:.6g} sim={r['simulated']:.6g}")
    print(os.path.relpath(p, ROOT), f"{len(rows)} rows, {time.time() - t:.0f} s")
