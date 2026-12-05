// F-88, the Base Site Finder: the page's arithmetic (src/finder/core.js) against BACKEND's site atlas (data/site_atlas),
// and the built page's static numbers against the same data. No mock: the page is built on the real files only.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';
import { inflateSync } from 'node:zlib';
import { score, rank, grid, latLon, mapXY, onSphere, bits, states, monthSpan, runs, count, slopeBins, days, inHundred, dateAt, png16 } from '../src/finder/core.js';

const ROOT = join(import.meta.dirname, '..', '..'), ATLAS = join(ROOT, 'data', 'site_atlas'), DIST = join(import.meta.dirname, '..', 'dist');
const read = f => JSON.parse(readFileSync(join(ATLAS, f), 'utf8'));
const sites = read('sites.json'), layers = read('layers.json');

test('the score at the default weights gives the data\'s own scores and ranking', () => {
  const w = layers.default_weights, lim = String(layers.default_limit_deg);
  for (const p of sites.points) assert.ok(Math.abs(score(p, w, lim) - p.score[lim]) < 0.06, `${p.id}: ${score(p, w, lim)} against ${p.score[lim]}`);
  assert.deepEqual(rank(sites.points, w, lim).map(x => x.point.id), sites.ranking_default);
  assert.ok(rank(sites.points, w).every(x => x.point.ranked), 'our own base is not ranked');
  assert.equal(score(sites.points[0], [0, 0, 0]), 0);
  assert.equal(rank(sites.points, [0, 1, 0])[0].point.id, [...sites.points].filter(p => p.ranked).sort((a, b) => b.sun - a.sun)[0].id, 'all weight on sunlight ranks by sunlight');
});

test('map metres, pixels, latitude and longitude agree with the data', () => {
  const G = grid(layers);
  for (const p of [...sites.points, ...sites.landings]) {
    const [lat, lon] = latLon(p.xy_m), [x, y] = mapXY(p.lat, p.lon);
    assert.ok(Math.abs(lat - p.lat) < 1e-3 && Math.abs(lon - p.lon) < 1e-2, `${p.id}: ${lat}, ${lon}`);
    assert.ok(Math.hypot(x - p.xy_m[0], y - p.xy_m[1]) < 50, `${p.id}: ${x}, ${y}`);
    const [c, r] = G.toPixel(p.xy_m); assert.ok(c >= 0 && c < G.w && r >= 0 && r < G.h, `${p.id} is on the map`);
  }
  assert.deepEqual(G.toPixel(G.toMetres(10, 20)), [10.5, 20.5]);
  assert.deepEqual(onSphere([0, 0]).map(v => Math.round(v * 1e6) / 1e6 + 0), [0, 1, 0], 'the pole is the top of the dome');
  const e = onSphere(mapXY(-80, 90)); assert.ok(e[0] > 0.17 && Math.abs(e[2]) < 1e-9, 'longitude 90 east is to the right');
  const z = onSphere(mapXY(-80, 0)); assert.ok(z[2] < -0.17, 'longitude 0 is away from the viewer');
});

test('the hour series: bits, months and runs add up to the data\'s own counts', () => {
  for (const p of sites.points) {
    const w = read(p.when.file), st = states(w);
    assert.equal(st.length, w.hours);
    w.months.forEach((m, i) => {
      const [a, b] = monthSpan(w, i);
      assert.equal(b - a, m.hours);
      assert.equal(count(st, a, b, 3), m.both_h, `${p.id} month ${i + 1}: both up`);
      assert.equal(count(st, a, b, 3) + count(st, a, b, 2), m.sun_h, `${p.id} month ${i + 1}: Sun`);
      assert.equal(count(st, a, b, 3) + count(st, a, b, 1), m.earth_h, `${p.id} month ${i + 1}: Earth`);
      assert.equal(runs(st, a, b).reduce((n, r) => n + r.hours, 0), m.hours);
    });
    assert.equal(monthSpan(w, w.months.length - 1)[1], w.hours);
  }
  assert.deepEqual([...bits('gAE=', 16)], [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1]);
});

test('slope classes, words and dates', () => {
  for (const p of sites.points) assert.ok(Math.abs(slopeBins(p).reduce((n, b) => n + b.pct, 0) - 100) < 1e-6);
  assert.equal(days(458), '19 days'); assert.equal(days(138), '6 days'); assert.equal(days(60), '2½ days'); assert.equal(days(20), '20 hours');
  assert.equal(inHundred(0.8341), '83 times in 100'); assert.equal(inHundred(0), 'never'); assert.equal(inHundred(0.0069), 'less than 1 time in 100');
  assert.equal(dateAt('2026-11-14 00:00'), '14 Nov 2026'); assert.equal(dateAt('2026-11-14 00:00', 48), '16 Nov 2026');
});

test('the 16-bit height picture is read whole (its heights at the points match the data)', async () => {
  const G = grid(layers), h = await png16(readFileSync(join(ATLAS, 'height_u16.png')), async z => new Uint8Array(inflateSync(z)));
  assert.deepEqual([h.w, h.h], [G.w, G.h]);
  for (const p of sites.points) {
    const [c, r] = G.toPixel(p.xy_m).map(Math.floor), v = h.data[r * h.w + c];
    assert.ok(v > 0, `${p.id}: no height`);
    assert.ok(Math.abs(-8000 + 0.25 * v - p.height_m) < 400, `${p.id}: ${-8000 + 0.25 * v} m in the 800 m picture, ${p.height_m} m at the point`);
  }
});

test('the built page: staged data is the real data; the numbers written in the page are the data\'s', { skip: !existsSync(join(DIST, 'site-finder', 'index.html')) && 'site/dist is not built' }, () => {
  const html = readFileSync(join(DIST, 'site-finder', 'index.html'), 'utf8');
  for (const f of ['sites.json', 'layers.json', ...Object.keys(layers.files)]) assert.ok(readFileSync(join(DIST, 'site_atlas', f)).equals(readFileSync(join(ATLAS, f))), `${f} in the built site is not data/site_atlas/${f}`);
  const big = [...html.matchAll(/<li><span class="big">([^<]+)<\/span><span class="label">/g)].map(m => m[1]);
  assert.deepEqual(big, [String(sites.points.filter(p => p.ranked).length), String(sites.when.months), sites.robustness.points.scenarios.toLocaleString('en-US')]);
  assert.match(html, /NEURON Lunar Navigator<\/a> by Ahmet Duyar/, 'the credit to the idea\'s author');
  assert.doesNotMatch(html, /mock|sample data/i);
});
