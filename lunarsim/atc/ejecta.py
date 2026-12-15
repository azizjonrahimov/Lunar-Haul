"""B-125 (Phase 7, experiment E60): the map of places that no direct ballistic path from a landing reaches.

Opt-in. Nothing imports this module by default; it needs numpy only. Registered in paper/atc/PREREG7.md sections 1
to 6, 9 and 10; the model text is paper/p4/part3_methods.html sections 3.1 to 3.6 and 4.

WORDING. The state of a place is "direct path" or "no direct path". "No direct path" says one thing: no grain thrown
from the landing circle inside the stated launch band can fly straight to the asset standing there. It says nothing
about harm. NOT MODELLED: secondary ejecta thrown off the shielding ground, collisions between grains, fast dust that
returns after long arcs, plume gas, relief that channels the plume, the lander's flyover path, a pit dug under a
large lander, particle size, mass, flux and damage.

THE MODEL
---------
A grain leaves a launch point at radius r0 = R + z0 from the Moon's centre with speed v and elevation phi above the
local horizontal (u = tan phi) and then feels only gravity (mu = g R^2). Its path is the conic of the paper's
equation (2). With psi = s / R the angle at the Moon's centre (s = ground distance) and A = mu (1 + u^2) / (r0 v)^2,

    r0 / r(psi) = 1 + q,    q = (A r0 - 1) (1 - cos psi) - u sin psi,    height above the sphere = r - R.

The path is linear in the pair (u, A). "At or above ground of radius rho at psi" is the half-plane

    A <= alpha + u beta,    alpha = (r0 - rho) / (rho r0 (1 - cos psi)) + 1 / r0,    beta = sin psi / (r0 (1 - cos psi)),

and beta falls as psi grows. This gives an exact envelope, used for the state (no sampling of angle or speed):

  Along one azimuth let the stations be j = 1..n (5 m apart, heights by bilinear interpolation of the 5 m terrain,
  straight between stations). For an upper launch slope U = tan(theta) put A*(U) = min over the stations j before the
  target of (alpha_j + U beta_j). Then, with every speed allowed, the lowest path that clears all stations before the
  target is the one that leaves at the upper angle theta with A = A*(U): for a fixed u the lowest clearing path has
  A = min_j (alpha_j + u beta_j), its q at the target is r0 a_t min_j (alpha_j + u (beta_j - beta_t)) - a_t, and every
  beta_j - beta_t is positive, so q rises (the path falls) as u rises. This is Proposition 1 of the paper for any
  terrain profile, not only a wall. The speed band [v_min, v_max] changes it in three exact ways:
    (a) v <= v_max: A >= A_lo(u) = mu (1 + u^2) / (r0 v_max)^2. A path passes the stations before the target only if
        A*(U) >= A_lo(U) (the fastest path of a band is highest at the upper angle while s < v_max^2 / (g U); the
        functions below refuse a longer range).
    (b) v >= v_min: A <= A_hi(u). If A*(U) <= A_hi(U) nothing changes. Otherwise the slowest path at the upper angle
        clears every station before the target, and the lowest path at the target is the lower of two paths of speed
        v_min: the one at the upper angle and the one at u_L = max(u_1, 0), where u_1 is the largest lower root, over
        the stations before the target, of K u^2 - beta_j u + K - alpha_j = 0 with K = mu / (r0 v_min)^2 (the path of
        speed v_min that grazes terrain). The height of a v_min path at the target is concave in u, so its minimum
        over [u_L, U] is at an end; below u_L the terrain-grazing paths are higher.
    (c) the highest path at the target is (U, A_lo(U)).
  The set of allowed (u, A) is connected, so every height between the lowest and the highest path is taken by some
  path. An asset standing on the ground at the target, of height h, therefore has a direct path if and only if a
  path passes (a), the highest path is at or above the target's ground, and the lowest path is at or below its top.
  The module returns, per band, the height above the target's ground of the lowest path ("critical height", 0 when
  the ground itself is struck, infinite when no path arrives); an asset of height h has a direct path iff the
  critical height is <= h. One number per place covers every asset height.

  Exactness. The envelope is exact for the profile as sampled (stations 5 m apart, straight between). A path that
  clears two neighbouring stations clears the straight ground between them when the path is concave; above the
  circular speed (1,678 m/s) it is convex in sphere-relative height by s^2 / 2R, 1.8e-6 m over a 5 m step. Map
  distance is taken as ground distance: the polar stereographic scale differs from 1 by under 4e-5 on this tile
  (0.1 m in 3 km). Heights of the terrain pack are quantised to 0.5 m.

THE SAMPLER (kept beside the envelope; it gives the exposure index)
-------------------------------------------------------------------
`sample_counts_bruteforce` follows every path of a grid of elevations and speeds station by station to its first
meeting with the terrain and counts the paths that pass through the asset's vertical segment. `index_counts` gives
the same counts without following paths (for each elevation of the grid the speeds that arrive form an interval;
the grid speeds inside it are counted); tests/test_ejecta.py holds one against the other, and both against the
envelope. Default grids: elevations every 0.1 degree, speeds every 10 m/s (the grid of Anderson et al. 2026).
The exposure index of a place is the share of the sampled paths launched in its direction (touchdown points x
elevations of the band x speeds) that reach the asset. It is a count over a grid, not a probability.

How fine must a sampler be for "no sampled path" to mean "no path"? The lowest path into a place leaves at the
upper angle of the band, so a sampler whose elevation grid holds that angle finds a path whenever the speeds that
arrive at that angle hold a grid speed. At the upper angle the arriving heights run from the critical height up to
the fastest path, and at ground distance s the height of a path moves by g s^2 (1 + U^2) / v^3 per unit of speed.
A sampler with speed step dv can therefore miss only paths that pass less than

    delta = g s^2 (1 + U^2) dv / v^3        (v: the speed of the lowest path, at least sqrt(g s / sin(2 theta))
                                             on level ground; near the pad, where the lowest path has speed v_min
                                             and need not leave at the upper angle, add s du)

above the critical height. With the default step of 10 m/s delta is about 24 m at 1,000 m and 41 m at 3,000 m in
the 0-6 degree band: "no sampled path" then says nothing about a 2 m asset. To decide a 2 m asset at 3,000 m the
step would have to be 1.4 m/s (0-3 degrees), 0.5 m/s (0-6) or 0.08 m/s (0-20), with the band's upper angle on the
elevation grid. The state is therefore never read from the sampler; it is read from the envelope, and the index is
reported beside it. A place can have a direct path and index 0 (a path exists between grid points); the reverse
cannot happen (tested). With steps of 0.002 degree and 0.01 m/s the sampler and the envelope agree (tested).

THE STATE ON THE MAP (PREREG7 sections 9 and 10)
------------------------------------------------
- Launch points: ground level (start height 0 m; 0.9 m swept) on the rim of the eroded area, a circle of radius 5 m
  (0 and 20 m swept) around the touchdown point; from the rim point in compass direction az the path leaves in
  direction az (radially outward). Elevation is measured from the local horizontal, not from the local slope.
- Landing circle: the touchdown point ranges over a circle of radius 50 m (100 m swept) around the pad centre,
  sampled as the centre plus rings (ring j of n has radius R j / n and 6 j points). A place has "no direct path"
  only if none exists from any sampled touchdown point. Places inside the circle plus the eroded radius have a
  direct path by definition.
- Terrain error: the terrain strictly between launch point and asset is lowered by 0.5 m; the asset's own ground
  and the launch point are unchanged.
- Stand-off: a place closer than 8 m (horizontally, along the ray, on the side away from the pad) to the last
  terrain point that a direct path strikes is not counted as having no direct path. "The last terrain point a
  grazing path touches" is taken as the last station before the place whose ground a direct path reaches; on a
  profile that is straight between stations that point is always a station.
- Range limit: places within 3,000 m of the pad centre (1,000 to 5,000 m swept). The 5 m terrain is used at every
  range (stations every 5 m): the cost allows it, and the 20 m layer is a block mean that lowers crests.
- Grid: 20 m cells aligned with the terrain pack's 20 m layer. Rays leave each touchdown point in `n_az`
  directions (2,160: 8.9 m apart at 3,075 m; more for a longer range). A cell takes the lowest critical height of
  all ray samples that fall inside it, from every touchdown point: the cell has "no direct path" for height h only
  if no sample in it is reached and none is inside the stand-off. This is on the side of "direct path": a shadow
  narrower than a cell does not show, and the far edge of a shadow is under-reported by up to one cell. Point
  targets (sites, road samples) are evaluated at the point itself, with a ray from every touchdown point through it.
- Launch cone (Proposition 2): a target whose ground lies above the straight line that leaves a launch point at the
  upper angle is reached from that point at no speed. `above_cone` reports it; it is implied by the envelope and
  tested against it.

PARAMETERS (value; source; status: R = pre-registered in PREREG7, A = adopted from a source, S = assumed here)
--------------------------------------------------------------------------------------------------------------
g                 1.62 m/s^2          lunarsim.atc G_MOON (the repository's constant); Anderson, Saxena and Metzger
                                      2026, npj Space Exploration 2:28, p. 6 ("lunar gravity (1.62 m s-2)")      A
R                 1,737.4 km          lunarsim.terrain.MOON_RADIUS_M, the reference sphere of the terrain product A
terrain           5 m LOLA tile       PGDA product 78 (Barker et al. 2021); PREREG7 10.1                          R
launch bands      0-3, 0-6, 0-12,     PREREG7 9. 0-3: Immer et al. 2011, Table 1 (five Apollo landings); 0-6 and
                  0-20 degrees        0-12: NTRS 20260000624 p. 8-9; 0-20: Anderson et al. 2026 p. 6              R
speeds            10 to 2,380 m/s     PREREG7 9; Anderson et al. 2026 p. 6                                        R
named case        1 km/s at 3 deg     PREREG7 9; NTRS 20260000624 p. 5 (the LUNEXT run)                           R
asset heights     2, 4, 6, 20, 30 m   PREREG7 9 and 10.5 (2 and 4 m ours; 6, 20, 30 m from NASA records, note 10) R
landing circle    50 m (100 m)        PREREG7 9 and 10.3, read as radii                                           R
eroded radius     5 m (0, 20 m)       PREREG7 10.2                                                                R
start height      0 m (0.9 m)         PREREG7 10.2; 0.9 m is Anderson et al. 2026 p. 6                            R
terrain error     0.5 m               PREREG7 9; Barker et al. 2021 (0.30 to 0.50 m RMS)                          R
stand-off         8 m                 PREREG7 9 and 10.4; NTRS 20260000624 p. 8 (a berm face to a medium lander)  R
range limit       3,000 m             PREREG7 9 (1,000 to 5,000 m swept)                                          R
bowl object       1 m                 PREREG7 10.10; Anderson et al. 2026 p. 2                                    R
watch point       2 m eye, <= 1,000 m PREREG7 9 (H23); line of sight by the arithmetic of Terrain.los_clearance_m R
radio             mast 10 m at BASE,  PREREG7 10.8; lunarsim/atc/radio.py defaults (rover antenna 2.5 m, reach
                  rover 2.5 m, 5 km   5 km, clearance margin 0 m; provisional there)                              A
station spacing   5 m                 the terrain's own spacing                                                   S
azimuths          2,160 (index: 720)  spacing under half a cell at the range limit                                S
touchdown points  centre + 4 rings    61 points (candidate pads: 2 rings, 19; sites: 10 rings, 331; road samples:
                                      6 rings, 127); convergence is reported by tools/atc/run_e60.py              S
cell              20 m                the terrain pack's coarse layer                                             S
index grids       0.1 deg, 10 m/s     Anderson et al. 2026 p. 6 (their grid)                                      A
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np

from . import safety as _rules                      # the ATC rules module holds the repository's G_MOON
from ..terrain import MOON_RADIUS_M

G_MOON = float(_rules.G_MOON)                       # m/s^2 (A)
R_MOON = float(MOON_RADIUS_M)                       # m (A)
MU = G_MOON * R_MOON ** 2                           # m^3/s^2
V_CIRCULAR = math.sqrt(G_MOON * R_MOON)             # m/s

BANDS_DEG = (3.0, 6.0, 12.0, 20.0)                  # R
HEIGHTS_M = (2.0, 4.0, 6.0, 20.0, 30.0)             # R
STATE_WORDS = ("direct path", "no direct path")
NOT_MODELLED = ("secondary ejecta", "collisions between grains", "fast dust that returns", "plume gas",
                "relief that channels the plume", "the lander's flyover path")


@dataclass(frozen=True)
class Params:
    """The registered conditions (PREREG7 sections 9 and 10) and the numerical choices (module docstring)."""
    bands_deg: Tuple[float, ...] = BANDS_DEG
    v_min: float = 10.0
    v_max: float = 2380.0
    heights_m: Tuple[float, ...] = HEIGHTS_M
    eroded_radius_m: float = 5.0
    start_height_m: float = 0.0
    circle_radius_m: float = 50.0
    circle_rings: int = 4
    terrain_error_m: float = 0.5
    standoff_m: float = 8.0
    range_limit_m: float = 3000.0
    step_m: float = 5.0
    n_az: int = 2160
    cell_m: float = 20.0
    index_dphi_deg: float = 0.1
    index_dv: float = 10.0
    index_n_az: int = 720

    def with_(self, **kw) -> "Params":
        d = dict(self.__dict__)
        d.update(kw)
        return Params(**d)

    def check_range(self, reach_m: float) -> None:
        """Claim (a) of the envelope needs s < v_max^2 / (g tan(theta_max))."""
        lim = self.v_max ** 2 / (G_MOON * math.tan(math.radians(max(self.bands_deg))))
        if reach_m >= lim:
            raise ValueError(f"range {reach_m:.0f} m is beyond v_max^2 / (g tan theta) = {lim:.0f} m: the envelope's "
                             "claim (a) does not hold there")


# ------------------------------------------------------------------------------------------------ closed forms
def conic_height(u, v, s, z0=0.0):
    """Height above the reference sphere, at ground distance s, of the path launched at height z0 with slope
    u = tan(elevation) and speed v (the paper's equation (2)). Broadcasts."""
    u, v, s, z0 = (np.asarray(k, dtype=np.float64) for k in (u, v, s, z0))
    r0 = R_MOON + z0
    psi = s / R_MOON
    a = 2.0 * np.sin(0.5 * psi) ** 2
    q = (MU * (1.0 + u * u) / (r0 * v * v) - 1.0) * a - u * np.sin(psi)
    return z0 - r0 * q / (1.0 + q)


def flat_range(v: float, theta_deg: float) -> float:
    """v^2 sin(2 theta) / g: where a path returns to its launch height on a plane (the paper's equation (1))."""
    return v * v * math.sin(2.0 * math.radians(theta_deg)) / G_MOON


def sphere_range(v: float, theta_deg: float) -> float:
    """Ground distance at which the conic returns to its launch radius R: s = 2 R atan(u / (vc^2 (1 + u^2) / v^2
    - 1)), vc^2 = g R. To first order this is flat_range x (1 + v^2 cos^2(theta) / (g R)): the curvature correction."""
    u = math.tan(math.radians(theta_deg))
    if v * v >= 2.0 * V_CIRCULAR ** 2:      # at or above escape speed: the path never comes back
        return math.inf
    den = V_CIRCULAR ** 2 * (1.0 + u * u) / (v * v) - 1.0
    # Phase 8 (U6): below escape speed the path is a bound ellipse. For den <= 0 (faster than a shallow circular
    # path) it lands beyond a quarter of the way round; atan2 keeps the half-angle in (0, pi) instead of returning inf
    return 2.0 * R_MOON * math.atan2(u, den)


def wall_shadow_length(H: float, d: float, theta_deg: float) -> float:
    """The paper's equation (6): L = H d / (d tan(theta) - H) on a plane, speeds free; inf if d tan(theta) <= H."""
    t = math.tan(math.radians(theta_deg))
    return math.inf if d * t <= H else H * d / (d * t - H)


def wall_shadow_edge(H: float, d: float, theta_deg: float, h: float = 0.0) -> float:
    """The paper's equation (5): the far edge x_h (from the launch point) of the places behind the wall where an
    asset of height h < H has no direct path."""
    t = math.tan(math.radians(theta_deg))
    k = d * t - H
    if k <= 0:
        return math.inf
    return d * (d * t + math.sqrt(d * d * t * t - 4.0 * h * k)) / (2.0 * k)


def wall_bounding_speed(H: float, d: float, theta_deg: float) -> float:
    """The paper's equation (7): the speed of the bounding path (plane)."""
    t = math.tan(math.radians(theta_deg))
    k = d * t - H
    return math.inf if k <= 0 else math.sqrt(G_MOON * d * d * (1.0 + t * t) / (2.0 * k))


def wall_grazing_slope(H: float, d: float, v: float) -> float:
    """The paper's equation (8): the launch slope of the lowest path of speed v over the wall; nan if none."""
    a = G_MOON * d * d / (2.0 * v * v)
    disc = d * d - 4.0 * a * (H + a)
    return math.nan if disc < 0 else (d - math.sqrt(disc)) / (2.0 * a)


def wall_shadow_length_speed(H: float, d: float, v: float, theta_deg: float) -> float:
    """Shadow on the ground at one speed (the paper's text after equation (8)): H d / (d u_c - H) if the grazing
    slope u_c is inside the band, else inf (no path of that speed in the band passes the wall)."""
    uc = wall_grazing_slope(H, d, v)
    if not (uc == uc) or uc > math.tan(math.radians(theta_deg)):
        return math.inf
    return H * d / (d * uc - H)


# ------------------------------------------------------------------------------------------------ the envelope
def _before(a: np.ndarray, fill: float) -> np.ndarray:
    """a shifted one station outward: entry t holds the value over the stations before t."""
    out = np.empty_like(a)
    out[:, 0] = fill
    out[:, 1:] = a[:, :-1]
    return out


def _stations(x, T, z0, err):
    """Shared geometry. x: (n_st,) or (n_ray, n_st); T: (n_ray, n_st) (nan = unknown: the ray ends there);
    z0: (n_ray,). Returns a dict of (n_ray, n_st) arrays."""
    T = np.asarray(T, dtype=np.float64)
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1:
        x = np.broadcast_to(x[None, :], T.shape)
    z0 = np.asarray(z0, dtype=np.float64).reshape(-1)
    r0 = (R_MOON + z0)[:, None]
    psi = x / R_MOON
    a = 2.0 * np.sin(0.5 * psi) ** 2
    s = np.sin(psi)
    bad = ~np.isfinite(T)
    Tt = np.where(bad, 0.0, T)
    rho = R_MOON + Tt
    inv_r0 = 1.0 / r0
    r0a = r0 * a
    alpha_t = (r0 - rho) / (rho * r0a) + inv_r0                # the station as a target: its own ground
    if err:
        rho_c = rho - err
        alpha_c = (r0 - rho_c) / (rho_c * r0a) + inv_r0        # the station as an obstacle (lowered by err)
    else:
        alpha_c = alpha_t.copy()
    alpha_c[bad] = np.inf
    beta = s / r0a
    return {"x": x, "a": a, "s": s, "r0": r0, "z0": z0[:, None], "bad": bad, "ended": np.logical_or.accumulate(bad, axis=1),
            "T": Tt, "rho": rho, "alpha_c": alpha_c, "alpha_t": alpha_t, "beta": beta}


def _radius(u, A, g):
    """Radius from the Moon's centre of the path (u, A) at the stations: r0 / (1 + q)."""
    q = A * g["r0"]
    q -= 1.0
    q = q * g["a"]
    q -= u * g["s"]
    q += 1.0
    return g["r0"] / q


def envelope(x, T, z0, bands_deg: Sequence[float] = BANDS_DEG, v_min: float = 10.0, v_max: float = 2380.0,
             terrain_error_m: float = 0.0, standoff_m: float = 0.0, want_cone: bool = True) -> Dict[str, np.ndarray]:
    """The exact envelope along rays (module docstring). x: station distances from the launch point (n_st,) or
    (n_ray, n_st), increasing; T: terrain height above the sphere at the stations (n_ray, n_st), nan where unknown;
    z0: height of the launch point above the sphere (n_ray,).

    Returns arrays of shape (n_band, n_ray, n_st):
      hcrit       height above the station's ground of the lowest direct path to it (0: the ground is struck;
                  inf: no path arrives; nan: beyond a station of unknown terrain). An asset of height h standing
                  there has a direct path iff hcrit <= h.
      standoff    True where the station is closer than standoff_m beyond the last struck station.
      above_cone  (with want_cone) True where the station's ground is above the straight line leaving the launch
                  point at the band's upper angle (Proposition 2).
    """
    if not v_min > 0 or not v_max >= v_min:
        raise ValueError("need 0 < v_min <= v_max")
    g = _stations(x, T, z0, float(terrain_error_m))
    r0, beta, alpha_c, alpha_t, rho, xs = g["r0"], g["beta"], g["alpha_c"], g["alpha_t"], g["rho"], g["x"]
    K = MU / (r0 * v_min) ** 2
    nb = len(bands_deg)
    hcrit = np.empty((nb,) + rho.shape)
    so = np.zeros((nb,) + rho.shape, dtype=bool)
    above = np.zeros((nb,) + rho.shape, dtype=bool) if want_cone else None
    u1 = None
    for b, deg in enumerate(bands_deg):
        U = math.tan(math.radians(deg))
        Ast = alpha_c + U * beta
        np.minimum.accumulate(Ast, axis=1, out=Ast)
        Ast = _before(Ast, np.inf)                               # over the stations before each target
        Alo = MU * (1.0 + U * U) / (r0 * v_max) ** 2
        Ahi = MU * (1.0 + U * U) / (r0 * v_min) ** 2
        slow = Ast > Ahi                                         # the slowest path at the upper angle clears
        rmin = _radius(U, np.minimum(Ast, Ahi), g)               # the lowest path at the upper angle
        cols = np.nonzero(slow.any(axis=0))[0]
        if len(cols):                                            # near the pad: also the v_min path at u_L
            k = int(cols[-1]) + 1
            if u1 is None:
                with np.errstate(invalid="ignore", over="ignore", divide="ignore"):
                    disc = beta * beta - 4.0 * K * (K - alpha_c)
                    ok = np.isfinite(disc) & (disc >= 0)
                    rminus = np.where(ok, 2.0 * (K - alpha_c) / (beta + np.sqrt(np.where(ok, disc, 0.0))), np.inf)
                    rminus[g["bad"]] = -np.inf                   # an unknown station is no obstacle
                u1 = _before(np.maximum.accumulate(rminus, axis=1), -np.inf)
            uL = np.minimum(np.maximum(u1[:, :k], 0.0), U)
            q = (K * (1.0 + uL * uL) * r0 - 1.0) * g["a"][:, :k] - uL * g["s"][:, :k]
            rL = r0 / (1.0 + q)
            rmin[:, :k] = np.where(slow[:, :k], np.minimum(rmin[:, :k], rL), rmin[:, :k])
        reach = (Ast >= Alo) & (Alo <= alpha_t + U * beta)      # a path passes, and the fastest is not below ground
        h = rmin - rho
        np.maximum(h, 0.0, out=h)
        h[~reach] = np.inf
        if standoff_m > 0:
            last = np.where(h == 0.0, xs, 0.0)                   # struck stations
            np.maximum.accumulate(last, axis=1, out=last)
            so[b] = (xs - _before(last, 0.0)) < standoff_m
        if want_cone:
            above[b] = rho > _radius(U, np.zeros_like(r0), g)    # A = 0 is the straight tangent line
        h[g["ended"]] = np.nan
        hcrit[b] = h
    return {"hcrit": hcrit, "standoff": so, "above_cone": above}


# ------------------------------------------------------------------------------------------------ the sampler
def phi_grid(band_deg: float, dphi_deg: float = 0.1) -> np.ndarray:
    """Elevations 0, dphi, ..., band (degrees)."""
    n = int(round(band_deg / dphi_deg))
    return np.arange(n + 1) * dphi_deg


def speed_grid(v_min: float = 10.0, v_max: float = 2380.0, dv: float = 10.0) -> np.ndarray:
    n = int(math.floor((v_max - v_min) / dv + 1e-9))
    return v_min + dv * np.arange(n + 1)


def sample_counts_bruteforce(x, T, z0, phis_deg, speeds, heights_m, terrain_error_m: float = 0.0) -> np.ndarray:
    """The sampler proper, for ONE ray: every (elevation, speed) path is followed over the stations to its first
    meeting with the terrain. Returns counts (n_phi, n_station, n_height): paths of that elevation that pass through
    the vertical segment [ground, ground + h] at the station, having stayed at or above the (lowered) terrain at
    every station before it. Memory n_phi x n_speed x n_station: for tests and single rays."""
    x = np.asarray(x, dtype=np.float64).reshape(-1)
    T = np.asarray(T, dtype=np.float64).reshape(-1)
    u = np.tan(np.radians(np.asarray(phis_deg, dtype=np.float64)))[:, None, None]
    v = np.asarray(speeds, dtype=np.float64)[None, :, None]
    z = conic_height(u, v, x[None, None, :], float(z0))
    bad = ~np.isfinite(T)
    Tt = np.where(bad, 0.0, T)
    clear = (z >= Tt - terrain_error_m) | bad
    alive = np.ones_like(clear)
    alive[:, :, 1:] = np.logical_and.accumulate(clear, axis=2)[:, :, :-1]
    out = np.empty((u.shape[0], len(x), len(heights_m)), dtype=np.int64)
    for k, h in enumerate(heights_m):
        out[:, :, k] = (alive & (z >= Tt) & (z <= Tt + h)).sum(axis=1)
    return out


def index_counts(x, T, z0, phis_deg, v_min: float, v_max: float, dv: float, heights_m, terrain_error_m: float = 0.0,
                 targets=None, band_edges_deg: Optional[Sequence[float]] = None) -> np.ndarray:
    """The same counts as the sampler without following paths, for many rays. For each elevation the speeds that
    arrive at a target form one interval; the speeds of the grid v_min, v_min + dv, ... <= v_max inside it are
    counted. targets: station indices (default: all).

    Returns (n_ray, n_phi, n_target, n_height) when band_edges_deg is None, else the counts summed over the
    elevations <= each band edge: (n_band, n_ray, n_target, n_height)."""
    g = _stations(x, T, z0, float(terrain_error_m))
    r0, beta, alpha_c = g["r0"], g["beta"], g["alpha_c"]
    n_ray, n_st = g["T"].shape
    tsel = np.arange(n_st) if targets is None else np.asarray(targets, dtype=np.int64)
    phis = np.asarray(phis_deg, dtype=np.float64)
    n_v = int(math.floor((v_max - v_min) / dv + 1e-9)) + 1
    v_top = v_min + dv * (n_v - 1)
    a_t, beta_t, rho_t = g["a"][:, tsel], beta[:, tsel], g["rho"][:, tsel]
    alpha0 = (r0 - rho_t) / (rho_t * r0 * a_t) + 1.0 / r0                          # the target's own ground
    alphah = [(r0 - (rho_t + h)) / ((rho_t + h) * r0 * a_t) + 1.0 / r0 for h in heights_m]
    ended_t = g["ended"][:, tsel]
    if band_edges_deg is None:
        out = np.zeros((n_ray, len(phis), len(tsel), len(heights_m)), dtype=np.int32)
    else:
        out = np.zeros((len(band_edges_deg), n_ray, len(tsel), len(heights_m)), dtype=np.int64)
    eps = 1e-9
    for i, deg in enumerate(phis):
        u = math.tan(math.radians(deg))
        Ast = _before(np.minimum.accumulate(alpha_c + u * beta, axis=1), np.inf)[:, tsel]
        Aup = np.minimum(Ast, alpha0 + u * beta_t)                                 # clears, and at or above ground
        C = MU * (1.0 + u * u) / (r0 * r0)
        with np.errstate(invalid="ignore", divide="ignore"):
            va = np.where(Aup > 0, np.sqrt(C / np.where(Aup > 0, Aup, 1.0)), np.inf)   # slowest speed that arrives
            lo = np.ceil((np.maximum(va, v_min) - v_min) / dv - eps)
            for k in range(len(heights_m)):
                Ah = alphah[k] + u * beta_t                                        # at or below the asset's top
                vb = np.where(Ah > 0, np.sqrt(C / np.where(Ah > 0, Ah, 1.0)), np.inf)
                hi = np.floor((np.minimum(vb, v_top) - v_min) / dv + eps)
                n = np.clip(hi - lo + 1.0, 0.0, float(n_v))
                n[ended_t] = 0.0
                n = n.astype(np.int32)
                if band_edges_deg is None:
                    out[:, i, :, k] = n
                else:
                    for b, edge in enumerate(band_edges_deg):
                        if deg <= edge + 1e-9:
                            out[b, :, :, k] += n
    return out


# ------------------------------------------------------------------------------------------------ terrain and rays
class FuncTerrain:
    """A terrain given by a function height(x, y) on a square tile (synthetic checks)."""

    def __init__(self, func: Callable, size_m: Tuple[float, float]):
        self._f = func
        self.size_m = (float(size_m[0]), float(size_m[1]))

    def height(self, x, y):
        x, y = np.asarray(x, dtype=np.float64), np.asarray(y, dtype=np.float64)
        return np.asarray(self._f(x, y), dtype=np.float64) + 0.0 * (x + y)


def touchdown_points(pad_xy: Sequence[float], radius_m: float, rings: int) -> np.ndarray:
    """The pad centre plus `rings` rings: ring j has radius radius_m j / rings and 6 j points (odd rings turned by
    half a step). 1 + 3 rings (rings + 1) points; rings = 0 or radius 0 gives the centre only."""
    pts = [(float(pad_xy[0]), float(pad_xy[1]))]
    if radius_m > 0:
        for j in range(1, int(rings) + 1):
            r = radius_m * j / rings
            n = 6 * j
            for k in range(n):
                a = 2.0 * math.pi * (k + 0.5 * (j % 2)) / n
                pts.append((pad_xy[0] + r * math.sin(a), pad_xy[1] + r * math.cos(a)))
    return np.array(pts, dtype=np.float64)


def _heights_on_tile(terrain, X, Y):
    w, hgt = terrain.size_m
    T = np.asarray(terrain.height(np.clip(X, 0.0, w), np.clip(Y, 0.0, hgt)), dtype=np.float64).copy()
    T[(X < 0) | (X > w) | (Y < 0) | (Y > hgt)] = np.nan
    return T


def ray_fan(terrain, c_xy, az_rad: np.ndarray, x: np.ndarray, eroded_radius_m: float, start_height_m: float):
    """Profiles from one touchdown point: the path of azimuth az starts on the rim of the eroded area at
    c + r_e (sin az, cos az) and runs outward. Returns X, Y, T of shape (n_az, n_st) and z0 (n_az,)."""
    dx, dy = np.sin(az_rad), np.cos(az_rad)
    px, py = c_xy[0] + eroded_radius_m * dx, c_xy[1] + eroded_radius_m * dy
    z0 = _heights_on_tile(terrain, px, py) + start_height_m
    X = px[:, None] + x[None, :] * dx[:, None]
    Y = py[:, None] + x[None, :] * dy[:, None]
    return X, Y, _heights_on_tile(terrain, X, Y), z0


# ------------------------------------------------------------------------------------------------ the map
class PadMap:
    """Critical heights on the 20 m grid around one pad (row 0 = south, as lunarsim.terrain).

    H[name] has shape (n_band, ny, nx), float32: the lowest height above ground of a direct path into the cell
    (0: struck or not counted; inf: none; nan: not assessed). Names: "full" (landing circle, terrain error and
    stand-off as given), "centre" (the pad centre as the only touchdown point), "no_standoff" (circle, no stand-off).
    cone[b]: every sample of the cell is above the launch cone of its touchdown point. dist: cell centre to pad."""

    def __init__(self, pad_xy, params: Params, x0: float, y0: float, nx: int, ny: int):
        self.pad_xy = (float(pad_xy[0]), float(pad_xy[1]))
        self.params = params
        self.x0, self.y0, self.nx, self.ny = x0, y0, nx, ny
        c = params.cell_m
        self.cx = x0 + (np.arange(nx) + 0.5) * c
        self.cy = y0 + (np.arange(ny) + 0.5) * c
        self.dist = np.hypot(self.cx[None, :] - self.pad_xy[0], self.cy[:, None] - self.pad_xy[1])
        self.H: Dict[str, np.ndarray] = {}
        self.cone: Optional[np.ndarray] = None
        self.n_touchdown = 0
        self.uncovered = 0

    def no_direct_path(self, band_index: int, height_m: float, name: str = "full") -> np.ndarray:
        """Boolean grid: the cell has no direct path for an asset of this height (False where not assessed)."""
        H = self.H[name][band_index]
        with np.errstate(invalid="ignore"):
            return H > height_m

    def shares(self, radii_m: Sequence[float], heights_m: Optional[Sequence[float]] = None, name: str = "full"):
        """Share of the cells within each radius of the pad centre that have no direct path:
        {band: {height: {radius: share}}} plus the cell counts. Cells that were not assessed are left out."""
        heights_m = self.params.heights_m if heights_m is None else heights_m
        out: Dict[str, Any] = {"cells": {}, "share": {}}
        H = self.H[name]
        for r in radii_m:
            out["cells"][f"{r:g}"] = int(((self.dist <= r) & ~np.isnan(H[0])).sum())
        for b, deg in enumerate(self.params.bands_deg):
            row: Dict[str, Any] = {}
            for h in heights_m:
                col = {}
                for r in radii_m:
                    m = (self.dist <= r) & ~np.isnan(H[b])
                    n = int(m.sum())
                    col[f"{r:g}"] = (float((H[b][m] > h).sum()) / n) if n else None
                row[f"{h:g}"] = col
            out["share"][band_key(deg)] = row
        return out


def band_key(deg: float) -> str:
    return f"0-{deg:g}"


def _window(pad_xy, p: Params) -> PadMap:
    """The grid window of a pad: cells aligned with the terrain's 20 m layer, covering the range limit."""
    c = p.cell_m
    half = p.range_limit_m + c
    ix0 = int(math.floor((pad_xy[0] - half) / c))
    iy0 = int(math.floor((pad_xy[1] - half) / c))
    nx = int(math.ceil((pad_xy[0] + half) / c)) - ix0
    ny = int(math.ceil((pad_xy[1] + half) / c)) - iy0
    return PadMap(pad_xy, p, ix0 * c, iy0 * c, nx, ny)


def pad_map(terrain, pad_xy, params: Params = Params(), names: Sequence[str] = ("full", "centre", "no_standoff"),
            chunk_rays: int = 360, touchdown: Optional[np.ndarray] = None, cone_wanted: bool = True) -> PadMap:
    """The map for one pad (module docstring, "The state on the map")."""
    p = params
    reach = p.range_limit_m + p.circle_radius_m + p.eroded_radius_m + 2.0 * p.cell_m
    p.check_range(reach)
    if 2.0 * math.pi * reach / p.n_az > p.cell_m / 1.5:
        raise ValueError("too few azimuths: rays are more than 2/3 of a cell apart at the range limit")
    c = p.cell_m
    pm = _window(pad_xy, p)
    nx, ny = pm.nx, pm.ny
    ix0, iy0 = int(round(pm.x0 / c)), int(round(pm.y0 / c))
    nb = len(p.bands_deg)
    H = {n: np.full((nb, ny * nx), np.inf, dtype=np.float32) for n in names}
    cone = np.ones((nb, ny * nx), dtype=bool)
    td = touchdown_points(pad_xy, p.circle_radius_m, p.circle_rings) if touchdown is None else np.asarray(touchdown)
    n_st = int(math.ceil(reach / p.step_m))
    x = p.step_m * np.arange(1, n_st + 1, dtype=np.float64)
    az_all = 2.0 * math.pi * np.arange(p.n_az) / p.n_az
    inrange = (pm.dist <= p.range_limit_m).ravel()
    unassessed = np.zeros(ny * nx, dtype=bool)
    for k, cxy in enumerate(td):
        seen = np.zeros(ny * nx, dtype=bool)
        for i0 in range(0, p.n_az, chunk_rays):
            az = az_all[i0:i0 + chunk_rays]
            X, Y, T, z0 = ray_fan(terrain, cxy, az, x, p.eroded_radius_m, p.start_height_m)
            env = envelope(x, T, z0, p.bands_deg, p.v_min, p.v_max, p.terrain_error_m, p.standoff_m, want_cone=cone_wanted)
            ix = np.floor(X / c).astype(np.int64) - ix0
            iy = np.floor(Y / c).astype(np.int64) - iy0
            ok = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny)
            cell = (iy * nx + ix)[ok]
            known = ~np.isnan(env["hcrit"][0][ok])
            seen[cell[known]] = True
            unassessed[cell[~known]] = True
            for b in range(nb):
                h = env["hcrit"][b][ok].astype(np.float32)
                h[~known] = np.inf
                heff = np.where(env["standoff"][b][ok], np.float32(0.0), h)
                if "full" in H:
                    np.minimum.at(H["full"][b], cell, heff)
                if "no_standoff" in H:
                    np.minimum.at(H["no_standoff"][b], cell, h)
                if "centre" in H and k == 0:
                    np.minimum.at(H["centre"][b], cell, heff)
                if cone_wanted:
                    np.logical_and.at(cone[b], cell, env["above_cone"][b][ok])
        unassessed |= inrange & ~seen
    inside = (pm.dist <= p.circle_radius_m + p.eroded_radius_m).ravel()
    centre_inside = (pm.dist <= p.eroded_radius_m).ravel()
    for n, arr in H.items():
        arr[:, centre_inside if n == "centre" else inside] = 0.0
        arr[:, unassessed & ~inside] = np.nan
        arr[:, ~inrange] = np.nan
        pm.H[n] = arr.reshape(nb, ny, nx)
    cone[:, inside | ~inrange] = False
    pm.cone = cone.reshape(nb, ny, nx) if cone_wanted else None
    pm.n_touchdown = len(td)
    pm.uncovered = int((unassessed & inrange & ~inside).sum())
    return pm


def pad_index_map(terrain, pad_xy, params: Params = Params(), every: int = 4, chunk_rays: int = 240,
                  touchdown: Optional[np.ndarray] = None) -> Dict[str, Any]:
    """Exposure index on the grid of pad_map: for every cell, the share of the sampled paths launched towards it
    (touchdown points x elevations of the band x speeds) that pass through an asset of each height standing at the
    nearest ray sample (nearest of `index_n_az` azimuths, nearest station of every `every`-th). Returns
    {"index": (n_band, n_height, ny, nx) float32, "n_paths": per band}."""
    p = params
    reach = p.range_limit_m + p.circle_radius_m + p.eroded_radius_m + 2.0 * p.cell_m
    pm = _window(pad_xy, p)
    nx, ny, c = pm.nx, pm.ny, p.cell_m
    CX, CY = np.meshgrid(pm.cx, pm.cy)
    td = touchdown_points(pad_xy, p.circle_radius_m, p.circle_rings) if touchdown is None else np.asarray(touchdown)
    n_st = int(math.ceil(reach / p.step_m))
    x = p.step_m * np.arange(1, n_st + 1, dtype=np.float64)
    tsel = np.arange(every - 1, n_st, every)
    az_all = 2.0 * math.pi * np.arange(p.index_n_az) / p.index_n_az
    phis = phi_grid(max(p.bands_deg), p.index_dphi_deg)
    nb, nh = len(p.bands_deg), len(p.heights_m)
    n_v = len(speed_grid(p.v_min, p.v_max, p.index_dv))
    acc = np.zeros((nb, nh, ny, nx), dtype=np.float64)
    for cxy in td:
        cnt = np.zeros((nb, p.index_n_az, len(tsel), nh), dtype=np.int64)
        for i0 in range(0, p.index_n_az, chunk_rays):
            az = az_all[i0:i0 + chunk_rays]
            _, _, T, z0 = ray_fan(terrain, cxy, az, x, p.eroded_radius_m, p.start_height_m)
            cnt[:, i0:i0 + chunk_rays] = index_counts(x, T, z0, phis, p.v_min, p.v_max, p.index_dv, p.heights_m,
                                                      p.terrain_error_m, targets=tsel, band_edges_deg=p.bands_deg)
        dxc, dyc = CX - cxy[0], CY - cxy[1]
        rho = np.hypot(dxc, dyc) - p.eroded_radius_m
        ia = np.rint(np.arctan2(dxc, dyc) / (2.0 * math.pi) * p.index_n_az).astype(np.int64) % p.index_n_az
        it = np.clip(np.rint((rho / p.step_m - every) / every).astype(np.int64), 0, len(tsel) - 1)
        acc += np.moveaxis(cnt[:, ia, it, :], -1, 1)
    n_paths = {band_key(d): int(len(td) * (int(round(d / p.index_dphi_deg)) + 1) * n_v) for d in p.bands_deg}
    idx = np.empty((nb, nh, ny, nx), dtype=np.float32)
    for b, d in enumerate(p.bands_deg):
        idx[b] = acc[b] / n_paths[band_key(d)]
    idx[:, :, pm.dist > p.range_limit_m] = np.nan
    idx[:, :, pm.dist <= p.circle_radius_m + p.eroded_radius_m] = 1.0
    return {"index": idx, "n_paths": n_paths, "x0": pm.x0, "y0": pm.y0, "cell_m": c}


# ------------------------------------------------------------------------------------------------ point targets
def point_states(terrain, pad_xy, targets_xy, params: Params = Params(), rings: Optional[int] = None,
                 index: bool = False, index_rings: Optional[int] = None, touchdown: Optional[np.ndarray] = None
                 ) -> Dict[str, np.ndarray]:
    """Assets standing at given points (sites, road samples): one ray from every touchdown point through the point,
    stations at most step_m apart, the last one at the point.

    Returns arrays over (n_band, n_target):
      hcrit        lowest critical height over the touchdown points (0 where a touchdown point puts the target
                   inside the stand-off or the target is inside the landing circle; inf: no direct path at any
                   height; nan: a ray leaves the tile)
      hcrit_raw    the same without the stand-off
      hcrit_centre the pad centre as the only touchdown point (with the stand-off)
      above_cone   above the launch cone of every touchdown point
    and, with index=True, "index" (n_band, n_target, n_height): the exposure index (index_rings touchdown points)."""
    p = params
    tg = np.asarray(targets_xy, dtype=np.float64).reshape(-1, 2)
    td = (touchdown_points(pad_xy, p.circle_radius_m, p.circle_rings if rings is None else rings)
          if touchdown is None else np.asarray(touchdown))
    td_i = touchdown_points(pad_xy, p.circle_radius_m, p.circle_rings if index_rings is None else index_rings)
    nb, nt, nh = len(p.bands_deg), len(tg), len(p.heights_m)
    out = {"hcrit": np.full((nb, nt), np.inf), "hcrit_raw": np.full((nb, nt), np.inf),
           "hcrit_centre": np.full((nb, nt), np.inf), "above_cone": np.ones((nb, nt), dtype=bool)}
    if index:
        out["index"] = np.zeros((nb, nt, nh))
        phis = phi_grid(max(p.bands_deg), p.index_dphi_deg)
        n_v = len(speed_grid(p.v_min, p.v_max, p.index_dv))
    dpad = np.hypot(tg[:, 0] - pad_xy[0], tg[:, 1] - pad_xy[1])
    if len(tg):
        p.check_range(float(dpad.max()) + p.circle_radius_m + p.eroded_radius_m)

    def fan(points, t):
        """Rays from the rim points of `points` to target t: the same number of stations on every ray (at most
        step_m apart), the last one at the target."""
        d = tg[t][None, :] - points
        dist = np.hypot(d[:, 0], d[:, 1])
        L = dist - p.eroded_radius_m
        e = d / np.maximum(dist, 1e-12)[:, None]
        px, py = points[:, 0] + p.eroded_radius_m * e[:, 0], points[:, 1] + p.eroded_radius_m * e[:, 1]
        n = max(1, int(math.ceil(max(float(L.max()), 1e-9) / p.step_m)))
        x = np.arange(1, n + 1)[None, :] * (np.maximum(L, 1e-6) / n)[:, None]
        T = _heights_on_tile(terrain, px[:, None] + x * e[:, 0:1], py[:, None] + x * e[:, 1:2])
        z0 = _heights_on_tile(terrain, px, py) + p.start_height_m
        return x, T, z0, n, L, np.isnan(T).any(axis=1) | np.isnan(z0)

    for t in range(nt):
        inside = dpad[t] <= p.circle_radius_m + p.eroded_radius_m
        if inside:
            for key in ("hcrit", "hcrit_raw"):
                out[key][:, t] = 0.0
            out["above_cone"][:, t] = False
            if index:
                out["index"][:, t, :] = 1.0
            if dpad[t] <= p.eroded_radius_m:
                out["hcrit_centre"][:, t] = 0.0
                continue
        x, T, z0, n, L, off = fan(td, t)
        use = L > 0                                              # a touchdown point whose eroded area holds the target
        env = envelope(x, np.where(np.isnan(T), 0.0, T), np.where(np.isnan(z0), 0.0, z0), p.bands_deg, p.v_min, p.v_max,
                       p.terrain_error_m, p.standoff_m)
        h = np.where(use[None, :], env["hcrit"][:, :, n - 1], 0.0)
        heff = np.where(env["standoff"][:, :, n - 1], 0.0, h)
        ab = env["above_cone"][:, :, n - 1] & use[None, :]
        unknown = bool(off.any())
        if not inside:
            out["hcrit"][:, t] = np.nan if unknown else heff.min(axis=1)
            out["hcrit_raw"][:, t] = np.nan if unknown else h.min(axis=1)
            out["above_cone"][:, t] = ab.all(axis=1) & (not unknown)
        out["hcrit_centre"][:, t] = np.nan if off[0] else heff[:, 0]
        if index and not inside:
            x, T, z0, n, L, off = fan(td_i, t)
            cnt = np.zeros((nb, nh))
            if not off.any():
                for r0_ in range(0, len(td_i), 64):
                    sl = slice(r0_, r0_ + 64)
                    c_ = index_counts(x[sl], T[sl], z0[sl], phis, p.v_min, p.v_max, p.index_dv, p.heights_m,
                                      p.terrain_error_m, targets=[n - 1], band_edges_deg=p.bands_deg)
                    cnt += (c_[:, :, 0, :] * (L[sl] > 0)[None, :, None]).sum(axis=1)
                    cnt += (~(L[sl] > 0)).sum() * np.array([(int(round(deg / p.index_dphi_deg)) + 1) * n_v
                                                             for deg in p.bands_deg])[:, None]
            for b, deg in enumerate(p.bands_deg):
                out["index"][b, t, :] = (np.nan if off.any() else
                                         cnt[b] / (len(td_i) * (int(round(deg / p.index_dphi_deg)) + 1) * n_v))
    return out


# ------------------------------------------------------------------------------------------------ sight lines and radio
def los_clearance(terrain, a, b, h_a: float, h_b: float, step_m: float = 5.0) -> float:
    """Smallest height of the straight sight line above the terrain between a and b: the arithmetic of
    lunarsim.terrain.Terrain.los_clearance_m (stations linspace(0, L, ceil(L / step) + 1), chord bulge
    s (L - s) / 2R, inner stations only). Uses the terrain's own routine when it has one."""
    if hasattr(terrain, "los_clearance_m"):
        return float(terrain.los_clearance_m(a, b, h_a=h_a, h_b=h_b, step_m=step_m))
    a, b = np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64)
    L = float(np.hypot(*(b - a)))
    if L <= 0:
        return float(h_a)
    n = max(1, int(math.ceil(L / step_m)))
    s = np.linspace(0.0, L, n + 1)
    z = terrain.height(a[0] + s / L * (b[0] - a[0]), a[1] + s / L * (b[1] - a[1]))
    if len(s) <= 2:
        return float(min(h_a, h_b))
    line = z[0] + h_a + (z[-1] + h_b - z[0] - h_a) * s / L
    return float(np.min(line[1:-1] - (z[1:-1] + s[1:-1] * (L - s[1:-1]) / (2.0 * R_MOON))))


RADIO_MAST_M = 10.0          # A: lunarsim/atc/radio.py, the mast at BASE
RADIO_ROVER_M = 2.5          # A: lunarsim/atc/radio.py, the rover antenna
RADIO_D_MAX_M = 5000.0       # A: lunarsim/atc/radio.py DEFAULT_D_MAX_M (provisional there)


def mast_link(terrain, base_xy, pts_xy, h_mast: float = RADIO_MAST_M, h_rover: float = RADIO_ROVER_M,
              d_max_m: float = RADIO_D_MAX_M) -> np.ndarray:
    """The rule of lunarsim.atc.radio.RadioMesh.link with its defaults, for points that are not in the mesh file:
    a link to the mast at BASE exists when the distance is at most d_max_m and the terrain clearance of the straight
    ray from h_mast above BASE to h_rover above the point is > 0 (margin 0 m, no Fresnel requirement). For points of
    the mesh file tools/atc/run_e60.py asks RadioMesh itself and counts where the two agree."""
    pts = np.asarray(pts_xy, dtype=np.float64).reshape(-1, 2)
    out = np.zeros(len(pts), dtype=bool)
    for i, q in enumerate(pts):
        d = math.hypot(q[0] - base_xy[0], q[1] - base_xy[1])
        out[i] = d <= d_max_m and (d == 0 or los_clearance(terrain, base_xy, q, h_mast, h_rover) > 0)
    return out


def watch_points(terrain, pm: PadMap, band_deg: float = 6.0, eye_m: float = 2.0, within_m: float = 1000.0,
                 target_heights_m: Sequence[float] = (0.0, 4.0)) -> Dict[str, Any]:
    """Cells within `within_m` of the pad centre, outside the landing circle, that have no direct path for an
    observer of height eye_m in the band (landing circle, terrain error and stand-off as in pm) and a straight sight
    line from eye_m above the cell centre to the pad centre. The sight line is tested to each height in
    target_heights_m above the pad centre (0 m: the touchdown point itself; 4 m: the body of a lander, PREREG7 10.5).
    Returns the candidate cells and, per target height, the mask of watch points."""
    p = pm.params
    b = list(p.bands_deg).index(band_deg)
    cand = pm.no_direct_path(b, eye_m) & (pm.dist <= within_m) & (pm.dist > p.circle_radius_m)
    iy, ix = np.nonzero(cand)
    xy = np.stack([pm.cx[ix], pm.cy[iy]], axis=1) if len(ix) else np.zeros((0, 2))
    sees = {}
    for ht in target_heights_m:
        sees[f"{ht:g}"] = np.array([los_clearance(terrain, q, pm.pad_xy, eye_m, ht) > 0 for q in xy], dtype=bool)
    return {"xy": xy, "iy": iy, "ix": ix, "dist": pm.dist[iy, ix], "above_cone": pm.cone[b][iy, ix], "sees": sees,
            "n_no_direct_path": int(len(ix))}


# ------------------------------------------------------------------------------------------------ candidate pads
def candidate_pads(terrain, base_xy, spacing_m: float = 100.0, within_m: float = 3000.0, max_slope_deg: float = 5.0,
                   radius_m: float = 100.0) -> List[Dict[str, Any]]:
    """Grid posts every spacing_m around the base (the base itself left out), within within_m of it, that pass the
    test of lunarsim.terrain.place_pads with its defaults: the tilt of the mean surface over a disc of radius_m
    (slope_stat "plane") is at most max_slope_deg and the whole disc is on the tile. place_pads has no roughness
    limit; the roughness of the post's 20 m cell is reported beside the slope. Needs a lunarsim.terrain.Terrain."""
    from ..terrain import plane_slope_deg
    px = terrain.px20
    rad = max(1, int(round(radius_m / px)))
    splane = plane_slope_deg(terrain.z20, px, rad)
    rough = terrain.roughness20()
    rows, cols = terrain.z20.shape
    n = int(within_m // spacing_m)
    out = []
    for j in range(-n, n + 1):
        for i in range(-n, n + 1):
            if (i == 0 and j == 0) or (i * i + j * j) * spacing_m ** 2 > within_m ** 2:
                continue
            x, y = base_xy[0] + i * spacing_m, base_xy[1] + j * spacing_m
            cj, ci = int(y // px), int(x // px)
            if not (rad <= ci < cols - rad and rad <= cj < rows - rad):
                continue
            s = float(splane[cj, ci])
            if s <= max_slope_deg:
                out.append({"id": f"C{i:+03d}{j:+03d}", "xy_m": [float(x), float(y)], "slope_plane_deg": round(s, 3),
                            "roughness_m": round(float(rough[cj, ci]), 3),
                            "dist_base_m": round(math.hypot(i, j) * spacing_m, 1),
                            "z_m": round(float(terrain.height(x, y)), 1)})
    return out


def n_grid_posts(spacing_m: float = 100.0, within_m: float = 3000.0) -> int:
    n = int(within_m // spacing_m)
    return sum(1 for j in range(-n, n + 1) for i in range(-n, n + 1)
               if (i or j) and (i * i + j * j) * spacing_m ** 2 <= within_m ** 2)


# ------------------------------------------------------------------------------------------------ one speed, one angle
def stereo_track(origin_map_xy, az_rad: np.ndarray, s: np.ndarray):
    """Great-circle tracks on the sphere, in the polar stereographic map frame of the terrain products (true scale
    at the pole, radius R): from a map point, in map azimuths az (0 = +Y, 90 = +X), at ground distances s. The
    projection is conformal, so a map azimuth is a true direction. Returns X, Y of shape (n_az, n_s)."""
    X0, Y0 = float(origin_map_xy[0]), float(origin_map_xy[1])
    k = 4.0 * R_MOON * R_MOON

    def inv(X, Y):
        d = k + X * X + Y * Y
        return np.array([4.0 * R_MOON * X / d, 4.0 * R_MOON * Y / d, -(k - X * X - Y * Y) / d])

    p0 = inv(X0, Y0)
    eps = 1.0
    ex = inv(X0 + eps, Y0) - p0
    ey = inv(X0, Y0 + eps) - p0
    ex, ey = ex / np.linalg.norm(ex), ey / np.linalg.norm(ey)
    t = np.sin(az_rad)[:, None] * ex[None, :] + np.cos(az_rad)[:, None] * ey[None, :]
    t -= (t @ p0)[:, None] * p0[None, :]
    t /= np.linalg.norm(t, axis=1)[:, None]
    psi = np.asarray(s, dtype=np.float64) / R_MOON
    P = np.cos(psi)[None, :, None] * p0[None, None, :] + np.sin(psi)[None, :, None] * t[:, None, :]
    den = 1.0 - P[..., 2]
    return 2.0 * R_MOON * P[..., 0] / den, 2.0 * R_MOON * P[..., 1] / den


def single_case(terrain, pad_xy, phi_deg: float, v: float, n_az: int = 2880, step_m: float = 5.0,
                eroded_radius_m: float = 5.0, start_height_m: float = 0.0, far_height: Optional[Callable] = None,
                far_step_m: float = 40.0, far_max_m: float = 400_000.0, chunk: int = 360) -> Dict[str, np.ndarray]:
    """One speed and one elevation in every direction from the pad centre's eroded rim (the published LUNEXT case
    is 1 km/s at 3 degrees): each path is followed over the 5 m tile to its first station at or below the terrain.
    With far_height(X_map, Y_map) (a wider, coarser elevation model in the map frame of the terrain pack) a path that
    leaves the tile is followed on along its great circle. Returns per azimuth: contact_m (distance from the launch
    point to the first contact; inf if none found), where ("tile", "far", "none"), exit_m (distance at which the
    path leaves the 5 m tile; inf if it lands inside) and clear (n_az, n_st): height of the path above the ground at
    the tile stations before contact (nan after contact and off the tile)."""
    u = math.tan(math.radians(phi_deg))
    w, hgt = terrain.size_m
    n_st = int(math.ceil(math.hypot(w, hgt) / step_m))
    x = step_m * np.arange(1, n_st + 1, dtype=np.float64)
    az_all = 2.0 * math.pi * np.arange(n_az) / n_az
    contact = np.full(n_az, np.inf)
    exit_m = np.full(n_az, np.inf)
    where = np.full(n_az, "none", dtype=object)
    clear = np.full((n_az, n_st), np.nan, dtype=np.float32)
    z0_all = np.empty(n_az)
    x0, y0 = (terrain.meta["origin_xy_m"] if hasattr(terrain, "meta") else (0.0, 0.0))
    for i0 in range(0, n_az, chunk):
        az = az_all[i0:i0 + chunk]
        X, Y, T, z0 = ray_fan(terrain, pad_xy, az, x, eroded_radius_m, start_height_m)
        z0_all[i0:i0 + chunk] = z0
        z = conic_height(u, v, x[None, :], z0[:, None])
        on = np.isfinite(T)
        hit = on & (z <= np.where(on, T, 0.0))
        first_hit = np.where(hit.any(axis=1), hit.argmax(axis=1), n_st)
        first_off = np.where((~on).any(axis=1), (~on).argmax(axis=1), n_st)
        landed = first_hit < first_off
        idx = np.arange(len(az))
        contact[i0:i0 + chunk] = np.where(landed, x[np.minimum(first_hit, n_st - 1)], np.inf)
        exit_m[i0:i0 + chunk] = np.where(landed, np.inf, x[np.minimum(first_off, n_st - 1)])
        for r in idx:
            where[i0 + r] = "tile" if landed[r] else "none"
            e = min(first_hit[r], first_off[r])
            clear[i0 + r, :e] = (z[r, :e] - T[r, :e]).astype(np.float32)
    if far_height is not None:
        rim = np.stack([pad_xy[0] + eroded_radius_m * np.sin(az_all) + x0, pad_xy[1] + eroded_radius_m * np.cos(az_all) + y0], axis=1)
        todo = np.nonzero(where == "none")[0]
        s = np.arange(far_step_m, far_max_m + far_step_m, far_step_m)
        for r in todo:
            Xf, Yf = stereo_track(rim[r], az_all[r:r + 1], s)
            keep = s >= exit_m[r]
            Tf = np.asarray(far_height(Xf[0][keep], Yf[0][keep]), dtype=np.float64)
            zf = conic_height(u, v, s[keep], z0_all[r])
            bad = ~np.isfinite(Tf)
            hit = (~bad) & (zf <= np.where(bad, 0.0, Tf))
            if hit.any() and (not bad.any() or hit.argmax() < bad.argmax()):
                contact[r] = s[keep][hit.argmax()]
                where[r] = "far"
    return {"az_deg": np.degrees(az_all), "contact_m": contact, "where": where, "exit_m": exit_m, "clear": clear,
            "x": x}


# ------------------------------------------------------------------------------------------------ the ideal bowl
def bowl_profile(x, radius_m: float, depth_m: float, outer_slope: float = 0.0):
    """Height, relative to the rim, of an ideal bowl along a line from its centre: a paraboloid of rim radius
    radius_m and depth depth_m (z = depth ((x / radius)^2 - 1) inside), and outside the rim ground that falls away
    at `outer_slope` (rise over run; 0 = flat at rim level; negative = rising)."""
    x = np.asarray(x, dtype=np.float64)
    return np.where(x <= radius_m, depth_m * ((x / radius_m) ** 2 - 1.0), -outer_slope * (x - radius_m))


def bowl_zone(radius_m: float, ratio: float, band_deg: float = 20.0, object_m: float = 1.0, v_min: float = 10.0,
              v_max: float = 2380.0, start_height_m: float = 0.9, outer_slope: float = 0.0, step_m: float = 1.0,
              reach_radii: float = 6.0) -> Dict[str, float]:
    """Anderson, Saxena and Metzger's set-up on an ideal bowl of depth-to-diameter `ratio`: paths start
    start_height_m above the lowest point, at 0 to band_deg and v_min to v_max, in two dimensions; no terrain error,
    no stand-off, one launch point. Returns the width (m) of the places beyond the rim where an object of height
    object_m has no direct path while some path still passes over the rim ("umbrella zone" in their words), the
    largest gap between the ground and the lowest path there, and whether any path leaves the bowl at all."""
    depth = ratio * 2.0 * radius_m
    n = int(math.ceil(reach_radii * radius_m / step_m))
    x = step_m * np.arange(1, n + 1, dtype=np.float64)
    T = bowl_profile(x, radius_m, depth, outer_slope)[None, :]
    z0 = np.array([-depth + start_height_m])
    env = envelope(x, T, z0, (band_deg,), v_min, v_max, 0.0, 0.0)
    h = env["hcrit"][0, 0]
    out = x > radius_m
    passes = bool(np.isfinite(h[out]).any())
    zone = out & np.isfinite(h) & (h > object_m)
    return {"width_m": float(zone.sum() * step_m), "max_gap_m": float(np.max(h[out & np.isfinite(h)])) if passes else math.inf,
            "any_path_leaves": passes, "inside_all_reached": bool((h[~out] <= object_m).all())}


def bowl_threshold(radius_m: float, kind: str = "zone", band_deg: float = 20.0, object_m: float = 1.0, lo: float = 0.01,
                   hi: float = 0.30, tol: float = 1e-4, **kw) -> float:
    """The smallest depth-to-diameter ratio of an ideal bowl at which (kind "zone") a zone at least object_m tall
    exists beyond the rim, or (kind "contained") no path leaves the bowl. Bisection; both properties are monotone
    in the ratio for the ideal shape."""
    def f(r):
        z = bowl_zone(radius_m, r, band_deg, object_m, **kw)
        return (z["width_m"] > 0 or not z["any_path_leaves"]) if kind == "zone" else (not z["any_path_leaves"])
    if not f(hi):
        return math.nan
    while hi - lo > tol:
        mid = 0.5 * (lo + hi)
        if f(mid):
            hi = mid
        else:
            lo = mid
    return hi
