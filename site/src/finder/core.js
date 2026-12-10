// Base Site Finder (F-88): the page's arithmetic, with no DOM in it, so the tests can run it in Node.
// Data: data/site_atlas (BACKEND's B-133), staged to public/site_atlas by scripts/prepare-data.mjs.

export const R_MOON = 1737400;   // m, the sphere the layers are projected on

// ---- the score: S = (w1 flat + w2 sun + w3 earth + w4 ice) / (w1 + w2 + w3 + w4), each mark in %, 0 to 100.
// F-90: the fourth need, "ice nearby", is off (0) by default; a place without an ice value counts it as 0 ----
export function score(point, weights, limit = '8') {
  const [a, b, c, d = 0] = weights, sum = a + b + c + d;
  if (!(sum > 0)) return 0;
  return (a * point.flat[limit] + b * point.sun + c * point.earth + d * (point.ice || 0)) / sum;
}
// ranked points, best first; ties keep the data's order
export function rank(points, weights, limit = '8') {
  return points.filter(p => p.ranked).map((p, i) => ({ p, i, s: score(p, weights, limit) })).sort((x, y) => y.s - x.s || x.i - y.i).map(x => ({ point: x.p, score: x.s }));
}

// F-90: places whose scores agree to a tenth of a point share one rank (a tie); the order inside a tie carries no
// information (sites_global.json, robustness.tied_groups). [{ rank, score, places }], best first; rank counts places
export function tiers(places, weights, limit = '8') {
  const out = [];
  for (const x of places.map((p, i) => ({ p, i, s: score(p, weights, limit) })).sort((u, v) => v.s - u.s || u.i - v.i)) {
    const k = Math.round(x.s * 10), last = out[out.length - 1];
    if (last && last.k === k) last.places.push(x.p);
    else out.push({ k, rank: last ? last.rank + last.places.length : 1, score: x.s, places: [x.p] });
  }
  return out;
}

// ---- the map grid: pixel <-> map metres <-> latitude and east longitude (layers.json "grid") ----
export function grid(layers) {
  const [w, h] = layers.grid.size, px = layers.grid.pixel_m, [x0, , , y1] = layers.grid.extent_m;
  return {
    w, h, px,
    toPixel: ([x, y]) => [(x - x0) / px, (y1 - y) / px],          // fractional column and row; pixel centres at +0.5
    toMetres: (col, row) => [x0 + (col + 0.5) * px, y1 - (row + 0.5) * px],
  };
}
// south polar stereographic, true at the pole: x = 2R tan((90 + lat)/2) sin(lon), y = 2R tan((90 + lat)/2) cos(lon)
export function latLon([x, y]) {
  const r = Math.hypot(x, y), lat = 2 * Math.atan(r / (2 * R_MOON)) * 180 / Math.PI - 90;
  return [lat, r ? (Math.atan2(x, y) * 180 / Math.PI + 360) % 360 : 0];
}
export function mapXY(lat, lon) {
  const r = 2 * R_MOON * Math.tan((90 + lat) * Math.PI / 360), l = lon * Math.PI / 180;
  return [r * Math.sin(l), r * Math.cos(l)];
}
// north polar stereographic (global/north/layers.json): x = 2R tan((90 - lat)/2) sin(lon), y = -2R tan((90 - lat)/2) cos(lon);
// longitude 0, the near side, is at the bottom of the picture
export function mapXYNorth(lat, lon) {
  const r = 2 * R_MOON * Math.tan((90 - lat) * Math.PI / 360), l = lon * Math.PI / 180;
  return [r * Math.sin(l), -r * Math.cos(l)];
}
export function latLonNorth([x, y]) {
  const r = Math.hypot(x, y), lat = 90 - 2 * Math.atan(r / (2 * R_MOON)) * 180 / Math.PI;
  return [lat, r ? (Math.atan2(x, -y) * 180 / Math.PI + 360) % 360 : 0];
}
// the whole Moon (global/layers_global.json): equirectangular, the left edge at longitude 0, the top at the north pole
export function gridEq(layers) {
  const [w, h] = layers.grid.size, d = layers.grid.pixel_deg;
  return {
    w, h, d,
    toPixel: (lat, lon) => [((lon % 360) + 360) % 360 / d, (90 - lat) / d],   // fractional column and row
    toLatLon: (col, row) => [90 - (row + 0.5) * d, (col + 0.5) * d],
  };
}
// a point on the globe, in Moon radii: longitude 0 (the middle of the near side) towards +z, east towards +x, north +y
export function onGlobe(lat, lon, r = 1) {
  const a = lat * Math.PI / 180, b = lon * Math.PI / 180;
  return [r * Math.cos(a) * Math.sin(b), r * Math.sin(a), r * Math.cos(a) * Math.cos(b)];
}
export function fromGlobe([x, y, z]) {
  const r = Math.hypot(x, y, z);
  return [Math.asin(y / r) * 180 / Math.PI, (Math.atan2(x, z) * 180 / Math.PI + 360) % 360];
}

// a point of the map on the sphere, in units of the Moon's radius, turned so the south pole is the top of a dome:
// the pole at (0, 1, 0), map x to +x, map y (longitude 0, the Earth-facing side) to -z. A camera above the pole that
// looks down with -z up sees the map as it is drawn. This is the real cap turned half round, not a mirror image.
// up: height above the sphere in m, already times the exaggeration.
export function onSphere([x, y], up = 0) {
  const r = Math.hypot(x, y), c = 2 * Math.atan(r / (2 * R_MOON)), k = 1 + up / R_MOON;   // c: angle from the pole
  const s = Math.sin(c) * k, ux = r ? x / r : 0, uy = r ? y / r : 0;
  return [s * ux, Math.cos(c) * k, -s * uy];
}
// back: a point of the dome (any height) to map metres, along the ray from the Moon's centre
export function fromSphere([px, py, pz]) {
  const h = Math.hypot(px, pz), r = 2 * R_MOON * Math.tan(Math.atan2(h, py) / 2);
  return h ? [r * px / h, -r * pz / h] : [0, 0];
}

// ---- hour by hour: bits (base64, packed, most significant bit first, 1 = up) ----
export function bits(b64, n) {
  const bin = typeof atob === 'function' ? atob(b64) : Buffer.from(b64, 'base64').toString('binary');
  const out = new Uint8Array(n);
  for (let i = 0; i < n; i++) out[i] = (bin.charCodeAt(i >> 3) >> (7 - (i & 7))) & 1;
  return out;
}
// state of an hour: 3 = Sun and Earth up, 2 = Sun only, 1 = Earth only, 0 = neither
export const STATES = ['none', 'earth', 'sun', 'both'];
export function states(when) {
  const sun = bits(when.bits.sun, when.hours), earth = bits(when.bits.earth, when.hours), out = new Uint8Array(when.hours);
  for (let i = 0; i < when.hours; i++) out[i] = sun[i] * 2 + earth[i];
  return out;
}
// the hours of lunar month m (0-based): [start, end) as the data's months[] counts them
export function monthSpan(when, m) {
  let a = 0;
  for (let i = 0; i < m; i++) a += when.months[i].hours;
  return [a, a + when.months[m].hours];
}
// runs of equal state inside [a, b): [{ state, hours }]
export function runs(st, a, b) {
  const out = [];
  for (let i = a; i < b; i++) { const last = out[out.length - 1]; if (last && last.state === st[i]) last.hours++; else out.push({ state: st[i], hours: 1 }); }
  return out;
}
// F-98: hours from hour `from` until the Sun (bit 2) or the Earth (bit 1) is next up: 0 when it is up then, null when it
// is not up again before the hours end
export function nextUp(st, from, bit) { for (let i = from; i < st.length; i++) if (st[i] & bit) return i - from; return null; }
// a "next up" in plain words, for the When step's months
export const nextText = (h, body) => (h === null ? `${body} not up again in these months` : h === 0 ? `${body} up at the start` : `${body} up after ${days(h)}`);
export const count = (st, a, b, state) => { let n = 0; for (let i = a; i < b; i++) if (st[i] === state) n++; return n; };

// ---- slope classes around a point, from flat{"5","8","10","15"} (% of the ground within 1 km below each limit) ----
export function slopeBins(point) {
  const f = point.flat, v = [f['5'], f['8'] - f['5'], f['10'] - f['8'], f['15'] - f['10'], 100 - f['15']];
  return ['under 5°', '5° to 8°', '8° to 10°', '10° to 15°', 'over 15°'].map((label, i) => ({ label, pct: Math.max(0, v[i]), ok: i < 2 }));
}

// ---- words ----
export const days = h => { const d = h / 24; return d >= 10 ? `${Math.round(d)} days` : d >= 1.5 ? `${Math.round(d * 2) / 2} days`.replace('.5', '½').replace(/^0½/, '½') : Math.round(h) === 1 ? '1 hour' : `${Math.round(h)} hours`; };
export const pct = v => `${Math.round(v)}%`;
export const inHundred = p => { const v = p * 100; return v === 0 ? 'never' : v < 1 ? 'less than 1 time in 100' : `${Math.round(v)} times in 100`; };
const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
// "14 Nov 2026" for start_utc ("2026-11-14 00:00") plus a number of hours
export function dateAt(startUtc, hours = 0) {
  const d = new Date(Date.parse(startUtc.replace(' ', 'T') + ':00Z') + hours * 3600e3);
  return `${d.getUTCDate()} ${MONTHS[d.getUTCMonth()]} ${d.getUTCFullYear()}`;
}

// ---- a 16-bit grey PNG (height_u16.png) to a Uint16Array: the canvas keeps only 8 bits, so it is read here.
// Non-interlaced, bit depth 16, colour type 0 only. inflate: bytes -> Promise<Uint8Array> (zlib stream). ----
export async function png16(buf, inflate) {
  const b = new Uint8Array(buf), dv = new DataView(b.buffer, b.byteOffset, b.byteLength);
  if (dv.getUint32(0) !== 0x89504e47) throw new Error('not a PNG');
  let w = 0, h = 0, at = 8; const idat = [];
  while (at < b.length) {
    const len = dv.getUint32(at), type = String.fromCharCode(b[at + 4], b[at + 5], b[at + 6], b[at + 7]);
    if (type === 'IHDR') {
      w = dv.getUint32(at + 8); h = dv.getUint32(at + 12);
      if (b[at + 16] !== 16 || b[at + 17] !== 0 || b[at + 20] !== 0) throw new Error('height PNG: expected 16-bit grey, not interlaced');
    } else if (type === 'IDAT') idat.push(b.subarray(at + 8, at + 8 + len));
    else if (type === 'IEND') break;
    at += 12 + len;
  }
  const z = new Uint8Array(idat.reduce((n, c) => n + c.length, 0)); let o = 0;
  for (const c of idat) { z.set(c, o); o += c.length; }
  const raw = await inflate(z), stride = w * 2, out = new Uint16Array(w * h), cur = new Uint8Array(stride), prev = new Uint8Array(stride);
  for (let y = 0, p = 0; y < h; y++) {
    const f = raw[p++];
    for (let x = 0; x < stride; x++) {
      const a = x >= 2 ? cur[x - 2] : 0, up = prev[x], c = x >= 2 ? prev[x - 2] : 0, v = raw[p++];
      let pred = 0;
      if (f === 1) pred = a; else if (f === 2) pred = up; else if (f === 3) pred = (a + up) >> 1;
      else if (f === 4) { const q = a + up - c, pa = Math.abs(q - a), pb = Math.abs(q - up), pc = Math.abs(q - c); pred = pa <= pb && pa <= pc ? a : pb <= pc ? up : c; }
      cur[x] = (v + pred) & 255;
    }
    for (let x = 0; x < w; x++) out[y * w + x] = (cur[2 * x] << 8) | cur[2 * x + 1];
    prev.set(cur);
  }
  return { w, h, data: out };
}

// ---- colours of the map layers: [r, g, b] for a value 0..100 ----
const mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const ramp = stops => v => { const t = Math.min(1, Math.max(0, v / 100)) * (stops.length - 1), i = Math.min(stops.length - 2, Math.floor(t)); return mix(stops[i], stops[i + 1], t - i); };
export const RAMPS = {
  flat: ramp([[232, 112, 36], [240, 178, 96], [200, 208, 150], [86, 176, 104], [30, 140, 72]]),      // too steep: orange; flat: green
  sun: ramp([[22, 22, 34], [96, 62, 44], [200, 128, 48], [250, 204, 96], [255, 244, 200]]),            // dark to sunlit
  earth: ramp([[24, 24, 36], [44, 62, 104], [58, 110, 176], [110, 168, 226], [208, 232, 255]]),        // no view to a clear view
  ice: ramp([[24, 24, 36], [30, 66, 84], [40, 124, 144], [116, 196, 206], [222, 248, 252]]),           // far from lasting shadow to near it
  score: ramp([[40, 28, 60], [120, 44, 96], [206, 84, 60], [246, 164, 64], [252, 236, 150]]),          // low to high
};
