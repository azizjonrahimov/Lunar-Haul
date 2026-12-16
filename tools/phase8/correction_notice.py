"""Write the correction notice of 13 December 2026 for papers P1 and P3 (and the pages that quote them).

    python tools/phase8/correction_notice.py            paper/CORRECTION_2026-12-13.md, .html and (with Chrome) .pdf

Every number in the notice is read here from results/E73_corrected_readings.json (tools/phase8/run_e73.py),
results/E71_bug_impact.json (tools/phase8/run_e71.py) and, for section 7 (added 16 December 2026, Phase 10),
results/E78_readings.json (tools/phase10/e78_readings.py); none is typed. The sentences quoted "as published" are read
from the built articles (paper/p1/article/article.html, paper/p3/article/article.html), so a quotation cannot drift
from the paper. The notice is a separate, dated document: the papers and their PDFs are not rebuilt (their
editions are at the owner's limits of length: paper/ARTICLE_FORMAT.md).
"""
from __future__ import annotations

import html
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAPER = os.path.join(ROOT, "paper")
OUT = os.path.join(PAPER, "CORRECTION_2026-12-13")
DATE = "13 December 2026"


def J(*rel):
    with open(os.path.join(ROOT, *rel), encoding="utf-8") as f:
        return json.load(f)


def sentences(rel):
    t = open(os.path.join(ROOT, *rel), encoding="utf-8").read()
    t = re.sub(r"<(script|style|svg)[\s\S]*?</\1>", "", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return re.split(r"(?<=[.!?])\s+(?=[A-Z])", re.sub(r"\s+", " ", t))


def quote(sents, must, paper):
    hit = [s for s in sents if all(m in s for m in must)]
    if len(hit) < 1:
        raise SystemExit(f"correction notice: no sentence of {paper} holds {must}; the paper changed, rewrite the notice")
    return min(hit, key=len).strip()


def h(x, signed=True):
    return f"{x:+.2f} h" if signed else f"{x:.2f} h"


def ci(p):
    return f"{h(p['diff'])} (95 % interval {p['lo']:+.2f} to {p['hi']:+.2f} h)"


def fmt(v) -> str:
    """A registered reading as words: booleans as yes / no, per-cell dicts as 'cell: value', lists joined."""
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, dict):
        return "; ".join(f"{k}: {fmt(x)}" for k, x in v.items())
    if isinstance(v, list):
        return ", ".join(fmt(x) for x in v) if v else "none"
    return str(v)


def nums(d) -> str:
    out = []
    for k, v in d.items():
        if isinstance(v, dict) and "ci95" in v:
            out.append(f"{k.replace('_', ' ')} {v['mean']:+g} [{v['ci95'][0]:+g}, {v['ci95'][1]:+g}]")
        elif isinstance(v, dict) and "ci95_musd" in v:
            out.append(f"{k}: {v['gain_musd']:g} M USD [{v['ci95_musd'][0]:g}, {v['ci95_musd'][1]:g}]")
        elif isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v):
            out.append(f"{k.replace('_', ' ')} [{v[0]:+g}, {v[1]:+g}]")
    return "; ".join(out)


def section7() -> str:
    R = J("results", "E78_readings.json")["readings"]
    ch = [r for r in R if r["changed"]]
    same = [r for r in R if not r["changed"]]

    def cell(side, r):
        if r["exp"] == "E70":                 # a long list of cells: say only which cells left or joined it
            a, b = set(r["rev7"]["reading"]), set(r["rev8"]["reading"])
            return (f"{len(a)} cells" if side == "rev7" else f"{len(b)} cells; " + "; ".join(
                [f"no longer {x}" for x in sorted(a - b)] + [f"now {x}" for x in sorted(b - a)]))
        t, n = fmt(r[side]["reading"]), nums(r[side]["numbers"])
        return f"{t} ({n})" if n else t
    rows = chr(10).join(f"| {r['exp']} ({r['paper']}) | {r['hyp']}: {r['what']} | {cell('rev7', r)} | {cell('rev8', r)} |" for r in ch)
    return f"""## 7. Added 16 December 2026: the rest, run again (E78)

Every experiment listed in section 5 that runs the engine was run again on the corrected engine with its own seeds,
cells and reading rule (Phase 10, `docs/phase10/PREREG10.md` section D, E78). The corrected engine is now the
simulator's default; the published one remains available (`LUNARSIM_ENGINE_REV=7`). Of the {len(R)} registered or
reported readings followed, {len(ch)} changed:

| Experiment | Reading | Published engine | Corrected engine |
|---|---|---|---|
{rows}

Unchanged: {"; ".join(f"{r['exp']} {r['hyp']} ({fmt(r['rev8']['reading'])})" for r in same)}. Every number that moved
is in `results/E78_rev8_moved.json`; the readings above, with their sources, in `results/E78_readings.json`;
the discussion in `docs/phase10/RESULTS.md` section 5.
"""


def build() -> str:
    E, B = J("results", "E73_corrected_readings.json"), J("results", "E71_bug_impact.json")
    C = E["checks"]
    assert C["rev7_against_stored_E70_max_abs_h"] < 1e-9 and C["rev7_crossover_equals_stored"] and C["rev7_against_site_file_E63_within_rounding"]
    P = lambda pk, e, b="random": E["packs"][pk][e]["pairs"][f"marketplace_minus_{b}"]          # noqa: E731
    L7, L8 = E["ladder"]["rev7"], E["ladder"]["rev8"]
    p1, p3 = sentences(("paper", "p1", "article", "article.html")), sentences(("paper", "p3", "article", "article.html"))
    q = {
        "p1_three": quote(p1, ["marketplace's urgent wait minus that of random allocation"], "P1"),
        "p1_pays": quote(p1, ["earns nothing over a random choice"], "P1"),
        "p1_concl": quote(p1, ["the marketplace was no faster than random allocation"], "P1"),
        "p3_abs": quote(p3, ["random allocation was as fast as the marketplace or faster", "2026 numbers"], "P3"),
        "p3_three": quote(p3, ["so two of the three intervals lie above zero"], "P3"),
        "p3_claim": quote(p3, ["The first is not so: random allocation was level or faster"], "P3"),
    }
    fixes = list(B["fix_summary"])
    op = max(abs(c["rev8_minus_rev7"]["operator_hours"]["pct"]) for c in B["cells"].values() if c["rev8_minus_rev7"]["operator_hours"]["pct"] is not None)
    en = max(c["rev8_minus_rev7"]["energy_kwh"]["pct"] for c in B["cells"].values() if c["rev8_minus_rev7"]["energy_kwh"]["pct"] is not None)
    net_op = [c["rev8_minus_rev7"]["operator_hours"] for c in B["cells"].values()]
    n_op = sum(1 for v in net_op if v["excludes_zero"] and v["mean"] < 0)
    assert not any(v["excludes_zero"] and v["mean"] > 0 for v in net_op)
    op_lo = min(abs(v["pct"]) for v in net_op if v["excludes_zero"])
    n_alone = sum(1 for c in B["cells"].values() if c["fix_minus_rev7"]["operator_hours"]["operator_hours"]["excludes_zero"] and c["fix_minus_rev7"]["operator_hours"]["operator_hours"]["mean"] < 0)
    n_en = sum(1 for c in B["cells"].values() if c["rev8_minus_rev7"]["energy_kwh"]["excludes_zero"] and c["rev8_minus_rev7"]["energy_kwh"]["mean"] > 0)
    m3 = B["cells"]["MB-3;marketplace"]
    m3net, m3tab = m3["rev8_minus_rev7"]["urgent_delay_cens_h"], m3["fix_minus_rev7"]["urgent_delay_cens_h"]["teleop_rtt_bin"]
    assert not m3net["excludes_zero"] and not m3tab["excludes_zero"]
    lib = {k: B["cells"][f"{k};marketplace"]["rev8_minus_rev7"]["urgent_delay_cens_h"] for k in ("P1-default", "P2-default", "P3-default")}
    cut = {}
    for k in ("P1-default", "P2-default", "P3-default"):
        a, b = (B["cells"][f"{k};{r}"]["rev8"]["delay_prio1_mean_h"]["mean"] for r in ("marketplace", "inhouse"))
        cut[k] = 100.0 * (1.0 - a / b)
    assert min(cut.values()) > 40.0, cut                 # "more than two fifths" below
    r1, r3 = J("paper", "p1", "article", "article_report.json"), J("paper", "p3", "article", "article_report.json")
    assert r1["words_body"] >= 11900 and r3["pages"] == 30, (r1["words_body"], r3["pages"])
    rows = "\n".join(
        f"| x {m} | {ci(L7['rows'][str(m)]['marketplace_minus_random_h'])} | {L7['rows'][str(m)]['reading']} | "
        f"{ci(L8['rows'][str(m)]['marketplace_minus_random_h'])} | {L8['rows'][str(m)]['reading']} |" for m in (1, 2, 4, 8, 16, 32, 64, 128, 256))
    packs = "\n".join(
        f"| Phase {i} ({pk}) | {ci(P(pk, 'rev7'))} | {P(pk, 'rev7')['reading']} | {ci(P(pk, 'rev8'))} | {P(pk, 'rev8')['reading']} | "
        f"{ci(P(pk, 'rev8', 'inhouse'))} |" for i, pk in enumerate(("MB-1", "MB-2", "MB-3"), 1))
    changed = E["summary"]["ladder_readings_that_change"]
    ahead = [L8["rows"][str(m)]["marketplace_minus_random_h"]["diff"] for m in L8["random_ahead_at"]]
    xs = lambda ms: ", ".join("x " + str(m) for m in ms)                                         # noqa: E731
    corrected_ladder = (
        f"The reading changes at {xs(changed)}. At NASA's own cadence no difference is shown, where random allocation "
        f"was ahead by {h(L7['rows']['1']['marketplace_minus_random_h']['diff'], False)}. Random allocation is ahead at "
        f"{xs(L8['random_ahead_at'])}, by {min(ahead):.2f} to {max(ahead):.2f} h, where no difference was shown. The "
        f"marketplace is ahead at x {L8['crossover_m']}, by {L8['hours_saved_at_crossover']:.2f} h "
        f"({-L7['rows']['128']['marketplace_minus_random_h']['diff']:.2f} h as published), with its vehicles busy "
        f"{L8['busy_pct_at_crossover']:.1f} % of the year; at x 256 neither rule keeps up, as before.")
    return f"""# Correction notice, {DATE}

**Papers concerned.** P1, *Working Together Without Earth* (article and extended report), and P3, *The Vehicles, the
Network and the Market* (article and extended report). Sections 1 to 6 change no statement of P2 and P4; what was
not run again is listed in section 5. Section 7 (added 16 December 2026) gives what changed when it was, in all
four papers.

**Status of the papers.** The papers and their PDF files are unchanged. This notice stands beside them. Both article
editions are at the limits of length their format sets (P1: {r1['words_body']:,} of 12,000 words; P3: {r3['pages']} of 30 pages), so a note
inside them would need a cut elsewhere, which is the author's to make.

Everything here is simulation. Nothing was measured on lunar or flight hardware.

## 1. What was wrong

On {DATE} a reading of the simulator's code found {len(fixes)} mistakes in its book-keeping. No test looked for them
and every test passed. In short: a rover that charged part of its battery was credited a full one; a rover asleep
for the night still ran up operator hours and was priced for them; empty staging drives used no energy and no
operator; on a round with several stops each stop was given an even share of the whole trip's time; a job ran into
at most one night; every leg was charged energy for the starting load; the marketplace added return loads after its
night check; a bundle too long to finish before dark cost its rover the whole dispatch call; return loads for two
pads were packed and half left behind; parked rovers recharged in the dark; time on the charger counted towards the
next fault; and a radio delay half way between two driving tables used the faster one. Each is described, with the
line of code, in `lunarsim/p8.py` and `docs/phase8/RESULTS.md`, and has a test that shows the value before and after
(`tests/test_p8_engine.py`).

The corrections are opt-in (`Scenario.p8`, `lunarsim run --p8 all`). With the switch off the simulator gives the
published results value for value, so every number in the papers can still be reproduced.

## 2. How the correction was measured

- **E71** (`results/E71_bug_impact.json`): 39 cases of scenario and dispatch rule, 30 seeds, on the published engine,
  the corrected engine and each correction alone; {B['runs']:,} simulated years.
- **E73** (`results/E73_corrected_readings.json`): the two experiments behind the statements below, E63 (the three
  Moon Base phases, five rules) and E70 (the landings multiplied by 1 to 256), run again on both engines, with the
  outcome measures, the bootstrap and the reading rule of the original experiments, imported and not copied.
- **The control:** the published-engine arm of E73 gives the stored E70 differences at all nine loads to
  {C['rev7_against_stored_E70_max_abs_h']:.0e} h, the same loads read and the same crossover, and the stored E63 means to
  their rounding ({C['rev7_against_site_file_E63_max_abs_h']:.3f} h at most). So the two arms differ by the
  corrections and by nothing else.

## 3. What changes

### 3.1 The marketplace against random allocation, on NASA's numbers (delay of urgent cargo, marketplace minus random)

| | As published | Reading | Corrected | Reading | Corrected: marketplace minus in-house fleets |
|---|---|---|---|---|---|
{packs}

**As published, P1:** "{q['p1_three']}"

**As published, P3:** "{q['p3_three']}"

**Corrected.** Random allocation is still faster in the first phase. In the second phase the marketplace is faster,
where no difference was shown. In the third phase no difference is shown, where random allocation was faster. The
statement of both papers that random allocation was "as fast as the marketplace or faster" on NASA's numbers does not
hold for the second phase on the corrected engine; "the marketplace was no faster than random allocation" (P1) and
"two of the three intervals lie above zero" (P3) do not hold either: one interval lies above zero, one below, one
holds zero.

Sentences this reaches, as published:
- P1, conclusion: "{q['p1_concl']}"
- P3, abstract and conclusion: "{q['p3_abs']}"
- P3, claims table: "{q['p3_claim']}"

### 3.2 The load at which the rule starts to matter (E70)

| Landings | As published | Reading | Corrected | Reading |
|---|---|---|---|---|
{rows}

**As published, P1:** "{q['p1_pays']}"

**Corrected.** {corrected_ladder}

## 4. What does not change

- **Pooling beats in-house fleets in every phase** (last column of the first table; the gaps are a little larger).
- **The crossover is at {L8['crossover_m']} times NASA's landings on both engines**, with the fleet busy about a third
  of the year. P1's sentence that the bid rule "first pays at 128 times that cargo, with the fleet busy 35 % of the
  year" stands.
- **The conclusion both papers draw** stands: at the cargo NASA states, what pays is pooling the vehicles; the rule
  that assigns them starts to matter only on a far busier base. It is no longer true that the marketplace never
  beats a random choice on NASA's numbers, and no longer shown that it loses to one at NASA's cadence in the third
  phase.
- **In the library scenarios** the corrected engine gives the marketplace a longer delay of urgent cargo than was
  published ({lib['P1-default']['pct']:+.1f} %, {lib['P2-default']['pct']:+.1f} % and {lib['P3-default']['pct']:+.1f} % in
  P1-default, P2-default and P3-default), from the delivery times of bundles; pooling still cuts the delay of urgent
  cargo against in-house fleets by more than two fifths in each ({cut['P1-default']:.0f} %, {cut['P2-default']:.0f} % and {cut['P3-default']:.0f} %).

## 5. What was not run again

The corrections touch accounting that many results use. Only the experiments named in section 2 were run again.
Readers should treat the following as results of the published engine, not checked on the corrected one (until
16 December 2026: section 7 gives what changed when they were run again):

- **Operator hours and cost figures in any experiment.** With every correction on, E71 found operator hours lower in
  {n_op} of {B['n_cells']} cases, by {op_lo:.0f} to {op:.0f} %, and no change shown in the others (the fix for dormant rovers
  alone lowers them in {n_alone} of {B['n_cells']}; staging drives now cost operator time, which works the other way). Fleet
  energy is higher in {n_en} cases, by up to {en:.0f} %, where vehicles are staged ahead of landings.
- P1's Earth-link, team-lift, learned-bid and protocol experiments; P2's traffic-rule and encounter experiments; P3's
  radio, position, market-design and fleet-sizing experiments (among them the number of haulers each phase needs);
  P4's pad-siting and road-closure runs in the engine. The ejecta maps of P4, the model checking of P2 and the
  protocol sizes of P3 do not use the engine's accounting and are not affected.
- The ablation of P3 that switched off one part of the marketplace at a time, and its sentence that the gap to
  random allocation in the third phase is unexplained. On the corrected engine that gap is no longer shown. E71 does
  not pin it on one correction: the marketplace's own delay there moves by {m3net['mean']:+.2f} h (interval
  {m3net['lo']:+.2f} to {m3net['hi']:+.2f} h), most of it with the driving-table column alone ({m3tab['mean']:+.2f} h,
  interval {m3tab['lo']:+.2f} to {m3tab['hi']:+.2f} h; the default 5 s round trip had used the 4 s table), and both
  intervals hold zero. What changed is that the difference from random allocation is no longer shown, not that the
  marketplace is shown to be faster.

## 6. Files

`lunarsim/p8.py`; `tools/phase8/run_e71.py`, `run_e73.py`, `correction_notice.py`; `results/E71_bug_impact.json`,
`results/E73_corrected_readings.json`, `results/E73_runs.csv`; `docs/phase8/RESULTS.md`; the site's note on The Moon
Base page (`site/lib/correction.mjs`). This notice is written by `tools/phase8/correction_notice.py` from those
results files; no number in it is typed. Section 7: `tools/phase10/moved.py`, `e78_readings.py`,
`results/E78_rev8_moved.json`, `results/E78_readings.json`, `results/ENGINE_REV.json`, `docs/phase10/RESULTS.md`.

{section7()}"""


def to_html(md: str) -> str:
    """A small Markdown subset (headings, paragraphs, bullets, tables, bold, italics, code) is all the notice uses."""
    esc = lambda s: html.escape(s, quote=False)                                                    # noqa: E731

    def inline(s):
        s = esc(s)
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
        return re.sub(r"\*([^*]+)\*", r"<i>\1</i>", s)
    out, para, lst, tbl = [], [], [], []

    def flush():
        nonlocal para, lst, tbl
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
        if lst:
            out.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in lst) + "</ul>")
        if tbl:
            head, body = tbl[0], tbl[2:]
            cells = lambda r, t: "".join(f"<{t}>{inline(c.strip())}</{t}>" for c in r.strip().strip("|").split("|"))     # noqa: E731
            out.append("<table><thead><tr>" + cells(head, "th") + "</tr></thead><tbody>" + "".join("<tr>" + cells(r, "td") + "</tr>" for r in body) + "</tbody></table>")
        para, lst, tbl = [], [], []
    for line in md.splitlines():
        if line.startswith("#"):
            flush()
            n = len(line) - len(line.lstrip("#"))
            out.append(f"<h{n}>{inline(line[n:].strip())}</h{n}>")
        elif line.startswith("|"):
            if para or lst:
                flush()
            tbl.append(line)
        elif line.startswith("- "):
            if para or tbl:
                flush()
            lst.append(line[2:])
        elif line.startswith("  ") and lst:
            lst[-1] += " " + line.strip()
        elif not line.strip():
            flush()
        else:
            if lst or tbl:
                flush()
            para.append(line.strip())
    flush()
    css = ("@page{size:A4;margin:22mm}body{font:10.5pt/1.42 Georgia,'Times New Roman',serif;color:#111;max-width:170mm;margin:0 auto}"
           "h1{font-size:19pt;margin:0 0 6pt}h2{font-size:13pt;margin:16pt 0 4pt}h3{font-size:11pt;margin:12pt 0 3pt}p{margin:0 0 7pt}"
           "table{border-collapse:collapse;width:100%;font-size:8.6pt;margin:6pt 0 10pt}th,td{border:0.5pt solid #999;padding:2.5pt 4pt;text-align:left;vertical-align:top}"
           "th{background:#eee}code{font:9pt Consolas,monospace}ul{margin:0 0 7pt 14pt;padding:0}li{margin:0 0 3pt}")
    return f"<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\"><title>Correction notice, {DATE}</title><style>{css}</style></head><body>{''.join(out)}</body></html>"


def main() -> int:
    md = build()
    with open(OUT + ".md", "w", encoding="utf-8", newline="\n") as f:
        f.write(md)
    with open(OUT + ".html", "w", encoding="utf-8", newline="\n") as f:
        f.write(to_html(md))
    print("wrote", os.path.relpath(OUT + ".md", ROOT), f"({len(md.split())} words)")
    sys.path.insert(0, PAPER)
    try:
        import article_build as AB
        chrome = AB.find_chrome()
    except Exception:
        chrome = None
    if not chrome:
        print("Chrome not found: no PDF written")
        return 0
    prof = tempfile.mkdtemp(prefix="notice_chrome_")
    cmd = [chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={prof}",
           f"--print-to-pdf={OUT}.pdf", "file:///" + (OUT + ".html").replace("\\", "/")]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    print("wrote", os.path.relpath(OUT + ".pdf", ROOT) if os.path.isfile(OUT + ".pdf") else "no PDF (Chrome wrote none)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
