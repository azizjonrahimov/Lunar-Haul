"""B-130: every Phase 7 verification row passes, and the results file has the format the verification page reads."""
import json
import os

import pytest

from lunarsim import vv7

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results", "vv_phase7.json")


@pytest.fixture(scope="module")
def rows():
    return vv7.run_phase7_checks()


def test_all_phase7_rows_pass(rows):
    failed = [(r["id"], r["sub"], r["reference"], r["simulated"], r["basis"]) for r in rows if not r["passed"]]
    assert not failed
    keys = [(r["id"], r["sub"]) for r in rows]
    assert len(keys) == len(set(keys))
    assert {r["id"][0] for r in rows} == set("JDSTCMN")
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
    assert d["version"] == 1 and d["summary"]["rows"] == len(d["rows"]) and d["summary"]["failed"] == 0
    assert d["summary"]["skipped"] == 0
    with open(os.path.join(ROOT, "results", "vv_phase6.json"), encoding="utf-8") as f:
        six = json.load(f)
    assert set(d) == set(six) and set(d["rows"][0]) == set(six["rows"][0])     # the format the page reads
