// F-97, a full year of hours at a picked spot in the Site Finder: the page's port (src/finder/ephemeris.js) of BACKEND's
// direction_at (B-137, data/site_atlas/ephemeris_12mo.json) against its 20 test vectors and the four extra ones, to
// 1e-5 degrees; then, at the six named places with their own published skylines, the whole year of up/down hours
// against E67's when/<id>.json (the months, the shares and the hours, which may differ only where a body grazes the skyline).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { decodeEphemeris, directionAt, radiusAt, yearStates, yearSummary, monthOf, YEAR_LIMIT, RIDGE_MISS, OTHERS_WITHIN, RIDGES } from '../src/finder/ephemeris.js';
import { gunzipSync } from 'node:zlib';
import * as net from '../src/finder/skyline.js';
import { states } from '../src/finder/core.js';

const A = join(import.meta.dirname, '..', '..', 'data', 'site_atlas'), read = f => JSON.parse(readFileSync(join(A, f), 'utf8'));
const E = decodeEphemeris(read('ephemeris_12mo.json')), T = read('ephemeris_12mo_test_vectors.json'), TOL = T.port_tolerance_deg;
const azDiff = (a, b) => Math.abs(((a - b + 540) % 360) - 180);

test('the port equals direction_at and radius_at within 1e-5 degrees on all 20 vectors and the four extra ones', () => {
  assert.equal(T.vectors.length, 20); assert.equal(T.extra_not_printed_by_e67.length, 4);
  let worst = 0;
  for (const [i, v] of [...T.vectors, ...T.extra_not_printed_by_e67].entries()) {
    const [az, el] = directionAt(E, v.lat, v.lon, v.hour, v.body, v.height_m), r = radiusAt(E, v.lat, v.lon, v.hour, v.body, v.height_m);
    const d = Math.max(azDiff(az, v.azimuth_deg), Math.abs(el - v.elevation_deg), Math.abs(r - v.radius_deg));
    worst = Math.max(worst, d);
    assert.ok(d <= TOL, `vector ${i} (${v.place || `${v.lat}, ${v.lon}`}, hour ${v.hour}, ${v.body}): ${az}, ${el}, ${r} against ${v.azimuth_deg}, ${v.elevation_deg}, ${v.radius_deg}`);
  }
  console.log(`  worst difference ${worst.toExponential(1)} deg`);
  assert.throws(() => directionAt(E, -89, 0, E.n, 'sun'), /outside/);
});

test('the twelve months and the year at the six named places match E67, hour by hour, through their own skylines', () => {
  const places = T.places.by_id, ids = Object.keys(places);
  assert.equal(ids.length, 6);
  let diff = 0, total = 0, graze = 0;
  for (const id of ids) {
    const w = read(join('when', `${id}.json`)), p = places[id], S = w.skyline_deg, n = S.length, step = 360 / n;
    assert.equal(w.hours, E.n); assert.equal(w.months.length, E.months);
    // E67's rule: up when the centre is above the skyline, read linearly between its bearings (by azimuth)
    const sky = az => { const g = az / step, b0 = Math.floor(g) % n, t = g - Math.floor(g); return S[b0] * (1 - t) + S[(b0 + 1) % n] * t; };
    const t0 = performance.now(), st = yearStates(E, p.lat, p.lon, p.height_m, (az, el) => el > sky(az)), ms = performance.now() - t0, ref = states(w);
    for (let i = 0; i < E.n; i++) if (st[i] !== ref[i]) {
      diff++;
      for (const [b, bit] of [['sun', 2], ['earth', 1]]) if ((st[i] & bit) !== (ref[i] & bit)) { const [az, el] = directionAt(E, p.lat, p.lon, i, b, p.height_m); graze = Math.max(graze, Math.abs(el - sky(az))); }
    }
    total += E.n;
    const Y = yearSummary(E, st);
    Y.months.forEach((m, k) => assert.equal(m.hours, w.months[k].hours, `${id}: month ${k + 1} has ${m.hours} hours, E67 ${w.months[k].hours}`));
    assert.ok(Math.abs(Y.sun_pct - w.share_pct['sun_centre_2.5m']) < 0.1 && Math.abs(Y.earth_pct - w.share_pct['earth_centre_2.5m']) < 0.1, `${id}: ${Y.sun_pct}, ${Y.earth_pct}`);
    assert.ok(Math.abs(Y.night_h - w.longest.night.hours) <= 2 && Math.abs(Y.no_earth_h - w.longest.earth_blackout.hours) <= 2, `${id}: longest night ${Y.night_h} h (E67 ${w.longest.night.hours}), without Earth ${Y.no_earth_h} h (E67 ${w.longest.earth_blackout.hours})`);
    console.log(`  ${id}: the year in ${ms.toFixed(1)} ms; Sun ${Y.sun_pct.toFixed(2)} %, Earth ${Y.earth_pct.toFixed(2)} %`);
  }
  console.log(`  ${diff} of ${total} place-hours differ from E67, every one within ${graze.toFixed(3)} deg of the skyline`);
  assert.ok(diff / total < 5e-4, `${diff} of ${total} hours differ`);
  assert.ok(graze <= 0.02, `a differing hour has its body ${graze} deg from the skyline`);
});

test('the month of an hour is floor(hour / synodic month), as the when files count them', () => {
  assert.equal(monthOf(E, 0), 0); assert.equal(monthOf(E, Math.ceil(E.monthH)), 1); assert.equal(monthOf(E, E.n - 1), E.months - 1);
});

// F-97b: the card's sentence on how far off the guess can be. The network's year at each named place itself (the
// skyline the page would draw there from the coarse map, the directions from the ephemeris, E67's rule) against the
// exact year (E67, sites.json): the two ridge tops beyond RIDGE_MISS points of Sun share, the four others within OTHERS_WITHIN.
test('the year card’s sentence on how far off the guess can be is true at the six named places', () => {
  const raw = readFileSync(join(A, 'skyline', 'coarse_terrain_800m.bin')), Z = net.decodeCoarse(raw[0] === 0x1f && raw[1] === 0x8b ? gunzipSync(raw) : raw), W = read(join('skyline', 'skyline_net_weights.json'));
  const pts = read('sites.json').points.filter(p => p.when);
  assert.equal(pts.length, 6); for (const id of RIDGES) assert.ok(pts.some(p => p.id === id), id);
  for (const p of pts) {
    const [x, y] = net.xyOf(p.lat, p.lon), sky = net.skyline(Z, W, x, y), g = net.sample(Z, net.N, net.PX, x, y);
    const Y = yearSummary(E, yearStates(E, p.lat, p.lon, g + E.hObs, (az, el) => net.above(sky.at25, p.lon, az, el))), miss = Math.abs(Y.sun_pct - p.when.sun_pct);
    console.log(`  ${p.id}: the network's Sun share ${Y.sun_pct.toFixed(1)} %, exact ${p.when.sun_pct} %, off by ${miss.toFixed(1)} points`);
    if (RIDGES.includes(p.id)) assert.ok(miss > RIDGE_MISS, `${p.id}: off by ${miss.toFixed(1)} points, not more than ${RIDGE_MISS}: rewrite YEAR_LIMIT`);
    else assert.ok(miss <= OTHERS_WITHIN, `${p.id}: off by ${miss.toFixed(1)} points, more than ${OTHERS_WITHIN}: rewrite YEAR_LIMIT`);
  }
  assert.equal(YEAR_LIMIT, "On a sharp ridge top this guess can be far off. At the two we checked, it missed the Sun's share by more than ten points. At four other places it was within five.");
});
