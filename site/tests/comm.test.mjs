// Rover Communication (F-82d): the page's arithmetic on the real height map and the real road, and the built page.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { inflateSync } from 'node:zlib';
import { png16 } from '../src/finder/core.js';
import { heightField, sight, relays, links, relay, dense, profile, project, earthState, SKYLINE_BASE_DEG, MAST_M } from '../src/comm/model.js';

const pub = f => new URL(`../public/${f}`, import.meta.url);
const meta = JSON.parse(readFileSync(pub('terrain/hero/meta.json'), 'utf8'));
const H = heightField(await png16(readFileSync(pub('terrain/hero/height_20m.png')), async z => inflateSync(z)), meta);
const scene = JSON.parse(readFileSync(pub('scenes/P2/scene.json'), 'utf8')), rb = readFileSync(pub('scenes/P2/routes.bin'));
const route = leg => { const m = scene.routes.items.find(q => q.leg === leg), f = new Float32Array(rb.buffer, rb.byteOffset + m.offset, 4 * m.n); return Array.from({ length: m.n }, (_, i) => [f[4 * i], f[4 * i + 1]]); };

test('the height map reads the heights the scene package gives its sites', () => {
  for (const [name, [x, y, z]] of Object.entries(scene.sites)) assert.ok(Math.abs(H.z(x, y) - z) < 1.5, `${name}: ${H.z(x, y)} against ${z}`);
});

test('sight: flat ground lets two antennas see each other; a wall between them does not', () => {
  const flat = { z: () => 0 }, wall = { z: x => (x > 480 && x < 520 ? 30 : 0) };
  assert.equal(sight(flat, [0, 0], [1000, 0]).ok, true);
  const w = sight(wall, [0, 0], [1000, 0]);
  assert.equal(w.ok, false); assert.ok(w.over > 27 && w.over < 28, `the wall stands ${w.over} m above the line`); assert.ok(w.at[0] > 480 && w.at[0] < 520);
  // the Moon's curve alone hides a far antenna: the horizon of a 2.5 m mast is about 2.9 km, so two of them part at twice that
  assert.equal(sight(flat, [0, 0], [5000, 0]).ok, true); assert.equal(sight(flat, [0, 0], [7000, 0]).ok, false);
  assert.equal(MAST_M, 2.5);
});

test('the scene on the real road: no straight line from the home base to the oxygen plant, three rovers in between', () => {
  const road = route('BASE->ISRU'), mid = relays(H, road), nodes = [road[0], ...mid, road[road.length - 1]];
  const direct = sight(H, nodes[0], nodes[nodes.length - 1]);
  assert.equal(direct.ok, false); assert.ok(direct.over > 10, 'a hill, not a rounding error, stands in the way');
  assert.equal(mid.length, 3, 'the page has three rovers and says "three rovers"');
  for (let i = 1; i < nodes.length; i++) assert.equal(sight(H, nodes[i - 1], nodes[i]).ok, true, `hop ${i} has a clear line`);
  for (const m of mid) assert.ok(dense(road).some(p => Math.hypot(p[0] - m[0], p[1] - m[1]) < 1e-6), 'a rover stands on the road');
  const adj = links(H, nodes), all = nodes.map(() => true);
  const way = relay(adj, all, 0, nodes.length - 1);
  assert.equal(way.ok, true); assert.deepEqual(way.path, [0, 1, 2, 3, 4]);
  // take any one rover away and the message does not arrive: a rover (or the base) keeps it
  for (let k = 1; k <= 3; k++) {
    const w = relay(adj, all.map((v, i) => i !== k), 0, nodes.length - 1);
    assert.equal(w.ok, false, `without rover ${k}`); assert.equal(w.held, w.path[w.path.length - 1]); assert.ok(w.held < k);
  }
});

test('relay: the fewest hops; with no way through, the node nearest the goal keeps the message', () => {
  const adj = [[0, 1, 1, 0], [1, 0, 1, 0], [1, 1, 0, 1], [0, 0, 1, 0]].map(r => r.map(Boolean));
  assert.deepEqual(relay(adj, [true, true, true, true], 0, 3).path, [0, 2, 3]);
  const w = relay(adj, [true, true, false, true], 0, 3);
  assert.equal(w.ok, false); assert.equal(w.held, 1); assert.deepEqual(w.path, [0, 1]);
});

test('the side view: the straight line is under the drawn ground at the hill; no link dips more than a metre into it', () => {
  const road = route('BASE->ISRU'), mid = relays(H, road), nodes = [road[0], ...mid, road[road.length - 1]], A = nodes[0], B = nodes[nodes.length - 1];
  const G = profile(H, A, B), D = G[G.length - 1][0], P = nodes.map(q => project(H, A, B, q)), ground = s => { const i = Math.min(G.length - 2, Math.floor(s / D * (G.length - 1))), f = (s - G[i][0]) / (G[i + 1][0] - G[i][0]); return G[i][1] + f * (G[i + 1][1] - G[i][1]); };
  const line = (a, b, s) => a.z + MAST_M + (s - a.s) / (b.s - a.s) * (b.z - a.z);
  const block = sight(H, A, B), bs = project(H, A, B, block.at).s;
  assert.ok(ground(bs) - line(P[0], P[P.length - 1], bs) > 20, 'the hill stands well above the straight line in the picture');
  for (const p of P) assert.ok(Math.abs(p.side) <= 25, `a rover stands ${p.side} m to the side of the line`);
  for (let i = 1; i < P.length; i++) { assert.ok(P[i].s > P[i - 1].s); for (let s = P[i - 1].s + 5; s < P[i].s - 5; s += 5) assert.ok(ground(s) - line(P[i - 1], P[i], s) < 1, `hop ${i} at ${s} m`); }
});

test('Earth at the scene\'s hour: below the base\'s skyline, so the switch starts off', async () => {
  const hz = JSON.parse(readFileSync(pub('comms/horizons_dark_sample.json'), 'utf8')), base = Object.entries(hz.points).find(([k, p]) => /BASE/i.test(k) || /BASE/i.test(p.name || p.site || ''))[1];
  const sky = Object.values(base).find(v => Array.isArray(v) && v.length === hz.bearing.n);
  assert.ok(Math.abs(Math.min(...sky) - SKYLINE_BASE_DEG[0]) < 0.06 && Math.abs(Math.max(...sky) - SKYLINE_BASE_DEG[1]) < 0.06, `the base's skyline runs from ${Math.min(...sky)} to ${Math.max(...sky)}`);
  const { DAY } = await import('../src/scene/diorama.js'), c = scene.chunks.find(q => DAY.t >= q.t0 && DAY.t < q.t1), buf = readFileSync(pub(`scenes/P2/${c.file}`)), h = c.hourly;
  const f = new Float32Array(buf.buffer, buf.byteOffset + h.offset, h.rows * h.cols), col = n => scene.hourly_columns.indexOf(n), row = (Math.floor(DAY.t) - h.first_hour) * h.cols;
  const top = f[row + col('earth_el_deg')] + f[row + col('earth_radius_deg')];
  assert.equal(earthState(top), 'down', `the top of Earth's disc stands at ${top} degrees`);
  assert.equal(earthState(-1.4), 'edge'); assert.equal(earthState(2), 'up');
});

test('the built page: three numbers from the Earth-link study; the Earth-sky view has moved here', () => {
  const html = readFileSync(new URL('../dist/communication/index.html', import.meta.url), 'utf8');
  const N = JSON.parse(readFileSync(new URL('../../data/stories/resolved/earth-horizon.json', import.meta.url), 'utf8')).numbers;
  const cards = /<ul class="facts[^"]*"[^>]*>([\s\S]*?)<\/ul>/.exec(html)[1], vals = [...cards.matchAll(/<span class="v">([^<]*)<\/span>/g)].map(m => +m[1].replace(/[^\d.]/g, ''));
  const M = JSON.parse(readFileSync(new URL('../../data/stories/resolved/month-without-earth.json', import.meta.url), 'utf8')).numbers;
  assert.deepEqual(vals, [Math.round(N.base_link.value), Math.round(N.done_dte.value), +M.without_hand.value.toFixed(1)]);
  assert.equal(M.with_hand.value, 0, 'the card says "it was zero"'); assert.ok(N.done_always.value >= 90, 'the card says "nearly all"');
  assert.match(html, /<details class="deeper" id="earth-sky">/);
  assert.match(html, /id="es-sky"/); assert.match(html, /id="es-cal"/);
  assert.match(html, /Lunar Rover Interaction Protocol/);
  assert.equal(existsSync(new URL('../dist/research/earth-sky/index.html', import.meta.url)) && !/http-equiv="refresh"/.test(readFileSync(new URL('../dist/research/earth-sky/index.html', import.meta.url), 'utf8')), false, 'the old Earth-sky page is a redirect now');
});
