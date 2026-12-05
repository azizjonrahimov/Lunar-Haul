"""The figures of the P2 article ("Rules of the road on the Moon and Mars"), drawn from the results files.

    python paper/p2/article/figures.py [fig05 fig08 ...]      # no argument: every figure

Writes paper/p2/article/fig/<name>.svg (text kept as text) and <name>.png. Every plotted value is read from a
results file; the script stops if a file, a row or a key is missing (paper/figstyle.py: load_json, need, one_row).
No result is typed here: the literals are which rows to read, labels, sizes and colours. Rule parameters shown in the
schematics are read from lunarsim/atc/safety.py and from the design block of results/E43_fit.json.

Sources (all read-only):
  results/table_E43_cells.csv, table_E43_pairs.csv, E43_fit.json        the price of the rules (fig01, fig08, fig09)
  results/ATC_roads_corridor.json, B117h_conflict_trace.json            the roads and where conflicts arise (fig02)
  results/E44_bounds.json, E44_fresh_seeds.json, E44_bins.csv, E44_parts/T05_*, E47_parts/T05_*   encounters (fig05, fig06)
  results/E45_uphill.json                                               uphill following (fig07)
  results/E47_fit.json                                                  Mars (fig09)
  results/E50_summary.json, E50_near_base.json, E50b_summary.json       position error and the margin (fig04, fig10)
  results/E51_clocks.json                                               clocks (fig04, fig11)
  results/E54_dtn.json, E54_retry_budget.json, E54_lost_link_engine.json   the lost link (fig12)
  results/table_E56.csv, E55_integrity.json                             wrong position reports (fig13)
  results/E40_fit.json                                                  the share of a year with Earth in view (fig01)
  data/comms/connecting_ridge/earth_link-v1-samples.json.gz, data/terrain/connecting_ridge/{hillshade_20m.png,meta.json}
  lunarsim/atc/roads.py (single_lane_set, build_segments)               which route samples are one lane wide (fig02)
"""
import glob
import gzip
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
RES = os.path.join(ROOT, "results")
FIG = os.path.join(HERE, "fig")
sys.path.insert(0, os.path.join(ROOT, "paper"))
sys.path.insert(0, ROOT)
import figstyle as fs  # noqa: E402

C_A, C_B, C_C = fs.BLUE, fs.GREEN, fs.PURPLE            # the three owners
C_SHARED, C_EARTH, C_NONE, C_BAD = fs.BLUE, fs.ORANGE, fs.INK, fs.RED
C_MOON, C_MARS = fs.BLUE, fs.RED
TYPES = {1: "1  Following, leader brakes", 2: "2  Head-on on a one-lane segment", 3: "3  Overtaking before a one-lane segment",
         4: "4  Crossing and merging at a junction", 5: "5  Ring of one-lane segments", 6: "6  Landing closure",
         7: "7  Crew on foot", 8: "8  Radio dropout", 9: "9  Nonconforming vehicle", 10: "10  Mixed owners and classes",
         11: "11  Charger and pad contention", 12: "12  Random and adversarial planners"}
SITE_WORDS = {"BASE": "Base and mast", "DEPOT": "Depot", "POWER": "Power plant", "CONSTR": "Construction site",
              "ISRU": "Oxygen plant", "SCI_1": "Science site", "PSR": "Shadowed crater", "PAD_A@1": "Pad A",
              "PAD_B@1": "Pad B"}


def res(name):
    return os.path.join(RES, name)


_C = {}


def J(name):
    if name not in _C:
        _C[name] = fs.load_json(res(name))
    return _C[name]


def CSV(name):
    if name not in _C:
        _C[name] = fs.load_csv(res(name))
    return _C[name]


def cell43(label, year=2028):
    return fs.one_row(CSV("table_E43_cells.csv"), "table_E43_cells.csv", label=label, start_year=year)


def pair43(comparison, metric="delay_mean_h"):
    r = fs.one_row(CSV("table_E43_pairs.csv"), "table_E43_pairs.csv", comparison=comparison, metric=metric)
    fs.finite(r["mean"], r["lo"], r["hi"], src="table_E43_pairs.csv " + comparison)
    return r


def road_top(ax, x0, x1, y, lanes=2, color="#bdb7a8"):
    """A stretch of road seen from above: a band 3 mm wide for two lanes, 1.5 mm for one."""
    w = 3.0 if lanes == 2 else 1.5
    ax.add_patch(fs.Rectangle((x0, y - w / 2), x1 - x0, w, fc=color, ec="none", zorder=1))
    if lanes == 2:
        ax.plot([x0, x1], [y, y], color="white", lw=0.5, ls=(0, (3, 3)), zorder=2)


def bay(ax, x0, x1, y, color="#bdb7a8"):
    """A passing bay: the road widened on one side."""
    ax.add_patch(fs.Polygon([[x0, y - 0.75], [x1, y - 0.75], [x1, y + 0.75], [x1 - 1.0, y + 3.6], [x0 + 1.0, y + 3.6],
                             [x0, y + 0.75]], closed=True, fc=color, ec="none", zorder=1))


def rover_top(ax, x, y, color, heading=1, s=1.0, horizontal=True, zorder=4):
    """A rover seen from above: a rectangle with a notch at its front."""
    L, Wd = 3.6 * s, 2.0 * s
    if horizontal:
        ax.add_patch(fs.Rectangle((x - L / 2, y - Wd / 2), L, Wd, fc=color, ec=fs.INK, lw=0.5, zorder=zorder))
        fx = x + heading * L / 2
        ax.add_patch(fs.Polygon([[fx, y - Wd / 2], [fx + heading * 0.9 * s, y], [fx, y + Wd / 2]], closed=True, fc=color,
                                ec=fs.INK, lw=0.5, zorder=zorder))
    else:
        ax.add_patch(fs.Rectangle((x - Wd / 2, y - L / 2), Wd, L, fc=color, ec=fs.INK, lw=0.5, zorder=zorder))
        fy = y + heading * L / 2
        ax.add_patch(fs.Polygon([[x - Wd / 2, fy], [x, fy + heading * 0.9 * s], [x + Wd / 2, fy]], closed=True, fc=color,
                                ec=fs.INK, lw=0.5, zorder=zorder))


def ring(ax, x, y, r, color=fs.INK2, ls=(0, (3, 2)), lw=0.8, fc="none", alpha=1.0, zorder=2):
    ax.add_patch(fs.plt.Circle((x, y), r, fc=fc, ec=color, lw=lw, ls=ls, alpha=alpha, zorder=zorder))


def crew(ax, x, y, s=1.0):
    ax.add_patch(fs.plt.Circle((x, y + 1.5 * s), 0.7 * s, fc=fs.INK, ec=fs.INK, lw=0.3, zorder=5))
    ax.plot([x, x], [y + 0.8 * s, y - 0.9 * s], color=fs.INK, lw=0.9, zorder=5)
    ax.plot([x - 0.9 * s, x + 0.9 * s], [y + 0.2 * s, y + 0.2 * s], color=fs.INK, lw=0.8, zorder=5)
    ax.plot([x, x - 0.7 * s], [y - 0.9 * s, y - 2.1 * s], color=fs.INK, lw=0.8, zorder=5)
    ax.plot([x, x + 0.7 * s], [y - 0.9 * s, y - 2.1 * s], color=fs.INK, lw=0.8, zorder=5)


def rules():
    from lunarsim.atc import safety as S
    return S


# ---------------------------------------------------------------------------------------------------------
# Figure 1: the system (schematic)
# ---------------------------------------------------------------------------------------------------------
def fig01_system():
    S = rules()
    vis = fs.need(J("E40_fit.json"), "hypotheses", "H2", "30", "visibility", src="E40_fit.json")
    k = J("ATC_roads_corridor.json")
    a1 = cell43("atc x1")
    keep = float(fs.need(J("E43_fit.json"), "design", "plume_R5", "keepout_km", src="E43_fit.json"))
    W, H = fs.TEXT_W_MM, 100.0
    fig, ax = fs.canvas("full", H)
    # Earth
    fs.box(ax, 2, 80, W - 4, 18, fc="#f3f6fa", ec=fs.RULE, lw=0.6, round_mm=2, zorder=0)
    fs.note(ax, 5, 95.2, "EARTH", fs=8, weight="bold")
    for i, (name, c) in enumerate((("Owner A\ncontrol room", C_A), ("Owner B\ncontrol room", C_B), ("Owner C\ncontrol room", C_C))):
        fs.box(ax, 6 + i * 25, 82, 22, 9.5, name, ec=c, lw=1.0, fs=7.3)
    fs.note(ax, 84, 90.2, "Each owner plans and supervises its own vehicles.", fs=7.4)
    fs.note(ax, 84, 86.4, f"Earth is in view of the base {100 * float(vis['2038']):.1f} to {100 * float(vis['2028']):.1f} % of a year,", fs=7.4)
    fs.note(ax, 84, 83.0, "in windows of days: a conflict referred to Earth waits.", fs=7.4)
    fs.arrow(ax, (72, 80), (72, 70.5), color=fs.INK2, ls=(0, (4, 2)), both=True, lw=0.9)
    fs.note(ax, 74, 75.6, "link to Earth: only while Earth is above the terrain horizon", fs=7.2)
    # Moon
    fs.box(ax, 2, 2, W - 4, 71, fc="#f6f4ef", ec=fs.RULE, lw=0.6, round_mm=2, zorder=0)
    fs.note(ax, 5, 70, "MOON", fs=8, weight="bold")
    fs.note(ax, 18, 70, f"Connecting Ridge base, seen from above (not to scale): {float(k['route_km_unique']):.0f} km of routes, "
            f"{float(a1['road_single_km']):.1f} km of them taken as one lane wide", fs=7.3)
    y = 42.0
    # the landing pad and its closure ring
    ring(ax, 20, y, 13.5, color=C_BAD, lw=0.9)
    ax.add_patch(fs.plt.Circle((20, y), 3.0, fc="white", ec=fs.INK, lw=0.7, zorder=3))
    ax.add_patch(fs.Polygon([[18.6, y - 1.4], [21.4, y - 1.4], [20, y + 1.8]], closed=True, fc=fs.GREY, ec=fs.INK, lw=0.5, zorder=4))
    fs.note(ax, 20, y + 15.4, f"landing pad: closed within {keep:.0f} km", fs=7.2, ha="center", color=C_BAD)
    fs.note(ax, 20, y - 15.6, "around every landing (R5)", fs=7.2, ha="center", color=C_BAD)
    # the road: two lanes, a bay, one lane, a bay, two lanes; a branch to the base
    road_top(ax, 23, 62, y)
    bay(ax, 62, 69, y)
    road_top(ax, 62, 69, y, lanes=1)
    ax.add_patch(fs.Rectangle((69, y - 0.75), 34, 1.5, fc=C_A, ec="none", alpha=0.35, zorder=1))
    road_top(ax, 69, 103, y, lanes=1, color="none")
    ax.plot([69, 103], [y - 0.75, y - 0.75], color="#8d8777", lw=0.5, zorder=2)
    ax.plot([69, 103], [y + 0.75, y + 0.75], color="#8d8777", lw=0.5, zorder=2)
    bay(ax, 103, 110, y)
    road_top(ax, 103, 110, y, lanes=1)
    road_top(ax, 110, 154, y)
    ax.add_patch(fs.Rectangle((128.5, y), 3.0, 14, fc="#bdb7a8", ec="none", zorder=1))
    ax.add_patch(fs.Rectangle((127.5, y - 2.5), 5.0, 5.0, fc="#a39c8a", ec="none", zorder=1))
    fs.note(ax, 86, y - 3.4, "one-lane segment: reserved whole\nfor one crossing (R3)", fs=7.0, ha="center", va="top", color=C_A)
    fs.note(ax, 65.5, y + 5.6, "passing bay", fs=6.8, ha="center")
    fs.note(ax, 109, y - 3.4, "B waits\nin the bay", fs=6.8, ha="center", va="top", color=C_B)
    fs.note(ax, 136, y - 4.6, "junction: a reserved\ntile (R10)", fs=6.8, ha="center", va="top")
    # vehicles of three owners
    rover_top(ax, 84, y, C_A, heading=1)
    rover_top(ax, 106.5, y + 1.9, C_B, heading=-1, s=0.85)
    rover_top(ax, 44, y - 0.75, C_C, heading=1, s=0.8)
    rover_top(ax, 52, y - 0.75, C_A, heading=1, s=0.8)
    rover_top(ax, 146, y + 0.75, C_B, heading=-1, s=0.8)
    fs.note(ax, 47, y - 3.4, "following:\nkeep the gap (R1, R2)", fs=6.8, ha="center", va="top")
    # the base, its mast and the shared table
    fs.mast(ax, 113, 56, h=11)
    fs.box(ax, 117, 56.5, 37, 11, "", ec=fs.INK, lw=0.9)
    fs.note(ax, 135.5, 64.6, "Base computer", fs=7.5, ha="center", weight="bold", color=fs.INK)
    fs.note(ax, 135.5, 60.2, "one shared reservation table:\nsegment, vehicle, time window", fs=7.0, ha="center")
    for q in ((84, y + 1.2), (106.5, y + 3.2), (146, y + 2.0)):
        ax.plot([q[0], 113], [q[1], 67], color=fs.INK2, lw=0.6, ls=(0, (2, 2)), zorder=2)
    fs.note(ax, 96, 58.5, "radio: request, grant", fs=6.8, ha="center", style="italic")
    # crew
    ring(ax, 142, 21, 8.5, color=fs.ORANGE, lw=0.9)
    crew(ax, 142, 21)
    fs.note(ax, 131, 21, f"crew on foot:\nwithin {S.R_CREW_SLOW_M:.0f} m drive at\n{3.6 * S.V_CREW_MS:.0f} km/h and yield (R6)", fs=7.0, ha="right",
            color=fs.INK)
    # on every vehicle
    fs.box(ax, 5, 5, 96, 19.5, "", ec=fs.INK2, lw=0.7, fc="white")
    fs.note(ax, 7, 21.6, "On every vehicle, whoever owns it", fs=7.4, weight="bold", color=fs.INK)
    fs.box(ax, 7, 7, 24, 7.6, "planner\n(any: built, learned)", ec=fs.MUTED, lw=0.7, fs=6.9)
    fs.box(ax, 39, 7, 28, 7.6, "safety program:\nthe same ten rules", ec=fs.INK, lw=1.0, fs=6.9, weight="bold")
    fs.box(ax, 75, 7, 24, 7.6, "drive", ec=fs.MUTED, lw=0.7, fs=6.9)
    fs.arrow(ax, (31, 10.8), (39, 10.8), color=fs.INK2)
    fs.arrow(ax, (67, 10.8), (75, 10.8), color=fs.INK2)
    fs.note(ax, 35, 17.2, "proposes", fs=6.6, ha="center", style="italic")
    fs.note(ax, 71, 17.2, "passes, or slows, holds, stops", fs=6.6, ha="center", style="italic")
    return fs.save(fig, os.path.join(FIG, "fig01_system"))


# ---------------------------------------------------------------------------------------------------------
# Figure 3: the rules as a picture (schematic)
# ---------------------------------------------------------------------------------------------------------
def fig03_rules():
    S = rules()
    d = fs.need(J("E43_fit.json"), "design", "plume_R5", src="E43_fit.json")
    keep, closed_min = float(d["keepout_km"]), 60 * float(d["standdown_h"])
    W, H = fs.TEXT_W_MM, 104.0
    fig, ax = fs.canvas("full", H)
    pw, ph = 51.0, 49.0
    org = [(2 + i * (pw + 1.5), H - 2 - ph - j * (ph + 2)) for j in range(2) for i in range(3)]
    titles = ["(a) Keep distance (R1, R2)", "(b) One-lane segment (R3, R4)", "(c) Junction (R10)",
              "(d) Landing closure (R5)", "(e) Crew on foot (R6)", "(f) Lost contact (R7)"]
    for (x0, y0), t in zip(org, titles):
        fs.box(ax, x0, y0, pw, ph, "", ec=fs.RULE, lw=0.6, fc="#fbfaf7", round_mm=1.5, zorder=0)
        fs.note(ax, x0 + 2, y0 + ph - 3.4, t, fs=7.8, weight="bold", color=fs.INK)

    # (a) keep distance
    x0, y0 = org[0]
    y = y0 + 27
    road_top(ax, x0 + 2, x0 + pw - 2, y)
    rover_top(ax, x0 + 9, y - 0.75, C_A)
    rover_top(ax, x0 + 41, y - 0.75, C_B)
    xa, xb = x0 + 11.8, x0 + 39.2
    xs = xb - 7.0
    ax.plot([xa, xa], [y + 3, y + 7], color=fs.INK2, lw=0.5)
    ax.plot([xb, xb], [y + 3, y + 7], color=fs.INK2, lw=0.5)
    ax.plot([xs, xs], [y + 3, y + 7], color=fs.INK2, lw=0.5)
    fs.arrow(ax, (xa, y + 5), (xs, y + 5), color=fs.INK2, both=True, lw=0.6)
    fs.arrow(ax, (xs, y + 5), (xb, y + 5), color=C_BAD, both=True, lw=0.6)
    fs.note(ax, (xa + xs) / 2, y + 8.6, "response and braking", fs=6.8, ha="center")
    fs.note(ax, (xs + xb) / 2 + 2.5, y + 12.2, f"static margin {S.D0_M:.0f} m", fs=6.8, ha="center", color=C_BAD)
    ax.plot([(xs + xb) / 2, (xs + xb) / 2], [y + 5.6, y + 10.6], color=C_BAD, lw=0.5)
    fs.note(ax, x0 + pw / 2, y0 + 12.5, "The follower keeps the gap from which\nit can stop behind a leader that brakes,\n"
            "and drives no faster than it can see.", fs=6.9, ha="center")

    # (b) one-lane segment
    x0, y0 = org[1]
    y = y0 + 27
    road_top(ax, x0 + 2, x0 + 8, y)
    bay(ax, x0 + 8, x0 + 15, y)
    road_top(ax, x0 + 8, x0 + 15, y, lanes=1)
    ax.add_patch(fs.Rectangle((x0 + 15, y - 0.75), 21, 1.5, fc=C_A, ec="none", alpha=0.35, zorder=1))
    ax.plot([x0 + 15, x0 + 36], [y - 0.75, y - 0.75], color="#8d8777", lw=0.5)
    ax.plot([x0 + 15, x0 + 36], [y + 0.75, y + 0.75], color="#8d8777", lw=0.5)
    bay(ax, x0 + 36, x0 + 43, y)
    road_top(ax, x0 + 36, x0 + 43, y, lanes=1)
    road_top(ax, x0 + 43, x0 + pw - 2, y)
    rover_top(ax, x0 + 24, y, C_A, heading=1, s=0.85)
    rover_top(ax, x0 + 39.5, y + 1.9, C_B, heading=-1, s=0.8)
    fs.note(ax, x0 + 25.5, y + 4.6, "reserved for A", fs=6.8, ha="center", color=C_A)
    fs.note(ax, x0 + 39.5, y + 6.6, "B waits", fs=6.8, ha="center", color=C_B)
    fs.note(ax, x0 + pw / 2, y0 + 12.5, "Enter only with the whole segment reserved\nand a free slot in the bay at its far end.\n"
            "Nobody ever waits inside a segment.", fs=6.9, ha="center")

    # (c) junction
    x0, y0 = org[2]
    cx, cy = x0 + pw / 2, y0 + 28
    ax.add_patch(fs.Rectangle((x0 + 4, cy - 1.5), pw - 8, 3.0, fc="#bdb7a8", ec="none", zorder=1))
    ax.add_patch(fs.Rectangle((cx - 1.5, cy - 11), 3.0, 22, fc="#bdb7a8", ec="none", zorder=1))
    ax.add_patch(fs.Rectangle((cx - 2.6, cy - 2.6), 5.2, 5.2, fc=C_A, ec=C_A, lw=0.8, alpha=0.35, zorder=2))
    rover_top(ax, cx - 1.0, cy, C_A, heading=1, s=0.8)
    rover_top(ax, cx, cy - 7.4, C_C, heading=1, s=0.8, horizontal=False)
    ax.plot([cx - 2.6, cx + 2.6], [cy - 4.0, cy - 4.0], color=fs.INK, lw=0.9, zorder=3)
    fs.note(ax, cx + 4, cy - 7.4, "holds at\nthe line", fs=6.8, color=C_C)
    fs.note(ax, cx + 5, cy + 6, "tile reserved\nfor A", fs=6.8, color=C_A)
    fs.note(ax, x0 + pw / 2, y0 + 9.5, "A junction is reserved as a tile, with\na time buffer; pads and chargers as slots.", fs=6.9, ha="center")

    # (d) landing closure
    x0, y0 = org[3]
    cx, cy = x0 + 19, y0 + 25
    ring(ax, cx, cy, 13, color=C_BAD, lw=0.9)
    ax.add_patch(fs.plt.Circle((cx, cy), 13, fc=C_BAD, ec="none", alpha=0.08, zorder=1))
    ax.add_patch(fs.plt.Circle((cx, cy), 2.6, fc="white", ec=fs.INK, lw=0.7, zorder=3))
    ax.add_patch(fs.Polygon([[cx - 1.3, cy - 1.2], [cx + 1.3, cy - 1.2], [cx, cy + 1.6]], closed=True, fc=fs.GREY, ec=fs.INK, lw=0.5, zorder=4))
    fs.arrow(ax, (cx, cy), (cx + 13, cy), color=C_BAD, lw=0.6, both=True)
    fs.note(ax, cx + 6.5, cy + 1.6, f"{keep:.0f} km", fs=6.8, ha="center", color=C_BAD)
    road_top(ax, cx + 2.6, x0 + pw - 2, cy - 6)
    rover_top(ax, cx + 17.6, cy - 6.75, C_B, heading=-1, s=0.8)
    fs.note(ax, cx + 23.5, cy - 0.6, "holds\noutside", fs=6.8, ha="center", color=C_B)
    fs.note(ax, x0 + 31.5, y0 + 36.5, f"closed for {closed_min:.0f} min\naround a landing", fs=6.9, color=C_BAD)
    fs.note(ax, x0 + pw / 2, y0 + 5.4, "A vehicle inside at the notice drives out.", fs=6.9, ha="center")

    # (e) crew
    x0, y0 = org[4]
    cx, cy = x0 + 21, y0 + 26
    ring(ax, cx, cy, 13, color=fs.ORANGE, lw=0.9)
    ring(ax, cx, cy, 5.2, color=C_BAD, lw=0.9, ls="-")
    crew(ax, cx, cy)
    road_top(ax, x0 + 3, x0 + pw - 2, cy - 8.5)
    rover_top(ax, cx + 8.5, cy - 9.25, C_A, heading=-1, s=0.8)
    fs.note(ax, cx + 10.5, cy + 12.6, f"slow zone, {S.R_CREW_SLOW_M:.0f} m:\n{3.6 * S.V_CREW_MS:.0f} km/h, give way", fs=6.8, color=fs.INK)
    fs.note(ax, cx + 14.2, cy + 1.0, "never closer\nthan stopping\ndistance " + f"+ {S.R_CREW_MARGIN_M:.0f} m", fs=6.6, color=C_BAD)
    fs.note(ax, x0 + pw / 2, y0 + 5.4, "Crew always have the right of way.", fs=6.9, ha="center")

    # (f) lost contact
    x0, y0 = org[5]
    y = y0 + 28
    bay(ax, x0 + 4, x0 + 11, y)
    road_top(ax, x0 + 4, x0 + 11, y, lanes=1)
    ax.add_patch(fs.Rectangle((x0 + 11, y - 0.75), 26, 1.5, fc=fs.GREY, ec="none", alpha=0.45, zorder=1, hatch="////"))
    ax.plot([x0 + 11, x0 + 37], [y - 0.75, y - 0.75], color="#8d8777", lw=0.5)
    ax.plot([x0 + 11, x0 + 37], [y + 0.75, y + 0.75], color="#8d8777", lw=0.5)
    bay(ax, x0 + 37, x0 + 44, y)
    road_top(ax, x0 + 37, x0 + 44, y, lanes=1)
    rover_top(ax, x0 + 26, y, C_A, heading=1, s=0.85)
    rover_top(ax, x0 + 40.5, y + 1.9, C_B, heading=-1, s=0.8)
    ax.plot([x0 + 24.2, x0 + 27.8], [y + 3.2, y + 6.0], color=C_BAD, lw=1.0)
    ax.plot([x0 + 24.2, x0 + 27.8], [y + 6.0, y + 3.2], color=C_BAD, lw=1.0)
    fs.note(ax, x0 + 26, y + 8.0, "A is silent", fs=6.8, ha="center", color=C_BAD)
    fs.note(ax, x0 + pw / 2, y0 + 11.5, "A keeps the reservation it holds and stops\nat the next safe point. Its segment stays\n"
            "blocked, then is marked unconfirmed:\nothers may enter only at caution speed.", fs=6.9, ha="center")
    return fs.save(fig, os.path.join(FIG, "fig03_rules"))


# ---------------------------------------------------------------------------------------------------------
# Figure 4: one head-on encounter resolved (schematic: a message sequence and the time-space diagram)
# ---------------------------------------------------------------------------------------------------------
def fig04_sequence():
    e50 = J("E50_summary.json")
    margin_s = 3600 * float(fs.need(e50, "delay", "1", "margin_layered_margin_h_mean", "mean", src="E50_summary.json"))
    guard = float(fs.need(J("E51_clocks.json"), "constants", "guard_s", src="E51_clocks.json"))
    par = fs.need(J("E54_dtn.json"), "parameters", src="E54_dtn.json")
    W, H = fs.TEXT_W_MM, 100.0
    fig, ax = fs.canvas("full", H)
    lanes = [(16, "Rover A\n(owner A)", C_A), (52, "Base computer\n(shared table)", fs.INK), (88, "Rover B\n(owner B)", C_B)]
    for x, name, c in lanes:
        fs.box(ax, x - 13, H - 12, 26, 10, name, ec=c, lw=1.0, fs=7.4)
        ax.plot([x, x], [22, H - 12], color=c, lw=0.7, ls=(0, (1, 2)), zorder=1)
    xa, xc, xb = 16, 52, 88
    y = H - 19

    def msg(p, q, text, yy, col=fs.INK2, ls="-"):
        fs.arrow(ax, (p, yy), (q, yy), text, color=col, ls=ls, fs=7.1, dy=0.5, text_color=fs.INK)

    msg(xa, xc, "request: segment S, eastbound", y, C_A)
    y -= 8.5
    msg(xc, xa, "grant: window 1", y)
    y -= 8.5
    msg(xb, xc, "request: S, westbound", y, C_B)
    y -= 8.5
    msg(xc, xb, "grant: window 2, after A's", y)
    fs.note(ax, xb + 2.5, y - 5.5, "B waits\nin the bay", fs=6.9, color=C_B)
    y -= 11
    fs.arrow(ax, (xa, y), (xc, y), color=C_A, ls=(0, (3, 1.5)))
    fs.arrow(ax, (xa, y), (xb, y), color=C_A, ls=(0, (3, 1.5)))
    fs.note(ax, (xa + xc) / 2, y + 1.6, "position and intent,", fs=7.1, ha="center", color=fs.INK)
    fs.note(ax, (xc + xb) / 2, y + 1.6, "broadcast while crossing", fs=7.1, ha="center", color=fs.INK)
    fs.note(ax, xa - 2.5, y + 0.2, "A\ncrosses", fs=6.9, color=C_A, ha="right")
    y -= 10
    fs.note(ax, xa - 2.5, y + 0.2, "A is\nout", fs=6.9, color=C_A, ha="right")
    ax.plot([xa - 1.2, xa + 1.2], [y, y], color=C_A, lw=1.2)
    y -= 8
    fs.note(ax, xb + 2.5, y + 0.2, "window 2 opens:\nB crosses", fs=6.9, color=C_B)
    ax.plot([xb - 1.2, xb + 1.2], [y, y], color=C_B, lw=1.2)
    # the two rules for messages that fail
    fs.box(ax, 2, 2, 100, 17.5, "", ec=C_EARTH, lw=0.8, fc="#fff8ea")
    fs.note(ax, 4, 16.2, "If a message is lost", fs=7.2, weight="bold", color=fs.INK)
    fs.note(ax, 30, 16.2, "no grant, no entry: a lost message can only add delay.", fs=7.1)
    fs.note(ax, 4, 11.4, "If A falls silent", fs=7.2, weight="bold", color=fs.INK)
    fs.note(ax, 4, 6.2, f"its segment stays blocked; a vehicle unheard for {float(par['t_hold_s']) / 60:.0f} min turns back to its last link\n"
            "point; the segment is then marked unconfirmed and entered only at caution speed.", fs=7.1)

    # time-space diagram
    x0, x1, yt, yb = 113.0, 145.0, H - 14, 17.0
    fs.note(ax, (x0 + x1) / 2, H - 4.2, "The same encounter in the table", fs=7.6, ha="center", weight="bold", color=fs.INK)
    fs.note(ax, (x0 + x1) / 2, H - 8.4, "position along segment S", fs=7.0, ha="center")
    ax.plot([x0, x1], [yt, yt], color=fs.INK2, lw=0.7)
    ax.plot([x0, x0], [yt, yb], color=fs.INK2, lw=0.7)
    fs.arrow(ax, (x0 - 4.5, yt - 4), (x0 - 4.5, yb + 4), color=fs.INK2, lw=0.6)
    ax.text(x0 - 7.2, (yt + yb) / 2, "time", rotation=90, fontsize=7.0, ha="center", va="center", color=fs.INK2)
    fs.note(ax, x0, yt + 1.6, "west bay", fs=6.6, ha="center")
    fs.note(ax, x1, yt + 1.6, "east bay", fs=6.6, ha="center")
    m = 3.4                                   # height of a margin strip in the drawing (not to scale)
    wa0, wa1 = yt - 4, yt - 32                # window 1 (A)
    wb0, wb1 = wa1 - 2.0, wa1 - 2.0 - 28      # window 2 (B)
    for (t0, t1, c, name) in ((wa0, wa1, C_A, "window 1: A"), (wb0, wb1, C_B, "window 2: B")):
        ax.add_patch(fs.Rectangle((x0, t1), x1 - x0, t0 - t1, fc=c, ec=c, lw=0.8, alpha=0.16, zorder=1))
        ax.add_patch(fs.Rectangle((x0, t1), x1 - x0, t0 - t1, fc="none", ec=c, lw=0.8, zorder=2))
        for s0 in (t0 - m, t1):
            ax.add_patch(fs.Rectangle((x0, s0), x1 - x0, m, fc="none", ec=c, lw=0.0, hatch="////", alpha=0.6, zorder=2))
        fs.note(ax, x1 - 1.2, t0 - m - 2.4 if c == C_A else t1 + m + 2.4, name, fs=6.9, ha="right", color=c)
    ax.plot([x0, x1], [wa0 - m, wa1 + m], color=C_A, lw=1.3, zorder=3)
    ax.plot([x1, x1], [wa1 + m, wb0 - m], color=C_B, lw=1.3, zorder=3, ls=(0, (1, 1)))
    ax.plot([x1, x0], [wb0 - m, wb1 + m], color=C_B, lw=1.3, zorder=3)
    fs.note(ax, x1 + 1.2, (wa1 + wb0) / 2, "B waits\nin the bay", fs=6.6, color=C_B)
    ax.plot([x0 - 1.2, x0], [wa1, wa1], color=fs.INK, lw=0.6)
    ax.plot([x0 - 1.2, x0], [wb0, wb0], color=fs.INK, lw=0.6)
    fs.note(ax, 105, 12.6, f"Hatched: each window is widened by the vehicle's own\nposition bound over its speed ({margin_s:.0f} s at each end here).", fs=6.7,
            color=fs.INK)
    fs.note(ax, 105, 5.0, f"Between the two windows: a guard of {guard:.1f} s at each\nend, for clocks that differ.", fs=6.7, color=fs.INK)
    return fs.save(fig, os.path.join(FIG, "fig04_sequence"))


# ---------------------------------------------------------------------------------------------------------
# Figure 2: the roads on the terrain, the one-lane places, and where conflicts arise
# ---------------------------------------------------------------------------------------------------------
def fig02_roads():
    from PIL import Image
    from lunarsim.atc import roads as RD
    tdir = os.path.join(ROOT, "data", "terrain", "connecting_ridge")
    meta = fs.load_json(os.path.join(tdir, "meta.json"))
    px = float(fs.need(meta, "layers", "hillshade_20m", "px_m", src="meta.json"))
    size = fs.need(meta, "size_m", src="meta.json")
    path = os.path.join(ROOT, "data", "comms", "connecting_ridge", "earth_link-v1-samples.json.gz")
    if not os.path.exists(path):
        raise SystemExit(f"figure input missing: {path}")
    with gzip.open(path, "rt", encoding="utf-8") as f:
        Sdoc = json.load(f)
    samples, legs = fs.need(Sdoc, "samples", src=path), fs.need(Sdoc, "legs", src=path)
    ids = {s.get("id"): i for i, s in enumerate(samples) if s.get("id")}
    for kname in SITE_WORDS:
        if kname not in ids:
            raise SystemExit(f"{path}: no sample named {kname}")
    xy = np.array([s["xy_m"] for s in samples], float)
    bx, by = xy[ids["BASE"]]
    a1 = cell43("atc x1")
    from experiments.phase5 import run_phase5 as RP     # the default single-lane share of the experiment's design
    share = float(RP.SINGLE_SHARE)
    single = RD.single_lane_set(share)
    resid, _br, _legs = RD.build_segments(single, 1.0)
    tr = J("B117h_conflict_trace.json")
    cellm = fs.need(tr, "cells", "moon 2028", src="B117h_conflict_trace.json")
    top_key, top_n = cellm["segments_top5"][0]
    top_share = top_n / (float(cellm["conflicts_per_year"]) * len(tr["seeds"]))
    busiest = resid == int(top_key)
    if not busiest.any():
        raise SystemExit("B117h_conflict_trace.json: the busiest segment is not a segment of the default road layer")
    keep_m = 1000.0 * float(fs.need(J("E43_fit.json"), "design", "plume_R5", "keepout_km", src="E43_fit.json"))
    on_route = sorted({i for name, idx in legs.items() for i in idx})
    lines = [xy[idx] for idx in legs.values()]
    pts = xy[on_route]
    hill = np.asarray(Image.open(os.path.join(tdir, fs.need(meta, "layers", "hillshade_20m", "file", src="meta.json"))))
    pad = 500.0
    x0, x1 = pts[:, 0].min() - pad, pts[:, 0].max() + pad
    y0, y1 = pts[:, 1].min() - pad - 500.0, pts[:, 1].max() + pad
    c0, c1 = int(x0 / px), int(np.ceil(x1 / px))
    r0, r1 = int((size[1] - y1) / px), int(np.ceil((size[1] - y0) / px))
    crop = hill[r0:r1, c0:c1]
    ext = [(c0 * px - bx) / 1000, (c1 * px - bx) / 1000, (size[1] - r1 * px - by) / 1000, (size[1] - r0 * px - by) / 1000]

    fig = fs.plt.figure(figsize=(fs.TEXT_W_MM * fs.MM, 92 * fs.MM), layout="constrained")
    gs = fig.add_gridspec(2, 2, width_ratios=[1.22, 1.0], height_ratios=[0.82, 1.0])
    ax = fig.add_subplot(gs[:, 0])
    ax.imshow(crop, cmap="gray", extent=ext, vmin=0, vmax=255, alpha=0.55, interpolation="bilinear", zorder=0)
    for ln in lines:
        q = (ln - [bx, by]) / 1000
        ax.plot(q[:, 0], q[:, 1], color="white", lw=1.7, zorder=1, solid_capstyle="round")
        ax.plot(q[:, 0], q[:, 1], color=fs.INK2, lw=0.45, zorder=2, solid_capstyle="round")
    q = (xy - [bx, by]) / 1000
    ax.scatter(q[single & ~busiest, 0], q[single & ~busiest, 1], s=6.5, color=fs.ORANGE, lw=0, zorder=3)
    ax.scatter(q[busiest, 0], q[busiest, 1], s=22, color=C_BAD, lw=0.4, edgecolors="white", zorder=4)
    for kname in ("PAD_A@1", "PAD_B@1"):
        cx, cy = q[ids[kname]]
        ax.add_patch(fs.plt.Circle((cx, cy), keep_m / 1000, fc="none", ec=fs.INK, lw=0.7, ls=(0, (3, 2)), zorder=3))
    order = ["BASE", "DEPOT", "CONSTR", "POWER", "PAD_A@1", "PAD_B@1", "ISRU", "SCI_1", "PSR"]
    for n_, kname in enumerate(order, 1):
        cx, cy = q[ids[kname]]
        ax.plot([cx], [cy], "s" if kname.startswith("PAD") else "o", ms=7.4, mfc="white", mec=fs.INK, mew=0.8, zorder=5)
        ax.text(cx, cy, str(n_), fontsize=6.3, fontweight="bold", ha="center", va="center_baseline", color=fs.INK, zorder=6)
    key = [f"{n_}  {SITE_WORDS[kname]}" for n_, kname in enumerate(order, 1)]
    axk = fig.add_subplot(gs[0, 1])
    axk.axis("off")
    axk.text(0.0, 1.0, "\n".join(key[:5]), fontsize=7.4, va="top", ha="left", linespacing=1.2, transform=axk.transAxes)
    axk.text(0.47, 1.0, "\n".join(key[5:]), fontsize=7.4, va="top", ha="left", linespacing=1.2, transform=axk.transAxes)
    for j, (c_, sz, word) in enumerate(((C_BAD, 5.0, f"the segment with {100 * top_share:.0f} % of the conflicts\nreferred to Earth"),
                                         (fs.ORANGE, 3.4, "other road taken as one lane wide"),
                                         (None, 0, f"{keep_m / 1000:.0f} km closure around a pad at a landing"))):
        yy = 0.36 - 0.12 * j - (0.05 if j else 0)
        if c_:
            axk.plot([0.03], [yy], "o", color=c_, ms=sz, mew=0, transform=axk.transAxes, clip_on=False)
        else:
            axk.plot([0.0, 0.06], [yy, yy], color=fs.INK, lw=0.7, ls=(0, (3, 2)), transform=axk.transAxes, clip_on=False)
        axk.text(0.10, yy, word, fontsize=7.3, va="center", ha="left", transform=axk.transAxes, linespacing=1.1)
    axk.set_xlim(0, 1)
    axk.set_ylim(0, 1)
    ax.set_xlabel("km east of the base (grid)")
    ax.set_ylabel("km north of the base (grid)")
    ax.set_aspect("equal")
    ax.set_xlim(ext[0], ext[1])
    ax.set_ylim(ext[2], ext[3])
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(True)
    fs.panel_label(ax, "a", text=f"Routes; {float(a1['road_single_km']):.1f} km taken as one lane")

    # how much of the road is one lane wide, by the slope limit used to measure the corridor
    k = J("ATC_roads_corridor.json")
    bsl = fs.need(k, "by_slope_limit_deg", src="ATC_roads_corridor.json")
    lims = sorted(bsl, key=lambda s: -float(s))
    km = [float(bsl[s]["single_lane_km_unique"]) for s in lims]
    axb = fig.add_subplot(gs[1, 1])
    cols = [fs.ORANGE if abs(float(bsl[s]["single_lane_share"]) - share) < 0.005 else fs.GREY for s in lims]
    fs.bar_interval(axb, [f"{float(s):.0f}°" for s in lims], km, colors=cols, annotate=[f"{v:.1f}" for v in km])
    axb.set_ylabel("road narrower than two vehicles (km)")
    axb.set_xlabel("slope limit used to measure\nthe drivable corridor")
    axb.set_ylim(0, max(km) * 1.16)
    axb.text(0.03, 0.97, f"of {float(k['route_km_unique']):.0f} km of routes;\nthe vehicles climb 20°;\norange: the default\nassumed here",
             transform=axb.transAxes, fontsize=7.2, va="top", ha="left", color=fs.INK2, linespacing=1.15)
    fs.panel_label(axb, "b", text="One-lane road by slope limit")
    return fs.save(fig, os.path.join(FIG, "fig02_roads"))


# ---------------------------------------------------------------------------------------------------------
# Figure 5: encounters: violations and the bound per type, with the rerun on fresh seeds
# ---------------------------------------------------------------------------------------------------------
def fig05_encounters():
    e44 = J("E44_bounds.json")
    T = {int(k): v for k, v in fs.need(e44, "types", src="E44_bounds.json").items()}
    fr = J("E44_fresh_seeds.json")
    fig, ax = fs.figure("full", 84)
    n = len(TYPES)
    for i, k in enumerate(sorted(TYPES)):
        t = T[k]
        yy = n - 1 - i
        b = fs.finite(float(t["bonferroni_bound"]), src=f"E44_bounds.json type {k}")
        bad = int(t["violations"]) > 0
        ax.plot([b], [yy + 0.14], "o", color=C_BAD if bad else fs.BLUE, mfc=C_BAD if bad else "white", ms=5.0, mew=1.0, zorder=3)
        txt = f"{int(t['n_driven']):,} driven"
        if int(round(float(t["n_eff"]))) != int(t["n_driven"]):
            txt += f" (effective {float(t['n_eff']):,.0f})"
        ax.text(1.02, yy, txt, transform=ax.get_yaxis_transform(), fontsize=7.0, va="center", ha="left", color=fs.INK2)
        if bad:
            ax.annotate(f"{int(t['violations'])} violations, {int(t['violations_by_kind']['viol_contact'])} contacts",
                        (b, yy + 0.14), xytext=(-7, 0), textcoords="offset points", fontsize=7.2, va="center", ha="right", color=C_BAD)
        if str(k) in fr["types"]:
            f_ = fr["types"][str(k)]["fresh_seeds"]
            fb = float(f_["bonferroni_bound"])
            fbad = int(f_["violations"]) > 0
            if fbad:                       # the limit the report quotes: on the weighted share at the effective n
                fb = float(fs.need(fr, "request_rule_fresh_6", "rules_as_written", "bonferroni_bound_weighted", src="E44_fresh_seeds.json"))
            ax.plot([fb], [yy - 0.2], "s", color=C_BAD if fbad else fs.GREEN, mfc=C_BAD if fbad else "white", ms=4.6, mew=1.0, zorder=3)
            if fbad:
                ax.annotate(f"{int(f_['violations'])} violation on fresh seeds", (fb, yy - 0.2), xytext=(7, 0), textcoords="offset points",
                            fontsize=7.2, va="center", ha="left", color=C_BAD)
    ax.set_yticks([n - 1 - i for i in range(n)], [TYPES[k] for k in sorted(TYPES)])
    ax.tick_params(axis="y", length=0)
    ax.set_ylim(-0.7, n - 0.3)
    ax.set_xscale("log")
    ax.set_xlim(4e-5, 2.2e-2)
    ax.grid(axis="x", which="major", color=fs.RULE, lw=0.4)
    for yy in range(n - 1):
        ax.axhline(yy + 0.5, color=fs.RULE, lw=0.3, zorder=0)
    ax.set_xlabel("95 % upper bound on the probability of a hard violation per encounter (Bonferroni over twelve types)")
    hx = [("o", fs.BLUE, "white", "main run, no violation"), ("o", C_BAD, C_BAD, "main run, violations"),
          ("s", fs.GREEN, "white", "fresh seeds, no violation"), ("s", C_BAD, C_BAD, "fresh seeds, violation")]
    handles = [fs.plt.Line2D([], [], marker=m_, color=c_, mfc=f_, ls="none", ms=4.8, mew=1.0) for m_, c_, f_, _ in hx]
    ax.legend(handles, [h[3] for h in hx], loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=4, fontsize=7.2,
              handletextpad=0.3, columnspacing=1.2, borderaxespad=0.2)
    return fs.save(fig, os.path.join(FIG, "fig05_encounters"))


# ---------------------------------------------------------------------------------------------------------
# Figure 6: where a rule was broken or stuck
# ---------------------------------------------------------------------------------------------------------
def ring_shares(body):
    import pandas as pd
    files = sorted(glob.glob(os.path.join(RES, f"{body}_parts", "T05_b*.csv.gz")))
    if not files:
        raise SystemExit(f"figure input missing: results/{body}_parts/T05_b*.csv.gz")
    df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    df = df[df["drivable"] == 1].copy()
    df["keep_free"] = df["params"].map(lambda x: bool(json.loads(x)["keep_free"]))
    df = df[df["n_random"] == 0]
    df["dl"] = df["deadlock"].fillna(0) > 0
    out = {}
    for keep in (False, True):
        g = df[df["keep_free"] == keep]
        if len(g) == 0:
            raise SystemExit(f"results/{body}_parts: no ring encounter with keep_free = {keep}")
        out[keep] = (int(g["dl"].sum()), len(g))
    return out


def fig06_failures():
    bins = CSV("E44_bins.csv")
    b9 = bins[bins["type"] == 9]
    fig, (a, b, c) = fs.figure("full", 60, 1, 3, gridspec_kw={"width_ratios": [1.0, 1.15, 1.25]})
    kinds = [("slip", "late from\na slip"), ("drift", "off route\nfrom drift"), ("dead", "stopped\ndead")]
    vals, ann = [], []
    for kname, _w in kinds:
        row = fs.one_row(b9, "E44_bins.csv", bin=f"kind={kname}")
        vals.append(100.0 * float(row["violation"]) / float(row["n_driven"]))
        ann.append(f"{int(row['violation'])} of\n{int(row['n_driven']):,}")
    fs.bar_interval(a, [w for _k, w in kinds], vals, colors=[fs.GREY, fs.GREY, C_BAD], annotate=ann)
    a.set_ylabel("encounters with a hard violation (%)")
    a.set_ylim(0, max(vals) * 1.35 + 0.1)
    fs.panel_label(a, "a", text="Nonconforming leader")

    moon, mars = ring_shares("E44"), ring_shares("E47")
    labels = ["rule as\nwritten", "keep one\nslot free"]
    for j, (body, dd, col, hatch) in enumerate((("Moon", moon, C_MOON, ""), ("Mars", mars, C_MARS, "////"))):
        for i, keep in enumerate((False, True)):
            k_, n_ = dd[keep]
            v = 100.0 * k_ / n_
            x = i + (j - 0.5) * 0.36
            b.bar(x, v, 0.33, color=col, hatch=hatch, edgecolor="white", lw=0.3, label=body if i == 0 else None)
            b.annotate(f"{k_} of\n{n_:,}", (x, v), xytext=(0, 2), textcoords="offset points", ha="center", va="bottom",
                       fontsize=6.8, color=fs.INK2)
    b.set_xticks([0, 1], labels)
    b.tick_params(axis="x", length=0)
    b.set_ylabel("ring encounters that deadlock (%)")
    b.set_ylim(0, 100.0 * max(moon[True][0] / moon[True][1], mars[True][0] / mars[True][1]) * 1.3)
    b.legend(loc="upper left", fontsize=7.2, handlelength=1.4)
    fs.panel_label(b, "b", text="Ring of one-lane segments")

    e44, fr = J("E44_bounds.json"), J("E44_fresh_seeds.json")
    t6 = fs.need(e44, "types", "6", src="E44_bounds.json")
    rq = fs.need(fr, "request_rule_fresh_6", src="E44_fresh_seeds.json")
    rows = [("main run", int(t6["violations"]), int(t6["outcomes"]["deadlock"])),
            ("fresh\nseeds", int(rq["rules_as_written"]["violations"]), int(rq["rules_as_written"]["outcomes"]["deadlock"])),
            ("fresh seeds,\nrequest rule", int(rq["request_rule_variant"]["violations"]), int(rq["request_rule_variant"]["outcomes"]["deadlock"]))]
    for i, (_w, v, d) in enumerate(rows):
        c.bar(i - 0.18, v, 0.33, color=C_BAD, lw=0, label="vehicle inside the closed zone" if i == 0 else None)
        c.bar(i + 0.18, d, 0.33, color=fs.GREY, hatch="....", edgecolor="white", lw=0.3, label="deadlock" if i == 0 else None)
        c.annotate(str(v), (i - 0.18, v), xytext=(0, 2), textcoords="offset points", ha="center", va="bottom", fontsize=7.2, color=fs.INK2)
        c.annotate(str(d), (i + 0.18, d), xytext=(0, 2), textcoords="offset points", ha="center", va="bottom", fontsize=7.2, color=fs.INK2)
    c.set_xticks(range(len(rows)), [r_[0] for r_ in rows])
    c.tick_params(axis="x", length=0)
    c.set_ylabel(f"encounters of {int(t6['n']):,}")
    c.set_ylim(0, max(max(r_[1], r_[2]) for r_ in rows) * 1.45)
    c.legend(loc="upper right", fontsize=7.0, handlelength=1.3)
    fs.panel_label(c, "c", text="Landing closure")
    return fs.save(fig, os.path.join(FIG, "fig06_failures"))


# ---------------------------------------------------------------------------------------------------------
# Figure 7: following uphill
# ---------------------------------------------------------------------------------------------------------
def fig07_uphill():
    up = J("E45_uphill.json")
    cells, th = fs.need(up, "cells", src="E45_uphill.json"), fs.need(up, "threshold", src="E45_uphill.json")
    d0 = float(up["d0_m"])
    fig, axes = fs.figure("full", 70, 1, 2, sharey=True, gridspec_kw={"wspace": 0.05})
    for ax, planet, word in zip(axes, ("moon", "mars"), ("Moon", "Mars gravity")):
        ax.axhspan(0, d0, color=C_BAD, alpha=0.08, lw=0, zorder=0)
        ax.axhline(d0, color=C_BAD, lw=0.8, ls=(0, (4, 2)), zorder=1)
        for geom, col, ls, gword in (("following", fs.INK, "-", "following"), ("one_lane", fs.ORANGE, "--", "one-lane convoy")):
            sw = np.array(fs.need(th, f"{planet}:{geom}", "sweep", src="E45_uphill.json"), float)
            ax.plot(sw[:, 0], sw[:, 1], color=col, ls=ls, lw=1.1, zorder=2)
            pts = sorted((c["slope_deg"], c["min_gap_m"]) for c in cells if c["planet"] == planet and c["geom"] == geom
                         and c["rule"] == "slope_term" and abs(c["delay_s"] - 1.0) < 1e-9)
            if not pts:
                raise SystemExit(f"E45_uphill.json: no slope-term cell with the lag for {planet} {geom}")
            ax.plot([p_[0] for p_ in pts], [p_[1] for p_ in pts], "o" if geom == "following" else "s", color=col,
                    mfc="white", ms=4.6, mew=1.0, ls="none", zorder=3)
        theory = float(th[f"{planet}:following"]["theory_b_lead_exceeds_b_max_deg"])
        ax.axvline(theory, color=fs.MUTED, lw=0.6, ls=(0, (1, 1.5)), zorder=1)
        ax.text(theory + 0.25, 9.35, "leader's braking\nexceeds the rule's\nassumption", fontsize=6.9, va="top", ha="left", color=fs.INK2,
                linespacing=1.1)
        ax.set_xlim(0, 17.6)
        ax.set_ylim(0, 9.6)
        ax.set_xlabel("uphill grade (degrees)")
        ax.set_title(word, fontsize=8.5, pad=3)
        ax.text(0.3, d0 - 0.25, f"inside the {d0:.0f} m static margin", fontsize=7.0, va="top", ha="left", color=C_BAD)
    axes[0].set_ylabel("smallest gap behind a braking leader (m)")
    hx = [fs.plt.Line2D([], [], color=fs.INK, ls="-", lw=1.1), fs.plt.Line2D([], [], color=fs.ORANGE, ls="--", lw=1.1),
          fs.plt.Line2D([], [], color=fs.INK, marker="o", mfc="white", ls="none", ms=4.6, mew=1.0),
          fs.plt.Line2D([], [], color=fs.ORANGE, marker="s", mfc="white", ls="none", ms=4.6, mew=1.0)]
    fig.legend(hx, ["gap rule as it was: following", "as it was: one-lane convoy", "with the slope term: following",
                    "with the slope term: one-lane convoy"], loc="outside lower center", ncol=2, fontsize=7.3, handlelength=2.0,
               columnspacing=2.0)
    return fs.save(fig, os.path.join(FIG, "fig07_uphill"))


# ---------------------------------------------------------------------------------------------------------
# Figure 8: what the rules cost, by fleet size
# ---------------------------------------------------------------------------------------------------------
def fig08_cost():
    mult = [1, 2, 4, 8]
    margin = float(fs.need(J("E43_fit.json"), "H8", "1", "margin", src="E43_fit.json"))
    fig, (a, b) = fs.figure("full", 64, 1, 2, gridspec_kw={"width_ratios": [1.15, 1.0]})
    series = [("none x{m}", 2028, "no road rules", C_NONE, "o", "-"), ("atc x{m}", 2028, "rules, shared table on the Moon", C_SHARED, "s", "--"),
              ("uncoordinated x{m}", 2028, "rules, conflicts settled from Earth (2028)", C_EARTH, "D", "-."),
              ("uncoordinated x{m}", 2038, "the same, start year 2038", fs.RED, "^", ":")]
    for label, year, word, col, mk, ls in series:
        yv = [float(cell43(label.format(m=m), year)["delay_mean_h"]) for m in mult]
        a.plot(range(len(mult)), yv, color=col, marker=mk, ls=ls, ms=4.2, mew=0, label=word)
    a.set_yscale("log")
    a.set_ylim(2.5, 400)
    a.set_yticks([3, 5, 10, 20, 50, 100], ["3", "5", "10", "20", "50", "100"])
    a.set_xticks(range(len(mult)), [f"×{m}" for m in mult])
    a.set_xlabel("fleet and demand, as a multiple of today's plan")
    a.set_ylabel("mean delay per delivery (h, logarithmic)")
    a.legend(loc="upper left", fontsize=7.0, handlelength=2.4, labelspacing=0.25)
    fs.panel_label(a, "a", text="Delay per delivery")

    rows = [pair43(f"H8: atc - none, x{m}") for m in mult]
    share = [100 * float(r["share_of_b"]) for r in rows]
    lo = [100 * float(r["ratio_lo"]) for r in rows]
    hi = [100 * float(r["ratio_hi"]) for r in rows]
    b.axhline(100 * margin, color=fs.INK2, lw=0.7, ls=(0, (1, 1.5)), zorder=1)
    b.text(-0.5, 100 * margin + 1.2, f"registered margin: {100 * margin:.0f} %", fontsize=7.2, color=fs.INK2, va="bottom", ha="left")
    fs.zero_line(b, orient="h")
    fs.dot_interval(b, [f"×{m}\nn = {int(r['n'])}" for m, r in zip(mult, rows)], share, lo, hi, colors=[C_SHARED] * 4,
                    markers=["s"] * 4, orient="v", fill=[not (l_ <= 0 <= h_) for l_, h_ in zip(lo, hi)])
    for i, v in enumerate(share):
        b.annotate(f"{fs.signed(v, 1)} %", (i, v), xytext=(7, -1 if i else -5), textcoords="offset points", fontsize=7.3, va="center",
                   ha="left", color=fs.INK2)
    b.set_ylabel("delay added by the rules (% of no rules)")
    b.set_ylim(min(lo) - 3, max(hi) * 1.15)
    fs.panel_label(b, "b", text="Cost of the rules, shared table")
    return fs.save(fig, os.path.join(FIG, "fig08_cost"))


# ---------------------------------------------------------------------------------------------------------
# Figure 9: conflicts settled from Earth, on the Moon and on Mars
# ---------------------------------------------------------------------------------------------------------
def fig09_earth():
    f47 = J("E47_fit.json")
    rc = fs.need(f47, "road_coordination", "delay_mean_h", src="E47_fit.json")
    rows = [("moon_2028", "Moon, start year 2028", C_MOON, "o", ("uncoordinated x1", 2028)),
            ("moon_2038", "Moon, start year 2038", C_MOON, "o", ("uncoordinated x1", 2038)),
            ("mars_rtt6_norelay", "Mars, 6 min round trip", C_MARS, "D", None),
            ("mars_rtt20_norelay", "Mars, 20 min", C_MARS, "D", None),
            ("mars_rtt44_norelay", "Mars, 44 min", C_MARS, "D", None),
            ("mars_rtt6_relay", "Mars, 6 min, with a relay", fs.ORANGE, "^", None),
            ("mars_rtt20_relay", "Mars, 20 min, with a relay", fs.ORANGE, "^", None),
            ("mars_rtt44_relay", "Mars, 44 min, with a relay", fs.ORANGE, "^", None)]
    lab, mean, lo, hi, col, mk, wait = [], [], [], [], [], [], []
    for key, word, c_, m_, cellkey in rows:
        d = fs.need(rc, key, "uncoordinated_minus_atc", src="E47_fit.json")
        lab.append(word), mean.append(float(d["mean"])), lo.append(float(d["ci"][0])), hi.append(float(d["ci"][1]))
        col.append(c_), mk.append(m_)
        if cellkey:
            cl = cell43(*cellkey)
            wait.append(float(cl["road_hand_wait_h"]) / float(cl["road_hand_conflicts"]))
        else:
            wait.append(float(rc[key]["hand_wait_h_mean"]) / float(rc[key]["hand_conflicts_mean"]))
    fig, (a, b) = fs.figure("full", 62, 1, 2, sharey=True, gridspec_kw={"width_ratios": [1.25, 1.0], "wspace": 0.05})
    fs.dot_interval(a, lab, mean, lo, hi, colors=col, markers=mk, annotate=[f"{v:.1f} h" for v in mean])
    a.set_xlim(0, max(hi) * 1.2)
    a.set_xlabel("delay per delivery added by settling\nconflicts from Earth (h, against the shared table)")
    a.axhline(len(rows) - 2.5, color=fs.RULE, lw=0.5)
    fs.panel_label(a, "a", text="What referral to Earth costs")
    n = len(rows)
    for i in range(n):
        yy = n - 1 - i
        b.barh(yy, wait[i], 0.55, color=col[i], lw=0)
        b.annotate(f"{wait[i]:.1f} h", (wait[i], yy), xytext=(3, 0), textcoords="offset points", fontsize=7.3, va="center", color=fs.INK2)
    b.set_xlim(0, max(wait) * 1.22)
    b.set_xlabel("hours a referred conflict waits for\nEarth's decision (mean)")
    b.axhline(len(rows) - 2.5, color=fs.RULE, lw=0.5)
    fs.panel_label(b, "b", text="How long a conflict waits")
    return fs.save(fig, os.path.join(FIG, "fig09_earth"))


# ---------------------------------------------------------------------------------------------------------
# Figure 10: position error against the separation margin, and what a margin costs
# ---------------------------------------------------------------------------------------------------------
def fig10_position():
    e50 = J("E50_summary.json")
    bud = float(fs.need(e50, "design", "budget_m", src="E50_summary.json"))
    sets = [("dr", "dead reckoning\nalone"), ("dr+ranging", "+ ranging"), ("dr+ranging+fixes", "+ terrain fixes\n(2028)"),
            ("lans@2030", "+ navigation\nservice (2030)")]
    fig = fs.plt.figure(figsize=(fs.TEXT_W_MM * fs.MM, 96 * fs.MM), layout="constrained")
    gs = fig.add_gridspec(2, 2, width_ratios=[1.2, 1.0], height_ratios=[1.0, 1.0])
    a = fig.add_subplot(gs[:, 0])
    a.axhline(bud, color=C_BAD, lw=0.8, ls=(0, (4, 2)), zorder=1)
    a.text(3.45, bud * 0.93, f"margin {bud:.0f} m", fontsize=7.2, color=C_BAD, ha="right", va="top")
    for mult, filled, off in (("1", True, -0.09), ("4", False, 0.09)):
        er = fs.need(e50, "errors", mult, src="E50_summary.json")
        for region, mk, col, d_ in (("near", "o", fs.BLUE, -0.09), ("away", "s", fs.ORANGE, 0.09)):
            for i, (key, _w) in enumerate(sets):
                st = fs.need(er, key, region, "p95_m", src="E50_summary.json")
                x = i + off + d_
                a.plot([x, x], [st["ci"][0], st["ci"][1]], color=col, lw=fs.LW_INT, zorder=2)
                a.plot([x], [st["mean"]], mk, color=col, mfc=col if filled else "white", ms=4.6, mew=0.9, zorder=3)
    a.set_yscale("log")
    a.set_ylim(1.5, 1500)
    a.set_yticks([2, 5, 10, 20, 50, 100, 200, 500, 1000], ["2", "5", "10", "20", "50", "100", "200", "500", "1,000"])
    a.set_xticks(range(len(sets)), [w for _k, w in sets])
    a.tick_params(axis="x", length=0, labelsize=7.4)
    a.set_xlim(-0.5, len(sets) - 0.5)
    a.set_ylabel("95th percentile of position error while driving (m)")
    hx = [fs.plt.Line2D([], [], marker="o", color=fs.BLUE, mfc=fs.BLUE, ls="none", ms=4.6), fs.plt.Line2D([], [], marker="s", color=fs.ORANGE, mfc=fs.ORANGE, ls="none", ms=4.6),
          fs.plt.Line2D([], [], marker="o", color=fs.INK2, mfc=fs.INK2, ls="none", ms=4.6), fs.plt.Line2D([], [], marker="o", color=fs.INK2, mfc="white", ls="none", ms=4.6)]
    a.legend(hx, ["two or more beacons in sight", "elsewhere", "today's fleet", "four times the fleet"], loc="upper right", fontsize=7.1,
             handletextpad=0.3, labelspacing=0.25)
    fs.panel_label(a, "a", text="Error by positioning layer")

    nb = fs.need(J("E50_near_base.json"), "multiples", "1", src="E50_near_base.json")
    words_ = {"a": "two or more\nbeacons in sight", "b": "one or more\nbeacons", "c": "within 1 km\nof the mast",
              "e": "within radio range\n(as registered)"}
    b = fig.add_subplot(gs[0, 1])
    b.axhline(bud, color=C_BAD, lw=0.8, ls=(0, (4, 2)), zorder=1)
    for rd, word in words_.items():
        shr = 100 * float(fs.need(nb, "share_of_driving", rd, "mean", src="E50_near_base.json"))
        st = fs.need(nb, "sets", "dr+ranging", rd, src="E50_near_base.json")
        v, ci_ = float(st["in_p95_m_mean"]), st["in_p95_m_ci95_seeds"]
        inside = int(st["seeds_inside_budget"]) == int(st["seeds_with_steps"])
        b.plot([shr, shr], [ci_[0], ci_[1]], color=fs.BLUE if inside else fs.INK, lw=fs.LW_INT)
        b.plot([shr], [v], "o", color=fs.BLUE if inside else fs.INK, mfc=fs.BLUE if inside else "white", ms=4.8, mew=1.0, zorder=3)
        left = rd == "e"
        b.annotate(word, (shr, v), xytext=(-6 if left else 6, -7 if rd == "a" else 0), textcoords="offset points", fontsize=6.9,
                   va="center", ha="right" if left else "left", color=fs.INK2, linespacing=1.05)
    b.set_yscale("log")
    b.set_ylim(2.2, 90)
    b.set_yticks([3, 5, 10, 20, 50], ["3", "5", "10", "20", "50"])
    b.yaxis.set_minor_formatter(fs.matplotlib.ticker.NullFormatter())
    b.set_xlim(0, 104)
    b.set_xlabel("share of the driving covered (%)")
    b.set_ylabel("error with ranging (m)")
    fs.panel_label(b, "b", text="Readings of \u201cnear the base\u201d")

    c = fig.add_subplot(gs[1, 1])
    dl = fs.need(e50, "delay", src="E50_summary.json")
    bd = fs.need(J("E50b_summary.json"), "metrics", "delay_mean_h", src="E50b_summary.json")
    rows = [("layered margin, ×1", dl["1"]["margin_layered_minus_perfect"], fs.BLUE, "o"),
            ("layered margin, ×4", dl["4"]["margin_layered_minus_perfect"], fs.BLUE, "o"),
            ("dead-reckoning margin, ×1", dl["1"]["margin_dr_minus_perfect"], fs.GREY, "s"),
            ("dead-reckoning margin, ×4", dl["4"]["margin_dr_minus_perfect"], fs.GREY, "s"),
            ("stops for terrain fixes, ×1", {"mean": bd["diff_mean"], "ci": bd["diff_ci95_bootstrap"]}, C_BAD, "D")]
    mean = [float(r_[1]["mean"]) for r_ in rows]
    lo = [float(r_[1]["ci"][0]) for r_ in rows]
    hi = [float(r_[1]["ci"][1]) for r_ in rows]
    fs.zero_line(c)
    fs.dot_interval(c, [r_[0] for r_ in rows], mean, lo, hi, colors=[r_[2] for r_ in rows], markers=[r_[3] for r_ in rows],
                    fill=[not (l_ <= 0 <= h_) for l_, h_ in zip(lo, hi)])
    for i, (m_, h_) in enumerate(zip(mean, hi)):
        c.annotate(f"{fs.signed(m_, 2 if abs(m_) >= 0.05 else 3)} h", (h_, len(rows) - 1 - i), xytext=(5, 0), textcoords="offset points",
                   fontsize=7.0, va="center", color=fs.INK2)
    c.set_xlim(min(lo) - 0.3, max(hi) + 1.3)
    c.tick_params(axis="y", labelsize=7.3)
    c.set_xlabel("change in delay per delivery (h)")
    fs.panel_label(c, "c", text="What it costs")
    return fs.save(fig, os.path.join(FIG, "fig10_position"))


# ---------------------------------------------------------------------------------------------------------
# Figure 11: clocks and the reservation guard
# ---------------------------------------------------------------------------------------------------------
def fig11_clocks():
    e51 = J("E51_clocks.json")
    rows = [x for x in fs.need(e51, "rows", src="E51_clocks.json") if x.get("scale") == "lunar"]
    order = [10, 60, 600, 3600, 21600, 86400, "never"]
    names = ["10 s", "1 min", "10 min", "1 h", "6 h", "1 day", "never"]

    def row(cls, interval):
        d = [x for x in rows if x["class"] == cls and x["interval_s"] == interval]
        if len(d) != 1:
            raise SystemExit(f"E51_clocks.json: {len(d)} rows for {cls} / {interval} on the lunar scale")
        return d[0]

    pairs = int(row("crystal", 10)["conflict_pairs_checked"])
    fig, (a, b) = fs.figure("full", 60, 1, 2, gridspec_kw={"width_ratios": [1.0, 1.0]})
    x = list(range(len(order)))
    for g, col, mk, ls, word in (("0.01", fs.ORANGE, "^", ":", "guard 0.01 s"), ("0.1", fs.BLUE, "o", "-", "guard 0.1 s (default)"),
                                 ("1", fs.GREEN, "s", "--", "guard 1 s")):
        y = [int(row("crystal", s)[f"conflicts_guard_{g}"]) for s in order]
        a.plot(x, y, color=col, marker=mk, ls=ls, ms=4.4, mew=0, label=word)
    a.set_xticks(x, names)
    a.tick_params(axis="x", labelsize=7.4)
    a.set_xlabel("time between clock resyncs")
    a.set_ylabel(f"conflicts caused by clock error\n(of {pairs} conflicting pairs)")
    a.set_ylim(-1, None)
    a.legend(loc="upper left", fontsize=7.2, handlelength=2.2)
    fs.panel_label(a, "a", text="Crystal clock: reservation conflicts")

    for cls, col, mk, ls, word in (("crystal", fs.INK, "o", "-", "crystal"), ("csac", fs.SKY, "D", "--", "chip-scale atomic")):
        y = [float(row(cls, s)["max_abs_clock_s"]) for s in order]
        b.plot(x, y, color=col, marker=mk, ls=ls, ms=4.2, mew=0)
        b.annotate(word, (x[-1], y[-1]), xytext=(-4, 6 if cls == "crystal" else 7), textcoords="offset points", fontsize=7.3, color=col, ha="right")
    for g, word in ((0.01, "guard 0.01 s"), (0.1, "guard 0.1 s"), (1.0, "guard 1 s")):
        b.axhline(g, color=fs.MUTED, lw=0.6, ls=(0, (1, 1.5)))
        b.text(-0.35, g * 1.12, word, fontsize=6.9, color=fs.INK2, va="bottom", ha="left")
    b.set_yscale("log")
    b.set_ylim(3e-4, 6)
    b.set_xticks(x, names)
    b.tick_params(axis="x", labelsize=7.4)
    b.set_xlabel("time between clock resyncs")
    b.set_ylabel("largest clock error on any vehicle (s)")
    fs.panel_label(b, "b", text="Largest clock error")
    return fs.save(fig, os.path.join(FIG, "fig11_clocks"))


# ---------------------------------------------------------------------------------------------------------
# Figure 12: the lost link: lost grants by retry budget, and the return driven in the engine
# ---------------------------------------------------------------------------------------------------------
def fig12_lostlink():
    e54, rb, lle = J("E54_dtn.json"), J("E54_retry_budget.json"), J("E54_lost_link_engine.json")
    rows54 = fs.need(e54, "rows", src="E54_dtn.json")
    par = fs.need(e54, "parameters", src="E54_dtn.json")
    losses = sorted({round(float(r_["loss"]), 2) for r_ in rows54})

    def row(loss, proto):
        d = [r_ for r_ in rows54 if abs(float(r_["loss"]) - loss) < 1e-9 and r_["protocol"] == proto]
        if len(d) != 1:
            raise SystemExit(f"E54_dtn.json: {len(d)} rows for loss {loss} / {proto}")
        return d[0]

    three = {round(float(r_["loss"]), 2): r_ for r_ in fs.need(rb, "d_three_tries_inside_grant_lifetime", "rows", src="E54_retry_budget.json")}
    t3 = fs.need(rb, "d_three_tries_inside_grant_lifetime", src="E54_retry_budget.json")
    fig, (a, b, c) = fs.figure("full", 66, 1, 3, gridspec_kw={"width_ratios": [1.15, 1.2, 0.95]})
    worst_custody = 100 * max(float(row(l_, "sf")["grant_lost_share"]) for l_ in losses)
    methods = [(f"retry every {float(par['retry_s']):.0f} s (one try\nwithin a grant's lifetime)", lambda l_: 100 * float(row(l_, "drop_retry")["grant_lost_share"]), fs.GREY, ""),
               (f"{int(t3['max_tries'])} tries, {float(t3['retry_s']):.0f} s apart (control)", lambda l_: 100 * float(three[l_]["grant_lost_share"]), fs.ORANGE, "////"),
               (f"custody, hop by hop ({worst_custody:.1f} % or less)", lambda l_: 100 * float(row(l_, "sf")["grant_lost_share"]), fs.BLUE, "....")]
    wbar = 0.27
    for j, (word, fn, col, hatch) in enumerate(methods):
        for i, l_ in enumerate(losses):
            v = fn(l_)
            xx = i + (j - 1) * wbar
            a.bar(xx, v, wbar * 0.92, color=col, hatch=hatch, edgecolor="white", lw=0.3, label=word if i == 0 else None)
            if j < 2:
                a.annotate(f"{v:.0f}" if v >= 10 else f"{v:.1f}", (xx, v), xytext=(0, 1.5), textcoords="offset points",
                           ha="center", va="bottom", fontsize=6.6, color=fs.INK2)
    a.set_xticks(range(len(losses)), [f"{100 * l_:.0f}" for l_ in losses])
    a.tick_params(axis="x", length=0)
    a.set_xlabel("messages lost per hop (%)")
    a.set_ylabel("reservation grants lost (%)")
    a.set_ylim(0, 100 * max(float(row(l_, "drop_retry")["grant_lost_share"]) for l_ in losses) * 1.62)
    a.legend(loc="upper left", fontsize=6.9, handlelength=1.3, labelspacing=0.25)
    fs.panel_label(a, "a", text="Lost grants (replay)")

    arms = fs.need(lle, "arms", src="E54_lost_link_engine.json")
    rows = [("turn back only after\nan unplanned loss", arms["unplanned"]["window"]["delay_mean_h"]["diff"], fs.BLUE, "o"),
            ("turn back after every\nloss longer than the hold", arms["replay_retry"]["window"]["delay_mean_h"]["diff"], C_BAD, "D")]
    mean = [float(r_[1]["mean"]) for r_ in rows]
    lo = [float(r_[1]["ci"][0]) for r_ in rows]
    hi = [float(r_[1]["ci"][1]) for r_ in rows]
    fs.zero_line(b)
    fs.dot_interval(b, [r_[0] for r_ in rows], mean, lo, hi, colors=[r_[2] for r_ in rows], markers=[r_[3] for r_ in rows],
                    fill=[not (l_ <= 0 <= h_) for l_, h_ in zip(lo, hi)])
    for i, (m_, h_) in enumerate(zip(mean, hi)):
        b.annotate(f"{fs.signed(m_, 2)} h", (m_, len(rows) - 1 - i), xytext=(0, 6), textcoords="offset points", fontsize=7.2, ha="center",
                   color=fs.INK2)
    b.set_xlim(min(lo) - 0.6, max(hi) + 0.6)
    b.set_ylim(-0.6, len(rows) - 0.3)
    b.tick_params(axis="y", labelsize=7.2)
    b.set_xlabel("change in delay per delivery in\nthe month (h, against no return)")
    fs.panel_label(b, "b", text="Return driven in the engine")

    ret = [("replay", float(fs.need(lle, "e54_replay", "returns_per_seed", src="E54_lost_link_engine.json")), fs.GREY),
           ("engine:\nevery\nloss", float(arms["replay_retry"]["window"]["returns"]["mean"]), C_BAD),
           ("engine:\nun-\nplanned", float(arms["unplanned"]["window"]["returns"]["mean"]), fs.BLUE)]
    fs.bar_interval(c, [r_[0] for r_ in ret], [r_[1] for r_ in ret], colors=[r_[2] for r_ in ret],
                    annotate=[f"{r_[1]:.0f}" if r_[1] >= 1 else f"{r_[1]:.0f}" for r_ in ret])
    c.set_ylabel("vehicles turned back, per month")
    c.set_ylim(0, max(r_[1] for r_ in ret) * 1.16)
    c.tick_params(axis="x", labelsize=7.0)
    fs.panel_label(c, "c", text="Returns")
    return fs.save(fig, os.path.join(FIG, "fig12_lostlink"))


# ---------------------------------------------------------------------------------------------------------
# Figure 13: wrong position reports: what detectors find, and what happens to their false alarms
# ---------------------------------------------------------------------------------------------------------
def fig13_detectors():
    t = CSV("table_E56.csv")
    e55 = J("E55_integrity.json")

    def val(setname, det, fault, col="recall"):
        d = t[(t["set"] == setname) & (t["range_class"] == "all") & (t["detector"] == det) & (t["rate"] == "1/pair-day") & (t["fault"] == fault)]
        if len(d) != 1:
            raise SystemExit(f"table_E56.csv: {len(d)} rows for {setname} / {det} / {fault}")
        return fs.finite(float(d.iloc[0][col]), src=f"table_E56.csv {setname} {det} {fault}")

    faults = [("jump", "jump"), ("drift", "slow drift"), ("frozen", "frozen\nreport"), ("frame", "frame\nerror"), ("noise", "noise\ninflation")]
    dets3 = [("chi2_step", "chi-square test", fs.GREY, ""), ("cusum", "cumulative-sum test", fs.ORANGE, "////"), ("net", "network", fs.BLUE, "....")]
    fig, (a, b) = fs.figure("full", 64, 1, 2, gridspec_kw={"width_ratios": [1.45, 1.0]})
    wbar = 0.27
    for j, (det, word, col, hatch) in enumerate(dets3):
        for i, (f_, _w) in enumerate(faults):
            xx = i + (j - 1) * wbar
            a.bar(xx, 100 * val("test", det, f_), wbar * 0.9, color=col, hatch=hatch, edgecolor="white", lw=0.3, label=word if i == 0 else None)
    a.set_xticks(range(len(faults)), [w for _f, w in faults])
    a.tick_params(axis="x", length=0, labelsize=7.4)
    a.set_ylabel("faults found on the test set (%)")
    a.set_ylim(0, 128)
    a.set_yticks([0, 25, 50, 75, 100])
    a.legend(loc="upper center", ncol=3, fontsize=7.1, handlelength=1.3, columnspacing=1.0)
    fs.panel_label(a, "a", text="Faults found at one nominal false-alarm rate")

    dets = [("chi2_step", "chi-square test,\nper step"), ("chi2_window", "chi-square test,\nwindowed"), ("cusum", "cumulative-sum\ntest"),
            ("logreg", "logistic\nregression"), ("net", "network")]
    lab, f_test, f_ood = [], [], []
    for det, word in dets:
        lab.append(word), f_test.append(val("test", det, "all", "fa_per_pair_day")), f_ood.append(val("ood", det, "all", "fa_per_pair_day"))
    rule = fs.need(e55, "integrity", "sets", src="E55_integrity.json")
    lab.append("protocol rule\n(three of five)")
    f_test.append(float(rule["test"]["3of5@0.001"]["fa_per_pair_day"])), f_ood.append(float(rule["ood"]["3of5@0.001"]["fa_per_pair_day"]))
    n = len(lab)
    for i in range(n):
        yy = n - 1 - i
        b.plot([f_test[i], f_ood[i]], [yy, yy], color=fs.RULE, lw=1.4, zorder=1)
        b.plot([f_test[i]], [yy], "o", color=fs.BLUE, ms=4.8, mew=0, zorder=3)
        b.plot([f_ood[i]], [yy], "D", color=C_BAD, ms=4.6, mew=0, zorder=3)
        b.annotate(f"{f_ood[i]:,.0f}", (f_ood[i], yy), xytext=(5, 0), textcoords="offset points", fontsize=7.0, va="center", color=C_BAD)
    b.axvline(1.0, color=fs.INK2, lw=0.6, ls=(0, (1, 1.5)), zorder=0)
    b.text(0.85, n - 0.35, "nominal:\none a day", fontsize=6.8, color=fs.INK2, ha="right", va="bottom", linespacing=1.05)
    b.set_xscale("log")
    b.set_xlim(0.05, 9000)
    b.set_yticks([n - 1 - i for i in range(n)], lab)
    b.tick_params(axis="y", length=0, labelsize=7.0)
    b.set_ylim(-0.6, n + 0.9)
    b.set_xlabel("false alarms per pair of vehicles and day")
    hx = [fs.plt.Line2D([], [], marker="o", color=fs.BLUE, ls="none", ms=4.8), fs.plt.Line2D([], [], marker="D", color=C_BAD, ls="none", ms=4.6)]
    b.legend(hx, ["test set", "noisier sensors"], loc="upper right", fontsize=7.0, handletextpad=0.2, borderaxespad=0.2, labelspacing=0.25)
    fs.panel_label(b, "b", text="False alarms")
    return fs.save(fig, os.path.join(FIG, "fig13_detectors"))


FIGURES = {"fig01": fig01_system, "fig02": fig02_roads, "fig03": fig03_rules, "fig04": fig04_sequence,
           "fig05": fig05_encounters, "fig06": fig06_failures, "fig07": fig07_uphill, "fig08": fig08_cost,
           "fig09": fig09_earth, "fig10": fig10_position, "fig11": fig11_clocks, "fig12": fig12_lostlink,
           "fig13": fig13_detectors}


def main(argv):
    want = argv or list(FIGURES)
    unknown = [w for w in want if w not in FIGURES]
    if unknown:
        raise SystemExit(f"unknown figure(s) {unknown}; known: {', '.join(FIGURES)}")
    fs.apply()
    os.makedirs(FIG, exist_ok=True)
    for name in want:
        fs.wait_for_memory(0.4, what=name)
        svg, png = FIGURES[name]()
        print(f"{name}: {os.path.relpath(svg, HERE)} ({os.path.getsize(svg) / 1000:.0f} kB), {os.path.basename(png)}")


if __name__ == "__main__":
    main(sys.argv[1:])
