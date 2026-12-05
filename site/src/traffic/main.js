// Traffic Control (F-82d): "Who goes first on a narrow road?" Two scenes on one stage.
//   Narrow road: two rovers reach a one-lane stretch from both ends. The visitor picks who gets there first; the page
//     shows who has the road, who waits at the line, for how long and why.
//   A landing: the ring round the landing pad closes before a lander comes down. A rover inside drives out; a rover
//     outside stops at the line.
// Every length is the scene package's (scenes/P2: its routes, its keep-out window and ring, its landing); every speed
// is the catalogue's. The times are worked out here from those (model.js), under the rules of the traffic design.
// Which road, which part of it is narrow and where the rovers start is the scene's setup, written below.
// The picture (LEAD's scene rules): on good graphics the base opens in 3D by itself (scene3d.js, a lazy chunk) and
// Play runs a film of under ten seconds. The flat map is the first paint and stays for weak graphics (with a button to
// try 3D) and when 3D fails. Under reduced motion Play cuts to the moment that matters.
import './traffic.css';
import { loadCatalog } from '../catalog.js';
import { srcAttrs, esc } from '../components/num.js';
import { PLACE } from '../scene/places.js';
import { DAY, TRIO } from '../scene/diorama.js';
import { len, along, cut, beside, crossing, circle, narrowRoad, ring, clock, minutes } from './model.js';

const BASE = import.meta.env.BASE_URL, $ = id => document.getElementById(id);
const NS = 'http://www.w3.org/2000/svg';
const el = (name, attrs = {}, ...kids) => { const e = document.createElementNS(NS, name); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); e.append(...kids); return e; };
const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const PHONE = matchMedia('(max-width: 40rem)');

// the scenes' setup
const ROVERS = [
  { id: 'LTV', name: 'Rover', colour: TRIO[0], loaded: false },    // drawn round on the flat map
  { id: 'HAUL', name: 'Hauler', colour: TRIO[2], loaded: true },   // drawn square; it carries a load
];
const ROAD = { ends: ['CONSTR', 'ISRU'], stretch: [0.36, 0.63] };   // the road, and the share of it that is narrow
const RING = { pad: 'PAD_A', inside: ['PAD_A', 'DEPOT'], outside: ['SCI_1', 'PAD_A'] };   // the rover at the pad drives out to the depot; the hauler comes in from the science site
const SRC = "Worked out in this page: a road length of the scene package (scenes/P2/routes.bin) divided by the rover's speed in lunarsim/catalog-v1.json";
const FILM_S = { road: 7.5, ring: 8.5 };
const PULL_M = 9;   // how far beside the road a waiting rover stands

const say = $('t-say'), svg = $('t-svg'), out = $('t-out'), playBtn = $('t-play'), clockEl = $('t-clock'), stageEl = $('traffic');
let G, rovers, scene = 'road', first = 0, R, Q, view = null, run = 0, played = false;

const num = (text, src = SRC) => `<span class="num"${srcAttrs('Modelled', src)}><span class="v">${esc(text)}</span></span>`;

// ---------- the model for the choice ----------
function compute() {
  R = narrowRoad({ stretch: G.road.stretch, rovers, first });
  Q = ring({ window: G.ring.window, landH: G.ring.landH, inside: { toLineM: G.ring.lineIn, speedKmh: rovers[0].speedKmh }, outside: { toLineM: G.ring.lineOut, speedKmh: rovers[1].speedKmh } });
}

// what the stage shows at film progress u (0..1); u < 0 is the scene before Play
function stateAt(u) {
  if (scene === 'road') {
    const t = Math.max(0, u) * R.end, name = i => rovers[i].name, w = R.winner, l = R.loser;
    // the rover that waits pulls off to the side of the road by its entry, so the other can pass
    const side = i => (i === l && R.wait > 0 ? PULL_M * Math.max(0, 1 - Math.abs(R.at(i, t) - G.road.stretch[i ? 1 : 0]) / 40) : 0);
    const rs = [0, 1].map(i => ({ path: G.road.pts, d: Math.max(0, Math.min(G.road.L, R.at(i, t))), back: i === 1, side: side(i), note: R.waiting(i, t) ? 'waits' : u >= 0 && i === w && t >= R.arrive[w] && t < R.clear ? 'has the road' : '', tone: R.waiting(i, t) ? 'wait' : '' }));
    const text = u < 0 ? 'Two rovers drive toward the narrow stretch, one from each end. Press Play.'
      : t < R.arrive[w] ? 'Both rovers drive toward the narrow stretch.'
      : t < R.clear ? (R.why === 'loaded' ? `Both ask at once. The ${name(w).toLowerCase()} carries a load, so it goes first.` : `The ${name(w).toLowerCase()} asked first. It has the road. The ${name(l).toLowerCase()} waits at the line.`)
      : `The road is clear. The ${name(l).toLowerCase()} drives on.`;
    return { rovers: rs, ring: 'open', lander: null, text, clock: u < 0 ? '' : clock(t) };
  }
  // the ring: the warning (0 .. 0.55), the ring closed (0.55 .. 0.65), the lander comes down (0.65 .. 1)
  const a = Math.min(1, Math.max(0, u) / 0.55), min = a * Q.noticeMin, v = r => r.speedKmh * 1000 / 60;
  const dIn = Math.min(v(rovers[0]) * min, G.ring.lineIn + 70), dOut = Math.min(v(rovers[1]) * min, G.ring.lineOut - 14);
  const stopped = u >= 0 && dOut >= G.ring.lineOut - 14;
  const state = u < 0 ? 'open' : u < 0.55 ? 'closing' : 'closed';
  const text = u < 0 ? 'A lander is due at the landing pad. Press Play to send the warning.'
    : u < 0.55 ? `Warning: the ring closes in ${minutes(Q.noticeMin)}. The rover drives out. The hauler stops at the line.`
    : u < 0.65 ? 'The ring is closed. No rover may be inside.'
    : u < 1 ? 'The lander comes down. Its engine throws dust and stones.' : `The lander is down. The ring opens again in ${minutes(Q.openMin - Q.landMin)}.`;
  return {
    rovers: [{ path: G.ring.paths[0], d: dIn, note: u >= 0 && dIn > G.ring.lineIn ? 'out in time' : '', tone: '' }, { path: G.ring.paths[1], d: dOut, note: stopped ? 'waits' : '', tone: stopped ? 'wait' : '' }],
    ring: state, lander: u < 0.65 ? null : Math.min(1, (u - 0.65) / 0.35), text,
    clock: u < 0 ? '' : u < 0.55 ? `${Math.round(min)} min since the warning` : u < 1 ? 'Ring closed' : 'Lander down',
  };
}

// ---------- the flat map ----------
let X, Y, K;
function fit(points) {
  const W = PHONE.matches ? 420 : 800, H = PHONE.matches ? 420 : 500, pad = PHONE.matches ? [44, 96, 44, 40] : [80, 84, 80, 76];   // left, top, right, bottom
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  const xs = points.map(p => p[0]), ys = points.map(p => p[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  K = Math.min((W - pad[0] - pad[2]) / (x1 - x0), (H - pad[1] - pad[3]) / (y1 - y0));
  const ox = pad[0] + (W - pad[0] - pad[2] - K * (x1 - x0)) / 2, oy = pad[1] + (H - pad[1] - pad[3] - K * (y1 - y0)) / 2;
  X = x => ox + K * (x - x0); Y = y => oy + K * (y1 - y);
}
const line = (pts, cls) => el('polyline', { class: cls, points: pts.map(p => `${X(p[0]).toFixed(1)},${Y(p[1]).toFixed(1)}`).join(' ') });
function place(name, { anchor = 'middle', dx = 0, dy = 28 } = {}) {
  const [x, y] = G.sites[name], t = el('text', { class: 't-label', x: X(x) + dx, y: Y(y) + dy, 'text-anchor': anchor });
  t.textContent = PLACE[name];
  return [el('circle', { class: 't-site', cx: X(x), cy: Y(y), r: 9 }), t];
}
function drawFlat() {
  svg.replaceChildren();
  if (scene === 'road') {
    fit(G.road.pts);
    const [mx, my] = G.road.mid, t = el('text', { class: 't-label t-narrow-label', x: X(mx), y: Y(my) - 22, 'text-anchor': 'middle' });
    t.textContent = 'Narrow road';
    svg.append(line(G.road.pts, 't-road'), line(G.road.narrow, 't-narrow'), ...G.road.narrow.filter((_, i, a) => i === 0 || i === a.length - 1).map(p => el('circle', { class: 't-stop', cx: X(p[0]), cy: Y(p[1]), r: 5 })), t, ...ROAD.ends.flatMap(n => place(n)));
  } else {
    fit([...G.ring.circle, ...G.ring.paths.flat()]);
    const [cx, cy] = G.ring.c;
    svg.append(...G.ring.paths.map(p => line(p, 't-road')), el('circle', { class: 't-ring', id: 't-ring', cx: X(cx), cy: Y(cy), r: K * G.ring.R, 'data-state': 'open' }),
      ...G.ring.sites.flatMap(n => place(n, n === RING.pad ? { dy: 30 } : n === RING.outside[0] ? { dy: -18 } : { anchor: 'end', dx: -16, dy: 5 })),   // the base and the depot lie close together: their names go to the left
      el('path', { class: 't-lander', id: 't-lander', d: 'M0 -14 L9 4 L4 4 L7 12 L-7 12 L-4 4 L-9 4 Z', visibility: 'hidden' }));
  }
  rovers.forEach((r, i) => {
    const g = el('g', { class: 't-rover', id: `t-r${i}` }, i ? el('rect', { x: -10, y: -10, width: 20, height: 20, rx: 3, fill: r.colour }) : el('circle', { r: 11, fill: r.colour }),
      el('text', { class: 't-tag', y: -18, 'text-anchor': 'middle' }));
    svg.append(g);
  });
}
function paintFlat(s) {
  s.rovers.forEach((q, i) => {
    // on the map the step aside is drawn larger than life (18 px), or it would not show
    const pt = beside(q.path, q.d, q.side ? q.side / PULL_M * 18 / K : 0, q.back), g = $(`t-r${i}`);
    g.setAttribute('transform', `translate(${X(pt[0]).toFixed(1)} ${Y(pt[1]).toFixed(1)})`);
    g.classList.toggle('wait', q.tone === 'wait');
    g.lastChild.textContent = q.note ? `${rovers[i].name}: ${q.note}` : rovers[i].name;
    g.lastChild.setAttribute('y', q.tone === 'wait' ? 30 : -18);   // the waiting rover's name goes below it, clear of the other's
  });
  if (scene === 'ring') {
    $('t-ring').dataset.state = s.ring;
    const L = $('t-lander'), [cx, cy] = G.ring.c;
    L.setAttribute('visibility', s.lander === null ? 'hidden' : 'visible');
    if (s.lander !== null) L.setAttribute('transform', `translate(${X(cx)} ${Y(cy) - 8 - (1 - s.lander) ** 2 * 150})`);
  }
}

// ---------- one frame, both views ----------
function paint(u) {
  const s = stateAt(u);
  if (view) view.draw(s);
  paintFlat(s);
  say.textContent = s.text;
  clockEl.textContent = s.clock; clockEl.hidden = !s.clock;
}

// the lines under the stage: what each rover does and why, with the times
function result() {
  const dot = r => `<i class="t-dot${r.loaded ? ' sq' : ''}" style="background:${r.colour}"></i><span class="t-name">${esc(r.name)}</span> `;
  if (scene === 'road') {
    const w = rovers[R.winner], l = rovers[R.loser];
    out.innerHTML = `<li class="win">${dot(w)}${R.why === 'loaded' ? 'asked at the same moment. It carries a load, so it goes first.' : 'asked first, so it has the road.'} It <b class="t-won">drives straight through</b>.</li>`
      + `<li>${dot(l)}stops at the line and <b>waits ${num(clock(R.wait))}</b>, until the road is clear.</li>`;
  } else {
    const KO = `scenes/P2/scene.json: keepout_windows (the window round the landing at hour ${G.ring.landH.toFixed(2)} of the run: start, end, pad, radius in km)`;
    out.innerHTML = `<li class="win">${dot(rovers[0])}is inside the ring. It needs ${num(minutes(Q.inside.outMin))} to drive out and has ${num(minutes(Q.noticeMin), 'lunarsim/atc/encounter.py: T_LEAD_S, the warning before a landing zone closes (our choice)')}.</li>`
      + `<li>${dot(rovers[1])}is outside. It stops at the line and <b>waits ${num(minutes(Q.outside.waitMin))}</b>, until the ring opens.</li>`
      + `<li><i class="t-dot ring"></i><span class="t-name">The ring</span> reaches ${num(`${G.ring.R / 1000} km`, KO)} from the pad. It stays closed for ${num(minutes(Q.closedMin), KO)}.</li>`;
  }
}

function update() {
  run++; compute(); result();
  played = false; playBtn.textContent = 'Play';
  paint(-1);
}

// the film: under ten seconds, replayable; under reduced motion it cuts to the moment that matters
function play() {
  const me = ++run, T = FILM_S[scene] * 1000;
  played = true; playBtn.textContent = 'Play it again';
  if (reduced()) { paint(scene === 'road' ? (R.arrive[R.loser] + R.clear) / 2 / R.end : 1); return; }
  const t0 = performance.now();
  const step = (dt, now = performance.now()) => {
    if (me !== run) return false;
    const u = Math.min(1, (now - t0) / T);
    paint(u);
    return u < 1;
  };
  if (view) view.animate((dt, now) => step(dt, now));
  else { const loop = () => { if (step(0)) requestAnimationFrame(loop); }; requestAnimationFrame(loop); }
}

async function setScene(name) {
  if (name === scene) return;
  scene = name;
  for (const b of document.querySelectorAll('[data-scene]')) b.setAttribute('aria-pressed', String(b.dataset.scene === scene));
  $('t-first').hidden = scene !== 'road';
  drawFlat(); update();
  if (view) { view.show(scene); paint(-1); }
}

// 3D where the graphics can take it: by itself on good graphics when motion is allowed, behind a button otherwise
async function offer3d() {
  const { detectTier } = await import('../stage/tier.js'), info = await detectTier();
  if (info.tier < 1) return;
  const go = $('t-3d');
  const start = async () => {
    go.disabled = true; go.textContent = 'Loading the base';
    try {
      const { createTrafficScene } = await import('./scene3d.js');
      const v = await createTrafficScene({ canvas: $('t-canvas'), labelsHost: $('t-labels'), tier: Math.min(2, info.tier), rovers: ROVERS, G: { road: { ...G.road, ends: ROAD.ends }, ring: G.ring } });
      await v.show(scene, { instant: true });
      view = v; stageEl.classList.add('is-3d'); $('t-canvas').classList.add('on');
      if (!played) paint(-1); else paint(1);
      new IntersectionObserver(([e]) => view.pause(!e.isIntersecting || document.hidden), { threshold: 0.05 }).observe(stageEl);
      document.addEventListener('visibilitychange', () => view.pause(document.hidden));
      if (import.meta.env.DEV) window.__traffic = { view, play, setScene };
    } catch (e) { console.error(e); }
    go.hidden = true;
  };
  if (info.tier >= 2 && !reduced()) { start(); return; }
  go.textContent = info.tier >= 2 ? 'Show it in 3D' : 'Try 3D anyway';
  go.hidden = false; go.addEventListener('click', start, { once: true });
}

async function main() {
  const { loadScene } = await import('../world/scene-data.js');   // the chunk the 3D scenes share
  const [pkg, cat] = await Promise.all([loadScene(`${BASE}scenes/${DAY.scene}/`), loadCatalog()]);
  const I = pkg.index, S = I.sites, padName = n => (n.startsWith('PAD') ? `${n}@${I.pad_standoff_km}` : n);
  const pts = r => { const o = []; for (let i = 0; i < r.n; i++) o.push([r.block[4 * i], r.block[4 * i + 1]]); return o; };
  // a road of the package between two places, either way round
  const leg = (a, b) => {
    let r = pkg.routes.find(q => q.leg === `${padName(a)}->${padName(b)}`); if (r) return pts(r);
    r = pkg.routes.find(q => q.leg === `${padName(b)}->${padName(a)}`); if (r) return pts(r).reverse();
    throw new Error(`the scene has no road from ${a} to ${b}`);
  };
  const road = leg(...ROAD.ends), L = len(road), stretch = ROAD.stretch.map(f => f * L);
  const win = I.keepout_windows.find(w => w[2] === RING.pad && DAY.t >= w[0] && DAY.t <= w[1]), land = win && I.landings.find(q => q.pad === RING.pad && q.t_h >= win[0] && q.t_h <= win[1]);
  if (!win || !land) throw new Error('the scene has no landing at its moment');
  const c = [S[RING.pad][0], S[RING.pad][1]], Rm = win[3] * 1000, paths = [leg(...RING.inside), leg(...RING.outside)];
  G = {
    sites: S,
    road: { pts: road, L, stretch, narrow: cut(road, ...stretch), mid: along(road, (stretch[0] + stretch[1]) / 2).pt },
    ring: { c, R: Rm, circle: circle(c, Rm), window: [win[0], win[1]], landH: land.t_h, paths, lineIn: crossing(paths[0], c, Rm), lineOut: crossing(paths[1], c, Rm), sites: [RING.pad, RING.inside[1], RING.outside[0], 'BASE'] },
  };
  if (G.ring.lineIn === null || G.ring.lineOut === null) throw new Error('a road of the landing scene does not cross the ring');
  rovers = ROVERS.map(r => { const e = cat.entry(r.id); return { ...r, speedKmh: e.speed_kmh.value, lengthM: e.dims.length_m.value }; });
  drawFlat(); update();
  PHONE.addEventListener('change', () => { drawFlat(); paint(played ? 1 : -1); });
  for (const b of document.querySelectorAll('[data-scene]')) b.addEventListener('click', () => setScene(b.dataset.scene));
  for (const b of document.querySelectorAll('[data-first]')) b.addEventListener('click', () => {
    first = b.dataset.first === 'same' ? 'same' : +b.dataset.first;
    for (const o of document.querySelectorAll('[data-first]')) o.setAttribute('aria-pressed', String(o === b));
    update(); play();
  });
  playBtn.addEventListener('click', play);
  if (!navigator.connection?.saveData) (window.requestIdleCallback || (f => setTimeout(f, 400)))(() => offer3d().catch(e => console.error(e)), { timeout: 2500 });
}
// ---------- "Go deeper" ----------
// one month with and without the rover network (the trace pair, a lazy chunk; it came here from the Explorer)
function openPair() {
  const go = $('atc-pair-go'); if (!go || go.disabled) return;
  go.disabled = true;
  import('../world/atc-pair.js').then(m => m.mount($('atc-pair-view'), BASE)).then(() => go.remove())
    .catch(e => { go.disabled = false; $('atc-pair-view').textContent = `The comparison could not be loaded: ${e.message}`; });
}
$('atc-pair-go').addEventListener('click', openPair);
// the twelve kinds of encounter and their player (Details depth) load when their block is opened
$('sandbox').addEventListener('toggle', () => { if ($('sandbox').open) Promise.all([import('../atc/sandbox.js'), import('../atc/atc.css')]).then(([m]) => m.mount()).catch(e => console.error(e)); }, { once: true });
// an old address or a link that names a block opens it
const want = new URLSearchParams(location.search).get('view') === 'pair' ? 'atc-pair' : location.hash.slice(1), block = want && document.getElementById(want)?.closest('details');
if (block) { block.open = true; if (block.id === 'atc-pair') openPair(); block.scrollIntoView(); }

main().catch(e => { say.textContent = `The roads could not be loaded (${e.message}).`; console.error(e); });
