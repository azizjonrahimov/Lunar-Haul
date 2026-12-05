"""B-133: the site atlas's own arithmetic (no data files needed)."""
import base64
import math
import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools", "site_atlas"))
import atlas as A  # noqa: E402


def test_map_coordinates_match_the_link_tools():
    sys.path.insert(0, os.path.join(ROOT, "tools", "comms"))
    import earth_link as E
    for lat, lon in ((-89.466667, 223.333333), (-84.7906, 29.1957), (-86.80555, 338.23425), (-80.0, 90.0)):
        x, y = A.xy_of(lat, lon)
        la, lo = E.latlon_deg(x, y)
        assert abs(float(la) - lat) < 1e-9 and abs((float(lo) - lon + 180.0) % 360.0 - 180.0) < 1e-9
    x, y = A.xy_of(-80.0, 90.0)                       # lon 90 E is +x; 80 S is 303.99 km from the pole
    assert abs(y) < 1e-6 and abs(x - 2 * 1_737_400.0 * math.tan(math.radians(5.0))) < 1e-6
    assert A.px80(-A.HALF + 40.0, A.HALF - 40.0) == (0.0, 0.0)


@pytest.mark.parametrize("half", [False, True])
def test_disc_offsets_equal_a_direct_count(half):
    c = 100.5 if half else 100.0
    want = {(r, q) for r in range(60, 141) for q in range(60, 141)
            if (r - c) ** 2 + (q - c) ** 2 <= (1000.0 / A.PX) ** 2}
    m = 100
    got = {(m + j, q) for j, a, b in A.disc_offsets(1000.0, half) for q in range(m + a, m + b + 1)}
    assert got == want


def test_flat_share_counts_pixel_centres_inside_the_radius():
    s = np.full((80, 80), 20.0, dtype=np.float32)
    s[:, :40] = 2.0                                   # the west half is flat
    s[0, 0] = np.nan
    f = A.flat_share_at(s, 39.5, 40.0, 1000.0)        # the point sits on the boundary between the halves
    assert abs(f["flat_8"] - 50.0) < 1e-9 and f["flat_5"] == f["flat_8"] == f["flat_15"]
    g = A.flat_share_at(s, 20.0, 40.0, 1000.0)
    assert g["flat_8"] == 100.0 and g["pixels"] == 489
    h = A.flat_share_at(np.full((80, 80), 8.0, dtype=np.float32), 40.0, 40.0, 1000.0)
    assert h["flat_8"] == 0.0 and h["flat_10"] == 100.0  # below the limit, not at it


def test_score_and_rank_table():
    assert A.score(100.0, 46.5, 91.8) == pytest.approx(81.49)
    t = A.rank_table(["a", "b", "c"], {f"{L:g}": [90.0, 50.0, 10.0] for L in A.LIMITS}, [90.0, 50.0, 10.0], [90.0, 50.0, 10.0])
    assert t["scenarios"] == 40_000
    assert t["rank_probability"] == {"a": [1.0, 0.0, 0.0], "b": [0.0, 1.0, 0.0], "c": [0.0, 0.0, 1.0]}
    # a site best on one criterion only wins about the share of weightings in which that criterion dominates
    u = A.rank_table(["flat", "sun", "earth"], {f"{L:g}": [100.0, 0.0, 0.0] for L in A.LIMITS}, [0.0, 100.0, 0.0], [0.0, 0.0, 100.0])
    for k in ("flat", "sun", "earth"):
        assert abs(u["rank_probability"][k][0] - 1 / 3) < 0.02 and abs(sum(u["rank_probability"][k]) - 1.0) < 1e-3
    assert A.rank_table(["a", "b"], {f"{L:g}": [1.0, 2.0] for L in A.LIMITS}, [3.0, 1.0], [2.0, 2.0]) == \
        A.rank_table(["a", "b"], {f"{L:g}": [1.0, 2.0] for L in A.LIMITS}, [3.0, 1.0], [2.0, 2.0])


def test_longest_run_and_bits():
    m = np.array([1, 1, 0, 1, 1, 1, 0, 0, 1], bool)
    assert A.longest_run(m) == {"hours": 3, "start_hour": 3, "cut_by_series_end": False}
    assert A.longest_run(~m) == {"hours": 2, "start_hour": 6, "cut_by_series_end": False}
    assert A.longest_run(np.array([1, 1, 1, 0, 1], bool))["cut_by_series_end"] is True
    assert A.longest_run(np.zeros(4, bool)) == {"hours": 0, "start_hour": 0, "cut_by_series_end": False}
    back = np.unpackbits(np.frombuffer(base64.b64decode(A.bits_b64(m)), np.uint8))[:len(m)].astype(bool)
    assert (back == m).all()


def test_ray_steps_reach_250_km():
    d = A.ray_steps()
    assert d[0] == 40.0 and d[-1] <= A.FAR_MAX_M and d[-1] > 0.99 * A.FAR_MAX_M and (np.diff(d) > 0).all()
    assert np.diff(d).max() / d[-1] < 0.006
