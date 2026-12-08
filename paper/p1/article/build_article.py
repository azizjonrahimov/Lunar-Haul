"""Build the article edition of P1, "Working Together Without Earth" (paper/ARTICLE_FORMAT.md).

    .venv/Scripts/python paper/p1/article/build_article.py [--no-pdf] [--no-figures] [--allow-pending] [--preview DIR]

The numbers are those of the extended report: this script imports paper/p1/build_p1.py and calls its R (the results
files) and values() (every {{P1-...}} value, with its checks of direction), so nothing is copied from values.json and
nothing is typed. Importing build_p1 has no side effect beyond adding the repository root to sys.path: it reads and
writes nothing until build() is called, and build() is not called here.

The article needs some values that the report prints only inside longer sentences (which carry the report's own
section and table numbers). `article_values` computes those, as {{P1A-...}}, from the same results files through the
same R, the same row labels (build_p1.LABELS) and the same number formats; each is checked against the direction the
article's wording asserts, and the build stops if a check fails.

References: the entries of paper/p1/NOTES.md (the extended report's list), cited by their number there, e.g.
[[cite:82,83]]; article_build renumbers them in order of first citation. One entry is cited by the article only
(key clps2): it is in the same file under "Article edition", with a key in place of a number so that the report's
list does not print it. NOTES.md beside this file says what was read of every entry.
"""
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
P1 = os.path.dirname(HERE)
PAPER = os.path.dirname(P1)
ROOT = os.path.dirname(PAPER)
sys.path.insert(0, PAPER)
sys.path.insert(0, P1)
import article_build as AB  # noqa: E402
import build_p1 as B  # noqa: E402  (the extended report's build: R, values, the formats; nothing runs on import)

TITLE = ("Working Together Without Earth: Job Sharing, Team Lifts, Learned Bidding and a Message Protocol for Lunar "
         "Robots of Different Owners")
ARTICLE_ONLY = ("clps2",)       # entries of paper/p1/NOTES.md with a key in place of a number: cited by the article only


# an entry that names another entry by the report's number: reworded, because the article renumbers its references
INTERNAL = {"54": [("of [43]", "of the first pre-registration")]}


def references():
    """key -> html of the entry: the numbered entries of paper/p1/NOTES.md, formatted as build_p1.references does."""
    notes = open(os.path.join(P1, "NOTES.md"), encoding="utf-8").read()
    out = {}
    keys = "|".join(("\\d+",) + ARTICLE_ONLY)
    for m in re.finditer(r"^\[(%s)\]\s+(.+?)(?=\n\n|\n\[\d+\]|\Z)" % keys, notes, re.S | re.M):
        txt = html.escape(" ".join(m.group(2).split()), quote=False)
        txt = re.sub(r"\s*\((MOA|VCI|PWG|R1|added by LEAD|N03|N04)[^)]*\)\s*$", "", txt)   # the note's grade
        txt = re.sub(r"\s*\(R1 \[\d+\]\)\s*$", "", txt)
        txt = re.sub(r"\*(.+?)\*", r"<i>\1</i>", txt)
        txt = txt.replace("`", "")
        txt = re.sub(r"(https?://[^\s<]+?)([.,;]?)(?=\s|$)", lambda u: f'<a href="{u.group(1)}">{u.group(1)}</a>{u.group(2)}', txt)
        for old, new in INTERNAL.get(m.group(1), []):
            if old not in txt:
                raise SystemExit(f"paper/p1/NOTES.md entry {m.group(1)}: {old!r} not found (INTERNAL in build_article.py)")
            txt = txt.replace(old, new)
        out[m.group(1)] = txt
    if len(out) < 50:
        raise SystemExit("paper/p1/NOTES.md: fewer than 50 numbered references found")
    for k in ARTICLE_ONLY:
        if k not in out:
            raise SystemExit(f"paper/p1/NOTES.md has no entry [{k}] (section 'Article edition')")
    return out


def article_values(r, V):
    """The {{P1A-...}} values: read from the results files through build_p1's R, formatted with its formats."""
    num, h_, pc, sh, ci_h, ci_abs, words, MINUS, NB = B.num, B.h_, B.pc, B.sh, B.ci_h, B.ci_abs, B.words, B.MINUS, B.NB
    A = {}
    broken = []

    def check(cond, claim):
        if not cond:
            broken.append(claim)

    def jl(name):
        with open(os.path.join(B.RES, name), encoding="utf-8") as f:
            return json.load(f)

    def ci2(lo, hi, nd=1, unit="h"):
        return f"{num(lo, nd)} to {num(hi, nd)}{NB}{unit}" if unit else f"{num(lo, nd)} to {num(hi, nd)}"

    M = "atc_urgent_wait_mean_cens_h"

    # ---- the main comparison at 60 % load
    p = r.pair("H1", B.LOAD_HEAVY)
    check(p["hi"] < 0, "pooling cuts the urgent wait at 60 % load")
    A["P1A-H1-DIFF-60"], A["P1A-H1-CI-60"] = h_(-p["mean"], 0), ci_abs(p, 0)
    p = r.pair("H4_LIN", B.LOAD_HEAVY)
    check(p["hi"] < 0, "the linear bids cut the urgent wait at 60 % load")
    A["P1A-H4-LIN-DIFF-60"], A["P1A-H4-LIN-CI-60"] = h_(-p["mean"]), ci_abs(p)
    A["P1A-H4-LIN-PCT-60"] = pc(-100 * p["mean"] / p["b_mean"])
    p = r.pair("H4_MLP", B.LOAD_HEAVY)
    check(p["lo"] <= 0 <= p["hi"], "the network's difference at 60 % load includes zero")
    A["P1A-H4-MLP-DIFF-60"], A["P1A-H4-MLP-CI-60"] = h_(p["mean"]), ci_h(p["lo"], p["hi"])
    for load in (B.LOAD_LIGHT, B.LOAD_MAIN):
        p = r.pair("H4_MLP", load)
        check(p["lo"] <= 0 <= p["hi"], f"the network's difference at {load} % load includes zero")
    A["P1A-AUCTION-URGENT-30"] = h_(r.reg("auction", B.LOAD_MAIN)[M + "_v1"])
    A["P1A-N-BOOT"] = num(r.fit("bootstrap"))
    holm = r.fit("holm", "adjusted_p")
    A["P1A-H6-PHOLM"] = B.pfmt(holm[B.LABELS["holm_H6"]])
    A["P1A-H4-MLP-PHOLM"] = B.pfmt(holm[B.LABELS["holm_H4_MLP"]])
    check(holm[B.LABELS["holm_H4_MLP"]] > 0.05, "the network's Holm-adjusted p is above 0.05")
    q8 = r.pair("H2_relay08", B.LOAD_MAIN)
    check(q8["lo90"] > 0.1 * q8["b_mean"], "the 80 % relay's 90 % interval lies outside the 10 % margin")
    l10 = r.pair("H4_LIN", B.LOAD_LIGHT)
    check(l10["lo"] < 0 < l10["hi"], "at light load the linear model's interval includes zero")
    check(r.pair("H2_plan", B.LOAD_MAIN)["mean"] < 0.25 * r.pair("H2_pooled", B.LOAD_MAIN)["mean"], "planning ahead recovers most of the loss")
    p = r.pair("H3a", B.LOAD_MAIN)
    check(p["lo90"] < -0.1 * p["b_mean"] or p["hi90"] > 0.1 * p["b_mean"], "the auction's 90 % interval reaches past the margin")
    check(p["lo90"] <= 0 <= p["hi90"], "the auction's 90 % interval includes zero")

    # ---- control (a): the marketplace given the auction's return move
    a = jl("B117a_oracle_rally.json")
    pa = a["pairs_urgent_wait_h"]
    c = pa["C_AUCTION - O + rally (unheard)"]
    check(c["ci"][0] <= 0 <= c["ci"][1], "auction minus marketplace-with-the-move includes zero")
    check(abs(c["ci90"][0]) < float(V_num(V["P1-H2-MARGIN"])) and abs(c["ci90"][1]) < float(V_num(V["P1-H2-MARGIN"])),
          "the control's 90 % interval lies inside the 10 % margin")
    A["P1A-CTRL-MOVE-DIFF"] = h_(c["mean"], 2, sign=True)
    A["P1A-CTRL-MOVE-CI"] = ci_h(c["ci"][0], c["ci"][1], 2)
    A["P1A-CTRL-MOVE-CI90"] = ci_h(c["ci90"][0], c["ci90"][1], 2)
    c = pa["O + rally (unheard) - O_ORACLE"]
    check(c["ci"][0] <= 0 <= c["ci"][1], "the move's own effect on the marketplace includes zero")
    A["P1A-MOVE-EFFECT"], A["P1A-MOVE-EFFECT-CI"] = h_(c["mean"], 2), ci_h(c["ci"][0], c["ci"][1], 2)
    A["P1A-RETURNS-AUCTION"] = num(a["cells"]["C_AUCTION"]["atc_rallies"])
    A["P1A-RETURNS-O"] = num(a["cells"]["O + rally (unheard)"]["atc_rallies"])
    A["P1A-CTRL-O-MOVE-WAIT"] = h_(a["cells"]["O + rally (unheard)"][M], 2)
    check(a["reproduces_E40_runs"]["O_ORACLE"]["max_abs_diff"][M] == 0 and a["reproduces_E40_runs"]["C_AUCTION"]["max_abs_diff"][M] == 0,
          "control (a) reproduces the stored cells exactly")

    # ---- message loss, bundle depth, range and the lost-link rule
    names = {"C_LEADER": "LEADER", "C_AUCTION": "AUCTION", "C_LEARNED_MLP": "MLP", "C_LEARNED_LIN": "LIN"}
    for code, short in names.items():
        A[f"P1A-LOSS0-{short}"] = h_(r.cell41(f"{code} loss 0")[M])
        q = r.pair41(f"{code} loss 0.4 - {code} loss 0")
        A[f"P1A-LOSS40-ADD-{short}"], A[f"P1A-LOSS40-ADD-{short}-CI"] = h_(q["mean"]), ci_h(q["lo"], q["hi"])
        if short != "LEADER":
            check(q["lo"] > 0, f"loss 0.40 adds urgent wait for {code}")
        else:
            check(q["lo"] <= 0 <= q["hi"], "loss 0.40 adds nothing measurable for the leader")
    q = r.pair41("C_LEARNED_LIN loss 0 - O_ORACLE")
    check(q["hi"] < 0, "at no loss the linear bids wait less than the marketplace")
    A["P1A-LIN-BELOW-O-LOSS0"], A["P1A-LIN-BELOW-O-LOSS0-CI"] = h_(-q["mean"]), ci_abs(q)
    for code in ("C_AUCTION", "C_LEARNED_MLP"):
        check(r.pair41(f"{code} loss 0.4 - O_ORACLE")["lo"] > 0, f"{code} is above the marketplace at loss 0.40")
    for code in ("C_LEADER", "C_LEARNED_LIN"):
        q = r.pair41(f"{code} loss 0.4 - O_ORACLE")
        check(q["lo"] <= 0 <= q["hi"], f"{code} is level with the marketplace at loss 0.40")
    q = r.pair41("H3c: C_LEADER - C_AUCTION, loss 0.4")
    check(q["hi"] < 0, "the leader is faster than the auction at loss 0.40")
    A["P1A-LEADER-FASTER-40"], A["P1A-LEADER-FASTER-40-CI"] = h_(-q["mean"]), ci_abs(q)
    for d in (2, 5):
        for loss, tag in (("0.25", "25"), ("0.4", "40")):
            q = r.pair41(f"C_AUCTION depth {d} loss {loss} - C_AUCTION loss {loss}")
            check(q["lo"] > 0, f"depth {d} is worse than depth 1 at loss {loss}")
            A[f"P1A-DEPTH{d}-{tag}"], A[f"P1A-DEPTH{d}-{tag}-CI"] = h_(q["mean"]), ci_h(q["lo"], q["hi"])
    b = jl("B117b_depth_loss0.json")
    check(bool(b["repeated_E41_cells_reproduce"]), "control (b) reproduces the stored cells exactly")
    for d in (2, 5):
        q = b["depth_minus_depth1"][M][f"depth {d} - depth 1, loss 0"]
        check(q["lo"] > 0, f"depth {d} costs urgent wait with no message lost")
        A[f"P1A-DEPTH{d}-0"], A[f"P1A-DEPTH{d}-0-CI"] = h_(q["mean"]), ci_h(q["lo"], q["hi"])
    q = b["part_due_to_loss"]["depth 5, loss 0.4"]
    check(q["lo"] > 0, "loss adds to the depth-5 penalty at loss 0.40")
    A["P1A-DEPTH5-40-LOSSPART"], A["P1A-DEPTH5-40-LOSSPART-CI"] = h_(q["mean"]), ci_h(q["lo"], q["hi"])
    for key in ("depth 2, loss 0.25", "depth 2, loss 0.4", "depth 5, loss 0.25"):
        check(b["part_due_to_loss"][key]["lo"] <= 0 <= b["part_due_to_loss"][key]["hi"], f"the part due to loss includes zero at {key}")
    stale = [b["cells"][f"C_AUCTION depth 5 loss {t}"]["atc_claims_stale"] for t in ("0", "0.25", "0.4")]
    A["P1A-STALE-D5"] = B.rng_txt(stale, lambda v: num(v))
    q = r.pair41("C_AUCTION range perfect - C_AUCTION loss 0.1")
    check(q["lo"] <= 0 <= q["hi"], "a radio that reaches every robot changes nothing measurable")
    A["P1A-RANGE-PERFECT"], A["P1A-RANGE-PERFECT-CI"] = h_(q["mean"]), ci_h(q["lo"], q["hi"])
    for rng in ("2 km", "10 km"):
        q = r.pair41(f"C_AUCTION range {rng} - C_AUCTION loss 0.1")
        check(abs(q["mean"]) < 0.5 and q["lo"] <= 0 <= q["hi"], f"range {rng} changes nothing measurable")
    on, off = r.cell41("C_AUCTION loss 0.1"), r.cell41("C_AUCTION rally off")
    A["P1A-OUT-SHARE-ON"], A["P1A-OUT-SHARE-OFF"] = sh(on["atc_robots_out_share"], 1), sh(off["atc_robots_out_share"], 1)
    check(off["atc_robots_out_share"] > 5 * on["atc_robots_out_share"], "without the lost-link rule most robot-time is out of reach")
    check(off[M] > 50 * on[M], "without the lost-link rule the urgent wait rises by orders of magnitude")

    # ---- control (c): the ablation and the tuned hand-built rule
    c = jl("B117c_bid_ablation.json")
    check(bool(c["references_reproduce_cached_eval_runs"]), "control (c) reproduces the evaluation's runs")
    ab, th = c["ablation_30"], c["tuned_hand"]
    s = ab["slack_d"]
    check(s["minus_linear"]["ci"][0] > 0, "removing the slack weight raises the wait")
    check(s["minus_hand"]["ci"][0] <= 0 <= s["minus_hand"]["ci"][1], "without the slack weight no gain over hand-built bids is left")
    A["P1A-ABL-SLACK"], A["P1A-ABL-SLACK-CI"] = h_(s["minus_linear"]["mean"], 2), ci_h(*s["minus_linear"]["ci"], 2)
    A["P1A-ABL-SLACK-VS-HAND"] = h_(s["minus_hand"]["mean"], 2, sign=True)
    A["P1A-ABL-SLACK-VS-HAND-CI"] = ci_h(*s["minus_hand"]["ci"], 2)
    s = ab["prio"]["minus_linear"]
    check(s["ci"][0] > 0, "removing the priority weight raises the wait")
    A["P1A-ABL-PRIO"], A["P1A-ABL-PRIO-CI"] = h_(s["mean"], 2), ci_h(*s["ci"], 2)
    s = ab["landing"]["minus_linear"]
    check(s["ci"][1] < 0, "removing the landing weight lowers the wait")
    A["P1A-ABL-LANDING"], A["P1A-ABL-LANDING-CI"] = h_(-s["mean"], 2), ci_h(-s["ci"][1], -s["ci"][0], 2)
    same = [k for k, v in ab.items() if v["minus_linear"]["mean"] == 0 and v["minus_linear"]["ci"] == [0, 0]]
    clear = [k for k, v in ab.items() if not (v["minus_linear"]["ci"][0] <= 0 <= v["minus_linear"]["ci"][1])]
    check(sorted(clear) == ["landing", "prio", "slack_d"], "three weights have an interval clear of zero")
    A["P1A-ABL-N-NOCHANGE"] = words(len(same))
    A["P1A-ABL-N-INCLUDES-ZERO"] = words(len(ab) - len(same) - len(clear))
    A["P1A-HAND-30"], A["P1A-LIN-30"] = h_(c["urgent_wait_h_30"]["hand"], 2), h_(c["urgent_wait_h_30"]["linear"], 2)
    t30, t60 = th["load_30"], th["load_60"]
    check(t30["tuned_minus_hand"]["ci"][1] < 0 and t30["linear_minus_tuned"]["ci"][0] > 0,
          "at 30 % load the tuned rule beats the rule as written and the linear bids")
    check(t60["tuned_minus_hand"]["ci"][1] < 0 and t60["linear_minus_tuned"]["ci"][1] < 0,
          "at 60 % load the tuned rule beats the rule as written and stays behind the linear bids")
    A["P1A-TUNED-30"] = h_(t30["urgent_wait_h"], 2)
    A["P1A-TUNED-VS-HAND-30"] = h_(-t30["tuned_minus_hand"]["mean"], 2)
    A["P1A-TUNED-VS-HAND-30-CI"] = ci_h(-t30["tuned_minus_hand"]["ci"][1], -t30["tuned_minus_hand"]["ci"][0], 2)
    A["P1A-TUNED-VS-LIN-30"] = h_(t30["linear_minus_tuned"]["mean"], 2)
    A["P1A-TUNED-VS-LIN-30-CI"] = ci_h(*t30["linear_minus_tuned"]["ci"], 2)
    A["P1A-TUNED-60"], A["P1A-HAND-60"], A["P1A-LIN-60"] = (h_(t60["urgent_wait_h"]), h_(t60["hand_h"]), h_(t60["linear_h"]))
    A["P1A-TUNED-VS-HAND-60"] = h_(-t60["tuned_minus_hand"]["mean"])
    A["P1A-TUNED-VS-HAND-60-CI"] = ci_h(-t60["tuned_minus_hand"]["ci"][1], -t60["tuned_minus_hand"]["ci"][0])
    A["P1A-LIN-AHEAD-60"] = h_(-t60["linear_minus_tuned"]["mean"])
    A["P1A-LIN-AHEAD-60-CI"] = ci_h(-t60["linear_minus_tuned"]["ci"][1], -t60["linear_minus_tuned"]["ci"][0])
    A["P1A-TUNED-CREDIT-URGENT"], A["P1A-TUNED-CREDIT-NORMAL"] = h_(th["params"]["w_p1"]), h_(th["params"]["w_p2"])
    A["P1A-TUNED-CREDIT-AGE"], A["P1A-TUNED-SCALE"] = h_(th["params"]["w_age"], 3), num(th["params"]["vot_scale"], 2)
    check(th["params"]["w_p1"] > 6 and th["params"]["w_age"] < 0.08 and th["params"]["vot_scale"] > 1,
          "the tuned rule raises the urgent credit and the scale and lowers the credit for age")

    # ---- team lifts
    for share, tag in (("10", "10"), ("25", "25")):
        any_c = r.fit("E42", "cells")[f"C_AUCTION team {share} any loss 0.1"]
        A[f"P1A-TEAM-ITEMS-{tag}"] = num(any_c["p5_team_items"], 1)
        # the shares are means over runs of each run's share, as the report prints them (the pair's b_mean is the
        # same-owner side)
        q = r.pair("H6_team_items", B.LOAD_MAIN, team=share, loss="0.1")
        A[f"P1A-TEAM-SAME-{tag}"] = sh(q["b_mean"])
        A["P1A-TEAM-N"] = num(q["n"])
        A[f"P1A-TEAM-ANY-{tag}"] = sh(q["b_mean"] + q["mean"])
        check(q["lo"] > 0, f"cross-owner pairs deliver more team items at team share {share}")
        A[f"P1A-TEAM-DIFF-{tag}"] = num(100 * q["mean"])
        A[f"P1A-TEAM-DIFF-{tag}-CI"] = ci2(100 * q["lo"], 100 * q["hi"], 0, "")
        q = r.pair("H6", B.LOAD_MAIN, team=share, loss="0.1")
        check(q["lo"] > 0, f"cross-owner pairs raise the delivered share of mass at team share {share}")
        A[f"P1A-TEAM-MASS-{tag}"] = num(100 * q["mean"], 1)
        A[f"P1A-TEAM-MASS-{tag}-CI"] = ci2(100 * q["lo"], 100 * q["hi"], 1, "")
        for loss in ("0.25", "0.4"):
            check(r.pair("H6_team_items", B.LOAD_MAIN, team=share, loss=loss)["lo"] > 0, f"the gain holds at loss {loss}")
    cells = r.fit("E42", "cells")
    for loss, tag in (("0.1", "10"), ("0.25", "25"), ("0.4", "40")):
        A[f"P1A-FAILED-WITH-{tag}"] = num(cells[f"C_AUCTION team 25 any loss {loss}"]["atc_failed_meetings"], 1)
        A[f"P1A-FAILED-WITHOUT-{tag}"] = num(cells[f"C_AUCTION team 25 any loss {loss} no commit"]["atc_failed_meetings"], 1)
    pp = r.p
    for loss, tag in (("0.25", "25"), ("0.4", "40")):
        d = pp[(pp["comparison"] == f"H6 commit step: with - without, team 25, loss {loss}") & pp["valid"].astype(bool)]
        fm = d[d["metric"] == "atc_failed_meetings"].iloc[0]
        uw = d[d["metric"] == M].iloc[0]
        check(fm["hi"] < 0, f"the commit step cuts failed meetings at loss {loss}")
        check(uw["lo"] > 0, f"the commit step costs urgent wait at loss {loss}")
        A[f"P1A-COMMIT-CUT-{tag}"] = num(-fm["mean"], 1)
        A[f"P1A-COMMIT-CUT-{tag}-CI"] = ci2(-fm["hi"], -fm["lo"], 1, "")
        A[f"P1A-COMMIT-PRICE-{tag}"], A[f"P1A-COMMIT-PRICE-{tag}-CI"] = h_(uw["mean"]), ci_h(uw["lo"], uw["hi"])
    for loss in ("0.1", "0.25", "0.4"):
        check(cells[f"C_AUCTION team 25 any loss {loss} arbitrated (exploratory)"]["atc_failed_meetings"] == 0,
              "the base-arbitrated variant has no failed meetings")

    # ---- the protocol: bytes and the replay
    p6 = B.P6()
    spread = p6.row53("spread", "on", 1.0, 20)
    A["P1A-SPREAD-REACH-20"] = sh(spread["reachable_share"])
    A["P1A-SPREAD-LOAD-20"] = B.kbps(spread["busiest_link_kbps_p95"])
    check(spread["reachable_share"] < 2 / 3, "fewer than two spread rovers in three have a path to the base at a fleet of 20")
    s1 = p6.v02["driving_split"]["status_intent_at_1hz"]["lrip"]["sources_20_rovers_kbps"]
    check(s1 > min(p6.e53["channels_kbps"].values()), "with status and intent at 1 Hz the 20 rovers exceed the channel")
    A["P1A-STATUS-1HZ-20"] = B.kbps(s1, 2)
    A["P1A-LOAD-40-1HZ"] = B.kbps(p6.row53("fleet", "on", 1.0, 40)["busiest_link_kbps_p95"], 1)
    sizes = p6.e53["sizes"]
    A["P1A-SIZE-MIN"] = B.nbytes(min(v["default"] for k, v in sizes.items() if k != "CAP_MANIFEST"))
    A["P1A-SIZE-MAX-MAC"] = B.nbytes(max(v["default"] for k, v in sizes.items() if v["default"] == v["mac8"]))
    e54 = p6.e54
    # the companion paper P3 quotes the traffic of version 0.1 of the protocol; this article quotes version 0.2
    v01, v02 = p6.e53_v01["h13"]["at_1hz_kbps_p95"], p6.e53["h13"]["at_1hz_kbps_p95"]
    check(v02 > v01, "the heartbeat's declaration raises the load from version 0.1 to version 0.2")
    A["P1A-E53-V01-1HZ"] = f"{num(v01, 2)}{NB}kbit/s"
    r25 = {x["protocol"]: x for x in e54["rows"] if abs(x["loss"] - 0.25) < 1e-9}
    A["P1A-E54-AWARDS"] = num(r25["drop_retry"]["award_n"])
    for loss, tag in ((0.1, "10"), (0.25, "25"), (0.4, "40")):
        rows = {x["protocol"]: x for x in e54["rows"] if abs(x["loss"] - loss) < 1e-9}
        A[f"P1A-E54-LOST-DR-{tag}"] = num(rows["drop_retry"]["award_lost"])
        A[f"P1A-E54-LOST-SF-{tag}"] = num(rows["sf"]["award_lost"])
        check(rows["sf_ll"]["award_lost"] == 0, f"no award is lost with the return to the last link point at loss {loss}")
        check(rows["sf"]["award_lost"] <= rows["drop_retry"]["award_lost"], f"store and forward loses no more awards at loss {loss}")
    A["P1A-E54-REPORTS-DR"] = sh(r25["drop_retry"]["task_state_lost_share"])
    A["P1A-E54-REPORTS-SF"] = sh(r25["sf"]["task_state_lost_share"], 1)
    check(r25["sf"]["task_state_delay_mean_s"] > 10 * r25["drop_retry"]["task_state_delay_mean_s"] / 2, "store and forward delivers end-of-job reports late")
    cap = r25["drop_retry"]["award_n"] * 0.25 ** e54["parameters"]["max_tries"]      # all tries lost, at loss 0.25
    check(0.5 * r25["drop_retry"]["award_lost"] < cap <= r25["drop_retry"]["award_lost"],
          "most of drop and retry's lost awards are its tries all being lost")
    A["P1A-E54-CAP-EXPECTED"] = num(cap, 1)
    d = e54["h14"]["difference_sf_ll_minus_drop_retry"]
    check(d["ci"][1] < 0, "store and forward with the return loses fewer jobs than drop and retry")
    A["P1A-E54-DIFF"], A["P1A-E54-DIFF-CI"] = num(-d["mean"], 2), ci2(-d["ci"][1], -d["ci"][0], 2, "")
    par = e54["parameters"]
    A["P1A-E54-TRIES"], A["P1A-E54-RETRY-S"] = words(par["max_tries"]), B.secs(par["retry_s"])
    A["P1A-E54-LEASE-MIN"] = f"{num(par['lease_s'] / 60)}{NB}min"
    A["P1A-E54-CUSTODY-S"] = B.secs(par["custody_timer_s"])
    A["P1A-E54-HOLD-MIN"] = f"{num(par['t_hold_s'] / 60)}{NB}min"
    A["P1A-E54-JOBS-SEED"], A["P1A-E54-RES-SEED"] = num(e54["jobs_per_seed"]), num(e54["reservations_per_seed"])
    A["P1A-E54-SEEDS"] = num(len(e54["seeds"]))
    A["P1A-E54-UNCONFIRMED"] = num(r25["sf"]["stuck_reservations"])
    A["P1A-E54-RES-ALL"] = num(round(e54["reservations_per_seed"] * len(e54["seeds"])))
    A["P1A-E54-UNCONFIRMED-H"] = h_(r25["sf"]["stuck_hours"], 0)
    A["P1A-E54-DRIVE-LINKED"] = sh(e54["link_shares"]["linked_share_driving_time"])
    # signed custody receipts replayed on the same month (a description registered before its runs; B-132)
    cu = jl("E66_custody.json")
    cdc = cu["forecast_item7"]["d_by_cell"]
    check(cu["status"].startswith("a description") and len(cu["seeds"]) == len(e54["seeds"])
          and cu["pins"]["pin1_seeds_equal_to_e54_stored_cells"] == cu["pins"]["pin2_seeds_passed"] == len(cu["seeds"]),
          "the custody replay is a description on the lost-link replay's seeds, held to its stored month on every seed")
    check(not any(v["proof_of_delivery_sooner_than_task_state"] for v in cdc.values()),
          "in no cell of the custody replay does a proof of delivery reach the base sooner than the end-of-job report")
    check(all(cdc[f"sf_ll@{l}"]["a_holds"] for l in cu["losses"]),
          "with the lost-link rule a proof of delivery takes the same time as the end-of-job report at every loss")
    cll = next(c for c in cu["cells"] if c["transport"] == "sf_ll" and abs(c["loss"] - 0.25) < 1e-9)
    A["P1A-CUST-KB"] = f"{num(cu['load']['bytes_item_messages']['mean'] / 1000.0, 1)}{NB}kB"
    A["P1A-CUST-POD-S"] = B.secs(cll["site"]["pod"]["delay_mean_s"]["mean"], 1)
    A["P1A-CUST-TS-S"] = B.secs(cll["e54_same_cell"]["task_state"]["delay_mean_s"]["mean"], 1)

    # ---- the re-run on NASA's Moon Base numbers (E63; reported in the companion paper P3, quoted here in one paragraph)
    e63 = jl("E63_moon_base.json")
    check(e63.get("complete") is True and not e63["missing_cells"], "the Moon Base results file is complete")
    packs = ("MB-1", "MB-2", "MB-3")
    for i, pk in enumerate(packs, 1):
        mi, mr = e63["pairs"][pk]["marketplace_minus_inhouse"], e63["pairs"][pk]["marketplace_minus_random"]
        check(mi["hi"] < 0, f"on NASA's numbers the marketplace waits less than in-house fleets ({pk})")
        check(mr["hi"] > 0, f"on NASA's numbers the marketplace is not faster than random allocation ({pk})")
        A[f"P1A-MB{i}-MR"] = f"{h_(mr['diff'], 1, sign=True)} (95{NB}% interval {num(mr['lo'], 1, sign=True)} to {num(mr['hi'], 1, sign=True)}{NB}h)"
    seeds = {x["n"] for x in e63["cells"] if x["rule"] in ("marketplace", "random", "inhouse")}
    check(len(seeds) == 1, "the Moon Base cells of the three rules have the same number of seeds")
    A["P1A-MB-SEEDS"] = num(seeds.pop())
    mbr = B.pd.read_csv(os.path.join(B.RES, "E63_runs.csv"), usecols=["pack", "rule", "utilisation"])
    mbu = mbr[mbr["rule"].isin(["inhouse", "random", "pooled_greedy", "batched", "marketplace"])].groupby(["pack", "rule"])["utilisation"].mean()
    check(float(mbu.max()) < 0.01, "the Moon Base fleets are idle more than 99 % of the year under every rule")
    e40u = B.pd.read_csv(os.path.join(B.RES, "E40_runs.csv"), usecols=["load", "utilisation"]).groupby("load")["utilisation"].mean()
    main_u = float(e40u.loc[B.LOAD_MAIN])
    check(main_u > 10 * float(mbu.max()), "the vehicles of this paper's main load are busy over ten times as much of the year as on NASA's numbers")
    # the safe-return rule on the same scenarios (E65, H22; B-141): the report's values and every one of its checks
    # (build_p1.values_e65), of which the Limitations paragraph prints the verdict and one range
    e65v = {"P1-MB-SEEDS": A["P1A-MB-SEEDS"]}
    B.values_e65(e65v, check)
    A["P1A-E65-REPAIR-COST"] = e65v["P1-E65-REPAIR-COST"]
    A["P1A-UTIL-MAIN"] = sh(main_u, 0)
    # the load at which dispatch starts to matter (E70, B-143; a description registered before its runs): the report's
    # composer runs every check of the paragraph; the article prints the utilisation at the crossover and its load
    e70v = {"P1-MB-UTIL-MAIN": A["P1A-UTIL-MAIN"]}
    B.values_e70(e70v, check)
    _e70 = __import__("json").load(open(os.path.join(B.RES, "E70_load_ladder.json"), encoding="utf-8"))["reading"]
    check(_e70["crossover_m"] == 128, "E70: the marketplace first beats random allocation at 128 times NASA's landings")
    A["P1A-E70-M"] = num(_e70["crossover_m"])
    A["P1A-E70-UTIL"] = sh(_e70["utilisation_at_the_crossover"]["marketplace"]["mean"], 0)

    # ---- the verification suite
    d_, rows = B.vv5_load("P1", check)
    ran = [x for x in rows if not x.get("skipped")]
    A["P1A-VV-N"], A["P1A-VV-PASSED"] = num(len(rows)), num(sum(1 for x in ran if x.get("passed")))
    A["P1A-VV-FAILED"], A["P1A-VV-SKIPPED"] = words(sum(1 for x in ran if not x.get("passed"))), num(len(rows) - len(ran))

    if broken:
        raise SystemExit("the article's wording is contradicted by the data:\n  - " + "\n  - ".join(broken))
    bad = [k for k, v in A.items() if re.search(r"\b(nan|inf|None)\b", v)]
    if bad:
        raise SystemExit(f"non-finite article values: {bad}")
    return A


def V_num(s):
    """The number at the start of a formatted value such as '1.5&nbsp;h' (used only inside a check)."""
    m = re.match(r"(?:&minus;|-)?([\d,]*\.?\d+)", html.unescape(s).replace("−", "-"))
    if not m:
        raise ValueError(f"no number in {s!r}")
    return m.group(1).replace(",", "")


def values(allow_pending):
    r = B.R()
    V, _tables, pending = B.values(r, allow_pending)
    A = article_values(r, V)
    clash = set(A) & set(V)
    if clash:
        raise SystemExit(f"article values shadow the report's: {sorted(clash)}")
    V = dict(V)
    V.update(A)
    return V, pending


ARTICLE = AB.Article(
    here=HERE, title=TITLE, short_name="working_together_without_earth",
    parts=["part1_front.html", "part2_related.html", "part3_methods.html", "part4_results.html", "part5_back.html"],
    values=values, references=references, figures_script="figures.py")

if __name__ == "__main__":
    AB.main(ARTICLE)
