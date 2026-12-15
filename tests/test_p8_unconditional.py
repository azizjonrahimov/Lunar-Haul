"""Phase 8, class U fixes (crashes, hangs, validators): each test failed, or showed the wrong value, before its fix.
docs/phase8/BACKEND_PLAN.md section 2.1; research_notes/phase8/R5_bug_hunt.md for the evidence."""
import copy
import math

import numpy as np
import pytest

from lunarsim import comms as C
from lunarsim.atc import ejecta as EJ
from lunarsim.illumination import Illumination
from lunarsim.rover import physics as R

from test_comms_data import _tiny_doc


def test_u1_illumination_with_a_late_comms_year_says_what_to_set():
    """Before: ValueError('comms start_year must be one of ...') from deep inside year_start_h."""
    with pytest.raises(ValueError, match="sun-link file"):
        Illumination({}, "1", 8760.0, ["PAD_A"], comms_start_year=2035)
    # an explicit illumination year still wins, as before
    with pytest.raises(ValueError, match="comms start_year must be one of"):
        Illumination({"start_year": 2035}, "1", 8760.0, ["PAD_A"])


def test_u2_and_never_takes_a_zero_step():
    a = C._Intervals(np.array([[5.0, 10.0], [10.0, 20.0]]))     # abutting intervals (as from operator bookings)
    b = C._Intervals(np.array([[8.0, 12.0]]))
    up, dt = C._And(a, b).next_change(0.0)
    assert (up, dt) == (False, pytest.approx(8.0))
    up, dt = C._And(a, b).next_change(9.0)
    assert up and dt == pytest.approx(1.0)                       # a's first interval ends at 10 (state recomputed there)
    # large engine times, where a tiny step used to be absorbed: the answer stays finite
    big = 3.0e8
    a2 = C._Intervals(np.array([[big, big + 1.0]]))
    b2 = C._Intervals(np.array([[big + 0.5, big + 2.0]]))
    up, dt = C._And(a2, b2).next_change(big - 1.0)
    assert not up and math.isfinite(dt) and dt == pytest.approx(1.5)


def test_u3_touching_windows_are_rejected_even_with_a_consistent_summary():
    doc = copy.deepcopy(_tiny_doc())
    m = np.zeros(144, dtype=bool)
    m[10:40] = True
    m[40:45] = True                                              # the same run written as two touching windows
    code = [10, 30, 0, 5]
    summ = C.summarize(C.runs(m), 144, 1 / 6)                    # the summary matches the windows' coverage
    doc["legs"]["BASE->DEPOT"]["windows"] = copy.deepcopy(doc["legs"]["BASE->DEPOT"]["windows"])
    doc["legs"]["BASE->DEPOT"]["summary"] = copy.deepcopy(doc["legs"]["BASE->DEPOT"]["summary"])
    doc["legs"]["BASE->DEPOT"]["windows"]["dte"]["any_part"] = code
    doc["legs"]["BASE->DEPOT"]["summary"]["dte"]["any_part"] = summ
    errs = C.validate(doc)
    assert any("legs.BASE->DEPOT.dte.any_part" in e and "non-overlapping" in e for e in errs)


def test_u4_a_window_across_the_series_seam_is_one_window():
    ill = Illumination.__new__(Illumination)
    ill.n, ill.t0, ill._w, ill.missing_legs = 100, 0.0, {}, set()
    ill._raw = lambda a, b: np.array([[0, 30], [70, 100]], dtype=np.int64)   # lit across the seam at 100
    s, e = ill._windows("X")
    assert list(zip(s, e)) == [(0.0, 30.0), (70.0, 130.0), (170.0, 200.0)]
    assert ill.next_dark(90.0, "X") == pytest.approx(130.0 - 90.0) or ill.next_dark(90.0, "X") == pytest.approx(130.0)


def test_u5_teleop_speed_stays_positive_and_unchanged_inside_the_measured_range():
    for rtt in (0.0, 2.0, 4.0, 6.0, 8.0):
        assert R.teleop_move_kmh(rtt) == pytest.approx(3.80 - (3.80 - 3.55) / 4.0 * rtt)
    v = [R.teleop_move_kmh(r) for r in np.linspace(0, 1200, 241)]
    assert min(v) > 0 and all(b <= a + 1e-12 for a, b in zip(v, v[1:]))


def test_u6_sphere_range_is_finite_below_escape_speed_and_continuous():
    v_esc = math.sqrt(2.0) * EJ.V_CIRCULAR
    assert math.isinf(EJ.sphere_range(v_esc * 1.001, 10.0))
    assert math.isfinite(EJ.sphere_range(0.95 * v_esc, 5.0))
    # unchanged in the old range
    assert EJ.sphere_range(100.0, 45.0) == pytest.approx(2 * EJ.R_MOON * math.atan(1.0 / (EJ.V_CIRCULAR ** 2 * 2 / 1e4 - 1)))
    # continuous where den crosses zero (theta = 10 deg)
    u = math.tan(math.radians(10.0))
    v0 = EJ.V_CIRCULAR * math.sqrt(1 + u * u)
    lo, hi = EJ.sphere_range(v0 * (1 - 1e-7), 10.0), EJ.sphere_range(v0 * (1 + 1e-7), 10.0)
    assert abs(hi - lo) / lo < 1e-5                               # was inf on the upper side
    assert lo == pytest.approx(math.pi * EJ.R_MOON, rel=1e-3)     # a quarter turn: half-angle pi/2
