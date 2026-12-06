"""Build the article edition of P2, "Rules of the Road on the Moon and Mars" (paper/ARTICLE_FORMAT.md).

    .venv/Scripts/python paper/p2/article/build_article.py [--no-pdf] [--no-figures] [--allow-pending] [--preview DIR]

The numbers are those of the extended report: this script imports paper/p2/build_p2.py and calls its R (the results
files) and values() (every {{P2-...}} value, with its checks of direction), so nothing is copied from values.json and
nothing is typed. Importing build_p2 reads and writes nothing until build() is called, and build() is not called here.

Most numbers of the extended report are printed inside long sentences that carry the report's own section and table
numbers. `article_values` computes the values the article needs, as {{P2A-...}}, from the same results files and with
the report's number formats (build_p2.num, h_, pc, ci, sci); each is checked against the direction the article's
wording asserts, and the build stops if a check fails.

One result is not in the extended report: the lost-link return driven in the engine (results/E54_lost_link_engine.json,
a control run added after the results were known). Its values are {{P2A-LLE-...}}; the article labels the run as a
control and states its limit.

References: the entries of paper/p2/NOTES.md (the extended report's list), cited by their number there, e.g.
[[cite:2,7]]; article_build renumbers them in order of first citation. One entry is not in the report's list (key
mbnotes2, the research notes 09 and 11 that hold the quotations taken from NASA's documents for this article); it is
typed below, and NOTES.md beside this file says what was read of it and of every other entry.
"""
import html
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
P2 = os.path.dirname(HERE)
PAPER = os.path.dirname(P2)
ROOT = os.path.dirname(PAPER)
sys.path.insert(0, PAPER)
sys.path.insert(0, P2)
import article_build as AB  # noqa: E402
import build_p2 as B  # noqa: E402  (the extended report's build: R, values, the formats; nothing runs on import)

TITLE = ("Rules of the Road on the Moon and Mars: Traffic Rules for Surface Robots of Different Owners, Checked and "
         "Priced")
EXTRA_REFS = {
    # not in the extended report's list; reading status in NOTES.md beside this file
    "mbnotes2": ("<i>NASA's Moon Base</i>, research notes 09 (the NASA Technical Reports Server, completed: the rules "
                 "NASA has written down) and 11 (the literature in depth), 4 December 2026: "
                 "<code>research_notes/Moon Base/</code> in the repository at github.com/azizjonrahimov/Lunar-Haul; "
                 "each note gives what was read with quotations and pages, and what could not be obtained."),
}
# an entry that names another entry by the report's number: reworded, because the article renumbers its references
INTERNAL = {}


def references():
    """key -> html of the entry: the numbered entries of paper/p2/NOTES.md, formatted as build_p2.references does."""
    notes = open(os.path.join(P2, "NOTES.md"), encoding="utf-8").read()
    notes = notes.split("\n## Reference statistics")[0]
    out = {}
    for m in re.finditer(r"^\[(\d+)\]\s+(.+?)(?=\n\n|\n\[\d+\]|\n## |\Z)", notes, re.S | re.M):
        txt = html.escape(" ".join(m.group(2).split()), quote=False)
        txt = re.sub(r"\s*\((TAS|P1|PWG|N0[0-4])[^)]*\)\s*$", "", txt)          # the note's grade
        txt = re.sub(r"`([^`]+)`", r"<code>\1</code>", txt)
        txt = re.sub(r"\*(.+?)\*", r"<i>\1</i>", txt)
        txt = re.sub(r"(https?://[^\s<]+?)([.,;]?)(?=\s|$)",
                     lambda u: f'<a href="{u.group(1)}">{u.group(1)}</a>{u.group(2)}', txt)
        for old, new in INTERNAL.get(m.group(1), []):
            if old not in txt:
                raise SystemExit(f"paper/p2/NOTES.md entry {m.group(1)}: {old!r} not found (INTERNAL in build_article.py)")
            txt = txt.replace(old, new)
        if re.search(r"to be fixed|to add|to check|when tagged|to confirm", txt, re.I):
            raise SystemExit(f"reference {m.group(1)} prints a note to the authors")
        out[m.group(1)] = txt
    if len(out) < 100:
        raise SystemExit("paper/p2/NOTES.md: fewer than 100 numbered references found")
    out.update(EXTRA_REFS)
    return out


def article_values(r, V):
    """The {{P2A-...}} values: read from the results files, formatted with build_p2's formats."""
    num, h_, pc, ci, cnt, words, sci, MINUS, NB, PCT = B.num, B.h_, B.pc, B.ci, B.cnt, B.words, B.sci, B.MINUS, B.NB, B.PCT
    A = {}
    broken = []

    def check(cond, claim):
        if not cond:
            broken.append(claim)

    def jl(name):
        path = os.path.join(B.RES, name)
        if not os.path.exists(path):
            raise SystemExit(f"results file missing: {name}")
        with open(path, encoding="utf-8") as f:
            return json.load(f)

    m_ = lambda x, nd=1: f"{num(x, nd)}{NB}m"
    s_ = lambda x, nd=0: f"{num(x, nd)}{NB}s"
    cih = lambda st, nd=2: ci(st["ci"][0], st["ci"][1], nd, unit="h")
    of = lambda a, b: f"{cnt(a)} of {cnt(b)}"

    # ---- the exhaustive check of the discrete model
    mc = jl("E45_modelcheck.json")
    models = mc["models"]
    check(bool(mc["all_models_pass"]) and bool(mc["all_mutations_caught"]), "every layout passes and every mutation is caught")
    check(all(v["violating_states"] == 0 and v["deadlock_states"] == 0 and v["cannot_reach_goal"] == 0
              and v["livelock_sccs"] == 0 for v in models.values()), "no unsafe, deadlock, unreachable-goal or livelock state")
    A["P2A-MC-LAYOUTS"] = words(len(models))
    A["P2A-MC-STATES"] = cnt(sum(v["states"] for v in models.values()))
    A["P2A-MC-TRANSITIONS"] = cnt(sum(v["transitions"] for v in models.values()))
    A["P2A-MC-MAX-STATES"] = cnt(max(v["states"] for v in models.values()))
    A["P2A-MC-MAX-STEPS"] = cnt(max(v["K_max_steps_to_goal"] for v in models.values()))
    A["P2A-MC-STEP-S"] = s_(mc["step_s"], 1)
    A["P2A-MC-CELL-M"] = m_(mc["cell_m"], 0)
    mu = mc["mutations"]
    check(all(bool(x["counterexample_found"]) for x in mu.values()), "each removed clause gives a counterexample")
    A["P2A-MC-N-MUT"] = words(len(mu))
    A["P2A-MC-R3-DEADLOCKS"] = words(mu["R3_exit"]["deadlock_states"])
    A["P2A-MC-R3-NOGOAL"] = cnt(mu["R3_exit"]["cannot_reach_goal"])
    A["P2A-MC-R3-STEPS"] = cnt(mu["R3_exit"]["deadlock_trace_length"])
    A["P2A-MC-R5-STATES"] = cnt(mu["R5_entry"]["violating_states"])
    A["P2A-MC-R5-STEPS"] = cnt(mu["R5_entry"]["counterexample_length"])
    A["P2A-MC-R7-STATES"] = cnt(mu["R7_hold"]["violating_states"])
    A["P2A-MC-R7-STEPS"] = cnt(mu["R7_hold"]["counterexample_length"])

    # ---- encounters
    e44 = r.e44j
    T = {int(k): v for k, v in e44["types"].items()}
    check(len(T) == 12, "twelve encounter types")
    A["P2A-ENC-GENERATED"] = cnt(sum(v["n"] for v in T.values()))
    A["P2A-ENC-DRIVEN"] = cnt(sum(v["n_driven"] for v in T.values()))
    check(A["P2A-ENC-DRIVEN"] == V["P2-E44-N-ENCOUNTERS"], "the driven count equals the report's")
    viol_main = sorted(k for k, v in T.items() if v["violations"] > 0)
    check(viol_main == [9], "in the main run only type 9 has a hard violation")
    clean = [v for k, v in T.items() if v["violations"] == 0]
    A["P2A-ENC-BOUND-MIN"] = sci(min(v["bonferroni_bound"] for v in clean))
    A["P2A-ENC-BOUND-MAX"] = sci(max(v["bonferroni_bound"] for v in clean))
    check(min(clean, key=lambda v: v["bonferroni_bound"]) is T[1] and max(clean, key=lambda v: v["bonferroni_bound"]) is T[6],
          "the smallest bound is the following type's and the largest the landing closure's")
    A["P2A-ENC-N-BIG"] = cnt(T[1]["n"])
    A["P2A-ENC-N-SMALL"] = cnt(T[2]["n"])
    check(T[1]["n"] == T[7]["n"] and all(T[k]["n"] == T[2]["n"] for k in T if k not in (1, 7)), "the per-type counts are as stated")
    A["P2A-ENC-T1-NOTDRIVEN"] = cnt(T[1]["n"] - T[1]["n_driven"])
    A["P2A-ENC-T1-NOTDRIVEN-PCT"] = pc((T[1]["n"] - T[1]["n_driven"]) / T[1]["n"], 0)
    t9 = T[9]
    A["P2A-T9-VIOL"] = cnt(t9["violations"])
    A["P2A-T9-N"] = cnt(t9["n_driven"])
    A["P2A-T9-CONTACTS"] = cnt(t9["violations_by_kind"]["viol_contact"])
    A["P2A-T9-BOUND"] = sci(t9["bonferroni_bound"])
    A["P2A-T9-MIN-MARGIN"] = m_(-t9["min_margin_m"], 1)
    bins = r.e44b
    b9 = {row["bin"].split("=")[1]: row for _, row in bins[bins["type"] == 9].iterrows()}
    check(b9["dead"]["violation"] == t9["violations"] and b9["slip"]["violation"] == 0 and b9["drift"]["violation"] == 0,
          "every type-9 violation is in the dead-stop bin")
    A["P2A-T9-DEAD-N"] = cnt(b9["dead"]["n_driven"])
    A["P2A-T9-DEAD-PCT"] = pc(b9["dead"]["violation"] / b9["dead"]["n_driven"])
    A["P2A-ENC-NEAR-MISS"] = cnt(sum(v["near_misses"] for v in T.values()))
    A["P2A-ENC-NEAR-MISS-PCT"] = pc(sum(v["near_misses"] for v in T.values()) / sum(v["n_driven"] for v in T.values()), 0)
    A["P2A-ENC-MIN-CLEAR"] = m_(min(v["min_margin_m"] for v in clean), 1)
    A["P2A-T7-EBRAKE"] = pc(T[7]["emergency_brake_rate"])
    fr = r.e44fresh
    f4, f5, f6 = (fr["types"][k]["fresh_seeds"] for k in ("4", "5", "6"))
    check(f4["violations"] == 0 and f5["violations"] == 0 and f6["violations"] == 1, "on fresh seeds types 4 and 5 are clean and type 6 has one violation")
    check(f6["violations_by_kind"]["viol_zone"] == 1 and f6["violations_by_kind"]["viol_contact"] == 0, "the fresh type-6 violation is a vehicle inside the closed zone, without contact")
    A["P2A-FRESH-N"] = cnt(f6["n"])
    A["P2A-FRESH-T6-VIOL"] = words(f6["violations"])
    rq = fr["request_rule_fresh_6"]
    A["P2A-FRESH-T6-BOUND"] = sci(rq["rules_as_written"]["bound_weighted"])
    A["P2A-FRESH-T6-BOUND-BONF"] = sci(rq["rules_as_written"]["bonferroni_bound_weighted"])
    A["P2A-T6-MAIN-BOUND-BONF"] = sci(T[6]["bonferroni_bound"])
    check(rq["request_rule_variant"]["violations"] == 0 and rq["new_failures_vs_rules_as_written"]["count"] == 0,
          "the request rule allowed no violation and failed no encounter that had finished")
    A["P2A-REQ-INCOMPLETE-PCT"] = pc(rq["request_rule_variant"]["outcomes"]["incomplete"] / rq["request_rule_variant"]["n_driven"], 0)
    A["P2A-T6-DEADLOCKS-MAIN"] = words(T[6]["outcomes"]["deadlock"])
    A["P2A-T6-DEADLOCKS-FRESH"] = words(f6["outcomes"]["deadlock"]) if "outcomes" in f6 else words(rq["rules_as_written"]["outcomes"]["deadlock"])
    never = [k for k in T if T[k]["violations"] == 0 and not (k == 6 and f6["violations"] > 0)]
    A["P2A-ENC-N-CLEAN"] = words(len(never))
    check(len(never) == 10, "ten types have no violation in any run")
    ring = r.ring_parts()
    if ring is None:
        raise SystemExit("results/E44_parts/T05_b*.csv.gz missing: the ring deadlock shares cannot be computed")
    for keep, tag in ((False, "R3"), (True, "VAR")):
        g = ring[(ring["keep_free"] == keep) & ring["judged"]]
        A[f"P2A-RING-{tag}"] = of(int(g["dl"].sum()), len(g))
        A[f"P2A-RING-{tag}-PCT"] = pc(float(g["dl"].mean()))
    g0, g1 = (ring[(ring["keep_free"] == k) & ring["judged"]]["dl"].mean() for k in (False, True))
    check(g1 > 5 * g0 > 0, "the keep-one-slot-free variant deadlocks far more often than the rule as written")
    check(int(ring["dl"].sum()) == T[5]["outcomes"]["deadlock"], "the ring parts give the summary's deadlock count")

    # ---- uphill following (a separate simulation, after an internal review)
    up = jl("E45_uphill.json")
    cells = up["cells"]
    check(all(c["contacts"] == 0 for c in cells), "no contact in any uphill cell")

    def cell(planet, geom, slope, delay, rule):
        d = [c for c in cells if c["planet"] == planet and c["geom"] == geom and abs(c["slope_deg"] - slope) < 1e-9
             and abs(c["delay_s"] - delay) < 1e-9 and c["rule"] == rule]
        if len(d) != 1:
            raise SystemExit(f"E45_uphill.json: {len(d)} cells for {planet} {geom} {slope} {delay} {rule}")
        return d[0]

    th = up["threshold"]
    A["P2A-UP-N"] = cnt(up["n_per_cell"])
    A["P2A-UP-MOON-FIRST"] = f"{num(th['moon:following']['first_slope_with_gap_below_d0_deg'], 0)}&deg;"
    A["P2A-UP-MARS-FIRST"] = f"{num(th['mars:following']['first_slope_with_gap_below_d0_deg'], 1)}&deg;"
    A["P2A-UP-MARS-FIRST-LANE"] = f"{num(th['mars:one_lane']['first_slope_with_gap_below_d0_deg'], 1)}&deg;"
    check(th["moon:one_lane"]["first_slope_with_gap_below_d0_deg"] is None, "never inside the margin in the lunar one-lane convoy")
    A["P2A-UP-THEORY-MOON"] = f"{num(th['moon:following']['theory_b_lead_exceeds_b_max_deg'], 1)}&deg;"
    A["P2A-UP-THEORY-MARS"] = f"{num(th['mars:following']['theory_b_lead_exceeds_b_max_deg'], 1)}&deg;"
    top = max(c["slope_deg"] for c in cells)
    A["P2A-UP-TOP"] = f"{num(top, 1)}&deg;"
    check(abs(top - r.k["slope_at_sample_percentiles_deg"]["1.0"]) < 1e-9, "the steepest uphill cell is the steepest slope on the routes")
    c15, ctop = cell("moon", "following", 15.0, 1.0, "as_is"), cell("moon", "following", top, 1.0, "as_is")
    A["P2A-UP-MOON-15"] = cnt(c15["gap_below_d0"])
    A["P2A-UP-MOON-TOP"] = cnt(ctop["gap_below_d0"])
    A["P2A-UP-MOON-MINGAP"] = m_(min(c["min_gap_m"] for c in cells if c["planet"] == "moon" and c["rule"] == "as_is"), 2)
    A["P2A-UP-MARS-MINGAP"] = m_(min(c["min_gap_m"] for c in cells if c["planet"] == "mars" and c["rule"] == "as_is"), 2)
    check(all(c["gap_below_d0"] == 0 for c in cells if c["rule"] == "slope_term" and c["geom"] == "following"),
          "with the slope term no follower is inside the margin when following")
    check(all(c["gap_below_d0"] == 0 for c in cells if c["planet"] == "moon" and c["delay_s"] == 0.0),
          "on the Moon nothing is inside the margin without the lag")
    rem = [c for c in cells if c["rule"] == "slope_term" and c["gap_below_d0"] > 0]
    check(rem and all(c["planet"] == "mars" and c["geom"] == "one_lane" and c["delay_s"] == 1.0 for c in rem),
          "the remainder with the slope term is in the Mars one-lane convoy with the lag only")
    A["P2A-UP-REM-MAX"] = cnt(max(c["gap_below_d0"] for c in rem))
    A["P2A-UP-REM-SHORT"] = m_(up["d0_m"] - min(c["min_gap_m"] for c in rem), 2)
    A["P2A-D0"] = m_(up["d0_m"], 0)

    # ---- the road layer: what the report prints inside sentences
    p = r.pair("unc_atc", m=1, y=2028)
    A["P2A-UNC-ATC-2028"], A["P2A-UNC-ATC-2028-CI"] = h_(p["mean"]), ci(p["lo"], p["hi"])
    A["P2A-N-SEEDS"] = cnt(p["n"])
    c_at, c_un = r.cell("atc", m=1), r.cell("unc", m=1)
    A["P2A-ATC-X1-DELAY"] = h_(c_at["delay_mean_h"])
    A["P2A-UNC-TO-ATC-RATIO"] = num(c_un["delay_mean_h"] / c_at["delay_mean_h"], 1)
    A["P2A-CONFLICTS-PER-TRAV"] = pc(c_at["road_conflicts"] / c_at["road_traversals"], 0)
    hp = r.f["H8"]
    check(bool(hp["1"]["supported"]) and not bool(hp["4"]["supported"]) and not bool(hp["8"]["supported"]),
          "the cost is inside the 5 % margin at today's fleet and outside it at four and eight times")
    A["P2A-H8-MARGIN"] = pc(hp["1"]["margin"], 0)
    A["P2A-N-BOOT"] = cnt(r.f["n_boot"])
    A["P2A-KEEPOUT-KM"] = f"{num(r.f['design']['plume_R5']['keepout_km'], 0)}{NB}km"
    A["P2A-CLOSURE-MIN"] = f"{num(60 * r.f['design']['plume_R5']['standdown_h'], 0)}{NB}min"
    check(c_un["road_hand_wait_h"] > 50 * c_at["road_wait_h"], "waiting for Earth dwarfs waiting at bays")
    rings = jl("ATC_roads_rings.json")["by_share"]
    A["P2A-RINGS-DEFAULT"] = words(rings["0.15"]["rings"])
    A["P2A-RINGS-40"] = cnt(rings["0.4"]["rings"])
    A["P2A-RING-LEN"] = m_(rings["0.15"]["ring_lengths_m"][0], 0)
    tr = jl("B117h_conflict_trace.json")
    check(all(tr["check_counts_equal_stored_rows"].values()), "the conflict trace reproduces the stored rows")
    seeds_n = len(tr["seeds"])

    def top_share(cellname):
        c = tr["cells"][cellname]
        return c["segments_top5"][0][1] / (c["conflicts_per_year"] * seeds_n)

    A["P2A-TOPSEG-MOON"], A["P2A-TOPSEG-MARS"] = pc(top_share("moon 2028"), 0), pc(top_share("mars rtt 20 no relay"), 0)
    check(top_share("moon 2028") > 0.9 and top_share("mars rtt 20 no relay") > 0.9, "one segment holds over nine conflicts in ten")
    check(tr["cells"]["moon 2028"]["segments_top5"][0][0] == tr["cells"]["mars rtt 20 no relay"]["segments_top5"][0][0],
          "the busiest segment is the same on both bodies")
    A["P2A-CONF-RATE-MOON"] = num(tr["cells"]["moon 2028"]["conflicts_per_1000_traversals"], 1)
    A["P2A-CONF-RATE-MARS"] = num(tr["cells"]["mars rtt 20 no relay"]["conflicts_per_1000_traversals"], 1)
    A["P2A-WAITING-SHARE-MOON"] = pc(tr["cells"]["moon 2028"]["share_of_year_with_a_pair_waiting_for_earth"], 0)
    A["P2A-WAITING-SHARE-MARS"] = pc(tr["cells"]["mars rtt 20 no relay"]["share_of_year_with_a_pair_waiting_for_earth"], 1)

    # ---- Mars
    f47 = r.e47f
    rc = f47["road_coordination"]["delay_mean_h"]
    check(bool(f47["road_coordination"]["atc_mars_equals_moon"]), "the shared-table runs are the same on both bodies")
    for key, tag in (("mars_rtt6_norelay", "6"), ("mars_rtt20_norelay", "20"), ("mars_rtt44_norelay", "44"),
                     ("mars_rtt6_relay", "6R"), ("mars_rtt20_relay", "20R"), ("mars_rtt44_relay", "44R")):
        d = rc[key]["uncoordinated_minus_atc"]
        A[f"P2A-MARS-UNC-{tag}"], A[f"P2A-MARS-UNC-{tag}-CI"] = h_(d["mean"]), ci(d["ci"][0], d["ci"][1])
        check(d["ci"][1] < rc["moon_2028"]["uncoordinated_minus_atc"]["ci"][0], f"referral costs less on Mars than on the Moon ({key})")
        check(d["ci"][0] > 0, f"referral still costs delay on Mars ({key})")
    m20 = rc["mars_rtt20_norelay"]
    A["P2A-MARS-CONFLICTS"] = cnt(m20["hand_conflicts_mean"])
    A["P2A-MARS-WAIT-H"] = h_(m20["hand_wait_h_mean"], 0)
    A["P2A-MARS-WAIT-PER-CONFLICT"] = h_(m20["hand_wait_h_mean"] / m20["hand_conflicts_mean"])
    hd = f47["headline"]
    A["P2A-MARS-OVER-MOON"] = num(m20["uncoordinated_minus_atc"]["mean"] / rc["moon_2028"]["uncoordinated_minus_atc"]["mean"], 2)
    check(1 / 7 < hd["uncoordinated_penalty_delay_h"]["mars_over_moon_2028"] < 1 / 5, "about one-sixth")
    A["P2A-MARS-HOLD-DEG"] = f"{num(hd['steepest_holdable_downhill_deg_mars'], 1)}&deg;"
    A["P2A-MARS-NOTDRIVEN-PCT"] = pc(hd["type1_not_driven_share_mars"], 0)
    A["P2A-MOON-NOTDRIVEN-PCT"] = pc(hd["type1_not_driven_share_moon"], 0)
    A["P2A-MARS-T9"] = cnt(hd["type9_dead_stop_violations_mars"])
    check(hd["violations_mars_excluding_type9"] == 0 and hd["type9_dead_stop_violations_mars"] == hd["type9_dead_stop_violations_moon_same_encounters"],
          "the Mars violations are the dead-stop encounters that also violate on the Moon")
    A["P2A-MARS-N-ENC"] = cnt(sum(v["n"] for v in f47["encounters"].values()))
    A["P2A-MARS-N-SMALL"] = cnt(f47["encounters"]["2"]["n"])
    A["P2A-MARS-DELAY-S"], A["P2A-MOON-DELAY-S"] = s_(hd["rule_delay_nominal_s"]["mars"], 1), s_(hd["rule_delay_nominal_s"]["moon"], 1)
    A["P2A-MARS-DELAY-N"] = cnt(hd["rule_delay_nominal_s"]["n"])
    A["P2A-MARS-G"] = f"{num(__import__('lunarsim.atc.safety', fromlist=['G_MARS']).G_MARS, 2)}{NB}m/s<sup>2</sup>"

    # ---- position error and the widened margin
    e50 = jl("E50_summary.json")
    er1 = e50["errors"]["1"]
    A["P2A-POS-BUDGET"] = m_(e50["design"]["budget_m"], 0)
    A["P2A-POS-DR-P95"] = m_(er1["dr"]["all"]["p95_m"]["mean"], 0)
    A["P2A-POS-DR-HOUR1"] = m_(er1["dr"]["shift_p95_m_mean_over_seeds"][0], 0)
    A["P2A-POS-RNG-ALL"] = m_(er1["dr+ranging"]["all"]["p95_m"]["mean"], 1)
    A["P2A-POS-RNG-NEAR"] = m_(er1["dr+ranging"]["near"]["p95_m"]["mean"], 2)
    A["P2A-POS-FIX-AWAY"] = m_(er1["dr+ranging+fixes"]["away"]["p95_m"]["mean"], 1)
    A["P2A-POS-FIX-NEAR"] = m_(er1["dr+ranging+fixes"]["near"]["p95_m"]["mean"], 1)
    A["P2A-POS-2030-AWAY"] = m_(er1["lans@2030"]["away"]["p95_m"]["mean"], 1)
    A["P2A-POS-FIX-STOP-H"] = h_(er1["dr+ranging+fixes"]["fix_stop_h_per_month"]["mean"], 0)
    check(2.5 < er1["dr+ranging+fixes"]["away"]["p95_m"]["mean"] / e50["design"]["budget_m"] < 3.5, "fixes leave about three times the budget away from the base")
    bud = e50["design"]["budget_m"]
    check(er1["dr"]["shift_p95_m_mean_over_seeds"][0] > bud, "dead reckoning passes the budget in the first driving hour")
    check(er1["dr+ranging"]["near"]["p95_m"]["ci"][1] < bud < er1["dr+ranging"]["all"]["p95_m"]["ci"][0], "ranging is inside the budget near the base and outside it overall")
    check(er1["dr+ranging+fixes"]["away"]["p95_m"]["ci"][0] > bud and er1["lans@2030"]["away"]["p95_m"]["ci"][0] > bud,
          "fixes leave the error above the budget away from the base, also with the 2030 service")
    nb = jl("E50_near_base.json")["multiples"]["1"]
    sh, st = nb["share_of_driving"], nb["sets"]["dr+ranging"]
    for rd, tag in (("a", "A"), ("b", "B"), ("c", "C")):
        A[f"P2A-NEAR-{tag}-SHARE"] = pc(sh[rd]["mean"], 0)
        A[f"P2A-NEAR-{tag}-P95"] = m_(st[rd]["in_p95_m_mean"], 2 if rd == "a" else 1)
    check(st["a"]["seeds_inside_budget"] == st["a"]["seeds_with_steps"] == 30, "under the reading used every seed is inside the budget")
    check(all(st[rd]["seeds_inside_budget"] == 0 for rd in "bcde"), "under the other four readings no seed is inside the budget")
    check(abs(sh["e"]["mean"] - 1.0) < 1e-9, "the registered wording covers all of the driving")
    dl = e50["delay"]
    d1 = dl["1"]
    A["P2A-MARGIN-PERFECT"] = h_(d1["perfect"]["mean"], 2)
    A["P2A-MARGIN-LAY"], A["P2A-MARGIN-LAY-CI"] = h_(d1["margin_layered_minus_perfect"]["mean"], 3, sign=True), ci(*d1["margin_layered_minus_perfect"]["ci"], 3)
    A["P2A-MARGIN-DR"], A["P2A-MARGIN-DR-CI"] = h_(d1["margin_dr_minus_perfect"]["mean"], 2, sign=True), cih(d1["margin_dr_minus_perfect"])
    check(d1["margin_dr_minus_perfect"]["ci"][0] <= 0 <= d1["margin_dr_minus_perfect"]["ci"][1], "the dead-reckoning margin's cost includes zero at today's fleet")
    A["P2A-MARGIN-LAY-S"] = s_(3600 * d1["margin_layered_margin_h_mean"]["mean"], 0)
    A["P2A-MARGIN-DR-MIN"] = f"{num(60 * d1['margin_dr_margin_h_mean']['mean'], 0)}{NB}min"
    d4, d8 = dl["4"], dl["8"]
    A["P2A-MARGIN-DR-X4"], A["P2A-MARGIN-DR-X4-CI"] = h_(d4["margin_dr_minus_perfect"]["mean"], 2, sign=True), cih(d4["margin_dr_minus_perfect"])
    check(d4["margin_dr_minus_perfect"]["ci"][0] > 0, "at four times the fleet the dead-reckoning margin costs delay")
    A["P2A-MARGIN-LAY-X4"], A["P2A-MARGIN-LAY-X4-CI"] = h_(d4["margin_layered_minus_perfect"]["mean"], 2, sign=True), cih(d4["margin_layered_minus_perfect"])
    A["P2A-MARGIN-LAY-X8"], A["P2A-MARGIN-LAY-X8-CI"] = h_(d8["margin_layered_minus_perfect"]["mean"], 2, sign=True), cih(d8["margin_layered_minus_perfect"])
    for d in (d4, d8):
        q = d["margin_layered_minus_perfect"]["ci"]
        check(q[0] <= 0 <= q[1], "the layered margin's difference includes zero at the larger fleets")
    A["P2A-E50-SEEDS-X4"], A["P2A-E50-SEEDS-X8"] = cnt(len(e50["seeds"]["4"])), cnt(len(e50["seeds"]["8"]))
    check(bool(e50["h10"]["layered_within_supported"]) and not bool(e50["h10"]["dr_larger_supported"]), "the first clause of the margin expectation holds and the third does not")
    fam = jl("phase6_family.json")
    A["P2A-H10-P"] = num(fam["hypotheses"]["H10"]["p_intersection_union"], 2)
    check(fam["hypotheses"]["H10"]["p_intersection_union"] > 0.05, "the margin expectation as one hypothesis is not supported")
    A["P2A-H14-P"] = num(fam["hypotheses"]["H14"]["p"], 3)
    A["P2A-H14-FEWER"], A["P2A-H14-TIED"] = cnt(fam["hypotheses"]["H14"]["seeds_fewer"]), cnt(fam["hypotheses"]["H14"]["seeds_tied"])
    check(fam["hypotheses"]["H14"]["seeds_more"] == 0, "custody lost more jobs in no seed")
    b50 = jl("E50b_summary.json")
    bd = b50["metrics"]["delay_mean_h"]
    A["P2A-STOPS-DIFF"], A["P2A-STOPS-CI"] = h_(bd["diff_mean"], 2, sign=True), ci(*bd["diff_ci95_bootstrap"], 2)
    check(bd["diff_ci95_bootstrap"][0] > 0, "the fix stops raise delay")
    A["P2A-STOPS-PCT"] = pc(bd["diff_mean"] / bd["without_stop_time"])
    A["P2A-STOPS-HIGHER"], A["P2A-STOPS-LOWER"] = cnt(bd["seeds_higher"]), cnt(bd["seeds_lower"])
    A["P2A-STOPS-T-P"] = num(bd["paired_t_p"], 2)
    A["P2A-STOPS-IN-LANE-PCT"] = pc(b50["stops"]["fixes_inside_single_lane_share"], 0)
    A["P2A-STOPS-INSERTED-PCT"] = pc(b50["stops"]["engine_fix_stop_h_mean"] / b50["stops"]["perfect_run_fix_stop_h_mean"], 0)
    A["P2A-STOP-S"] = s_(b50["design"]["stop_s"], 0)

    # ---- clocks
    e51 = jl("E51_clocks.json")
    rows = [x for x in e51["rows"] if x.get("scale") == "lunar"]

    def crow(cls, interval):
        d = [x for x in rows if x["class"] == cls and x["interval_s"] == interval]
        if len(d) != 1:
            raise SystemExit(f"E51_clocks.json: {len(d)} rows for {cls} {interval} on the lunar scale")
        return d[0]

    upto6h = [crow("crystal", s) for s in (10, 60, 600, 3600, 21600)]
    check(all(x["conflicts_guard_0.1"] == 0 for x in upto6h), "no conflict with the 0.1 s guard up to a six-hour resync")
    check(e51["h11"]["intervals_meeting_both"] == [10, 60, 600, 3600, 21600], "the registered rule is met from 10 s to 6 h")
    A["P2A-CLK-PAIRS"] = cnt(crow("crystal", 21600)["conflict_pairs_checked"])
    A["P2A-CLK-DAY-CONFLICTS"] = words(crow("crystal", 86400)["conflicts_guard_0.1"])
    A["P2A-CLK-NEVER-CONFLICTS"] = cnt(crow("crystal", "never")["conflicts_guard_0.1"])
    A["P2A-CLK-MAX-6H"] = s_(crow("crystal", 21600)["max_abs_clock_s"], 2)
    A["P2A-CLK-MAX-10S"] = s_(crow("crystal", 10)["max_abs_clock_s"], 2)
    A["P2A-CLK-MAX-NEVER"] = s_(crow("crystal", "never")["max_abs_clock_s"], 2)
    A["P2A-CLK-GUARD"] = s_(e51["constants"]["guard_s"], 1)
    A["P2A-CLK-WORST-PCT"] = pc(crow("crystal", 21600)["worst_close_s"] / (2 * e51["constants"]["guard_s"]), 0)
    check(crow("crystal", 21600)["max_abs_clock_s"] > 5 * e51["constants"]["guard_s"], "clocks out of reach are far outside the guard")
    check(crow("crystal", "never")["conflicts_guard_1"] == 0, "a 1 s guard leaves no conflict even without resync")
    A["P2A-CLK-SYNC-FAIL"] = pc(crow("crystal", 21600)["sync_fail_share"])
    A["P2A-CLK-ATOMIC-MAX-MS"] = f"{num(1000 * max(x['max_abs_clock_s'] for x in rows if x['class'] == 'csac'), 1)}{NB}ms"
    check(all(x["conflicts_guard_0.1"] == 0 and x["conflicts_guard_0.01"] == 0 for x in rows if x["class"] == "csac"), "the atomic clock causes no conflict with any guard")
    A["P2A-CLK-TWOWAY"] = m_(crow("crystal", 21600)["two_way_single_sided_m_p95"], 3)

    # ---- the lost link: the replay of one month's messages
    e54 = jl("E54_dtn.json")

    def drow(loss, proto):
        d = [x for x in e54["rows"] if abs(x["loss"] - loss) < 1e-9 and x["protocol"] == proto]
        if len(d) != 1:
            raise SystemExit(f"E54_dtn.json: {len(d)} rows for loss {loss} / {proto}")
        return d[0]

    dr, sf = drow(0.25, "drop_retry"), drow(0.25, "sf")
    A["P2A-LL-GRANTS"] = cnt(dr["grant_n"])
    A["P2A-LL-DR-LOST"], A["P2A-LL-DR-LOST-PCT"] = cnt(dr["grant_lost"]), pc(dr["grant_lost_share"], 0)
    A["P2A-LL-SF-LOST"], A["P2A-LL-SF-LOST-PCT"] = words(sf["grant_lost"]), pc(sf["grant_lost_share"], 2)
    A["P2A-LL-DR-LOST-10"], A["P2A-LL-DR-LOST-40"] = pc(drow(0.1, "drop_retry")["grant_lost_share"], 0), pc(drow(0.4, "drop_retry")["grant_lost_share"], 0)
    rb = jl("E54_retry_budget.json")
    check(bool(rb["published_budget"]["reproduces_E54_drop_retry_cells"]), "the retry control reproduces the replay's cells")
    r3 = {round(x["loss"], 2): x for x in rb["d_three_tries_inside_grant_lifetime"]["rows"]}
    A["P2A-LL-3TRY-LOST"], A["P2A-LL-3TRY-PCT"] = cnt(r3[0.25]["grant_lost"]), pc(r3[0.25]["grant_lost_share"])
    check(sf["grant_lost_share"] < r3[0.25]["grant_lost_share"] < dr["grant_lost_share"], "custody loses fewest grants, three tries fewer than one")
    par = e54["parameters"]
    A["P2A-LL-RETRY-S"], A["P2A-LL-TRIES"] = s_(par["retry_s"]), words(par["max_tries"])
    A["P2A-LL-3TRY-S"] = s_(rb["d_three_tries_inside_grant_lifetime"]["retry_s"])
    A["P2A-LL-CUSTODY-S"] = s_(par["custody_timer_s"])
    A["P2A-LL-HOLD-MIN"] = f"{num(par['t_hold_s'] / 60)}{NB}min"
    A["P2A-LL-LEASE-H"] = h_(par["lease_s"] / 3600, 0)
    h14 = e54["h14"]
    lj = h14["lost_jobs_drop_retry_per_seed"]
    A["P2A-LL-LOST-JOBS"], A["P2A-LL-LOST-JOBS-CI"] = num(lj["mean"], 2), ci(lj["ci"][0], lj["ci"][1], 2, unit="")
    check(h14["lost_jobs_sf_ll_per_seed"]["mean"] == 0 and h14["difference_sf_ll_minus_drop_retry"]["ci"][1] < 0, "custody with the lost-link rule loses fewer jobs")
    res_all = round(e54["reservations_per_seed"] * len(e54["seeds"]))
    A["P2A-LL-UNCONF"] = cnt(sf["stuck_reservations"])
    A["P2A-LL-RES-ALL"] = cnt(res_all)
    check(sf["stuck_reservations"] > 0.9 * res_all, "almost every reservation ends with its holder unheard")
    A["P2A-LL-LINKED-PCT"] = pc(e54["link_shares"]["linked_share_driving_time"], 0)
    A["P2A-LL-RETURNS-REPLAY"] = cnt(e54["lost_link_returns_per_seed"])
    A["P2A-LL-JOBS-SEED"] = cnt(e54["jobs_per_seed"])
    A["P2A-LL-BLACKOUT-D"] = cnt(e54["blackout_days"][1] - e54["blackout_days"][0])

    # ---- the lost-link return driven in the engine (a control run added after the results were known; not in the
    #      extended report)
    lle = jl("E54_lost_link_engine.json")
    check(bool(lle["plain_arm_equals_e50_cache_all_seeds"]), "the plain arm of the engine control equals the stored runs")
    un, rr = lle["arms"]["unplanned"], lle["arms"]["replay_retry"]
    A["P2A-LLE-SEEDS"] = cnt(len(lle["seeds"]))
    A["P2A-LLE-RUN-D"] = cnt(lle["window_h"][1] / 24)
    check(un["window"]["returns"]["mean"] == 0 and max(un["returns_per_seed_window"]) == 0, "under the unplanned reading no vehicle turned back in the month")
    A["P2A-LLE-UN-RUN"], A["P2A-LLE-UN-RUN-CI"] = num(un["run"]["returns"]["mean"], 2), ci(*un["run"]["returns"]["ci"], 2, unit="")
    A["P2A-LLE-UN-TOTAL"] = words(un["where"]["total"])
    d = un["window"]["delay_mean_h"]["diff"]
    A["P2A-LLE-UN-DELAY"], A["P2A-LLE-UN-DELAY-CI"] = h_(d["mean"], 2, sign=True), cih(d)
    check(d["ci"][0] <= 0 <= d["ci"][1], "under the unplanned reading the delay difference includes zero")
    A["P2A-LLE-RR-RETURNS"], A["P2A-LLE-RR-RETURNS-CI"] = num(rr["window"]["returns"]["mean"], 1), ci(*rr["window"]["returns"]["ci"], 1, unit="")
    d = rr["window"]["delay_mean_h"]
    A["P2A-LLE-RR-DELAY"], A["P2A-LLE-RR-DELAY-CI"] = h_(d["diff"]["mean"], 2, sign=True), cih(d["diff"])
    check(d["diff"]["ci"][0] > 0, "every isolation followed by a return costs delay")
    A["P2A-LLE-PLAIN"], A["P2A-LLE-RR-MEAN"] = h_(d["plain_mean"]), h_(d["mean"])
    A["P2A-LLE-RR-PCT"] = pc(d["diff"]["mean"] / d["plain_mean"], 0)
    d = rr["window"]["urgent_delay_mean_h"]["diff"]
    A["P2A-LLE-RR-URGENT"], A["P2A-LLE-RR-URGENT-CI"] = h_(d["mean"], 1, sign=True), cih(d, 1)
    A["P2A-LLE-RR-URGENT-SEEDS"] = cnt(rr["window"]["urgent_delay_mean_h"]["n_seeds"])
    A["P2A-LLE-RR-LOST-H"] = h_(rr["window"]["return_h"]["mean"], 0)
    A["P2A-LLE-RR-CUT-H"] = h_(rr["window"]["aborted_job_h"]["mean"], 0)
    A["P2A-LLE-RR-RUN-RETURNS"] = cnt(rr["run"]["returns"]["mean"])
    A["P2A-LLE-RR-KM-PCT"] = pc(rr["run"]["km_total"]["diff"]["mean"] / rr["run"]["km_total"]["plain_mean"], 0)
    topj = rr["where"]["top"][0]
    check(topj["job"].startswith("CONSTR>ISRU"), "most cut jobs are trips from the construction site to the oxygen plant")
    A["P2A-LLE-RR-TOP-PCT"] = pc(topj["share"], 0)
    A["P2A-LLE-REPLAY-RETURNS"] = cnt(lle["e54_replay"]["returns_per_seed"])
    check(rr["window"]["returns"]["mean"] < lle["e54_replay"]["returns_per_seed"], "the engine counts fewer returns than the replay")
    check(abs(lle["parameters"]["t_hold_s"] - par["t_hold_s"]) < 1e-9, "the engine control uses the replay's hold time")
    A["P2A-LLE-RR-AUTH"] = cnt(rr["window"]["authorised_jobs"]["mean"])

    # ---- wrong position reports
    import pandas as pd
    t56 = pd.read_csv(os.path.join(B.RES, "table_E56.csv"))

    def e56(setname, det, fault, col="recall", cls="all", rate="1/pair-day"):
        d = t56[(t56["set"] == setname) & (t56["range_class"] == cls) & (t56["detector"] == det) & (t56["rate"] == rate) & (t56["fault"] == fault)]
        if len(d) != 1:
            raise SystemExit(f"table_E56.csv: {len(d)} rows for {setname} {det} {fault}")
        v = float(d.iloc[0][col])
        if not math.isfinite(v):
            raise SystemExit(f"table_E56.csv: {setname} {det} {fault} {col} is not finite")
        return v

    dets = ["chi2_step", "chi2_window", "cusum", "logreg", "net"]
    A["P2A-DET-NET-ALL"], A["P2A-DET-CHI-ALL"] = pc(e56("test", "net", "all"), 0), pc(e56("test", "chi2_step", "all"), 0)
    check(e56("test", "net", "all") > max(e56("test", d_, "all") for d_ in dets if d_ != "net"), "the network finds the largest share of faults on the test set")
    best_drift = max(e56("test", d_, "drift") for d_ in dets)
    A["P2A-DET-DRIFT-MISSED"] = pc(1 - best_drift, 0)
    A["P2A-DET-NET-DRIFT-S"], A["P2A-DET-CHI-DRIFT-S"] = s_(e56("test", "net", "drift", "delay_median_s")), s_(e56("test", "chi2_step", "drift", "delay_median_s"))
    check(e56("test", "net", "drift", "delay_median_s") < e56("test", "chi2_step", "drift", "delay_median_s"), "the network finds slow drifts sooner than the per-step test")
    A["P2A-DET-NET-JUMP"], A["P2A-DET-CHI-JUMP"] = pc(e56("test", "net", "jump"), 0), pc(e56("test", "chi2_step", "jump"), 0)
    fa_t = {d_: e56("test", d_, "all", "fa_per_pair_day") for d_ in dets}
    fa_o = {d_: e56("ood", d_, "all", "fa_per_pair_day") for d_ in dets}
    check(all(fa_o[d_] > 10 * fa_t[d_] for d_ in dets), "out of distribution every detector's false-alarm rate rises more than tenfold")
    A["P2A-DET-FA-NET-TEST"], A["P2A-DET-FA-NET-OOD"] = num(fa_t["net"], 2), num(fa_o["net"], 0)
    A["P2A-DET-FA-CHI-TEST"], A["P2A-DET-FA-CHI-OOD"] = num(fa_t["chi2_step"], 2), num(fa_o["chi2_step"], 0)
    A["P2A-DET-FA-CLASSIC-LO"] = num(min(fa_o[d_] for d_ in ("chi2_step", "chi2_window", "cusum")), 0)
    A["P2A-DET-FA-CLASSIC-HI"] = num(max(fa_o[d_] for d_ in ("chi2_step", "chi2_window", "cusum")), 0)
    A["P2A-DET-FA-CHI-FOLD"] = cnt(round(fa_o["chi2_step"] / fa_t["chi2_step"], -2))
    A["P2A-DET-FA-NET-FOLD"] = num(fa_o["net"] / fa_t["net"], 0)
    reset = [e56("ood_recalibrated", d_, f_) for d_ in dets for f_ in ("jump", "drift")]
    A["P2A-DET-RESET-LO"], A["P2A-DET-RESET-HI"] = pc(min(reset), 0), pc(max(reset), 0)
    check(max(reset) < 0.05, "with thresholds reset no detector finds the small faults")
    A["P2A-DET-N-FAULTS"] = cnt(e56("test", "net", "jump", "n_events"))
    e55 = jl("E55_integrity.json")
    rule_t, rule_o = e55["integrity"]["sets"]["test"]["3of5@0.001"], e55["integrity"]["sets"]["ood"]["3of5@0.001"]
    A["P2A-RULE-FA-TEST"], A["P2A-RULE-FA-OOD"] = num(rule_t["fa_per_pair_day"], 2), num(rule_o["fa_per_pair_day"], 0)
    A["P2A-RULE-RECALL"] = pc(rule_t["per_type"]["all"]["recall"], 0)
    cons = [x for x in e55["consensus"]["cells"] if x["F"] >= x["f"]]
    check(all(x["safe_share"] == 1.0 for x in cons), "the trimmed mean never left the honest range while its parameter covered the faulty rovers")
    A["P2A-AGREE-MAX"] = pc(max(x["agreement_share"] for x in cons), 0)
    check(not bool(e55["h16"]["supported"]), "the agreement expectation is not supported as written")
    par56 = jl("E56_integrity.json")
    A["P2A-DET-PARAMS"] = cnt(sum(int(layer["params"]) for layer in par56["model"]["architecture"]))

    # ---- the landing rule on NASA's numbers (E62, the closure experiment of the companion work): one limits sentence.
    # The cell without lift-off windows is rule R5 exactly as Phases 5 and 6 ran it (BACKEND, 5 December 2026).
    e62 = jl("E62_closures.json")
    r5 = [x for x in e62["cells"] if x["key"] == "MB-1;rule=radius;R=1000;T=x1;no_liftoffs"]
    if len(r5) != 1:
        raise SystemExit(f"E62 cell of rule R5 as run in Phases 5 and 6: {len(r5)} rows")
    drv, allst = r5[0]["direct_path_steps_driving"]["mean"], r5[0]["direct_path_steps"]["mean"]
    tr = [x for x in e62["cells"] if x["key"] == "MB-1;rule=terrain;band=0-6;T=x1"]
    check(len(tr) == 1 and tr[0]["direct_path_steps_driving"]["mean"] == 0 and drv > 0.5 * allst,
          "under the radius rule most steps with a direct path are vehicles driving in the window, and none under the rule that leaves before it")
    A["P2A-R5-DRIVING"], A["P2A-R5-STEPS"], A["P2A-R5-SEEDS"] = num(drv, 0), num(allst, 0), cnt(r5[0]["n"])

    # ---- the verification suite
    _d, vrows = B.vv5_load("P2", check)
    ran = [x for x in vrows if not x.get("skipped")]
    A["P2A-VV-N"], A["P2A-VV-PASSED"] = cnt(len(vrows)), cnt(sum(1 for x in ran if x.get("passed")))
    A["P2A-VV-FAILED"], A["P2A-VV-SKIPPED"] = words(sum(1 for x in ran if not x.get("passed"))), words(len(vrows) - len(ran))

    if broken:
        raise SystemExit("the article's wording is contradicted by the data:\n  - " + "\n  - ".join(broken))
    none = [k for k, v in A.items() if v is None]
    if none:
        raise SystemExit(f"article values with no source key: {none}")
    bad = [k for k, v in A.items() if re.search(r"\b(nan|inf|None)\b", v)]
    if bad:
        raise SystemExit(f"non-finite article values: {bad}")
    return A


def values(allow_pending):
    r = B.R()
    V, _tables, _figs, pending = B.values(r, allow_pending)
    A = article_values(r, V)
    clash = set(A) & set(V)
    if clash:
        raise SystemExit(f"article values shadow the report's: {sorted(clash)}")
    V = dict(V)
    V.update(A)
    return V, pending


ARTICLE = AB.Article(
    here=HERE, title=TITLE, short_name="rules_of_the_road",
    parts=["part1_front.html", "part2_related.html", "part3_methods.html", "part4_results.html", "part5_back.html"],
    values=values, references=references, figures_script="figures.py")

if __name__ == "__main__":
    AB.main(ARTICLE)
