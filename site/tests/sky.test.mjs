// The real star sky (render leftovers, section 3): the files decode, the catalogue holds the bright stars where they
// are, and the stored Moon rotation turns Earth's J2000 direction from BASE to where the Earth track puts it.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { parseStars, parseRotation, rotationAt, rotate } from '../src/stage/sky-data.js';

const root = new URL('../../', import.meta.url);
const buf = rel => { const b = readFileSync(fileURLToPath(new URL(rel, root))); return b.buffer.slice(b.byteOffset, b.byteOffset + b.length); };
const stars = parseStars(buf('site/public/sky/stars-bsc5.bin'));
const rot = parseRotation(buf('site/public/sky/moon-rotation.bin'));
const vectors = JSON.parse(readFileSync(fileURLToPath(new URL('data/sky/test_vectors.json', root)), 'utf8'));

const unit = (raDeg, decDeg) => { const a = raDeg * Math.PI / 180, d = decDeg * Math.PI / 180; return [Math.cos(d) * Math.cos(a), Math.cos(d) * Math.sin(a), Math.sin(d)]; };
const sepDeg = (a, b) => Math.acos(Math.min(1, a[0] * b[0] + a[1] * b[1] + a[2] * b[2])) * 180 / Math.PI;

test('the catalogue: 9,096 BSC5 stars, magnitudes -1.46 to about 8', () => {
  assert.equal(stars.n, 9096);
  const mags = Array.from(stars.mag);
  assert.ok(Math.abs(Math.min(...mags) + 1.46) < 1e-6);   // Sirius (stored as float32)
  assert.ok(Math.max(...mags) < 8.5);
  assert.equal(mags.filter(m => m <= 6.5).length, 8404);   // the naked-eye sky; the rest are fainter catalogue members
});

test('Sirius, Canopus and Vega are where the catalogue puts them (J2000)', () => {
  const find = (want, mag) => { let best = 1e9, k = -1; for (let i = 0; i < stars.n; i++) { if (Math.abs(stars.mag[i] - mag) > 0.005) continue; const d = sepDeg(want, [stars.dir[3 * i], stars.dir[3 * i + 1], stars.dir[3 * i + 2]]); if (d < best) { best = d; k = i; } } return [best, k]; };
  for (const [name, ra, dec, mag] of [['Sirius', 101.2871, -16.7161, -1.46], ['Canopus', 95.9879, -52.6958, -0.72], ['Vega', 279.2346, 38.7836, 0.03]]) {
    const [d] = find(unit(ra, dec), mag);
    assert.ok(d < 0.01, `${name} is ${d} deg from its place`);
  }
});

test('Sirius is bluish white, Betelgeuse orange (colour from B-V)', () => {
  const near = (ra, dec) => { const w = unit(ra, dec); let k = 0, b = 9; for (let i = 0; i < stars.n; i++) { const d = sepDeg(w, [stars.dir[3 * i], stars.dir[3 * i + 1], stars.dir[3 * i + 2]]); if (d < b) { b = d; k = i; } } return [stars.rgb[3 * k], stars.rgb[3 * k + 1], stars.rgb[3 * k + 2]]; };
  const sirius = near(101.2871, -16.7161), betel = near(88.7929, 7.4071);
  assert.ok(sirius[2] >= sirius[0], 'Sirius: blue at least as strong as red');
  assert.ok(betel[0] > betel[2] * 1.5, 'Betelgeuse: red well above blue');
});

test('the stored rotation puts Earth where the Earth track has it (24 hours over 2028-2031)', () => {
  assert.equal(rot.stepH, 6);
  let worst = 0;
  for (const v of vectors.vectors) {
    const [x, y, z] = rotate(rotationAt(rot, v.hour), v.earth_j2000);
    const b = ((Math.atan2(x, -z) * 180 / Math.PI) + 360) % 360, el = Math.asin(Math.max(-1, Math.min(1, y / Math.hypot(x, y, z)))) * 180 / Math.PI;
    const db = ((b - v.track_bearing_deg + 540) % 360) - 180;
    worst = Math.max(worst, Math.abs(db), Math.abs(el - v.track_el_deg));
  }
  assert.ok(worst <= vectors.tol_deg, `worst ${worst} deg`);
});

test('the sky turns about the zenith once a sidereal month (27.32 d) at the south pole', () => {
  // a star near the celestial equator moves round; the zenith stays within a degree of the Moon's spin axis
  const q0 = rotationAt(rot, 1000), q1 = rotationAt(rot, 1000 + 27.3217 * 24);
  const s = unit(0, 0), a = rotate(q0, s), b = rotate(q1, s);
  assert.ok(sepDeg(a, b) < 0.6, 'after one sidereal month the star is back');
  const half = rotate(rotationAt(rot, 1000 + 27.3217 * 12), s);
  assert.ok(sepDeg(a, half) > 170, 'after half a month it is across the sky');
});
