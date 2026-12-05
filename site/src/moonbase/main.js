// The Moon Base (F-83): NASA's plan in three phases. The visitor moves the slider and the base grows: more places, more
// landers, rovers and cargo; three numbers (landings, cargo, radio relay in reach) change with it, each with its NASA
// document, page and words in the popover. The numbers come from the page (<script id="mb-data">, written at build
// time by lib/pages.mjs from the plan file). The flat map is the first paint; on good graphics the base opens in 3D on
// the real ground (scene3d.js, a lazy chunk), and behind a button otherwise.
import './moonbase.css';
import { srcAttrs, fmt, esc } from '../components/num.js';
import { PLACE } from '../scene/places.js';
import { SITES, ITEMS, MAP, ROADS, inPhase } from './plan.js';

const $ = id => document.getElementById(id), NS = 'http://www.w3.org/2000/svg';
const D = JSON.parse($('mb-data').textContent), svg = $('mb-svg'), range = $('mb-phase'), stageEl = $('mb-stage');
const PHONE = matchMedia('(max-width: 56.25em)');   // the same width at which the stage stacks (moonbase.css)
const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const WORD = ['no', 'one', 'two', 'three', 'four', 'five'];
let view = null, phase = 0;

const sitesText = s => (s.min === s.max ? `${WORD[s.min]} main site${s.min > 1 ? 's' : ''}` : `${WORD[s.min]} to ${WORD[s.max]} main sites`) + (s.plus ? ' or more' : '');
const node = (tag, attrs = {}, parent = svg) => { const e = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); parent.append(e); return e; };

// ---------- the flat map: a plan of the base, drawn by hand (plan.js MAP) ----------
const SHAPE = {
  lander: c => c === 'LARGE' ? 'M-8 -30h16l5 26h-26z M-13 -4l-6 6 M13 -4l6 6' : c === 'MK1' ? 'M-8 -22h16l4 18h-24z M-12 -4l-6 6 M12 -4l6 6' : 'M-7 -16h14l3 12h-20z M-10 -4l-5 5 M10 -4l5 5',
  mast: () => 'M0 2V-22 M-6 -16h12',
};
function mark(kind, cls, g) {
  if (kind === 'lander' || kind === 'mast') node('path', { d: SHAPE[kind](cls) }, g);
  else if (kind === 'rover') node('rect', { x: cls === 'HAUL' ? -9 : -6, y: -4, width: cls === 'HAUL' ? 18 : 12, height: 8, rx: 2 }, g);
  else node('rect', { x: -4, y: -4, width: 8, height: 8 }, g);
}
function drawMap() {
  const n = phase + 1, M = PHONE.matches ? MAP.phone : MAP.wide, at = s => M.at[s];
  svg.replaceChildren();
  svg.setAttribute('viewBox', `0 0 ${M.W} ${M.H}`);
  for (const [a, b] of ROADS[phase]) node('line', { x1: at(a)[0], y1: at(a)[1], x2: at(b)[0], y2: at(b)[1], class: 'mb-road' });
  for (const s of SITES[phase]) {
    const [x, y] = at(s), padSite = s.startsWith('PAD');
    node(padSite ? 'circle' : 'rect', padSite ? { cx: x, cy: y, r: 13, class: 'mb-pad' } : { x: x - 9, y: y - 9, width: 18, height: 18, rx: 3, class: 'mb-site' });
    node('text', { x, y: y + 31, class: 'mb-name', 'text-anchor': 'middle' }).textContent = PLACE[s];
  }
  for (const it of ITEMS.filter(i => inPhase(i, n))) {
    const [sx, sy] = at(it.at), g = node('g', { class: `mb-it ${it.kind}`, transform: `translate(${sx + it.px[0]} ${sy + it.px[1]})` });
    mark(it.kind, it.cls, g);
  }
  // one legend instead of a name on every vehicle
  const [lx, ly] = M.legend, keys = [['lander', 'CLPS', 'lander'], ['rover', 'LTV', 'rover'], ['cargo', '', 'cargo'], ['mast', '', 'radio mast']];
  let x = lx;
  for (const [kind, cls, word] of keys) {
    const g = node('g', { class: `mb-it ${kind}`, transform: `translate(${x + 8} ${ly - (kind === 'lander' ? -2 : kind === 'mast' ? -4 : 4)}) scale(${kind === 'lander' || kind === 'mast' ? 0.7 : 1})` });
    mark(kind, cls, g);
    const t = node('text', { x: x + 22, y: ly, class: 'mb-key' }); t.textContent = word;
    x += 30 + word.length * 7.4;
  }
}

// ---------- the numbers and the words of the phase ----------
function show(i) {
  phase = i;
  const p = D.phases[i], src = (k) => srcAttrs('Spec', p.src[k]);
  const v = (k, digits, unit = '') => `<span class="num"${src(k)}><span class="v">${fmt(p[k].value, digits)}</span>${unit ? `<span class="u">${unit}</span>` : ''}</span>`;
  $('mb-strip').innerHTML =
    `<div><dt>Landings</dt><dd>${v('landings', 0)}</dd></div>`
    + `<div><dt>Cargo to the ground</dt><dd>${p.cargo_kg.approx ? 'about ' : ''}${v('cargo_kg', 0, ' kg')}</dd></div>`
    + `<div><dt>Radio satellite in reach</dt><dd>${p.relay_coverage_pct.op === '>' ? 'over ' : ''}${v('relay_coverage_pct', 0, '%')} of each day</dd></div>`;
  $('mb-say').innerHTML = `<b>Phase ${p.phase}, ${p.years[0]} to ${p.years[1]}:</b> <span${src('sites')}>${esc(sitesText(p.sites))}</span>. <span${src('vehicles')}>${esc(plainVehicles(p.vehicles))}</span>. Crew: <span${src('crew')}>${esc(p.crew)}</span>.`;
  range.value = i; range.setAttribute('aria-valuetext', `Phase ${p.phase}, ${p.years[0]} to ${p.years[1]}`);
  drawMap(); view?.setPhase(i + 1);
}
// F-93: NASA's names mean nothing to a new reader; say what each one is (the name stays where the map labels it)
const PLAIN_V = [[/^VIPER/, 'an ice-hunting rover (VIPER)'], [/Lunar Terrain Vehicles/, 'rovers astronauts can drive'], [/MoonFall drones/, 'flying drones'],
  [/PROMISE/, 'a nuclear-powered rover'], [/a pressurized rover for two people/, 'a closed rover two people can live in']];
function plainVehicles(t) {
  for (const [a, b] of PLAIN_V) t = t.replace(a, b);
  if ((t.match(/,/g) || []).length >= 2) t = t.replace(/, ([^,]+)$/, ' and $1');   // a list "a, b, c" -> "a, b and c"
  return t[0].toUpperCase() + t.slice(1);
}
range.addEventListener('input', () => show(+range.value));
if (D.mock) $('mb-asof').insertAdjacentHTML('beforeend', ' <span class="details-only">The numbers are read from our own copy of NASA\'s figures until the plan file is ready.</span>');

// ---------- 3D where the graphics can take it ----------
async function offer3d() {
  const { detectTier } = await import('../stage/tier.js'), info = await detectTier();
  if (info.tier < 1) return;
  const go = $('mb-3d');
  const start = async () => {
    go.disabled = true; go.textContent = 'Loading the base';
    try {
      const { createMoonBaseScene } = await import('./scene3d.js');
      view = await createMoonBaseScene({ canvas: $('mb-canvas'), labelsHost: $('mb-labels'), tier: Math.min(2, info.tier) });
      view.setPhase(phase + 1);
      stageEl.classList.add('is-3d'); $('mb-canvas').classList.add('on');
      new IntersectionObserver(([e]) => view.pause(!e.isIntersecting || document.hidden), { threshold: 0.05 }).observe(stageEl);
      document.addEventListener('visibilitychange', () => view.pause(document.hidden));
    } catch (e) { console.error(e); }
    go.hidden = true;
  };
  if (info.tier >= 2 && !reduced()) { start(); return; }
  go.textContent = info.tier >= 2 ? 'Show it in 3D' : 'Try 3D anyway';
  go.hidden = false; go.addEventListener('click', start, { once: true });
}

function main() {
  show(0);
  PHONE.addEventListener('change', drawMap);
  if (!navigator.connection?.saveData) (window.requestIdleCallback || (f => setTimeout(f, 400)))(() => offer3d().catch(e => console.error(e)), { timeout: 2500 });
}
main();
