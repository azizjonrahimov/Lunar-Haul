"""B-125: checks of lunarsim/atc/ejecta.py (the map of places with no direct path; experiment E60).

Run: .venv/Scripts/python -m pytest tests/test_ejecta.py -q -p no:cacheprovider
Synthetic terrain only (a sphere, walls, a bowl, a hill), so the tests do not read the terrain pack.
"""
import math

import numpy as np
import pytest

from lunarsim.atc import ejecta as E

BANDS = (3.0, 6.0, 12.0, 20.0)


# ------------------------------------------------------------------------------------------------ the path
def _integrate(u, v, s_end, dt):
    """Height above the sphere at ground distance s_end by RK4 on the two-body equation (independent of the conic)."""
    phi = math.atan(u)
    p = np.array([0.0, E.R_MOON])
    vel = np.array([v * math.cos(phi), v * math.sin(phi)])

    def acc(q):
        return -E.MU * q / np.hypot(*q) ** 3

    while True:
        psi = math.atan2(p[0], p[1])
        k1v, k1p = acc(p), vel
        k2v, k2p = acc(p + 0.5 * dt * k1p), vel + 0.5 * dt * k1v
        k3v, k3p = acc(p + 0.5 * dt * k2p), vel + 0.5 * dt * k2v
        k4v, k4p = acc(p + dt * k3p), vel + dt * k3v
        pn = p + dt / 6 * (k1p + 2 * k2p + 2 * k3p + k4p)
        vn = vel + dt / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
        psin = math.atan2(pn[0], pn[1])
        if psin * E.R_MOON >= s_end:
            f = (s_end / E.R_MOON - psi) / (psin - psi)
            return np.hypot(*p) * (1 - f) + np.hypot(*pn) * f - E.R_MOON
        p, vel = pn, vn


@pytest.mark.parametrize("u,v,s", [(0.05, 100.0, 500.0), (0.2, 400.0, 3000.0), (0.0524, 1000.0, 8000.0)])
def test_conic_equals_integrated_path(u, v, s):
    assert abs(E.conic_height(u, v, s) - _integrate(u, v, s, 0.004)) < 1e-3


def test_constants_are_the_repository_ones():
    from lunarsim.terrain import MOON_RADIUS_M
    assert E.G_MOON == 1.62 and E.R_MOON == MOON_RADIUS_M == 1_737_400.0
    assert abs(E.V_CIRCULAR - 1677.7) < 0.1


# ------------------------------------------------------------------------------------------------ the plane
def _flat(n=600):
    return 5.0 * np.arange(1, n + 1), np.zeros((1, n)), np.zeros(1)


@pytest.mark.parametrize("v_max", [40.0, 60.0])
def test_plane_reach_is_the_closed_form(v_max):
    """Ground at launch height (a smooth sphere): every station inside the reach has a direct path, none beyond it,
    and the reach is v^2 sin(2 theta) / g with the curvature correction (1 + v^2 cos^2(theta) / (g R))."""
    x, T, z0 = _flat()
    env = E.envelope(x, T, z0, BANDS, 10.0, v_max)
    for b, deg in enumerate(BANDS):
        reached = np.isfinite(env["hcrit"][b, 0])
        n = int(reached.sum())
        assert reached[:n].all() and not reached[n:].any()             # direct path everywhere inside, nowhere beyond
        assert (env["hcrit"][b, 0, :n] == 0.0).all()                   # the ground itself is struck
        exact = E.sphere_range(v_max, deg)
        assert 0.0 <= exact - x[n - 1] < 5.0                           # within one station
        flat = E.flat_range(v_max, deg)
        corr = 1.0 + v_max ** 2 * math.cos(math.radians(deg)) ** 2 / (E.G_MOON * E.R_MOON)
        assert abs(exact - flat * corr) < 1e-2 * flat * (corr - 1.0)      # first order in v^2 / (g R)
        assert exact > flat


def test_plane_has_no_place_without_a_direct_path():
    """The registered conditions on a sphere with no relief: nothing casts a shadow (paper, section 4.4)."""
    plane = E.FuncTerrain(lambda x, y: 0.0 * x, (4000.0, 4000.0))
    p = E.Params(range_limit_m=600.0, circle_rings=1, n_az=720)
    pm = E.pad_map(plane, (2000.0, 2000.0), p)
    assert pm.uncovered == 0
    for name in ("full", "centre", "no_standoff"):
        for b in range(len(BANDS)):
            for h in p.heights_m:
                assert int(pm.no_direct_path(b, h, name).sum()) == 0
    # and without the terrain error or the stand-off: still nothing
    x, T, z0 = _flat()
    assert float(np.nanmax(E.envelope(x, T, z0, BANDS, 10.0, 2380.0)["hcrit"])) == 0.0


# ------------------------------------------------------------------------------------------------ the wall
def _wall(H, d, n=3000):
    x = 5.0 * np.arange(1, n + 1)
    T = np.zeros((1, n))
    T[0, int(round(d / 5.0)) - 1] = H
    return x, T, np.zeros(1)


@pytest.mark.parametrize("H,d", [(10.0, 200.0), (30.0, 500.0), (5.0, 300.0)])
def test_wall_shadow_is_the_closed_form(H, d):
    """Proposition 1: the far edge of the places with no direct path behind a wall equals equation (5), and on the
    ground equation (6), within one station (5 m), at three walls, in every band the wall does not fill."""
    x, T, z0 = _wall(H, d)
    for deg in BANDS:
        L = E.wall_shadow_length(H, d, deg)
        if not d + L < 2000.0:      # longer shadows: the exact conic leaves the plane form by z u s / R (cm) and the
            continue                # edge by decimetres; tools/atc/run_e60.py reports those cases with the numbers
        assert 10.0 <= E.wall_bounding_speed(H, d, deg) <= 2380.0      # so the closed form is exact for the band
        h = E.envelope(x, T, z0, (deg,), 10.0, 2380.0)["hcrit"][0, 0]
        behind = x > d
        for asset in (0.0, 2.0, 4.0):
            if asset >= H:
                continue
            shadow = behind & (h > asset)
            edge = x[shadow][-1] if shadow.any() else d
            assert shadow[behind][: int(shadow.sum())].all()           # one stretch, starting at the wall
            exact = E.wall_shadow_edge(H, d, deg, asset)
            assert 0.0 <= exact - edge <= 5.0, (H, d, deg, asset, edge, exact)
        assert abs(E.wall_shadow_edge(H, d, deg, 0.0) - (d + L)) < 1e-9
        assert L > H / math.tan(math.radians(deg))                     # longer than the straight-ray shadow


def test_wall_that_fills_the_band_lets_nothing_pass():
    x, T, z0 = _wall(30.0, 200.0, n=400)                              # d tan(6 deg) = 21 m < 30 m
    h = E.envelope(x, T, z0, (3.0, 6.0), 10.0, 1600.0)["hcrit"]       # speeds below the circular speed
    assert np.isinf(h[:, 0, x > 200.0]).all()
    assert E.wall_shadow_length(30.0, 200.0, 6.0) == math.inf


@pytest.mark.parametrize("v", [30.0, 40.0, 60.0, 100.0])
def test_wall_shadow_at_one_speed(v):
    """The per-speed form (paper, after equation (8)): at one speed the ground behind the wall is first struck at
    d + H d / (d u_c(v) - H), where u_c is the grazing slope of equation (8)."""
    H, d = 10.0, 200.0
    x, T, z0 = _wall(H, d)
    h = E.envelope(x, T, z0, (20.0,), v, v)["hcrit"][0, 0]
    struck = (x > d) & (h <= 0.0)
    exact = d + E.wall_shadow_length_speed(H, d, v, 20.0)
    exact *= 1.0 + (v * v) / (E.G_MOON * E.R_MOON)                    # the curvature correction of a range
    assert 0.0 <= x[struck][0] - exact <= 5.0 + 0.5
    # the limits: a faster grain casts a longer shadow; below sqrt(g (H + sqrt(H^2 + d^2))) nothing passes
    assert E.wall_shadow_length_speed(H, d, 2 * v, 20.0) > E.wall_shadow_length_speed(H, d, v, 20.0)
    v_none = 0.98 * math.sqrt(E.G_MOON * (H + math.hypot(H, d)))
    assert math.isnan(E.wall_grazing_slope(H, d, v_none))


def test_wall_on_the_map_within_one_cell():
    """A straight wall on a plane through the map: along the normal the far edge of the cells with no direct path is
    the closed form within one 20 m cell, and never beyond it (a cell has the state only if every sample in it has)."""
    H, d, w = 10.0, 200.0, 10.0
    pad = (2000.0, 2000.0)
    wall = E.FuncTerrain(lambda x, y: np.where((y >= pad[1] + d - w) & (y <= pad[1] + d), H, 0.0), (4000.0, 4000.0))
    p = E.Params(range_limit_m=700.0, circle_rings=0, circle_radius_m=0.0, terrain_error_m=0.0, standoff_m=0.0, n_az=720)
    pm = E.pad_map(wall, pad, p, names=("full",))
    ix = int((pad[0] - pm.x0) // p.cell_m)                             # the column through the pad, heading +y
    for b, deg in enumerate((3.0, 6.0, 12.0, 20.0)):
        exact = E.wall_shadow_edge(H, d - p.eroded_radius_m, deg, 2.0) + p.eroded_radius_m
        col = pm.no_direct_path(b, 2.0)[:, ix] & (pm.cy > pad[1] + d)
        if exact > 650.0:
            assert col[(pm.cy > pad[1] + d + p.cell_m) & (pm.cy < pad[1] + 650.0)].all()
            continue
        if exact - d < 2.0 * p.cell_m:                                 # a shadow shorter than two cells may not show
            continue
        edge = float(pm.cy[col].max()) + 0.5 * p.cell_m - pad[1]
        assert 0.0 <= exact - edge <= p.cell_m, (deg, edge, exact)


def test_standoff_is_measured_from_the_last_struck_station():
    x, T, z0 = _wall(10.0, 200.0, n=200)
    env = E.envelope(x, T, z0, (6.0,), 10.0, 2380.0, 0.0, 8.0)
    so, h = env["standoff"][0, 0], env["hcrit"][0, 0]
    crest = int(round(200.0 / 5.0)) - 1
    assert h[crest] == 0.0 and h[crest + 1] > 2.0 and h[crest + 2] > 2.0
    assert so[crest + 1] and not so[crest + 2]                         # 5 m behind the crest: inside; 10 m: outside
    assert not so[crest + 3:crest + 30].any()


# ------------------------------------------------------------------------------------------------ the bowl
def test_bowl_thresholds_of_anderson_et_al():
    """An ideal bowl in the set-up of Anderson, Saxena and Metzger (2026): start 0.9 m above the lowest point, 0 to
    20 degrees, 10 to 2,380 m/s, a 1 m object. Assumed: a paraboloid with flat ground at rim level outside.
    Their 0.164 (always a zone) and 0.077 (never) bracket the ideal bowl's single threshold at every crater radius
    of their sample (65 to 630 m); their 0.044 (5 degrees) and 0.181 (20 degrees) are the launch cone."""
    for radius in (65.0, 630.0):
        thr = E.bowl_threshold(radius, "zone", step_m=1.0)
        assert 0.077 < thr < 0.164, (radius, thr)
        assert E.bowl_zone(radius, 0.164)["width_m"] > 0.0             # above 0.164: a zone at least 1 m tall
        assert E.bowl_zone(radius, 0.077)["width_m"] == 0.0            # below 0.077: none
        assert E.bowl_zone(radius, 0.077)["any_path_leaves"]
        for deg, printed in ((5.0, 0.044), (20.0, 0.181)):
            cont = E.bowl_threshold(radius, "contained", band_deg=deg, step_m=1.0)
            cone = 0.5 * math.tan(math.radians(deg)) + 0.9 / (2.0 * radius)
            assert abs(cont - cone) < 2e-3, (radius, deg, cont, cone)
            assert abs(cont - printed) < 0.009
    # the large-crater limit of the closed form: zone iff depth / radius > tan(20 deg) / 2, i.e. d/D > 0.091
    assert abs(E.bowl_threshold(630.0, "zone", object_m=0.0, start_height_m=0.0, step_m=1.0) - 0.25 * math.tan(math.radians(20.0))) < 2e-3


# ------------------------------------------------------------------------------------------------ sampler and envelope
def _profile(seed, n=120):
    rng = np.random.default_rng(seed)
    x = 5.0 * np.arange(1, n + 1)
    a, L, ph = rng.uniform(2, 10, 3), rng.uniform(60, 300, 3), rng.uniform(0, 6, 3)
    T = sum(a[i] * (np.sin(x / L[i] + ph[i]) - np.sin(ph[i])) for i in range(3)) - 0.03 * x + rng.normal(0, 0.2, n)
    return x, T


@pytest.mark.parametrize("seed,err,z0", [(0, 0.0, 0.0), (1, 0.5, 0.0), (2, 0.5, 0.9), (3, 0.0, 0.0)])
def test_sampler_counter_and_envelope_agree(seed, err, z0):
    """(1) The counter gives the sampler's counts exactly. (2) Where the sampler finds a path the envelope reports a
    direct path (never the reverse of "no sampled path means no path")."""
    x, T = _profile(seed)
    heights = (2.0, 4.0, 6.0, 20.0, 30.0)
    phis, speeds = E.phi_grid(20.0, 0.5), E.speed_grid(10.0, 2380.0, 10.0)
    brute = E.sample_counts_bruteforce(x, T, z0, phis, speeds, heights, err)
    fast = E.index_counts(x, T[None, :], np.array([z0]), phis, 10.0, 2380.0, 10.0, heights, err)[0]
    assert np.array_equal(brute, fast)
    assert brute.sum() > 0
    env = E.envelope(x, T[None, :], np.array([z0]), BANDS, 10.0, 2380.0, err)["hcrit"]
    for b, deg in enumerate(BANDS):
        cnt = brute[phis <= deg + 1e-9].sum(axis=0)
        for k, h in enumerate(heights):
            assert not ((cnt[:, k] > 0) & ~(env[b, 0] <= h)).any()


@pytest.mark.parametrize("seed,vband", [(0, (10.0, 2380.0)), (1, (40.0, 300.0))])
def test_fine_sampler_converges_to_the_envelope(seed, vband):
    """With steps of 0.01 degree and 0.02 m/s the sampler's "direct path" equals the envelope's except within 0.1 m of
    the critical height (the tolerance g s^2 (1 + U^2) dv / v^3 of the module docstring is below that here)."""
    x, T = _profile(seed)
    hs = (0.5, 2.0, 6.0)
    env = E.envelope(x, T[None, :], np.zeros(1), (6.0, 20.0), vband[0], vband[1], 0.5)["hcrit"]
    cnt = E.index_counts(x, T[None, :], np.zeros(1), E.phi_grid(20.0, 0.01), vband[0], vband[1], 0.02, hs, 0.5,
                         band_edges_deg=(6.0, 20.0))
    n_none = 0
    for b in range(2):
        for k, h in enumerate(hs):
            direct, samp = env[b, 0] <= h, cnt[b, 0, :, k] > 0
            assert not (samp & ~direct).any()
            miss = direct & ~samp
            assert (h - env[b, 0][miss] < 0.1).all()
            n_none += int((~direct).sum())
    assert n_none > 0                                                  # the profiles do cast shadows


def test_terrain_error_and_more_touchdown_points_only_remove_places():
    """Lowering the terrain between launch point and asset never raises a critical height (ray level), and on a map
    the landing circle, the terrain error and the stand-off each only remove places with no direct path."""
    for seed in range(4):
        x, T = _profile(seed)
        a = E.envelope(x, T[None, :], np.zeros(1), BANDS, 10.0, 2380.0, 0.0)["hcrit"]
        b = E.envelope(x, T[None, :], np.zeros(1), BANDS, 10.0, 2380.0, 0.5)["hcrit"]
        assert (b <= a).all()
    bumps = E.FuncTerrain(lambda x, y: 6.0 * np.sin(x / 37.0) * np.cos(y / 53.0) + 3.0 * np.sin((x + y) / 91.0), (3000.0, 3000.0))
    pad = (1500.0, 1500.0)
    base = E.Params(range_limit_m=500.0, n_az=720, circle_rings=2)
    full = E.pad_map(bumps, pad, base)
    no_err = E.pad_map(bumps, pad, base.with_(terrain_error_m=0.0), names=("full",))
    big = E.pad_map(bumps, pad, base.with_(circle_radius_m=100.0), names=("full",))
    some = 0
    for b in range(len(BANDS)):
        for h in (2.0, 6.0, 30.0):
            f = full.no_direct_path(b, h)
            assert not (f & ~full.no_direct_path(b, h, "centre")).any()          # the landing circle
            assert not (f & ~full.no_direct_path(b, h, "no_standoff")).any()     # the stand-off
            assert not (f & ~no_err.no_direct_path(b, h)).any()                  # the terrain error
            assert not (big.no_direct_path(b, h) & ~f).any()                     # a larger circle
            some += int(full.no_direct_path(b, h, "centre").sum())
    assert some > 0
    # asset heights are nested: a taller asset never gains the state
    assert not (full.no_direct_path(0, 6.0) & ~full.no_direct_path(0, 2.0)).any()


def test_map_is_deterministic():
    hill = E.FuncTerrain(lambda x, y: 20.0 * np.exp(-((x - 1700.0) ** 2 + (y - 1500.0) ** 2) / 8000.0), (3000.0, 3000.0))
    p = E.Params(range_limit_m=400.0, n_az=720, circle_rings=1)
    a = E.pad_map(hill, (1500.0, 1500.0), p)
    b = E.pad_map(hill, (1500.0, 1500.0), p)
    for name in a.H:
        assert np.array_equal(a.H[name], b.H[name], equal_nan=True)
    assert np.array_equal(a.cone, b.cone)
    assert np.array_equal(E.touchdown_points((0.0, 0.0), 50.0, 3), E.touchdown_points((0.0, 0.0), 50.0, 3))
    assert len(E.touchdown_points((0.0, 0.0), 50.0, 3)) == 37 and len(E.touchdown_points((0.0, 0.0), 50.0, 0)) == 1
    s1 = E.point_states(hill, (1500.0, 1500.0), [(1800.0, 1500.0), (1700.0, 1500.0)], p, index=True)
    s2 = E.point_states(hill, (1500.0, 1500.0), [(1800.0, 1500.0), (1700.0, 1500.0)], p, index=True)
    for k in s1:
        assert np.array_equal(s1[k], s2[k], equal_nan=True)


# ------------------------------------------------------------------------------------------------ the launch cone
def test_launch_cone_on_a_hill():
    """Proposition 2: a place above the straight line that leaves the launch point at the band's upper angle is
    reached by no path at any speed; a place below it that the launch point sees is reached."""
    hill = E.FuncTerrain(lambda x, y: 200.0 * np.exp(-((x - 2800.0) ** 2 + (y - 2000.0) ** 2) / (2.0 * 250.0 ** 2)), (5000.0, 4000.0))
    pad = (2000.0, 2000.0)
    x = 5.0 * np.arange(1, 241)
    for v_max in (2380.0, 20000.0):                                    # "at every speed": also far above escape speed
        X, Y, T, z0 = E.ray_fan(hill, pad, np.array([math.pi / 2]), x, 0.0, 0.0)   # towards the hill
        env = E.envelope(x, T, z0, BANDS, 10.0, v_max)
        for b, deg in enumerate(BANDS):
            line = z0[0] + x * math.tan(math.radians(deg)) + x * x / (2.0 * E.R_MOON)   # the local form of the cone
            above = env["above_cone"][b, 0]
            assert np.array_equal(above, T[0] > line) or np.abs(T[0] - line)[above != (T[0] > line)].max() < 1e-3
            assert np.isinf(env["hcrit"][b, 0][above]).all()
        # the hill's flank rises faster than 3, 6 and 12 degrees but not 20: the cone decides
        assert env["above_cone"][0, 0].any() and env["above_cone"][2, 0].any() and not env["above_cone"][3, 0].any()
        first = int(np.argmax(env["above_cone"][0, 0]))
        assert first > 3 and (env["hcrit"][0, 0, :first - 1] == 0.0).all()   # below the cone, in sight: struck
    # the same through the map and the point routine, with the landing circle: above the cone of every touchdown point
    p = E.Params(range_limit_m=1000.0, n_az=720, circle_rings=1, terrain_error_m=0.5)
    pm = E.pad_map(hill, pad, p)
    for b in range(len(BANDS)):
        m = pm.cone[b]
        assert np.isinf(pm.H["no_standoff"][b][m]).all()
    assert pm.cone[1].sum() > 0
    top = E.point_states(hill, pad, [(2800.0, 2000.0), (2150.0, 2000.0)], p, rings=3)
    assert top["above_cone"][1, 0] and math.isinf(top["hcrit_raw"][1, 0])     # the summit: above the 6 degree cone
    assert not top["above_cone"][3, 0] and top["hcrit_raw"][3, 0] < 6.0       # inside the 20 degree cone: reached
    assert not top["above_cone"][1, 1] and top["hcrit_raw"][1, 1] == 0.0      # low on the flank, in sight: struck
    wp = E.watch_points(hill, pm, band_deg=6.0, within_m=1000.0)
    assert wp["sees"]["0"].any() and wp["above_cone"][wp["sees"]["0"]].all()  # watch points here lie above the cone


def test_point_routine_equals_the_ray():
    """A point target is the last station of a ray from the touchdown point through it."""
    x, T = _profile(5, n=100)
    line = E.FuncTerrain(lambda xx, yy: np.interp(xx - 1000.0, np.concatenate([[0.0], x]), np.concatenate([[0.0], T])), (3000.0, 2000.0))
    p = E.Params(circle_rings=0, circle_radius_m=0.0, eroded_radius_m=0.0, terrain_error_m=0.5)
    env = E.envelope(x, T[None, :], np.zeros(1), BANDS, 10.0, 2380.0, 0.5, 8.0)
    for k in (20, 47, 90):
        s = E.point_states(line, (1000.0, 1000.0), [(1000.0 + x[k], 1000.0)], p)
        want = np.where(env["standoff"][:, 0, k], 0.0, env["hcrit"][:, 0, k])
        assert np.allclose(s["hcrit"][:, 0], want, atol=1e-6, equal_nan=True)


def test_grid_posts():
    assert E.n_grid_posts(100.0, 3000.0) == 2820
