// Rover Communication (F-82d): the arithmetic behind the page's scene. Pure functions, used by the page (main.js), the
// 3D film (scene3d.js) and a node test. A radio link here is a clear straight line between two antennas over the real
// height map (terrain/hero/height_20m.png, 20 m grid, LOLA), with the Moon's curve taken off. That is the page's own
// test, not the engine's link budget (lunarsim/atc/radio.py): behind a hill the engine too loses the link rather than
// weakening it. Antennas stand 2.5 m above the ground, the height the Earth-link study uses.
export const MAST_M = 2.5, R_MOON = 1737400;

// the height map: img { w, h, data: Uint16Array } (finder/core.js png16), meta = terrain/hero/meta.json.
// Local metres, x east, y north; picture row 0 is the largest y.
export function heightField(img, meta) {
  const px = meta.layers.height_20m.px_m, { offset_m: off, scale_m_per_unit: k } = meta.z_encoding, W = img.w, Hh = img.h;
  const g = (i, j) => off + k * img.data[j * W + i];
  return {
    px,
    z(x, y) {
      const fx = Math.min(W - 1.001, Math.max(0, x / px - 0.5)), fy = Math.min(Hh - 1.001, Math.max(0, (Hh * px - y) / px - 0.5)), i = Math.floor(fx), j = Math.floor(fy), u = fx - i, v = fy - j;
      return (1 - u) * (1 - v) * g(i, j) + u * (1 - v) * g(i + 1, j) + (1 - u) * v * g(i, j + 1) + u * v * g(i + 1, j + 1);
    },
  };
}

// Can a see b? ok: no ground reaches the straight line between the antenna tops. over: how far the ground stands above
// that line at the worst place (negative when clear), at: that place, d: the distance.
export function sight(H, a, b, mast = MAST_M, step = 10) {
  const d = Math.hypot(b[0] - a[0], b[1] - a[1]), za = H.z(a[0], a[1]) + mast, zb = H.z(b[0], b[1]) + mast;
  let over = -Infinity, at = a;
  for (let s = step; s < d - step / 2; s += step) {
    const f = s / d, p = [a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1])], h = H.z(p[0], p[1]) + s * (d - s) / (2 * R_MOON) - (za + f * (zb - za));
    if (h > over) { over = h; at = p; }
  }
  return { ok: !(over >= 0), over, at, d };
}

// a road as points every `step` metres
export function dense(p, step = 10) {
  const o = [];
  for (let i = 1; i < p.length; i++) {
    const d = Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]), n = Math.max(1, Math.round(d / step));
    for (let k = 0; k < n; k++) o.push([p[i - 1][0] + (p[i][0] - p[i - 1][0]) * k / n, p[i - 1][1] + (p[i][1] - p[i - 1][1]) * k / n]);
  }
  o.push(p[p.length - 1]);
  return o;
}

// Where relay rovers must stand along a road so that each sees the next: from the start, always the farthest point of
// the road still in sight. Returns the points between the two ends, in order; null if some stretch has no sight at all.
export function relays(H, road, mast = MAST_M) {
  const P = dense(road), out = [];
  let i = 0;
  while (i < P.length - 1) {
    let j = P.length - 1;
    while (j > i + 1 && !sight(H, P[i], P[j], mast).ok) j--;
    if (j === i + 1 && !sight(H, P[i], P[j], mast).ok) return null;
    if (j < P.length - 1) out.push(P[j]);
    i = j;
  }
  return out;
}

// who sees whom: a square table of true and false for a list of points
export function links(H, pts, mast = MAST_M) {
  return pts.map((a, i) => pts.map((b, j) => i !== j && sight(H, a, b, mast).ok));
}

// The message's way from node `from` to node `to` over the links, among the nodes that are present: the fewest hops.
// If there is none, `held` is the node the message gets to that lies nearest the goal in the list's order, and
// `path` leads there: that node keeps the message until a way opens.
export function relay(adj, present, from, to) {
  const prev = new Map([[from, -1]]), queue = [from];
  while (queue.length) {
    const u = queue.shift();
    for (let v = 0; v < adj.length; v++) if (adj[u][v] && present[v] && !prev.has(v)) { prev.set(v, u); queue.push(v); }
  }
  const back = v => { const p = []; for (let x = v; x !== -1; x = prev.get(x)) p.unshift(x); return p; };
  if (prev.has(to)) return { ok: true, path: back(to), held: to };
  const held = [...prev.keys()].sort((a, b) => Math.abs(to - a) - Math.abs(to - b))[0];
  return { ok: false, path: back(held), held };
}

// ---------- the side view (the flat picture) ----------
// the ground under the straight line from a to b: [[metres from a, height], ...] every `step` metres
export function profile(H, a, b, step = 10) {
  const d = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.round(d / step)), out = [];
  for (let i = 0; i <= n; i++) { const f = i / n; out.push([f * d, H.z(a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1]))]); }
  return out;
}
// where a point p stands in that side view: metres from a along the line, metres to the side of it, its own ground height
export function project(H, a, b, p) {
  const d = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / d, uy = (b[1] - a[1]) / d;
  return { s: (p[0] - a[0]) * ux + (p[1] - a[1]) * uy, side: -(p[0] - a[0]) * uy + (p[1] - a[1]) * ux, z: H.z(p[0], p[1]) };
}

// Is Earth above the base's skyline? top: the height of the top of Earth's disc above the level line, in degrees (a link
// needs only part of the disc). The skyline at the base lies between SKYLINE_BASE_DEG[0] and [1] over the part of the
// sky Earth can stand in (comms/horizons_dark_sample.json; the test reads that file and compares).
export const SKYLINE_BASE_DEG = [-1.9, -0.9];
export const earthState = top => (top < SKYLINE_BASE_DEG[0] ? 'down' : top > SKYLINE_BASE_DEG[1] ? 'up' : 'edge');
