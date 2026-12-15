"""The real star sky's files (tools/sky/stars.py): they decode, hold the catalogue, and the rotation reproduces the
Earth track. No SPICE needed (the test vectors carry SPICE's Earth directions)."""
import math
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools", "sky"))
import stars as S  # noqa: E402


def test_star_file_holds_bsc5():
    st = S.read_stars()
    assert len(st["v"]) == 9096
    assert abs(st["v"].min() + 1.46) < 1e-9
    assert np.allclose(np.linalg.norm(st["dir"], axis=1), 1.0)


def test_bright_stars_in_place():
    st = S.read_stars()
    for ra, dec, v in ((101.2871, -16.7161, -1.46), (95.9879, -52.6958, -0.72), (279.2346, 38.7836, 0.03)):
        want = S.radec_unit(ra, dec)
        k = np.argmax(st["dir"] @ want)
        assert math.degrees(math.acos(min(1.0, float(st["dir"][k] @ want)))) < 0.01
        assert abs(st["v"][k] - v) < 1e-9


def test_rotation_reproduces_earth_track():
    assert S.check(log=lambda *a: None) == 0


def test_scene_frame_is_a_rotation():
    m = S.scene_from_moon_me(-89.44, 222.76)
    assert np.allclose(m @ m.T, np.eye(3), atol=1e-12)
    assert abs(np.linalg.det(m) - 1.0) < 1e-12
