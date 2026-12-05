"""B-124: the Moon Base scenario block (Scenario.mb, lunarsim/moonbase.py) and the pack tools/moonbase writes."""
import copy
import json
import os
import sys
import warnings

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools", "moonbase"))

import build_pack as B  # noqa: E402
from lunarsim import moonbase as MB  # noqa: E402
from lunarsim.config import scenario_from_dict, scenario_to_dict  # noqa: E402
from lunarsim.formats import validate_file, validate_scenario  # noqa: E402
from lunarsim.scenario import CARGO_CLASSES, LANDER_TYPES, Scenario, sample_cargo_manifest  # noqa: E402

PACKS = {ph: B.build(ph) for ph in (1, 2, 3)}


def test_without_the_block_nothing_is_written_and_the_manifest_draws_are_the_same():
    assert Scenario().mb is None
    assert "mb" not in scenario_to_dict(Scenario())
    a = sample_cargo_manifest(np.random.default_rng(5), LANDER_TYPES["MK1"], ["A", "B"], ["PAD_A"], 10.0, 1.0, 0)
    b = sample_cargo_manifest(np.random.default_rng(5), LANDER_TYPES["MK1"], ["A", "B"], ["PAD_A"], 10.0, 1.0, 0,
                              classes=CARGO_CLASSES, filler=("consumables", 1, {"BASE": 0.8, "DEPOT": 0.2}))
    assert a[1] == b[1] and [vars(x) for x in a[0]] == [vars(x) for x in b[0]]


@pytest.mark.parametrize("ph", [1, 2, 3])
def test_committed_file_is_what_the_generator_writes_and_is_valid(ph):
    sc, d = PACKS[ph]
    p = os.path.join(ROOT, "data", "scenarios", f"{sc.name}.json")
    with open(p, encoding="utf-8") as f:
        on_disk = json.load(f)
    assert on_disk == json.loads(json.dumps(d))
    assert validate_scenario(on_disk) == []
    kind, _, errs = validate_file(p)
    assert (kind, errs) == ("scenario", [])
    assert scenario_from_dict(on_disk).mb["pack"] == sc.name


@pytest.mark.parametrize("ph", [1, 2, 3])
def test_every_number_names_a_source_that_exists_and_assumed_values_have_a_sweep(ph):
    mb = PACKS[ph][1]["mb"]
    assert MB.validate(mb) == []
    for k, q in mb["values"].items():
        assert q["sources"] and all(s in mb["sources"] for s in q["sources"]), k
        assert q["flag"] != "Assumed" or "sweep" in q, k
        assert q["used_by"].strip(), k
    for s in mb["sources"].values():
        assert s["doc"] and s["where"] and s["quote"]
    for c in mb["vehicles"]["classes"].values():
        for name, q in c["params"].items():
            assert q["source"].strip() and q["flag"] in ("Spec", "Modelled", "Assumed"), name


def test_yearly_counts_and_cargo_follow_the_plan():
    want = {1: (10, {"SMALL": 3, "MEDIUM": 3, "CREW": 4}, 4000 / 3),
            2: (7, {"MEDIUM": 3, "HEAVY": 1, "CREW": 3}, 15000.0),
            3: (7, {"MEDIUM": 2, "HEAVY": 2, "CREW": 3}, 37500.0)}
    for ph, (n, by, kg) in want.items():
        mb = PACKS[ph][1]["mb"]
        assert {k: v["count"] for k, v in mb["landers"].items()} == by and sum(by.values()) == n
        assert MB.expected_cargo_kg(mb) == pytest.approx(kg, rel=1e-3)
        assert all(v["payload_kg"][1] <= v["capacity_kg"] for v in mb["landers"].values())


def test_landing_schedule_has_the_exact_counts_and_ignores_key_order():
    sc = PACKS[2][0]
    for seed in (1, 2, 3):
        L = MB.landings(np.random.default_rng(seed), sc, ["PAD_A", "PAD_B"])
        by = {}
        for t, lt, pad in L:
            by[lt.name] = by.get(lt.name, 0) + 1
            assert 0 <= t <= sc.horizon_h and pad in ("PAD_A", "PAD_B")
        assert by == {"MEDIUM": 3, "HEAVY": 1, "CREW": 3}
        assert [x[0] for x in L] == sorted(x[0] for x in L)
    mb2 = copy.deepcopy(sc.mb)
    mb2["landers"] = dict(reversed(list(mb2["landers"].items())))
    a = MB.landings(np.random.default_rng(9), sc, ["PAD_A", "PAD_B"])
    b = MB.landings(np.random.default_rng(9), sc.with_(mb=mb2), ["PAD_A", "PAD_B"])
    assert [(t, lt.name, p) for t, lt, p in a] == [(t, lt.name, p) for t, lt, p in b]
    half = MB.landings(np.random.default_rng(1), sc.with_(horizon_h=sc.horizon_h * 2), ["PAD_A"])
    assert len(half) == 14


def test_vehicle_classes_come_from_the_blocks_table_and_take_overrides():
    sc = PACKS[2][0]
    ltv, logi, pr = (MB.vehicle_class(k, sc) for k in ("MB_LTV", "MB_LOGI", "MB_PR"))
    assert (ltv.capacity_kg, logi.capacity_kg, pr.capacity_kg) == (800.0, 2000.0, 3000.0)
    assert ltv.speed_kmh == pytest.approx(6.0) and pr.speed_kmh == pytest.approx(2.1)
    assert MB.vehicle_class("LTV1_CLV1", sc) is None
    assert MB.vehicle_class("MB_LTV", PACKS[1][0]).km_per_day == 6.0 and ltv.km_per_day == float("inf")
    swept = sc.with_(p5=dict(sc.p5, class_overrides={"MB_LOGI": {"capacity_kg": 4000}}))
    assert MB.vehicle_class("MB_LOGI", swept).capacity_kg == 4000.0
    assert "MB_PR" not in PACKS[3][1]["mb"]["vehicles"]["classes"]


def test_validator_refuses_a_wrong_block():
    d = copy.deepcopy(PACKS[1][1])
    d["mb"]["landers"]["SMALL"]["sources"] = ["NOT_A_SOURCE"]
    assert any("unknown source id" in e for e in validate_scenario(d))
    d = copy.deepcopy(PACKS[1][1])
    d["mb"]["landers"]["SMALL"]["payload_kg"] = [100, 900]
    assert any("above the class capacity" in e for e in validate_scenario(d))
    d = copy.deepcopy(PACKS[1][1])
    d["mb"]["cargo"][0]["dest"] = {"NOWHERE": 1.0}
    assert any("unknown site" in e for e in validate_scenario(d))
    d = copy.deepcopy(PACKS[1][1])
    d["fleet"][0][1] = "MB_PR"                      # a class the Phase 1 table does not hold
    assert any("fleet[0].cls" in e for e in validate_scenario(d))
    d = copy.deepcopy(PACKS[1][1])
    del d["mb"]["values"]["crew_lander_cargo_kg"]["sweep"]
    assert any("needs a sweep" in e for e in validate_scenario(d))


@pytest.mark.parametrize("ph", [1, 2, 3])
def test_one_seed_runs_and_lands_about_the_yearly_cargo(ph):
    from lunarsim import Simulation
    from lunarsim.atc import regimes as G
    sc = PACKS[ph][0]
    sim = Simulation(sc, G.mechanism("C_AUCTION"), seed=1)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        s = sim.run()
    by = {}
    for _, lt, _pad in sim.landing_schedule:
        by[lt.name] = by.get(lt.name, 0) + 1
    assert by == {k: v["count"] for k, v in sc.mb["landers"].items()}
    assert s["delivered_kg"] > 0
    assert s["landed_kg"] == pytest.approx(MB.expected_cargo_kg(sc.mb), rel=0.25)
    assert {v.cls.name for v in sim.vehicles} <= set(sc.mb["vehicles"]["classes"])
    dests = {d for c in sc.mb["cargo"] for d in c["dest"]}
    assert {c.dest for c in sim.all_cargo} <= dests | set(sim.world.pads) | {"DEPOT"}      # returns go back to a pad


def test_crew_landings_never_fail_and_the_sweep_puts_the_failure_back():
    from lunarsim import Simulation
    from lunarsim.atc import regimes as G
    sc = PACKS[2][0]
    assert sc.mb["landers"]["CREW"]["failure_exempt"] is True
    assert all("failure_exempt" not in v for k, v in sc.mb["landers"].items() if k != "CREW")
    mb2 = copy.deepcopy(sc.mb)
    del mb2["landers"]["CREW"]["failure_exempt"]
    bad = {"exempt": [0, 0], "swept": [0, 0]}
    for name, s2 in (("exempt", sc), ("swept", sc.with_(mb=mb2))):
        for seed in range(1, 41):
            sim = Simulation(s2, G.mechanism("C_AUCTION"), seed=seed)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                sim.run()
            for L in sim.p3_landings:
                bad[name][0 if L["type"] == "CREW" else 1] += L["failure_kind"] not in (None, "offpad")
    assert bad["exempt"][0] == 0 and bad["swept"][0] > 0
    d = copy.deepcopy(PACKS[2][1])
    d["mb"]["landers"]["CREW"]["failure_exempt"] = "yes"
    assert any("failure_exempt" in e for e in validate_scenario(d))


def test_the_site_plan_file_is_what_its_generator_writes_and_fits_the_page_reader():
    import site_data as SD
    d = SD.build()
    with open(SD.OUT, encoding="utf-8") as f:
        assert f.read() == SD._dump(d)
    assert d["format"] == "lunarhaul-moon-base-plan" and d["version"] == 1 and len(d["phases"]) == 3 and "mock" not in d
    for p in d["phases"]:                                   # the guards of site/lib/pages.mjs moonBasePlan
        assert sum(p["landings_by_year"]["values"].values()) == p["landings"]["value"]
        for k in ("landings", "cargo_kg", "relay_coverage_pct", "sites", "crew", "vehicles", "landings_by_year",
                  "lander_classes", "position_knowledge_m"):
            assert p[k]["doc"] in d["documents"] and p[k]["page"] and p[k]["quote"], (p["phase"], k)
        assert p["scenario"]["landings_in_year"] == p["landings_by_year"]["values"][str(p["scenario"]["year"])]
    assert all(s in d["documents"] for s in d["dates_differ"]["sources"])
    assert [r[0] for r in d["year_table"]["rows"]] == list(range(2026, 2037))
    for row in d["values"] + d["plan_notes"]:
        assert row["cites"] and all(c["doc"] and c["where"] and c["quote"] for c in row["cites"]), row["key"]
    for row in d["values"]:
        for name, v in row["by_pack"].items():
            assert v is None or v["flag"] != "Assumed" or "sweep" in v, (row["key"], name)


def test_the_site_runs_file_is_what_its_generator_writes_from_the_results_files():
    import site_data as SD
    d = SD.build_runs()
    with open(SD.OUT_RUNS, encoding="utf-8") as f:
        assert f.read() == SD._dump(d)
    assert d["format"] == "lunarhaul-moon-base-runs" and d["version"] == 1
    packs, rules = [p["id"] for p in d["packs"]], [r["id"] for r in d["rules"]]
    assert packs == ["MB-1", "MB-2", "MB-3"] and len(rules) == 6
    cells = {(c["pack"], c["rule"]): c for c in d["dispatch"]["cells"]}
    assert set(cells) == {(p, r) for p in packs for r in rules}
    for c in cells.values():
        for k in ("urgent_delay_h", "within_24h", "cost_per_kg_usd"):
            assert c[k]["lo"] <= c[k]["mean"] <= c[k]["hi"]
    with open(os.path.join(ROOT, "results", "E63_moon_base.json"), encoding="utf-8") as f:
        e63 = json.load(f)
    with open(os.path.join(ROOT, "results", "E64_fleet_sizing.json"), encoding="utf-8") as f:
        e64 = json.load(f)
    for q in d["dispatch"]["pairs"]:                        # a pair is the difference of its two cells
        a, b = cells[(q["pack"], q["a"])], cells[(q["pack"], q["b"])]
        assert q["diff"] == pytest.approx(a["urgent_delay_h"]["mean"] - b["urgent_delay_h"]["mean"], abs=0.11)
        assert q["lo"] <= q["diff"] <= q["hi"] and q["reading"] in ("lower", "higher", "no difference shown")
    assert d["dispatch"]["h20"]["verdict"] == e63["hypotheses"]["H20"]["verdict"]
    assert [c["supported"] for c in d["dispatch"]["h20"]["clauses"]] == [
        e63["hypotheses"]["H20"]["by_pack"][p]["supported"] for p in ("MB-2", "MB-3", "MB-1")]
    assert d["fleet"]["h21"]["verdict"] == e64["hypotheses"]["H21"]["verdict"]
    rows = d["fleet"]["how_many_haulers"]["rows"]
    assert len(rows) == 15
    for r in rows:                                          # "never" always comes with the share that is too heavy
        assert (r["haulers"] is None) == (r["set_aside_share"] is not None)
        assert r["haulers"] == e64["smallest_fleet_that_keeps_up_and_lifts_everything"][r["pack"]][str(r["payload_kg"])]
    assert len(d["limits"]) == 3 and all(len(x) > 40 for x in d["limits"])
    assert len(d["descriptions_not_tests"]["marketplace_parts"]["rows"]) == 18
    assert "decides nothing" in d["descriptions_not_tests"]["marketplace_parts"]["what"]
