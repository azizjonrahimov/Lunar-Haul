// F-90, the Base Site Finder for the whole Moon: the page's arithmetic (src/finder/core.js) against BACKEND's global atlas
// (data/site_atlas/global, E68), and the page's dark box against the checks in results/E68_global_atlas.json.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';
import { score, tiers, grid, gridEq, mapXYNorth, latLonNorth, onGlobe, fromGlobe } from '../src/finder/core.js';

const ROOT = join(import.meta.dirname, '..', '..'), G = join(ROOT, 'data', 'site_atlas', 'global'), DIST = join(import.meta.dirname, '..', 'dist');
const read = f => JSON.parse(readFileSync(f, 'utf8'));
const g = read(join(G, 'sites_global.json')), L = read(join(G, 'layers_global.json')), N = read(join(G, 'north', 'layers.json'));
const all = [...g.points, ...g.regions, ...g.landings];
const W4 = g.weights_order.map(k => g.default_weights[k]), W3 = W4.slice(0, 3), lim = String(g.default_limit_deg);

test('the score with three needs gives the data\'s own scores; the fourth need starts at 0', () => {
  assert.equal(all.length, g.top_default.length);
  assert.deepEqual(g.weights_order, ['flat', 'sun', 'earth', 'ice']); assert.equal(W4[3], 0, 'ice nearby starts at 0');
  for (const p of all) assert.ok(Math.abs(score(p, W3, lim) - p.score[lim]) < 0.06, `${p.id}: ${score(p, W3, lim)} against ${p.score[lim]}`);
  for (const p of all) assert.equal(score(p, [...W3, 0], lim), score(p, W3, lim), `${p.id}: ice at 0 changes nothing`);
  const q = { flat: { 8: 100 }, sun: 0, earth: 0, ice: 50 };
  assert.equal(score(q, [0, 0, 0, 1]), 50); assert.equal(score({ ...q, ice: undefined }, [0, 0, 0, 1]), 0, 'no ice value counts as 0');
});

test('ties: with three needs the near-side plains share first place, and no tied group is split', () => {
  const t = tiers(all, W3, lim), top = t[0];
  assert.equal(top.places.length, all.filter(p => Math.round(p.score[lim] * 10) === Math.round(Math.max(...all.map(x => x.score[lim])) * 10)).length);
  assert.equal(top.places.length, 44, '44 places tie at the top (the hand-over says so)');
  assert.ok(top.places.every(p => p.earth >= 99 && Math.abs(p.lat) < 65), 'all on the near side, away from the poles');
  assert.equal(t[1].rank, 1 + top.places.length, 'the next place counts the tie');
  for (const grp of g.robustness.tied_groups) {
    const tier = t.find(x => x.places.some(p => p.id === grp.ids[0]));
    for (const id of grp.ids) assert.ok(tier.places.some(p => p.id === id), `${id} is in the same tie as ${grp.ids[0]}`);
  }
});

test('with ice nearby as a fourth need, the south pole comes first', () => {
  const t = tiers(all, [...W3, 5], lim);
  assert.ok(t[0].places.every(p => p.lat < -80), t[0].places.map(p => p.name).join(', '));
  const leader = Object.entries(g.robustness.four_weights.rank_probability).sort((a, b) => b[1][0] - a[1][0])[0][0];
  assert.ok(all.find(p => p.id === leader).lat < -80, 'the four-need chart\'s leader is at the south pole too');
});

test('north cap and globe: projections go there and back, and every place lands on its map', () => {
  const NG = grid(N);
  for (const p of all.filter(p => p.lat >= 80)) {
    const xy = mapXYNorth(p.lat, p.lon), [lat, lon] = latLonNorth(xy), [c, r] = NG.toPixel(xy);
    assert.ok(Math.abs(lat - p.lat) < 1e-9 && Math.abs(((lon - p.lon + 540) % 360) - 180) < 1e-6, p.id);
    assert.ok(c >= 0 && c < NG.w && r >= 0 && r < NG.h, `${p.id} is on the north map`);
  }
  assert.ok(mapXYNorth(85, 0)[1] < 0, 'longitude 0 is at the bottom of the north picture');
  const E = gridEq(L);
  assert.deepEqual([E.w, E.h], L.grid.size);
  assert.deepEqual(E.toPixel(90, 0), [0, 0]); assert.deepEqual(E.toPixel(-90, 360), [0, E.h]);
  assert.deepEqual(E.toLatLon(0, 0), [90 - E.d / 2, E.d / 2]);
  for (const p of all) { const [lat, lon] = fromGlobe(onGlobe(p.lat, p.lon)); assert.ok(Math.abs(lat - p.lat) < 1e-9 && Math.abs(((lon - ((p.lon % 360) + 360) % 360) + 540) % 360 - 180) < 1e-6, p.id); }
  assert.deepEqual(onGlobe(0, 0).map(v => Math.round(v * 1e9) / 1e9 + 0), [0, 0, 1], 'longitude 0 faces the viewer');
});

test('the dark box names exactly the whole-Moon checks that failed, with their numbers', () => {
  const E = read(join(ROOT, 'results', 'E68_global_atlas.json')), html = readFileSync(join(import.meta.dirname, '..', 'site-finder', 'index.html'), 'utf8');
  const tpl = html.match(/<template id="sf-e68-failed">([\s\S]*?)<\/template>/)[1];
  const failed = Object.entries(E.checks).filter(([, c]) => c.passed === false).map(([k]) => k).sort();
  assert.deepEqual([...tpl.matchAll(/data-check="([^"]+)"/g)].map(m => m[1]).sort(), failed);
  const n = Object.keys(E.checks).length, ok = n - failed.length;
  assert.equal(E.checks_passed, `${ok} of ${n}`);
  const words = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven'];
  assert.match(tpl, new RegExp(`${n} checks`)); assert.match(tpl, new RegExp(words[ok], 'i')); assert.match(tpl, new RegExp(`${words[failed.length]} (things|did not)`, 'i'));
  const b = E.checks.boundary_65, means = Object.values(b.published_minus_smooth).map(v => Math.abs(v.mean));
  assert.match(tpl, new RegExp(`about ${Math.round(means.reduce((a, x) => a + x, 0) / means.length)} points too high`));
  assert.match(b.tolerance, /3\.0 points/); assert.match(tpl, /hoped for 3 at most/);
  const sk = E.checks.skyline_five.points.find(p => /nobile_rim_1/.test(p.id));
  assert.match(tpl, new RegExp(`gives the Sun ${Math.round(sk.map_240m.sun)}&nbsp;%`));
  const count = Object.entries(sk).find(([k]) => /skyline_count/.test(k))[1];
  assert.match(tpl, new RegExp(`gives ${Math.round(count.sun)}&nbsp;%`));
});

test('the built page stages the whole-Moon and north files as they are', { skip: !existsSync(join(DIST, 'site_atlas', 'global')) && 'site/dist is not built' }, () => {
  for (const f of ['sites_global.json', 'layers_global.json', ...Object.keys(L.files)]) assert.ok(readFileSync(join(DIST, 'site_atlas', 'global', f)).equals(readFileSync(join(G, f))), f);
  for (const f of ['layers.json', ...Object.keys(N.files)]) assert.ok(readFileSync(join(DIST, 'site_atlas', 'global', 'north', f)).equals(readFileSync(join(G, 'north', f))), `north/${f}`);
});
