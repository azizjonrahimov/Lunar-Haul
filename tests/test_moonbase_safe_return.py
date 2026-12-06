"""B-131, E65: the safe-return rule (tools/moonbase/safe_return.py) and its runner. Every run with the rule in this
file uses seeds from 9001 up: the experiment's seeds (1 to 1,030) are run by the runner only (PREREG7 section 21)."""
import dataclasses
import json
import math
import os
import sys
import warnings

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (os.path.join(ROOT, "tools", "moonbase"), os.path.join(ROOT, "tools", "atc")):
    if p not in sys.path:
        sys.path.insert(0, p)

import run_e65 as E  # noqa: E402
import safe_return as S  # noqa: E402
from lunarsim import Simulation  # noqa: E402
from lunarsim.engine import Job, LUNAR_CYCLE_H  # noqa: E402
from lunarsim.entities import Cargo  # noqa: E402

TEST_SEEDS = (9001, 9002, 9003)


def _run(sim):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return sim.run()


def _scalars(s):
    return {k: v for k, v in s.items() if np.isscalar(v)}


def _same(a, b):
    assert set(a) == set(b)
    for k in a:
        x, y = a[k], b[k]
        assert x == y or (isinstance(x, float) and isinstance(y, float) and math.isnan(x) and math.isnan(y)), k


def _job(sim, v, pad="PAD_A", dest="BASE", kg=50.0):
    c = Cargo(id=10 ** 6, owner=v.owner, mass_kg=kg, origin=pad, dest=dest, t_landed=0.0, t_ready=0.0, priority=1,
              standard="A", cls="x")
    return Job([v], [c], [dest])


@pytest.fixture(scope="module")
def sim1():
    return S.SafeSim(E.scenario("MB-1", "base"), E.mechanism("base"), seed=9001)


def test_the_percentile_constants():
    from scipy import stats
    assert S.Q == 0.999 and abs(S.Z - stats.norm.ppf(S.Q)) < 1e-12
    for lam in (0.0, 0.01, 0.15, 0.7, 2.5, 9.0, 40.0):
        assert S.poisson_quantile(lam) == (0 if lam == 0 else int(stats.poisson.ppf(S.Q, lam))), lam


def test_a_leg_at_the_percentile_covers_the_engines_draws(sim1):
    """The leg the safe estimate uses is the 99.9th percentile of the lognormal time and of the lognormal energy the
    driving table gives, plus the 99.9th percentile of the intervention count: at most about one draw of the engine in
    a thousand is slower, and none needs more energy than the percentile allows for more than about one in a thousand."""
    sim = S.SafeSim(E.scenario("MB-1", "base"), E.mechanism("base"), seed=9001)
    v = sim.vehicles[0]
    for a, b, loaded in (("DEPOT", "PAD_A", False), ("PAD_B", "BASE", True)):
        mean = Simulation._p3_leg(sim, v, a, b, loaded, False, 10.0, False)
        sim._q = S.Q
        q = sim._p3_leg(v, a, b, loaded, False, 10.0, False)
        sim._q = None
        assert sim._p3_leg(v, a, b, loaded, False, 10.0, False) == mean            # off again: the engine's plan
        e = sim.drive.entry(a, b, sim.world.pads, v.autonomy, sim.drive.rtt_bin(sim.rtt_s), sim.drive.light_bin(10.0, False))
        assert q[0] > mean[0] and q[1] > mean[1] and q[2] == mean[2] and q[3] == 0
        assert math.isclose(q[1] / mean[1], math.exp(S.Z * e["s_e"] - 0.5 * e["s_e"] ** 2), rel_tol=1e-12)
        draws = np.array([sim._p3_leg(v, a, b, loaded, False, 10.0, True)[:2] for _ in range(20000)])
        assert (draws[:, 0] > q[0]).mean() <= 0.0015 and (draws[:, 1] > q[1]).mean() <= 0.0025
        # the engine's plan is the mean of the lognormal; a committed job adds the interventions (not in the plan)
        stops = e["lam"] * (sim.rtt_s + 300.0) / 3600.0
        assert abs(draws[:, 0].mean() / (mean[0] + stops) - 1.0) < 0.01


def test_the_safe_estimate_leaves_the_simulation_as_it_was(sim1):
    sim, v = sim1, sim1.vehicles[0]
    job = _job(sim, v)
    plan = sim.job_plan(job, 10.0)
    segs = {k: [list(x) for x in s] for k, s in sim._last_segments.items()}
    tok, h, batt = dict(sim.p5._tokens), sim.p5.day_cap_h, v.battery_wh
    est = sim.safe_plan(job, 10.0)
    assert sim._q is None and sim._last_segments == segs and sim.p5._tokens == tok and sim.p5.day_cap_h == h
    assert v.battery_wh == batt and sim.job_plan(job, 10.0) == plan
    assert est["drive_h"] > plan[0] and est["safe_h"] == est["drive_h"] + est["charge_h"] + est["day_cap_h"]
    assert est["refuse"] is None and math.isclose(est["to_dark_h"], sim.next_night_start(10.0) - 10.0)
    rep = sim.safe_plan(job, 10.0, repair=True)
    assert math.isclose(rep["safe_h"], est["safe_h"] + v.cls.mttr_h) and rep["repair_h"] == v.cls.mttr_h


def test_a_job_is_refused_for_the_dark_and_for_the_charge(sim1):
    sim, v = sim1, sim1.vehicles[0]
    job = _job(sim, v)
    dusk = sim.next_night_start(10.0)
    est = sim.safe_plan(job, 10.0)
    assert sim.safe_plan(job, dusk - est["safe_h"] - 0.01)["refuse"] is None       # ends just before the night
    late = sim.safe_plan(job, dusk - est["safe_h"] + 0.5)
    assert late["refuse"] == "dark" and late["to_dark_h"] < late["safe_h"]
    assert sim.job_plan(job, dusk - est["safe_h"] + 0.5)[0] < late["to_dark_h"]    # the marketplace's own check lets it go
    assert sim.safe_plan(job, dusk - est["safe_h"] - 0.01, repair=True)["refuse"] == "dark"
    cls = v.cls
    try:
        v.cls = dataclasses.replace(cls, battery_wh=0.5 * est["energy_wh_per_vehicle"])
        v.battery_wh = v.cls.battery_wh
        assert sim.safe_plan(job, 10.0)["refuse"] == "charge"
    finally:
        v.cls, v.battery_wh = cls, cls.battery_wh


def test_the_wrapper_asks_the_rule_again_without_the_refused_items(sim1):
    sim, v = sim1, sim1.vehicles[0]
    dusk = sim.next_night_start(10.0)
    a, b = _job(sim, v, dest="BASE").items[0], _job(sim, v, dest="POWER").items[0]
    b.id = 10 ** 6 + 1
    calls = []

    def rule(s, waiting, free, **kw):
        calls.append([c.id for c in waiting])
        return [Job([free[0]], [waiting[0]], [waiting[0].dest])] if waiting else []
    rule.supports_team = True
    mech = S.safe_return(rule)
    assert mech.supports_team is True and "safe_return" in mech.__name__
    keep = sim.t
    try:
        sim.t = 10.0
        sim.__dict__.pop("refusals", None)
        assert [j.items[0].id for j in mech(sim, [a, b], [v])] == [a.id] and len(calls) == 1
        sim.t = dusk - 0.2                                       # too late for any job
        calls.clear()
        assert mech(sim, [a, b], [v]) == [] and calls == [[a.id, b.id], [b.id], []]
        assert [(r["why"], [i[0] for i in r["items"]]) for r in sim.refusals] == [("dark", [a.id]), ("dark", [b.id])]
        off = S.safe_return(rule, check=False)
        calls.clear()
        assert [j.items[0].id for j in off(sim, [a, b], [v])] == [a.id] and len(calls) == 1
    finally:
        sim.t = keep
        sim.__dict__.pop("refusals", None)


@pytest.mark.parametrize("pack", E.PACKS)
def test_without_the_rule_the_run_is_the_engines_run(pack):
    """SafeSim with the base rule, and with the wrapper switched off, give the engine's own summary (the pins of the
    runner hold the same on seeds 1 to 30 against E63's stored rows)."""
    sc = E.scenario(pack, "base")
    plain = _scalars(_run(Simulation(sc, E.mechanism("base"), seed=9001)))
    _same(_scalars(_run(S.SafeSim(sc, E.mechanism("base"), seed=9001))), plain)
    _same(_scalars(_run(S.SafeSim(sc, E.mechanism("sr_off"), seed=9001))), plain)


@pytest.mark.parametrize("pack", E.PACKS)
def test_under_the_rule_no_started_job_is_one_the_rule_refuses(pack):
    for seed in TEST_SEEDS:
        sim = S.SafeSim(E.scenario(pack, "sr"), E.mechanism("sr"), seed=seed)
        _run(sim)
        assert sim.job_log and all(j["would_refuse"] is None for j in sim.job_log)
        assert all(j["t0"] + j["safe_h"] <= j["t0"] + j["to_dark_h"] + 1e-9 for j in sim.job_log)
        assert all(r["why"] in ("dark", "charge") and r["items"] for r in getattr(sim, "refusals", []))
        for j in sim.job_log:                                # a stranding under the rule needs a repair or an overrun
            if j["stranded"]:
                assert j["faults"] or j["t1"] - S.night_hours(sim) - j["t0"] > j["safe_h"]


def test_daylight_hours():
    class X:
        pass
    sim = X()
    sim.sc = X()
    sim.sc.night_fraction, sim.sc.horizon_h = 0.15, 8760.0
    day = 0.85 * LUNAR_CYCLE_H
    assert math.isclose(S.daylight_overlap(sim, 0.0, LUNAR_CYCLE_H), day)
    assert math.isclose(S.daylight_overlap(sim, day - 1.0, day + 5.0), 1.0)
    assert S.daylight_overlap(sim, day + 1.0, LUNAR_CYCLE_H - 1.0) == 0.0
    assert math.isclose(S.daylight_overlap(sim, 0.0, 9000.0), 12 * day + min(day, 8760.0 - 12 * LUNAR_CYCLE_H))
    assert math.isclose(S.night_hours(sim), 0.15 * LUNAR_CYCLE_H)
    assert math.isclose(E.NIGHT_300 * LUNAR_CYCLE_H, 300.0)


def test_a_row_of_the_runner():
    row = E.run_one("MB-1", "sr", 9001)
    assert row["arm"] == "sr" and row["refused_jobs"] == row["refused_dark"] + row["refused_charge"]
    assert row["refused_items"] <= row["refused_jobs"] * 10 and row["refused_urgent_items"] <= row["refused_items"]
    det = json.loads(row["stranding_detail"])
    assert len(det) == row["night_strandings"] and row["stranded_with_repair"] <= len(det)
    assert 0.0 < row["daylight_h_not_on_a_job"] <= row["vehicles"] * 8760.0 and row["jobs_started"] == row["jobs"]
    base = E.run_one("MB-1", "base", 9001)
    assert base["refused_jobs"] == 0 and math.isclose(base["night_h"], 0.15 * LUNAR_CYCLE_H)
    assert math.isclose(E.run_one("MB-1", "n300_base", 9001)["night_h"], 300.0)


def test_results_file():
    if not os.path.isfile(E.OUT) or not os.path.isfile(E.CSV):
        pytest.skip("E65 not built here")
    with open(E.OUT, encoding="utf-8") as f:
        d = json.load(f)
    runs = E.load()
    assert d["complete"] and d["pins"]["pin1"]["pass"] and d["pins"]["pin2"]["pass"]
    assert d["pins"]["pin1"]["differences"] == 0 and d["pins"]["pin1"]["runs"] == 90
    assert len(runs[runs["seed"] <= 30]) == len(E.PACKS) * len(E.ARMS) * 30
    assert not runs.duplicated(["pack", "arm", "seed"]).any()
    h = d["H22"]
    for pack in E.PACKS:
        r, p = h["per_pack"][pack], d["pairs"]["the registered pair"][pack]
        base = runs[(runs["pack"] == pack) & (runs["arm"] == "base") & (runs["seed"] <= 30)]
        rule = runs[(runs["pack"] == pack) & (runs["arm"] == "sr") & (runs["seed"] <= 30)]
        S_ = sorted(int(s) for s in base.loc[base["night_strandings"] > 0, "seed"])
        assert r["seeds_where_the_baseline_strands"] == S_ == p["seeds_where_the_baseline_strands"]
        acted = bool((rule["refused_jobs"] > 0).any())
        assert r["testable"] == (bool(S_) and acted)
        ratio = (rule.set_index("seed")["urgent_delay_cens_h"] - base.set_index("seed")["urgent_delay_cens_h"]).mean() \
            / base["urgent_delay_cens_h"].mean()
        assert math.isclose(r["cost_relative"], ratio, rel_tol=1e-9, abs_tol=1e-12)
        assert r["clause_cost_below_5_percent"] == (r["cost_upper_95"] < 0.05)
        if r["testable"]:
            zero = all(int(rule.set_index("seed").loc[s, "night_strandings"]) == 0 for s in S_)
            assert r["clause_no_stranding_where_the_baseline_has_one"] == zero
            assert r["verdict"] == ("supported" if zero and r["clause_cost_below_5_percent"] else "not supported")
        else:
            assert r["verdict"] == "not testable"
    t = [r for r in h["per_pack"].values() if r["testable"]]
    assert h["overall"] == ("not testable" if not t else "supported" if all(r["verdict"] == "supported" for r in t)
                            else "not supported")
    n = sum(int(x) for x in runs.loc[runs["seed"] <= 30, "night_strandings"])
    assert len(d["strandings"]) == n
