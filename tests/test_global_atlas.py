"""B-136 / E68: the whole-Moon site atlas's own arithmetic (no data files, no kernels needed)."""
import math
import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools", "site_atlas"))
import global_atlas as G  # noqa: E402

R = G.R_M


def _grid(nrow, ncol):
    lat = G.row_lat(np.arange(nrow), nrow)
    lon = (np.arange(ncol) + 0.5) * 360.0 / ncol
    return lat, lon


def test_slope_of_a_north_south_ramp_is_the_ramp():
    nrow, ncol, a = 360, 720, math.tan(math.radians(7.0))
    lat, _ = _grid(nrow, ncol)
    rows = np.arange(120, 240)                                   # 30 N to 30 S
    step = math.radians(180.0 / nrow)
    z = np.repeat((a * R * np.radians(lat[rows]))[:, None], ncol, axis=1)
    s = G.slope_rows(z, z + a * R * step, z - a * R * step, lat[rows])
    assert np.allclose(s, 7.0, atol=1e-3)


def test_slope_near_a_pole_and_across_the_pole():
    # a plane tilted by 5 deg through the pole: z = b * R cos(lat) cos(lon); its slope is 5 deg all round the pole
    nrow, ncol, b = 360, 720, math.tan(math.radians(5.0))
    lat, lon = _grid(nrow, ncol)
    z = b * R * np.cos(np.radians(lat))[:, None] * np.cos(np.radians(lon))[None, :]
    rows = np.arange(0, 6)
    zn = np.vstack([np.roll(z[0], ncol // 2), z[0:5]])           # the row north of row 0 lies across the pole
    s = G.slope_rows(z[rows], zn, z[1:7], lat[rows])
    assert G.kstep(lat[0], ncol) > 50                            # the east-west step widens towards the pole
    assert np.allclose(s, 5.0, atol=0.01)
    # the same at the south pole
    zs = np.vstack([z[-5:], np.roll(z[-1], ncol // 2)])
    s2 = G.slope_rows(z[-6:], z[-7:-1], zs, lat[-6:])
    assert np.allclose(s2, 5.0, atol=0.01)


def test_slope_across_the_first_meridian_seam():
    # z = b * R cos(lat) sin(lon): at lon 0 (where the columns wrap) the east-west slope is b and the other is 0
    nrow, ncol, b = 360, 720, math.tan(math.radians(9.0))
    lat, lon = _grid(nrow, ncol)
    z = b * R * np.cos(np.radians(lat))[:, None] * np.sin(np.radians(lon))[None, :]
    for r in (180, 60, 300):                                     # the equator, 60 N, 60 S (k = 2 there)
        s = G.slope_rows(z[r:r + 1], z[r - 1:r], z[r + 1:r + 2], lat[r:r + 1])
        assert abs(s[0, 0] - 9.0) < 0.02 and abs(s[0, -1] - 9.0) < 0.02
    assert list(G.kstep([0.0, 48.0, 60.0, 75.0], 23040)) == [1, 1, 2, 4]


@pytest.mark.parametrize("centre", [(0.0, 10.0), (0.03, 0.01), (-0.2, 359.99), (60.1, 123.4), (-89.93, 40.0),
                                    (89.99, 200.0), (-45.4561, 177.5885)])
def test_disc_spans_equal_a_direct_count(centre):
    nrow, ncol, radius = 1440, 2880, 20_000.0                    # 0.125 deg pixels of 3.79 km
    lat, lon = _grid(nrow, ncol)
    la0, lo0 = centre
    got = set()
    for r, c, n in G.disc_spans(la0, lo0, radius, nrow, ncol):
        got |= {(r, q % ncol) for q in range(c, c + n)}
    rows = np.nonzero(np.abs(lat - la0) < 1.0)[0]
    want = set()
    for r in rows:
        d = G.gc_dist_m(la0, lo0, lat[r], lon)
        want |= {(int(r), int(q)) for q in np.nonzero(d <= radius)[0]}
    assert got == want and len(got) > 50


def test_disc_share_counts_pixels_below_the_limit():
    nrow, ncol = 1440, 2880
    s = np.full((nrow, ncol), 2000, dtype=np.uint16)             # centi-degrees: 20 deg
    s[:, :ncol // 2] = 200                                       # the eastern hemisphere 0..180 E is flat
    v = G.disc_values(s, 0.0, 180.0, 20_000.0)                   # on the boundary: half and half
    assert G.flat_share(v / 100.0)["8"] == pytest.approx(50.0)
    assert G.flat_share(G.disc_values(s, 10.0, 90.0, 20_000.0) / 100.0) == {"5": 100.0, "8": 100.0, "10": 100.0, "15": 100.0}
    assert G.flat_share(np.array([8.0, 7.99, 8.01]))["8"] == pytest.approx(100.0 / 3.0)   # below the limit, not at it
    # at the pole the 20 km disc holds every pixel of the rows inside it
    n = sum(k for _, _, k in G.disc_spans(90.0, 0.0, 20_000.0, nrow, ncol))
    assert n == 5 * ncol


def test_web_layer_rows_equal_the_per_place_routine():
    rng = np.random.default_rng(1)
    row = rng.integers(0, 2000, G.NCOL).astype(np.uint16)
    arr = np.broadcast_to(row, (G.NROW, G.NCOL))                 # every row alike: the column logic is what differs
    for i in (0, 3, 400, 720, 1439):
        res = G.flat_web_row(arr, i)
        for rad in G.R_FLAT:
            cnt, npx = res[rad]
            for j in (0, 1, 1440, 2879):
                v = G.disc_values(arr, float(G.web_lat(i)), float(G.web_lon(j)), rad).astype(np.int64)
                assert npx[j] == v.size
                for li, L in enumerate(G.LIMITS):
                    assert cnt[li, j] == int((v < int(round(L * 100))).sum())
    assert G.flat_web_row(arr, 720)[1000.0][1][0] == 12          # a 1 km disc at the equator: a dozen pixels


def test_smooth_moon_sun_and_earth_shares():
    # a Sun circling in the Moon's equatorial plane, an Earth fixed over (0 N, 0 E)
    r_moon, r_sun, r_earth, d_sun, d_earth = 1737.4, 695700.0, 6378.1366, 1.496e8, 384400.0
    h = np.radians(np.arange(200_000) * 360.0 / 200_000)
    sun = d_sun * np.stack([np.cos(h), np.sin(h), np.zeros_like(h)], axis=1)
    pts = G.unit([0.0, 60.0, 0.0, -30.0], [0.0, 0.0, 180.0, 77.0])
    cnt, hi, lo = G.smooth_counts(pts, sun, r_moon, r_sun)
    share = cnt / h.size
    for k, la in enumerate((0.0, 60.0, 0.0, -30.0)):
        want = math.acos((r_moon - r_sun) / (d_sun * math.cos(math.radians(la)))) / math.pi
        assert abs(share[k] - want) < 2e-5
        assert 0.5 < share[k] < 0.504                             # a little over one half: any part of the disc
    assert abs(share[0] - 0.50148) < 1e-4 and abs(share[1] - 0.50296) < 1e-4
    earth = np.array([[d_earth, 0.0, 0.0]])
    see = G.visible_any_part(G.unit([0.0, 60.0, 0.0, 0.0, 0.0, 89.0], [0.0, 0.0, 180.0, 90.5, 91.0, 0.0]), earth, r_moon, r_earth)
    assert see[:, 0].tolist() == [True, True, False, True, False, True]
    # the limb: any part of the Earth's disc shows out to acos((r_moon - r_earth) / d) = 90.69 deg from the sub-Earth point
    assert abs(math.degrees(math.acos((r_moon - r_earth) / d_earth)) - 90.69) < 0.01
    # chunks do not change the counts
    assert np.array_equal(cnt, G.smooth_counts(pts, sun, r_moon, r_sun, chunk=999)[0])


def test_ice_ramp():
    assert G.ice_value([0.0, 10.0, 55.0, 100.0, 150.0, np.inf]).tolist() == [100.0, 100.0, 50.0, 0.0, 0.0, 0.0]
    assert G.ice_value(19.0) == pytest.approx(90.0)


def test_score_formula():
    assert G.score(100.0, 46.5, 91.8) == pytest.approx(81.49)
    assert G.score(100.0, 50.0, 100.0) == pytest.approx(85.0)
    assert G.score(10.0, 20.0, 30.0, (4, 3, 3, 0), 100.0) == pytest.approx(G.score(10.0, 20.0, 30.0))   # ice off by default
    assert G.score(10.0, 20.0, 30.0, (1, 1, 1, 1), 100.0) == pytest.approx(40.0)
    assert G.score(np.array([0.0, 100.0]), 50.0, 50.0).tolist() == [30.0, 70.0]


def test_rank_table_is_deterministic_and_sane():
    lim = {f"{L:g}": [90.0, 50.0, 10.0] for L in G.LIMITS}
    t = G.rank_table(["a", "b", "c"], lim, [90.0, 50.0, 10.0], [90.0, 50.0, 10.0])
    assert t["scenarios"] == 40_000 and t["seed"] == 68
    assert t["rank_probability"] == {"a": [1.0, 0.0, 0.0], "b": [0.0, 1.0, 0.0], "c": [0.0, 0.0, 1.0]}
    assert t["median_rank"] == {"a": 1, "b": 2, "c": 3} and t["worst_rank"]["a"] == 1
    one = {f"{L:g}": [100.0, 0.0, 0.0, 0.0] for L in G.LIMITS}
    args = (["flat", "sun", "earth", "ice"], one, [0.0, 100.0, 0.0, 0.0], [0.0, 0.0, 100.0, 0.0])
    u = G.rank_table(*args)                                       # three weights: the ice place is never first
    for k in ("flat", "sun", "earth"):
        assert abs(u["rank_probability"][k][0] - 1 / 3) < 0.02
    assert u["rank_probability"]["ice"][0] == 0.0
    v = G.rank_table(*args, c4=[0.0, 0.0, 0.0, 100.0])            # four weights: each is first a quarter of the time
    for k in ("flat", "sun", "earth", "ice"):
        assert abs(v["rank_probability"][k][0] - 0.25) < 0.02 and abs(sum(v["rank_probability"][k]) - 1.0) < 1e-3
    assert v == G.rank_table(*args, c4=[0.0, 0.0, 0.0, 100.0]) and u == G.rank_table(*args)


def test_polar_maps_and_grids_are_read_where_they_should_be():
    for pole in (1, -1):
        for lat, lon in ((pole * 89.3766, 126.48), (pole * 65.0, 0.0), (pole * 80.13, 1.44), (pole * 70.0, 271.0)):
            x, y = G.stereo_xy(lat, lon, pole)
            la, lo = G.stereo_latlon(x, y, pole)
            assert abs(la - lat) < 1e-9 and abs((lo - lon + 180.0) % 360.0 - 180.0) < 1e-9
    x, y = G.stereo_xy(-80.0, 90.0, -1)                           # as E67: 90 E is +x in the south
    assert abs(y) < 1e-6 and abs(x - 2 * R * math.tan(math.radians(5.0))) < 1e-6
    x, y = G.stereo_xy(80.0, 0.0, 1)                              # the north map has longitude 0 at the bottom
    assert abs(x) < 1e-6 and y < 0
    assert abs(G.stereo_xy(65.0, 90.0, 1)[0] - 770_400.0) < 400.0  # the 240 m maps (half-width 770.4 km) reach 65 deg
    m = np.arange(16, dtype=np.float64).reshape(4, 4)             # pixel (i, j) centre at x = (i - 1.5) px, y = (1.5 - j) px
    assert G.map_bilinear(m, 0.0, 0.0, 10.0, 1.5) == pytest.approx(7.5)
    assert G.map_bilinear(m, -15.0, 15.0, 10.0, 1.5) == pytest.approx(0.0)
    g = np.array([[0.0, 10.0, 20.0, 30.0], [100.0, 110.0, 120.0, 130.0]])   # 90 deg pixels
    assert G.grid_bilinear(g, 45.0, 45.0) == pytest.approx(0.0) and G.grid_bilinear(g, -45.0, 135.0) == pytest.approx(110.0)
    assert G.grid_bilinear(g, 45.0, 0.0) == pytest.approx(15.0)   # half-way between the last and the first column
    assert G.grid_bilinear(g, 0.0, 90.0) == pytest.approx(55.0) and G.grid_bilinear(g, 89.0, 45.0) == pytest.approx(0.0)


def test_the_landing_table_is_read_not_typed():
    html = """<table><tr><th>Spacecraft</th><th>Landing Type</th><th>Landing/Impact Date</th><th>Latitude, Longitude</th>
    <th>Latitude, Longitude (N, E Positive)</th><th>Notes</th></tr>
    <tr bgcolor="#5EFE31"><td>Test Lander</td><td>Soft Landing</td><td>&nbsp; 3 February 1966 &nbsp;</td>
    <td>7.13 N, 64.37 W</td><td>&nbsp; 7.13, 295.63 &nbsp;</td><td>d</td></tr>
    <tr bgcolor="#FF6363"><td>Lost Probe</td><td>Impact</td><td>Unknown (1966)</td><td>Unknown</td><td>Unknown</td><td>g</td></tr>
    <tr><td>West Probe</td><td>Impact</td><td>1 March 2009</td><td>1.50 S, 20.6770 W</td><td>-1.50, -20.6770</td><td>w</td></tr>
    </table>
     d - Wagner et al., 2017 , imaged by LROC.
    <p>Last Updated: 13 August 2025, DRW</p>"""
    t = G.parse_nssdca(html)
    assert [r["name"] for r in t["rows"]] == ["Test Lander", "West Probe"] and t["last_updated"] == "13 August 2025"
    a, b = t["rows"]
    assert (a["lat"], a["lon"], a["year"], a["type"], a["imaged_by_lro"]) == (7.13, 295.63, 1966, "Soft Landing", True)
    assert b["lon"] == pytest.approx(339.323) and not b["imaged_by_lro"] and a["note_text"].startswith("Wagner")
    assert t["left_out"][0]["name"] == "Lost Probe"
    for typ in ("Impact", "Soft Landing", "Crewed Landing", "Lander", "Rover", "Impact (?)"):
        s = G.plain_what("X", typ, "1 January 2000")
        assert s.endswith(".") and not any(w in s.lower() for w in G.BANNED)
    assert G.slug("Odysseus (IM-1)") == "odysseus_im_1" and G.slug("Chang'e 6") == "chang_e_6"


def test_registered_lists_are_well_formed():
    assert len(G.NAMED) == 15 and len(set(G.NAMED)) == 15
    assert set(G.CHECKS) >= {"earth_ever_visible", "sun_half", "seam_80s", "pins", "skyline_five", "apollo15"}
    assert all("tolerance" in c and "what" in c for c in G.CHECKS.values())
    assert not any(w in G.PAGE_NOTE.lower() for w in G.BANNED)
    assert (G.WEB_W, G.WEB_H) == (2880, 1440) and G.NCOL == 360 * G.PPD


def test_u8_encoding_matches_e67():
    v = G.u8(np.array([0.0, 50.0, 100.0, np.nan]), 100)
    assert v.tolist() == [1, 128, 255, 0]
    assert ((v[:3].astype(float) - 1) / 254 * 100).tolist() == pytest.approx([0.0, 50.0, 100.0])
