// Traffic Control (F-82d): the arithmetic behind the page's two scenes. Pure functions, used by the page (main.js), the
// 3D film (scene3d.js) and a node test. Nothing here is a result of the simulation: each time is a road distance of the
// scene package (scenes/P2: routes.bin, metres) over a rover's speed in the catalogue (lunarsim/catalog-v1.json), under
// two rules of the traffic design (lunarsim/atc/safety.py):
//   R3  a one-lane stretch is booked whole by one rover at a time; a rover without the booking stops before the entry;
//       of two requests at the same moment the loaded rover goes before the empty one (R4 / R8, lunarsim/atc/roads.py).
//   R5  a stop line at the edge of a landing zone while it is closing or closed; a rover inside a closing zone keeps
//       moving to the exit.

// minutes of warning before a landing zone closes: T_LEAD_S = 1800 s in lunarsim/atc/encounter.py (the model's own
// choice; the rule leaves it open). The test reads that file and compares.
export const NOTICE_MIN = 30;
// where the two rovers of the narrow-road scene start, in metres before their own entry: the scene's setup
export const HEAD_M = { near: 120, far: 200 };

// ---------- paths: [[x, y], ...] in metres ----------
export const len = p => { let d = 0; for (let i = 1; i < p.length; i++) d += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); return d; };
// the point d metres along a path: { i: index of the vertex after it, pt }
export function along(p, d) {
  for (let i = 1; i < p.length; i++) {
    const s = Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]);
    if (d <= s || i === p.length - 1) { const f = s ? Math.max(0, Math.min(1, d / s)) : 0; return { i, pt: [p[i - 1][0] + f * (p[i][0] - p[i - 1][0]), p[i - 1][1] + f * (p[i][1] - p[i - 1][1])] }; }
    d -= s;
  }
  return { i: 1, pt: p[0] };
}
// the piece of a path between a and b metres along it
export function cut(p, a, b) {
  const A = along(p, a), B = along(p, b);
  return [A.pt, ...p.slice(A.i, B.i), B.pt];
}
// compass heading (degrees, 0 = +y) of a path d metres along it
export function heading(p, d) {
  const a = along(p, Math.max(0, d - 6)).pt, b = along(p, Math.min(len(p), d + 6)).pt;
  return Math.atan2(b[0] - a[0], b[1] - a[1]) * 180 / Math.PI;
}
// the point d metres along a path, moved `side` metres to the right of the way of travel (back: driving the path the
// other way round). A rover that waits at a one-lane stretch stands beside the road, so the other can pass it.
export function beside(p, d, side = 0, back = false) {
  const { pt } = along(p, d);
  if (!side) return pt;
  const h = (heading(p, Math.max(0, Math.min(len(p), d))) + (back ? 180 : 0)) * Math.PI / 180;
  return [pt[0] + Math.cos(h) * side, pt[1] - Math.sin(h) * side];
}
// metres along a path to where it first crosses the circle of radius R round c (either way); null if it never does
export function crossing(p, c, R) {
  let d = 0;
  for (let i = 1; i < p.length; i++) {
    const r0 = Math.hypot(p[i - 1][0] - c[0], p[i - 1][1] - c[1]) - R, r1 = Math.hypot(p[i][0] - c[0], p[i][1] - c[1]) - R, s = Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]);
    if (r0 * r1 < 0) return d + s * (r0 / (r0 - r1));   // straight-line share of the piece: the pieces are some 40 m long
    d += s;
  }
  return null;
}
export const circle = (c, R, n = 96) => Array.from({ length: n + 1 }, (_, i) => [c[0] + R * Math.cos(2 * Math.PI * i / n), c[1] + R * Math.sin(2 * Math.PI * i / n)]);

// ---------- scene 1: two rovers reach a one-lane stretch from both ends ----------
// stretch: [s0, s1] metres along the road; rovers: [a, b] with { speedKmh, lengthM, loaded }: a drives up the road
// (enters at s0), b drives down it (enters at s1); first: 0, 1 or 'same' (who reaches its entry, and asks, first).
// Times in seconds from the start of the scene.
export function narrowRoad({ stretch: [s0, s1], rovers, first }) {
  const v = rovers.map(r => r.speedKmh / 3.6), S = s1 - s0;
  const T = HEAD_M.far / Math.max(...v);   // 'same': both reach their entry after T seconds
  const head = first === 'same' ? v.map(x => x * T) : [0, 1].map(i => (i === first ? HEAD_M.near : HEAD_M.far));
  const arrive = head.map((d, i) => d / v[i]);
  const tie = Math.abs(arrive[0] - arrive[1]) < 1e-9;
  // the booking: the earlier request; at the same moment the loaded rover, then the first in the list
  const winner = tie ? (rovers[0].loaded === rovers[1].loaded ? 0 : rovers[0].loaded ? 0 : 1) : arrive[0] < arrive[1] ? 0 : 1, loser = 1 - winner;
  const clear = arrive[winner] + (S + rovers[winner].lengthM) / v[winner];   // the winner's back end leaves the stretch
  const wait = Math.max(0, clear - arrive[loser]);
  const go = arrive[loser] + wait, out = [0, 0];
  out[winner] = clear; out[loser] = go + (S + rovers[loser].lengthM) / v[loser];
  // metres driven by rover i at time t (the loser stands at its entry from its arrival until the stretch is clear)
  const driven = (i, t) => (i === winner ? v[i] * t : t <= arrive[i] ? v[i] * t : t <= go ? head[i] : head[i] + v[i] * (t - go));
  // metres along the road (from the first rover's end) of rover i at time t
  const at = (i, t) => (i === 0 ? s0 - head[0] + driven(0, t) : s1 + head[1] - driven(1, t));
  return { head, arrive, winner, loser, why: tie ? 'loaded' : 'first', clear, wait, go, out, end: Math.max(...out), at, waiting: (i, t) => i === loser && wait > 0 && t >= arrive[i] && t < go };
}

// ---------- scene 2: the ring round a landing pad closes ----------
// window: [closeH, openH] hours of the run (the scene package's keep-out window); landH: the landing.
// inside / outside: { toLineM (metres of road to the ring), speedKmh }. Minutes count from the warning.
export function ring({ window: [closeH, openH], landH, noticeMin = NOTICE_MIN, inside, outside }) {
  const closedMin = (openH - closeH) * 60, landMin = noticeMin + (landH - closeH) * 60, openMin = noticeMin + closedMin;
  const outMin = inside.toLineM / (inside.speedKmh * 1000 / 60), reachMin = outside.toLineM / (outside.speedKmh * 1000 / 60);
  return {
    noticeMin, closedMin, landMin, openMin,
    inside: { outMin, spareMin: noticeMin - outMin, ok: outMin <= noticeMin },
    outside: { reachMin, waitMin: Math.max(0, openMin - reachMin) },
  };
}

// "4 min 40 s", "1 h 24 min"
export function clock(seconds) {
  const s = Math.round(seconds);
  if (s < 60) return `${s} s`;
  if (s < 3600) return s % 60 ? `${Math.floor(s / 60)} min ${s % 60} s` : `${s / 60} min`;
  const m = Math.round(s / 60);
  return m % 60 ? `${Math.floor(m / 60)} h ${m % 60} min` : `${m / 60} h`;
}
export const minutes = m => clock(Math.round(m) * 60);
