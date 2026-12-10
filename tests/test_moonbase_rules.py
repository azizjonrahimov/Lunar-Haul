"""B-128: the dispatch rules of E63 (tools/moonbase/rules.py) and the outcomes of tools/moonbase/run_e63.py."""
import os
import sys
import warnings

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools", "moonbase"))

import build_pack as B  # noqa: E402
import rules as R  # noqa: E402
import run_e63 as E  # noqa: E402
from lunarsim import Simulation, dispatch  # noqa: E402


def _run(sc, rule, seed=1):
    sim = Simulation(sc, rule, seed=seed)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        s = sim.run()
    return sim, s


def _demand(sim):
    return sorted((round(c.t_landed, 9), c.origin, c.dest, round(c.mass_kg, 6), c.priority, c.owner)
                  for c in sim.all_cargo if c.cls != "return")


def test_six_rules_see_the_same_demand_and_the_random_rule_repeats():
    sc = B.build(2)[0]
    sims = {k: _run(sc, R.RULES[k])[0] for k in ("inhouse", "random", "pooled_greedy", "batched", "marketplace")}
    first = _demand(sims["inhouse"])
    assert len(first) > 10 and all(_demand(s) == first for s in sims.values())
    again = _run(sc, R.RULES["random"])[0]
    pick = lambda s: [(c.id, c.carrier, c.t_picked) for c in s.all_cargo]  # noqa: E731
    assert pick(again) == pick(sims["random"])
    other = _run(sc, R.RULES["random"], seed=2)[0]
    assert _demand(other) != first


def test_the_random_rule_only_gives_a_vehicle_what_it_can_carry():
    sc = B.build(2)[0]
    sim = _run(sc, R.RULES["random"])[0]
    cap = {v.id: v.cls.capacity_kg for v in sim.vehicles}
    singles = [c for c in sim.all_cargo if c.t_picked is not None and c.team_size == 1]
    assert singles and all(c.mass_kg <= cap[c.carrier] + 1e-9 for c in singles)
    assert {c.carrier for c in singles} - set(cap) == set()
    own = {v.id: v.owner for v in sim.vehicles}
    assert any(own[c.carrier] != c.owner for c in singles)                    # pooled: owners carry for each other


def test_inhouse_keeps_cargo_with_its_owner_and_teams_stay_inside_an_owner():
    sc = B.build(3)[0]
    for seed in (1, 2, 3):
        sim = _run(sc, R.RULES["inhouse"], seed)[0]
        own = {v.id: v.owner for v in sim.vehicles}
        moved = [c for c in sim.all_cargo if c.t_picked is not None]
        assert moved and all(own[c.carrier] == c.owner for c in moved)
        heavy = [c for c in sim.all_cargo if c.mass_kg > 2000 and not getattr(c, "lost", False)]
        for c in heavy:                       # only owner A has two logistics rovers: only A's modules can move
            assert (c.t_picked is not None) <= (c.owner == "A")
            assert not c.stranded


def test_with_teams_lets_a_simple_rule_move_a_module_and_is_the_plain_rule_without_heavy_items():
    sc3 = B.build(3)[0]
    moved = 0
    for seed in (1, 2, 3, 4):
        sim = _run(sc3, R.RULES["pooled_greedy"], seed)[0]
        heavy = [c for c in sim.all_cargo if c.mass_kg > 2000 and not getattr(c, "lost", False)]
        moved += sum(c.t_delivered is not None and c.team_size == 2 for c in heavy)
        assert not any(c.stranded for c in heavy)
    assert moved > 0
    sc1 = B.build(1)[0]                       # MB-1 has no item above one LTV's payload
    a, sa = _run(sc1, R.RULES["pooled_greedy"])
    b, sb = _run(sc1, dispatch.pooled_greedy)
    assert sa["delivered_kg"] == sb["delivered_kg"] and sa["km_total"] == sb["km_total"]
    assert [(c.id, c.carrier, c.t_delivered) for c in a.all_cargo] == [(c.id, c.carrier, c.t_delivered) for c in b.all_cargo]
    with pytest.raises(ValueError):
        R.with_teams(dispatch.inhouse, "some")


def test_outcomes_hand_case():
    class C:
        def __init__(self, **kw):
            self.stranded = False
            self.lost = False
            self.__dict__.update(kw)

    class S:
        pass

    sim = S()
    sim.world, sim.sc = S(), S()
    sim.world.pads = ["PAD_A"]
    sim.sc.horizon_h = 240.0
    sim.all_cargo = [
        C(origin="PAD_A", mass_kg=100.0, t_ready=0.0, t_picked=48.0, t_delivered=50.0, priority=1),
        C(origin="PAD_A", mass_kg=200.0, t_ready=24.0, t_picked=None, t_delivered=None, priority=1),
        C(origin="PAD_A", mass_kg=999.0, t_ready=0.0, t_picked=None, t_delivered=None, priority=2, stranded=True),
        C(origin="BASE", mass_kg=50.0, t_ready=0.0, t_picked=None, t_delivered=None, priority=3, cls="return"),
    ]
    sim.p5 = S()
    sim.p5.heavy = [C(origin="PAD_A", mass_kg=701.0, priority=1, t_ready=24.0)]
    b = E.backlog_series(sim, np.array([0.0, 1.0, 2.0, 9.0]))
    assert list(b) == [100.0, 300.0, 200.0, 200.0]
    o = E.outcomes(sim, {})
    assert o["urgent_items"] == 2 and o["urgent_undelivered"] == 1
    assert o["urgent_delay_h"] == pytest.approx(50.0)
    assert o["urgent_delay_cens_h"] == pytest.approx((50.0 + 216.0) / 2)
    assert o["urgent_within24"] == 0.0
    assert o["backlog_kg_days"] == pytest.approx(100.0 * 2 + 200.0 * 9)
    assert o["set_aside_kg"] == 1700.0 and o["backlog_end_kg"] == 200.0 and o["set_aside_urgent_items"] == 1
    assert o["set_aside_share"] == pytest.approx(1700.0 / 2000.0)
    assert o["backlog_all_kg_days"] == pytest.approx(100.0 * 2 + 200.0 * 9 + 999.0 * 10 + 701.0 * 9)
    assert list(E.backlog_series(sim, np.array([0.0, 1.0, 9.0]), with_aside=True)) == [1099.0, 2000.0, 1900.0]


def test_cells_and_scenarios():
    assert len(E.cells("E63")) == 24 and len(E.cells("E64")) == 120
    assert [c["rule"] for c in E.cells("E63b")[:6]] == [f"marketplace_{a}" for a in E.ABLATIONS] and len(E.cells("E63b")) == 18
    assert [c["rule"] for c in E.cells("E63")[:18:6]] == ["inhouse"] * 3 and E.cells("E63")[18]["rule"] == "radio_A_MOON"
    bound = E.scenario({"exp": "E63", "pack": "MB-2", "rule": "bound"})
    assert len(bound.fleet) == E.BOUND_N and {f[1] for f in bound.fleet} == {"MB_LOGI"} and bound.failures is False
    same = E.scenario({"exp": "E63", "pack": "MB-2", "rule": "marketplace"})
    assert same.fleet == B.build(2)[0].fleet
    c = E.scenario({"exp": "E64", "pack": "MB-3", "rule": "marketplace", "payload_kg": 1500, "n": 5})
    assert len(c.fleet) == 5 and [f[0] for f in c.fleet] == ["A", "B", "C", "A", "B"]
    sim = Simulation(c, R.RULES["marketplace"], seed=1)
    assert {v.cls.capacity_kg for v in sim.vehicles} == {1500.0}
    one = E.scenario({"exp": "E64", "pack": "MB-1", "rule": "marketplace", "payload_kg": 800, "n": 1})
    assert [f[1] for f in one.fleet] == ["MB_LTV"] and one.fleet[0][2] == "teleop"
    row = E.run_one({"exp": "E64", "pack": "MB-1", "rule": "marketplace", "payload_kg": 800, "n": 1,
                     "key": "MB-1;payload=800;n=1"}, 1)
    assert row["vehicles"] == 1 and row["landings"] == 10 and np.isfinite(row["backlog_kg_days"])
    light = E.run_one({"exp": "E64", "pack": "MB-3", "rule": "marketplace", "payload_kg": 800, "n": 1,
                       "key": "MB-3;payload=800;n=1"}, 1)
    assert light["set_aside_share"] > 0.5            # one 800 kg rover cannot lift most of MB-3's cargo


def test_bootstrap_helpers():
    import pandas as pd
    rng = np.random.default_rng(1)
    m = E.boot_mean(np.array([1.0, 2.0, 3.0, np.nan]), rng)
    assert m["n"] == 3 and m["mean"] == pytest.approx(2.0) and m["lo"] <= 2.0 <= m["hi"]
    a = pd.DataFrame({"seed": [1, 2, 3, 4], "x": [1.0, 2.0, 3.0, 4.0]})
    b = pd.DataFrame({"seed": [1, 2, 3, 4], "x": [2.0, 3.0, 4.0, 5.0]})
    p = E.paired(a, b, "x", rng)
    assert p["n"] == 4 and p["diff"] == pytest.approx(-1.0) and p["lo"] == pytest.approx(-1.0) and p["hi"] < 0
    assert p["ratio"] == pytest.approx(-1.0 / 3.5)


def test_the_radio_layer_cells_run_on_a_pack():
    for rule in E.RADIO:
        row = E.run_one({"exp": "E63", "pack": "MB-2", "rule": rule, "key": f"MB-2;rule={rule}"}, 1)
        assert row["landings"] == 7 and row["delivered_kg"] > 0 and np.isfinite(row["urgent_delay_cens_h"])


def test_an_ablation_cell_runs_the_engine_rule_of_that_name_and_records_the_item_masses():
    cell = {"exp": "E63b", "pack": "MB-3", "rule": "marketplace_no_anticipate", "key": "MB-3;rule=marketplace_no_anticipate"}
    row = E.run_one(cell, 3)
    sim, s = _run(B.build(3)[0], dispatch.MECHANISMS["marketplace_no_anticipate"], 3)
    assert row["km_total"] == s["km_total"] and row["delivered_kg"] == s["delivered_kg"]
    m = E.item_masses(sim)
    assert row["filler_max_kg"] == m["filler_max_kg"] and m["single_max_kg"] == 2000.0
    assert m["items_above_single_kg"] >= sum(c.cls == "pressurized cargo module" for c in sim.all_cargo) > 0
    assert E._doc("E63b ", "E64  ").startswith("E63b A description") and "E64  " not in E._doc("E63  ", "E63b ")
