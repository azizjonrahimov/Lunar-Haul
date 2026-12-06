"""B-126: E61, pad siting (tools/moonbase/run_e61.py): routes, the berm scan, the tables' helpers, the results file."""
import json
import math
import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools", "moonbase"))

import run_e61 as E  # noqa: E402
import run_e63 as E3  # noqa: E402
from lunarsim.atc import ejecta as EJ  # noqa: E402

RESULT = os.path.join(ROOT, "results", "E61_pad_siting.json")


def test_needed_height_is_the_lowest_berm_from_which_the_asset_stays_without_a_path():
    hs = [0.0, 1.0, 2.0, 3.0, 4.0]
    inf = math.inf
    assert E.needed_height(hs, np.array([0.0, 0.0, 5.0, inf, inf]), 2.0) == 2.0      # critical height 5 > 2 from 2 m on
    assert E.needed_height(hs, np.array([0.0, 0.0, 5.0, inf, inf]), 6.0) == 3.0      # a 6 m asset needs one step more
    assert E.needed_height(hs, np.array([inf, inf, inf, inf, inf]), 6.0) == 0.0      # no path without a berm
    assert E.needed_height(hs, np.array([0.0, 9.0, 0.0, 9.0, 9.0]), 2.0) == 3.0      # a gap counts: the last failure rules
    assert E.needed_height(hs, np.array([0.0, 0.0, 0.0, 0.0, 1.0]), 2.0) is None     # the highest berm tried is not enough
    assert E.needed_height(hs, np.array([0.0, 9.0, 9.0, 9.0, np.nan]), 2.0) is None  # unknown is not "no path"


def test_no_path_reads_a_critical_height_as_e60_does():
    assert E.no_path(None, 6.0) is True and E.no_path(45.7, 6.0) is True
    assert E.no_path(6.0, 6.0) is False and E.no_path(0.0, 2.0) is False
    assert E.no_path("unknown", 6.0) is None


def test_pareto_front_keeps_the_points_nothing_beats_on_both():
    pts = [{"id": k, "d": d, "x": x} for k, d, x in (("a", 100, 0.3), ("b", 150, 0.3), ("c", 200, 0.1), ("d", 250, 0.2),
                                                       ("e", 900, 0.0), ("f", 950, 0.0), ("g", 100, 0.4))]
    assert [p["id"] for p in E.pareto(pts, "d", "x")] == ["a", "c", "e"]


def test_the_berm_stands_only_on_its_ring():
    flat = EJ.FuncTerrain(lambda x, y: 0.0 * x + 100.0, (4000.0, 4000.0))
    b = E.BermTerrain(flat, (2000.0, 2000.0), 58.0, 5.0, 7.0)
    r = np.array([0.0, 57.9, 58.0, 60.0, 63.0, 63.1, 500.0])
    assert list(b.height(2000.0 + r, np.full_like(r, 2000.0))) == [100.0, 100.0, 107.0, 107.0, 107.0, 100.0, 100.0]
    assert b.size_m == flat.size_m


def test_on_flat_ground_the_scan_gives_the_height_the_grazing_path_needs(monkeypatch):
    """A landing at the pad centre on flat ground: the wall is met at the first 5 m station from the eroded rim, so a
    path at the top of a band clears it unless it is 5 tan(band) + the 0.5 m terrain error high; the scan steps by
    0.25 m, so it reports that height rounded up to the next step."""
    flat = EJ.FuncTerrain(lambda x, y: 0.0 * x, (4000.0, 4000.0))
    pad = (2000.0, 2000.0)
    monkeypatch.setattr(E, "_T", {"t": flat, "base": (2500.0, 2000.0), "sites": {"S": (2500.0, 2000.0)}, "pads": {}})
    part = E.berm_scan(pad, 0.0, 0.0, 1e12)
    assert part["done"] and part["face_m"] == 8.0 and part["heights"][0] == 0.0
    H = np.array([[[np.inf if x is None else x for x in row] for row in h] for h in part["hcrit"]])
    assert np.all(H[0] == 0.0)                                              # no berm: the ground at S is struck
    for bi, band in enumerate(part["bands"]):
        top = float(band.split("-")[1])
        want = math.ceil((5.0 * math.tan(math.radians(top)) + 0.5) / 0.25) * 0.25
        got = E.needed_height(part["heights"], H[:, bi, 0], 2.0)
        assert got == pytest.approx(want), (band, got, want)
        assert np.all(np.diff(np.nan_to_num(H[:, bi, 0], posinf=1e9)) >= 0)      # a higher berm never opens a path


def test_route_distance_is_the_planners_and_not_shorter_than_the_straight_line():
    T = E.terrain()
    pad = T["pads"]["1"]["PAD_A"]
    r = E.route_m(pad, T["base"], "night")
    straight = math.hypot(pad[0] - T["base"][0], pad[1] - T["base"][1])
    with open(os.path.join(ROOT, "data", "driving", "driving-v1.json"), encoding="utf-8") as f:
        table = json.load(f)["legs"]["PAD_A@1->BASE"]["route"]["night"]["length_m"]
    assert r == pytest.approx(table, abs=0.1) and straight <= r <= 1.2 * straight
    s = E.route_summary({"0": 10.0, "night": 14.0})
    assert s["mean_m"] == 12.0 and s["min_m"] == 10.0 and s["max_m"] == 14.0
    assert E.route_summary({"0": 10.0, "night": None})["mean_m"] is None           # no route under one lighting: no mean


def test_landers_that_stay_are_all_but_the_crewed_ones():
    lc = E.lander_counts()
    assert set(lc) == {"MB-1", "MB-2", "MB-3"} and all(0 < v["stay"] < v["landings"] for v in lc.values())
    assert lc["MB-2"] == {"landings": 7, "stay": 4}


@pytest.mark.skipif(not os.path.isfile(RESULT), reason="results/E61_pad_siting.json is not built")
def test_the_results_file_says_what_its_rows_say():
    with open(RESULT, encoding="utf-8") as f:
        d = json.load(f)
    assert d["complete"] and d["checks"]["routes"]["equal_within_0.1_m"] and d["checks"]["berm_scans_monotone"]
    rows = d["candidates"]["rows"]
    assert len(rows) == 296 == d["candidates"]["with_route"]
    assert all(r["route_min_m"] <= r["route_m"] <= r["route_max_m"] and r["route_min_m"] >= r["straight_m"] - 0.5 for r in rows)
    for key, band, want in (("every_site_6m", "0-3", "partly"), ("every_site_own_height", "0-3", "partly")):
        near = [r["id"] for r in rows if r["route_m"] <= 1000.0 and r["state"][band][key]]
        near6 = [r["id"] for r in rows if r["route_m"] <= 1000.0 and r["state"]["0-6"][key]]
        assert near == ["C+03-08"] and near6 == []
    assert set(d["hypotheses"]["H17"]["registered_rule_gives"].values()) == {"partly"}
    assert d["hypotheses"]["H18"]["registered_rule_gives"] == "not testable"
    # the front: route rises, exposure falls, and no candidate beats a front point on both
    for band, front in d["pareto_front_route_against_exposure_index_6m"].items():
        assert all(a["route_m"] < b["route_m"] and a["exposure_index"] > b["exposure_index"] for a, b in zip(front, front[1:]))
        for p in front:
            assert not any(r["route_m"] < p["route_m"] and r["exposure_index_max_6m"][band] <= p["exposure_index"] for r in rows)
    # a berm that is enough at a site for a tall asset is enough for a short one
    for sc in d["berm"]["scans"].values():
        for band in d["candidates"]["bands"]:
            for site, v in sc["need"][band].items():
                if isinstance(v, dict):
                    hs = [v["berm_m"][k] for k in ("2", "4", "6", "20", "30")]
                    assert all(a is not None and a <= b for a, b in zip(hs, hs[1:]))
    # the registered circle on the 1 km pads needs more than NASA's 6.1 m berm in the 0-6 band; a centre landing does not
    need = lambda k: d["berm"]["scans"][k]["need"]["0-6"]["every_site_own_height_berm_m"]  # noqa: E731
    assert min(need("1:PAD_A;circle=50"), need("1:PAD_B;circle=50")) > 6.1 > max(need("1:PAD_A;circle=0"), need("1:PAD_B;circle=0"))
    # the engine description: five pad sets, the 1 km cell is E63's, farther pads cost kilometres
    cells = {c["pads_km"]: c for c in d["engine_description"]["cells"]}
    assert list(cells) == list(E.STANDOFFS) and all(c["n"] == 30 for c in cells.values())
    assert d["engine_description"]["same_demand"]["seeds_where_the_landed_kg_differs_between_pad_sets"] == 0
    km = [cells[k]["km_total"]["mean"] for k in E.STANDOFFS]
    assert km == sorted(km)
    e63 = os.path.join(ROOT, "results", "E63_moon_base.json")
    if os.path.isfile(e63):
        with open(e63, encoding="utf-8") as f:
            c63 = next(c for c in json.load(f)["cells"] if c.get("pack") == "MB-2" and c.get("rule") == "marketplace")
        assert cells["1"]["urgent_delay_cens_h"]["mean"] == pytest.approx(c63["urgent_delay_cens_h"]["mean"], rel=1e-12)


def test_one_engine_run_on_the_1km_pads_is_e63s_run():
    import warnings

    import build_pack as B
    import rules as R
    from lunarsim import Simulation
    base = B.build(2)[0]
    assert str(base.pad_standoff_km) == E.BASELINE
    rows = {}
    for key in ("0.5", "1"):
        sim = Simulation(base.with_(pad_standoff_km=key), R.RULES["marketplace"], seed=3)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            rows[key] = (sim.run(), sim.metrics.landed_kg)
    ref = E3.run_one({"exp": "E63", "pack": "MB-2", "rule": "marketplace", "key": "MB-2;rule=marketplace"}, 3)
    assert rows["1"][0]["km_total"] == ref["km_total"] and rows["1"][0]["energy_kwh"] == ref["energy_kwh"]
    assert rows["0.5"][1] == rows["1"][1]                                   # the same cargo lands
    assert rows["0.5"][0]["km_total"] < rows["1"][0]["km_total"]            # and nearer pads mean fewer kilometres
