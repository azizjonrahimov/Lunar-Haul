// The Sun's and Earth's directions for every hour of the twelve lunar months (F-97; BACKEND's B-137,
// data/site_atlas/ephemeris_12mo.json, README_ephemeris.md beside it). A port of decode, _vector_km, direction_at and
// radius_at in tools/site_atlas/ephemeris.py, in the same order of operations, so it equals the reference within 1e-5
// degrees (tests/ephemeris.test.mjs checks the 20 vectors and the four extra ones). With it a picked spot gets its own
// directions, no longer borrowed from the nearest named place, and with its skyline the whole year of hours.
// Pure arithmetic: no DOM; atob is a global in the browser and in Node.

const RAD = Math.PI / 180, DEG = 180 / Math.PI;
const BODIES = ['sun', 'earth'];

// unsigned 16-bit little-endian integers from base64
function u16(b64) {
  const s = atob(b64), n = s.length >> 1, out = new Float64Array(n);
  for (let i = 0; i < n; i++) out[i] = s.charCodeAt(2 * i) | (s.charCodeAt(2 * i + 1) << 8);
  return out;
}

// the file as float64: sun and earth unit vectors (3 per hour, normalised), their distances in km, the time axis
export function decodeEphemeris(d) {
  if (d.format !== 'lunarhaul-ephemeris' || d.version !== 1) throw new Error('ephemeris: not version 1 of lunarhaul-ephemeris');
  const arr = k => { const a = d.arrays[k], q = u16(a.data); for (let i = 0; i < q.length; i++) q[i] = a.offset + a.scale * q[i]; return q; };
  const E = { n: d.hours, months: d.months, monthH: d.synodic_month_h, startUtc: d.start_utc, R: d.radii_km, hObs: d.observer_height_m };
  for (const b of BODIES) {
    const x = arr(`${b}_x`), y = arr(`${b}_y`), z = arr(`${b}_z`), v = new Float64Array(3 * x.length);
    for (let i = 0; i < x.length; i++) { const r = Math.sqrt(x[i] * x[i] + y[i] * y[i] + z[i] * z[i]); v[3 * i] = x[i] / r; v[3 * i + 1] = y[i] / r; v[3 * i + 2] = z[i] / r; }
    E[b] = v; E[`${b}_km`] = arr(`${b}_km`);
    if (x.length !== E.n) throw new Error(`ephemeris: ${b} has ${x.length} hours, not ${E.n}`);
  }
  return E;
}

// east, north and up unit vectors in the Moon's frame at a point of the sphere
export function enu(lat, lon) {
  const la = lat * RAD, lo = lon * RAD;
  return [[-Math.sin(lo), Math.cos(lo), 0], [-Math.sin(la) * Math.cos(lo), -Math.sin(la) * Math.sin(lo), Math.cos(la)], [Math.cos(la) * Math.cos(lo), Math.cos(la) * Math.sin(lo), Math.sin(la)]];
}

// the vector from the point (height_m above the 1,737.4 km sphere) to the body's centre, km; a fraction of an hour
// reads the unit vector and the distance linearly between the two hours around it
function vectorKm(E, body, lat, lon, hour, height_m) {
  const n = E.n;
  if (!(hour >= 0 && hour <= n - 1)) throw new Error(`ephemeris: hour ${hour} is outside 0..${n - 1}`);
  const i = Math.min(Math.floor(hour), n - 2), f = hour - i, U = E[body], K = E[`${body}_km`];
  const u = [0, 1, 2].map(k => (1.0 - f) * U[3 * i + k] + f * U[3 * (i + 1) + k]), r = Math.sqrt(u[0] * u[0] + u[1] * u[1] + u[2] * u[2]);
  const dist = (1.0 - f) * K[i] + f * K[i + 1], up = enu(lat, lon)[2], h = E.R.moon + height_m / 1000.0;
  return [0, 1, 2].map(k => dist * (u[k] / r) - h * up[k]);
}
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

// (azimuth from north through east, elevation above the tangent plane), degrees, of the body's centre
export function directionAt(E, lat, lon, hour, body = 'sun', height_m = 0) {
  const v = vectorKm(E, body, lat, lon, hour, height_m), [east, north, up] = enu(lat, lon);
  const az = ((Math.atan2(dot(v, east), dot(v, north)) * DEG) % 360 + 360) % 360;
  return [az, Math.asin(dot(v, up) / Math.sqrt(dot(v, v))) * DEG];
}
// the angular radius of the body's disc seen from the point, degrees
export function radiusAt(E, lat, lon, hour, body = 'sun', height_m = 0) {
  const v = vectorKm(E, body, lat, lon, hour, height_m);
  return Math.asin(E.R[body] / Math.sqrt(dot(v, v))) * DEG;
}

// the lunar month of hour i, as when/<id>.json counts them: floor(i / synodic month)
export const monthOf = (E, i) => Math.floor(i / E.monthH);

// every hour of the year at one point: 2 when the Sun's centre is above the skyline, plus 1 when the Earth's is (E67's
// rule). up(az, el) says whether a direction clears the point's skyline; height_m as in directionAt (ground + 2.5 m).
export function yearStates(E, lat, lon, height_m, up) {
  const [east, north, U] = enu(lat, lon), h = E.R.moon + height_m / 1000.0, st = new Uint8Array(E.n);
  for (const [b, bit] of [['sun', 2], ['earth', 1]]) {
    const V = E[b], K = E[`${b}_km`];
    for (let i = 0; i < E.n; i++) {
      const d = K[i], v = [d * V[3 * i] - h * U[0], d * V[3 * i + 1] - h * U[1], d * V[3 * i + 2] - h * U[2]];
      const az = ((Math.atan2(dot(v, east), dot(v, north)) * DEG) % 360 + 360) % 360, el = Math.asin(dot(v, U) / Math.sqrt(dot(v, v))) * DEG;
      if (up(az, el)) st[i] |= bit;
    }
  }
  return st;
}

// the year in numbers: the share of hours with the Sun up and with Earth in view, the longest run without each, and
// per month the hours, Sun, Earth and both (the shape of when/<id>.json's months[])
export function yearSummary(E, st) {
  const longest = bit => { let best = 0, run = 0; for (let i = 0; i < st.length; i++) { run = st[i] & bit ? 0 : run + 1; if (run > best) best = run; } return best; };
  const months = Array.from({ length: E.months }, () => ({ hours: 0, sun_h: 0, earth_h: 0, both_h: 0 }));
  let sun = 0, earth = 0;
  for (let i = 0; i < st.length; i++) {
    const m = months[Math.min(monthOf(E, i), E.months - 1)], s = (st[i] & 2) > 0, e = (st[i] & 1) > 0;
    m.hours++; if (s) { m.sun_h++; sun++; } if (e) { m.earth_h++; earth++; } if (s && e) m.both_h++;
  }
  return { sun_pct: 100 * sun / st.length, earth_pct: 100 * earth / st.length, night_h: longest(2), no_earth_h: longest(1), months };
}

// F-97b: how far off the network's year can be, said on the card at Simple depth and guarded by tests/ephemeris.test.mjs:
// at the named places themselves, the network's year (its skyline from the coarse map) against the exact one (E67) in
// the Sun's share: the two sharp ridge tops miss by more than RIDGE_MISS points, the four other places stay within
// OTHERS_WITHIN. If the network or the data change and that stops being true, the test fails and the sentence must change.
export const RIDGE_MISS = 10, OTHERS_WITHIN = 5, RIDGES = ['connecting_ridge', 'nobile_rim_1'];
const WORD = { 2: 'two', 4: 'four', 5: 'five', 10: 'ten' };
export const YEAR_LIMIT = `On a sharp ridge top this guess can be far off. At the ${WORD[RIDGES.length]} we checked, it missed the Sun's share by more than ${WORD[RIDGE_MISS]} points. At ${WORD[6 - RIDGES.length]} other places it was within ${WORD[OTHERS_WITHIN]}.`;
