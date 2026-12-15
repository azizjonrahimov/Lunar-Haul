"""The three charts on the repository's front page, drawn from results files.

    python tools/readme/figures.py        writes docs/img/{sharing,ladder,haulnet}.png

sharing   E73 (corrected engine): hours urgent cargo waits, by phase of NASA's plan and by who hauls it
ladder    E73: marketplace minus random allocation as the base gets busier
haulnet   E74: HaulNet v1 and HaulNet-Edge minus the marketplace, on seeds neither had read

Colours: three slots of a palette checked for colour-blind readers; every series is also named in a legend, and
text is never in a series colour.
"""
from __future__ import annotations

import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "docs", "img")
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5, "axes.edgecolor": GRID, "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.spines.left": False, "figure.facecolor": "white", "axes.facecolor": "white"})


def _frame(ax, title, sub):
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold", color=INK, pad=26)
    ax.text(0, 1.045, sub, transform=ax.transAxes, fontsize=10, color=MUTED, va="bottom")
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


def _save(fig, name):
    os.makedirs(OUT, exist_ok=True)
    fig.savefig(os.path.join(OUT, name), dpi=180, bbox_inches="tight", pad_inches=0.25)
    plt.close(fig)
    print("wrote", os.path.join("docs", "img", name))


def sharing(e73):
    fig, ax = plt.subplots(figsize=(8.2, 4.2))
    arms = (("inhouse", "Each owner alone", ORANGE), ("random", "Shared, any free rover", AQUA), ("marketplace", "Shared, marketplace", BLUE))
    phases = (("MB-1", "Phase 1\n2026-28"), ("MB-2", "Phase 2\n2029-32"), ("MB-3", "Phase 3\n2033-36"))
    w = 0.24
    for j, (arm, label, col) in enumerate(arms):
        for i, (p, _) in enumerate(phases):
            c = e73["packs"][p]["rev8"]["cells"][arm]["urgent_delay_cens_h"]
            x = i + (j - 1) * (w + 0.03)
            ax.bar(x, c["mean"], w, color=col, label=label if i == 0 else None, zorder=2)
            ax.plot([x, x], [c["lo"], c["hi"]], color=INK, linewidth=1, zorder=3)
            ax.text(x, c["hi"] + 0.6, f"{c['mean']:.0f} h", ha="center", va="bottom", fontsize=9, color=INK)
    ax.set_xticks(range(3), [lab for _, lab in phases])
    ax.set_ylabel("hours urgent cargo waits")
    ax.set_ylim(0, 82)
    ax.legend(frameon=False, loc="upper left", ncol=1)
    _frame(ax, "Sharing rovers beats working alone", "NASA's cargo plan, three phases. Mean of 30 simulated years; lines are 95 % intervals.")
    _save(fig, "sharing.png")


def ladder(e73):
    rows = e73["ladder"]["rev8"]["rows"]
    ms = [m for m in rows if rows[m]["read"]]
    fig, ax = plt.subplots(figsize=(8.2, 3.9))
    ax.axhline(0, color=MUTED, linewidth=1, zorder=1)
    for i, m in enumerate(ms):
        d = rows[m]["marketplace_minus_random_h"]
        shown = d["hi"] < 0 or d["lo"] > 0
        ax.plot([i, i], [d["lo"], d["hi"]], color=BLUE, linewidth=2, alpha=1 if shown else 0.45, zorder=2)
        ax.plot(i, d["diff"], "o", markersize=8, color=BLUE, markeredgecolor="white", markeredgewidth=1.5, alpha=1 if shown else 0.6, zorder=3)
    last = rows[ms[-1]]["marketplace_minus_random_h"]
    ax.annotate(f"marketplace {abs(last['diff']):.1f} h sooner", (len(ms) - 1, last["diff"]), xytext=(-12, -4), textcoords="offset points",
                ha="right", va="center", fontsize=9.5, color=INK)
    ax.text(0.01, 0.95, "above the line: a random free rover is faster", transform=ax.transAxes, fontsize=9, color=MUTED, va="top")
    ax.text(0.01, 0.05, "below the line: the marketplace is faster", transform=ax.transAxes, fontsize=9, color=MUTED, va="bottom")
    ax.set_xticks(range(len(ms)), [f"x{m}" for m in ms])
    ax.set_xlabel("landings, as a multiple of NASA's plan")
    ax.set_ylabel("hours (marketplace minus random)")
    _frame(ax, "The dispatch rule only matters on a much busier base", "Delay of urgent cargo, phase 3. Faded marks: no difference shown. At x256 neither keeps up.")
    _save(fig, "ladder.png")


def haulnet(e74):
    cells = (("MB-3x1", "x1\n(NASA)"), ("MB-3x16", "x16"), ("MB-3x64", "x64"), ("MB-3x128", "x128"), ("MB-2x64", "phase 2\nx64"), ("P2x4", "other base\nx4"))
    arms = (("haulnet", "HaulNet v1 (123,864 numbers, floats)", BLUE), ("edge_int", "HaulNet-Edge (30,616 integers, built for a board)", ORANGE))
    fig, ax = plt.subplots(figsize=(8.2, 4.2))
    ax.axhline(0, color=MUTED, linewidth=1, zorder=1)
    w = 0.34
    for j, (arm, label, col) in enumerate(arms):
        for i, (c, _) in enumerate(cells):
            d = e74["cells"][c]["minus_marketplace"][arm]["urgent_delay_cens_h"]
            x = i + (j - 0.5) * (w + 0.04)
            ax.bar(x, d["mean"], w, color=col, label=label if i == 0 else None, zorder=2)
            ax.plot([x, x], [d["lo"], d["hi"]], color=INK, linewidth=1, zorder=3)
            if c == "MB-3x128":
                ax.text(x, d["lo"] - 0.08, f"{d['mean']:.1f} h", ha="center", va="top", fontsize=9, color=INK)
    ax.set_xticks(range(len(cells)), [lab for _, lab in cells])
    ax.set_ylabel("hours against the marketplace (lower is sooner)")
    ax.set_ylim(-4.3, 0.4)
    ax.legend(frameon=False, loc="lower left")
    _frame(ax, "A learned second opinion delivers urgent cargo sooner", "30 simulated years per case, on seeds neither model had seen; lines are 95 % intervals.")
    _save(fig, "haulnet.png")


if __name__ == "__main__":
    load = lambda n: json.load(open(os.path.join(ROOT, "results", n), encoding="utf-8"))        # noqa: E731
    e73 = load("E73_corrected_readings.json")
    sharing(e73)
    ladder(e73)
    haulnet(load("E74_edge.json"))
