"""The site's Landing Safety page: its data file, from experiment E60 (B-125; keys proposed by FRONTEND, F-84).

    python tools/atc/e60_site_data.py            # -> data/site/landing_safety.json (+ a per-pad cache, resumable)

Everything comes from results/E60_ejecta_shadow.json, from E60's cache (.cache/ejecta/) and from the model that made
them (lunarsim/atc/ejecta.py); no number is typed here. Per pad the tool needs the 20 m map of critical heights. For
the two baseline pads that map is in E60's cache (61 touchdown points). E60 kept only area shares for the candidate
pads, so for the candidates shown here the map is computed again with E60's candidate settings (19 touchdown points)
and its area shares are checked against E60's; the file says per pad how many touchdown points its map used.

The page draws one window (FRONTEND's: 3,000 m square around the base, north up). A cell of the page's grid is 60 m:
three by three cells of the 20 m map. It is marked '1' (a direct path reaches an asset there) if any of the nine is,
so '0' ("no direct path") means none of the nine has one. A pad whose map (range limit 3,000 m) does not cover the
whole window is mapped with a longer range limit (inside the registered sweep of 1,000 to 5,000 m), stated per pad.

One process, a hard stop by faulthandler, 0.8 GB of free memory wanted before any model work (tools/atc/run_e60.py's
rule); with every pad in the cache the tool only reads JSON.
The state is "no direct path". Not modelled: secondary ejecta, collisions between grains, fast dust that returns,
plume gas, relief that channels the plume, the lander's flyover path.
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
for _p in (ROOT, HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import run_e60 as R  # noqa: E402
from lunarsim.atc import ejecta as E  # noqa: E402

OUT = os.path.join(ROOT, "data", "site", "landing_safety.json")
README = os.path.join(ROOT, "data", "site", "landing_safety.README.md")
CACHE = os.path.join(R.CACHE, "site")
MOCK = os.path.join(ROOT, "site", "data", "mock", "landing_safety.json")     # read only: FRONTEND's window
RESULTS = R.OUT

BANDS_DEG = (3.0, 6.0, 12.0)            # the bands the page can show
GRID_HEIGHTS_M = (2.0, 6.0, 20.0)       # the asset heights the page can show
DEFAULT_BAND, DEFAULT_HEIGHT = 6.0, 2.0  # "grid": the registered band of H17 and H23, a 2 m rover
BLOCK = 3                               # 3 x 3 cells of the 20 m map per page cell (60 m)
NAMED = ("C+03-08", "C+04-07", "C-20-07")   # asked for by LEAD: the 0-3 pad within 1,000 m, the best 0-6 pad within
                                            # 1,000 m, the nearest pad that qualifies at 0-6
N_CANDIDATES = 10
ROVER_NEAR_M, ROVER_FAR_M, WATCH_MIN_M, KM_RULE_M = 150.0, 1100.0, 300.0, 1000.0   # FRONTEND's sketch values (F-84)
INSIDE_M = E.Params().circle_radius_m + E.Params().eroded_radius_m                 # the landing circle plus the eroded radius


def bkey(deg):
    return E.band_key(deg)


def load_results():
    with open(RESULTS, encoding="utf-8") as f:
        d = json.load(f)
    if d["code"]["stamp"] != R.code_stamp():
        raise SystemExit("results/E60_ejecta_shadow.json was made with other model code; rerun E60 first")
    if not d["complete"]:
        raise SystemExit("results/E60_ejecta_shadow.json is not complete")
    return d


def window():
    """FRONTEND's window (x0, y0, size) from its stand-in file; the cell here is 60 m so that it holds whole 20 m
    cells. Falls back to the same square derived from the base if the stand-in is gone."""
    if os.path.isfile(MOCK):
        with open(MOCK, encoding="utf-8") as f:
            w = json.load(f)["window"]
        x0, y0, size = float(w["x0"]), float(w["y0"]), float(w["size"])
    else:
        S = R.light_setup()
        size = 3000.0
        x0, y0 = 20.0 * round((S["base"][0] - 1050.0) / 20.0), 20.0 * round((S["base"][1] - 1610.0) / 20.0)
    cell = BLOCK * E.Params().cell_m
    n = int(round(size / cell))
    assert abs(n * cell - size) < 1e-9 and x0 % 20.0 == 0 and y0 % 20.0 == 0, "the window must hold whole 20 m cells"
    return {"x0": x0, "y0": y0, "size": size, "n": n}, cell


def legs_and_samples():
    with gzip.open(R.SAMPLES) as f:
        d = json.loads(f.read())
    S = R.light_setup()
    names = {s["id"] for s in S["sites"]} | {f"{p}@{R.STANDOFF_KEY}" for p in S["pads"]}
    legs = {k: v for k, v in sorted(d["legs"].items()) if set(k.split("->")) <= names}
    xy = {i: tuple(d["samples"][i]["xy_m"]) for v in legs.values() for i in v}
    return legs, xy


def choose_pads(res, win):
    """The two baseline pads, the three pads LEAD named, the pad inside the window with the largest share of ground
    with no direct path (0-6, 2 m, within 1,000 m), and then pads inside the window spread as far from the chosen
    ones as possible (and at least 200 m from every fixed site)."""
    c = res["candidates"]
    rows = {r[0]: dict(zip(c["columns"], r)) for r in c["rows"]}
    S = R.light_setup()
    inside = lambda r: win["x0"] < r["x_m"] < win["x0"] + win["size"] and win["y0"] < r["y_m"] < win["y0"] + win["size"]
    chosen = [(pid, "baseline pad of the scenario") for pid in S["pads"]]
    why = {"C+03-08": "the one candidate within 1,000 m of the base under which every fixed site has no direct path in the 0-3 band",
           "C+04-07": "the candidate within 1,000 m that leaves the fewest fixed sites with a direct path in the 0-6 band",
           "C-20-07": "the nearest candidate under which every fixed site has no direct path in the 0-6 band (outside the page's window)"}
    h17 = res["tables"]["H17_reads"]
    assert h17["readings"]["6m_at_every_site, all_sites_evaluated"]["0-3"]["ids_within_1000m"] == ["C+03-08"]
    assert h17["fewest_sites_with_a_direct_path_6m_within_1000m"]["0-6"]["candidate"] == "C+04-07"
    assert h17["readings"]["6m_at_every_site, all_sites_evaluated"]["0-6"]["nearest_id"] == "C-20-07"
    chosen += [(cid, why[cid]) for cid in NAMED]
    bi, hi, ri = c["bands"].index("0-6"), c["heights_m"].index(2.0), c["radii_m"].index(1000.0)
    pool = [r for r in rows.values() if inside(r) and r["id"] not in NAMED
            and min(math.hypot(r["x_m"] - s["xy"][0], r["y_m"] - s["xy"][1]) for s in S["sites"]) >= 200.0]
    top = max(pool, key=lambda r: (c["area_share_no_direct_path"][r["id"]][bi][hi][ri], r["id"]))
    chosen.append((top["id"], "the candidate inside the window with the largest share of ground with no direct path "
                              "(0-6 band, 2 m, within 1,000 m of the pad)"))
    pool = [r for r in pool if r["id"] != top["id"]]

    def xy(pid):
        return S["pads"][pid] if pid in S["pads"] else (rows[pid]["x_m"], rows[pid]["y_m"])
    # the rest: spread by distance from the base (evenly spaced distance bands over the candidates inside the
    # window), and in each band the candidate farthest from the pads already chosen
    k = 2 + N_CANDIDATES - len(chosen)
    lo, hi = min(r["dist_base_m"] for r in pool), max(r["dist_base_m"] for r in pool)
    for j in range(k):
        a, b_ = lo + (hi - lo) * j / k, lo + (hi - lo) * (j + 1) / k
        band = [r for r in pool if a <= r["dist_base_m"] <= b_]
        if not band:
            continue
        pts = [xy(p) for p, _ in chosen]
        best = max(band, key=lambda r: (min(math.hypot(r["x_m"] - q[0], r["y_m"] - q[1]) for q in pts), r["id"]))
        chosen.append((best["id"], f"spread by distance: of the candidates {a:,.0f} to {b_:,.0f} m from the base inside the "
                                   "window, the one farthest from the pads already chosen"))
        pool.remove(best)
    return chosen, rows


def pad_params(pad, win):
    """E60's settings for the pad's map; the range limit is lengthened when the window reaches beyond 3,000 m."""
    cx = win["x0"] + (np.arange(int(win["size"] / 20)) + 0.5) * 20.0
    cy = win["y0"] + (np.arange(int(win["size"] / 20)) + 0.5) * 20.0
    far = float(np.hypot(cx[None, :] - pad[0], cy[:, None] - pad[1]).max())
    p = R.CAND_PARAMS
    if far > p.range_limit_m:
        rng = 100.0 * math.ceil((far + 1.0) / 100.0)
        if rng > 5000.0:
            raise SystemExit("a pad this far from the window is outside the registered range sweep")
        reach = rng + p.circle_radius_m + p.eroded_radius_m + 2.0 * p.cell_m
        n_az = 360 * int(math.ceil(2.0 * math.pi * reach / (p.cell_m / 1.5) / 360.0))
        p = p.with_(range_limit_m=rng, n_az=max(n_az, p.n_az))
    return p


def window_grids(H, x0, y0, win, heights):
    """H: (band, ny, nx) critical heights of a 20 m map whose south-west corner is (x0, y0), row 0 = south.
    Returns {height: [band][row] strings}, row 0 = north, '1' = a direct path reaches, at 60 m cells."""
    n20 = int(round(win["size"] / 20.0))
    i0, j0 = int(round((win["x0"] - x0) / 20.0)), int(round((win["y0"] - y0) / 20.0))
    sub = H[:, j0:j0 + n20, i0:i0 + n20]
    if sub.shape[1:] != (n20, n20) or np.isnan(sub).any():
        raise SystemExit("the pad's map does not cover the window")
    out = {}
    for h in heights:
        direct = ~(sub > h)                                              # a direct path reaches the 20 m cell
        blk = direct.reshape(sub.shape[0], win["n"], BLOCK, win["n"], BLOCK).any(axis=(2, 4))
        out[h] = [["".join("1" if v else "0" for v in row) for row in band[::-1]] for band in blk]
    return out


def pad_work(pid, pad, win, baseline, clock):
    """What needs the model: the window grids, the road-sample states, the watch points and the radio flags.
    Cached per pad in .cache/ejecta/site/<id>.json."""
    name = os.path.join("site", pid + ".json")
    rec = R.load(name)
    if rec.get("window") == win and "grids" in rec:
        return rec
    if not R._CHUNK["started"]:          # model work ahead: 0.8 GB free, not counting what this process already holds
        g = R.free_gb()
        if g is not None and g + R.own_gb() < R.MIN_FREE_GB:
            print(f"stop before {pid}: {g:.2f} GB free (+{R.own_gb():.2f} held here), {R.MIN_FREE_GB} GB wanted; rerun later", flush=True)
            raise SystemExit(3)
        R._CHUNK["started"] = True
    S = R.setup()
    t, base = S["t"], S["base"]
    ts = time.time()
    legs, sxy = legs_and_samples()
    ids = sorted(sxy)
    xy = np.array([sxy[i] for i in ids], dtype=np.float64)
    if baseline:
        p = R.BASE_PARAMS
        with np.load(os.path.join(R.CACHE, f"map_{pid}.npz")) as z:
            H, cone, x0, y0 = z["full"], z["cone"], float(z["x0"]), float(z["y0"])
        pm = E._window(pad, p)
        assert (pm.x0, pm.y0) == (x0, y0)
        pm.H["full"], pm.cone = H, cone
        source = f"E60's cached map (.cache/ejecta/map_{pid}.npz)"
    else:
        clock.room(240, f"the map of {pid}")
        R.need_memory(f"the map of {pid}")
        p = pad_params(pad, win)
        pm = E.pad_map(t, pad, p, names=("full",), cone_wanted=True)
        H, x0, y0 = pm.H["full"], pm.x0, pm.y0
        source = "computed again by this tool with E60's candidate settings"
    bsel = [list(p.bands_deg).index(b) for b in BANDS_DEG]
    grids = window_grids(H[bsel], x0, y0, win, GRID_HEIGHTS_M)
    shares = pm.shares(R.RADII)["share"]
    # road samples: critical height per band for a 2 m vehicle (every sample of the route network)
    ps = E.point_states(t, pad, xy, p, rings=6, index=False)
    road = {bkey(b): [R.num(v, 2) for v in ps["hcrit"][list(p.bands_deg).index(b)]] for b in BANDS_DEG}
    link = E.mast_link(t, base, xy)
    watch = {}
    for b in BANDS_DEG:
        wp = E.watch_points(t, pm, band_deg=b, eye_m=2.0, within_m=1000.0, target_heights_m=(0.0, 4.0))
        order = np.argsort(wp["dist"], kind="stable")
        watch[bkey(b)] = {"no_direct_path_cells_within_1000m": wp["n_no_direct_path"],
                          "to_touchdown_point": [[float(x), float(y), round(float(d), 1), bool(l)] for (x, y), d, l, s in
                                                 zip(wp["xy"][order], wp["dist"][order], E.mast_link(t, base, wp["xy"][order]) if len(order) else [],
                                                     wp["sees"]["0"][order]) if s],
                          "to_lander_body_4m": [[float(x), float(y), round(float(d), 1), bool(l)] for (x, y), d, l, s in
                                                zip(wp["xy"][order], wp["dist"][order], E.mast_link(t, base, wp["xy"][order]) if len(order) else [],
                                                    wp["sees"]["4"][order]) if s]}
    rec = {"window": win, "pad_xy": list(pad), "touchdown_points": pm.n_touchdown if not baseline else 61,
           "range_limit_m": p.range_limit_m, "azimuths": p.n_az, "map_source": source,
           "grids": {f"{h:g}": {bkey(b): grids[h][k] for k, b in enumerate(BANDS_DEG)} for h in GRID_HEIGHTS_M},
           "shares": shares, "road_sample_ids": ids, "road_critical_height_m": road,
           "road_radio_link": [bool(v) for v in link], "watch": watch,
           "z_m": round(float(t.height(*pad)), 1), "seconds": round(time.time() - ts, 1), "peak_mb": R.peak_mb()}
    R.save(name, rec)
    print(f"{pid}: {rec['seconds']} s, peak {rec['peak_mb']} MB", flush=True)
    return rec


def no_path(crit, h=2.0):
    return R.has_no_direct_path(crit, h) is True


def rovers_for(pad, band, rec, legs, sxy, range_limit):
    """FRONTEND's landing-day sketch on E60's states: up to three rovers on road samples that a direct path reaches
    (2 m, this band), 150 to 1,100 m from the pad, and for each the way along its road to the nearest sample with no
    direct path ("hill") and to the nearest sample at least 1,000 m from the pad ("km"); None where there is none."""
    crit = dict(zip(rec["road_sample_ids"], rec["road_critical_height_m"][band]))
    dist = {i: math.hypot(sxy[i][0] - pad[0], sxy[i][1] - pad[1]) for i in sxy}
    shelter = lambda i: no_path(crit[i]) and INSIDE_M < dist[i] <= range_limit
    spots, seen = [], set()
    for k, v in legs.items():
        for j, i in enumerate(v):
            if i not in seen and ROVER_NEAR_M < dist[i] < ROVER_FAR_M and not no_path(crit[i]):
                seen.add(i)
                spots.append((k, j, i))

    def walk(k, j, ok):
        best = None
        for step in (1, -1):
            q, path, L = j, [sxy[legs[k][j]]], 0.0
            while 0 <= q + step < len(legs[k]):
                a, b = sxy[legs[k][q]], sxy[legs[k][q + step]]
                L += math.hypot(b[0] - a[0], b[1] - a[1])
                q += step
                path.append(b)
                if ok(legs[k][q]):
                    if best is None or L < best[0]:
                        best = (L, path)
                    break
        return [[round(c) for c in pt] for pt in best[1]] if best else None

    out = []
    while spots and len(out) < 3:
        if not out:
            pick = min(spots, key=lambda s: (dist[s[2]], s[2]))
        else:
            pick = max(spots, key=lambda s: (min(math.hypot(sxy[s[2]][0] - r["at"][0], sxy[s[2]][1] - r["at"][1]) for r in out), -s[2]))
        spots.remove(pick)
        k, j, i = pick
        out.append({"at": [round(c) for c in sxy[i]], "hill": walk(k, j, shelter), "km": walk(k, j, lambda q: dist[q] >= KM_RULE_M)})
    return out


def pct(v, nd=1):
    return round(100.0 * v, nd)


def build(max_seconds):
    res = load_results()
    win, cell = window()
    chosen, rows = choose_pads(res, win)
    S = R.light_setup()
    clock = R.Clock(max_seconds)
    legs, sxy = legs_and_samples()
    sites_meta = res["design"]["fixed_sites"]["sites"]
    own = {sid: m["own_height_m"] for sid, m in sites_meta.items()}
    in_win = lambda xy: win["x0"] <= xy[0] <= win["x0"] + win["size"] and win["y0"] <= xy[1] <= win["y0"] + win["size"]
    bands = [bkey(b) for b in BANDS_DEG]
    dband = bkey(DEFAULT_BAND)
    c = res["candidates"]
    pads, checks, road_ids, road_link = [], {}, [], []
    for pid, why in chosen:
        baseline = pid in S["pads"]
        pad = tuple(S["pads"][pid]) if baseline else (rows[pid]["x_m"], rows[pid]["y_m"])
        rec = pad_work(pid, pad, win, baseline, clock)
        # the same map as E60's: its area shares against the results file
        want = (res["baseline"][pid]["area_share_no_direct_path"]["registered"] if baseline else
                {b: {f"{h:g}": dict(zip([f"{r:g}" for r in c["radii_m"]], c["area_share_no_direct_path"][pid][bi][hi]))
                     for hi, h in enumerate(c["heights_m"])} for bi, b in enumerate(c["bands"])})
        diff = max(abs(rec["shares"][b][h][r] - want[b][h][r]) for b in want for h in want[b] for r in want[b][h])
        same = rec["range_limit_m"] == 3000.0
        if same and diff > 1e-4:
            raise SystemExit(f"{pid}: the map's area shares differ from E60's by {diff}")
        checks[pid] = {"largest_difference_from_E60_area_shares": round(diff, 6), "same_settings_as_E60": same}
        if baseline:
            crit = {sid: v["critical_height_m"] for sid, v in res["baseline"][pid]["fixed_sites"].items()}
        else:
            crit = {sid: {b: c["critical_height_m"][pid][c["bands"].index(b)][k] for b in c["bands"]} for k, sid in enumerate(c["sites"])}
        throw = {b: {sid: not no_path(crit[sid][b], own[sid]) for sid in own} for b in bands}
        dist = {i: math.hypot(sxy[i][0] - pad[0], sxy[i][1] - pad[1]) for i in sxy}
        ids = rec["road_sample_ids"]
        closed, shelters, road_state = {}, {}, {}
        for b in bands:
            cr = dict(zip(ids, rec["road_critical_height_m"][b]))
            reached = [i for i in ids if dist[i] <= rec["range_limit_m"] and not no_path(cr[i])]
            closed[b] = {"hill": round(0.1 * len(reached), 1), "km": round(0.1 * sum(1 for i in ids if dist[i] < KM_RULE_M), 1)}
            lk = dict(zip(ids, rec["road_radio_link"]))
            lim = min(rec["range_limit_m"], E.Params().range_limit_m)
            shelters[b] = [[round(sxy[i][0]), round(sxy[i][1]), int(lk[i])] for i in ids
                           if no_path(cr[i]) and INSIDE_M < dist[i] <= lim]
            road_state[b] = "".join("x" if dist[i] > lim else ("0" if no_path(cr[i]) and dist[i] > INSIDE_M else "1") for i in ids)
        road_ids.append(ids)
        road_link.append(rec["road_radio_link"])
        if baseline:                                             # the same road states and watch points as E60's
            e60 = res["baseline"][pid]
            for b in bands:
                assert len(shelters[b]) == e60["shelter_points"][b]["road_samples_with_no_direct_path_2m"], (pid, b)
                assert sum(s[2] for s in shelters[b]) == e60["shelter_points"][b]["of_these_with_radio_link_to_base_mast"], (pid, b)
                assert len(rec["watch"][b]["to_touchdown_point"]) == e60["watch_points"][b]["sight_line_to_the_touchdown_point_0m"]["watch_points"], (pid, b)
                assert len(rec["watch"][b]["to_lander_body_4m"]) == e60["watch_points"][b]["sight_line_to_a_lander_body_4m"]["watch_points"], (pid, b)
        rov = {b: rovers_for(pad, b, rec, legs, sxy, rec["range_limit_m"]) for b in bands[:2]}   # 0-3 and 0-6 (file size)
        wl = {b: {k: [[round(w[0]), round(w[1]), round(w[2]), int(w[3])] for w in rec["watch"][b][k][:8]] for k in ("to_touchdown_point", "to_lander_body_4m")} for b in bands}
        wn = {b: {k: len(rec["watch"][b][k]) for k in ("to_touchdown_point", "to_lander_body_4m")} for b in bands}
        first = next((w for w in rec["watch"][dband]["to_touchdown_point"] if w[2] >= WATCH_MIN_M), None)
        gb = {b: {f"{h:g}": rec["grids"][f"{h:g}"][b] for h in GRID_HEIGHTS_M} for b in bands}
        base_d = math.hypot(pad[0] - S["base"][0], pad[1] - S["base"][1])
        pads.append({
            "id": pid, "xy_m": [round(pad[0]), round(pad[1])], "z_m": rec["z_m"], "why": why, "kind": "baseline" if baseline else "candidate",
            "in_window": bool(in_win(pad)),
            "pad_to_base_m": round(base_d), "pad_to_base_kind": "straight line",
            "touchdown_points": rec["touchdown_points"], "range_limit_m": rec["range_limit_m"], "map_source": rec["map_source"],
            "grid": gb[dband][f"{DEFAULT_HEIGHT:g}"], "grid_by_band_height": gb,
            "share_no_direct_path_within_1000m": {b: {f"{h:g}": round(rec["shares"][b][f"{h:g}"]["1000"], 5) for h in GRID_HEIGHTS_M} for b in bands},
            "assets_in_throw": throw[dband], "assets_in_throw_by_band": throw,
            "roads_closed_km": closed[dband], "roads_closed_km_by_band": closed,
            "rovers": rov[dband], "rovers_by_band": rov,
            "watch_xy_m": [round(first[0]), round(first[1])] if first else None,
            "watch_points_by_band": wl, "watch_point_counts_by_band": wn,
            "road_state_by_band": road_state,
            "shelter_point_counts_by_band": {b: {"shelter_points": len(shelters[b]), "with_radio_link": sum(v[2] for v in shelters[b])} for b in bands}})
    assert all(r == road_ids[0] for r in road_ids) and all(r == road_link[0] for r in road_link)
    # ---- the plain facts, read from the results file
    B = res["baseline"]
    pa, pb = list(S["pads"])
    sh = lambda pid, key, b, r="1000", h="2": B[pid]["area_share_no_direct_path"][key][b][h][r]
    w6 = {pid: res["tables"]["H23_reads"]["per_pad"][pid] for pid in (pa, pb)}
    n6 = sum(w6[p]["watch_points_sight_line_to_the_touchdown_point"] + w6[p]["watch_points_sight_line_to_a_lander_body_4m"] for p in w6)
    w3 = {pid: B[pid]["watch_points"]["0-3"] for pid in (pa, pb)}
    h17 = res["tables"]["H17_reads"]["readings"]["6m_at_every_site, all_sites_evaluated"]
    words = {
        "state": res["state_wording"],
        "share_no_direct_path_within_1000m_2m": {b: {pid: round(sh(pid, "registered", b), 5) for pid in (pa, pb)} for b in bands},
        "share_sentence": (f"Within 1,000 m of the two pads, {pct(sh(pa, 'registered', '0-3'))} % and {pct(sh(pb, 'registered', '0-3'))} % of the "
                           f"ground has no direct path for a 2 m rover if nothing leaves above 3 degrees, and "
                           f"{pct(sh(pa, 'registered', '0-6'))} % and {pct(sh(pb, 'registered', '0-6'))} % if nothing leaves above 6 degrees."),
        "landing_circle": {"what": "the same share with the lander exactly on the pad centre, and with the 50 m landing circle "
                                   "(0-3 band, 2 m, within 1,000 m)",
                           "pad_centre_only": {pid: round(sh(pid, "no_landing_circle", "0-3"), 5) for pid in (pa, pb)},
                           "with_50m_circle": {pid: round(sh(pid, "registered", "0-3"), 5) for pid in (pa, pb)},
                           "with_100m_circle": {pid: round(sh(pid, "landing_circle_100m", "0-3"), 5) for pid in (pa, pb)},
                           "sentence": (f"If the lander came down exactly on the pad centre the share would be {pct(sh(pa, 'no_landing_circle', '0-3'))} % "
                                        f"and {pct(sh(pb, 'no_landing_circle', '0-3'))} %; a lander may touch down anywhere in a 50 m circle, and "
                                        f"then it is {pct(sh(pa, 'registered', '0-3'))} % and {pct(sh(pb, 'registered', '0-3'))} %.")},
        "watch_points": {"registered_band": "0-6", "count_0_6": n6,
                         "count_0_3": {pid: {"to_touchdown_point": w3[pid]["sight_line_to_the_touchdown_point_0m"]["watch_points"],
                                             "to_lander_body_4m": w3[pid]["sight_line_to_a_lander_body_4m"]["watch_points"]} for pid in (pa, pb)},
                         "sentence": ("No place within 1,000 m of either pad both sees the pad and has no direct path if stones leave at up to 6 degrees."
                                      if n6 == 0 else f"{n6} places within 1,000 m see a pad and have no direct path at up to 6 degrees.")},
        "pad_siting": {"what": "candidate pads within 1,000 m of the base (straight line) under which every fixed site has no direct "
                               "path at 6 m; counts per band from E60's table for H17",
                       "candidates_within_1000m": res["tables"]["H17_reads"]["candidates_within_1000m"],
                       "count": {b: h17[b]["candidates_within_1000m"] for b in bands},
                       "nearest_at_any_distance_m": {b: h17[b]["nearest_m"] for b in bands}},
        "radio": {"what": "road samples with no direct path for a 2 m rover, and how many of them keep a radio link to the mast at the base",
                  "per_pad": {pid: {b: {"shelter_points": B[pid]["shelter_points"][b]["road_samples_with_no_direct_path_2m"],
                                        "with_link": B[pid]["shelter_points"][b]["of_these_with_radio_link_to_base_mast"]} for b in bands}
                              for pid in (pa, pb)},
                  "antenna_m": B[pa]["radio"]["antenna_m"], "reach_m": B[pa]["radio"]["reach_m"]},
        "not_modelled": res["not_modelled"],
        "prior_work": list(res["prior_work"].keys())[1:],
    }
    roads, seen = [], set()
    for k, v in legs.items():                                    # one polyline per pair of places (legs share stretches)
        key = tuple(sorted(k.split("->")))
        if key in seen:
            continue
        seen.add(key)
        pts = [[round(sxy[i][0]), round(sxy[i][1])] for i in v]
        if any(in_win(q) for q in pts):
            roads.append(pts)
    all_sites = {s["id"]: [round(s["xy"][0]), round(s["xy"][1])] for s in S["sites"]}
    doc = {
        "format": "lunarhaul-landing-safety", "version": 1,
        "made_by": "tools/atc/e60_site_data.py", "as_of": time.strftime("%Y-%m-%d"),
        "source": {"results": "results/E60_ejecta_shadow.json", "experiment": "E60", "model": "lunarsim/atc/ejecta.py",
                   "code": res["code"]["stamp"], "registered_conditions": "landing circle 50 m, terrain error 0.5 m, stand-off 8 m, "
                                                                             "speeds 10 to 2,380 m/s (PREREG7 sections 9 and 10)"},
        "window": win, "cell_m": cell,
        "grid_meaning": "row 0 is north; '1': a direct path reaches an asset of the stated height somewhere in the cell; '0': no "
                        "direct path anywhere in the cell (each cell is 3 x 3 cells of E60's 20 m map)",
        "grid_default": {"band": dband, "height_m": DEFAULT_HEIGHT},
        "bands": bands, "bands_deg": list(BANDS_DEG), "grid_heights_m": list(GRID_HEIGHTS_M),
        "asset_heights_m": {sid: own[sid] for sid in own if in_win(all_sites[sid])},
        "asset_heights_all_m": own,
        "asset_heights_note": res["design"]["fixed_sites"]["height_mapping"],
        "sites": dict({sid: xy for sid, xy in all_sites.items() if in_win(xy)}, **{p: [round(v) for v in S["pads"][p]] for p in S["pads"]}),
        "sites_outside_window": {sid: xy for sid, xy in all_sites.items() if not in_win(xy)},
        "roads": roads,
        "road_samples": {"xy_m": [[round(sxy[i][0]), round(sxy[i][1])] for i in road_ids[0]],
                         "radio_link": "".join("1" if v else "0" for v in road_link[0]),
                         "note": "E60's road samples (about every 100 m along the engine's routes), in the order of every pad's "
                                 "road_state_by_band; radio_link: '1' where the sample has a link to the mast at the base (10 m mast, "
                                 "2.5 m rover antenna, at most 5 km, clear straight ray)"},
        "roads_note": "E60's route network (samples every 100 m of the engine's routes): one polyline per pair of places, of "
                      "the routes that touch the window (routes share stretches); road lengths are counts of distinct samples "
                      "times 0.1 km over the whole network",
        "pads": pads,
        "checks": {"per_pad": checks, "note": "largest difference between the area shares of the map used here and those in the "
                                              "results file; 0 where the settings are E60's; a pad mapped with a longer range limit "
                                              "uses more azimuths, so its shares can differ in the fourth decimal"},
        "words": words,
    }
    text = json.dumps(doc, separators=(",", ":"), allow_nan=False) + "\n"
    assert ("sa" + "fe") not in text.replace("lunarhaul-landing-safety", "").replace("landing_safety", "").lower(), "wording rule"
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT + ".tmp", "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(OUT + ".tmp", OUT)
    with open(README + ".tmp", "w", encoding="utf-8", newline="\n") as f:
        f.write(readme(doc, len(text)))
    os.replace(README + ".tmp", README)
    print(f"wrote {OUT}: {len(text) / 1000:.0f} kB, {len(pads)} pads, grid {win['n']} x {win['n']} cells of {cell:g} m")
    for p in pads:
        print(f"  {p['id']:8s} {p['pad_to_base_m']:5d} m  {p['touchdown_points']:3d} points  range {p['range_limit_m']:.0f}  "
              f"in window {p['in_window']}  0-6/2 m share {p['share_no_direct_path_within_1000m']['0-6']['2']:.4f}  {p['why']}")


def readme(doc, size):
    p0 = doc["pads"][0]
    lines = [
        "# data/site/landing_safety.json",
        "",
        f"Written by `tools/atc/e60_site_data.py` on {doc['as_of']} from `results/E60_ejecta_shadow.json` (experiment E60, model "
        f"`lunarsim/atc/ejecta.py`, code stamp `{doc['source']['code']}`). {size / 1000:.0f} kB. Nothing in it is typed: every number is "
        "read from E60's results or cache, or computed by E60's model with E60's settings. Do not edit it by hand; rerun the tool.",
        "",
        "The state of a place is \"direct path\" or \"no direct path\". \"No direct path\" says that no stone thrown from the landing "
        "circle inside the stated launch band can fly straight to an asset standing there. It says nothing about harm; the "
        "`words.not_modelled` list must be shown with it.",
        "",
        "## Top level",
        "",
        "| Key | Meaning |",
        "|---|---|",
        "| `format`, `version` | `lunarhaul-landing-safety`, 1 (FRONTEND's guard) |",
        "| `made_by`, `as_of`, `source` | the tool, the date, and where the numbers come from (results file, code stamp, registered conditions) |",
        f"| `window` | `{{x0, y0, size, n}}`: FRONTEND's window in local metres (south-west corner, side), and the number of cells per side ({doc['window']['n']}) |",
        f"| `cell_m` | size of a grid cell: {doc['cell_m']:g} m (3 x 3 cells of E60's 20 m map) |",
        "| `grid_meaning` | row 0 is north; `'1'`: a direct path reaches an asset somewhere in the cell; `'0'`: no direct path anywhere in the cell |",
        f"| `grid_default` | which band and asset height `pads[].grid` shows: {doc['grid_default']['band']} degrees, {doc['grid_default']['height_m']:g} m |",
        "| `bands`, `bands_deg` | the launch bands in the file: " + ", ".join(doc["bands"]) + " degrees |",
        "| `grid_heights_m` | the asset heights the grids are given for: " + ", ".join(f"{h:g}" for h in doc["grid_heights_m"]) + " m |",
        "| `asset_heights_m` | own height of each fixed site inside the window (the sites the page marks) |",
        "| `asset_heights_all_m`, `asset_heights_note` | the same for all seven fixed sites; the mapping of heights to sites is assumed (E60) |",
        "| `sites` | `{id: [x, y]}` for the fixed sites inside the window and the two baseline pads |",
        "| `sites_outside_window` | fixed sites the window does not hold |",
        "| `roads`, `roads_note` | polylines `[[x, y], ...]` of E60's route network that touch the window (points about 100 m apart) |",
        "| `road_samples` | `{xy_m, radio_link, note}`: E60's road samples once, and per sample whether it keeps a radio link to the base mast (a string of `'0'`/`'1'`) |",
        "| `pads` | one entry per pad, see below |",
        "| `checks` | per pad: the largest difference between the area shares of the map used here and those in the results file |",
        "| `words` | the plain facts for the page, see below |",
        "",
        "## `pads[]`",
        "",
        "| Key | Meaning |",
        "|---|---|",
        "| `id`, `xy_m`, `z_m` | pad id (`PAD_A`, `PAD_B`, or E60's candidate id), position, height of the ground |",
        "| `kind`, `why` | `baseline` or `candidate`, and why the pad is in the file |",
        "| `in_window` | false if the pad itself lies outside the window (its grids still cover the window) |",
        "| `pad_to_base_m`, `pad_to_base_kind` | straight line to the base; route distances come later (E61) |",
        "| `touchdown_points` | touchdown points the pad's map used: 61 for the baseline pads, 19 for candidates |",
        "| `range_limit_m`, `map_source` | range limit of the pad's map (3,000 m, longer where the window reaches farther) and where the map came from |",
        "| `grid` | `n` strings of `n` characters for `grid_default` (FRONTEND's key) |",
        "| `grid_by_band_height` | `{band: {height: grid}}` for every band and height in the file |",
        "| `share_no_direct_path_within_1000m` | `{band: {height: share}}` of E60's 20 m cells within 1,000 m of the pad |",
        "| `assets_in_throw` | `{site: bool}`: a direct path reaches the site at its own height, for `grid_default.band` (all seven sites) |",
        "| `assets_in_throw_by_band` | the same per band |",
        "| `roads_closed_km` | `{hill, km}` for `grid_default.band`: road with a direct path for a 2 m rover, and road within 1,000 m of the pad |",
        "| `roads_closed_km_by_band` | the same per band |",
        "| `rovers` | up to three `{at, hill, km}` for `grid_default.band`: a rover on a road sample a direct path reaches, its way to the nearest sample with no direct path (`hill`) and to 1,000 m from the pad (`km`); `null` where there is none |",
        "| `rovers_by_band` | the same for the 0-3 and 0-6 bands |",
        "| `watch_xy_m` | nearest watch point at least 300 m out for `grid_default.band`, or `null` |",
        "| `watch_points_by_band` | `{band: {to_touchdown_point, to_lander_body_4m}}`: up to 8 nearest watch points `[x, y, distance, radio link 0/1]` (a 20 m cell within 1,000 m, outside the landing circle, no direct path for a 2 m observer, straight sight line to the pad centre or to 4 m above it) |",
        "| `watch_point_counts_by_band` | how many there are in all |",
        "| `road_state_by_band` | `{band: string}`, one character per entry of `road_samples.xy_m`: `'1'` a direct path reaches a 2 m rover there, `'0'` no direct path (a shelter point), `'x'` beyond the 3,000 m range limit |",
        "| `shelter_point_counts_by_band` | `{band: {shelter_points, with_radio_link}}`: road samples with no direct path, and how many of them keep the radio link |",
        "",
        "## `words`",
        "",
        "| Key | Meaning |",
        "|---|---|",
        "| `state` | what the state means |",
        "| `share_no_direct_path_within_1000m_2m`, `share_sentence` | per band and baseline pad, the share of ground within 1,000 m with no direct path (2 m rover) |",
        "| `landing_circle` | the same share with the lander on the pad centre only, with the 50 m circle and with a 100 m circle, and a sentence |",
        "| `watch_points` | the count in the registered band (0-6), the counts at 0-3 per pad, and a sentence |",
        "| `pad_siting` | E60's table for H17: candidate pads within 1,000 m under which every fixed site has no direct path, per band |",
        "| `radio` | shelter points and how many keep a link to the base mast, per baseline pad and band |",
        "| `not_modelled` | what the map leaves out (show it wherever a result is shown) |",
        "| `prior_work` | who came first |",
        "",
        "## Pads in the file",
        "",
        "| Pad | To base (straight line) | Touchdown points | Why |",
        "|---|---|---|---|",
    ]
    for p in doc["pads"]:
        lines.append(f"| `{p['id']}` | {p['pad_to_base_m']:,} m | {p['touchdown_points']} | {p['why']} |")
    lines += ["", f"Example keys of one pad: {', '.join('`' + k + '`' for k in p0)}.", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-seconds", type=float, default=500.0)
    a = ap.parse_args()
    import faulthandler
    faulthandler.dump_traceback_later(a.max_seconds + 120, exit=True)
    build(a.max_seconds)
