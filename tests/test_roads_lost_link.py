"""B-123 (PR #6): the lost-link ladder driven in the engine (lunarsim/atc/roads.py RoadLayer.lost_link, opt-in
Scenario.p5["roads"]["lost_link"]) and the mid-job abort (lunarsim/engine.py Simulation._abort_job)."""
import math, os, sys, warnings
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import pytest

from lunarsim import Simulation
from lunarsim.atc import p5 as P5, regimes as G
from lunarsim.engine import Job
from lunarsim.entities import Cargo

PLUME = {"keepout_km": 1.0, "standdown_h": 0.75, "shelter": "auto"}
ROADS = {"mode": "atc", "single_share": 0.15, "bay_km": 1.0}
T_HOLD = 600.0 / 3600.0
H = 2.5                                  # antenna height of the rover the hand-built cases use (CARGO_FLEX)


def make(lost_link="absent", horizon=24.0 * 45, seed=1, k=2.806, regime="C_AUCTION", fixpoint=True):
    sc = P5.build("3eq", k=k, team_lift_share=0.10).with_(plume=PLUME, horizon_h=horizon)
    roads = dict(ROADS)
    if lost_link != "absent":
        roads["lost_link"] = lost_link
    sc = sc.with_(p5=dict(sc.p5, dispatch_fixpoint=fixpoint, roads=roads))
    return Simulation(sc, G.mechanism(regime), seed=seed, mech_kwargs={"loss": 0.10, "start_year": 2028})


def run(sim):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return sim.run()


def same(a, b):
    assert set(a) == set(b)
    for k in a:
        x, y = a[k], b[k]
        assert x == y or (isinstance(x, float) and isinstance(y, float) and math.isnan(x) and math.isnan(y)), k


# ------------------------------------------------------------------------------------------------ default off
def test_default_off_changes_nothing(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("the abort path ran without the option")
    monkeypatch.setattr(Simulation, "_abort_job", boom)
    a_sim, b_sim = make(), make(None)
    a, b = run(a_sim), run(b_sim)
    same(a, b)
    assert not any(k.startswith("road_ll") for k in a)
    assert a_sim.roads._ll is None and b_sim.roads._ll is None and a_sim._ll_held == []
    assert all(len(s) == 5 for segs in a_sim.atc.plans.values() for s in segs)


def test_option_is_validated():
    with pytest.raises(ValueError):
        make({"mode": "always"})
    with pytest.raises(ValueError):
        make({"mode": "unplanned", "hold_s": 10})
    with pytest.raises(ValueError):
        make({"mode": "unplanned", "return_speed_factor": 0.0})


# ------------------------------------------------------------------------------------------------ hand-built cases
def _layer(mode, flags):
    """A road layer with hand-made link flags: {leg key: [bool per sample]} and {"site:X": bool}."""
    sim = make({"mode": mode})
    rl = sim.roads
    v = next(u for u in sim.vehicles if u.cls.name == "CARGO_FLEX")
    assert G.antenna_m(v) == H
    for k, f in flags.items():
        rl._ll_flags[(k, H)] = f
    return sim, rl, v


def _job(sim, v, origin, route, filed, actual=None):
    items = [Cargo(9000 + i, "A", 100.0, origin, d, 0.0, 0.0, 2, "A", "equipment") for i, d in enumerate(route)]
    sim.waiting.extend(items)
    job = Job([v], items, list(route))
    sim._last_segments = {v.id: [list(s) for s in (actual or filed)]}
    sim.roads._ll_filed = {v.id: [list(s) for s in filed]}
    return job, items


GAP = {"CONSTR->ISRU": [True] * 10 + [False] * 10 + [True] * 10, "site:CONSTR": True, "site:ISRU": True}


def test_replay_retry_cuts_a_gap_longer_than_the_hold():
    sim, rl, v = _layer("replay_retry", GAP)
    v.location = "CONSTR"
    plan = [["CONSTR", "CONSTR", 0.0, 0.5, 0.0], ["CONSTR", "ISRU", 0.5, 3.5, 100.0], ["ISRU", "ISRU", 3.5, 3.7, 100.0]]
    job, items = _job(sim, v, "CONSTR", ["ISRU"], plan)
    ab = rl.lost_link(sim, job, 0.0)
    assert ab is not None
    assert ab["t_loss"] == pytest.approx(1.5) and ab["t_decide"] == pytest.approx(1.5 + T_HOLD)
    assert ab["t_release"] == pytest.approx(1.5 + 1.0)                     # the lease, from the loss
    i = ab["vehicles"][v.id]
    # the hold is driven (10 min), retraced at half speed (20 min), then 1 h back along the first third of the leg
    assert i["site"] == "CONSTR" and i["returned"]
    assert i["t_free"] == pytest.approx(1.5 + T_HOLD + 2 * T_HOLD + 1.0)
    assert i["return_h"] == pytest.approx(2 * T_HOLD + 1.0)
    L = sim._leg_km(v, "CONSTR", "ISRU")
    f_dec = (1.0 + T_HOLD) / 3.0
    assert i["km"] == pytest.approx(L * (f_dec + (f_dec - 1 / 3) + 1 / 3)) and i["km_empty"] == 0.0
    assert ab["delivered"] == [] and [(c.id, on) for c, on in ab["returned"]] == [(items[0].id, True)]
    assert rl.m["ll_returns"] == 1 and rl.m["ll_reauctioned_items"] == 1 and rl.m["ll_aborted_jobs"] == 1
    assert rl.m["ll_return_h"] == pytest.approx(2 * T_HOLD + 1.0)
    segs = i["segments"]                                                   # out, back through the gap, back to the site
    assert segs[-1][5] == pytest.approx((1 / 3, 0.0)) and segs[-2][5][0] == pytest.approx(f_dec)
    assert all(a[3] == pytest.approx(b[2]) for a, b in zip(segs[:-1], segs[1:]))


def test_a_gap_shorter_than_the_hold_is_driven_through():
    sim, rl, v = _layer("replay_retry", GAP)
    plan = [["CONSTR", "ISRU", 0.0, 0.3, 100.0], ["ISRU", "ISRU", 0.3, 0.5, 100.0]]      # 6 min out of view
    job, _ = _job(sim, v, "CONSTR", ["ISRU"], plan)
    assert rl.lost_link(sim, job, 0.0) is None and rl.m["ll_aborted_jobs"] == 0


def test_unplanned_leaves_a_filed_gap_alone_and_replay_retry_does_not():
    plan = [["CONSTR", "ISRU", 0.0, 3.0, 100.0], ["ISRU", "ISRU", 3.0, 3.2, 100.0]]      # 1 h out of view, as filed
    sim, rl, v = _layer("unplanned", GAP)
    job, _ = _job(sim, v, "CONSTR", ["ISRU"], plan)
    assert rl.lost_link(sim, job, 0.0) is None
    sim, rl, v = _layer("replay_retry", GAP)
    job, _ = _job(sim, v, "CONSTR", ["ISRU"], plan)
    assert rl.lost_link(sim, job, 0.0) is not None


VIA = {"DEPOT->PAD_B@1": [True] * 20 + [False] * 10, "PAD_B@1->BASE": [False] * 10 + [True] * 20,
       "site:DEPOT": True, "site:PAD_B": False, "site:BASE": True}


def _via(wait_h):
    """DEPOT -> PAD_B (out of view) -> BASE, with a wait at PAD_B the filed plan does not have."""
    filed = [["DEPOT", "PAD_B", 0.0, 3.0, 0.0], ["PAD_B", "PAD_B", 3.0, 3.5, 0.0], ["PAD_B", "BASE", 3.5, 6.5, 100.0],
             ["BASE", "BASE", 6.5, 6.7, 100.0]]
    w = wait_h
    actual = [["DEPOT", "PAD_B", 0.0, 3.0, 0.0], ["PAD_B", "PAD_B", 3.0, 3.0 + w, 0.0], ["PAD_B", "PAD_B", 3.0 + w, 3.5 + w, 0.0],
              ["PAD_B", "BASE", 3.5 + w, 6.5 + w, 100.0], ["BASE", "BASE", 6.5 + w, 6.7 + w, 100.0]]
    return filed, actual


def test_unplanned_cuts_only_a_hold_inside_the_gap_longer_than_t_hold():
    filed, actual = _via(0.1)                                              # 6 min late: inside T_hold
    sim, rl, v = _layer("unplanned", VIA)
    v.location = "DEPOT"
    job, _ = _job(sim, v, "PAD_B", ["BASE"], filed, actual)
    assert rl.lost_link(sim, job, 0.0) is None
    filed, actual = _via(1.0)                                              # an hour's wait at the pad, out of view
    sim, rl, v = _layer("unplanned", VIA)
    v.location = "DEPOT"
    job, items = _job(sim, v, "PAD_B", ["BASE"], filed, actual)
    ab = rl.lost_link(sim, job, 0.0)
    filed_len = 1.0 + 0.5 + 1.0                                            # last third in, loading, first third out
    assert ab["t_loss"] == pytest.approx(2.0) and ab["t_decide"] == pytest.approx(2.0 + filed_len + T_HOLD)
    assert ab["t_release"] == pytest.approx(2.0 + filed_len + 1.0)         # the lease counts from the filed exit
    i = ab["vehicles"][v.id]
    # legs to and from a pad are keyed with the standoff ("PAD_B@1"); it drove 1 h in, left the pad at 4.5 h
    drove = 1.0 + (ab["t_decide"] - 4.5)
    assert i["site"] == "DEPOT" and i["t_free"] == pytest.approx(ab["t_decide"] + drove / 0.5 + 2.0)
    assert [on for _, on in ab["returned"]] == [True] and rl.ll_log[0]["pad"] == "PAD_B"
    assert rl.m["ll_items_not_at_origin"] == 1                             # on board, and the vehicle is back at DEPOT


def test_unplanned_ignores_a_plan_that_ends_out_of_view():
    flags = {"DEPOT->PSR": [True] * 10 + [False] * 20, "site:DEPOT": True, "site:PSR": False}
    filed = [["DEPOT", "PSR", 0.0, 3.0, 100.0], ["PSR", "PSR", 3.0, 3.2, 100.0]]
    actual = [["DEPOT", "DEPOT", 0.0, 2.0, 100.0], ["DEPOT", "PSR", 2.0, 5.0, 100.0], ["PSR", "PSR", 5.0, 9.2, 100.0]]
    sim, rl, v = _layer("unplanned", flags)
    job, _ = _job(sim, v, "DEPOT", ["PSR"], filed, actual)
    assert rl.lost_link(sim, job, 0.0) is None
    sim, rl, v = _layer("replay_retry", flags)
    job, _ = _job(sim, v, "DEPOT", ["PSR"], filed, actual)
    assert rl.lost_link(sim, job, 0.0) is not None


def test_the_authorised_retry_is_not_cut_again():
    sim, rl, v = _layer("replay_retry", GAP)
    plan = [["CONSTR", "ISRU", 0.0, 3.0, 100.0], ["ISRU", "ISRU", 3.0, 3.2, 100.0]]
    job, items = _job(sim, v, "CONSTR", ["ISRU"], plan)
    items[0].ll_returns = 1
    assert rl.lost_link(sim, job, 0.0) is None
    assert rl.m["ll_authorised_jobs"] == 1 and rl.m["ll_aborted_jobs"] == 0


def test_items_unloaded_before_the_decision_are_delivered():
    flags = {"CONSTR->BASE": [True] * 30, "BASE->ISRU": [True] * 10 + [False] * 20, "site:CONSTR": True,
             "site:BASE": True, "site:ISRU": False}
    plan = [["CONSTR", "BASE", 0.0, 1.0, 200.0], ["BASE", "BASE", 1.0, 1.2, 200.0], ["BASE", "ISRU", 1.2, 4.2, 100.0],
            ["ISRU", "ISRU", 4.2, 4.4, 100.0]]
    sim, rl, v = _layer("replay_retry", flags)
    job, items = _job(sim, v, "CONSTR", ["BASE", "ISRU"], plan)
    ab = rl.lost_link(sim, job, 0.0)
    assert [(c.dest, t) for c, t in ab["delivered"]] == [("BASE", pytest.approx(1.2))]
    assert [c.dest for c, _ in ab["returned"]] == ["ISRU"] and ab["vehicles"][v.id]["site"] == "BASE"


def test_abort_in_the_engine_releases_the_items_at_the_lease():
    sim, rl, v = _layer("replay_retry", GAP)
    v.location = "CONSTR"
    plan = [["CONSTR", "CONSTR", 0.0, 0.5, 0.0], ["CONSTR", "ISRU", 0.5, 3.5, 100.0], ["ISRU", "ISRU", 3.5, 3.7, 100.0]]
    job, items = _job(sim, v, "CONSTR", ["ISRU"], plan)
    c = items[0]
    c.t_ready = -5.0
    ab = rl.lost_link(sim, job, 0.0)
    sim.sc = sim.sc.with_(failures=False, night_fraction=0.0)
    n_wait = len(sim.waiting)
    sim._abort_job(job, ab, km_plan=sim._leg_km(v, "CONSTR", "ISRU"), e_wh_plan=1000.0, demand=sim.operator_demand(v))
    t_free = ab["vehicles"][v.id]["t_free"]
    assert v.location == "CONSTR" and v.busy_until == pytest.approx(t_free)
    assert c not in sim.waiting and c in sim._ll_held and len(sim.waiting) == n_wait - 1
    assert c.t_delivered is None and c.t_ready == -5.0 and c.ll_returns == 1
    rel = [(t, p) for (t, _, kind, p) in sim.events if kind == "RELEASE"]
    assert rel == [(pytest.approx(max(ab["t_release"], t_free)), c)]       # on board: not before the vehicle is back
    assert sim.metrics.delivered_items == 0 and sim.metrics.jobs == 1
    plan_now = sim.atc.plans[v.id] if sim.atc is not None else sim._last_segments[v.id]
    assert plan_now[-1][:2] == ["CONSTR", "CONSTR"]


# ------------------------------------------------------------------------------------------------ whole runs
@pytest.mark.parametrize("mode", ["replay_retry", "unplanned"])
def test_no_item_is_lost_or_duplicated(mode):
    sim = make({"mode": mode})
    released = []
    push = sim._push

    def spy(t, kind, payload):
        if kind == "RELEASE":
            released.append((t, payload))
        return push(t, kind, payload)
    sim._push = spy
    out = run(sim)
    ac = sim.all_cargo
    where = {}
    for name, group in (("waiting", sim.waiting), ("pending", sim.pending), ("held", sim._ll_held)):
        for c in group:
            assert id(c) not in where, "an item is in two lists"
            where[id(c)] = name
    done = [c for c in ac if c.t_delivered is not None]
    assert not any(id(c) in where for c in done)
    lost = [c for c in ac if getattr(c, "lost", False)]
    assert len(done) + len(where) + len(lost) == len(ac)
    assert out["delivered_items"] == len(done)
    assert out["delivered_kg"] == pytest.approx(sum(c.mass_kg for c in done))
    assert out["backlog_kg"] + out["stranded_kg"] == pytest.approx(
        sum(c.mass_kg for c in sim.waiting + sim._ll_held))
    assert out["road_ll_reauctioned_items"] == len(released)
    assert out["road_ll_aborted_jobs"] == len(sim.roads.ll_log)
    for t, c in released:                                                  # back in the pool no sooner than the lease
        e = min((e for e in sim.roads.ll_log if e["t_loss"] <= t), key=lambda e: abs(t - e["t_loss"] - 1.0))
        assert t >= e["t_loss"] + 1.0 - 1e-9
    if mode == "replay_retry":
        assert out["road_ll_aborted_jobs"] > 0 and out["road_ll_authorised_jobs"] > 0
        assert max(getattr(c, "ll_returns", 0) for c in ac) == 1           # one authorised retry: never cut twice
    assert all(v.location in sim.world.names for v in sim.vehicles)


def test_a_run_with_the_option_is_repeatable():
    a, b = run(make({"mode": "replay_retry"}, horizon=24.0 * 20)), run(make({"mode": "replay_retry"}, horizon=24.0 * 20))
    same(a, b)
