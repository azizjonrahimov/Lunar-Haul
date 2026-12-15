"""HaulNet-Edge (Phase 9): the integer model against the float one, its check vectors, the gate without a square
root, the fleet link (adapters, features from neutral records, frames) and the generated C. The model is not trained
here (tools/phase9/edge_train.py); tests that need the model files skip when they are not there, and the C is
compiled only where zig's compiler is installed (pip install ziglang)."""
import copy
import importlib.util
import json
import os
import subprocess
import sys

import numpy as np
import pytest

from lunarsim import p8 as P8
from lunarsim.config import library
from lunarsim.engine import Simulation
from lunarsim.haulnet import edge as E, edge_c as C, expert as X, features as F, link as L

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
needs_model = pytest.mark.skipif(not (os.path.isfile(E.INT_PATH) and os.path.isfile(E.FLOAT_PATH)), reason="no trained edge model (tools/phase9/edge_train.py)")
HAVE_ZIG = importlib.util.find_spec("ziglang") is not None


def _random_float_doc(seed=0, members=3, h=32):
    rng = np.random.default_rng(seed)
    shapes = {"phi": (h, F.N_OFFER), "ctx": (h, F.N_CONTEXT), "rho1": (h, 4 * h), "rho2": (1, h),
              "job1": (h, F.N_OFFER - 2 + F.N_CONTEXT), "job2": (h, h), "out": (5, h)}
    mem = []
    for _ in range(members):
        m = {}
        for n, (o, i) in shapes.items():
            m[n + ".w"] = (rng.normal(0, 1.0 / np.sqrt(i), (o, i))).tolist()
            m[n + ".b"] = rng.normal(0, 0.1, o).tolist()
        mem.append(m)
    return {"format": E.FORMAT, "version": E.VERSION, "kind": "float", "name": "random", "arch": {"h": h, "members": members, "k_max": E.K_MAX},
            "features": {"offer": list(F.OFFER_FEATURES), "context": list(F.CONTEXT_FEATURES)}, "members": mem,
            "calibration": {"risk_a": [1.3, 0.7], "risk_b": [-0.4, 0.2], "eta_widen": 0.05}, "gate": {"z": 1.0, "margin": 0.05, "agree": True}}


def _decisions(seed=1, n=300):
    rng = np.random.default_rng(seed)
    ctx = rng.uniform(0, 1, (n, F.N_CONTEXT)) * np.array([3, 4, 3, 1, 1, 7, 3, 1, 0.75, 3, 1])
    X_ = rng.uniform(0, 1, (n, E.K_MAX, F.N_OFFER)) * np.array([10, 1, 2, 0.4, 1, 1, 1, 1, 4, 4, 4, 1, 7, 3, 1, 1, 1, 1, 1, 0.1, 1, 1, 1, 4])
    mask = np.arange(E.K_MAX)[None, :] < rng.integers(1, E.K_MAX + 1, n)[:, None]
    return ctx, X_, mask


# ------------------------------------------------------------------------------------------ the integer arithmetic
def test_inputs_are_rounded_to_int16_and_saturate():
    q = E.quantise_inputs(np.array([0.0, 1.0, -1.0, 0.00024, 0.00025, 15.9999, 100.0, -100.0]))
    assert q.tolist() == [0, 2048, -2048, 0, 1, 32767, 32767, -32768]


def test_the_rounding_shift_is_symmetric_about_zero():
    v = np.array([5, -5, 6, -6, 7, -7, 0, 1, -1])
    assert E._rshift(v, 2).tolist() == [1, -1, 2, -2, 2, -2, 0, 0, 0]       # 1.25, 1.5 and 1.75, halves away from zero


def test_the_integer_model_follows_the_float_one_on_a_random_network():
    doc = _random_float_doc()
    ctx, X_, mask = _decisions()
    fnet, qnet = E.EdgeNet(doc), E.EdgeInt(E.quantise(doc, ctx, X_, mask))
    err, same, n = 0.0, 0, 0
    for i in range(len(ctx)):
        k = int(mask[i].sum())
        a, b = fnet.forward(ctx[i], X_[i, :k]), qnet.forward(ctx[i], X_[i, :k])
        err = max(err, float(np.abs(a["adv_members"] - b["adv_members"]).max()))
        spread = float(np.ptp(a["adv_mean"])) if k > 1 else 0.0
        if k > 1 and spread > 0.2:                       # where the float model has a clear order, the integers keep its first choice
            n += 1
            same += int(np.argmin(a["adv_mean"] - a["adv_mean"][0]) == np.argmin(b["adv_mean"] - b["adv_mean"][0]))
        assert np.allclose(a["risk"], b["risk"], atol=0.03)
    assert err < 0.08, f"largest error of a member's score: {err}"
    assert n > 50 and same / n > 0.97


def test_no_sum_can_pass_an_int32_and_quantise_refuses_a_layer_that_could():
    doc = _random_float_doc(2)
    ctx, X_, mask = _decisions(2)
    q = E.quantise(doc, ctx, X_, mask)
    for m in q["members"]:
        for name, Ly in m.items():
            w, b = np.array(Ly["w"]), np.array(Ly["b"])
            assert np.abs(w).max() <= 127 and np.abs(w).sum(axis=1).max() * 32768 + np.abs(b).max() < 2 ** 31, name
            assert 1 <= Ly["sh"] <= 62 and 0 < Ly["m"] < 2 ** 31
    big = copy.deepcopy(doc)
    big["members"][0]["phi.b"] = [1e9] * 32
    with pytest.raises(ValueError):
        E.quantise(big, ctx, X_, mask)


def test_the_integer_gate_is_the_float_formula_without_the_square_root():
    doc = _random_float_doc(3, members=4)
    ctx, X_, mask = _decisions(3, 400)
    qnet = E.EdgeInt(E.quantise(doc, ctx, X_, mask))
    opened = 0
    for i in range(len(ctx)):
        k = int(mask[i].sum())
        r = qnet.run_q(E.quantise_inputs(ctx[i]), E.quantise_inputs(X_[i, :k]))
        rel = (r["adv_q"] - r["adv_q"][:, :1]).astype(float)
        mean, std = rel.mean(axis=0), rel.std(axis=0)
        want = int(np.argmin(mean)) if k > 1 else 0
        margin = qnet.I["gate_margin_q"]
        edge_case = abs(mean[want] + std[want] + margin) < 1e-6
        sure = want != 0 and mean[want] + std[want] < -margin and bool(np.all(rel[:, want] < 0))
        assert r["wanted"] == want
        if not edge_case:
            assert r["pick"] == (want if sure else 0) and r["handed_back"] == (want != 0 and not sure)
        opened += int(r["pick"] != 0)
        assert r["pick"] in (0, r["wanted"])                      # the gate only ever hands back
    assert 0 < opened < len(ctx)


def test_one_offer_is_never_a_choice_and_the_order_of_the_other_offers_does_not_matter():
    doc = _random_float_doc(4)
    ctx, X_, mask = _decisions(4, 50)
    qnet = E.EdgeInt(E.quantise(doc, ctx, X_, mask))
    r = qnet.run_q(E.quantise_inputs(ctx[0]), E.quantise_inputs(X_[0, :1]))
    assert (r["pick"], r["wanted"], r["handed_back"]) == (0, 0, False)
    with pytest.raises(ValueError):
        qnet.run_q(E.quantise_inputs(ctx[0]), E.quantise_inputs(np.zeros((7, F.N_OFFER))))
    c, x = E.quantise_inputs(ctx[1]), E.quantise_inputs(X_[1])
    a = qnet.run_q(c, x, gated=False)
    perm = [0, 3, 1, 5, 2, 4]                                         # offer 0 stays the marketplace's pick
    b = qnet.run_q(c, x[perm], gated=False)
    assert [int(v) for v in b["adv_sum"]] == [int(a["adv_sum"][p]) for p in perm]
    assert b["pick"] == perm.index(a["pick"])


# ------------------------------------------------------------------------------------------ the trained model
@needs_model
def test_the_model_file_is_the_frozen_one_and_reproduces_its_check_vectors():
    import hashlib
    assert hashlib.sha256(open(E.INT_PATH, "rb").read()).hexdigest() == open(E.INT_PATH + ".sha256").read().strip()
    q = json.load(open(E.INT_PATH, encoding="utf-8"))
    net = E.EdgeInt(q)
    assert net.schema == E.schema_hash(F.OFFER_FEATURES, F.CONTEXT_FEATURES)
    assert len(q["check"]) >= 20
    for v in q["check"]:
        r = net.run_q(np.array(v["ctx_q"]), np.array(v["x_q"]))
        assert (int(r["pick"]), int(r["wanted"]), bool(r["handed_back"])) == (v["pick"], v["wanted"], v["handed_back"])
        assert [int(a) for a in r["adv_sum"]] == v["adv_sum"]
        assert r["eta_q"].astype(int).tolist() == v["eta_q"] and r["risk_q"].astype(int).tolist() == v["risk_q"]
    assert net.flash_bytes < 64 * 1024                                # the tables fit the smallest board we name four times over


@needs_model
def test_the_integer_model_stays_close_to_its_float_parent_on_the_check_inputs():
    q = json.load(open(E.INT_PATH, encoding="utf-8"))
    fnet, qnet = E.EdgeNet.load(), E.EdgeInt(q)
    one = float(1 << E.IN_Q)
    for v in q["check"]:
        ctx, X_ = np.array(v["ctx_q"]) / one, np.array(v["x_q"]) / one
        a, b = fnet.forward(ctx, X_), qnet.forward(ctx, X_)
        # 8-bit weights: a member's score moves by up to 0.16 on the tuning decisions (mean 0.006; edge_training.json)
        assert np.abs(a["adv_members"] - b["adv_members"]).max() < 0.2
        assert np.abs(a["adv_mean"] - b["adv_mean"]).max() < 0.1
        assert np.abs(np.log(a["eta"]) - np.log(b["eta"])).max() < 0.4


@needs_model
def test_the_edge_model_is_a_dispatch_rule_and_with_a_gate_that_never_opens_it_is_the_marketplace():
    from lunarsim import dispatch as D
    sc = library()["P3-default"]
    sc = P8.all_on(sc.with_(landings_per_year={k: v * 4 for k, v in sc.landings_per_year.items()}))
    st = {}
    a = Simulation(sc, E.edge(stats=st), seed=11)
    a.run()
    assert st["with_choice"] > 0 and st["changed"] + st["handed_back"] == st["wanted_other"]
    q = json.load(open(E.INT_PATH, encoding="utf-8"))
    q["int"]["gate_margin_q"] = 10 ** 9                               # a margin no offer can clear
    shut = Simulation(sc, E.edge(model=E.EdgeInt(q)), seed=11)
    mk = Simulation(sc, D.marketplace, seed=11)
    shut.run(), mk.run()
    assert [(c.id, c.t_delivered) for c in shut.all_cargo] == [(c.id, c.t_delivered) for c in mk.all_cargo]


# ------------------------------------------------------------------------------------------ the fleet link
def _captured(n=40):
    sc = library()["P3-default"]
    sc = P8.all_on(sc.with_(landings_per_year={k: v * 6 for k, v in sc.landings_per_year.items()}))
    got = []

    def choose(sim, cands, state):
        if len(cands) >= 2 and len(got) < n:
            waiting = [c for c in sim.waiting if not c.stranded and c.id not in state["taken"]]
            free = list({o[1].id: o[1] for o in cands}.values())
            got.append((F.decision_features(sim, cands, waiting, free), L.records_from_sim(sim, cands, waiting, free)))
        return 0
    Simulation(sc, X.with_selector(choose), seed=4).run_until(2500.0)
    assert len(got) >= 10
    return got


def test_features_from_neutral_records_are_the_simulators_features():
    for (ctx, X_), (base, offers, status, registry) in _captured():
        c2, x2 = L.features_from_records(base, offers, status, registry)
        assert np.array_equal(ctx, c2)
        assert np.allclose(X_, x2, rtol=0, atol=1e-12)


def _as_messages(status, registry, now_s):
    """The same fleet, each rover speaking another maker's message family."""
    fams, out = ("vda5050", "massrobotics", "ros2"), {}
    from datetime import datetime, timezone
    iso = datetime.fromtimestamp(now_s, tz=timezone.utc).isoformat().replace("+00:00", "Z")
    for i, (vid, s) in enumerate(sorted(status.items())):
        frac = s.battery_wh / registry[vid].battery_full_wh
        fam = fams[i % 3]
        if fam == "vda5050":
            msg = {"headerId": 7, "timestamp": iso, "version": "2.0.0", "manufacturer": "A", "serialNumber": f"A-{vid}", "lastNodeId": s.location,
                   "agvPosition": {"x": 1.0, "y": 2.0, "theta": 0.0, "mapId": "base", "positionInitialized": True},
                   "batteryState": {"batteryCharge": frac * 100.0, "charging": False}, "operatingMode": "AUTOMATIC", "errors": [], "loads": [],
                   "makerSpecific": {"wheelTemp": 31}}
        elif fam == "massrobotics":
            msg = {"uid": f"B-{vid}", "timestamp": iso, "operationalState": "idle", "location": {"x": 1.0, "y": 2.0, "z": 0.0, "angle": {}, "planarDatum": "base"},
                   "batteryPercentage": frac * 100.0, "errorCodes": []}
        else:
            msg = {"stamp": now_s, "battery": {"percentage": frac, "voltage": 96.0, "charge": float("nan")}, "pose": {"x": 1.0, "y": 2.0}, "vendor_blob": "x"}
        out[vid] = (fam, msg)
    return out


def test_three_message_families_give_the_decision_the_neutral_records_give():
    doc = _random_float_doc(6, members=4)
    ctx, X_, mask = _decisions(6)
    net = E.EdgeInt(E.quantise(doc, ctx, X_, mask))
    seen = set()
    for (c, x), (base, offers, status, registry) in _captured(30):
        now = 1000.0 + next(iter(status.values())).t_s
        for s in status.values():
            s.t_s = now
        msgs = _as_messages(status, registry, now)
        seen |= {f for f, _ in msgs.values()}
        r = L.decide_from_messages(net, base, offers, msgs, registry, now_s=now + 5.0)
        assert r["refused"] is None
        want = net.run_q(E.quantise_inputs(c), E.quantise_inputs(x))
        assert (r["pick"], r["wanted"], r["handed_back"]) == (want["pick"], want["wanted"], want["handed_back"])
        assert all(k in ("makerSpecific", "vendor_blob") for v in r["skipped"].values() for k in v)   # unknown fields are named, not used
    assert seen == {"vda5050", "massrobotics", "ros2"}


def test_what_the_link_refuses_leaves_the_marketplaces_choice():
    doc = _random_float_doc(7, members=4)
    ctx, X_, mask = _decisions(7)
    net = E.EdgeInt(E.quantise(doc, ctx, X_, mask))
    (c, x), (base, offers, status, registry) = _captured(12)[-1]
    now = 5000.0
    for s in status.values():
        s.t_s = now
    msgs = _as_messages(status, registry, now)
    assert L.decide_from_messages(net, base, offers, msgs, registry, now_s=now)["refused"] is None
    late = L.decide_from_messages(net, base, offers, msgs, registry, now_s=now + L.STALE_S + 1)         # a stale status
    assert late["pick"] == 0 and "old" in late["refused"]
    vid = offers[0].vehicle_id
    fam, msg = msgs[vid]
    broken = dict(msgs)
    broken[vid] = (fam, {k: v for k, v in msg.items() if k not in ("batteryState", "batteryPercentage", "battery")})   # no battery reading
    assert L.decide_from_messages(net, base, offers, broken, registry, now_s=now)["pick"] == 0
    missing = {k: v for k, v in msgs.items() if k != vid}                                                # a rover that said nothing
    r = L.decide_from_messages(net, base, offers, missing, registry, now_s=now)
    assert r["pick"] == 0 and "no status" in r["refused"]
    assert L.decide_from_messages(net, base, offers, {**msgs, vid: ("unknown-family", {})}, registry, now_s=now)["pick"] == 0
    with pytest.raises(L.Refused):
        L.from_vda5050({"serialNumber": "x", "timestamp": "2031-01-01T00:00:00Z", "batteryState": {"batteryCharge": 140}}, registry[vid])
    with pytest.raises(L.Refused):
        L.from_ros2({"stamp": 1.0, "battery": {"percentage": 55.0}}, registry[vid])                     # a percentage sent as 0..100 where 0..1 is meant


def test_units_each_family_is_read_in_its_own():
    reg = L.RegistryEntry(3, "A", 1500.0, 40000.0, 800.0)
    a = L.from_vda5050({"serialNumber": "s", "timestamp": "2031-01-01T00:00:00Z", "batteryState": {"batteryCharge": 25.0}, "loads": [{"weight": 120.5}, {"weight": 30}]}, reg)
    b = L.from_massrobotics({"uid": "u", "timestamp": "2031-01-01T00:00:00Z", "batteryPercentage": 25.0}, reg)
    c = L.from_ros2({"stamp": 0.0, "battery": {"percentage": 0.25}}, reg)
    d = L.from_ros2({"stamp": 0.0, "battery": {"percentage": float("nan"), "charge": 104.1666667, "voltage": 96.0}}, reg)
    assert a.battery_wh == b.battery_wh == c.battery_wh == 10000.0 and abs(d.battery_wh - 10000.0) < 1e-3
    assert a.load_kg == 150.5 and a.t_s == b.t_s
    charging = L.from_vda5050({"serialNumber": "s", "timestamp": "2031-01-01T00:00:00Z", "batteryState": {"batteryCharge": 25.0, "charging": True}}, reg)
    assert a.ready and not charging.ready


def test_a_frame_comes_back_as_it_went_and_a_damaged_one_is_refused():
    ctx, X_, mask = _decisions(8, 20)
    schema = E.schema_hash(F.OFFER_FEATURES, F.CONTEXT_FEATURES)
    for i in range(len(ctx)):
        k = int(mask[i].sum())
        f = L.encode_frame(ctx[i], X_[i, :k], schema)
        assert len(f) == 8 + 2 * F.N_CONTEXT + 2 * F.N_OFFER * k + 2 <= 320
        c, x = L.decode_frame(f, schema)
        assert np.array_equal(c, E.quantise_inputs(ctx[i])) and np.array_equal(x, E.quantise_inputs(X_[i, :k]))
    f = L.encode_frame(ctx[0], X_[0, :3], schema)
    for bad in (f[:-1], f[:6], bytes([f[0] ^ 1]) + f[1:], f[:2] + bytes([9]) + f[3:], f[:3] + bytes([0]) + f[4:], f[:40] + bytes([f[40] ^ 0x10]) + f[41:]):
        with pytest.raises(L.Refused):
            L.decode_frame(bad, schema)
    with pytest.raises(L.Refused):
        L.decode_frame(f, schema ^ 1)                                 # a sender that means other features
    assert E.schema_hash(F.OFFER_FEATURES[::-1], F.CONTEXT_FEATURES) != schema
    assert L.crc16(b"123456789") == 0x29B1                            # the published check value of CRC-16/CCITT-FALSE


# ------------------------------------------------------------------------------------------ the C
@needs_model
def test_the_c_files_in_the_repository_are_the_ones_the_model_file_gives():
    q = json.load(open(E.INT_PATH, encoding="utf-8"))
    for name, text in C.emit(q).items():
        path = os.path.join(ROOT, "firmware", "haulnet_edge", name)
        assert os.path.isfile(path), f"{name} is missing: run tools/phase9/edge_c.py"
        assert open(path, encoding="utf-8").read() == text, f"{name} is stale: run tools/phase9/edge_c.py"
    src = open(os.path.join(ROOT, "firmware", "haulnet_edge", "haulnet_edge.c"), encoding="utf-8").read()
    for word in ("float", "double", "malloc", "free(", "#include <math", "#include <string", "#include <stdlib"):
        assert word not in src, f"the generated C uses {word}"


@needs_model
@pytest.mark.skipif(not HAVE_ZIG, reason="no C compiler (pip install ziglang)")
def test_the_c_gives_the_python_integer_models_answers_bit_for_bit(tmp_path):
    d = os.path.join(ROOT, "firmware", "haulnet_edge")
    exe = str(tmp_path / "t.exe")
    r = subprocess.run([sys.executable, "-m", "ziglang", "cc", "-std=c99", "-O2", "-Wall", "-Wextra", "-Werror", "-I", d,
                        os.path.join(d, "haulnet_edge.c"), os.path.join(d, "test_vectors.c"), "-o", exe], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-2000:]
    t = subprocess.run([exe], capture_output=True, text=True)
    assert t.returncode == 0 and t.stdout.startswith("OK"), t.stdout
