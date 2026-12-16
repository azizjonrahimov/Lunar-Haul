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
    layers = d["limits"][2]                                 # B-141: the night is on; only the marketplace checks it
    assert "no darkness rule" not in " ".join(d["limits"]) and "The night is on" in layers
    assert "only the marketplace" in layers and "Without that check the delay of urgent cargo" in layers
    assert "idle 99 % of the year" in layers and "urgent items on average" in layers
    assert len(d["descriptions_not_tests"]["marketplace_parts"]["rows"]) == 18
    assert "decides nothing" in d["descriptions_not_tests"]["marketplace_parts"]["what"]


def test_the_site_runs_file_carries_e65_as_the_results_file_has_it():
    """B-141: the block `safe_return` of data/site/moon_base_runs.json against results/E65_safe_return.json."""
    import site_data as SD
    d = SD.build_runs()["safe_return"]
    with open(SD.OUT_RUNS.replace(".json", ".README.md"), encoding="utf-8") as f:
        assert f.read() == SD.RUNS_README and "safe_return" in SD.RUNS_README
    with open(os.path.join(ROOT, "results", "E65_safe_return.json"), encoding="utf-8") as f:
        e65 = json.load(f)
    h = e65["H22"]
    assert d["h22"]["verdict"] == h["overall"] and d["h22"]["plain"].startswith(h["overall"].capitalize() + ".")
    assert [r["pack"] for r in d["h22"]["by_pack"]] == ["MB-1", "MB-2", "MB-3"]
    for r in d["h22"]["by_pack"]:
        st = h["per_pack"][r["pack"]]
        assert r["verdict"] == st["verdict"] and r["testable"] == st["testable"]
        assert r["clause_no_stranding_left"] == st["clause_no_stranding_where_the_baseline_has_one"]
        assert r["clause_cost_below_5_percent"] == st["clause_cost_below_5_percent"] == (st["cost_upper_95"] < 0.05)
        assert r["cost_pct"]["mean"] == pytest.approx(100 * st["cost_relative"], abs=0.051)
        assert r["cost_pct"]["lo"] <= r["cost_pct"]["mean"] <= r["cost_pct"]["hi"] and r["cost_pct"]["limit"] == 5.0
        assert (r["verdict"] == "not testable") == (r["why_not_testable"] is not None)
        if r["testable"]:                                   # the verdict is what the two clauses give
            assert (r["verdict"] == "supported") == (r["clause_no_stranding_left"] and r["clause_cost_below_5_percent"])
            assert (r["strandings_left_in_those_seeds"] == 0) == r["clause_no_stranding_left"]
        alt = r["cost_pct_same_landing_outcomes_only"]
        assert alt["status"] == "description" and alt["seeds_left_out"] == st["description_same_landing_outcomes_only"]["seeds_left_out"]
    s = d["strandings"]
    for rows, cells in ((s["seeds_1_to_30"], e65["cells"]), (s["seeds_31_to_1030"]["rows"], e65["seeds_31_to_1030"])):
        for r in rows:
            for arm, key in (("baseline", "base"), ("with_the_rule", "sr")):
                x, c = r[arm], cells[f"{r['pack']};{key}"]
                assert x["strandings"] == c["strandings"] == x["with_a_repair"] + x["without_a_repair"]
                assert x["with_a_repair"] == c["strandings_with_a_repair"] and x["seeds_with_a_stranding"] <= x["strandings"]
    left = [r["with_the_rule"]["without_a_repair"] for r in s["seeds_1_to_30"] + s["seeds_31_to_1030"]["rows"]]
    assert s["every_stranding_left_had_a_repair"] == (sum(left) == 0)
    assert ("every one in a job that had a repair" in s["plain"]) == s["every_stranding_left_had_a_repair"]
    assert "description" in s["seeds_31_to_1030"]["status"]
    own = d["marketplace_night_check"]
    assert "description" in own["status"] and len(own["rows"]) == 3
    for r in own["rows"]:                                   # the marketplace's own check: fewer strandings with it
        assert r["with_the_check"]["strandings"] <= r["without_the_check"]["strandings"]
        assert r["with_the_check"]["strandings"] == e65["cells"][f"{r['pack']};base"]["strandings"]
        assert r["without_minus_with_h"]["reading"] in ("lower", "higher", "no difference shown")
    assert ("shows no difference in any phase" in own["plain"]) == all(
        r["without_minus_with_h"]["reading"] == "no difference shown" for r in own["rows"])
    rep = d["repair_allowance"]
    assert "not the registered rule" in rep["status"]
    for r in rep["rows"]:
        c = e65["pairs"]["with one repair time a vehicle"][r["pack"]]["urgent_delay_cens_h"]
        assert r["cost_pct"]["mean"] == pytest.approx(100 * c["ratio"], abs=0.051) and r["cost_pct"]["lo"] > 0
        assert r["with_the_allowance"]["strandings"] == e65["cells"][f"{r['pack']};sr_repair"]["strandings"]
    costs = [r["cost_pct"]["mean"] for r in rep["rows"]]
    assert f"{min(costs):.0f} to {max(costs):.0f} % longer" in rep["plain"]
    assert ("no stranding is left" in rep["plain"]) == all(r["with_the_allowance"]["strandings"] == 0 for r in rep["rows"])
    assert "weaker night rule" in e65["the_baseline_already_carries_a_weaker_night_rule"] or d["baseline_note"]


def test_the_site_file_of_pad_siting_and_closures_is_what_its_generator_writes():
    import site_data as SD
    d = SD.build_safety()
    with open(SD.OUT_SAFETY, encoding="utf-8") as f:
        text = f.read()
    assert text == SD._dump_rows(d) and json.loads(text) == d and len(text.encode("utf-8")) < 100_000
    with open(SD.OUT_SAFETY.replace(".json", ".README.md"), encoding="utf-8") as f:
        assert f.read() == SD.SAFETY_README
    assert d["format"] == "lunarhaul-landing-safety-runs" and d["version"] == 1 and len(d["not_modelled"]) >= 5
    with open(os.path.join(ROOT, "results", "E61_pad_siting.json"), encoding="utf-8") as f:
        e61 = json.load(f)
    with open(os.path.join(ROOT, "results", "E62_closures.json"), encoding="utf-8") as f:
        e62 = json.load(f)
    s, c = d["siting"], d["closures"]
    # siting: the table is E61's, column for column; the flags say what E61's states say
    cols = s["candidates"]["columns"]
    rows = [dict(zip(cols, r)) for r in s["candidates"]["rows"]]
    assert len(rows) == 296 and all(len(r) == len(cols) for r in s["candidates"]["rows"])
    src = {r["id"]: r for r in e61["candidates"]["rows"]}
    for r in rows:
        q = src[r["id"]]
        assert r["route_m"] == q["route_m"] and r["straight_m"] <= r["route_min_m"] + 0.5 <= r["route_m"] + 0.5 <= r["route_max_m"] + 1.0
        assert r["no_direct_path_at_any_site_6m"] == "".join("1" if q["state"][b]["every_site_6m"] else "0" for b in s["bands"])
    near = [r["id"] for r in rows if r["route_m"] <= 1000.0 and r["no_direct_path_at_any_site_6m"][0] == "1"]
    assert near == s["no_direct_path_at_any_site"]["by_band"]["0-3"]["within_1000m_by_route"] == ["C+03-08"]
    assert s["no_direct_path_at_any_site"]["by_band"]["0-6"]["within_1000m_by_route"] == []
    assert s["h17"]["verdict"] == "partly" and "C+03-08" in s["h17"]["plain"] and s["h18"]["verdict"] == "not testable"
    for band, front in s["pareto_front"]["by_band"].items():
        assert all(a["route_m"] < b["route_m"] and a["index"] > b["index"] for a, b in zip(front, front[1:]))
    with open(os.path.join(ROOT, "data", "site", "landing_safety.json"), encoding="utf-8") as f:
        page = json.load(f)
    pp = {r["id"]: r for r in s["page_pads"]["rows"]}
    assert list(pp) == [p["id"] for p in page["pads"]] and all(r["route_m"] is not None for r in pp.values())
    for p in page["pads"]:                                  # the straight line is the one the maps' file gives
        assert pp[p["id"]]["straight_m"] == pytest.approx(p["pad_to_base_m"], abs=1.0) and pp[p["id"]]["route_m"] >= pp[p["id"]]["straight_m"] - 0.5
    scans = {x["key"]: x for x in s["berm"]["scans"]}
    assert scans["1:PAD_A;circle=50"]["wall_m_every_site_own_height"]["0-6"] > 6.1 > scans["1:PAD_A;circle=0"]["wall_m_every_site_own_height"]["0-6"]
    assert "6.1" in s["berm"]["nasa_berm_heights_m"] and "6.1 m" in s["berm"]["plain"]
    assert [r["pads_km"] for r in s["engine_description"]["rows"]] == ["0.5", "1", "2", "3", "5"]
    # closures: every row is its cell of E62; the verdict and the clauses are E62's
    cells = {x["key"]: x for x in e62["cells"]}
    assert len(c["rows"]) == 12 and [r["id"] for r in c["rules"]] == ["terrain", "radius_200", "radius_1000", "radius_2000"]
    for r in c["rows"]:
        key = (f"{r['pack']};rule=terrain;band=0-6;T=x1" if r["rule"] == "terrain"
               else f"{r['pack']};rule=radius;R={r['rule'].split('_')[1]};T=x1")
        x = cells[key]
        assert r["road_km_h_closed"]["mean"] == round(x["road_km_h_closed"]["mean"], 0)
        assert r["vehicle_steps"]["mean"] == round(x["direct_path_steps"]["mean"], 1)
        assert sum(r["vehicle_steps_by_kind"].values()) == pytest.approx(x["direct_path_steps"]["mean"], abs=0.21)
        if r["rule"] == "terrain":
            assert r["vehicle_steps_by_kind"]["driving_on_road"] == 0.0
    h = e62["hypotheses"]["H19"]
    assert c["h19"]["verdict"] == h["registered_rule_gives"] == "not supported"
    assert [x["supported"] for x in c["h19"]["clauses"]] == [h[k]["supported"] for k in "abc"] == [False, False, False]
    # engine revision 8 (E78): clause (a) no longer holds; on revision 7 it did ("... and one does.")
    assert c["h19"]["plain"].startswith("Not supported: all three parts had to hold and none does.")
    assert len(c["closing_time_sweep"]) == 36 and len(c["pairs"]) == 9 and len(c["limits"]) == 5
    # B-139: the second count stands beside the registered one, which stays what it was
    s2, e2 = c["vehicle_steps_sites_by_e60"], e62["direct_path_steps_sites_by_E60"]
    reg = {(r["pack"], r["rule"]): r["vehicle_steps"]["mean"] for r in c["rows"]}
    assert len(s2["rows"]) == 12 and "section 19" in s2["what"] and "PSR" in s2["what"]
    for r in s2["rows"]:
        assert r["registered_count"] == reg[(r["pack"], r["rule"])]
        assert r["vehicle_steps"]["mean"] == pytest.approx(r["registered_count"] + r["added"], abs=0.11)
        assert r["added"] >= r["added_standing_at_the_shelter"] >= r["added_sent_there_by_the_rule"]
    m = e2["MB-1_terrain_against_radius_1000m"]
    assert f"{m['terrain']:.1f}" in s2["plain"] and f"{m['registered_count']['terrain']:.1f}" in s2["plain"]
    assert reg[("MB-1", "terrain")] == round(m["registered_count"]["terrain"], 1) < round(m["terrain"], 1)
    assert "the second count includes them" in c["limits"][2] and "PSR" in c["limits"][2]
    assert c["values"]["closing_h_before_and_after"] == 0.75 and c["roads"]["per_pad"]["PAD_A"]["shelter_site"] == "PSR"


def test_only_the_marketplace_checks_the_night_before_it_awards_a_job():
    """B-141 item 4: the note of the E63 table (and the site's limits) says that the night is on in the packs and
    that, of the six rules, only the marketplace and the bound check it before awarding a job. Held to the code:
    the night check of lunarsim/dispatch.py is called by `marketplace` alone, the rules module of the packs has no
    check of its own, and the six names point where the note says."""
    import inspect
    from lunarsim import dispatch as D
    sys.path.insert(0, os.path.join(ROOT, "tools", "moonbase"))
    import rules as R
    users = sorted(name for name, f in inspect.getmembers(D, inspect.isfunction)
                   if f.__module__ == D.__name__ and name != "_night_ok" and "_night_ok(" in inspect.getsource(f))
    assert users == ["marketplace"]
    for word in ("night", "dark", "dusk"):
        assert word not in inspect.getsource(R.with_teams).lower() + inspect.getsource(R.random_allocation).lower()
    for fn in (D.inhouse, D.pooled_greedy, D.central_assign, D._greedy):
        assert "night" not in inspect.getsource(fn).lower()
    assert R.RULES["marketplace"] is D.marketplace and R.RULES["bound"] is D.marketplace
    assert inspect.signature(D.marketplace).parameters["night_aware"].default is True
    for pack in ("MB-1", "MB-2", "MB-3"):
        sc = json.load(open(os.path.join(ROOT, "data", "scenarios", f"{pack}.json"), encoding="utf-8"))
        assert sc["night_fraction"] > 0                                   # the night is on
    note = json.load(open(os.path.join(ROOT, "results", "E63_moon_base.json"), encoding="utf-8"))["notes"][2]
    assert "The night is on" in note and "only the marketplace" in note and "no darkness rule" not in note
