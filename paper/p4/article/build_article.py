"""Build the article edition of P4, "How Much Does Terrain Shield a Moon Base from Landing Ejecta?" (paper/ARTICLE_FORMAT.md).

    .venv/Scripts/python paper/p4/article/build_article.py [--no-pdf] [--no-figures] [--allow-pending] [--preview DIR]
                                                           [--reflow] [--list-literals] [--list-values]

Where the numbers come from. This script reads the results files itself, as P3's article does for its own values; the
extended report (paper/p4/build_p4.py) imports article_values, siting_values and closure_values from here and prints
the same values, so the two editions cannot disagree:
  results/E60_ejecta_shadow.json   final: the map, the checks, the candidate pads, the tables behind H17 and H23
  results/E61_pad_siting.json      pad siting by route distance, berm heights, the engine description (pending until it lands)
  results/E62_closures.json        the closure rules in the engine (pending until it lands)
Every {{P4A-...}} value is computed in `article_values`, with a `check(...)` for every direction or verdict the
wording asserts; the build stops if a check fails. Design constants (the landing circle, the bands, the stand-off) are
read from E60's `parameters` and `definitions`, not typed. paper/p4/build_p4.py is imported for its number formats and
its URL linker only; importing it reads and writes nothing.

Pending values. A value whose results file is absent prints as a visible [[PENDING name]] marker (the name carries no
experiment code, because the format forbids codes in running text). paper/article_build.py refuses a printed marker
unless --allow-pending is given, so the build fails without that flag until E61 and E62 are in. When a file lands:
  E61  the composers below read the keys that tools/moonbase/run_e61.py writes (its table() was read when they were
       written); they have not been run against a real file, so the build prints each value it fills for the first
       time under "filled from a landed file: check";
  E62  no runner existed when this was written and the schema is unknown, so the build stops at each E62 key
       ("landed, composer not written") and names the value it needs. Nothing can be typed by hand.
The figures follow the same rule: figures.py draws a marked pending slot for an E61 or E62 figure only when the file is
absent and --allow-pending is given.

Wording rules of paper/p4/NOTES.md ("Reframe after E60"), checked here before the article is assembled:
  * outside quotation marks a place is never "safe", "shielded from ejecta" or "protected";
  * every paragraph or caption that prints a share of ground ({{P4A-SH-...}}) says what is "not modelled";
  * no long dash.

References: the entries of paper/p4/NOTES.md, cited by their number there ([[cite:8,9]]); article_build renumbers them
in order of first citation. Each entry prints its reading status.
"""
import decimal
import html
import json
import math
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
P4 = os.path.dirname(HERE)
PAPER = os.path.dirname(P4)
ROOT = os.path.dirname(PAPER)
RES = os.path.join(ROOT, "results")
sys.path.insert(0, PAPER)
sys.path.insert(0, P4)
sys.dont_write_bytecode = True          # importing build_p4 must not leave a __pycache__ beside the extended report
import article_build as AB  # noqa: E402
import figstyle  # noqa: E402  (the memory guard before the figure script)
import build_p4 as B  # noqa: E402  (formats and link_urls; nothing runs on import)

TITLE = ("How Much Does Terrain Shield a Moon Base from Landing Ejecta? Direct-Path Maps, Pad Siting and Road "
         "Closures on South-Pole Terrain")
PARTS = ["part1_front.html", "part2_related.html", "part3_methods.html", "part4_results.html", "part5_back.html"]
FILES = {"E60": "E60_ejecta_shadow.json", "E61": "E61_pad_siting.json", "E62": "E62_closures.json"}
num, unit, pc, cnt, MINUS, NB, PCT = B.num, B.unit, B.pc, B.cnt, B.MINUS, B.NB, B.PCT
WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]

# an entry that names another entry by the report's number: reworded, because the article renumbers its references
INTERNAL = {"57": [("with a dated revision (its section 9) made before any hypothesis test was run;",
                    "with a dated revision (its section 9) made before any hypothesis test was run, definitions fixed before each "
                    "experiment (sections 10 and 17) and descriptions added after results and labelled so (sections 16, 18 and 19);")],
            "42": [("Cited through [8].", "Cited through Anderson, Saxena and Metzger (2026).")],
            "43": [("Cited through [8].", "Cited through Anderson, Saxena and Metzger (2026).")]}

# outside quotation marks the text may not say these of a place (paper/p4/NOTES.md, "Reframe after E60")
FORBIDDEN = [(r"\bsafe(?:ly|r|st)?\b", "safe"), (r"\bshielded\s+from\s+(?:the\s+)?ejecta\b", "shielded from ejecta"),
             (r"\bprotected\b", "protected")]


def words(n):
    n = int(n)
    return WORDS[n] if 0 <= n < len(WORDS) else cnt(n)


def Words(n):
    w = words(n)
    return w[0].upper() + w[1:]


def m_(x, nd=0):
    return unit(x, "m", nd)


def share(x, nd=1):
    """A share of ground (0 to 1) in percent; an exact zero prints as 0 %, a small share keeps two decimals."""
    x = float(x)
    if x == 0:
        return f"0{PCT}"
    return pc(x, 2 if x < 0.0005 else nd)


def deg(x, nd=0):
    return f"{num(x, nd)}&deg;"


def load(tag, required=True):
    path = os.path.join(RES, FILES[tag])
    if not os.path.exists(path):
        if required:
            raise SystemExit(f"results file missing: results/{FILES[tag]}")
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------------------------------------------------
# references
# ---------------------------------------------------------------------------------------------------------
def references():
    """key -> html of the entry: the numbered entries of paper/p4/NOTES.md, formatted as build_p4.references does
    (reading status kept and required; the trailing note tag removed)."""
    notes = open(os.path.join(P4, "NOTES.md"), encoding="utf-8").read().split("\n## Reference statistics")[0]
    out = {}
    for m in re.finditer(r"^\[(\d+)\]\s+(.+?)(?=\n\n|\n\[\d+\]|\n## |\Z)", notes, re.S | re.M):
        raw = " ".join(m.group(2).split())
        raw = re.sub(r"\s*\((MB|OWN)[^)]*\)\s*$", "", raw)
        if not any(s in raw for s in B.STATUS_WORDS):
            raise SystemExit(f"paper/p4/NOTES.md entry {m.group(1)} carries no reading status")
        for old, new in INTERNAL.get(m.group(1), []):
            if old not in raw:
                raise SystemExit(f"paper/p4/NOTES.md entry {m.group(1)}: {old!r} not found (INTERNAL in build_article.py)")
            raw = raw.replace(old, new)
        txt = html.escape(raw, quote=False)
        txt = re.sub(r"`([^`]+)`", r"<code>\1</code>", txt)
        txt = re.sub(r"\*(.+?)\*", r"<i>\1</i>", txt)
        txt = B.link_urls(txt)
        if re.search(r"to be fixed|to add|to check|when tagged|to confirm", txt, re.I):
            raise SystemExit(f"reference {m.group(1)} prints a note to the authors")
        out[m.group(1)] = txt
    if len(out) < 50:
        raise SystemExit("paper/p4/NOTES.md: fewer than 50 numbered references found")
    return out


def reading_status():
    """number -> reading status of the entry (for NOTES.md beside this file and the counts the text prints)."""
    notes = open(os.path.join(P4, "NOTES.md"), encoding="utf-8").read().split("\n## Reference statistics")[0]
    out = {}
    for m in re.finditer(r"^\[(\d+)\]\s+(.+?)(?=\n\n|\n\[\d+\]|\n## |\Z)", notes, re.S | re.M):
        raw = " ".join(m.group(2).split())
        found = [(raw.rfind(s), s) for s in B.STATUS_WORDS if s in raw]
        out[m.group(1)] = max(found)[1]
    return out


# ---------------------------------------------------------------------------------------------------------
# pending values: none. The mechanism stays for a later result: a key listed here prints as a visible
# [[PENDING name]] marker until ready(d) says that its value is in the file, and article_build refuses a printed
# marker unless --allow-pending is given.
# ---------------------------------------------------------------------------------------------------------
# key: (experiment, name printed in the marker, what the value is, where it is expected, ready(d), composer(d, e60))
PENDING = {}


def pending_values(e60, allow_pending):
    V, notes = {}, []
    data = {tag: load(tag, required=False) for tag in {v[0] for v in PENDING.values()}}
    for key, (tag, name, what, where, ready, compose) in PENDING.items():
        d = data[tag]
        if d is None or d.get("complete") is False or not ready(d):
            V[key] = f'<span class="pending">[[PENDING&nbsp;{name}]]</span>'
            notes.append(f"{key}: {what} (results/{FILES[tag]}: {where})")
            continue
        V[key] = compose(d, e60)
    return V, notes


# ---------------------------------------------------------------------------------------------------------
# the values of E62 (the terrain closure rule against the radius rule in the engine; H19)
# ---------------------------------------------------------------------------------------------------------
def closure_values(d, E):
    """The {{P4A-CLO-...}} values, from results/E62_closures.json."""
    A, broken = {}, []

    def check(cond, claim):
        if not cond:
            broken.append(claim)

    if not d.get("complete") or d.get("missing"):
        raise SystemExit("results/E62_closures.json is not complete")
    kmh = lambda x, nd=0: f"{num(x, nd)}{NB}km{NB}h"                                            # noqa: E731
    h_ = lambda x, nd=1, sign=False: unit(x, "h", nd, sign)                                     # noqa: E731
    ci_h = lambda lo, hi, nd=2: f"[{num(lo, nd)}, {h_(hi, nd)}]"                                # noqa: E731
    val = d["definitions"]["values"]
    check(d["definitions"]["registered_in"].startswith("PREREG7 section 17") and "before any run" in d["definitions"]["registered_in"],
          "the closure definitions were fixed in PREREG7 section 17 before any run")
    check("exists only in the tool's class" in d["definitions"]["where_the_rule_lives"] and "value for value" in d["definitions"]["pinned_by"],
          "the terrain rule lives in the tool's class and is pinned to the engine by a test")
    check("expected to close more" in d["definitions"]["said_in_advance"], "it was said in advance that the terrain rule would close more")
    P = {p["name"]: p["value"] for p in E["parameters"]}
    check(val["band"] == "0-6" and val["vehicle_height_m"] == 2.0 and val["radii_m"] == [200, 1000, 2000] and val["window_multipliers"] == [0.5, 1.0, 2.0]
          and val["tost"] == 0.05, "the closure runs use the 0-6 band, a 2 m vehicle, radii of 200, 1,000 and 2,000 m, half and twice the window, a 5 % margin")
    A["P4A-CLO-WINDOW"] = h_(val["closing_h"], 2)
    A["P4A-CLO-WINDOW-MIN"] = f"{num(60 * val['closing_h'])}{NB}min"
    A["P4A-CLO-SEEDS"] = cnt(val["seeds"])
    A["P4A-CLO-STAY-D"] = f"{num(val['stay_h'] / 24.0, 1)} days"
    A["P4A-CLO-LEAD"] = num(val["lead_factor"], 2)
    cells = {c["key"]: c for c in d["cells"]}
    A["P4A-CLO-N-CELLS"] = cnt(len(cells))

    def cell(pack, what, mult="1"):
        key = f"{pack};{what};T=x{mult}"
        if key not in cells:
            raise SystemExit(f"results/E62_closures.json has no cell {key}")
        check(cells[key]["n"] == val["seeds"], f"cell {key} has every seed")
        return cells[key]

    def pair(pack, radius, mult=1.0):
        ps = [p for p in d["pairs"] if p["pack"] == pack and p["radius_m"] == radius and abs(p["window_mult"] - mult) < 1e-9]
        if len(ps) != 1:
            raise SystemExit(f"results/E62_closures.json: {len(ps)} pairs for {pack}, {radius} m, x{mult}")
        return ps[0]

    def descr(pack, start):
        ds = [x for x in d["descriptions_not_tests"] if x["pack"] == pack and x["what"].startswith(start)]
        if len(ds) != 1:
            raise SystemExit(f"results/E62_closures.json: {len(ds)} descriptions for {pack}: {start}")
        return ds[0]

    T, R1, R2, R02 = (cell("MB-1", w) for w in ("rule=terrain;band=0-6", "rule=radius;R=1000", "rule=radius;R=2000", "rule=radius;R=200"))
    CUT = cell("MB-1", "rule=terrain;band=0-6;limit=1000")

    # ---- H19, clause by clause (first-phase scenario, baseline window, terrain rule against the 1,000 m radius)
    H = d["hypotheses"]["H19"]
    a, b, c = H["a"], H["b"], H["c"]
    check(H["registered_rule_gives"] == "not supported" and H["clauses_supported"] == ["a"], "H19 is not supported: of its three clauses only (a) holds")
    A["P4A-CLO-H19"] = "not supported"
    A["P4A-CLO-N-CLAUSES-OK"] = words(len(H["clauses_supported"]))
    # (a) delay equal within 5 %
    check(a["supported"] and -val["tost"] < a["ratio_ci90"][0] and a["ratio_ci90"][1] < val["tost"], "clause (a): the 90 % interval of the delay ratio lies inside 5 %")
    check(abs(a["terrain_h"] - T["urgent_delay_cens_h"]["mean"]) < 1e-9 and abs(a["radius_h"] - R1["urgent_delay_cens_h"]["mean"]) < 1e-9, "clause (a) reads the two registered cells")
    A["P4A-CLO-DELAY-TERRAIN"], A["P4A-CLO-DELAY-RADIUS"] = h_(a["terrain_h"]), h_(a["radius_h"])
    A["P4A-CLO-DELAY-DIFF"] = f"{h_(a['diff_h'], 2, sign=True)} {ci_h(a['ci95_h'][0], a['ci95_h'][1])}"
    A["P4A-CLO-DELAY-REL"] = f"{pc(a['ratio'], 1, sign=True)} [{pc(a['ratio_ci90'][0], 1, sign=True)}, {pc(a['ratio_ci90'][1], 1, sign=True)}]"
    A["P4A-CLO-TOST"] = pc(val["tost"], 0)
    same = H["description_on_seeds_with_the_same_landings"]
    A["P4A-CLO-N-SAME"] = cnt(same["seeds"])
    sd = same["urgent_delay_cens_h"]
    A["P4A-CLO-DELAY-DIFF-SAME"] = f"{h_(sd['diff'], 2, sign=True)} {ci_h(sd['lo'], sd['hi'])}"
    check(sd["lo"] < 0 < sd["hi"] and a["ci95_h"][0] < 0 < a["ci95_h"][1], "the delay difference includes zero on all seeds and on the seeds with the same landings")
    # (b) road kilometre-hours closed
    check(not b["supported"] and b["ci95"][0] > 0, "clause (b) fails: the terrain rule closes more road kilometre-hours, interval above zero")
    A["P4A-CLO-KMH-TERRAIN"], A["P4A-CLO-KMH-RADIUS"] = kmh(b["terrain_km_h"]), kmh(b["radius_km_h"])
    A["P4A-CLO-KMH-DIFF"] = f"{num(b['diff_km_h'], 0, sign=True)} [{num(b['ci95'][0])}, {kmh(b['ci95'][1])}]"
    A["P4A-CLO-KMH-FOLD"] = num(b["terrain_km_h"] / b["radius_km_h"], 1)
    check(1.8 < b["terrain_km_h"] / b["radius_km_h"] < 2.3, "the terrain rule closes about twice the road kilometre-hours of the 1,000 m circle")
    # (c) vehicle-steps with a direct path
    check(not c["supported"] and c["seeds_with_steps_terrain"] == c["seeds_with_steps_radius"] == val["seeds"], "clause (c) fails: steps occur in every seed under both rules")
    A["P4A-CLO-STEPS-TERRAIN"], A["P4A-CLO-STEPS-RADIUS"] = num(c["mean_steps_terrain"], 1), num(c["mean_steps_radius"], 1)
    A["P4A-CLO-STEPS-DIFF"] = f"{num(c['diff_steps'], 0, sign=True)} [{num(c['ci95_steps'][0], 0)}, {num(c['ci95_steps'][1], 0)}]"
    A["P4A-CLO-STEPS-FOLD"] = num(c["mean_steps_radius"] / c["mean_steps_terrain"], 0)
    check(c["ci95_steps"][1] < 0 and c["mean_steps_radius"] > 10 * c["mean_steps_terrain"], "the terrain rule has far fewer steps, interval below zero")
    w = c["mean_steps_by_what_the_vehicle_was_doing"]
    for rule, tag in (("radius", "R"), ("terrain", "T")):
        for k, t in (("driving", "DRIVING"), ("stood_free", "FREE"), ("stood_held", "HELD"), ("stood_in_the_dark", "DARK"), ("stood_at_work", "WORK")):
            v = w[rule][k]
            A[f"P4A-CLO-{tag}-{t}"] = num(v, 2 if 0 < v < 1 else 1)
        check(abs(sum(w[rule].values()) - c[f"mean_steps_{rule}"]) < 0.01, "the kinds of step add up to the total")
    check(w["radius"]["driving"] > 0.8 * c["mean_steps_radius"], "under the radius rule most steps are vehicles driving on road inside the window")
    check(w["terrain"]["driving"] == 0 and w["terrain"]["stood_held"] + w["terrain"]["stood_in_the_dark"] > 0.95 * c["mean_steps_terrain"],
          "under the terrain rule no step is a drive, and nearly all are vehicles held by the engine or unable to drive in the dark")
    A["P4A-CLO-R-DRIVING-PCT"] = pc(w["radius"]["driving"] / c["mean_steps_radius"], 0)
    A["P4A-CLO-T-ENGINE"] = num(w["terrain"]["stood_held"] + w["terrain"]["stood_in_the_dark"], 1)

    # ---- descriptions, not tests
    dc = descr("MB-1", "terrain rule (0-6) cut at 1,000 m minus radius rule at 1,000 m")
    A["P4A-CLO-CUT-KMH"] = kmh(CUT["road_km_h_closed"]["mean"])
    A["P4A-CLO-CUT-STEPS"] = num(CUT["direct_path_steps"]["mean"], 1)
    A["P4A-CLO-CUT-DELAY-DIFF"] = f"{h_(dc['urgent_delay_cens_h']['diff'], 2, sign=True)} {ci_h(dc['urgent_delay_cens_h']['lo'], dc['urgent_delay_cens_h']['hi'])}"
    A["P4A-CLO-CUT-FREE"], A["P4A-CLO-T-FREE-2"] = num(CUT["direct_path_steps_stood_free"]["mean"], 1), num(T["direct_path_steps_stood_free"]["mean"], 2)
    check(abs(CUT["road_km_h_closed"]["mean"] / R1["road_km_h_closed"]["mean"] - 1) < 0.02, "the terrain rule cut at 1,000 m closes the same road as the circle")
    check(abs(dc["urgent_delay_cens_h"]["diff"]) < 0.05 and dc["urgent_delay_cens_h"]["lo"] < 0 < dc["urgent_delay_cens_h"]["hi"], "the cut terrain rule has the same delay as the circle")
    check(dc["direct_path_steps"]["hi"] < 0 and CUT["direct_path_steps"]["mean"] < 0.15 * R1["direct_path_steps"]["mean"], "the cut terrain rule still has far fewer steps than the circle")
    fall_all = R1["direct_path_steps"]["mean"] - T["direct_path_steps"]["mean"]
    fall_cut = R1["direct_path_steps"]["mean"] - CUT["direct_path_steps"]["mean"]
    A["P4A-CLO-PROCEDURE-PCT"] = pc(fall_cut / fall_all, 0)
    check(fall_cut / fall_all > 0.9, "more than nine tenths of the fall in steps is reached without closing anything beyond the circle")
    check(CUT["direct_path_steps_stood_free"]["mean"] > 5 > 1 > T["direct_path_steps_stood_free"]["mean"], "what the map adds beyond the circle is the vehicles standing free at sites farther out")
    A["P4A-CLO-KMH-R2K"], A["P4A-CLO-STEPS-R2K"] = kmh(R2["road_km_h_closed"]["mean"]), num(R2["direct_path_steps"]["mean"], 0)
    A["P4A-CLO-KMH-R200"], A["P4A-CLO-STEPS-R200"] = kmh(R02["road_km_h_closed"]["mean"]), num(R02["direct_path_steps"]["mean"], 0)
    check(abs(R2["road_km_h_closed"]["mean"] / T["road_km_h_closed"]["mean"] - 1) < 0.1 and R2["direct_path_steps"]["mean"] > R1["direct_path_steps"]["mean"] > T["direct_path_steps"]["mean"],
          "the 2,000 m circle closes about what the terrain rule closes and has more steps than either")
    half, twice = cell("MB-1", "rule=terrain;band=0-6", "0.5"), cell("MB-1", "rule=terrain;band=0-6", "2")
    A["P4A-CLO-KMH-HALF"], A["P4A-CLO-KMH-TWICE"] = kmh(half["road_km_h_closed"]["mean"]), kmh(twice["road_km_h_closed"]["mean"])
    A["P4A-CLO-DELAY-HALF"], A["P4A-CLO-DELAY-TWICE"] = h_(half["urgent_delay_cens_h"]["mean"]), h_(twice["urgent_delay_cens_h"]["mean"])
    check(abs(twice["road_km_h_closed"]["mean"] / T["road_km_h_closed"]["mean"] - 2) < 0.05 and abs(half["road_km_h_closed"]["mean"] / T["road_km_h_closed"]["mean"] - 0.5) < 0.02,
          "road kilometre-hours grow one for one with the closing time")
    dl = [x["urgent_delay_cens_h"]["mean"] for x in (half, T, twice)]
    check(max(dl) - min(dl) < 0.2, "the delay under the terrain rule does not move with the closing time")
    for pack, tag in (("MB-2", "P2"), ("MB-3", "P3")):
        p = pair(pack, 1000)
        t_, r_ = cell(pack, "rule=terrain;band=0-6"), cell(pack, "rule=radius;R=1000")
        A[f"P4A-CLO-{tag}-DELAY-REL"] = f"{pc(p['urgent_delay_cens_h']['ratio'], 1, sign=True)} [{pc(p['urgent_delay_cens_h']['ratio_lo90'], 1, sign=True)}, {pc(p['urgent_delay_cens_h']['ratio_hi90'], 1, sign=True)}]"
        A[f"P4A-CLO-{tag}-KMH-FOLD"] = num(t_["road_km_h_closed"]["mean"] / r_["road_km_h_closed"]["mean"], 1)
        A[f"P4A-CLO-{tag}-STEPS-TERRAIN"], A[f"P4A-CLO-{tag}-STEPS-RADIUS"] = num(t_["direct_path_steps"]["mean"], 1), num(r_["direct_path_steps"]["mean"], 1)
        check(1.8 < t_["road_km_h_closed"]["mean"] / r_["road_km_h_closed"]["mean"] < 2.3 and r_["direct_path_steps"]["mean"] > 10 * t_["direct_path_steps"]["mean"],
              f"in {pack} too the terrain rule closes about twice the road and has far fewer steps")
    p2 = pair("MB-2", 1000)["urgent_delay_cens_h"]
    check(p2["ratio_hi90"] > val["tost"] and p2["lo"] > 0, "in the second-phase scenario the delay under the terrain rule is higher and not equal within 5 %")
    p3 = pair("MB-3", 1000)["urgent_delay_cens_h"]
    check(p3["lo"] < 0 < p3["hi"], "in the third-phase scenario the delay difference includes zero")
    # places: what each rule closes, and the shelters
    pl = d["places"]["per_pad"]
    for pad, t in (("PAD_A", "A"), ("PAD_B", "B")):
        A[f"P4A-CLO-KM-TERRAIN-{t}"] = f"{num(pl[pad]['road_km_closed_terrain']['0-6'], 1)}{NB}km"
        A[f"P4A-CLO-KM-RADIUS-{t}"] = f"{num(pl[pad]['road_km_closed_radius']['1000'], 1)}{NB}km"
        check(pl[pad]["road_km_closed_terrain"]["0-6"] > pl[pad]["road_km_closed_radius"]["1000"], "the terrain rule closes more road than the circle at each pad")
    A["P4A-CLO-ROAD-KM"] = f"{num(d['places']['road_km'], 1)}{NB}km"
    check(pl["PAD_A"]["shelter_0_6"] == "PSR" and pl["PAD_A"]["shelter_straight_m"] > P["range limit"],
          "under the terrain rule the shelter of pad A is the shadowed crater, beyond the range limit of the map")
    check(pl["PAD_B"]["shelter_0_6"] == "BASE", "under the terrain rule the shelter of pad B is the base")
    A["P4A-CLO-SHELTER-A-M"] = m_(pl["PAD_A"]["shelter_straight_m"])
    check(d["places"]["check_against_E60"]["different"] == [], "the places of the closure runs agree with the map file at every site compared")

    # ---- added after the internal referee's read (reports/referee_phase7_p4.md)
    # finding 3: two costs of the terrain rule that the first text left out, and the steps at the pad of the window itself
    p1 = pair("MB-1", 1000)
    sv = p1["sheltering_vehicle_h"]
    A["P4A-CLO-SHELTERING-T"], A["P4A-CLO-SHELTERING-R"] = num(sv["a_mean"], 1), num(sv["b_mean"], 1)
    A["P4A-CLO-SHELTERING-DIFF"] = f"{num(sv['diff'], 1, sign=True)} [{num(sv['lo'], 1)}, {num(sv['hi'], 1)}]"
    check(sv["lo"] > 0, "vehicle-hours sheltering are higher under the terrain rule, interval above zero")
    km = p1["km_total"]
    A["P4A-CLO-KM-DIFF"] = f"{num(km['diff'], 0)}{NB}km"
    A["P4A-CLO-KM-PCT"] = pc(km["ratio"], 0, sign=True)
    check(km["lo"] > 0 and km["ratio"] > 0.4, "vehicles drive well over a third more kilometres under the terrain rule")
    dk = p1["delivered_kg"]
    check(dk["lo"] <= 0 <= dk["hi"], "deliveries do not differ between the two rules")
    A["P4A-CLO-ATPAD-T"], A["P4A-CLO-ATPAD-R"] = num(T["direct_path_steps_at_the_pad_itself"]["mean"], 1), num(R1["direct_path_steps_at_the_pad_itself"]["mean"], 1)
    # finding 18 and finding 2: the second-phase scenario with its 95 % interval
    q2 = pair("MB-2", 1000)["urgent_delay_cens_h"]
    A["P4A-CLO-P2-DELAY-DIFF"] = f"{h_(q2['diff'], 2, sign=True)} {ci_h(q2['lo'], q2['hi'])}"
    A["P4A-CLO-P2-DELAY-REL95"] = f"{pc(q2['ratio'], 1, sign=True)} [{pc(q2['ratio_lo'], 1, sign=True)}, {pc(q2['ratio_hi'], 1, sign=True)}]"
    A["P4A-CLO-P2-PCT"] = pc(q2["ratio"], 0)
    check(0.055 < q2["ratio"] < 0.065 and q2["lo"] > 0, "in the second-phase scenario the terrain rule delays urgent cargo by about 6 % more, 95 % interval above zero")
    # finding 16: the descriptions named in the registration, and the other two scenarios, as rows of a table
    def row(label, c_):
        dl_, st_ = c_["urgent_delay_cens_h"], c_["direct_path_steps"]
        return (f"<tr><td>{label}</td><td>{num(c_['road_km_h_closed']['mean'])}</td><td>{num(dl_['mean'], 1)} [{num(dl_['lo'], 1)}, {num(dl_['hi'], 1)}]</td>"
                f"<td>{num(st_['mean'], 1)}</td><td>{num(c_['sheltering_vehicle_h']['mean'], 1)}</td></tr>")
    rows = [("First phase: circle of 1,000&nbsp;m without lift-off windows (description)", cells["MB-1;rule=radius;R=1000;T=x1;no_liftoffs"]),
            ("First phase: terrain rule in the 0&ndash;3&deg; band (description)", cell("MB-1", "rule=terrain;band=0-3")),
            ("First phase: terrain rule in the 0&ndash;12&deg; band (description)", cell("MB-1", "rule=terrain;band=0-12")),
            ("Second phase: circle of 1,000&nbsp;m", cell("MB-2", "rule=radius;R=1000")),
            ("Second phase: terrain rule, 0&ndash;6&deg;", cell("MB-2", "rule=terrain;band=0-6")),
            ("Third phase: circle of 1,000&nbsp;m", cell("MB-3", "rule=radius;R=1000")),
            ("Third phase: terrain rule, 0&ndash;6&deg;", cell("MB-3", "rule=terrain;band=0-6"))]
    A["P4A-CLO-TABLE-ROWS"] = "\n".join(row(lab, c_) for lab, c_ in rows)

    # ---- the second count of vehicle-steps (PREREG7 section 19; a description added after the referee's read):
    #      every fixed site judged by E60's own state, whatever the range limit
    rc = d["direct_path_steps_sites_by_E60"]
    check("PREREG7 section 19" in rc["registered_in"] and "before this count was computed" in rc["registered_in"],
          "the second count was written into PREREG7 section 19 before it was computed")
    check(rc["state_of_the_fixed_sites_by_E60"]["PAD_A"]["no_direct_path"] == [], "by E60's own state every fixed site has a direct path from pad A")
    rcell = {c_["key"]: c_ for c_ in rc["cells"]}

    def second(key):
        if key not in rcell:
            raise SystemExit(f"results/E62_closures.json: no second count for cell {key}")
        return rcell[key]

    s_t, s_r, s_c = (second(k) for k in ("MB-1;rule=terrain;band=0-6;T=x1", "MB-1;rule=radius;R=1000;T=x1", "MB-1;rule=terrain;band=0-6;limit=1000;T=x1"))
    m1 = rc["MB-1_terrain_against_radius_1000m"]
    check(abs(m1["terrain"] - s_t["steps"]["mean"]) < 1e-9 and abs(m1["radius"] - s_r["steps"]["mean"]) < 1e-9, "the summary of the second count reads the two registered cells")
    check(abs(s_t["registered_count_mean"] - c["mean_steps_terrain"]) < 1e-9 and abs(s_r["registered_count_mean"] - c["mean_steps_radius"]) < 1e-9,
          "the second count's cells carry the registered count of clause (c)")
    A["P4A-CLO2-STEPS-TERRAIN"], A["P4A-CLO2-STEPS-RADIUS"], A["P4A-CLO2-STEPS-CUT"] = (num(x["steps"]["mean"], 1) for x in (s_t, s_r, s_c))
    A["P4A-CLO2-STEPS-DIFF"] = f"{num(m1['diff'], 0, sign=True)} [{num(m1['ci95'][0], 0)}, {num(m1['ci95'][1], 0)}]"
    A["P4A-CLO2-FOLD"] = num(m1["times_fewer"], 0)
    A["P4A-CLO-FOLD-REG"] = num(m1["times_fewer_registered_count"], 0)
    check(m1["ci95"][1] < 0 and 8 < m1["times_fewer"] < 12 < m1["times_fewer_registered_count"], "by the second count the terrain rule has about ten times fewer steps, interval below zero; the registered count gives more than that")
    check(s_t["steps"]["mean"] > c["mean_steps_terrain"] and m1["radius_added"] == 0 and s_c["steps"]["mean"] == CUT["direct_path_steps"]["mean"],
          "the second count adds steps under the terrain rule only: none under the 1,000 m circle or the cut rule")
    A["P4A-CLO2-ADDED"], A["P4A-CLO2-ADDED-SHELTER"], A["P4A-CLO2-ADDED-SENT"] = num(m1["terrain_added"], 1), num(m1["terrain_added_at_the_shelter"], 1), num(m1["terrain_added_sent_there_by_the_rule"], 1)
    check(m1["terrain_added_at_the_shelter"] > 0.9 * m1["terrain_added"] and m1["terrain_added_sent_there_by_the_rule"] > 0.9 * m1["terrain_added_at_the_shelter"],
          "nearly all the added steps are vehicles standing at the rule's own shelter, sent there by the rule")
    fall2_all = s_r["steps"]["mean"] - s_t["steps"]["mean"]
    fall2_cut = s_r["steps"]["mean"] - s_c["steps"]["mean"]
    A["P4A-CLO2-PROCEDURE-PCT"] = pc(fall2_cut / fall2_all, 0)
    check(0.95 < fall2_cut / fall2_all <= 1.0, "by the second count more than 95 % of the fall in steps is reached by the cut rule")
    check(s_c["steps"]["mean"] > s_t["steps"]["mean"], "by the second count the cut rule still has a few more steps than the full terrain rule")
    A["P4A-CLO2-T-FREE"] = num(s_t["by_what_the_vehicle_was_doing"]["stood_free"], 1)
    check(s_t["by_what_the_vehicle_was_doing"]["driving"] == 0 and s_c["by_what_the_vehicle_was_doing"]["stood_free"] > s_t["by_what_the_vehicle_was_doing"]["stood_free"] > 5,
          "by the second count the terrain rule still has no driving step, and its standing-free steps are close to the cut rule's")
    rows2 = []
    for lab, c_ in rows:
        k2 = second(c_["key"])
        dl_ = c_["urgent_delay_cens_h"]
        rows2.append(f"<tr><td>{lab}</td><td>{num(c_['road_km_h_closed']['mean'])}</td><td>{num(dl_['mean'], 1)}&nbsp;[{num(dl_['lo'], 1)},&nbsp;{num(dl_['hi'], 1)}]</td>"
                     f"<td>{num(c_['direct_path_steps']['mean'], 1)}</td><td>{num(k2['steps']['mean'], 1)}</td><td>{num(c_['sheltering_vehicle_h']['mean'], 1)}</td></tr>")
    A["P4A-CLO-TABLE-ROWS"] = "\n".join(rows2)
    # Figure 12c draws what the second count adds on every bar where it adds anything: the caption names those bars
    s_200, s_2k = second("MB-1;rule=radius;R=200;T=x1"), second("MB-1;rule=radius;R=2000;T=x1")
    A["P4A-CLO2-ADDED-R2K"] = num(s_2k["added"]["mean"], 1)
    check(s_2k["added"]["mean"] > 0 and all(x["added"]["mean"] == 0 for x in (s_200, s_r, s_c)),
          "of the five bars of Figure 12c the second count adds steps to the terrain rule and the 2,000 m circle only")
    nl = cells["MB-1;rule=radius;R=1000;T=x1;no_liftoffs"]
    check(nl["road_km_h_closed"]["mean"] < R1["road_km_h_closed"]["mean"] and nl["direct_path_steps"]["mean"] < R1["direct_path_steps"]["mean"],
          "without lift-off windows the circle closes less road and has fewer steps")
    b3, b12 = cell("MB-1", "rule=terrain;band=0-3"), cell("MB-1", "rule=terrain;band=0-12")
    check(b3["road_km_h_closed"]["mean"] < T["road_km_h_closed"]["mean"] < b12["road_km_h_closed"]["mean"], "a narrower band closes less road and a wider band more")
    check(b3["direct_path_steps"]["mean"] > T["direct_path_steps"]["mean"], "a rule drawn from the 0-3 band leaves more steps by the registered 0-6 definition")
    # finding 29: constants of the registration that the file carries
    A["P4A-CLO-R-LO"], A["P4A-CLO-R-HI"] = m_(val["radii_m"][0]), m_(val["radii_m"][2])
    mb = re.search(r"(\d+) resamples", d["definitions"]["statistics"])
    if not mb:
        raise SystemExit("results/E62_closures.json: definitions.statistics names no number of resamples")
    A["P4A-N-BOOT"] = cnt(int(mb.group(1)))
    check("lead_factor" in val and val["lead_factor"] > 1, "idle vehicles leave before the window by a lead factor above 1")

    if broken:
        raise SystemExit("the article's wording is contradicted by results/E62_closures.json:\n  - " + "\n  - ".join(broken))
    bad = [k for k, v in A.items() if v is None or re.search(r"\b(nan|inf|None)\b", v)]
    if bad:
        raise SystemExit(f"non-finite article values: {bad}")
    return A


# ---------------------------------------------------------------------------------------------------------
# the values of E61 (pad siting by route distance, berm heights, the engine description)
# ---------------------------------------------------------------------------------------------------------
def siting_values(d, E):
    """The {{P4A-SIT-...}}, {{P4A-ENG-...}} and {{P4A-BERM-...}} values, from results/E61_pad_siting.json."""
    A, broken = {}, []

    def check(cond, claim):
        if not cond:
            broken.append(claim)

    if not d.get("complete") or d.get("missing"):
        raise SystemExit("results/E61_pad_siting.json is not complete")
    check(d["from"]["E60"]["made"] == E["made"] and d["from"]["E60"]["code"]["stamp"] == E["code"]["stamp"], "the siting file was built from this map file")
    h_ = lambda x, nd=1: unit(x, "h", nd)                                                     # noqa: E731
    rel = lambda p, nd=0: f"{pc(p['ratio'], nd, sign=True)} [{pc(p['ratio_lo'], nd, sign=True)}, {pc(p['ratio_hi'], nd, sign=True)}]"   # noqa: E731

    # ---- routes and the registered rule with route distance
    rows = d["candidates"]["rows"]
    check(d["candidates"]["with_route"] == d["candidates"]["count"] == len(rows) == C_pads(E), "a route to the base was found for every candidate under every lighting case")
    A["P4A-SIT-N-ROUTED"] = cnt(d["candidates"]["with_route"])
    ck = d["checks"]
    check(ck["routes"]["equal_within_0.1_m"] and ck["berm_scans_monotone"] is True, "the planned routes equal the engine's table, and every berm scan is monotone")
    A["P4A-SIT-ROUTE-CHECK-N"] = cnt(ck["routes"]["compared"])
    ratios = sorted(r["route_m"] / r["straight_m"] for r in rows)
    A["P4A-SIT-ROUTE-RATIO-MED"] = num(0.5 * (ratios[len(ratios) // 2 - 1] + ratios[len(ratios) // 2]) if len(ratios) % 2 == 0 else ratios[len(ratios) // 2], 2)
    A["P4A-SIT-ROUTE-RATIO-MAX"] = num(ratios[-1], 2)
    check(ratios[0] >= 1.0 - 1e-9, "no route is shorter than the straight line")
    A["P4A-SIT-N-1K-ROUTE"] = cnt(sum(1 for r in rows if r["route_m"] <= 1000.0))
    check(sum(1 for r in rows if r["route_m"] <= 1000.0) < E["design"]["candidate_pads"]["within_1000m_of_base"], "fewer candidates lie within 1,000 m by route than in a straight line")
    H17, H18 = d["hypotheses"]["H17"], d["hypotheses"]["H18"]
    check(set(H17["registered_rule_gives"].values()) == {"partly"}, "with route distance the registered rule of H17 gives 'partly' under every reading")
    check(H18["registered_rule_gives"] == "not testable", "H18 is not testable")
    A["P4A-SIT-H17"], A["P4A-SIT-H18"] = "partly", "not testable"
    A["P4A-SIT-N-READINGS"] = words(len(H17["registered_rule_gives"]))
    main = d["counts"]["6 m at every site"]
    best_id = E["tables"]["H17_reads"]["readings"]["6m_at_every_site, all_sites_evaluated"]["0-3"]["nearest_id"]
    check(main["0-3"]["within_1000m_route_mean"] == [best_id] == main["0-3"]["within_1000m_route_under_every_lighting"],
          "the one candidate within 1,000 m by route in the 0-3 band is the one found with straight lines, under every lighting case")
    check(all(d["counts"][k]["0-6"]["within_1000m_route_mean"] == [] for k in d["counts"]), "no reading finds a candidate within 1,000 m by route in the 0-6 band")
    best = [r for r in rows if r["id"] == best_id][0]
    A["P4A-SIT-BEST-ROUTE"], A["P4A-SIT-BEST-ROUTE-MAX"] = m_(best["route_m"]), m_(best["route_max_m"])
    for v in (3, 6, 12):
        b = f"0-{v}"
        n0 = main[b]["nearest"][0]
        A[f"P4A-SIT-NEAREST-{v}-ROUTE"], A[f"P4A-SIT-NEAREST-{v}-STRAIGHT"] = m_(n0["route_m"]), m_(n0["straight_m"])
        A[f"P4A-SIT-N-{v}"] = cnt(main[b]["candidates"])
        rb = main[b]["by_route_band"]
        A[f"P4A-SIT-N-{v}-2K3K"], A[f"P4A-SIT-N-{v}-OVER3K"] = cnt(rb["2,000 to 3,000 m"]), cnt(rb["over 3,000 m"])
        A[f"P4A-SIT-N-{v}-UNDER2K"] = words(rb["up to 500 m"] + rb["500 to 1,000 m"] + rb["1,000 to 1,500 m"] + rb["1,500 to 2,000 m"])
        check(main[b]["candidates"] == E["tables"]["H17_reads"]["readings"]["6m_at_every_site, all_sites_evaluated"][b]["candidates_any_distance"],
              "the candidates that meet the condition are the same as in the map file")
    rb6 = main["0-6"]["by_route_band"]
    check(rb6["up to 500 m"] + rb6["500 to 1,000 m"] + rb6["1,000 to 1,500 m"] + rb6["1,500 to 2,000 m"] == 0, "in the 0-6 band no qualifying candidate lies within 2,000 m by route")
    check(main["0-6"]["nearest"][0]["route_m"] > 2000 and main["0-20"]["candidates"] == 0, "the nearest qualifying candidate in the 0-6 band is over 2 km away by route; none qualifies in the 0-20 band")
    # pads used up
    u = d["pads_used_up"]
    stay = {k: int(v["stay"]) for k, v in u["landers"].items()}
    k_all, k_first = sum(stay.values()), stay["MB-1"]
    A["P4A-SIT-USED-K"], A["P4A-SIT-USED-K1"] = cnt(k_all), words(k_first)
    A["P4A-SIT-LANDINGS-ALL"] = cnt(sum(int(v["landings"]) for v in u["landers"].values()))
    for v in (3, 6):
        A[f"P4A-SIT-USED-{v}"] = m_(u["by_band"][f"0-{v}"][u["k"].index(k_all)])
        A[f"P4A-SIT-USED-{v}-K1"] = m_(u["by_band"][f"0-{v}"][u["k"].index(k_first)])
    check(u["by_band"]["0-12"][u["k"].index(k_all)] is None, "in the 0-12 band fewer candidates qualify than landers stay")
    check(u["by_band"]["0-6"][u["k"].index(k_all)] > u["by_band"]["0-6"][0], "the last pad needed is farther than the first")
    A["P4A-SIT-USED-ANY"] = m_(u["any_candidate"][u["k"].index(k_all)])

    # ---- the engine description: MB-2 with pads at five distances
    eng = d["engine_description"]
    check(eng["complete"] and eng["pack"] == "MB-2" and eng["rule"].startswith("marketplace"), "the engine description is complete: MB-2 under the marketplace rule")
    A["P4A-ENG-SEEDS"] = cnt(eng["seeds"])
    cells = {str(c["pads_km"]): c for c in eng["cells"]}
    check(sorted(cells, key=float) == ["0.5", "1", "2", "3", "5"], "pads at 0.5, 1, 2, 3 and 5 km were run")
    A["P4A-ENG-N-SETS"] = words(len(cells))
    tags = {"0.5": "HALF", "1": "1K", "2": "2K", "3": "3K", "5": "5K"}
    for km, t in tags.items():
        c = cells[km]
        dl = c["urgent_delay_cens_h"]
        A[f"P4A-ENG-DELAY-{t}"] = h_(dl["mean"])
        A[f"P4A-ENG-DELAY-{t}-CI"] = f"[{num(dl['lo'], 1)}, {h_(dl['hi'])}]"
        A[f"P4A-ENG-ROUTE-{t}"] = f"{num(min(c['route_to_base_m']))} and {m_(max(c['route_to_base_m']))}"
        check(c["n"] == eng["seeds"], "every pad set has all seeds")
        if km != "1":
            p, q = c["minus_1km_pads"], c["minus_1km_pads_seeds_without_a_failed_landing_in_either"]
            A[f"P4A-ENG-REL-{t}"] = rel(p["urgent_delay_cens_h"])
            A[f"P4A-ENG-PCT-{t}"] = pc(abs(p["urgent_delay_cens_h"]["ratio"]), 0)   # the abstract: "raise ... by", unsigned
            if t == "2K":
                check(p["urgent_delay_cens_h"]["ratio"] > 0 and p["urgent_delay_cens_h"]["ratio_lo"] > 0, "pads at 2 km raise the delay of urgent cargo, interval above zero")
            A[f"P4A-ENG-REL-{t}-CLEAN"] = rel(q["urgent_delay_cens_h"], 0 if abs(q["urgent_delay_cens_h"]["ratio"]) >= 0.095 else 1)
            A[f"P4A-ENG-N-{t}-CLEAN"] = cnt(q["urgent_delay_cens_h"]["n"])
            A[f"P4A-ENG-KM-REL-{t}"] = pc(p["km_total"]["ratio"], 0, sign=True)
            A[f"P4A-ENG-KWH-REL-{t}"] = pc(p["energy_kwh"]["ratio"], 0, sign=True)
            sign = -1 if float(km) < 1 else 1
            for pair in (p, q):
                x = pair["urgent_delay_cens_h"]
                check(sign * x["lo"] > 0 and sign * x["hi"] > 0, f"pads at {km} km: the delay of urgent cargo is {'lower' if sign < 0 else 'higher'} than with pads at 1 km, interval clear of zero, in both pairings")
    xh = cells["0.5"]["minus_1km_pads"]["urgent_delay_cens_h"]
    check(xh["ratio_lo"] < -0.15 < xh["ratio"], "pads at 0.5 km: the point estimate is short of the 15 % that H18 names and the interval reaches beyond it")
    check(cells["2"]["minus_1km_pads"]["urgent_delay_cens_h"]["ratio"] > 0.15, "pads at 2 km add more than 15 % to the delay of urgent cargo")
    r2a, r2b = cells["2"]["minus_1km_pads"]["urgent_delay_cens_h"]["ratio"], cells["2"]["minus_1km_pads_seeds_without_a_failed_landing_in_either"]["urgent_delay_cens_h"]["ratio"]
    check(0.15 < r2b <= r2a < 0.30, "pads at 2 km add about a fifth to a quarter to the delay of urgent cargo, in both pairings")
    seq = [cells[k]["urgent_delay_cens_h"]["mean"] for k in ("0.5", "1", "2", "3", "5")]
    check(all(a < b for a, b in zip(seq, seq[1:])), "the mean delay of urgent cargo rises with every step of pad distance")
    sd = eng["same_demand"]
    check(sd["seeds_where_the_landed_kg_differs_between_pad_sets"] == 0 and sd["seeds_where_the_lost_kg_differs"] > 0, "the landed cargo of a seed is the same in every pad set; the lost cargo is not")
    A["P4A-ENG-N-LOST-DIFFERS"] = cnt(sd["seeds_where_the_lost_kg_differs"])
    near6 = main["0-6"]["nearest"][0]["route_m"]
    check(min(cells["2"]["route_to_base_m"]) <= near6 <= max(cells["2"]["route_to_base_m"]) + 1 or near6 > min(cells["2"]["route_to_base_m"]),
          "the nearest qualifying candidate of the 0-6 band lies at or beyond the route distance of the 2 km pads' nearer pad")
    check(max(cells["0.5"]["route_to_base_m"]) < best["route_m"] < min(cells["1"]["route_to_base_m"]), "the one 0-3 candidate lies between the 0.5 km and the 1 km pad sets by route")

    # ---- berm heights
    bm = d["berm"]
    geo = bm["geometry"]
    A["P4A-BERM-FACE"], A["P4A-BERM-THICK"] = m_(geo["inner_face_beyond_landing_circle_m"]), m_(geo["thickness_m"])
    check(geo["inner_face_beyond_landing_circle_m"] == float(next(p["value"] for p in E["parameters"] if p["name"] == "stand-off")), "the berm face stands off by the registered stand-off distance")
    check(geo["thickness_m"] == float(next(p["value"] for p in E["parameters"] if p["name"] == "station spacing")), "the berm is one terrain station thick")
    sc = bm["scans"]
    names = {"A": "1:PAD_A", "B": "1:PAD_B"}

    def need(t, circle, band, key="every_site_own_height_berm_m"):
        v = sc[f"{names[t]};circle={circle}"]["need"][band][key]
        if v is None:
            raise SystemExit(f"E61: no berm height up to the highest tried leaves every site with no direct path ({t}, circle {circle}, {band}); reword the berm paragraph")
        return float(v)

    bm_ = lambda v: m_(v, 0 if abs(v - round(v)) < 1e-9 else 2)                                 # noqa: E731
    for t in names:
        for circle, ctag in (("50", ""), ("100", "-C100"), ("0", "-C0")):
            for v in (3, 6, 12, 20):
                A[f"P4A-BERM-{t}{v}{ctag}"] = bm_(need(t, circle, f"0-{v}"))
            check(all(need(t, circle, f"0-{a}") < need(t, circle, f"0-{b}") for a, b in ((3, 6), (6, 12), (12, 20))), "a wider band needs a higher berm")
        for v in (3, 6, 12, 20):
            b = f"0-{v}"
            check(need(t, "0", b) < need(t, "50", b) <= need(t, "100", b), "a larger landing circle never needs a lower berm, and a centred landing needs a far lower one")
            check(need(t, "50", b) == need(t, "50", b, "every_site_6m_berm_m"), "with the 50 m circle the berm for every site at its own height is the berm for 6 m assets")
    check(need("A", "100", "0-6") == need("B", "100", "0-6"), "with the 100 m circle both pads need the same berm in the 0-6 band")
    check(max(need(t, "0", "0-6") for t in names) < 2.5 < min(need(t, "50", "0-6") for t in names), "in the 0-6 band a centred landing needs under 2.5 m of berm and the 50 m circle more")
    check(need("B", "50", "0-6") < need("A", "50", "0-6"), "pad B needs a lower berm than pad A in the 0-6 band")
    lo50 = min(need(t, "50", "0-6") for t in names)
    hi0 = max(need(t, "0", "0-20") for t in names)
    check(hi0 <= 3.0 < 10 < lo50, "a centred landing needs at most 3 m of berm in any band; the 50 m circle needs more than 10 m in the 0-6 band")
    A["P4A-BERM-C0-MAX"] = bm_(hi0)
    A["P4A-BERM-C0-MIN"] = bm_(min(need(t, "0", "0-3") for t in names))
    A["P4A-BERM-FOLD-6"] = num(min(need(t, "50", "0-6") / need(t, "0", "0-6") for t in names), 0)
    nasa = sc["1:PAD_A;circle=0"]["with_nasa_berms"]
    heights_ = sorted(nasa, key=float)
    A["P4A-BERM-NASA-LO"], A["P4A-BERM-NASA-HI"] = m_(float(heights_[0]), 1), m_(float(heights_[-1]), 1)
    check(heights_[0] == "2.5" and heights_[-1] == "6.1", "the berm heights of NASA's layout tried are 2.5 m and 6.1 m (with one between)")
    for t in names:
        for circle, ctag in (("50", ""), ("0", "-C0")):
            w = sc[f"{names[t]};circle={circle}"]["with_nasa_berms"]["2.5"]
            for v in (3, 6, 12, 20):
                A[f"P4A-BERM-NASA-{t}{v}{ctag}"] = words(len(w[f"0-{v}"]["sites_with_a_direct_path_own_height"]))
    w0 = {t: sc[f"{names[t]};circle=0"]["with_nasa_berms"]["2.5"] for t in names}
    check(all(len(w0[t][f"0-{v}"]["sites_with_a_direct_path_own_height"]) == 0 for t in names for v in (3, 6, 12)),
          "behind a 2.5 m berm and a centred landing no fixed site has a direct path in the three narrower bands")
    check(len(sc["1:PAD_A;circle=50"]["with_nasa_berms"]["2.5"]["0-6"]["sites_with_a_direct_path_own_height"]) == 7,
          "behind a 2.5 m berm and the 50 m circle every fixed site has a direct path from pad A in the 0-6 band")
    for t in names:
        w61 = sc[f"{names[t]};circle=50"]["with_nasa_berms"]["6.1"]["0-6"]["sites_with_a_direct_path_own_height"]
        A[f"P4A-BERM-NASA61-{t}6"] = words(len(w61))
        check(len(w61) > 0, "behind a 6.1 m berm and the 50 m circle some fixed site still has a direct path in the 0-6 band")
    fl = bm["flat_ground_rule"]
    half_up = lambda x: float(decimal.Decimal(repr(x)).quantize(decimal.Decimal("0.1"), rounding=decimal.ROUND_HALF_UP))    # noqa: E731  (11.85 prints 11.9)
    A["P4A-BERM-FLAT-6"], A["P4A-BERM-FLAT-6-C0"] = m_(half_up(fl["wall_m"]["50"]["0-6"]), 1), m_(half_up(fl["wall_m"]["0"]["0-6"]), 1)
    check("after one timing probe" in d["definitions"]["dated"], "the berm geometry was fixed after one timing probe at pad A")
    check(max(need(t, "0", "0-20") for t in names) > 2.5 > max(need(t, "0", "0-12") for t in names), "a centred landing needs under 2.5 m of berm up to the 0-12 band and more in the 0-20 band")
    A["P4A-BERM-RADIUS-25-6"] = m_(fl["largest_landing_circle_radius_m"]["2.5"]["0-6"], 1)
    A["P4A-BERM-RADIUS-61-6"] = m_(fl["largest_landing_circle_radius_m"]["6.1"]["0-6"], 1)
    A["P4A-BERM-RADIUS-61-3"] = m_(fl["largest_landing_circle_radius_m"]["6.1"]["0-3"], 1)
    check(fl["largest_landing_circle_radius_m"]["2.5"]["0-6"] < 10 < fl["largest_landing_circle_radius_m"]["6.1"]["0-6"] < 50,
          "on flat ground a 2.5 m berm serves a landing circle of under 10 m and a 6.1 m berm one of under 50 m, in the 0-6 band")
    cb = sc[f"{best_id};circle=50"]["need"]
    check(cb["0-3"]["every_site_own_height_berm_m"] == 0.0, "the one 0-3 candidate needs no berm in the 0-3 band")
    A["P4A-BERM-BEST-6"] = bm_(float(cb["0-6"]["every_site_own_height_berm_m"]))
    A["P4A-BERM-MAX-TRIED"] = m_(max(float(s["highest_tried_m"]) for s in sc.values()))
    A["P4A-BERM-N-SCANS"] = words(len(sc))

    if broken:
        raise SystemExit("the article's wording is contradicted by results/E61_pad_siting.json:\n  - " + "\n  - ".join(broken))
    bad = [k for k, v in A.items() if v is None or re.search(r"\b(nan|inf|None)\b", v)]
    if bad:
        raise SystemExit(f"non-finite article values: {bad}")
    return A


# ---------------------------------------------------------------------------------------------------------
# the values of E60
# ---------------------------------------------------------------------------------------------------------
def article_values(E):
    """The {{P4A-...}} values that rest on results/E60_ejecta_shadow.json."""
    A, broken = {}, []

    def check(cond, claim):
        if not cond:
            broken.append(claim)

    if not E.get("complete") or E.get("missing"):
        raise SystemExit("results/E60_ejecta_shadow.json is not complete")
    P = {p["name"]: p for p in E["parameters"]}
    D, T, C, K = E["definitions"], E["tables"], E["candidates"], E["checks"]
    base = E["baseline"]
    pads = {"A": "PAD_A", "B": "PAD_B"}
    bands = C["bands"]
    band_deg = [int(v) for v in P["launch elevation bands"]["value"]]
    check(bands == [f"0-{v}" for v in band_deg] and band_deg == [3, 6, 12, 20], "the four launch bands are 0-3, 0-6, 0-12 and 0-20 degrees")
    radii = [int(r) for r in C["radii_m"]]
    heights = [int(h) for h in C["heights_m"]]
    check(radii == [200, 1000, 2000, 3000] and heights == [2, 4, 6, 20, 30], "the radii and the asset heights are those the text names")
    sites = C["sites"]
    S = E["design"]["fixed_sites"]["sites"]
    own = {s: float(S[s]["own_height_m"]) for s in sites}

    def nopath(v, h):
        return v is None or (isinstance(v, (int, float)) and v > h)

    # ---- constants of the design
    g, R_km = float(P["lunar gravity"]["value"]), float(P["radius of the reference sphere"]["value"])
    R = 1000.0 * R_km
    A["P4A-G"] = f"{num(g, 2)}{NB}m/s<sup>2</sup>"
    A["P4A-R-KM"] = f"{num(R_km, 1)}{NB}km"
    for v in band_deg:
        A[f"P4A-B{v}"] = f"0&ndash;{v}&deg;"
        A[f"P4A-ANG{v}"] = deg(v)
        A[f"P4A-CONE-PER-KM-{v}"] = m_(1000.0 * math.tan(math.radians(v)) + 1000.0 ** 2 / (2 * R))
    A["P4A-N-BANDS"] = words(len(band_deg))
    v0, v1 = P["speed band"]["value"]
    A["P4A-V-MIN"], A["P4A-V-MAX"] = unit(v0, "m/s"), unit(v1, "m/s")
    A["P4A-SPEEDS"] = f"{num(v0)} to {unit(v1, 'm/s')}"
    A["P4A-V-CIRCULAR"] = unit(math.sqrt(g * R), "m/s")
    circle = float(P["landing circle radius"]["value"])
    check(circle == 50 and "100 m as the second value" in P["landing circle radius"]["unit"], "the landing circle is 50 m, with 100 m as the second value")
    A["P4A-CIRCLE"], A["P4A-CIRCLE-2"] = m_(circle), m_(100)
    check("landing_circle_100m" in base["PAD_A"]["area_share_no_direct_path"], "the 100 m landing circle was computed")
    A["P4A-ERODED"] = m_(P["eroded radius"]["value"])
    check(P["eroded radius"]["unit"] == "m (0 and 20 m swept)" and P["start height"]["unit"] == "m (0.9 m swept)" and P["start height"]["value"] == 0,
          "eroded radius 5 m (0 and 20 m swept), start height 0 m (0.9 m swept)")
    A["P4A-ERODED-LO"], A["P4A-ERODED-HI"], A["P4A-START-ALT"] = m_(0), m_(20), m_(0.9, 1)
    A["P4A-TERR-ERR"] = m_(P["terrain error"]["value"], 1)
    A["P4A-STANDOFF"] = m_(P["stand-off"]["value"])
    A["P4A-RANGE"] = m_(P["range limit"]["value"])
    A["P4A-RANGE-KM"] = f"{num(P['range limit']['value'] / 1000)}{NB}km"
    check(P["range limit"]["unit"] == "m (1,000 to 5,000 m swept)", "the range limit was swept to 5,000 m")
    A["P4A-RANGE-HI"] = m_(5000)
    for h in heights:
        A[f"P4A-H{h}"] = m_(h)
    A["P4A-HEIGHTS"] = ", ".join(num(h) for h in heights[:-1]) + f" and {m_(heights[-1])}"
    A["P4A-BOWL-OBJECT"] = m_(P["object of the bowl check"]["value"])
    A["P4A-STATION"] = m_(P["station spacing"]["value"])
    A["P4A-CELL"] = m_(P["map cell"]["value"])
    A["P4A-N-AZ"] = cnt(P["azimuths"]["value"])
    td = P["touchdown points"]["value"]
    A["P4A-N-TD"], A["P4A-N-TD-CAND"], A["P4A-N-TD-SITES"], A["P4A-N-TD-ROADS"] = (cnt(td[k]) for k in ("baseline", "candidates", "sites", "road samples"))
    check(base["PAD_A"]["touchdown_points"] == td["baseline"] == base["PAD_B"]["touchdown_points"], "both baseline maps use the stated touchdown points")
    A["P4A-TILE-KM"] = f"{num(E['design']['terrain']['tile_m'][0] / 1000)}{NB}km"
    A["P4A-QUANT"] = m_(E["design"]["terrain"]["height_quantisation_m"], 1)
    radio = P["radio antennas"]["value"]
    A["P4A-MAST"], A["P4A-ANTENNA"], A["P4A-RADIO-REACH"] = m_(radio["mast_at_BASE_m"]), m_(radio["rover_m"], 1), m_(radio["reach_m"])
    A["P4A-KM1"] = m_(radii[1])
    A["P4A-KM2"], A["P4A-KM3"], A["P4A-M200"] = m_(radii[2]), m_(radii[3]), m_(radii[0])
    check("within 1,000 m" in P["watch point"]["value"] and "2 m observer" in P["watch point"]["value"] and "0-6" in P["watch point"]["value"],
          "the watch point is a 2 m observer within 1,000 m in the 0-6 band")
    check("within 1,000 m haul" in E["hypotheses"]["H17"]["registered"] and "up to 6 m" in E["hypotheses"]["H17"]["registered"],
          "H17 is read within 1,000 m of haul for assets up to 6 m")
    case = K["lunext"]["case"]
    check(case.startswith("1 km/s at 3 degrees"), "the named case is 1 km/s at 3 degrees")
    A["P4A-CASE-V"], A["P4A-CASE-ANG"] = f"{num(1)}{NB}km/s", deg(3)
    A["P4A-CASE-PLANE-KM"] = f"{num(1000.0 ** 2 * math.sin(math.radians(6.0)) / g / 1000.0, 1)}{NB}km"
    A["P4A-N-SITES"] = words(E["design"]["fixed_sites"]["count"])
    check(E["design"]["fixed_sites"]["count"] == len(sites) == 7, "seven fixed sites")
    A["P4A-BASE-OWN"] = m_(own["BASE"])
    A["P4A-POWER-OWN"] = m_(own["POWER"])
    cp = E["design"]["candidate_pads"]
    A["P4A-N-POSTS"], A["P4A-N-CAND"], A["P4A-N-CAND-1K"] = cnt(cp["grid_posts"]), cnt(cp["pass"]), cnt(cp["within_1000m_of_base"])
    check(cp["pass"] == len(C["rows"]) == C_pads(E), "296 candidate pads were computed")
    A["P4A-CAND-ROUGH-MAX"] = m_(max(r[5] for r in C["rows"]), 2)
    check("largest is 0.42 m" in cp["roughness"], "the largest roughness of a candidate's cell is as the file says")
    A["P4A-RUN-HOURS"] = f"{num(E['run']['seconds_total'] / 3600.0, 1)}{NB}h"
    A["P4A-RUN-CAND-HOURS"] = f"{num(E['run']['seconds']['candidates'] / 3600.0, 1)}{NB}h"
    A["P4A-N-NOT-MODELLED"] = words(len(E["not_modelled"]))
    check(len(E["not_modelled"]) == 8, "the file lists eight things that are not modelled")

    # ---- the two baseline pads
    zb = float(S["BASE"]["z_m"])
    for t, p in pads.items():
        q = base[p]
        A[f"P4A-PAD-{t}-STRAIGHT"], A[f"P4A-PAD-{t}-ROUTE"] = m_(q["straight_line_to_base_m"]), m_(q["route_to_base_m"])
        dz, s = zb - float(q["z_m"]), float(q["straight_line_to_base_m"])
        A[f"P4A-BASE-ABOVE-{t}"] = m_(dz)
        A[f"P4A-BASE-ELEV-{t}"] = deg(math.degrees(math.atan((dz - s * s / (2 * R)) / s)), 1)
        check(q["cells_not_assessed"] == 0, f"every cell of the map of {p} was assessed")
        check(all(q["monotone"].values()), f"at {p} the landing circle, the stand-off and the terrain error only remove places")
    check(base["PAD_A"]["cells"] == base["PAD_B"]["cells"], "both maps hold the same number of cells within each distance")
    for r in radii:
        A[f"P4A-CELLS-{r}"] = cnt(base["PAD_A"]["cells"][str(r)])
    dzA, dzB = zb - base["PAD_A"]["z_m"], zb - base["PAD_B"]["z_m"]
    check(0 < dzA < 20 and dzB > 70, "the base stands a little above pad A and tens of metres above pad B")
    eB = math.degrees(math.atan((dzB - base["PAD_B"]["straight_line_to_base_m"] ** 2 / (2 * R)) / base["PAD_B"]["straight_line_to_base_m"]))
    check(3 < eB < 6, "seen from pad B the base is above the 3 degree cone and below the 6 degree cone")

    # ---- finding 1: shares of ground with no direct path (asset 2 m unless said)
    def sh(t, band, r=1000, h=2, var="registered"):
        return float(base[pads[t]]["area_share_no_direct_path"][var][band][str(h)][str(r)])

    RK = {200: "200", 1000: "1K", 2000: "2K", 3000: "3K"}
    for t in pads:
        for v in band_deg:
            b = f"0-{v}"
            for r in radii:
                A[f"P4A-SH-{t}{v}-{RK[r]}"] = share(sh(t, b, r))
                for h in (6, 30):
                    A[f"P4A-SH-{t}{v}-{RK[r]}-H{h}"] = share(sh(t, b, r, h))
            A[f"P4A-SH-{t}{v}-1K-PT"] = share(sh(t, b, var="no_landing_circle"))
            A[f"P4A-SH-{t}{v}-3K-PT"] = share(sh(t, b, 3000, var="no_landing_circle"))
            A[f"P4A-SH-{t}{v}-1K-C100"] = share(sh(t, b, var="landing_circle_100m"))
            A[f"P4A-SH-{t}{v}-1K-NOERR"] = share(sh(t, b, var="no_terrain_error"))
            A[f"P4A-SH-{t}{v}-1K-NOSO"] = share(sh(t, b, var="no_standoff"), 2)
            A[f"P4A-SH-{t}{v}-1K-REG2"] = share(sh(t, b), 2)
    for row in T["E60_area"]["rows"]:                       # the table of the file equals the baseline block it summarises
        if row["landing_circle_m"] == 50 and row["asset_m"] == 2.0:
            t = "A" if row["pad"] == "PAD_A" else "B"
            check(abs(row["within_1000m"] - sh(t, row["band"])) < 1e-12 and abs(row["within_3000m"] - sh(t, row["band"], 3000)) < 1e-12,
                  "tables.E60_area equals the baseline block")
    check(0.005 < sh("A", "0-3") < 0.015 and 0.14 < sh("B", "0-3") < 0.16, "within 1 km: about 1 % and 15 % in the 0-3 band")
    check(0 < sh("A", "0-6") < 0.004 and 0 < sh("B", "0-6") < 0.004, "within 1 km: under 0.4 % at both pads in the 0-6 band")
    check(all(sh(t, b) == 0 for t in pads for b in ("0-12", "0-20")), "within 1 km: none in the 0-12 and 0-20 bands")
    check(all(sh(t, b, 200, h) == 0 for t in pads for b in bands for h in heights), "within 200 m no place has the state, in any band at any height")
    check(all(sh(t, "0-20", r, h) == 0 for t in pads for r in radii for h in heights), "in the 0-20 band no cell of either map has the state")
    check(all(sh("A", "0-12", r, h) == 0 for r in radii for h in heights), "at pad A the 0-12 band leaves no cell with the state")
    check(0 < sh("B", "0-12", 3000) < 0.01, "at pad B the 0-12 band leaves under 1 % within 3 km")
    check(sh("B", "0-6", 3000) > 0.2 > 0.02 > sh("A", "0-6", 3000), "within 3 km in the 0-6 band: over a fifth at pad B, under 2 % at pad A")
    check(sh("B", "0-6", 3000) > 50 * sh("B", "0-6", 1000), "at pad B the 0-6 ground with the state lies almost all beyond 1 km")
    check(all(sh(t, b, r, 2) >= sh(t, b, r, 6) >= sh(t, b, r, 30) for t in pads for b in bands for r in radii), "a taller asset never has a larger share")
    A["P4A-SH-RATIO-B6-3K-1K"] = num(sh("B", "0-6", 3000) / sh("B", "0-6", 1000), 0)

    # the fixed sites under the two baseline pads
    def crit(t, s, b):
        return base[pads[t]]["fixed_sites"][s]["critical_height_m"][b]

    for t in pads:
        for v in band_deg:
            b = f"0-{v}"
            n_own = sum(nopath(crit(t, s, b), own[s]) for s in sites)
            n_six = sum(nopath(crit(t, s, b), 6.0) for s in sites)
            stored = base[pads[t]]["fixed_sites_with_a_direct_path"][b]
            check(len(stored["6"]) == len(sites) - n_six, "the sites with a direct path at 6 m agree with the file's list")
            check(all((base[pads[t]]["fixed_sites"][s]["state_at_own_height"][b] == "no direct path") == nopath(crit(t, s, b), own[s]) for s in sites),
                  "the state at own height follows from the critical height")
            A[f"P4A-SITES-NOPATH-{t}{v}"] = words(n_own)
            A[f"P4A-SITES-NOPATH-{t}{v}-H6"] = words(n_six)
    check([s for s in sites if nopath(crit("A", s, "0-3"), own[s])] == ["SCI_1"], "under pad A only the science site has no direct path at its own height, in the 0-3 band")
    check(sum(nopath(crit("A", s, "0-6"), own[s]) for s in sites) == 0, "under pad A every fixed site has a direct path in the 0-6 band")
    check([s for s in sites if nopath(crit("B", s, "0-3"), own[s])] == ["BASE", "DEPOT", "POWER", "CONSTR", "SCI_1"],
          "under pad B five sites have no direct path in the 0-3 band: base, depot, power plant, construction site, science site")
    check([s for s in sites if nopath(crit("B", s, "0-6"), own[s])] == ["BASE", "CONSTR", "SCI_1"],
          "under pad B three sites have no direct path in the 0-6 band at their own height: base, construction site, science site")
    check(all(crit(t, s, b) == 0 for t in pads for s in sites for b in ("0-12", "0-20")), "in the two wider bands the ground of every fixed site is struck from both pads")
    cb = crit("B", "BASE", "0-6")
    check(own["BASE"] < cb < 6.0, "under pad B the lowest 0-6 path over the base passes above a 4 m habitat and below 6 m")
    A["P4A-BASE-CRIT-B6"] = m_(cb, 1)
    A["P4A-CONSTR-CRIT-B6"] = m_(crit("B", "CONSTR", "0-6"), 1)
    A["P4A-SCI-CRIT-B6"] = m_(crit("B", "SCI_1", "0-6"), 1)
    A["P4A-SCI-CRIT-A3"] = m_(crit("A", "SCI_1", "0-3"), 2)
    A["P4A-DEPOT-CRIT-A3"] = m_(crit("A", "DEPOT", "0-3"), 2)
    check(own["SCI_1"] < crit("A", "SCI_1", "0-3") < 2.1, "under pad A the lowest 0-3 path over the science site passes 4 cm above a 2 m asset")
    check(crit("A", "DEPOT", "0-3") < own["DEPOT"], "under pad A the depot at 4 m has a direct path in the 0-3 band")
    check(all(base["PAD_B"]["fixed_sites"][s]["above_cone"]["0-3"] for s in ("BASE", "DEPOT", "CONSTR")) and not base["PAD_B"]["fixed_sites"]["POWER"]["above_cone"]["0-3"],
          "under pad B the base, the depot and the construction site are above the 3 degree cone; the power plant is not")
    check(not any(base[p]["fixed_sites"][s]["above_cone"][b] for p in pads.values() for s in sites for b in ("0-6", "0-12", "0-20")),
          "no fixed site is above the launch cone of either baseline pad in the three wider bands")
    for t, p in pads.items():
        for v in band_deg:
            A[f"P4A-CONE-CELLS-{t}{v}"] = cnt(base[p]["launch_cone_on_the_map"][f"0-{v}"]["cells_above_the_cone"])
    check(base["PAD_A"]["launch_cone_on_the_map"]["0-3"]["cells_above_the_cone"] == 0, "no cell of pad A's map is above the launch cone")
    check(all(v["of_these_with_a_path"] == 0 for p in pads.values() for v in base[p]["launch_cone_on_the_map"].values()), "no cell above the cone has a path")

    # ---- finding 2: the landing circle, the terrain error, the stand-off, and the launch conditions
    check(sh("A", "0-3", var="no_landing_circle") > 20 * sh("A", "0-3"), "at pad A the landing circle removes more than nine tenths of the 0-3 share")
    check(1.5 < sh("B", "0-3", var="no_landing_circle") / sh("B", "0-3") < 2.5, "at pad B the landing circle removes about half of the 0-3 share")
    A["P4A-CIRCLE-FOLD-A3"] = num(sh("A", "0-3", var="no_landing_circle") / sh("A", "0-3"), 0)
    A["P4A-CIRCLE-CUT-B3"] = pc(1 - sh("B", "0-3") / sh("B", "0-3", var="no_landing_circle"), 0)
    check(all(sh(t, b, var="landing_circle_100m") <= sh(t, b) for t in pads for b in bands), "a 100 m circle never leaves more than the 50 m circle")
    check(all(sh(t, b, var="no_terrain_error") >= sh(t, b) for t in pads for b in bands), "the terrain error never adds a place")
    for t in pads:
        A[f"P4A-ERR-CUT-{t}3"] = f"{num(100 * (sh(t, '0-3', var='no_terrain_error') - sh(t, '0-3')), 1)} percentage points"
        A[f"P4A-SO-CUT-{t}3"] = f"{num(100 * (sh(t, '0-3', var='no_standoff') - sh(t, '0-3')), 2)} percentage points"
    check(all(sh("A", b, r, h, "no_standoff") == sh("A", b, r, h) for b in bands for r in radii for h in heights), "at pad A the stand-off changes no share")
    check(0 < sh("B", "0-3", var="no_standoff") - sh("B", "0-3") < 0.001, "at pad B the stand-off removes under 0.1 percentage points")
    check(all(sh("B", "0-6", r, h, "no_standoff") == sh("B", "0-6", r, h) for r in radii for h in heights), "at pad B the stand-off changes no 0-6 share")

    def sw(t, name, band, r=1000, h=2):
        return float(base[pads[t]]["sweeps"][name]["share"][band][str(h)][str(r)])

    names = {"TD37": "registered_37_points", "ER0": "eroded_radius_0m", "ER20": "eroded_radius_20m", "ST09": "start_height_0.9m",
             "V05": "speeds_0.5-2380", "V800": "speeds_10-800", "V1000": "speeds_10-1000", "V2500": "speeds_10-2500", "V100": "speeds_100-2380"}
    for t in pads:
        for v in band_deg:
            for tag, name in names.items():
                A[f"P4A-SH-{t}{v}-1K-{tag}"] = share(sw(t, name, f"0-{v}"))
        check(base[pads[t]]["sweeps"]["registered_37_points"]["touchdown_points"] == 37, "the sweeps use 37 touchdown points")
        for b in bands:
            ref = sw(t, "registered_37_points", b)
            check(sw(t, "speeds_0.5-2380", b) == ref and sw(t, "speeds_10-2500", b) == ref, "a slower lower end and a faster upper end of the speed band change no share within 1 km")
            check(abs(sw(t, "speeds_10-800", b) - ref) < 0.001 and abs(sw(t, "speeds_10-1000", b) - ref) < 0.001, "a lower top speed changes the share within 1 km by under 0.1 percentage points")
            check(sw(t, "speeds_100-2380", b) > 0.5, "with speeds from 100 m/s more than half of the ground within 1 km has no direct path, in every band")
        check(abs(sw(t, "speeds_100-2380", "0-20") - sw(t, "speeds_100-2380", "0-12")) < 1e-9, "with speeds from 100 m/s the two wider bands give the same share")
    A["P4A-N-TD-SWEEP"] = cnt(37)
    A["P4A-V-SLOW"], A["P4A-V-FAST-LO"] = unit(0.5, "m/s", 1), unit(100, "m/s")
    check("0.5-2380" in P["speed sweep"]["value"] and "100-2380" in P["speed sweep"]["value"], "the speed sweep holds the two ends named in the text")
    A["P4A-V-TOP-LO"], A["P4A-V-TOP-HI"] = unit(800, "m/s"), unit(2500, "m/s")
    check("10-800" in P["speed sweep"]["value"] and "10-2500" in P["speed sweep"]["value"], "the speed sweep holds the two upper ends named in the text")
    A["P4A-RANGE-V100-3"] = m_(100.0 ** 2 * math.sin(math.radians(6.0)) / g)
    A["P4A-RANGE-V100-20"] = m_(100.0 ** 2 * math.sin(math.radians(40.0)) / g)
    A["P4A-RANGE-V10-20"] = m_(10.0 ** 2 * math.sin(math.radians(40.0)) / g)
    check(sw("B", "eroded_radius_0m", "0-3") > sw("B", "registered_37_points", "0-3") > sw("B", "eroded_radius_20m", "0-3"),
          "at pad B a larger eroded radius leaves a smaller 0-3 share")
    check(sw("B", "start_height_0.9m", "0-3") < sw("B", "registered_37_points", "0-3") and sw("A", "start_height_0.9m", "0-3") < sw("A", "registered_37_points", "0-3"),
          "a start height of 0.9 m leaves a smaller 0-3 share at both pads")
    check(all(abs(sw("A", n_, "0-3") - sw("A", "registered_37_points", "0-3")) < 0.001 for n_ in ("eroded_radius_0m", "eroded_radius_20m", "start_height_0.9m")),
          "at pad A the eroded radius and the start height move the 0-3 share by under 0.1 percentage points")
    for t in pads:
        r5 = base[pads[t]]["sweeps"]["range_limit_5000m"]["share"]
        A[f"P4A-SH-{t}6-5K"] = share(float(r5["0-6"]["2"]["5000"]))
        A[f"P4A-SH-{t}3-5K"] = share(float(r5["0-3"]["2"]["5000"]))
        check(float(r5["0-20"]["2"]["5000"]) == 0, "within 5 km the 0-20 band leaves no place with the state")
    # convergence of the numerical choices
    conv = K["convergence"]

    def cv(t, name, band, r="1000"):
        return float(conv[f"{pads[t]} {name}"]["share"][band]["2"][r])

    for t in pads:
        A[f"P4A-CONV-{t}3-R0"], A[f"P4A-CONV-{t}3-R2"], A[f"P4A-CONV-{t}3-R4"], A[f"P4A-CONV-{t}3-R6"] = (
            share(cv(t, f"touchdown rings {k}", "0-3")) for k in (0, 2, 4, 6))
        A[f"P4A-CONV-{t}3-CELL10"] = share(cv(t, "cell 10 m (rings 2, azimuths 4320)", "0-3"))
        A[f"P4A-CONV-{t}3-AZ"] = share(cv(t, "azimuths 4320 (rings 2)", "0-3"))
        check(abs(cv(t, "touchdown rings 4", "0-3") - sh(t, "0-3")) < 1e-9, "the convergence run with four rings is the baseline map")
        check(abs(cv(t, "azimuths 4320 (rings 2)", "0-3") - cv(t, "touchdown rings 2", "0-3")) < 0.001, "doubling the azimuths changes the 0-3 share by under 0.1 percentage points")
        check(cv(t, "cell 10 m (rings 2, azimuths 4320)", "0-3") > cv(t, "azimuths 4320 (rings 2)", "0-3"), "a 10 m cell shows a larger share than a 20 m cell")
    check(cv("B", "touchdown rings 6", "0-3") < cv("B", "touchdown rings 4", "0-3") < cv("B", "touchdown rings 2", "0-3"), "at pad B more touchdown points leave a smaller 0-3 share")
    A["P4A-CONV-B3-STEP"] = f"{num(100 * (cv('B', 'touchdown rings 4', '0-3') - cv('B', 'touchdown rings 6', '0-3')), 1)} percentage points"
    A["P4A-CONV-B3-CELL-STEP"] = f"{num(100 * (cv('B', 'cell 10 m (rings 2, azimuths 4320)', '0-3') - cv('B', 'azimuths 4320 (rings 2)', '0-3')), 1)} percentage points"
    A["P4A-N-TD-R6"] = cnt(1 + sum(6 * j for j in range(1, 7)))
    check(1 + sum(6 * j for j in range(1, 5)) == td["baseline"] and 1 + 6 + 12 == td["candidates"], "ring j holds 6 j touchdown points")

    # ---- finding 3: watch points (H23), shelter points on the roads, the radio link
    H23 = T["H23_reads"]["per_pad"]
    W = {t: base[p]["watch_points"] for t, p in pads.items()}
    check(E["hypotheses"]["H23"]["registered_rule_gives"] == {"sight_line_to_the_touchdown_point_0m": "not supported", "sight_line_to_a_lander_body_4m": "not supported"},
          "H23 is not supported under both readings of line of sight")
    A["P4A-H23"] = "not supported"
    A["P4A-WATCH-CELLS"] = cnt(W["A"]["0-6"]["cells_within_1000m_outside_the_circle"])
    for t, p in pads.items():
        for v in (3, 6):
            w = W[t][f"0-{v}"]
            A[f"P4A-WATCH-NOPATH-{t}{v}"] = cnt(w["of_these_no_direct_path_2m"])
            A[f"P4A-WATCH-{t}{v}"] = cnt(w["sight_line_to_the_touchdown_point_0m"]["watch_points"])
            A[f"P4A-WATCH-{t}{v}-BODY"] = cnt(w["sight_line_to_a_lander_body_4m"]["watch_points"])
        check(H23[p]["watch_points_sight_line_to_the_touchdown_point"] == 0 and H23[p]["watch_points_sight_line_to_a_lander_body_4m"] == 0,
              f"no watch point in the 0-6 band at {p}")
        check(all(W[t][b]["of_these_no_direct_path_2m"] == 0 for b in ("0-12", "0-20")), "in the two wider bands no cell within 1 km has the state for a 2 m observer")
    check(W["A"]["0-3"]["sight_line_to_the_touchdown_point_0m"]["watch_points"] == 0 and W["A"]["0-3"]["sight_line_to_a_lander_body_4m"]["watch_points"] == 0,
          "pad A has no watch point in the 0-3 band either")
    wb = W["B"]["0-3"]
    w0, w4 = wb["sight_line_to_the_touchdown_point_0m"], wb["sight_line_to_a_lander_body_4m"]
    check(w0["watch_points"] > 100 and w0["above_the_launch_cone"] == w0["watch_points"], "at pad B in the 0-3 band every watch point that sees the touchdown point is above the launch cone")
    check(w4["watch_points"] - w4["above_the_launch_cone"] == 2, "of the places that see a 4 m lander body, all but two are above the launch cone")
    A["P4A-WATCH-B3-NEAREST"], A["P4A-WATCH-B3-BODY-NEAREST"] = m_(w0["nearest_m"]), m_(w4["nearest_m"])
    A["P4A-WATCH-B3-LINK"], A["P4A-WATCH-B3-BODY-LINK"] = cnt(w0["with_radio_link_to_base_mast"]), cnt(w4["with_radio_link_to_base_mast"])
    A["P4A-WATCH-B3-CONE"] = cnt(wb["above_the_launch_cone"])
    A["P4A-WATCH-B3-BODY-CONE"] = cnt(w4["above_the_launch_cone"])
    A["P4A-WATCH-B3-BODY-NOTCONE"] = words(w4["watch_points"] - w4["above_the_launch_cone"])
    for t, p in pads.items():
        v100 = base[p]["sweeps"]["speeds_100-2380"]["watch_points_0_6"]
        A[f"P4A-WATCH-{t}6-V100"], A[f"P4A-WATCH-{t}6-V100-BODY"] = cnt(v100["sight_line_to_the_touchdown_point_0m"]), cnt(v100["sight_line_to_a_lander_body_4m"])
        c100 = base[p]["sweeps"]["landing_circle_100m"]["watch_points_0_6"]
        check(c100["sight_line_to_the_touchdown_point_0m"] == 0 and c100["sight_line_to_a_lander_body_4m"] == 0, "the 100 m circle leaves no watch point either")
    # roads: shelter points and what a rule drawn from the map would close
    rs = {t: base[p]["road_samples"] for t, p in pads.items()}
    SP = {t: base[p]["shelter_points"] for t, p in pads.items()}
    A["P4A-ROAD-N"] = cnt(rs["A"]["samples_on_the_route_network"])
    check(rs["A"]["samples_on_the_route_network"] == E["design"]["road_samples"]["count"], "the road samples are those of the design block")
    for t, p in pads.items():
        det = base[p]["road_samples_detail"]
        dist = det["dist_pad_m"]
        n = len(dist)
        check(n == rs[t]["samples_within_range_limit"], "the road detail holds every sample within the range limit")
        A[f"P4A-ROAD-N-{t}"] = cnt(n)
        inside = sum(1 for x in dist if x <= 1000.0)
        A[f"P4A-ROAD-IN-{t}"] = cnt(inside)
        A[f"P4A-ROAD-IN-{t}-PCT"] = pc(inside / n, 0)
        for v in (3, 6, 12):
            b = f"0-{v}"
            direct = [not nopath(x, 2.0) for x in det["critical_height_m"][b]]
            check(n - sum(direct) == rs[t]["no_direct_path"][b]["2"] == SP[t][b]["road_samples_with_no_direct_path_2m"], "the shelter points follow from the critical heights of the road samples")
            A[f"P4A-ROAD-DIRECT-{t}{v}"] = cnt(sum(direct))
            A[f"P4A-ROAD-DIRECT-{t}{v}-PCT"] = pc(sum(direct) / n, 0)
            A[f"P4A-ROAD-FOLD-{t}{v}"] = num(sum(direct) / inside, 1)
            A[f"P4A-ROAD-OUT-{t}{v}"] = cnt(sum(1 for q, x in zip(direct, dist) if q and x > 1000.0))
            A[f"P4A-ROAD-INFREE-{t}{v}"] = words(sum(1 for q, x in zip(direct, dist) if not q and x <= 1000.0))
            A[f"P4A-SHELTER-{t}{v}"] = cnt(SP[t][b]["road_samples_with_no_direct_path_2m"])
            A[f"P4A-SHELTER-{t}{v}-LINK"] = cnt(SP[t][b]["of_these_with_radio_link_to_base_mast"])
            A[f"P4A-SHELTER-{t}{v}-1K"] = words(SP[t][b]["within_1000m"])
            A[f"P4A-SHELTER-{t}{v}-1K-LINK"] = words(SP[t][b]["within_1000m_with_link"])
        d6 = [not nopath(x, 2.0) for x in det["critical_height_m"]["0-6"]]
        check(sum(d6) > inside, f"at {p} more road samples have a direct path in the 0-6 band than lie within 1,000 m")
    check(SP["A"]["0-6"]["road_samples_with_no_direct_path_2m"] == 0, "under pad A no road sample has the state in the 0-6 band")
    check(A["P4A-ROAD-INFREE-A6"] == "zero" and A["P4A-ROAD-INFREE-B6"] != "zero", "the 1 km circle closes no sample without a direct path at pad A and some at pad B (0-6 band)")
    check(SP["A"]["0-3"]["within_1000m"] == 0 and SP["A"]["0-3"]["nearest_m"] > 1000, "under pad A the nearest 0-3 shelter point is beyond 1,000 m")
    A["P4A-SHELTER-A3-NEAREST"], A["P4A-SHELTER-B6-NEAREST"], A["P4A-SHELTER-B3-NEAREST"] = (
        m_(SP["A"]["0-3"]["nearest_m"]), m_(SP["B"]["0-6"]["nearest_m"]), m_(SP["B"]["0-3"]["nearest_m"]))
    check(all(SP[t]["0-12"]["road_samples_with_no_direct_path_2m"] == 0 and SP[t]["0-20"]["road_samples_with_no_direct_path_2m"] == 0 for t in pads),
          "in the two wider bands no road sample has the state")
    sa, sb = base["PAD_A"]["shelter_site_of_the_radius_rule"], base["PAD_B"]["shelter_site_of_the_radius_rule"]
    check(sa["site"] == "SCI_1" and sa["line_of_sight_blocked"] and not sa["radio_link_to_base_mast"] and sa["critical_height_m"]["0-6"] == 0
          and nopath(sa["critical_height_m"]["0-3"], 2.0),
          "the radius rule's shelter for pad A is the science site: sight line blocked, no radio link, no direct path at 0-3 for 2 m, struck at 0-6")
    check(sb["site"] == "BASE" and sb["line_of_sight_blocked"] and sb["radio_link_to_base_mast"], "the radius rule's shelter for pad B is the base, with the sight line blocked")
    check(all(K["radio_rule"][p]["samples"] == K["radio_rule"][p]["agree"] for p in pads.values()), "the radio rule used here agrees with the engine's mesh at every road sample")

    # ---- finding 4: candidate pads (the E60 part: straight-line distance)
    H17 = T["H17_reads"]
    rd = H17["readings"]
    main = rd["6m_at_every_site, all_sites_evaluated"]
    check(set(E["hypotheses"]["H17"]["registered_rule_gives"].values()) == {"partly"}, "the registered rule of H17 gives 'partly' under all four readings")
    A["P4A-H17-STRAIGHT"] = "partly"
    A["P4A-N-READINGS"] = words(len(rd))
    for v in band_deg:
        b = f"0-{v}"
        A[f"P4A-CAND-OK-1K-{v}"] = words(main[b]["candidates_within_1000m"])
        A[f"P4A-CAND-OK-{v}"] = cnt(main[b]["candidates_any_distance"])
        A[f"P4A-CAND-OK-{v}-PCT"] = pc(main[b]["candidates_any_distance"] / cp["pass"], 0)
        A[f"P4A-CAND-NEAREST-{v}"] = m_(main[b]["nearest_m"]) if main[b]["nearest_m"] is not None else "no candidate"
        for tag, key in (("OWN", "own_height_per_site, all_sites_evaluated"), ("IN", "6m_at_every_site, sites_within_the_range_limit"),
                         ("OWNIN", "own_height_per_site, sites_within_the_range_limit")):
            A[f"P4A-CAND-OK-{v}-{tag}"] = cnt(rd[key][b]["candidates_any_distance"])
            A[f"P4A-CAND-OK-1K-{v}-{tag}"] = words(rd[key][b]["candidates_within_1000m"])
            A[f"P4A-CAND-NEAREST-{v}-{tag}"] = m_(rd[key][b]["nearest_m"]) if rd[key][b]["nearest_m"] is not None else "no candidate"
    check(main["0-3"]["candidates_within_1000m"] == 1 and main["0-6"]["candidates_within_1000m"] == 0, "one candidate within 1,000 m in the 0-3 band and none in the 0-6 band")
    check(all(rd[k]["0-6"]["candidates_within_1000m"] == 0 for k in rd), "no reading finds a candidate within 1,000 m in the 0-6 band")
    check(main["0-20"]["candidates_any_distance"] == 0 and main["0-6"]["candidates_any_distance"] > 0 and main["0-12"]["candidates_any_distance"] > 0,
          "at any distance: some candidates in the 0-6 and 0-12 bands, none in the 0-20 band")
    check(main["0-6"]["nearest_m"] > 2000, "the nearest candidate that meets the condition in the 0-6 band is more than 2 km from the base")
    best = main["0-3"]["nearest_id"]
    A["P4A-CAND-BEST-M"] = m_(main["0-3"]["nearest_m"])
    A["P4A-CAND-OK-1K-3-CAP"] = Words(main["0-3"]["candidates_within_1000m"])
    bd = H17["by_distance_6m_all_sites"]
    A["P4A-CAND-N-500"], A["P4A-CAND-N-2K"] = cnt(bd["500"]["candidates"]), cnt(bd["2000"]["candidates"])
    A["P4A-CAND-OK-2K-3"] = words(bd["2000"]["0-3"])
    check(bd["2000"]["0-6"] == 0 and bd["500"]["0-3"] == 0, "within 2 km no candidate meets the condition in the 0-6 band, and within 500 m none in the 0-3 band")
    check(all(not v2 for p in H17["baseline_pads_meet_the_condition"].values() for r_ in p.values() for v2 in r_.values()), "neither baseline pad meets the condition in any band or reading")
    few = H17["fewest_sites_with_a_direct_path_6m_within_1000m"]["0-6"]
    A["P4A-CAND-FEWEST-N"] = words(len(few["sites_with_a_direct_path_6m"]))
    A["P4A-CAND-FEWEST-M"] = m_(few["dist_base_m"])
    check(few["sites_with_a_direct_path_6m"] == ["ISRU", "PSR"], "the best candidate within 1,000 m in the 0-6 band leaves the oxygen plant and the shadowed crater with a direct path")
    tall = H17["beside_tall_assets_within_1000m"]
    check(tall["20"]["0-3"] == 1 and tall["30"]["0-3"] == 1 and tall["20"]["0-6"] == 0, "for 20 m and 30 m assets the same single candidate qualifies in the 0-3 band")
    # the candidates' own maps and the launch cone (a description computed here from the file)
    ids = [r[0] for r in C["rows"]]
    dbase = {r[0]: float(r[3]) for r in C["rows"]}
    zc = {r[0]: float(r[6]) for r in C["rows"]}
    summ = E["candidates_area_share_summary"]
    for v in band_deg:
        s1 = summ[f"0-{v}"]["asset 2 m, within 1000 m"]
        A[f"P4A-SH-CAND-MED-{v}"], A[f"P4A-SH-CAND-MAX-{v}"] = share(s1["median"]), share(s1["max"])
    check(summ["0-6"]["asset 2 m, within 1000 m"]["median"] < 0.05 < 0.9 < summ["0-6"]["asset 2 m, within 1000 m"]["max"], "among the candidates the 0-6 share within 1 km has a median under 5 % and a maximum over 90 %")
    ib6, hi2 = bands.index("0-6"), C["heights_m"].index(2.0)
    i1k = C["radii_m"].index(1000.0)
    near = [c for c in ids if dbase[c] <= 1000.0]
    check(len(near) == cp["within_1000m_of_base"], "78 candidates lie within 1,000 m of the base")
    s_near = sorted(C["area_share_no_direct_path"][c][ib6][hi2][i1k] for c in near)
    A["P4A-SH-CAND-NEAR-MED-6"] = share(s_near[len(s_near) // 2] if len(s_near) % 2 else 0.5 * (s_near[len(s_near) // 2 - 1] + s_near[len(s_near) // 2]))
    A["P4A-SH-CAND-NEAR-MAX-6"] = share(s_near[-1])
    lower = [c for c in ids if zc[c] < zb]
    check(len(lower) == len(ids), "every candidate pad stands lower than the base")
    A["P4A-CAND-BELOW-MIN"], A["P4A-CAND-BELOW-MAX"] = m_(min(zb - zc[c] for c in ids)), m_(max(zb - zc[c] for c in ids))

    def elev(c, si):
        d_ = float(C["dist_pad_m"][c][si])
        return math.degrees(math.atan((float(S[sites[si]]["z_m"]) - zc[c] - d_ * d_ / (2 * R)) / d_))

    for bi, v in enumerate(band_deg):
        meet = [c for c in ids if all(nopath(x, 6.0) for x in C["critical_height_m"][c][bi])]
        check(len(meet) == main[f"0-{v}"]["candidates_any_distance"], "the candidates that meet the condition are recomputed from the critical heights")
        pairs = [(c, si) for c in ids for si in range(len(sites)) if nopath(C["critical_height_m"][c][bi][si], 6.0)]
        cone = sum(1 for c, si in pairs if elev(c, si) > v)
        A[f"P4A-PAIRS-NOPATH-{v}"] = cnt(len(pairs))
        A[f"P4A-PAIRS-CONE-{v}-PCT"] = pc(cone / len(pairs), 0) if pairs else f"0{PCT}"
        if meet:
            A[f"P4A-CAND-OK-{v}-BASECONE"] = cnt(sum(1 for c in meet if elev(c, 0) > v))
            A[f"P4A-CAND-OK-{v}-BELOW-MIN"] = m_(min(zb - zc[c] for c in meet))
            A[f"P4A-CAND-OK-{v}-BELOW-MED"] = m_(sorted(zb - zc[c] for c in meet)[len(meet) // 2])
    A["P4A-PAIRS-ALL"] = cnt(len(ids) * len(sites))
    check(sites[0] == "BASE", "the first fixed site is the base")
    m6 = [c for c in ids if all(nopath(x, 6.0) for x in C["critical_height_m"][c][ib6])]
    check(sum(1 for c in m6 if elev(c, 0) > 6) > 0.8 * len(m6), "from most candidates that meet the condition in the 0-6 band the base is above the launch cone")
    check(min(zb - zc[c] for c in m6) > 200, "every candidate that meets the condition in the 0-6 band stands more than 200 m below the base")

    # ---- the checks
    pl = K["plane"]
    check(pl["pass"] and all(v2 == 0 for b in pl["cells_with_no_direct_path"].values() for v2 in b.values()), "on a sphere without relief no cell has the state")
    A["P4A-PLANE-CELLS"] = cnt(pl["cells_within_range_limit"])
    reach = pl["reach_with_a_speed_limit"]
    A["P4A-PLANE-REACH-N"] = words(len(reach))
    worst = max(abs(v2["last_station_reached_m"] - v2["closed_form_sphere_m"]) for v2 in reach.values())
    check(worst <= P["station spacing"]["value"], "with a speed limit the farthest ground reached agrees with the closed form within one station")
    A["P4A-PLANE-REACH-WORST"] = m_(worst, 1)
    wl = K["wall"]
    edges = [r_ for r_ in wl["rays"] if "difference_m" in r_]
    filled = [r_ for r_ in wl["rays"] if "difference_m" not in r_]
    A["P4A-WALL-N"] = cnt(len(edges))
    A["P4A-WALL-FILLED-N"] = words(len(filled))
    check(all(r_.get("all_behind_without_direct_path") for r_ in filled), "where the wall fills the band nothing behind it has a direct path")
    A["P4A-WALL-WORST"] = m_(wl["rays_largest_difference_m"], 1)
    check(abs(max(r_["difference_m"] for r_ in edges) - wl["rays_largest_difference_m"]) < 1e-9, "the largest wall difference is the file's")
    A["P4A-WALL-OVER-STATION"] = words(sum(1 for r_ in edges if not r_["within_one_station"]))
    check(wl["rays_pass_one_cell"] and all(r_["within_one_cell"] for r_ in edges), "along rays every wall edge agrees with the closed form within one 20 m cell")
    check(not wl["rays_pass_one_station"], "along rays not every wall edge agrees within one 5 m station")
    check(all(r_["band"] == "0-3" for r_ in edges if not r_["within_one_station"]), "the wall edges more than one station off are in the 0-3 band")
    A["P4A-WALL-H"], A["P4A-WALL-D"] = m_(edges[0]["wall_height_m"]), m_(edges[0]["wall_distance_m"])
    A["P4A-WALL-N-WALLS"] = words(len({(r_["wall_height_m"], r_["wall_distance_m"]) for r_ in wl["rays"]}))
    first = (edges[0]["wall_height_m"], edges[0]["wall_distance_m"])
    for v in (3, 6, 12):                                   # the speed of the bounding path over the first wall of the check
        vs = {r_["bounding_speed_m_s"] for r_ in edges if (r_["wall_height_m"], r_["wall_distance_m"]) == first and r_["band"] == f"0-{v}"}
        check(len(vs) == 1, "one bounding speed per band at the first wall of the check")
        A[f"P4A-WALL-V-{v}"] = unit(vs.pop(), "m/s")
    A["P4A-DROP-1K"], A["P4A-DROP-3K"] = m_(1000.0 ** 2 / (2 * R), 1), m_(3000.0 ** 2 / (2 * R), 1)
    wm = [r_ for r_ in wl["map"]["rows"] if "difference_m" in r_]
    short = [r_ for r_ in wm if not r_["within_one_cell"]]
    A["P4A-WALLMAP-N"], A["P4A-WALLMAP-SHORT-N"] = words(len(wm)), words(len(short))
    A["P4A-WALLMAP-OK-N"] = words(len(wm) - len(short))
    A["P4A-WALLMAP-BEYOND-N"] = words(len(wl["map"]["rows"]) - len(wm))
    check(len(short) == 3 and all(r_["shadow_shorter_than_two_cells"] for r_ in short), "the three map edges more than one cell short belong to shadows shorter than two cells")
    check(wl["map"]["pass"] is False, "the file records the wall check on the gridded map as not passed")
    check(all(r_["map_edge_m"] <= r_["equation_5_m"] for r_ in wm), "the map's edge is never beyond the closed form")
    A["P4A-WALLMAP-SHORT-LO"], A["P4A-WALLMAP-SHORT-HI"] = num(min(r_["difference_cells_20m"] for r_ in short), 1), num(max(r_["difference_cells_20m"] for r_ in short), 1)
    bw = K["bowl"]
    res = bw["result"]
    check(res["inside_their_bracket"] and res["zone_at_0.164_at_every_radius"] and res["no_zone_at_0.077_at_every_radius"],
          "the ideal bowl's threshold lies inside the published bracket at every radius")
    A["P4A-BOWL-LO"], A["P4A-BOWL-HI"] = num(res["ideal_bowl_threshold_min"], 3), num(res["ideal_bowl_threshold_max"], 3)
    A["P4A-BOWL-N-RADII"] = words(len(bw["per_radius"]))
    A["P4A-BOWL-R-MIN"], A["P4A-BOWL-R-MAX"] = m_(min(float(k) for k in bw["per_radius"])), m_(max(float(k) for k in bw["per_radius"]))
    dcone = max(abs(v2["smallest_ratio_that_contains_everything_0_20_deg"] - v2["launch_cone_value_0_20_deg"]) for v2 in bw["per_radius"].values())
    dcone = max(dcone, max(abs(v2["smallest_ratio_that_contains_everything_0_5_deg"] - v2["launch_cone_value_0_5_deg"]) for v2 in bw["per_radius"].values()))
    check(dcone <= 0.002, "the containment ratios equal the launch cone within 0.002")
    A["P4A-BOWL-CONE-WORST"] = num(dcone, 4)
    check("is not reproduced" in res["words"], "the one crater case of the published figure is not reproduced")
    sm = K["sampler"]
    check(sm["sampler_finds_a_path_where_the_envelope_has_none"] == 0 and sm["counter_equals_path_following_sampler"], "the sampler finds no path where the envelope has none")
    s32 = sm["by_band_and_height"]["0-3"]["2"]
    A["P4A-SAMPLER-TARGETS"], A["P4A-SAMPLER-ENV"], A["P4A-SAMPLER-MISSED"] = cnt(s32["targets"]), cnt(s32["envelope_direct_path"]), cnt(s32["direct_path_that_the_sampler_misses"])
    A["P4A-SAMPLER-MISSED-PCT"] = pc(s32["direct_path_that_the_sampler_misses"] / s32["envelope_direct_path"], 0)
    lx = K["lunext"]["per_pad"]
    for t, p in pads.items():
        A[f"P4A-CASE-STOPPED-{t}"] = pc(lx[p]["share_of_directions_stopped_inside_the_5m_tile"], 0)
        A[f"P4A-CASE-LEAVE-{t}"] = pc(lx[p]["share_of_directions_leaving_the_5m_tile"], 0)
        A[f"P4A-CASE-CONTACT-{t}"] = m_(lx[p]["contact_inside_tile_m"]["max"])
        fc = lx[p]["far_terrain"]["first_contact_km"]
        A[f"P4A-CASE-FAR-{t}"] = f"{num(fc['min'])} to {num(fc['max'])}{NB}km"
        A[f"P4A-CASE-FAR-MED-{t}"] = f"{num(fc['median'])}{NB}km"
        check(lx[p]["contact_inside_tile_m"]["max"] <= 30, "in the named case every path stopped inside the tile is stopped within 30 m of the launch point")
        check(len(lx[p]["directions_stopped_inside_the_tile_deg"]) == 1, "the stopped directions form one sector")
    check("No agreement in numbers can be shown" in K["lunext"]["words"], "the comparison with NASA's printed case is in words only")
    A["P4A-N-CHECKS"] = words(len(K))

    # ---- added after the internal referee's read (reports/referee_phase7_p4.md); the finding is named at each block
    # finding 6: what the landing circle removes at each pad
    cutA = 1 - sh("A", "0-3") / sh("A", "0-3", var="no_landing_circle")
    cutB = 1 - sh("B", "0-3") / sh("B", "0-3", var="no_landing_circle")
    check(0.93 < cutA < 0.97 and 0.42 < cutB < 0.52, "the landing circle removes about 95 % of the 0-3 share at pad A and about half at pad B")
    A["P4A-CIRCLE-CUT-A3"] = pc(cutA, 0)
    # finding 5: the two baseline pads against the candidates
    ib3 = bands.index("0-3")
    c3 = [C["area_share_no_direct_path"][c_][ib3][hi2][i1k] for c_ in ids]
    below = sum(1 for v_ in c3 if v_ < sh("A", "0-3"))
    A["P4A-CAND-BELOW-PADA-3"] = cnt(below)
    check(below < 0.1 * len(ids), "fewer than a tenth of the candidates have less ground with no direct path than pad A (0-3 band, within 1 km)")
    check(summ["0-3"]["asset 2 m, within 1000 m"]["median"] > 10 * sh("A", "0-3") and summ["0-3"]["asset 2 m, within 1000 m"]["median"] > sh("B", "0-3"),
          "the candidates' median 0-3 share within 1 km is above both baseline pads'")
    # finding 7: candidates within 1,000 m that fail only at the two outlying sites (0-6 band, 6 m asset)
    outl = {"ISRU", "PSR"}
    five = []
    for c_ in near:
        with_path = {s_ for si_, s_ in enumerate(sites) if not nopath(C["critical_height_m"][c_][ib6][si_], 6.0)}
        if with_path and with_path <= outl:
            five.append(c_)
    A["P4A-CAND-OUTLYING-N"] = Words(len(five))
    A["P4A-CAND-OUTLYING-MIN"], A["P4A-CAND-OUTLYING-MAX"] = m_(min(dbase[c_] for c_ in five)), m_(max(dbase[c_] for c_ in five))
    check(len(five) >= 2 and all(dbase[c_] > 500 for c_ in five), "several candidates between 500 and 1,000 m fail the 0-6 condition only at the oxygen plant or the shadowed crater")
    # finding 4: the one candidate behind 'partly' stands on a slope steeper than the band in which it qualifies
    brow = [r_ for r_ in C["rows"] if r_[0] == best][0]
    slope = float(brow[C["columns"].index("slope_plane_deg")])
    A["P4A-CAND-BEST-SLOPE"] = deg(slope, 1)
    A["P4A-CAND-BEST-BELOW"] = m_(zb - zc[best])
    A["P4A-CAND-BEST-ELEV"] = deg(elev(best, 0), 1)
    check(slope > 3.0 and elev(best, 0) > 3.0, "the one qualifying pad of the 0-3 band stands on a slope steeper than 3 degrees and sees the base above 3 degrees")
    check("above the local horizontal" in D["launch_elevation"] and "not the local slope" in D["launch_elevation"], "launch elevation is measured from the horizontal, not from the local slope")
    # finding 8: tall items at sites that count with a low asset height
    A["P4A-BASE-TALL"], A["P4A-POWER-TALL"] = m_(S["BASE"]["tall_item_m"]), m_(S["POWER"]["tall_item_m"])
    check(cb < radio["mast_at_BASE_m"] < S["BASE"]["tall_item_m"], "the lowest 0-6 path over the base from pad B passes below the top of the 10 m mast and of a 30 m tower")
    # finding 1: the shadowed-crater site lies beyond the range limit of pad A's map and has a direct path as a fixed site
    psr = base["PAD_A"]["fixed_sites"]["PSR"]
    check(psr["beyond_range_limit"] and all(v_ == 0 for v_ in psr["critical_height_m"].values()), "from pad A the shadowed-crater site is beyond the range limit and its ground is struck in every band")
    check(all(crit("A", s_, "0-6") == 0 or not nopath(crit("A", s_, "0-6"), 2.0) for s_ in sites), "from pad A every fixed site has a direct path for a 2 m vehicle in the 0-6 band")
    A["P4A-PSR-DIST-A"] = m_(psr["dist_pad_m"])
    # finding 15: a state decided by less than the terrain error
    margin = crit("A", "SCI_1", "0-3") - own["SCI_1"]
    check(0 < margin < P["terrain error"]["value"], "the science site's state under pad A is decided by less than the terrain error")
    A["P4A-SCI-MARGIN-A3"] = m_(margin, 2)
    # finding 29: the published bracket of the bowl check, from the file
    A["P4A-BOWL-BR-LO"], A["P4A-BOWL-BR-HI"] = num(bw["printed"]["never_a_zone_below"], 3), num(bw["printed"]["always_a_zone_above"], 3)
    # finding 16: the sweep of the range limit
    for t in pads:
        r5 = base[pads[t]]["sweeps"]["range_limit_5000m"]["share"]
        for b_ in ("0-3", "0-6"):
            check(abs(float(r5[b_]["2"]["3000"]) - sw(t, "registered_37_points", b_, 3000)) < 0.002, f"the map to 5 km gives the same share within 3 km as the registered map ({b_})")

    if broken:
        raise SystemExit("the article's wording is contradicted by results/E60_ejecta_shadow.json:\n  - " + "\n  - ".join(broken))
    bad = [k for k, v in A.items() if v is None or re.search(r"\b(nan|inf|None)\b", v)]
    if bad:
        raise SystemExit(f"non-finite article values: {bad}")
    return A


def C_pads(E):
    return int(E["candidates_area_share_summary"]["pads"])


def values(allow_pending):
    E = load("E60")
    A = article_values(E)
    for more in (siting_values(load("E61"), E), closure_values(load("E62"), E)):
        clash = set(A) & set(more)
        if clash:
            raise SystemExit(f"value keys defined twice: {sorted(clash)}")
        A.update(more)
    Pv, notes = pending_values(E, allow_pending)
    clash = set(A) & set(Pv)
    if clash:
        raise SystemExit(f"pending keys shadow other keys: {sorted(clash)}")
    A.update(Pv)
    st = reading_status()
    cited = set()
    for part in PARTS:
        for m in re.finditer(r"\[\[cite:([^\]|]+)", open(os.path.join(HERE, part), encoding="utf-8").read()):
            cited.update(k.strip() for k in m.group(1).split(","))
    unknown = sorted(cited - set(st))
    if unknown:
        raise SystemExit(f"citations with no entry in paper/p4/NOTES.md: {unknown}")
    A["P4A-REF-N"] = cnt(len(cited))
    A["P4A-REF-N-ABS"] = cnt(sum(1 for k in cited if st[k] in ("Abstract only", "Title only")))
    return A, notes


# ---------------------------------------------------------------------------------------------------------
# wording rules of paper/p4/NOTES.md, checked on the part files
# ---------------------------------------------------------------------------------------------------------
def check_wording():
    errs = []
    for part in PARTS:
        raw = open(os.path.join(HERE, part), encoding="utf-8").read()
        raw = re.sub(r"<!--.*?-->", "", raw, flags=re.S)
        if "—" in raw or "&mdash;" in raw:
            errs.append(f"{part}: a long dash")
        for blk in re.findall(r"<(?:p|li|figcaption|caption|td)\b[^>]*>.*?</(?:p|li|figcaption|caption|td)>", raw, re.S):
            plain = " ".join(AB.strip_tags(re.sub(r"\{\{[^}]*\}\}", "X", blk)).split())
            unq = re.sub(r"“[^”]*”", " ", plain)                 # what stands outside quotation marks
            for pat, word in FORBIDDEN:
                hit = re.search(pat, unq, re.I)
                if hit:
                    errs.append(f'{part}: "{word}" outside a quotation: ...{unq[max(0, hit.start() - 60):hit.end() + 40]}...')
            if "{{P4A-SH-" in blk and not blk.startswith("<td") and "not modelled" not in plain:
                errs.append(f'{part}: a share of ground is printed without saying what is not modelled: {plain[:110]}...')
    if errs:
        raise SystemExit("the wording rules of paper/p4/NOTES.md are broken:\n  - " + "\n  - ".join(errs))


ARTICLE = AB.Article(
    here=HERE, title=TITLE, short_name="terrain_and_landing_ejecta", parts=PARTS,
    values=values, references=references, figures_script=None)          # the figure script is run below, with the pending flag


def main(argv):
    if "--list-values" in argv:
        V, notes = values(True)
        for k in sorted(V):
            print(f"{k:34s} {AB.strip_tags(V[k])}".encode("ascii", "replace").decode())      # the console may not be UTF-8
        print(f"{len(V)} values, {len(notes)} pending")
        return 0
    if not {"--list-literals", "-h", "--help"} & set(argv):        # a listing or the help text draws no figure
        check_wording()
        if "--no-figures" not in argv:
            figstyle.wait_for_memory(0.4, what="the figure script")
            cmd = [sys.executable, os.path.join(HERE, "figures.py")] + (["--allow-pending"] if "--allow-pending" in argv else [])
            rc = subprocess.run(cmd, cwd=HERE).returncode
            if rc:
                raise AB.BuildError(f"figures.py failed (exit {rc}); the article is not built")
    return AB.main(ARTICLE, [a for a in argv if a != "--no-figures"] + ["--no-figures"])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
