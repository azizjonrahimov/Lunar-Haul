"""The figures of the P1 article ("Working together without Earth"), drawn from the results files.

    python paper/p1/article/figures.py [fig04 fig07 ...]      # no argument: every figure

Writes paper/p1/article/fig/<name>.svg (text kept as text) and <name>.png. Every plotted value is read from a
results file; the script stops if a file, a row or a key is missing (paper/figstyle.py: load_json, need, one_row).
No number is typed here: the only literals are which rows to read, labels, sizes and colours.

Sources (all read-only):
  results/table_E40_regimes.csv, table_E40_pairs.csv, E40_fit.json      the main comparison and the team lifts
  results/table_E41_pairs.csv                                           message loss
  results/B117a_oracle_rally.json, B117b_depth_loss0.json, B117c_bid_ablation.json      the three controls
  results/E53_bitrate.json, E53_table_v02.csv, E54_dtn.json             the protocol's bytes and the replay
  data/comms/connecting_ridge/earth_link-v1-samples.json.gz, data/terrain/connecting_ridge/{hillshade_20m.png,meta.json}
"""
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

M = "atc_urgent_wait_mean_cens_h"
C_ALONE, C_EARTH, C_MOON, C_REF, C_LEARN, C_CTRL = fs.RED, fs.ORANGE, fs.BLUE, fs.INK, fs.GREEN, fs.PURPLE
LOADS = (10, 30, 60)
# the regimes in plain words (the codes of the results files stay in the files)
REGIMES = [
    ("A_EARTH strict", "Owners alone: from Earth, stops at blackouts", C_ALONE, "s"),
    ("A_EARTH plan_ahead", "Owners alone: from Earth, plans uploaded", C_ALONE, "s"),
    ("A_EARTH full coverage", "Owners alone: Earth always in view", C_ALONE, "s"),
    ("A_MOON", "Owners alone: decided on the Moon", C_ALONE, "s"),
    ("B_EARTH strict", "Pooled: from Earth, stops at blackouts", C_EARTH, "D"),
    ("B_EARTH plan_ahead", "Pooled: from Earth, plans uploaded", C_EARTH, "D"),
    ("B_EARTH_RELAY 0.8", "Pooled: from Earth, relay up 80 % of the time", C_EARTH, "D"),
    ("B_EARTH_RELAY 1.0", "Pooled: from Earth, relay always up", C_EARTH, "D"),
    ("C_LEADER", "Pooled: leader at the base", C_MOON, "o"),
    ("C_AUCTION", "Pooled: the robots' auction", C_MOON, "o"),
    ("C_LEARNED_MLP", "Pooled: auction, learned network bids", C_LEARN, "^"),
    ("C_LEARNED_LIN", "Pooled: auction, learned linear bids", C_LEARN, "^"),
    ("O_ORACLE", "Full-information marketplace (reference)", C_REF, "o"),
]
WEIGHT_WORDS = {"job_h": "planned hours of the job", "age_d": "age of the item", "prio": "priority",
                "mass_frac": "load as a share of capacity", "approach_h": "hours to drive to the pad",
                "battery": "battery charge", "dark_or_low": "hours until dark or low battery",
                "link_base": "in the mast's part of the network", "heard": "robots heard",
                "queue": "claims the robot holds", "bundle_n": "items in the bundle",
                "slack_d": "slack to the item's target time", "landing": "hours until the next landing"}
SITE_WORDS = {"BASE": "Base and mast", "DEPOT": "Depot", "POWER": "Power plant", "CONSTR": "Construction site",
              "ISRU": "Oxygen plant", "SCI_1": "Science site", "PSR": "Shadowed crater", "PAD_A@1": "Pad A",
              "PAD_B@1": "Pad B"}


def res(name):
    return os.path.join(RES, name)


class Data:
    """The results files, loaded once and on demand."""

    def __init__(self):
        self._c = {}

    def get(self, name, loader):
        if name not in self._c:
            self._c[name] = loader(res(name))
        return self._c[name]

    @property
    def pairs(self):
        return self.get("table_E40_pairs.csv", fs.load_csv)

    @property
    def regimes(self):
        return self.get("table_E40_regimes.csv", fs.load_csv)

    @property
    def fit(self):
        return self.get("E40_fit.json", fs.load_json)

    @property
    def p41(self):
        return self.get("table_E41_pairs.csv", fs.load_csv)

    def pair(self, comparison, load, metric=None):
        """The valid row of table_E40_pairs.csv for a comparison at a load (and a metric, where a comparison has
        several); the row must be unique."""
        d = self.pairs
        d = d[(d["comparison"] == comparison) & (d["load"] == load) & d["valid"].astype(bool)]
        if metric:
            d = d[d["metric"] == metric]
        if len(d) != 1:
            raise SystemExit(f"table_E40_pairs.csv: {len(d)} valid rows for {comparison!r} at load {load} ({metric})")
        r = d.iloc[0].to_dict()
        fs.finite(r["mean"], r["lo"], r["hi"], src="table_E40_pairs.csv " + comparison)
        if int(r["n"]) < 1:
            raise SystemExit(f"table_E40_pairs.csv: {comparison!r} at load {load} has no runs")
        return r

    def pair41(self, comparison, metric=M):
        d = self.p41
        d = d[(d["comparison"] == comparison) & (d["metric"] == metric)]
        if len(d) != 1:
            raise SystemExit(f"table_E41_pairs.csv: {len(d)} rows for {comparison!r} ({metric})")
        r = d.iloc[0].to_dict()
        fs.finite(r["mean"], r["lo"], r["hi"], src="table_E41_pairs.csv " + comparison)
        return r

    def regime(self, label, load):
        d = self.regimes
        d = d[(d["label"] == label) & (d["load"] == load)]
        if len(d) != 1:
            return None
        r = d.iloc[0].to_dict()
        # an Earth-independent regime gives the same run in every start year: its block-one mean is the one shown
        suffix = "_v1" if bool(r["earth_independent"]) else ""
        return {k: r[k + suffix] for k in (M, "delivered_kg", "backlog_kg", "atc_urgent_within24_share")}

    def e42(self, label):
        return fs.need(self.fit, "E42", "cells", label, src="E40_fit.json")


D = Data()


# ---------------------------------------------------------------------------------------------------------
# Figure 1: the system (schematic)
# ---------------------------------------------------------------------------------------------------------
def fig01_system():
    vis = fs.need(D.fit, "hypotheses", "H2", "30", "visibility", src="E40_fit.json")
    vmin, vmax = 100 * min(vis.values()), 100 * max(vis.values())
    W, H = fs.TEXT_W_MM, 96.0
    fig, ax = fs.canvas("full", H)
    # Earth band
    fs.box(ax, 2, 70, W - 4, 24, fc="#f3f6fa", ec=fs.RULE, lw=0.6, round_mm=2)
    fs.note(ax, 5, 91.2, "EARTH", fs=8, weight="bold")
    fs.note(ax, 19, 91.2, f"in view of the base {vmin:.0f} to {vmax:.0f} % of a year, in windows of days", fs=7.5)
    for k, (name, c) in enumerate((("Owner A\ncontrol room", fs.BLUE), ("Owner B\ncontrol room", fs.GREEN),
                                   ("Owner C\ncontrol room", fs.PURPLE))):
        fs.box(ax, 6 + k * 27, 74, 24, 12, name, ec=c, lw=1.0, fs=7.5)
    fs.box(ax, 96, 74, 34, 12, "One pooled dispatcher\n(shared marketplace)", ec=fs.INK, lw=1.0, fs=7.5)
    fs.badge(ax, 135, 80, "1")
    fs.note(ax, 139.5, 80, "decide\non Earth", fs=7.5)
    # the link
    fs.arrow(ax, (72, 70), (72, 44.5), color=fs.INK2, ls=(0, (4, 2)), both=True, lw=0.9)
    fs.note(ax, 69.5, 62, "direct link: only while Earth is\nabove the terrain horizon", fs=7.5, ha="right")
    fs.arrow(ax, (113, 74), (113, 65), color=fs.INK2, lw=0.7, style="-")
    fs.box(ax, 102, 59, 22, 6, "relay orbiter", ec=fs.INK2, lw=0.7, fs=7.2, ls=(0, (2, 1.5)))
    fs.arrow(ax, (104, 59), (75, 45), color=fs.INK2, ls=(0, (1.5, 1.5)), lw=0.8)
    fs.note(ax, 126, 62, "optional: up 80 % of\nthe time, or always", fs=7.2)
    # Moon band
    fs.box(ax, 2, 2, W - 4, 54, fc="#f6f4ef", ec=fs.RULE, lw=0.6, round_mm=2)
    fs.note(ax, 5, 5.2, "MOON", fs=8, weight="bold")
    fs.note(ax, 18, 5.2, "Connecting Ridge base: a radio link exists only along a line of sight over the terrain", fs=7.5)
    ground = [(4, 14), (20, 15.5), (38, 14.5), (58, 17), (72, 22), (86, 18), (104, 14), (124, 15.5), (140, 13), (156, 14)]
    ax.plot([q[0] for q in ground], [q[1] for q in ground], color=fs.MUTED, lw=0.9, zorder=1)
    # base and mast
    fs.mast(ax, 72, 22, h=22)
    fs.note(ax, 70, 34, "10 m mast", fs=7, ha="right")
    fs.box(ax, 76, 23, 19, 8, "base computer\n(elected leader)", ec=fs.INK, lw=0.8, fs=7)
    fs.badge(ax, 99, 27, "2")
    # pad and lander with cargo
    ax.add_patch(fs.Polygon([[8, 15.2], [14, 15.2], [13, 23], [9, 23]], closed=True, fc="white", ec=fs.INK, lw=0.7, zorder=3))
    ax.plot([7, 9], [14.6, 17], color=fs.INK, lw=0.7)
    ax.plot([15, 13], [14.9, 17], color=fs.INK, lw=0.7)
    fs.note(ax, 11, 24.5, "lander\nat a pad", fs=7, ha="center", va="bottom")
    for k in range(3):
        ax.add_patch(fs.Rectangle((17 + 3.1 * k, 15.7), 2.5, 2.3, fc="#d8d2c4", ec=fs.INK, lw=0.5, zorder=3))
    fs.note(ax, 17, 12.4, "cargo of three owners", fs=7, ha="center", va="top")
    # rovers of three owners
    ra1, ra2 = (38, 19.0), (55, 21.0)
    rb1, rb2 = (107, 17.6), (123, 18.8)
    rc1, rc2 = (139, 17.0), (150, 16.6)
    fs.rover(ax, *ra1, color=fs.BLUE)
    fs.rover(ax, *ra2, s=0.8, color=fs.BLUE)
    fs.rover(ax, *rb1, color=fs.GREEN)
    fs.rover(ax, *rb2, s=0.8, color=fs.GREEN)
    fs.rover(ax, *rc1, s=0.62, color=fs.PURPLE)
    fs.rover(ax, *rc2, s=0.62, color=fs.PURPLE)
    fs.note(ax, 38, 12.6, "cargo rover\n(owner A)", fs=7, ha="center", va="top")
    fs.note(ax, 55, 12.6, "crew rover\n(owner A)", fs=7, ha="center", va="top")
    fs.note(ax, 107, 12.6, "cargo rover\n(owner B)", fs=7, ha="center", va="top")
    fs.note(ax, 123, 12.6, "crew rover\n(owner B)", fs=7, ha="center", va="top")
    fs.note(ax, 145, 12.6, "small rovers and\nhoppers (owner C)", fs=7, ha="center", va="top")
    # radio links (line of sight) between antennas and to the mast
    top = (72, 44)
    ant = lambda r, s_=1.0: (r[0] + 2.2 * s_, r[1] + 3.8 * s_)
    a1, a2, b1, b2, c1 = ant(ra1), ant(ra2, 0.8), ant(rb1), ant(rb2, 0.8), ant(rc1, 0.62)
    for q in (a1, a2, b1):
        ax.plot([q[0], top[0]], [q[1], top[1]], color=C_MOON, lw=0.7, ls=(0, (3, 1.5)), zorder=2)
    for q, r in ((a1, a2), (b1, b2), (b2, c1)):
        ax.plot([q[0], r[0]], [q[1], r[1]], color=C_MOON, lw=0.7, ls=(0, (3, 1.5)), zorder=2)
    fs.note(ax, 156, 22.5, "no line of sight:\nnobody hears it", fs=7, ha="right", va="bottom", style="italic")
    # the auction
    fs.box(ax, 22, 36, 38, 13, "", ec=C_MOON, lw=0.9, fc="white")
    fs.note(ax, 41, 46.2, "job auction among the robots", fs=7.5, ha="center", weight="bold", color=fs.INK)
    fs.note(ax, 41, 40.6, "announce a job, bid, award;\npairs of any owners lift together", fs=7.2, ha="center")
    fs.badge(ax, 18.5, 42.5, "3")
    fs.arrow(ax, (41, 36), (41, 25.5), color=C_MOON, lw=0.7, both=True)
    # key
    fs.note(ax, 104, 50.5, "Where the decision is made", fs=7.5, weight="bold", color=fs.INK)
    fs.note(ax, 104, 46.6, "1  on Earth: by each owner alone, or pooled", fs=7.3)
    fs.note(ax, 104, 43.2, "2  at the base, by an elected leader", fs=7.3)
    fs.note(ax, 104, 39.8, "3  on the robots, by an auction", fs=7.3)
    ax.plot([104, 110], [35.6, 35.6], color=C_MOON, lw=0.7, ls=(0, (3, 1.5)))
    fs.note(ax, 112, 35.6, "radio link (line of sight, lossy)", fs=7.3)
    return fs.save(fig, os.path.join(FIG, "fig01_system"))


# ---------------------------------------------------------------------------------------------------------
# Figure 2: the setting: the routes on the terrain, what the mast sees, and when Earth is in view
# ---------------------------------------------------------------------------------------------------------
def fig02_setting():
    from PIL import Image
    from lunarsim.comms import decode_windows
    tdir = os.path.join(ROOT, "data", "terrain", "connecting_ridge")
    meta = fs.load_json(os.path.join(tdir, "meta.json"))
    px = float(fs.need(meta, "layers", "hillshade_20m", "px_m", src="meta.json"))
    size = fs.need(meta, "size_m", src="meta.json")
    path = os.path.join(ROOT, "data", "comms", "connecting_ridge", "earth_link-v1-samples.json.gz")
    if not os.path.exists(path):
        raise SystemExit(f"figure input missing: {path}")
    with gzip.open(path, "rt", encoding="utf-8") as f:
        S = json.load(f)
    samples, legs = fs.need(S, "samples", src=path), fs.need(S, "legs", src=path)
    ids = {s.get("id"): k for k, s in enumerate(samples) if s.get("id")}
    for k in SITE_WORDS:
        if k not in ids:
            raise SystemExit(f"{path}: no sample named {k}")
    bx, by = samples[ids["BASE"]]["xy_m"]
    on_route = set()
    lines = []
    for name, idx in legs.items():
        a, b = name.split("->")
        if a in SITE_WORDS and b in SITE_WORDS:
            on_route.update(idx)
            lines.append([samples[i]["xy_m"] for i in idx])
    pts = np.array([samples[i]["xy_m"] for i in sorted(on_route)], float)
    los = np.array([bool(samples[i]["mast_los"]) for i in sorted(on_route)])
    hill = np.asarray(Image.open(os.path.join(tdir, fs.need(meta, "layers", "hillshade_20m", "file", src="meta.json"))))
    pad = 450.0
    x0, x1 = pts[:, 0].min() - pad, pts[:, 0].max() + pad
    y0, y1 = pts[:, 1].min() - pad, pts[:, 1].max() + pad
    c0, c1 = int(x0 / px), int(np.ceil(x1 / px))
    r0, r1 = int((size[1] - y1) / px), int(np.ceil((size[1] - y0) / px))
    crop = hill[r0:r1, c0:c1]
    ext = [(c0 * px - bx) / 1000, (c1 * px - bx) / 1000, (size[1] - r1 * px - by) / 1000, (size[1] - r0 * px - by) / 1000]

    fig = fs.plt.figure(figsize=(fs.TEXT_W_MM * fs.MM, 80 * fs.MM), layout="constrained")
    gs = fig.add_gridspec(2, 2, width_ratios=[2.0, 1.0], height_ratios=[0.8, 1])
    ax = fig.add_subplot(gs[:, 0])
    ax.imshow(crop, cmap="gray", extent=ext, vmin=0, vmax=255, alpha=0.62, interpolation="bilinear", zorder=0)
    for ln in lines:
        a = (np.array(ln, float) - [bx, by]) / 1000
        ax.plot(a[:, 0], a[:, 1], color="white", lw=1.6, zorder=1, solid_capstyle="round")
    q = (pts - [bx, by]) / 1000
    ax.scatter(q[~los, 0], q[~los, 1], s=3.2, color=C_EARTH, lw=0, zorder=2)
    ax.scatter(q[los, 0], q[los, 1], s=3.2, color=C_MOON, lw=0, zorder=3)
    order = ["BASE", "DEPOT", "CONSTR", "POWER", "PAD_A@1", "PAD_B@1", "ISRU", "SCI_1", "PSR"]
    for n_, k in enumerate(order, 1):
        x, y = (np.array(samples[ids[k]]["xy_m"], float) - [bx, by]) / 1000
        ax.plot([x], [y], "s" if k.startswith("PAD") else "o", ms=7.6, mfc="white", mec=fs.INK, mew=0.8, zorder=5)
        ax.text(x, y, str(n_), fontsize=6.4, fontweight="bold", ha="center", va="center_baseline", color=fs.INK, zorder=6)
    key = [f"{n_}  {SITE_WORDS[k]}" for n_, k in enumerate(order, 1)]
    ky = ext[2] + 1.02
    for col, part in ((ext[1] - 2.55, key[:5]), (ext[1] - 1.2, key[5:])):
        ax.text(col, ky, "\n".join(part), fontsize=7.1, va="top", ha="left", linespacing=1.15, zorder=6,
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85))
    ax.set_xlabel("km east of the base (grid)")
    ax.set_ylabel("km north of the base (grid)")
    ax.set_aspect("equal")
    ax.set_xlim(ext[0], ext[1])
    ax.set_ylim(ext[2], ext[3])
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(True)
    n_los = int(los.sum())
    ax.text(ext[0] + 0.08, ext[3] - 0.08, f"the mast sees a rover at {n_los} of {len(los)} route points", fontsize=7.2,
            va="top", ha="left", color=fs.INK, zorder=6, bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85))
    fs.panel_label(ax, "a", text="Routes on the terrain, and what the base mast sees")

    # Earth in view: one year, hour by hour, for the base and the oxygen plant
    n_h = int(fs.need(S, "time", "n", src=path))
    step_min = float(fs.need(S, "time", "step_min", src=path))
    year_h = int(round(365 * 24 * 60 / step_min))
    crit = fs.need(S, "criteria", src=path).index("any_part")
    axb = fig.add_subplot(gs[0, 1])
    rows = [("BASE", "Base"), ("ISRU", "Oxygen plant")]
    for j, (k, word) in enumerate(rows):
        w = decode_windows(S["series"][samples[ids[k]]["w"][crit]])
        w = np.asarray(w).reshape(-1, 2)
        yy = len(rows) - 1 - j
        axb.broken_barh([(0, year_h * step_min / 1440)], (yy - 0.3, 0.6), facecolors="#e4e4e4", lw=0)
        bars = [(s * step_min / 1440, (min(e, year_h) - s) * step_min / 1440) for s, e in w if s < year_h]
        if bars:
            axb.broken_barh(bars, (yy - 0.3, 0.6), facecolors=C_MOON, lw=0)
        share = sum(b[1] for b in bars) / (year_h * step_min / 1440)
        axb.text(367, yy, f"{100 * share:.0f} %", va="center", ha="left", fontsize=7.5, color=fs.INK2)
    axb.set_yticks([1, 0], [r[1] for r in rows])
    axb.tick_params(axis="y", length=0)
    axb.set_xlim(0, 365)
    axb.set_ylim(-0.6, 1.6)
    axb.set_xlabel(f"day of {fs.need(S, 'time', 'start_utc', src=path)[:4]}")
    for sp in ("left",):
        axb.spines[sp].set_visible(False)
    fs.panel_label(axb, "b", text="Earth in view (blue), one year")
    if n_h < year_h:
        raise SystemExit(f"{path}: the series is shorter than one year")

    # share of the year with Earth in view, by start year of the runs
    vis = fs.need(D.fit, "hypotheses", "H2", "30", "visibility", src="E40_fit.json")
    low = [str(y) for y in fs.need(D.fit, "hypotheses", "H2", "30", "low_visibility_years", src="E40_fit.json")]
    axc = fig.add_subplot(gs[1, 1])
    yrs = sorted(vis)
    vals = [100 * vis[y] for y in yrs]
    raised = False
    for k, (y, v) in enumerate(zip(yrs, vals)):
        c = C_EARTH if y in low else fs.GREY
        axc.plot([k, k], [min(vals) - 3, v], color=c, lw=0.8, zorder=1)
        axc.plot([k], [v], "D" if y in low else "o", color=c, ms=4.4, mew=0, zorder=2)
        high = k > 0 and abs(v - vals[k - 1]) < 1.5 and not raised      # a neighbour at the same height: go above it
        raised = high
        axc.annotate(f"{v:.1f}", (k, v), xytext=(0, 11 if high else 4), textcoords="offset points", ha="center",
                     fontsize=6.8, color=fs.INK2)
    axc.set_xticks(range(len(yrs)), [f"'{y[2:]}" for y in yrs])
    axc.tick_params(axis="x", length=0)
    axc.set_xlim(-0.6, len(yrs) - 0.4)
    axc.set_ylim(min(vals) - 3, max(vals) + 5.5)
    axc.set_ylabel("Earth in view (%)")
    axc.set_xlabel(f"start year ({yrs[0]} to {yrs[-1]})")
    fs.panel_label(axc, "c", text="By start year of a run")
    return fs.save(fig, os.path.join(FIG, "fig02_setting"))


# ---------------------------------------------------------------------------------------------------------
# Figure 3: one job through the message set (schematic; sizes read from the codec's results file)
# ---------------------------------------------------------------------------------------------------------
def fig03_sequence():
    e53 = fs.load_json(res("E53_bitrate.json"))
    sizes = fs.need(e53, "lrip_v02", "sizes_v0.2", src="E53_bitrate.json")
    par = fs.need(fs.load_json(res("E54_dtn.json")), "parameters", src="E54_dtn.json")
    b = lambda m: int(fs.need(sizes, m, "default", src="E53_bitrate.json sizes_v0.2"))
    signed = lambda m: b(m) == int(fs.need(sizes, m, "signed", src="E53_bitrate.json sizes_v0.2"))
    W, H = fs.TEXT_W_MM, 106.5
    fig, ax = fs.canvas("full", H)
    lanes = [(24, "Base computer\n(at the mast)", fs.INK), (78, "Rover of owner A\n(wins the job)", fs.BLUE),
             (128, "Rover of owner B\n(loses the bid)", fs.GREEN)]
    for x, name, c in lanes:
        fs.box(ax, x - 15, H - 12, 30, 10, name, ec=c, lw=1.0, fs=7.5)
        ax.plot([x, x], [9, H - 12], color=c, lw=0.7, ls=(0, (1, 2)), zorder=1)
    xb, xa, xo = 24, 78, 128
    y = H - 18

    def msg(p, q, name, yy, col=fs.INK2, ls="-", extra=""):
        lab = f"{name}  {b(name)} B" + ("  signed" if signed(name) else "") + extra
        fs.arrow(ax, (p, yy), (q, yy), lab, color=col, ls=ls, fs=7.3, dy=0.5, text_color=fs.INK)

    def phase(yy, text):
        fs.note(ax, 2.5, yy, text, fs=7.2, style="italic", va="center")

    msg(xb, xo, "TASK_ANNOUNCE", y, extra="  (published)")
    y -= 7.5
    msg(xa, xb, "TASK_BID", y, col=fs.BLUE)
    y -= 6
    msg(xo, xb + 0.01, "TASK_BID", y, col=fs.GREEN)
    y -= 7.5
    msg(xb, xa, "TASK_AWARD", y)
    fs.note(ax, xa + 3, y - 0.2, f"the award holds for a lease of {par['lease_s'] / 3600:.0f} h", fs=7.2)
    y -= 8.5
    msg(xa, xb, "RESERVE_REQ", y, col=fs.BLUE)
    y -= 6
    msg(xb, xa, "RESERVE_GRANT", y)
    fs.note(ax, xa + 3, y - 0.2, "a stretch of single-lane road", fs=7.2)
    y -= 9
    for k, name in enumerate(("POSITION", "STATUS", "INTENT")):
        yy = y - 4.6 * k
        fs.arrow(ax, (xa, yy), (xb, yy), color=fs.BLUE, ls=(0, (3, 1.5)), fs=7.3)
        fs.arrow(ax, (xa, yy), (xo, yy), color=fs.BLUE, ls=(0, (3, 1.5)), fs=7.3)
        fs.note(ax, (xa + xb) / 2, yy + 1.5, f"{name}  {b(name)} B", fs=7.3, ha="center", color=fs.INK)
    fs.note(ax, (xa + xo) / 2, y + 1.6, "published while driving,", fs=7.2, ha="center")
    fs.note(ax, (xa + xo) / 2, y - 3.0, "to whoever listens;", fs=7.2, ha="center")
    fs.note(ax, (xa + xo) / 2, y - 7.6, "no acknowledgement", fs=7.2, ha="center")
    y -= 4.6 * 2 + 9
    msg(xa, xb, "TASK_STATE", y, col=fs.BLUE, extra="  (picked up, delivered)")
    y -= 6.5
    msg(xa, xb, "RESERVE_RELEASE", y, col=fs.BLUE)
    y -= 8
    fs.box(ax, 34, y - 9.6, 122, 11.6, "", ec=C_EARTH, lw=0.8, fc="#fff8ea")
    fs.note(ax, 36, y - 1.2, "If the rover loses the link", fs=7.3, weight="bold", color=fs.INK)
    fs.note(ax, 36, y - 6.2, f"it finishes its reserved stretch, holds {par['t_hold_s'] / 60:.0f} min at a safe point, "
            f"retraces its path to its last link point,\nand after {par['t_rdv_s'] / 3600:.0f} h there drives to a point "
            f"that the mast sees; its award returns to the pool when the lease ends.", fs=7.2)
    fs.note(ax, 2.5, H - 18, "announce", fs=7.2, style="italic")
    fs.note(ax, 2.5, H - 28.5, "bid", fs=7.2, style="italic")
    fs.note(ax, 2.5, H - 39, "award", fs=7.2, style="italic")
    fs.note(ax, 2.5, H - 50.5, "road", fs=7.2, style="italic")
    fs.note(ax, 2.5, H - 65, "drive", fs=7.2, style="italic")
    fs.note(ax, 2.5, H - 84, "report", fs=7.2, style="italic")
    return fs.save(fig, os.path.join(FIG, "fig03_sequence"))


# ---------------------------------------------------------------------------------------------------------
# Figure 4: every regime at the three loads
# ---------------------------------------------------------------------------------------------------------
def fig04_regimes():
    fig, axes = fs.figure("full", 84, 1, 3, sharey=True, gridspec_kw={"wspace": 0.04})
    n = len(REGIMES)
    for ax, load in zip(axes, LOADS):
        for i, (code, word, c, mk) in enumerate(REGIMES):
            r = D.regime(code, load)
            if r is None:
                continue
            v = fs.finite(r[M], src=f"table_E40_regimes.csv {code} {load}")
            ax.plot([v], [n - 1 - i], mk, color=c, ms=4.6, mew=0.8, mfc=c if code != "O_ORACLE" else "white", zorder=3)
            ax.annotate(f"{v:,.0f}" if v >= 100 else f"{v:.1f}", (v, n - 1 - i), xytext=(5, 0),
                        textcoords="offset points", fontsize=7, va="center", color=fs.INK2)
        ax.set_xscale("log")
        ax.set_xlim(7, 9000)
        ax.set_ylim(-0.6, n - 0.4)
        for yy in (n - 4.5, n - 8.5, 0.5):
            ax.axhline(yy, color=fs.RULE, lw=0.5, zorder=0)
        ax.grid(axis="x", which="major", color=fs.RULE, lw=0.4)
        ax.set_title(f"{load} % load", fontsize=8.5, pad=3)
        ax.tick_params(axis="y", length=0)
    axes[0].set_yticks([n - 1 - i for i in range(n)], [w for _, w, _, _ in REGIMES])
    axes[1].set_xlabel("mean urgent wait (h, logarithmic scale)")
    return fs.save(fig, os.path.join(FIG, "fig04_regimes"))


# ---------------------------------------------------------------------------------------------------------
# Figure 5: what pooling changes, by owner and by part
# ---------------------------------------------------------------------------------------------------------
def fig05_sharing():
    fig, (a, b) = fs.figure("full", 54, 1, 2, gridspec_kw={"width_ratios": [0.8, 1.25]})
    owners, mean, lo, hi = [], [], [], []
    for o in "ABC":
        r = D.pair(f"H1 (reported): owner {o}", 30)
        if r["mean"] >= 0:
            raise SystemExit("owner split: pooling does not cut the wait; the figure's wording would be wrong")
        owners.append(f"Owner {o}")
        mean.append(-r["mean"]), lo.append(-r["hi"]), hi.append(-r["lo"])
    fs.bar_interval(a, owners, mean, lo, hi, colors=[fs.BLUE, fs.GREEN, fs.PURPLE], hatches=["", "////", "...."],
                    annotate=[f"{m:,.0f} h" for m in mean])
    a.set_ylabel("urgent wait cut by pooling (h)")
    a.set_ylim(0, max(hi) * 1.14)
    a.set_xticks(range(3), ["Owner A", "Owner B", "Owner C\n(no cargo rover)"])
    fs.panel_label(a, "a", text="By owner")

    rows = [("H1: B_EARTH_RELAY 1.0 - A_EARTH full coverage", "All urgent cargo,\nundelivered counted to year-end", C_ALONE),
            ("H1 dispatch part: C_AUCTION same-owner teams - A_EARTH full coverage",
             "  of which: single-robot jobs\n  pooled across owners", fs.GREY),
            ("H1 capacity part: C_AUCTION cross-owner - C_AUCTION same-owner teams",
             "  of which: lifts by pairs of\n  different owners", fs.GREY),
            ("H1 (reported): delivered-only urgent wait", "Cargo that both delivered", C_MOON)]
    lab, mean, lo, hi, col = [], [], [], [], []
    for comp, word, c in rows:
        r = D.pair(comp, 30)
        if r["hi"] >= 0:
            raise SystemExit(f"{comp}: the interval reaches zero; a logarithmic axis and the wording would be wrong")
        lab.append(word), mean.append(-r["mean"]), lo.append(-r["hi"]), hi.append(-r["lo"]), col.append(c)
    fs.dot_interval(b, lab, mean, lo, hi, colors=col, markers=["s", "o", "o", "D"],
                    annotate=[f"{m:,.0f} h" if m >= 100 else f"{m:.1f} h" for m in mean])
    b.set_xscale("log")
    b.set_xlim(2, 6000)
    b.set_xlabel("owners alone minus pooled (h, logarithmic scale)")
    b.grid(axis="x", which="major", color=fs.RULE, lw=0.4)
    fs.panel_label(b, "b", text="By what is counted")
    return fs.save(fig, os.path.join(FIG, "fig05_sharing"))


# ---------------------------------------------------------------------------------------------------------
# Figure 6: the dispatcher on Earth that stops at blackouts, by start year
# ---------------------------------------------------------------------------------------------------------
def fig06_earth_years():
    h2 = fs.need(D.fit, "hypotheses", "H2", "30", src="E40_fit.json")
    vis, per = h2["visibility"], h2["per_year"]
    years = sorted(per)
    mean = [per[y]["mean"] for y in years]
    lo = [per[y]["lo"] for y in years]
    hi = [per[y]["hi"] for y in years]
    pooled = D.pair("H2: B_EARTH strict - O_ORACLE, pooled years", 30)
    margin = 0.1 * float(pooled["b_mean"])
    fig, ax = fs.figure("full", 58)
    ax.axhspan(pooled["lo"], pooled["hi"], color=C_EARTH, alpha=0.16, lw=0, zorder=0)
    ax.axhline(pooled["mean"], color=C_EARTH, lw=0.9, ls=(0, (5, 2)), zorder=1)
    ax.text(len(years) - 0.45, pooled["mean"], f" all nine start years\n pooled (n = {int(pooled['n'])})", fontsize=7.5,
            va="center", ha="left", color=fs.INK2)
    ax.axhline(margin, color=fs.INK2, lw=0.7, ls=(0, (1, 1.5)), zorder=1)
    ax.text(len(years) - 0.45, margin, " margin: 10 % of the\n marketplace's mean", fontsize=7.5, va="bottom",
            ha="left", color=fs.INK2)
    fs.dot_interval(ax, [f"{y}\n{100 * vis[y]:.1f} % in view\nn = {int(per[y]['n'])}" for y in years], mean, lo, hi,
                    colors=[C_EARTH] * len(years), markers=["D"] * len(years), orient="v",
                    annotate=[f"{m:.0f} h" for m in mean])
    ax.set_xlim(-0.6, len(years) + 1.35)
    ax.set_ylim(0, max(hi) * 1.12)
    ax.set_ylabel("extra mean urgent wait (h)")
    return fs.save(fig, os.path.join(FIG, "fig06_earth_years"))


# ---------------------------------------------------------------------------------------------------------
# Figure 7: where the decision is made: every pooled regime against the full-information marketplace
# ---------------------------------------------------------------------------------------------------------
def fig07_decision_place():
    ctrl = fs.load_json(res("B117a_oracle_rally.json"))
    c = fs.need(ctrl, "pairs_urgent_wait_h", "C_AUCTION - O + rally (unheard)", src="B117a_oracle_rally.json")
    rows = [("H2: B_EARTH strict - O_ORACLE, pooled years", "Earth, stops at blackouts", C_EARTH, "D"),
            ("H2 (reported): B_EARTH plan_ahead - O_ORACLE", "Earth, plans uploaded before blackouts", C_EARTH, "D"),
            ("H2 (reported): B_EARTH_RELAY 0.8 - O_ORACLE", "Earth, relay up 80 % of the time", C_EARTH, "D"),
            ("B_EARTH_RELAY 1.0 - O_ORACLE", "Earth, relay always up (same runs)", C_EARTH, "D"),
            ("C_LEADER - O_ORACLE", "Moon: leader at the base", C_MOON, "o"),
            ("H3a: C_AUCTION - O_ORACLE (TOST +-10 % of O)", "Moon: the robots' auction", C_MOON, "o"),
            ("C_LEARNED_MLP - O_ORACLE", "Moon: auction, learned network bids", C_LEARN, "^"),
            ("C_LEARNED_LIN - O_ORACLE", "Moon: auction, learned linear bids", C_LEARN, "^")]
    lab, mean, lo, hi, lo90, hi90, col, mk, ns = [], [], [], [], [], [], [], [], []
    for comp, word, cc, m in rows:
        r = D.pair(comp, 30)
        lab.append(word), mean.append(r["mean"]), lo.append(r["lo"]), hi.append(r["hi"])
        lo90.append(r["lo90"]), hi90.append(r["hi90"]), col.append(cc), mk.append(m), ns.append(int(r["n"]))
    lab.append("Control: auction minus the marketplace\ngiven the auction's return move")
    mean.append(c["mean"]), lo.append(c["ci"][0]), hi.append(c["ci"][1]), lo90.append(c["ci90"][0]), hi90.append(c["ci90"][1])
    col.append(C_CTRL), mk.append("X"), ns.append(int(c["n"]))
    ref = D.pair("H3a: C_AUCTION - O_ORACLE (TOST +-10 % of O)", 30)
    margin = 0.1 * float(ref["b_mean"])
    fig, ax = fs.figure("full", 72)
    fs.band(ax, -margin, margin, label="")
    fs.zero_line(ax)
    pos = fs.dot_interval(ax, lab, mean, lo, hi, colors=col, markers=mk,
                          fill=[not (l <= 0 <= h) for l, h in zip(lo, hi)])
    for p, l, h, cc in zip(pos, lo90, hi90, col):
        ax.plot([l, h], [p, p], color=cc, lw=2.4, solid_capstyle="butt", zorder=2, alpha=0.55)
    for p, m_, h, k in zip(pos, mean, hi, ns):
        ax.annotate(f"{fs.signed(m_, 1)} h  (n = {k})", (max(h, m_), p), xytext=(9, 0), textcoords="offset points",
                    fontsize=7.3, va="center", color=fs.INK2)
    ax.set_xscale("symlog", linthresh=10, linscale=2.2)
    ax.set_xlim(-6.5, 420)
    ax.set_xticks([-5, 0, 5, 10, 30, 100, 300], ["\u22125", "0", "5", "10", "30", "100", "300"])
    ax.set_xticks([-4, -3, -2, -1, 1, 2, 3, 4, 6, 7, 8, 9, 20, 40, 50, 60, 70, 80, 90, 200], minor=True)
    ax.axhline(0.5, color=fs.RULE, lw=0.5)
    ax.axhline(4.5, color=fs.RULE, lw=0.5)
    ax.set_xlabel("mean urgent wait minus the full-information marketplace's (h; linear to 10 h, logarithmic beyond)")
    ax.text(0, len(lab) - 0.45, "band: within 10 % of the marketplace", fontsize=7.3, ha="center", va="bottom", color=fs.INK2)
    return fs.save(fig, os.path.join(FIG, "fig07_decision_place"))


# ---------------------------------------------------------------------------------------------------------
# Figure 8: message loss and bundle depth
# ---------------------------------------------------------------------------------------------------------
def fig08_loss_depth():
    fig, (a, b) = fs.figure("full", 62, 1, 2, gridspec_kw={"width_ratios": [1.25, 1.0]})
    losses = [("0", 0.0), ("0.1", 0.10), ("0.25", 0.25), ("0.4", 0.40)]
    regs = [("C_LEADER", "leader at the base", C_MOON, "o", "-"), ("C_AUCTION", "robots' auction", fs.INK, "s", "--"),
            ("C_LEARNED_MLP", "auction, network bids", fs.SKY, "v", "-."), ("C_LEARNED_LIN", "auction, linear bids", C_LEARN, "^", ":")]
    ends = []
    for code, word, c, mk, ls in regs:
        rr = [D.pair41(f"{code} loss {t} - O_ORACLE") for t, _ in losses]
        off = {"C_LEADER": -1.2, "C_AUCTION": -0.4, "C_LEARNED_MLP": 0.4, "C_LEARNED_LIN": 1.2}[code]
        x = [100 * v + off for _, v in losses]
        y = [r["mean"] for r in rr]
        for xx, r in zip(x, rr):
            a.plot([xx, xx], [r["lo"], r["hi"]], color=c, lw=fs.LW_INT, alpha=0.8, zorder=2)
        a.plot(x, y, color=c, marker=mk, ls=ls, ms=4, mfc=c, mew=0, zorder=3)
        ends.append((y[-1], word, c))
    lab_y = fs.spread_labels([e[0] for e in ends], 1.0)
    for (y_, word, c), ly in zip(ends, lab_y):
        a.annotate(word, (40, y_), xytext=(44, ly), textcoords="data", fontsize=7.5, color=c, va="center")
    fs.zero_line(a, orient="h")
    a.set_xlim(-2, 67)
    a.set_xticks([0, 10, 25, 40])
    a.set_xlabel("messages lost per hop (%)")
    a.set_ylabel("urgent wait minus the marketplace's (h)")
    fs.panel_label(a, "a", text="Four ways to decide on the Moon")

    ctl = fs.load_json(res("B117b_depth_loss0.json"))
    dd = fs.need(ctl, "depth_minus_depth1", M, src="B117b_depth_loss0.json")
    xs = {"0": 0, "0.25": 1, "0.4": 2}
    for depth, c, mk, off in ((2, fs.SKY, "s", -0.13), (5, fs.INK, "D", 0.13)):
        rows = [fs.need(dd, f"depth {depth} - depth 1, loss {t}", src="B117b_depth_loss0.json") for t in xs]
        pos = [xs[t] + off for t in xs]
        for p, r in zip(pos, rows):
            b.plot([p, p], [r["lo"], r["hi"]], color=c, lw=fs.LW_INT)
            b.plot([p], [r["mean"]], mk, color=c, ms=4.4, mfc=c if not (r["lo"] <= 0 <= r["hi"]) else "white", mew=0.9)
        b.annotate(f"up to {depth} jobs\nper bundle", (pos[-1], rows[-1]["mean"]), xytext=(8, 0), textcoords="offset points",
                   fontsize=7.5, color=c, va="center")
    fs.zero_line(b, orient="h")
    b.set_xticks([0, 1, 2], ["0", "25", "40"])
    b.set_xlim(-0.5, 3.25)
    b.set_xlabel("messages lost per hop (%)")
    b.set_ylabel("urgent wait minus one job per bundle (h)")
    fs.panel_label(b, "b", text="Bundles in the robots' auction")
    return fs.save(fig, os.path.join(FIG, "fig08_loss_depth"))


# ---------------------------------------------------------------------------------------------------------
# Figure 9: learned bids against the hand-built rule, and the hand-built rule once tuned
# ---------------------------------------------------------------------------------------------------------
def fig09_learned():
    ctl = fs.load_json(res("B117c_bid_ablation.json"))
    fig, axes = fs.figure("full", 50, 1, 3, sharey=True, gridspec_kw={"wspace": 0.05})
    labels = ["Learned network bids\n(the registered model)", "Learned linear bids\n(registered as secondary)",
              "Hand-built rule, tuned by the\nsame search (control, afterwards)"]
    for ax, load in zip(axes, LOADS):
        rows = [D.pair("H4: C_LEARNED_MLP - C_AUCTION", load), D.pair("H4: C_LEARNED_LIN - C_AUCTION", load)]
        mean = [r["mean"] for r in rows]
        lo = [r["lo"] for r in rows]
        hi = [r["hi"] for r in rows]
        col, mk = [fs.SKY, C_LEARN], ["v", "^"]
        key = f"load_{load}"
        if key in fs.need(ctl, "tuned_hand", src="B117c_bid_ablation.json"):
            t = fs.need(ctl, "tuned_hand", key, "tuned_minus_hand", src="B117c_bid_ablation.json")
            mean.append(t["mean"]), lo.append(t["ci"][0]), hi.append(t["ci"][1]), col.append(C_CTRL), mk.append("X")
        n = len(labels)
        for i in range(len(mean)):
            yy = n - 1 - i
            ax.plot([lo[i], hi[i]], [yy, yy], color=col[i], lw=fs.LW_INT)
            ax.plot([mean[i]], [yy], mk[i], color=col[i], ms=4.8, mew=0.9,
                    mfc=col[i] if not (lo[i] <= 0 <= hi[i]) else "white")
            ax.annotate(f"{fs.signed(mean[i], 1)} h", (mean[i], yy), xytext=(0, 5), textcoords="offset points", ha="center",
                        fontsize=7.3, color=fs.INK2)
        if len(mean) < n:
            ax.text(0.5, 0.0, "not run", transform=ax.get_yaxis_transform(), fontsize=7.3, color=fs.MUTED,
                    ha="center", va="center", style="italic")
        fs.zero_line(ax)
        ax.set_ylim(-0.55, n - 0.35)
        ax.set_title(f"{load} % load", fontsize=8.5, pad=3)
        ax.tick_params(axis="y", length=0)
        span = max(abs(min(lo)), abs(max(hi)))
        ax.set_xlim(-span * 1.18, span * 0.42)
    axes[0].set_yticks([2, 1, 0], labels)
    axes[1].set_xlabel("mean urgent wait minus the hand-built bids' (h); each panel has its own scale")
    return fs.save(fig, os.path.join(FIG, "fig09_learned"))


# ---------------------------------------------------------------------------------------------------------
# Figure 10: what the linear bid learned: one weight removed at a time
# ---------------------------------------------------------------------------------------------------------
def fig10_ablation():
    ctl = fs.load_json(res("B117c_bid_ablation.json"))
    ab = fs.need(ctl, "ablation_30", src="B117c_bid_ablation.json")
    w = fs.need(ctl, "weights", src="B117c_bid_ablation.json")
    hand = float(fs.need(ctl, "urgent_wait_h_30", "hand", src="B117c_bid_ablation.json"))
    lin = float(fs.need(ctl, "urgent_wait_h_30", "linear", src="B117c_bid_ablation.json"))
    for k in ab:
        if k not in WEIGHT_WORDS:
            raise SystemExit(f"B117c_bid_ablation.json: weight {k} has no label in figures.py")
    keys = sorted(ab, key=lambda k: -ab[k]["minus_linear"]["mean"])
    mean = [ab[k]["minus_linear"]["mean"] for k in keys]
    lo = [ab[k]["minus_linear"]["ci"][0] for k in keys]
    hi = [ab[k]["minus_linear"]["ci"][1] for k in keys]
    fig, ax = fs.figure("full", 76)
    fs.zero_line(ax)
    ax.axvline(hand - lin, color=C_LEARN, lw=0.9, ls=(0, (5, 2)), zorder=1)
    ax.text(hand - lin + 0.08, 3.0, "the whole gain of the\nlinear bids over the\nhand-built bids", fontsize=7.5,
            color=C_LEARN, ha="left", va="center")
    fs.dot_interval(ax, [f"{WEIGHT_WORDS[k]}  ({fs.signed(w[k], 2)})" for k in keys], mean, lo, hi,
                    colors=[C_LEARN if not (l <= 0 <= h) else fs.GREY for l, h in zip(lo, hi)],
                    fill=[not (l <= 0 <= h) for l, h in zip(lo, hi)])
    xr = max(hi) + 0.25
    for i_, m_ in enumerate(mean):
        ax.text(xr, len(keys) - 1 - i_, f"{fs.signed(m_, 2)} h", fontsize=7.3, va="center", ha="left", color=fs.INK2)
    ax.set_xlim(min(lo) - 0.25, xr + 0.75)
    ax.set_xlabel("change in mean urgent wait when one weight is set to zero (h)\npositive: the weight was helping")
    return fs.save(fig, os.path.join(FIG, "fig10_ablation"))


# ---------------------------------------------------------------------------------------------------------
# Figure 11: lifts by two rovers
# ---------------------------------------------------------------------------------------------------------
def fig11_team():
    fig, (a, b, c) = fs.figure("full", 56, 1, 3, gridspec_kw={"width_ratios": [1.15, 1, 1]})
    losses = [("0", 0), ("0.1", 10), ("0.25", 25), ("0.4", 40)]
    # per-run shares, averaged over runs: the pair's b_mean is the same-owner side, b_mean + mean the any-owner side
    for share, col_any, col_same, mk, ls in (("10", C_MOON, C_ALONE, "o", "-"), ("25", fs.INK, C_EARTH, "s", "--")):
        rows = [D.pair(f"H6 (reported): team items, team {share}, loss {t}", 30) for t, _ in losses[1:]]
        x = [v for _, v in losses[1:]]
        a.plot(x, [100 * (r["b_mean"] + r["mean"]) for r in rows], color=col_any, marker=mk, ls=ls, ms=4, mfc=col_any, mew=0)
        a.plot(x, [100 * r["b_mean"] for r in rows], color=col_same, marker=mk, ls=ls, ms=4, mfc=col_same, mew=0)
    a.text(25, 86.5, "pairs of any owners", fontsize=7.5, ha="center", va="top", color=fs.INK)
    a.text(25, 17, "pairs of one owner only", fontsize=7.5, ha="center", va="bottom", color=C_ALONE)
    a.set_ylim(0, 104)
    a.set_xlim(5, 45)
    a.set_xticks([10, 25, 40])
    a.set_xlabel("messages lost per hop (%)")
    a.set_ylabel("two-rover items delivered (%)")
    fs.panel_label(a, "a", text="Share delivered")

    with_ = [D.e42(f"C_AUCTION team 25 any loss {t}") for t, _ in losses]
    without = [D.e42(f"C_AUCTION team 25 any loss {t} no commit") for t, _ in losses[1:]]
    x = [v for _, v in losses]
    for ax, key, ylab in ((b, "atc_failed_meetings", "failed meetings per year"), (c, M, "mean urgent wait (h)")):
        ax.plot(x, [float(r[key]) for r in with_], color=fs.INK, marker="s", ls="-", ms=4, mew=0)
        ax.plot(x[1:], [float(r[key]) for r in without], color=C_EARTH, marker="D", ls="--", ms=4, mew=0)
        ax.set_xticks([0, 10, 25, 40])
        ax.set_xlabel("messages lost per hop (%)")
        ax.set_ylabel(ylab)
        ax.set_ylim(0, None)
    b.annotate("without the\ncommit step", (40, float(without[-1]["atc_failed_meetings"])), xytext=(-6, -2),
               textcoords="offset points", ha="right", va="center", fontsize=7.5, color=C_EARTH)
    b.annotate("with it", (25, float(with_[2]["atc_failed_meetings"])), xytext=(6, -7), textcoords="offset points",
               ha="left", va="top", fontsize=7.5, color=fs.INK)
    c.annotate("with the commit step", (25, float(with_[2][M])), xytext=(0, 8), textcoords="offset points", ha="right",
               va="bottom", fontsize=7.5, color=fs.INK)
    c.annotate("without", (40, float(without[-1][M])), xytext=(-2, -7), textcoords="offset points", ha="right", va="top",
               fontsize=7.5, color=C_EARTH)
    fs.panel_label(b, "b", text="Failed meetings")
    fs.panel_label(c, "c", text="What the step costs")
    return fs.save(fig, os.path.join(FIG, "fig11_team"))


# ---------------------------------------------------------------------------------------------------------
# Figure 12: the protocol's bytes: packet sizes and the load on the busiest link
# ---------------------------------------------------------------------------------------------------------
def fig12_protocol_load():
    e53 = fs.load_json(res("E53_bitrate.json"))
    sizes = fs.need(e53, "lrip_v02", "sizes_v0.2", src="E53_bitrate.json")
    eta = fs.need(e53, "eta", src="E53_bitrate.json")
    chan = fs.need(e53, "channels_kbps", src="E53_bitrate.json")
    nb = min(chan.values())
    t = fs.load_csv(res("E53_table_v02.csv"))
    t = t[t["framing"] == "lrip"]
    fig, (a, b) = fs.figure("full", 70, 1, 2, gridspec_kw={"width_ratios": [1.0, 1.12]})
    order = [m for m in sizes if m != "CAP_MANIFEST"]
    order.sort(key=lambda m: (int(sizes[m]["default"]), m))
    n = len(order)
    for i, m in enumerate(order):
        s = sizes[m]
        pay, total, unsec = int(s["payload"]), int(s["default"]), int(s["unsecured"])
        yy = n - 1 - i
        a.barh(yy, pay, 0.62, color=fs.INK, lw=0)
        a.barh(yy, unsec - pay, 0.62, left=pay, color=fs.GREY, lw=0)
        a.barh(yy, total - unsec, 0.62, left=unsec, color=C_EARTH, lw=0, hatch="////", edgecolor="white")
        a.text(total + 1.5, yy, f"{total}", va="center", fontsize=7.2, color=fs.INK2)
    a.set_yticks([n - 1 - i for i in range(n)], order)
    a.tick_params(axis="y", length=0, labelsize=6.6)
    a.set_xlim(0, max(int(sizes[m]["default"]) for m in order) * 1.13)
    a.set_ylim(-0.6, n + 3.2)
    a.set_xlabel("packet size before link framing and coding (bytes)")
    a.barh(n + 1.25, 0, 0.5)
    hx = [(fs.INK, "", "content"), (fs.GREY, "", "packet headers"), (C_EARTH, "////", "authentication code or signature")]
    handles = [fs.Rectangle((0, 0), 1, 1, fc=c_, hatch=h_, ec="white" if h_ else c_, lw=0) for c_, h_, _ in hx]
    a.legend(handles, [x[2] for x in hx], loc="upper left", fontsize=7.2, ncol=1, borderaxespad=0.1, handlelength=1.4,
             labelspacing=0.25)
    fs.panel_label(a, "a", text="The messages")

    rates = [(0.1, "one report in 10 s", fs.SKY, "v", "-."), (1.0, "one report a second", fs.INK, "s", "-"),
             (10.0, "ten reports a second", C_ALONE, "^", "--")]
    fleet = sorted(set(int(v) for v in t["rovers"]))
    for hz, word, col, mk, ls in rates:
        y = [fs.one_row(t, "E53_table_v02.csv", geometry="fleet", auth="on", position_hz=float(hz), rovers=k)["busiest_link_kbps_p95"]
             for k in fleet]
        b.plot(fleet, y, color=col, marker=mk, ls=ls, ms=4, mew=0)
        b.annotate(word, (fleet[-1], y[-1]), xytext=(4, 3 if hz < 10 else 0), textcoords="offset points", fontsize=7.3,
                   color=col, va="center")
    for cap, word in ((nb, "channel"), (nb * float(eta["scheduled"]), "scheduled"),
                      (nb * float(eta["slotted_aloha"]), "random access")):
        b.axhline(cap, color=fs.INK2, lw=0.6, ls=(0, (1, 1.5)))
        up = cap == nb
        b.text(1.015, cap, f"{word}: {cap:.1f}", transform=b.get_yaxis_transform(), fontsize=7.0, color=fs.INK2,
               va="bottom" if up else ("top" if word == "scheduled" else "center"), ha="left", clip_on=False)
    b.set_xscale("log")
    b.set_yscale("log")
    b.set_xticks(fleet, [str(k) for k in fleet])
    b.set_xticks([], minor=True)
    b.set_xlim(4, 300)
    b.set_xlabel("rovers in the fleet")
    b.set_ylabel("load on the busiest link (kbit/s)")
    fs.panel_label(b, "b", text="Load against a narrow-band channel")
    return fs.save(fig, os.path.join(FIG, "fig12_protocol_load"))


# ---------------------------------------------------------------------------------------------------------
# Figure 13: the replay of one month's messages
# ---------------------------------------------------------------------------------------------------------
def fig13_replay():
    e54 = fs.load_json(res("E54_dtn.json"))
    rows = fs.need(e54, "rows", src="E54_dtn.json")
    protos = [("drop_retry", "drop and retry\n(at most five tries)", fs.GREY, ""),
              ("sf", "store and forward", C_MOON, "////"),
              ("sf_ll", "store and forward, and\nreturn to the last link point", fs.INK, "....")]
    losses = sorted(set(float(r["loss"]) for r in rows))

    def row(loss, proto):
        d = [r for r in rows if abs(float(r["loss"]) - loss) < 1e-9 and r["protocol"] == proto]
        if len(d) != 1:
            raise SystemExit(f"E54_dtn.json: {len(d)} rows for loss {loss} / {proto}")
        return d[0]

    fig, axes = fs.figure("full", 62, 1, 3, gridspec_kw={"wspace": 0.08, "width_ratios": [1.1, 1.1, 0.8]})
    specs = [("award_lost", "awards lost (count)", "a", "Jobs lost", lambda v: f"{v:.0f}"),
             ("task_state_lost_share", "end-of-job reports lost (%)", "b", "Reports lost", lambda v: f"{v:.1f}")]
    wbar = 0.26
    for ax, (key, ylab, letter, title, fmt) in zip(axes, specs):
        top = 0.0
        for j_, (proto, word, col, hatch) in enumerate(protos):
            for i_, loss in enumerate(losses):
                v = float(row(loss, proto)[key]) * (100 if key.endswith("share") else 1)
                top = max(top, v)
                x = i_ + (j_ - 1) * wbar
                ax.bar(x, v, wbar * 0.92, color=col, hatch=hatch, edgecolor="white", lw=0.3,
                       label=word if (i_ == 0 and letter == "a") else None)
                ax.annotate(fmt(v), (x, v), xytext=(0, 1.5), textcoords="offset points", ha="center", va="bottom",
                            fontsize=6.6, color=fs.INK2)
        ax.set_xticks(range(len(losses)), [f"{100 * l:.0f}" for l in losses])
        ax.tick_params(axis="x", length=0)
        ax.set_xlabel("messages lost per hop (%)")
        ax.set_ylabel(ylab)
        ax.set_ylim(0, top * 1.14)
        fs.panel_label(ax, letter, text=title)
    ax = axes[2]
    mid = losses[len(losses) // 2]
    for j_, (proto, word, col, hatch) in enumerate(protos):
        v = float(row(mid, proto)["aoi_mean_s"])
        ax.bar(j_, v, 0.62, color=col, hatch=hatch, edgecolor="white", lw=0.3)
        ax.annotate(f"{v:,.0f} s" if v >= 100 else f"{v:.1f} s", (j_, v), xytext=(0, 1.5), textcoords="offset points",
                    ha="center", va="bottom", fontsize=6.8, color=fs.INK2)
    ax.set_yscale("log")
    ax.set_ylim(1, 40000)
    ax.set_xticks([])
    ax.set_xlabel(f"at {100 * mid:.0f} % loss")
    ax.set_ylabel("mean age of the base's picture (s)")
    fs.panel_label(ax, "c", text="What the base knows")
    fig.legend(loc="outside lower center", ncol=3, fontsize=7.5, handlelength=1.6, columnspacing=1.6)
    return fs.save(fig, os.path.join(FIG, "fig13_replay"))


FIGURES = {"fig01": fig01_system, "fig02": fig02_setting, "fig03": fig03_sequence, "fig04": fig04_regimes,
           "fig05": fig05_sharing, "fig06": fig06_earth_years, "fig07": fig07_decision_place, "fig08": fig08_loss_depth,
           "fig09": fig09_learned, "fig10": fig10_ablation, "fig11": fig11_team, "fig12": fig12_protocol_load,
           "fig13": fig13_replay}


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
