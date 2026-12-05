"""Assemble paper P4 ("Hide Behind the Hill"): fill every {{P4-...}} placeholder, insert the tables, write
paper/p4/paper.html and render the PDF with headless Chrome.

    python paper/p4/build_p4.py [--no-pdf] [--allow-pending] [--strict]

The structure is that of paper/p3/build_p3.py with the smallest changes (paths, title, part list, the results files).

P4 is written BEFORE its experiments have run (paper/atc/PREREG7.md, sections 1 to 6 and 9). Sources (read-only):
results/E20_fit.json (the pad-distance law of the earlier paper, the one result that exists), lunarsim/terrain.py (the
Moon's radius, checked against the constant used here), paper/atc/PREREG7.md (the registered text that the methods
quote, checked word for word), paper/p4/NOTES.md (references) and, once they exist, results/E60_ejecta_shadow.json,
results/E61_pad_siting.json and results/E62_closures.json (names from .team/PLAN-phase7.md; no key is fixed yet).
Until an experiment file exists every key that depends on it is pending and prints as a visible [[PENDING ...]]
marker. While NONE of the three files exists the build is in its pre-results stage: pending keys are allowed without
--allow-pending and the build reports "N pending" (use --strict to refuse them). As soon as one of the files exists
the build behaves as build_p3.py does: a pending key stops the build unless --allow-pending is given, and a key whose
file has landed but whose composing function has not been written against the file's schema stops the build, so that
a result that has landed is never reported as missing and no result is ever typed by hand.

Worked numbers that are arithmetic on stated constants (the curvature drop, the shift of a shadow edge, the wall
example of Section 3.1) are computed here and are placeholders too (P4-CALC-...): they are calculations, not results.

The build fails if any placeholder is left unfilled, if a filled value contains nan or inf, if a placeholder in the
parts is not documented in PLACEHOLDERS.md, if the title is over 20 words, if the abstract's fixed text is over 300
words, if a sentence quoted from the pre-registration is not in PREREG7.md, if a citation number has no reference, if
a reference carries no reading status, or if the text (outside quotations) calls a place behind terrain safe or uses
a word from the hype list.
"""
import argparse
import html
import json
import math
import os
import re
import subprocess
import sys
from typing import Callable, Dict, List

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RES = os.path.join(ROOT, "results")

PARTS = ["part1_front.html", "part2_related.html", "part3_methods.html", "part4_results.html", "part5_back.html"]
PDF = os.path.join(HERE, "hide_behind_the_hill_p4.pdf")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
MINUS, NB, PCT = "&minus;", "&nbsp;", "&#8239;%"

PREREG7 = os.path.join(ROOT, "paper", "atc", "PREREG7.md")
TERRAIN_PY = os.path.join(ROOT, "lunarsim", "terrain.py")
E20 = os.path.join(RES, "E20_fit.json")                      # exists: the fitted law of [6] (experiments/phase3/fit_law.py)
P7_FILES = {"E60": "E60_ejecta_shadow.json", "E61": "E61_pad_siting.json", "E62": "E62_closures.json"}
P7_TASK = {"E60": "B-124 onwards (the ejecta map and its checks)", "E61": "pad siting on the map and in MB-2",
           "E62": "closures in MB-1"}

G_MOON = 1.62                    # m/s^2, the value of Anderson et al. 2026, p. 6 (research note 11, section 11.1)
R_MOON = 1737.4e3                # m, MOON_RADIUS_M of lunarsim/terrain.py (Spec; checked below against the file)
TERRAIN_ERR_M = 0.5              # m, PREREG7 section 9 (Barker et al. 2021: 0.30 to 0.50 m RMS)
WALL_H_M, WALL_D_M, WALL_ASSET_M = 10.0, 200.0, 2.0     # the wall example of Section 3.1 (an illustration, Assumed)
BANDS_DEG = (3.0, 6.0, 12.0, 20.0)                      # upper launch angles of the four registered bands

# Sentences the methods and the discussion quote from PREREG7.md. Each must be in the file, word for word (after
# whitespace is normalised and the bold markers are removed), or the build stops.
PREREG_QUOTES = [
    "No direct path",
    "It is not a statement of safety.",
    "a place has \"no direct path\" only if none exists from any point of the circle",
    "At least one candidate pad within 1,000 m haul of the base leaves every fixed base asset of height up to 6 m with no direct path in the 0-6 degree band, with the 50 m landing circle, the terrain error and the stand-off applied.",
    "Supported: such a pad exists. Partly: it exists in the 0-3 band only. Not supported: not even in the 0-3 band.",
    "In MB-2, pads at the nearest sites that meet H17's condition give a mean delay of urgent cargo at least 15 % below pads at 1,000 m, paired by seed, interval below 0.",
    "Not testable if H17 is not supported at 0-6 degrees.",
    "the mean delay of urgent cargo under the terrain rule equals that under the radius rule (R = 1,000 m) within ±5 % (TOST)",
    "road-hours closed are lower under the terrain rule (paired CI excludes 0)",
    "exposed vehicle-steps are 0 under both rules in every seed",
    "For each baseline pad there is at least one place within 1,000 m that has line of sight to the pad and no direct path in the 0-6 degree band, at an observer height of 2 m, outside the landing circle.",
    "Supported if one exists for both pads; partly if for one.",
    "No shadowed pad near the base: the method does not help at this site without a built berm. We then report the berm height that would shield each fixed asset, and say the site needs distance.",
    "Shadows that vanish when the launch band is widened within its published range: the method is not robust; said so.",
    "A terrain rule with any exposed vehicle-step where the radius rule has none: the rule is unsafe as written.",
    "The map answers \"can a thrown particle reach this place\"; it does not say how much damage it would do.",
]

# Words the paper does not use about itself (quotations are exempt).
HYPE = ("novel", "groundbreaking", "ground-breaking", "breakthrough", "revolutionary", "revolutionise", "revolutionize",
        "unprecedented", "game-chang", "cutting-edge", "state-of-the-art", "paradigm", "seamless", "robustly proves")
# "safe" said of a place: forbidden outside quotations (PLAN-phase7 section 14.4; PREREG7 section 9, "Meaning").
SAFE_PATTERNS = (r"\b(is|are|was|were|stays?|remains?|be|being|kept|keeps?|made|makes?|become|becomes)\s+safe\b",
                 r"\bsafe\s+(behind|place|places|spot|spots|side|zone|zones|area|areas|point|points|pad|pads|site|sites|shelter|shelters)\b",
                 r"\bsafely\s+(behind|shielded|sheltered|hidden|out)\b")
STATUS_WORDS = ("Read in full", "Read in part", "Abstract only", "Title only", "Own work")


# ---------------------------------------------------------------------------------------------------------
# formatting
# ---------------------------------------------------------------------------------------------------------
def _fin(x):
    x = float(x)
    if not math.isfinite(x):
        raise ValueError(f"non-finite value {x} reached a number format")
    return x


def num(x, nd=0, sign=False):
    x = _fin(x)
    s = f"{abs(x):,.{nd}f}"
    zero = float(s.replace(",", "")) == 0
    return (MINUS if (x < 0 and not zero) else ("+" if sign and not zero else "")) + s


def unit(x, u, nd=0, sign=False):
    return f"{num(x, nd, sign)}{NB}{u}"


def pc(x, nd=1, sign=False):
    """x is a share (0-1), printed in percent."""
    return f"{num(100 * _fin(x), nd, sign)}{PCT}"


def cnt(x):
    return num(x, 0)


class Pending(Exception):
    pass


class Landed(Exception):
    """An awaited result is now in its file, and its composing function has not been written against the file's schema."""


AWAITED: List[str] = []          # kept from build_p3.py; P4 has no awaited key at this stage (everything is pending)


def _need(path, what):
    if not os.path.exists(path):
        raise Pending(f"{what} ({os.path.relpath(path, ROOT)}) has not landed")


def _get(d, *keys):
    """Walk a nested dict; a missing key is a Pending (the file exists but lacks the field), named precisely."""
    for k in keys:
        if not isinstance(d, dict) or k not in d:
            raise Pending(f"field {'.'.join(map(str, keys))} missing from the file")
        d = d[k]
    return d


# ---------------------------------------------------------------------------------------------------------
# data
# ---------------------------------------------------------------------------------------------------------
class R:
    def __init__(self):
        jl = lambda f: json.load(open(f, encoding="utf-8"))
        self.prereg = open(PREREG7, encoding="utf-8").read()
        self.terrain_py = open(TERRAIN_PY, encoding="utf-8").read()
        self.e20 = jl(E20) if os.path.exists(E20) else None
        self.p7 = {k: (jl(os.path.join(RES, f)) if os.path.exists(os.path.join(RES, f)) else None)
                   for k, f in P7_FILES.items()}

    def pre_results(self) -> bool:
        return all(v is None for v in self.p7.values())

    def need(self, tag):
        """The results file of experiment `tag`, or Pending while it is absent."""
        _need(os.path.join(RES, P7_FILES[tag]), f"{tag}, {P7_TASK[tag]}")
        return self.p7[tag]

    def e20_standoff(self):
        _need(E20, "the fitted law of the earlier paper")
        return _get(self.e20, "pooled", "log_delay_prio1_mean_h", "coef", "standoff")


# ---------------------------------------------------------------------------------------------------------
# the wall (Proposition 1 of Section 3.1), computed here so that no number of the example is typed
# ---------------------------------------------------------------------------------------------------------
def wall_edge(H, d, theta_deg, h=0.0):
    """Distance from the source to the far edge of the region with no direct path behind a wall of height H at distance d,
    for an asset of height h, launch elevations 0..theta and every speed (flat ground): the larger root of
    x tan(theta) - (d tan(theta) - H) x^2 / d^2 = h. None when d tan(theta) <= H (no path of the band passes the wall)."""
    t = math.tan(math.radians(theta_deg))
    m = d * t - H
    if m <= 0:
        return None
    disc = d * d * t * t - 4 * h * m
    if disc < 0:
        raise ValueError("asset taller than the bounding path's apex")
    return d * (d * t + math.sqrt(disc)) / (2 * m)


def wall_vstar(H, d, theta_deg, g=G_MOON):
    """Speed of the bounding path (launch elevation theta, grazing the wall top)."""
    t = math.tan(math.radians(theta_deg))
    m = d * t - H
    return None if m <= 0 else math.sqrt(g * d * d * (1 + t * t) / (2 * m))


def wall_selfcheck():
    """The closed form against a direct search over speeds and angles at one wall (cheap; a few thousand paths). Returns the
    largest absolute difference in metres over the four bands."""
    H, d, g = WALL_H_M, WALL_D_M, G_MOON
    worst = 0.0
    for th in BANDS_DEG:
        t_max = math.tan(math.radians(th))
        best = math.inf
        vs = wall_vstar(H, d, th)
        for iv in range(0, 400):
            v = vs * (0.90 + 0.002 * iv)                 # speeds from 0.90 to 1.70 of the bounding speed
            for ia in range(1, 201):
                u = t_max * ia / 200.0
                c = g * (1 + u * u) / (2 * v * v)
                if u * d - c * d * d >= H:               # the path passes above the wall top
                    best = min(best, u / c)              # where it lands
        worst = max(worst, abs(best - wall_edge(H, d, th)))
    return worst


def _tab(caption, head, rows, cls="", note=""):
    out = [f'<table class="{cls}">', f"<caption>{caption}</caption>",
           "<thead><tr>" + "".join(f"<th>{h}</th>" for h in head) + "</tr></thead>", "<tbody>"]
    out += ["<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows]
    out += ["</tbody></table>"] + ([f'<p class="tabnote">{note}</p>'] if note else [])
    return "\n".join(out)


def table_wall_example():
    H, d, h = WALL_H_M, WALL_D_M, WALL_ASSET_M
    rows = []
    for th in BANDS_DEG:
        x0, xh, vs = wall_edge(H, d, th), wall_edge(H, d, th, h), wall_vstar(H, d, th)
        rows.append([f"0&ndash;{num(th)}&deg;", unit(d * math.tan(math.radians(th)), "m", 1), unit(x0 - d, "m"),
                     unit(xh - d, "m"), unit(H / math.tan(math.radians(th)), "m"), unit(vs, "m/s")])
    return _tab(f"Table 3. Proposition 1 evaluated for one wall: height H = {num(H)}&nbsp;m at d = {num(d)}&nbsp;m from the source, "
                f"flat ground, every speed, the four registered launch bands. These are values of the closed form, computed by the "
                f"build script; they are an illustration and not a result of E60.",
                ["Launch band", "d tan &theta;", "Shadow on the ground, L", f"Shadow for an asset of {num(h)}&nbsp;m",
                 "Straight-ray value, H / tan &theta;", "Speed of the bounding path, v*"], rows,
                note="The shadow is the stretch behind the wall that no path of the band reaches directly. It shortens as the band widens, "
                     "and it is far longer than the straight-ray value when d tan &theta; is close to H.")


# ---------------------------------------------------------------------------------------------------------
# values
# ---------------------------------------------------------------------------------------------------------
# Every result of E60, E61 and E62 the text prints: (key, experiment, what it is). No schema is fixed yet ("key to be fixed
# by BACKEND" in PLACEHOLDERS.md), so each key is Pending while its file is absent and Landed as soon as it exists.
RESULT_KEYS = [
    ("P4-KP-SHIELD", "E61", "key point: the H17 verdict in one sentence"),
    ("P4-KP-SITING", "E61", "key point: the H18 verdict in one sentence"),
    ("P4-KP-CLOSURES", "E62", "key point: the H19 verdict in one sentence"),
    ("P4-KP-WATCH", "E60", "key point: the H23 verdict in one sentence"),
    ("P4-ABS-E60-CLAUSE", "E60", "abstract: the checks and the map"),
    ("P4-ABS-E61-CLAUSE", "E61", "abstract: pad siting, H17 and H18"),
    ("P4-ABS-E62-CLAUSE", "E62", "abstract: closures, H19"),
    ("P4-PLAIN-RESULT", "E61", "plain-language summary: what was found, in two sentences"),
    ("P4-INTRO-RESULTS", "E62", "introduction: the results paragraph (E60, E61 and E62 together)"),
    ("P4-N-FIXED-ASSETS", "E60", "the number of fixed base assets of the scenario"),
    ("P4-N-CANDIDATES", "E61", "the number of candidate pads that pass the slope and roughness limits"),
    ("P4-R5-T-DEFAULT", "E62", "the engine's default closure window T, as run"),
    ("P4-N-SEEDS", "E62", "seeds per cell as run"),
    ("P4-DEFINITIONS-SENTENCE", "E60", "what BACKEND's Definitions block fixed, and its date"),
    ("P4-E60-CHECK-PLANE", "E60", "check: the flat plane"),
    ("P4-E60-CHECK-WALL", "E60", "check: the wall against Proposition 1"),
    ("P4-E60-CHECK-BOWL", "E60", "check: Anderson's depth-to-diameter thresholds on an ideal bowl"),
    ("P4-E60-CHECK-LUNEXT", "E60", "check: the published LUNEXT case, in words and extent"),
    ("P4-E60-MAP-SENTENCE", "E60", "the share of ground with no direct path by distance, band and asset height"),
    ("P4-E60-ERROR-SENTENCE", "E60", "what the landing circle, the terrain error and the stand-off remove"),
    ("P4-H23-VERDICT-SENTENCE", "E60", "the H23 verdict"),
    ("P4-E60-RADIO-SENTENCE", "E60", "shelter and watch points that keep a radio link to the base"),
    ("P4-H17-VERDICT-SENTENCE", "E61", "the H17 verdict"),
    ("P4-E61-SITING-SENTENCE", "E61", "candidates by haul distance; the trade-off front"),
    ("P4-H18-VERDICT-SENTENCE", "E61", "the H18 verdict"),
    ("P4-E61-BERM-SENTENCE", "E61", "the second baseline, NASA's berm layout (a description, not a test)"),
    ("P4-E61-USEDUP-SENTENCE", "E61", "candidate pads against the landings of each phase"),
    ("P4-H19-VERDICT-SENTENCE", "E62", "the H19 verdict, clause by clause"),
    ("P4-E62-COST-SENTENCE", "E62", "road-hours closed, vehicle-hours sheltering, delay and deliveries under each rule"),
    ("P4-E62-SWEEP-SENTENCE", "E62", "the sweeps of the radius and of the closing times"),
    ("P4-AGAINST-SENTENCE", "E62", "which of the registered outcomes that count against the method occurred"),
    ("P4-PTA-STATUS-SENTENCE", "E62", "the status of each hypothesis, for Section 8"),
    ("P4-CONCLUSION", "E62", "the conclusion (150 to 250 words)"),
]
RESULT_TABLES = {
    "E60_checks": ("E60", "Table 4, the four checks of the map"),
    "E60_area": ("E60", "Table 5, share of ground with no direct path by distance from the pad, launch band and asset height"),
    "E60_watch": ("E60", "Table 6, watch points and shelter points per baseline pad, with the radio link"),
    "E61_candidates": ("E61", "Table 7, candidate pads by haul distance and launch band"),
    "E61_engine": ("E61", "Table 8, MB-2 under the two pad layouts"),
    "E62_closures": ("E62", "Table 9, MB-1 under the radius rule and the terrain rule"),
}


def values(r: R, allow_pending: bool):
    V: Dict[str, str] = {}
    pending: List[str] = []
    broken: List[str] = []

    def check(cond, claim):
        if not cond:
            broken.append(claim)

    def fill(key, fn: Callable[[], str], tag):
        try:
            V[key] = fn()
        except Pending as e:
            if not allow_pending:
                raise SystemExit(f"{key}: pending ({e}); rerun with --allow-pending to build a draft")
            pending.append(f"{key}: {e}")
            V[key] = f'<span class="pending">[[PENDING {tag}]]</span>'
        except Landed as e:
            if not allow_pending:
                raise SystemExit(f"{key}: {e}; write its composing function in build_p4.py (PLACEHOLDERS.md)")
            pending.append(f"{key}: LANDED, composer not written ({e})")
            V[key] = f'<span class="pending">[[PENDING {tag}: landed, composer not written]]</span>'

    def landed(what, getter):
        """For a result whose schema is not known yet: Pending while it is absent, Landed once it is there."""
        getter()
        raise Landed(f"{what} is now in its results file")

    # --- the one result that exists: the pad-distance law of the earlier paper [6] --------------------------------
    def e20_pct():
        return pc(math.exp(_fin(r.e20_standoff()["coef"])) - 1, 1, sign=True)

    def e20_ci():
        lo, hi = r.e20_standoff()["ci95"]
        return f"[{pc(math.exp(_fin(lo)) - 1, 1, sign=True)}, {pc(math.exp(_fin(hi)) - 1, 1, sign=True)}]"

    def e20_rows():
        return cnt(_get(r.e20, "pooled", "log_delay_prio1_mean_h", "n"))
    fill("P4-E20-PCT-PER-KM", e20_pct, "E20")
    fill("P4-E20-CI", e20_ci, "E20")
    fill("P4-E20-N-ROWS", e20_rows, "E20")
    if r.e20 is not None:
        c = r.e20_standoff()
        check(c["coef"] > 0 and c["ci95"][0] > 0, "the fitted effect of pad distance on urgent delay is positive, interval above zero")
        check("standoff" in str(_get(r.e20, "design", "regressors")) and "% per unit" in str(_get(r.e20, "design", "responses")),
              "E20_fit.json fits ln(delay) on the pad standoff in km, so 100*(exp(b)-1) is percent per kilometre")

    # --- constants and calculations (not results) -------------------------------------------------------------------
    m = re.search(r"^MOON_RADIUS_M\s*=\s*([0-9_.]+)", r.terrain_py, re.M)
    check(bool(m) and abs(float(m.group(1).replace("_", "")) - R_MOON) < 1e-6, "R_MOON equals MOON_RADIUS_M of lunarsim/terrain.py")
    check("bulge = s * (L - s) / (2 * MOON_RADIUS_M)" in r.terrain_py, "the line-of-sight routine includes the chord bulge s (L - s) / 2R")
    check("h_a=10.0, h_b=2.0" in r.terrain_py, "place_pads tests the sight line from 10 m above the pad to 2 m above the base")
    V["P4-G-MOON"] = f"{G_MOON:.2f}"
    V["P4-R-MOON-KM"] = num(R_MOON / 1000.0, 1)
    V["P4-CALC-DROP-1KM"] = unit(1000.0 ** 2 / (2 * R_MOON), "m", 2)
    V["P4-CALC-DROP-3KM"] = unit(3000.0 ** 2 / (2 * R_MOON), "m", 1)
    V["P4-CALC-EDGE-3DEG"] = unit(TERRAIN_ERR_M / math.tan(math.radians(3.0)), "m", 1)
    V["P4-CALC-EDGE-1DEG"] = unit(TERRAIN_ERR_M / math.tan(math.radians(1.0)), "m")
    V["P4-CALC-RANGE-100-3DEG"] = unit(100.0 ** 2 * math.sin(math.radians(6.0)) / G_MOON, "m")
    V["P4-CALC-RANGE-400-3DEG"] = unit(400.0 ** 2 * math.sin(math.radians(6.0)) / G_MOON / 1000.0, "km", 1)
    V["P4-CALC-RANGE-1000-3DEG"] = unit(1000.0 ** 2 * math.sin(math.radians(6.0)) / G_MOON / 1000.0, "km")
    V["P4-CALC-V-CIRCULAR"] =unit(math.sqrt(G_MOON * R_MOON) / 1000.0, "km/s", 2)
    V["P4-CALC-CONE-6DEG-1KM"] = unit(1000.0 * math.tan(math.radians(6.0)) + 1000.0 ** 2 / (2 * R_MOON), "m")
    V["P4-WALL-H"] = unit(WALL_H_M, "m")
    V["P4-WALL-D"] = unit(WALL_D_M, "m")
    # what the text says in words about the example, checked against the numbers
    L = {th: wall_edge(WALL_H_M, WALL_D_M, th) - WALL_D_M for th in BANDS_DEG}
    check(all(L[a] > L[b] for a, b in zip(BANDS_DEG, BANDS_DEG[1:])), "the wall's shadow shortens as the launch band widens")
    check(all(L[th] > WALL_H_M / math.tan(math.radians(th)) for th in BANDS_DEG), "the closed form exceeds the straight-ray value H / tan(theta)")
    check(wall_selfcheck() < 0.01 * WALL_D_M, "the closed form of Proposition 1 agrees with a direct search over speeds and angles")
    check(abs(TERRAIN_ERR_M / math.tan(math.radians(3.0)) - 9.5) < 0.05, "a 0.5 m height error moves a 3 degree shadow edge by about 9.5 m (PLAN 14.4)")
    check(all(10.0 <= wall_vstar(WALL_H_M, WALL_D_M, th) <= 2380.0 for th in BANDS_DEG),
          "the bounding speed of the wall example lies inside the registered speed band, so the bound is attained")

    # --- sentences quoted from the pre-registration -----------------------------------------------------------------
    flat = " ".join(r.prereg.replace("**", "").split())
    for q in PREREG_QUOTES:
        check(" ".join(q.split()) in flat, f"quoted from PREREG7.md, word for word: {q[:70]}...")

    # --- the results of E60, E61, E62 (all pending until the files exist) ---------------------------------------------
    for key, tag, what in RESULT_KEYS:
        fill(key, lambda tag=tag, what=what: landed(what, lambda: r.need(tag)), tag)

    V["P4-REFERENCES"], ref_stats = references()
    V["P4-REF-N-OTHERS"] = cnt(ref_stats["n"] - ref_stats["Own work"])
    V["P4-REF-N-THIN"] = cnt(ref_stats["Abstract only"] + ref_stats["Title only"])
    T ={"wall_example": table_wall_example()}
    for name, (tag, caption) in RESULT_TABLES.items():
        try:
            landed(caption, lambda tag=tag: r.need(tag))
        except Pending as e:
            if not allow_pending:
                raise SystemExit(f"TABLE:{name} pending ({e}); rerun with --allow-pending to build a draft")
            pending.append(f"TABLE:{name}: {e}")
            T[name] = f'<p class="pending">[[PENDING {tag}: {caption}]]</p>'
        except Landed as e:
            if not allow_pending:
                raise SystemExit(f"TABLE:{name}: {e}; write its builder in build_p4.py (PLACEHOLDERS.md)")
            pending.append(f"TABLE:{name}: LANDED, builder not written ({e})")
            T[name] = f'<p class="pending">[[PENDING {tag}: {caption}; landed, builder not written]]</p>'
    if broken:
        raise SystemExit("claims contradicted by the data:\n  " + "\n  ".join(dict.fromkeys(broken)))
    return V, T, pending, ref_stats


# ---------------------------------------------------------------------------------------------------------
# references
# ---------------------------------------------------------------------------------------------------------
def link_urls(txt: str) -> str:
    """Wrap every URL of an (already HTML-escaped) reference in a link. Punctuation that ends the sentence or the list item around the
    URL (a semicolon, comma, full stop, or a closing bracket the URL did not open) stays outside the link."""
    def one(u):
        url, tail = u.group(1), ""
        while url:
            if url[-1] in ";,.:" or (url[-1] == ")" and url.count("(") < url.count(")")):
                url, tail = url[:-1], url[-1] + tail
            elif re.search(r"&(#x?[0-9A-Fa-f]+|[A-Za-z]+)$", url) and tail.startswith(";"):     # an HTML entity is part of the URL, not punctuation
                url, tail = url + ";", tail[1:]
                break
            else:
                break
        return f'<a href="{url}">{url}</a>{tail}'
    return re.sub(r"(https?://[^\s<]+)", one, txt)


def references():
    """The list from NOTES.md. Every entry must carry exactly one reading status (the last status phrase in the entry counts):
    Read in full, Read in part, Abstract only, Title only, or Own work. A trailing (MB.. ) tag names the research note and is not printed."""
    notes = open(os.path.join(HERE, "NOTES.md"), encoding="utf-8").read()
    out = ['<ol class="refs">']
    seen, stats = [], {s: 0 for s in STATUS_WORDS}
    for m in re.finditer(r"^\[(\d+)\]\s+(.+?)(?=\n\n|\n\[\d+\]|\n## |\Z)", notes, re.S | re.M):
        raw = " ".join(m.group(2).split())
        raw = re.sub(r"\s*\((MB|OWN)[^)]*\)\s*$", "", raw)
        found = [(raw.rfind(s), s) for s in STATUS_WORDS if s in raw]
        if not found:
            raise SystemExit(f"reference [{m.group(1)}] carries no reading status ({', '.join(STATUS_WORDS)})")
        stats[max(found)[1]] += 1
        txt = html.escape(raw)
        txt = re.sub(r"\*(.+?)\*", r"<i>\1</i>", txt)
        txt = link_urls(txt)
        out.append(f'<li value="{m.group(1)}">{txt}</li>')
        seen.append(int(m.group(1)))
    if len(out) < 2:
        raise SystemExit("no references found in NOTES.md")
    if seen != list(range(1, len(seen) + 1)):
        raise SystemExit(f"reference numbers in NOTES.md are not 1..{len(seen)} in order: {seen}")
    if re.search(r'href="[^"]*(?<!&amp)[;,]"', "\n".join(out)):
        raise SystemExit("a reference link ends in punctuation")
    stats["n"] = len(seen)
    return "\n".join(out + ["</ol>"]), stats


def cited_numbers(body: str) -> set:
    """Reference numbers cited in the running text: the leading numbers of every [..] group that starts with a digit
    ([8], [9, 10], [24&ndash;28], [11, p. 6], [2, pp. 25, 31]); numbers after 'p.', 'pp.', 'slide' or 'section' are pages."""
    out = set()
    for g in re.findall(r"\[(\d[^\]\[]{0,80})\]", body):
        for piece in g.split(";"):
            piece = re.split(r",?\s*(?:pp?\.|slides?|sections?|Table|eq\.)", piece)[0]
            for a, b in re.findall(r"(\d+)(?:\s*(?:&ndash;|\u2013|-)\s*(\d+))?", piece):
                out.update(range(int(a), int(b) + 1) if b else [int(a)])
    return out


# ---------------------------------------------------------------------------------------------------------
# build
# ---------------------------------------------------------------------------------------------------------
def build(no_pdf: bool, allow_pending: bool, strict: bool):
    r = R()
    if r.pre_results() and not strict:
        allow_pending = True
        print("stage: pre-results (none of", ", ".join(P7_FILES.values()), "exists); pending keys print as visible markers")
    V, T, pending, ref_stats = values(r, allow_pending)
    bad = {k: v for k, v in V.items() if re.search(r"\b(nan|inf|NaN|None)\b", v)}
    if bad:
        raise SystemExit(f"non-finite values: {bad}")
    doc = "\n".join(open(os.path.join(HERE, p), encoding="utf-8").read() for p in PARTS)
    for name, body in T.items():
        marker = f"<!-- TABLE:{name} -->"
        if marker not in doc:
            raise SystemExit(f"{marker} marker missing from the parts")
        doc = doc.replace(marker, body)
    stripped = re.sub(r"<!--.*?-->", "", doc, flags=re.S)
    used = set(re.findall(r"\{\{(P4-[A-Z0-9.-]+)\}\}", stripped))
    doc = re.sub(r"\{\{(P4-[A-Z0-9.-]+)\}\}", lambda x: V[x.group(1)] if x.group(1) in V else x.group(0), doc)
    left = sorted(set(re.findall(r"\{\{P4-[^}]*\}\}", re.sub(r"<!--.*?-->", "", doc, flags=re.S))))
    if left:
        raise SystemExit(f"unfilled placeholders: {left}")
    body = re.sub(r"<[^>]+>", " ", re.sub(r"<!--.*?-->", "", doc, flags=re.S))
    if re.search(r"\b(nan|NaN|inf)\b", body):
        raise SystemExit("nan/inf in the assembled text: " + re.search(r".{40}\b(nan|NaN|inf)\b.{40}", body).group(0))
    listed = open(os.path.join(HERE, "PLACEHOLDERS.md"), encoding="utf-8").read()
    listed_keys = set(re.findall(r"(?<![A-Za-z0-9-])P4-[A-Z0-9.-]+(?![A-Za-z0-9-])", listed))
    listed_keys = {k.rstrip(".-") for k in listed_keys}
    undocumented = sorted(k for k in used if k not in listed_keys)
    if undocumented:
        raise SystemExit(f"placeholders in the parts but not in PLACEHOLDERS.md: {undocumented}")
    unused = sorted(k for k in V if k not in used and k != "P4-REFERENCES")
    if unused:
        print("note: values not used in the text:", ", ".join(unused))
    checks = sorted(set(re.findall(r"\[\[CHECK:[^\]]*\]\]", body)))
    if checks:
        print(f"note: {len(checks)} [[CHECK]] items remain in the text")

    # the wording rules of this paper, on the text outside quotations and outside the reference list
    main = re.sub(r'<ol class="refs">.*?</ol>', " ", re.sub(r"<!--.*?-->", "", doc, flags=re.S), flags=re.S)
    main = html.unescape(re.sub(r"<[^>]+>", " ", main))
    unq = re.sub(r"\u201c[^\u201d]{0,1500}\u201d", " ", main)
    for pat in SAFE_PATTERNS:
        hit = re.search(r".{0,60}" + pat + r".{0,40}", unq, re.I | re.S)
        if hit:
            raise SystemExit("the text calls a place safe (the state is 'no direct path'): ..." + " ".join(hit.group(0).split()) + "...")
    for w in HYPE:
        hit = re.search(r".{0,50}\b" + re.escape(w) + r".{0,30}", unq, re.I | re.S)
        if hit:
            raise SystemExit(f"hype word '{w}' in the text: ..." + " ".join(hit.group(0).split()) + "...")
    cited = cited_numbers(html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r'<ol class="refs">.*?</ol>', " ", stripped, flags=re.S))))
    beyond = sorted(n for n in cited if n < 1 or n > ref_stats["n"])
    if beyond:
        raise SystemExit(f"citations with no reference: {beyond}")
    uncited = sorted(set(range(1, ref_stats["n"] + 1)) - cited)
    if uncited:
        print("note: references not cited in the text:", uncited)

    m = re.search(r'<div class="abstract"[^>]*>(.*?)<p class="kw">', doc, re.S)
    if not m:
        raise SystemExit("abstract block not found")
    abs_text = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<!--.*?-->", "", m.group(1), flags=re.S)))
    n_abs = len(abs_text.replace("Abstract.", "").split())
    n_fixed = len(re.sub(r"\[\[PENDING[^\]]*\]\]", " ", abs_text).replace("Abstract.", "").split())
    if n_fixed > 300:
        raise SystemExit(f"the abstract's fixed text has {n_fixed} words; the limit is 300 with the results in")
    if not 250 <= n_abs <= 300:
        msg = f"abstract has {n_abs} words ({n_fixed} of them fixed text); the target is 250-300"
        if "[[PENDING" in abs_text:          # a marker in the abstract itself changes the count; a pending key elsewhere does not excuse it
            print("note:", msg, "(pending markers change the count)")
        else:
            raise SystemExit(msg)
    else:
        print(f"abstract: {n_abs} words")
    m = re.search(r'<h2 id="p4-sec-conclusion">.*?</h2>(.*?)<h2', doc, re.S)
    con_text = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<!--.*?-->", "", m.group(1), flags=re.S)))
    n_con = len(con_text.split())
    if not 150 <= n_con <= 250:
        msg = f"conclusion has {n_con} words; the target is 150-250"
        if "[[PENDING" in con_text:
            print("note:", msg, "(pending markers change the count)")
        else:
            raise SystemExit(msg)
    else:
        print(f"conclusion: {n_con} words")
    title = re.search(r"<title>(.*?)</title>", doc, re.S).group(1)
    if len(title.split()) > 20:
        raise SystemExit(f"title has {len(title.split())} words; the limit is 20")
    kw = re.search(r'<p class="kw"><b>Keywords:</b>(.*?)</p>', doc, re.S).group(1)
    n_kw = len([k for k in kw.split(",") if k.strip()])
    if not 4 <= n_kw <= 6:
        raise SystemExit(f"{n_kw} keywords; the target is 4-6")
    out = os.path.join(HERE, "paper.html")
    open(out, "w", encoding="utf-8", newline="\n").write(doc)
    # values.json holds what the build filled from files and calculations; a pending key is not a value and is not written.
    json.dump({k: v for k, v in V.items() if k != "P4-REFERENCES" and "[[PENDING" not in v},
              open(os.path.join(HERE, "values.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    if not allow_pending and re.search(r"\[\[(PENDING|CHECK)", doc):
        raise SystemExit("a [[PENDING or [[CHECK marker would print: " + re.search(r".{60}\[\[(PENDING|CHECK).{60}", doc, re.S).group(0))
    print("references:", ref_stats["n"], "(" + ", ".join(f"{s.lower()} {ref_stats[s]}" for s in STATUS_WORDS) + ")")
    print("wrote", out, f"({len(V)} values, {len(used)} placeholders used, {len(pending)} pending, {len(AWAITED)} awaited)")
    for p in pending:
        print("  pending:", p)
    for p in AWAITED:
        print("  awaited:", p)
    if not no_pdf and os.path.exists(CHROME):
        cmd = [CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
               f"--print-to-pdf={PDF}", "file:///" + out.replace("\\", "/")]
        rc = subprocess.run(cmd, capture_output=True, timeout=180).returncode
        print("chrome exit", rc, "pdf", os.path.exists(PDF), os.path.getsize(PDF) if os.path.exists(PDF) else 0)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-pdf", action="store_true", help="skip the Chrome render")
    ap.add_argument("--allow-pending", action="store_true",
                    help="fill keys whose experiment has not run with a visible [[PENDING]] marker")
    ap.add_argument("--strict", action="store_true",
                    help="refuse pending keys even in the pre-results stage (what the build does by itself once a results file exists)")
    a = ap.parse_args()
    build(a.no_pdf, a.allow_pending, a.strict)
