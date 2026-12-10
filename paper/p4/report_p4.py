"""Tables and report-only values of P4's extended technical report (imported by build_p4.py; nothing runs on import).

The article's composing code is not repeated here: every value that the article prints is taken from
paper/p4/article/build_article.py ({{P4A-...}} keys, with that script's checks). This module adds what only the
report holds: the full tables, written row by row from results/E60_ejecta_shadow.json, results/E61_pad_siting.json,
results/E62_closures.json and results/vv_phase7.json, and a few {{P4-...}} values with a check(...) for every
direction or verdict that a sentence of the report asserts beyond the article.
"""
import html
import math
import os
import re

BANDS = ["0-3", "0-6", "0-12", "0-20"]
HEIGHTS = ["2", "4", "6", "20", "30"]
PADS = ["PAD_A", "PAD_B"]
PADNAME = {"PAD_A": "Pad A", "PAD_B": "Pad B"}
SITES = ["BASE", "DEPOT", "POWER", "CONSTR", "ISRU", "SCI_1", "PSR"]
SITENAME = {"BASE": "Base", "DEPOT": "Depot", "POWER": "Power plant", "CONSTR": "Construction site", "ISRU": "Oxygen plant",
            "SCI_1": "Science site", "PSR": "Shadowed crater"}
SITEASSET = {"BASE": "a habitat", "DEPOT": "staged cargo and lander-size modules", "POWER": "an extended solar array",
             "CONSTR": "vehicles at work", "ISRU": "a plant of habitat-module size", "SCI_1": "instruments and a rover",
             "PSR": "a rover in the shadowed region"}
PACK = {"MB-1": "First phase", "MB-2": "Second phase", "MB-3": "Third phase"}


def band(b):
    lo, hi = b.split("-")
    return f"{lo}&ndash;{hi}&deg;"


FIT_SMALL = {"bowl", "watch", "roads", "routeband", "engine", "enginediff", "places"}
FIT_WRAP = {"engine", "enginediff", "pairs", "routeband"}


def tab(tid, caption, head, rows, cls="", note="", numcols=()):
    """One table. The build numbers it ("Table N.") by its place in the document; `tid` is what [[tab:tid]] names."""
    for r in rows:
        if len(r) != len(head):
            raise SystemExit(f"table {tid}: a row has {len(r)} cells, the head has {len(head)}")
    # Layout only (LEAD, 5 Dec 2026): these tables ran past the text column in the PDF, four of them into the page
    # edge where the last column was cut. They are set in the small face, and an interval may go to a second line.
    if tid in FIT_SMALL:
        cls = "wide"
    if tid in FIT_WRAP:
        rows = [[str(c).replace("&nbsp;[", " [") for c in r] for r in rows]
    out = [f'<div class="tabcap" id="tab-{tid}">{caption}</div>', f'<table class="{cls}">',
           "<thead><tr>" + "".join(f'<th{" class=num" if i in numcols else ""}>{h}</th>' for i, h in enumerate(head)) + "</tr></thead>",
           "<tbody>"]
    for r in rows:
        out.append("<tr>" + "".join(f'<td{" class=num" if i in numcols else ""}>{c}</td>' for i, c in enumerate(r)) + "</tr>")
    out += ["</tbody></table>"] + ([f'<p class="tabnote">{note}</p>'] if note else [])
    return "\n".join(out)


def compose(BA, E, D, C, VV, referee_md, referee2_md, ejecta_py, check):
    """E, D, C: the results files of E60, E61 and E62; VV: results/vv_phase7.json. Returns (V, T, DOC): the
    report-only values, the tables by name, and for every value its source and what it is (for PLACEHOLDERS.md)."""
    num, unit, pc, cnt, NB, PCT = BA.num, BA.unit, BA.pc, BA.cnt, BA.NB, BA.PCT
    share, m_, deg, words, Words = BA.share, BA.m_, BA.deg, BA.words, BA.Words
    V, T, DOC = {}, {}, {}

    def put(key, value, source, what):
        if key in V:
            raise SystemExit(f"report value {key} defined twice")
        V[key], DOC[key] = value, (source, what)

    def ci(q, nd=1, sign=False, key="mean"):
        return f"{num(q[key], nd, sign)}{NB}[{num(q['lo'], nd, sign)},{NB}{num(q['hi'], nd, sign)}]"

    def dci(q, nd=1):
        return f"{num(q['diff'], nd, True)}{NB}[{num(q['lo'], nd, True)},{NB}{num(q['hi'], nd, True)}]"

    def crit(x, nd=2):
        """A critical height: the lowest direct path above the place's ground."""
        if x is None:
            return "none"
        if x == "unknown":
            raise SystemExit("an 'unknown' critical height reached a table")
        return "ground" if float(x) == 0 else num(x, nd)

    base = E["baseline"]
    esc = html.escape

    # ============================================================================================ E60: parameters
    def pvalue(p):
        n, v, u = p["name"], p["value"], p["unit"]
        if n == "launch elevation bands":
            return ", ".join(f"0&ndash;{num(x)}&deg;" for x in v)
        if n == "speed band":
            return f"{num(v[0])} to {unit(v[1], 'm/s')}"
        if n == "asset heights":
            return ", ".join(num(x) for x in v[:-1]) + f" and {m_(v[-1])}"
        if n == "radio antennas":
            return (f"mast at the base {m_(v['mast_at_BASE_m'])}, rover antenna {m_(v['rover_m'], 1)}, reach {m_(v['reach_m'])}, "
                    f"clearance margin {m_(v['margin_m'])}")
        if n == "site heights by kind":
            return ", ".join(f"{k} {m_(x)}" for k, x in v.items())
        if n == "speed sweep":
            return "; ".join(f"{num(a, 0 if a == int(a) else 1)} to {num(b)}" for a, b in v.values()) + f"{NB}m/s"
        if n == "touchdown points":
            return ", ".join(f"{k} {cnt(x)}" for k, x in v.items())
        if n == "exposure-index grid":
            return f"elevation step {num(v['elevation_step_deg'], 1)}&deg;, speed step {unit(v['speed_step_m_s'], 'm/s')}"
        if isinstance(v, str):
            return esc(v)
        if isinstance(v, (int, float)):
            nd = 0 if float(v) == int(v) else (2 if abs(v) < 10 else 1)
            return f"{num(v, nd)}{NB}{esc(u).replace('^2', '<sup>2</sup>')}" if u else num(v, nd)
        raise SystemExit(f"E60 parameter {n!r}: no format for its value")

    rows = [[esc(p["name"][0].upper() + p["name"][1:]), pvalue(p), esc(p["status"]), esc(p["source"])] for p in E["parameters"]]
    check(len(rows) == 23 and sum(1 for p in E["parameters"] if p["status"] == "pre-registered") >= 12,
          "the results file of E60 lists 23 parameters, at least 12 of them pre-registered")
    T["params"] = tab("params", "Every parameter of the map, as the results file of E60 records it: value, status and source. "
                      "&ldquo;Pre-registered&rdquo; values were fixed in the registration before any map was computed; &ldquo;assumed&rdquo; "
                      "values were set in the code and are not in the registration: the numbers of touchdown points and of directions after a "
                      "convergence run on the two baseline pads ([[tab:conv]]), the ends of the speed sweep without one. The status says when "
                      "a value was fixed; where it comes from (a measurement, a published figure, our own choice) is said in the text of this "
                      "section, so a pre-registered value can also be an assumed one. In the source column the file's own "
                      "wording is kept: PREREG7 is the registration [57], NTRS 20260000624 is [11], Anderson et al. is [8], Immer et al. is [24] "
                      "and Barker et al. is [41].", ["Quantity", "Value", "Status", "Source, as the file names it"], rows, cls="long")
    put("P4-N-PARAMS", cnt(len(rows)), "E60 parameters", "the number of parameters the results file lists")

    # ============================================================================================ E60: the fixed sites
    fs = E["design"]["fixed_sites"]["sites"]
    rows = []
    for s in SITES:
        x = fs[s]
        rows.append([SITENAME[s], SITEASSET[s], m_(x["own_height_m"]), m_(x["tall_item_m"]) if x["tall_item_m"] else "none",
                     m_(x["dist_base_m"]), m_(base["PAD_A"]["fixed_sites"][s]["dist_pad_m"]), m_(base["PAD_B"]["fixed_sites"][s]["dist_pad_m"]),
                     num(x["z_m"] - base["PAD_A"]["z_m"], 0, True) + NB + "m", num(x["z_m"] - base["PAD_B"]["z_m"], 0, True) + NB + "m"])
    T["sites"] = tab("sites", "The fixed sites of the base: the asset assumed at each, its height, a taller item that could stand there, the "
                     "straight-line distances to the base and to the two baseline pads, and the height of the site's ground above each pad. Which "
                     "site carries which asset height is our assumption; the registration fixes the heights only. From the design block of E60.",
                     ["Site", "Asset assumed", "Own height", "Taller item", "From the base", "From pad A", "From pad B", "Above pad A", "Above pad B"],
                     rows, numcols=(2, 3, 4, 5, 6, 7, 8))
    check(fs["BASE"]["z_m"] > base["PAD_A"]["z_m"] and fs["BASE"]["z_m"] > base["PAD_B"]["z_m"], "the base stands above both baseline pads")

    # ============================================================================================ E60: area shares
    area_rows = E["tables"]["E60_area"]["rows"]
    check(len(area_rows) == 80 and all(r["within_200m"] == 0 for r in area_rows),
          "the area table of E60 has 2 pads x 2 landing circles x 4 bands x 5 asset heights, and within 200 m no cell has the state")
    ar = {(r["pad"], r["landing_circle_m"], r["band"], str(int(r["asset_m"]))): r for r in area_rows}
    for p in PADS:
        for circ in (50, 100):
            for b in BANDS:
                for a, a2 in zip(HEIGHTS, HEIGHTS[1:]):
                    for k in ("within_1000m", "within_2000m", "within_3000m"):
                        check(ar[(p, circ, b, a2)][k] <= ar[(p, circ, b, a)][k] + 1e-12, "a taller asset never has a larger share of ground with no direct path")
            for a in HEIGHTS:
                for b, b2 in zip(BANDS, BANDS[1:]):
                    check(ar[(p, circ, b2, a)]["within_3000m"] <= ar[(p, circ, b, a)]["within_3000m"] + 1e-12, "a wider band never has a larger share")
        for b in BANDS:
            for a in HEIGHTS:
                for k in ("within_1000m", "within_2000m", "within_3000m"):
                    check(ar[(p, 100, b, a)][k] <= ar[(p, 50, b, a)][k] + 1e-12, "the larger landing circle never leaves more ground with no direct path")
    for circ, name, what in ((50, "area", f"Registered conditions ({m_(50)} landing circle"), (100, "area100", f"The second landing circle of the registration ({m_(100)}")):
        rows = [[PADNAME[r["pad"]], band(r["band"]), m_(r["asset_m"]), share(r["within_200m"]), share(r["within_1000m"]), share(r["within_2000m"]),
                 share(r["within_3000m"])] for r in area_rows if r["landing_circle_m"] == circ]
        check(len(rows) == 40, "40 rows of the area table for each landing circle")
        T[name] = tab(name, "Share of the ground with no direct path, by pad, launch band, asset height and distance from the pad centre. "
                      f"{what}, terrain lowered by {m_(0.5, 1)}, stand-off {m_(8)}); shares of {cnt(base['PAD_A']['cells']['200'])}, "
                      f"{cnt(base['PAD_A']['cells']['1000'])}, {cnt(base['PAD_A']['cells']['2000'])} and {cnt(base['PAD_A']['cells']['3000'])} cells of 20{NB}m "
                      "(E60). The shares count direct paths only: secondary ejecta, grains lofted by collisions and fast dust that returns are not modelled.",
                      ["Pad", "Band", "Asset", "Within 200&nbsp;m", "Within 1,000&nbsp;m", "Within 2,000&nbsp;m", "Within 3,000&nbsp;m"], rows,
                      cls="long", numcols=(2, 3, 4, 5, 6))

    # ============================================================================================ E60: what each condition removes
    VAR = [("registered", "Registered"), ("no_landing_circle", "One touchdown point"), ("no_terrain_error", "No terrain error"),
           ("no_standoff", "No stand-off"), ("landing_circle_100m", "100&nbsp;m landing circle")]
    rows = []
    for p in PADS:
        for b in BANDS:
            for rr in ("1000", "3000"):
                v = [base[p]["area_share_no_direct_path"][k][b]["2"][rr] for k, _ in VAR]
                rows.append([PADNAME[p], band(b), m_(int(rr))] + [share(x) for x in v])
                check(v[1] >= v[0] - 1e-12 and v[2] >= v[0] - 1e-12 and v[3] >= v[0] - 1e-12 and v[4] <= v[0] + 1e-12,
                      "each registered condition only removes ground, and the larger landing circle removes more")
    T["variants"] = tab("variants", f"What each registered condition takes away: the share of ground with no direct path for an asset {m_(2)} "
                        "tall with all three conditions, with one of them left out, and with the larger landing circle. Deterministic (E60). "
                        "Lofted grains, secondary ejecta and returning fast dust are not modelled in any column.",
                        ["Pad", "Band", "Within"] + [w for _, w in VAR], rows, cls="long", numcols=(2, 3, 4, 5, 6, 7))

    SW = [("registered_37_points", "Registered conditions"), ("eroded_radius_0m", "Eroded radius 0&nbsp;m"), ("eroded_radius_20m", "Eroded radius 20&nbsp;m"),
          ("start_height_0.9m", "Start 0.9&nbsp;m above ground"), ("speeds_0.5-2380", "Speeds 0.5 to 2,380&nbsp;m/s"),
          ("speeds_10-800", "Speeds 10 to 800&nbsp;m/s"), ("speeds_10-1000", "Speeds 10 to 1,000&nbsp;m/s"), ("speeds_10-2500", "Speeds 10 to 2,500&nbsp;m/s"),
          ("speeds_100-2380", "Speeds 100 to 2,380&nbsp;m/s"), ("range_limit_5000m", "Range limit 5,000&nbsp;m")]
    check(set(k for k, _ in SW) | {"landing_circle_100m"} == set(base["PAD_A"]["sweeps"]), "every sweep of the results file is in the table of sweeps")
    rows = []
    for k, w in SW:
        rows.append([w] + [share(base[p]["sweeps"][k]["share"][b]["2"]["1000"]) for p in PADS for b in BANDS])
    T["sweeps"] = tab("sweeps", f"The launch conditions varied one at a time: the share of ground within {m_(1000)} of the pad with no direct "
                      f"path for an asset {m_(2)} tall. Every row is computed with 37 touchdown points, so the first row is the comparison "
                      "and differs slightly from the registered map of 61 points; the last row is the map with the longer range limit. "
                      "Deterministic (E60); lofted grains, secondary ejecta and returning fast dust are not modelled.",
                      ["Variant"] + [f"{PADNAME[p][-1]}, {band(b)}" for p in PADS for b in BANDS], rows, cls="long", numcols=tuple(range(1, 9)))

    # ============================================================================================ E60: the fixed sites, critical heights
    rows, nopath = [], {}
    for p in PADS:
        for s in SITES:
            x = base[p]["fixed_sites"][s]
            cells = []
            for b in BANDS:
                c = crit(x["critical_height_m"][b])
                none = x["state_at_own_height"][b] == "no direct path"
                ch = x["critical_height_m"][b]
                check(none == (ch is None or float(ch) > x["own_height_m"]), "a site has no direct path at its own height exactly when the critical height is above it")
                cells.append(f"<b>{c}</b>" if none else c)
                nopath[(p, b)] = nopath.get((p, b), 0) + int(none)
            rows.append([PADNAME[p], SITENAME[s], m_(x["dist_pad_m"]) + (" *" if x["beyond_range_limit"] else ""), m_(x["own_height_m"])] + cells
                        + [crit(x["critical_height_centre_only_m"]["0-3"]), crit(x["critical_height_centre_only_m"]["0-6"])])
    T["sitecrit"] = tab("sitecrit", "The fixed sites under a landing at each baseline pad: the critical height in metres, which is the height above "
                        "the site's ground of the lowest direct path into it, per launch band. &ldquo;Ground&rdquo; means that the ground itself "
                        "is struck, &ldquo;none&rdquo; that no path arrives at any height. Bold: the asset assumed at the site has no direct path. "
                        "The last two columns are for a single touchdown point at the pad centre. A star marks a site beyond the range limit, "
                        "which is still evaluated as a point. 331 touchdown points per site, registered conditions (E60).",
                        ["Landing at", "Site", "Distance", "Own height"] + [band(b) for b in BANDS] + ["Centre only, 0&ndash;3&deg;", "Centre only, 0&ndash;6&deg;"],
                        rows, cls="long", numcols=(2, 3, 4, 5, 6, 7, 8, 9))
    for p in PADS:
        check(nopath[(p, "0-12")] == 0 and nopath[(p, "0-20")] == 0, "in the two wider bands every fixed site has a direct path from both baseline pads")
        check(all(len(base[p]["fixed_sites_with_a_direct_path"][b][h]) > 0 for b in BANDS for h in HEIGHTS),
              "neither baseline pad leaves every fixed site with no direct path, in any band and at any asset height")
        x = base[p]["fixed_sites"]["PSR"]
        check(x["beyond_range_limit"] is True and all(x["critical_height_m"][b] == 0 for b in BANDS),
              "the shadowed-crater site lies beyond the range limit of both baseline pads and its ground is struck from both in every band")
    rows = []
    for p in PADS:
        for b in BANDS:
            rows.append([PADNAME[p], band(b)] + [cnt(len(SITES) - len(base[p]["fixed_sites_with_a_direct_path"][b][h])) for h in HEIGHTS]
                        + [cnt(nopath[(p, b)])])
    T["sitecount"] = tab("sitecount", f"How many of the {words(len(SITES))} fixed sites have no direct path, by the height of the asset standing "
                         "there and, in the last column, at each site's own asset height. Registered conditions (E60).",
                         ["Landing at", "Band"] + [m_(int(h)) for h in HEIGHTS] + ["Own height"], rows, numcols=tuple(range(2, 8)))

    # ============================================================================================ E60: roads and watch points
    rows = []
    for p in PADS:
        rs, sp = base[p]["road_samples"], base[p]["shelter_points"]
        for b in BANDS:
            n2 = rs["no_direct_path"][b]["2"]
            check(n2 == sp[b]["road_samples_with_no_direct_path_2m"], "the two road-sample counts of the file agree")
            rows.append([PADNAME[p], band(b), cnt(rs["samples_within_range_limit"])] + [cnt(rs["no_direct_path"][b][h]) for h in HEIGHTS]
                        + [cnt(sp[b]["of_these_with_radio_link_to_base_mast"]), cnt(sp[b]["within_1000m"]), cnt(sp[b]["within_1000m_with_link"]),
                           m_(sp[b]["nearest_m"]) if sp[b]["nearest_m"] is not None else "none"])
    T["roads"] = tab("roads", "Road samples, one every 100&nbsp;m of the route network, with no direct path under a landing at each baseline pad, "
                     f"by the height of the vehicle or asset; and, of those with no direct path for a vehicle {m_(2)} tall, how many keep a radio "
                     "link to the base mast, how many lie within 1,000&nbsp;m of the pad, and the nearest. 127 touchdown points per sample, "
                     "registered conditions (E60).",
                     ["Landing at", "Band", "Samples in range"] + [m_(int(h)) for h in HEIGHTS] + ["With link (2&nbsp;m)", "Within 1,000&nbsp;m", "Within 1,000&nbsp;m with link", "Nearest"],
                     rows, cls="long", numcols=tuple(range(2, 12)))
    rows = []
    for p in PADS:
        for b in BANDS:
            w = base[p]["watch_points"][b]
            t0, t4 = w["sight_line_to_the_touchdown_point_0m"], w["sight_line_to_a_lander_body_4m"]
            rows.append([PADNAME[p], band(b), cnt(w["cells_within_1000m_outside_the_circle"]), cnt(w["of_these_no_direct_path_2m"]), cnt(w["above_the_launch_cone"]),
                         cnt(t0["watch_points"]), m_(t0["nearest_m"]) if t0["nearest_m"] is not None else "none", cnt(t0["above_the_launch_cone"]),
                         cnt(t0["with_radio_link_to_base_mast"]),
                         cnt(t4["watch_points"]), m_(t4["nearest_m"]) if t4["nearest_m"] is not None else "none", cnt(t4["above_the_launch_cone"]),
                         cnt(t4["with_radio_link_to_base_mast"])])
            check(t0["watch_points"] <= t4["watch_points"] <= w["of_these_no_direct_path_2m"], "a place that sees the touchdown point also sees a lander body above it")
            if b in ("0-6", "0-12", "0-20"):
                check(t4["watch_points"] == 0, "no watch point exists at either baseline pad in the 0-6 degree band or a wider one")
    T["watch"] = tab("watch", f"Watch points: cells of 20&nbsp;m within 1,000&nbsp;m of the pad and outside the landing circle that have no direct "
                     f"path for an observer {m_(2)} tall, how many of them are above the launch cone of every touchdown point, and how many have "
                     f"a straight sight line to the touchdown point or to a lander body {m_(4)} above it, with the nearest, the number above the "
                     "cone and the number that keep a radio link to the base mast. The registered test is the 0&ndash;6&deg; row of each pad. "
                     "Registered conditions, 61 touchdown points (E60).",
                     ["Landing at", "Band", "Cells", "No direct path", "Above cone", "See touchdown point", "Nearest", "Above cone", "With link",
                      "See lander body", "Nearest", "Above cone", "With link"], rows, cls="long", numcols=tuple(range(2, 13)))

    # ============================================================================================ E60: candidate pads
    H = E["tables"]["H17_reads"]
    READ = [("6m_at_every_site, all_sites_evaluated", "An asset of 6&nbsp;m at every site (the registered reading)"),
            ("own_height_per_site, all_sites_evaluated", "Each site's own asset height"),
            ("6m_at_every_site, sites_within_the_range_limit", "6&nbsp;m, sites within the range limit only"),
            ("own_height_per_site, sites_within_the_range_limit", "Own height, sites within the range limit only")]
    check(set(k for k, _ in READ) == set(H["readings"]), "the four readings of 'every fixed asset' in the file are the four of the table")
    rows = []
    for k, w in READ:
        r = H["readings"][k]
        check(r["registered_rule_gives"] == "partly", "by straight line the registered rule of H17 gives 'partly' under every reading")
        rows.append([w] + [f"{cnt(r[b]['candidates_within_1000m'])} / {cnt(r[b]['candidates_any_distance'])}"
                           + (f" ({m_(r[b]['nearest_m'])})" if r[b]["nearest_m"] is not None else "") for b in BANDS])
    T["h17"] = tab("h17", f"Candidate pads under which every fixed site has no direct path, by straight-line distance: within 1,000&nbsp;m of the "
                   f"base / at any distance, of {cnt(H['candidates_within_1000m'])} and {cnt(H['candidates_computed'])} candidates, with the nearest "
                   "such pad in brackets. Four readings of &ldquo;every fixed asset&rdquo;; the registered rule gives &ldquo;partly&rdquo; under "
                   f"each. Registered conditions with the {m_(50)} landing circle (E60).",
                   ["Reading"] + [band(b) for b in BANDS], rows, numcols=(1, 2, 3, 4))
    bd, tall = H["by_distance_6m_all_sites"], H["beside_tall_assets_within_1000m"]
    rows = [[f"Within {m_(int(k))} of the base, asset of 6&nbsp;m", cnt(bd[k]["candidates"])] + [cnt(bd[k][b]) for b in BANDS] for k in ("500", "1000", "2000", "3000")]
    rows += [[f"Within {m_(1000)}, asset of {m_(int(k))} at every site", cnt(bd["1000"]["candidates"])] + [cnt(tall[k][b]) for b in BANDS] for k in ("20", "30")]
    check(tall["30"]["0-3"] == 1 and all(tall["30"][b] == 0 for b in BANDS[1:]) and tall["20"]["0-3"] == 1,
          "the one pad within 1,000 m meets the condition for the 20 m and 30 m assets too, in the narrowest band only")
    T["h17dist"] = tab("h17dist", "The same count by distance from the base in a straight line, and for the two tall assets that the registration "
                       "reports beside the test. Registered conditions (E60).", ["Candidates counted", "Candidates"] + [band(b) for b in BANDS], rows,
                       numcols=(1, 2, 3, 4, 5))
    S = E["candidates_area_share_summary"]
    rows = []
    for b in BANDS:
        for a in ("2", "6", "30"):
            for rr in ("1000", "3000"):
                q = S[b][f"asset {a} m, within {rr} m"]
                rows.append([band(b), m_(int(a)), m_(int(rr)), share(q["min"]), share(q["median"]), share(q["max"])])
    T["candshare"] = tab("candshare", f"The ground around the {cnt(H['candidates_computed'])} candidate pads: smallest, median and largest share of "
                         "ground with no direct path, by band, asset height and distance from the pad. 19 touchdown points per candidate, so the "
                         "shares are a little larger than a map of 61 points would give (E60). Lofted grains, secondary ejecta and returning fast "
                         "dust are not modelled.", ["Band", "Asset", "Within", "Smallest", "Median", "Largest"], rows, cls="long", numcols=(1, 2, 3, 4, 5))

    # ============================================================================================ E61: siting by route
    zc = {r[0]: r[6] for r in E["candidates"]["rows"]}
    check(E["candidates"]["columns"][6] == "z_m" and E["candidates"]["columns"][0] == "id", "the candidate rows of E60 carry the id first and the height last")
    cr = {r["id"]: r for r in D["candidates"]["rows"]}
    zbase = fs["BASE"]["z_m"]
    RD = [("6 m at every site", "An asset of 6&nbsp;m at every site (the registered reading)"), ("own height at every site", "Each site's own asset height"),
          ("6 m at every site within the range limit", "6&nbsp;m, sites within the range limit only")]
    check(set(k for k, _ in RD) == set(D["counts"]), "the three readings by route in the file are the three of the table")
    rbands = list(D["counts"]["6 m at every site"]["0-3"]["by_route_band"])
    rows = []
    for k, w in RD:
        check(D["hypotheses"]["H17"]["registered_rule_gives"][k] == "partly", "by route the registered rule of H17 gives 'partly' under every reading")
        for b in BANDS:
            q = D["counts"][k][b]
            check(sum(q["by_route_band"].values()) == q["candidates"], "the route bands add up to the candidates that meet the condition")
            rows.append([w, band(b)] + [cnt(q["by_route_band"][x]) for x in rbands] + [cnt(q["candidates"]), cnt(len(q["within_1000m_route_under_every_lighting"]))])
    T["routeband"] = tab("routeband", "Candidate pads under which every fixed site has no direct path, by route distance to the base (the mean over "
                         "the engine's five lighting cases), for three readings and four bands; the last column counts the pads within 1,000&nbsp;m "
                         "by route under every lighting case. Deterministic (E61, on the map of E60).",
                         ["Reading", "Band"] + [esc(x).replace(" m", "&nbsp;m") for x in rbands] + ["All", "Within 1,000&nbsp;m, every lighting"], rows,
                         cls="long", numcols=tuple(range(2, 10)))
    rows = []
    for b in BANDS:
        for x in D["counts"]["6 m at every site"][b]["nearest"]:
            c = cr[x["id"]]
            rows.append([band(b), x["id"], m_(x["route_m"]), f"{num(c['route_min_m'])} to {m_(c['route_max_m'])}", m_(x["straight_m"]),
                         deg(c["slope_deg"], 1), m_(zbase - zc[x["id"]])])
            check(zbase > zc[x["id"]], "every listed qualifying pad stands below the base")
    T["nearest"] = tab("nearest", "The five nearest candidate pads by route that leave every fixed site with no direct path for an asset of 6&nbsp;m, "
                       "per band (no pad qualifies in the 0&ndash;20&deg; band): route distance as the mean and the range over the five lighting "
                       "cases, straight-line distance, the slope of the pad's ground and how far the pad stands below the base. The identifier "
                       "gives the grid post in hundreds of metres east and north of the base (E61, E60).",
                       ["Band", "Pad", "Route", "Route, range", "Straight line", "Slope", "Below the base"], rows, cls="long", numcols=(2, 3, 4, 5, 6))
    F = D["pareto_front_route_against_exposure_index_6m"]
    rows = []
    for b in BANDS:
        prev = None
        for x in F[b]:
            rows.append([band(b), x["id"], m_(x["route_m"]), m_(x["straight_m"]), num(x["exposure_index"], 4) if x["exposure_index"] else "0"])
            if prev is not None:
                check(x["route_m"] >= prev["route_m"] and x["exposure_index"] <= prev["exposure_index"], "along a trade-off front the route grows and the index falls")
            prev = x
    T["front"] = tab("front", "The trade-off between route distance and the exposure index: for each band, the candidate pads that no other "
                     "candidate beats on both the route distance to the base and the largest exposure index among the fixed sites (asset of 6&nbsp;m). "
                     "The exposure index is the share of a grid of sampled paths that reach the asset; it is a count over a grid, not a probability, "
                     "and a zero does not by itself mean that no path exists. This table was a registered outcome of E61.",
                     ["Band", "Pad", "Route", "Straight line", "Largest exposure index"], rows, cls="long", numcols=(2, 3, 4))
    put("P4-FRONT-N", cnt(sum(len(F[b]) for b in BANDS)), "E61 pareto_front_route_against_exposure_index_6m", "points on the four trade-off fronts")
    U = D["pads_used_up"]
    rows = [[cnt(k)] + [m_(U["by_band"][b][i]) if U["by_band"][b][i] is not None else "too few pads" for b in BANDS] + [m_(U["any_candidate"][i])]
            for i, k in enumerate(U["k"])]
    T["usedup"] = tab("usedup", "Pads used up: the route distance of the pad that the k-th lander left in place would need, taking the nearest "
                      "free candidate that leaves every fixed site with no direct path (asset of 6&nbsp;m), per band, and in the last column the "
                      f"nearest free candidate of any kind. In the scenarios {cnt(U['landers']['MB-1']['stay'])}, {cnt(U['landers']['MB-2']['stay'])} and "
                      f"{cnt(U['landers']['MB-3']['stay'])} landers stay in the three years, {cnt(sum(x['stay'] for x in U['landers'].values()))} in all. Reported, not tested (E61).",
                      ["Landers that stay, k"] + [band(b) for b in BANDS] + ["Any candidate"], rows, numcols=(0, 1, 2, 3, 4, 5))

    # ============================================================================================ E61: pad distance in the engine
    ED = D["engine_description"]
    check(ED["complete"] and ED["pack"] == "MB-2" and ED["seeds"] == 30, "the engine description is complete: MB-2, 30 seeds")
    rows, rows2 = [], []
    for c in ED["cells"]:
        k = c["pads_km"]
        rows.append([f"{k}{NB}km", f"{num(c['route_to_base_m'][0])} and {m_(c['route_to_base_m'][1])}", ci(c["urgent_delay_cens_h"]),
                     f"{pc(c['urgent_within24']['mean'], 0)}", num(c["urgent_items"]["mean"], 1), ci(c["km_total"]), num(c["km_empty"]["mean"], 1),
                     num(c["energy_kwh"]["mean"], 1), num(c["delivered_kg"]["mean"]), num(c["lost_kg"]["mean"]), cnt(ED["same_demand"]["seeds_with_a_failed_landing"][k])])
        if k != "1":
            a, q = c["minus_1km_pads"], c["minus_1km_pads_seeds_without_a_failed_landing_in_either"]
            u, u2 = a["urgent_delay_cens_h"], q["urgent_delay_cens_h"]
            rows2.append([f"{k}{NB}km", dci(u, 2), f"{pc(u['ratio'], 0, True)}{NB}[{pc(u['ratio_lo'], 0, True)},{NB}{pc(u['ratio_hi'], 0, True)}]", cnt(u2["n"]),
                          f"{pc(u2['ratio'], 0, True)}{NB}[{pc(u2['ratio_lo'], 0, True)},{NB}{pc(u2['ratio_hi'], 0, True)}]", dci(a["km_total"]), dci(a["energy_kwh"])])
            if float(k) > 1:
                check(u["lo"] > 0 and u2["lo"] > 0, "pads farther than 1 km give a longer delay of urgent cargo, interval above zero, on all seeds and on the seeds without a failed landing")
            else:
                check(u["hi"] < 0, "pads at 0.5 km give a shorter delay of urgent cargo than pads at 1 km, interval below zero")
    ec = sorted(ED["cells"], key=lambda c: float(c["pads_km"]))
    check(all(a["km_total"]["mean"] < b_["km_total"]["mean"] and a["energy_kwh"]["mean"] < b_["energy_kwh"]["mean"] for a, b_ in zip(ec, ec[1:])),
          "kilometres driven and energy used grow with the pad distance over the five pad sets")
    T["engine"] = tab("engine", "Pad distance in the logistics simulation, a description and not a test: the second-phase scenario under the "
                      f"marketplace dispatch rule with pads at five distances from the base, means over {cnt(ED['seeds'])} seeds with 95&#8239;% "
                      "bootstrap intervals for the delay of urgent cargo and the kilometres driven. The last column counts the seeds in which a "
                      "landing failed. Simulated (E61).",
                      ["Pads at", "Routes to the base", "Delay of urgent cargo (h)", "Urgent within 24&nbsp;h", "Urgent items", "Driven (km)",
                       "Driven empty (km)", "Energy (kWh)", "Delivered (kg)", "Lost (kg)", "Seeds with a failed landing"], rows, cls="long",
                      numcols=tuple(range(2, 11)))
    T["enginediff"] = tab("enginediff", "The same runs against the pads at 1&nbsp;km, paired by seed, with 95&#8239;% intervals: the difference in "
                          "the mean delay of urgent cargo in hours and as a share, the share again on the seeds without a failed landing in "
                          "either run, and the differences in kilometres driven and in energy. A description, not a test of the expectation "
                          "that closer pads pay, whose condition failed. Simulated (E61).",
                          ["Pads at", "Delay, difference (h)", "Delay, relative", "Seeds without a failed landing", "Delay, relative, those seeds",
                           "Driven, difference (km)", "Energy, difference (kWh)"], rows2, numcols=(1, 2, 3, 4, 5, 6))

    # ============================================================================================ E61: berm heights
    Bm = D["berm"]
    SCAN = [("1:PAD_A;circle=0", "Pad A", "centre"), ("1:PAD_A;circle=50", "Pad A", m_(50)), ("1:PAD_A;circle=100", "Pad A", m_(100)),
            ("1:PAD_B;circle=0", "Pad B", "centre"), ("1:PAD_B;circle=50", "Pad B", m_(50)), ("1:PAD_B;circle=100", "Pad B", m_(100)),
            ("0.5:PAD_A;circle=50", "Pad A of the 0.5&nbsp;km set", m_(50)), ("0.5:PAD_B;circle=50", "Pad B of the 0.5&nbsp;km set", m_(50)),
            ("C+03-08;circle=50", "Candidate C+03-08", m_(50))]
    check(set(k for k, _, _ in SCAN) == set(Bm["scans"]), "every berm scan of the file is in the table")
    check(D["checks"]["berm_scans_monotone"] is True, "in every berm scan a higher berm never brings a direct path back")
    rows = []
    for k, w, c in SCAN:
        s = Bm["scans"][k]
        own = [s["need"][b]["every_site_own_height_berm_m"] for b in BANDS]
        six = [s["need"][b]["every_site_6m_berm_m"] for b in BANDS]
        check(all(a <= b_ + 1e-9 for a, b_ in zip(own, own[1:])), "a wider band never needs a lower berm")
        nb = s["with_nasa_berms"]
        rows.append([w, c] + [m_(x, 2) if x else "none" for x in own] + [m_(six[1], 2) if six[1] else "none",
                    cnt(len(nb["2.5"]["0-6"]["sites_with_a_direct_path_own_height"])), cnt(len(nb["6.1"]["0-6"]["sites_with_a_direct_path_own_height"]))])
    T["berm"] = tab("berm", "Berm heights, a description with a geometry of our own: the height of a ring wall, its inner face "
                    f"{m_(Bm['geometry']['inner_face_beyond_landing_circle_m'])} outside the landing circle and {m_(Bm['geometry']['thickness_m'])} thick, "
                    "from which every fixed site has no direct path at its own asset height, per band, for three landing circles; the same for "
                    "an asset of 6&nbsp;m at every site in the 0&ndash;6&deg; band; and the number of sites that still have a direct path in that band "
                    "behind berms of NASA's two heights [11]. &ldquo;None&rdquo; means that the terrain suffices. Heights are scanned in steps of "
                    "0.25&nbsp;m up to 20&nbsp;m and of 1&nbsp;m above. Deterministic scans on the 5&nbsp;m terrain (E61).",
                    ["Pad", "Landing circle"] + [band(b) for b in BANDS] + ["6&nbsp;m asset, 0&ndash;6&deg;", "Sites with a path behind 2.5&nbsp;m", "behind 6.1&nbsp;m"],
                    rows, cls="long", numcols=tuple(range(2, 9)))
    rows = []
    for p in PADS:
        s = Bm["scans"][f"1:{p};circle=50"]
        for site in SITES:
            rows.append([PADNAME[p], SITENAME[site], m_(s["need"]["0-3"][site]["own_height_m"])]
                        + [m_(s["need"][b][site]["berm_m_own_height"], 2) if s["need"][b][site]["berm_m_own_height"] else "none" for b in BANDS])
    ridge, outlying = ("BASE", "DEPOT", "POWER", "CONSTR"), ("ISRU", "PSR")
    for b in BANDS:
        na, nb_ = Bm["scans"]["1:PAD_A;circle=50"]["need"][b], Bm["scans"]["1:PAD_B;circle=50"]["need"][b]
        check(max(na[x]["berm_m_own_height"] for x in ridge) > max(na[x]["berm_m_own_height"] for x in SITES if x not in ridge),
              "at pad A a site on the ridge sets the height of the wall, in every band")
        check(max(nb_[x]["berm_m_own_height"] for x in outlying) > max(nb_[x]["berm_m_own_height"] for x in SITES if x not in outlying),
              "at pad B one of the two outlying sites sets the height of the wall, in every band")
    T["bermsite"] = tab("bermsite", "The berm that each single site needs, at its own asset height, for the registered landing circle. A site's "
                        "height is the lowest from which its asset has no direct path; the wall for the whole base is the largest of them. "
                        "A description (E61).", ["Landing at", "Site", "Own height"] + [band(b) for b in BANDS], rows, cls="long", numcols=(2, 3, 4, 5, 6))
    fr = Bm["flat_ground_rule"]
    par = {p["name"]: p["value"] for p in E["parameters"]}
    f_face, eps, erod, stn = Bm["geometry"]["inner_face_beyond_landing_circle_m"], par["terrain error"], par["eroded radius"], E["design"]["numerical"]["stations_m"]
    tn = {b: math.tan(math.radians(float(b.split("-")[1]))) for b in BANDS}
    for b in BANDS:
        for k in ("50", "100"):
            check(abs(fr["wall_m"][k][b] - ((2 * float(k) + f_face) * tn[b] + eps)) < 0.006, "the file's flat-ground wall for a landing circle is equation (13)")
        check(abs(fr["wall_m"]["0"][b] - (stn * tn[b] + eps)) < 0.006, "the file's flat-ground wall for a landing at the centre is one station times tan(band) plus the terrain error")
        for k in ("2.5", "3.3", "6.1"):
            check(abs(fr["largest_landing_circle_radius_m"][k][b] - max(0.0, ((float(k) - eps) / tn[b] - f_face) / 2)) < 0.06, "the file's largest landing circle is equation (13) read the other way")

    def circle(h, b, e):
        """The landing circle (radius) that a wall of height h serves in band b on flat ground, with e taken off the distance."""
        return max(0.0, ((h - eps) / tn[b] - f_face + e) / 2)

    def circ(x):
        return m_(x, 1) if x > 0 else "none"
    rows = [[f"Equation&nbsp;[[eq:berm]]: wall needed for a landing circle of {m_(int(k))}"] + [m_(fr["wall_m"][k][b], 2) for b in BANDS] for k in ("50", "100")]
    rows += [["Equation&nbsp;[[eq:berm]]: wall needed for a landing at the pad centre"] + [m_(f_face * tn[b] + eps, 2) for b in BANDS]]
    rows += [[f"The routine's rule for a landing at the pad centre: one station of {m_(stn)}"] + [m_(fr["wall_m"]["0"][b], 2) for b in BANDS]]
    rows += [[f"Equation&nbsp;[[eq:berm]] read the other way: largest landing circle (radius) that a wall of {m_(float(k), 1)} serves"]
             + [circ(fr["largest_landing_circle_radius_m"][k][b]) for b in BANDS] for k in ("2.5", "3.3", "6.1")]
    rows += [[f"The same with the eroded radius of {m_(erod)} taken off the distance, wall of {m_(float(k), 1)}"] + [circ(circle(float(k), b, erod)) for b in BANDS] for k in ("2.5", "3.3", "6.1")]
    T["bermflat"] = tab("bermflat", "The flat-ground rule for a berm, for comparison with the scans, with the rule that each row uses. Equation&nbsp;[[eq:berm]] "
                        f"puts the wall {m_(f_face)} beyond the landing circle and measures from the far rim of the circle; it is an upper value, because a path "
                        f"starts on the eroded rim, {m_(erod)} nearer. For a landing at the pad centre the map routine meets the wall at its first station, "
                        "which gives the lower fourth row; that row and the third are two rules for one case, and the centre scan at pad B in [[tab:berm]] "
                        "is the fourth row rounded up to the step of the scan. Read the other way, the equation gives the landing circle that a wall of a given height serves; &ldquo;none&rdquo; means that "
                        "the rule asks a higher wall even for a landing at the centre. 3.3&nbsp;m is NASA's 2.5&nbsp;m berm seen from the floor of its "
                        "0.8&nbsp;m pit, our reading. Arithmetic on the registered constants (E61 and the constants of E60).",
                        ["Flat ground"] + [band(b) for b in BANDS], rows, numcols=(1, 2, 3, 4))
    cb = Bm["scans"]["1:PAD_B;circle=0"]["need"]
    check(all(abs(cb[b]["every_site_own_height_berm_m"] - math.ceil(fr["wall_m"]["0"][b] / 0.25 - 1e-9) * 0.25) < 1e-9 for b in BANDS),
          "the centre scan at pad B is the one-station rule rounded up to the 0.25 m step of the scan, in every band")
    put("P4-BERM-RADIUS-25-6-E", m_(circle(2.5, "0-6", erod), 1), "arithmetic on E60 and E61 constants", "landing circle that a 2.5 m wall serves at 0-6 degrees with the eroded radius taken off")
    put("P4-BERM-RADIUS-61-6-E", m_(circle(6.1, "0-6", erod), 1), "arithmetic on E60 and E61 constants", "the same for a 6.1 m wall")
    check(circle(2.5, "0-6", erod) > fr["largest_landing_circle_radius_m"]["2.5"]["0-6"] and circle(6.1, "0-6", erod) > fr["largest_landing_circle_radius_m"]["6.1"]["0-6"],
          "taking the eroded radius off the distance gives a larger landing circle than equation (13)")

    # ============================================================================================ E62: closures
    cells = {c["key"]: c for c in C["cells"]}
    rc = C["direct_path_steps_sites_by_E60"]
    c2 = {c["key"]: c for c in rc["cells"]}
    check(len(cells) == 48 and set(cells) == set(c2), "the closures file has 48 cells, each with its second count")
    check(sum(1 for c in C["cells"] if c["registered"]) == 36 and all(c["n"] == 30 for c in C["cells"]), "36 registered cells and 12 described ones, 30 seeds each")
    put("P4-CLO-N-CELLS", cnt(len(cells)), "E62 cells", "cells of the closure experiment")
    put("P4-CLO-N-REG-CELLS", cnt(36), "E62 cells", "registered cells (checked against the file)")
    put("P4-CLO-N-DESC-CELLS", cnt(12), "E62 cells", "described cells (checked against the file)")
    put("P4-CLO-N-RUNS", cnt(sum(c["n"] for c in C["cells"])), "E62 cells", "runs of the closure experiment (cells times seeds)")

    def rule(c):
        if c["rule"] == "radius":
            return f"Circle of {m_(c['radius_m'])}" + ("" if c["ascents"] else ", no lift-off windows (description)")
        w = f"Terrain rule, {band(c['band'])}"
        if c["limit_m"]:
            w += f", cut at {m_(c['limit_m'])} (description)"
        elif not c["registered"]:
            w += " (description)"
        return w

    def order(c):
        return (c["pack"], c["window_mult"], 0 if c["registered"] else 1, 0 if c["rule"] == "radius" else 1, c["radius_m"] or 0, c["band"] or "", c["limit_m"] or 0)

    rows = []
    for c in sorted(C["cells"], key=order):
        s2 = c2[c["key"]]
        check(abs(s2["registered_count_mean"] - c["direct_path_steps"]["mean"]) < 1e-9 and s2["steps"]["mean"] >= c["direct_path_steps"]["mean"] - 1e-9,
              "the second count of a cell is never below its registered count")
        rows.append([PACK[c["pack"]], rule(c), num(c["closing_h"], 3).rstrip("0").rstrip("."), num(c["windows"]["mean"], 1), num(c["road_km_h_closed"]["mean"]),
                     ci(c["urgent_delay_cens_h"]), num(c["direct_path_steps"]["mean"], 1), num(s2["steps"]["mean"], 1), num(c["sheltering_vehicle_h"]["mean"], 1),
                     num(c["km_total"]["mean"]), num(c["delivered_kg"]["mean"]), f"{cnt(c['seeds_with_a_direct_path_step'])}"])
    T["cells"] = tab("cells", f"Every cell of the closure experiment: {cnt(len(cells))} cells of {cnt(30)} seeds, means per run. The window is "
                     "the closing time before and after each landing and lift-off; road closed is in road kilometre-hours; the delay of urgent "
                     "cargo carries its 95&#8239;% bootstrap interval. Vehicle-steps with a direct path are given by the registered count, which is "
                     "a lower bound for a terrain rule, and by the second count, in which every fixed site is judged by the map's own state. The "
                     "last column is the number of seeds with at least one such step by the registered count. Cells marked as descriptions decide "
                     "no hypothesis. Simulated (E62).",
                     ["Scenario", "Rule", "Window (h)", "Windows", "Road closed (km&nbsp;h)", "Delay of urgent cargo (h)", "Steps, registered", "Steps, second count",
                      "Sheltering (vehicle-h)", "Driven (km)", "Delivered (kg)", "Seeds with a step"], rows, cls="wide", numcols=tuple(range(2, 12)))
    # the registered pairs
    p2 = {(p["pack"], p["window_mult"], p.get("radius_m"), p["what"]): p for p in rc["pairs"]}
    rows, n_more, n_fewer, n_fewer2, n_eq, n_eq_by_pack = [], 0, 0, 0, 0, {}
    check(len(C["pairs"]) == 27, "27 registered pairs of the terrain rule against a circle")
    for p in sorted(C["pairs"], key=lambda p: (p["pack"], p["window_mult"], p["radius_m"])):
        q = p2[(p["pack"], p["window_mult"], p["radius_m"], p["what"])]["direct_path_steps_sites_by_E60"]
        u, rd, st = p["urgent_delay_cens_h"], p["road_km_h_closed"], p["direct_path_steps"]
        equal = u["ratio_lo90"] > -0.05 and u["ratio_hi90"] < 0.05
        n_more += int(rd["lo"] > 0)
        n_fewer += int(st["hi"] < 0)
        n_fewer2 += int(q["hi"] < 0)
        if p["radius_m"] == 1000:
            n_eq += int(equal)
            n_eq_by_pack[p["pack"]] = n_eq_by_pack.get(p["pack"], 0) + int(equal)
        rows.append([PACK[p["pack"]], "&times;" + num(p["window_mult"], 1).rstrip("0").rstrip("."), m_(p["radius_m"]), dci(u, 2),
                     f"{pc(u['ratio'], 1, True)}{NB}[{pc(u['ratio_lo90'], 1, True)},{NB}{pc(u['ratio_hi90'], 1, True)}]", "yes" if equal else "no",
                     dci(rd, 0), dci(st, 0), dci(q, 0), dci(p["sheltering_vehicle_h"]), cnt(p["seeds_with_the_same_landings"])])
    T["pairs"] = tab("pairs", "The 27 registered pairs: the terrain rule in the 0&ndash;6&deg; band minus the circle named, paired by seed, in "
                     "each scenario and at each multiple of the baseline window. Differences carry 95&#8239;% bootstrap intervals; the relative "
                     "difference in delay carries the 90&#8239;% interval that the equivalence test reads against 5&#8239;%, and the next column "
                     "says whether that interval lies inside the margin. The registered test is the first-phase row at &times;1 against 1,000&nbsp;m; "
                     "the text reads it from the file's block for the hypothesis, whose intervals are a second bootstrap draw on the same runs, "
                     "so an interval of this table can differ from the text in its last digit. Simulated (E62).",
                     ["Scenario", "Window", "Circle", "Delay (h)", "Delay, relative, 90&#8239;%", "Within 5&#8239;%", "Road closed (km&nbsp;h)", "Steps, registered",
                      "Steps, second count", "Sheltering (vehicle-h)", "Seeds with the same landings"], rows, cls="wide", numcols=tuple(range(3, 11)))
    ha, pa = C["hypotheses"]["H19"]["a"], [p for p in C["pairs"] if p["pack"] == "MB-1" and p["window_mult"] == 1.0 and p["radius_m"] == 1000][0]["urgent_delay_cens_h"]
    check(abs(ha["diff_h"] - pa["diff"]) < 1e-9 and 0 < abs(ha["ci95_h"][1] - pa["hi"]) < 0.01 and abs(ha["ratio_ci90"][1] - pa["ratio_hi90"]) < 0.001,
          "the hypothesis block and the table of pairs hold the same difference with two bootstrap draws that agree to the last digit printed or the one before")
    put("P4-CLO-N-PAIRS", cnt(len(C["pairs"])), "E62 pairs", "registered pairs")
    put("P4-CLO-PAIRS-MORE-ROAD-1K", cnt(sum(1 for p in C["pairs"] if p["radius_m"] in (200, 1000) and p["road_km_h_closed"]["lo"] > 0)), "E62 pairs",
        "pairs against the 200 m and 1,000 m circles in which the terrain rule closes more road, interval above zero")
    check(V["P4-CLO-PAIRS-MORE-ROAD-1K"] == "18", "against the 200 m and the 1,000 m circle the terrain rule closes more road in all 18 pairs")
    r2k = [p["road_km_h_closed"] for p in C["pairs"] if p["radius_m"] == 2000]
    put("P4-CLO-PAIRS-MORE-ROAD-2K", cnt(sum(1 for x in r2k if x["lo"] > 0)), "E62 pairs", "pairs against the 2,000 m circle in which the terrain rule closes more road, interval above zero")
    put("P4-CLO-PAIRS-FEWER-STEPS", cnt(n_fewer), "E62 pairs", "pairs in which the terrain rule has fewer steps by the registered count, interval below zero")
    put("P4-CLO-PAIRS-FEWER-STEPS-2", cnt(n_fewer2), "E62 direct_path_steps_sites_by_E60.pairs", "the same by the second count")
    check(n_fewer == 27 and n_fewer2 == 27, "in all 27 registered pairs the terrain rule has fewer vehicle-steps with a direct path, by either count")
    put("P4-CLO-PAIRS-EQUAL-1K", words(n_eq), "E62 pairs", "of the nine pairs against the 1,000 m circle, those with the delay equal within 5 %")
    check(n_eq == 2 and n_eq_by_pack["MB-1"] == 2, "two of the nine pairs against the 1,000 m circle show equal delay, both in the first-phase scenario")
    check(V["P4-CLO-PAIRS-MORE-ROAD-2K"] == "9", "against the 2,000 m circle the terrain rule closes more road in all nine pairs")
    check(all(c["seeds_with_a_direct_path_step"] == 30 for c in C["cells"]), "in every cell every seed has a vehicle-step with a direct path")
    pr = {(p["pack"], p["window_mult"]): p["urgent_delay_cens_h"] for p in C["pairs"] if p["radius_m"] == 1000}
    eq = lambda u: u["ratio_lo90"] > -0.05 and u["ratio_hi90"] < 0.05          # noqa: E731
    check(eq(pr[("MB-1", 1.0)]) and eq(pr[("MB-1", 2.0)]) and not eq(pr[("MB-1", 0.5)]) and pr[("MB-1", 0.5)]["lo"] < 0 < pr[("MB-1", 0.5)]["hi"],
          "in the first-phase scenario the delay is equal within 5 % at the baseline window and at twice it; at half the window it is neither shown equal nor shown different")
    check(all(pr[("MB-2", m)]["lo"] > 0 and not eq(pr[("MB-2", m)]) for m in (0.5, 1.0, 2.0)),
          "in the second-phase scenario the delay is higher under the terrain rule at all three window lengths, interval above zero")
    check(all(pr[("MB-3", m)]["lo"] < 0 < pr[("MB-3", m)]["hi"] and not eq(pr[("MB-3", m)]) for m in (0.5, 1.0, 2.0)),
          "in the third-phase scenario the delay is neither shown equal nor shown different at any window length")
    put("P4-CLO-P2-REL-LO", pc(min(pr[("MB-2", m)]["ratio"] for m in (0.5, 1.0, 2.0)), 0), "E62 pairs", "second-phase scenario: the smallest relative difference in delay over the three windows")
    put("P4-CLO-P2-REL-HI", pc(max(pr[("MB-2", m)]["ratio"] for m in (0.5, 1.0, 2.0)), 0), "E62 pairs", "second-phase scenario: the largest relative difference in delay over the three windows")
    u3 = pr[("MB-3", 1.0)]
    put("P4-CLO-P3-REL", f"{pc(u3['ratio'], 1, True)}{NB}[{pc(u3['ratio_lo'], 1, True)},{NB}{pc(u3['ratio_hi'], 1, True)}]", "E62 pairs",
        "third-phase scenario at the baseline window: relative difference in delay, terrain rule minus the 1,000 m circle, 95 % interval")
    uh = pr[("MB-1", 0.5)]
    put("P4-CLO-P1-HALF-REL90", f"{pc(uh['ratio'], 1, True)}{NB}[{pc(uh['ratio_lo90'], 1, True)},{NB}{pc(uh['ratio_hi90'], 1, True)}]", "E62 pairs",
        "first-phase scenario at half the window: relative difference in delay with its 90 % interval")
    # the descriptions
    rows = []
    for p in C["descriptions_not_tests"]:
        rows.append([PACK[p["pack"]], esc(p["what"]).replace("0-3", "0&ndash;3").replace("0-6", "0&ndash;6").replace("0-12", "0&ndash;12").replace(" m ", "&nbsp;m "),
                     dci(p["urgent_delay_cens_h"], 2)] + [dci(p[k], nd) if k in p else "not recorded" for k, nd in
                                                           (("road_km_h_closed", 0), ("direct_path_steps", 0), ("sheltering_vehicle_h", 1), ("km_total", 0))])
    check(len(rows) == 18, "18 described pairs, six per scenario")
    T["descr"] = tab("descr", "The described pairs, six per scenario, at the baseline window: differences paired by seed with 95&#8239;% intervals. "
                     "None is a test. The comparison with no closures at all uses the marketplace cell of our companion experiment E63 as the second "
                     "run; the steps are the registered count. Simulated (E62).",
                     ["Scenario", "What is compared, as the file names it", "Delay (h)", "Road closed (km&nbsp;h)", "Steps, registered", "Sheltering (vehicle-h)", "Driven (km)"],
                     rows, cls="wide", numcols=(2, 3, 4, 5, 6))
    # what the steps are, at the baseline window
    rows = []
    for c in sorted([c for c in C["cells"] if c["window_mult"] == 1.0], key=order):
        s2 = c2[c["key"]]
        kinds = [c[f"direct_path_steps_{k}"]["mean"] for k in ("driving", "stood_free", "stood_held", "stood_in_the_dark", "stood_at_work")]
        check(abs(sum(kinds) - c["direct_path_steps"]["mean"]) < 0.01, "the kinds of step add up to the registered count")
        if c["rule"] == "terrain":
            check(kinds[0] < 1.0, "under a terrain rule almost no step is a drive")
        rows.append([PACK[c["pack"]], rule(c)] + [num(x, 1) for x in kinds] + [num(c["direct_path_steps"]["mean"], 1), num(s2["added"]["mean"], 1),
                    num(s2["added_at_the_shelter"]["mean"], 1), num(s2["steps"]["mean"], 1), num(c["direct_path_steps_at_the_pad_itself"]["mean"], 1),
                    num(c["direct_path_vehicle_h"]["mean"], 1)])
    T["steps"] = tab("steps", "What the vehicle-steps with a direct path are, at the baseline window, in all three scenarios: the registered count by "
                     "what the vehicle was doing, the steps that the second count adds and how many of those are vehicles standing at the site to "
                     "which the rule itself sends them, the second count, the steps at the pad of the window itself, and the registered count in "
                     "vehicle-hours. The sorting by what the vehicle was doing is a description: the registered counters are the count, the vehicle-hours "
                     "and the count at the instant. Means per run over 30 seeds. Simulated (E62).",
                     ["Scenario", "Rule", "Driving", "Standing free", "Held by the engine", "In the dark", "At work", "Registered count", "Added by the second count",
                      "of these at the rule's own site", "Second count", "At the pad itself", "Vehicle-hours"], rows, cls="wide", numcols=tuple(range(2, 13)))
    pl = C["places"]
    rows = []
    for p in PADS:
        x = pl["per_pad"][p]
        rows.append([PADNAME[p]] + [unit(x["road_km_closed_terrain"][b], "km", 1) for b in BANDS] + [unit(x["road_km_closed_radius"][k], "km", 1) for k in ("200", "1000", "2000")]
                    + [cnt(len(x["sites_with_a_direct_path_2m"]["0-6"])), SITENAME.get(x["shelter_0_6"], x["shelter_0_6"]) + f", {m_(x['shelter_straight_m'])}"])
        for k in ("200", "1000"):
            check(x["road_km_closed_terrain"]["0-6"] > x["road_km_closed_radius"][k], "the terrain rule closes more road than the 200 m and the 1,000 m circle, at both pads")
    check(pl["check_against_E60"]["different"] == [], "the places file of the closure rule agrees with E60 at every fixed site within the range limit")
    T["places"] = tab("places", f"What each rule closes, before any run: of {unit(pl['road_km'], 'km', 1)} of road in {cnt(pl['road_samples'])} samples, the "
                      "length closed in a window of each pad under the terrain rule, per band, and inside each circle; the number of sites and "
                      "pads, of nine, that are closed under the terrain rule in the 0&ndash;6&deg; band; and the site to which the rule sends idle "
                      "vehicles, with its distance from the pad. From the places file of E62, computed with the routine of E60.",
                      ["Window of"] + [f"Terrain rule, {band(b)}" for b in BANDS] + ["Circle, 200&nbsp;m", "Circle, 1,000&nbsp;m", "Circle, 2,000&nbsp;m",
                                                                                       "Sites and pads closed, 0&ndash;6&deg;", "Where idle vehicles are sent"],
                      rows, numcols=tuple(range(1, 9)))

    # ============================================================================================ the checks
    K = E["checks"]
    rays = K["wall"]["rays"]
    rows, n_cmp, n_fill = [], 0, 0
    for r in rays:
        w = f"{m_(r['wall_height_m'])} at {m_(r['wall_distance_m'])}"
        if r.get("equation_5_m") is None:
            n_fill += 1
            check(r["all_behind_without_direct_path"] is True, "behind a wall that fills the band nothing has a direct path")
            rows.append([w, band(r["band"]), m_(r["asset_m"]), "the wall fills the band", "nothing behind it has a direct path", "", "", ""])
        else:
            n_cmp += 1
            check(r["within_one_cell"] and r["envelope_edge_m"] <= r["equation_5_m"] + 1e-6, "on a single ray the computed edge is within one cell of the closed form and never beyond it")
            rows.append([w, band(r["band"]), m_(r["asset_m"]), m_(r["equation_5_m"], 1), m_(r["envelope_edge_m"]), m_(r["difference_m"], 2),
                         num(r["difference_cells_20m"], 2), unit(r["bounding_speed_m_s"], "m/s", 1)])
    n_station = sum(1 for r in rays if r.get("within_one_station") is True)
    put("P4-WALL-N-STATION", cnt(n_station), "E60 checks.wall.rays", "wall cases in which the computed edge is within one 5 m station of the closed form")
    put("P4-WALL-N-CMP", cnt(n_cmp), "E60 checks.wall.rays", "wall cases compared with the closed form")
    put("P4-WALL-N-FILL", cnt(n_fill), "E60 checks.wall.rays", "wall cases in which the wall fills the band")
    put("P4-WALL-WORST", m_(K["wall"]["rays_largest_difference_m"], 2), "E60 checks.wall.rays_largest_difference_m", "the largest difference between the computed edge and the closed form")
    check(K["wall"]["rays_pass_one_cell"] is True and K["wall"]["rays_pass_one_station"] is False and n_station < n_cmp,
          "all wall cases are within one 20 m cell; not all are within one 5 m station")
    check(all(r["equation_5_m"] > 2000 for r in rays if r.get("within_one_station") is False),
          "the wall cases that differ by more than one station have regions several kilometres long")
    check(all(0 <= r["first_struck_station_m"] - r["plane_form_times_curvature_m"] <= 5.0 for r in K["wall"]["one_speed"]["rows"]),
          "at one speed the first station struck is the first at or beyond the per-speed form")
    T["wallrays"] = tab("wallrays", "The wall check on single rays: three walls on a plane, every band and three asset heights. The far edge of "
                        "the region behind the wall where the asset has no direct path, by equation&nbsp;[[eq:edge]] and as the map routine computes "
                        "it along one ray with stations every 5&nbsp;m, their difference in metres and in cells of 20&nbsp;m, and the speed of the "
                        "bounding path. The registered tolerance is one grid cell. Deterministic (E60).",
                        ["Wall", "Band", "Asset", "Closed form", "Computed", "Difference", "In cells", "Bounding speed"], rows, cls="long", numcols=(2, 3, 4, 5, 6, 7))
    wm = K["wall"]["map"]
    rows = []
    for r in wm["rows"]:
        if "difference_m" in r:
            rows.append([band(r["band"]), m_(r["asset_m"]), m_(r["equation_5_m"], 1), m_(r["map_edge_m"]), m_(r["difference_m"], 1), num(r["difference_cells_20m"], 2),
                         "yes" if r["within_one_cell"] else "<b>no</b>", "yes" if r["shadow_shorter_than_two_cells"] else "no"])
            check(r["map_edge_m"] <= r["equation_5_m"], "on the gridded map the edge is never beyond the closed form")
        else:
            rows.append([band(r["band"]), m_(r["asset_m"]), m_(r["equation_5_m"], 1), "beyond the test map", "", "", "not compared", ""])
    check(wm["pass"] is False, "the file records the wall check on the gridded map as not passed")
    T["wallmap"] = tab("wallmap", "The wall check on the gridded map: a wall 10&nbsp;m high and 10&nbsp;m thick whose far face is 207&nbsp;m from the pad "
                       "centre, one touchdown point, no terrain error and no stand-off. The far edge of the cells with no direct path against "
                       "equation&nbsp;[[eq:edge]]. Three edges are more than one cell short, each of a region shorter than two cells; the map's edge is "
                       "never beyond the closed form. The results file records this check as not passed, and so do we. Deterministic (E60).",
                       ["Band", "Asset", "Closed form", "Map edge", "Short by", "In cells", "Within one cell", "Region shorter than two cells"], rows, numcols=(1, 2, 3, 4, 5))
    rows = [[unit(r["speed_m_s"], "m/s"), m_(r["first_struck_station_m"]), m_(r["plane_form_m"], 1), m_(r["plane_form_times_curvature_m"], 1)] for r in K["wall"]["one_speed"]["rows"]]
    T["wallspeed"] = tab("wallspeed", "One speed at a time: behind a wall 10&nbsp;m high at 200&nbsp;m, in the 0&ndash;20&deg; band, the first station "
                         "of the ground that a path of the given speed strikes, against the per-speed form of Section&nbsp;[[secn:model]] on a plane "
                         "and with the curvature of the sphere. Stations are 5&nbsp;m apart. Deterministic (E60).",
                         ["Speed", "First station struck", "Plane form", "With curvature"], rows, numcols=(0, 1, 2, 3))
    bw = K["bowl"]
    rows = [[m_(int(k)), num(x["smallest_ratio_with_a_zone_1m_tall"], 4), m_(x["zone_width_m_at_0.164"]), m_(x["zone_width_m_at_0.077"]),
             num(x["smallest_ratio_that_contains_everything_0_20_deg"], 4), num(x["launch_cone_value_0_20_deg"], 4),
             num(x["smallest_ratio_that_contains_everything_0_5_deg"], 4), num(x["launch_cone_value_0_5_deg"], 4)] for k, x in bw["per_radius"].items()]
    for x in bw["per_radius"].values():
        check(abs(x["smallest_ratio_that_contains_everything_0_20_deg"] - x["launch_cone_value_0_20_deg"]) <= 0.002
              and abs(x["smallest_ratio_that_contains_everything_0_5_deg"] - x["launch_cone_value_0_5_deg"]) <= 0.002,
              "the ratios at which a bowl contains every path equal the launch-cone value within 0.002")
        check(x["zone_width_m_at_0.164"] > 0 and x["zone_width_m_at_0.077"] == 0, "an ideal bowl has a zone at 0.164 and none at 0.077, at every radius")
    T["bowl"] = tab("bowl", "The bowl check, by crater radius: the smallest ratio of depth to diameter at which an ideal bowl has a zone beyond its "
                    "rim that no path reaches for an object 1&nbsp;m tall (0 to 20 degrees, launch 0.9&nbsp;m above the lowest point, as in [8]); the "
                    "width of that zone at the two ratios that [8] prints for real craters, 0.164 and 0.077; and the smallest ratio at which no "
                    "path leaves the bowl at all, against the launch-cone value tan&thinsp;&theta;&thinsp;/&thinsp;2 plus 0.9&nbsp;m over the "
                    "diameter, for 20 and for 5 degrees. Deterministic (E60).",
                    ["Radius", "Smallest ratio with a zone", "Zone at 0.164", "Zone at 0.077", "Contains all, 0&ndash;20&deg;", "Cone value", "Contains all, 0&ndash;5&deg;", "Cone value"],
                    rows, numcols=tuple(range(0, 8)))
    sm = K["sampler"]
    rows = []
    for b in BANDS:
        for h in HEIGHTS:
            x = sm["by_band_and_height"][b][h]
            check(x["sampler_finds_a_path"] + x["direct_path_that_the_sampler_misses"] == x["envelope_direct_path"], "the sampler's paths and its misses add up to the direct paths of the envelope")
            rows.append([band(b), m_(int(h)), cnt(x["targets"]), cnt(x["envelope_direct_path"]), cnt(x["sampler_finds_a_path"]), cnt(x["direct_path_that_the_sampler_misses"]),
                         pc(x["direct_path_that_the_sampler_misses"] / x["envelope_direct_path"], 0)])
    check(sm["sampler_finds_a_path_where_the_envelope_has_none"] == 0 and sm["counter_equals_path_following_sampler"] is True,
          "the sampler never finds a path where the envelope has none, and its two implementations agree")
    ms = [sm["by_band_and_height"]["0-3"][h]["direct_path_that_the_sampler_misses"] / sm["by_band_and_height"]["0-3"][h]["envelope_direct_path"] for h in HEIGHTS]
    check(all(a > b_ for a, b_ in zip(ms, ms[1:])), "the sampler misses a smaller share of the direct paths for a taller asset")
    T["sampler"] = tab("sampler", "The sampler of single paths against the envelope, on 180 rays from the centre of pad A over the real terrain with "
                       "targets every 20&nbsp;m to 3,000&nbsp;m: targets with a direct path by the envelope, those in which the sampler (elevations every "
                       "0.1 degree, speeds every 10&nbsp;m/s) finds a path, and those it misses. The sampler never finds a path where the envelope has "
                       "none. Deterministic (E60).", ["Band", "Asset", "Targets", "Direct path by the envelope", "Found by the sampler", "Missed", "Missed, share"],
                       rows, cls="long", numcols=(1, 2, 3, 4, 5, 6))
    rows = []
    for k, x in K["convergence"].items():
        p = "PAD_A" if k.startswith("PAD_A") else "PAD_B"
        s = x["share"]
        rows.append([PADNAME[p], cnt(x["touchdown_points"]), cnt(x["azimuths"]), m_(x["cell_m"]), share(s["0-3"]["2"]["1000"], 2), share(s["0-6"]["2"]["1000"], 2),
                     share(s["0-3"]["2"]["3000"], 2), share(s["0-6"]["2"]["3000"], 2), share(s["0-12"]["2"]["3000"], 2)])
    T["conv"] = tab("conv", "Convergence of the map in its numerical choices: the share of ground with no direct path for an asset 2&nbsp;m tall "
                    "as the number of touchdown points, the number of directions per point and the cell size are varied. The registered map uses "
                    "61 points, 2,160 directions and cells of 20&nbsp;m. More touchdown points remove ground; finer cells add ground. Deterministic "
                    "(E60); lofted grains, secondary ejecta and returning fast dust are not modelled.",
                    ["Pad", "Touchdown points", "Directions", "Cell", "0&ndash;3&deg;, 1,000&nbsp;m", "0&ndash;6&deg;, 1,000&nbsp;m", "0&ndash;3&deg;, 3,000&nbsp;m",
                     "0&ndash;6&deg;, 3,000&nbsp;m", "0&ndash;12&deg;, 3,000&nbsp;m"], rows, cls="long", numcols=tuple(range(1, 9)))
    rows = []
    for p in PADS:
        x = K["lunext"]["per_pad"][p]
        rows.append([PADNAME[p], pc(x["share_of_directions_stopped_inside_the_5m_tile"], 2), f"{num(x['contact_inside_tile_m']['min'])} to {m_(x['contact_inside_tile_m']['max'])}",
                     pc(x["share_of_directions_leaving_the_5m_tile"], 2), f"{num(x['tile_exit_distance_m']['min'])} to {m_(x['tile_exit_distance_m']['max'])}"])
        check(abs(x["share_of_directions_stopped_inside_the_5m_tile"] + x["share_of_directions_leaving_the_5m_tile"] - 1) < 1e-3, "every direction of the named case is either stopped inside the tile or leaves it")
    T["named"] = tab("named", "The case that NASA printed from its internal tool, 1&nbsp;km/s at 3 degrees [11], launched from the centre of each "
                     "baseline pad in 2,880 directions over the terrain as given (no landing circle, no terrain error, no stand-off): the share of "
                     "directions stopped inside the 5&nbsp;m tile and how far from the launch point, and the share that leaves the tile and at what "
                     "distance. NASA printed a picture without a scale or a number, so the comparison is in kind only. Deterministic (E60).",
                     ["Launch from", "Stopped inside the tile", "Stopped at", "Leaving the tile", "Distance at the tile's edge"], rows, numcols=(1, 2, 3, 4))

    # ============================================================================================ verification rows
    rows, n_pass = [], 0
    mine = [r for r in VV["rows"] if "P4" in (r.get("papers") or [])]
    for r in mine:
        n_pass += int(bool(r["passed"]))

        def f(x):
            x = float(x)
            return num(x, 0) if x == int(x) and abs(x) < 1e6 else num(x, 4 if abs(x) < 1 else 2)
        rows.append([f"{esc(r['id'])}", esc(r["sub"]), esc(r["name"]), '<span style="overflow-wrap:anywhere">' + esc(str(r.get("basis") or "")) + "</span>",
                     f(r["reference"]), f(r["simulated"]), f"{f(r['tolerance'])} {esc(r['unit'])}", esc(r["technique"]), "passed" if r["passed"] else "<b>failed</b>"])
    put("P4-VV-N", cnt(len(mine)), "results/vv_phase7.json rows with P4 among their papers", "verification rows that belong to this paper")
    put("P4-VV-N-PASSED", cnt(n_pass), "results/vv_phase7.json", "of these, rows that pass")
    put("P4-VV-N-ALL", cnt(len(VV["rows"])), "results/vv_phase7.json", "all verification rows of the phase")
    check(len(mine) >= 25, "the verification table holds at least 25 rows of this paper")
    failed = [r for r in mine if not r["passed"]]
    put("P4-VV-FAILED-SENTENCE", "" if not failed else " Not passed: " + "; ".join(
        f"row {esc(r['id'])} &ldquo;{esc(r['sub'])}&rdquo;, {f(r['simulated'])} against a tolerance of {f(r['tolerance'])}{NB}{esc(r['unit'])}" for r in failed) + ".",
        "results/vv_phase7.json", "the rows of this paper that do not pass, named with their value and tolerance (empty when all pass)")
    # the wall rows state their basis; the cases with the largest difference lie outside the basis of the 'worst case' row
    far = [r for r in rays if r.get("equation_5_m") is not None and r["equation_5_m"] > 2000]
    check(len(far) > 0 and all((r["wall_height_m"], r["wall_distance_m"], r["band"]) == (10.0, 200.0, "0-3") for r in far),
          "the wall cases whose region ends beyond 2,000 m are those of the 10 m wall at 200 m in the 0-3 degree band")
    worst_far = max(r["difference_m"] for r in far)
    check(abs(worst_far - K["wall"]["rays_largest_difference_m"]) < 1e-9 and worst_far > 5.0, "the largest wall difference is among the cases beyond 2,000 m and is more than one 5 m station")
    own_row = [r for r in mine if r["id"] == "J2" and "beyond" in r["sub"]]
    sent = (f"The wall cases whose region ends beyond {m_(2000)}, those of the {m_(10)} wall at {m_(200)} in the {band('0-3')} band, are in [[tab:wallrays]]; "
            f"one of them differs from the closed form by {m_(worst_far, 2)}, more than one 5&nbsp;m station and less than the registered tolerance of one "
            f"20&nbsp;m cell. ")
    if own_row:
        check(abs(float(own_row[0]["simulated"]) - worst_far) < 0.01 and own_row[0]["passed"] is False,
              "the verification row for the wall cases beyond 2,000 m holds the largest difference of E60's wall check and does not pass")
        sent += ("The verification table holds these cases in a row of their own, against a tolerance of one station, and that row does not pass; the row "
                 "before it passes on a basis that leaves them out, with a limit that, as the file says, had no reason fixed before the comparison.")
    else:
        sent += "Each verification row states its basis in the table."
    put("P4-VV-WALL-SENTENCE", sent, "results/vv_phase7.json (row J2, basis) and E60 checks.wall.rays", "what the wall row of the verification table leaves out")
    T["vv"] = tab("vv", f"The verification rows of the phase that belong to this paper, {cnt(len(mine))} of {cnt(len(VV['rows']))} in "
                  "<span class=\"mono\">results/vv_phase7.json</span>: what is compared, the reference value, the computed value, the tolerance and "
                  "the technique, with the basis of each row as the file gives it (the file says shadow for the region behind a wall). Groups J are the "
                  "map against closed forms, D the engine with the new options absent, T the siting table recomputed, C the closure rule. The rows "
                  "are recomputed by a test of the repository on every change; a row passes on its stated basis and says nothing beyond it.",
                  ["Row", "Case", "What is compared", "Basis", "Reference", "Computed", "Tolerance", "Technique", "Outcome"], rows, cls="wide", numcols=(4, 5))

    # ============================================================================================ the checks in one table
    pln = K["plane"]
    gap = max(x["closed_form_sphere_m"] - x["last_station_reached_m"] for x in pln["reach_with_a_speed_limit"].values())
    check(pln["pass"] is True and all(v == 0 for b in pln["cells_with_no_direct_path"].values() for v in b.values()), "on a sphere without relief no cell has the state")
    check(0 <= gap <= 5.0, "with a speed cap the farthest station reached is within one 5 m station of the closed form and never beyond it")
    short = [r for r in wm["rows"] if r.get("within_one_cell") is False]
    okmap = [r for r in wm["rows"] if r.get("within_one_cell") is True]
    lc = K["launch_cone"]
    check(all(lc[p][b]["of_these_with_a_path"] == 0 for p in PADS for b in BANDS), "no cell above the launch cone of every touchdown point has a direct path")
    rr = K["radio_rule"]
    check(all(rr[p]["samples"] == rr[p]["agree"] for p in PADS), "the radio rule used here agrees with the radio layer of the companion paper at every road sample")
    mono = all(all(base[p]["monotone"].values()) for p in PADS)
    check(mono, "each of the three registered conditions only removes places, at both pads")
    rt = D["checks"]["routes"]
    check(rt["equal_within_0.1_m"] is True, "the routes planned for the siting result equal the engine's driving table")
    CH = [
        ("A sphere without relief", "no cell with the state", f"0 of {cnt(pln['cells_within_range_limit'])} cells, in every band and for every asset", "passes"),
        ("The same with a speed cap", "one 5&nbsp;m station", f"the farthest ground reached is at most {m_(gap, 2)} short of the closed form on the sphere, in eight cases, and never beyond it", "passes"),
        ("A wall on a plane, single rays", "one grid cell", f"{cnt(n_cmp)} cases within one 20&nbsp;m cell, largest difference {m_(K['wall']['rays_largest_difference_m'], 2)}; "
         f"{cnt(n_station)} of them within one 5&nbsp;m station; in {cnt(n_fill)} cases the wall fills the band and nothing behind it has a direct path", "passes at one cell"),
        ("A wall on the gridded map", "one grid cell", f"{cnt(len(okmap))} of {cnt(len(okmap) + len(short))} comparable edges within one cell; {cnt(len(short))} are "
         f"{num(min(r['difference_cells_20m'] for r in short), 2)} to {num(max(r['difference_cells_20m'] for r in short), 2)} cells short, never beyond the closed form", "<b>does not pass</b>"),
        ("An ideal bowl", "threshold inside 0.077 to 0.164; containment within 0.002 of the cone", f"single threshold between {num(bw['result']['ideal_bowl_threshold_min'], 4)} and "
         f"{num(bw['result']['ideal_bowl_threshold_max'], 4)}; a zone at 0.164 and none at 0.077 at every radius; containment ratios equal the cone value", "passes"),
        ("The crater case of [8], their Figure 1", "comparison with their figure", "its profile is not in their paper", "not made"),
        ("The case NASA printed", "words and extent; NASA printed no number", "[[tab:named]]", "agrees in kind only"),
        ("The sampler of single paths", "no place where the sampler finds a path and the envelope has none", f"{cnt(sm['sampler_finds_a_path_where_the_envelope_has_none'])} such places; the sampler misses direct paths ([[tab:sampler]])", "passes"),
        ("The launch cone on the map", "no cell above the cone has a path", f"{cnt(lc['PAD_B']['0-3']['cells_above_the_cone'])} cells above the cone at pad B in the 0&ndash;3&deg; band, none with a path; no cell above the cone at pad A", "passes"),
        ("The three conditions", "each only removes places", "at both pads", "passes"),
        ("The radio rule", "agreement with the radio layer of [7]", f"{cnt(rr['PAD_A']['agree'])} of {cnt(rr['PAD_A']['samples'])} and {cnt(rr['PAD_B']['agree'])} of {cnt(rr['PAD_B']['samples'])} road samples", "passes"),
        ("Numerical choices", "reported, no tolerance", "[[tab:conv]]: the share at pad B in the narrowest band has not fully settled", "reported"),
        ("Routes of the siting result (E61)", "equal to the engine's driving table within 0.1&nbsp;m", f"{cnt(rt['compared'])} routes, largest difference {m_(rt['largest_difference_m'], 1)}", "passes"),
        ("Berm scans (E61)", "a higher berm never brings a direct path back", "every scan", "passes"),
        ("Places of the closure rule (E62)", "equal to the map at the fixed sites within the range limit", f"{cnt(pl['check_against_E60']['compared'])} site and pad pairs compared, none different", "passes"),
        ("The closure tool in radius mode (E62)", "the engine's own summary, value for value", "a test of the repository; row D2 of [[tab:vv]]",
         "passes" if all(r["passed"] for r in mine if r["id"] == "D2") and any(r["id"] == "D2" for r in mine) else "<b>does not pass</b>"),
    ]
    T["checks"] = tab("checks", "The checks, each with the tolerance that was fixed before the comparison and what came out. One does not pass as "
                      "registered and one was not made; both are said in the text.", ["Check", "Tolerance", "Result", "Outcome"], [list(x) for x in CH], cls="long")
    put("P4-PLANE-GAP", m_(gap, 2), "E60 checks.plane.reach_with_a_speed_limit", "the largest gap between the closed-form reach and the last station reached")

    # ============================================================================================ run and referee facts
    put("P4-E60-RUN-H", num(E["run"]["seconds_total"] / 3600.0, 1), "E60 run.seconds_total", "computing time of the map experiment in hours")
    put("P4-E60-PEAK-MB", cnt(E["run"]["peak_mb_max"]), "E60 run.peak_mb_max", "peak memory of the map experiment in megabytes")
    put("P4-E60-CODE", esc(E["code"]["stamp"]), "E60 code.stamp", "hash prefixes of the map module, the terrain module and the heights")
    # M1: the range condition of corrections (a) and (c), on the sphere, for the registered band and for the slowest top speed swept
    g_, R_ = par["lunar gravity"], par["radius of the reference sphere"] * 1000.0
    th_max = math.radians(max(par["launch elevation bands"]))

    def range_cond(vmax):
        return 2 * R_ * math.atan(vmax ** 2 / (2 * g_ * R_ * math.tan(th_max)))
    v_reg, v_sweep = par["speed band"][1], min(v[1] for v in par["speed sweep"].values())
    put("P4-RANGE-COND-KM", unit(range_cond(v_reg) / 1000.0, "km"), "arithmetic on E60 parameters", "ground distance within which corrections (a) and (c) hold, registered band")
    put("P4-RANGE-COND-SWEEP-KM", unit(range_cond(v_sweep) / 1000.0, "km"), "arithmetic on E60 parameters", "the same for the slowest top speed of the speed sweep")
    check(v_sweep < v_reg and range_cond(v_sweep) > 1000e3 > 100 * 5000.0, "the range condition is over 1,000 km in every sweep, far beyond a map of 5 km")
    check("def check_range" in ejecta_py and "v_max ** 2 / (G_MOON * math.tan" in ejecta_py, "the map module refuses a range beyond v_max^2 / (g tan theta) (Params.check_range)")
    # S3: the two counts of road samples
    n60, n62, npl = E["design"]["road_samples"]["count"], C["places"]["road_samples"], C["places"]["places"]
    check(npl == n60 and n60 - n62 == len(SITES) + len(PADS), "E60's road samples are E62's places: its road samples plus the seven sites and two pads at the ends of the legs")
    ends_in = {p: len(PADS) + sum(1 for s_ in SITES if not base[p]["fixed_sites"][s_]["beyond_range_limit"]) for p in PADS}
    check(ends_in["PAD_A"] == ends_in["PAD_B"] == len(SITES) + len(PADS) - 1, "eight of the nine end points lie within the range limit of each baseline pad; the shadowed-crater site does not")
    put("P4-ROAD-N-E60", cnt(n60), "E60 design.road_samples.count", "samples of the route network as the map experiment counts them, end points of the legs included")
    put("P4-ROAD-N-E62", cnt(n62), "E62 places.road_samples", "road samples of the whole network as the closure experiment counts them, without the end points")
    put("P4-ROAD-N-ENDS", words(n60 - n62), "E60 and E62", "the points at the ends of the legs, the sites and pads")
    put("P4-ROAD-N-ENDS-IN", words(ends_in["PAD_A"]), "E60 baseline.<pad>.fixed_sites", "end points within the range limit of each baseline pad")
    # S6: watch points of the second reading that are not above the cone
    wb = base["PAD_B"]["watch_points"]["0-3"]["sight_line_to_a_lander_body_4m"]
    put("P4-WATCH-B3-BODY-BELOW", words(wb["watch_points"] - wb["above_the_launch_cone"]), "E60 baseline.PAD_B.watch_points", "watch points of the lander-body reading that are not above the launch cone")
    check(0 < wb["watch_points"] - wb["above_the_launch_cone"] < 5, "a few watch points of the lander-body reading are not above the launch cone")
    # the referee round on the report
    n2 = {k: len(re.findall(r"^\*\*" + k + r"\d+\. ", referee2_md, re.M)) for k in "MSN"}
    check((n2["M"], n2["S"], n2["N"]) == (3, 6, 14), "the referee report on this report lists 3 must-fix, 6 should-fix and 14 minor findings")
    put("P4-REFEREE2-N", cnt(sum(n2.values())), "reports/referee_phase7_p4_report.md", "findings of the referee round on the report")
    put("P4-REFEREE2-N-MUST", words(n2["M"]), "reports/referee_phase7_p4_report.md", "must-fix findings")
    put("P4-REFEREE2-N-SHOULD", words(n2["S"]), "reports/referee_phase7_p4_report.md", "should-fix findings")
    put("P4-REFEREE2-N-MINOR", cnt(n2["N"]), "reports/referee_phase7_p4_report.md", "minor findings")
    heads = [m.start() for m in re.finditer(r"^## ", referee_md, re.M)]
    sect = {}
    for i, a in enumerate(heads):
        body = referee_md[a:heads[i + 1] if i + 1 < len(heads) else len(referee_md)]
        sect[body.split("\n", 1)[0][3:].strip()] = len(re.findall(r"^\d+\. ", body, re.M))
    n_must, n_should, n_minor = sect.get("Must fix", 0), sect.get("Should fix", 0), sect.get("Minor", 0)
    check(n_must + n_should + n_minor == 29 and n_must == 2, "the internal referee report lists 29 findings, two of them must-fix")
    put("P4-REFEREE-N", cnt(n_must + n_should + n_minor), "reports/referee_phase7_p4.md", "findings of the internal referee round")
    put("P4-REFEREE-N-MUST", words(n_must), "reports/referee_phase7_p4.md", "must-fix findings")
    put("P4-REFEREE-N-SHOULD", cnt(n_should), "reports/referee_phase7_p4.md", "should-fix findings")
    put("P4-REFEREE-N-MINOR", cnt(n_minor), "reports/referee_phase7_p4.md", "minor findings")
    return V, T, DOC
