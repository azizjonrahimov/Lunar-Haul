// Rovers drawn apart (docs/fixes/OVERLAP_PLAN.md). The scenes draw rovers larger than life (a fixed size on screen: 17
// to 60 times life on the Systems pages), and that size changes as the camera moves; but they place them by true metres
// (simulated positions, a 9 m step aside, parking spots chosen once). So drawn rovers went through each other: a
// winner drove through the rovers waiting by its road, two rovers stood on one point, a rover stepping aside for a
// one-lane stretch stood under the one passing it. Free of three.js, so Node tests run it.
//
// separate(items, obstacles) moves each item off its true position by a small offset so no two drawn bodies overlap
// and none stands in a drawn building or lander. A rover that is moving keeps its line: it yields little, and only
// sideways; a rover that stands yields the rest. Offsets carry over between calls (items keep ox, oy) and shrink back
// towards the true position when there is room, so nothing jumps and nothing drifts.

const GAP = 1.15;     // bodies clear by 15 % of their summed half-lengths
const MOVING_W = 0.08, STILL_W = 1;
const DECAY = 0.85;   // each call starts from the last offsets, shrunk, and pushes out again only as far as needed
const ITER = 12;

// a fixed direction for two rovers on one point (no direction between them): from their keys, the same every call
function keyAngle(a, b) {
  let h = 2166136261;
  for (const ch of `${a}|${b}`) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619); }
  return ((h >>> 0) % 3600) / 3600 * 2 * Math.PI;
}

/* items: [{ key, x, y (true position, metres), r (drawn half-length, m), moving (bool), heading (deg, 0 = +y, or null),
             ox, oy (offset from the last call; start 0) }]
   obstacles: [{ x, y, r }] (drawn buildings, landers on their pads): never moved
   opts: { maxOff (times r, default 3) }
   Sets ox, oy on every item and returns the items. */
export function separate(items, obstacles = [], { maxOff = 3 } = {}) {
  const list = [...items].sort((a, b) => (String(a.key) < String(b.key) ? -1 : String(a.key) > String(b.key) ? 1 : 0));
  for (const it of list) { it.ox = (it.ox || 0) * DECAY; it.oy = (it.oy || 0) * DECAY; it.w = it.moving ? MOVING_W : STILL_W; }
  const lateral = it => { const h = (it.heading ?? 0) * Math.PI / 180; return [Math.cos(h), -Math.sin(h)]; };   // to the right of the way of travel
  // move one item by (dx, dy): a moving one only sideways; when the push is mostly along its way (a rover behind or
  // ahead on the same road), it steps sideways by the push's full size, to the side `side` (+1 right, -1 left)
  const shift = (it, dx, dy, side) => {
    if (it.moving && it.heading !== null && it.heading !== undefined) {
      const [lx, ly] = lateral(it), along = dx * lx + dy * ly, m = Math.hypot(dx, dy);
      const s = Math.abs(along) >= 0.3 * m ? along : side * m;
      dx = s * lx; dy = s * ly;
    }
    it.ox += dx; it.oy += dy;
  };
  for (let k = 0; k < ITER; k++) {
    for (let i = 0; i < list.length; i++) for (let j = i + 1; j < list.length; j++) {
      const A = list[i], B = list[j], need = GAP * (A.r + B.r);
      let dx = (A.x + A.ox) - (B.x + B.ox), dy = (A.y + A.oy) - (B.y + B.oy), d = Math.hypot(dx, dy);
      if (d >= need) continue;
      if (d < 1e-6) { const a = keyAngle(A.key, B.key); dx = Math.cos(a); dy = Math.sin(a); d = 0; } else { dx /= d; dy /= d; }
      const over = need - d, wa = A.w / (A.w + B.w), wb = B.w / (A.w + B.w);
      // meeting head-on, each keeps to its own right and they pass; one behind the other, they take opposite sides
      const headOn = A.heading != null && B.heading != null && Math.cos((A.heading - B.heading) * Math.PI / 180) < 0;
      shift(A, dx * over * wa, dy * over * wa, +1); shift(B, -dx * over * wb, -dy * over * wb, headOn ? +1 : -1);
    }
    for (const it of list) for (const o of obstacles) {
      const need = it.r + o.r;
      let dx = (it.x + it.ox) - o.x, dy = (it.y + it.oy) - o.y; const d = Math.hypot(dx, dy);
      if (d >= need) continue;
      if (d < 1e-6) { const a = keyAngle(it.key, 'obstacle'); dx = Math.cos(a); dy = Math.sin(a); } else { dx /= d; dy /= d; }
      shift(it, dx * (need - d), dy * (need - d), +1);
    }
    for (const it of list) {   // never further than maxOff half-lengths from its true place
      const m = Math.hypot(it.ox, it.oy), lim = maxOff * it.r;
      if (m > lim) { it.ox *= lim / m; it.oy *= lim / m; }
    }
  }
  for (const it of list) delete it.w;
  return items;
}

/* overlaps(items) -> [[keyA, keyB, ratio]]: pairs whose drawn bodies still overlap (ratio = distance / summed half-lengths) */
export function overlaps(items) {
  const out = [];
  for (let i = 0; i < items.length; i++) for (let j = i + 1; j < items.length; j++) {
    const A = items[i], B = items[j], d = Math.hypot((A.x + (A.ox || 0)) - (B.x + (B.ox || 0)), (A.y + (A.oy || 0)) - (B.y + (B.oy || 0)));
    if (d < A.r + B.r) out.push([A.key, B.key, d / (A.r + B.r)]);
  }
  return out;
}
