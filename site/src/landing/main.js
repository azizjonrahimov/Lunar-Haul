// Landing Safety (F-84, on E60's map since 5 Dec): where a landing's throw of sand and stones can fly straight to, on
// the real ground around the base. The pad is a lamp: where its light falls, a direct path exists; the dark has none
// (never "safe": stones bounce and fall back). Three things to do on one map: move the pad (it snaps to the places E60
// worked out), play a landing day under either rule (close what the spray can reach, or everything within a kilometre),
// and look for a place to watch from. Two small choices: the throw (launch angles 0-3, 0-6, 0-12 degrees; NASA's design
// is 0-6, the default) and what stands there (2, 6 or 20 m). Data: <script id="ls-data">, lib/pages.mjs landingSafety().
import './landing.css';
import { srcAttrs, fmt, esc } from '../components/num.js';
import { PLACE } from '../scene/places.js';

const $ = id => document.getElementById(id), NS = 'http://www.w3.org/2000/svg', BASE_URL = import.meta.env.BASE_URL;
const D = JSON.parse($('ls-data').textContent), W = D.window, U = W.size / 600;   // metres per map unit
const svg = $('ls-svg'), say = $('ls-say');
const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const ASSETS = Object.keys(D.sites);
const S = { pad: D.pads.find(p => p.id === 'PAD_A'), mode: 'move', rule: 'hill', band: D.def.band, h: D.def.h, t: 0, raf: 0 };
// a packed grid (base64 bits, row 0 north) -> a function (i, j) -> lit
const grids = new Map();
const gridOf = (p, band, h) => { const k = `${p.id}|${band}|${h}`; if (!grids.has(k)) { const bin = atob(p.grids[band][h]); grids.set(k, (i, j) => { const n = j * W.n + i; return i >= 0 && j >= 0 && i < W.n && j < W.n && !!(bin.charCodeAt(n >> 3) & (128 >> (n & 7))); }); } return grids.get(k); };
const LOW = D.bands[0];
let view = null, closedSegs = [];   // the 3D view once it is up (scene3d.js), and the stretches closed under the rule now
const M = ([x, y]) => [(x - W.x0) / U, (W.y0 + W.size - y) / U];   // terrain metres -> map units, north up

const node = (tag, attrs = {}, parent = svg) => { const e = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); parent.append(e); return e; };
const listWords = a => a.length < 2 ? a.join('') : `${a.slice(0, -1).join(', ')} and ${a.at(-1)}`;

// ---------- the map, drawn once; the pad's light and the moving parts change ----------
const hill = node('image', { href: `${BASE_URL}terrain/hero/hillshade_20m.png`, x: -W.x0 / U, y: (W.y0 + W.size - 16000) / U, width: 16000 / U, height: 16000 / U, preserveAspectRatio: 'none', class: 'ls-hill' });
const light = node('image', { x: 0, y: 0, width: 600, height: 600, preserveAspectRatio: 'none', class: 'ls-light' });
node('path', { d: 'M-3000 -3000H3600V3600H-3000Z M0 0V600H600V0Z', 'fill-rule': 'evenodd', class: 'ls-outside' });   // beyond the map: dimmed
const roadsG = node('g', { class: 'ls-roads' }), closedG = node('g', { class: 'ls-closed' });
const SEGS = [], seen = new Set();
for (const pts of D.roads) for (let i = 1; i < pts.length; i++) {
  const a = pts[i - 1], b = pts[i], k = [a, b].map(p => p.map(Math.round).join(',')).sort().join('|');
  if (!seen.has(k)) { seen.add(k); SEGS.push([a, b]); }
}
node('path', { d: SEGS.map(([a, b]) => `M${M(a).join(' ')}L${M(b).join(' ')}`).join('') }, roadsG);
const ghosts = node('g', { class: 'ls-ghosts' });
for (const p of D.pads) node('circle', { cx: M(p.xy_m)[0], cy: M(p.xy_m)[1], r: 7 }, ghosts);
for (const xy of D.offMap) { const [x, y] = M(xy); node('circle', { cx: Math.min(592, Math.max(8, x)), cy: Math.min(592, Math.max(8, y)), r: 6, class: 'off' }, ghosts); }
const sitesG = node('g', { class: 'ls-sites' }), siteEl = {};
for (const a of ASSETS) {
  const [x, y] = M(D.sites[a]), g = node('g', { transform: `translate(${x} ${y})` }, sitesG);
  node('rect', { x: -7, y: -7, width: 14, height: 14, rx: 2 }, g);
  node('text', { y: 24, 'text-anchor': x > 530 ? 'end' : x < 70 ? 'start' : 'middle', x: x > 530 ? 8 : x < 70 ? -8 : 0 }, g).textContent = PLACE[a];   // names near an edge stay on the map
  siteEl[a] = g;
}
const watchG = node('g', { class: 'ls-watch' });
const roversG = node('g', { class: 'ls-rovers' });
const kmRing = node('circle', { r: 1000 / U, class: 'ls-km' });   // the kilometre rule's circle
const padG = node('g', { class: 'ls-pad', tabindex: '0', role: 'button', 'aria-label': 'The pad. Drag it, or press the arrow keys, to try another place.' });
node('circle', { r: 30, class: 'glow' }, padG); node('circle', { r: 13, class: 'ring' }, padG);
const lander = node('path', { d: 'M-7 -14h14l3 10h-20z M-10 -4l-5 6 M10 -4l5 6', class: 'ls-lander' }, padG);

// lit ground a warm tint, the rest darkened; drawn small, then scaled up with a blur so the 60 m cells read as light.
// The 3D view gets its own copy: lighter on the dark side, so the sunlit relief still shows through it.
function lightCanvas(on, off) {
  const n = W.n, c = document.createElement('canvas'); c.width = c.height = n;
  const g = c.getContext('2d'), img = g.createImageData(n, n);
  const lit = gridOf(S.pad, S.band, S.h);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) img.data.set(lit(i, j) ? on : off, (j * n + i) * 4);
  g.putImageData(img, 0, 0);
  const big = document.createElement('canvas'); big.width = big.height = n * 8;
  const b = big.getContext('2d'); b.imageSmoothingEnabled = true; b.imageSmoothingQuality = 'high'; b.filter = 'blur(6px)';
  b.drawImage(c, 0, 0, big.width, big.height);
  return big;
}
function paintLight() {
  light.setAttribute('href', lightCanvas([255, 170, 80, 105], [4, 7, 14, 165]).toDataURL());
  view?.setLight(lightCanvas([255, 150, 60, 58], [6, 10, 24, 125]));
}
// roads close for a 2 m rover (the file's road numbers are for one), whatever stands at the sites
const thrown = ([x, y]) => gridOf(S.pad, S.band, D.heights[0])(Math.floor((x - W.x0) / W.size * W.n), Math.floor((W.y0 + W.size - y) / W.size * W.n));

function closedRoads(rule) {
  closedG.replaceChildren();
  let d = ''; closedSegs = [];
  for (const [a, b] of SEGS) {
    const mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
    if (rule === 'hill' ? thrown(mid) : Math.hypot(mid[0] - S.pad.xy_m[0], mid[1] - S.pad.xy_m[1]) < 1000) { d += `M${M(a).join(' ')}L${M(b).join(' ')}`; closedSegs.push([a, b]); }
  }
  node('path', { d }, closedG);
}

// ---------- words and numbers ----------
function strip() {
  const src = what => srcAttrs('Modelled', `${D.src}. ${what}`);
  const R = S.pad.roads[S.band], share = S.pad.share?.[S.band]?.[S.h];
  const road = (rule, dt, what) => `<div class="${S.rule === rule ? 'on' : ''}"><dt>${dt}</dt><dd><span class="num"${src(`pads[${S.pad.id}].roads_closed_km_by_band["${S.band}"].${rule}: ${what}`)}><span class="v">${fmt(R[rule], 1)}</span><span class="u"> km</span></span></dd></div>`;
  $('ls-strip').innerHTML =
    road('hill', 'Road closed: what the spray can reach', `road of the whole network with a direct path for a 2 m rover, launch angles ${S.band} degrees.`)
    + road('km', 'Road closed: everything within a kilometre', 'road of the whole network within 1,000 m of the pad.')
    + (share == null ? '' : `<div><dt>Ground within 1 km the spray cannot reach</dt><dd><span class="num"${src(`pads[${S.pad.id}].share_no_direct_path_within_1000m["${S.band}"]["${S.h}"]: share of the 20 m cells within 1,000 m of the pad with no direct path for something ${S.h} m tall, launch angles ${S.band} degrees.`)}><span class="v">${fmt(share * 100, share > 0 && share < 0.01 ? 1 : 0)}</span><span class="u"> %</span></span></dd></div>`);
}
function words() {
  if (S.mode === 'move') {
    const hit = ASSETS.filter(a => S.pad.assets[S.band][a]).map(a => PLACE[a].toLowerCase());
    const how = view ? 'Click or tap near a ring to move the pad.' : 'Drag the pad to try another place.';   // the 3D view picks, the map drags
    say.innerHTML = hit.length ? `<b>From this pad,</b> a straight throw reaches the ${esc(listWords(hit))}. ${how}`
      : `<b>From this pad,</b> no straight throw reaches a building. ${how}`;
  } else if (S.mode === 'day') {
    const none = S.pad.shelters[S.band] === 0, stuck = S.pad.rovers[S.band].some(r => !r.hill);
    const how = none ? 'At this throw no road near the pad is out of reach.' : stuck ? 'Near this pad there is hardly any dark road, so some rovers drive away by distance.' : 'Rovers drive to the nearest dark spot.';
    if (S.t === 0) say.innerHTML = S.rule === 'hill' ? `<b>Close what the spray can reach:</b> every road in the light closes. ${how} Press play.` : '<b>Close everything within a kilometre:</b> every road near the pad closes. Rovers drive a kilometre out. Press play.';
  } else {
    const low = S.band !== LOW && S.pad.watchN[LOW] > 0;
    say.innerHTML = S.pad.watchN[S.band] > 0 ? '<b>Places to watch from:</b> a rover at an eye can see the lander, and no straight throw reaches it.'
      : `<b>No place to watch from</b> near this pad at this throw: everywhere that sees the lander is in reach of the spray.${low ? ' The rings would work only if no stone left above 3 degrees.' : ''}`;
  }
}

// ---------- the three things to do ----------
// where the rovers are now: [x, y, heading] in terrain metres (none outside landing day)
function roverAt(k = S.mode === 'day' ? S.t : 0) {
  if (S.mode !== 'day') return [];
  return S.pad.rovers[S.band].map(r => {
    const path = r[S.rule] || r.km || [r.at], f = Math.min(1, k / 0.35), a = along(path, f), b = along(path, Math.min(1, f + 0.02));
    return [a[0], a[1], Math.atan2(b[0] - a[0], b[1] - a[1]) * 180 / Math.PI];
  });
}
function rovers() {
  roversG.replaceChildren();
  for (const r of roverAt()) { const [x, y] = M(r), g = node('g', { transform: `translate(${x} ${y})` }, roversG); node('rect', { x: -6, y: -4, width: 12, height: 8, rx: 2 }, g); }
}
function along(path, f) {
  if (path.length < 2) return path[0];
  const L = []; let tot = 0;
  for (let i = 1; i < path.length; i++) { const d = Math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]); L.push(d); tot += d; }
  let s = f * tot;
  for (let i = 0; i < L.length; i++) { if (s <= L[i]) { const q = L[i] ? s / L[i] : 0; return [path[i][0] + (path[i + 1][0] - path[i][0]) * q, path[i][1] + (path[i + 1][1] - path[i][1]) * q]; } s -= L[i]; }
  return path.at(-1);
}
function watch() {
  watchG.replaceChildren();
  if (S.mode !== 'watch') return;
  // the watch places at this throw (an eye each, the nearest with its sight line); with none, the low throw's as rings
  const here = S.pad.watch[S.band], pts = here.length ? here : S.band !== LOW ? S.pad.watch[LOW] : [], [px, py] = M(S.pad.xy_m);
  pts.forEach((q, i) => {
    const [x, y] = M(q);
    if (!here.length) { node('circle', { cx: x, cy: y, r: 6, class: 'ring-only' }, watchG); return; }
    if (i === 0) node('line', { x1: x, y1: y, x2: px, y2: py, class: 'sight' }, watchG);
    const g = node('g', { transform: `translate(${x} ${y})` }, watchG);
    node('circle', { r: i ? 5 : 9 }, g); if (!i) node('path', { d: 'M-5 0q5 -5 10 0q-5 5 -10 0z', class: 'eye' }, g);
  });
  if (!here.length && pts.length) { const [x, y] = M(pts[0]); node('text', { x, y: y - 12, 'text-anchor': 'middle', class: 'ring-label' }, watchG).textContent = 'only at a low throw'; }
}
function draw() {
  const [x, y] = M(S.pad.xy_m);
  padG.setAttribute('transform', `translate(${x} ${y})`);
  kmRing.setAttribute('cx', x); kmRing.setAttribute('cy', y); kmRing.style.display = S.mode === 'day' && S.rule === 'km' ? '' : 'none';
  lander.setAttribute('transform', S.mode === 'day' && S.t > 0 && S.t < 0.55 ? `translate(0 ${-60 * (1 - Math.min(1, Math.max(0, (S.t - 0.35) / 0.2)))})` : '');
  for (const a of ASSETS) siteEl[a].classList.toggle('hit', !!S.pad.assets[S.band][a]);
  const roadsShut = S.mode === 'day' && S.t > 0 && S.t < 0.85;
  closedG.style.display = roadsShut || (S.mode === 'day' && S.t === 0) ? '' : 'none';
  ghosts.style.display = S.mode === 'move' ? '' : 'none';
  rovers(); watch(); strip(); words();
  if (view) {   // the 3D view draws the same state
    const here = S.pad.watch[S.band], low = S.band !== LOW ? S.pad.watch[LOW] : [], w = S.mode === 'watch' ? (here.length ? here : low) : [];
    const k = S.mode === 'day' && S.t > 0 && S.t < 0.55 ? 1 - Math.min(1, Math.max(0, (S.t - 0.35) / 0.2)) : 0;
    view.draw({ pad: S.pad.xy_m, lift: 260 * k, rovers: roverAt(), closed: closedG.style.display === 'none' ? null : closedSegs, km: S.mode === 'day' && S.rule === 'km',
      ghosts: S.mode === 'move', watch: w, ringsOnly: S.mode === 'watch' && !here.length, sight: S.mode === 'watch' && here.length ? here[0] : null,
      hit: Object.fromEntries(ASSETS.map(a => [a, !!S.pad.assets[S.band][a]])) });
  }
}
function setPad(p) { if (p === S.pad) return; stop(); S.pad = p; paintLight(); closedRoads(S.rule); draw(); }

// play: rovers drive out of the throw (0 to 0.35), the lander comes down (to 0.55), the dust settles, roads reopen (0.85)
const STEPS = [[0.35, 'Rovers drive to where they wait.'], [0.55, '<b>Touchdown.</b> The engine throws sand and stones.'], [0.85, 'The spray has settled. Waiting a little longer.'], [1.01, '<b>Roads open again.</b> Rovers go back to work.']];
function stop() { cancelAnimationFrame(S.raf); S.raf = 0; S.t = 0; $('ls-play').textContent = 'Play landing day'; }
function play() {
  if (S.raf) { stop(); draw(); return; }
  if (reduced()) { S.t = 1; draw(); say.innerHTML = 'Rovers waited, the lander came down, and the roads opened again.'; return; }
  const t0 = performance.now(), ms = 9000; $('ls-play').textContent = 'Stop';
  const tick = now => {
    S.t = Math.min(1, (now - t0) / ms); draw();
    say.innerHTML = STEPS.find(s => S.t < s[0])[1] + `<span class="ls-bar" style="--k:${S.t.toFixed(3)}"></span>`;
    S.raf = S.t < 1 ? requestAnimationFrame(tick) : 0;
    if (!S.raf) $('ls-play').textContent = 'Play again';
  };
  S.raf = requestAnimationFrame(tick);
}

// controls
for (const b of document.querySelectorAll('[data-mode]')) b.addEventListener('click', () => {
  stop(); S.mode = b.dataset.mode;
  for (const o of document.querySelectorAll('[data-mode]')) o.setAttribute('aria-pressed', String(o === b));
  $('ls-day').hidden = S.mode !== 'day'; draw();
});
for (const b of document.querySelectorAll('[data-rule]')) b.addEventListener('click', () => {
  stop(); S.rule = b.dataset.rule;
  for (const o of document.querySelectorAll('[data-rule]')) o.setAttribute('aria-pressed', String(o === b));
  closedRoads(S.rule); draw();
});
$('ls-play').addEventListener('click', play);
// the two small choices: how steep the throw, and what stands there (only what the file holds is offered)
const bandSel = $('ls-band'), hSel = $('ls-h');
for (const o of [...bandSel.options]) if (!D.bands.includes(o.value)) o.remove();
for (const o of [...hSel.options]) if (!D.heights.includes(o.value)) o.remove();
bandSel.value = S.band; hSel.value = S.h;
bandSel.addEventListener('change', () => { stop(); S.band = bandSel.value; paintLight(); closedRoads(S.rule); draw(); });
hSel.addEventListener('change', () => { S.h = hSel.value; paintLight(); draw(); });
if (D.mock) $('ls-tag').hidden = false;   // the dev server's sketch says what it is

// drag the pad: it snaps to the nearest place a pad can stand
const toMap = e => { const pt = svg.createSVGPoint(); pt.x = e.clientX; pt.y = e.clientY; const q = pt.matrixTransform(svg.getScreenCTM().inverse()); return [W.x0 + q.x * U, W.y0 + W.size - q.y * U]; };
const nearest = xy => D.pads.reduce((b, p) => Math.hypot(p.xy_m[0] - xy[0], p.xy_m[1] - xy[1]) < Math.hypot(b.xy_m[0] - xy[0], b.xy_m[1] - xy[1]) ? p : b);
let dragging = false;
padG.addEventListener('pointerdown', e => { if (S.mode !== 'move') return; dragging = true; padG.setPointerCapture(e.pointerId); e.preventDefault(); });
padG.addEventListener('pointermove', e => { if (dragging) setPad(nearest(toMap(e))); });
padG.addEventListener('pointerup', () => { dragging = false; });
ghosts.addEventListener('click', e => { if (S.mode === 'move') setPad(nearest(toMap(e))); });
padG.addEventListener('keydown', e => {
  const dir = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }[e.key];
  if (!dir) return;
  e.preventDefault();
  // the nearest pad that lies more in that direction than across it
  const [x, y] = S.pad.xy_m, next = D.pads.filter(p => p !== S.pad).map(p => ({ p, dx: p.xy_m[0] - x, dy: p.xy_m[1] - y }))
    .filter(o => o.dx * dir[0] + o.dy * dir[1] > Math.abs(o.dx * dir[1]) + Math.abs(o.dy * dir[0]) - 1)
    .sort((a, b) => Math.hypot(a.dx, a.dy) - Math.hypot(b.dx, b.dy))[0];
  if (next) setPad(next.p);
});
paintLight(); closedRoads(S.rule); draw();

// 3D where the graphics can take it (LEAD's scene rules): by itself on good graphics when motion is allowed, behind a
// button otherwise. The flat map stays underneath and comes back if the 3D view fails.
const stageEl = $('ls-stage');
async function offer3d() {
  const { detectTier } = await import('../stage/tier.js'), info = await detectTier();
  if (info.tier < 1) return;
  const go = $('ls-3d');
  const start = async () => {
    go.disabled = true; go.textContent = 'Loading the ground';
    try {
      const { createLandingScene } = await import('./scene3d.js');
      view = await createLandingScene({ canvas: $('ls-canvas'), labelsHost: $('ls-labels'), tier: Math.min(2, info.tier), D,
        onPick: xy => { if (S.mode === 'move') setPad(nearest(xy)); } });
      stageEl.classList.add('is-3d'); $('ls-canvas').classList.add('on');
      paintLight(); draw();
      new IntersectionObserver(([e]) => view.pause(!e.isIntersecting || document.hidden), { threshold: 0.05 }).observe(stageEl);
      document.addEventListener('visibilitychange', () => view.pause(document.hidden));
      if (import.meta.env.DEV) window.__ls = { view, S };
    } catch (e) { console.error(e); view = null; stageEl.classList.remove('is-3d'); }
    go.hidden = true;
  };
  if (info.tier >= 2 && !reduced()) { start(); return; }
  go.textContent = info.tier >= 2 ? 'Show it in 3D' : 'Try 3D anyway';
  go.hidden = false; go.addEventListener('click', start, { once: true });
}
if (!navigator.connection?.saveData) (window.requestIdleCallback || (f => setTimeout(f, 400)))(() => offer3d().catch(e => console.error(e)), { timeout: 2500 });
hill.addEventListener('error', () => console.error('Landing Safety: the hill shading did not load'));
