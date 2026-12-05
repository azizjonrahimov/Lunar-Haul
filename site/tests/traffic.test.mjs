// F-82d: Traffic Control. The arithmetic of the two scenes (src/traffic/model.js) on the real scene package and
// catalogue, the constants it takes from the Python model, and the built page.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';
import { len, along, cut, beside, crossing, circle, narrowRoad, ring, clock, minutes, NOTICE_MIN, HEAD_M } from '../src/traffic/model.js';

const ROOT = join(import.meta.dirname, '..', '..'), J = p => JSON.parse(readFileSync(join(ROOT, p), 'utf8'));
const scene = J('site/public/scenes/P2/scene.json'), cat = J('lunarsim/catalog-v1.json');
const rb = readFileSync(join(ROOT, 'site/public/scenes/P2/routes.bin')), f32 = new Float32Array(rb.buffer, rb.byteOffset, rb.byteLength / 4);
const route = leg => { const m = scene.routes.items.find(q => q.leg === leg); assert.ok(m, leg); const o = m.offset / 4, p = []; for (let i = 0; i < m.n; i++) p.push([f32[o + 4 * i], f32[o + 4 * i + 1]]); return p; };
const entry = id => (Array.isArray(cat.entries) ? cat.entries.find(e => e.id === id) : cat.entries[id]);
const rovers = [{ ...v('LTV'), loaded: false }, { ...v('HAUL'), loaded: true }];
function v(id) { const e = entry(id); return { speedKmh: e.speed_kmh.value, lengthM: e.dims.length_m.value }; }

test('paths: length, a point along, a cut and the ring crossing', () => {
  const p = [[0, 0], [100, 0], [100, 50]];
  assert.equal(len(p), 150);
  assert.deepEqual(along(p, 125).pt, [100, 25]);
  assert.deepEqual(cut(p, 50, 125), [[50, 0], [100, 0], [100, 25]]);
  assert.deepEqual(beside([[0, 0], [0, 100]], 50, 9).map(Math.round), [9, 50]);          // driving north, to the right is east
  assert.deepEqual(beside([[0, 0], [0, 100]], 50, 9, true).map(Math.round), [-9, 50]);   // driving south, to the right is west
  assert.equal(crossing([[0, 0], [200, 0]], [0, 0], 150), 150);
  assert.equal(crossing([[0, 0], [100, 0]], [0, 0], 150), null);
  const c = circle([5, 5], 10, 8); assert.equal(c.length, 9); for (const q of c) assert.ok(Math.abs(Math.hypot(q[0] - 5, q[1] - 5) - 10) < 1e-9);
});

test('narrow road: the first to ask drives through, the other waits until the stretch is clear', () => {
  const road = route('CONSTR->ISRU'), L = len(road), stretch = [0.36 * L, 0.63 * L];
  assert.ok(stretch[0] >= HEAD_M.far && L - stretch[1] >= HEAD_M.far, 'both rovers start on the road');
  for (const first of [0, 1]) {
    const R = narrowRoad({ stretch, rovers, first });
    assert.equal(R.winner, first); assert.equal(R.why, 'first');
    assert.ok(R.arrive[R.winner] < R.arrive[R.loser]);
    assert.ok(R.wait > 0, 'the other reaches its entry while the stretch is taken');
    // never both inside the stretch: sample the film's whole time
    for (let t = 0; t <= R.end; t += 1) {
      const a = R.at(0, t), b = R.at(1, t), inA = a > stretch[0] && a - rovers[0].lengthM < stretch[1], inB = b < stretch[1] && b + rovers[1].lengthM > stretch[0];
      assert.ok(!(inA && inB), `both in the stretch at ${t} s (first ${first})`);
    }
    assert.ok(Math.abs(R.at(R.loser, R.go) - (R.loser === 0 ? stretch[0] : stretch[1])) < 1e-6, 'the one that waits stands at its entry');
  }
  const T = narrowRoad({ stretch, rovers, first: 'same' });
  assert.ok(Math.abs(T.arrive[0] - T.arrive[1]) < 1e-9); assert.equal(T.winner, 1); assert.equal(T.why, 'loaded');   // the loaded hauler before the empty rover
  assert.equal(narrowRoad({ stretch, rovers: [{ ...rovers[0], loaded: true }, { ...rovers[1], loaded: false }], first: 'same' }).winner, 0);
});

test('the ring: its numbers are the scene package\'s and the model\'s', () => {
  const pad = scene.sites.PAD_A, w = scene.keepout_windows.find(q => q[2] === 'PAD_A' && 5099.47 >= q[0] && 5099.47 <= q[1]), land = scene.landings.find(q => q.pad === 'PAD_A' && q.t_h >= w[0] && q.t_h <= w[1]);
  assert.ok(w && land);
  const R = w[3] * 1000, c = [pad[0], pad[1]], lineIn = crossing(route('PAD_A@1->DEPOT'), c, R), lineOut = crossing(route('SCI_1->PAD_A@1'), c, R);
  assert.ok(lineIn > 0 && lineOut > 0);
  const Q = ring({ window: [w[0], w[1]], landH: land.t_h, inside: { toLineM: lineIn, speedKmh: rovers[0].speedKmh }, outside: { toLineM: lineOut, speedKmh: rovers[1].speedKmh } });
  assert.equal(Math.round(Q.closedMin), 60); assert.equal(Math.round(Q.landMin - Q.noticeMin), 30);
  assert.ok(Q.inside.ok && Q.inside.spareMin > 0, 'the rover inside is out before the ring closes');
  assert.ok(Math.abs(Q.inside.outMin - lineIn / (rovers[0].speedKmh * 1000 / 60)) < 1e-9);
  assert.ok(Math.abs(Q.outside.waitMin - (Q.openMin - Q.outside.reachMin)) < 1e-9);
  // the warning time is the Python model's
  const m = /^T_LEAD_S\s*=\s*([\d.]+)/m.exec(readFileSync(join(ROOT, 'lunarsim/atc/encounter.py'), 'utf8'));
  assert.equal(+m[1] / 60, NOTICE_MIN);
});

test('times in words', () => {
  assert.equal(clock(42), '42 s'); assert.equal(clock(283), '4 min 43 s'); assert.equal(clock(180), '3 min'); assert.equal(clock(5040), '1 h 24 min'); assert.equal(minutes(60), '1 h'); assert.equal(minutes(10.2), '10 min');
});

const DIST = join(ROOT, 'site', 'dist', 'traffic', 'index.html');
test('the built page: three cards and the dark box from the encounter runs; the month pair is here, not on the Explorer', { skip: !existsSync(DIST) && 'site/dist is not built' }, () => {
  const html = readFileSync(DIST, 'utf8'), T = Object.values(JSON.parse(readFileSync(join(ROOT, 'results/E44_bounds.json'), 'utf8').replace(/\bNaN\b/g, 'null')).types);
  const sum = f => T.reduce((n, t) => n + f(t), 0), facts = /<ul class="facts">([\s\S]*?)<\/ul>/.exec(html)[1], vals = [...facts.matchAll(/<span class="v">([^<]*)<\/span>/g)].map(m => +m[1].replace(/[^\d.]/g, ''));
  const headOn = T.find(t => /^head-on on a single-lane segment/.test(t.title));
  assert.equal(headOn.violations, 0);
  assert.deepEqual(vals, [sum(t => t.n), headOn.n, sum(t => t.outcomes.deadlock)]);
  // nothing that went wrong leaves the page: both counts stand in the dark box
  const box = /<div class="didnt">([\s\S]*?)<\/div>/.exec(html)[1], inBox = [...box.matchAll(/<span class="v">([^<]*)<\/span>/g)].map(m => +m[1].replace(/[^\d.]/g, ''));
  assert.deepEqual(inBox, [sum(t => t.outcomes.deadlock), sum(t => t.violations)]);
  assert.equal((html.match(/Lunar ATC/g) || []).length - (/<title>[^<]*Lunar ATC/.test(html) ? 1 : 0) >= 1, true);
  assert.match(html, /id="atc-pair-go"/);
  assert.doesNotMatch(readFileSync(join(ROOT, 'site', 'dist', 'explore', 'index.html'), 'utf8'), /atc-pair/);
});
