"""Assemble the extended technical report of paper P4, "How Much Does Terrain Shield a Moon Base from Landing Ejecta?":
fill every {{P4-...}} and {{P4A-...}} placeholder, insert the tables, number sections, equations, figures and tables,
write paper/p4/paper.html and render the PDF with headless Chrome.

    python paper/p4/build_p4.py [--no-pdf] [--write-placeholders]

The report stands behind the article (paper/p4/article/): it keeps the full survey of prior work, the model with its
derivations, the design with the registered sentences quoted word for word, and every table of the three experiments.

Where the numbers come from. No composing code of the article is repeated here:
  {{P4A-...}}  every value the article prints, taken from paper/p4/article/build_article.py (article_values,
               siting_values, closure_values), with that script's check for every direction or verdict;
  {{P4-...}}   what only the report holds: paper/p4/report_p4.py writes the full tables row by row from
               results/E60_ejecta_shadow.json, results/E61_pad_siting.json, results/E62_closures.json and
               results/vv_phase7.json, and a few values with their own checks; this script adds the arithmetic on
               stated constants (P4-CALC-..., the wall example) and the one figure quoted from the earlier paper
               (results/E20_fit.json).
Figures are the article's fourteen, read from article/fig/ (not redrawn here).

Markup in the parts, resolved here: [[cite:8,9|p.&nbsp;3]] (numbers of the reference list in NOTES.md),
[[fig:x]] / [[fign:x]], [[tab:x]] / [[tabn:x]], [[sec:x]] / [[secn:x]], [[eq:x]] for <figure id="fig-x">,
<table id="tab-x">, <h2|h3 id="sec-x">, <div class="eq" id="eq-x">; <!-- TABLE:name --> for a table of report_p4.py.

The build fails if a check fails, if a placeholder is left unfilled or is not documented in PLACEHOLDERS.md, if a
value holds nan or inf, if a reference of the text does not resolve, if a sentence quoted from the pre-registration
is not in PREREG7.md or not in the text, if a citation has no reference, if a reference carries no reading status,
if the title is not the article's, if the abstract is not 250 to 300 words or the conclusion not 150 to 250, if a
pending or check marker would print, if text of the draft written before the experiments is left, or if the text
(outside quotations) calls a place safe, shielded or protected, uses a word of the hype list, or prints a share of
ground in a paragraph or caption that does not say what is not modelled.

Importing this module reads and writes nothing (the article's build imports it for its number formats).
"""
import argparse
import html
import json
import math
import os
import re
import subprocess
import sys
from typing import Dict, List

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RES = os.path.join(ROOT, "results")
ARTICLE = os.path.join(HERE, "article")

PARTS = ["part1_front.html", "part2_related.html", "part3_methods.html", "part4_results.html", "part5_back.html"]
PDF = os.path.join(HERE, "terrain_and_landing_ejecta_p4.pdf")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
MINUS, NB, PCT = "&minus;", "&nbsp;", "&#8239;%"

PREREG7 = os.path.join(ROOT, "paper", "atc", "PREREG7.md")
TERRAIN_PY = os.path.join(ROOT, "lunarsim", "terrain.py")
E20 = os.path.join(RES, "E20_fit.json")                      # the fitted law of [6] (experiments/phase3/fit_law.py)
VV7 = os.path.join(RES, "vv_phase7.json")
REFEREE = os.path.join(ROOT, "reports", "referee_phase7_p4.md")
REFEREE2 = os.path.join(ROOT, "reports", "referee_phase7_p4_report.md")       # the referee read of this report
EJECTA_PY = os.path.join(ROOT, "lunarsim", "atc", "ejecta.py")

G_MOON = 1.62                    # m/s^2, the value of Anderson et al. 2026, p. 6 (research note 11, section 11.1)
R_MOON = 1737.4e3                # m, MOON_RADIUS_M of lunarsim/terrain.py (Spec; checked below against the file)
TERRAIN_ERR_M = 0.5              # m, PREREG7 section 9 (Barker et al. 2021: 0.30 to 0.50 m RMS)
WALL_H_M, WALL_D_M, WALL_ASSET_M = 10.0, 200.0, 2.0     # the wall example of Section 3.1 (an illustration, Assumed)
BANDS_DEG = (3.0, 6.0, 12.0, 20.0)                      # upper launch angles of the four registered bands

# Sentences the report quotes from PREREG7.md. Each must be in the file word for word (after whitespace is normalised
# and the bold markers are removed) AND in the text of the report, or the build stops.
PREREG_QUOTES = [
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
    # section 10, definitions fixed before any map
    "Haul distance is route distance on the road graph, as the engine drives it; the straight-line distance is reported beside it.",
    "A lander left in place takes its pad out of the candidate set for later landings in E61's siting table. Reported, not tested.",
    # section 16, after the E61 results
    "What follows decides no hypothesis and is labelled as a description wherever it is shown.",
    "It is not a test of H18, whose condition failed.",
    "Where its delay lies between the 0.5 km and the 1 km pad sets is not measured.",
    # section 17, before any run of E62
    "Every base site has a direct path from PAD_A at 0 to 6 degrees, so the terrain rule is likely to close more than the 1,000 m circle does and clause (b) of H19 may well fail. The clauses are read as registered whatever comes out.",
    "It does not stop a vehicle driving on a road inside R; counter (c) measures that.",
    "A job is planned so that no vehicle is at a closed place during a window: it waits at the last open place on its route until the window ends.",
    "All three for \"supported\"; each clause is reported separately.",
    # sections 18 and 19, after the E62 results
    "It decides no hypothesis and is labelled a description wherever it is shown.",
    "The registered count stays as it is and H19 stays as read.",
    "It decides no hypothesis. Written before the second count was computed.",
    # section 20, after the referee read of this report
    "None decides a hypothesis and none is changed here",
]

# Words the paper does not use about itself (quotations are exempt).
HYPE = ("novel", "groundbreaking", "ground-breaking", "breakthrough", "revolutionary", "revolutionise", "revolutionize",
        "unprecedented", "game-chang", "cutting-edge", "state-of-the-art", "paradigm", "seamless", "robustly proves",
        "dramatic", "remarkabl", "superior")
# "safe" said of a place: forbidden outside quotations (PLAN-phase7 section 14.4; PREREG7 section 9, "Meaning").
SAFE_PATTERNS = (r"\b(is|are|was|were|stays?|remains?|be|being|kept|keeps?|made|makes?|become|becomes)\s+safe\b",
                 r"\bsafe\s+(behind|place|places|spot|spots|side|zone|zones|area|areas|point|points|pad|pads|site|sites|shelter|shelters)\b",
                 r"\bsafely\s+(behind|shielded|sheltered|hidden|out)\b")
# the wording rules of the reframe (paper/p4/NOTES.md), as in the article, plus "shielded" said of a place
REPORT_FORBIDDEN = [(r"\bshielded\b", "shielded")]
# text of the draft that was written before the experiments ran
STALE = ("this draft", "has not been run", "have not been run", "has not been computed", "Hide Behind the Hill", "written before its experiments",
         "will hold the results", "to be tested", "as registered; no row")
STATUS_WORDS = ("Read in full", "Read in part", "Abstract only", "Title only", "Own work")


# ---------------------------------------------------------------------------------------------------------
# formatting (the article's build imports these)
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


def table_wall_example():
    H, d, h = WALL_H_M, WALL_D_M, WALL_ASSET_M
    rows = []
    for th in BANDS_DEG:
        x0, xh, vs = wall_edge(H, d, th), wall_edge(H, d, th, h), wall_vstar(H, d, th)
        rows.append([f"0&ndash;{num(th)}&deg;", unit(d * math.tan(math.radians(th)), "m", 1), unit(x0 - d, "m"),
                     unit(xh - d, "m"), unit(H / math.tan(math.radians(th)), "m"), unit(vs, "m/s")])
    head = ["Launch band", "<var>d</var> tan <var>&theta;</var>", "Region on the ground, <var>L</var>", f"Region for an asset of {num(h)}&nbsp;m",
            "Straight-ray value, <var>H</var> / tan <var>&theta;</var>", "Speed of the bounding path, <var>v</var>*"]
    out = ['<div class="tabcap" id="tab-wall">'
           f"Proposition 1 evaluated for one wall: height <var>H</var> = {num(H)}&nbsp;m at <var>d</var> = {num(d)}&nbsp;m from the "
           "launch point, flat ground, every speed, the four registered launch bands. These are values of the closed form, computed by the "
           "build script; they are an illustration and not a result of the map experiment.</div>", "<table>",
           "<thead><tr>" + "".join(f"<th>{x}</th>" for x in head) + "</tr></thead>", "<tbody>"]
    out += ["<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows]
    out += ["</tbody></table>", '<p class="tabnote">The region is the stretch behind the wall that no path of the band reaches directly. It shortens '
            "as the band widens, and it is far longer than the straight-ray value when <var>d</var> tan <var>&theta;</var> is close to <var>H</var>.</p>"]
    return "\n".join(out)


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


def references(reword=None):
    """The list from NOTES.md. Every entry must carry exactly one reading status (the last status phrase in the entry counts):
    Read in full, Read in part, Abstract only, Title only, or Own work. A trailing (MB.. ) tag names the research note and is not printed.
    `reword`: {number: [(old, new), ...]} applied to an entry before it is printed (the entry of the registration names its later sections)."""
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
        for old, new in (reword or {}).get(m.group(1), []):
            if old not in raw:
                raise SystemExit(f"reference [{m.group(1)}]: {old!r} not found in NOTES.md")
            raw = raw.replace(old, new)
        txt = html.escape(raw, quote=False)
        txt = re.sub(r"`([^`]+)`", r"<code>\1</code>", txt)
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
# numbering and references inside the text
# ---------------------------------------------------------------------------------------------------------
def number(doc: str):
    """Number the sections (h2, h3), the equations, the figures and the tables in the order of the document, and resolve
    [[sec:..]], [[eq:..]], [[fig:..]], [[tab:..]] (and their number-only forms) and [[cite:..]]."""
    labels: Dict[str, Dict[str, str]] = {"sec": {}, "eq": {}, "fig": {}, "tab": {}}
    counters = {"h2": 0, "h3": 0, "eq": 0, "fig": 0, "tab": 0}

    def head(m):
        tag, attrs, inner = m.group(1), m.group(2), m.group(3)
        if "unnumbered" in attrs:
            return m.group(0)
        if tag == "h2":
            counters["h2"] += 1
            counters["h3"] = 0
            label, text = f"{counters['h2']}", f"{counters['h2']}. {inner}"
        else:
            counters["h3"] += 1
            label = f"{counters['h2']}.{counters['h3']}"
            text = f"{label} {inner}"
        i = re.search(r'id="sec-([^"]+)"', attrs)
        if i:
            if i.group(1) in labels["sec"]:
                raise SystemExit(f"section id sec-{i.group(1)} is used twice")
            labels["sec"][i.group(1)] = label
        return f"<{tag}{attrs}>{text}</{tag}>"
    doc = re.sub(r"<(h2|h3)([^>]*)>(.*?)</\1>", head, doc, flags=re.S)

    def eq(m):
        counters["eq"] += 1
        i = re.search(r'id="eq-([^"]+)"', m.group(1))
        if i:
            labels["eq"][i.group(1)] = f"({counters['eq']})"
        return f'<div class="eq"{m.group(1)}>{m.group(2)} <span class="no">({counters["eq"]})</span></div>'
    doc = re.sub(r'<div class="eq"([^>]*)>(.*?)</div>', eq, doc, flags=re.S)

    def fig(m):
        counters["fig"] += 1
        if m.group(1) in labels["fig"]:
            raise SystemExit(f"figure id fig-{m.group(1)} is used twice")
        labels["fig"][m.group(1)] = str(counters["fig"])
        return f'{m.group(0)}<b>Figure {counters["fig"]}.</b> '
    doc = re.sub(r'<figure id="fig-([^"]+)"[^>]*>.*?<figcaption>', fig, doc, flags=re.S)

    def tab(m):
        counters["tab"] += 1
        if m.group(1) in labels["tab"]:
            raise SystemExit(f"table id tab-{m.group(1)} is used twice")
        labels["tab"][m.group(1)] = str(counters["tab"])
        return f'{m.group(0)}<b>Table {counters["tab"]}.</b> '
    doc = re.sub(r'<div class="tabcap" id="tab-([^"]+)">', tab, doc)
    if len(re.findall(r"<table\b", doc)) != counters["tab"] or len(re.findall(r"</div>\s*<table\b", doc)) != counters["tab"]:
        raise SystemExit("a table of the report has no <div class=\"tabcap\" id=\"tab-...\"> directly before it")
    if len(re.findall(r"<figure\b", doc)) != counters["fig"]:
        raise SystemExit("a figure of the report has no id=\"fig-...\" or no caption")

    words = {"sec": "Section&nbsp;", "fig": "Figure&nbsp;", "tab": "Table&nbsp;", "eq": ""}

    def ref(m):
        kind, key = m.group(1), m.group(2)
        bare = kind.endswith("n")
        k = kind[:-1] if bare else kind
        if key not in labels[k]:
            raise SystemExit(f"[[{kind}:{key}]] names nothing in the report")
        return labels[k][key] if bare else words[k] + labels[k][key]
    doc = re.sub(r"\[\[(sec|secn|fig|fign|tab|tabn|eq):([A-Za-z0-9-]+)\]\]", ref, doc)

    def cite(m):
        keys = [k.strip() for k in m.group(1).split(",")]
        if not all(k.isdigit() for k in keys):
            raise SystemExit(f"[[cite:{m.group(1)}]]: reference numbers expected")
        return "[" + ", ".join(keys) + (", " + m.group(2) if m.group(2) else "") + "]"
    doc = re.sub(r"\[\[cite:([^\]|]+)(?:\|([^\]]*))?\]\]", cite, doc)
    left = re.findall(r"\[\[(?!PENDING|CHECK)[^\]]{0,60}\]\]", doc)
    if left:
        raise SystemExit(f"unresolved markup: {sorted(set(left))[:8]}")
    return doc, labels, counters


def plain(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<!--.*?-->", "", s, flags=re.S)))


def flat_quotes(s: str) -> str:
    """Text with quotation marks, dashes and spaces made uniform, for comparing a quotation with its source."""
    s = s.replace("**", "")
    for a in "\u201c\u201d\u2018\u2019\"":
        s = s.replace(a, "'")
    s = s.replace("\u2013", "-").replace("\u2212", "-").replace("\u00a0", " ").replace("\u202f", " ")
    return " ".join(s.split())


# ---------------------------------------------------------------------------------------------------------
# values of this script: constants, arithmetic on them, the one figure of the earlier paper
# ---------------------------------------------------------------------------------------------------------
def own_values(check):
    V: Dict[str, str] = {}
    DOC: Dict[str, tuple] = {}

    def put(key, value, source, what):
        V[key], DOC[key] = value, (source, what)

    e20 = json.load(open(E20, encoding="utf-8"))
    c = e20["pooled"]["log_delay_prio1_mean_h"]["coef"]["standoff"]
    put("P4-E20-PCT-PER-KM", pc(math.exp(_fin(c["coef"])) - 1, 1, sign=True), "results/E20_fit.json", "the earlier paper's fitted effect of pad distance on the delay of urgent cargo, per kilometre")
    put("P4-E20-CI", f"[{pc(math.exp(_fin(c['ci95'][0])) - 1, 1, sign=True)}, {pc(math.exp(_fin(c['ci95'][1])) - 1, 1, sign=True)}]", "results/E20_fit.json", "its 95 % interval")
    put("P4-E20-N-ROWS", cnt(e20["pooled"]["log_delay_prio1_mean_h"]["n"]), "results/E20_fit.json", "simulated years behind the fit")
    check(c["coef"] > 0 and c["ci95"][0] > 0, "the fitted effect of pad distance on urgent delay is positive, interval above zero")
    check("standoff" in str(e20["design"]["regressors"]) and "% per unit" in str(e20["design"]["responses"]),
          "E20_fit.json fits ln(delay) on the pad standoff in km, so 100*(exp(b)-1) is percent per kilometre")

    terrain_py = open(TERRAIN_PY, encoding="utf-8").read()
    m = re.search(r"^MOON_RADIUS_M\s*=\s*([0-9_.]+)", terrain_py, re.M)
    check(bool(m) and abs(float(m.group(1).replace("_", "")) - R_MOON) < 1e-6, "R_MOON equals MOON_RADIUS_M of lunarsim/terrain.py")
    check("bulge = s * (L - s) / (2 * MOON_RADIUS_M)" in terrain_py, "the line-of-sight routine includes the chord bulge s (L - s) / 2R")
    check("h_a=10.0, h_b=2.0" in terrain_py, "place_pads tests the sight line from 10 m above the pad to 2 m above the base")
    calc = "arithmetic on stated constants, computed by build_p4.py"
    put("P4-G-MOON", f"{G_MOON:.2f}", "constant (Anderson et al. 2026, p. 6)", "lunar surface gravity in m/s^2")
    put("P4-R-MOON-KM", num(R_MOON / 1000.0, 1), "lunarsim/terrain.py MOON_RADIUS_M (checked)", "radius of the reference sphere in km")
    put("P4-CALC-DROP-1KM", unit(1000.0 ** 2 / (2 * R_MOON), "m", 2), calc, "how far the sphere falls below the tangent plane at 1 km")
    put("P4-CALC-DROP-3KM", unit(3000.0 ** 2 / (2 * R_MOON), "m", 1), calc, "the same at 3 km")
    put("P4-CALC-EDGE-3DEG", unit(TERRAIN_ERR_M / math.tan(math.radians(3.0)), "m", 1), calc, "how far a 0.5 m height error moves a 3 degree straight-ray edge")
    put("P4-CALC-EDGE-1DEG", unit(TERRAIN_ERR_M / math.tan(math.radians(1.0)), "m"), calc, "the same for 1 degree")
    put("P4-CALC-RANGE-100-3DEG", unit(100.0 ** 2 * math.sin(math.radians(6.0)) / G_MOON, "m"), calc, "level-ground range at 100 m/s and 3 degrees")
    put("P4-CALC-RANGE-400-3DEG", unit(400.0 ** 2 * math.sin(math.radians(6.0)) / G_MOON / 1000.0, "km", 1), calc, "level-ground range at 400 m/s and 3 degrees")
    put("P4-CALC-RANGE-1000-3DEG", unit(1000.0 ** 2 * math.sin(math.radians(6.0)) / G_MOON / 1000.0, "km"), calc, "plane range at 1 km/s and 3 degrees")
    put("P4-CALC-V-CIRCULAR", unit(math.sqrt(G_MOON * R_MOON) / 1000.0, "km/s", 2), calc, "circular speed at the surface")
    for s_m, key in ((1000.0, "P4-CALC-SAMPLER-1KM"), (3000.0, "P4-CALC-SAMPLER-3KM")):
        U = math.tan(math.radians(6.0))
        v = math.sqrt(G_MOON * s_m / math.sin(math.radians(12.0)))           # the slowest speed that reaches s on level ground at 6 degrees
        put(key, unit(G_MOON * s_m ** 2 * (1 + U * U) * 10.0 / v ** 3, "m"), calc, f"how far above the critical height a sampler with a 10 m/s step can miss a path at {s_m:.0f} m, 0-6 degrees")
    u20 = math.tan(math.radians(20.0))
    put("P4-CALC-CONVEX-V", unit(math.sqrt(G_MOON * R_MOON * (1 + u20 * u20) / (1 + 2 * u20 * u20)), "m/s"), calc,
        "the speed from which the height above the sphere is convex along the ground, at 20 degrees")
    put("P4-CALC-SAG-UM", unit(2.5 ** 2 / (2 * R_MOON) * 1e6, "&micro;m", 1), calc, "the rise of the sphere above the chord over one 5 m station")
    put("P4-WALL-H", unit(WALL_H_M, "m"), "constant of the wall example", "height of the example wall")
    put("P4-WALL-D", unit(WALL_D_M, "m"), "constant of the wall example", "distance of the example wall")
    L = {th: wall_edge(WALL_H_M, WALL_D_M, th) - WALL_D_M for th in BANDS_DEG}
    check(all(L[a] > L[b] for a, b in zip(BANDS_DEG, BANDS_DEG[1:])), "the wall's region shortens as the launch band widens")
    check(all(L[th] > WALL_H_M / math.tan(math.radians(th)) for th in BANDS_DEG), "the closed form exceeds the straight-ray value H / tan(theta)")
    check(wall_selfcheck() < 0.01 * WALL_D_M, "the closed form of Proposition 1 agrees with a direct search over speeds and angles")
    check(abs(TERRAIN_ERR_M / math.tan(math.radians(3.0)) - 9.5) < 0.05, "a 0.5 m height error moves a 3 degree edge by about 9.5 m")
    check(all(10.0 <= wall_vstar(WALL_H_M, WALL_D_M, th) <= 2380.0 for th in BANDS_DEG),
          "the bounding speed of the wall example lies inside the registered speed band, so the bound is attained")
    return V, DOC


# ---------------------------------------------------------------------------------------------------------
# PLACEHOLDERS.md
# ---------------------------------------------------------------------------------------------------------
PH_MARK = "<!-- GENERATED BELOW by build_p4.py --write-placeholders; do not edit by hand -->"


def write_placeholders(V, DOC, origin, used):
    path = os.path.join(HERE, "PLACEHOLDERS.md")
    head = open(path, encoding="utf-8").read().split(PH_MARK)[0].rstrip() + "\n\n" if os.path.exists(path) and PH_MARK in open(path, encoding="utf-8").read() else PH_HEAD
    show = lambda v: " ".join(html.unescape(re.sub(r"<[^>]+>", " ", v)).split()).replace("|", "/")[:70]           # noqa: E731
    out = [head.rstrip(), "", PH_MARK, "", "## Report-only values (`P4-...`)", "", "| Key | From | What it is | Value now |", "|---|---|---|---|"]
    for k in sorted(DOC):
        out.append(f"| `{k}` | {DOC[k][0]} | {DOC[k][1]} | {show(V[k])} |")
    out += ["", "## Values of the article used in the report (`P4A-...`)", "",
            "Composed, with their checks, in `paper/p4/article/build_article.py` by the function named; the report prints them unchanged.", "",
            "| Key | Composed by | Value now |", "|---|---|---|"]
    for k in sorted(k for k in used if k.startswith("P4A-")):
        out.append(f"| `{k}` | `{origin[k]}` | {show(V[k])} |")
    out += ["", "## Tables", "", "Every `<!-- TABLE:name -->` marker is replaced by a table that `paper/p4/report_p4.py` writes from the results files "
            "(the wall example is written by `build_p4.py` from constants). Tables typed in the parts hold literature values with their citations, or "
            "placeholders.", ""]
    open(path, "w", encoding="utf-8", newline="\n").write("\n".join(out))


PH_HEAD = """# P4, extended technical report: placeholders

Every number of this study in `part1_front.html` ... `part5_back.html` is a placeholder that `build_p4.py` fills.
Nothing is typed by hand; numbers quoted from the literature are typed with their citation.

- `{{P4A-...}}`: a value of the article edition, composed with its checks in `article/build_article.py`
  (`article_values` reads `results/E60_ejecta_shadow.json`, `siting_values` reads `results/E61_pad_siting.json`,
  `closure_values` reads `results/E62_closures.json`). The report imports them and does not compose them again.
- `{{P4-...}}`: a value that only the report prints, composed in `report_p4.py` (from the three results files,
  `results/vv_phase7.json` and `reports/referee_phase7_p4.md`) or in `build_p4.py` (arithmetic on stated constants,
  the wall example, and the one figure of the earlier paper from `results/E20_fit.json`).
- No key is pending. A key that the parts use and this file does not list stops the build; run
  `python paper/p4/build_p4.py --no-pdf --write-placeholders` after adding one.

"""


# ---------------------------------------------------------------------------------------------------------
# build
# ---------------------------------------------------------------------------------------------------------
def build(no_pdf: bool, write_ph: bool):
    sys.path.insert(0, ARTICLE)
    sys.path.insert(0, HERE)
    import build_article as BA          # noqa: E402  (the article's values and checks; it imports this file for the formats)
    import report_p4 as RP              # noqa: E402

    broken: List[str] = []

    def check(cond, claim):
        if not cond:
            broken.append(claim)

    E, D, C = BA.load("E60"), BA.load("E61"), BA.load("E62")
    for name, d in (("E60", E), ("E61", D), ("E62", C)):
        if d.get("complete") is not True:
            raise SystemExit(f"results file of {name} is not complete")
    V: Dict[str, str] = {}
    origin: Dict[str, str] = {}
    for fn, vals in (("article_values", BA.article_values(E)), ("siting_values", BA.siting_values(D, E)), ("closure_values", BA.closure_values(C, E))):
        clash = set(V) & set(vals)
        if clash:
            raise SystemExit(f"article keys defined twice: {sorted(clash)}")
        V.update(vals)
        origin.update({k: fn for k in vals})
    if BA.PENDING:
        raise SystemExit("the article's build has pending keys; the report does not print them")
    vv = json.load(open(VV7, encoding="utf-8"))
    own, DOC = own_values(check)
    rep, T, DOC2 = RP.compose(BA, E, D, C, vv, open(REFEREE, encoding="utf-8").read(), open(REFEREE2, encoding="utf-8").read(),
                              open(EJECTA_PY, encoding="utf-8").read(), check)
    DOC.update(DOC2)
    for more in (own, rep):
        clash = set(V) & set(more)
        if clash:
            raise SystemExit(f"report keys shadow other keys: {sorted(clash)}")
        V.update(more)
    T["wall"] = table_wall_example()

    # --- sentences quoted from the pre-registration: in the file, word for word -----------------------------------
    prereg = flat_quotes(open(PREREG7, encoding="utf-8").read())
    for q in PREREG_QUOTES:
        check(flat_quotes(q) in prereg, f"quoted from PREREG7.md, word for word: {q[:70]}...")

    refs_html, ref_stats = references(BA.INTERNAL and {"57": BA.INTERNAL["57"]})
    V["P4-REFERENCES"] = refs_html
    V["P4-REF-N"] = cnt(ref_stats["n"])
    V["P4-REF-N-OTHERS"] = cnt(ref_stats["n"] - ref_stats["Own work"])
    V["P4-REF-N-THIN"] = cnt(ref_stats["Abstract only"] + ref_stats["Title only"])
    for k, w in (("P4-REFERENCES", "the numbered reference list, each entry with its reading status"), ("P4-REF-N", "entries of the reference list"), ("P4-REF-N-OTHERS", "cited sources that are not our own"),
                 ("P4-REF-N-THIN", "of these, read as an abstract or a title only")):
        DOC[k] = ("the reference list in NOTES.md", w)
    if broken:
        raise SystemExit("claims contradicted by the data:\n  " + "\n  ".join(dict.fromkeys(broken)))
    bad = {k: v for k, v in V.items() if k != "P4-REFERENCES" and re.search(r"\b(nan|inf|NaN|None)\b", v)}
    if bad:
        raise SystemExit(f"non-finite values: {bad}")

    parts = {p: open(os.path.join(HERE, p), encoding="utf-8").read() for p in PARTS}
    src = "\n".join(parts[p] for p in PARTS)
    # the wording rules that are read on the part files (before any value is filled in)
    for p, s in parts.items():
        if "\u2014" in s or "&mdash;" in s:
            raise SystemExit(f"{p}: a long dash")
        for m in re.finditer(r"<(p|li|figcaption|div)\b[^>]*>(.*?)</\1>", s, re.S):
            if "{{P4A-SH-" in m.group(2) and "not modelled" not in m.group(2):
                raise SystemExit(f"{p}: a share of ground without 'not modelled' in the same paragraph or caption: ..."
                                 + " ".join(plain(m.group(2)).split())[:150])
    doc = src
    for name, body in T.items():
        marker = f"<!-- TABLE:{name} -->"
        if doc.count(marker) != 1:
            raise SystemExit(f"{marker} appears {doc.count(marker)} times in the parts; once is expected")
        doc = doc.replace(marker, body)
    if re.search(r"<!-- TABLE:[a-z0-9]+ -->", doc):
        raise SystemExit("a table marker names no table: " + re.search(r"<!-- TABLE:[a-z0-9]+ -->", doc).group(0))
    doc = re.sub(r"<!--.*?-->", "", doc, flags=re.S)
    used = set(re.findall(r"\{\{(P4A?-[A-Z0-9.-]+)\}\}", doc))
    missing = sorted(k for k in used if k not in V)
    if missing:
        raise SystemExit(f"placeholders with no value: {missing}")
    doc = re.sub(r"\{\{(P4A?-[A-Z0-9.-]+)\}\}", lambda x: V[x.group(1)], doc)
    left = sorted(set(re.findall(r"\{\{[^}]*\}\}", doc)))
    if left:
        raise SystemExit(f"unfilled placeholders: {left}")
    doc, labels, counters = number(doc)

    if write_ph:
        write_placeholders(V, DOC, origin, used)
    listed = open(os.path.join(HERE, "PLACEHOLDERS.md"), encoding="utf-8").read()
    listed_keys = {k.rstrip(".-") for k in re.findall(r"(?<![A-Za-z0-9-])P4A?-[A-Z0-9.-]+(?![A-Za-z0-9-])", listed)}
    undocumented = sorted(k for k in used if k not in listed_keys)
    if undocumented:
        raise SystemExit(f"placeholders in the parts but not in PLACEHOLDERS.md (run with --write-placeholders): {undocumented}")
    unused = sorted(k for k in V if k.startswith("P4-") and k not in used and k != "P4-REFERENCES")
    if unused:
        print("note: report values not used in the text:", ", ".join(unused))

    body = plain(doc)
    if re.search(r"\b(nan|NaN|inf)\b", body):
        raise SystemExit("nan/inf in the assembled text: " + re.search(r".{40}\b(nan|NaN|inf)\b.{40}", body).group(0))
    if re.search(r"\[\[(PENDING|CHECK)", doc):
        raise SystemExit("a [[PENDING or [[CHECK marker would print: " + re.search(r".{60}\[\[(PENDING|CHECK).{60}", doc, re.S).group(0))

    # wording, on the text outside quotations and outside the reference list
    main = plain(re.sub(r'<ol class="refs">.*?</ol>', " ", doc, flags=re.S))
    unq = re.sub(r"\u201c[^\u201d]{0,1500}\u201d", " ", main)
    for pat in SAFE_PATTERNS:
        hit = re.search(r".{0,60}" + pat + r".{0,40}", unq, re.I | re.S)
        if hit:
            raise SystemExit("the text calls a place safe (the state is 'no direct path'): ..." + " ".join(hit.group(0).split()) + "...")
    for pat, word in list(BA.FORBIDDEN) + REPORT_FORBIDDEN:
        hit = re.search(r".{0,70}" + pat + r".{0,50}", unq, re.I | re.S)
        if hit:
            raise SystemExit(f"'{word}' outside a quotation: ..." + " ".join(hit.group(0).split()) + "...")
    for w in HYPE:
        hit = re.search(r".{0,50}\b" + re.escape(w) + r".{0,30}", unq, re.I | re.S)
        if hit:
            raise SystemExit(f"hype word '{w}' in the text: ..." + " ".join(hit.group(0).split()) + "...")
    for w in STALE:
        if w.lower() in main.lower():
            raise SystemExit(f"text of the draft written before the experiments is left: '{w}'")
    fq = flat_quotes(main)
    for q in PREREG_QUOTES:
        if flat_quotes(q) not in fq:
            raise SystemExit(f"a sentence listed as quoted from PREREG7.md is not in the text: {q[:80]}...")

    # citations are read from the text as typed (the parts, with [[cite:..]] resolved, and the captions and notes of the generated
    # tables): intervals such as [551, 581] come only from filled values and table cells and are not citations
    typed = re.sub(r"\[\[cite:([^\]|]+)(?:\|[^\]]*)?\]\]", lambda m: "[" + m.group(1) + "]", re.sub(r"<!--.*?-->", "", src, flags=re.S))
    typed += " ".join(re.findall(r"<div class=.tabcap.[^>]*>.*?</div>|<p class=.tabnote.>.*?</p>", " ".join(T.values()), re.S))
    typed += " ".join(c for t in T.values() if 'id="tab-checks"' in t for c in re.findall(r"<td>(.*?)</td>", t, re.S))
    cited = cited_numbers(plain(typed))
    beyond = sorted(n for n in cited if n < 1 or n > ref_stats["n"])
    if beyond:
        raise SystemExit(f"citations with no reference: {beyond}")
    uncited = sorted(set(range(1, ref_stats["n"] + 1)) - cited)
    if uncited:
        print("note: references not cited in the text:", uncited)

    m = re.search(r'<div class="abstract"[^>]*>(.*?)<p class="kw">', doc, re.S)
    if not m:
        raise SystemExit("abstract block not found")
    n_abs = len(plain(m.group(1)).replace("Abstract.", "").split())
    if not 250 <= n_abs <= 300:
        raise SystemExit(f"abstract has {n_abs} words; the target is 250-300")
    m = re.search(r'<h2 id="sec-conclusion">.*?</h2>(.*?)<h2', doc, re.S)
    n_con = len(plain(m.group(1)).split())
    if not 150 <= n_con <= 250:
        raise SystemExit(f"conclusion has {n_con} words; the target is 150-250")
    title = " ".join(html.unescape(re.search(r"<title>(.*?)</title>", doc, re.S).group(1)).split())
    h1 = " ".join(plain(re.search(r"<h1[^>]*>(.*?)</h1>", doc, re.S).group(1)).split())
    if title != BA.TITLE or h1 != BA.TITLE:
        raise SystemExit("the title of the report is not the title of the article")
    kw = re.search(r'<p class="kw"><b>Keywords:</b>(.*?)</p>', doc, re.S).group(1)
    n_kw = len([k for k in kw.split(",") if k.strip()])
    if not 4 <= n_kw <= 6:
        raise SystemExit(f"{n_kw} keywords; the target is 4-6")
    for f in re.findall(r'<img src="([^"]+)"', doc):
        if not os.path.exists(os.path.join(HERE, f)):
            raise SystemExit(f"figure file missing: {f}")

    out = os.path.join(HERE, "paper.html")
    open(out, "w", encoding="utf-8", newline="\n").write(doc)
    json.dump({k: v for k, v in sorted(V.items()) if k != "P4-REFERENCES" and (k.startswith("P4-") or k in used)},
              open(os.path.join(HERE, "values.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    prose = plain(re.sub(r"<table\b.*?</table>|<figcaption>.*?</figcaption>|<ol class=\"refs\">.*?</ol>|<div class=\"eq\".*?</div>"
                         r"|<div class=\"tabcap\".*?</div>|<p class=\"tabnote\">.*?</p>|<head>.*?</head>", " ", doc, flags=re.S))
    n_checks = sum(len(re.findall(r"\bcheck\(", open(f, encoding="utf-8").read())) for f in
                   (os.path.join(HERE, "build_p4.py"), os.path.join(HERE, "report_p4.py"), os.path.join(ARTICLE, "build_article.py")))
    print(f"abstract: {n_abs} words; conclusion: {n_con} words")
    print("references:", ref_stats["n"], "(" + ", ".join(f"{s.lower()} {ref_stats[s]}" for s in STATUS_WORDS) + ")")
    print(f"wrote {out}: {len(prose.split()):,} words of running text, {len(main.split()):,} with tables and captions; {counters['tab']} tables, "
          f"{counters['fig']} figures, {counters['eq']} equations; {len(V) - 1} values ({len(used)} placeholders used, "
          f"{sum(1 for k in used if k.startswith('P4-'))} of them report-only); {n_checks} check statements in the three scripts; 0 pending")
    if not no_pdf and os.path.exists(CHROME):
        BA.figstyle.wait_for_memory(0.4, what="the Chrome render")
        cmd = [CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
               f"--print-to-pdf={PDF}", "file:///" + out.replace("\\", "/")]
        rc = subprocess.run(cmd, capture_output=True, timeout=300).returncode
        pages = ""
        try:
            import pymupdf
            pages = f", {len(pymupdf.open(PDF))} pages"
        except Exception:                                    # the page count is a convenience, not a check
            pass
        print("chrome exit", rc, "pdf", os.path.exists(PDF), (os.path.getsize(PDF) if os.path.exists(PDF) else 0), "bytes" + pages)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-pdf", action="store_true", help="skip the Chrome render")
    ap.add_argument("--write-placeholders", action="store_true", help="rewrite the generated part of PLACEHOLDERS.md from the values of this build")
    a = ap.parse_args()
    build(a.no_pdf, a.write_placeholders)
