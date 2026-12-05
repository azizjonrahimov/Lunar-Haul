// Landing Safety (F-84): where a landing's low throw of sand and stones can reach, on the real ground around the base.
// The pad is a lamp: where its light falls, a straight throw reaches; the dark is out of the straight throw (never
// "safe": stones bounce and fall back). Three things to do on one map: move the pad (it snaps to the places a pad can
// stand, each worked out in advance), play a landing day under either rule (a kilometre away, or behind the hill), and
// find where a rover can watch from. The data is in the page (<script id="ls-data">, lib/pages.mjs landingSafety()).
import './landing.css';
import { srcAttrs, fmt, esc } from '../components/num.js';
import { PLACE } from '../scene/places.js';

const $ = id => document.getElementById(id), NS = 'http://www.w3.org/2000/svg', BASE_URL = import.meta.env.BASE_URL;
const D = JSON.parse($('ls-data').textContent), W = D.window, U = W.size / 600;   // metres per map unit
const svg = $('ls-svg'), say = $('ls-say');
const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const ASSETS = Object.keys(D.asset_heights_m);
const S = { pad: D.pads.find(p => p.id === 'PAD_A'), mode: 'move', rule: 'hill', t: 0, raf: 0 };
const M = ([x, y]) => [(x - W.x0) / U, (W.y0 + W.size - y) / U];   // terrain metres -> map units, north up

const node = (tag, attrs = {}, parent = svg) => { const e = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); parent.append(e); return e; };
const listWords = a => a.length < 2 ? a.join('') : `${a.slice(0, -1).join(', ')} and ${a.at(-1)}`;

// ---------- the map, drawn once; the pad's light and the moving parts change ----------
const hill = node('image', { href: `${BASE_URL}terrain/hero/hillshade_20m.png`, x: -W.x0 / U, y: (W.y0 + W.size - 16000) / U, width: 16000 / U, height: 16000 / U, preserveAspectRatio: 'none', class: 'ls-hill' });
const light = node('image', { x: 0, y: 0, width: 600, height: 600, preserveAspectRatio: 'none', class: 'ls-light' });
node('path', { d: 'M-3000 -3000H3600V3600H-3000Z M0 0V600H600V0Z', 'fill-rule': 'evenodd', class: 'ls-outside' });   // beyond the map: dimmed
const roadsG = node('g', { class: 'ls-roads' }), closedG = node('g', { class: 'ls-closed' });
for (const pts of D.roads) node('polyline', { points: pts.map(p => M(p).join(',')).join(' ') }, roadsG);
const ghosts = node('g', { class: 'ls-ghosts' });
for (const p of D.pads) node('circle', { cx: M(p.xy_m)[0], cy: M(p.xy_m)[1], r: 7 }, ghosts);
const sitesG = node('g', { class: 'ls-sites' }), siteEl = {};
for (const a of ASSETS) {
  const [x, y] = M(D.sites[a]), g = node('g', { transform: `translate(${x} ${y})` }, sitesG);
  node('rect', { x: -7, y: -7, width: 14, height: 14, rx: 2 }, g);
  node('text', { y: 24, 'text-anchor': 'middle' }, g).textContent = PLACE[a];
  siteEl[a] = g;
}
const watchG = node('g', { class: 'ls-watch' });
const roversG = node('g', { class: 'ls-rovers' });
const kmRing = node('circle', { r: 1000 / U, class: 'ls-km' });   // the kilometre rule's circle
const padG = node('g', { class: 'ls-pad', tabindex: '0', role: 'button', 'aria-label': 'The pad. Drag it, or press the arrow keys, to try another place.' });
node('circle', { r: 30, class: 'glow' }, padG); node('circle', { r: 13, class: 'ring' }, padG);
const lander = node('path', { d: 'M-7 -14h14l3 10h-20z M-10 -4l-5 6 M10 -4l5 6', class: 'ls-lander' }, padG);

function paintLight() {
  // lit ground a warm tint, the rest darkened; drawn small, then scaled up with a blur so the 50 m cells read as light
  const n = W.n, c = document.createElement('canvas'); c.width = c.height = n;
  const g = c.getContext('2d'), img = g.createImageData(n, n);
  S.pad.grid.forEach((row, j) => { for (let i = 0; i < n; i++) img.data.set(row[i] === '1' ? [255, 170, 80, 105] : [4, 7, 14, 165], (j * n + i) * 4); });
  g.putImageData(img, 0, 0);
  const big = document.createElement('canvas'); big.width = big.height = n * 8;
  const b = big.getContext('2d'); b.imageSmoothingEnabled = true; b.imageSmoothingQuality = 'high'; b.filter = 'blur(6px)';
  b.drawImage(c, 0, 0, big.width, big.height);
  light.setAttribute('href', big.toDataURL());
}
const thrown = ([x, y]) => { const i = Math.floor((x - W.x0) / W.size * W.n), j = Math.floor((W.y0 + W.size - y) / W.size * W.n); return S.pad.grid[j]?.[i] === '1'; };

function closedRoads(rule) {
  closedG.replaceChildren();
  for (const pts of D.roads) for (let i = 1; i < pts.length; i++) {
    const a = pts[i - 1], b = pts[i], mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
    const shut = rule === 'hill' ? thrown(mid) : Math.hypot(mid[0] - S.pad.xy_m[0], mid[1] - S.pad.xy_m[1]) < 1000;
    if (shut) node('line', { x1: M(a)[0], y1: M(a)[1], x2: M(b)[0], y2: M(b)[1] }, closedG);
  }
}

// ---------- words and numbers ----------
function strip() {
  const src = what => srcAttrs('Modelled', `${D.src}. ${what}`);
  const km = S.pad.roads_closed_km[S.rule];
  $('ls-strip').innerHTML =
    `<div><dt>Pad to home base</dt><dd><span class="num"${src('Straight line from the pad to the home base.')}><span class="v">${fmt(S.pad.pad_to_base_m / 1000, 1)}</span><span class="u"> km</span></span></dd></div>`
    + `<div><dt>Road closed on landing day</dt><dd><span class="num"${src(S.rule === 'hill' ? 'Road in the light of this pad.' : 'Road within 1 km of this pad.')}><span class="v">${fmt(km, 1)}</span><span class="u"> km</span></span></dd></div>`;
}
function words() {
  if (S.mode === 'move') {
    const hit = ASSETS.filter(a => S.pad.assets_in_throw[a]).map(a => PLACE[a].toLowerCase());
    say.innerHTML = hit.length ? `<b>From this pad,</b> a straight throw reaches the ${esc(listWords(hit))}. Drag the pad to try another place.`
      : `<b>From this pad,</b> no straight throw reaches a building. Drag the pad to try another place.`;
  } else if (S.mode === 'day') {
    if (S.t === 0) say.innerHTML = S.rule === 'hill' ? '<b>Close what the spray can reach:</b> only roads in the light close. Rovers drive to the nearest dark spot. Press play.' : '<b>Close everything within a kilometre:</b> every road near the pad closes. Rovers drive a kilometre out. Press play.';
  } else {
    say.innerHTML = S.pad.watch_xy_m ? '<b>A place to watch from:</b> a rover here can see the pad, and no straight throw reaches it.' : '<b>No place to watch from</b> near this pad: everywhere that sees the pad is in reach of the spray.';
  }
}

// ---------- the three things to do ----------
function rovers(k = S.mode === 'day' ? S.t : 0) {
  roversG.replaceChildren();
  if (S.mode !== 'day') return;
  for (const r of S.pad.rovers) {
    const path = r[S.rule] || [r.at], at = along(path, Math.min(1, k / 0.35));
    const [x, y] = M(at), g = node('g', { transform: `translate(${x} ${y})` }, roversG);
    node('rect', { x: -6, y: -4, width: 12, height: 8, rx: 2 }, g);
  }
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
  if (S.mode !== 'watch' || !S.pad.watch_xy_m) return;
  const [x, y] = M(S.pad.watch_xy_m), [px, py] = M(S.pad.xy_m);
  node('line', { x1: x, y1: y, x2: px, y2: py, class: 'sight' }, watchG);
  const g = node('g', { transform: `translate(${x} ${y})` }, watchG);
  node('circle', { r: 9 }, g); node('path', { d: 'M-5 0q5 -5 10 0q-5 5 -10 0z', class: 'eye' }, g);
}
function draw() {
  const [x, y] = M(S.pad.xy_m);
  padG.setAttribute('transform', `translate(${x} ${y})`);
  kmRing.setAttribute('cx', x); kmRing.setAttribute('cy', y); kmRing.style.display = S.mode === 'day' && S.rule === 'km' ? '' : 'none';
  lander.setAttribute('transform', S.mode === 'day' && S.t > 0 && S.t < 0.55 ? `translate(0 ${-60 * (1 - Math.min(1, Math.max(0, (S.t - 0.35) / 0.2)))})` : '');
  for (const a of ASSETS) siteEl[a].classList.toggle('hit', !!S.pad.assets_in_throw[a]);
  const roadsShut = S.mode === 'day' && S.t > 0 && S.t < 0.85;
  closedG.style.display = roadsShut || (S.mode === 'day' && S.t === 0) ? '' : 'none';
  ghosts.style.display = S.mode === 'move' ? '' : 'none';
  rovers(); watch(); strip(); words();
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
hill.addEventListener('error', () => console.error('Landing Safety: the hill shading did not load'));
