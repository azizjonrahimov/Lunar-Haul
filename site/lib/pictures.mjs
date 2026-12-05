// F-93: small drawn pictures for the pages that had only text and cards (About, Publications, Findings), built at build
// time with the anatomy kit (vendor/anatomy, MIT) so they share one isometric look with the Fleet's rover cutaway.
// Colours come from the site's own tokens (src/styles/pictures.css maps the kit's --anatomy-* names onto them), so each
// picture follows the light and dark themes with no script. <!--@pic:name--> in a page puts one in; nothing ships as JS.
// Each picture says one thing without its caption: a hill between a pad and a rover, two rovers at a narrow road, ...
import * as k from '../vendor/anatomy/iso-kit.mjs';

const r1 = v => Math.round(v * 10) / 10;
const pts = a => a.map(([x, y]) => `${r1(x)} ${r1(y)}`);
const poly = (a, closed = true) => `M${pts(a).join('L')}${closed ? 'Z' : ''}`;

// a drawing context: the projection, painter's list (sorted by depth) and the parts
function scene(bounds, W, H, opts = {}) {
  const P = k.fitProjection(bounds, W, H, { pad: opts.pad ?? 8, azimuth: opts.azimuth ?? 38, elevation: opts.elevation ?? 30 });
  const at = p => k.iso(p, P);
  const items = [];   // { depth, svg }
  const add = (depth, svg) => items.push({ depth, svg });
  const depth = ([x, y, z = 0]) => k.depthOf([x, y, z], P);
  const [vx, vy] = k.towardViewer(P);
  const S = (paths, o = {}) => k.solidSvg(paths, { crease: 'none', ...o });
  const L = (d, o = {}) => k.lineSvg(d, o);
  // a circle standing in the plane y = y0 (a wheel's face), centre (cx, cz)
  const faceRing = (cx, y0, cz, r, n = 24) => Array.from({ length: n }, (_, i) => { const t = 2 * Math.PI * i / n; return at([cx + r * Math.cos(t), y0, cz + r * Math.sin(t)]); });
  const hull = a => {   // convex hull (monotone chain) of screen points
    const s = [...a].sort((p, q) => p[0] - q[0] || p[1] - q[1]), cross = (o, p, q) => (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0]);
    const lo = [], up = [];
    for (const p of s) { while (lo.length >= 2 && cross(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop(); lo.push(p); }
    for (const p of s.reverse()) { while (up.length >= 2 && cross(up[up.length - 2], up[up.length - 1], p) <= 0) up.pop(); up.push(p); }
    return lo.slice(0, -1).concat(up.slice(0, -1));
  };
  const near = vy > 0 ? 1 : -1;   // which side of y faces the viewer

  const api = {
    P, at, add, depth, S, L, near, faceRing, hull, poly,
    // the ground: a low slab with a soft halo, a faint grid of dots for the dust
    ground(plan, { z = -3, h = 3, dots = true } = {}) {
      add(-1e9, `<path class="iso-halo" d="${k.haloOf(plan, z, h, P)}"/>` + S(k.slabOf(plan, z, h, P, 8, 0.6), { tone: 'mid', className: 'pic-ground' })
        + (dots ? k.dotsSvg(k.dotGrid(plan.x + 6, plan.y + 6, Math.floor((plan.w - 8) / 12), Math.floor((plan.d - 8) / 12), 12, 0, P), { tone: 'faint', size: 0.55 }) : ''));
    },
    // a hill as a stack of contour layers (a terrain model), centre (cx, cy), radii (rx, ry), n layers of height lh
    hill(cx, cy, rx, ry, n = 4, lh = 5, { wobble = 0.12, seed = 1 } = {}) {
      let out = '';
      for (let i = 0; i < n; i++) {
        const f = 1 - i / n, ring = Array.from({ length: 28 }, (_, j) => { const t = 2 * Math.PI * j / 28, w = 1 + wobble * Math.sin(3 * t + seed + i) * (i ? 1 : 0.6); return [cx + rx * f * w * Math.cos(t), cy + ry * f * w * Math.sin(t)]; });
        out += S(k.extrude(ring, i * lh, lh, P), { tone: 'mid', className: 'pic-hill' });
      }
      add(depth([cx, cy, 0]) - 1e4, out);   // drawn early: things standing in front of it sort after
      return n * lh;
    },
    // a landing pad: a flat disc with a ring and a cross
    pad(cx, cy, r = 12, { lit = false } = {}) {
      add(-1e8 + depth([cx, cy, 0]), S(k.cylinder(cx, cy, r, 0, 0.8, P, 36), { tone: 'mid', lit, className: 'pic-pad' })
        + L(k.ring(cx, cy, r * 0.72, 0.8, P, 36), { tone: 'lo' })
        + L(k.lineOnTop([cx - r * 0.35, cy], [cx + r * 0.35, cy], 0.8, P) + k.lineOnTop([cx, cy - r * 0.35], [cx, cy + r * 0.35], 0.8, P), { tone: 'lo' }));
    },
    // a road: a flat strip from a to b, width w, with a dashed centre line
    road(a, b, w = 8, { narrow = false } = {}) {
      const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy), nx = -dy / l * w / 2, ny = dx / l * w / 2;
      const ring = [[a[0] + nx, a[1] + ny], [b[0] + nx, b[1] + ny], [b[0] - nx, b[1] - ny], [a[0] - nx, a[1] - ny]];
      add(-1e8 + depth([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0]) - 1e5, S(k.extrude(ring, 0, 0.4, P), { tone: 'lo', className: 'pic-road' })
        + (narrow ? '' : L(k.lineOnTop(a, b, 0.4, P), { tone: 'faint', dashed: true })));
    },
    // a rover: a body on four wheels, long axis along x; size 1 is about 30 x 18 units. acc: a colour key (pictures.css)
    rover(cx, cy, { s = 1, acc = 'a', mast = true, load = false, dir = 1 } = {}) {
      const L0 = 30 * s, D0 = 16 * s, H0 = 7 * s, wr = 4.6 * s, tw = 2.6 * s, z0 = wr * 1.15;
      const body = { x: cx - L0 / 2, y: cy - D0 / 2, w: L0, d: D0, r: 2.5 * s };
      const wheel = (wx, side) => {
        const y0 = cy + side * (D0 / 2 + 0.4 * s), y1 = y0 + side * tw;
        const inner = faceRing(wx, y0, wr, wr), outer = faceRing(wx, y1, wr, wr);
        const front = side === near ? outer : inner;
        return `<g class="pic-wheel"><path class="iso-shade" data-shade="0" d="${poly(hull([...inner, ...outer]))}"/><path class="iso-line iso-edge" data-tone="hi" d="${poly(hull([...inner, ...outer]))}"/>`
          + `<path class="iso-shade" data-shade="1" d="${poly(front)}"/><path class="iso-line" data-tone="mid" d="${poly(front)}"/>`
          + `<path class="iso-line" data-tone="lo" d="${poly(faceRing(wx, side === near ? y1 : y0, wr, wr * 0.42, 14))}"/></g>`;
      };
      const xs = [cx - L0 * 0.32, cx + L0 * 0.32];
      let far = '', nearW = '';
      for (const x of xs) { far += wheel(x, -near); nearW += wheel(x, near); }
      let top = S(k.slabOf(body, z0, H0, P, 6, 0.5), { tone: 'hi', className: 'pic-body', lit: false });
      // the cab at the front, a little higher; solar panel on the deck behind it
      const cab = { x: dir > 0 ? cx + L0 / 2 - 9 * s : cx - L0 / 2 + 1 * s, y: cy - D0 / 2 + 1.5 * s, w: 8 * s, d: D0 - 3 * s, r: 1.6 * s };
      top += S(k.slabOf(cab, z0 + H0, 4 * s, P, 5, 0.4), { tone: 'hi' });
      if (load) top += S(k.slabOf({ x: cx - L0 / 2 + 3 * s, y: cy - D0 / 2 + 3 * s, w: 12 * s, d: D0 - 6 * s, r: 1 * s }, z0 + H0, 6 * s, P, 4, 0.4), { tone: 'mid', className: 'pic-cargo' });
      else top += L(k.planOutline({ x: cx - L0 / 2 + 3 * s, y: cy - D0 / 2 + 3 * s, w: 13 * s, d: D0 - 6 * s, r: 0.8 * s }, z0 + H0, P), { tone: 'lo' });
      if (mast) { const mx = dir > 0 ? cab.x + 2 * s : cab.x + cab.w - 2 * s, my = cy - D0 / 2 + 3.5 * s; top += L(k.rise([mx, my], z0 + H0 + 4 * s, z0 + H0 + 13 * s, P), { tone: 'hi' }) + k.dotsSvg([at([mx, my, z0 + H0 + 13 * s])], { tone: 'hi', size: 1.3 * s }); }
      add(depth([cx, cy, 0]), `<g class="pic-rover" data-acc="${acc}">${far}${top}${nearW}</g>`);
    },
    // a lander: a squat body on four splayed legs with round feet
    lander(cx, cy, { s = 1, z = 0, acc = '' } = {}) {
      const r = 8 * s, h = 9 * s, lz = z + 6 * s, legs = [], feet = [];
      for (let i = 0; i < 4; i++) { const t = Math.PI / 4 + i * Math.PI / 2, fx = cx + 14 * s * Math.cos(t), fy = cy + 14 * s * Math.sin(t); legs.push({ d: depth([fx, fy, z]), fx, fy, t }); }
      legs.sort((a, b) => a.d - b.d);
      const leg = l => L(k.segment([cx + r * 0.8 * Math.cos(l.t), cy + r * 0.8 * Math.sin(l.t), lz + 2 * s], [l.fx, l.fy, z + 0.6], P), { tone: 'hi' }) + S(k.cylinder(l.fx, l.fy, 2 * s, z, 0.8 * s, P, 14), { tone: 'mid' });
      const bodyS = S(k.cylinder(cx, cy, r, lz, h, P, 28, 0.6), { tone: 'hi', className: 'pic-lander' }) + S(k.cylinder(cx, cy, r * 0.55, lz + h, 3 * s, P, 20, 0.4), { tone: 'hi' })
        + S(k.cylinder(cx, cy, r * 0.42, lz - 2.5 * s, 2.5 * s, P, 16), { tone: 'mid' });
      add(depth([cx, cy, 0]), `<g data-acc="${acc}">${legs.slice(0, 2).map(leg).join('')}${bodyS}${legs.slice(2).map(leg).join('')}</g>`);
    },
    // a home: a ring-shaped habitat with a low dome top (stacked discs) and a door
    home(cx, cy, { s = 1, acc = '' } = {}) {
      const out = [S(k.cylinder(cx, cy, 13 * s, 0, 8 * s, P, 36, 0.6), { tone: 'hi', className: 'pic-home' }), S(k.cylinder(cx, cy, 10 * s, 8 * s, 3 * s, P, 32, 0.6), { tone: 'hi' }), S(k.cylinder(cx, cy, 6 * s, 11 * s, 2 * s, P, 28, 0.5), { tone: 'hi' })];
      add(depth([cx, cy, 0]), `<g data-acc="${acc}">${out.join('')}</g>`);
    },
    // a radio mast: a thin pole on a foot with a small dish
    mast(cx, cy, { h = 34, acc = '' } = {}) {
      add(depth([cx, cy, 0]), `<g data-acc="${acc}">` + S(k.cylinder(cx, cy, 3, 0, 1.5, P, 16), { tone: 'mid' }) + S(k.cylinder(cx, cy, 0.9, 1.5, h, P, 10), { tone: 'hi' })
        + S(k.cylinder(cx, cy, 3.2, h + 1.5, 1, P, 18), { tone: 'hi' }) + k.dotsSvg([at([cx, cy, h + 4])], { tone: 'hi', size: 1.2 }) + '</g>');
    },
    // a stack of coins
    coins(cx, cy, n = 4, { r = 4 } = {}) {
      let out = ''; for (let i = 0; i < n; i++) out += S(k.cylinder(cx + (i % 2) * 0.5, cy, r, i * 1.6, 1.4, P, 22, 0.3), { tone: 'hi' });
      add(depth([cx, cy, 0]), `<g class="pic-coins" data-acc="gold">${out}</g>`);
    },
    // a box (a crate, a computer, a battery): plan and height
    box(plan, z, h, { acc = '', tone = 'hi' } = {}) { add(depth([plan.x + plan.w / 2, plan.y + plan.d / 2, z]), `<g data-acc="${acc}">${S(k.slabOf({ r: 1, ...plan }, z, h, P, 4, 0.4), { tone })}</g>`); },
    // the spray of a landing: arcs from a point outward, low and flat
    spray(cx, cy, z, toward, { n = 7, reach = 60, spread = 0.7 } = {}) {
      let d = '';
      for (let i = 0; i < n; i++) {
        const a = toward + spread * (i / (n - 1) - 0.5), ex = cx + reach * Math.cos(a), ey = cy + reach * Math.sin(a), m = [];
        for (let j = 0; j <= 12; j++) { const t = j / 12; m.push(at([cx + (ex - cx) * t, cy + (ey - cy) * t, z + 7 * Math.sin(Math.PI * t) * (1 - t * 0.5)])); }
        d += `M${pts(m).join('L')}`;
      }
      add(1e9, `<path class="pic-spray" d="${d}"/>`);
    },
    // Earth in the sky: a disc in screen space (x, y, r), cut by a skyline polygon drawn in front of it
    earth(x, y, r) { add(-2e9, `<g class="pic-earth"><circle cx="${r1(x)}" cy="${r1(y)}" r="${r1(r)}"/><path d="M${r1(x - r * 0.6)} ${r1(y - r * 0.3)}c${r1(r * 0.3)} ${r1(-r * 0.25)} ${r1(r * 0.6)} ${r1(r * 0.1)} ${r1(r * 0.9)} ${r1(-r * 0.05)}M${r1(x - r * 0.4)} ${r1(y + r * 0.35)}c${r1(r * 0.3)} ${r1(r * 0.2)} ${r1(r * 0.55)} 0 ${r1(r * 0.8)} ${r1(r * 0.1)}"/></g>`); },
    // a radio hop: a curved dotted link between two points (world), drawn on top
    link(a, b, { lift = 14, ok = true } = {}) {
      const m = []; for (let j = 0; j <= 16; j++) { const t = j / 16; m.push(at([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t + lift * Math.sin(Math.PI * t)])); }
      add(1e9 + 1, `<path class="pic-link${ok ? '' : ' pic-cut'}" d="M${pts(m).join('L')}"/>` + `<circle class="pic-link-end" cx="${r1(m[0][0])}" cy="${r1(m[0][1])}" r="1.6"/><circle class="pic-link-end" cx="${r1(m[16][0])}" cy="${r1(m[16][1])}" r="1.6"/>`);
    },
    svg(label, cls = '') {
      items.sort((a, b) => a.depth - b.depth);
      return `<svg class="iso-svg pic-svg${cls ? ' ' + cls : ''}" viewBox="0 0 ${W} ${H}" role="img" aria-label="${label.replace(/"/g, '&quot;')}">${items.map(i => i.svg).join('')}</svg>`;
    },
  };
  return api;
}

// ---------------- the pictures ----------------
const W = 220, H = 132;
const PICS = {
  // Findings 1: rovers of three owners share one pool of jobs; one crate waits on a pad
  sharing() {
    const s = scene([[-56, -40, -3], [56, 40, 0], [0, 0, 22]], W, H);
    s.ground({ x: -56, y: -40, w: 112, d: 80, r: 8 });
    s.pad(-32, 18, 14); s.box({ x: -38, y: 12, w: 12, d: 12 }, 0.8, 9, { acc: 'accent' });
    s.rover(8, -24, { s: 0.8, acc: 'a' }); s.rover(34, 2, { s: 0.8, acc: 'b' }); s.rover(14, 28, { s: 0.8, acc: 'c' });
    s.link([-3, -22, 15], [-30, 13, 14], { lift: 6 }); s.link([23, 2, 15], [-27, 16, 14], { lift: 8 }); s.link([3, 27, 15], [-28, 21, 14], { lift: 6 });
    return s.svg('Three rovers of different owners all answer one crate waiting on a landing pad');
  },
  // Findings 2: the pad far from the base costs time; a long road between them with distance marks
  distance() {
    const s = scene([[-66, -24, -3], [66, 30, 0], [0, 0, 22]], W, H);
    s.ground({ x: -66, y: -24, w: 132, d: 54, r: 8 });
    s.road([-40, 6], [44, 6], 8);
    for (const x of [-20, 0, 20]) s.add(-1e8 + 1, s.L(k.lineOnTop([x, 12], [x, 17], 0.4, s.P), { tone: 'mid' }));
    s.home(-48, -2, { s: 1 }); s.pad(48, 4, 14, { lit: true }); s.lander(48, 4, { s: 0.8, z: 0.8, acc: 'accent' });
    s.rover(-8, 6, { s: 0.7, acc: 'a', load: true });
    return s.svg('A home base at one end of a long road and a landing pad with a lander at the other, a loaded rover on its way');
  },
  // Findings 3 / Paper 4: a hill between the pad and the base takes the spray
  hill() {
    const s = scene([[-64, -34, -3], [64, 34, 0], [0, 0, 24]], W, H);
    s.ground({ x: -64, y: -34, w: 128, d: 68, r: 8 });
    s.hill(-2, 0, 18, 26, 4, 5);
    s.pad(42, 2, 13, { lit: true }); s.lander(42, 2, { s: 0.75, z: 0.8, acc: 'accent' });
    s.spray(36, 2, 3, Math.PI - 0.62, { reach: 66, spread: 0.45, n: 4 }); s.spray(36, 2, 3, Math.PI + 0.55, { reach: 66, spread: 0.4, n: 4 });
    s.home(-44, -8, { s: 0.9 }); s.rover(-36, 20, { s: 0.65, acc: 'a' });
    return s.svg('A lander on a pad throws spray low and far; a small hill stops only a little of it, and the rest reaches past it to the base and a rover');
  },
  // Findings 4 / Paper 2: a narrow road; one rover drives through, the other waits at the line
  road() {
    const s = scene([[-62, -28, -3], [62, 28, 0], [0, 0, 18]], W, H);
    s.ground({ x: -62, y: -28, w: 124, d: 56, r: 8 });
    s.road([-58, 0], [-20, 0], 16); s.road([-20, 0], [20, 0], 8, { narrow: true }); s.road([20, 0], [58, 0], 16);
    s.hill(0, -18, 24, 8, 2, 4, { seed: 2 }); s.hill(0, 19, 24, 8, 2, 4, { seed: 4 });
    s.add(-1e8 + 2, s.L(k.lineOnTop([24, -7], [24, 7], 0.5, s.P), { tone: 'lit' }));
    s.rover(-6, 0, { s: 0.65, acc: 'a', dir: 1 }); s.rover(38, 0, { s: 0.65, acc: 'b', dir: -1 });
    return s.svg('A narrow road between two hills: one rover drives through while the other waits at the line');
  },
  // Findings 5 / Paper 1: Earth sits low behind a ridge; rovers pass a message hand to hand to the base
  noearth() {
    const s = scene([[-64, -34, -3], [64, 34, 0], [0, 0, 26]], W, H);
    s.earth(W * 0.83, H * 0.22, 11);
    s.ground({ x: -64, y: -34, w: 128, d: 68, r: 8 });
    s.hill(24, -20, 34, 11, 3, 5, { seed: 3 });
    s.home(-46, 6, { s: 0.85 });
    s.rover(-14, 20, { s: 0.6, acc: 'a' }); s.rover(16, 14, { s: 0.6, acc: 'b' }); s.rover(46, 18, { s: 0.6, acc: 'c' });
    s.link([-38, 6, 12], [-18, 18, 12], { lift: 8 }); s.link([-10, 20, 12], [12, 14, 12], { lift: 8 }); s.link([20, 14, 12], [44, 18, 12], { lift: 8 });
    return s.svg('Earth is half hidden behind a ridge; three rovers pass a message from one to the next to reach the base');
  },
  // Findings 6: the fleet grows with the base: one, two, then four rovers, each group on its own parking slab
  fleet() {
    const s = scene([[-66, -34, -3], [66, 34, 0], [0, 0, 18]], W, H);
    s.ground({ x: -66, y: -34, w: 132, d: 68, r: 8 });
    const lot = (x, w) => s.add(-1e8 + x, s.S(k.slabOf({ x, y: -26, w, d: 52, r: 3 }, 0, 0.6, s.P, 4), { tone: 'lo', className: 'pic-road' }));
    lot(-60, 30); lot(-24, 36); lot(18, 44);
    s.rover(-45, 0, { s: 0.55, acc: 'a' });
    s.rover(-6, -11, { s: 0.55, acc: 'a' }); s.rover(-6, 11, { s: 0.55, acc: 'b' });
    s.rover(29, -12, { s: 0.55, acc: 'a' }); s.rover(29, 12, { s: 0.55, acc: 'b' }); s.rover(51, -12, { s: 0.55, acc: 'c' }); s.rover(51, 12, { s: 0.55, acc: 'a', load: true });
    return s.svg('One rover, then two, then four: the fleet grows as the base grows');
  },
  // Paper 3: every vehicle needs a radio, a computer and a way to pay: a rover beside a mast and a stack of coins
  market() {
    const s = scene([[-54, -32, -3], [54, 32, 0], [0, 0, 30]], W, H);
    s.ground({ x: -54, y: -32, w: 108, d: 64, r: 8 });
    s.mast(-34, -14, { h: 28 }); s.rover(2, 4, { s: 0.95, acc: 'a', load: true }); s.coins(36, 18, 5, { r: 5 });
    s.link([-34, -14, 30], [8, -2, 22], { lift: 6 });
    return s.svg('A rover with cargo, a radio mast talking to it, and a stack of coins for the pay');
  },
  // Fleet: a small cargo rover with its lid lifted off: inside sit the battery, the computer and the radio, wired in a
  // row; the radio's cable climbs to the mast on the lid. Lit parts carry the key's colours (radio, computer, battery).
  inside() {
    const W2 = 520, H2 = 300, BX = 70, BY = 34, Z0 = 26, Z1 = 50, LIFT = 34, WR = 17;
    const s = scene([[-96, -58, -8], [96, 58, 0], [0, 0, Z1 + LIFT + 40], [-BX, 0, Z1 + LIFT + 4], [BX, 0, Z1 + LIFT + 40]], W2, H2, { pad: 6 });
    const { P, at, S, L, near, faceRing, hull, poly } = s, out = [];
    const put = x => out.push(x);
    const D = (p, o) => k.dotsSvg(p.map(at), o);
    // the display plinth: a slab with a groove, screws in the corners and a ruler along the near edge (a tick per 10 units)
    const plate = { x: -96, y: -58, w: 192, d: 116, r: 7 };
    put(`<path class="iso-halo" d="${k.haloOf(plate, -8, 8, P)}"/>`);
    put(S(k.slabOf(plate, -8, 8, P, 8, 1.2), { tone: 'mid', className: 'pic-ground' }));
    put(L(k.planOutline(k.insetPlan(plate, 5), 0, P), { tone: 'lo' }));
    const sc = k.corners(plate, 11); put(L(sc.map(([x, y]) => k.ring(x, y, 2.4, 0, P, 16)).join(''), { tone: 'lo' }) + D(sc.map(([x, y]) => [x, y, 0]), { tone: 'hi', size: 0.6 }));
    const ry = near > 0 ? plate.y + plate.d - 9 : plate.y + 9, tick = [];
    for (let x = -80; x <= 80; x += 10) tick.push(k.lineOnTop([x, ry], [x, ry - near * (x % 50 === 0 ? 4 : 2.2)], 0, P));
    put(L(tick.join(''), { tone: 'mid' }));
    // a wheel: tyre (hull of both faces), the outer face, a tread ring, a hub with five bolts
    const wheel = (wx, side) => {
      const y0 = side * (BY + 3), y1 = side * (BY + 12), inner = faceRing(wx, y0, WR, WR, 32), outer = faceRing(wx, y1, WR, WR, 32);
      const fy = side === near ? y1 : y0, front = side === near ? outer : inner;
      let g = `<g class="pic-wheel"><path class="iso-shade" data-shade="0" d="${poly(hull([...inner, ...outer]))}"/><path class="iso-line iso-edge" data-tone="hi" d="${poly(hull([...inner, ...outer]))}"/>`
        + `<path class="iso-shade" data-shade="1" d="${poly(front)}"/><path class="iso-line" data-tone="mid" d="${poly(front)}"/>`
        + `<path class="iso-line" data-tone="lo" d="${poly(faceRing(wx, fy, WR, WR * 0.78, 28))}"/><path class="iso-line" data-tone="mid" d="${poly(faceRing(wx, fy, WR, WR * 0.36, 18))}"/>`;
      const bolts = Array.from({ length: 5 }, (_, i) => { const t = 2 * Math.PI * i / 5; return [wx + WR * 0.22 * Math.cos(t), fy, WR + WR * 0.22 * Math.sin(t)]; });
      return g + D(bolts, { tone: 'hi', size: 0.55 }) + '</g>';
    };
    // the rocker arm on one side: a bar from hub to hub, pinned to the body in the middle
    const rocker = side => S(k.extrude([[-50, side * (BY + 1)], [50, side * (BY + 1)], [50, side * (BY + 3)], [-50, side * (BY + 3)]], WR - 2, 4, P), { tone: 'mid' })
      + S(k.extrude([[-6, side * (BY + 1)], [6, side * (BY + 1)], [6, side * (BY + 3)], [-6, side * (BY + 3)]], WR + 2, Z0 - WR, P), { tone: 'mid' })
      + D([[0, side * (BY + 3), WR + 4], [-50, side * (BY + 3), WR], [50, side * (BY + 3), WR]], { tone: 'hi', size: 0.7 });
    const farEnd = k.depthOf([BX, 0, 0], P) < k.depthOf([-BX, 0, 0], P) ? BX : -BX, nearEnd = -farEnd;
    const wallX = x => S(k.slabOf({ x: x > 0 ? x - 3 : x, y: -BY, w: 3, d: 2 * BY, r: 0.6 }, Z0, Z1 - Z0, P, 3, 0.4), { tone: 'hi' });
    const wallY = (y, h) => S(k.slabOf({ x: -BX, y: y > 0 ? y - 3 : y, w: 2 * BX, d: 3, r: 0.6 }, Z0, h, P, 3, 0.4), { tone: 'hi' });
    // far side first
    put(wheel(-50, -near) + wheel(50, -near) + rocker(-near));
    put(wallY(-near * BY, Z1 - Z0));
    put(wallX(farEnd));
    put(S(k.slabOf({ x: -BX, y: -BY, w: 2 * BX, d: 2 * BY, r: 2 }, Z0, 2.5, P, 6, 0.4), { tone: 'hi' }));   // the floor
    const F = Z0 + 2.5;
    // inside, in a row along the floor: battery (rear), computer (middle), radio (front)
    const parts = [
      { acc: 'battery', plan: { x: -58, y: -22, w: 40, d: 44 }, h: 15 },
      { acc: 'cpu', plan: { x: -10, y: -16, w: 26, d: 32 }, h: 12 },
      { acc: 'radio', plan: { x: 26, y: -12, w: 20, d: 24 }, h: 10 },
    ];
    const bat = parts[0], cpu = parts[1], rad = parts[2];
    const box = (pt, inner = '') => `<g data-acc="${pt.acc}">${S(k.slabOf({ r: 1.4, ...pt.plan }, F, pt.h, P, 4, 0.6), { tone: 'hi', inner })}</g>`;
    // battery: a grid of cell tops and two terminal posts
    const bz = F + bat.h, cells = [];
    for (let i = 0; i < 4; i++) for (let j = 0; j < 5; j++) cells.push(k.ring(bat.plan.x + 6 + i * 9.4, bat.plan.y + 6 + j * 8, 3, bz, P, 14));
    put(box(bat) + L(cells.join(''), { tone: 'lo' }) + S(k.cylinder(bat.plan.x + bat.plan.w - 3, bat.plan.y + 8, 2, bz, 3, P, 12), { tone: 'hi' }) + S(k.cylinder(bat.plan.x + bat.plan.w - 3, bat.plan.y + bat.plan.d - 8, 2, bz, 3, P, 12), { tone: 'hi' }));
    // computer: cooling ribs across its top and a status light
    const cz = F + cpu.h, ribs = [];
    for (let i = 1; i < 7; i++) ribs.push(k.lineOnTop([cpu.plan.x + i * cpu.plan.w / 7, cpu.plan.y + 4], [cpu.plan.x + i * cpu.plan.w / 7, cpu.plan.y + cpu.plan.d - 4], cz, P));
    put(box(cpu) + L(ribs.join(''), { tone: 'lo' }) + `<circle class="pic-led" cx="${r1(at([cpu.plan.x + cpu.plan.w - 4, cpu.plan.y + 4, cz])[0])}" cy="${r1(at([cpu.plan.x + cpu.plan.w - 4, cpu.plan.y + 4, cz])[1])}" r="1.5"/>`);
    // radio: a connector on top for the antenna cable
    const rz = F + rad.h, conn = [rad.plan.x + rad.plan.w / 2, rad.plan.y + 6];
    put(box(rad) + S(k.cylinder(conn[0], conn[1], 2.6, rz, 4, P, 14), { tone: 'hi' }));
    // wires on the floor: battery to computer, computer to radio (each ends on a terminal dot)
    const wire = (pts3) => L(k.pathOf(pts3.map(at)), { tone: 'hi' }) + D([pts3[0], pts3[pts3.length - 1]], { tone: 'hi', size: 0.9 });
    put(wire([[bat.plan.x + bat.plan.w - 3, bat.plan.y + 8, bz + 3], [bat.plan.x + bat.plan.w + 2, bat.plan.y + 8, bz + 3], [cpu.plan.x - 1, cpu.plan.y + 6, F + 6]]));
    put(wire([[cpu.plan.x + cpu.plan.w + 1, 0, F + 6], [rad.plan.x - 1, 0, F + 5]]));
    // the radio's cable climbs to the mast foot on the lid (a gentle S through the open gap)
    const mast = [52, -14], deckZ = Z1 + LIFT, up = [];
    for (let j = 0; j <= 16; j++) { const t = j / 16; up.push([conn[0] + (mast[0] - conn[0]) * t, conn[1] + (mast[1] - conn[1]) * t + 6 * Math.sin(Math.PI * t), rz + 4 + (deckZ - rz - 4) * t]); }
    // the near side: a low sill (the cut wall), the near end wall, the rocker and wheels
    put(wallX(nearEnd));
    put(wallY(near * BY, 8) + L(k.lineOnTop([-BX + 3, near * (BY - 1.5)], [BX - 3, near * (BY - 1.5)], Z0 + 8, P), { tone: 'mid' }));
    put(rocker(near) + wheel(-50, near) + wheel(50, near));
    // the lid, lifted: a deck with a solar panel at the rear, a crate on it and the mast at the front; guides to the rim
    const deck = { x: -BX, y: -BY, w: 2 * BX, d: 2 * BY, r: 2 };
    const guides = k.corners(deck, 2).map(([x, y]) => k.segment([x, y, Z1 + 1], [x, y, deckZ - 1], P)).join('');
    put(L(guides, { tone: 'faint', dashed: true }));
    put(L(k.pathOf(up.map(at)), { tone: 'hi' }) + D([up[0], up[up.length - 1]], { tone: 'hi', size: 0.9 }));
    put(S(k.slabOf(deck, deckZ, 3, P, 6, 0.6), { tone: 'hi' }));
    const panel = { x: -64, y: -28, w: 60, d: 56, r: 1 }, pz = deckZ + 3, grid = [];
    for (let i = 1; i < 6; i++) grid.push(k.lineOnTop([panel.x + i * panel.w / 6, panel.y], [panel.x + i * panel.w / 6, panel.y + panel.d], pz + 1.2, P));
    for (let j = 1; j < 4; j++) grid.push(k.lineOnTop([panel.x, panel.y + j * panel.d / 4], [panel.x + panel.w, panel.y + j * panel.d / 4], pz + 1.2, P));
    put(`<g class="pic-solar">${S(k.slabOf(panel, pz, 1.2, P, 3, 0.3), { tone: 'mid' })}${L(grid.join(''), { tone: 'lo' })}</g>`);
    put(S(k.slabOf({ x: 6, y: -18, w: 30, d: 36, r: 1.5 }, pz, 18, P, 4, 0.6), { tone: 'mid', className: 'pic-cargo', inner: '' }) + L(k.lineOnTop([6, 0], [36, 0], pz + 18, P), { tone: 'lo' }));
    put(`<g data-acc="radio">${S(k.cylinder(mast[0], mast[1], 4, pz, 2, P, 18), { tone: 'hi' })}${S(k.cylinder(mast[0], mast[1], 1.3, pz + 2, 30, P, 12), { tone: 'hi' })}${S(k.cylinder(mast[0], mast[1], 5, pz + 32, 1.4, P, 20), { tone: 'hi' })}</g>` + D([[mast[0], mast[1], pz + 37]], { tone: 'hi', size: 1.6 }) + L(k.rise(mast, pz + 33.4, pz + 37, P), { tone: 'hi' }));
    return `<svg class="iso-svg pic-svg" viewBox="0 0 ${W2} ${H2}" role="img" aria-label="A small cargo rover with its lid lifted off. Inside, in a row: the battery at the back, the computer in the middle and the radio at the front, wired together. A cable runs from the radio up to the radio mast on the lid.">${out.join('')}</svg>`;
  },
  // About: the Moon on a desk stand, with a flag at the south pole where the base would be
  moon() {
    const w = 240, h = 200, cx = 120, cy = 92, R = 70;
    const crater = (x, y, r) => `<ellipse class="pic-crater" cx="${x}" cy="${y}" rx="${r}" ry="${r * 0.82}"/>`;
    const craters = [[96, 58, 9], [140, 70, 6], [112, 104, 11], [150, 112, 7], [82, 92, 5], [128, 40, 4], [66, 76, 4], [160, 86, 4]].map(c => crater(...c)).join('');
    const pole = [cx - 6, cy + R - 5];
    return `<svg class="pic-svg pic-moon" viewBox="0 0 ${w} ${h}" role="img" aria-label="The Moon on a stand, with a flag at its south pole where NASA plans the base">`
      + `<ellipse class="pic-moon-shadow" cx="${cx}" cy="${h - 14}" rx="54" ry="8"/>`
      + `<path class="pic-stand" d="M${cx - 34} ${h - 18}h68l-6 -8h-56z"/><path class="pic-stand" d="M${cx - 3} ${h - 26}v-${h - 26 - cy - R - 2}h6v${h - 26 - cy - R - 2}z"/>`
      + `<path class="pic-meridian" d="M${cx - R - 8} ${cy}A${R + 8} ${R + 8} 0 0 1 ${cx + R + 8} ${cy}" transform="rotate(-23 ${cx} ${cy})"/>`
      + `<clipPath id="pic-moon-clip"><circle cx="${cx}" cy="${cy}" r="${R}"/></clipPath>`
      + `<circle class="pic-moon-disc" cx="${cx}" cy="${cy}" r="${R}"/>`
      + `<g clip-path="url(#pic-moon-clip)">${craters}<path class="pic-moon-night" d="M${cx + 18} ${cy - R - 2}A${R * 0.3} ${R} 0 0 0 ${cx + 18} ${cy + R + 2}H${cx + R + 4}V${cy - R - 2}z"/></g>`
      + `<circle class="pic-moon-rim" cx="${cx}" cy="${cy}" r="${R}"/>`
      + `<path class="pic-meridian" d="M${cx + R + 8} ${cy}A${R + 8} ${R + 8} 0 0 1 ${cx - R - 8} ${cy}" transform="rotate(-23 ${cx} ${cy})" opacity=".0"/>`
      + `<g class="pic-flag"><path d="M${pole[0]} ${pole[1]}v-20"/><path class="pic-flag-cloth" d="M${pole[0]} ${pole[1] - 20}h13l-3 4.5 3 4.5h-13z"/><circle cx="${pole[0]}" cy="${pole[1]}" r="2.6"/></g>`
      + `<text class="pic-tag" x="${pole[0] + 17}" y="${pole[1] - 11}">South pole</text></svg>`;
  },
};

const KEY = { inside: [['radio', 'Radio'], ['cpu', 'Computer'], ['battery', 'Battery']] };
export function picture(name) {
  const f = PICS[name];
  if (!f) throw new Error(`unknown picture ${name}`);
  const key = KEY[name] ? `<figcaption class="pic-key">${KEY[name].map(([c, t]) => `<span data-key="${c}">${t}</span>`).join('')}</figcaption>` : '';
  return `<figure class="pic pic-${name}">${f()}${key}</figure>`;
}
export const pictureNames = Object.keys(PICS);
