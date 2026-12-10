"""B-134: a scene package can carry a terrain route for every edge of the road list (opt-in)."""
import hashlib, json, os, shutil, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
import pytest

from lunarsim import scene as S
from lunarsim.world import build_default_world

TRACE = os.path.join(ROOT, "data", "sample_traces", "P2_marketplace_seed3_v2.json")
ROUTES = os.path.join(ROOT, "data", "driving", "routes-v1.json")
pytestmark = pytest.mark.skipif(not (os.path.isfile(TRACE) and os.path.isfile(ROUTES)), reason="sample trace or routes missing")


def _digest(folder):
    return {f: hashlib.sha256(open(os.path.join(folder, f), "rb").read()).hexdigest() for f in sorted(os.listdir(folder))}


@pytest.fixture(scope="module")
def pk(tmp_path_factory):
    trace = json.load(open(TRACE, encoding="utf-8"))
    plain, plain2, roads, added = (str(tmp_path_factory.mktemp(n)) for n in ("plain", "plain2", "roads", "added"))
    S.build(json.loads(json.dumps(trace)), plain)
    S.build(json.loads(json.dumps(trace)), plain2, roads=False)
    S.build(json.loads(json.dumps(trace)), roads, roads=True)
    for f in os.listdir(plain):
        shutil.copy(os.path.join(plain, f), os.path.join(added, f))
    S.add_roads(added)
    return plain, plain2, roads, added


def test_off_by_default_and_identical(pk):
    plain, plain2, roads, added = pk
    assert _digest(plain) == _digest(plain2)
    assert "roads" not in S.read(plain)["index"]


def test_every_road_list_edge_has_its_routes(pk):
    plain, _, roads, _ = pk
    doc = json.load(open(ROUTES, encoding="utf-8"))
    pkg = S.read(roads)
    idx = pkg["index"]
    so = idx["pad_standoff_km"]
    want = set()
    for e in build_default_world().to_dict()["edges"]:
        want |= {(e["a"], e["b"]), (e["b"], e["a"])}
    got = {(r["a"], r["b"]): r for r in idx["roads"]["items"]}
    assert set(got) == want and len(idx["roads"]["items"]) == len(want) == 24
    items = idx["routes"]["items"]
    for (a, b), r in got.items():
        if a.startswith("PAD_") and b.startswith("PAD_"):          # no planned route between the pads
            xa, xb = idx["sites"][a], idx["sites"][b]
            assert r["routes"] == {} and abs(r["straight_m"] - np.hypot(xb[0] - xa[0], xb[1] - xa[1])) < 0.01
            continue
        assert list(r["routes"]) == ["0", "90", "180", "270", "night"]
        for light, i in r["routes"].items():
            it = items[i]
            assert it["leg"] == r["leg"] and it["lighting"] == light
            assert it["length_m"] == doc["legs"][r["leg"]][light]["length_m"]   # the engine's length for the leg
            blk = pkg["routes"][i]
            assert np.allclose(blk[0, :2], idx["sites"][a][:2], atol=6.0) and np.allclose(blk[-1, :2], idx["sites"][b][:2], atol=6.0)
            assert blk[0, 3] == 0.0 and abs(blk[-1, 3] - 1.0) < 1e-4 and (np.diff(blk[:, 3]) >= 0).all()
    w = build_default_world()
    edge = {}
    for e in w.to_dict()["edges"]:
        edge[(e["a"], e["b"])] = edge[(e["b"], e["a"])] = e
    detours = set()
    for (a, b), r in got.items():
        assert r["road_km"] == edge[(a, b)]["dist"] and r["slope"] == edge[(a, b)]["slope"]
        assert r["engine_km"] == w.distance_km(a, b) and r["engine_flat_km"] == w.equiv_flat_km(a, b)
        assert r["engine_path"] == w.path(a, b)
        if r["engine_path"] != [a, b]:
            detours.add(frozenset((a, b)))
            assert r["engine_km"] > r["road_km"]
    assert detours == {frozenset(("ISRU", "PSR"))}                 # the steep direct edge is slower than going by SCI_1


def test_the_run_is_untouched(pk):
    plain, _, roads, _ = pk
    d0, d1 = _digest(plain), _digest(roads)
    assert {f: h for f, h in d0.items() if f.startswith("chunk_")} == {f: h for f, h in d1.items() if f.startswith("chunk_")}
    i0, i1 = S.read(plain)["index"], S.read(roads)["index"]
    n = len(i0["routes"]["items"])
    assert i1["routes"]["items"][:n] == i0["routes"]["items"]       # the run's routes keep index and offset
    assert open(os.path.join(roads, "routes.bin"), "rb").read().startswith(open(os.path.join(plain, "routes.bin"), "rb").read())
    assert {k: v for k, v in i1.items() if k not in ("routes", "roads")} == {k: v for k, v in i0.items() if k != "routes"}
    assert S.replay_counts(S.read(roads)) == S.replay_counts(S.read(plain))


def test_adding_to_a_written_package_equals_building_with_the_option(pk):
    _, _, roads, added = pk
    assert _digest(added) == _digest(roads)
    S.add_roads(added)
    assert _digest(added) == _digest(roads)
