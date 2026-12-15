"""HaulNet (Phase 8, lunarsim/haulnet): the teacher's machinery, the numpy forward pass against the exported check
vectors, and the gate. The network itself is not trained here (tools/phase8/haulnet_train.py); the tests that need the
model file skip when it is not there."""
import copy
import json
import math
import os

import numpy as np
import pytest

from lunarsim import dispatch as D, p8 as P8
from lunarsim.config import library
from lunarsim.engine import Simulation
from lunarsim.haulnet import expert as X, features as F, infer as I

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = os.path.join(ROOT, "results", "haulnet", "haulnet-v1.json")
needs_model = pytest.mark.skipif(not os.path.isfile(MODEL), reason="no trained model (tools/phase8/haulnet_train.py)")


def _busy(m=6):
    sc = library()["P3-default"]
    return P8.all_on(sc.with_(landings_per_year={k: v * m for k, v in sc.landings_per_year.items()}))


def _same(a, b):
    return all(a[k] == b[k] or (a[k] != a[k] and b[k] != b[k]) for k in a)


# ---------------------------------------------------------------------------------------------------- machinery
def test_the_selector_that_always_takes_offer_zero_is_the_marketplace():
    for sc in (library()["P2-default"], _busy(3)):
        a = Simulation(sc, D.marketplace, seed=5)
        b = Simulation(sc, X.with_selector(lambda sim, cands, st: 0), seed=5)
        ra, rb = a.run(), b.run()
        assert _same(ra, rb)
        assert [(c.id, c.t_delivered) for c in a.all_cargo] == [(c.id, c.t_delivered) for c in b.all_cargo]


def test_clone_replays_like_a_deep_copy_and_leaves_the_original_alone():
    sim = Simulation(_busy(), D.marketplace, seed=3)
    sim.run_until(1500.0)
    before = [(c.id, c.t_delivered, c.t_picked) for c in sim.all_cargo]
    a, b = X.clone(sim), copy.deepcopy(sim)
    a.run_until(3000.0)
    b.run_until(3000.0)
    assert [(c.id, c.t_delivered) for c in a.all_cargo] == [(c.id, c.t_delivered) for c in b.all_cargo]
    assert [(c.id, c.t_delivered, c.t_picked) for c in sim.all_cargo] == before
    assert a.world is sim.world and a.sc is sim.sc                      # the unchanging parts are shared, not copied


def test_run_until_then_run_equals_run():
    sc = _busy(2)
    a = Simulation(sc, D.marketplace, seed=9).run()
    s = Simulation(sc, D.marketplace, seed=9)
    s.run_until(sc.horizon_h)
    s._advance_to(sc.horizon_h)
    s._finalise()
    assert _same(a, s.metrics.summary())


def test_window_cost_counts_waiting_inside_the_window_only():
    from lunarsim.entities import Cargo
    sim = Simulation(library()["P1-default"], D.marketplace, seed=1)
    sim.all_cargo = [Cargo(0, "A", 100, "PAD_A", "BASE", 0, 10.0, 1, "A", "x", t_delivered=14.0),     # 4 h, weight 5
                     Cargo(1, "A", 100, "PAD_A", "BASE", 0, 0.0, 2, "A", "x", t_delivered=30.0),      # 20 h in [5, 25]
                     Cargo(2, "A", 100, "PAD_A", "BASE", 0, 20.0, 3, "A", "x"),                       # 5 h, weight 0.1
                     Cargo(3, "A", 100, "PAD_A", "BASE", 0, 0.0, 1, "A", "x", t_delivered=4.0),       # before the window
                     Cargo(4, "A", 100, "PAD_A", "BASE", 0, 26.0, 1, "A", "x"),                       # after it
                     Cargo(5, "A", 100, "PAD_A", "BASE", 0, 6.0, 1, "A", "x", stranded=True)]         # never movable
    assert X.window_cost(sim, 5.0, 25.0) == pytest.approx(5 * 4 + 1 * 20 + 0.1 * 5)


def test_candidates_are_the_lowest_bids_one_per_vehicle_and_bundle():
    class V:
        def __init__(self, i): self.id = i
    class C:
        def __init__(self, i): self.id = i
    v0, v1, c0, c1 = V(0), V(1), C(0), C(1)
    offers = [(5.0, v0, [c0], ["B"]), (3.0, v1, [c0], ["B"]), (3.0, v0, [c1], ["B"]), (4.0, v1, [c0], ["B"]), (9.0, v1, [c1], ["B"])]
    got = X.candidates(offers, k=3)
    assert [F.offer_key(o) for o in got] == [(1, (0,)), (0, (1,)), (0, (0,))]      # ties keep the auction's order


def test_the_teacher_labels_a_decision_and_its_pick_is_never_worse_than_the_marketplaces():
    store = []
    sim = Simulation(_busy(), X.collector(store, np.random.default_rng(0), policy="expert", t_from=500.0, t_to=1500.0, min_gap=1e-6), seed=4)
    sim.run_until(1500.0)
    assert len(store) >= 5
    for d in store:
        assert d["y"][0] == 0.0 and len(d["y"]) == len(d["X"]) <= X.K_CAND and len(d["y"]) >= 2
        assert d["X"].shape[1] == F.N_OFFER and d["ctx"].shape == (F.N_CONTEXT,)
        assert np.all(np.isfinite(d["X"])) and np.all(np.isfinite(d["ctx"])) and np.all(np.isfinite(d["y"]))
        assert d["y"][d["chosen"]] <= 0.0                                         # by its own measure
        assert d["X"][0, 0] == 0.0 and d["X"][0, 1] == 0.0                        # offer 0: no bid gap, rank 0
        assert np.all(np.diff(d["X"][:, 0]) >= -1e-12)                            # sorted by bid
    assert any(d["chosen"] != 0 for d in store)


def test_forced_rollouts_are_reproducible():
    store = []
    sim = Simulation(_busy(), X.collector(store, np.random.default_rng(0), t_from=800.0, t_to=1000.0), seed=6)
    sim.run_until(1000.0)
    assert store
    c1 = X.rollout_cost(sim, [], 100.0)
    c2 = X.rollout_cost(sim, [], 100.0)
    assert c1 == c2 and math.isfinite(c1)


def test_job_outcomes_join_the_engine_log():
    rows = []
    sim = Simulation(_busy(), X.job_recorder(rows, D.MECHANISMS["marketplace_no_night"]), seed=2)
    sim.p8_job_log = []
    sim.run()
    out = X.join_outcomes(rows, sim.p8_job_log)
    assert len(out) > 200 and len(out) <= len(sim.p8_job_log)
    r = np.array([o["ratio"] for o in out])
    assert np.all(r >= 1.0 - 1e-9)                                                # a job is never shorter than its plan
    assert sum(o["night"] for o in out) == sum(1 for j in sim.p8_job_log if j["night_h"] > 0 and j["team"] == 1)
    assert all(o["x"].shape == (F.N_OFFER,) for o in out)


# ---------------------------------------------------------------------------------------------------- the model
@needs_model
def test_numpy_forward_reproduces_the_check_vectors():
    doc = json.load(open(MODEL, encoding="utf-8"))
    net = I.HaulNet(doc)
    assert list(doc["features"]["offer"]) == list(F.OFFER_FEATURES)
    assert list(doc["features"]["context"]) == list(F.CONTEXT_FEATURES)
    assert net.n_params == doc["params"] < 200_000
    assert len(doc["check"]) >= 3
    for c in doc["check"]:
        out = net.forward(np.array(c["ctx"]), np.array(c["X"]))
        assert np.allclose(out["adv_mean"], c["adv_mean"], atol=1e-6)
        assert np.allclose(out["adv_std"], c["adv_std"], atol=1e-6)
        assert np.allclose(out["eta"], c["eta"], atol=1e-6) and np.allclose(out["risk"], c["risk"], atol=1e-6)
        pick, info = net.decide(np.array(c["ctx"]), np.array(c["X"]))
        assert (pick, info["wanted"], info["handed_back"]) == (c["pick"], c["wanted"], c["handed_back"])
        assert np.all(out["eta"][:, 0] <= out["eta"][:, 1]) and np.all(out["eta"][:, 1] <= out["eta"][:, 2])
        assert np.all((out["risk"] >= 0) & (out["risk"] <= 1))


@needs_model
def test_a_gate_that_never_opens_is_the_marketplace_and_the_gate_only_ever_hands_back():
    from lunarsim.haulnet.mechanism import haulnet
    doc = json.load(open(MODEL, encoding="utf-8"))
    shut = copy.deepcopy(doc)
    shut["gate"]["margin"] = 1e9
    sc = _busy(3)
    a = Simulation(sc, D.marketplace, seed=7).run()
    st = {}
    b = Simulation(sc, haulnet(I.HaulNet(shut), stats=st), seed=7).run()
    assert _same(a, b) and st["changed"] == 0 and st["with_choice"] > 0
    g, u = {}, {}
    Simulation(sc, haulnet(I.HaulNet(doc), stats=g), seed=7).run()
    Simulation(sc, haulnet(I.HaulNet(doc), gated=False, stats=u), seed=7).run()
    assert g["changed"] + g["handed_back"] == g["wanted_other"]                  # every wish is granted or handed back
    assert u["handed_back"] == 0 and u["changed"] == u["wanted_other"]


@needs_model
def test_one_offer_is_never_a_choice():
    net = I.HaulNet.load(MODEL)
    pick, info = net.decide(np.zeros(F.N_CONTEXT), np.zeros((1, F.N_OFFER)))
    assert pick == 0 and not info["handed_back"]
