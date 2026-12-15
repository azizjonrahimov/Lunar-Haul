// Where a building stands at its place, how large it may be drawn, and where a rover waits (Phase 9). Pure geometry,
// used by the 3D scene (v2-scene.js) and a node test (tests/standing.test.mjs).
// The fault this mends: a place of the base is one point of the road list, and every road to it ends on that point. The
// scene stood the building on the point, so a rover that reached "Home base" drove into the habitat; and in the
// dioramas, where buildings are drawn many times their size, the habitat lay across the roads that pass the base.
// Now a building stands beside its road point, on the side with the most room, and keeps half a drawn rover clear of
// every road. Where the roads leave too little room for it, it is drawn smaller.
//   footprint fp = { gap, depth, half }: metres at true size. u runs from the road point out along the chosen side, v
//   across it. Drawn at scale s with its near edge e metres out, the building fills u in [e, e + s * depth] and v in
//   [-s * half, s * half]; e is at least m + s * gap.
//   m: half the drawn length of a rover, in metres: the room kept between a building and every road.

// every point of the routes, with points added so no two are more than `step` metres apart
export function densify(routes, step = 10) {
  const out = [];
  for (const r of routes) for (let i = 0; i < r.length; i++) {
    out.push([r[i][0], r[i][1]]);
    if (i + 1 < r.length) {
      const dx = r[i + 1][0] - r[i][0], dy = r[i + 1][1] - r[i][1], n = Math.floor(Math.hypot(dx, dy) / step);
      for (let k = 1; k <= n; k++) out.push([r[i][0] + dx * k / (n + 1), r[i][1] + dy * k / (n + 1)]);
    }
  }
  return out;
}

// the points within `range` metres of the node, in the frame of a side: [u, v]
export function local(pts, node, dir, range = 1500) {
  const out = [];
  for (const p of pts) {
    const dx = p[0] - node[0], dy = p[1] - node[1];
    if (dx * dx + dy * dy > range * range) continue;
    out.push([dx * dir[0] + dy * dir[1], -dx * dir[1] + dy * dir[0]]);
  }
  return out;
}

// is a road point within m of the building drawn at scale s with its near edge e metres out?
export function blocked(P, fp, s, e, m) {
  for (const [u, v] of P) if (u > e - m && u < e + s * fp.depth + m && Math.abs(v) < s * fp.half + m) return true;
  return false;
}

// The largest scale, at most `want` and at least 1, at which the building keeps m clear of every road point, and how
// far out its near edge then lies: { s, e }. The edge is moved out past a road that bends into its way, but no further
// than `reach` times m beyond m + s * gap: then the building is drawn smaller instead.
export function fit(P, fp, want, m, reach = 2) {
  const ahead = P.filter(([u, v]) => u > 0 && Math.abs(v) < want * fp.half + m).sort((a, b) => a[0] - b[0]);
  for (let s = Math.max(1, want); ; s = Math.max(1, s * 0.9)) {
    const e0 = m + s * fp.gap, w = s * fp.half + m;
    let e = e0;   // sweep the points outwards: the nearest edge that no road point is within m of
    for (const [u, v] of ahead) if (Math.abs(v) < w && u > e - m && u < e + s * fp.depth + m) e = u + m;
    if (e <= e0 + reach * m || s === 1) return { s, e };
  }
}

// the side of the road point with the most room: { dir: [ux, uy], s, e, deg }. scale and m are a diorama's usual
// ones; the side is chosen once, the scale and the edge are fitted again whenever the camera moves.
export function chooseSide(pts, node, fp, { scale = 12, m = 70, steps = 72 } = {}) {
  const near = pts.map(p => [p[0] - node[0], p[1] - node[1]]).filter(([x, y]) => { const r = Math.hypot(x, y); return r > 5 && r < 250; }).map(([x, y]) => Math.atan2(x, y));
  let best = null;
  for (let k = 0; k < steps; k++) {
    const a = 2 * Math.PI * k / steps, dir = [Math.sin(a), Math.cos(a)], f = fit(local(pts, node, dir), fp, scale, m);
    let free = Math.PI;   // the angle to the nearest road that leaves or passes the point
    for (const b of near) free = Math.min(free, Math.abs(Math.atan2(Math.sin(a - b), Math.cos(a - b))));
    const score = f.s - f.e / m + free;   // large, near its place, and in the middle of the open side
    if (!best || score > best.score + 1e-9) best = { dir, ...f, deg: Math.round(a * 180 / Math.PI), score };
  }
  return best;
}

// where the middle of the building lies along its side, in the group's own (unscaled) metres
export const centre = (fp, s, e) => e / s + fp.depth / 2;

// A place to wait beside the road: the nearest spot to `node` that keeps `r` metres from every road point and outside
// every disc of `keep` ([{ x, y, r }]: buildings, other waiting rovers). A rover that waits on the road point itself
// stands in the way of every rover that drives past, and at a diorama's sizes it stands inside them.
// -> [x, y]; if no spot within 4 r is free, the one with the most room.
export function park(pts, node, r, keep = [], steps = 36) {
  const near = pts.filter(p => Math.hypot(p[0] - node[0], p[1] - node[1]) < 6 * r);
  let best = null;
  for (let d = r; d <= 4 * r + 1e-9; d += r / 4) {
    for (let k = 0; k < steps; k++) {
      const a = 2 * Math.PI * k / steps, x = node[0] + Math.sin(a) * d, y = node[1] + Math.cos(a) * d;
      let room = Infinity;
      for (const p of near) room = Math.min(room, Math.hypot(p[0] - x, p[1] - y) - r);
      for (const c of keep) room = Math.min(room, Math.hypot(c.x - x, c.y - y) - c.r - r / 2);
      if (!best || room > best.room) best = { room, pt: [x, y] };
    }
    if (best.room >= 0) return best.pt;
  }
  return best.pt;
}
