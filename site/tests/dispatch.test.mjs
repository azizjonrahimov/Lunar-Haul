// Cargo Dispatch (B-134, LEAD's note of 5 Dec): one road set. The page's road file is cut from the scene package; the
// lines drawn and the times shown come from the same terrain routes; the study's road list gives other minutes, shown
// at Details depth only, and never another winner.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { dispatchRoads, lightingAt } from '../lib/dispatch-data.mjs';
import { roads, terrain, roadList, bids, duration } from '../src/dispatch/bids.js';
import { DAY } from '../src/scene/diorama.js';

const SITE = fileURLToPath(new URL('..', import.meta.url)), ROOT = join(SITE, '..');
const have = existsSync(join(ROOT, 'data', 'scenes', DAY.scene, 'scene.json'));
const skip = !have && 'no scene package';
const len = p => p.slice(1).reduce((s, q, i) => s + Math.hypot(q[0] - p[i][0], q[1] - p[i][1]), 0);
const main = readFileSync(join(SITE, 'src', 'dispatch', 'main.js'), 'utf8');

test('roads(): shortest ways; a one-way edge is not driven backwards', () => {
  const g = { sites: ['A', 'B', 'C'].map(name => ({ name })), edges: [{ a: 'A', b: 'B', dist: 1 }, { a: 'B', b: 'C', dist: 1 }, { a: 'A', b: 'C', dist: 5 }] };
  assert.equal(roads(g).km('C', 'A'), 2); assert.deepEqual(roads(g).path('A', 'C'), ['A', 'B', 'C']);
  const one = roads(g, { directed: true });
  assert.equal(one.km('A', 'C'), 2); assert.throws(() => one.km('C', 'A'), /no road/);
  assert.equal(duration(0.6), '36 min'); assert.equal(duration(1.83), '1 h 50 min');
});

test('the road file: every edge of the road list both ways, the engine\'s route at the scene\'s lighting, ends on the sites', { skip }, () => {
  const d = dispatchRoads(), index = JSON.parse(readFileSync(join(ROOT, 'data', 'scenes', DAY.scene, 'scene.json'), 'utf8'));
  assert.equal(d.lighting, lightingAt(join(ROOT, 'data', 'scenes', DAY.scene), index, DAY.t));
  assert.ok(index.roads.lighting.includes(d.lighting)); assert.notEqual(d.lighting, 'night', 'the scene is a daylight moment');
  assert.equal(d.edges.length, index.roads.items.length);
  const graph = JSON.parse(readFileSync(join(ROOT, 'data', 'site_graph.json'), 'utf8'));
  for (const e of graph.edges) for (const [a, b] of [[e.a, e.b], [e.b, e.a]]) {
    const x = d.edges.find(q => q.a === a && q.b === b);
    assert.ok(x, `${a} -> ${b} is not in the file`);
    assert.ok(Math.abs(x.road_km - e.dist) < 0.001, `${a} -> ${b}: the road list says ${e.dist} km`);
  }
  for (const e of d.edges) {
    const bothPads = e.a.startsWith('PAD') && e.b.startsWith('PAD');
    assert.equal(e.pts === null, bothPads, `${e.a} -> ${e.b}: only pad to pad has no terrain route`);
    if (!e.pts) continue;
    const item = index.routes.items[index.roads.items.find(q => q.a === e.a && q.b === e.b).routes[d.lighting]];
    assert.equal(e.m, item.length_m); assert.equal(e.pts.length, item.n);
    assert.ok(Math.abs(len(e.pts) - e.m) < 0.01 * e.m + 2, `${e.a} -> ${e.b}: the points are ${len(e.pts).toFixed(0)} m long, the engine's length is ${e.m} m`);
    assert.ok(Math.hypot(e.pts[0][0] - d.sites[e.a][0], e.pts[0][1] - d.sites[e.a][1]) < 5, `${e.a} -> ${e.b} does not start at ${e.a}`);
    assert.ok(Math.hypot(e.pts.at(-1)[0] - d.sites[e.b][0], e.pts.at(-1)[1] - d.sites[e.b][1]) < 5, `${e.a} -> ${e.b} does not end at ${e.b}`);
  }
});

test('the line and its time are one road: a time is the drawn way\'s length over the speed', { skip }, () => {
  const d = dispatchRoads(), T = terrain(d);
  for (const [a, b] of [['PAD_A', 'DEPOT'], ['ISRU', 'PAD_A'], ['CONSTR', 'PAD_A']]) {
    const line = T.line(a, b);
    assert.ok(Math.abs(len(line) / 1000 - T.km(a, b)) < 0.01 * T.km(a, b) + 0.002, `${a} -> ${b}: drawn ${len(line).toFixed(0)} m, timed ${(1000 * T.km(a, b)).toFixed(0)} m`);
    assert.ok(Math.hypot(line[0][0] - d.sites[a][0], line[0][1] - d.sites[a][1]) < 5 && Math.hypot(line.at(-1)[0] - d.sites[b][0], line.at(-1)[1] - d.sites[b][1]) < 5);
  }
  const [r] = bids([{ id: 'X', at: 'PAD_A', speedKmh: 3, capacityKg: 300 }], { from: 'PAD_A', to: 'DEPOT', kg: 300 }, T);
  assert.ok(Math.abs(r.hours - T.km('PAD_A', 'DEPOT') / 3) < 1e-12);
  // the job is one road: from the pad to the cargo depot, no place passed twice
  assert.match(main, /const JOB = \{ from: 'PAD_A', to: 'DEPOT' \};/);
  assert.deepEqual(T.path('PAD_A', 'DEPOT'), ['PAD_A', 'DEPOT']);
});

test('the study\'s road list never names another winner than the terrain routes, in every case the page can show', { skip }, () => {
  const d = dispatchRoads(), T = terrain(d), L = roadList(d), cat = JSON.parse(readFileSync(join(ROOT, 'lunarsim', 'catalog-v1.json'), 'utf8'));
  const entries = cat.entries || cat.vehicles || cat, entry = id => (Array.isArray(entries) ? entries.find(e => e.id === id) : entries[id]);
  const setup = [...main.matchAll(/\{ id: '(\w+)', name: '[^']+', at: '(\w+)'/g)].map(m => ({ id: m[1], at: m[2] }));
  assert.equal(setup.length, 3, 'the three rovers of the page');
  const R = setup.map(r => ({ ...r, speedKmh: entry(r.id).speed_kmh.value, capacityKg: entry(r.id).capacity_kg.value }));
  let cases = 0;
  for (let mask = 0; mask < 8; mask++) for (const load of R) {
    const rs = R.map((r, i) => ({ ...r, away: !!(mask & (1 << i)) })), job = { from: 'PAD_A', to: 'DEPOT', kg: load.capacityKg };
    const w = x => (x.find(a => a.wins) || {}).id;
    assert.equal(w(bids(rs, job, T)), w(bids(rs, job, L)), `load ${load.capacityKg} kg, away ${rs.filter(r => r.away).map(r => r.id)}`);
    cases++;
  }
  assert.equal(cases, 24);
});

test('the page: times say "about", the road-list minutes are Details only, the road file is the one source', () => {
  assert.match(main, /dispatch\/roads\.json/); assert.doesNotMatch(main, /site_graph\.json'\)/, 'the page still loads the road list file');
  assert.match(main, /class="d-listed details-only"/);
  assert.match(main, /const about = hours => `about \$\{duration\(hours\)\}`/);
  const html = readFileSync(join(SITE, 'dispatch', 'index.html'), 'utf8');
  assert.match(html, /<p class="small muted details-only d-note">[^<]*road list/i);
  const scene = readFileSync(join(SITE, 'src', 'dispatch', 'scene3d.js'), 'utf8');
  assert.doesNotMatch(scene, /pkg\.routes\.find/, 'the 3D view picks its own route again');
});
