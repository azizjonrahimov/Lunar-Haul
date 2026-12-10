// The skyline network (F-94; BACKEND's E69, data/site_atlas/skyline/README.md): the skyline at any point of the south-
// polar cap, predicted from the 800 m coarse terrain by a small network. A port of ref_sample, ref_features and
// ref_forward in tools/site_atlas/skyline_nn.py, line for line and in the same order of operations, so the features
// equal the reference to 1e-9 and the skyline to 1e-4 degrees (tests/skyline.test.mjs checks the 20 vectors and the
// 360-bearing one). Pure arithmetic: no DOM, no runtime; the page loads the terrain and the weights on its first click.

export const R_MOON = 1737400, HALF = 304000, PX = 800, N = 760, REACH = 150000, HEIGHT = 2.5;
const N_BANDS = 10, FILL_DEG = -10, CLIP = [-45, 60];
const RAD = Math.PI / 180, DEG = 180 / Math.PI;   // as CPython's math.radians and math.degrees

// coarse_terrain_800m.bin, already gunzipped: int16 little-endian, row 0 north, each row as differences along it
export function decodeCoarse(bytes, n = N) {
  const v = new Int16Array(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + n * n * 2));
  for (let j = 0; j < n; j++) for (let i = 1; i < n; i++) v[j * n + i] = (v[j * n + i] + v[j * n + i - 1]) << 16 >> 16;
  return v;
}

// bilinear height between cell centres; null outside them
export function sample(z, n, px, x, y, half = HALF) {
  const u = (x + half) / px - 0.5, v = (half - y) / px - 0.5;
  if (!(u >= 0 && u <= n - 1 && v >= 0 && v <= n - 1)) return null;
  const i0 = Math.min(Math.max(Math.floor(u), 0), n - 2), j0 = Math.min(Math.max(Math.floor(v), 0), n - 2);
  const fu = u - i0, fv = v - j0, k = j0 * n + i0;
  return (z[k] * (1.0 - fu) + z[k + 1] * fu) * (1.0 - fv) + (z[k + n] * (1.0 - fu) + z[k + n + 1] * fu) * fv;
}

// the 18 inputs of one point (map x, y in metres) and one grid bearing (degrees; 0 = +y, 90 = +x)
export function features(z, x, y, bearingDeg, { n = N, px = PX, h = HEIGHT, R = R_MOON, reach = REACH } = {}) {
  const z0 = sample(z, n, px, x, y);
  if (z0 === null) throw new Error('the point is outside the coarse grid');
  const b = bearingDeg * RAD, sb = Math.sin(b), cb = Math.cos(b);
  const R4 = 4.0 * R * R, ko = 4.0 * R4 / (R4 + x * x + y * y), ro = R + z0 + h;
  let best = -Infinity, dist = 0.0;
  const bands = new Array(N_BANDS).fill(-Infinity), K = Math.floor(reach / (0.5 * px) + 1e-9);
  for (let k = 1; k <= K; k++) {
    const d = 0.5 * px * k, xs = x + d * sb, ys = y + d * cb, zt = sample(z, n, px, xs, ys);
    if (zt === null) continue;
    const c2 = d * d * ko / (R4 + xs * xs + ys * ys), rt = R + zt, dr = rt - ro;
    const s = (dr - 0.5 * rt * c2) / Math.sqrt(dr * dr + rt * ro * c2);
    const band = k <= 4 ? k - 1 : Math.min(4 + Math.ceil(Math.log2(k / 8.0) - 1e-12), N_BANDS - 1);
    if (s > bands[band]) bands[band] = s;
    if (s > best) { best = s; dist = d; }
  }
  const deg = s => Math.asin(Math.min(1.0, Math.max(-1.0, s))) * DEG, clip = a => Math.min(CLIP[1], Math.max(CLIP[0], a));
  const f = [clip(deg(best)), ...bands.map(s => (s > -Infinity ? clip(deg(s)) : FILL_DEG))];
  f.push(Math.log2(dist / px));
  const ring = [];
  for (let k = 0; k < 8; k++) { const a = b + k * (Math.PI / 4.0), zr = sample(z, n, px, x + px * Math.sin(a), y + px * Math.cos(a)); ring.push(zr === null ? z0 : zr); }
  let sum = 0; for (const r of ring) sum += r;
  const mean9 = (sum + z0) / 9.0;
  let sq = 0; for (const r of ring) sq += (r - mean9) ** 2;
  const var9 = (sq + (z0 - mean9) ** 2) / 9.0;
  f.push(Math.log10(1.0 + Math.sqrt(var9)));
  f.push(Math.atan((sum / 8.0 - z0) / px) * DEG);
  f.push(Math.atan((ring[0] - ring[4]) / (2.0 * px)) * DEG);
  f.push(Math.atan(Math.abs(ring[2] - ring[6]) / (2.0 * px)) * DEG);
  const xm = x + dist * sb, ym = y + dist * cb, zm = sample(z, n, px, xm, ym);
  const at = (dx, dy) => { const zz = sample(z, n, px, xm + dx, ym + dy); return zz === null ? zm : zz; };
  f.push(Math.atan((zm - 0.5 * (at(-px * sb, -px * cb) + at(px * sb, px * cb))) / dist) * DEG);
  f.push(Math.atan((zm - 0.5 * (at(px * cb, -px * sb) + at(-px * cb, px * sb))) / dist) * DEG);
  return f;
}

// the network from its JSON weights: the skyline in degrees at 2 m and at 2.5 m for one row of inputs
export function forward(w, f) {
  let x = f.map((v, i) => (v - w.mean[i]) / w.std[i]);
  for (const layer of w.layers) {
    const y = layer.weight.map((row, o) => { let s = 0; for (let i = 0; i < row.length; i++) s += row[i] * x[i]; return s + layer.bias[o]; });
    x = layer.activation === 'tanh' ? y.map(Math.tanh) : y;
  }
  return x.map(v => f[0] + v);
}

// map metres of a point (south polar stereographic on the 1,737,400 m sphere, true at the pole), and back
export function xyOf(lat, lon, R = R_MOON) { const r = 2 * R * Math.tan((90 + lat) / 2 * RAD); return [r * Math.sin(lon * RAD), r * Math.cos(lon * RAD)]; }
export function latLonOf(x, y, R = R_MOON) { return [2 * Math.atan(Math.hypot(x, y) / (2 * R)) * DEG - 90, ((Math.atan2(x, y) * DEG) % 360 + 360) % 360]; }

// the whole skyline of one point: 360 grid bearings; at2 and at25 in degrees (2 m and 2.5 m above the ground)
export function skyline(z, w, x, y) {
  const at2 = new Float64Array(360), at25 = new Float64Array(360);
  for (let b = 0; b < 360; b++) { const [a, c] = forward(w, features(z, x, y, b)); at2[b] = a; at25[b] = c; }
  return { at2, at25 };
}

// is a body at azimuth A (from north, eastward) and elevation el above the skyline? Grid bearing = (A + lon) mod 360,
// linear between whole bearings (the rule of when/<id>.json)
export function above(sky, lon, A, el) {
  const g = (((A + lon) % 360) + 360) % 360, b0 = Math.floor(g) % 360, b1 = (b0 + 1) % 360, t = g - Math.floor(g);
  return el > sky[b0] * (1 - t) + sky[b1] * t;
}

// a body's direction seen from (lat0, lon0) at (az, el), re-expressed at (lat, lon): the same direction in the Moon's
// frame (the Sun is at infinity; Earth's parallax across the cap is under 0.02 degrees). Degrees in and out.
export function moveDirection(lat0, lon0, az, el, lat, lon) {
  const frame = (la, lo) => { const p = la * RAD, l = lo * RAD;
    return { U: [Math.cos(p) * Math.cos(l), Math.cos(p) * Math.sin(l), Math.sin(p)], E: [-Math.sin(l), Math.cos(l), 0], N: [-Math.sin(p) * Math.cos(l), -Math.sin(p) * Math.sin(l), Math.cos(p)] }; };
  const A = frame(lat0, lon0), B = frame(lat, lon), a = az * RAD, e = el * RAD;
  const d = [0, 1, 2].map(i => Math.cos(e) * (Math.sin(a) * A.E[i] + Math.cos(a) * A.N[i]) + Math.sin(e) * A.U[i]);
  const dot = (u, v) => u[0] * v[0] + u[1] * v[1] + u[2] * v[2];
  return [((Math.atan2(dot(d, B.E), dot(d, B.N)) * DEG) % 360 + 360) % 360, Math.asin(Math.max(-1, Math.min(1, dot(d, B.U)))) * DEG];
}
