"""One figure style for the article editions of all four papers (paper/ARTICLE_FORMAT.md, "Figures").

    import figstyle as fs
    fs.apply()
    fig, ax = fs.figure("full", 70)                 # text width (160 mm) by 70 mm
    fs.dot_interval(ax, labels, mean, lo, hi)
    fs.save(fig, os.path.join(FIG, "fig04_regimes"))   # writes .svg (text kept as text) and .png (for the site)

What the module fixes, so that the four papers look alike:
  * sizes: "full" is the text width of the one-column A4 article (160 mm), "half" is one of two figures side by
    side (78 mm); COL1 (86 mm) and COL2 (178 mm) are kept for a two-column journal layout;
  * type: Times New Roman (the article's face) at 8 to 9 pt, so a label printed at size reads like the caption;
  * colour: the Okabe-Ito palette, which colour-blind readers can tell apart, and with every series a marker, a
    line style and a hatch of its own, so that a greyscale print still separates them;
  * lines 1.1 pt, interval bars 0.9 pt with no caps, open top and right spines, direct labels where they fit;
  * output: SVG with text as text (svg.fonttype none) and a PNG beside it at 200 dpi.

Data access is strict on purpose: `load_json`, `load_csv`, `need` and `one_row` raise an error that names the file
and the key, so a figure script fails when a results file or a key is missing and no number is ever typed.
"""
import ctypes
import json
import math
import os
import sys
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle  # noqa: E402

MM = 1.0 / 25.4
TEXT_W_MM, HALF_W_MM = 160.0, 78.0          # one-column A4 article with 25 mm margins
COL1_MM, COL2_MM = 86.0, 178.0              # a two-column journal page, kept for reuse
WIDTHS = {"full": TEXT_W_MM, "half": HALF_W_MM, "col1": COL1_MM, "col2": COL2_MM, "wide": TEXT_W_MM}

INK, INK2, MUTED, RULE = "#1a1a1a", "#444444", "#7a7a7a", "#c9c9c9"
# Okabe-Ito. Order: the first four differ most in lightness (dark blue, light orange, mid green, dark vermillion).
BLUE, ORANGE, GREEN, RED, SKY, PURPLE, YELLOW, GREY = ("#0072B2", "#E69F00", "#009E73", "#D55E00", "#56B4E9",
                                                       "#CC79A7", "#F0E442", "#8c8c8c")
PALETTE = [BLUE, ORANGE, GREEN, RED, SKY, PURPLE, GREY, INK]
MARKERS = ["o", "s", "^", "D", "v", "P", "X", "*"]
LINESTYLES = ["-", "--", "-.", ":", (0, (5, 1)), (0, (3, 1, 1, 1)), (0, (1, 1)), "-"]
HATCHES = ["", "////", "....", "xxxx", "\\\\\\\\", "++", "oo", "--"]
LW, LW_INT, MS = 1.1, 0.9, 4.2
FONT = ["Times New Roman", "Liberation Serif", "Nimbus Roman", "DejaVu Serif"]


def series(i):
    """Colour, marker, line style and hatch of the i-th series: the same in every figure of every paper."""
    k = i % len(PALETTE)
    return {"color": PALETTE[k], "marker": MARKERS[k], "ls": LINESTYLES[k], "hatch": HATCHES[k]}


def apply():
    """Set the matplotlib defaults. Call once at the top of a figure script."""
    plt.rcParams.update({
        "font.family": "serif", "font.serif": FONT, "mathtext.fontset": "stix",
        "font.size": 8.5, "axes.labelsize": 8.5, "axes.titlesize": 9, "xtick.labelsize": 8, "ytick.labelsize": 8,
        "legend.fontsize": 8, "figure.titlesize": 9,
        "axes.linewidth": 0.6, "axes.edgecolor": INK2, "axes.labelcolor": INK, "text.color": INK,
        "xtick.color": INK2, "ytick.color": INK2, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "xtick.major.size": 2.5, "ytick.major.size": 2.5, "xtick.minor.size": 1.5, "ytick.minor.size": 1.5,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": False, "grid.color": RULE, "grid.linewidth": 0.5,
        "lines.linewidth": LW, "lines.markersize": MS, "patch.linewidth": 0.6, "hatch.linewidth": 0.5,
        "legend.frameon": False, "legend.handlelength": 2.2, "legend.borderaxespad": 0.2,
        "figure.dpi": 100, "savefig.dpi": 200, "figure.facecolor": "white", "axes.facecolor": "white",
        "svg.fonttype": "none", "svg.hashsalt": "lunarhaul", "pdf.fonttype": 42,
        "axes.axisbelow": True,
    })


def figure(width="full", height_mm=65.0, nrows=1, ncols=1, **kw):
    """A figure of a named width ("full", "half", "col1", "col2", or millimetres) and a height in millimetres."""
    w = WIDTHS[width] if isinstance(width, str) else float(width)
    kw.setdefault("layout", "constrained")
    fig, ax = plt.subplots(nrows, ncols, figsize=(w * MM, height_mm * MM), **kw)
    return fig, ax


def small_multiples(n, ncols=3, width="full", panel_h_mm=42.0, sharex=True, sharey=True):
    """n small panels on a grid, in place of a big table; unused cells are switched off. Returns (fig, list of axes)."""
    nrows = int(math.ceil(n / ncols))
    fig, axes = figure(width, panel_h_mm * nrows + 6, nrows, ncols, sharex=sharex, sharey=sharey, squeeze=False)
    flat = [a for row in axes for a in row]
    for a in flat[n:]:
        a.set_axis_off()
    return fig, flat[:n]


def panel_label(ax, letter, x=0.0, y=1.03, text=""):
    """(a), (b) ... above the top-left corner of a panel, with an optional short title after it."""
    ax.text(x, y, f"({letter})" + (f" {text}" if text else ""), transform=ax.transAxes, ha="left", va="bottom",
            fontsize=8.5, fontweight="bold" if not text else "normal", color=INK)


def zero_line(ax, v=0.0, orient="v", **kw):
    kw = {"color": MUTED, "lw": 0.6, "zorder": 0, **kw}
    (ax.axvline if orient == "v" else ax.axhline)(v, **kw)


def band(ax, lo, hi, orient="v", label=None, **kw):
    """A shaded band (a margin of equivalence, a channel budget) behind the data."""
    kw = {"color": RULE, "alpha": 0.55, "lw": 0, "zorder": 0, **kw}
    (ax.axvspan if orient == "v" else ax.axhspan)(lo, hi, **kw)
    if label:
        if orient == "v":
            ax.text((lo + hi) / 2, 1.0, label, transform=ax.get_xaxis_transform(), ha="center", va="bottom",
                    fontsize=7.5, color=INK2)
        else:
            ax.text(1.0, (lo + hi) / 2, label, transform=ax.get_yaxis_transform(), ha="right", va="center",
                    fontsize=7.5, color=INK2)


def dot_interval(ax, labels, mean, lo, hi, colors=None, markers=None, orient="h", annotate=None, fill=None,
                 offset=0.0, ms=MS, label_axis=True):
    """A dot with its interval for each label: the comparison plot of the papers.

    orient "h" puts the labels on the y axis, first label at the top. `annotate` is a list of strings written
    beside each interval's far end (or None). `fill` is a list of booleans: False draws an open marker, which the
    papers use for a result whose interval includes zero. Returns the positions used."""
    n = len(labels)
    for name, v in (("mean", mean), ("lo", lo), ("hi", hi)):
        if len(v) != n:
            raise ValueError(f"dot_interval: {name} has {len(v)} values for {n} labels")
    pos = [n - 1 - i + offset for i in range(n)] if orient == "h" else [i + offset for i in range(n)]
    for i in range(n):
        c = colors[i] if colors else INK
        mk = markers[i] if markers else "o"
        face = c if (fill is None or fill[i]) else "white"
        if orient == "h":
            ax.plot([lo[i], hi[i]], [pos[i], pos[i]], color=c, lw=LW_INT, solid_capstyle="butt", zorder=2)
            ax.plot([mean[i]], [pos[i]], mk, color=c, mfc=face, mew=0.9, ms=ms, zorder=3)
            if annotate and annotate[i]:
                ax.annotate(annotate[i], (hi[i], pos[i]), xytext=(4, 0), textcoords="offset points", va="center",
                            ha="left", fontsize=7.5, color=INK2)
        else:
            ax.plot([pos[i], pos[i]], [lo[i], hi[i]], color=c, lw=LW_INT, solid_capstyle="butt", zorder=2)
            ax.plot([pos[i]], [mean[i]], mk, color=c, mfc=face, mew=0.9, ms=ms, zorder=3)
            if annotate and annotate[i]:
                ax.annotate(annotate[i], (pos[i], hi[i]), xytext=(0, 3), textcoords="offset points", va="bottom",
                            ha="center", fontsize=7.5, color=INK2)
    if label_axis:
        if orient == "h":
            ax.set_yticks([n - 1 - i for i in range(n)], labels)
            ax.set_ylim(-0.6, n - 0.4)
            ax.tick_params(axis="y", length=0)
        else:
            ax.set_xticks(range(n), labels)
            ax.set_xlim(-0.6, n - 0.4)
            ax.tick_params(axis="x", length=0)
    return pos


def bar_interval(ax, labels, mean, lo=None, hi=None, colors=None, hatches=None, orient="v", width=0.62,
                 annotate=None, offset=0.0, label_axis=True):
    """Bars for quantities that start at zero (tonnes, counts, shares), with interval bars when given."""
    n = len(labels)
    pos = [i + offset for i in range(n)] if orient == "v" else [n - 1 - i + offset for i in range(n)]
    for i in range(n):
        c = colors[i] if colors else PALETTE[0]
        h = hatches[i] if hatches else ""
        kw = dict(color=c, hatch=h, edgecolor="white" if h else c, linewidth=0.4, zorder=2)
        if orient == "v":
            ax.bar(pos[i], mean[i], width, **kw)
            if lo is not None:
                ax.plot([pos[i], pos[i]], [lo[i], hi[i]], color=INK, lw=LW_INT, zorder=3)
            if annotate and annotate[i]:
                top = hi[i] if hi is not None else mean[i]
                ax.annotate(annotate[i], (pos[i], top), xytext=(0, 2), textcoords="offset points", ha="center",
                            va="bottom", fontsize=7.5, color=INK2)
        else:
            ax.barh(pos[i], mean[i], width, **kw)
            if lo is not None:
                ax.plot([lo[i], hi[i]], [pos[i], pos[i]], color=INK, lw=LW_INT, zorder=3)
            if annotate and annotate[i]:
                top = hi[i] if hi is not None else mean[i]
                ax.annotate(annotate[i], (top, pos[i]), xytext=(3, 0), textcoords="offset points", ha="left",
                            va="center", fontsize=7.5, color=INK2)
    if label_axis:
        if orient == "v":
            ax.set_xticks(range(n), labels)
            ax.tick_params(axis="x", length=0)
        else:
            ax.set_yticks([n - 1 - i for i in range(n)], labels)
            ax.tick_params(axis="y", length=0)
    return pos


def line_band(ax, x, y, lo=None, hi=None, i=0, label=None, direct=True, dy=0.0, **kw):
    """A line through the means with a band between lo and hi (a sweep). With `direct`, the label is written at
    the right end of the line in the line's colour, in place of a legend; `dy` nudges it (points)."""
    st = series(i)
    c = kw.pop("color", st["color"])
    ax.plot(x, y, color=c, ls=kw.pop("ls", st["ls"]), marker=kw.pop("marker", st["marker"]), ms=MS - 0.6,
            mfc=c, mew=0, label=None if direct else label, zorder=3, **kw)
    if lo is not None:
        ax.fill_between(x, lo, hi, color=c, alpha=0.16, lw=0, zorder=1)
    if label and direct:
        ax.annotate(label, (x[-1], y[-1]), xytext=(5, dy), textcoords="offset points", va="center", ha="left",
                    fontsize=8, color=c)
    return c


def spread_labels(values, min_gap):
    """Positions for direct labels that would overlap: values kept in order and pushed at least min_gap apart."""
    order = sorted(range(len(values)), key=lambda k: values[k])
    out = list(values)
    for a, b in zip(order, order[1:]):
        if out[b] - out[a] < min_gap:
            out[b] = out[a] + min_gap
    return out


def save(fig, stem, png_dpi=200):
    """Write stem.svg (text as text, no date stamp, so a rebuild of unchanged data gives the same file) and
    stem.png; close the figure. Returns the two paths."""
    os.makedirs(os.path.dirname(stem), exist_ok=True)
    fig.savefig(stem + ".svg", format="svg", metadata={"Date": None, "Creator": "paper/figstyle.py"})
    fig.savefig(stem + ".png", format="png", dpi=png_dpi)
    plt.close(fig)
    return stem + ".svg", stem + ".png"


# ---------------------------------------------------------------------------------------------------------
# schematics: a canvas in millimetres, boxes, arrows and small glyphs, so that system diagrams and sequence
# diagrams are vector art in the same type and line weights as the plots
# ---------------------------------------------------------------------------------------------------------
def canvas(width="full", height_mm=80.0):
    """An empty figure whose data units are millimetres, origin bottom-left, no axes."""
    w = WIDTHS[width] if isinstance(width, str) else float(width)
    fig = plt.figure(figsize=(w * MM, height_mm * MM))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(0, height_mm)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, text="", fc="white", ec=INK2, lw=0.7, fs=8, color=INK, round_mm=1.2, ls="-", weight="normal",
        va="center", zorder=2):
    """A rounded box with centred text; (x, y) is the lower-left corner, in the canvas's millimetres."""
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={round_mm}", fc=fc, ec=ec, lw=lw,
                                ls=ls, zorder=zorder))
    if text:
        ty = y + h / 2 if va == "center" else y + h - 1.4
        ax.text(x + w / 2, ty, text, ha="center", va="center" if va == "center" else "top", fontsize=fs, color=color,
                fontweight=weight, zorder=zorder + 1, linespacing=1.15)


def arrow(ax, p, q, text="", color=INK2, lw=0.8, ls="-", style="-|>", fs=7.5, dx=0.0, dy=1.2, ha="center",
          both=False, rad=0.0, zorder=3, text_color=None):
    """An arrow from p to q with an optional label near its middle."""
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="<|-|>" if both else style, mutation_scale=7, color=color, lw=lw,
                                 ls=ls, shrinkA=0, shrinkB=0, connectionstyle=f"arc3,rad={rad}", zorder=zorder))
    if text:
        ax.text((p[0] + q[0]) / 2 + dx, (p[1] + q[1]) / 2 + dy, text, ha=ha, va="bottom", fontsize=fs,
                color=text_color or color, zorder=zorder + 1, linespacing=1.1)


def note(ax, x, y, text, fs=7.5, color=INK2, ha="left", va="center", style="normal", weight="normal", zorder=6):
    ax.text(x, y, text, fontsize=fs, color=color, ha=ha, va=va, fontstyle=style, fontweight=weight, linespacing=1.15,
            zorder=zorder)


def badge(ax, x, y, text, r=2.6, fs=8):
    """A numbered circle, to tie a place in a schematic to a line of its key."""
    ax.add_patch(plt.Circle((x, y), r, fc="white", ec=INK, lw=0.8, zorder=5))
    ax.text(x, y, text, fontsize=fs, ha="center", va="center", fontweight="bold", color=INK, zorder=6)


def signed(v, nd=1, unit=""):
    """A signed number with a true minus sign, for labels written on a plot: +2.3, −0.8, 0.0."""
    s = f"{abs(v):,.{nd}f}"
    zero = float(s.replace(",", "")) == 0
    return ("" if zero else ("−" if v < 0 else "+")) + s + unit


def rover(ax, x, y, s=1.0, color=BLUE, label="", fs=7, antenna=True):
    """A small rover glyph: body, two wheels and an antenna; (x, y) is the centre of the body."""
    ax.add_patch(Rectangle((x - 3.2 * s, y - 1.0 * s), 6.4 * s, 2.4 * s, fc=color, ec=INK, lw=0.5, zorder=4))
    for dx in (-2.0, 2.0):
        ax.add_patch(plt.Circle((x + dx * s, y - 1.3 * s), 0.95 * s, fc="white", ec=INK, lw=0.6, zorder=5))
    if antenna:
        ax.plot([x + 2.2 * s, x + 2.2 * s], [y + 1.4 * s, y + 3.6 * s], color=INK, lw=0.6, zorder=4)
        ax.add_patch(plt.Circle((x + 2.2 * s, y + 3.8 * s), 0.35 * s, fc=INK, ec=INK, lw=0.3, zorder=5))
    if label:
        ax.text(x, y - 3.4 * s, label, ha="center", va="top", fontsize=fs, color=INK)


def mast(ax, x, y, h=12.0, label="", fs=7):
    """A mast with a small base station; (x, y) is its foot."""
    ax.plot([x, x], [y, y + h], color=INK, lw=0.9, zorder=4)
    ax.add_patch(Polygon([[x - 1.6, y], [x + 1.6, y], [x, y + 3.2]], closed=True, fc="white", ec=INK, lw=0.6, zorder=4))
    for r in (1.6, 2.8):
        ax.add_patch(matplotlib.patches.Arc((x, y + h), 2 * r, 2 * r, theta1=-50, theta2=50, color=INK, lw=0.5, zorder=4))
        ax.add_patch(matplotlib.patches.Arc((x, y + h), 2 * r, 2 * r, theta1=130, theta2=230, color=INK, lw=0.5, zorder=4))
    if label:
        ax.text(x, y - 1.0, label, ha="center", va="top", fontsize=fs, color=INK)


# ---------------------------------------------------------------------------------------------------------
# strict data access: a missing file or key stops the figure script with a message that names it
# ---------------------------------------------------------------------------------------------------------
def load_json(path):
    if not os.path.exists(path):
        raise SystemExit(f"figure input missing: {path}")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_csv(path, **kw):
    import pandas as pd
    if not os.path.exists(path):
        raise SystemExit(f"figure input missing: {path}")
    return pd.read_csv(path, **kw)


def need(obj, *keys, src=""):
    """obj[k1][k2]...; a missing key stops the script and names the path walked so far and the source file."""
    node = obj
    for n, k in enumerate(keys):
        try:
            node = node[k]
        except (KeyError, IndexError, TypeError):
            raise SystemExit(f"figure input {src or '(json)'} has no key {' / '.join(str(x) for x in keys[:n + 1])}")
    if isinstance(node, float) and not math.isfinite(node):
        raise SystemExit(f"figure input {src or '(json)'}: {' / '.join(str(x) for x in keys)} is not finite")
    return node


def one_row(df, src="", **cond):
    """The single row of a table that meets every column == value condition, as a dict; anything else stops."""
    d = df
    for k, v in cond.items():
        if k not in d.columns:
            raise SystemExit(f"figure input {src or '(csv)'} has no column {k}")
        d = d[(d[k] - v).abs() < 1e-9] if isinstance(v, float) else d[d[k] == v]
    if len(d) != 1:
        raise SystemExit(f"figure input {src or '(csv)'}: {len(d)} rows for {cond} (exactly one expected)")
    row = d.iloc[0].to_dict()
    return row


def finite(*vals, src=""):
    for v in vals:
        if not math.isfinite(float(v)):
            raise SystemExit(f"figure input {src}: a plotted value is not finite")
    return vals[0] if len(vals) == 1 else vals


# ---------------------------------------------------------------------------------------------------------
# the shared machine has little memory: wait before a plot or a render when less than min_gb is free
# ---------------------------------------------------------------------------------------------------------
def free_memory_gb():
    """Free physical memory in GB (Windows: GlobalMemoryStatusEx; elsewhere /proc/meminfo; None if unknown)."""
    if sys.platform == "win32":
        class MS_(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                        ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
        s = MS_()
        s.dwLength = ctypes.sizeof(MS_)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s)):
            return s.ullAvailPhys / 2 ** 30
        return None
    try:
        with open("/proc/meminfo") as f:
            for line in f:
                if line.startswith("MemAvailable:"):
                    return int(line.split()[1]) / 2 ** 20
    except OSError:
        pass
    return None


def wait_for_memory(min_gb=0.4, timeout_s=600, what="the next step"):
    """Block until at least min_gb of memory is free (checked every 10 s); go on after timeout_s with a note."""
    t0 = time.time()
    while True:
        free = free_memory_gb()
        if free is None or free >= min_gb:
            return free
        if time.time() - t0 > timeout_s:
            print(f"note: only {free:.2f} GB free after {timeout_s} s; going on with {what}")
            return free
        print(f"waiting for memory before {what}: {free:.2f} GB free, {min_gb} GB wanted")
        time.sleep(10)
