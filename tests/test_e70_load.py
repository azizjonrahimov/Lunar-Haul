"""B-143, E70 (PREREG7 section 25): the load at which dispatch starts to matter. The runner's parts on hand-built
cases, one run at multiplier 1 against E63's stored row, and (when the results file is there) the stored table."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (ROOT, os.path.join(ROOT, "tools", "moonbase"), os.path.join(ROOT, "tools", "atc")):
    if p not in sys.path:
        sys.path.insert(0, p)
import numpy as np
import pandas as pd
import pytest

import build_pack as B
import run_e70 as E

RESULT = os.path.join(ROOT, "results", "E70_load_ladder.json")
RUNS = os.path.join(ROOT, "results", "E70_runs.csv")


# ------------------------------------------------------------------------------------------------ the scenario
def test_the_multiplier_acts_on_the_landings_of_every_class_and_nothing_else():
    base, _ = B.build(3)
    for m in (1, 2, 16, 256):
        sc = E.scenario(m)
        assert {k: v["count"] for k, v in sc.mb["landers"].items()} == \
               {k: v["count"] * m for k, v in base.mb["landers"].items()}
        for k, v in sc.mb["landers"].items():
            w = dict(base.mb["landers"][k])
            assert {x: y for x, y in v.items() if x != "count"} == {x: y for x, y in w.items() if x != "count"}
        assert sc.mb["cargo"] == base.mb["cargo"] and sc.fleet == base.fleet and sc.n_operators == base.n_operators
        assert sc.night_fraction == base.night_fraction and sc.other_duty_share == base.other_duty_share
    assert E.scenario(1) == base
    assert base.mb["landers"]["HEAVY"]["count"] == 2           # build_pack is not changed by the scaling (a copy)


def test_the_no_failure_arm_exempts_every_class():
    sc = E.scenario(4, "nofail")
    assert all(v.get("failure_exempt") for v in sc.mb["landers"].values())
    assert not E.scenario(4).mb["landers"]["HEAVY"].get("failure_exempt")
    with pytest.raises(ValueError):
        E.scenario(3.5)
    with pytest.raises(ValueError):
        E.scenario(2, "other")


def test_the_ladder_and_the_rules_are_the_registered_ones():
    assert E.RUNGS == (1, 2, 4, 8, 16, 32, 64, 128, 256)
    assert E.READ_RULES == ("marketplace", "random")
    assert set(E.ARMS["base"]) == {"marketplace", "random", "inhouse", "marketplace_no_night", "pooled_greedy"}
    assert E.ARMS["nofail"] == E.READ_RULES and E.SLOPE_SHARE == 0.01 and E.MIN_EQUAL_SEEDS == 10
    assert E.CAP_S == 3240 and E.BOOT_SEED == 20261207


# ------------------------------------------------------------------------------------------------ the mark and the reading
def cell(slopes, rate=100.0):
    return pd.DataFrame({"seed": range(1, len(slopes) + 1), "backlog_slope_kg_day": slopes,
                         "surface_kg_day": [rate] * len(slopes)})


def test_cannot_keep_up_needs_both_clauses():
    rng = np.random.default_rng(0)
    small = cell(0.5 + 0.01 * rng.standard_normal(30))        # interval above zero, 0.5 % of the rate
    big = cell(5.0 + 0.1 * rng.standard_normal(30))           # interval above zero, 5 %
    flat = cell(0.0 + 3.0 * rng.standard_normal(30))          # interval across zero
    assert E.mark(small)["h21_rule_fails"] and not E.mark(small)["cannot_keep_up"]
    assert E.mark(big)["cannot_keep_up"]
    assert not E.mark(flat)["h21_rule_fails"] and not E.mark(flat)["cannot_keep_up"]


def pairs_of(diffs, read=None):
    out = {}
    for i, (m, (d, lo, hi)) in enumerate(diffs.items()):
        out[m] = {"urgent_delay_cens_h": {"diff": d, "lo": lo, "hi": hi},
                  "read": True if read is None else read[i]}
    return out


def cells_of(ms):
    c = {}
    for m in ms:
        for r in E.READ_RULES:
            c[E.key(m, r)] = {"mark": {"cannot_keep_up": False}, "utilisation": {"mean": 0.001 * m}}
    return c


def test_the_crossover_is_the_first_rung_from_which_every_read_rung_is_below_zero():
    p = pairs_of({1: (1, 0.2, 2), 2: (-1, -2, -0.1), 4: (0, -1, 1), 8: (-1, -2, -0.5), 16: (-2, -3, -1)})
    r = E.reading(p, cells_of(p), {"reason": "ceiling"})
    assert r["crossover_m"] == 8 and r["located_between"] == [4, 8] and r["advantage_keeps_growing"] is True
    assert r["rungs_read_with_random_allocation_ahead"] == [1]
    assert not r["crossover_is_the_highest_rung_read"]


def test_rungs_not_read_do_not_count_and_none_gives_the_registered_sentence():
    p = pairs_of({1: (1, 0.2, 2), 2: (0, -1, 1), 4: (-5, -6, -4)}, read=[True, True, False])
    r = E.reading(p, cells_of(p), {"reason": "saturation"})
    assert r["crossover_m"] is None and r["rungs_not_read"] == [4]
    assert r["sentence"] == "The marketplace never beat random allocation on this base at any load it could carry."
    r2 = E.reading(p, cells_of(p), {"reason": "time"})
    assert r2["sentence"].startswith("No crossover up to m = 4")


def test_a_crossover_at_the_highest_rung_read_says_so():
    p = pairs_of({1: (1, 0.2, 2), 2: (0, -1, 1), 4: (-2, -3, -1)})
    r = E.reading(p, cells_of(p), {"reason": "saturation"})
    assert r["crossover_m"] == 4 and r["crossover_is_the_highest_rung_read"] and r["advantage_keeps_growing"] is None
    assert "cannot be read" in r["sentence"]


def test_equal_columns_compare_text_and_missing_values():
    assert E._same(pd.Series(["MB-3", "MB-3"]), pd.Series(["MB-3", "MB-3"]))
    assert not E._same(pd.Series(["MB-3"]), pd.Series(["MB-2"]))
    assert E._same(pd.Series([1.0, np.nan]), pd.Series([1.0, np.nan]))
    assert not E._same(pd.Series([1.0, 2.0]), pd.Series([1.0, 2.5]))


# ------------------------------------------------------------------------------------------------ one run
def test_rung_1_seed_1_is_e63s_stored_row():
    import run_e63 as M
    row = E.run_one(1, "marketplace", "base", 1)
    s = M.load_runs("E63")
    b = s[(s["pack"] == "MB-3") & (s["rule"] == "marketplace") & (s["seed"] == 1)].iloc[0]
    for k in ("urgent_delay_cens_h", "delivered_kg", "km_total", "utilisation", "jobs", "backlog_slope_kg_day"):
        assert row[k] == pytest.approx(float(b[k]), rel=0, abs=1e-9), k


# ------------------------------------------------------------------------------------------------ the stored table
needs = pytest.mark.skipif(not os.path.isfile(RESULT), reason="results/E70_load_ladder.json not made yet")


@pytest.fixture(scope="module")
def T():
    with open(RESULT, encoding="utf-8") as f:
        return json.load(f)


@needs
def test_every_cell_has_thirty_seeds_and_the_pins_hold(T):
    assert T["rungs"] == list(E.RUNGS) and T["compute"]["runs"] == 9 * 7 * 30
    assert all(c["n"] == 30 for c in T["cells"]) and len(T["cells"]) == 63
    assert T["pins"]["all_equal"] and set(T["pins"]["rules"]) == set(E.ARMS["base"])
    assert T["status"].startswith("a description with a forecast")
    d = pd.read_csv(RUNS)
    assert len(d) == 1890 and not d.duplicated(["cell", "seed"]).any()


@needs
def test_the_reading_as_stored(T):
    r = T["reading"]
    assert r["rungs_read"] == [1, 2, 4, 8, 16, 32, 64, 128] and r["rungs_not_read"] == [256]
    assert r["first_rung_marked"] == {"marketplace": 256, "random": 256} and r["ladder_end"]["reason"] == "saturation"
    assert r["crossover_m"] == 128 and r["located_between"] == [64, 128] and r["crossover_is_the_highest_rung_read"]
    d = r["difference_h_by_rung"]["128"]
    assert d["hi"] < 0 and all(r["difference_h_by_rung"][str(m)]["hi"] >= 0 for m in (2, 4, 8, 16, 32, 64))
    # engine revision 8 (E78, the default since Phase 10): random allocation is ahead at x4, x16 and x32, as E73 found;
    # on revision 7 (results/rev7/E70_load_ladder.json) it was ahead at x1 only
    assert r["rungs_read_with_random_allocation_ahead"] == [4, 16, 32]
    assert 0.30 < r["utilisation_at_the_crossover"]["marketplace"]["mean"] < 0.40


@needs
def test_the_forecast_is_checked_clause_by_clause(T):
    f = T["forecast_item8"]
    assert [f[k]["held"] for k in "abcde"] == [True, True, True, False, True]
    assert f["d"]["more_strandings"] and not f["d"]["less_than_half_an_hour"]


@needs
def test_in_house_is_marked_everywhere_and_never_read(T):
    for m, p in T["pairs_marketplace_minus"]["inhouse"].items():
        assert not p["read"] and p["marked"]["inhouse"]


@needs
def test_the_one_percent_clause_is_what_keeps_rung_32_in_the_reading(T):
    c = {(x["m"], x["rule"], x["arm"]): x["mark"] for x in T["cells"]}
    for r in E.READ_RULES:
        k = c[(32, r, "base")]
        assert k["h21_rule_fails"] and not k["cannot_keep_up"] and k["slope_share_of_surface_rate"] < 0.01


@needs
def test_the_site_runs_file_carries_e70_as_the_results_file_has_it(T):
    """B-143: the block `load_ladder` of data/site/moon_base_runs.json against results/E70_load_ladder.json."""
    import site_data as SD
    d = SD.build_runs()["load_ladder"]
    json.dumps(d, allow_nan=False)                          # the page's reader takes no NaN
    with open(SD.OUT_RUNS.replace(".json", ".README.md"), encoding="utf-8") as f:
        assert f.read() == SD.RUNS_README and "load_ladder" in SD.RUNS_README
    assert [r["m"] for r in d["rows"]] == T["rungs"]
    for r in d["rows"]:
        p = T["pairs_marketplace_minus"]["random"][str(r["m"])]
        assert r["read"] == p["read"] and r["marketplace_minus_random_h"]["diff"] == round(p["urgent_delay_cens_h"]["diff"], 2)
        assert r["landings_a_year"] == 7 * r["m"]
    c = d["crossover"]
    assert c["m"] == T["reading"]["crossover_m"] and c["located_between"] == T["reading"]["located_between"]
    assert [x["held"] for x in d["forecast"]["clauses"]] == [T["forecast_item8"][k]["held"] for k in "abcde"]
    assert "No number above one times is NASA's plan." in d["plain"] and "description" in d["status"]
