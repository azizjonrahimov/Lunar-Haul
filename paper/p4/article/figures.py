"""The figures of the P4 article ("How Much Does Terrain Shield a Moon Base from Landing Ejecta?"), drawn from files.

    python paper/p4/article/figures.py [--allow-pending] [fig04 fig08 ...]      # no name: every figure

Writes paper/p4/article/fig/<name>.svg (text kept as text) and <name>.png. Every plotted value is read from a file;
the script stops if a file, a row or a key is missing (paper/figstyle.py: load_json, need). No result is typed here:
the literals are which keys to read, labels, sizes, colours and the shapes of the two schematics.

Sources (all read-only):
  results/E60_ejecta_shadow.json                         every number of fig01 to fig10
  .cache/ejecta/map_PAD_A.npz, map_PAD_B.npz             E60's map arrays (critical height per band and 20 m cell), named by
                                                         the results file's design.map_arrays; not in the repository:
                                                         `python tools/atc/run_e60.py baseline` rebuilds them (fig04). The
                                                         shares the arrays give are compared with the results file, and
                                                         the figure stops if they differ.
  data/terrain/connecting_ridge/{hillshade_20m.png,meta.json}   the shaded terrain behind the maps (fig03, fig04, fig08, fig09)
  data/comms/connecting_ridge/earth_link-v1-samples.json.gz     the route network and its samples (fig03, fig09)
  results/E61_pad_siting.json                            fig11, fig12, fig13
  results/E62_closures.json                              fig14, and the verdict of H19 in fig02

Pending figures: none. The mechanism stays (PENDING_FIGS, pending_slot): a figure whose results file is absent is
drawn as a marked slot only if --allow-pending is given, and the slot is refused once the file is there.
"""
import gzip
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
RES = os.path.join(ROOT, "results")
FIG = os.path.join(HERE, "fig")
TDIR = os.path.join(ROOT, "data", "terrain", "connecting_ridge")
SAMPLES = os.path.join(ROOT, "data", "comms", "connecting_ridge", "earth_link-v1-samples.json.gz")
CACHE = os.path.join(ROOT, ".cache", "ejecta")
sys.path.insert(0, os.path.join(ROOT, "paper"))
import figstyle as fs  # noqa: E402
from matplotlib.patches import Circle, Polygon, Rectangle  # noqa: E402

E60N, E61N, E62N = "E60_ejecta_shadow.json", "E61_pad_siting.json", "E62_closures.json"
C_NOPATH, C_NOPATH_TALL, C_DIRECT = fs.SKY, fs.BLUE, fs.RED
C_BAND = [fs.BLUE, fs.ORANGE, fs.GREEN, fs.RED]              # the four launch bands, narrowest first
M_BAND = ["o", "s", "^", "D"]
PAD_WORD = {"PAD_A": "Pad A", "PAD_B": "Pad B"}
SITE_WORDS = {"BASE": "Base", "DEPOT": "Depot", "POWER": "Power plant", "CONSTR": "Construction site",
              "ISRU": "Oxygen plant", "SCI_1": "Science site", "PSR": "Shadowed crater"}
ALLOW_PENDING = False
_C = {}


def J(name):
    if name not in _C:
        _C[name] = fs.load_json(os.path.join(RES, name))
    return _C[name]


def E():
    d = J(E60N)
    if not fs.need(d, "complete", src=E60N):
        raise SystemExit(f"{E60N} is not complete")
    return d


def par(name):
    for p in fs.need(E(), "parameters", src=E60N):
        if p.get("name") == name:
            return p["value"]
    raise SystemExit(f"figure input {E60N} has no parameter {name!r}")


def bands():
    return list(fs.need(E(), "candidates", "bands", src=E60N))


def band_label(b):
    return b.replace("-", "\u2013") + "\u00b0"


def nopath(v, h):
    """An asset of height h has no direct path iff the critical height is null (no path at any height) or above h."""
    return v is None or (isinstance(v, (int, float)) and v > h)


def hillshade():
    from PIL import Image
    meta = fs.load_json(os.path.join(TDIR, "meta.json"))
    px = float(fs.need(meta, "layers", "hillshade_20m", "px_m", src="meta.json"))
    size = fs.need(meta, "size_m", src="meta.json")
    path = os.path.join(TDIR, fs.need(meta, "layers", "hillshade_20m", "file", src="meta.json"))
    if not os.path.exists(path):
        raise SystemExit(f"figure input missing: {path}")
    return np.asarray(Image.open(path)), px, size


def shade(ax, x0, x1, y0, y1, origin, alpha=0.5):
    """The shaded terrain between local metres (x0..x1, y0..y1), drawn in kilometres from `origin`."""
    hill, px, size = hillshade()
    c0, c1 = max(0, int(x0 / px)), min(hill.shape[1], int(math.ceil(x1 / px)))
    r0, r1 = max(0, int((size[1] - y1) / px)), min(hill.shape[0], int(math.ceil((size[1] - y0) / px)))
    ext = [(c0 * px - origin[0]) / 1000, (c1 * px - origin[0]) / 1000, (size[1] - r1 * px - origin[1]) / 1000,
           (size[1] - r0 * px - origin[1]) / 1000]
    img = 255.0 - (255.0 - hill[r0:r1, c0:c1].astype(float)) * 0.62          # lightened, so that marks on the shadowed side stay legible
    ax.imshow(img, cmap="gray", extent=ext, vmin=0, vmax=255, alpha=alpha, interpolation="bilinear", zorder=0)
    ax.set_aspect("equal")


def samples():
    if not os.path.exists(SAMPLES):
        raise SystemExit(f"figure input missing: {SAMPLES}")
    with gzip.open(SAMPLES, "rt", encoding="utf-8") as f:
        d = json.load(f)
    return fs.need(d, "samples", src=SAMPLES), fs.need(d, "legs", src=SAMPLES)


def sites_xy():
    S = fs.need(E(), "design", "fixed_sites", "sites", src=E60N)
    return {k: (float(v["xy_m"][0]), float(v["xy_m"][1])) for k, v in S.items()}


def pads_xy():
    P = fs.need(E(), "design", "baseline_pads", "xy_m", src=E60N)
    return {k: (float(v[0]), float(v[1])) for k, v in P.items()}


def frame(ax):
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(True)


SITE_ORDER = ["BASE", "DEPOT", "CONSTR", "POWER", "ISRU", "SCI_1", "PSR"]


def mark_sites(ax, origin, ms=6.6, fs_=5.6):
    """The fixed sites as numbered marks (1 Base, 2 Depot, ... as in the key of the site figure)."""
    S = sites_xy()
    if sorted(S) != sorted(SITE_ORDER):
        raise SystemExit(f"{E60N}: the fixed sites are {sorted(S)}, the figures expect {sorted(SITE_ORDER)}")
    for n_, k in enumerate(SITE_ORDER, 1):
        x, y = S[k]
        q = ((x - origin[0]) / 1000, (y - origin[1]) / 1000)
        ax.plot([q[0]], [q[1]], "o", ms=ms, mfc="white", mec=fs.INK, mew=0.7, zorder=6, clip_on=True)
        ax.text(q[0], q[1], str(n_), fontsize=fs_, fontweight="bold", ha="center", va="center_baseline", color=fs.INK, zorder=7, clip_on=True)


def site_key():
    return [f"{n_}  {SITE_WORDS[k]}" for n_, k in enumerate(SITE_ORDER, 1)]


# ---------------------------------------------------------------------------------------------------------
# Figure 1 (schematic): the geometry of a direct path
# ---------------------------------------------------------------------------------------------------------
def fig01_geometry():
    circle, eroded = float(par("landing circle radius")), float(par("eroded radius"))
    err, so = float(par("terrain error")), float(par("stand-off"))
    bd = [int(v) for v in par("launch elevation bands")]
    v0, v1 = par("speed band")
    hs = [int(h) for h in par("asset heights")]
    W, H = fs.TEXT_W_MM, 86.0
    fig, ax = fs.canvas("full", H)
    # ground profile (millimetres of the drawing; a sketch, not to scale)
    gx = np.array([0, 10, 30, 44, 56, 66, 74, 80, 86, 94, 104, 118, 130, 138, 144, 149, 153, 160.0])
    gy = np.array([20, 20, 20, 20.4, 21.6, 24.5, 28.6, 31.2, 28.6, 24.6, 22.5, 22.3, 22.5, 27, 42, 60, 74, 79.0])
    ax.add_patch(Polygon(np.c_[np.r_[gx, W, 0], np.r_[gy, 0, 0]], closed=True, fc="#e9e6df", ec="none", zorder=1))
    ax.plot(gx, gy, color=fs.INK2, lw=1.0, zorder=3)
    # the terrain between pad and asset lowered by its error (dashed)
    m = (gx >= 44) & (gx <= 104)
    ax.plot(gx[m], gy[m] - 1.5, color=fs.MUTED, lw=0.7, ls=(0, (3, 2)), zorder=3)
    fs.note(ax, 45.0, 10.2, f"terrain between lowered by {err:g} m\nbefore the paths are followed", fs=6.8, color=fs.INK2, ha="left", va="top")
    ax.plot([58.0, 60.0], [10.5, 20.6], color=fs.MUTED, lw=0.5, zorder=4)
    # pad, landing circle, lander, eroded rim
    px = 20.0
    ax.plot([px - 13, px + 13], [19.2, 19.2], color=fs.INK, lw=2.2, solid_capstyle="butt", zorder=4)
    fs.arrow(ax, (px - 13, 15.6), (px + 13, 15.6), both=True, lw=0.6)
    fs.note(ax, px, 11.2, f"landing circle, radius {circle:g} m:\na touchdown anywhere inside", fs=6.9, ha="center")
    ax.add_patch(Polygon([[px - 2.2, 22.5], [px + 2.2, 22.5], [px + 1.4, 27.5], [px - 1.4, 27.5]], closed=True, fc="white", ec=fs.INK, lw=0.7, zorder=5))
    for dx in (-2.6, 2.6):
        ax.plot([px + dx * 0.5, px + dx], [22.5, 20.2], color=fs.INK, lw=0.6, zorder=5)
    lx = px + 4.5                                   # the launch point on the rim of the eroded area
    ax.plot([lx], [20.0], "o", ms=3.0, color=fs.INK, zorder=6)
    fs.note(ax, 1.0, 40.0, f"launch point: ground level, on the rim\nof the eroded area ({eroded:g} m from\nthe touchdown point)", fs=6.9, ha="left", va="bottom")
    ax.plot([21.5, lx], [39.4, 21.0], color=fs.MUTED, lw=0.5, zorder=4)
    # the launch cone (the straight line at the upper angle) and the band; drawn far steeper than any band, for legibility
    ang = 22.0
    u = math.tan(math.radians(ang))
    ax.plot([lx, lx + 131.0], [20.0, 20.0 + 131.0 * u], color=fs.INK2, lw=0.7, ls=(0, (1, 1.6)), zorder=3)
    ax.text(100.0, 20.0 + (100.0 - lx) * u + 1.2, "launch cone: the straight line at the upper angle", fontsize=6.9, color=fs.INK2, ha="left", va="bottom",
            rotation=ang, rotation_mode="anchor", zorder=6)
    ax.add_patch(matplotlib_arc(lx, 20.0, 15, 0, ang))
    fs.note(ax, 44.0, 13.6, "launch band: 0 to " + ", ".join(str(v) for v in bd[:-1]) + f" or {bd[-1]} degrees", fs=6.9, ha="left")
    # paths: the lowest path that clears the crest (it leaves at the upper angle), a faster path, a slower path that falls short
    crest = (80.0, 31.2)
    d = crest[0] - lx
    c_low = (u * d - (crest[1] - 20.0)) / (d * d)

    def parab(c, x_end, n=70):
        xs = np.linspace(0, x_end, n)
        return lx + xs, 20.0 + u * xs - c * xs * xs

    xs, ys = parab(c_low, 104.2)
    ax.plot(xs, ys, color=fs.RED, lw=1.3, zorder=4)
    xs2, ys2 = parab(c_low * 0.30, 122.0)
    ax.plot(xs2, ys2, color=fs.RED, lw=0.7, ls=(0, (4, 1.5)), zorder=4)
    xs3, ys3 = parab(0.0118, 33.6)
    ax.plot(xs3, ys3, color=fs.RED, lw=0.7, ls=(0, (1, 1.2)), zorder=4)
    fs.note(ax, 51.0, 45.0, "lowest path that clears the\ncrest: it leaves at the upper\nangle and just grazes it", fs=6.9, color=fs.RED, ha="center", va="bottom")
    ax.plot([56.0, 62.0], [44.4, 31.0], color=fs.RED, lw=0.4, zorder=4)
    fs.note(ax, 112.0, 42.6, "faster grains pass higher", fs=6.9, color=fs.RED, ha="left")
    fs.note(ax, 33.5, 17.5, "slower grains fall short", fs=6.6, color=fs.RED, ha="left")
    # the asset behind the crest: a vertical segment; the critical height
    axx = 104.0
    low_at = 20.0 + u * (axx - lx) - c_low * (axx - lx) ** 2
    ax.plot([axx, axx], [22.5, 27.3], color=fs.BLUE, lw=2.4, solid_capstyle="butt", zorder=5)
    ax.plot([axx - 1.6, axx + 4.6], [low_at, low_at], color=fs.RED, lw=0.5, ls=(0, (2, 1.2)), zorder=5)
    fs.arrow(ax, (axx + 3.4, 22.5), (axx + 3.4, low_at), both=True, lw=0.6)
    fs.note(ax, axx + 5.2, 31.6, "critical height", fs=6.9, ha="left")
    fs.note(ax, 108.0, 16.6, "asset: a vertical segment of " + ", ".join(str(h) for h in hs[:-1]) + f" or {hs[-1]} m;\nit has no direct path if its top is below\nthe critical height (the lowest direct path)",
            fs=6.8, color=fs.BLUE, ha="center", va="top")
    # the stand-off behind the crest
    ax.plot([crest[0], crest[0]], [31.8, 36.2], color=fs.INK, lw=0.5, zorder=4)
    ax.plot([crest[0] + 7.0, crest[0] + 7.0], [28.6, 36.2], color=fs.INK, lw=0.5, zorder=4)
    fs.arrow(ax, (crest[0], 35.2), (crest[0] + 7.0, 35.2), both=True, lw=0.6)
    fs.note(ax, crest[0] + 8.2, 35.4, f"stand-off {so:g} m: not counted", fs=6.8, ha="left")
    # a place above the cone
    ax.plot([153, 153], [74.0, 78.6], color=fs.BLUE, lw=2.4, solid_capstyle="butt", zorder=5)
    fs.note(ax, 149.5, 82.6, "a place above the cone: reached at no speed;\nit may still see the pad", fs=6.8, color=fs.BLUE, ha="right", va="center")
    fs.note(ax, 1.0, H - 2.4, f"Sketch, not to scale. Ballistic paths in vacuum, every speed from {v0:g} to {v1:,.0f} m/s.", fs=7.2, ha="left", va="top")
    return fs.save(fig, os.path.join(FIG, "fig01_geometry"))


def matplotlib_arc(x, y, r, a0, a1):
    from matplotlib.patches import Arc
    return Arc((x, y), 2 * r, 2 * r, theta1=a0, theta2=a1, color=fs.INK2, lw=0.6, zorder=4)


# ---------------------------------------------------------------------------------------------------------
# Figure 2 (schematic): the method as a flow
# ---------------------------------------------------------------------------------------------------------
def fig02_method():
    d = E()
    num_ = fs.need(d, "design", "numerical", src=E60N)
    cp = fs.need(d, "design", "candidate_pads", src=E60N)
    bd = [int(v) for v in par("launch elevation bands")]
    v0, v1 = par("speed band")
    n_sites = int(fs.need(d, "design", "fixed_sites", "count", src=E60N))
    n_road = int(fs.need(d, "design", "road_samples", "count", src=E60N))
    n_checks = len(fs.need(d, "checks", src=E60N))
    h17 = sorted(set(fs.need(d, "hypotheses", "H17", "registered_rule_gives", src=E60N).values()))
    h23 = sorted(set(fs.need(d, "hypotheses", "H23", "registered_rule_gives", src=E60N).values()))
    W, H = fs.TEXT_W_MM, 90.0
    fig, ax = fs.canvas("full", H)
    grey, blue, pend = "#f1efe9", "#e6f0f8", "#fbf3e2"

    def bx(x, y, w, h, title, body, fc=grey, ls="-"):
        fs.box(ax, x, y, w, h, fc=fc, ls=ls)
        ax.text(x + w / 2, y + h - 1.6, title, ha="center", va="top", fontsize=7.6, fontweight="bold", color=fs.INK, zorder=4)
        ax.text(x + w / 2, y + h - 5.6, body, ha="center", va="top", fontsize=6.9, color=fs.INK, zorder=4, linespacing=1.18)

    # row 1: inputs -> rays -> envelope -> three conditions -> state
    y1, h1 = 58.0, 29.0
    bx(1, y1, 29, h1, "Inputs", f"5 m terrain of the ridge\nbands 0 to {bd[0]}, {bd[1]}, {bd[2]}, {bd[3]}\u00b0\nspeeds {v0:g} to {v1:,.0f} m/s\nlanding circle {par('landing circle radius'):g} m\nasset heights\n" +
       ", ".join(f"{int(h)}" for h in par("asset heights")) + " m")
    bx(34, y1, 28, h1, "Rays", f"{int(num_['touchdown_points']['baseline_pads'])} touchdown points\nin the circle\n{int(num_['azimuths']):,} directions each\nground heights every\n{num_['stations_m']:g} m along a ray")
    bx(66, y1, 29, h1, "Envelope", "per ray and band: the\nlowest path that clears\nthe ground before a\nplace (exact, no\nsampling of angle\nor speed)", fc=blue)
    bx(99, y1, 29, h1, "Against shielding", f"any touchdown point\nterrain between lowered\nby {par('terrain error'):g} m\n{par('stand-off'):g} m behind a struck\ncrest not counted")
    bx(132, y1, 27, h1, "State", f"per {num_['cell_m']:g} m cell, band\nand asset height:\ndirect path, or\nno direct path", fc=blue)
    for xa, xb in ((30, 34), (62, 66), (95, 99), (128, 132)):
        fs.arrow(ax, (xa, y1 + h1 / 2), (xb, y1 + h1 / 2))
    # row 2: what is read from the map
    y2, h2 = 31.0, 21.0
    bx(1, y2, 30, h2, "Ground", "share with no direct\npath within 200 m\nto 3 km of a pad")
    bx(33, y2, 30, h2, "Fixed sites", f"{n_sites} sites of the base:\ncritical height\nagainst asset height")
    bx(65, y2, 30, h2, "Roads", f"{n_road} road samples:\nplaces to shelter,\nradio link to the base")
    bx(97, y2, 30, h2, "Watch points", "no direct path and\na sight line to the pad\n(H23: " + ", ".join(h23) + ")")
    bx(129, y2, 30, h2, "Candidate pads", f"{int(cp['pass'])} posts of a 100 m\ngrid: every site with no\ndirect path? (H17: " + ", ".join(h17) + ")")
    fs.arrow(ax, (145.5, y1), (145.5, y2 + h2 + 3.0), style="-")
    ax.plot([16, 145.5], [y2 + h2 + 3.0, y2 + h2 + 3.0], color=fs.INK2, lw=0.8, zorder=3)
    for xc in (16, 48, 80, 112, 144):
        fs.arrow(ax, (xc, y2 + h2 + 3.0), (xc, y2 + h2))
    # row 3: checks, and the two experiments that use the map
    y3, h3 = 2.5, 22.0
    bx(1, y3, 62, h3, f"Checks ({n_checks})", "a sphere without relief; a wall against the closed form;\nan ideal bowl against published thresholds; a sampler of\npaths; NASA's printed case; numerical convergence;\nthe launch cone; the radio rule")
    h18 = fs.need(J(E61N), "hypotheses", "H18", "registered_rule_gives", src=E61N)
    h19 = fs.need(J(E62N), "hypotheses", "H19", "registered_rule_gives", src=E62N)
    bx(113, y3, 46, h3, "Pad siting in the engine", "route distance of every candidate;\npads used up; berm heights;\ncargo delay by pad distance\n(H18: " + h18 + ")", fc=pend)
    bx(65, y3, 46, h3, "Closure rules in the engine", "terrain rule against the 1 km\ncircle: road closed, delay,\nvehicle-steps with a direct path\n(H19: " + h19 + ")", fc=pend)
    fs.arrow(ax, (144, y2), (138, y3 + h3), rad=0.0)
    fs.arrow(ax, (80, y2), (86, y3 + h3), rad=0.0)
    return fs.save(fig, os.path.join(FIG, "fig02_method"))


# ---------------------------------------------------------------------------------------------------------
# Figure 3 (setting): the site, the two baseline pads, the roads and the candidate pads
# ---------------------------------------------------------------------------------------------------------
def fig03_site():
    d = E()
    base = tuple(fs.need(d, "design", "base_xy_m", src=E60N))
    C = fs.need(d, "candidates", src=E60N)
    rows = C["rows"]
    cols = C["columns"]
    ix, iy, idb, iz = cols.index("x_m"), cols.index("y_m"), cols.index("dist_base_m"), cols.index("z_m")
    zb = float(fs.need(d, "design", "fixed_sites", "sites", "BASE", "z_m", src=E60N))
    rl = float(par("range limit"))
    S, legs = samples()
    xy = np.array([s["xy_m"] for s in S], float)
    fig = fs.plt.figure(figsize=(fs.TEXT_W_MM * fs.MM, 78 * fs.MM), layout="constrained")
    gs = fig.add_gridspec(1, 2, width_ratios=[1.12, 1.0])
    ax = fig.add_subplot(gs[0, 0])
    pad_m = rl + 350.0
    shade(ax, base[0] - pad_m, base[0] + pad_m + 900, base[1] - pad_m, base[1] + pad_m, base, alpha=0.55)
    names = list(sites_xy()) + list(pads_xy())
    for name, idx in legs.items():
        a, b = name.split("->")
        if a.split("@")[0] in names and b.split("@")[0] in names and ("PAD" not in name or "@1" in name):
            q = (xy[idx] - base) / 1000
            ax.plot(q[:, 0], q[:, 1], color="white", lw=1.5, zorder=1, solid_capstyle="round")
            ax.plot(q[:, 0], q[:, 1], color=fs.INK2, lw=0.45, zorder=2, solid_capstyle="round")
    cx = np.array([[r[ix], r[iy]] for r in rows], float)
    q = (cx - base) / 1000
    ax.scatter(q[:, 0], q[:, 1], s=2.6, color=fs.ORANGE, lw=0, zorder=3)
    for r_ in (1000.0, rl):
        ax.add_patch(Circle((0, 0), r_ / 1000, fc="none", ec=fs.INK, lw=0.6, ls=(0, (3, 2)), zorder=4))
    for k, (x, y) in pads_xy().items():
        p = ((x - base[0]) / 1000, (y - base[1]) / 1000)
        ax.plot([p[0]], [p[1]], "s", ms=5.2, mfc=fs.INK, mec="white", mew=0.7, zorder=6)
        ax.annotate(PAD_WORD[k], p, xytext=(4.5, -8.5 if k == "PAD_B" else 3), textcoords="offset points", fontsize=7.2, fontweight="bold", color=fs.INK, zorder=7)
    mark_sites(ax, base)
    ax.set_xlim(-pad_m / 1000, (pad_m + 900) / 1000)
    ax.set_ylim(-pad_m / 1000, pad_m / 1000)
    ax.set_xlabel("km east of the base (grid)")
    ax.set_ylabel("km north of the base (grid)")
    frame(ax)
    fs.panel_label(ax, "a", text=f"The site: {len(sites_xy())} fixed sites, two baseline pads, {len(rows)} candidate pads")
    # (b) how far below the base each candidate stands
    b = fig.add_subplot(gs[0, 1])
    db = np.array([r[idb] for r in rows], float)
    dz = np.array([zb - r[iz] for r in rows], float)
    b.scatter(db / 1000, dz, s=5, color=fs.ORANGE, lw=0, zorder=3, label="candidate pad")
    for k, (x, y) in pads_xy().items():
        pz = float(fs.need(d, "baseline", k, "z_m", src=E60N))
        pd_ = float(fs.need(d, "baseline", k, "straight_line_to_base_m", src=E60N))
        b.plot([pd_ / 1000], [zb - pz], "s", ms=5.2, mfc=fs.INK, mec="white", mew=0.7, zorder=5)
        b.annotate(PAD_WORD[k], (pd_ / 1000, zb - pz), xytext=(5, -2), textcoords="offset points", fontsize=7.2, fontweight="bold")
    b.axhline(0, color=fs.MUTED, lw=0.6, zorder=1)
    b.set_xlabel("pad to base, straight line (km)")
    b.set_ylabel("how far the pad stands below the base (m)")
    b.set_xlim(0, rl / 1000 * 1.03)
    b.set_ylim(-20, max(dz) * 1.06)
    key = site_key()
    b.text(0.03, 0.97, "Sites in (a):\n" + "\n".join(key[:4]), transform=b.transAxes, fontsize=7.2, va="top", ha="left", color=fs.INK, linespacing=1.2)
    b.text(0.42, 0.97, "\n" + "\n".join(key[4:]) + "\ndots: candidate pads", transform=b.transAxes, fontsize=7.2, va="top", ha="left", color=fs.INK, linespacing=1.2)
    fs.panel_label(b, "b", text="The base is on the high ground")
    return fs.save(fig, os.path.join(FIG, "fig03_site"))


# ---------------------------------------------------------------------------------------------------------
# Figure 4 (result): the map of places with no direct path, two pads, two bands
# ---------------------------------------------------------------------------------------------------------
def load_map(pad):
    path = os.path.join(CACHE, f"map_{pad}.npz")
    if not os.path.exists(path):
        raise SystemExit(f"figure input missing: {path} (E60's map arrays, design.map_arrays of {E60N}; rebuild with "
                         f"`python tools/atc/run_e60.py baseline`)")
    z = np.load(path)
    for k in ("full", "x0", "y0", "cell_m", "bands_deg", "pad_xy"):
        if k not in z.files:
            raise SystemExit(f"figure input {path} has no array {k}")
    return z


def fig04_map():
    d = E()
    base = tuple(fs.need(d, "design", "base_xy_m", src=E60N))
    bs = bands()
    rl = float(par("range limit"))
    hs = [int(h) for h in par("asset heights")]
    h_lo, h_hi = hs[0], hs[-1]
    show = [0, 1]                                          # the 0-3 and 0-6 degree bands
    fig, axes = fs.figure("full", 152, 2, 2)
    for r, pad in enumerate(("PAD_A", "PAD_B")):
        z = load_map(pad)
        full, x0, y0, cell = z["full"], float(z["x0"]), float(z["y0"]), float(z["cell_m"])
        px, py = (float(v) for v in z["pad_xy"])
        want = fs.need(d, "design", "baseline_pads", "xy_m", pad, src=E60N)
        if abs(px - want[0]) > 1e-6 or abs(py - want[1]) > 1e-6 or [float(v) for v in z["bands_deg"]] != [float(b.split("-")[1]) for b in bs]:
            raise SystemExit(f"{CACHE}/map_{pad}.npz is not the map of {pad} in {E60N}")
        ny, nx = full.shape[1:]
        xc = x0 + (np.arange(nx) + 0.5) * cell
        yc = y0 + (np.arange(ny) + 0.5) * cell
        dist = np.hypot(xc[None, :] - px, yc[:, None] - py)
        for c, bi in enumerate(show):
            ax = axes[r][c]
            a = full[bi]
            inside = ~np.isnan(a)
            for rad in (1000, 3000):                       # the arrays must give the shares of the results file
                got = float(((a > h_lo) & inside & (dist <= rad)).sum() / (inside & (dist <= rad)).sum())
                ref = float(fs.need(d, "baseline", pad, "area_share_no_direct_path", "registered", bs[bi], str(h_lo), str(rad), src=E60N))
                if abs(got - ref) > 5e-5:
                    raise SystemExit(f"map_{pad}.npz gives a share of {got:.5f} within {rad} m in {bs[bi]} where {E60N} has {ref:.5f}: the cache is stale")
            shade(ax, px - rl - 150, px + rl + 150, py - rl - 150, py + rl + 150, (px, py), alpha=0.42)
            img = np.zeros((ny, nx, 4))
            lo = (a > h_lo) & inside
            hi = (a > h_hi) & inside
            img[lo] = fs.matplotlib.colors.to_rgba(C_NOPATH, 0.95)
            img[hi] = fs.matplotlib.colors.to_rgba(C_NOPATH_TALL, 0.95)
            ext = [(x0 - px) / 1000, (x0 + nx * cell - px) / 1000, (y0 - py) / 1000, (y0 + ny * cell - py) / 1000]
            ax.imshow(img, origin="lower", extent=ext, interpolation="nearest", zorder=2)
            for rad, ls in ((1000, (0, (3, 2))), (rl, "-")):
                ax.add_patch(Circle((0, 0), rad / 1000, fc="none", ec=fs.INK, lw=0.6, ls=ls, zorder=4))
            ax.plot([0], [0], "s", ms=4.6, mfc=fs.INK, mec="white", mew=0.7, zorder=6)
            mark_sites(ax, (px, py), ms=5.8, fs_=5.0)
            s1 = float(fs.need(d, "baseline", pad, "area_share_no_direct_path", "registered", bs[bi], str(h_lo), "1000", src=E60N))
            s3 = float(fs.need(d, "baseline", pad, "area_share_no_direct_path", "registered", bs[bi], str(h_lo), "3000", src=E60N))
            ax.set_xlim(-(rl + 150) / 1000, (rl + 150) / 1000)
            ax.set_ylim(-(rl + 150) / 1000, (rl + 150) / 1000)
            frame(ax)
            fs.panel_label(ax, "abcd"[2 * r + c], text=f"Landing at pad {pad[-1]}, band {band_label(bs[bi])}")
            ax.text(0.03, 0.03, f"no direct path, {h_lo} m asset:\n{100 * s1:.1f} % within 1 km\n{100 * s3:.1f} % within 3 km", transform=ax.transAxes, fontsize=7.0,
                    va="bottom", ha="left", linespacing=1.2, zorder=8, bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.82))
            if r == 1:
                ax.set_xlabel("km east of the pad (grid)")
            if c == 0:
                ax.set_ylabel("km north of the pad (grid)")
    hnd = [Rectangle((0, 0), 1, 1, fc=C_NOPATH, ec="none"), Rectangle((0, 0), 1, 1, fc=C_NOPATH_TALL, ec="none"),
           fs.plt.Line2D([], [], color=fs.INK, lw=0.6, ls=(0, (3, 2))), fs.plt.Line2D([], [], color=fs.INK, lw=0.6)]
    fig.legend(hnd, [f"no direct path for a {h_lo} m asset", f"no direct path for a {h_hi} m asset either", "1 km from the pad", f"range limit of the map ({rl / 1000:g} km)"],
               loc="outside lower center", ncols=4, fontsize=7.4, handlelength=1.6, columnspacing=1.4)
    return fs.save(fig, os.path.join(FIG, "fig04_map"))


# ---------------------------------------------------------------------------------------------------------
# Figure 5 (result): share of ground with no direct path by band and distance
# ---------------------------------------------------------------------------------------------------------
def fig05_shares():
    d = E()
    bs = bands()
    radii = [int(r) for r in fs.need(d, "candidates", "radii_m", src=E60N)]
    hs = [int(h) for h in par("asset heights")]
    fig, axes = fs.figure("full", 66, 1, 2)
    for k, pad in enumerate(("PAD_A", "PAD_B")):
        ax = axes[k]
        reg = fs.need(d, "baseline", pad, "area_share_no_direct_path", "registered", src=E60N)
        top = 0.0
        ends = []
        for bi, b in enumerate(bs):
            for h, ls, lw, mfc in ((hs[0], "-", 1.2, C_BAND[bi]), (hs[-1], (0, (3, 1.6)), 0.8, "white")):
                y = [100 * float(fs.need(reg, b, str(h), str(r), src=E60N)) for r in radii]
                ax.plot([r / 1000 for r in radii], y, color=C_BAND[bi], ls=ls, lw=lw, marker=M_BAND[bi], ms=3.8, mfc=mfc, mew=0.8, zorder=3)
                top = max(top, max(y))
                if h == hs[0]:
                    ends.append((y[-1], bi, b))
        lab = fs.spread_labels([e[0] for e in ends], 0.07 * max(top, 1e-9))
        for (y_, bi, b), yy in zip(ends, lab):
            ax.annotate(band_label(b), (radii[-1] / 1000, yy), xytext=(5, 0), textcoords="offset points", fontsize=7.6, color=C_BAND[bi], va="center")
        ax.set_xticks([r / 1000 for r in radii], [f"{r / 1000:g}" for r in radii])
        ax.set_xlim(0, radii[-1] / 1000 * 1.14)
        ax.set_ylim(-0.02 * top, top * 1.12)
        ax.set_xlabel("within this distance of the pad (km)")
        if k == 0:
            ax.set_ylabel("ground with no direct path (%)")
        fs.panel_label(ax, "ab"[k], text=PAD_WORD[pad])
    hnd = [fs.plt.Line2D([], [], color=fs.INK, lw=1.2, marker="o", ms=3.8), fs.plt.Line2D([], [], color=fs.INK, lw=0.8, ls=(0, (3, 1.6)), marker="o", ms=3.8, mfc="white")]
    axes[0].legend(hnd, [f"asset {hs[0]} m", f"asset {hs[-1]} m"], loc="upper left", fontsize=7.4)
    return fs.save(fig, os.path.join(FIG, "fig05_shares"))


# ---------------------------------------------------------------------------------------------------------
# Figure 6 (result): what each condition takes away
# ---------------------------------------------------------------------------------------------------------
def fig06_conditions():
    d = E()
    bs = bands()
    floor = 0.02                                           # per cent; a share of exactly zero is drawn at the axis edge
    fig, axes = fs.figure("full", 104, 2, 2, gridspec_kw={"height_ratios": [1.0, 1.35]})
    variants = [("no_landing_circle", "one touchdown point (no circle)"), ("no_terrain_error", "circle, stand-off, no terrain error"),
                ("no_standoff", "circle, terrain error, no stand-off"), ("registered", "all three (registered)"),
                ("landing_circle_100m", "all three, 100 m circle")]
    sweeps = [("registered_37_points", "registered conditions"), ("eroded_radius_0m", "eroded radius 0 m"), ("eroded_radius_20m", "eroded radius 20 m"),
              ("start_height_0.9m", "start height 0.9 m"), ("speeds_0.5-2380", "speeds from 0.5 m/s"), ("speeds_10-800", "speeds to 800 m/s"),
              ("speeds_10-2500", "speeds to 2,500 m/s"), ("speeds_100-2380", "speeds from 100 m/s")]
    for k, pad in enumerate(("PAD_A", "PAD_B")):
        P = fs.need(d, "baseline", pad, src=E60N)
        for row, items in ((0, variants), (1, sweeps)):
            ax = axes[row][k]
            n = len(items)
            for bi in (0, 1):
                b = bs[bi]
                vals = []
                for key, _w in items:
                    if row == 0:
                        v = float(fs.need(P, "area_share_no_direct_path", key, b, "2", "1000", src=E60N))
                    else:
                        v = float(fs.need(P, "sweeps", key, "share", b, "2", "1000", src=E60N))
                    vals.append(100 * v)
                yy = [n - 1 - i + (0.17 if bi == 0 else -0.17) for i in range(n)]
                ax.plot([max(v, floor) for v in vals], yy, M_BAND[bi], color=C_BAND[bi], ms=4.6, mew=0, zorder=3)
                for v, y_ in zip(vals, yy):
                    ax.plot([floor, max(v, floor)], [y_, y_], color=C_BAND[bi], lw=0.6, alpha=0.5, zorder=2)
                    ax.annotate(f"{v:.2f}" if v < 1 else f"{v:.1f}", (max(v, floor), y_), xytext=(5, 0), textcoords="offset points", fontsize=6.8, va="center", color=C_BAND[bi])
            ax.set_xscale("log")
            ax.set_xlim(floor, 400)
            ax.set_ylim(-0.6, n - 0.4)
            ax.set_yticks([n - 1 - i for i in range(n)], [w for _k, w in items] if k == 0 else [""] * n)
            ax.tick_params(axis="y", length=0, labelsize=7.4)
            ax.set_xticks([0.1, 1, 10, 100], ["0.1", "1", "10", "100"])
            title = PAD_WORD[pad] + (": registered conditions" if row == 0 else ": launch conditions")
            fs.panel_label(ax, "abcd"[2 * row + k], text=title)
    fig.supxlabel("ground within 1 km of the pad with no direct path, 2 m asset (%, logarithmic)", fontsize=8.5)
    hnd = [fs.plt.Line2D([], [], color=C_BAND[i], marker=M_BAND[i], ls="none", ms=4.6) for i in (0, 1)]
    axes[0][0].legend(hnd, [f"band {band_label(bs[0])}", f"band {band_label(bs[1])}"], loc="lower right", fontsize=7.6)
    return fs.save(fig, os.path.join(FIG, "fig06_conditions"))


# ---------------------------------------------------------------------------------------------------------
# Figure 7 (result): the fixed sites: critical height against the asset's height
# ---------------------------------------------------------------------------------------------------------
def fig07_sites():
    d = E()
    bs = bands()
    S = fs.need(d, "design", "fixed_sites", "sites", src=E60N)
    order = list(S)
    n = len(order)
    lo, hi = 0.3, 300.0                                    # the two ends of the axis stand for "struck" and "no path at any height"
    fig, axes = fs.figure("full", 68, 1, 2, sharey=True)
    for k, pad in enumerate(("PAD_A", "PAD_B")):
        ax = axes[k]
        F = fs.need(d, "baseline", pad, "fixed_sites", src=E60N)
        ax.axvspan(lo, 0.55, color=fs.RULE, alpha=0.45, lw=0, zorder=0)
        ax.axvspan(170, hi, color=C_NOPATH, alpha=0.30, lw=0, zorder=0)
        for i, s in enumerate(order):
            y = n - 1 - i
            own = float(S[s]["own_height_m"])
            ax.plot([own, own], [y - 0.36, y + 0.36], color=fs.INK, lw=1.6, zorder=3, solid_capstyle="butt")
            wide_struck = all(fs.need(F, s, "critical_height_m", b, src=E60N) == 0 for b in bs[2:])
            for bi in (0, 1):
                v = fs.need(F, s, "critical_height_m", bs[bi], src=E60N)
                x = 220.0 if v is None else (0.4 if v == 0 else float(v))
                off = 0.2 if bi == 0 else -0.2
                free = nopath(v, own)
                ax.plot([x], [y + off], M_BAND[bi], color=C_BAND[bi], ms=5.0, mfc=C_BAND[bi] if free else "white", mew=1.0, zorder=4)
                if v not in (None, 0):
                    left = float(v) < own
                    ax.annotate(f"{float(v):.1f} m", (x, y + off), xytext=(-5 if left else 5, 0), textcoords="offset points", fontsize=6.6, va="center",
                                ha="right" if left else "left", color=C_BAND[bi])
            if not wide_struck:
                raise SystemExit(f"{E60N}: at {pad} the ground of {s} is not struck in the two wider bands; fig07 assumes it is")
        ax.set_xscale("log")
        ax.set_xlim(lo, hi)
        ax.set_xticks([0.4, 1, 2, 4, 6, 10, 20, 30, 100, 220], ["ground\nstruck", "1", "2", "4", "6", "10", "20", "30", "100", "no path\nat any\nheight"])
        ax.tick_params(axis="x", labelsize=6.8)
        ax.minorticks_off()
        ax.set_ylim(-0.6, n - 0.4)
        ax.set_yticks([n - 1 - i for i in range(n)], [f"{SITE_WORDS[s]} ({S[s]['own_height_m']:g} m)" for s in order])
        ax.tick_params(axis="y", length=0, labelsize=7.4)
        ax.set_xlabel("critical height (m, logarithmic)")
        fs.panel_label(ax, "ab"[k], text=f"Landing at pad {pad[-1]}")
    hnd = [fs.plt.Line2D([], [], color=C_BAND[0], marker=M_BAND[0], ls="none", ms=5.0), fs.plt.Line2D([], [], color=C_BAND[1], marker=M_BAND[1], ls="none", ms=5.0),
           fs.plt.Line2D([], [], color=fs.INK2, marker="o", ls="none", ms=5.0, mfc="white"), fs.plt.Line2D([], [], color=fs.INK, lw=1.6)]
    fig.legend(hnd, [f"band {band_label(bs[0])}", f"band {band_label(bs[1])}", "open: the site's own asset has a direct path", "the site's own asset height"],
               loc="outside lower center", ncols=4, fontsize=7.4, columnspacing=1.2)
    return fs.save(fig, os.path.join(FIG, "fig07_sites"))


# ---------------------------------------------------------------------------------------------------------
# Figure 8 (result): the candidate pads
# ---------------------------------------------------------------------------------------------------------
def candidate_class(C, h=6.0):
    """Per candidate: the index of the widest band in which every fixed site has no direct path for an asset of h (or -1)."""
    out = {}
    for r in C["rows"]:
        cid = r[0]
        k = -1
        for bi in range(len(C["bands"])):
            if all(nopath(v, h) for v in fs.need(C, "critical_height_m", cid, src=E60N)[bi]):
                k = bi
        out[cid] = k
    return out


def fig08_candidates():
    d = E()
    C = fs.need(d, "candidates", src=E60N)
    cols = C["columns"]
    ix, iy, idb, iz = cols.index("x_m"), cols.index("y_m"), cols.index("dist_base_m"), cols.index("z_m")
    base = tuple(fs.need(d, "design", "base_xy_m", src=E60N))
    zb = float(fs.need(d, "design", "fixed_sites", "sites", "BASE", "z_m", src=E60N))
    R = 1000.0 * float(par("radius of the reference sphere"))
    rl = float(par("range limit"))
    bs = C["bands"]
    cls = candidate_class(C)
    reads = fs.need(d, "tables", "H17_reads", "readings", "6m_at_every_site, all_sites_evaluated", src=E60N)
    for bi, b in enumerate(bs):                            # the classes drawn must give the table's counts
        got = sum(1 for v in cls.values() if v >= bi)
        if got != int(reads[b]["candidates_any_distance"]):
            raise SystemExit(f"{E60N}: {got} candidates meet the condition in {b} by the critical heights, the table has {reads[b]['candidates_any_distance']}")
    style = {-1: ("none", fs.GREY, "o", 5), 0: (band_label(bs[0]) + " only", C_BAND[0], "o", 9), 1: ("up to " + band_label(bs[1]), C_BAND[1], "s", 10),
             2: ("up to " + band_label(bs[2]), C_BAND[2], "^", 13), 3: ("up to " + band_label(bs[3]), C_BAND[3], "D", 13)}
    fig = fs.plt.figure(figsize=(fs.TEXT_W_MM * fs.MM, 78 * fs.MM), layout="constrained")
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.08])
    ax = fig.add_subplot(gs[0, 0])
    shade(ax, base[0] - rl - 300, base[0] + rl + 300, base[1] - rl - 300, base[1] + rl + 300, base, alpha=0.5)
    b = fig.add_subplot(gs[0, 1])
    for k in sorted(style):
        rows = [r for r in C["rows"] if cls[r[0]] == k]
        if not rows:
            continue
        word, col, mk, sz = style[k]
        q = (np.array([[r[ix], r[iy]] for r in rows], float) - base) / 1000
        ax.scatter(q[:, 0], q[:, 1], s=sz, color=col, marker=mk, lw=0, zorder=3 + k)
        b.scatter([r[idb] / 1000 for r in rows], [zb - r[iz] for r in rows], s=sz, color=col, marker=mk, lw=0, zorder=3 + k,
                  label=f"{word} ({len(rows)})")
    for r_ in (1000.0, 2000.0, rl):
        ax.add_patch(Circle((0, 0), r_ / 1000, fc="none", ec=fs.INK, lw=0.55, ls=(0, (3, 2)), zorder=2))
    ax.plot([0], [0], "o", ms=4.2, mfc="white", mec=fs.INK, mew=0.9, zorder=9)
    ax.annotate("Base", (0, 0), xytext=(4, 3), textcoords="offset points", fontsize=7.0, fontweight="bold", zorder=9)
    ax.set_xlim(-(rl + 300) / 1000, (rl + 300) / 1000)
    ax.set_ylim(-(rl + 300) / 1000, (rl + 300) / 1000)
    ax.set_xlabel("km east of the base (grid)")
    ax.set_ylabel("km north of the base (grid)")
    frame(ax)
    fs.panel_label(ax, "a", text="Where the candidate pads are (rings: 1, 2, 3 km)")
    xs = np.linspace(0, rl * 1.02, 60)
    dzmax = max(zb - r[iz] for r in C["rows"])
    for bi in range(3):
        th = math.radians(float(bs[bi].split("-")[1]))
        ys = xs * math.tan(th) + xs * xs / (2 * R)
        b.plot(xs / 1000, ys, color=C_BAND[bi], lw=0.8, ls=(0, (4, 2)), zorder=2)
        xl = 1200.0 if bi == 2 else 1900.0
        b.annotate(band_label(bs[bi]).split("\u2013")[1] + " cone", (xl / 1000, xl * math.tan(th) + xl * xl / (2 * R)), xytext=(-3, 4) if bi == 2 else (2, -4),
                   textcoords="offset points", fontsize=7.0, color=C_BAND[bi], ha="right" if bi == 2 else "left", va="bottom" if bi == 2 else "top")
    b.set_xlim(0, rl / 1000 * 1.03)
    b.set_ylim(-20, dzmax * 1.06)
    b.set_xlabel("pad to base, straight line (km)")
    b.set_ylabel("how far the pad stands below the base (m)")
    b.legend(loc="upper left", fontsize=7.0, title="every fixed site has no direct\npath (6 m asset) in bands", title_fontsize=7.0, handletextpad=0.3,
             labelspacing=0.25, borderaxespad=0.4)
    fs.panel_label(b, "b", text="Above a line, the base is above that launch cone")
    return fs.save(fig, os.path.join(FIG, "fig08_candidates"))


# ---------------------------------------------------------------------------------------------------------
# Figure 9 (result): roads and watch points
# ---------------------------------------------------------------------------------------------------------
def fig09_roads_watch():
    d = E()
    bs = bands()
    S, _legs = samples()
    xy = np.array([s["xy_m"] for s in S], float)
    base = tuple(fs.need(d, "design", "base_xy_m", src=E60N))
    fig = fs.plt.figure(figsize=(fs.TEXT_W_MM * fs.MM, 74 * fs.MM), layout="constrained")
    gs = fig.add_gridspec(1, 3, width_ratios=[1.0, 1.0, 0.86])
    b6 = bs[1]
    for k, pad in enumerate(("PAD_A", "PAD_B")):
        ax = fig.add_subplot(gs[0, k])
        det = fs.need(d, "baseline", pad, "road_samples_detail", src=E60N)
        ids = [int(i) for i in det["sample_ids"]]
        crit = fs.need(det, "critical_height_m", b6, src=E60N)
        px, py = pads_xy()[pad]
        q = (xy[ids] - base) / 1000
        direct = np.array([not nopath(v, 2.0) for v in crit])
        n_free = int(fs.need(d, "baseline", pad, "shelter_points", b6, "road_samples_with_no_direct_path_2m", src=E60N))
        if int((~direct).sum()) != n_free:
            raise SystemExit(f"{E60N}: the road samples of {pad} give {(~direct).sum()} shelter points in {b6}, the file says {n_free}")
        shade(ax, base[0] - 2300, base[0] + 2300, base[1] - 2600, base[1] + 2300, base, alpha=0.45)
        ax.scatter(q[direct, 0], q[direct, 1], s=3.2, color=C_DIRECT, lw=0, zorder=3)
        ax.scatter(q[~direct, 0], q[~direct, 1], s=7.0, color=fs.BLUE, lw=0, zorder=4)
        pq = ((px - base[0]) / 1000, (py - base[1]) / 1000)
        ax.add_patch(Circle(pq, 1.0, fc="none", ec=fs.INK, lw=0.7, ls=(0, (3, 2)), zorder=5))
        ax.plot([pq[0]], [pq[1]], "s", ms=4.8, mfc=fs.INK, mec="white", mew=0.7, zorder=6)
        ax.plot([0], [0], "o", ms=3.8, mfc="white", mec=fs.INK, mew=0.8, zorder=6)
        ax.annotate("Base", (0, 0), xytext=(-4, 4), textcoords="offset points", fontsize=6.6, ha="right", zorder=7)
        ax.set_xlim(-2.3, 2.3)
        ax.set_ylim(-2.6, 2.3)
        ax.set_xlabel("km east of the base")
        if k == 0:
            ax.set_ylabel("km north of the base")
        frame(ax)
        inside = int(sum(1 for x in det["dist_pad_m"] if x <= 1000.0))
        fs.panel_label(ax, "ab"[k], text=f"{PAD_WORD[pad]}: {int(direct.sum())} of {len(ids)} road samples\nhave a direct path; {inside} lie inside 1 km")
    hnd = [fs.plt.Line2D([], [], color=C_DIRECT, marker="o", ls="none", ms=3.2), fs.plt.Line2D([], [], color=fs.BLUE, marker="o", ls="none", ms=4.2),
           fs.plt.Line2D([], [], color=fs.INK, lw=0.7, ls=(0, (3, 2)))]
    fig.legend(hnd, [f"road sample with a direct path (2 m, band {band_label(b6)})", "no direct path", "1 km from the pad"], loc="outside lower left", ncols=3,
               fontsize=7.2, columnspacing=1.2, handletextpad=0.4)
    # (c) watch points: places with no direct path, and those that also see the pad
    c = fig.add_subplot(gs[0, 2])
    labels, v_free, v_see, v_body = [], [], [], []
    for pad in ("PAD_A", "PAD_B"):
        for bi in (0, 1):
            w = fs.need(d, "baseline", pad, "watch_points", bs[bi], src=E60N)
            labels.append(f"{PAD_WORD[pad]}\n{band_label(bs[bi])}")
            v_free.append(int(w["of_these_no_direct_path_2m"]))
            v_see.append(int(w["sight_line_to_the_touchdown_point_0m"]["watch_points"]))
            v_body.append(int(w["sight_line_to_a_lander_body_4m"]["watch_points"]))
    x = np.arange(len(labels))
    wdt = 0.27
    for off, vals, col, hatch, word in ((-wdt, v_free, fs.GREY, "", "no direct path, 2 m observer"), (0, v_body, fs.SKY, "////", "and sees a lander body 4 m tall"),
                                         (wdt, v_see, fs.BLUE, "", "and sees the touchdown point")):
        c.bar(x + off, [max(v, 0.6) for v in vals], wdt * 0.92, color=col, hatch=hatch, edgecolor="white" if hatch else col, lw=0.4, zorder=2, label=word)
        for xi, v in zip(x + off, vals):
            c.annotate(f"{v:,}", (xi, max(v, 0.6)), xytext=(0, 2), textcoords="offset points", ha="center", va="bottom", fontsize=6.4, rotation=90 if v >= 100 else 0)
    c.set_yscale("log")
    c.set_ylim(0.6, 30000)
    c.set_xticks(x, labels)
    c.tick_params(axis="x", length=0, labelsize=7.0)
    c.set_ylabel("20 m cells within 1 km of the pad")
    c.legend(loc="upper left", fontsize=6.6, handlelength=1.2, labelspacing=0.2, borderaxespad=0.2)
    fs.panel_label(c, "c", text="Watch points")
    return fs.save(fig, os.path.join(FIG, "fig09_roads_watch"))


# ---------------------------------------------------------------------------------------------------------
# Figure 10 (result): the checks
# ---------------------------------------------------------------------------------------------------------
def fig10_checks():
    d = E()
    K = fs.need(d, "checks", src=E60N)
    bs = bands()
    fig, axes = fs.figure("full", 64, 1, 3)
    # (a) computed against closed form: wall edges and the reach on a sphere with a speed limit
    a = axes[0]
    rays = [r for r in fs.need(K, "wall", "rays", src=E60N) if "difference_m" in r]
    for bi, b in enumerate(bs):
        rr = [r for r in rays if r["band"] == b]
        a.plot([r["equation_5_m"] for r in rr], [r["envelope_edge_m"] for r in rr], M_BAND[bi], color=C_BAND[bi], ms=3.8, mew=0, zorder=3, label=f"wall, {band_label(b)}")
    reach = fs.need(K, "plane", "reach_with_a_speed_limit", src=E60N)
    a.plot([v["closed_form_sphere_m"] for v in reach.values()], [v["last_station_reached_m"] for v in reach.values()], "x", color=fs.INK, ms=4.2, mew=0.9, zorder=4,
           label="no relief, speed limit")
    lim = [80, 12000]
    a.plot(lim, lim, color=fs.MUTED, lw=0.6, zorder=1)
    a.set_xscale("log")
    a.set_yscale("log")
    a.set_xlim(lim)
    a.set_ylim(lim)
    a.set_xlabel("closed form (m)")
    a.set_ylabel("computed by the envelope (m)")
    a.legend(loc="upper left", fontsize=6.6, handletextpad=0.2, labelspacing=0.2, borderaxespad=0.2)
    fs.panel_label(a, "a", text="Far edge of the region with no path")
    # (b) the ideal bowl against the published thresholds
    b = axes[1]
    bw = fs.need(K, "bowl", src=E60N)
    pr = bw["printed"]
    radii = sorted(bw["per_radius"], key=float)
    b.axhspan(float(pr["never_a_zone_below"]), float(pr["always_a_zone_above"]), color=fs.RULE, alpha=0.55, lw=0, zorder=0)
    b.plot([float(r) for r in radii], [float(bw["per_radius"][r]["smallest_ratio_with_a_zone_1m_tall"]) for r in radii], "o-", color=fs.BLUE, ms=4.0, lw=1.0, zorder=3,
           label="ideal bowl: smallest ratio with a zone")
    for key, cone, col, mk, word in (("smallest_ratio_that_contains_everything_0_20_deg", "launch_cone_value_0_20_deg", fs.RED, "D", "contains every path, 0\u201320\u00b0"),
                                     ("smallest_ratio_that_contains_everything_0_5_deg", "launch_cone_value_0_5_deg", fs.GREEN, "^", "contains every path, 0\u20135\u00b0")):
        b.plot([float(r) for r in radii], [float(bw["per_radius"][r][key]) for r in radii], mk, color=col, ms=4.0, mew=0, zorder=3, label=word)
        b.plot([float(r) for r in radii], [float(bw["per_radius"][r][cone]) for r in radii], color=col, lw=0.7, ls=(0, (3, 2)), zorder=2)
    b.text(0.97, float(pr["always_a_zone_above"]) - 0.004, "published bracket", transform=b.get_yaxis_transform(), fontsize=6.8, ha="right", va="top", color=fs.INK2)
    b.set_xscale("log")
    b.set_xticks([float(r) for r in radii], [f"{float(r):g}" for r in radii])
    b.minorticks_off()
    b.set_ylim(0, 0.29)
    b.set_xlabel("crater radius (m)")
    b.set_ylabel("depth to diameter")
    b.legend(loc="upper left", fontsize=6.4, handletextpad=0.3, labelspacing=0.2, borderaxespad=0.2)
    fs.panel_label(b, "b", text="Bowl thresholds (dashed: launch cone)")
    # (c) convergence with the number of touchdown points
    c = axes[2]
    conv = fs.need(K, "convergence", src=E60N)
    rings = [0, 1, 2, 3, 4, 6]
    npts = [1 + sum(6 * j for j in range(1, k + 1)) for k in rings]
    for k, pad in enumerate(("PAD_A", "PAD_B")):
        y = [100 * float(fs.need(conv, f"{pad} touchdown rings {r}", "share", bs[0], "2", "1000", src=E60N)) for r in rings]
        st = fs.series(k)
        c.plot(npts, y, color=st["color"], marker=st["marker"], ms=3.8, lw=1.0, zorder=3, label=PAD_WORD[pad])
        y10 = 100 * float(fs.need(conv, f"{pad} cell 10 m (rings 2, azimuths 4320)", "share", bs[0], "2", "1000", src=E60N))
        c.plot([npts[2]], [y10], st["marker"], color=st["color"], mfc="white", ms=4.6, mew=0.9, zorder=4)
    used = int(fs.need(d, "design", "numerical", "touchdown_points", "baseline_pads", src=E60N))
    c.axvline(used, color=fs.MUTED, lw=0.6, ls=(0, (1, 1.5)), zorder=1)
    c.text(used, 0.30, "used ", transform=c.get_xaxis_transform(), fontsize=6.8, color=fs.INK2, ha="right", va="center")
    c.set_xscale("symlog", linthresh=1)
    c.set_xticks(npts, [str(v) if v not in (37, 127) else "" for v in npts])
    c.minorticks_off()
    c.set_xlim(0.8, 170)
    c.set_ylim(0, 31)
    c.set_xlabel("touchdown points")
    c.set_ylabel(f"share within 1 km, {band_label(bs[0])}, 2 m (%)")
    c.legend(loc="upper right", fontsize=6.8, borderaxespad=0.2)
    c.text(0.97, 0.74, "open marks: 10 m cells", transform=c.transAxes, fontsize=6.6, ha="right", color=fs.INK2)
    fs.panel_label(c, "c", text="Convergence")
    return fs.save(fig, os.path.join(FIG, "fig10_checks"))


# ---------------------------------------------------------------------------------------------------------
# Figures 11 to 13 (results of E61): siting by route distance, pad distance in the engine, berm heights
# ---------------------------------------------------------------------------------------------------------
def S61():
    d = J(E61N)
    if not fs.need(d, "complete", src=E61N):
        raise SystemExit(f"{E61N} is not complete")
    if fs.need(d, "from", "E60", "made", src=E61N) != fs.need(E(), "made", src=E60N):
        raise SystemExit(f"{E61N} was built from another {E60N} than the one here")
    return d


def route_band_label(w):
    """'1,000 to 1,500 m' -> '1-1.5' (kilometres), 'up to 500 m' -> 'to 0.5', 'over 3,000 m' -> 'over 3'."""
    import re
    km = [f"{float(x.replace(',', '')) / 1000:g}" for x in re.findall(r"[0-9][0-9,]*", w)]
    if not km:
        raise SystemExit(f"{E61N}: a route band without a number: {w!r}")
    return ("≤" + km[0]) if w.startswith("up to") else (">" + km[0]) if w.startswith("over") else "–".join(km)


def fig11_siting_route():
    d = S61()
    C = fs.need(E(), "candidates", src=E60N)
    bs = C["bands"]
    cls = candidate_class(C)
    rows = fs.need(d, "candidates", "rows", src=E61N)
    if sorted(r["id"] for r in rows) != sorted(cls):
        raise SystemExit(f"{E61N}: the candidates are not those of {E60N}")
    counts = fs.need(d, "counts", "6 m at every site", src=E61N)
    used = fs.need(d, "pads_used_up", src=E61N)
    style = {-1: ("none", fs.GREY, "o", 5), 0: (band_label(bs[0]) + " only", C_BAND[0], "o", 9), 1: ("up to " + band_label(bs[1]), C_BAND[1], "s", 10),
             2: ("up to " + band_label(bs[2]), C_BAND[2], "^", 13), 3: ("up to " + band_label(bs[3]), C_BAND[3], "D", 13)}
    fig, axes = fs.figure("full", 68, 1, 3, gridspec_kw={"width_ratios": [1.0, 1.0, 0.9]})
    # (a) route against straight line
    a = axes[0]
    top = max(float(r["route_m"]) for r in rows) / 1000 * 1.04
    a.plot([0, top], [0, top], color=fs.MUTED, lw=0.6, zorder=1)
    a.axhline(1.0, color=fs.INK, lw=0.6, ls=(0, (3, 2)), zorder=1)
    for k in sorted(style):
        rr = [r for r in rows if cls[r["id"]] == k]
        if rr:
            word, col, mk, sz = style[k]
            a.scatter([r["straight_m"] / 1000 for r in rr], [r["route_m"] / 1000 for r in rr], s=sz * 0.8, color=col, marker=mk, lw=0, zorder=3 + k, label=word)
    a.text(0.98, 1.0, "1 km by route", fontsize=6.8, color=fs.INK2, va="bottom", ha="right", transform=a.get_yaxis_transform())
    a.set_xlim(0, 3.1)
    a.set_ylim(0, top)
    a.set_xlabel("pad to base, straight line (km)")
    a.set_ylabel("pad to base, by route (km)")
    a.legend(loc="upper left", fontsize=6.6, handletextpad=0.2, labelspacing=0.2, borderaxespad=0.2, title="no direct path at any\nsite (6 m) in bands", title_fontsize=6.6,
             bbox_to_anchor=(0.0, 0.93))
    fs.panel_label(a, "a", text="Route against straight line")
    # (b) qualifying candidates by route-distance band
    b = axes[1]
    labels = list(fs.need(counts, bs[0], "by_route_band", src=E61N))
    short = [route_band_label(w) for w in labels]
    x = np.arange(len(labels))
    wdt = 0.27
    for bi in range(3):
        vals = [int(fs.need(counts, bs[bi], "by_route_band", w, src=E61N)) for w in labels]
        b.bar(x + (bi - 1) * wdt, vals, wdt * 0.92, color=C_BAND[bi], hatch=fs.HATCHES[bi], edgecolor="white" if fs.HATCHES[bi] else C_BAND[bi], lw=0.4, zorder=2,
              label=band_label(bs[bi]))
        for xi, v in zip(x + (bi - 1) * wdt, vals):
            if v:
                b.annotate(str(v), (xi, v), xytext=(0, 1.5), textcoords="offset points", ha="center", va="bottom", fontsize=6.2)
    b.set_xticks(x, short)
    b.tick_params(axis="x", length=0, labelsize=6.4)
    b.set_xlabel("route distance to the base (km)")
    b.set_ylabel("candidate pads that meet the condition")
    b.legend(loc="upper left", fontsize=6.8, handlelength=1.2, borderaxespad=0.2)
    fs.panel_label(b, "b", text="By route distance")
    # (c) the k-th nearest qualifying pad: a lander that stays uses its pad up
    c = axes[2]
    ks = [int(k) for k in fs.need(used, "k", src=E61N)]
    for bi in range(3):
        y = fs.need(used, "by_band", bs[bi], src=E61N)
        pts = [(k, v / 1000) for k, v in zip(ks, y) if v is not None]
        c.plot([p[0] for p in pts], [p[1] for p in pts], color=C_BAND[bi], marker=M_BAND[bi], ms=3.8, lw=1.0, zorder=3)
        c.annotate(band_label(bs[bi]), pts[-1], xytext=(4, 0), textcoords="offset points", fontsize=7.0, color=C_BAND[bi], va="center")
    c.axhline(1.0, color=fs.INK, lw=0.6, ls=(0, (3, 2)), zorder=1)
    c.set_xticks(ks, [str(k) for k in ks])
    c.set_xlim(0, max(ks) * 1.22)
    c.set_ylim(0, None)
    c.set_xlabel("landers left in place")
    c.set_ylabel("route distance of the next free pad (km)")
    fs.panel_label(c, "c", text="Pads used up")
    return fs.save(fig, os.path.join(FIG, "fig11_siting_route"))


def fig12_pad_distance():
    d = S61()
    eng = fs.need(d, "engine_description", src=E61N)
    if not eng.get("complete"):
        raise SystemExit(f"{E61N}: the engine description is not complete")
    cells = sorted(fs.need(eng, "cells", src=E61N), key=lambda c_: float(c_["pads_km"]))
    main = fs.need(d, "counts", "6 m at every site", src=E61N)
    near = {b: float(fs.need(main, b, "nearest", 0, "route_m", src=E61N)) / 1000 for b in ("0-3", "0-6")}
    fig, axes = fs.figure("full", 62, 1, 2)
    a = axes[0]
    x = [float(np.mean(c_["route_to_base_m"])) / 1000 for c_ in cells]
    mean = [float(fs.need(c_, "urgent_delay_cens_h", "mean", src=E61N)) for c_ in cells]
    lo = [float(c_["urgent_delay_cens_h"]["lo"]) for c_ in cells]
    hi = [float(c_["urgent_delay_cens_h"]["hi"]) for c_ in cells]
    for xi, m_, l_, h_ in zip(x, mean, lo, hi):
        a.plot([xi, xi], [l_, h_], color=fs.BLUE, lw=fs.LW_INT, zorder=2)
    a.plot(x, mean, "o-", color=fs.BLUE, ms=4.2, lw=1.0, zorder=3)
    for b, col, word in (("0-3", C_BAND[0], "nearest qualifying\npad, " + band_label("0-3")), ("0-6", C_BAND[1], "nearest qualifying\npad, " + band_label("0-6"))):
        a.axvline(near[b], color=col, lw=0.8, ls=(0, (4, 2)), zorder=1)
        a.text(near[b] + 0.06, 0.97 if b == "0-3" else 0.04, word, transform=a.get_xaxis_transform(), fontsize=6.8, color=col, va="top" if b == "0-3" else "bottom",
               ha="left", linespacing=1.1)
    a.set_xlim(0, max(x) * 1.06)
    a.set_ylim(0, max(hi) * 1.08)
    a.set_xlabel("pads to base, by route (km; mean of the two pads)")
    a.set_ylabel("mean delay of urgent cargo (h)")
    fs.panel_label(a, "a", text=f"Simulated delay by pad distance ({int(eng['seeds'])} seeds)")
    b = axes[1]
    others = [c_ for c_ in cells if c_["minus_1km_pads"]]
    labels = [f"{float(c_['pads_km']):g} km" for c_ in others]
    for off, key, col, mk, word in ((0.16, "minus_1km_pads", fs.BLUE, "o", "all seeds"),
                                    (-0.16, "minus_1km_pads_seeds_without_a_failed_landing_in_either", fs.ORANGE, "s", "seeds without a failed landing")):
        p = [fs.need(c_, key, "urgent_delay_cens_h", src=E61N) for c_ in others]
        fs.dot_interval(b, labels, [100 * q["ratio"] for q in p], [100 * q["ratio_lo"] for q in p], [100 * q["ratio_hi"] for q in p],
                        colors=[col] * len(p), markers=[mk] * len(p), offset=off, annotate=[fs.signed(100 * q["ratio"], 0, " %") for q in p])
        b.plot([], [], mk, color=col, ms=4.2, label=word)
    fs.zero_line(b)
    b.set_xlabel("delay of urgent cargo against pads at 1 km (%)")
    b.set_xlim(None, max(100 * c_["minus_1km_pads"]["urgent_delay_cens_h"]["ratio_hi"] for c_ in others) * 1.28)
    b.legend(loc="upper right", fontsize=6.8, borderaxespad=0.2, handletextpad=0.2)
    fs.panel_label(b, "b", text="Paired difference from the 1 km pads")
    return fs.save(fig, os.path.join(FIG, "fig12_pad_distance"))


def fig13_berm():
    d = S61()
    bm = fs.need(d, "berm", src=E61N)
    sc = fs.need(bm, "scans", src=E61N)
    bs = bands()
    S = fs.need(E(), "design", "fixed_sites", "sites", src=E60N)
    nasa = sorted((float(k) for k in fs.need(bm, "nasa_berm_heights", src=E61N)))
    circles = [("0", "landing at the pad centre", fs.GREEN, "^"), ("50", "50 m landing circle (registered)", fs.BLUE, "o"), ("100", "100 m landing circle", fs.RED, "D")]
    fig, axes = fs.figure("full", 70, 1, 2, sharey=True)
    xs = np.arange(len(bs))
    for k, pad in enumerate(("PAD_A", "PAD_B")):
        ax = axes[k]
        for h in (nasa[0], nasa[-1]):
            ax.axhline(h, color=fs.INK2, lw=0.7, ls=(0, (1, 1.5)), zorder=1)
        ax.plot([], [], color=fs.INK2, lw=0.7, ls=(0, (1, 1.5)), label=f"NASA's berms: {nasa[0]:g} m and {nasa[-1]:g} m")
        for ci, (circle, word, col, mk) in enumerate(circles):
            need = fs.need(sc, f"1:{pad};circle={circle}", "need", src=E61N)
            off = (ci - 1) * 0.2
            for xi, b in zip(xs, bs):
                per = [fs.need(need, b, s, "berm_m_own_height", src=E61N) for s in S]
                if any(v is None for v in per):
                    raise SystemExit(f"{E61N}: no berm height found for a site ({pad}, circle {circle}, {b}); fig13 cannot draw it")
                top = float(fs.need(need, b, "every_site_own_height_berm_m", src=E61N))
                pos = [max(float(v), 0.18) for v in per]
                ax.plot([xi + off] * len(pos), pos, "_", color=col, ms=5.5, mew=0.8, alpha=0.75, zorder=2)
                ax.plot([xi + off], [top], mk, color=col, ms=5.0, mew=0, zorder=4)
                ax.annotate(f"{top:g}", (xi + off, top), xytext=(0, 3.5), textcoords="offset points", ha="center", va="bottom", fontsize=6.4, color=col)
            ax.plot([], [], mk, color=col, ms=5.0, label=word)
        ax.set_yscale("log")
        ax.set_ylim(0.15, 160)
        ax.set_yticks([0.18, 1, 2.5, 6.1, 10, 30, 100], ["none", "1", "2.5", "6.1", "10", "30", "100"])
        ax.minorticks_off()
        ax.set_xticks(xs, [band_label(b) for b in bs])
        ax.set_xlim(-0.5, len(bs) - 0.4)
        ax.tick_params(axis="x", length=0)
        ax.set_xlabel("launch band")
        if k == 0:
            ax.set_ylabel("berm height needed (m, logarithmic)")
            ax.legend(loc="upper left", fontsize=6.8, borderaxespad=0.2, handletextpad=0.3, labelspacing=0.25)
        fs.panel_label(ax, "ab"[k], text=f"Berm around pad {pad[-1]}")
    return fs.save(fig, os.path.join(FIG, "fig13_berm"))


# ---------------------------------------------------------------------------------------------------------
# Figure 14 (result of E62): the closure rules in the engine
# ---------------------------------------------------------------------------------------------------------
def fig14_closures():
    d = J(E62N)
    if not fs.need(d, "complete", src=E62N):
        raise SystemExit(f"{E62N} is not complete")
    cells = {c["key"]: c for c in fs.need(d, "cells", src=E62N)}
    val = fs.need(d, "definitions", "values", src=E62N)
    band = band_label(val["band"])
    rows = [("MB-1;rule=radius;R=200;T=x1", "circle, 200 m", fs.GREY, ""),
            ("MB-1;rule=radius;R=1000;T=x1", "circle, 1,000 m (baseline)", fs.ORANGE, ""),
            ("MB-1;rule=radius;R=2000;T=x1", "circle, 2,000 m", fs.GREY, ""),
            (f"MB-1;rule=terrain;band={val['band']};T=x1", f"terrain rule, {band}", fs.BLUE, ""),
            (f"MB-1;rule=terrain;band={val['band']};limit=1000;T=x1", "terrain rule cut at 1,000 m\n(a description)", fs.SKY, "////")]
    for key, _w, _c, _h in rows:
        if key not in cells:
            raise SystemExit(f"figure input {E62N} has no cell {key}")
    n = len(rows)
    ypos = [n - 1 - i for i in range(n)]
    fig, axes = fs.figure("full", 66, 1, 3, gridspec_kw={"width_ratios": [1.0, 0.9, 1.25]})
    # (a) road kilometre-hours closed
    a = axes[0]
    for y, (key, _w, col, hatch) in zip(ypos, rows):
        q = fs.need(cells[key], "road_km_h_closed", src=E62N)
        a.barh(y, q["mean"], 0.62, color=col, hatch=hatch, edgecolor="white" if hatch else col, lw=0.4, zorder=2)
        a.plot([q["lo"], q["hi"]], [y, y], color=fs.INK, lw=fs.LW_INT, zorder=3)
        a.annotate(f"{q['mean']:,.0f}", (q["hi"], y), xytext=(3, 0), textcoords="offset points", fontsize=6.8, va="center")
    a.set_yticks(ypos, [w for _k, w, _c, _h in rows])
    a.tick_params(axis="y", length=0, labelsize=7.2)
    a.set_ylim(-0.6, n - 0.4)
    a.set_xlim(0, max(cells[k]["road_km_h_closed"]["hi"] for k, *_ in rows) * 1.22)
    a.set_xlabel("road closed (km h per run)")
    fs.panel_label(a, "a", text="Road closed")
    # (b) mean delay of urgent cargo
    b = axes[1]
    q = [fs.need(cells[key], "urgent_delay_cens_h", src=E62N) for key, *_ in rows]
    for y, (key, _w, col, _h), x in zip(ypos, rows, q):
        b.plot([x["lo"], x["hi"]], [y, y], color=col, lw=fs.LW_INT, zorder=2)
        b.plot([x["mean"]], [y], "o", color=col, ms=4.4, mew=0, zorder=3)
        b.annotate(f"{x['mean']:.1f}", (x["hi"], y), xytext=(3, 0), textcoords="offset points", fontsize=6.8, va="center")
    b.set_yticks(ypos, [""] * n)
    b.tick_params(axis="y", length=0)
    b.set_ylim(-0.6, n - 0.4)
    b.set_xlim(0, max(x["hi"] for x in q) * 1.2)
    b.set_xlabel("mean delay of urgent cargo (h)")
    fs.panel_label(b, "b", text="Delay")
    # (c) vehicle-steps with a direct path, by what the vehicle was doing
    c = axes[2]
    kinds = [("direct_path_steps_driving", "driving during the window", fs.RED, ""), ("direct_path_steps_stood_free", "standing free at a site", fs.ORANGE, "////"),
             ("direct_path_steps_stood_held", "held by the engine", fs.GREY, ""), ("direct_path_steps_stood_in_the_dark", "unable to drive in the dark", fs.INK, "....")]
    # the second count (PREREG7 section 19): every fixed site judged by the map's own state; what it adds to the
    # registered count is drawn as a cross-hatched segment at the end of the bar
    second = {x["key"]: x for x in fs.need(d, "direct_path_steps_sites_by_E60", "cells", src=E62N)}
    ADD = dict(fc="white", hatch="xxxx", ec=fs.BLUE, lw=0.5)
    fmt = lambda v: f"{v:.1f}" if v < 100 else f"{v:,.0f}"          # noqa: E731
    ends = []
    for y, (key, _w, _c, _h) in zip(ypos, rows):
        left = 0.0
        for kk, _word, col, hatch in kinds:
            v = float(fs.need(cells[key], kk, "mean", src=E62N))
            c.barh(y, v, 0.62, left=left, color=col, hatch=hatch, edgecolor="white" if hatch else col, lw=0.4, zorder=2)
            left += v
        tot = fs.need(cells[key], "direct_path_steps", src=E62N)
        work = float(fs.need(cells[key], "direct_path_steps_stood_at_work", "mean", src=E62N))
        if abs(left + work - tot["mean"]) > 0.05:
            raise SystemExit(f"{E62N}: the kinds of step of {key} do not add up to its total")
        if key not in second:
            raise SystemExit(f"figure input {E62N} has no second count for cell {key}")
        s2 = second[key]
        add = float(fs.need(s2, "added", "mean", src=E62N))
        if abs(s2["registered_count_mean"] - tot["mean"]) > 1e-6 or abs(tot["mean"] + add - s2["steps"]["mean"]) > 1e-6:
            raise SystemExit(f"{E62N}: the second count of {key} is not its registered count plus the steps added")
        if add > 0:
            c.barh(y, add, 0.62, left=left + work, zorder=2, **ADD)
            end = s2["steps"]                                       # the interval of the second count
            label = f"{fmt(end['mean'])} ({fmt(tot['mean'])})"
        else:
            end, label = tot, fmt(tot["mean"])
        ends.append(end["hi"])
        c.plot([end["lo"], end["hi"]], [y, y], color=fs.INK, lw=fs.LW_INT, zorder=3)
        c.annotate(label, (end["hi"], y), xytext=(3, 0), textcoords="offset points", fontsize=6.8, va="center")
    c.set_yticks(ypos, [""] * n)
    c.tick_params(axis="y", length=0)
    c.set_ylim(-0.6, n - 0.4)
    c.set_xlim(0, max(ends) * 1.27)
    c.set_xlabel("steps with a direct path (per run)")
    hnd = [Rectangle((0, 0), 1, 1, fc=col, hatch=hatch, ec="white" if hatch else col, lw=0.4) for _k, _w, col, hatch in kinds]
    hnd.append(Rectangle((0, 0), 1, 1, **ADD))
    c.legend(hnd, [w for _k, w, _c, _h in kinds] + ["added by the second count"], loc="lower right", fontsize=6.6, handlelength=1.3,
             labelspacing=0.25, borderaxespad=0.2)
    fs.panel_label(c, "c", text="Steps with a direct path")
    return fs.save(fig, os.path.join(FIG, "fig14_closures"))


PENDING_FIGS = {}          # none since E62 landed; pending_slot below stays for a later experiment


def pending_slot(key):
    stem, fname, code, title, needs = PENDING_FIGS[key]
    path = os.path.join(RES, fname)
    if os.path.exists(path):
        raise SystemExit(f"results/{fname} has landed: write the drawing function for {stem} in paper/p4/article/figures.py. It needs: {needs}.")
    if not ALLOW_PENDING:
        raise SystemExit(f"figure input missing: {path} ({stem}); run with --allow-pending to draw a marked pending slot")
    W, H = fs.TEXT_W_MM, 44.0
    fig, ax = fs.canvas("full", H)
    ax.add_patch(Rectangle((1.0, 1.0), W - 2.0, H - 2.0, fc="#efefef", ec=fs.MUTED, lw=0.8, ls=(0, (4, 3)), zorder=1))
    ax.text(W / 2, H - 9.0, f"PENDING: experiment {code} has not run", ha="center", va="center", fontsize=11, fontweight="bold", color="#b00000", zorder=3)
    ax.text(W / 2, H - 16.5, f"results/{fname} is absent. This slot is for: {title}.", ha="center", va="center", fontsize=8.4, color=fs.INK, zorder=3)
    words_, line, lines = needs.split(), "", []
    for w in words_:
        if len(line) + len(w) > 112:
            lines.append(line)
            line = w
        else:
            line = (line + " " + w).strip()
    lines.append(line)
    ax.text(W / 2, H - 22.5, "It will show: " + "\n".join(lines), ha="center", va="top", fontsize=7.2, color=fs.INK2, zorder=3, linespacing=1.2)
    return fs.save(fig, os.path.join(FIG, stem))


FIGURES = {"fig01": fig01_geometry, "fig02": fig02_method, "fig03": fig03_site, "fig04": fig04_map, "fig05": fig05_shares,
           "fig06": fig06_conditions, "fig07": fig07_sites, "fig08": fig08_candidates, "fig09": fig09_roads_watch,
           "fig10": fig10_checks, "fig11": fig11_siting_route, "fig12": fig12_pad_distance, "fig13": fig13_berm,
           "fig14": fig14_closures}


def main(argv):
    global ALLOW_PENDING
    ALLOW_PENDING = "--allow-pending" in argv
    want = [a for a in argv if not a.startswith("--")] or list(FIGURES)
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
