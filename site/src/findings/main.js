// Findings (F-82f): the pad-distance figure. The visitor moves the landing pad between the distances the study tried
// (0.5 to 5 km); the strip shows how much longer urgent cargo waits than with the nearest pad, and how many bits of
// spray reach the base per landing. The numbers come from the page (<script id="f-data">, written at build time from
// data/stories/resolved/pads-distance.json and results/E20_fit.json) and carry their sources.
import './findings.css';
import '../styles/pictures.css';
import { srcAttrs, fmt } from '../components/num.js';

const $ = id => document.getElementById(id);
const D = JSON.parse($('f-data').textContent), svg = $('f-svg'), NS = 'http://www.w3.org/2000/svg';
const node = (tag, attrs = {}, parent = svg) => { const e = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); parent.append(e); return e; };
// true scale: the base at 0 km, 132 viewBox units per km, so the nearest pad (0.5 km) clears the dome and 5 km sits at 720
const X0 = 60, PER_KM = 132, GROUND = 250, xOf = km => X0 + km * PER_KM;
const narrow = matchMedia('(max-width: 56.25em)'), kmText = (km, last) => (narrow.matches && !last ? fmt(km, km % 1 ? 1 : 0) : `${fmt(km, km % 1 ? 1 : 0)} km`);

// the scene: ground, the base (a dome and a mast), the scale, the pad and its lander; the spray is redrawn per distance
node('rect', { x: -800, y: GROUND, width: 2400, height: 400, class: 'f-ground' });   // wider than the view: no edge shows at any stage shape
node('line', { x1: X0, y1: GROUND + 12, x2: xOf(D.km[D.km.length - 1]), y2: GROUND + 12, class: 'f-tick' });
const kms = D.km.map((km, i) => { const x = xOf(km); node('line', { x1: x, y1: GROUND + 12, x2: x, y2: GROUND + 22, class: 'f-tick' }); return node('text', { x, y: GROUND + 44, class: 'f-km', 'text-anchor': 'middle' }); });
const base = node('g', { class: 'f-base' });
node('path', { d: `M${X0 - 34} ${GROUND} a34 30 0 0 1 68 0z` }, base); node('rect', { x: X0 - 26, y: GROUND - 80, width: 4, height: 80 }, base); node('circle', { cx: X0 - 24, cy: GROUND - 84, r: 6 }, base);   // the mast on the far side: the nearest pad's name stays clear
node('text', { x: X0 + 4, y: GROUND - 96, class: 'f-name', 'text-anchor': 'middle' }).textContent = 'Base';
const spray = node('g', { class: 'f-spray' });
const pad = node('g', { class: 'f-pad' });
node('ellipse', { cx: 0, cy: GROUND, rx: 28, ry: 6 }, pad);
node('path', { d: 'M-10 -9 L10 -9 L7 -30 L-7 -30 Z M-10 -9 L-18 0 M10 -9 L18 0', transform: `translate(0 ${GROUND})` }, pad);
const padName = node('text', { x: 0, y: GROUND - 44, class: 'f-name', 'text-anchor': 'middle' }, pad);
// a phone shows the strip of ground with the sky cropped, and larger letters (findings.css)
function frame() {
  svg.setAttribute('viewBox', narrow.matches ? '-14 130 780 190' : '0 40 800 320');
  kms.forEach((t, i) => { t.textContent = kmText(D.km[i], i === D.km.length - 1); });
  padName.textContent = narrow.matches ? 'Pad' : 'Landing pad';
}
narrow.addEventListener('change', frame); frame();

const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
let cur = null;
function show(i, animate) {
  const km = D.km[i], x = xOf(km), wait = D.wait[i], hits = D.spray[i];
  pad.setAttribute('transform', `translate(${x} 0)`);
  // spray: arcs from the pad toward the base; one dot on the base for each stone that lands there (at most 12 drawn, in rows of four)
  spray.replaceChildren();
  const dots = Math.max(0, Math.round(hits));
  for (let k = 0; k < 9; k++) { const reach = X0 + 30 + (x - X0 - 30) * (k / 9), h = 20 + (x - reach) * 0.3; node('path', { d: `M${x - 12} ${GROUND - 8} Q${(x + reach) / 2} ${GROUND - 8 - h} ${reach} ${GROUND - 4}`, class: 'f-arc' }, spray); }
  for (let k = 0; k < Math.min(12, dots); k++) node('circle', { cx: X0 - 18 + (k % 4) * 12, cy: GROUND - 10 - Math.floor(k / 4) * 12, r: 4, class: 'f-hit' + (animate && !reduce ? ' pop' : '') }, spray);
  $('f-km-o').textContent = `${fmt(km, km % 1 ? 1 : 0)} km`;  // the readout always says km $('f-km').setAttribute('aria-valuetext', `${fmt(km, km % 1 ? 1 : 0)} km`);
  $('f-strip').innerHTML = `<div><dt>Urgent cargo waits</dt><dd><span class="num"${srcAttrs('Modelled', D.sources.wait)}><span class="v">${fmt(wait, 1)}</span><span class="u"> times</span></span> as long as at ${fmt(D.km[0], 1)} km</dd></div>`
    + `<div><dt>Spray hitting the base</dt><dd><span class="num"${srcAttrs('Modelled', D.sources.spray)}><span class="v">${fmt(hits, hits < 1 ? 1 : 0)}</span></span> stones each landing</dd></div>`;
  $('f-say').textContent = i === 0 ? 'Close pad: deliveries are quick, but the base gets sprayed.' : i === D.km.length - 1 ? 'Far pad: almost no spray, but every delivery takes much longer.' : 'Farther away: less spray, a longer wait.';
  cur = i;
}
$('f-km').addEventListener('input', e => show(+e.target.value, true));
show(+$('f-km').value, false);
