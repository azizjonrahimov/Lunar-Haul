"""Phase 8, engine revision 8 (Scenario.p8, lunarsim/p8.py): one test per correction, each showing the published
(revision 7) value beside the corrected one, plus the switch (p8 unset = revision 8 since Phase 10; {"fixes": []} or
LUNARSIM_ENGINE_REV=7 = revision 7) and conservation under every fix.
docs/phase8/BACKEND_PLAN.md section 2.2."""
import math

import numpy as np
import pytest

from lunarsim import dispatch as D, p8 as P8
from lunarsim.config import library, scenario_from_dict, scenario_to_dict
from lunarsim.engine import Job, Simulation
from lunarsim.entities import Cargo
from lunarsim.formats import load_schema
from lunarsim.phase3 import DrivingModel
from lunarsim.scenario import LUNAR_CYCLE_H, Scenario

NIGHT = 0.15 * LUNAR_CYCLE_H
NS = 0.85 * LUNAR_CYCLE_H           # first night start


def _sc(fix=None, **kw):
    base = dict(landings_per_year={"CLPS": 0}, failures=False, other_duty_share=0.0, night_fraction=0.15,
                fleet=[("NASA", "LTV", "supervised", "A")], n_operators=4)
    base.update(kw)
    sc = Scenario(name="p8-test", **base)
    # fix None: the published engine (revision 7), stated explicitly since p8 unset is revision 8
    return sc.with_(p8={"fixes": [] if fix is None else (fix if fix == "all" else [fix])})


def _sim(fix=None, **kw):
    return Simulation(_sc(fix, **kw), D.marketplace, seed=1)


def _cargo(sim, cid, mass, origin, dest, prio=2, cls="equipment", t_ready=0.0):
    c = Cargo(cid, "NASA", mass, origin, dest, 0.0, t_ready, prio, "A", cls)
    sim.all_cargo.append(c)
    sim.waiting.append(c)
    sim.metrics.ready_kg += mass
    return c


# ---------------------------------------------------------------------------------------------------- switch
def _same(a, b):
    return all(a[k] == b[k] or (a[k] != a[k] and b[k] != b[k]) for k in a)


def test_p8_none_is_revision_8_and_empty_is_the_published_engine(monkeypatch):
    sc = library()["P2-default"]
    monkeypatch.delenv(P8.ENV, raising=False)
    a = Simulation(sc, D.marketplace, seed=4).run()
    b = Simulation(P8.all_on(sc), D.marketplace, seed=4).run()
    c = Simulation(sc.with_(p8={"fixes": []}), D.marketplace, seed=4).run()
    assert _same(a, b) and not _same(a, c)
    assert _same(c, Simulation(sc.with_(p8={"fixes": "none"}), D.marketplace, seed=4).run())
    assert _same(c, Simulation(P8.rev7(sc), D.marketplace, seed=4).run())
    assert P8.engine_rev(sc) == "8" and P8.engine_rev(P8.rev7(sc)) == "7"
    assert P8.engine_rev(sc.with_(p8={"fixes": ["battery"]})) == "8-partial"
    monkeypatch.setenv(P8.ENV, "7")                              # reproducing Phases 1-7 without touching a runner
    assert _same(c, Simulation(sc, D.marketplace, seed=4).run())
    assert P8.fixes(P8.all_on(sc)) == frozenset(P8.FIXES)       # an explicit p8 wins over the environment
    monkeypatch.setenv(P8.ENV, "9")
    with pytest.raises(ValueError, match="must be 7 or 8"):
        P8.fixes(sc)
    assert "p8" not in scenario_to_dict(sc)                      # opt-in fields are written only when set


def test_p8_block_round_trips_and_validates():
    import jsonschema
    sc = P8.all_on(library()["P2-default"])
    d = scenario_to_dict(sc)
    assert d["p8"] == {"fixes": "all"} and scenario_from_dict(d).p8 == {"fixes": "all"}
    jsonschema.validate(d, load_schema("scenario-v1"))
    assert P8.fixes(sc) == frozenset(P8.FIXES) and len(P8.FIXES) == 12
    with pytest.raises(ValueError, match="unknown p8 fixes"):
        P8.fixes(sc.with_(p8={"fixes": ["nope"]}))
    with pytest.raises(ValueError, match="unknown p8 keys"):
        P8.fixes(sc.with_(p8={"fix": "all"}))


# ---------------------------------------------------------------------------------------------------- battery
def test_battery_no_energy_from_nowhere():
    out = {}
    for fix in (None, "battery"):
        sim = _sim(fix, night_fraction=0.0)
        v = sim.vehicles[0]
        c = _cargo(sim, 0, 500.0, "PAD_A", "SCI_1")
        need = sim.job_plan(Job([v], [c], [c.dest]), 0.0)[3]
        v.battery_wh = 0.25 * need                               # three quarters of the trip must be charged first
        sim._start_job(Job([v], [c], [c.dest]))
        out[fix] = (v.battery_wh, v.busy_until, need, v.cls.battery_wh, v.cls.charge_kw)
    b7, end7, need, cap, kw = out[None]
    b8, end8, _, _, _ = out["battery"]
    assert b7 == pytest.approx(cap - need)                       # published: a full pack credited after a part charge
    assert b8 == pytest.approx(0.0)                              # corrected: charged 0.75 need, used need
    assert end7 == pytest.approx(end8)                           # the charging time itself was right


def test_battery_team_charges_in_parallel():
    ends = {}
    for fix in (None, "battery"):
        sim = _sim(fix, night_fraction=0.0, fleet=[("NASA", "LTV", "supervised", "A"), ("CoA", "LTV", "supervised", "A")])
        c = _cargo(sim, 0, 2500.0, "PAD_A", "BASE")
        job = Job(list(sim.vehicles), [c], [c.dest])
        dur, _, _, e_wh, _ = sim.job_plan(job, 0.0)
        for v in sim.vehicles:
            v.battery_wh = 0.0
        sim._start_job(job)
        ends[fix] = (sim.vehicles[0].busy_until - dur, e_wh / 2 / (sim.vehicles[0].cls.charge_kw * 1000.0))
    assert ends[None][0] == pytest.approx(2 * ends[None][1])     # published: the two charge times were added
    assert ends["battery"][0] == pytest.approx(ends["battery"][1])


# ---------------------------------------------------------------------------------------------------- hours
def _dusk_job(fix, autonomy="teleop"):
    """A single job that starts half an hour before the night, so the (solar) vehicle hibernates."""
    sim = _sim(fix, fleet=[("NASA", "LTV", autonomy, "A")])
    sim.t = NS - 0.5
    v = sim.vehicles[0]
    c = _cargo(sim, 0, 500.0, "PAD_A", "SCI_1", t_ready=sim.t)
    job = Job([v], [c], [c.dest])
    plan_h = sim.job_plan(job, sim.t)[0]
    sim._start_job(job)
    return sim, v, c, plan_h


def test_operator_hours_stop_when_the_rover_goes_dormant():
    s7, v7, _, plan = _dusk_job(None)
    s8, v8, _, _ = _dusk_job("operator_hours")
    assert plan > 0.5 and s7.metrics.night_strandings == s8.metrics.night_strandings == 1
    assert s7.metrics.operator_hours == pytest.approx(plan + NIGHT)      # published: 106 h at the console of a dormant rover
    assert s8.metrics.operator_hours == pytest.approx(plan)
    assert v7.busy_until == pytest.approx(v8.busy_until)                 # the vehicle itself is busy just as long
    assert s7.op_jobs[-1][0] == pytest.approx(v7.busy_until)
    assert s8.op_jobs[-1][0] == pytest.approx(s8.t + plan)               # the operator is free once it sleeps
    assert s8.metrics.revenue_by_owner["NASA"] < s7.metrics.revenue_by_owner["NASA"]


def test_driving_hours_exclude_charging():
    hrs = {}
    for fix in (None, "driving_hours"):
        sim = _sim(fix, night_fraction=0.0)
        v = sim.vehicles[0]
        c = _cargo(sim, 0, 500.0, "PAD_A", "SCI_1")
        job = Job([v], [c], [c.dest])
        plan, _, _, need, _ = sim.job_plan(job, 0.0)
        v.battery_wh = 0.0
        sim._start_job(job)
        hrs[fix] = (v.hours_driving, plan, need / (v.cls.charge_kw * 1000.0))
    assert hrs[None][0] == pytest.approx(hrs[None][1] + hrs[None][2])    # published: charging counted as driving
    assert hrs["driving_hours"][0] == pytest.approx(hrs["driving_hours"][1])


def test_multi_night_one_night_per_night_start():
    res = {}
    for fix in (None, "multi_night"):
        sim = _sim(fix)
        v = sim.vehicles[0]
        c = _cargo(sim, 0, 500.0, "PAD_A", "BASE")
        sim.job_plan = lambda job, t, realize=False: (1500.0, 5.0, 2.0, 1000.0, False)     # a 1,500 h job
        sim._last_segments = {}
        sim._start_job(Job([v], [c], [c.dest]))
        res[fix] = (v.busy_until, sim.metrics.night_strandings)
    assert res[None] == (pytest.approx(1500.0 + NIGHT), 1)               # published: one night, whatever the length
    assert res["multi_night"] == (pytest.approx(1500.0 + 2 * NIGHT), 2)  # 602 h and 1,311 h: two night starts


# ---------------------------------------------------------------------------------------------------- delivery
def test_delivery_time_is_the_stops_own_unloading():
    got = {}
    for fix in (None, "delivery_times"):
        sim = _sim(fix, night_fraction=0.0)
        v = sim.vehicles[0]
        a = _cargo(sim, 0, 300.0, "PAD_A", "DEPOT")
        b = _cargo(sim, 1, 300.0, "PAD_A", "PSR")
        job = Job([v], [a, b], ["DEPOT", "PSR"])
        dur = sim.job_plan(job, 0.0)[0]
        segs = [list(s) for s in sim._last_segments[v.id]]
        sim._start_job(job)
        unload_a = next(s[3] for s in segs if s[0] == s[1] == "DEPOT")
        got[fix] = (a.t_delivered, b.t_delivered, dur, unload_a)
    a7, b7, dur, unload_a = got[None]
    a8, b8, _, _ = got["delivery_times"]
    assert a7 == pytest.approx(dur / 2)                          # published: half the job, wherever the stop is
    assert a8 == pytest.approx(unload_a) and abs(a8 - a7) > 1e-3     # the plan's own time, not half the job
    assert b7 == pytest.approx(dur) and b8 == pytest.approx(dur)


def test_a_stop_reached_before_nightfall_is_delivered_before_the_night():
    got = {}
    for fix in (None, "delivery_times"):
        sim = _sim(fix)
        v = sim.vehicles[0]
        a = _cargo(sim, 0, 300.0, "PAD_A", "DEPOT")
        b = _cargo(sim, 1, 300.0, "PAD_A", "PSR")
        job = Job([v], [a, b], ["DEPOT", "PSR"])
        dur = sim.job_plan(job, 0.0)[0]
        unload_a = next(s[3] for s in sim._last_segments[v.id] if s[0] == s[1] == "DEPOT")
        sim.t = NS - (unload_a + dur) / 2                        # dusk falls between the two stops
        for c in (a, b):
            c.t_ready = sim.t
        sim._start_job(job)
        got[fix] = (a.t_delivered, b.t_delivered, v.busy_until)
    assert got[None][0] > NS + 0.4 * NIGHT                       # published: the first item "arrives" mid-night
    assert got["delivery_times"][0] < NS                         # corrected: unloaded before dusk
    assert got["delivery_times"][1] == pytest.approx(got["delivery_times"][2]) and got[None][2] == pytest.approx(got["delivery_times"][2])


# ---------------------------------------------------------------------------------------------------- energy
def test_load_energy_follows_the_mass_on_board():
    e = {}
    for fix in (None, "load_energy"):
        sim = _sim(fix, night_fraction=0.0)
        v = sim.vehicles[0]
        a = Cargo(0, "NASA", 700.0, "PAD_A", "DEPOT", 0, 0, 2, "A", "equipment")
        b = Cargo(1, "NASA", 700.0, "PAD_A", "PSR", 0, 0, 2, "A", "equipment")
        r = Cargo(2, "NASA", 150.0, "PSR", "PAD_A", 0, 0, 3, "A", "return")
        e[fix] = (sim.job_plan(Job([v], [a, b], ["DEPOT", "PSR"]), 0.0)[3],
                  sim.job_plan(Job([v], [a], ["DEPOT"]), 0.0)[3],
                  sim.job_plan(Job([v], [b], ["PSR"], backhaul=[r]), 0.0)[3])
    assert e["load_energy"][0] < e[None][0]                      # the second leg carries half the load
    assert e["load_energy"][1] == pytest.approx(e[None][1])      # one stop: nothing changes
    assert e["load_energy"][2] < e[None][2]                      # 150 kg back is +6 %, not a flat +30 %


def test_reposition_uses_energy_an_operator_and_the_fault_clock():
    out = {}
    for fix in (None, "reposition_costs"):
        sim = _sim(fix, night_fraction=0.0, fleet=[("NASA", "LTV", "teleop", "A")])
        v = sim.vehicles[0]
        assert sim._reposition(v, "PAD_A")
        out[fix] = (v.cls.battery_wh - v.battery_wh, sim.metrics.energy_kwh, sim.metrics.operator_hours, len(sim.op_jobs))
    assert out[None] == (0.0, 0.0, 0.0, 0)                       # published: a free drive
    used, kwh, op_h, booked = out["reposition_costs"]
    assert used > 0 and kwh == pytest.approx(used / 1000.0) and op_h > 0 and booked == 1
    sim = _sim("reposition_costs", night_fraction=0.0, fleet=[("NASA", "LTV", "teleop", "A")], n_operators=1)
    sim.op_jobs.append((99.0, 1.0))                              # the only operator is busy
    assert not sim._reposition(sim.vehicles[0], "PAD_A")


def test_idle_charge_needs_light_or_a_charger():
    left = {}
    for fix in (None, "idle_charge"):
        for site in ("SCI_1", "DEPOT"):
            sim = _sim(fix)
            v = sim.vehicles[0]
            v.location, v.battery_wh = site, 0.0
            sim.t = NS + 1.0                                     # one hour into the night
            sim._advance_to(NS + 3.0)
            left[(fix, site)] = v.battery_wh
    assert left[(None, "SCI_1")] == pytest.approx(10_000.0)      # published: 2 h at 5 kW in the dark, far from power
    assert left[("idle_charge", "SCI_1")] == 0.0
    assert left[("idle_charge", "DEPOT")] == pytest.approx(10_000.0)
    sim = _sim("idle_charge")
    assert sim._lit_hours(NS - 2.0, NS + 5.0, "SCI_1") == pytest.approx(2.0)
    assert sim._lit_hours(0.0, 3 * LUNAR_CYCLE_H, "SCI_1") == pytest.approx(3 * 0.85 * LUNAR_CYCLE_H)


# ---------------------------------------------------------------------------------------------------- dispatch
def _dispatch(sim):
    sim._dispatch_serial = getattr(sim, "_dispatch_serial", 0) + 1
    return D.marketplace(sim, list(sim.waiting), sim.free_vehicles(), anticipate=False, consolidate=False)


def test_bundle_shrink_takes_what_fits_before_dark():
    jobs = {}
    for fix in (None, "bundle_shrink"):
        sim = _sim(fix)
        v = sim.vehicles[0]
        v.location = "PAD_A"
        a = _cargo(sim, 0, 300.0, "PAD_A", "DEPOT", prio=1)
        b = _cargo(sim, 1, 300.0, "PAD_A", "PSR", prio=3)
        h_a = sim.job_plan(Job([v], [a], ["DEPOT"]), 0.0)[0]
        h_ab = sim.job_plan(Job([v], [a, b], ["DEPOT", "PSR"]), 0.0)[0]
        h_b = sim.job_plan(Job([v], [b], ["PSR"]), 0.0)[0]
        assert h_a < h_b < h_ab
        sim.t = NS - (h_a + h_b) / 2                             # only the short trip ends before dark
        jobs[fix] = [[c.id for c in j.items] for j in _dispatch(sim)]
    assert jobs[None] == []                                      # published: the vehicle sat out the call
    assert jobs["bundle_shrink"] == [[0]]


def test_night_backhaul_is_dropped_if_it_runs_into_the_dark():
    got = {}
    for fix in (None, "night_backhaul"):
        sim = _sim(fix)
        v = sim.vehicles[0]
        v.location = "PAD_A"
        a = _cargo(sim, 0, 300.0, "PAD_A", "PSR")
        r = _cargo(sim, 1, 100.0, "PSR", "PAD_A", prio=3, cls="return")
        h_out = sim.job_plan(Job([v], [a], ["PSR"]), 0.0)[0]
        h_all = sim.job_plan(Job([v], [a], ["PSR"], backhaul=[r]), 0.0)[0]
        sim.t = NS - (h_out + h_all) / 2
        js = _dispatch(sim)
        assert len(js) == 1
        got[fix] = [c.id for c in js[0].backhaul]
    assert got[None] == [1] and got["night_backhaul"] == []


def test_backhaul_pack_chooses_the_pad_first():
    kg = {}
    for fix in (None, "backhaul_pack"):
        sim = _sim(fix, night_fraction=0.0)
        v = sim.vehicles[0]
        v.location = "PAD_A"
        _cargo(sim, 0, 300.0, "PAD_A", "BASE")
        _cargo(sim, 1, 100.0, "BASE", "PAD_B", prio=3, cls="return", t_ready=-3.0)      # the oldest, for the other pad
        _cargo(sim, 2, 900.0, "BASE", "PAD_A", prio=3, cls="return", t_ready=-2.0)
        _cargo(sim, 3, 500.0, "BASE", "PAD_A", prio=3, cls="return", t_ready=-1.0)
        js = [j for j in _dispatch(sim) if j.items and j.items[0].id == 0]
        kg[fix] = sum(c.mass_kg for c in js[0].backhaul)
    assert kg[None] == 100.0                                     # published: packed 1,500 kg, kept the 100 kg
    assert kg["backhaul_pack"] == 1400.0


# ---------------------------------------------------------------------------------------------------- tables
def test_teleop_rtt_between_two_columns_is_interpolated():
    dm = DrivingModel.__new__(DrivingModel)
    dm.rtts, dm._cache = [0.0, 4.0, 6.0, 8.0], {}
    cols = {"4": {"mu_t": 0.0, "s_t": 0.2, "mu_e": 1.0, "s_e": 0.1, "lam": 0.2, "km": 3.0},
            "6": {"mu_t": 0.4, "s_t": 0.4, "mu_e": 1.2, "s_e": 0.3, "lam": 0.6, "km": 3.0}}
    dm.entry = lambda a, b, pads, au, rtt, light: dict(cols[rtt]) if rtt in cols else None
    assert dm.rtt_bin(5.0) == "4"                                # published: the tie goes to the faster column
    e = dm.entry_interp("A", "B", [], "teleop", 5.0, "0")
    assert e["mu_t"] == pytest.approx(0.2) and e["lam"] == pytest.approx(0.4) and e["km"] == 3.0
    assert e["mean_h"] == pytest.approx(math.exp(0.2 + 0.5 * 0.3 ** 2))
    assert dm.entry_interp("A", "B", [], "teleop", 4.0, "0")["mu_t"] == 0.0     # on a column: that column


# ---------------------------------------------------------------------------------------------------- invariants
@pytest.mark.parametrize("fix", list(P8.FIXES) + ["all"])
def test_conservation_and_bounds_under_every_fix(fix):
    sc0 = library()["P2-default"]
    sc = sc0.with_(p8={"fixes": "all" if fix == "all" else [fix]})
    for mech in ("marketplace", "pooled_greedy", "central_assign"):
        for seed in (1, 2, 3):
            sim = Simulation(sc, D.MECHANISMS[mech], seed=seed)
            r = sim.run()
            m = sim.metrics
            assert m.delivered_kg + m.backlog_kg + m.stranded_kg == pytest.approx(m.ready_kg, rel=1e-9)
            assert all(-1e-9 <= v.battery_wh <= v.cls.battery_wh + 1e-9 for v in sim.vehicles)
            assert all(c.t_delivered is None or c.t_ready - 1e-9 <= c.t_delivered <= sc.horizon_h + 2 * NIGHT + 1e3
                       for c in sim.all_cargo)
            assert all(c.t_delivered is None or c.t_delivered >= c.t_picked - 1e-9 for c in sim.all_cargo)
            assert r["operator_hours"] >= 0 and 0 <= r["delivered_share"] <= 1 + 1e-9


def test_rev8_operator_hours_never_exceed_vehicle_busy_hours():
    sc = P8.all_on(library()["P3-default"])
    for seed in (1, 2):
        sim = Simulation(sc, D.marketplace, seed=seed)
        sim.run()
        for v in sim.vehicles:
            assert v.hours_operator <= v.hours_busy + 1e-6
