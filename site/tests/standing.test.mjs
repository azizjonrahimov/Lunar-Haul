// Phase 9: no rover drives through a building, and no rover waits on a road another one drives (src/world/standing.js).
// Run on the real roads of the scene the Systems pages show (public/dispatch/roads.json, staged by the build).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { densify, local, chooseSide, fit, blocked, centre, park } from '../src/world/standing.js';

const file = JSON.parse(readFileSync(new URL('../public/dispatch/roads.json', import.meta.url), 'utf8'));
const routes = file.edges.filter(e => e.pts).map(e => e.pts), pts = densify([...routes, ...Object.values(file.sites).map(s => [s])]);
// the footprints of the two buildings, from the catalogue's sizes (habitat 15.6 m long with its airlock, three solar towers)
const FP = { BASE: { gap: 5.5, depth: 18, half: 4.6 }, POWER: { gap: 6, depth: 31, half: 15.5 } };
const distToRect = ([u, v], s, e, fp) => Math.hypot(Math.max(e - u, 0, u - (e + s * fp.depth)), Math.max(Math.abs(v) - s * fp.half, 0));

test('densify leaves no gap longer than the step', () => {
  const d = densify([[[0, 0], [100, 0], [100, 35]]], 10);
  for (let i = 1; i < d.length; i++) assert.ok(Math.hypot(d[i][0] - d[i - 1][0], d[i][1] - d[i - 1][1]) <= 10 + 1e-9);
  assert.deepEqual(d[0], [0, 0]); assert.deepEqual(d.at(-1), [100, 35]);
});

test('the old fault: a habitat on its road point lies across the roads at a diorama\'s size', () => {
  const node = file.sites.BASE, P = local(pts, node, [1, 0]);
  // as it was drawn: centred on the point, 26 times its size
  const s = 26, hit = P.some(([u, v]) => Math.abs(u) < s * 9 && Math.abs(v) < s * 4.6);
  assert.ok(hit, 'roads ran through the habitat');
  assert.ok(P.filter(([u, v]) => Math.abs(u) < s * 9 && Math.abs(v) < s * 4.6).length > 50);
});

for (const name of ['BASE', 'POWER']) {
  test(`${name}: beside its road point, every road keeps half a rover clear, at every size`, () => {
    const node = file.sites[name], fp = FP[name], side = chooseSide(pts, node, fp), P = local(pts, node, side.dir);
    assert.ok(Math.abs(Math.hypot(...side.dir) - 1) < 1e-12);
    for (const m of [4, 30, 60, 75, 120]) for (const want of [1, 5, 9, 14.5, 26]) {
      const f = fit(P, fp, want, m);
      assert.ok(f.s >= 1 && f.s <= want + 1e-9, `scale ${f.s} for want ${want}`);
      assert.ok(f.e >= m + f.s * fp.gap - 1e-9);
      if (f.s > 1) {
        assert.equal(blocked(P, fp, f.s, f.e, m), false, `m=${m} want=${want}`);
        const least = Math.min(...P.map(p => distToRect(p, f.s, f.e, fp)));
        assert.ok(least >= m - 1e-6, `${name}: a road passes ${least.toFixed(1)} m from the building, less than ${m} m (scale ${f.s.toFixed(1)})`);
      }
      assert.ok(centre(fp, f.s, f.e) * f.s > f.e);
    }
  });
  test(`${name}: at a diorama's usual size the building is not shrunk to nothing`, () => {
    const node = file.sites[name], fp = FP[name], side = chooseSide(pts, node, fp), f = fit(local(pts, node, side.dir), fp, 12, 70);
    assert.ok(f.s >= 6, `drawn at ${f.s.toFixed(1)} times its size`);
  });
}

test('a rover waits beside the ways that are driven, not on them', () => {
  // Cargo Dispatch: the way from the pad to the depot passes the building site 10 m from its road point
  const out = file.edges.find(e => e.a === 'PAD_A' && e.b === 'DEPOT').pts, near = Math.min(...densify([out]).map(p => Math.hypot(p[0] - file.sites.CONSTR[0], p[1] - file.sites.CONSTR[1])));
  assert.ok(near < 40, `the way passes ${near.toFixed(0)} m from the building site: a rover on the point stood in it`);
  const r = 160, way = densify([out]), spot = park(way, file.sites.CONSTR, r);
  assert.ok(Math.min(...way.map(p => Math.hypot(p[0] - spot[0], p[1] - spot[1]))) >= r - 1e-6);
  assert.ok(Math.hypot(spot[0] - file.sites.CONSTR[0], spot[1] - file.sites.CONSTR[1]) <= 4 * r);
  // and clear of a rover that waits already
  const second = park(way, file.sites.CONSTR, r, [{ x: spot[0], y: spot[1], r: 120 }]);
  assert.ok(Math.hypot(second[0] - spot[0], second[1] - spot[1]) >= 120 + r / 2 - 1e-6);
});

test('with no free spot the one with the most room is returned, never the road point', () => {
  const ring = Array.from({ length: 360 }, (_, i) => [Math.cos(i * Math.PI / 180) * 50, Math.sin(i * Math.PI / 180) * 50]);
  const spot = park(densify([ring, [[0, 0]]]), [0, 0], 200);
  assert.ok(Math.hypot(...spot) >= 200);
});
