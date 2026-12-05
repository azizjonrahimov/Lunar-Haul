"""Build the article edition of a paper (paper/ARTICLE_FORMAT.md) and enforce its limits.

A paper's `article/build_article.py` fills an `Article` and calls `main(article)`:

    import article_build as AB
    AB.main(AB.Article(
        here=HERE, title="...", short_name="working_together_without_earth",
        parts=["part1_front.html", ...],
        values=values,            # values(allow_pending) -> (dict key -> html, list of pending notes)
        references=references,    # references() -> dict citation key -> html of the entry
        figures_script="figures.py"))

    python paper/<id>/article/build_article.py [--no-pdf] [--no-figures] [--allow-pending] [--preview DIR]
                                               [--reflow] [--list-literals]

The values come from the paper's own build module, imported by the caller (never copied): the same placeholder
mechanism and the same results files as the extended report. This module knows nothing about a paper's numbers.

Markup in the part files (body HTML only; the head, the style and the numbering are written here):
  {{P1-KEY}}                      a value; every placeholder must be filled, and none may hold nan or inf
  [[cite:k1,k2]]  [[cite:k|p.&nbsp;3]]   citations by key; numbered in order of first citation, ranges joined
  <h2 id="sec-x">Title</h2>       numbered section; <h3 id="sec-y"> numbered subsection; class="unnumbered" opts out
  [[sec:x]]                       "Section 3.2"
  <figure id="fig-x" class="full|mid|narrow|half" data-kind="schematic|result|setting"><img src="fig/f.svg" alt="...">
    <figcaption>Caption.</figcaption></figure>      numbered in order; "Figure n." is put before the caption
  [[fig:x]] "Figure 4"   [[fign:x]] "4"
  <table id="tab-x"><caption>Caption.</caption>...</table>     "Table n." is put before the caption
  [[tab:x]] "Table 2"    [[tabn:x]] "2"
  <div class="eq" id="eq-x">body</div>               numbered equation; [[eq:x]] "(1)"
  <!-- REFERENCES -->             where the reference list goes

Placing figures and tables. A browser cannot float a figure to the top of the next page: a figure or table that does
not fit the rest of a page moves to the next one whole and leaves the rest of the page empty. So each figure and
table is written in the parts right after the paragraph that first cites it, and the build may move it down past
the following paragraphs to let text fill the page: `article_layout.json` beside the parts holds, for each id, how
many text units it is moved down (a unit is a paragraph with what must stay attached to it: a subsection heading
and its first paragraph, an equation and the line after it). `--reflow` finds those numbers afresh: it renders, looks
for a page that ends early with a figure or table at the top of the next page (PyMuPDF), moves that one down far
enough to fill the gap, and renders again, until no page ends early or nothing can move. A figure or table never
passes another one (their order and numbers stay) and never leaves its section. A normal build applies the stored
numbers, renders once and reports the pages that end early.

Checks (all fail the build; the limits are those of ARTICLE_FORMAT.md and can be changed per paper in `Limits`):
pages 25 to 30 (counted with pypdf); body words 9,000 to 12,000 (running text from the abstract to the end of the
conclusion; tables, captions and equations are not counted); abstract at most 250 words in one paragraph; 4 to 6
keywords; 10 to 14 figures, at least two schematics and seven of results; at most 8 tables of at most 12 rows; 40 to
60 references, every one cited (the list is built from the citations) and every citation known; every figure and
table cited in the text; the section names and their order; the evidence line in the title block; at most one
appendix; no pending value unless --allow-pending; no word of a short hype list; no experiment code (E40, B-117) in
running text (captions, table notes and Data and Code Availability may carry one).
"""
import argparse
import dataclasses
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from typing import Callable, Dict, List, Optional, Tuple

import functools

print = functools.partial(print, flush=True)       # progress lines appear at once, also when output is piped

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import figstyle  # noqa: E402  (only for the memory guard; matplotlib is not used here)

CHROME_CANDIDATES = [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                     r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                     "/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"]
EVIDENCE_LINE = "Evidence: simulation, replay and calculation on assumed inputs; nothing measured on the Moon"
SECTIONS = ["Introduction", "Related Work", "Methods", "Results", "Discussion", "Conclusion"]
UNNUMBERED = ["Data and Code Availability", "Use of AI Tools", "Acknowledgements", "References"]
HYPE = ["novel", "groundbreaking", "revolutionary", "cutting-edge", "cutting edge", "unprecedented", "game-changing",
        "game changer", "breakthrough", "world-first", "first-ever", "first ever", "remarkable", "remarkably",
        "dramatic", "dramatically", "seamless", "seamlessly", "state-of-the-art", "paradigm shift", "holistic",
        "synergy", "disruptive", "best-in-class", "superior", "outstanding"]
CODE_RE = r"\b(?:E\d{2,3}|B-\d{2,3}[a-z]?|F-\d{2,3})\b"


@dataclasses.dataclass
class Limits:
    pages: Tuple[int, int] = (25, 30)
    words: Tuple[int, int] = (9000, 12000)
    abstract_words: int = 250
    keywords: Tuple[int, int] = (4, 6)
    figures: Tuple[int, int] = (10, 14)
    schematics_min: int = 2
    results_min: int = 7
    tables_max: int = 8
    table_rows_max: int = 12
    references: Tuple[int, int] = (40, 60)
    appendices_max: int = 1
    appendix_pages_max: int = 2


@dataclasses.dataclass
class Article:
    here: str                                       # the article folder (parts, fig/, outputs)
    title: str
    short_name: str                                 # the PDF is <short_name>_article.pdf
    parts: List[str]
    values: Callable[[bool], Tuple[Dict[str, str], List[str]]]
    references: Callable[[], Dict[str, str]]
    figures_script: Optional[str] = "figures.py"
    lang: str = "en"
    limits: Limits = dataclasses.field(default_factory=Limits)
    placeholder_re: str = r"\{\{([A-Z0-9]+-[A-Z0-9][A-Z0-9.-]*)\}\}"
    code_re: str = CODE_RE
    hype: List[str] = dataclasses.field(default_factory=lambda: list(HYPE))
    evidence_line: str = EVIDENCE_LINE
    css: str = os.path.join(HERE, "article.css")
    python: str = sys.executable
    layout_file: str = "article_layout.json"        # id of a figure or table -> text units it is moved down
    page_bottom_margin_mm: float = 24.0             # as in article.css (@page margin)
    gap_mm: float = 30.0                            # a page that ends this much early is reported, and reflowed


class BuildError(SystemExit):
    pass


def strip_tags(s):
    return html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<!--.*?-->", "", s, flags=re.S)))


def count_words(s):
    return sum(1 for w in strip_tags(s).split() if re.search(r"[A-Za-z0-9]", w))


def _ranges(nums):
    nums = sorted(set(nums))
    out, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        out.append(str(nums[i]) if j == i else (f"{nums[i]}, {nums[j]}" if j == i + 1 else f"{nums[i]}&ndash;{nums[j]}"))
        i = j + 1
    return ", ".join(out)


def find_chrome():
    for c in CHROME_CANDIDATES:
        if os.path.exists(c):
            return c
    return None


# ---------------------------------------------------------------------------------------------------------
# placing figures and tables: top-level blocks of the body, and moving a float down past text units
# ---------------------------------------------------------------------------------------------------------
class _Blocks(HTMLParser):
    VOID = {"img", "br", "hr", "meta", "link", "input", "col", "wbr", "source"}

    def __init__(self, text):
        super().__init__(convert_charrefs=False)
        self.text, self.depth, self.blocks, self.cur = text, 0, [], None
        self.lines = [0]
        for line in text.split("\n"):
            self.lines.append(self.lines[-1] + len(line) + 1)
        self.feed(text)
        self.close()

    def _off(self):
        line, col = self.getpos()
        return self.lines[line - 1] + col

    def handle_starttag(self, tag, attrs):
        if tag in self.VOID:
            return
        if self.depth == 0:
            self.cur = {"tag": tag, "attrs": dict(attrs), "start": self._off()}
        self.depth += 1

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        self.depth -= 1
        if self.depth == 0 and self.cur is not None:
            self.cur["end"] = self._off() + len(f"</{tag}>")
            self.blocks.append(self.cur)
            self.cur = None

    def handle_comment(self, data):
        if self.depth == 0:
            off = self._off()
            self.blocks.append({"tag": "!", "attrs": {}, "start": off, "end": off + len(data) + 7})


def _kind(b):
    cls = b["attrs"].get("class", "") or ""
    if b["tag"] in ("figure", "table") or (b["tag"] == "div" and "figrow" in cls):
        return "float"
    if b["tag"] == "h3":
        return "h3"
    if b["tag"] == "div" and "eq" in cls.split():
        return "eq"
    if b["tag"] in ("p", "ul", "ol"):
        return "attached" if (b["tag"] == "p" and ("noindent" in cls or "tabnote" in cls)) else "text"
    return "stop"                      # h2, the title block, the abstract, back matter, a comment marker


def _mm(b, text):
    """A rough height of a text block in millimetres (11 pt at 1.25 line spacing, about 15 words a line)."""
    k = _kind(b)
    if k == "h3":
        return 10.0
    if k == "eq":
        return 9.5
    words = count_words(text[b["start"]:b["end"]])
    return 4.85 * max(1.0, words / 14.5) + 0.5


def apply_layout(body, layout, want_mm=None):
    """Move each float named in `layout` down by that many text units. With `want_mm` = {id: gap in mm}, first raise
    the float's number so that the units it passes are at least as tall as the gap. Returns (body, layout, moved)."""
    layout = dict(layout or {})
    moved = {}
    blocks = _Blocks(body).blocks
    chunks = [body[b["start"]:b["end"]] for b in blocks]
    between = [body[blocks[i]["end"]:blocks[i + 1]["start"]] for i in range(len(blocks) - 1)]
    head, tail = body[:blocks[0]["start"]], body[blocks[-1]["end"]:]
    order = list(range(len(blocks)))

    def units_after(pos):
        """The text units after position pos in `order`: a list of (end position, height in mm)."""
        out, i = [], pos + 1
        while i < len(order):
            k = _kind(blocks[order[i]])
            if k in ("float", "stop"):
                break
            h, j = _mm(blocks[order[i]], body), i
            if k == "h3":                                  # a heading goes with its first paragraph
                if j + 1 < len(order) and _kind(blocks[order[j + 1]]) in ("text", "attached"):
                    j += 1
                    h += _mm(blocks[order[j]], body)
                else:
                    break
            while j + 1 < len(order) and _kind(blocks[order[j + 1]]) in ("eq", "attached"):   # equation, "where ..."
                j += 1
                h += _mm(blocks[order[j]], body)
            out.append((j, h))
            i = j + 1
        return out

    ids = [(blocks[i]["attrs"].get("id"), i) for i in order if _kind(blocks[i]) == "float" and blocks[i]["attrs"].get("id")]
    for fid, bi in ids:
        pos = order.index(bi)
        units = units_after(pos)
        k = int(layout.get(fid, 0))
        if want_mm and fid in want_mm:
            need, total, extra = want_mm[fid], 0.0, 0
            for _j, h in units[k:]:
                extra += 1
                total += h
                if total >= need:
                    break
            if extra:
                moved[fid] = (k, k + extra)
                k += extra
        k = min(k, len(units))
        if k:
            layout[fid] = k
            end = units[k - 1][0]
            order.insert(end, order.pop(pos))
        elif fid in layout:
            del layout[fid]
    seps = between + [""]
    out = [head]
    for n, i in enumerate(order):
        out.append(chunks[i])
        out.append("\n\n" if n < len(order) - 1 else "")
    out.append(tail)
    return "".join(out), layout, moved


# ---------------------------------------------------------------------------------------------------------
# assembly
# ---------------------------------------------------------------------------------------------------------
def assemble(a: Article, allow_pending: bool, layout=None, want_mm=None, cache=None):
    """Return (document html, facts dict). Raises BuildError on any structural problem. `layout` and `want_mm` are
    passed to apply_layout; `cache` keeps the values between the renders of a reflow."""
    errs: List[str] = []
    raw = "\n".join(open(os.path.join(a.here, p), encoding="utf-8").read() for p in a.parts)
    body = re.sub(r"<!--(?!\s*REFERENCES\s*-->).*?-->", "", raw, flags=re.S)
    body, layout_used, moved = apply_layout(body, layout, want_mm)

    # values
    if cache is not None and "values" in cache:
        V, pending = cache["values"]
    else:
        V, pending = a.values(allow_pending)
        if cache is not None:
            cache["values"] = (V, pending)
    bad = {k: v for k, v in V.items() if re.search(r"\b(nan|NaN|inf|None)\b", strip_tags(v))}
    if bad:
        raise BuildError(f"non-finite values: {sorted(bad)}")
    used = set(re.findall(a.placeholder_re, body))
    missing = sorted(k for k in used if k not in V)
    if missing:
        raise BuildError(f"placeholders with no value: {missing}")
    body = re.sub(a.placeholder_re, lambda m: V[m.group(1)], body)
    left = sorted(set(re.findall(r"\{\{[^}]*\}\}", body)))
    if left:
        raise BuildError(f"unfilled placeholders: {left}")
    if "PENDING" in body and not allow_pending:
        raise BuildError("a pending value is printed; run with --allow-pending to build a draft: "
                         + "; ".join(pending[:6]))

    # sections
    sec_no: Dict[str, str] = {}
    counters = [0, 0]
    names_h2: List[Tuple[str, bool]] = []
    discussion_h3: List[str] = []
    current_h2 = ""

    def head(m):
        nonlocal current_h2
        level, attrs, text = int(m.group(1)), m.group(2), m.group(3)
        hid = re.search(r'id="([^"]+)"', attrs)
        plain = " ".join(strip_tags(text).split())
        if "unnumbered" in attrs:
            if level == 2:
                names_h2.append((plain, False))
                current_h2 = plain
            return m.group(0)
        if level == 2:
            counters[0] += 1
            counters[1] = 0
            no = str(counters[0])
            names_h2.append((plain, True))
            current_h2 = plain
        else:
            counters[1] += 1
            no = f"{counters[0]}.{counters[1]}"
            if current_h2 == "Discussion":
                discussion_h3.append(plain)
        if hid:
            sec_no[hid.group(1)] = no
        return f'<h{level}{attrs}><span class="secno">{no}</span>{text}</h{level}>'

    body = re.sub(r"<h([23])([^>]*)>(.*?)</h\1>", head, body, flags=re.S)

    # figures
    fig_no: Dict[str, int] = {}
    fig_kind: Dict[str, str] = {}
    fig_src: Dict[str, str] = {}

    def figure(m):
        attrs, inner = m.group(1), m.group(2)
        fid = re.search(r'id="([^"]+)"', attrs)
        kind = re.search(r'data-kind="([^"]+)"', attrs)
        src = re.search(r'<img[^>]*src="([^"]+)"', inner)
        if not fid or not kind or not src:
            errs.append(f"a figure needs id, data-kind and an img: {attrs.strip()!r}")
            return m.group(0)
        if "<figcaption>" not in inner:
            errs.append(f"figure {fid.group(1)} has no figcaption")
        n = len(fig_no) + 1
        fig_no[fid.group(1)], fig_kind[fid.group(1)], fig_src[fid.group(1)] = n, kind.group(1), src.group(1)
        inner = inner.replace("<figcaption>", f'<figcaption><b class="label">Figure&nbsp;{n}.</b> ', 1)
        return f"<figure{attrs}>{inner}</figure>"

    body = re.sub(r"<figure([^>]*)>(.*?)</figure>", figure, body, flags=re.S)

    # tables
    tab_no: Dict[str, int] = {}
    tab_rows: Dict[str, int] = {}

    def table(m):
        attrs, inner = m.group(1), m.group(2)
        tid = re.search(r'id="([^"]+)"', attrs)
        if not tid or "<caption>" not in inner:
            errs.append(f"a table needs an id and a caption: {attrs.strip()!r}")
            return m.group(0)
        n = len(tab_no) + 1
        tab_no[tid.group(1)] = n
        tab_rows[tid.group(1)] = len(re.findall(r"<tr[^>]*>\s*<td", inner))
        inner = inner.replace("<caption>", f'<caption><b class="label">Table&nbsp;{n}.</b> ', 1)
        return f"<table{attrs}>{inner}</table>"

    body = re.sub(r"<table([^>]*)>(.*?)</table>", table, body, flags=re.S)

    # equations
    eq_no: Dict[str, int] = {}

    def equation(m):
        attrs, inner = m.group(1), m.group(2)
        eid = re.search(r'id="([^"]+)"', attrs)
        n = len(eq_no) + 1
        if eid:
            eq_no[eid.group(1)] = n
        return f'<div{attrs}><span class="lead"></span><span class="body">{inner}</span><span class="no">({n})</span></div>'

    body = re.sub(r'<div( class="eq"[^>]*)>(.*?)</div>', equation, body, flags=re.S)

    # cross-references
    cited_figs, cited_tabs = set(), set()

    def xref(m):
        kind, key = m.group(1), m.group(2)
        table_ = {"sec": sec_no, "fig": fig_no, "fign": fig_no, "tab": tab_no, "tabn": tab_no, "eq": eq_no}[kind]
        full = key if key in table_ else f"{kind.rstrip('n') if kind in ('fign', 'tabn') else kind}-{key}"
        if full not in table_:
            errs.append(f"[[{kind}:{key}]] points at nothing")
            return m.group(0)
        n = table_[full]
        if kind in ("fig", "fign"):
            cited_figs.add(full)
        if kind in ("tab", "tabn"):
            cited_tabs.add(full)
        return {"sec": f"Section&nbsp;{n}", "fig": f"Figure&nbsp;{n}", "fign": str(n), "tab": f"Table&nbsp;{n}",
                "tabn": str(n), "eq": f"({n})"}[kind]

    body = re.sub(r"\[\[(sec|fign|fig|tabn|tab|eq):([A-Za-z0-9_.-]+)\]\]", xref, body)

    # citations, numbered by first appearance
    refs = a.references()
    order: List[str] = []

    def cite(m):
        keys = [k.strip() for k in m.group(1).split(",") if k.strip()]
        nums = []
        for k in keys:
            if k not in refs:
                errs.append(f"[[cite:{k}]]: no such reference key")
                continue
            if k not in order:
                order.append(k)
            nums.append(order.index(k) + 1)
        suffix = f", {m.group(2)}" if m.group(2) else ""
        return f"[{_ranges(nums)}{suffix}]"

    body = re.sub(r"\[\[cite:([^\]|]+)(?:\|([^\]]+))?\]\]", cite, body)
    for k in order:                      # an entry must not name another entry by a number: the article renumbers
        inner = re.findall(r"\[\d+(?:[,\u2013-]\s*\d+)*\]", strip_tags(refs[k]))
        if inner:
            errs.append(f"reference {k} names other entries by number {inner}; reword it (the numbers change here)")
    ref_html = ['<ol class="refs">'] + [f'<li id="ref-{i + 1}"><span class="n">[{i + 1}]</span>{refs[k]}</li>'
                                         for i, k in enumerate(order)] + ["</ol>"]
    if not re.search(r"<!--\s*REFERENCES\s*-->", body):
        errs.append("the parts have no <!-- REFERENCES --> marker")
    body = re.sub(r"<!--\s*REFERENCES\s*-->", lambda _m: "\n".join(ref_html), body)
    stray = sorted(set(re.findall(r"\[\[[a-z]+:[^\]]*\]\]", body)))
    if stray:
        errs.append(f"unresolved markup: {stray[:8]}")

    # text checks
    L = a.limits
    m_abs = re.search(r'<div class="abstract"[^>]*>(.*?)</div>', body, re.S)
    if not m_abs:
        raise BuildError('no <div class="abstract"> in the parts')
    abs_ps = [p for p in re.findall(r"<p(?![^>]*class=\"kw\")[^>]*>(.*?)</p>", m_abs.group(1), re.S)]
    n_abs = sum(count_words(p) for p in abs_ps)
    if len(abs_ps) != 1:
        errs.append(f"the abstract has {len(abs_ps)} paragraphs; one is allowed")
    if n_abs > L.abstract_words:
        errs.append(f"the abstract has {n_abs} words; at most {L.abstract_words}")
    m_kw = re.search(r'<p class="kw">(.*?)</p>', m_abs.group(1), re.S)
    kws = [k for k in re.sub(r"^\s*Keywords:?\s*", "", strip_tags(m_kw.group(1))).split(",") if k.strip()] if m_kw else []
    if not L.keywords[0] <= len(kws) <= L.keywords[1]:
        errs.append(f"{len(kws)} keywords; {L.keywords[0]} to {L.keywords[1]} are asked for")

    i0 = body.find('<div class="abstract"')
    m_end = re.search(r"<h2[^>]*>(?:(?!</h2>).)*Conclusion</h2>(.*?)(?=<h2)", body, re.S)
    if not m_end:
        raise BuildError("no Conclusion section followed by another heading")
    main = body[i0:m_end.end()]
    running = re.sub(r"<table.*?</table>|<figcaption>.*?</figcaption>|<div class=\"eq\".*?</div>|<p class=\"tabnote\">.*?</p>",
                     " ", main, flags=re.S)
    n_words = count_words(running)
    n_caption = sum(count_words(c) for c in re.findall(r"<figcaption>.*?</figcaption>|<caption>.*?</caption>", main, re.S))
    if not L.words[0] <= n_words <= L.words[1]:
        errs.append(f"the body has {n_words:,} words of running text; {L.words[0]:,} to {L.words[1]:,} are asked for")

    numbered = [n for n, is_num in names_h2 if is_num]
    if numbered != SECTIONS:
        errs.append(f"numbered sections are {numbered}; they must be {SECTIONS}")
    unnum = [n for n, is_num in names_h2 if not is_num]
    appendices = [n for n in unnum if n.lower().startswith("appendix")]
    back = [n for n in unnum if n not in appendices and n != "Abstract"]
    if back != UNNUMBERED:
        errs.append(f"unnumbered sections are {back}; they must be {UNNUMBERED} (then at most one Appendix)")
    if "Limitations" not in discussion_h3:
        errs.append('the Discussion has no subsection "Limitations"')
    if len(appendices) > L.appendices_max:
        errs.append(f"{len(appendices)} appendices; at most {L.appendices_max}")
    m_title = re.search(r'<div class="titleblock">(.*?)</div>\s*<div class="abstract"', body, re.S)
    if not m_title or a.evidence_line not in " ".join(strip_tags(m_title.group(1)).split()):
        errs.append(f'the title block must carry the line "{a.evidence_line}"')

    kinds = list(fig_kind.values())
    if not L.figures[0] <= len(fig_no) <= L.figures[1]:
        errs.append(f"{len(fig_no)} figures; {L.figures[0]} to {L.figures[1]} are asked for")
    if kinds.count("schematic") < L.schematics_min:
        errs.append(f"{kinds.count('schematic')} schematics; at least {L.schematics_min}")
    if kinds.count("result") < L.results_min:
        errs.append(f"{kinds.count('result')} figures of results; at least {L.results_min}")
    for k in set(kinds) - {"schematic", "result", "setting"}:
        errs.append(f'figure data-kind "{k}" is not schematic, result or setting')
    for fid in fig_no:
        if fid not in cited_figs:
            errs.append(f"figure {fid} (Figure {fig_no[fid]}) is not cited in the text")
        p = os.path.join(a.here, fig_src[fid])
        if not os.path.exists(p):
            errs.append(f"figure file missing: {fig_src[fid]}")
        elif fig_src[fid].endswith(".svg") and not os.path.exists(p[:-4] + ".png"):
            errs.append(f"no PNG beside {fig_src[fid]}")
    if len(tab_no) > L.tables_max:
        errs.append(f"{len(tab_no)} tables; at most {L.tables_max}")
    for tid, n in tab_rows.items():
        if n > L.table_rows_max:
            errs.append(f"table {tid} has {n} rows; at most {L.table_rows_max}")
        if tid not in cited_tabs:
            errs.append(f"table {tid} (Table {tab_no[tid]}) is not cited in the text")
    if not L.references[0] <= len(order) <= L.references[1]:
        errs.append(f"{len(order)} references cited; {L.references[0]} to {L.references[1]} are asked for")

    i_refs = body.find('<ol class="refs">')
    prose = strip_tags(body[:i_refs] if i_refs > 0 else body)
    for w in a.hype:
        hit = re.search(r"(?<![A-Za-z-])" + re.escape(w) + r"(?![A-Za-z-])", prose, re.I)
        if hit:
            errs.append(f'hype word "{w}": ...{prose[max(0, hit.start() - 50):hit.end() + 30].strip()}...')
    m_data = re.search(r"<h2[^>]*>Data and Code Availability</h2>.*?(?=<h2)", body, re.S)
    no_codes = body[:i_refs] if i_refs > 0 else body
    if m_data:
        no_codes = no_codes.replace(m_data.group(0), " ")
    no_codes = re.sub(r"<figcaption>.*?</figcaption>|<caption>.*?</caption>|<p class=\"tabnote\">.*?</p>", " ", no_codes,
                      flags=re.S)
    codes = sorted(set(re.findall(a.code_re, strip_tags(no_codes))))
    if codes:
        errs.append(f"experiment or task codes in running text (allowed in captions and Data and Code Availability): {codes}")
    if re.search(r"\b(nan|NaN|inf)\b", prose):
        errs.append("nan or inf in the assembled text")

    if errs:
        raise BuildError("the article does not meet paper/ARTICLE_FORMAT.md:\n  - " + "\n  - ".join(errs))

    css = open(a.css, encoding="utf-8").read()
    doc = (f'<!DOCTYPE html>\n<html lang="{a.lang}">\n<head>\n<meta charset="utf-8">\n'
           f"<title>{html.escape(a.title)}</title>\n<style>\n{css}\n</style>\n</head>\n<body>\n{body}\n</body>\n</html>\n")
    facts = {"words_body": n_words, "words_captions": n_caption, "words_abstract": n_abs, "keywords": len(kws),
             "figures": len(fig_no), "schematics": kinds.count("schematic"), "result_figures": kinds.count("result"),
             "tables": len(tab_no), "table_rows": tab_rows, "references": len(order), "reference_keys": order,
             "equations": len(eq_no), "appendices": appendices, "pending": pending,
             "placeholders_used": len(used), "figure_files": fig_src, "layout": layout_used, "moved": moved,
             "float_ids": {**{f"Figure {n}": k for k, n in fig_no.items()}, **{f"Table {n}": k for k, n in tab_no.items()}}}
    return doc, facts


# ---------------------------------------------------------------------------------------------------------
# rendering and the checks on the PDF
# ---------------------------------------------------------------------------------------------------------
def render_pdf(html_path, pdf_path, timeout=240):
    chrome = find_chrome()
    if not chrome:
        raise BuildError("Chrome not found; run with --no-pdf, or install it (paths in article_build.CHROME_CANDIDATES)")
    figstyle.wait_for_memory(0.4, what="the Chrome render")
    profile = tempfile.mkdtemp(prefix="article_chrome_")
    try:
        if os.path.exists(pdf_path):
            os.remove(pdf_path)
        cmd = [chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
               "--no-first-run", "--disable-extensions", f"--user-data-dir={profile}",
               f"--print-to-pdf={pdf_path}", "file:///" + html_path.replace("\\", "/")]
        rc = subprocess.run(cmd, capture_output=True, timeout=timeout).returncode
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    if not os.path.exists(pdf_path) or os.path.getsize(pdf_path) < 1000:
        raise BuildError(f"Chrome wrote no PDF (exit {rc})")
    return rc


def check_pdf(a: Article, pdf_path, facts):
    from pypdf import PdfReader
    reader = PdfReader(pdf_path)
    n = len(reader.pages)
    facts["pages"] = n
    errs, notes = [], []
    L = a.limits
    if not L.pages[0] <= n <= L.pages[1]:
        errs.append(f"the PDF has {n} pages; {L.pages[0]} to {L.pages[1]} are asked for")
    texts = [(p.extract_text() or "") for p in reader.pages]
    if facts["appendices"]:
        first = next((i for i, t in enumerate(texts) if re.search(r"^\s*Appendix\b", t, re.M)
                      and facts["appendices"][0].split(".")[0] in t), None)
        if first is not None:
            facts["appendix_pages"] = n - first
            if n - first > L.appendix_pages_max:
                errs.append(f"the appendix runs over {n - first} pages; at most {L.appendix_pages_max}")
    # a heading left alone at the foot of a page (PyMuPDF, if it is installed): reported, not fatal
    try:
        import pymupdf
        doc = pymupdf.open(pdf_path)
        for i, page in enumerate(doc):
            blocks = [b for b in page.get_text("blocks") if b[6] == 0 and b[4].strip() and not re.fullmatch(r"\d+", b[4].strip())]
            if not blocks:
                continue
            last = max(blocks, key=lambda b: b[3])
            txt = " ".join(last[4].split())
            if re.match(r"^\d+(\.\d+)?\s+[A-Z]", txt) and len(txt) < 90 and i < len(doc) - 1:
                notes.append(f"page {i + 1} ends with what looks like a heading: {txt!r}")
        doc.close()
    except ImportError:
        pass
    return errs, notes


def page_gaps(a: Article, pdf_path, float_ids):
    """Pages that end early: [(page number, gap in mm, id of the figure or table at the top of the next page)].
    Needs PyMuPDF; returns [] without it."""
    try:
        import pymupdf
    except ImportError:
        return []
    out = []
    doc = pymupdf.open(pdf_path)
    mm = 72 / 25.4
    info = []
    for page in doc:
        limit = page.rect.height - a.page_bottom_margin_mm * mm
        blocks = [b for b in page.get_text("blocks") if b[6] == 0 and b[4].strip() and b[1] < limit - 2]
        # the lowest text on the page: a figure ends with its caption and a table with its last row, so text is enough
        bottom = max((b[3] for b in blocks), default=0.0)
        caps = []
        for b in blocks:
            m = re.match(r"\s*(Figure|Table)\s+(\d+)\.", b[4])
            if m:
                caps.append((b[1], f"{m.group(1)} {m.group(2)}"))
        info.append(((limit - bottom) / mm, sorted(caps)))
    doc.close()
    for i in range(len(info) - 1):
        gap, _ = info[i]
        nxt = info[i + 1][1]
        if gap >= a.gap_mm:
            label = nxt[0][1] if nxt else None
            out.append((i + 1, round(gap, 1), float_ids.get(label) if label else None))
    return out


def preview(pdf_path, out_dir, dpi=70):
    """Render every page to PNG (PyMuPDF) so the pages can be looked at one by one."""
    import pymupdf
    os.makedirs(out_dir, exist_ok=True)
    doc = pymupdf.open(pdf_path)
    paths = []
    for i, page in enumerate(doc):
        p = os.path.join(out_dir, f"page{i + 1:02d}.png")
        page.get_pixmap(dpi=dpi).save(p)
        paths.append(p)
    doc.close()
    return paths


def list_literals(a: Article):
    """Numbers typed into the parts (not placeholders): inputs and figures from the literature. For review."""
    out = []
    for p in a.parts:
        s = open(os.path.join(a.here, p), encoding="utf-8").read()
        s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
        s = re.sub(a.placeholder_re, " ", s)
        s = re.sub(r"\[\[[a-z]+:[^\]]*\]\]", " ", s)
        s = strip_tags(s)
        for m in re.finditer(r"(?<![A-Za-z0-9_.-])\d[\d,.]*\d|\b\d\b", s):
            out.append((p, m.group(0), " ".join(s[max(0, m.start() - 45):m.end() + 35].split())))
    return out


def main(a: Article, argv=None):
    ap = argparse.ArgumentParser(description=f"Build the article: {a.title}")
    ap.add_argument("--no-pdf", action="store_true", help="skip the Chrome render and the checks on the PDF")
    ap.add_argument("--no-figures", action="store_true", help="do not run the figure script (use the files in fig/)")
    ap.add_argument("--allow-pending", action="store_true",
                    help="print a visible marker for values whose experiment has not run (a draft, not a release)")
    ap.add_argument("--preview", metavar="DIR", help="after the render, write every page as a PNG into DIR")
    ap.add_argument("--reflow", action="store_true",
                    help="move figures and tables down past paragraphs until no page ends early (several renders); "
                         "the result is stored in article_layout.json and used by later builds")
    ap.add_argument("--list-literals", action="store_true", help="list the numbers typed into the parts, and stop")
    o = ap.parse_args(argv)
    if o.list_literals:
        for p, num, ctx in list_literals(a):
            print(f"{p}: {num:>10}  ...{ctx}...")
        return 0
    if a.figures_script and not o.no_figures:
        figstyle.wait_for_memory(0.4, what="the figure script")
        rc = subprocess.run([a.python, os.path.join(a.here, a.figures_script)], cwd=a.here).returncode
        if rc:
            raise BuildError(f"{a.figures_script} failed (exit {rc}); the article is not built")
    layout_path = os.path.join(a.here, a.layout_file)
    layout = {}
    if os.path.exists(layout_path) and not o.reflow:           # --reflow starts again from the parts' own order
        with open(layout_path, encoding="utf-8") as f:
            layout = json.load(f).get("moved_down", {})
    cache = {}
    doc, facts = assemble(a, o.allow_pending, layout, cache=cache)
    out_html = os.path.join(a.here, "article.html")

    def write_html(d):
        with open(out_html, "w", encoding="utf-8", newline="\n") as f:
            f.write(d)

    write_html(doc)
    print(f"wrote {out_html}: {facts['words_body']:,} words of running text (+{facts['words_captions']:,} in captions), "
          f"abstract {facts['words_abstract']}, {facts['figures']} figures ({facts['schematics']} schematics, "
          f"{facts['result_figures']} of results), {facts['tables']} tables, {facts['references']} references, "
          f"{facts['placeholders_used']} placeholders, {len(facts['pending'])} pending")
    for p in facts["pending"]:
        print("  pending:", p)
    pdf = os.path.join(a.here, f"{a.short_name}_article.pdf")
    if not o.no_pdf:
        render_pdf(out_html, pdf)
        if o.reflow:
            stuck = set()
            for it in range(1, 25):
                gaps = [g for g in page_gaps(a, pdf, facts["float_ids"]) if g[2] and g[2] not in stuck]
                if not gaps:
                    break
                page, gap, fid = gaps[0]
                doc2, facts2 = assemble(a, o.allow_pending, facts["layout"], want_mm={fid: gap}, cache=cache)
                if fid not in facts2["moved"]:
                    stuck.add(fid)
                    print(f"  reflow: page {page} ends {gap} mm early and {fid} cannot move further down")
                    continue
                print(f"  reflow {it}: page {page} ends {gap} mm early; {fid} moved down "
                      f"{facts2['moved'][fid][0]} -> {facts2['moved'][fid][1]} text units")
                doc, facts = doc2, facts2
                write_html(doc)
                render_pdf(out_html, pdf)
            with open(layout_path, "w", encoding="utf-8", newline="\n") as f:
                json.dump({"note": "text units that each figure or table is moved down from where the parts have it; "
                                   "written by build_article.py --reflow, read by every build",
                           "moved_down": facts["layout"]}, f, indent=1)
        errs, notes = check_pdf(a, pdf, facts)
        for page, gap, fid in page_gaps(a, pdf, facts["float_ids"]):
            notes.append(f"page {page} ends {gap} mm early" + (f" ({fid} is at the top of the next page)" if fid else "")
                         + ("" if o.reflow else "; --reflow may fill it"))
        print(f"wrote {pdf}: {facts['pages']} pages, {os.path.getsize(pdf) / 1e6:.2f} MB")
        for n in notes:
            print("  layout note:", n)
        if o.preview:
            print(f"  page images: {len(preview(pdf, o.preview))} in {o.preview}")
        if errs:
            raise BuildError("the PDF does not meet paper/ARTICLE_FORMAT.md:\n  - " + "\n  - ".join(errs))
    with open(os.path.join(a.here, "article_report.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({k: v for k, v in facts.items() if k not in ("moved",)}, f, indent=1, ensure_ascii=False)
    print("all checks passed" + (" (PDF not rendered: page count unchecked)" if o.no_pdf else ""))
    return 0
