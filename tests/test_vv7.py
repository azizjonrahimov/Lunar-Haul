"""B-130, B-139: every Phase 7 verification row passes but the one the file itself names (the three long wall cases),
and the results file has the format the verification page reads."""
import json
import os

import pytest

from lunarsim import vv7

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results", "vv_phase7.json")


@pytest.fixture(scope="module")
def rows():
    return vv7.run_phase7_checks()


FAILS = [("J2", "wall, the cases beyond 2,000 m")]       # B-139: reported as it is, no tolerance moved


def test_all_phase7_rows_pass_but_the_long_wall_cases(rows):
    failed = [(r["id"], r["sub"]) for r in rows if not r["passed"]]
    assert failed == FAILS, [(r["id"], r["sub"], r["reference"], r["simulated"], r["basis"]) for r in rows if not r["passed"]]
    keys = [(r["id"], r["sub"]) for r in rows]
    assert len(keys) == len(set(keys))
    assert {r["id"][0] for r in rows} == set("JDSTCMNRUL")
    assert all(r["tolerance_source"].strip() and r["source"].strip() and r["basis"].strip() for r in rows)


def test_every_exact_row_has_a_row_that_shows_it_can_fail(rows):
    """The options-off rows and the source-coverage rows compare with zero: each group has a row where the same
    comparison is made to differ (an option switched on, a source removed) and does differ."""
    subs = {(r["id"], r["sub"]) for r in rows}
    assert ("D1", "lost-link option on changes the run") in subs and ("D2", "terrain rule on changes the run") in subs
    assert ("S3", "a missing source is caught") in subs
    by = {(r["id"], r["sub"]): r for r in rows}
    assert by[("J1", "plane, reach, worst of eight")]["simulated"] > 0.0      # a real gap, inside one station
    assert by[("J2", "wall, worst case")]["simulated"] > 0.0


def test_the_wall_rows_state_what_they_cover(rows):
    """B-139: the row that passes names its 30 cases and the limit, the three cases it leaves out have a row of their
    own with the same tolerance, and 'never beyond' covers all 33."""
    by = {(r["id"], r["sub"]): r for r in rows}
    near, far, never = (by[("J2", s)] for s in ("wall, worst case", "wall, the cases beyond 2,000 m", "wall, never beyond"))
    assert "the 30 cases" in near["name"] and "within 2,000 m" in near["name"] and "every band" not in near["name"]
    assert "30 of the 33 cases" in near["basis"] and "no reason fixed before the comparison" in near["basis"]
    assert near["passed"] and near["tolerance"] == far["tolerance"] == 5.0 and near["unit"] == far["unit"] == "m"
    assert "The 3 cases" in far["name"] and far["basis"].count("10 m wall at 200 m, 0 to 3 degrees") == 3
    assert not far["passed"] and 5.0 < far["simulated"] < 6.0 and round(far["simulated"], 2) == 5.49
    assert "In none of the 33 cases" in never["name"] and never["simulated"] == 0.0 and never["passed"]
    e60 = os.path.join(ROOT, "results", "E60_ejecta_shadow.json")
    if os.path.isfile(e60):                          # the same three cases in E60's own check, to the stored 2 decimals
        with open(e60, encoding="utf-8") as f:
            w = json.load(f)["checks"]["wall"]
        assert w["rays_largest_difference_m"] == round(far["simulated"], 2) and w["rays_pass_one_station"] is False
        long_rows = [r for r in w["rays"] if r.get("envelope_edge_m", 0.0) > 2000.0 and r["asset_m"] <= 4.0
                     and (r["wall_height_m"], r["wall_distance_m"]) in ((10.0, 200.0), (30.0, 500.0), (5.0, 300.0))]
        assert [r["difference_m"] for r in long_rows] == [3.2, 4.7, 5.49]
        assert all(f"{r['difference_m']:.2f} m" in far["basis"] for r in long_rows)


def test_the_pack_counter_counts_what_is_missing():
    mb = {"sources": {"A": {}}, "landers": {"X": {"sources": ["A"]}, "Y": {"sources": []}},
          "cargo": [{"sources": ["B"]}], "vehicles": {"classes": {"V": {"params": {
              "speed": {"source": "a page", "flag": "Spec"}, "mass": {"source": " ", "flag": "Assumed"},
              "reach": {"source": "", "flag": "Modelled"}}}}},
          "values": {"a": {"sources": ["A"], "flag": "Spec"}, "b": {"sources": [], "flag": "Assumed"},
                     "c": {"sources": [], "flag": "Spec"}}}
    assert vv7._unsourced(mb) == ["values.c", "landers.Y", "cargo[0]", "vehicles.V.reach"]


def test_the_comparison_helpers():
    assert vv7._same(float("nan"), None) and vv7._same(None, float("nan")) and vv7._same(1.5, 1.5)
    assert not vv7._same(1.5, 1.5000001) and not vv7._same(None, 0.0)
    assert vv7._close("1.25", 1.25) and vv7._close(float("nan"), float("nan")) and not vv7._close(1.0, 1.0 + 1e-9)
    assert not vv7._close(float("nan"), 1.0)


def test_results_file():
    if not os.path.isfile(OUT):
        pytest.skip("not built")
    with open(OUT, encoding="utf-8") as f:
        d = json.load(f)
    assert d["version"] == 1 and d["summary"]["rows"] == len(d["rows"]) == 69
    assert d["summary"]["failed"] == len(FAILS) and d["summary"]["passed"] == 68
    assert [(r["id"], r["sub"]) for r in d["rows"] if not r["passed"]] == FAILS
    assert d["summary"]["skipped"] == 0
    with open(os.path.join(ROOT, "results", "vv_phase6.json"), encoding="utf-8") as f:
        six = json.load(f)
    assert set(d) == set(six) and set(d["rows"][0]) == set(six["rows"][0])     # the format the page reads
