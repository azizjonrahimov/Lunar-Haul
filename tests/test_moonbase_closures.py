"""B-127: E62, landing and lift-off closures (tools/moonbase/closures.py, run_e62.py).

The terrain rule lives only in the tool's class, which overrides engine methods; the first test pins that class to
the engine: with the radius rule and no lift-off windows it gives the engine's own summary, value for value."""
import json
import math
import os
import sys
import warnings

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools", "moonbase"))

import closures as C  # noqa: E402
import run_e62 as E  # noqa: E402

RESULT = os.path.join(ROOT, "results", "E62_closures.json")
HAVE_PLACES = os.path.isfile(E.PLACES)
EMPTY = {"format": C.PLACES_FORMAT, "place_ids": [], "place_xy_m": [], "legs": {}, "pads": {}, "sample_spacing_m": 100.0,
         "critical_height_m": {}}


def _cell(key):
    return next(c for c in E.cells() if c["key"] == key)


def _run(sim):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return sim.run()


def _same(a, b):
    return a == b or (isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b))


@pytest.mark.parametrize("pack,seed", [("MB-1", 1), ("MB-2", 2), ("MB-3", 3)])
def test_the_radius_rule_without_liftoffs_is_the_engine_value_for_value(pack, seed):
    import rules as R
    from lunarsim import Simulation
    sc = E.scenario(_cell(f"{pack};rule=radius;R=1000;T=x1;no_liftoffs"))
    assert sc.plume["standdown_h"] == E.closing_h() and sc.plume["keepout_km"] == 1.0
    ref = _run(Simulation(sc, R.RULES["marketplace"], seed=seed))
    sim = C.ClosureSim(sc, R.RULES["marketplace"], rule="radius", places=C.Places(EMPTY), ascents=False, seed=seed)
    got = _run(sim)
    assert list(got) == list(ref) and len(ref) > 50
    assert [k for k in ref if not _same(ref[k], got[k])] == []
    assert sim.ascent_times == [] and len(sim.plume.windows) == len(sim.landing_schedule)


def test_a_crewed_lander_lifts_off_after_the_stay_and_closes_its_pad_again():
    import rules as R
    cell = _cell("MB-1;rule=radius;R=1000;T=x1")
    assert E.stay_h() == 24.0 * 6.5                                          # the midpoint of NASA's 6 to 7 days
    sim = C.ClosureSim(E.scenario(cell), R.RULES["marketplace"], rule="radius", places=C.Places(EMPTY), ascents=True,
                       stay_h=E.stay_h(), seed=1)
    H, T = sim.sc.horizon_h, sim.plume.T
    crew = [(t, pad) for t, lt, pad in sim.landing_schedule if lt.name == "CREW" and t + E.stay_h() < H]
    assert crew and sim.ascent_times == [(t + E.stay_h(), pad) for t, pad in crew]
    assert len(sim.plume.windows) == len(sim.landing_schedule) + len(crew)
    for t, pad in sim.ascent_times:
        assert (t - T, t + T, pad) in sim.plume.windows and sim.pad_blocked(pad, t)
    _run(sim)
    kinds = [w[3] for w in C.windows_of(sim)]
    assert kinds.count("liftoff") == len(crew) and kinds.count("landing") == sum(1 for t, _, _ in sim.landing_schedule if t - T < H)
    with pytest.raises(ValueError):
        C.ClosureSim(E.scenario(cell), R.RULES["marketplace"], rule="radius", places=C.Places(EMPTY), ascents=True)


# ------------------------------------------------------------------------------------------- a hand-built road
def _toy():
    """A road A - s:1 - s:2 - s:3 - B and a pad P: from P a 2 m vehicle has a direct path at s:2 (critical height 1 m),
    s:3 (unknown counts as closed) and B; not at A (no path at any height), s:1 (only above 5 m) or F (not assessed)."""
    ids = ["A", "s:1", "s:2", "s:3", "B", "P", "F"]
    doc = {"format": C.PLACES_FORMAT, "place_ids": ids, "sample_spacing_m": 100.0, "pads": {"P": [400.0, 300.0]},
           "place_xy_m": [[0, 0], [100, 0], [200, 0], [300, 0], [400, 0], [400, 300], [9000, 0]],
           "legs": {"A->B": ["A", "s:1", "s:2", "s:3", "B"]},
           "critical_height_m": {"P": {"0-6": [None, 5.0, 1.0, "unknown", 0.0, 0.0, "far"]}}}
    sim = object.__new__(C.ClosureSim)
    sim.places, sim.band, sim.limit_m, sim._closed_for, sim._wins = C.Places(doc), "0-6", None, {}, []
    return sim


def test_a_place_is_closed_iff_the_asset_reaches_the_critical_height_or_the_height_is_unknown():
    sim = _toy()
    P = sim.places
    assert P.closed_set("P") == {"s:2", "s:3", "B", "P"} == sim.closed_for("P")
    assert P.closed_set("P", height_m=6.0) == {"s:1", "s:2", "s:3", "B", "P"}             # a taller asset: s:1 too
    assert P.within("P", 350.0) == {"B", "s:3", "P"} and P.road_km(P.closed_set("P")) == pytest.approx(0.2)
    sim.limit_m, sim._closed_for = 350.0, {}
    assert sim.closed_for("P") == {"s:3", "B", "P"}                                       # the rule cut at a radius
    assert P.leg("A", "B")[1:4] == ["s:1", "s:2", "s:3"] and P.leg("B", "A") == ["B", "A"]  # no such leg: the two ends
    with pytest.raises(ValueError):
        C.Places({"format": "something else"})


def test_a_drive_is_laid_on_the_legs_samples_in_route_order():
    sim = _toy()
    tl = sim.timeline([["A", "B", 0.0, 4.0, 0.0], ["B", "B", 4.0, 5.0, 0.0]])
    assert [(p, a, b) for p, a, b, _ in tl] == [("A", 0.0, 0.5), ("s:1", 0.5, 1.5), ("s:2", 1.5, 2.5), ("s:3", 2.5, 3.5),
                                                ("B", 3.5, 4.0), ("B", 4.0, 5.0)]
    gap = sim.timeline([["A", "A", 0.0, 1.0, 0.0], ["A", "A", 3.0, 4.0, 0.0]])
    assert [(p, a, b) for p, a, b, _ in gap] == [("A", 0.0, 3.0), ("A", 3.0, 4.0)]        # it stays where it was


def test_a_job_waits_at_the_last_open_place_until_the_window_ends():
    sim = _toy()
    tl = sim.timeline([["A", "B", 0.0, 4.0, 0.0], ["B", "B", 4.0, 5.0, 0.0]])
    closed = sim.closed_for("P")
    sim._wins = [(2.0, 3.0, "P", 0.0, closed)]                               # the window meets the drive at s:2
    new, waits = sim._avoid(tl)
    assert waits == [("s:1", 1.5, 3.0, "P")]
    assert [(p, a, b) for p, a, b, _ in new] == [("A", 0.0, 0.5), ("s:1", 0.5, 3.0), ("s:2", 3.0, 4.0), ("s:3", 4.0, 5.0),
                                                 ("B", 5.0, 5.5), ("B", 5.5, 6.5)]
    assert not any(a < 3.0 - 1e-9 and b > 2.0 + 1e-9 for p, a, b, _ in new if p in closed)
    sim._wins = [(9.0, 10.0, "P", 0.0, closed)]                              # a window after the job: nothing moves
    assert sim._avoid(tl) == (tl, [])
    # the job may not end at a closed site once the vehicles there have been sent away (the lead before the window)
    sim._wins = [(5.2, 6.0, "P", 2.0, closed)]
    new, waits = sim._avoid(tl)
    assert waits == [("s:1", 1.5, 6.0, "P")] and new[-1][:3] == ["B", 8.5, 9.5]
    sim._wins = [(5.2, 6.0, "P", 0.1, closed)]                               # with a short lead it ends in time
    assert sim._avoid(tl)[1] == []


def test_a_plan_that_can_only_wait_at_a_closed_place_is_left_unresolved():
    sim = _toy()
    closed = sim.closed_for("P")
    sim._wins = [(1.5, 2.5, "P", 0.0, closed)]
    tl = [["B", 0.0, 1.0, 0], ["s:3", 1.0, 2.0, 0], ["A", 2.0, 3.0, 0]]      # it starts at a closed site
    new, waits = sim._avoid(tl)
    assert waits == [("B", 1.0, 2.5, "P")]
    assert sim._conflict(new[0][0], new[0][1], new[0][2], False) is not None  # so ClosureSim does not start the job


# ------------------------------------------------------------------------------------------ the places file
@pytest.mark.skipif(not HAVE_PLACES, reason="data/moonbase/closure_places-v1.json is not built")
def test_the_places_file_agrees_with_e60_and_with_the_world():
    P = E.places()
    d = P.doc
    assert d["parameters"]["touchdown_points"] == 127 and d["parameters"]["range_limit_m"] == 3000.0
    chk = d["check_against_E60"]
    assert chk["compared"] >= 10 and chk["different"] == []
    assert set(P.pads) == {"PAD_A", "PAD_B"} and len(P.road) == len(P.ids) - len(d["sites"]) - len(P.pads)
    for key, leg in P.legs.items():
        a, b = key.split("->")
        assert leg[0] == a and leg[-1] == b and all(p.startswith("s:") for p in leg[1:-1])
        steps = [math.dist(P.xy[x], P.xy[y]) for x, y in zip(leg, leg[1:])]
        assert max(steps) < 160.0                                            # samples every 100 m along the route
    for pad in P.pads:
        col = d["critical_height_m"][pad][C.BAND]
        px, py = P.pads[pad]
        for p, c in zip(P.ids, col):
            assert (c == "far") == (math.hypot(P.xy[p][0] - px, P.xy[p][1] - py) > 3000.0)
        assert P.closed_set(pad, "0-3") <= P.closed_set(pad, "0-6") <= P.closed_set(pad, "0-12")
    # what PREREG7 section 17 said in advance: from PAD_A every place within the range limit has a direct path
    assert len(P.closed_set("PAD_A")) == sum(1 for c in d["critical_height_m"]["PAD_A"][C.BAND] if c != "far")
    assert P.road_km(P.closed_set("PAD_A")) > P.road_km(P.within("PAD_A", 1000.0))


@pytest.mark.skipif(not HAVE_PLACES, reason="data/moonbase/closure_places-v1.json is not built")
@pytest.mark.parametrize("pack,seed", [("MB-1", 1), ("MB-2", 4), ("MB-3", 2)])
def test_under_the_terrain_rule_no_vehicle_drives_or_waits_free_on_closed_road_in_a_window(pack, seed):
    out = {}
    for rule in ("terrain;band=0-6", "radius;R=1000"):
        sim, _ = E.simulate(_cell(f"{pack};rule={rule};T=x1"), seed)
        out[rule[:6]] = (sim, C.measure(sim))
    sim, m = out["terrai"]
    assert m["direct_path_steps_driving"] == 0 == m["direct_path_steps_on_road"] and m["plan_mismatches"] == 0
    assert m["direct_path_steps"] == sum(m["direct_path_steps_" + k] for k in (
        "driving", "stood_in_the_dark", "stood_at_work", "stood_held", "stood_free"))
    closed = {pad: sim.closed_for(pad) for pad in sim.places.pads}
    wins = C.windows_of(sim)
    for rec in sim.trace:                                                    # every committed move, sample by sample
        for vid, tl in rec["timelines"].items():
            for i, (p, a, b, _) in enumerate(tl):
                if p in sim.places.road:
                    assert not any(a < w1 - 1e-6 and b > w0 + 1e-6 and p in closed[pad] for w0, w1, pad, _ in wins), (rec["kind"], p)
    for vid, p, a, b, pad in sim.road_waits:                                 # a wait is at a place open for that pad
        assert p not in closed[pad] and b > a
    for t, pad, vid, site, why in sim.evac_log:
        assert why in ("left", "busy", "dark", "too late or refused") and site in closed[pad]
    # the same seed under the radius rule: the same windows, less road closed, and vehicles on closed road
    rsim, r = out["radius"]
    assert C.windows_of(rsim) == wins and r["windows"] == m["windows"] and r["liftoffs"] == m["liftoffs"] > 0
    assert r["road_km_h_closed"] < m["road_km_h_closed"] and r["direct_path_steps"] > m["direct_path_steps"]
    assert r["road_wait_h"] == 0 and r["refused_jobs"] == 0 and rsim.evac_log == []


# ------------------------------------------------------------------------------------------ the results file
@pytest.mark.skipif(not (os.path.isfile(RESULT) and HAVE_PLACES), reason="results/E62_closures.json is not built")
def test_the_results_file_says_what_its_rows_say():
    import run_e63 as E3
    with open(RESULT, encoding="utf-8") as f:
        d = json.load(f)
    df = d["definitions"]
    assert d["complete"] and "section 17" in df["registered_in"] and "only in the tool's class" in df["where_the_rule_lives"]
    assert "value for value" in df["pinned_by"]
    assert df["values"]["closing_h"] == E.closing_h() == 0.75 and df["values"]["seeds"] == 30 and df["values"]["stay_h"] == 156.0
    cells = {c["key"]: c for c in d["cells"]}
    assert set(cells) == {c["key"] for c in E.cells()} and all(c["n"] == 30 and c["plan_mismatches"] == 0 for c in cells.values())
    h = d["hypotheses"]["H19"]
    a, b, c = h["a"], h["b"], h["c"]
    assert a["supported"] == (-0.05 < a["ratio_ci90"][0] and a["ratio_ci90"][1] < 0.05)
    assert b["supported"] == (b["ci95"][1] < 0) and b["diff_km_h"] == pytest.approx(b["terrain_km_h"] - b["radius_km_h"])
    assert c["supported"] == (c["seeds_with_steps_terrain"] == 0 and c["seeds_with_steps_radius"] == 0)
    assert h["registered_rule_gives"] == ("supported" if a["supported"] and b["supported"] and c["supported"] else "not supported")
    ter, rad = cells["MB-1;rule=terrain;band=0-6;T=x1"], cells["MB-1;rule=radius;R=1000;T=x1"]
    assert b["terrain_km_h"] == pytest.approx(ter["road_km_h_closed"]["mean"]) and c["mean_steps_radius"] == pytest.approx(rad["direct_path_steps"]["mean"])
    assert c["seeds_with_steps_terrain"] == ter["seeds_with_a_direct_path_step"]
    # as PREREG7 section 17 said in advance, the terrain rule closes more road than the 1,000 m radius at this site
    assert not b["supported"] and b["ci95"][0] > 0
    # under the terrain rule no vehicle drives on closed road in a window, in any pack or closing time
    for k, cl in cells.items():
        if cl["rule"] == "terrain" and cl["band"] == "0-6" and not cl["limit_m"]:
            assert cl["direct_path_steps_driving"]["mean"] == 0.0, k
        assert cl["road_km_h_closed"]["mean"] > 0 and (cl["liftoffs"]["mean"] > 0) == cl["ascents"]
    # road-hours closed grow with the closing time, one for one
    for pack in E.PACKS:
        x = [cells[f"{pack};rule=terrain;band=0-6;T=x{m:g}"]["road_km_h_closed"]["mean"] for m in E.WINDOW_MULT]
        assert x[1] == pytest.approx(2 * x[0], rel=1e-9) and x[2] == pytest.approx(4 * x[0], rel=1e-9)
    # one stored row is what the code gives now
    rows = E3.load_runs("E62")
    key = "MB-2;rule=terrain;band=0-6;T=x1"
    row = rows[(rows["cell"] == key) & (rows["seed"] == 3)].iloc[0]
    got = E.run_one(_cell(key), 3)
    for m in ("urgent_delay_cens_h", "delivered_kg", "km_total", "road_km_h_closed", "sheltering_vehicle_h",
              "direct_path_steps", "direct_path_vehicle_h", "windows", "evacuations"):
        assert got[m] == pytest.approx(row[m], rel=1e-12, abs=1e-12), m


# ------------------------------------------------------------------------------------------------ B-139: the second count
def test_e60s_state_of_a_site_is_read_as_the_places_file_reads_a_place():
    e60 = {"baseline": {"PAD_A": {"fixed_sites": {
        "S_PATH": {"critical_height_m": {"0-6": 0.0}, "beyond_range_limit": True},
        "S_EDGE": {"critical_height_m": {"0-6": 2.0}}, "S_ABOVE": {"critical_height_m": {"0-6": 2.001}},
        "S_NEVER": {"critical_height_m": {"0-6": None}}, "S_UNKNOWN": {"critical_height_m": {"0-6": "unknown"}},
        "S_OTHER_BAND": {"critical_height_m": {"0-3": 0.0}}}}}}
    assert C.sites_by_e60(e60) == {"PAD_A": {"S_PATH": True, "S_EDGE": True, "S_ABOVE": False, "S_NEVER": False,
                                             "S_UNKNOWN": True}}


def test_the_second_count_adds_only_the_sites_e60_judges_otherwise():
    import rules as R
    cell = _cell("MB-1;rule=terrain;band=0-6;T=x1")
    sim = C.ClosureSim(E.scenario(cell), R.RULES["marketplace"], rule="terrain", places=E.places(), ascents=True,
                       stay_h=E.stay_h(), seed=1)
    _run(sim)
    P = E.places()
    first = C.measure(sim)
    assert C.S2 not in first                                               # without E60's states: the registered count only
    # E60's states as the places file has them (every site within the range limit): nothing is added
    as_file = {pad: {s: P.closed(pad, s) for s in d} for pad, d in E.sites_e60().items()}
    same = C.measure(sim, as_file)
    assert same[C.S2] == first["direct_path_steps"] and same[C.S2 + "_added"] == 0 == same[C.S2 + "_removed"]
    assert all(same[f"{C.S2}_{k}"] == first[f"direct_path_steps_{k}"]
               for k in ("driving", "stood_in_the_dark", "stood_at_work", "stood_held", "stood_free"))
    assert same["direct_path_vehicle_h_sites_by_E60"] == first["direct_path_vehicle_h"]
    # E60's own states: the shelter of PAD_A (beyond the range limit) has a direct path, and its vehicles are counted
    assert sim.plume.shelter("PAD_A") == "PSR" and not P.closed("PAD_A", "PSR") and E.sites_e60()["PAD_A"]["PSR"]
    got = C.measure(sim, E.sites_e60())
    assert {k: v for k, v in got.items() if "sites_by_E60" not in k} == first      # the registered counters stay
    assert got[C.S2] == first["direct_path_steps"] + got[C.S2 + "_added"] and got[C.S2 + "_removed"] == 0
    assert got[C.S2 + "_added"] >= got[C.S2 + "_added_at_the_shelter"] >= got[C.S2 + "_added_sent_there_by_the_rule"] > 0
    assert got[C.S2 + "_driving"] == 0
    assert sum(got[f"{C.S2}_{k}"] for k in ("driving", "stood_in_the_dark", "stood_at_work", "stood_held", "stood_free")) == got[C.S2]
    # the vehicles counted as sent are in the rule's own evacuation record
    assert got[C.S2 + "_added_sent_there_by_the_rule"] <= sum(1 for e in sim.evac_log if e[4] == "left")


@pytest.mark.skipif(not os.path.isfile(E.OUT), reason="results/E62_closures.json is not built")
def test_the_second_count_in_the_results_file_is_a_description_beside_the_registered_one():
    with open(E.OUT, encoding="utf-8") as f:
        d = json.load(f)
    s = d[C.S2]
    assert "section 19" in s["registered_in"] and "decides no hypothesis" in s["plain"] and s["what"] == C.SECOND_COUNT
    assert s["state_of_the_fixed_sites_by_E60"]["PAD_A"]["no_direct_path"] == []
    cells = {c["key"]: c for c in d["cells"]}
    assert len(s["cells"]) == len(cells) == 48 and len([p for p in s["pairs"] if not p.get("description")]) == 27
    for c in s["cells"]:
        reg = cells[c["key"]]["direct_path_steps"]["mean"]
        assert c["registered_count_mean"] == pytest.approx(reg, rel=1e-12)
        assert c["steps"]["mean"] == pytest.approx(reg + c["added"]["mean"], rel=1e-9) and c["removed_mean"] == 0.0
        assert sum(c["by_what_the_vehicle_was_doing"].values()) == pytest.approx(c["steps"]["mean"], rel=1e-9)
        assert c["added"]["mean"] >= c["added_at_the_shelter"]["mean"] >= c["added_sent_there_by_the_rule_mean"]
        if c["rule"] == "terrain" and c["registered"]:      # the 0-3 band and the 1,000 m cut close less road than the count reads
            assert c["by_what_the_vehicle_was_doing"]["driving"] == 0.0
    m = s["MB-1_terrain_against_radius_1000m"]
    h = d["hypotheses"]["H19"]
    assert m["registered_count"] == {"terrain": h["c"]["mean_steps_terrain"], "radius": h["c"]["mean_steps_radius"]}
    assert m["terrain"] > m["registered_count"]["terrain"] and m["radius"] == m["registered_count"]["radius"]
    assert m["ci95"][1] < 0 and f"{m['terrain']:.1f}" in s["plain"] and f"{m['radius']:.1f}" in s["plain"]
    # engine revision 8 (E78): clause (a) no longer holds (on revision 7 it did; results/rev7/E62_closures.json)
    assert h["registered_rule_gives"] == "not supported" and h["clauses_supported"] == []
