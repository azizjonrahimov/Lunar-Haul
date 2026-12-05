"""B-135 / E69: the skyline network's own arithmetic. Fast; no 80 m model needed. Only numpy is required: the test
that needs onnxruntime and the one that needs torch skip where those are not installed (nothing here uses onnx or
scikit-learn), and the tests that read the shipped files (data/site_atlas/skyline/) skip while those do not exist."""
import json
import math
import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools", "site_atlas"))
import skyline_nn as S  # noqa: E402

R = S.R_MOON


def small_grid(z, px=80.0):
    return S.Grid(np.asarray(z, np.float64), px, half=0.5 * px * len(z))


def closed_form_deg(d, height, h_obs, ground=0.0):
    """Elevation angle of a terrain point `height` above the sphere at map distance d from an observer at the pole,
    by plain spherical geometry: central angle g = 2 atan(d / 2R); el = atan2(rt cos g - ro, rt sin g)."""
    g = 2.0 * math.atan(d / (2.0 * R))
    rt, ro = R + height, R + ground + h_obs
    return math.degrees(math.atan2(rt * math.cos(g) - ro, rt * math.sin(g)))


# ------------------------------------------------------------------------------------------------ exact horizon
def test_smooth_sphere_gives_the_dip_of_the_horizon():
    g = small_grid(np.zeros((400, 400)))                                   # 32 km square of level ground
    steps = S.exact_steps(reach=14_000.0)
    for h in (2.0, 2.5, 10.0):
        m = S.march(g, [0.0], [0.0], [0.0], [h], S.BEARINGS, steps)
        sky = S.to_deg(m["sin"])[0, 0]
        dip = -math.degrees(math.acos(R / (R + h)))                        # closed form: the tangent to the sphere
        assert np.abs(sky - dip).max() < 2e-5, (h, sky.max(), dip)


def test_a_wall_on_the_sphere_matches_the_closed_form():
    n, px = 400, 80.0
    x = (np.arange(n) + 0.5) * px - 0.5 * n * px                           # pixel centres
    wall_from = 2000.0                                                     # pixels whose centre is at x >= 2040 m
    H = 300.0
    z = np.tile(np.where(x >= wall_from + 0.5 * px, H, 0.0), (n, 1))
    g = small_grid(z, px)
    for h in S.HEIGHTS:
        m = S.march(g, [0.0], [0.0], [0.0], [h], [90.0], S.exact_steps(reach=14_000.0))
        want = closed_form_deg(wall_from + 0.5 * px, H, h)                 # the wall's top edge, first full-height sample
        assert abs(float(S.to_deg(m["sin"])[0, 0, 0]) - want) < 1e-9
    # looking away from the wall there is only the sphere
    m = S.march(g, [0.0], [0.0], [0.0], [2.5], [270.0], S.exact_steps(reach=14_000.0))
    assert abs(float(S.to_deg(m["sin"])[0, 0, 0]) + math.degrees(math.acos(R / (R + 2.5)))) < 2e-5


def test_a_ramp_matches_the_closed_form_at_every_bearing():
    n, px, a = 400, 80.0, 0.07                                             # heights a * x: bilinear is exact on a plane
    x = (np.arange(n) + 0.5) * px - 0.5 * n * px
    g = small_grid(np.tile(a * x, (n, 1)), px)
    steps = S.exact_steps(reach=12_000.0)
    sky = S.to_deg(S.march(g, [0.0], [0.0], [0.0], [2.5], S.BEARINGS, steps)["sin"])[0, 0]
    for b in range(0, 360, 7):
        want = max(closed_form_deg(d, a * d * math.sin(math.radians(b)), 2.5) for d in steps)
        assert abs(float(sky[b]) - want) < 1e-9, b


def test_march_equals_the_link_tools_horizon_on_random_terrain():
    sys.path.insert(0, os.path.join(ROOT, "tools", "comms"))
    E = pytest.importorskip("earth_link")
    rng = np.random.default_rng(1)
    n, px = 300, 80.0
    z = np.cumsum(np.cumsum(rng.normal(0, 1.0, (n, n)), axis=0), axis=1) * 0.05
    g = small_grid(z, px)
    far = E.GridSampler(z, -0.5 * n * px, 0.5 * n * px, px)
    X, Y = rng.uniform(-3000, 3000, 6), rng.uniform(-3000, 3000, 6)
    steps = S.exact_steps(reach=8_000.0)
    z0, _ = g.sample(X, Y)
    for h in S.HEIGHTS:
        mine = S.to_deg(S.march(g, X, Y, z0, [h], S.BEARINGS, steps)["sin"])[0]
        ref = E.horizon_wedge(X, Y, far(X, Y).astype(float), np.full(6, h), S.BEARINGS, far, None, steps, near_max=1e9)
        assert np.abs(mine - ref).max() < 1e-7
    # two heights in one pass equal one height at a time; rays that leave the grid are ignored, not zero
    both = S.to_deg(S.march(g, X, Y, z0, S.HEIGHTS, S.BEARINGS, S.exact_steps(reach=20_000.0))["sin"])
    one = S.to_deg(S.march(g, X, Y, z0, [S.HEIGHTS[1]], S.BEARINGS, S.exact_steps(reach=20_000.0))["sin"])
    assert np.array_equal(both[1], one[0]) and np.isfinite(both).all()


def test_step_schedules_and_bands():
    s = S.exact_steps()
    assert s[0] == 40.0 and s[-1] <= S.REACH_M and np.all(np.diff(s) >= 40.0 - 1e-9)
    assert np.all(np.diff(s)[s[:-1] >= 4000.0] >= 80.0 - 1e-9) and np.all(np.diff(s) <= 0.005 * s[:-1] + 80.0 + 1e-9)
    h = S.exact_steps(halve=True)
    assert h[0] == 20.0 and len(h) > 1.9 * len(s)
    c = S.coarse_steps(800.0)
    assert c[0] == 400.0 and c[-1] == 150_000.0 and len(c) == 375
    b = S.band_index(len(c))
    assert b[:4].tolist() == [0, 1, 2, 3] and b[4:8].tolist() == [4] * 4 and b[8] == 5 and b[15] == 5 and b[16] == 6
    assert b[127] == 8 and b[128] == 9 and b[-1] == 9 and np.all(np.diff(b) >= 0) and b.max() == S.N_BANDS - 1


# ------------------------------------------------------------------------------------------------ features
def synthetic_coarse(seed=3):
    rng = np.random.default_rng(seed)
    n = 760
    z = np.cumsum(np.cumsum(rng.normal(0, 1.0, (n, n)), axis=0), axis=1)
    z = np.rint(3000.0 * (z - z.mean()) / np.abs(z - z.mean()).max())      # whole metres, like the shipped file
    return S.Grid(z.astype(np.float64), 800.0)


def test_features_are_deterministic_and_equal_the_plain_python_reference():
    g = synthetic_coarse()
    lat, lon = S.cap_points(12, 11)
    X, Y = S.xy_of(lat, lon)
    X[0], Y[0] = 290_000.0, 5_000.0                                        # near the grid's edge: bands without terrain
    a = S.coarse_features(g, X, Y)
    b = S.coarse_features(g, X, Y)
    assert all(np.array_equal(a[k], b[k]) for k in a) and np.isfinite(a["F"]).all()
    assert a["F"].shape == (12, 360, S.N_FEAT) and len(S.FEATURES) == 18
    one = S.coarse_features(g, X[3:4], Y[3:4], bearings=[17.0, 200.0])    # a point alone gives the same numbers
    assert np.allclose(one["F"][0], a["F"][3][[17, 200]], rtol=0, atol=1e-12)
    assert (a["F"][0, :, 10] == S.FILL_DEG).any()
    z = g.flat.tolist()
    for k in (0, 3, 7, 11):
        for brg in (0, 45, 133, 271, 359):
            ref = S.ref_features(z, g.n, g.px, float(X[k]), float(Y[k]), float(brg))
            assert np.abs(np.array(ref) - a["F"][k, brg]).max() < 1e-9, (k, brg)
    # the first input is the coarse skyline itself (the network's output is a correction to it)
    assert np.allclose(a["F"][..., 0], np.clip(a["sky"][S.PRIMARY], *S.CLIP_DEG), atol=1e-12)
    # no input is a coordinate: the same terrain turned by 90 degrees about the pole, seen from the turned point at
    # the turned bearing, gives the same 18 numbers
    gr = S.Grid(np.rot90(g.z, -1).copy(), 800.0)                           # (x, y) -> (y, -x): a quarter turn clockwise
    r = S.coarse_features(gr, Y[3:4], -X[3:4], bearings=[(17.0 + 90.0) % 360.0, (200.0 + 90.0) % 360.0])
    assert np.allclose(r["F"][0], a["F"][3][[17, 200]], rtol=0, atol=1e-7)


def test_coarse_file_codec_round_trip():
    q = np.rint(np.random.default_rng(5).normal(0, 2500, (40, 40))).astype(np.int16)
    q[0, 0], q[0, 1] = -9000, 10000                                        # differences that wrap in 16 bits still decode
    assert np.array_equal(S.decode_coarse(S.encode_coarse(q), 40), q)


# ------------------------------------------------------------------------------------------------ split
def test_block_split_has_no_leakage():
    lat, lon = S.cap_points(4000, 21)
    X, Y = S.xy_of(lat, lon)
    sp = S.blocks_and_folds(X, Y)
    sp2 = S.blocks_and_folds(X, Y)
    assert all(np.array_equal(sp[k], sp2[k]) for k in sp)
    bx, by = np.floor(X / S.BLOCK_M).astype(int), np.floor(Y / S.BLOCK_M).astype(int)
    key = bx * 100_000 + by
    assert len(np.unique(key)) == len(sp["block_keys"])
    for b in np.unique(sp["block"]):                                       # a block is one 30 km square and one fold
        m = sp["block"] == b
        assert len(np.unique(key[m])) == 1 and len(np.unique(sp["fold"][m])) == 1
    counts = np.bincount(sp["fold_of_block"], minlength=S.N_FOLDS)
    assert counts.max() - counts.min() <= 1 and set(np.unique(sp["fold"])) == set(range(S.N_FOLDS))
    for f in range(S.N_FOLDS):
        test, val = sp["fold"] == f, sp["val"][f]
        train = ~test & ~val
        assert not set(key[test]) & set(key[train]) and not set(key[test]) & set(key[val])
        assert not set(key[val]) & set(key[train]) and not (val & test).any() and val.any() and train.any()
    final_val = sp["val"][S.N_FOLDS]
    assert not set(key[final_val]) & set(key[~final_val])


# ------------------------------------------------------------------------------------------------ the shipped files
OUT = os.path.join(ROOT, "data", "site_atlas", "skyline")


def shipped(name):
    p = os.path.join(OUT, name)
    if not os.path.isfile(p):
        pytest.skip(f"{name} not built yet")
    return p


def vectors_and_weights():
    vec = json.load(open(shipped(S.VEC_NAME), encoding="utf-8"))
    W = json.load(open(shipped(S.WEIGHTS_NAME), encoding="utf-8"))
    F = np.array([v["features"] for v in vec["vectors"]], np.float32)
    want = np.array([[v["expected_skyline_deg"][f"{h:g}m"] for h in S.HEIGHTS] for v in vec["vectors"]])
    return vec, W, F, want


def test_json_weights_forward_pass_gives_the_expected_skyline():
    """Plain Python only (no torch, no onnxruntime): what a JavaScript port has to reproduce."""
    vec, W, F, want = vectors_and_weights()
    assert len(vec["vectors"]) == 20 and W["inputs"] == S.FEATURES and vec["feature_names"] == S.FEATURES
    assert [len(W["layers"][k]["bias"]) for k in range(3)][-1] == len(S.HEIGHTS)
    o_json = np.array([S.ref_forward(W, [float(x) for x in row]) for row in F])
    assert np.abs(o_json - want).max() < 1e-4
    o_json64 = np.array([S.ref_forward(W, v["features"]) for v in vec["vectors"]])     # float64 inputs: the same answer
    assert np.abs(o_json64 - want).max() < 1e-4


def test_onnx_output_equals_the_json_weights_forward_pass():
    ort = pytest.importorskip("onnxruntime")
    vec, W, F, want = vectors_and_weights()
    sess = ort.InferenceSession(shipped(S.ONNX_NAME), providers=["CPUExecutionProvider"])
    o_onnx = sess.run(["skyline_deg"], {"features": F})[0]
    o_json = np.array([S.ref_forward(W, [float(x) for x in row]) for row in F])
    assert o_onnx.shape == (20, len(S.HEIGHTS))
    assert np.abs(o_onnx - want).max() < 1e-5 and np.abs(o_json - o_onnx).max() < 1e-4
    one = sess.run(["skyline_deg"], {"features": F[:1]})[0]               # one row or twenty: the same
    assert np.abs(one - o_onnx[:1]).max() < 1e-6


def test_pytorch_output_equals_onnx_and_json_weights():
    torch = pytest.importorskip("torch")
    vec, W, F, want = vectors_and_weights()
    net = S.make_net(len(W["layers"][0]["bias"]), W["mean"], W["std"])     # PyTorch, rebuilt from the JSON weights
    with torch.no_grad():
        for layer, w in zip((net.l1, net.l2, net.l3), W["layers"]):
            layer.weight.copy_(torch.tensor(w["weight"], dtype=torch.float32))
            layer.bias.copy_(torch.tensor(w["bias"], dtype=torch.float32))
        o_torch = net(torch.from_numpy(F)).numpy()
    o_json = np.array([S.ref_forward(W, [float(x) for x in row]) for row in F])
    assert np.abs(o_json - o_torch).max() < 1e-4 and np.abs(o_torch - want).max() < 1e-5
    try:
        import onnxruntime as ort
    except ImportError:
        return                                                             # the ONNX half is the test above
    sess = ort.InferenceSession(shipped(S.ONNX_NAME), providers=["CPUExecutionProvider"])
    assert np.abs(sess.run(["skyline_deg"], {"features": F})[0] - o_torch).max() < 1e-5


def test_shipped_coarse_file_gives_the_test_vectors_features():
    vec = json.load(open(shipped(S.VEC_NAME), encoding="utf-8"))
    raw = open(shipped(S.COARSE_NAME), "rb").read()
    assert len(raw) < S.FILE_LIMIT and raw[:2] == b"\x1f\x8b"
    q = S.decode_coarse(raw, 760)
    g = S.Grid(q.astype(np.float64), 800.0)
    z = q.reshape(-1).tolist()
    X = np.array([v["x_m"] for v in vec["vectors"]])
    Y = np.array([v["y_m"] for v in vec["vectors"]])
    F = S.coarse_features(g, X, Y)["F"]
    for k, v in enumerate(vec["vectors"]):
        x, y = S.xy_of(v["lat"], v["lon"])
        assert abs(float(x) - v["x_m"]) < 1e-6 and abs(float(y) - v["y_m"]) < 1e-6
        ref = S.ref_features(z, 760, 800.0, v["x_m"], v["y_m"], float(v["grid_bearing_deg"]))
        assert np.abs(np.array(ref) - np.array(v["features"])).max() < 1e-9
        assert np.abs(F[k, v["grid_bearing_deg"]] - np.array(v["features"])).max() < 1e-9
        assert abs((v["grid_bearing_deg"] - v["lon"]) % 360.0 - v["azimuth_from_north_deg"]) < 1e-5
    full = vec["full_skyline"]
    assert len(full["network_deg_2.5m"]) == 360 and abs(full["x_m"] - X[0]) < 1e-9


def test_card_says_what_the_results_file_says():
    card = json.load(open(shipped(S.CARD_NAME), encoding="utf-8"))
    res_path = os.path.join(ROOT, "results", "E69_skyline_nn.json")
    if not os.path.isfile(res_path):
        pytest.skip("results file not built yet")
    res = json.load(open(res_path, encoding="utf-8"))
    assert card["hypotheses"] == {k: v["outcome"] for k, v in res["hypotheses"].items()}
    assert card["errors_per_fold_deg_2.5m"] == res["per_fold"]["2.5 m"]
    for h in res["hypotheses"].values():
        assert h["outcome"] in ("supported", "partly", "not supported")
    assert os.path.getsize(os.path.join(OUT, S.ONNX_NAME)) == card["files"][S.ONNX_NAME]["bytes"] < 100_000
