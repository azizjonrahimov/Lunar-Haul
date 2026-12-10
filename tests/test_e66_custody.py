"""B-132, E66 (PREREG7 section 23): custody messages in LRIP, a replay. The runner's parts on hand-built cases, the
noting subclass against the engine's own run, and (when the results file is there) the stored table."""
import json, math, os, sys, warnings
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools", "atc"))
import numpy as np
import pytest

import run_e66 as R
from lunarsim import Simulation
from lunarsim.atc import p5 as P5, regimes as G

RESULT = os.path.join(ROOT, "results", "E66_custody.json")
NAN = float("nan")


# ------------------------------------------------------------------------------------------------ the messages
def test_sizes_are_the_registered_ones_and_rest_on_the_codec_overhead():
    from lunarsim.atc.lrip import codec as C
    assert 16 + 24 + 16 + 16 + 3 + 4 + 4 + 12 + 16 + 32 + 4 + 5 == R.PAYLOAD_BITS == 152
    assert {v["signed"] - v["payload"] for v in C.size_table().values()} == {R.OVERHEAD_SIGNED_B} == {84}
    assert R.SIZE == {"receipt": 103, "pod": 167}
    assert R.LIFE_S == 14 * 86400 and R.LIFE_VARIANT_S == 3600


def test_a_stop_message_with_one_item_is_the_item_message():
    assert R.stop_bytes(1, "receipt") == R.SIZE["receipt"] and R.stop_bytes(1, "pod") == R.SIZE["pod"]
    assert R.stop_bytes(3, "receipt") == math.ceil((76 + 3 * 76) / 8) + 84 == 122
    assert R.stop_bytes(3, "pod") < 3 * R.SIZE["pod"]


def test_the_messages_are_not_in_the_lrip_schema():
    from lunarsim.atc.lrip import codec as C
    assert not {"CUSTODY_RECEIPT", "PROOF_OF_DELIVERY"} & set(C.size_table())


# ------------------------------------------------------------------------------------------------ the hand-offs
SEGS = [["BASE", "PAD", 10.0, 11.0, 0.0],          # empty to the pad
        ["PAD", "PAD", 11.0, 11.5, 0.0],           # a wait for an apron slot
        ["PAD", "PAD", 11.5, 12.0, 0.0],           # loading
        ["PAD", "PAD", 12.0, 12.2, 300.0],         # a wait at the bay, loaded
        ["PAD", "ISRU", 12.2, 14.0, 300.0],
        ["ISRU", "ISRU", 14.0, 14.5, 300.0],       # unloading
        ["ISRU", "ISRU", 14.5, 15.0, 0.0],         # loading the return load
        ["ISRU", "PAD", 15.0, 17.0, 80.0],
        ["PAD", "PAD", 17.0, 17.3, 80.0]]


def test_pick_up_is_when_the_load_is_on_board_at_the_origin():
    t_out, p_out, t_back, p_back = R._pick_times(SEGS)
    assert (t_out, p_out) == (12.0, "PAD")          # the end of loading, not the award (10.0) and not the departure
    assert (t_back, p_back) == (15.0, "ISRU")
    assert R._pick_times(SEGS[:6])[2:] == (None, None)             # no return load
    assert R._pick_times([["A", "B", 0.0, 1.0, 0.0]]) == (None, None, None, None)


def item(i, owner="A", origin="PAD", dest="ISRU", t_del=14.5, kg=150.0):
    return {"id": i, "owner": owner, "kg": kg, "origin": origin, "dest": dest, "prio": 2, "t_del": t_del}


def note(jobs):
    return {"jobs": jobs, "pads": ["PAD"], "nights": [], "vehicle_owner": {1: "A", 2: "B"}}


def job(items, backhaul=(), vehicles=(1,), owners=("A",), t=10.0, segs=None):
    return {"t": t, "vehicles": list(vehicles), "owners": list(owners), "route": ["ISRU"], "items": list(items),
            "backhaul": list(backhaul), "segs": {v: (segs or SEGS) for v in vehicles}}


def test_one_row_an_item_and_a_hand_off_with_kinds_and_owners():
    H = R.handoffs(note([job([item(1), item(2, owner="B")], [item(3, origin="ISRU", dest="PAD", t_del=17.3, kg=80.0)])]),
                   0.0, 100.0)
    assert len(H) == 6
    by = {(h["item"], h["kind"]): h for h in H}
    assert by[(1, "receipt")]["frm"] == "lander" and by[(1, "receipt")]["t"] == [12.0] and by[(1, "receipt")]["place"] == "PAD"
    assert by[(3, "receipt")]["frm"] == "site" and by[(3, "receipt")]["t"] == [15.0]
    assert by[(1, "pod")]["t"] == [14.5] and by[(1, "pod")]["place"] == "ISRU" and by[(3, "pod")]["t"] == [17.3]
    assert not by[(1, "pod")]["differ"] and by[(2, "pod")]["differ"]       # the vehicle is A's, item 2 is B's
    assert not any(h["bad"] for h in H)


def test_a_team_lift_gives_a_message_from_each_vehicle_and_differs_when_the_owners_do():
    H = R.handoffs(note([job([item(1)], vehicles=(1, 2), owners=("A", "B"))]), 0.0, 100.0)
    assert [h["vehicles"] for h in H] == [[1, 2], [1, 2]] and all(len(h["t"]) == 2 for h in H)
    assert all(h["team"] and h["differ"] and h["team_differ"] for h in H)
    same = R.handoffs(note([job([item(1)], vehicles=(1, 2), owners=("A", "A"))]), 0.0, 100.0)
    assert not any(h["differ"] or h["team_differ"] for h in same)


def test_pin_two_stops_on_a_second_job_a_late_pick_up_or_a_wrong_place():
    with pytest.raises(SystemExit, match="two started jobs"):
        R.handoffs(note([job([item(1)]), job([item(1)], t=20.0)]), 0.0, 100.0)
    with pytest.raises(SystemExit, match="pin 2"):                 # delivered before the load is on board
        R.handoffs(note([job([item(1, t_del=11.9)])]), 0.0, 100.0)
    with pytest.raises(SystemExit, match="pin 2"):                 # the load comes on board away from the origin
        R.handoffs(note([job([item(1, origin="CONSTR")])]), 0.0, 100.0)
    H = R.handoffs(note([job([item(1, t_del=11.9)])]), 50.0, 100.0)   # the same outside the window: flagged, not raised
    assert all(h["bad"] for h in H)


# ------------------------------------------------------------------------------------------------ the numbers
def test_site_numbers_count_shares_of_all_messages_and_the_censored_mean():
    t0 = np.array([0.0, 100.0, 200.0, 300.0])
    td = np.array([30.0, 500.0, NAN, NAN])
    s = R.site_stats(t0, td, np.array([False, False, False, True]), 1000.0)
    assert (s["n"], s["delivered"], s["lost"], s["censored"]) == (4, 2, 1, 1)
    assert s["share_60s"] == 0.25 and s["share_600s"] == 0.5 and s["share_1h"] == 0.5 and s["share_lost"] == 0.25
    assert s["delay_mean_s"] == 215.0 and s["delay_max_s"] == 400.0
    assert s["delay_cens_mean_s"] == (30.0 + 400.0 + 800.0 + 700.0) / 4
    assert R.site_stats(t0[:0], td[:0], np.zeros(0, bool), 1000.0) == {"n": 0}


def test_earth_numbers_and_the_pairs():
    t0 = np.array([0.0, 0.0, 0.0])
    own, led = np.array([1800.0, 90000.0, NAN]), np.array([7200.0, 90000.0, NAN])
    e = R.earth_stats(t0, own)
    assert e["share_1h"] == pytest.approx(1 / 3) and e["share_24h"] == pytest.approx(1 / 3) and e["share_14d"] == pytest.approx(2 / 3)
    p = R.pair_stats(own, led)
    assert (p["both"], p["neither"]) == (2, 1) and p["ledger_minus_own_mean_s"] == 2700.0
    assert p["share_own_sooner_by_1h"] == 0.5


def test_unsettled_hours_are_the_union_over_an_items_hand_offs_and_a_team_counts_once():
    M = [{"item": 1, "kind": "receipt", "t0": 0.0}, {"item": 1, "kind": "pod", "t0": 3600.0},
         {"item": 2, "kind": "pod", "t0": 0.0}, {"item": 2, "kind": "pod", "t0": 0.0}]
    td = np.array([7200.0, 5400.0, NAN, 1800.0])              # item 1: [0, 2 h] and [1 h, 1.5 h]; item 2: first of two
    u = R.unsettled(M, td, 36000.0)
    assert u["items"] == 2 and u["sum_h"] == pytest.approx(2.0 + 0.5) and u["max_item_h"] == pytest.approx(2.0)
    u = R.unsettled(M[:1], np.array([NAN]), 36000.0)
    assert u["sum_h"] == pytest.approx(10.0)                  # never at the base: to the window's end


def test_the_earth_leg_rides_the_next_daily_ledger_and_an_own_bundle_leaves_at_once():
    T = 3 * 1440                                              # three days of 60 s steps, the Earth link always up
    M = [{"kind": "pod"}, {"kind": "receipt"}, {"kind": "pod"}]
    td = np.array([100.0, 86400.0 + 50.0, NAN])
    E = R.earth_leg(np.ones(T, bool), M, td, 1, 0.0, R.TRANSPORTS[1], 60.0)
    assert E[("own", "14d")][0] == pytest.approx(100.01) and E[("own", "14d")][1] == pytest.approx(86450.01)
    assert E[("ledger", "14d")][0] == pytest.approx(86400.01) and E[("ledger", "14d")][1] == pytest.approx(172800.01)
    assert all(np.isnan(E[k][2]) for k in E)                  # never at the base: never on Earth


# ------------------------------------------------------------------------------------------------ the noting run
def _sim(cls, horizon=24.0 * 20, seed=1):
    sc = P5.build("3eq", k=2.806, team_lift_share=0.10).with_(plume={"keepout_km": 1.0, "standdown_h": 0.75, "shelter": "auto"},
                                                             horizon_h=horizon)
    sc = sc.with_(p5=dict(sc.p5, dispatch_fixpoint=True, roads={"mode": "atc", "single_share": 0.15, "bay_km": 1.0,
                                                                "log_reservations": True}))
    return cls(sc, G.mechanism("C_AUCTION"), seed=seed, mech_kwargs={"loss": 0.10, "start_year": 2028})


def test_the_noting_subclass_changes_nothing_and_its_notes_pass_pin_two():
    out = []
    for cls in (Simulation, R.NoteSim):
        sim = _sim(cls)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            out.append((sim, sim.run()))
    (_, a), (ns, b) = out
    assert set(a) == set(b)
    for k in a:
        assert a[k] == b[k] or (isinstance(a[k], float) and math.isnan(a[k]) and math.isnan(b[k])), k
    assert len(ns.e66_jobs) == ns.metrics.jobs > 20
    H = R.handoffs({"jobs": ns.e66_jobs, "pads": sorted(ns.roads.pads), "nights": []}, 0.0, 24.0 * 20)   # raises on pin 2
    assert not any(h["bad"] for h in H)
    pods = [h for h in H if h["kind"] == "pod"]
    assert len(pods) == len({h["item"] for h in pods}) == len([h for h in H if h["kind"] == "receipt"])
    for j in ns.e66_jobs:                                   # the pick-up is after the award, which is the engine's t_picked
        for vid in j["vehicles"]:
            t = R._pick_times(j["segs"][vid])[0]
            assert t is None or t >= j["t"]


def test_the_stamp_holds_e54s_and_moves_with_this_runner(monkeypatch):
    import run_e54 as E4
    a = R.code_stamp()
    assert a.startswith(E4.code_fingerprint() + "+")
    monkeypatch.setattr(R, "LIFE_S", 7 * 86400.0)
    assert R.code_stamp() != a


# ------------------------------------------------------------------------------------------------ the stored table
@pytest.mark.skipif(not os.path.isfile(RESULT), reason="results/E66_custody.json not built yet")
def test_the_stored_table_is_a_description_with_both_pins_on_every_seed():
    d = json.load(open(RESULT, encoding="utf-8"))
    assert "no hypothesis" in d["status"] and "verdict" in d["status"]
    assert d["seeds"] == list(range(1, 31)) and len(d["cells"]) == 9
    assert d["pins"]["pin1_seeds_equal_to_e54_stored_cells"] == d["pins"]["pin2_seeds_passed"] == 30
    assert d["messages"]["CUSTODY_RECEIPT_bytes"] == 103 and d["messages"]["PROOF_OF_DELIVERY_bytes"] == 167
    c = d["counts"]
    assert c["handoffs"]["mean"] == pytest.approx(c["pickup_from_lander"]["mean"] + c["pickup_at_site"]["mean"]
                                                  + c["delivery"]["mean"])
    assert d["load"]["bytes_stop_messages"]["mean"] <= d["load"]["bytes_item_messages"]["mean"]
    for cell in d["cells"]:
        s = cell["site"]["all"]
        tot = s["share_delivered"]["mean"] + s["share_lost"]["mean"] + s["share_censored"]["mean"]
        assert tot == pytest.approx(1.0)
        assert s["share_60s"]["mean"] <= s["share_600s"]["mean"] <= s["share_1h"]["mean"] <= s["share_delivered"]["mean"]
        assert cell["site_life_1h"]["all"]["share_delivered"]["mean"] <= s["share_delivered"]["mean"] + 1e-12
