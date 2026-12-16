"""Phase 10: faults that can be foreseen (lunarsim/wear.py, Scenario.wear)."""
import math
import os
import sys

import numpy as np
import pytest

from lunarsim import Simulation
from lunarsim import wear as W
from lunarsim.config import library
from lunarsim.dispatch import MECHANISMS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class _Cls:
    def __init__(self, mtbf=500.0, cap=1500.0):
        self.mtbf_h, self.capacity_kg = mtbf, cap


class _V:
    def __init__(self, cls):
        self.cls, self.hours_driving = cls, 0.0


def model(**kw):
    p = dict(W.DEFAULTS)
    p.update(kw)
    return W.WearModel(p, world=None, seed=1)


def test_rate_is_one_at_rated_payload_on_level_ground():
    m = model()
    assert m.rate(0.0, 1.0) == pytest.approx(1.0)


def test_rate_rises_with_load_and_slope_and_is_capped():
    m = model()
    assert m.rate(0.0, 0.0) < m.rate(0.0, 0.5) < m.rate(0.0, 1.0)
    assert m.rate(2.5, 1.0) < m.rate(7.5, 1.0) <= m.rate(15.0, 1.0)
    assert m.rate(30.0, 1.0) == pytest.approx(W.DEFAULTS["cap"])


def test_memoryless_share_one_is_the_published_rate():
    """f_random = 1: faults are an exponential clock at rate 1 / MTBF per driving hour, whatever the wear."""
    m = model(f_random=1.0)
    v = _V(_Cls())
    m.init(v, 1.0)
    faults, hours = 0, 0.0
    for _ in range(200_000):
        hit = m.check(v, 1.0, 5.0)
        m.after(v, 1.0, 5.0, hit, 1.0)
        v.hours_driving += 1.0
        faults += hit is not None
        hours += 1.0
    assert faults / hours == pytest.approx(1 / 500.0, rel=0.05)


def test_wear_faults_have_the_published_mean_at_rate_one():
    """f_random = 0, a = 1 throughout: the mean life between faults is the class MTBF (calib = 1)."""
    m = model(f_random=0.0)
    v = _V(_Cls())
    m.init(v, 1.0)
    lives, since = [], 0.0
    for _ in range(400_000):
        hit = m.check(v, 1.0, 1.0)
        m.after(v, 1.0, 1.0, hit, 1.0)
        v.hours_driving += 1.0
        since += 1.0
        if hit is not None:
            lives.append(since)
            since = 0.0
    assert np.mean(lives) == pytest.approx(500.0, rel=0.06)


def test_wear_hazard_rises_with_age():
    """beta = 2: a vehicle long past its last repair is likelier to fail in the next hour than a fresh one."""
    m = model(f_random=0.0)
    p_fresh = 1 - math.exp(-((1 / m.eta(_V(_Cls()), 1.0)) ** 2))
    eta = m.eta(_V(_Cls()), 1.0)
    p_old = 1 - math.exp(-(((eta + 1) / eta) ** 2 - 1))
    assert p_old > 100 * p_fresh


def _sim(sc, seed=3):
    s = Simulation(sc, MECHANISMS["marketplace"], seed=seed)
    s.p8_job_log = []
    return s, s.run()


def _same(a, b):
    """summaries equal, NaN equal to NaN"""
    return a.keys() == b.keys() and all((x == y) or (x != x and y != y) for x, y in ((a[k], b[k]) for k in a))


def test_switch_off_changes_nothing():
    sc = library()["P2-default"]
    a = _sim(sc)[1]
    b = _sim(sc.with_(wear=None))[1]
    assert _same(a, b)


def test_switch_on_runs_and_logs_what_a_dispatcher_sees():
    sc = library()["P2-default"].with_(wear={"beta": 2.0, "f_random": 0.3})
    sim, s = _sim(sc)
    assert s["jobs"] > 0
    rows = [r for r in sim.p8_job_log if "wear" in r]
    assert rows and all(set(r["wear"]) >= {"wear_age_rel", "wear_rate", "exposure", "load_share", "cls"} for r in rows)
    assert all(r["wear"]["wear_age_rel"] >= 0 for r in rows)


def test_engine_rev_environment_switch(monkeypatch):
    """Phase 10: p8 unset is revision 8 (every correction); LUNARSIM_ENGINE_REV=7 gives the published engine where the
    scenario does not say; an explicit Scenario.p8 still wins."""
    from lunarsim import p8 as P8
    sc = library()["P2-default"]
    monkeypatch.delenv("LUNARSIM_ENGINE_REV", raising=False)
    assert P8.fixes(sc) == frozenset(P8.FIXES)
    monkeypatch.setenv("LUNARSIM_ENGINE_REV", "8")
    assert P8.fixes(sc) == frozenset(P8.FIXES)
    assert P8.fixes(sc.with_(p8={"fixes": ["battery"]})) == frozenset({"battery"})
    monkeypatch.setenv("LUNARSIM_ENGINE_REV", "7")
    assert P8.fixes(sc) == frozenset()


def test_switch_on_is_reproducible():
    sc = library()["P2-default"].with_(wear={"beta": 2.0})
    assert _same(_sim(sc, 5)[1], _sim(sc, 5)[1])
