"""A STAND-IN for the Landing Safety page (F-84) until BACKEND's ejecta map (B-125/B-129) is ready.

Not a result and not the method of lunarsim/atc/ejecta.py: a plain sight-line sketch on the 20 m height map, so the
page's frame can be built and looked at. A place counts as "in the straight throw" of a pad when a vacuum arc from
the pad's ground, launched at 0.5 to 3 degrees and no faster than 2,380 m/s, lands on an asset standing there without
meeting the ground first (the Moon's curve included). No landing circle, no terrain error, no stand-off, no bounce.

Writes site/data/mock/landing_safety.json ("mock": true). Run from the repository root:
    .venv/Scripts/python site/scripts/mock-landing-safety.py
"""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
HERO = ROOT / 'site' / 'public' / 'terrain' / 'hero'
META = json.loads((HERO / 'meta.json').read_text())
Z = np.asarray(Image.open(HERO / 'height_20m.png'), dtype=np.float64) * META['z_encoding']['scale_m_per_unit'] + META['z_encoding']['offset_m']
SLOPE = np.asarray(Image.open(HERO / 'slope_20m.png'), dtype=np.float64)
SIZE, PX = META['size_m'][1], 20.0
R = 1737400.0
ROADS = json.loads((ROOT / 'site' / 'public' / 'dispatch' / 'roads.json').read_text())
SITES = ROADS['sites']

WIN = dict(x0=6400.0, y0=5900.0, size=3000.0, n=60)        # the window the page shows, 50 m cells
ASSETS = {'BASE': 4.0, 'POWER': 6.0, 'DEPOT': 2.0, 'CONSTR': 2.0, 'ISRU': 4.0}   # heights, PLAN-phase7 14.4
G, VMAX = 1.62, 2380.0                                     # lunar gravity; Anderson's top speed
RANGE = 3000.0
LANDER_TOP = 8.0                                           # what a watcher must see


def h(x, y):
    c, r = x / PX - 0.5, (SIZE - y) / PX - 0.5
    c0, r0 = int(math.floor(c)), int(math.floor(r)); fc, fr = c - c0, r - r0
    c0 = min(max(c0, 0), Z.shape[1] - 2); r0 = min(max(r0, 0), Z.shape[0] - 2)
    a, b, cc, d = Z[r0, c0], Z[r0, c0 + 1], Z[r0 + 1, c0], Z[r0 + 1, c0 + 1]
    return (a * (1 - fc) + b * fc) * (1 - fr) + (cc * (1 - fc) + d * fc) * fr


def clear(p, zp, q, zq, step=10.0):
    """Nothing in the ground between (p, zp) and (q, zq); the Moon's curve lifts the ground between them."""
    D = math.dist(p, q); n = max(2, int(D / step))
    for i in range(1, n):
        t = i / n; s = t * D
        g = h(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) + s * (D - s) / (2 * R)
        if g > zp + (zq - zp) * t + 0.05: return False
    return True


def thrown(pad, zpad, q, height):
    """True if some throw from the pad (launch angle up to 3 degrees, speed up to 2,380 m/s, vacuum arc) lands on part
    of an asset of this height at q without meeting the ground first."""
    D = math.dist(pad, q)
    if D < 1 or D > RANGE: return D < 1
    zq = h(*q) - D * D / (2 * R)                 # the Moon's curve: far ground sits lower
    for part in (height, height / 2):
        dz = zq + part - zpad
        for deg in (0.5, 1.0, 1.5, 2.0, 2.5, 3.0):
            a = math.radians(deg); lift = D * math.tan(a) - dz
            if lift <= 0: continue
            k = lift / (D * D)                   # y(s) = s tan a - k s^2 passes through (D, dz)
            if G * D * D / (2 * math.cos(a) ** 2 * lift) > VMAX ** 2: continue
            n = max(2, int(D / 10.0)); ok = True
            for i in range(1, n):
                sx = i / n * D
                if h(pad[0] + (q[0] - pad[0]) * sx / D, pad[1] + (q[1] - pad[1]) * sx / D) - sx * sx / (2 * R) > zpad + sx * math.tan(a) - k * sx * sx + 0.05: ok = False; break
            if ok: return True
    return False


def candidates():
    base = SITES['BASE']; out = []
    for x in np.arange(WIN['x0'] + 150, WIN['x0'] + WIN['size'], 250.0):
        for y in np.arange(WIN['y0'] + 150, WIN['y0'] + WIN['size'], 250.0):
            d = math.dist((x, y), base)
            if not 500 <= d <= 1700: continue
            if min(math.dist((x, y), s) for s in SITES.values()) < 200: continue
            if SLOPE[int((SIZE - y) / PX), int(x / PX)] > 6: continue
            out.append((float(x), float(y)))
    picked = [tuple(SITES['PAD_A']), tuple(SITES['PAD_B'])]   # the base's own two pads first, then spread out
    while len(picked) < 9 and out:
        best = max(out, key=lambda p: min(math.dist(p, q) for q in picked)); picked.append(best); out.remove(best)
    return picked


def road_points():
    seen, edges = set(), []
    for e in ROADS['edges']:
        if not isinstance(e.get('pts'), list): continue
        key = tuple(sorted((e['a'], e['b'])))
        if key in seen: continue
        seen.add(key); edges.append([tuple(p) for p in e['pts']])
    return edges


def walk(pts, i, ok):
    """From pts[i], the nearer of the two directions along the road to a point where ok() holds: the path there."""
    best = None
    for d in (1, -1):
        j, path, L = i, [pts[i]], 0.0
        while 0 <= j + d < len(pts):
            L += math.dist(pts[j], pts[j + d]); j += d; path.append(pts[j])
            if ok(pts[j]):
                if best is None or L < best[0]: best = (L, path)
                break
    return best


def main():
    edges = road_points(); pads = []
    xs = [WIN['x0'] + (i + 0.5) * WIN['size'] / WIN['n'] for i in range(WIN['n'])]
    ys = [WIN['y0'] + WIN['size'] - (j + 0.5) * WIN['size'] / WIN['n'] for j in range(WIN['n'])]   # row 0 = north
    for k, pad in enumerate(candidates()):
        zpad = h(*pad) + 0.5
        grid = [''.join('1' if thrown(pad, zpad, (x, y), 2.0) else '0' for x in xs) for y in ys]
        assets = {a: thrown(pad, zpad, tuple(SITES[a]), ht) for a, ht in ASSETS.items()}
        exposed = lambda p: thrown(pad, zpad, p, 2.0)
        hill_km = km_km = 0.0
        for pts in edges:
            for a, b in zip(pts, pts[1:]):
                L, mid = math.dist(a, b), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                if exposed(mid): hill_km += L / 1000
                if math.dist(mid, pad) < 1000: km_km += L / 1000
        # three rovers on exposed road near the pad, and where each goes under each rule
        spots = [(pts, i) for pts in edges for i in range(0, len(pts), 3) if 150 < math.dist(pts[i], pad) < 1100 and exposed(pts[i])]
        rovers = []
        while spots and len(rovers) < 3:
            pts, i = max(spots, key=lambda s: min([math.dist(s[0][s[1]], r['at']) for r in rovers] or [1e9]))
            spots.remove((pts, i))
            hill = walk(pts, i, lambda p: not exposed(p)); km = walk(pts, i, lambda p: math.dist(p, pad) >= 1000)
            rovers.append({'at': pts[i], 'hill': hill[1] if hill else None, 'km': km[1] if km else None})
        watch = None
        for r in sorted(((math.dist((x, y), pad), x, y) for x in xs[::2] for y in ys[::2])):
            if r[0] < 300: continue          # outside the landing circle and clear of the pad on the map
            if r[0] > 1200: break
            q = (r[1], r[2]); zq = h(*q)
            if not exposed(q) and clear(q, zq + 2.0, pad, zpad - 0.5 + LANDER_TOP): watch = q; break
        name = {0: 'PAD_A', 1: 'PAD_B'}.get(k)
        pads.append({'id': name or f'C{k}', 'xy_m': [round(pad[0]), round(pad[1])], 'pad_to_base_m': round(math.dist(pad, SITES['BASE'])),
                     'grid': grid, 'assets_in_throw': assets, 'roads_closed_km': {'hill': round(hill_km, 2), 'km': round(km_km, 2)},
                     'rovers': [{k2: ([[round(c) for c in p] for p in v] if isinstance(v, list) else [round(c) for c in v]) if v else None for k2, v in r.items()} for r in rovers],
                     'watch_xy_m': [round(c) for c in watch] if watch else None})
        print(name or f'C{k}', pad, sum(row.count('1') for row in grid), assets, round(hill_km, 2), round(km_km, 2), len(rovers), watch)
    out = {'format': 'lunarhaul-landing-safety', 'version': 1, 'mock': True,
           'mock_note': 'FRONTEND stand-in made by site/scripts/mock-landing-safety.py: vacuum arcs at 0.5 to 3 degrees on the 20 m height map, no landing circle, terrain error or stand-off; not the ejecta map. Replace with BACKEND\'s file.',
           'window': WIN, 'cell_m': WIN['size'] / WIN['n'], 'grid_meaning': "row 0 is north; '1': a straight low throw from the pad reaches a 2 m rover there; '0': it cannot",
           'asset_heights_m': ASSETS, 'sites': {k: SITES[k] for k in ['BASE', 'POWER', 'DEPOT', 'CONSTR', 'ISRU', 'PAD_A', 'PAD_B']},
           'roads': [[[round(c) for c in p] for p in pts] for pts in edges if any(WIN['x0'] <= p[0] <= WIN['x0'] + WIN['size'] and WIN['y0'] <= p[1] <= WIN['y0'] + WIN['size'] for p in pts)],
           'pads': pads}
    dst = ROOT / 'site' / 'data' / 'mock' / 'landing_safety.json'
    dst.write_text(json.dumps(out, separators=(',', ':')) + '\n')
    print(dst, dst.stat().st_size // 1024, 'KB')


if __name__ == '__main__':
    main()
