// F-94, the skyline network in the Site Finder: the page's port (src/finder/skyline.js) against BACKEND's test vectors
// (data/site_atlas/skyline/skyline_test_vectors.json, E69): the 18 inputs to 1e-9 and the skyline to 1e-4 degrees on
// all 20 vectors and on the full 360-bearing skyline; the map projection; and the way the page moves the Sun's and
// Earth's directions from a named place to a picked one, against the named places' own hourly series.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { join } from 'node:path';
import { decodeCoarse, features, forward, skyline, xyOf, latLonOf, moveDirection, above, R_MOON } from '../src/finder/skyline.js';

const ROOT = join(import.meta.dirname, '..', '..'), K = join(ROOT, 'data', 'site_atlas', 'skyline');
const read = f => JSON.parse(readFileSync(f, 'utf8'));
const T = read(join(K, 'skyline_test_vectors.json')), W = read(join(K, 'skyline_net_weights.json'));
const raw = readFileSync(join(K, 'coarse_terrain_800m.bin')), Z = decodeCoarse(raw[0] === 0x1f && raw[1] === 0x8b ? gunzipSync(raw) : raw);

test('the coarse terrain decodes to 760 x 760 heights in metres', () => {
  assert.equal(Z.length, 760 * 760);
  let lo = Infinity, hi = -Infinity; for (const v of Z) { if (v < lo) lo = v; if (v > hi) hi = v; }
  assert.ok(lo > -8000 && hi < 8000 && hi - lo > 2000, `heights from ${lo} to ${hi} m`);
});

test('the 18 inputs equal the reference to 1e-9 and the skyline to 1e-4 degrees, on all 20 vectors', () => {
  assert.equal(T.vectors.length, 20);
  let worstF = 0, worstS = 0;
  for (const [i, v] of T.vectors.entries()) {
    const f = features(Z, v.x_m, v.y_m, v.grid_bearing_deg);
    assert.equal(f.length, 18);
    f.forEach((a, k) => { const d = Math.abs(a - v.features[k]); worstF = Math.max(worstF, d); assert.ok(d <= 1e-9, `vector ${i}, input ${k} (${T.feature_names[k]}): ${a} against ${v.features[k]}`); });
    const [s2, s25] = forward(W, f);
    worstS = Math.max(worstS, Math.abs(s2 - v.expected_skyline_deg['2m']), Math.abs(s25 - v.expected_skyline_deg['2.5m']));
    assert.ok(Math.abs(s2 - v.expected_skyline_deg['2m']) <= 1e-4 && Math.abs(s25 - v.expected_skyline_deg['2.5m']) <= 1e-4, `vector ${i}: ${s2}, ${s25}`);
  }
  console.log(`  worst input difference ${worstF.toExponential(1)}, worst skyline difference ${worstS.toExponential(1)} deg`);
});

test('the full skyline of one point, 360 bearings, at 2 m and 2.5 m', () => {
  const p = T.full_skyline, t0 = performance.now(), s = skyline(Z, W, p.x_m, p.y_m), ms = performance.now() - t0;
  let worst = 0;
  for (let b = 0; b < 360; b++) worst = Math.max(worst, Math.abs(s.at25[b] - p['network_deg_2.5m'][b]), Math.abs(s.at2[b] - p['network_deg_2m'][b]));
  assert.ok(worst <= 1e-4, `worst ${worst} deg`);
  console.log(`  one skyline in node: ${ms.toFixed(1)} ms, worst difference ${worst.toExponential(1)} deg`);
});

test('the map projection: the vectors\' latitude and longitude give their map metres, and back', () => {
  for (const v of T.vectors) {
    const [x, y] = xyOf(v.lat, v.lon);
    assert.ok(Math.abs(x - v.x_m) < 1e-6 && Math.abs(y - v.y_m) < 1e-6);
    const [la, lo] = latLonOf(x, y);
    assert.ok(Math.abs(la - v.lat) < 1e-9 && Math.abs(((lo - v.lon + 540) % 360) - 180) < 1e-9);
  }
  assert.equal(R_MOON, 1737400);
});

test('the vectors\' azimuth and grid bearing follow the page\'s rule: grid bearing = azimuth + longitude', () => {
  for (const v of T.vectors) assert.ok(Math.abs((((v.azimuth_from_north_deg + v.lon) % 360) + 360) % 360 - v.grid_bearing_deg) < 1e-5);
  const sky = new Float64Array(360).fill(1); sky[10] = 3; sky[11] = 5;
  assert.equal(above(sky, 0, 10.5, 3.9), false); assert.equal(above(sky, 0, 10.5, 4.1), true);   // linear between bearings
  assert.equal(above(sky, 350, 20.5, 4.1), true);   // the longitude turns azimuth into grid bearing
});

test('a direction moved from one named place to another matches that place\'s own Sun and Earth series', () => {
  const sites = read(join(ROOT, 'data', 'site_atlas', 'sites.json')).points, at = id => sites.find(p => p.id === id);
  const when = id => read(join(ROOT, 'data', 'site_atlas', 'when', `${id}.json`)).window;
  // nearby pairs (tens of km, as a click from the nearest named place) and far pairs (about 120 and 190 km, the most a
  // spot of the trained area lies from a named place). The series round
  // elevations to 0.01 and azimuths to 0.1 degrees, so two of them can differ by that much from rounding alone.
  for (const [a, b, tolEl] of [['lunarhaul_base', 'connecting_ridge', 0.015], ['nobile_rim_1', 'mons_mouton', 0.03], ['haworth', 'nobile_rim_1', 0.05], ['haworth', 'nobile_rim_2', 0.05]]) {
    const A = at(a), B = at(b), wa = when(a), wb = when(b);
    let el0 = 0, az0 = 0;
    for (const body of ['sun', 'earth']) for (let i = 0; i < wa[`${body}_el`].length; i += 7) {
      const [az, el] = moveDirection(A.lat, A.lon, wa[`${body}_az`][i], wa[`${body}_el`][i], B.lat, B.lon);
      el0 = Math.max(el0, Math.abs(el - wb[`${body}_el`][i]));
      az0 = Math.max(az0, Math.abs(((az - wb[`${body}_az`][i] + 540) % 360) - 180));
    }
    assert.ok(el0 <= tolEl, `${a} -> ${b}: elevation off by up to ${el0.toFixed(3)} deg`);
    assert.ok(az0 <= 0.12 + tolEl, `${a} -> ${b}: azimuth off by up to ${az0.toFixed(3)} deg`);
    console.log(`  ${a} -> ${b}: elevation within ${el0.toFixed(3)} deg, azimuth within ${az0.toFixed(3)} deg`);
  }
});
