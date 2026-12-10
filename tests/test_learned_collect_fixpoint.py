"""Collecting the DAgger teacher's labels must not change the run (B-122 finding, fixed in B-123 / PR #6).

On the engine with the dispatch fixed point (PREREG change 5, which turns on the wake dedupe), the teacher's
marketplace call (learned.oracle_assignment) used to record lane deadlines in sim.wake_pending while its WAKE pushes
were silenced, so the real dispatch skipped its own WAKE and a collecting run differed from a plain one (hand bids,
seed 1, one year: 9.78 h collected against 9.06 h). The fix saves and restores the dedupe table and its counter.

Horizon: 60 days. On the code before the fix the fixed-point case fails at this horizon (checked on 4 Dec 2026 before
the fix was applied); without the fixed point collecting never changed the run.
"""
import os

import pytest

HORIZON_H = 24.0 * 60
KEYS = ("atc_urgent_wait_mean_cens_h", "delivered_kg", "delivered_items", "atc_rallies", "jobs", "km_total")


def _run(collect: bool, fixpoint: bool, horizon_h: float = HORIZON_H, seed: int = 1):
    from lunarsim import Simulation
    from lunarsim.atc import regimes as G
    from lunarsim.config import load_scenario
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sc = load_scenario(os.path.join(root, "data", "scenarios", "p5", "p5-3eq-L30-T10.json"))
    sc = sc.with_(horizon_h=horizon_h)
    if fixpoint:
        sc = sc.with_(p5=dict(sc.p5, dispatch_fixpoint=True))
    kw = {"loss": 0.10}
    if collect:
        kw["collect"] = True
    sim = Simulation(sc, G.mechanism("C_AUCTION"), seed=seed, mech_kwargs=kw)
    out = sim.run()
    return out, sim


@pytest.mark.parametrize("fixpoint", [False, True])
def test_collecting_does_not_change_the_run(fixpoint):
    a, _ = _run(False, fixpoint)
    b, sim = _run(True, fixpoint)
    assert {k: a.get(k) for k in KEYS} == {k: b.get(k) for k in KEYS}
    if fixpoint:
        assert a.get("wake_skipped") == b.get("wake_skipped")      # the dedupe counter is restored too
        assert a.get("fixpoint_extra_calls") == b.get("fixpoint_extra_calls")
    X, sc, y, g = sim.atc.collector.arrays()
    assert len(y) > 0                                              # the collecting run did collect


def test_oracle_assignment_leaves_the_wake_dedupe_untouched():
    """Unit form: one teacher call on a live state changes neither sim.wake_pending nor sim.wake_skipped."""
    from lunarsim.atc import learned as L
    seen = {}

    def spy(sim, waiting, free, inner_kw, _orig=L.oracle_assignment):
        before = (dict(sim.wake_pending), sim.wake_skipped, len(sim.events))
        out = _orig(sim, waiting, free, inner_kw)
        after = (dict(sim.wake_pending), sim.wake_skipped, len(sim.events))
        seen["calls"] = seen.get("calls", 0) + 1
        seen["changed"] = seen.get("changed", 0) + int(before != after)
        return out

    orig = L.oracle_assignment
    L.oracle_assignment = spy
    try:
        _run(True, True, horizon_h=24.0 * 20)
    finally:
        L.oracle_assignment = orig
    assert seen.get("calls", 0) > 0
    assert seen["changed"] == 0
