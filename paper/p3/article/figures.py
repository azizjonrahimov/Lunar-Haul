"""The figures of the P3 article ("The vehicles, the network and the market"), drawn from the results files.

    python paper/p3/article/figures.py [fig04 fig08 ...]      # no argument: every figure

Writes paper/p3/article/fig/<name>.svg (text kept as text) and <name>.png. Every plotted value is read from a
results file; the script stops if a file, a row or a key is missing (paper/figstyle.py: load_json, need, one_row).
No number is typed here: the only literals are which rows to read, labels, sizes and colours.

Sources (all read-only):
  fig01 inside     results/E48_sizing.json, E53_bitrate.json (the numbers written on the schematic)
  fig02 setting    lunarsim/atc/vehicles-p5.json, data/scenarios/p5/p5-3eq-L30-T10.json, results/ATC_mesh.json
  fig03 stack      results/E48_sizing.json (header sizes), E53_bitrate.json (message sizes, number of types)
  fig04 position   results/E50_summary.json
  fig05 readings   results/E50_near_base.json, E50_coverage_sweep.json
  fig06 clocks     results/E51_clocks.json
  fig07 map        results/E52_map.json
  fig08 radio      results/E53_bitrate.json, E48_sizing.json
  fig09 lostlink   results/E54_dtn.json
  fig10 engine     results/E54_retry_budget.json, E54_lost_link_engine.json
  fig11 sizing     results/E48_sizing.json
  fig12 owners     results/E46_cells.csv, E46_pairs.csv, E46_fit.json
  fig13 money      results/E46_fit.json, E46_vot_sweep.json
  fig14 nasa       results/E63_moon_base.json
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
RES = os.path.join(ROOT, "results")
FIG = os.path.join(HERE, "fig")
sys.path.insert(0, os.path.join(ROOT, "paper"))
import figstyle as fs  # noqa: E402

C_LIGHT = 299792458.0
OWNER_C = {"A": fs.BLUE, "B": fs.GREEN, "C": fs.PURPLE}
SETS = [("dr", "Dead reckoning alone"), ("dr+ranging", "With ranging"), ("dr+ranging+fixes", "With ranging and\nterrain fixes"),
        ("lans@2030", "With a navigation service\nas assumed for 2030")]
PROTOS = [("drop_retry", "Drop and retry", fs.RED, "////"), ("sf", "Store and forward, custody", fs.ORANGE, "...."),
          ("sf_ll", "Store and forward with\nthe lost-link rule", fs.BLUE, "")]
CLASS_WORDS = {"LTV1_CLV1": "Crew rover", "LTV1_PEGASUS": "Crew rover", "CARGO_FLEX": "Cargo rover", "CARGO_EAGLE": "Cargo rover",
               "MAPP_SMALL": "Small rover", "HOPPER_MOONFALL": "Hopper"}


def res(name):
    return os.path.join(RES, name)


class Data:
    """The results files, loaded once and on demand."""

    def __init__(self):
        self._c = {}

    def j(self, name, path=None):
        if name not in self._c:
            self._c[name] = fs.load_json(path or res(name))
        return self._c[name]

    def csv(self, name):
        if name not in self._c:
            self._c[name] = fs.load_csv(res(name))
        return self._c[name]


D = Data()


def e48(*keys):
    return fs.need(D.j("E48_sizing.json"), *keys, src="E48_sizing.json")


def e53(*keys):
    return fs.need(D.j("E53_bitrate.json"), *keys, src="E53_bitrate.json")


def row(rows, src, **cond):
    """The single dict of a list of rows that meets every key == value condition."""
    g = [x for x in rows if all((abs(x.get(k) - v) < 1e-9 if isinstance(v, float) and isinstance(x.get(k), (int, float)) else x.get(k) == v)
                                for k, v in cond.items())]
    if len(g) != 1:
        raise SystemExit(f"figure input {src}: {len(g)} rows for {cond} (exactly one expected)")
    return g[0]


def log_ticks(ax, axis, ticks, fmt=None):
    f = fmt or (lambda v: f"{v:,.0f}" if v >= 1 else f"{v:g}")
    if axis == "x":
        ax.set_xticks(ticks, [f(v) for v in ticks])
        ax.xaxis.set_minor_formatter(fs.matplotlib.ticker.NullFormatter())
    else:
        ax.set_yticks(ticks, [f(v) for v in ticks])
        ax.yaxis.set_minor_formatter(fs.matplotlib.ticker.NullFormatter())


# ---------------------------------------------------------------------------------------------------------
# Figure 1: what sits inside each vehicle (schematic)
# ---------------------------------------------------------------------------------------------------------
def fig01_inside():
    share = 100 * e48("h10", "safety_core_share_flight_per_robot_10hz")
    hz = e48("targets", "safety_hz")
    mem = e48("measured_memory", "estimate_mb_for_comparison")
    on = row(e53("rows"), "E53_bitrate.json", geometry="fleet", auth="on", position_hz=1.0, rovers=20)
    bps = on["per_rover_kbps"] * 125.0
    n_types = len(e53("sizes"))
    tp = e48("per_robot_round", "timing_passes", "by_multiple", "1", "flight_p99_ms_by_pass")
    W, H = fs.TEXT_W_MM, 98.0
    fig, ax = fs.canvas("full", H)
    # the vehicle
    fs.box(ax, 2, 3, 98, 92, fc="#f6f4ef", ec=fs.RULE, lw=0.7, round_mm=2.2)
    fs.note(ax, 5, 91.5, "ONE VEHICLE (any owner, any class)", fs=8, weight="bold")
    fs.rover(ax, 91, 90.5, s=0.8, color=fs.BLUE)
    # row 1: planner -> safety -> drive
    fs.box(ax, 5, 66, 26, 18, "", ec=fs.INK2)
    fs.note(ax, 18, 80.5, "Planner", fs=8.2, ha="center", weight="bold")
    fs.note(ax, 18, 73.5, "any planner; here it\nalso bids for jobs\n" + f"({min(tp) / 1000:.2f} to {max(tp) / 1000:.2f} s a round)", fs=6.9, ha="center")
    fs.box(ax, 40, 66, 30, 18, "", ec=fs.RED, lw=1.2)
    fs.note(ax, 55, 80.5, "Safety program", fs=8.2, ha="center", weight="bold")
    fs.note(ax, 55, 73.5, f"checks every move and\nreservation; only refuses\n({share:.1f} % of a core at {hz:.0f} Hz)", fs=6.9, ha="center")
    fs.box(ax, 79, 69, 18, 12, "Drive,\nbrakes", ec=fs.INK2, fs=7.4)
    fs.arrow(ax, (31, 77), (40, 77), color=fs.INK2)
    fs.note(ax, 35.5, 73.2, "pro-\nposal", fs=6.5, ha="center", va="center")
    fs.arrow(ax, (70, 75), (79, 75), color=fs.INK2)
    fs.note(ax, 74.5, 71.2, "safe\nmove", fs=6.5, ha="center", va="center")
    # row 2: position, clock, map
    fs.box(ax, 5, 38, 38, 22, "", ec=fs.BLUE, lw=1.0)
    fs.note(ax, 24, 57, "Position, in layers", fs=8, ha="center", weight="bold")
    for k, t in enumerate(("1  dead reckoning (always)", "2  two-way ranging to beacons", "3  fix against the map (a stop)",
                           "4  navigation service, if any")):
        fs.note(ax, 7, 52.6 - 3.7 * k, t, fs=6.8)
    fs.box(ax, 47, 38, 22, 22, "", ec=fs.GREEN, lw=1.0)
    fs.note(ax, 58, 57, "Clock", fs=8, ha="center", weight="bold")
    fs.note(ax, 58, 47.5, "own oscillator;\ncorrected when\nthe base is heard", fs=6.8, ha="center")
    fs.box(ax, 73, 38, 24, 22, "", ec=fs.ORANGE, lw=1.0)
    fs.note(ax, 85, 57, "Map copy", fs=8, ha="center", weight="bold")
    fs.note(ax, 85, 47.5, "versioned tiles;\nframe and datum\ndeclared", fs=6.8, ha="center")
    fs.arrow(ax, (18, 60), (18, 66), color=fs.MUTED, lw=0.6)
    fs.arrow(ax, (55, 60), (55, 66), color=fs.MUTED, lw=0.6)
    fs.arrow(ax, (33, 60), (44, 66), color=fs.MUTED, lw=0.6)
    fs.arrow(ax, (80, 60), (66, 66), color=fs.MUTED, lw=0.6)
    # row 3: copies, keys, radio
    fs.box(ax, 5, 8, 38, 24, "", ec=fs.INK2)
    fs.note(ax, 24, 29, "Local copies", fs=8, ha="center", weight="bold")
    fs.note(ax, 24, 19.5, "reservation entries heard;\nledger entries produced\n" + f"(estimated {mem:.2f} MB)", fs=6.8, ha="center")
    fs.box(ax, 47, 8, 18, 24, "", ec=fs.INK2)
    fs.note(ax, 56, 29, "Keys", fs=8, ha="center", weight="bold")
    fs.note(ax, 56, 19.5, "a code on\neach message;\na signature\non awards", fs=6.8, ha="center")
    fs.box(ax, 69, 8, 28, 24, "", ec=fs.PURPLE, lw=1.2)
    fs.note(ax, 83, 29, "Radio unit", fs=8, ha="center", weight="bold")
    fs.note(ax, 83, 19.5, f"{n_types} message types;\nreports one hop,\nevents relayed\n({bps:.1f} B/s a robot)", fs=6.8, ha="center")
    fs.arrow(ax, (43, 20), (47, 20), color=fs.MUTED, lw=0.6, both=True)
    fs.arrow(ax, (65, 20), (69, 20), color=fs.MUTED, lw=0.6, both=True)
    fs.arrow(ax, (24, 38), (24, 32), color=fs.MUTED, lw=0.6, both=True)
    fs.arrow(ax, (85, 38), (85, 32), color=fs.MUTED, lw=0.6, both=True)
    # the world outside
    x0, w0 = 118, 40
    fs.box(ax, x0, 76, w0, 19, "", fc="white", ec=fs.INK2)
    fs.note(ax, x0 + w0 / 2, 91.8, "Other vehicles, other owners", fs=7.6, ha="center", weight="bold")
    fs.rover(ax, x0 + 8, 82.5, s=0.8, color=fs.GREEN)
    fs.rover(ax, x0 + 20, 82.5, s=0.8, color=fs.PURPLE)
    fs.rover(ax, x0 + 32, 82.5, s=0.8, color=fs.GREEN)
    fs.box(ax, x0, 45, w0, 26, "", fc="white", ec=fs.INK, lw=1.0)
    fs.note(ax, x0 + 24, 67.5, "Base mast and computer", fs=7.6, ha="center", weight="bold")
    fs.mast(ax, x0 + 5, 48, h=16)
    fs.note(ax, x0 + 24.5, 56.5, "shared reservation table,\nwaiting items, ledger,\nmap, the channel's\ntime slots; a spare", fs=6.8, ha="center")
    fs.box(ax, x0, 27, 31, 13, "", fc="white", ec=fs.BLUE)
    fs.note(ax, x0 + 15.5, 36.4, "Four surveyed beacons", fs=7.4, ha="center", weight="bold")
    fs.note(ax, x0 + 15.5, 31, "ranging; no shared\nclock needed", fs=6.8, ha="center")
    fs.box(ax, x0, 3, w0, 19, "", fc="#f3f6fa", ec=fs.RULE)
    fs.note(ax, x0 + w0 / 2, 18.6, "Earth (in view half the time)", fs=7.6, ha="center", weight="bold")
    fs.note(ax, x0 + w0 / 2, 10.2, "publishes prices and rules;\nreceives the ledger; settles;\naudits. Never dispatches", fs=6.8, ha="center")
    # links
    fs.arrow(ax, (97, 27), (x0, 85), color=fs.PURPLE, ls=(0, (3, 1.5)), both=True, lw=0.9)
    fs.arrow(ax, (97, 20), (x0, 58), color=fs.PURPLE, ls=(0, (3, 1.5)), both=True, lw=0.9)
    fs.arrow(ax, (43, 42), (x0, 33), color=fs.BLUE, ls=(0, (1.5, 1.5)), both=True, lw=0.8, zorder=1)
    fs.arrow(ax, (x0 + 35.5, 45), (x0 + 35.5, 22), color=fs.INK2, ls=(0, (4, 2)), both=True, lw=0.8)
    fs.note(ax, 102.5, 72, "reports,\nbids,\nreservation\nrequests", fs=6.5, ha="left", color=fs.PURPLE)
    fs.note(ax, 117, 38.6, "awards,\ngrants,\nmap", fs=6.3, ha="right", color=fs.PURPLE)
    fs.note(ax, 107, 30.2, "ranges", fs=6.5, ha="center", color=fs.BLUE)
    fs.note(ax, x0 + 34.5, 34, "ledger", fs=6.5, ha="right", color=fs.INK2)
    return fs.save(fig, os.path.join(FIG, "fig01_inside"))


# ---------------------------------------------------------------------------------------------------------
# Figure 3: the stack and one message (schematic)
# ---------------------------------------------------------------------------------------------------------
def fig03_stack():
    hdr = e48("messages", "secured", "bytes_per_type", "header")
    pos = e53("sizes", "POSITION")
    n_types = len(e53("sizes"))
    parts = [("packet\nheader", hdr["space_packet"], "#d9d9d9"), ("protocol\nheader", hdr["lrip"], "#bdbdbd"),
             ("security\nheader", hdr["security_header"], fs.ORANGE), ("content", pos["payload"], fs.SKY),
             ("code", hdr["mac"][0], fs.ORANGE)]
    if sum(p[1] for p in parts) != pos["default"]:
        raise SystemExit("figure input: the parts of a position report do not add to its size")
    W, H = fs.TEXT_W_MM, 86.0
    fig, ax = fs.canvas("full", H)
    layers = [("Physical", "Proximity-1 (CCSDS 211.1); surface bands"),
              ("Coding and link", "Proximity-1, AOS, USLP (CCSDS 211, 732)"),
              ("Surface wireless", "Wi-Fi 6, LTE Release 12 (CCSDS 883.0)"),
              ("Link security", "Space Data Link Security (CCSDS 355)"),
              ("Packet", "Space Packet Protocol (CCSDS 133.0)"),
              ("Network", "IP; Bundle Protocol 7 (RFC 9171)"),
              ("System", "LunaNet specification, version 5")]
    x0, w, h, gap, y0 = 3, 97, 7.5, 1.3, 4.6
    for k, (name, std) in enumerate(layers):
        y = y0 + k * (h + gap)
        fs.box(ax, x0, y, w, h, "", fc="#f4f4f4", ec=fs.RULE, lw=0.6)
        fs.note(ax, x0 + 2, y + h / 2, name, fs=7.6, weight="bold")
        fs.note(ax, x0 + 31, y + h / 2, std, fs=7.2)
    ya = y0 + len(layers) * (h + gap)
    fs.box(ax, x0, ya, w, 18.5, "", fc="#e8f1f8", ec=fs.BLUE, lw=1.3)
    fs.note(ax, x0 + 2, ya + 15, "Application, between vehicles of different owners", fs=7.8, weight="bold")
    fs.note(ax, x0 + 2, ya + 7.2, f"this paper: one proposal, {n_types} message types (reports, alerts, jobs,\nreservations, capability, map notice, heartbeat), implemented and\nserialised; not transmitted", fs=7.1)
    fs.note(ax, x0 + w / 2, 2.0, "below the dashed line: published standards, reused unchanged", fs=6.9, ha="center", va="center", style="italic")
    ax.plot([x0, x0 + w], [ya - gap / 2, ya - gap / 2], color=fs.INK, lw=0.9, ls=(0, (4, 2)))
    # notes on the right about who else addresses the layer
    xr = 105
    fs.box(ax, xr, ya, 52, 18.5, "", fc="white", ec=fs.INK2, lw=0.7, ls=(0, (2, 1.5)))
    fs.note(ax, xr + 26, ya + 9.2, "also at this layer:\nNASA's LuCCI requirements (baselined,\nnot public); ICSIS: one distress\nmessage, for emergencies only", fs=6.9, ha="center")
    fs.arrow(ax, (xr, ya + 9), (x0 + w, ya + 9), color=fs.INK2, lw=0.7)
    # anatomy of one position report
    total = float(pos["default"])
    bx, bw, by, bh = xr, 52.0, 28, 9.0
    fs.note(ax, bx, by + bh + 12.5, "One position report, with authentication:", fs=7.6, weight="bold")
    fs.note(ax, bx, by + bh + 8.6, f"{pos['default']} bytes, of which {pos['payload']} are content", fs=7.2)
    x = bx
    for k, (name, n, col) in enumerate(parts):
        ww = bw * n / total
        ax.add_patch(fs.Rectangle((x, by), ww, bh, fc=col, ec="white", lw=0.8, zorder=3))
        ax.text(x + ww / 2, by + bh / 2, f"{n}", ha="center", va="center", fontsize=8, fontweight="bold", color=fs.INK, zorder=4)
        ax.text(x + ww / 2, by - 1.2, name, ha="center", va="top", fontsize=6.6, color=fs.INK2, linespacing=1.05)
        x += ww
    fs.note(ax, bx, by + bh + 2.6, "bytes", fs=6.8, color=fs.MUTED)
    fs.note(ax, bx, 9.5, "The code and its header are what\nauthentication adds; an award or a\ngrant carries a " + f"{hdr['signature']}-byte signature\nin place of the code.", fs=6.9, va="center")
    return fs.save(fig, os.path.join(FIG, "fig03_stack"))


# ---------------------------------------------------------------------------------------------------------
# Figure 2: the setting: what the fleet can carry, and how far the mast is in hops
# ---------------------------------------------------------------------------------------------------------
def fig02_setting():
    cat = D.j("catalogue", os.path.join(ROOT, "lunarsim", "atc", "vehicles-p5.json"))
    scn = D.j("scenario", os.path.join(ROOT, "data", "scenarios", "p5", "p5-3eq-L30-T10.json"))
    mesh = D.j("ATC_mesh.json")
    fleet = sorted(((r[0], r[1]) for r in fs.need(scn, "fleet", src="p5-3eq-L30-T10.json")),
                   key=lambda t: (t[0], -fs.need(cat, "classes", t[1], "params", "capacity_kg", "value", src="vehicles-p5.json")))
    caps = [float(fs.need(cat, "classes", c, "params", "capacity_kg", "value", src="vehicles-p5.json")) for _, c in fleet]
    team = sorted((cap for (_, c), cap in zip(fleet, caps) if fs.need(cat, "classes", c, "params", "can_team_lift", "value", src="vehicles-p5.json")), reverse=True)
    single, pair = max(caps), team[0] + team[1]
    fig, axes = fs.figure("full", 66, 1, 2, gridspec_kw={"width_ratios": [1.45, 1.0]})
    ax = axes[0]
    for i, ((o, c), cap) in enumerate(zip(fleet, caps)):
        ax.bar(i, cap, 0.66, color=OWNER_C[o], edgecolor="white", lw=0.4, zorder=2)
        if cap < single:
            ax.annotate(f"{cap:,.0f}", (i, cap), xytext=(0, 2), textcoords="offset points", ha="center", va="bottom", fontsize=7.2, color=fs.INK2)
    ax.set_yscale("log")
    ax.set_ylim(5, 9000)
    log_ticks(ax, "y", [10, 100, 1000])
    for v, t in ((single, "largest single payload"), (pair, "largest pair")):
        ax.axhline(v, color=fs.INK2, lw=0.7, ls=(0, (4, 2)), zorder=1)
    ax.text(len(caps) - 0.55, pair * 1.12, f"largest pair that can lift together: {pair:,.0f} kg", ha="right", va="bottom", fontsize=7.3, color=fs.INK2)
    ax.text(len(caps) - 0.55, single * 0.88, f"largest single payload: {single:,.0f} kg", ha="right", va="top", fontsize=7.3, color=fs.INK2)
    ax.set_xticks(range(len(fleet)), [CLASS_WORDS[c].replace(" ", "\n") + f"\n({o})" for o, c in fleet], fontsize=6.9)
    ax.set_xlabel("vehicle (owner)")
    ax.tick_params(axis="x", length=0)
    ax.set_ylabel("payload (kg, logarithmic scale)")
    fs.panel_label(ax, "a", text="What the fleet can carry")
    ax = axes[1]
    kinds = [("rover_2.5m", "rover antennas (2.5 m)", fs.BLUE, ""), ("small_1.0m", "small-robot antennas (1.0 m)", fs.ORANGE, "////")]
    hops = ["1 hop", "2 hops", "3+ hops"]
    for j, (key, word, col, hatch) in enumerate(kinds):
        sh = fs.need(mesh, "connectivity", key, "5 km", "reach_base_share", src="ATC_mesh.json")
        for i, hname in enumerate(hops):
            v = 100 * float(sh[hname])
            ax.bar(i + (j - 0.5) * 0.38, v, 0.36, color=col, hatch=hatch, edgecolor="white", lw=0.4, zorder=2, label=word if i == 0 else None)
            ax.annotate(f"{v:.0f}", (i + (j - 0.5) * 0.38, v), xytext=(0, 1.5), textcoords="offset points", ha="center", va="bottom", fontsize=7, color=fs.INK2)
    ax.set_xticks(range(len(hops)), ["one hop", "two hops", "three or more"])
    ax.tick_params(axis="x", length=0)
    ax.set_ylabel("share of route points (%)")
    ax.set_ylim(0, 86)
    ax.set_yticks([0, 20, 40, 60])
    ax.legend(loc="upper right", fontsize=7.2, handlelength=1.4)
    fs.panel_label(ax, "b", text="Hops to the base mast")
    return fs.save(fig, os.path.join(FIG, "fig02_setting"))


# ---------------------------------------------------------------------------------------------------------
# Figure 4: position error by set of layers
# ---------------------------------------------------------------------------------------------------------
def fig04_position():
    d = D.j("E50_summary.json")
    er = fs.need(d, "errors", "1", src="E50_summary.json")
    budget = float(fs.need(d, "design", "budget_m", src="E50_summary.json"))
    regs = [("all", "all driving", fs.INK, "o"), ("near", "two or more beacons in view", fs.BLUE, "s"), ("away", "elsewhere", fs.RED, "^")]
    fig, axes = fs.figure("full", 70, 1, 2, gridspec_kw={"width_ratios": [2.3, 1.0]})
    ax = axes[0]
    n = len(SETS)
    for i, (key, word) in enumerate(SETS):
        for j, (reg, rword, col, mk) in enumerate(regs):
            x = fs.need(er, key, reg, "p95_m", src="E50_summary.json")
            y = n - 1 - i + (1 - j) * 0.24
            m, lo, hi = fs.finite(x["mean"], x["ci"][0], x["ci"][1], src="E50_summary.json")
            ax.plot([lo, hi], [y, y], color=col, lw=fs.LW_INT, zorder=2)
            ax.plot([m], [y], mk, color=col, mfc=col if m <= budget else "white", mew=0.9, ms=4.4, zorder=3)
            left = m <= budget
            ax.annotate(f"{m:,.0f} m" if m >= 100 else f"{m:.1f} m", (lo if left else hi, y), xytext=(-5 if left else 5, 0), textcoords="offset points",
                        fontsize=6.9, va="center", ha="right" if left else "left", color=fs.INK2)
    for reg, rword, col, mk in regs:
        ax.plot([], [], mk, color=col, mfc=col, mew=0.9, ms=4.4, label=rword)
    ax.set_xscale("log")
    ax.set_xlim(1.0, 2500)
    log_ticks(ax, "x", [1, 5, 10, 100, 1000])
    ax.axvline(budget, color=fs.INK2, lw=0.8, ls=(0, (4, 2)), zorder=1)
    ax.text(budget * 0.93, n - 0.42, f"budget {budget:.0f} m", rotation=90, ha="right", va="top", fontsize=7.2, color=fs.INK2)
    ax.set_yticks([n - 1 - i for i in range(n)], [w for _, w in SETS])
    ax.set_ylim(-0.6, n - 0.35)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("95th percentile of position error over driving steps (m, logarithmic scale)")
    ax.legend(loc="lower right", fontsize=7.2, handlelength=1.0, title="open marker: outside the budget", title_fontsize=6.8)
    fs.panel_label(ax, "a", text="Error by region")
    ax = axes[1]
    for i, (key, word) in enumerate(SETS):
        x = fs.need(er, key, "all", "share_b95_over_budget", src="E50_summary.json")
        v = 100 * float(x["mean"])
        ax.barh(n - 1 - i, v, 0.55, color=fs.GREY, edgecolor="white", lw=0.4, zorder=2)
        ax.annotate(f"{v:.0f} %", (v, n - 1 - i), xytext=(3, 0), textcoords="offset points", fontsize=7.2, va="center", color=fs.INK2)
    ax.set_yticks([])
    ax.set_ylim(-0.6, n - 0.35)
    ax.set_xlim(0, 125)
    ax.set_xticks([0, 50, 100])
    ax.set_xlabel("own 95 % bound above\nthe budget (% of driving steps)")
    fs.panel_label(ax, "b", text="What the vehicle knows")
    return fs.save(fig, os.path.join(FIG, "fig04_position"))


# ---------------------------------------------------------------------------------------------------------
# Figure 5: the ranging clause under four readings, and the sweep of the ranging inputs
# ---------------------------------------------------------------------------------------------------------
def fig05_readings():
    nb = D.j("E50_near_base.json")
    n1 = fs.need(nb, "multiples", "1", src="E50_near_base.json")
    budget = float(fs.need(nb, "budget_m", src="E50_near_base.json"))
    rd = fs.need(n1, "sets", "dr+ranging", src="E50_near_base.json")
    readings = [("a", "two or more beacons\nin line of sight"), ("b", "one or more beacons\nin line of sight"), ("c", "within 1 km of\nthe base mast"),
                ("e", "within radio range of a\nbeacon (registered words)")]
    fig, axes = fs.figure("full", 72, 1, 2, gridspec_kw={"width_ratios": [1.0, 1.12]})
    ax = axes[0]
    n = len(readings)
    for i, (k, word) in enumerate(readings):
        x = fs.need(rd, k, src="E50_near_base.json")
        m, (lo, hi) = float(x["in_p95_m_mean"]), x["in_p95_m_ci95_seeds"]
        share = 100 * float(fs.need(n1, "share_of_driving", k, "mean", src="E50_near_base.json"))
        y = n - 1 - i
        ax.plot([lo, hi], [y, y], color=fs.BLUE, lw=fs.LW_INT, zorder=2)
        ax.plot([m], [y], "s", color=fs.BLUE, mfc=fs.BLUE if m <= budget else "white", mew=0.9, ms=4.6, zorder=3)
        ax.annotate(f"{m:.1f} m; {share:.0f} % of steps;\n{x['seeds_inside_budget']} of {x['seeds_with_steps']} seeds inside", (hi, y), xytext=(6, 0),
                    textcoords="offset points", fontsize=6.9, va="center", color=fs.INK2, linespacing=1.1)
    ax.set_xscale("log")
    ax.set_xlim(2.5, 900)
    log_ticks(ax, "x", [5, 10, 50])
    ax.axvline(budget, color=fs.INK2, lw=0.8, ls=(0, (4, 2)), zorder=1)
    ax.set_yticks([n - 1 - i for i in range(n)], [w for _, w in readings], fontsize=7.2)
    ax.set_ylim(-0.6, n - 0.4)
    ax.tick_params(axis="y", length=0)
    ax.text(budget * 0.93, -0.5, f"budget {budget:.0f} m", rotation=90, ha="right", va="bottom", fontsize=7.2, color=fs.INK2)
    ax.set_xlabel("95th percentile with ranging (m, logarithmic)")
    fs.panel_label(ax, "a", text="Four readings of 'near the base'")
    ax = axes[1]
    sw = fs.need(D.j("E50_coverage_sweep.json"), "sweep", src="E50_coverage_sweep.json")
    default = [k for k in sw if k.startswith("default")]
    if len(default) != 1:
        raise SystemExit("figure input E50_coverage_sweep.json: no single default setting")
    dval = float(sw[default[0]]["by_beacons"]["2+"]["p95_m_mean"])
    import re
    dvals = dict(re.findall(r"(radio|uwb reach|uwb|beacon) ([\d.]+) m", default[0]))
    groups = [("radio_sigma_m", "ranging error\nover the base\nradio (m)", "radio"), ("uwb_sigma_m", "short-range\nranging\nerror (m)", "uwb"),
              ("beacon_sigma_m", "beacon\nsurvey\nerror (m)", "beacon"), ("uwb_range_m", "short-range\nreach (m)", "uwb reach")]
    x, ticks, labels = 0.0, [], []
    for g, (key, word, dkey) in enumerate(groups):
        if dkey not in dvals:
            raise SystemExit(f"figure input E50_coverage_sweep.json: the default label does not give {dkey}")
        pts = [(float(k.split("=")[1]), float(v["by_beacons"]["2+"]["p95_m_mean"]), False) for k, v in sw.items() if k.startswith(key + " =")]
        pts.append((float(dvals[dkey]), dval, True))
        pts.sort()
        xs = [x + i for i in range(len(pts))]
        ax.plot(xs, [p[1] for p in pts], color=fs.PALETTE[g], lw=0.9, zorder=2)
        for xx, (val, y, is_def) in zip(xs, pts):
            ax.plot([xx], [y], fs.MARKERS[g], color=fs.PALETTE[g], mfc="white" if is_def else fs.PALETTE[g], mew=0.9, ms=4.4, zorder=3)
            ticks.append(xx)
            labels.append(f"{val:g}")
        ax.text((xs[0] + xs[-1]) / 2, -0.115, word, transform=ax.get_xaxis_transform(), ha="center", va="top", fontsize=6.8, color=fs.PALETTE[g],
                linespacing=1.05)
        if g == 1:
            ax.text((xs[0] + xs[-1]) / 2, budget + 0.15, f"budget {budget:.0f} m", ha="center", va="bottom", fontsize=7.2, color=fs.INK2)
        x = xs[-1] + 2.0
    ax.axhline(budget, color=fs.INK2, lw=0.8, ls=(0, (4, 2)), zorder=1)
    ax.set_xticks(ticks, labels, fontsize=6.4)
    ax.set_ylim(0, 11)
    ax.set_ylabel("95th percentile, two or more\nbeacons in view (m)")
    fs.panel_label(ax, "b", text="One ranging input changed at a time")
    return fs.save(fig, os.path.join(FIG, "fig05_readings"))


# ---------------------------------------------------------------------------------------------------------
# Figure 6: clocks
# ---------------------------------------------------------------------------------------------------------
def fig06_clocks():
    d = D.j("E51_clocks.json")
    rows = fs.need(d, "rows", src="E51_clocks.json")
    ivs = fs.need(d, "design", "intervals_s", src="E51_clocks.json")
    words = {10: "10 s", 60: "1 min", 600: "10 min", 3600: "1 h", 21600: "6 h", 86400: "1 day", None: "never"}

    def r(cls, iv):
        g = [x for x in rows if x["class"] == cls and x["scale"] == "lunar" and x["interval_s"] in ((None, "never") if iv is None else (iv,))]
        if len(g) != 1:
            raise SystemExit(f"figure input E51_clocks.json: {len(g)} rows for {cls} at {iv}")
        return g[0]

    fig, axes = fs.figure("full", 66, 1, 2, gridspec_kw={"width_ratios": [1.15, 1.0]})
    ax = axes[0]
    xs = list(range(len(ivs)))
    for i, (cls, word) in enumerate((("crystal", "crystal oscillator"), ("csac", "chip-scale atomic clock"))):
        ys = [fs.finite(r(cls, iv)["one_way_m_p95"], src="E51_clocks.json") for iv in ivs]
        st = fs.series(i)
        ax.plot(xs, ys, color=st["color"], ls=st["ls"], marker=st["marker"], ms=4, label=word, zorder=3)
    noise = float(fs.need(d, "design", "uwb_sigma_m", src="E51_clocks.json"))
    resid = float(fs.need(d, "constants", "tt_sigma_s", src="E51_clocks.json")) * C_LIGHT
    for v, t in ((noise, f"the ranging radio's own noise, {noise:g} m"), (resid, f"the assumed transfer residual, {resid:.0f} m")):
        ax.axhline(v, color=fs.INK2, lw=0.7, ls=(0, (4, 2)), zorder=1)
        ax.text(xs[-1] + 0.3, v * 1.25, t, ha="right", va="bottom", fontsize=7, color=fs.INK2)
    ax.set_yscale("log")
    ax.set_ylim(0.08, 5e9)
    log_ticks(ax, "y", [1, 1e3, 1e6, 1e9], fmt=lambda v: {1: "1 m", 1e3: "1 km", 1e6: "1,000 km", 1e9: "10$^6$ km"}[v])
    ax.set_xticks(xs, [words[iv] for iv in ivs], fontsize=7.4)
    ax.set_xlabel("resynchronisation attempted every")
    ax.set_ylabel("error added to one-way ranging,\n95th percentile (logarithmic)")
    ax.legend(loc="upper left", fontsize=7.3, handlelength=2.0)
    fs.panel_label(ax, "a", text="One-way ranging")
    ax = axes[1]
    guards = [("conflicts_guard_0.01", "guard 0.01 s", fs.RED, "////"), ("conflicts_guard_0.1", "guard 0.1 s (the design)", fs.BLUE, ""),
              ("conflicts_guard_1", "guard 1 s (none at any interval)", fs.GREEN, "....")]
    pairs = r("crystal", ivs[0])["conflict_pairs_checked"]
    for j, (key, word, col, hatch) in enumerate(guards):
        for i, iv in enumerate(ivs):
            v = float(fs.need(r("crystal", iv), key, src="E51_clocks.json"))
            ax.bar(i + (j - 1) * 0.27, v, 0.25, color=col, hatch=hatch, edgecolor="white", lw=0.3, zorder=2, label=word if i == 0 else None)
            if v > 0:
                ax.annotate(f"{v:.0f}", (i + (j - 1) * 0.27, v), xytext=(0, 1.5), textcoords="offset points", ha="center", va="bottom", fontsize=6.8,
                            color=fs.INK2)
    ax.set_xticks(xs, [words[iv] for iv in ivs], fontsize=6.9)
    ax.set_xlabel("resynchronisation attempted every")
    ax.set_ylabel(f"conflicts caused by the crystal's\nclock error, of {pairs:,.0f} pairs")
    ax.set_ylim(0, 29)
    ax.legend(loc="upper left", fontsize=7.3, handlelength=1.4)
    fs.panel_label(ax, "b", text="Reservation conflicts")
    return fs.save(fig, os.path.join(FIG, "fig06_clocks"))


# ---------------------------------------------------------------------------------------------------------
# Figure 7: the shared map
# ---------------------------------------------------------------------------------------------------------
def fig07_map():
    d = D.j("E52_map.json")
    rows = fs.need(d, "rows", src="E52_map.json")
    outs = sorted({x["out_h"] for x in rows})
    words = {1: "1 h", 6: "6 h", 24: "1 day", 72: "3 days", 168: "7 days", 336: "14 days"}
    full = float(fs.need(d, "full_resend_bytes", src="E52_map.json"))
    hf = [row(rows, "E52_map.json", out_h=o, order="hazards_first", rate_kbps=16) for o in outs]
    of = [row(rows, "E52_map.json", out_h=o, order="oldest_first", rate_kbps=16) for o in outs]
    xs = list(range(len(outs)))
    fig, axes = fs.figure("full", 62, 1, 3)
    ax = axes[0]
    ys = [x["bytes_mean"] / 1e6 for x in hf]
    ax.plot(xs, ys, color=fs.BLUE, marker="o", ms=4, zorder=3)
    for xx, y in zip(xs, ys):
        ax.annotate(f"{y:.2f}" if y < 1 else f"{y:.1f}", (xx, y), xytext=(0, 4), textcoords="offset points", ha="center", va="bottom", fontsize=6.8, color=fs.INK2)
    ax.axhline(full / 1e6, color=fs.INK2, lw=0.7, ls=(0, (4, 2)))
    ax.text(xs[-1] + 0.3, full / 1e6 * 0.8, f"a full resend, {full / 1e6:.0f} MB", ha="right", va="top", fontsize=7, color=fs.INK2)
    ax.set_yscale("log")
    ax.set_ylim(0.03, 600)
    log_ticks(ax, "y", [0.1, 1, 10, 100])
    ax.set_ylabel("megabytes to synchronise\n(logarithmic)")
    fs.panel_label(ax, "a", text="Bytes")
    ax = axes[1]
    for i, (rr, word) in enumerate(((hf, "hazards first"), (of, "oldest change first"))):
        st = fs.series(i)
        ax.plot(xs, [x["t_hazards_current_s"] for x in rr], color=st["color"], ls=st["ls"], marker=st["marker"], ms=4, label=word, zorder=3)
    ax.set_yscale("log")
    ax.set_ylim(1, 9000)
    log_ticks(ax, "y", [1, 60, 600, 3600], fmt=lambda v: {1: "1 s", 60: "1 min", 600: "10 min", 3600: "1 h"}[v])
    ax.set_ylabel("until the hazard layer is current\n(logarithmic)")
    ax.legend(loc="lower right", fontsize=7.2, handlelength=2.0)
    fs.panel_label(ax, "b", text="Time, at 16 kbit/s")
    ax = axes[2]
    ys = [x["hits_during_outage_mean"] for x in hf]
    ax.bar(xs, ys, 0.6, color=fs.RED, edgecolor="white", lw=0.3, zorder=2)
    for xx, y in zip(xs, ys):
        ax.annotate(f"{y:.2f}" if y < 1 else f"{y:.1f}", (xx, y), xytext=(0, 1.5), textcoords="offset points", ha="center", va="bottom", fontsize=6.8, color=fs.INK2)
    ax.set_ylabel("hazards driven into\nduring the outage")
    ax.set_ylim(0, max(ys) * 1.15)
    fs.panel_label(ax, "c", text="Stale-map hits")
    for a in axes:
        a.set_xticks(xs, [words.get(o, f"{o:g} h") for o in outs], fontsize=6.6, rotation=35)
        a.set_xlabel("time out of contact")
    return fs.save(fig, os.path.join(FIG, "fig07_map"))


# ---------------------------------------------------------------------------------------------------------
# Figure 8: radio load against fleet size and report rate; airtime by channel case
# ---------------------------------------------------------------------------------------------------------
def fig08_radio():
    rows = e53("rows")
    target = float(e48("targets", "link_kbps_20_robots"))
    ns = sorted({x["rovers"] for x in rows})
    fig, axes = fs.figure("full", 74, 1, 2, gridspec_kw={"width_ratios": [1.0, 1.25]})
    ax = axes[0]
    series = [("on", 10.0, "position at 10 Hz"), ("on", 1.0, "at 1 Hz"), ("on", 0.1, "at 0.1 Hz")]
    for i, (auth, hz, word) in enumerate(series):
        ys = [row(rows, "E53_bitrate.json", geometry="fleet", auth=auth, position_hz=hz, rovers=n)["busiest_link_kbps_p95"] for n in ns]
        st = fs.series(i)
        ax.plot(ns, ys, color=st["color"], ls=st["ls"], marker=st["marker"], ms=3.8, zorder=3)
        ax.annotate(word, (ns[-1], ys[-1]), xytext=(4, 0), textcoords="offset points", fontsize=7, va="center", color=st["color"])
    ax.axhline(target, color=fs.INK2, lw=0.8, ls=(0, (4, 2)), zorder=1)
    ax.text(400, target * 0.9, f"{target:.0f} kbit/s channel", fontsize=7.2, color=fs.INK2, va="top", ha="right")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(4.2, 420)
    log_ticks(ax, "x", ns)
    ax.set_ylim(0.5, 420)
    log_ticks(ax, "y", [1, 10, 100])
    ax.set_xlabel("rovers")
    ax.set_ylabel("load on the busiest link (kbit/s, logarithmic)")
    fs.panel_label(ax, "a", text="Load by fleet size and report rate")
    ax = axes[1]
    air = e48("airtime", "rows")

    def a48(hops, access):
        g = [x for x in air if x["sizes"].startswith("LRIP secured, MAC 8") and x["hops"].startswith(hops) and x["access"].startswith(access)]
        if len(g) != 1:
            raise SystemExit(f"figure input E48_sizing.json: {len(g)} airtime rows for {hops} / {access}")
        return float(g[0]["channel_kbps_needed"])

    hops = float(e48("h10", "carries_20_robots_1hz_on_16_kbps", "hops"))
    cases = [("scheduled by the base, one hop", a48("1", "scheduled")),
             (f"scheduled, hops of the recorded month ({hops:.3f})", a48("measured", "scheduled")),
             ("scheduled, version 0.2 in link frames", float(e53("lrip_v02", "framing_row", "airtime_1hz_scheduled_kbps"))),
             ("scheduled, every report relayed two hops", a48("2", "scheduled")),
             ("slotted random access, hops of the month", a48("measured", "slotted")),
             ("scheduled, all three reports at 1 Hz", float(e53("driving_split", "status_intent_at_1hz", "scheduled_airtime_p95_kbps", "fleet")))]
    n = len(cases)
    for i, (word, v) in enumerate(cases):
        fits = v <= target
        ax.barh(n - 1 - i, v, 0.6, color=fs.BLUE if fits else fs.RED, hatch="" if fits else "////", edgecolor="white", lw=0.3, zorder=2)
        ax.text(30.5, n - 1 - i, f"{v:.1f}", fontsize=7.4, va="center", ha="right", color=fs.INK2)
    ax.axvline(target, color=fs.INK2, lw=0.8, ls=(0, (4, 2)), zorder=3)
    ax.text(target + 0.3, n - 0.42, f"{target:.0f} kbit/s", fontsize=7.2, va="top", ha="left", color=fs.INK2)
    ax.set_yticks([n - 1 - i for i in range(n)], [w for w, _ in cases], fontsize=7.1)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, 31)
    ax.set_ylim(-0.6, n - 0.3)
    ax.set_xlabel("channel rate that 20 robots need (kbit/s)")
    fs.panel_label(ax, "b", text="Does it fit a 16 kbit/s channel?")
    return fs.save(fig, os.path.join(FIG, "fig08_radio"))


# ---------------------------------------------------------------------------------------------------------
# Figure 9: store and forward against drop and retry
# ---------------------------------------------------------------------------------------------------------
def fig09_lostlink():
    d = D.j("E54_dtn.json")
    rows = fs.need(d, "rows", src="E54_dtn.json")
    losses = sorted({x["loss"] for x in rows})
    fig, axes = fs.figure("full", 66, 1, 3, gridspec_kw={"width_ratios": [1.0, 1.0, 0.8]})
    for ax, key, letter, title, ylab in ((axes[0], "award_lost", "a", "Job awards lost", "awards lost in 30 months"),
                                         (axes[1], "grant_lost", "b", "Reservation grants lost", "grants lost (logarithmic above 1)")):
        for j, (proto, word, col, hatch) in enumerate(PROTOS):
            for i, loss in enumerate(losses):
                v = float(row(rows, "E54_dtn.json", loss=float(loss), protocol=proto)[key])
                ax.bar(i + (j - 1) * 0.27, v, 0.25, color=col, hatch=hatch, edgecolor="white", lw=0.3, zorder=2, label=word if i == 0 else None)
                ax.annotate(f"{v:,.0f}", (i + (j - 1) * 0.27, max(v, 0)), xytext=(0, 1.5), textcoords="offset points", ha="center", va="bottom",
                            fontsize=6.6, color=fs.INK2)
        ax.set_xticks(range(len(losses)), [f"{l:.2f}" for l in losses])
        ax.set_xlabel("message loss per hop")
        ax.set_ylabel(ylab)
        fs.panel_label(ax, letter, text=title)
    top = max(float(row(rows, "E54_dtn.json", loss=float(l), protocol="drop_retry")["award_lost"]) for l in losses)
    axes[0].set_ylim(0, top * 1.18)
    axes[1].set_yscale("symlog", linthresh=1.0)
    axes[1].set_ylim(0, 12000)
    axes[1].set_yticks([0, 1, 10, 100, 1000], ["0", "1", "10", "100", "1,000"])
    axes[1].yaxis.set_minor_formatter(fs.matplotlib.ticker.NullFormatter())
    ax = axes[2]
    mid = losses[len(losses) // 2]
    for j, (proto, word, col, hatch) in enumerate(PROTOS):
        v = float(row(rows, "E54_dtn.json", loss=float(mid), protocol=proto)["aoi_mean_s"])
        ax.bar(j, v, 0.6, color=col, hatch=hatch, edgecolor="white", lw=0.3, zorder=2)
        ax.annotate(f"{v / 60:.0f} min" if v >= 120 else f"{v:.1f} s", (j, v), xytext=(0, 1.5), textcoords="offset points", ha="center", va="bottom",
                    fontsize=6.8, color=fs.INK2)
    ax.set_yscale("log")
    ax.set_ylim(1, 40000)
    log_ticks(ax, "y", [1, 60, 3600], fmt=lambda v: {1: "1 s", 60: "1 min", 3600: "1 h"}[v])
    ax.set_xticks([])
    ax.set_xlabel(f"at a loss of {mid:.2f}")
    ax.set_ylabel("mean age of the base's picture")
    fs.panel_label(ax, "c", text="What the base knows")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, [x.replace("\n", " ") for x in l], loc="outside lower center", ncol=3, fontsize=7.4, handlelength=1.6, columnspacing=1.6)
    return fs.save(fig, os.path.join(FIG, "fig09_lostlink"))


# ---------------------------------------------------------------------------------------------------------
# Figure 10: the retry budget, and the lost-link return driven in the engine
# ---------------------------------------------------------------------------------------------------------
def fig10_engine():
    rb = D.j("E54_retry_budget.json")
    hb = fs.need(rb, "h14_by_budget_loss_0.25", src="E54_retry_budget.json")
    pub = fs.need(rb, "published_budget", src="E54_retry_budget.json")
    import re
    pts = {}
    for k, v in hb.items():
        m = re.match(r"(\d+) tries, (\d+) s", k)
        if not m:
            raise SystemExit(f"figure input E54_retry_budget.json: cannot read the budget {k!r}")
        pts[(int(m.group(1)), int(m.group(2)))] = float(v["lost_jobs_drop_retry_per_seed"])
    tries = sorted({t for t, _ in pts})
    gaps = sorted({g for _, g in pts})
    fig, axes = fs.figure("full", 66, 1, 2, gridspec_kw={"width_ratios": [1.0, 1.15]})
    ax = axes[0]
    for i, g in enumerate(gaps):
        st = fs.series(i)
        ys = [pts[(t, g)] for t in tries]
        ax.plot(range(len(tries)), ys, color=st["color"], ls=st["ls"], marker=st["marker"], ms=4, mfc="white", mew=0.9, zorder=3,
                label=f"a try every {g} s")
    ip = tries.index(int(pub["max_tries"]))
    yp = pts[(int(pub["max_tries"]), int(pub["retry_s"]))]
    ax.plot([ip], [yp], "o", color=fs.INK, ms=5.2, zorder=4)
    ax.annotate(f"the budget of the main run:\n{yp:.2f} jobs a seed", (ip, yp), xytext=(-8, -16), textcoords="offset points", fontsize=7, ha="right", va="top",
                color=fs.INK2, arrowprops=dict(arrowstyle="-", lw=0.5, color=fs.MUTED))
    ax.set_yscale("log")
    ax.set_ylim(0.03, 120)
    log_ticks(ax, "y", [0.1, 1, 10, 100])
    ax.set_xticks(range(len(tries)), [str(t) for t in tries])
    ax.set_xlabel("tries before the sender gives up")
    ax.set_ylabel("jobs lost a seed by drop and retry\n(logarithmic)")
    ax.legend(loc="upper right", fontsize=7.3, handlelength=2.0)
    fs.panel_label(ax, "a", text="How early the comparator gives up")
    ax = axes[1]
    eng = D.j("E54_lost_link_engine.json")
    arms = [("unplanned", "Only a loss of link that the\nvehicle did not plan for\n(the rule as stated)", fs.BLUE),
            ("replay_retry", "Every stretch out of the mast's\nview, with one retry\n(the replay's rule)", fs.RED)]
    n = len(arms)
    for i, (key, word, col) in enumerate(arms):
        w = fs.need(eng, "arms", key, "window", src="E54_lost_link_engine.json")
        dd = w["delay_mean_h"]["diff"]
        m, lo, hi = fs.finite(dd["mean"], dd["ci"][0], dd["ci"][1], src="E54_lost_link_engine.json")
        y = n - 1 - i
        ax.plot([lo, hi], [y, y], color=col, lw=fs.LW_INT, zorder=2)
        ax.plot([m], [y], "o", color=col, mfc="white" if lo <= 0 <= hi else col, mew=0.9, ms=4.8, zorder=3)
        ret = w["returns"]["mean"]
        ax.annotate(f"{fs.signed(m, 2)} h; {ret:.1f} returns a seed", (hi, y), xytext=(0, 7), textcoords="offset points", fontsize=7.1, va="bottom",
                    ha="right" if i else "left", color=fs.INK2)
    fs.zero_line(ax)
    ax.set_yticks([n - 1 - i for i in range(n)], [w for _, w, _ in arms], fontsize=7.1)
    ax.set_ylim(-0.6, n - 0.3)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("change in mean delay per delivery (h)")
    fs.panel_label(ax, "b", text="The return driven in the engine")
    return fs.save(fig, os.path.join(FIG, "fig10_engine"))


# ---------------------------------------------------------------------------------------------------------
# Figure 11: does the software fit
# ---------------------------------------------------------------------------------------------------------
def fig11_sizing():
    f, (f_lo, f_hi) = float(e48("flight", "factor")), e48("flight", "factor_range")
    hz = float(e48("targets", "safety_hz"))
    cl = e48("classes")
    p99 = max(float(cl[c]["cpu_safety_check_us"]["p99"]) for c in ("LTV1", "CARGO", "SMALL", "HOPPER"))
    share = [100 * p99 * 1e-6 * x * hz for x in (f, f_lo, f_hi)]
    fig, axes = fs.figure("full", 66, 1, 3, gridspec_kw={"width_ratios": [0.62, 1.25, 1.0]})
    ax = axes[0]
    ax.bar(0, share[0], 0.5, color=fs.BLUE, edgecolor="white", zorder=2)
    ax.plot([0, 0], [share[1], share[2]], color=fs.INK, lw=fs.LW_INT, zorder=3)
    ax.annotate(f"{share[0]:.1f} %", (0, share[2]), xytext=(0, 2), textcoords="offset points", ha="center", va="bottom", fontsize=7.4, color=fs.INK2)
    ax.axhline(100, color=fs.INK2, lw=0.8, ls=(0, (4, 2)))
    ax.text(0.42, 98, "one core", ha="right", va="top", fontsize=7.2, color=fs.INK2)
    ax.set_xlim(-0.45, 0.45)
    ax.set_xticks([0], ["safety check"])
    ax.tick_params(axis="x", length=0)
    ax.set_ylim(0, 110)
    ax.set_ylabel(f"share of one flight core at {hz:.0f} Hz (%)")
    fs.panel_label(ax, "a", text="Safety check")
    ax = axes[1]
    tp = e48("per_robot_round", "timing_passes", "by_multiple")
    names = {"1": "today's fleet\n(8 vehicles)", "4": "four times\n(32)", "8": "eight times\n(64)"}
    for i, m in enumerate(("1", "4", "8")):
        ps = [x / 1000.0 for x in fs.need(tp, m, "flight_p99_ms_by_pass", src="E48_sizing.json")]
        lo, hi = [x / 1000.0 for x in fs.need(tp, m, "flight_p99_ms_over_passes_and_factor_range", src="E48_sizing.json")]
        ax.plot([i, i], [lo, hi], color=fs.MUTED, lw=2.4, solid_capstyle="butt", zorder=2)
        ax.plot([i + d for d in (-0.14, 0, 0.14)][:len(ps)], ps, "o", color=fs.BLUE, ms=4.4, mew=0.8, mfc=fs.BLUE, zorder=3)
        ax.annotate(f"{min(ps):.2f} to {max(ps):.2f} s", (i, hi), xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=7,
                    color=fs.INK2)
    ax.axhline(1.0, color=fs.INK2, lw=0.8, ls=(0, (4, 2)))
    ax.text(-0.42, 1.01, "one-second decision", ha="left", va="bottom", fontsize=7.2, color=fs.INK2)
    ax.set_xticks(range(3), [names[m] for m in ("1", "4", "8")], fontsize=7.2)
    ax.tick_params(axis="x", length=0)
    ax.set_xlim(-0.5, 2.5)
    ax.set_ylim(0, 1.32)
    ax.set_ylabel("one robot's bid, 99th percentile,\nscaled (s)")
    fs.panel_label(ax, "b", text="Bidding")
    ax = axes[2]
    mm = e48("measured_memory", "mb_by_multiple")
    meas = max(float(mm[m]["all_at_once_plus_planner_p99"]) for m in mm)
    est = float(e48("measured_memory", "estimate_mb_for_comparison"))
    flight = float(e48("flight", "memory_mb"))
    items = [("measured on\nthe laptop", meas, fs.BLUE, ""), ("estimated at\nassumed layouts", est, fs.SKY, "////"), ("memory of the\nflight computer", flight, fs.GREY, "....")]
    for i, (word, v, col, hatch) in enumerate(items):
        ax.barh(len(items) - 1 - i, v, 0.55, color=col, hatch=hatch, edgecolor="white", lw=0.3, zorder=2)
        ax.annotate(f"{v:.2f} MB" if v < 10 else f"{v:.0f} MB", (v, len(items) - 1 - i), xytext=(3, 0), textcoords="offset points", fontsize=7.2,
                    va="center", color=fs.INK2)
    ax.set_xscale("log")
    ax.set_xlim(0.05, 6000)
    log_ticks(ax, "x", [0.1, 1, 10, 100])
    ax.set_yticks([len(items) - 1 - i for i in range(len(items))], [w for w, _, _, _ in items], fontsize=7.1)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("megabytes (logarithmic)")
    fs.panel_label(ax, "c", text="On-robot data")
    return fs.save(fig, os.path.join(FIG, "fig11_sizing"))


# ---------------------------------------------------------------------------------------------------------
# Figure 12: each owner against working alone
# ---------------------------------------------------------------------------------------------------------
def fig12_owners():
    cells = D.csv("E46_cells.csv")
    pairs = D.csv("E46_pairs.csv")
    fit = D.j("E46_fit.json")

    def cell(rule, split):
        g = cells[(cells["rule"] == rule) & (cells["split"] == split) & ((cells["k"] - 1.0).abs() < 1e-9) & (cells["q"].abs() < 1e-9)]
        if len(g) != 1:
            raise SystemExit(f"figure input E46_cells.csv: {len(g)} rows for {rule} {split} honest")
        return g.iloc[0].to_dict()

    def alone(split, o):
        g = pairs[(pairs["comparison"] == f"coalition ABC - alone, owner {o} ({split})") & (pairs["metric"] == "profit_usd")]
        if len(g) != 1:
            raise SystemExit(f"figure input E46_pairs.csv: {len(g)} rows for the alone profit of {o} ({split})")
        return float(g.iloc[0]["b_mean"]) / 1e6

    fig, axes = fs.figure("full", 76, 1, 2, gridspec_kw={"width_ratios": [1.0, 1.3]})
    ax = axes[0]
    none, posted = cell("none", "3eq"), cell("posted", "3eq")
    kinds = [("alone", lambda o: alone("3eq", o), fs.RED, "////"), ("pooled, no payments", lambda o: float(none[f"profit_{o}_musd"]), fs.BLUE, ""),
             ("Shapley value in the pool", lambda o: float(posted[f"profit_{o}_musd"]), fs.GREEN, "....")]
    for j, (word, fn, col, hatch) in enumerate(kinds):
        for i, o in enumerate("ABC"):
            v = fs.finite(fn(o), src="E46 owner profits")
            ax.bar(i + (j - 1) * 0.27, v, 0.25, color=col, hatch=hatch, edgecolor="white", lw=0.3, zorder=2, label=word if i == 0 else None)
            ax.annotate(f"{fs.signed(v, 0)}", (i + (j - 1) * 0.27, v), xytext=(0, 2 if v >= 0 else -2), textcoords="offset points", ha="center",
                        va="bottom" if v >= 0 else "top", fontsize=6.5, color=fs.INK2, rotation=90)
    fs.zero_line(ax, orient="h")
    ax.set_xticks(range(3), ["Owner A", "Owner B", "Owner C\n(no cargo rover)"])
    ax.tick_params(axis="x", length=0)
    ax.set_ylim(-900, 190)
    ax.set_ylabel("mean profit (M USD a year)")
    ax.legend(loc="lower left", fontsize=7.2, handlelength=1.4)
    fs.panel_label(ax, "a", text="Profit by owner, equal shares")
    ax = axes[1]
    splits = [("3eq", "equal shares", fs.BLUE, "o"), ("3uneq", "shares of 50, 35 and 15 %", fs.ORANGE, "D")]
    order = [("AB", "A"), ("AB", "B"), ("AC", "A"), ("AC", "C"), ("BC", "B"), ("BC", "C"), ("ABC", "A"), ("ABC", "B"), ("ABC", "C")]
    n = len(order)
    for j, (sp, word, col, mk) in enumerate(splits):
        rws = fs.need(fit, "H5", sp, "clause3", "rows", src="E46_fit.json")
        for i, (co, o) in enumerate(order):
            x = row(rws, "E46_fit.json", coalition=co, owner=o)
            m, lo, hi = [v / 1e6 for v in fs.finite(x["mean"], x["lo"], x["hi"], src="E46_fit.json")]
            y = n - 1 - i + (0.5 - j) * 0.3
            ax.plot([lo, hi], [y, y], color=col, lw=fs.LW_INT, zorder=2)
            ax.plot([m], [y], mk, color=col, mfc=col if lo > 0 else "white", mew=0.9, ms=4.2, zorder=3, label=word if i == 0 else None)
    fs.zero_line(ax)
    for yy in (2.5, 4.5, 6.5):
        ax.axhline(yy, color=fs.RULE, lw=0.5, zorder=0)
    ax.set_yticks([n - 1 - i for i in range(n)], [f"{o} in {'+'.join(co)}" for co, o in order], fontsize=7.2)
    ax.set_ylim(-0.6, n - 0.4)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(-20, 540)
    ax.set_xlabel("Shapley value minus profit alone (M USD a year)")
    ax.legend(loc="upper right", fontsize=7.2, handlelength=1.0)
    fs.panel_label(ax, "b", text="Gain over working alone, by coalition")
    return fs.save(fig, os.path.join(FIG, "fig12_owners"))


# ---------------------------------------------------------------------------------------------------------
# Figure 13: the money: budget, manipulation, value of time
# ---------------------------------------------------------------------------------------------------------
def fig13_money():
    fit = D.j("E46_fit.json")
    vot = D.j("E46_vot_sweep.json")
    splits = [("3eq", "equal shares", fs.BLUE, "o"), ("3uneq", "50, 35, 15 %", fs.ORANGE, "D")]
    rules = [("first", "first price"), ("second", "second price\n(per item)")]
    fig, axes = fs.figure("full", 70, 1, 3, gridspec_kw={"width_ratios": [1.0, 1.15, 1.0]})
    ax = axes[0]
    for j, (sp, word, col, mk) in enumerate(splits):
        for i, (rule, rword) in enumerate(rules):
            b = fs.need(fit, "budget", rule, sp, src="E46_fit.json")
            m, lo, hi = [v / 1e6 for v in fs.finite(b["mean"], b["lo"], b["hi"], src="E46_fit.json")]
            x = i + (j - 0.5) * 0.3
            ax.plot([x, x], [lo, hi], color=col, lw=fs.LW_INT, zorder=2)
            ax.plot([x], [m], mk, color=col, mfc=col if hi < 0 else "white", mew=0.9, ms=4.4, zorder=3, label=word if i == 0 else None)
            ax.annotate(f"{fs.signed(m, 1)}", (x, lo), xytext=(3 if j else -3, -3), textcoords="offset points", ha="left" if j else "right", va="top",
                        fontsize=6.9, color=fs.INK2)
    fs.zero_line(ax, orient="h")
    ax.text(1.45, 0.25, "posted price, no payments: 0", ha="right", va="bottom", fontsize=6.9, color=fs.INK2)
    ax.set_xticks(range(len(rules)), [w for _, w in rules], fontsize=7.2)
    ax.tick_params(axis="x", length=0)
    ax.set_xlim(-0.5, 1.5)
    ax.set_ylim(-18, 2)
    ax.set_ylabel("operator's budget (M USD a year)")
    ax.legend(loc="lower left", fontsize=7.1, handlelength=1.0)
    fs.panel_label(ax, "a", text="Who pays the gap")
    ax = axes[1]
    for j, (sp, word, col, mk) in enumerate(splits):
        for i, (rule, rword) in enumerate(rules):
            g = fs.need(fit, "max_gain", rule, sp, src="E46_fit.json")
            m, lo, hi = [v / 1e6 for v in fs.finite(g["gain"], g["lo"], g["hi"], src="E46_fit.json")]
            x = i + (j - 0.5) * 0.36
            ax.plot([x, x], [lo, hi], color=col, lw=fs.LW_INT, zorder=2)
            ax.plot([x], [m], mk, color=col, mfc="white" if lo <= 0 <= hi else col, mew=0.9, ms=4.4, zorder=3)
            ax.annotate(f"{g['owner']} ×{g['k']:g}", (x, hi), xytext=(0, 2), textcoords="offset points", ha="center", va="bottom", fontsize=6.8,
                        color=fs.INK2)
            c = fs.need(fit, "exploratory", "allocation_fixed_gain", rule, sp, src="E46_fit.json")
            ax.plot([x + 0.1, x + 0.1], [c["lo"] / 1e6, c["hi"] / 1e6], color=fs.INK, lw=fs.LW_INT, zorder=2)
            ax.plot([x + 0.1], [c["gain"] / 1e6], "_", color=fs.INK, ms=5, mew=1.4, zorder=4)
    fs.zero_line(ax, orient="h")
    ax.set_xticks(range(len(rules)), [w for _, w in rules], fontsize=7.2)
    ax.tick_params(axis="x", length=0)
    ax.set_xlim(-0.5, 1.5)
    ax.set_ylim(-15, 27)
    ax.set_ylabel("largest gain from scaling bids (M USD a year)")
    ax.text(0.02, 0.03, "black: the cash part,\nallocation held fixed;\nletter: owner, × factor", transform=ax.transAxes, fontsize=6.7, color=fs.INK2, va="bottom",
            linespacing=1.05)
    fs.panel_label(ax, "b", text="What misreporting gains")
    ax = axes[2]
    levels = sorted(fs.need(vot, "levels", src="E46_vot_sweep.json"))
    key = lambda x: "x" + (str(int(x)) if float(x).is_integer() else str(x))
    for j, (sp, word, col, mk) in enumerate(splits):
        ys = [fs.finite(fs.need(vot, "clause3", key(x), sp, "efficiency_loss_vs_oracle_pct_mean", src="E46_vot_sweep.json"), src="E46_vot_sweep.json")
              for x in levels]
        st = fs.series(j)
        ax.plot(range(len(levels)), ys, color=col, ls=st["ls"], marker=mk, ms=4, zorder=3, label=word)
        ax.annotate(f"{ys[-1]:.0f} %", (len(levels) - 1, ys[-1]), xytext=(-4, 2), textcoords="offset points", fontsize=6.9, ha="right", va="bottom", color=col)
    fs.zero_line(ax, orient="h")
    ax.set_xticks(range(len(levels)), [f"{x:g}" for x in levels])
    ax.set_xlabel("value of time, as a multiple\nof the scenario's")
    ax.set_ylabel("system cost above the reference (%)")
    ax.set_ylim(-20, 250)
    fs.panel_label(ax, "c", text="Against the reference")
    return fs.save(fig, os.path.join(FIG, "fig13_money"))


# ---------------------------------------------------------------------------------------------------------
# Figure 14: six dispatch rules on scenarios built from NASA's Moon Base numbers
# ---------------------------------------------------------------------------------------------------------
def fig14_nasa():
    d = D.j("E63_moon_base.json")
    cells = fs.need(d, "cells", src="E63_moon_base.json")
    packs = [("MB-1", "First phase (2028)"), ("MB-2", "Second phase (2031)"), ("MB-3", "Third phase (2035)")]
    rules = [("inhouse", "In-house fleets", fs.RED, "s"), ("random", "Random allocation", fs.ORANGE, "D"),
             ("pooled_greedy", "Pooled, greedy", fs.BLUE, "o"), ("batched", "Pooled, batched assignment", fs.BLUE, "o"),
             ("marketplace", "Marketplace", fs.GREEN, "^"), ("bound", "Twelve haulers, no faults (bound)", fs.INK, "o")]
    fig, axes = fs.figure("full", 62, 1, 3, sharey=True, gridspec_kw={"wspace": 0.05})
    n = len(rules)
    for ax, (pk, word) in zip(axes, packs):
        for i, (rule, rword, col, mk) in enumerate(rules):
            c = row(cells, "E63_moon_base.json", pack=pk, rule=rule)
            x = fs.need(c, "urgent_delay_cens_h", src="E63_moon_base.json")
            m, lo, hi = fs.finite(x["mean"], x["lo"], x["hi"], src="E63_moon_base.json")
            y = n - 1 - i
            ax.plot([lo, hi], [y, y], color=col, lw=fs.LW_INT, zorder=2)
            ax.plot([m], [y], mk, color=col, mfc="white" if rule == "bound" else col, mew=0.9, ms=4.6, zorder=3)
            ax.annotate(f"{m:.1f}", (m, y), xytext=(0, 4.5), textcoords="offset points", ha="center", va="bottom", fontsize=6.9, color=fs.INK2)
        ax.set_xlim(5, 70)
        ax.set_ylim(-0.6, n - 0.25)
        ax.grid(axis="x", color=fs.RULE, lw=0.4)
        ax.set_title(word, fontsize=8.5, pad=3)
        ax.tick_params(axis="y", length=0)
    axes[0].set_yticks([n - 1 - i for i in range(n)], [w for _, w, _, _ in rules], fontsize=7.3)
    axes[1].set_xlabel("mean delay of urgent cargo (h)")
    return fs.save(fig, os.path.join(FIG, "fig14_nasa"))


FIGURES = {"fig01": fig01_inside, "fig02": fig02_setting, "fig03": fig03_stack, "fig04": fig04_position, "fig05": fig05_readings,
           "fig06": fig06_clocks, "fig07": fig07_map, "fig08": fig08_radio, "fig09": fig09_lostlink, "fig10": fig10_engine,
           "fig11": fig11_sizing, "fig12": fig12_owners, "fig13": fig13_money, "fig14": fig14_nasa}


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
