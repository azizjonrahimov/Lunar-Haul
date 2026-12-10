"""Build the article edition of P3, "The Vehicles, the Network and the Market" (paper/ARTICLE_FORMAT.md).

    .venv/Scripts/python paper/p3/article/build_article.py [--no-pdf] [--no-figures] [--allow-pending] [--preview DIR]
                                                           [--reflow] [--list-literals]

The numbers are those of the extended report: this script imports paper/p3/build_p3.py and calls its R (the results
files) and values() (every {{P3-...}} value, with its checks of direction), so nothing is copied from values.json and
nothing is typed. Importing build_p3 reads and writes nothing: its build() is not called here, so paper.html and
values.json of the extended report are left as they are.

Almost every value the report prints sits inside a longer sentence that carries the report's own section and table
numbers. `article_values` therefore computes the article's values, as {{P3A-...}}, from the same results files with
the report's number formats (build_p3.num, unit, pc, ci, sig, dur); each sentence of the article that states a
direction has a check here, and the build stops if a check fails.

Two result sets came after the long text was written, each labelled in the text for what it is (the extended
report has carried both since 5 December 2026: paper/p2/phase6.py and Section 5.15 of paper/p3):
  results/E54_lost_link_engine.json   the lost-link return driven inside the engine (a control run made after the
                                      results were known; B-123), with its stated limit;
  results/E63_moon_base.json, E64_fleet_sizing.json, E63_runs.csv and E63b_marketplace_ablations.json (the last a
                                      description made after the results): the dispatch rules and the fleet size on
                                      scenarios built from NASA's 2026 numbers (BACKEND's report "B-128 DONE" of
                                      5 December 2026; definitions in paper/atc/PREREG7.md, sections 13 to 15).

References: the numbered entries of paper/p3/NOTES.md (the extended report's list), cited by their number there, e.g.
[[cite:124,143]]; article_build renumbers them in order of first citation. Entries cited by the article only (NASA
TechPort records named in research note 10) are in NOTES.md beside this file, under "Article-only references", with a
key in place of a number. NOTES.md beside this file says what was read of every entry.
"""
import glob
import gzip
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
P3 = os.path.dirname(HERE)
PAPER = os.path.dirname(P3)
ROOT = os.path.dirname(PAPER)
sys.path.insert(0, PAPER)
sys.path.insert(0, P3)
import article_build as AB  # noqa: E402
import build_p3 as B  # noqa: E402  (the extended report's build: R, values, the formats; nothing runs on import)

TITLE = ("The Vehicles, the Network and the Market: What Lunar ATC Puts Inside Each Vehicle and How Its Marketplace "
         "Works")
ARTICLE_ONLY = ("rapid", "plummrs", "autosys", "sidelink")     # keyed entries of NOTES.md beside this file

# an entry that names another entry by the report's number: reworded, because the article renumbers its references
INTERNAL = {
    "15": [],
}


def references():
    """key -> html of the entry: the numbered entries of paper/p3/NOTES.md, formatted as build_p3.references does,
    and the keyed entries of paper/p3/article/NOTES.md (cited by the article only)."""
    out = {}

    def take(path, keys, strip_tag):
        notes = open(path, encoding="utf-8").read()
        for m in re.finditer(r"^\[(%s)\]\s+(.+?)(?=\n\n|\n\[[0-9a-z]+\]|\n## |\Z)" % keys, notes, re.S | re.M):
            txt = html.escape(" ".join(m.group(2).split()), quote=False)
            if strip_tag:
                txt = re.sub(r"\s*\((VCI|MOA|TAS|P1|P2|PWG|LRIP)[^)]*\)\s*$", "", txt)      # the research note's grade
            txt = re.sub(r"\*(.+?)\*", r"<i>\1</i>", txt)
            txt = txt.replace("`", "")
            txt = B.link_urls(txt)
            for old, new in INTERNAL.get(m.group(1), []):
                if old not in txt:
                    raise SystemExit(f"NOTES.md entry {m.group(1)}: {old!r} not found (INTERNAL in build_article.py)")
                txt = txt.replace(old, new)
            out[m.group(1)] = txt

    take(os.path.join(P3, "NOTES.md"), r"\d+", True)
    if len(out) < 100:
        raise SystemExit("paper/p3/NOTES.md: fewer than 100 numbered references found")
    take(os.path.join(HERE, "NOTES.md"), "|".join(ARTICLE_ONLY), False)
    for k in ARTICLE_ONLY:
        if k not in out:
            raise SystemExit(f"paper/p3/article/NOTES.md has no entry [{k}] (section 'Article-only references')")
    return out


def article_values(r, V):
    """The {{P3A-...}} values: read from the results files, formatted with build_p3's formats, each direction checked."""
    num, unit, pc, ci, words, cnt, sig, dur, MINUS, NB = B.num, B.unit, B.pc, B.ci, B.words, B.cnt, B.sig, B.dur, B.MINUS, B.NB
    A = {}
    broken = []

    def check(cond, claim):
        if not cond:
            broken.append(claim)

    def jl(name):
        p = os.path.join(B.RES, name)
        if not os.path.exists(p):
            raise SystemExit(f"results file missing: results/{name}")
        with open(p, encoding="utf-8") as f:
            return json.load(f)

    def kb(x, nd=2):
        return f"{num(x, nd)}{NB}kbit/s"

    def musd(x_usd, nd=1, sign=False):
        return f"{num(x_usd / 1e6, nd, sign)}{NB}M{NB}USD"

    def ci_m(lo, hi, nd=1):
        return ci(lo / 1e6, hi / 1e6, nd)

    def rng(lo, hi, nd, u=""):
        return f"{num(lo, nd)} to {num(hi, nd)}" + (f"{NB}{u}" if u else "")

    def m_ci(x, nd=2, u="m"):
        return f"{unit(x['mean'], u, nd)} {ci(x['ci'][0], x['ci'][1], nd)}"

    def m3(x):                       # metres to three significant figures
        return f"{sig(x, 3)}{NB}m"

    # ------------------------------------------------------------------------------------------------ sizing (E48)
    e48 = jl("E48_sizing.json")
    fl = e48["flight"]
    f, (f_lo, f_hi) = fl["factor"], fl["factor_range"]
    A["P3A-FACTOR"], A["P3A-FACTOR-RANGE"] = num(f, 1), rng(f_lo, f_hi, 1)
    A["P3A-FLIGHT-MEM"] = unit(fl["memory_mb"], "MB")
    robots = ("LTV1", "CARGO", "SMALL", "HOPPER")
    cl = e48["classes"]
    p99 = [cl[c]["cpu_safety_check_us"]["p99"] for c in robots]
    med = [cl[c]["cpu_safety_check_us"]["median"] for c in robots]
    A["P3A-SAFETY-P99"] = unit(max(p99), "&micro;s")
    A["P3A-SAFETY-MEDIAN"] = rng(min(med), max(med), 0, "&micro;s")
    A["P3A-SAFETY-N"] = cnt(cl["LTV1"]["cpu_safety_check_us"]["n"])
    share = e48["h10"]["safety_core_share_flight_per_robot_10hz"]
    check(abs(share - max(p99) * 1e-6 * f * e48["targets"]["safety_hz"]) < 5e-4, "the core share is the largest 99th percentile times the factor times the rate")
    check(share < 1, "the safety check fits one core of the reference processor")
    check(max(p99) * 1e-6 * f_hi * e48["targets"]["safety_hz"] < 1, "the safety check fits one core over the factor's range")
    A["P3A-SAFETY-SHARE"] = pc(share)
    A["P3A-SAFETY-SHARE-HI"] = pc(max(p99) * 1e-6 * f_hi * e48["targets"]["safety_hz"], 0)
    A["P3A-SAFETY-HZ"] = unit(e48["targets"]["safety_hz"], "Hz")
    tp = e48["per_robot_round"]["timing_passes"]["by_multiple"]
    for m in ("1", "4", "8"):
        ps = [x / 1000.0 for x in tp[m]["flight_p99_ms_by_pass"]]
        lo, hi = [x / 1000.0 for x in tp[m]["flight_p99_ms_over_passes_and_factor_range"]]
        A[f"P3A-BID-{m}X"] = rng(min(ps), max(ps), 2, "s")
        A[f"P3A-BID-{m}X-RANGE"] = rng(lo, hi, 2, "s")
        check(max(ps) < 1.0, f"one robot's bid computation is under one second at the central factor at {m} times the fleet")
        if m == "1":
            check(hi < 1.0, "at today's fleet the bid computation is under one second over the factor's range")
        else:
            check(hi > 1.0, f"at {m} times the fleet the bid computation passes one second at the top of the factor's range")
    A["P3A-BID-MAX-LARGE"] = unit(max(max(tp[m]["flight_p99_ms_by_pass"]) for m in ("4", "8")) / 1000.0, "s", 2)
    lm = e48["per_robot_round"]["laptop_ms_by_multiple"]
    fm = [lm[m]["flight_median_ms"] for m in ("1", "4", "8")]
    A["P3A-BID-MEDIAN"] = rng(min(fm), max(fm), 0, "ms")
    A["P3A-BID-ROUNDS-8X"] = cnt(lm["8"]["n"])
    whole = e48["per_robot_round"]["whole_fleet_dispatch_call_ms_pooled"]["p99"] * f / 1000.0
    check(whole > 1.0, "the simulator's whole-fleet dispatch call, scaled, is above one second")
    A["P3A-FLEET-CALL"] = unit(whole, "s", 2)
    mm = e48["measured_memory"]["mb_by_multiple"]
    est = e48["measured_memory"]["estimate_mb_for_comparison"]
    meas = max(mm[m]["all_at_once_plus_planner_p99"] for m in mm)
    check(meas < est < fl["memory_mb"], "the measured peak is below the estimate, and both are far below the flight memory")
    A["P3A-MEM-EST"], A["P3A-MEM-MEAS"] = unit(est, "MB", 2), unit(meas, "MB", 2)
    A["P3A-MEM-POLICY"] = unit(max(mm[m]["bid_policy"]["peak"] for m in mm), "MB", 2)
    A["P3A-LEDGER-1X"], A["P3A-LEDGER-8X"] = unit(e48["ledger_mb_per_year"]["1"], "MB", 1), unit(e48["ledger_mb_per_year"]["8"], "MB", 1)
    fo = e48["failover"]["by_mtbf"]
    check(all(v["jobs_assigned_twice"] == 0 for v in fo.values()), "after every rebuild of the base computer's table no job is assigned twice")
    A["P3A-FAILOVER-RUNS"] = cnt(sum(v["seeds"] for v in fo.values()))
    A["P3A-E48-RUNS"] = cnt(e48["runs"]["n"])
    A["P3A-DOWN-2000"], A["P3A-NOLEADER-2000"] = pc(fo["2000"]["down_share"], 2), pc(fo["2000"]["no_leader_share"], 2)
    A["P3A-DOWN-500"], A["P3A-NOLEADER-500"] = pc(fo["500"]["down_share"], 2), pc(fo["500"]["no_leader_share"], 2)
    A["P3A-REBUILDS-2000"] = num(fo["2000"]["merges"], 1)
    A["P3A-REELECT-H"] = unit(fo["2000"]["reelect_s"] / 3600.0, "h", 1)

    # the link budget per class
    lk = {c: cl[c]["link"] for c in cl}
    sph = e48["revision_b104"]["per_class"]
    check(not lk["LTV1"]["beyond_horizon_at_worst_hop"] and lk["SMALL"]["beyond_horizon_at_worst_hop"] and lk["HOPPER"]["beyond_horizon_at_worst_hop"],
          "two 1 m antennas are beyond their horizon at 5 km; two rover antennas are not")
    A["P3A-RATE-ROVER"] = kb(lk["LTV1"]["longest_hop_kbps"], 0)
    A["P3A-RATE-ROVER-SPH"] = kb(sph["LTV1"]["longest_hop"]["kbps"]["spherical_ground"], 0)
    A["P3A-RATE-ROVER-FREE"] = kb(cl["LTV1"]["link_free_space_upper_bound"]["worst_hop_kbps"], 0)
    A["P3A-RATE-SMALL"] = kb(lk["SMALL"]["longest_hop_kbps"], 1)
    A["P3A-RATE-SMALL-SPH"] = kb(sph["SMALL"]["longest_hop"]["kbps"]["spherical_ground"], 1)
    A["P3A-HORIZON-SMALL"] = unit(lk["SMALL"]["mutual_horizon_m"] / 1000.0, "km", 2)
    A["P3A-HORIZON-ROVER"] = unit(lk["LTV1"]["mutual_horizon_m"] / 1000.0, "km", 2)
    A["P3A-WORST-HOP"] = unit(lk["LTV1"]["worst_hop_m"] / 1000.0, "km")
    check(sph["LTV1"]["longest_hop"]["kbps"]["spherical_ground"] < 1000 < lk["LTV1"]["longest_hop_kbps"],
          "over a spherical ground the rovers' 5 km hop no longer carries 1 Mbit/s")
    air_need = e48["revision_b104"]["airtime_needed_kbps"]
    check(all(sph[c]["longest_hop"]["kbps"]["spherical_ground"] > e48["targets"]["link_kbps_20_robots"] > air_need for c in sph),
          "every class still carries the fleet's scheduled airtime and 16 kbit/s at its longest hop over a spherical ground")
    A["P3A-REACH-ROVER"], A["P3A-REACH-SMALL"] = pc(lk["LTV1"]["reachable_share"]), pc(lk["SMALL"]["reachable_share"])
    A["P3A-LATENCY-ROVER"], A["P3A-LATENCY-SMALL"] = unit(lk["LTV1"]["latency_budget_ms"], "ms"), unit(lk["SMALL"]["latency_budget_ms"], "ms")

    # the traffic, counted from events at the authenticated sizes
    h10 = e48["h10"]
    target = e48["targets"]["link_kbps_20_robots"]
    rows = e48["airtime"]["rows"]

    def air(hops, access):
        g = [x for x in rows if x["sizes"].startswith("LRIP secured, MAC 8") and x["hops"].startswith(hops) and x["access"].startswith(access)]
        if len(g) != 1:
            raise SystemExit(f"E48 airtime row {hops} / {access}: {len(g)} rows")
        return g[0]

    sch, alo, two, one = air("measured", "scheduled"), air("measured", "slotted"), air("2", "scheduled"), air("1", "scheduled")
    check(sch["fits_16_kbps"] and one["fits_16_kbps"] and not alo["fits_16_kbps"] and not two["fits_16_kbps"],
          "the traffic of 20 robots fits 16 kbit/s on a scheduled channel at one hop, and not on random access or over two hops")
    A["P3A-TARGET"] = kb(target, 0)
    A["P3A-LOAD-20"] = kb(sch["offered_kbps"])
    A["P3A-AIR-SCHED"], A["P3A-AIR-ALOHA"], A["P3A-AIR-2HOP"] = kb(sch["channel_kbps_needed"]), kb(alo["channel_kbps_needed"]), kb(two["channel_kbps_needed"])
    A["P3A-HOPS"] = num(h10["carries_20_robots_1hz_on_16_kbps"]["hops"], 3)
    A["P3A-ETA-SCHED"] = num(sch["eta"], 1)
    A["P3A-TARGET-BPS"] = unit(e48["targets"]["bytes_per_s_per_robot"], "B/s")
    A["P3A-MARKET-MB-DAY"] = unit(h10["market_mb_per_day"], "MB", 3)
    A["P3A-LOAD-PLAIN-20"] = kb(h10["link_kbps_needed_20_robots"])

    # ------------------------------------------------------------------------------------------------ the protocol (E53)
    e53 = jl("E53_bitrate.json")
    sizes = e53["sizes"]
    A["P3A-N-TYPES"] = cnt(len(sizes))
    A["P3A-N-VECTORS"] = cnt(e53["conformance_vectors"])
    small = {k: v["default"] for k, v in sizes.items() if k != "CAP_MANIFEST"}
    A["P3A-SIZE-MIN"], A["P3A-SIZE-MAX"] = unit(min(small.values()), "B"), unit(max(small.values()), "B")
    A["P3A-SIZE-POS"], A["P3A-SIZE-POS-PAYLOAD"] = unit(sizes["POSITION"]["default"], "B"), unit(sizes["POSITION"]["payload"], "B")
    A["P3A-SIZE-AWARD"], A["P3A-SIZE-GRANT"] = unit(sizes["TASK_AWARD"]["default"], "B"), unit(sizes["RESERVE_GRANT"]["default"], "B")
    A["P3A-SIZE-MANIFEST"] = unit(sizes["CAP_MANIFEST"]["default"], "B")
    A["P3A-AUTH-OVERHEAD"] = unit(sizes["POSITION"]["mac8"] - sizes["POSITION"]["unsecured"], "B")
    for k_, v_ in sizes.items():
        A["P3A-SZ-" + k_.replace("_", "-")] = cnt(v_["default"])
    A["P3A-SZ-HELLO-V02"] = cnt(e53["lrip_v02"]["sizes_moved"]["HELLO"]["v0.2"])
    check(list(e53["lrip_v02"]["sizes_moved"]) == ["HELLO"], "version 0.2 changes the size of the heartbeat only")
    hdr = e48["messages"]["secured"]["bytes_per_type"]["header"]
    check(hdr["space_packet"] + hdr["lrip"] + hdr["security_header"] + hdr["mac"][0] + sizes["POSITION"]["payload"] == sizes["POSITION"]["default"],
          "a position report is its three headers, its content and the 8-byte code")

    def row53(geometry, auth, hz, n):
        g = [x for x in e53["rows"] if x["geometry"] == geometry and x["auth"] == auth and abs(x["position_hz"] - hz) < 1e-9 and x["rovers"] == n]
        if len(g) != 1:
            raise SystemExit(f"E53 row {geometry} {auth} {hz} {n}: {len(g)} rows")
        return g[0]

    on, off = row53("fleet", "on", 1.0, 20), row53("fleet", "off", 1.0, 20)
    add = on["per_rover_kbps"] / off["per_rover_kbps"] - 1
    A["P3A-BPS-AUTH"], A["P3A-BPS-PLAIN"] = unit(on["per_rover_kbps"] * 125, "B/s", 1), unit(off["per_rover_kbps"] * 125, "B/s", 1)
    A["P3A-AUTH-ADD"] = pc(add, 0)
    check(0.4 < add < 0.65, "authentication adds about half to the bit rate")
    h13 = e53["h13"]
    check(h13["at_1hz_kbps_p95"] <= target < h13["at_10hz_kbps_p95"], "20 authenticated rovers load the busiest link under 16 kbit/s at 1 Hz and over it at 10 Hz")
    check(abs(h13["at_1hz_kbps_p95"] - 20 * on["per_rover_kbps"]) < 0.01, "the busiest link carries the fleet's sum: sizes times rates")
    A["P3A-LINK-1HZ"], A["P3A-LINK-10HZ"] = kb(h13["at_1hz_kbps_p95"]), kb(h13["at_10hz_kbps_p95"], 1)
    A["P3A-LINK-01HZ"] = kb(row53("fleet", "on", 0.1, 20)["busiest_link_kbps_p95"])
    r40 = row53("fleet", "on", 1.0, 40)
    check(on["fits_nb_scheduled_p95"] and not r40["fits_nb_scheduled_p95"], "on a scheduled channel the 1 Hz traffic fits for 20 rovers and not for 40")
    A["P3A-AIR-40"] = kb(r40["busiest_link_kbps_p95"] / e53["eta"]["scheduled"], 1)
    sp = e53["spread_auth_1hz_20"]
    check(sp["reachable_share"] < 0.7 and sp["mean_hops_to_base"] > 1.5, "spread over the routes, fewer rovers reach the base and over more hops")
    A["P3A-SPREAD-LOAD"], A["P3A-SPREAD-REACH"], A["P3A-SPREAD-HOPS"] = kb(sp["busiest_link_kbps_p95"]), pc(sp["reachable_share"], 0), num(sp["mean_hops_to_base"], 1)
    A["P3A-FLEET-REACH"] = pc(on["reachable_share"], 0)
    ds = e53["driving_split"]
    A["P3A-PARKED"] = pc(1 - ds["pool_driving_share"], 1)
    drv = ds["e53_auth_20_rovers"]["fleet_driving"]["1 Hz"]
    A["P3A-DRIVE-HOPS"], A["P3A-DRIVE-REACH"] = num(drv["mean_hops_to_base"], 2), pc(drv["reachable_share"], 0)
    three = ds["status_intent_at_1hz"]
    check(three["sources_20_rovers_kbps"] > target, "with status and intent at 1 Hz as well the load at the sources is above the target")
    A["P3A-THREE-1HZ"] = kb(three["three_beacons_20_rovers_kbps"])
    A["P3A-THREE-BPS"] = unit(three["three_beacons_per_rover_Bps"], "B/s")
    v02 = e53["lrip_v02"]
    check(v02["h13_check_v02"]["same_verdict_as_v0.1"], "version 0.2 gives the same verdicts as version 0.1")
    A["P3A-V02-LINK"], A["P3A-V02-AIR"] = kb(v02["h13_check_v02"]["at_1hz_kbps_p95"]), kb(v02["h13_check_v02"]["airtime_1hz_scheduled_kbps"])
    fr = v02["framing_row"]
    check(fr["airtime_1hz_scheduled_kbps"] < target and not fr["fleet_auth_1hz_20"]["fits_nb_slotted_aloha_p95"],
          "in Proximity-1 frames the traffic still fits a scheduled channel and not random access")
    A["P3A-PROX-LINK"], A["P3A-PROX-AIR"] = kb(fr["fleet_auth_1hz_20"]["busiest_link_kbps_p95"]), kb(fr["airtime_1hz_scheduled_kbps"])
    A["P3A-AIR-1HOP"] = kb(h13["airtime_1hz_scheduled_kbps"])
    A["P3A-AIR-1HOP-ALOHA"] = kb(h13["airtime_1hz_slotted_aloha_kbps"])
    A["P3A-DRAWS"] = cnt(e53["draws"])

    # authentication (E55, the part this paper uses)
    e55 = jl("E55_integrity.json")["auth"] if "auth" in jl("E55_integrity.json") else None
    e55all = jl("E55_integrity.json")
    fg = e55["forgery"]
    A["P3A-FORGE-8"] = f"{cnt(fg['8']['accepted'])} of {cnt(fg['8']['attempts'])}"
    A["P3A-FORGE-8-EXP"] = num(fg["8"]["expected"], 0)
    A["P3A-FORGE-16"] = f"{cnt(fg['16']['accepted'])} of {cnt(fg['16']['attempts'])}"
    A["P3A-FORGE-16-EXP"] = num(fg["16"]["expected"], 1)
    check(abs(fg["8"]["accepted"] - fg["8"]["expected"]) < 4 * fg["8"]["expected"] ** 0.5 and abs(fg["16"]["accepted"] - fg["16"]["expected"]) < 4 * fg["16"]["expected"] ** 0.5,
          "the counted forgeries agree with the rate the code length predicts")
    rr = e55all["replay_recent"]["loss"]
    A["P3A-REPLAY-10"] = f"{cnt(rr['0.1']['replays_accepted'])} of {cnt(rr['0.1']['replays'])}"
    A["P3A-REPLAY-25"] = f"{cnt(rr['0.25']['replays_accepted'])} of {cnt(rr['0.25']['replays'])}"
    check(rr["0.25"]["replays_accepted"] == rr["0.25"]["accepted_missed_original_inside_window"] and rr["0.25"]["accepted_other"] == 0,
          "every accepted replay went to a receiver that had missed the original, inside the window")
    cb = e55all["consensus_with_base_mast"] if isinstance(e55all.get("consensus_with_base_mast"), dict) else None

    # ------------------------------------------------------------------------------------------------ position (E50)
    e50 = jl("E50_summary.json")
    budget = e50["design"]["budget_m"]
    er = e50["errors"]
    S = {"dr": "DR", "dr+ranging": "RNG", "dr+ranging+fixes": "FIX", "lans@2030": "LANS"}
    for key, tag in S.items():
        for reg, rt in (("all", "ALL"), ("near", "NEAR"), ("away", "AWAY")):
            x = er["1"][key][reg]["p95_m"]
            A[f"P3A-{tag}-{rt}"] = m3(x["mean"])
            A[f"P3A-{tag}-{rt}-CI"] = f"[{sig(x['ci'][0], 3)}, {sig(x['ci'][1], 3)}]"
        A[f"P3A-{tag}-MEDIAN"] = m3(er["1"][key]["all"]["median_m"]["mean"])
        A[f"P3A-{tag}-OVER"] = pc(er["1"][key]["all"]["share_b95_over_budget"]["mean"], 0)
    check(er["1"]["dr+ranging+fixes"]["all"]["p95_m"]["mean"] == er["1"]["dr+ranging+fixes+lans"]["all"]["p95_m"]["mean"],
          "in 2028 the navigation service is never available, so that layer set equals the one with terrain fixes")
    hours = er["1"]["dr"]["shift_p95_m_mean_over_seeds"]
    check(hours[0] > budget and all(er[m]["dr"]["shift_p95_m_mean_over_seeds"][0] > budget for m in er), "dead reckoning alone passes the budget in the first driving hour at every fleet size")
    A["P3A-DR-H1"], A["P3A-DR-H8"] = unit(hours[0], "m"), unit(hours[7], "m")
    check(er["1"]["dr+ranging"]["near"]["p95_m"]["ci"][1] < budget < er["1"]["dr+ranging"]["all"]["p95_m"]["ci"][0],
          "with ranging the percentile is inside the budget where two or more beacons are in view and outside it over all driving")
    check(all(er[m]["dr+ranging+fixes"]["away"]["p95_m"]["ci"][0] > budget for m in er), "terrain fixes do not hold the budget away from the base at any fleet size")
    check(all(er[m]["lans@2030"]["away"]["p95_m"]["ci"][0] > budget for m in er), "the navigation service as assumed for 2030 does not hold the budget away from the base")
    check(all(er[m]["dr+ranging+fixes"]["near"]["p95_m"]["ci"][1] < budget for m in er), "near the base the layered scheme holds the budget")
    for m in ("4", "8"):
        A[f"P3A-FIX-AWAY-{m}X"] = m3(er[m]["dr+ranging+fixes"]["away"]["p95_m"]["mean"])
        A[f"P3A-LANS-AWAY-{m}X"] = m3(er[m]["lans@2030"]["away"]["p95_m"]["mean"])
        A[f"P3A-RNG-NEAR-{m}X"] = m3(er[m]["dr+ranging"]["near"]["p95_m"]["mean"])
        A[f"P3A-DR-ALL-{m}X"] = m3(er[m]["dr"]["all"]["p95_m"]["mean"])
        A[f"P3A-SEEDS-{m}X"] = cnt(len(e50["seeds"][m]))
    A["P3A-SEEDS-1X"] = cnt(len(e50["seeds"]["1"]))
    fx = er["1"]["dr+ranging+fixes"]["fix_stop_h_per_month"]
    A["P3A-FIX-STOP-H"] = f"{unit(fx['mean'], 'h', 1)} {ci(fx['ci'][0], fx['ci'][1], 1)}"
    A["P3A-FIX-STOP-H-8X"] = unit(er["8"]["dr+ranging+fixes"]["fix_stop_h_per_month"]["mean"], "h", 0)
    nb = jl("E50_near_base.json")
    n1 = nb["multiples"]["1"]
    check(n1["e50_reproduced_all"], "the run of the four readings reproduces the stored positioning cells")
    rd = n1["sets"]["dr+ranging"]
    for k, tag in (("a", "A"), ("b", "B"), ("c", "C"), ("e", "E")):
        A[f"P3A-READ-{tag}"] = m3(rd[k]["in_p95_m_mean"])
        A[f"P3A-READ-{tag}-SHARE"] = pc(n1["share_of_driving"][k]["mean"], 0)
        A[f"P3A-READ-{tag}-SEEDS"] = cnt(rd[k]["seeds_inside_budget"])
    check(rd["a"]["seeds_inside_budget"] == rd["a"]["seeds_with_steps"] and all(rd[k]["seeds_inside_budget"] == 0 for k in "bcde"),
          "the ranging clause holds in every seed under the narrowest reading and in no seed under the others")
    check(n1["share_of_driving"]["e"]["mean"] == 1.0, "the registered wording covers every driving step")
    A["P3A-NEAR-SHARE"] = pc(n1["share_of_driving"]["a"]["mean"], 0)
    A["P3A-FIX-READ-B"] = m3(n1["sets"]["dr+ranging+fixes"]["b"]["in_p95_m_mean"])
    cs = jl("E50_coverage_sweep.json")
    check(cs["e50_cells_reproduced"], "the sweep of the ranging inputs reproduces the stored cells at its defaults")
    sw = cs["sweep"]
    for key, tag in (("radio_sigma_m = 1", "R1"), ("radio_sigma_m = 10", "R10"), ("uwb_range_m = 50", "U50"), ("beacon_sigma_m = 1", "B1")):
        A[f"P3A-SWEEP-{tag}"] = m3(sw[key]["by_beacons"]["2+"]["p95_m_mean"])
        A[f"P3A-SWEEP-{tag}-SEEDS"] = cnt(sw[key]["by_beacons"]["2+"]["seeds_p95_within_5m"])
    check(sw["radio_sigma_m = 1"]["by_beacons"]["2+"]["p95_m_mean"] < budget < sw["radio_sigma_m = 10"]["by_beacons"]["2+"]["p95_m_mean"],
          "with two or more beacons the budget holds at a long-range ranging error of 1 m and fails at 10 m")
    best_far = min(v["by_beacons"][k]["p95_m_mean"] for v in sw.values() for k in ("0", "1"))
    check(best_far > budget, "with one beacon or none in view no point of the sweep holds the budget")
    A["P3A-SWEEP-FAR-BEST"] = m3(best_far)
    check(sw["uwb_range_m = 50"]["by_beacons"]["2+"]["p95_m_mean"] > budget > sw["beacon_sigma_m = 1"]["by_beacons"]["2+"]["p95_m_mean"],
          "in the sweep the mean passes the budget at an ultra-wideband reach of 50 m and stays inside it at a beacon survey error of 1 m")
    check(sum(1 for v in sw.values() if v["by_beacons"]["2+"]["p95_m_mean"] > budget) == 2, "two points of the sweep have a mean above the budget where two or more beacons are in view")
    check(2.5 < er["1"]["dr+ranging+fixes"]["away"]["p95_m"]["mean"] / budget < 3.5, "with terrain fixes the error away from the base is about three times the budget")
    check(er["1"]["dr"]["all"]["p95_m"]["mean"] > 10 * er["1"]["dr+ranging"]["all"]["p95_m"]["mean"], "ranging brings the error down by an order of magnitude")
    A["P3A-SWEEP-N"] = cnt(len(sw) - 1)
    e50b = jl("E50b_summary.json")
    dd = e50b["metrics"]["delay_mean_h"]
    check(dd["diff_ci95_bootstrap"][0] > 0, "with the fix stops inside the engine the delay per delivery rises")
    A["P3A-FIXSTOP-DELAY"] = unit(dd["diff_mean"], "h", 2)
    A["P3A-FIXSTOP-DELAY-CI"] = ci(dd["diff_ci95_bootstrap"][0], dd["diff_ci95_bootstrap"][1], 2)
    A["P3A-FIXSTOP-PCT"] = pc(dd["diff_mean"] / dd["without_stop_time"])
    A["P3A-FIXSTOP-P"] = num(dd["paired_t_p"], 3)
    A["P3A-FIXSTOP-INSERTED"] = pc(e50b["stops"]["engine_fix_stop_h_mean"] / e50b["stops"]["perfect_run_fix_stop_h_mean"], 0)
    A["P3A-DELAY-PLAIN"] = unit(dd["without_stop_time"], "h", 1)

    # ------------------------------------------------------------------------------------------------ clocks (E51)
    e51 = jl("E51_clocks.json")

    def row51(d, cls, interval):
        want = (None, "never") if interval is None else (interval,)
        g = [x for x in d["rows"] if x["class"] == cls and x["scale"] == "lunar" and x["interval_s"] in want]
        if len(g) != 1:
            raise SystemExit(f"E51 row {cls} {interval}: {len(g)} rows")
        return g[0]

    ivs = e51["design"]["intervals_s"]
    xt = {i: row51(e51, "crystal", i) for i in ivs}
    at = {i: row51(e51, "csac", i) for i in ivs}
    A["P3A-XTAL-OW-10S"], A["P3A-XTAL-OW-NEVER"] = B.dist(xt[10]["one_way_m_p95"]), B.dist(xt[None]["one_way_m_p95"])
    A["P3A-XTAL-OW-MEDIAN-10S"] = B.dist(xt[10]["one_way_m_median"], 2)
    A["P3A-CSAC-OW-10S"], A["P3A-CSAC-OW-NEVER"] = B.dist(at[10]["one_way_m_p95"]), B.dist(at[None]["one_way_m_p95"])
    A["P3A-XTAL-TW"] = unit(xt[10]["two_way_single_sided_m_p95"] * 1000, "mm")
    A["P3A-CSAC-TW"] = unit(at[10]["two_way_single_sided_m_p95"] * 1000, "mm", 2)
    A["P3A-XTAL-MAXERR-NEVER"] = dur(xt[None]["max_abs_clock_s"])
    A["P3A-PAIRS"] = cnt(xt[10]["conflict_pairs_checked"])
    ok = [i for i in ivs if i is not None and xt[i]["conflicts_guard_0.1"] == 0]
    check(ok == e51["h11"]["intervals_meeting_both"] and max(ok) == 21600, "with a guard of 0.1 s the crystal causes no conflict at every interval from 10 s to 6 h")
    check(xt[86400]["conflicts_guard_0.1"] > 0 and xt[None]["conflicts_guard_0.1"] > xt[86400]["conflicts_guard_0.1"], "a daily resync and no resync do cause conflicts")
    check(all(at[i][g] == 0 for i in ivs for g in ("conflicts_guard_0.01", "conflicts_guard_0.1", "conflicts_guard_1")),
          "the atomic clock causes no conflict with any guard at any interval")
    check(xt[None]["conflicts_guard_1"] == 0, "with a guard of 1 s the crystal causes no conflict even when never resynchronised")
    A["P3A-CONF-DAY"], A["P3A-CONF-NEVER"] = cnt(xt[86400]["conflicts_guard_0.1"]), cnt(xt[None]["conflicts_guard_0.1"])
    A["P3A-SYNC-FAIL"] = pc(xt[10]["sync_fail_share"])
    res = e51["constants"]["tt_sigma_s"]
    A["P3A-RESIDUAL-NS"] = unit(res * 1e9, "ns")
    A["P3A-RESIDUAL-M"] = unit(res * B.C_LIGHT, "m")
    check(res * B.C_LIGHT > 10 * e51["design"]["uwb_sigma_m"], "the assumed transfer residual alone is far above the ranging radio's noise")
    A["P3A-UWB-SIGMA"] = unit(e51["design"]["uwb_sigma_m"], "m", 1)
    A["P3A-GUARD"] = unit(e51["constants"]["guard_s"], "s", 1)
    A["P3A-LUNAR-RATE"] = f"{num(e51['constants']['rate_moon_minus_earth'] * 86400e6, 2)}{NB}&micro;s"
    ho = e51["holdover"]
    A["P3A-HOLD-RES-XTAL"] = dur(ho["crystal"]["road-segment reservation (0.1 s)"]["p5_over_vehicles_s"])
    A["P3A-HOLD-RES-CSAC"] = dur(ho["csac"]["road-segment reservation (0.1 s)"]["p5_over_vehicles_s"])
    A["P3A-HOLD-SLOT-XTAL"] = dur(ho["crystal"]["TDMA slots, relaxed mesh (30 us)"]["p5_over_vehicles_s"])
    A["P3A-HOLD-SLOT-CSAC"] = dur(ho["csac"]["TDMA slots, relaxed mesh (30 us)"]["p5_over_vehicles_s"])
    A["P3A-HOLD-STAMP-XTAL"] = dur(ho["crystal"]["time-stamped position report (10 ms)"]["p5_over_vehicles_s"])
    e51m = jl("E51_clocks_m4.json")
    x4 = {i: row51(e51m, "crystal", i) for i in ivs}
    check([i for i in ivs if i is not None and x4[i]["conflicts_guard_0.1"] == 0] == ok, "at four times the fleet the same intervals give no conflict")
    A["P3A-PAIRS-4X"] = cnt(x4[10]["conflict_pairs_checked"])
    A["P3A-CONF-NEVER-4X"] = cnt(x4[None]["conflicts_guard_0.1"])
    A["P3A-SEEDS-CLOCK-4X"] = cnt(len(e51m["seeds"]))

    # ------------------------------------------------------------------------------------------------ the map (E52)
    e52 = jl("E52_map.json")

    def row52(out_h, order, rate):
        g = [x for x in e52["rows"] if x["out_h"] == out_h and x["order"] == order and x["rate_kbps"] == rate]
        if len(g) != 1:
            raise SystemExit(f"E52 row {out_h} {order} {rate}: {len(g)} rows")
        return g[0]

    d24, o24 = row52(24, "hazards_first", 16), row52(24, "oldest_first", 16)
    d14 = row52(336, "hazards_first", 16)
    A["P3A-MAP-BYTES-24"] = unit(d24["bytes_mean"] / 1e6, "MB", 2)
    A["P3A-MAP-SHARE-24"] = pc(d24["share_of_full_resend"], 2)
    A["P3A-MAP-FULL"] = unit(e52["full_resend_bytes"] / 1e6, "MB", 1)
    A["P3A-MAP-TREE"], A["P3A-MAP-FLAT"] = unit(d24["tree_overhead_bytes"], "B"), unit(d24["flat_manifest_bytes"], "B")
    check(d24["tree_overhead_bytes"] < d24["flat_manifest_bytes"], "the hash-tree walk costs fewer bytes than a flat list of every tile")
    A["P3A-MAP-HAZ-FIRST"], A["P3A-MAP-HAZ-OLDEST"] = dur(d24["t_hazards_current_s"]), dur(o24["t_hazards_current_s"])
    A["P3A-MAP-ALL"] = dur(d24["t_all_s"])
    A["P3A-MAP-RATIO"] = num(o24["t_hazards_current_s"] / d24["t_hazards_current_s"], 0)
    A["P3A-MAP-BYTES-14D"], A["P3A-MAP-SHARE-14D"] = unit(d14["bytes_mean"] / 1e6, "MB", 2), pc(d14["share_of_full_resend"], 2)
    A["P3A-MAP-HITS-24"], A["P3A-MAP-HITS-14D"] = num(d24["hits_during_outage_mean"], 2), num(d14["hits_during_outage_mean"], 1)
    A["P3A-MAP-TILES-DAY"] = cnt(e52["parameters"]["tiles_per_day"])
    A["P3A-MAP-TILES-CHANGED"] = num(d24["tiles_changed_mean"], 0)
    s52 = jl("E52_sweep.json")
    check(s52["default_reproduces_E52_map_h12"] and s52["h12_supported_in_every_setting"], "the sweep of the change rates reproduces the default and keeps both clauses")
    tl = s52["sweeps"]["TILES_PER_DAY"]
    shares = [tl[k]["share_of_full_resend_24h"] for k in tl]
    A["P3A-MAP-SWEEP"] = f"{num(100 * min(shares), 2)} to {num(100 * max(shares), 1)}{B.PCT}"
    A["P3A-MAP-SWEEP-TILES"] = f"{min(int(k) for k in tl)} to {max(int(k) for k in tl)}"
    check(max(shares) < 0.10, "at every tile change rate swept the sync stays under a tenth of a full resend")
    A["P3A-MAP-SWEEP-N"] = cnt(sum(len(v) for v in s52["sweeps"].values()) + 1)
    A["P3A-MAP-SEEDS"] = cnt(e52["seeds"])

    # ------------------------------------------------------------------------------------------------ lost link (E54)
    e54 = jl("E54_dtn.json")

    def row54(loss, proto):
        g = [x for x in e54["rows"] if abs(x["loss"] - loss) < 1e-9 and x["protocol"] == proto]
        if len(g) != 1:
            raise SystemExit(f"E54 row {loss} {proto}: {len(g)} rows")
        return g[0]

    dr, sf, ll = row54(0.25, "drop_retry"), row54(0.25, "sf"), row54(0.25, "sf_ll")
    A["P3A-AWARDS"] = cnt(dr["award_n"])
    w0 = lambda n: "none" if int(n) == 0 else words(n)
    A["P3A-AWARD-LOST-DR"], A["P3A-AWARD-LOST-SF"], A["P3A-AWARD-LOST-LL"] = cnt(dr["award_lost"]), w0(sf["award_lost"]), w0(ll["award_lost"])
    A["P3A-AWARD-LOST-DR-10"], A["P3A-AWARD-LOST-DR-40"] = cnt(row54(0.1, "drop_retry")["award_lost"]), cnt(row54(0.4, "drop_retry")["award_lost"])
    check(all(row54(l, "sf_ll")["award_lost"] == 0 for l in (0.1, 0.25, 0.4)), "with the lost-link rule no award is lost at any loss level")
    check(all(row54(l, "sf")["award_lost"] <= row54(l, "drop_retry")["award_lost"] for l in (0.1, 0.25, 0.4)), "store and forward loses no more awards than drop and retry")
    A["P3A-GRANT-LOST-DR"] = cnt(dr["grant_lost"])
    A["P3A-GRANT-LOST-DR-PC"] = pc(dr["grant_lost_share"])
    A["P3A-GRANT-LOST-SF"], A["P3A-GRANT-LOST-LL"] = w0(sf["grant_lost"]), w0(ll["grant_lost"])
    A["P3A-STATE-N"] = cnt(dr["task_state_n"])
    A["P3A-STATE-LOST-DR"], A["P3A-STATE-LOST-SF"], A["P3A-STATE-LOST-LL"] = cnt(dr["task_state_lost"]), cnt(sf["task_state_lost"]), w0(ll["task_state_lost"])
    A["P3A-STATE-DELAY-SF"], A["P3A-STATE-DELAY-LL"] = dur(sf["task_state_delay_mean_s"]), dur(ll["task_state_delay_mean_s"])
    A["P3A-AWARD-DELAY-DR"], A["P3A-AWARD-DELAY-SF"] = dur(dr["award_delay_mean_s"]), dur(sf["award_delay_mean_s"])
    A["P3A-AOI-SF"], A["P3A-AOI-LL"] = dur(sf["aoi_mean_s"]), dur(ll["aoi_mean_s"])
    A["P3A-AOI-WORST-SF"], A["P3A-AOI-WORST-LL"] = dur(sf["aoi_worst_vehicle_s"]), dur(ll["aoi_worst_vehicle_s"])
    check(ll["aoi_mean_s"] < 0.01 * sf["aoi_mean_s"] and abs(sf["aoi_mean_s"] - dr["aoi_mean_s"]) < 0.01 * dr["aoi_mean_s"],
          "custody alone does not change the age of the base's information; the lost-link rule cuts it")
    A["P3A-UNCONF"], A["P3A-UNCONF-H"] = cnt(sf["stuck_reservations"]), cnt(sf["stuck_hours"])
    A["P3A-UNCONF-SHARE"] = pc(sf["stuck_reservations"] / (e54["reservations_per_seed"] * len(e54["seeds"])), 0)
    A["P3A-RETURNS-REPLAY"] = num(e54["lost_link_returns_per_seed"], 1)
    h14 = e54["h14"]
    d14h = h14["difference_sf_ll_minus_drop_retry"]
    check(d14h["ci"][1] < 0, "store and forward with the lost-link rule loses fewer jobs than drop and retry")
    A["P3A-H14-DR"] = f"{num(h14['lost_jobs_drop_retry_per_seed']['mean'], 2)} {ci(*h14['lost_jobs_drop_retry_per_seed']['ci'], 2)}"
    A["P3A-H14-DIFF"] = f"{num(d14h['mean'], 2)} {ci(d14h['ci'][0], d14h['ci'][1], 2)}"
    par = e54["parameters"]
    A["P3A-DR-TRIES"], A["P3A-DR-RETRY-S"] = words(par["max_tries"]), unit(par["retry_s"], "s")
    A["P3A-DR-GIVEUP-MIN"] = unit((par["max_tries"] - 1) * par["retry_s"] / 60.0, "min")
    A["P3A-LEASE-H"], A["P3A-HOLD-MIN"] = unit(par["lease_s"] / 3600.0, "h"), unit(par["t_hold_s"] / 60.0, "min")
    A["P3A-GRACE-S"], A["P3A-CUSTODY-S"] = unit(par["grace_s"], "s"), unit(par["custody_timer_s"], "s")
    A["P3A-JOBS-SEED"] = num(e54["jobs_per_seed"], 1)
    A["P3A-E54-SEEDS"] = cnt(len(e54["seeds"]))
    fam9 = jl("phase6_family.json")["hypotheses"]["H9"]["clauses"]
    check(fam9["dead reckoning exceeds the budget within one 8-h shift"]["seeds_on_predicted_side"] == 1.0, "the dead-reckoning clause holds in every seed at today's fleet")
    check(fam9["absolute fixes keep it inside away from the base"]["seeds_on_predicted_side"] == 0.0, "the terrain-fix clause holds in no seed at today's fleet")
    fam = jl("phase6_family.json")["hypotheses"]["H14"]
    p_h14 = fam["holm"]["p_adjusted"]
    check(p_h14 < 0.05, "the lost-link difference is below the level of 0.05 after Holm's adjustment")
    A["P3A-H14-PHOLM"] = num(p_h14, 3)
    A["P3A-LINK-DRIVING"] = pc(e54["link_shares"]["linked_share_driving_time"])
    A["P3A-LINK-DRIVING-RANGE"] = f"{num(100 * e54['link_shares']['linked_share_driving_time_min_max'][0], 1)} to {num(100 * e54['link_shares']['linked_share_driving_time_min_max'][1], 1)}{B.PCT}"
    A["P3A-LINK-ALL"] = pc(e54["link_shares"]["linked_share_all_time"])
    check(e54["link_shares"]["linked_share_driving_time"] < 0.7 < e54["link_shares"]["linked_share_all_time"], "a driving vehicle has a path to the base far less often than a vehicle at any time")
    rb = jl("E54_retry_budget.json")
    check(rb["published_budget"]["reproduces_E54_drop_retry_cells"], "the published retry budget reproduces the stored drop-and-retry cells")
    hb = rb["h14_by_budget_loss_0.25"]
    holds = [k for k, v in hb.items() if v["difference_sf_ll_minus_drop_retry"]["ci"][1] < 0] if isinstance(next(iter(hb.values())).get("difference_sf_ll_minus_drop_retry"), dict) else None
    if holds is None:
        raise SystemExit("E54_retry_budget.json: the per-budget difference has no interval")
    A["P3A-RETRY-HOLDS"], A["P3A-RETRY-N"] = cnt(len(holds)), cnt(len(hb))
    fails = sorted(set(hb) - set(holds))
    check(all(k.startswith("10 tries") for k in fails) and 0 < len(fails) < len(hb), "the clause fails only at budgets of ten tries")
    lost = [v["lost_jobs_drop_retry_per_seed"] for v in hb.values()]
    A["P3A-RETRY-WORST"], A["P3A-RETRY-BEST"] = num(max(lost), 1), num(min(lost), 2)
    check(all(v["lost_jobs_sf_ll_per_seed"] == 0 for v in hb.values()), "store and forward with the lost-link rule lost no job at any retry budget")
    led = jl("E54_ledger.json")

    def rowled(life_d, proto):
        g = [x for x in led["rows"] if abs(x["lifetime_d"] - life_d) < 0.01 and x["protocol"] == proto and abs(x["loss"] - 0.25) < 1e-9]
        if len(g) != 1:
            raise SystemExit(f"E54 ledger row {life_d} {proto}: {len(g)} rows")
        return g[0]

    l14 = rowled(14.0, "sf")
    longl = [x for x in led["rows"] if x["protocol"] == "sf" and abs(x["loss"] - 0.25) < 1e-9 and 14.5 < x["lifetime_d"] < 29]
    seeds54 = len(e54["seeds"])
    check(l14["lost"] % seeds54 == 0 and l14["bundles"] % seeds54 == 0 and len(longl) == 1 and longl[0]["lost"] == 0,
          "the same ledger bundles expire in every seed with a 14-day lifetime, and none with a lifetime longer than the outage")
    A["P3A-LEDGER-LOST"] = f"{cnt(l14['lost'] / seeds54)} of {cnt(l14['bundles'] / seeds54)}"
    A["P3A-LEDGER-GAP-D"] = unit(led["longest_earth_down_d"], "days", 1)
    A["P3A-LEDGER-LIFE-D"] = unit(l14["lifetime_d"], "days", 0)
    A["P3A-LEDGER-LONG-D"] = unit(longl[0]["lifetime_d"], "days", 1)
    check(led["longest_earth_down_d"] > 14.0, "the longest stretch without Earth is longer than the bundle's lifetime")

    # the lost-link return driven in the engine (a control run after the results)
    eng = jl("E54_lost_link_engine.json")
    check(eng["plain_arm_equals_e50_cache_all_seeds"], "the engine run's plain arm equals the stored run on every seed")
    un, rp = eng["arms"]["unplanned"], eng["arms"]["replay_retry"]
    check(max(un["returns_per_seed_window"]) == 0, "under the policy as stated no vehicle turned back in the window in any seed")
    du, dp = un["window"]["delay_mean_h"]["diff"], rp["window"]["delay_mean_h"]["diff"]
    check(du["ci"][0] <= 0 <= du["ci"][1], "under the policy as stated the change in delay includes zero")
    check(dp["ci"][0] > 0, "with every replayed gap treated as a lost link the delay per delivery rises")
    A["P3A-ENG-UN-RETURNS-RUN"] = cnt(un["where"]["total"])
    A["P3A-ENG-UN-DELAY"] = f"{unit(du['mean'], 'h', 2, sign=True)} {ci(du['ci'][0], du['ci'][1], 2)}"
    A["P3A-ENG-RP-RETURNS"] = f"{num(rp['window']['returns']['mean'], 1)} {ci(*rp['window']['returns']['ci'], 1)}"
    A["P3A-ENG-RP-DELAY"] = f"{unit(dp['mean'], 'h', 2, sign=True)} {ci(dp['ci'][0], dp['ci'][1], 2)}"
    A["P3A-ENG-RP-DELAY-ABS"] = unit(rp["window"]["delay_mean_h"]["mean"], "h", 1)
    A["P3A-ENG-PLAIN-DELAY"] = unit(rp["window"]["delay_mean_h"]["plain_mean"], "h", 1)
    A["P3A-ENG-RP-LOST-H"] = f"{num(rp['window']['return_h']['mean'], 1)} {ci(*rp['window']['return_h']['ci'], 1)}"
    top = rp["where"]["top"][0]
    check(top["job"].startswith("CONSTR>ISRU") and top["share"] > 0.8, "most of the cut jobs are on the leg from the construction site to the oxygen plant")
    A["P3A-ENG-RP-TOP-SHARE"] = pc(top["share"], 0)
    A["P3A-ENG-SEEDS"] = cnt(len(eng["seeds"]))
    A["P3A-ENG-HOLD-MIN"] = unit(eng["parameters"]["t_hold_s"] / 60.0, "min")
    check(abs(eng["e54_replay"]["returns_per_seed"] - e54["lost_link_returns_per_seed"]) < 1e-9 and rp["window"]["returns"]["mean"] < e54["lost_link_returns_per_seed"],
          "the engine drives fewer returns than the replay counted")

    # ------------------------------------------------------------------------------------------------ the market (E46)
    f46 = r.f46
    A["P3A-TARIFF"] = f"{cnt(f46('tariff_usd_per_tkm', '3eq'))}{NB}USD"
    A["P3A-AUDIT-M"] = num(f46("audit_penalty_multiple"), 0)
    c_none = {sp: r.cell46("none", sp) for sp in B.SPLITS}
    A["P3A-EFF-EQ"], A["P3A-EFF-UNEQ"] = pc(c_none["3eq"]["efficiency_loss_pct"] / 100), pc(c_none["3uneq"]["efficiency_loss_pct"] / 100)
    for rule in B.RULES:
        for sp in B.SPLITS:
            check(abs(r.cell46(rule, sp)["efficiency_loss_pct"] - c_none[sp]["efficiency_loss_pct"]) < 1e-9, "the four rules share one allocation with honest bids")
            check(r.cell46(rule, sp)["ir_violations"] == 0, f"no owner's mean profit under {rule} ({sp}) is below its alone profit")
    for rule, tag in (("first", "FIRST"), ("second", "SECOND")):
        for sp, st in (("3eq", "EQ"), ("3uneq", "UNEQ")):
            b = f46("budget", rule, sp)
            check(b["hi"] < 0, f"the operator runs a deficit under {rule} price ({sp})")
            A[f"P3A-BUDGET-{tag}-{st}"] = musd(b["mean"], 2)
            A[f"P3A-BUDGET-{tag}-{st}-CI"] = ci_m(b["lo"], b["hi"], 2)
    check(abs(f46("budget", "posted", "3eq")["mean"]) < 1 and abs(f46("budget", "none", "3eq")["mean"]) < 1, "the budget is zero under the posted price and under no payments")
    b1 = f46("budget", "first", "3eq")
    A["P3A-RECEIPTS-EQ"], A["P3A-COST-EQ"] = musd(b1["receipts_mean"]), musd(b1["payouts_mean"])

    def alone(sp, o):
        return r.pair46(f"coalition ABC - alone, owner {o} ({sp})", "profit_usd")["b_mean"]

    for o in "ABC":
        A[f"P3A-ALONE-{o}"] = musd(alone("3eq", o))
        g = r.pair46(f"coalition ABC - alone, owner {o} (3eq)", "profit_usd")
        check(g["lo"] > 0, f"owner {o}'s Shapley value in the grand coalition is above its alone profit")
        A[f"P3A-GAIN-{o}"] = musd(g["mean"], 0, sign=True)
        A[f"P3A-GAIN-{o}-CI"] = ci_m(g["lo"], g["hi"], 0)
        A[f"P3A-NONE-{o}"] = musd(c_none["3eq"][f"profit_{o}_musd"] * 1e6)
        check(c_none["3eq"][f"profit_{o}_musd"] * 1e6 > alone("3eq", o), f"owner {o} is better off pooled with no payments than alone")
    check(r.pair46("coalition ABC - alone, owner C (3eq)", "profit_usd")["mean"] > max(r.pair46(f"coalition ABC - alone, owner {o} (3eq)", "profit_usd")["mean"] for o in "AB"),
          "owner C gains most from pooling")
    check(c_none["3eq"]["profit_C_musd"] > max(r.cell46(rule, "3eq")["profit_C_musd"] for rule in ("first", "second", "posted")), "no payments leaves owner C best off of the four rules")
    for sp, st in (("3eq", "EQ"), ("3uneq", "UNEQ")):
        c3 = f46("H5", sp, "clause3")
        check(c3["supported"] and c3["min_lower"] > 0, f"every owner's interval in every coalition lies above zero ({sp})")
        A[f"P3A-C3-MIN-{st}"] = musd(min(x["mean"] for x in c3["rows"]), 1, sign=True)
        lo_row = min(c3["rows"], key=lambda x: x["mean"])
        A[f"P3A-C3-MIN-{st}-CI"] = ci_m(lo_row["lo"], lo_row["hi"])
        check(lo_row["coalition"] == "AB", "the smallest gain is that of A and B in the coalition of the two")
        c1, c2 = f46("H5", sp, "clause1"), f46("H5", sp, "clause2")
        check(not c1["supported"] and c1["lo"] < 0 < c1["hi"], f"the largest first-price gain's interval includes zero ({sp})")
        check(c2["supported"] and c2["diff_hi"] < 0, f"the second price reduces the largest gain ({sp})")
        A[f"P3A-GAIN-FIRST-{st}"] = musd(c1["gain"], 2, sign=True)
        A[f"P3A-GAIN-FIRST-{st}-CI"] = ci_m(c1["lo"], c1["hi"], 2)
        A[f"P3A-GAIN-FIRST-{st}-WHO"] = f"owner {c1['owner']} at a factor of {num(c1['k'], 2)}"
        A[f"P3A-C2-DIFF-{st}"] = musd(c2["diff_mean"], 2)
        A[f"P3A-C2-DIFF-{st}-CI"] = ci_m(c2["diff_lo"], c2["diff_hi"], 2)
        ex = f46("exploratory", "allocation_fixed_gain", "first", sp)
        check(ex["lo"] > 0, f"the cash part of the gain, with the allocation fixed, is above zero ({sp})")
        A[f"P3A-CASH-GAIN-{st}"] = musd(ex["gain"], 2, sign=True)
        A[f"P3A-CASH-GAIN-{st}-CI"] = ci_m(ex["lo"], ex["hi"], 2)
        check(f46("exploratory", "reallocation_term", sp)["sd"] > 5 * ex["gain"], f"the spread of the deviator's own delay term is several times the cash gain ({sp})")
    mg = f46("max_gain", "first", "3eq")
    A["P3A-GAIN-DELAY-H"] = f"{num(mg['system_cost_h'], 0)}{NB}h {ci(mg['lo_cost'], mg['hi_cost'], 0)}"
    check(mg["lo_cost"] < 0 < mg["hi_cost"], "the deviation's effect on the fleet's cargo delay includes zero")
    for rule, tag in (("first", "FIRST"), ("second", "SECOND"), ("posted", "POSTED")):
        v = f46("vs_none", rule, "3eq")
        check(v["C"]["hi"] < 0 and v["A"]["lo"] > 0 and v["B"]["lo"] > 0, f"against no payments owner C loses and owners A and B gain under {rule} (equal shares)")
        A[f"P3A-VSNONE-C-{tag}"] = musd(v["C"]["mean"], 1)
        check(f46("vs_none", rule, "3uneq")["C"]["hi"] < 0, f"against no payments owner C loses under {rule} (50/35/15)")
    tr = f46("transfers", "3eq")
    posted_eq = r.cell46("posted", "3eq")
    check(tr["C"]["hi"] < 0 and tr["A"]["lo"] > 0 and tr["B"]["lo"] > 0, "the Shapley transfers run from owner C to owners A and B")
    A["P3A-TRANSFER-C"] = musd(-tr["C"]["mean"], 0)
    A["P3A-TRANSFER-A"], A["P3A-TRANSFER-B"] = musd(tr["A"]["mean"], 0), musd(tr["B"]["mean"], 0)
    A["P3A-SETTLED-POSTED"] = musd(posted_eq["settled_earth_musd"] * 1e6)
    A["P3A-TRANSFER-RATIO"] = num(-tr["C"]["mean"] / (posted_eq["settled_earth_musd"] * 1e6), 0)
    settled = [r.cell46(rule, sp)["settled_earth_musd"] for rule in ("first", "second", "posted") for sp in B.SPLITS]
    A["P3A-SETTLED-RANGE"] = f"{num(min(settled), 1)} to {num(max(settled), 1)}{NB}M{NB}USD"
    s2 = f46("second_price", "3eq")
    A["P3A-SECOND-ALT"], A["P3A-SECOND-RESERVE"] = pc(s2["with_alternative_share"], 0), pc(s2["reserve_share"], 0)
    au = f46("audits")
    A["P3A-AUDIT-20-FIRST-EQ"] = pc(au["first"]["3eq"]["20"]["recovered_share"], 0)
    A["P3A-AUDIT-20-FIRST-UNEQ"] = pc(au["first"]["3uneq"]["20"]["recovered_share"], 0)
    A["P3A-AUDIT-20-SECOND-UNEQ"] = pc(au["second"]["3uneq"]["20"]["recovered_share"], 0)
    check(au["second"]["3uneq"]["20"]["net_gain"] < 0 < au["first"]["3eq"]["20"]["net_gain"], "a 20 % audit removes the gain in one cell only")
    A["P3A-AUDIT-NET-FIRST-EQ"] = musd(au["first"]["3eq"]["20"]["net_gain"], 2, sign=True)
    A["P3A-N-CELLS"] = cnt(f46("n_cells"))
    n_seeds46 = len(f46("design", "seeds"))
    kinds46 = f46("n_rows") / (n_seeds46 * len(B.SPLITS))
    check(kinds46 == int(kinds46) and abs(f46("n_rows") - float(B.num(f46("n_rows")).replace(",", ""))) < 1, "the market's runs are seeds times splits times kinds of run")
    A["P3A-E46-SEEDS"], A["P3A-E46-KINDS"] = cnt(n_seeds46), cnt(kinds46)
    # what the alone loss is made of: the share of its items each owner delivers alone and pooled (the run parts)
    def parts(split, kind):
        fs = sorted(glob.glob(os.path.join(B.RES, "E46_parts", f"{split}_s*_{kind}.json.gz")))
        if len(fs) != len(f46("design", "seeds")):
            raise SystemExit(f"results/E46_parts: {len(fs)} {kind} parts for {split}")
        out = {o: [] for o in "ABC"}
        for fpath in fs:
            x = json.load(gzip.open(fpath, "rt", encoding="utf-8"))
            for o in "ABC":
                out[o].append(float(x["owners"][o]["delivered"]) / float(x["owners"][o]["items"]))
        return {o: sum(v) / len(v) for o, v in out.items()}

    al, po = parts("3eq", "alone"), parts("3eq", "pooled")
    check(al["C"] < 0.05 and al["A"] > 0.95 and al["B"] > 0.95 and po["C"] > 0.95, "alone, owner C delivers a small share of its items; pooled, they are delivered")
    A["P3A-ALONE-DELIV-C"], A["P3A-POOLED-DELIV-C"] = pc(al["C"]), pc(po["C"])
    A["P3A-ALONE-DELIV-A"], A["P3A-ALONE-DELIV-B"] = pc(al["A"]), pc(al["B"])
    vot = jl("E46_vot_sweep.json")
    check(vot["supported_at_every_level"] and all(vot["check"]["x1_clause3_reproduces_E46_fit"].values()), "the sweep of the value of time reproduces the stored result and keeps the third clause")
    levels = sorted(vot["levels"])
    key = lambda x: "x" + (str(int(x)) if float(x).is_integer() else str(x))
    eff = {sp: [vot["clause3"][key(x)][sp]["efficiency_loss_vs_oracle_pct_mean"] for x in levels] for sp in B.SPLITS}
    A["P3A-VOT-LEVELS"] = ", ".join(num(x, 0 if float(x).is_integer() else 1) for x in levels[:-1]) + f" and {num(levels[-1], 0)}"
    A["P3A-VOT-EFF-LO"], A["P3A-VOT-EFF-HI"] = pc(eff["3eq"][0] / 100, 1), pc(eff["3eq"][-1] / 100, 1)
    A["P3A-VOT-EFF-HI-UNEQ"] = pc(eff["3uneq"][-1] / 100, 1)
    check(eff["3eq"][0] < 0 < eff["3eq"][-1] and eff["3eq"][-1] > 5 * c_none["3eq"]["efficiency_loss_pct"], "the efficiency loss against the oracle runs from below zero to several times the scenario's value")
    lows = [vot["clause3"][key(x)]["3eq"]["min_lower"] for x in levels]
    check(all(a < b for a, b in zip(lows, lows[1:])) and lows[0] > 0, "the smallest lower bound rises with the value of time and stays above zero")
    A["P3A-VOT-MINLOW-LO"], A["P3A-VOT-MINLOW-HI"] = musd(lows[0], 2), musd(lows[-1], 0)

    # ------------------------------------------------------------------------------------------------ NASA's numbers (E63, E64)
    # the runs on NASA's numbers: BACKEND's report "B-128 DONE" of 5 December 2026 and PREREG7 sections 13 to 15
    e63, e64 = jl("E63_moon_base.json"), jl("E64_fleet_sizing.json")
    check(e63.get("complete") is True and e64.get("complete") is True and not e63["missing_cells"] and not e64["missing_cells"],
          "the two Moon Base results files are complete")
    PACKS = ("MB-1", "MB-2", "MB-3")

    def c63(pack, rule):
        g = [x for x in e63["cells"] if x["pack"] == pack and x["rule"] == rule]
        if len(g) != 1:
            raise SystemExit(f"E63 cell {pack} {rule}: {len(g)} rows")
        return g[0]

    def hci(x, nd=1, sign=True):
        return f"{unit(x['diff'], 'h', nd, sign=sign)} {ci(x['lo'], x['hi'], nd)}"

    for i, pk in enumerate(PACKS, 1):
        mr = e63["pairs"][pk]["marketplace_minus_random"]
        A[f"P3A-MB{i}-MR"] = hci(mr)
        A[f"P3A-MB{i}-RANDOM"] = unit(c63(pk, "random")["urgent_delay_cens_h"]["mean"], "h", 1)
        A[f"P3A-MB{i}-MARKET"] = unit(c63(pk, "marketplace")["urgent_delay_cens_h"]["mean"], "h", 1)
        A[f"P3A-MB{i}-INHOUSE"] = unit(c63(pk, "inhouse")["urgent_delay_cens_h"]["mean"], "h", 1)
        check(c63(pk, "inhouse")["urgent_delay_cens_h"]["mean"] > max(c63(pk, q)["urgent_delay_cens_h"]["mean"] for q in ("random", "pooled_greedy", "batched", "marketplace")),
              f"in-house fleets keep urgent cargo waiting longest of the five rules ({pk})")
        for q in ("pooled_greedy", "batched"):
            check(c63(pk, q)["urgent_delay_cens_h"]["mean"] < c63(pk, "marketplace")["urgent_delay_cens_h"]["mean"] + 0.15,
                  f"{q} is level with or ahead of the marketplace ({pk})")
    mr = {pk: e63["pairs"][pk]["marketplace_minus_random"] for pk in PACKS}
    check(mr["MB-1"]["lo"] > 0 and mr["MB-3"]["lo"] > 0 and mr["MB-2"]["lo"] < 0 < mr["MB-2"]["hi"],
          "on NASA's numbers the marketplace is slower than random allocation in the first and third packs and level in the second")
    A["P3A-MB-SEEDS"] = cnt(c63("MB-1", "marketplace")["n"])
    # B-141: the night is on in these runs and only the marketplace checks it; what the check does is in E63b
    # (the marketplace with it switched off) and, with the strandings counted, in E65's arm of the same rule
    e65 = jl("E65_safe_return.json")
    packs_n = ("MB-1", "MB-2", "MB-3")
    check("The night is on" in e63["notes"][2] and "only the marketplace" in e63["notes"][2],
          "the E63 file states that the night is on and that only the marketplace checks it")
    check(all(len(e65["cells"][f"{pk};nonight"]["seeds_with_a_stranding"]) > len(e65["cells"][f"{pk};base"]["seeds_with_a_stranding"])
              for pk in packs_n),
          "without its night check the marketplace has vehicles caught by the night in more seeds, in every phase")
    runs = B.pd.read_csv(os.path.join(B.RES, "E63_runs.csv"))
    five = runs[runs["rule"].isin(["inhouse", "random", "pooled_greedy", "batched", "marketplace"])]
    util = five.groupby(["pack", "rule"])["utilisation"].mean()
    check(float(util.max()) < 0.01, "the fleets are idle more than 99 % of the year under every rule on every pack")
    jobs = five[five["rule"].isin(["random", "marketplace"])].groupby(["pack", "rule"])["jobs"].mean()
    A["P3A-MB-JOBS"] = f"{num(jobs.min(), 0)} to {num(jobs.max(), 0)}"
    veh = five.groupby("pack")["vehicles"].mean()
    A["P3A-MB-VEHICLES"] = f"{words(veh.min())} to {words(veh.max())}"
    ui = runs.groupby("pack")["urgent_items"].mean()
    A["P3A-MB-URGENT"] = f"{num(ui.min(), 1)} to {num(ui.max(), 1)}"
    for i, pk in ((1, "MB-1"), (3, "MB-3")):
        a_ = runs[(runs["pack"] == pk) & (runs["rule"] == "marketplace")].set_index("seed")
        b_ = runs[(runs["pack"] == pk) & (runs["rule"] == "random")].set_index("seed")
        dd_ = a_["urgent_delay_cens_h"] - b_["urgent_delay_cens_h"]
        check(abs(float(dd_.mean()) - mr[pk]["diff"]) < 1e-6, f"the per-seed rows reproduce the paired difference ({pk})")
        A[f"P3A-MB{i}-SLOWER"], A[f"P3A-MB{i}-FASTER"] = cnt((dd_ > 0).sum()), cnt((dd_ < 0).sum())
        A[f"P3A-MB{i}-EXCESS-MAX"] = unit(float(dd_.max()), "h", 0)
        check(float(dd_.max()) > 5 * abs(float(dd_.min())), f"the marketplace's excess comes from a few seeds ({pk})")
        A[f"P3A-MB{i}-JOBS-FEWER"] = num(float(b_["jobs"].mean() - a_["jobs"].mean()), 1)
        check(float(a_["jobs"].mean()) < float(b_["jobs"].mean()), f"the marketplace runs fewer jobs than random allocation ({pk})")
    A["P3A-MB-OTHER-WAY"] = unit(max(abs(float((runs[(runs["pack"] == pk) & (runs["rule"] == "marketplace")].set_index("seed")["urgent_delay_cens_h"]
                                                 - runs[(runs["pack"] == pk) & (runs["rule"] == "random")].set_index("seed")["urgent_delay_cens_h"]).min()))
                                      for pk in ("MB-1", "MB-3")), "h", 1)
    h20 = e63["hypotheses"]["H20"]
    check(h20["verdict"] == "partly" and h20["by_pack"]["MB-2"]["supported"] and h20["by_pack"]["MB-3"]["supported"] and not h20["by_pack"]["MB-1"]["supported"],
          "the sharing expectation on NASA's numbers is partly supported: in the second and third packs, not the equality clause of the first")
    for i, pk in ((2, "MB-2"), (3, "MB-3")):
        x = e63["pairs"][pk]["marketplace_minus_inhouse"]
        check(x["hi"] < 0, f"the marketplace is below in-house fleets ({pk})")
        A[f"P3A-MB{i}-MI"] = hci(x, 1 if pk == "MB-3" else 2, sign=False)
    b1 = h20["by_pack"]["MB-1"]
    check(b1["ci90_ratio"][1] < -0.10, "in the first pack the marketplace is more than 10 % below in-house fleets")
    A["P3A-MB1-RATIO"] = pc(-b1["ratio"], 0)
    A["P3A-MB1-RATIO-CI"] = f"{num(-100 * b1['ci90_ratio'][1], 0)} to {num(-100 * b1['ci90_ratio'][0], 0)}{B.PCT}"
    ih3, mk3 = c63("MB-3", "inhouse"), c63("MB-3", "marketplace")
    check(ih3["urgent_delay_h"]["mean"] < ih3["urgent_delay_cens_h"]["mean"] and ih3["urgent_undelivered"]["mean"] > 0 and mk3["urgent_undelivered"]["mean"] == 0,
          "in the third pack the in-house delay is widened by urgent items never delivered")
    A["P3A-MB3-INHOUSE-DELIVERED"], A["P3A-MB3-MARKET-DELIVERED"] = unit(ih3["urgent_delay_h"]["mean"], "h", 1), unit(mk3["urgent_delay_h"]["mean"], "h", 1)
    for pk in PACKS:
        x = e63["radio_layer_description"]["by_pack"][pk]["auction_minus_owners_alone"]
        check(x["hi"] < 0, f"in the described radio-layer pair the auction is below owners alone ({pk})")
    h21 = e64["hypotheses"]["H21"]
    check(h21["verdict"] == "supported" and h21["second_reading"]["verdict"] == "supported" and h21["second_reading"]["by_payload"]["1500"] is False,
          "the rover-count expectation is supported under both readings, and four haulers of 1,500 kg fail the second")
    s2 = h21["cells"]["2000"]["backlog_slope_kg_day"]
    check(s2["lo"] <= 0 <= s2["hi"] and h21["cells"]["2000"]["set_aside_share"]["mean"] == 0, "four haulers of 2,000 kg keep up and set nothing aside")
    A["P3A-H21-SLOPE"] = f"{unit(s2['mean'], 'kg', 2, sign=True)} a day {ci(s2['lo'], s2['hi'], 2)}"
    s15 = h21["cells"]["1500"]
    check(s15["backlog_slope_kg_day"]["lo"] <= 0 <= s15["backlog_slope_kg_day"]["hi"] and s15["backlog_all_slope_kg_day"]["lo"] > 0,
          "four haulers of 1,500 kg pass the rule as written and fail it with the set-aside cargo counted")
    A["P3A-H21-1500-SETASIDE"] = pc(s15["set_aside_share"]["mean"], 0)
    check(0.30 < s15["set_aside_share"]["mean"] < 0.36, "four haulers of 1,500 kg leave about a third of the third phase's cargo standing")
    A["P3A-H21-1500-GROW"] = f"{unit(s15['backlog_all_slope_kg_day']['mean'], 'kg', 1)} a day {ci(s15['backlog_all_slope_kg_day']['lo'], s15['backlog_all_slope_kg_day']['hi'], 1)}"
    tabl = e64["smallest_fleet_that_keeps_up_and_lifts_everything"]

    def c64(pack, payload, n):
        g = [x for x in e64["cells"] if x["pack"] == pack and x["payload_kg"] == payload and x["n"] == n]
        if len(g) != 1:
            raise SystemExit(f"E64 cell {pack} {payload} {n}: {len(g)} rows")
        return g[0]

    n_max = max(x["n"] for x in e64["cells"])
    for i, pk in enumerate(PACKS, 1):
        for pl, v in tabl[pk].items():
            if v is None:
                A[f"P3A-HAUL-{pl}-{i}"] = f"none: {pc(c64(pk, int(pl), n_max)['set_aside_share']['mean'], 0)} of the cargo is too heavy for a pair"
                check(c64(pk, int(pl), n_max)["set_aside_share"]["mean"] > 0.2, f"haulers of {pl} kg set aside a large share of the cargo ({pk})")
            else:
                A[f"P3A-HAUL-{pl}-{i}"] = words(v)
    check(all(v == 1 for pk in PACKS for v in e64["smallest_fleet_that_keeps_up"][pk].values()), "by the backlog rule alone one hauler of any payload keeps up on every pack")
    check(tabl["MB-3"]["2000"] == 2 and tabl["MB-3"]["1500"] is None, "the third pack needs two haulers of 2,000 kg, and no number of 1,500 kg haulers lifts everything")
    A["P3A-MB3-NEED"] = words(tabl["MB-3"]["2000"])
    A["P3A-MB-NMAX"] = words(n_max)
    for n_ in (2, 4, 8):
        A[f"P3A-MB3-DELAY-{n_}"] = unit(c64("MB-3", 2000, n_)["urgent_delay_cens_h"]["mean"], "h", 0)
    check(c64("MB-3", 2000, 2)["urgent_delay_cens_h"]["mean"] > c64("MB-3", 2000, 4)["urgent_delay_cens_h"]["mean"] > c64("MB-3", 2000, 8)["urgent_delay_cens_h"]["mean"],
          "more haulers shorten the urgent delay")
    check(c64("MB-3", 2000, 1)["set_aside_share"]["mean"] > 0.2, "one hauler of 2,000 kg sets aside part of the third pack's cargo")
    A["P3A-MB-N-CELLS"] = f"{cnt(len(e63['cells']))} and {cnt(len(e64['cells']))}"
    # the marketplace with one part switched off (a description made after the results; PREREG7 section 15.2)
    abl = jl("E63b_marketplace_ablations.json")
    check(abl.get("complete") is True and not abl["missing_cells"], "the ablations file is complete")
    parts_ = sorted({x["rule"] for x in abl["cells"]} - {"marketplace"})
    A["P3A-ABL-N"] = words(len(parts_))

    def cab(pack, rule):
        g = [x for x in abl["cells"] if x["pack"] == pack and x["rule"] == rule]
        if len(g) != 1:
            raise SystemExit(f"E63b cell {pack} {rule}: {len(g)} rows")
        return g[0]

    ant = cab("MB-1", "marketplace_no_anticipate")["minus_full_marketplace"]["urgent_delay_cens_h"]
    gap1 = mr["MB-1"]["diff"]
    check(abs(cab("MB-1", "marketplace")["minus_random"]["urgent_delay_cens_h"]["diff"] - gap1) < 1e-9, "the ablations start from the same marketplace run as the comparison")
    check(ant["hi"] < 0 and 0.2 < -ant["diff"] / gap1 < 0.33, "without anticipation about a quarter of the first phase's gap to random allocation closes")
    A["P3A-ABL-ANT-SHARE"] = pc(-ant["diff"] / gap1, 0)
    others = [abs(cab("MB-1", q)["minus_full_marketplace"]["urgent_delay_cens_h"]["diff"]) for q in parts_ if q != "marketplace_no_anticipate"]
    check(max(others) < 0.1, "no other part of the marketplace changes the first phase's urgent delay")
    A["P3A-ABL-OTHERS-MAX"] = unit(max(others), "h", 2)
    check(all(cab(pk, q)["minus_random"]["urgent_delay_cens_h"]["diff"] > 0 for pk in ("MB-1", "MB-3") for q in parts_),
          "with any one part off the marketplace's mean urgent delay stays above that of random allocation in the first and third phases")
    im = abl["item_masses"]["MB-3"]
    check(im["one_vehicle_lifts_kg"] == 2000 and im["last_item_of_a_landing"]["above_one_vehicle"] > 0, "a few pallets of the third phase are above 2,000 kg")
    A["P3A-PALLETS-HEAVY"] = f"{cnt(im['last_item_of_a_landing']['above_one_vehicle'])} of {cnt(im['last_item_of_a_landing']['items'])}"
    A["P3A-PALLET-MAX"] = unit(im["last_item_of_a_landing"]["max_kg"], "kg")

    # ------------------------------------------------------------------------------------------------ checks
    vv6 = jl("vv_phase6.json")["rows"]
    mine = [x for x in vv6 if "P3" in (x.get("papers") or [])]
    ran = [x for x in mine if not x.get("skipped")]
    check(len(mine) > 0 and all(x.get("passed") for x in ran) and len(ran) == len(mine), "every check of the revision's suite tagged to this paper passed")
    A["P3A-VV6-N"] = cnt(len(mine))
    d5, rows5 = B.vv5_load("P3", check)
    ran5 = [x for x in rows5 if not x.get("skipped")]
    check(all(x.get("passed") for x in ran5), "every phase-5 check tagged to this paper that ran passed")
    A["P3A-VV5-N"], A["P3A-VV5-RAN"], A["P3A-VV5-SKIPPED"] = cnt(len(rows5)), cnt(len(ran5)), words(len(rows5) - len(ran5))

    # the mesh (ATC_mesh.json through build_p3.R)
    conn = r.mesh["connectivity"]["rover_2.5m"]["5 km"]["reach_base_share"]
    A["P3A-MESH-3HOPS"] = pc(conn["3+ hops"])
    check(abs(conn["1 hop"] + conn["2 hops"] + conn["3+ hops"] + conn["never"] - 1) < 2e-3, "the hop shares of the mesh add to one")

    if broken:
        raise SystemExit("the article's wording is contradicted by the data:\n  - " + "\n  - ".join(dict.fromkeys(broken)))
    bad = [k for k, v in A.items() if re.search(r"\b(nan|inf|None)\b", v)]
    if bad:
        raise SystemExit(f"non-finite article values: {bad}")
    return A


def values(allow_pending):
    r = B.R()
    V, _tables, pending = B.values(r, allow_pending)
    A = article_values(r, V)
    clash = set(A) & set(V)
    if clash:
        raise SystemExit(f"article values shadow the report's: {sorted(clash)}")
    V = dict(V)
    V.pop("P3-REFERENCES", None)
    V.update(A)
    return V, pending


ARTICLE = AB.Article(
    here=HERE, title=TITLE, short_name="vehicles_network_market",
    parts=["part1_front.html", "part2_related.html", "part3_methods.html", "part4_results.html", "part5_back.html"],
    values=values, references=references, figures_script="figures.py")

if __name__ == "__main__":
    if "--dump-values" in sys.argv:                       # for the writer: print every article value and stop
        r_ = B.R()
        V_, _t, _p = B.values(r_, True)
        for k_, v_ in article_values(r_, V_).items():
            print(k_, "=", html.unescape(v_).replace(" ", " ").replace(" ", " "))
        raise SystemExit(0)
    AB.main(ARTICLE)
