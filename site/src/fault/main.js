// Fault Detection (F-82d): "Is that rover where it says it is?" One scene: two rovers stand near the home base. The
// hauler's reported place drifts away from it at a speed the visitor sets. The other rover measures the real distance
// by radio, compares it with the report, and raises a flag when the two differ by more than the limit.
// What is data: the road and the two places on it (scenes/P2 routes), the noise figures and the limit of the check,
// the range of drift speeds and the ten minutes the scene watches for (model.js names each file; a test compares).
// What is the scene's setup: that both rovers stand still and have just fixed their place, and that the drift points
// straight away from the checking rover (a drift to the side shows later; the text under "Go deeper" says so).
// The page shows the expected course without the random noise; model.js says why.
// The picture (LEAD's scene rules): on good graphics the base opens in 3D by itself (scene3d.js, a lazy chunk); the flat
// top view is the first paint and the fallback. The film runs under ten seconds; under reduced motion it cuts to its end.
import './fault.css';
import { srcAttrs, esc } from '../components/num.js';
import { PLACE } from '../scene/places.js';
import { DAY, TRIO } from '../scene/diorama.js';
import { along, len } from '../traffic/model.js';
import { watch, speedAt, clock, cm, WATCH_S } from './model.js';

const BASE = import.meta.env.BASE_URL, $ = id => document.getElementById(id);
const NS = 'http://www.w3.org/2000/svg';
const el = (name, attrs = {}, ...kids) => { const e = document.createElementNS(NS, name); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); e.append(...kids); return e; };
const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const PHONE = matchMedia('(max-width: 40rem)');

// the scene: on the road from the home base to the building site, the checking rover near one end, the hauler near the other
// (65 m apart on the straight middle of that road: near enough for the short-range radio, and for the drift to be seen)
const ROAD = ['BASE', 'CONSTR'], AT_M = { checker: 120, hauler: 185 };
const CAST = { checker: { id: 'LTV', name: 'Mid-size rover', colour: TRIO[1] }, hauler: { id: 'HAUL', name: 'Heavy hauler', colour: TRIO[2] } };
const FILM_S = 6.5;
const SRC = { limit: 'results/E56_integrity.json: thresholds_from_validation.chi2_step.day (one false alarm a day for each pair of rovers) and params (ranging noise, position error, report noise): the limit on the misfit, worked out in this page',
  range: 'scenes/P2 routes: the two places on the road from the home base to the building site', flag: 'Worked out in this page: the first second at which the drift alone takes the misfit over the limit (no random noise; reports come once a second)' };

const say = $('f-say'), svg = $('f-svg'), out = $('f-out'), playBtn = $('f-play'), slider = $('f-speed'), speedOut = $('f-speed-out'), clockEl = $('f-clock'), stageEl = $('fault');
let G, W, speed = speedAt(+slider.value), view = null, run = 0, played = false;

const num = (text, src) => `<span class="num"${srcAttrs('Modelled', src)}><span class="v">${esc(text)}</span></span>`;
const m = v => `${Math.round(v)} m`;

function compute() { W = watch({ A: G.A, B: G.B, u: G.u, speed }); }

// what the stage shows at film progress u (0..1); u < 0 is the scene before Start
function stateAt(u) {
  const t = u < 0 ? 0 : u * W.endS, off = W.offAt(t), flag = u >= 0 && W.flagged(t), done = u >= 1;
  const text = u < 0 ? 'The hauler stands still. Press Start the drift, and its report will slide away from it.'
    : flag ? `Flag raised after ${clock(W.flagS)}. The report was ${m(W.offAt(W.flagS))} off.`
    : done ? `Ten minutes pass and no flag. The report is ${m(off)} off, and nobody has noticed.`
    : `The report is ${m(off)} off. The checking rover compares it with the real distance.`;
  return { t, off, flag, started: u >= 0, text, clock: u < 0 ? '' : `${clock(t)} · off by ${m(off)}` };
}

// ---------- the flat top view: the map turned so the line between the two rovers runs left to right ----------
let X, Y;
function drawFlat() {
  svg.replaceChildren();
  const ph = PHONE.matches, Hh = ph ? stageEl.clientHeight || 300 : 500, Wd = Math.round(Hh * (stageEl.clientWidth / stageEl.clientHeight || 1.6));
  svg.setAttribute('viewBox', `0 0 ${Wd} ${Hh}`);
  const pad = ph ? 40 : 230, k = (Wd - 2 * pad) / (G.range + W.flagOffM * 1.9), cy = Hh * (ph ? 0.55 : 0.52);
  // map metres to the turned picture: s along the line from the checker, w to its left
  const turn = p => { const dx = p[0] - G.A[0], dy = p[1] - G.A[1]; return [dx * G.u[0] + dy * G.u[1], -dx * G.u[1] + dy * G.u[0]]; };
  X = s => pad + k * s; Y = w => cy - k * w;
  const P = p => { const [s, w] = turn(p); return [X(s), Y(w)]; };
  const text = (x, y, t, cls = '', anchor = 'middle') => { const e = el('text', { class: `f-label ${cls}`, x, y, 'text-anchor': anchor }); e.textContent = t; return e; };
  const a = P(G.A), b = P(G.B), fl = X(G.range + W.flagOffM);
  svg.append(el('polyline', { class: 'f-road', points: G.road.map(q => P(q).map(v => v.toFixed(1)).join(',')).join(' ') }));
  // the two places the road joins lie outside this close view: the road's ends carry their names
  svg.append(text(ph ? 8 : 20, cy + (ph ? 54 : 26), `← ${PLACE[ROAD[0]]}`, 'dim', 'start'), text(Wd - (ph ? 8 : 20), cy + (ph ? 54 : 26), `${PLACE[ROAD[1]]} →`, 'dim', 'end'));
  svg.append(el('line', { class: 'f-true', x1: a[0], y1: a[1], x2: b[0], y2: b[1] }), text((a[0] + b[0]) / 2, a[1] + 26, `Real distance: ${m(G.range)}`, 'dim'),
    el('line', { class: 'f-line', id: 'f-line', x1: fl, y1: cy - 34, x2: fl, y2: cy + 34 }), text(fl, cy - 44, 'Flag line', 'line'),
    el('line', { class: 'f-off', id: 'f-off', x1: b[0], y1: b[1], x2: b[0], y2: b[1] }),
    el('circle', { class: 'f-rover', cx: a[0], cy: a[1], r: 11, fill: CAST.checker.colour }), text(a[0], a[1] - 22, CAST.checker.name, '', ph ? 'start' : 'middle'),
    el('circle', { class: 'f-rover', cx: b[0], cy: b[1], r: 11, fill: CAST.hauler.colour }), text(b[0], b[1] - 22, CAST.hauler.name),
    el('circle', { class: 'f-ghost', id: 'f-ghost', cx: b[0], cy: b[1], r: 13 }), text(b[0], b[1] + 38, 'Its report', 'report'),
    el('path', { class: 'f-flag', id: 'f-flag', d: 'M0 0 V-26 L16 -20 L0 -14', transform: `translate(${a[0].toFixed(1)} ${(a[1] - 42).toFixed(1)})` }));
  G.bx = b[0]; G.k = k;
}
function paintFlat(s) {
  const x = G.bx + G.k * s.off, ghost = $('f-ghost'), off = $('f-off');
  ghost.setAttribute('cx', x); ghost.nextSibling.setAttribute('x', x); off.setAttribute('x2', x);
  ghost.classList.toggle('is-flag', s.flag); off.classList.toggle('is-flag', s.flag);
  $('f-flag').style.visibility = s.flag ? 'visible' : 'hidden';
}

// ---------- one frame, both views ----------
function paint(u) {
  const s = stateAt(u);
  if (view) view.draw(s);
  paintFlat(s);
  say.textContent = s.text;
  clockEl.hidden = !s.started; clockEl.textContent = s.clock; clockEl.classList.toggle('is-flag', s.flag);
}

// the lines under the stage
function result() {
  out.innerHTML = `<li><span class="f-name">The drift:</span> the report slides ${esc(cm(speed))} further off each second.</li>`
    + `<li class="${W.flagS ? 'win' : ''}"><span class="f-name">The flag:</span> ${W.flagS ? `after ${num(clock(W.flagS), SRC.flag)}, when the report is ${num(m(W.offAt(W.flagS)), SRC.flag)} off.` : `none in ${clock(WATCH_S)}. The report ends ${num(m(W.offAt(WATCH_S)), SRC.flag)} off.`}</li>`
    + `<li><span class="f-name">The limit:</span> ${num(m(W.limitM), SRC.limit)}. Radio is noisy, so a tighter limit would raise false alarms.</li>`;
}

function update() {
  run++; compute(); result();
  played = false; playBtn.textContent = 'Start the drift';
  speedOut.textContent = `${cm(speed)} each second`;
  slider.setAttribute('aria-valuetext', `${cm(speed)} each second`);
  paint(-1);
}

function play() {
  const me = ++run, T = FILM_S * 1000;
  played = true; playBtn.textContent = 'Play it again';
  if (reduced()) { paint(1); return; }
  const t0 = performance.now();
  const step = (dt, now = performance.now()) => { if (me !== run) return false; const u = Math.min(1, (now - t0) / T); paint(u); return u < 1; };
  if (view) view.animate((dt, now) => step(dt, now));
  else { const loop = () => { if (step(0)) requestAnimationFrame(loop); }; requestAnimationFrame(loop); }
}

// 3D where the graphics can take it: by itself on good graphics when motion is allowed, behind a button otherwise
async function offer3d() {
  const { detectTier } = await import('../stage/tier.js'), info = await detectTier();
  if (info.tier < 1) return;
  const go = $('f-3d');
  const start = async () => {
    go.disabled = true; go.textContent = 'Loading the base';
    try {
      const { createFaultScene } = await import('./scene3d.js');
      view = await createFaultScene({ canvas: $('f-canvas'), labelsHost: $('f-labels'), tier: Math.min(2, info.tier), G, cast: CAST, flagOffM: W.flagOffM });
      stageEl.classList.add('is-3d'); $('f-canvas').classList.add('on');
      paint(played ? 1 : -1);
      new IntersectionObserver(([e]) => view.pause(!e.isIntersecting || document.hidden), { threshold: 0.05 }).observe(stageEl);
      document.addEventListener('visibilitychange', () => view.pause(document.hidden));
    } catch (e) { console.error(e); }
    go.hidden = true;
  };
  if (info.tier >= 2 && !reduced()) { start(); return; }
  go.textContent = info.tier >= 2 ? 'Show it in 3D' : 'Try 3D anyway';
  go.hidden = false; go.addEventListener('click', start, { once: true });
}

async function main() {
  const { loadScene } = await import('../world/scene-data.js');   // the chunk the 3D scenes share
  const pkg = await loadScene(`${BASE}scenes/${DAY.scene}/`), S = pkg.index.sites;
  const r = pkg.routes.find(q => q.leg === `${ROAD[0]}->${ROAD[1]}`); if (!r) throw new Error('the scene has no road between the two places');
  const road = []; for (let i = 0; i < r.n; i++) road.push([r.block[4 * i], r.block[4 * i + 1]]);
  if (len(road) < AT_M.hauler + 40) throw new Error('the road is shorter than the scene needs');
  const A = along(road, AT_M.checker).pt, B = along(road, AT_M.hauler).pt, range = Math.hypot(B[0] - A[0], B[1] - A[1]);
  G = { sites: S, road, A, B, range, u: [(B[0] - A[0]) / range, (B[1] - A[1]) / range] };
  compute();
  if (W.flagOffM === null) throw new Error('the check never flags this drift: the scene has nothing to show');
  slider.addEventListener('input', () => { speed = speedAt(+slider.value); update(); });
  slider.addEventListener('change', play);
  playBtn.addEventListener('click', play);
  drawFlat(); update();
  PHONE.addEventListener('change', () => { drawFlat(); paint(played ? 1 : -1); });
  let rw = stageEl.clientWidth; addEventListener('resize', () => { if (stageEl.clientWidth !== rw) { rw = stageEl.clientWidth; drawFlat(); paint(played ? 1 : -1); } });
  if (!navigator.connection?.saveData) (window.requestIdleCallback || (f => setTimeout(f, 400)))(() => offer3d().catch(e => console.error(e)), { timeout: 2500 });
}

// ---------- "Go deeper": the old page's figures load when a block is opened ----------
let old = null;
const openOld = () => (old ||= import('./deep-network.js').catch(e => console.error(e)));
for (const id of ['landscape', 'more']) $(id).addEventListener('toggle', () => { if ($(id).open) openOld(); });
const target = location.hash.length > 1 && document.getElementById(location.hash.slice(1)), block = target && (target.matches('details') ? target : target.closest('details'));
if (block) { block.open = true; requestAnimationFrame(() => target.scrollIntoView()); }

main().catch(e => { say.textContent = `The map could not be loaded (${e.message}).`; console.error(e); });
