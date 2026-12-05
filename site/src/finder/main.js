// Base Site Finder (F-88): five steps on one page (Start, Where, When, How sure, Sources) over BACKEND's south-pole
// site atlas (public/site_atlas, from data/site_atlas). The map is a flat picture first; on a graphics card of tier 2
// or better, with motion allowed, it becomes a 3D dome by itself (cap3d.js, loaded only then).
import './finder.css';
import { score, rank, grid, states, monthSpan, runs, count, STATES, slopeBins, days, pct, inHundred, dateAt, png16, RAMPS } from './core.js';

const BASE = import.meta.env.BASE_URL, DATA = BASE + 'site_atlas/';
const $ = id => document.getElementById(id);
const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const json = async f => { const r = await fetch(DATA + f); if (!r.ok) throw new Error(`${f}: ${r.status}`); return r.json(); };
// el('p', { class: 'x', text: '…' }, child, …): attributes set as attributes; text as textContent; on* as listeners
function el(tag, attrs = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === false || v == null) continue;
    if (k === 'text') e.textContent = v; else if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else e.setAttribute(k, v === true ? '' : v);
  }
  for (const k of kids.flat()) if (k != null && k !== false) e.append(k);
  return e;
}

const STEPS = ['start', 'where', 'when', 'sure', 'sources'];
const LAYERS = [['flat', 'Flat ground', 'too steep', 'flat', 'Green ground is flat enough to land on. Orange ground is too steep.'],
  ['sun', 'Sunlight', 'dark', 'sunny', 'Bright ground gets the most sunlight. Dark ground gets little or none.'],
  ['earth', 'Can see Earth', 'no view', 'clear view', 'Pale blue ground can see Earth most of the time. Dark ground cannot.'],
  ['score', 'Score', 'low', 'high', 'Bright ground does best on all three needs, with the weights you set.']];
const S = { step: 'start', layer: 'flat', w: [4, 3, 3], sel: null, month: 0, mode: 'all', one: null };
let sites, layers, G, L = null, cap = null, mapLoading = null, grey = null;
const whenCache = new Map();
const point = id => sites.points.find(p => p.id === id) || sites.landings.find(p => p.id === id);
const ours = p => p.ranked === false;
const short = p => (ours(p) ? 'Our base' : p.name);
const when = async id => { if (!whenCache.has(id)) whenCache.set(id, json(`when/${id}.json`).then(w => ({ ...w, st: states(w) }))); return whenCache.get(id); };

// ---------------------------------------------------------------- steps
function go(step, { push = true, focus = true } = {}) {
  if (!STEPS.includes(step)) step = 'start';
  S.step = step;
  if ($('sf-sheet').open) $('sf-sheet').close();
  for (const s of document.querySelectorAll('.sf-step')) s.hidden = s.dataset.step !== step;
  for (const b of $('sf-steps').querySelectorAll('button')) { if (b.dataset.go === step) { b.setAttribute('aria-current', 'step'); $('sf-steps').scrollLeft = b.offsetLeft - 24; } else b.removeAttribute('aria-current'); }
  const hash = step === 'start' ? '' : '#' + step;
  if (push && location.hash !== hash) history.pushState(null, '', hash || location.pathname + location.search);
  if (focus) { const h = document.querySelector(`#sf-${step} h1, #sf-${step} h2`); h.tabIndex = -1; h.focus({ preventScroll: true }); scrollTo(0, 0); }
  if (sites) ENTER[step]?.();
}
document.addEventListener('click', e => { const b = e.target.closest('[data-go]'); if (b) { if (b.dataset.one) { S.mode = 'one'; S.one = b.dataset.one; } go(b.dataset.go); } });
addEventListener('popstate', () => go(location.hash.slice(1) || 'start', { push: false, focus: false }));

// ---------------------------------------------------------------- Start
function renderStart() {
  const ranked = sites.points.filter(p => p.ranked), best = [...ranked].sort((a, b) => b.rank_probability[0] - a.rank_probability[0])[0];
  const big = (v, label) => el('li', {}, el('span', { class: 'big', text: v }), el('span', { class: 'label', text: label }));
  $('sf-counts').replaceChildren(big(String(ranked.length), 'places compared'), big(String(sites.when.months), 'months, hour by hour'),
    big(sites.robustness.points.scenarios.toLocaleString('en-US'), 'ways of weighing the three needs'));
  const fact = (tone, v, u, label) => el('li', { class: 'fact', 'data-tone': tone }, el('span', { class: 'big' }, el('span', { class: 'v', text: v }), u ? el('span', { class: 'u', text: ' ' + u }) : null), el('span', { class: 'label', text: label }));
  const worst = [...ranked].sort((a, b) => a.when.both_pct - b.when.both_pct)[0], night = best.when.longest_night_h.hours;
  $('sf-facts').replaceChildren(
    fact('good', String(Math.round(best.rank_probability[0] * 100)), 'in 100', `How often ${best.name} came first when we weighed the three needs in many ways.`),
    fact('caution', String(Math.round(night / 24)), 'days', `The longest night at ${best.name} in these twelve months. A base must store power for it.`),
    fact('bad', String(Math.round(worst.when.both_pct)), '%', `Share of hours with the Sun and Earth both up at ${worst.name}, the lowest of the places.`));
}

// ---------------------------------------------------------------- Where: the list, the card, the sliders
function renderRank() {
  const r = rank(sites.points, S.w), base = sites.points.find(ours), any = S.w.some(v => v > 0);
  const row = (p, n, s) => el('li', {}, el('button', { type: 'button', class: 'sf-row', 'data-id': p.id, 'aria-pressed': String(S.sel === p.id) },
    el('span', { class: 'n', text: n }), el('span', { class: 'name', text: ours(p) ? 'Our base' : p.name }),
    el('span', { class: 'bar', 'aria-hidden': 'true' }, el('i', { style: `width:${s.toFixed(1)}%` })), el('span', { class: 's', text: String(Math.round(s)) })));
  $('sf-rank').replaceChildren(...r.map((x, i) => row(x.point, String(i + 1), x.score)), ...(base ? [el('li', { class: 'ours' }, row(base, '·', score(base, S.w)).firstChild)] : []));
  $('sf-best').replaceChildren(...(any ? [el('b', { text: r[0].point.name }), ' comes first with these weights.', base ? ' Our base is in the list to compare. It is not ranked.' : ''] : ['Move a slider to the right to rank the places.']));
}
function renderCard() {
  const p = point(S.sel), landing = !p.rank_probability && !ours(p) && p.date;
  const mark = (v, label) => el('li', {}, el('b', { text: pct(v) }), ' ' + label);
  const kids = [el('div', { class: 'sf-card-main' }, el('p', { class: 'eyebrow', text: landing ? 'A lander came down here' : ours(p) ? 'The base in the rest of this site' : 'Picked place' }),
    el('h3', { text: ours(p) ? 'LunarHaul base' : p.name }),
    landing ? el('p', { class: 'small', text: `${p.name} landed here in ${new Date(p.date).getUTCFullYear()} and ended on its side. Our map calls ${pct(p.flat['8'])} of the ground around it flat. A map this coarse cannot see small craters.` })
      : p.source.confirmed === false ? el('p', { class: 'small sf-warn', text: 'Position not yet checked by us.' }) : null),
  el('ul', { class: 'sf-marks' }, mark(p.flat['8'], 'flat ground'), mark(p.sun, 'sunlight'), mark(p.earth, 'Earth in view'))];
  if (!landing) kids.push(el('button', { class: 'btn primary', type: 'button', id: 'sf-open', text: 'Open dossier', onclick: openDossier }));
  $('sf-card').replaceChildren(...kids);
}
function select(id) {
  S.sel = id;
  for (const b of document.querySelectorAll('#sf-rank .sf-row, #sf-pins .sf-pin')) b.setAttribute('aria-pressed', String(b.dataset.id === id));
  renderCard();
}
$('sf-rank').addEventListener('click', e => { const b = e.target.closest('.sf-row'); if (b) select(b.dataset.id); });
$('sf-pins').addEventListener('click', e => { const b = e.target.closest('.sf-pin'); if (b) select(b.dataset.id); });

let composeQueued = false;
function weightsChanged() {
  S.w = [0, 1, 2].map(i => +$(`sf-w${i}`).value);
  S.w.forEach((v, i) => { $(`sf-w${i}-o`).textContent = String(v); });
  renderRank(); labelPins();
  if (S.layer === 'score' && L && !composeQueued) { composeQueued = true; requestAnimationFrame(() => { composeQueued = false; compose(); }); }
}
for (const i of [0, 1, 2]) $(`sf-w${i}`).addEventListener('input', weightsChanged);

function renderLayers() {
  $('sf-layers').replaceChildren(...LAYERS.map(([id, name]) => el('button', { class: 'btn', type: 'button', 'data-layer': id, 'aria-pressed': String(S.layer === id), text: name })));
  const [, , lo, hi, say] = LAYERS.find(l => l[0] === S.layer); $('sf-say').textContent = say;
  const stops = [0, 25, 50, 75, 100].map(v => `rgb(${RAMPS[S.layer](v).map(Math.round).join(' ')}) ${v}%`);
  const [bar, a, b] = $('sf-ramp').children;
  bar.style.background = `linear-gradient(90deg, ${stops.join(', ')})`; a.textContent = lo; b.textContent = hi;
}
$('sf-layers').addEventListener('click', e => { const b = e.target.closest('[data-layer]'); if (!b) return; S.layer = b.dataset.layer; renderLayers(); if (L) compose(); });

// ---------------------------------------------------------------- Where: the map picture
const image = f => new Promise((ok, fail) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => fail(new Error(`${f} did not load`)); i.src = DATA + f; });
function channel(name) {   // the bytes of one named channel of the layer PNGs (layers.json files{}.channels[])
  for (const [file, f] of Object.entries(layers.files)) { const i = (f.channels || []).indexOf(name); if (i >= 0) return { file, i }; }
  throw new Error(`layers.json has no channel named ${name}`);
}
async function loadLayers() {
  const want = { flat: channel(`flat_${layers.default_limit_deg}`), sun: channel('sun'), earth: channel('earth'), shade: channel('hillshade'), mask: channel('has_data') };
  const files = [...new Set(Object.values(want).map(c => c.file))], px = {};
  await Promise.all(files.map(async f => {
    const im = await image(f), c = el('canvas', { width: G.w, height: G.h }), x = c.getContext('2d', { willReadFrequently: true });
    x.drawImage(im, 0, 0); px[f] = x.getImageData(0, 0, G.w, G.h).data;
  }));
  const out = {};
  for (const [k, c] of Object.entries(want)) { const a = new Uint8Array(G.w * G.h), d = px[c.file]; for (let i = 0, o = c.i; i < a.length; i++, o += 4) a[i] = d[o]; out[k] = a; }
  return out;
}
// one colour per byte value: 0 = no data (grey), else the layer's ramp at (v - 1) / 254 * 100
const LUT = {};
for (const id of Object.keys(RAMPS)) { const t = LUT[id] = new Uint8Array(768); t[0] = t[1] = t[2] = 96; for (let v = 1; v < 256; v++) { const c = RAMPS[id]((v - 1) / 2.54); t[3 * v] = c[0]; t[3 * v + 1] = c[1]; t[3 * v + 2] = c[2]; } }
function paint(ctx, colour) {   // colour: byte index -> LUT row, or null for the plain grey ground
  const n = G.w * G.h, im = ctx.createImageData(G.w, G.h), d = im.data, lut = LUT[S.layer], [a, b, c] = S.w, sum = a + b + c;
  for (let i = 0, o = 0; i < n; i++, o += 4) {
    d[o + 3] = 255;
    if (!L.mask[i]) { d[o] = 7; d[o + 1] = 11; d[o + 2] = 20; continue; }
    const k = 0.42 + 0.8 * (L.shade[i] ? (L.shade[i] - 1) / 254 : 0.5);
    if (!colour) { d[o] = d[o + 1] = d[o + 2] = Math.min(255, 215 * k); continue; }
    let v = L[S.layer] ? L[S.layer][i] : 0;
    if (S.layer === 'score') { const f = L.flat[i], s = L.sun[i], e = L.earth[i]; v = f && s && e && sum > 0 ? Math.round((a * f + b * s + c * e) / sum) : 0; }
    d[o] = Math.min(255, lut[3 * v] * k); d[o + 1] = Math.min(255, lut[3 * v + 1] * k); d[o + 2] = Math.min(255, lut[3 * v + 2] * k);
  }
  ctx.putImageData(im, 0, 0);
  // the regions: the outline of each survey grid, a thin light line
  ctx.lineWidth = 1.6; ctx.strokeStyle = 'rgba(255,255,255,0.92)'; ctx.setLineDash([4, 2.5]);
  for (const r of sites.regions) { ctx.beginPath(); r.outline_xy_m.forEach((xy, i) => { const [x, y] = G.toPixel(xy); if (i) ctx.lineTo(x, y); else ctx.moveTo(x, y); }); ctx.closePath(); ctx.stroke(); }
  ctx.setLineDash([]);
}
function compose() {
  paint($('sf-map').getContext('2d'), true);
  cap?.refresh();
}

// pins: the ranked places (their rank inside), our base (a ring) and the landings (a diamond)
function renderPins() {
  const pin = (p, kind) => el('button', { type: 'button', class: `sf-pin ${kind}`, 'data-id': p.id, 'aria-pressed': String(S.sel === p.id) }, el('i', {}), el('span', { text: kind === 'landing' ? p.name.replace(/^IM-\d\s+/, '') + ' lander' : short(p) }));
  $('sf-pins').replaceChildren(...sites.points.map(p => pin(p, ours(p) ? 'ours' : 'place')), ...sites.landings.filter(l => !l.same_as_point).map(l => pin(l, 'landing')));
  labelPins();
}
function labelPins() {
  const order = new Map(rank(sites.points, S.w).map((x, i) => [x.point.id, i + 1]));
  for (const b of $('sf-pins').children) {
    const p = point(b.dataset.id), n = order.get(p.id);
    b.firstChild.textContent = n ? String(n) : '';
    b.setAttribute('aria-label', n ? `${p.name}: place ${n} of ${order.size}` : ours(p) ? 'Our base, not ranked' : `${p.name}: a lander came down here`);
  }
}
function placePins() {
  const view = $('sf-view').getBoundingClientRect(), pins = [...$('sf-pins').children], spots = [];
  const flat = !cap && $('sf-map').getBoundingClientRect();
  for (const b of pins) {
    const p = point(b.dataset.id); let x, y, show = true;
    if (cap) ({ x, y, show } = cap.project(p.xy_m, p.height_m));
    else { const [c, r] = G.toPixel(p.xy_m); x = flat.left - view.left + c / G.w * flat.width; y = flat.top - view.top + r / G.h * flat.height; show = !!L; }
    b.hidden = !show || x < 0 || y < 0 || x > view.width || y > view.height;
    b.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
    if (!b.hidden) spots.push({ b, x, y });
  }
  // names: beside the dot where there is room (right, left, above, below), never on another dot or name
  const taken = spots.map(s => [s.x - 12, s.y - 12, s.x + 12, s.y + 12]), hit = (r, own) => taken.some((t, i) => i !== own && r[0] < t[2] && r[2] > t[0] && r[1] < t[3] && r[3] > t[1]);
  spots.forEach((s, i) => {
    const w = s.b.lastChild.offsetWidth || 90, h = 20;
    const at = { right: [s.x + 15, s.y - h / 2, s.x + 15 + w, s.y + h / 2], left: [s.x - 15 - w, s.y - h / 2, s.x - 15, s.y + h / 2], above: [s.x - w / 2, s.y - 15 - h, s.x + w / 2, s.y - 15], below: [s.x - w / 2, s.y + 15, s.x + w / 2, s.y + 15 + h] };
    const side = Object.keys(at).find(k => at[k][0] > 2 && at[k][2] < view.width - 2 && !hit(at[k], i)) || 'right';
    s.b.dataset.side = side; taken.push(at[side]);
  });
}
addEventListener('resize', () => { if (S.step === 'where' && sites) placePins(); });

async function loadMap() {
  const note = $('sf-load');
  try {
    L = await loadLayers();
    compose(); note.hidden = true; placePins();
  } catch (e) { note.textContent = 'The map did not load. The list of places still works.'; console.error(e); return; }
  // 3D: by itself on tier 2 or better when motion is allowed; a button otherwise; nothing without WebGL2
  const { detectTier } = await import('../stage/tier.js'), info = await detectTier();
  if (info.tier < 1) return;
  if (info.tier >= 2 && !reduced()) { start3d(); return; }
  const b = $('sf-3d'); b.textContent = info.tier >= 2 ? 'Show it in 3D' : 'Try 3D anyway'; b.hidden = false;
}
const inflate = async z => new Uint8Array(await new Response(new Blob([z]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
async function start3d() {
  const b = $('sf-3d'), note = $('sf-load'); b.hidden = true; note.textContent = 'Loading the 3D view.'; note.hidden = false;
  try {
    const [{ createCap }, buf] = await Promise.all([import('./cap3d.js'), fetch(DATA + 'height_u16.png').then(r => { if (!r.ok) throw new Error('heights: ' + r.status); return r.arrayBuffer(); })]);
    const height = await png16(buf, inflate);
    grey = el('canvas', { width: G.w, height: G.h }); paint(grey.getContext('2d'), false);
    const canvas = $('sf-gl'); canvas.hidden = false;
    cap = createCap({ canvas, grid: G, height, colour: $('sf-map'), grey, intro: !reduced(), onFrame: placePins });
    $('sf-map').classList.add('off'); canvas.tabIndex = 0; $('sf-zoom').hidden = false; note.hidden = true;
    if (import.meta.env.DEV) window.__finder = { cap, S };
  } catch (e) { console.error(e); cap = null; $('sf-gl').hidden = true; note.textContent = 'The 3D view did not start here. The flat map shows the same.'; setTimeout(() => { note.hidden = true; }, 5000); placePins(); }
}
$('sf-3d').addEventListener('click', start3d);
$('sf-in').addEventListener('click', () => cap?.zoom(0.75));
$('sf-out').addEventListener('click', () => cap?.zoom(1 / 0.75));

function renderStatus() {
  const open = sites.points.filter(p => p.ranked && p.source.confirmed === false), missing = sites.regions_missing || [];
  const gaps = [open.length ? `the ${open.length === 1 ? 'position of 1 place is' : `positions of ${open.length} places are`} not yet checked by us` : '', missing.length ? `${missing.length} of ${sites.regions.length + missing.length} regions ${missing.length === 1 ? 'is' : 'are'} missing` : ''].filter(Boolean);
  $('sf-status').replaceChildren(el('span', {}, el('b', { text: 'Data: ' }), 'NASA LOLA ground heights and long-term maps of sunlight and Earth view'), el('span', { text: `Built ${dateAt(sites.made + ' 00:00')}` }),
    el('span', { text: `Dashed boxes: ${sites.regions.length} landing regions NASA named for Artemis III` }), ...(gaps.length ? [el('span', { class: 'sample', text: 'Still open: ' + gaps.join('; ') })] : []));
  $('sf-unchecked').textContent = open.length ? `The positions of ${open.map(p => p.name).join(', ').replace(/, ([^,]*)$/, ' and $1')} come from another tool's list. We could not yet open the papers they come from, so we have not checked them.` : 'Every position on this page was checked by us at the place it was first published.';
}

// ---------------------------------------------------------------- the dossier of one place
function tile(p, layer, title) {   // 16 map dots (12.8 km) around the place, each dot a square; the 1 km circle on top
  const N = 16, K = 11, size = N * K, c = el('canvas', { width: size, height: size, role: 'img', 'aria-label': `${title} around ${p.name}` }), x = c.getContext('2d');
  const [pc, pr] = G.toPixel(p.xy_m), c0 = pc - N / 2, r0 = pr - N / 2, lut = LUT[layer] || null;
  x.fillStyle = '#070b14'; x.fillRect(0, 0, size, size);
  for (let r = Math.floor(r0); r < r0 + N; r++) for (let q = Math.floor(c0); q < c0 + N; q++) {
    if (q < 0 || r < 0 || q >= G.w || r >= G.h) continue;
    const i = r * G.w + q; if (!L.mask[i]) continue;
    const k = 0.42 + 0.8 * (L.shade[i] ? (L.shade[i] - 1) / 254 : 0.5), v = lut ? L[layer][i] : 0;
    x.fillStyle = lut ? `rgb(${Math.min(255, lut[3 * v] * k)},${Math.min(255, lut[3 * v + 1] * k)},${Math.min(255, lut[3 * v + 2] * k)})` : `rgb(${Math.min(255, 215 * k)},${Math.min(255, 215 * k)},${Math.min(255, 215 * k)})`;
    x.fillRect((q - c0) * K, (r - r0) * K, K + 0.5, K + 0.5);
  }
  const m = K / G.px;   // screen px per metre
  x.strokeStyle = '#fff'; x.lineWidth = 2; x.beginPath(); x.arc(size / 2, size / 2, 1000 * m, 0, 7); x.stroke();
  x.strokeStyle = 'rgba(0,0,0,0.55)'; x.lineWidth = 1; x.beginPath(); x.arc(size / 2, size / 2, 1000 * m + 1.5, 0, 7); x.stroke();
  if (!lut) {   // the plain ground carries the scale bar and the arrow to the pole, each white on a dark edge
    const d = Math.hypot(p.xy_m[0], p.xy_m[1]) || 1, ux = -p.xy_m[0] / d, uy = p.xy_m[1] / d, ax = size - 26, ay = 26;
    const arrow = () => { x.beginPath(); x.moveTo(ax - ux * 12, ay - uy * 12); x.lineTo(ax + ux * 9, ay + uy * 9); x.stroke();
      x.beginPath(); x.moveTo(ax + ux * 16, ay + uy * 16); x.lineTo(ax + ux * 6 - uy * 6, ay + uy * 6 + ux * 6); x.lineTo(ax + ux * 6 + uy * 6, ay + uy * 6 - ux * 6); x.closePath(); x.fill(); x.stroke(); };
    x.lineJoin = 'round'; x.strokeStyle = x.fillStyle = '#17130D'; x.lineWidth = 5; arrow(); x.fillRect(6, size - 14, 2000 * m + 4, 7);
    x.strokeStyle = x.fillStyle = '#fff'; x.lineWidth = 2; arrow(); x.fillRect(8, size - 12, 2000 * m, 3);
    x.font = '700 11px sans-serif'; x.lineWidth = 3; x.strokeStyle = '#17130D'; x.strokeText('2 km', 8, size - 18); x.fillText('2 km', 8, size - 18);
  }
  return el('figure', { class: 'sf-tile' }, c, el('figcaption', { text: title }));
}
function hourbar(st, a, b, label) {
  const n = b - a, c = [3, 2, 1, 0].map(s => count(st, a, b, s));
  return el('span', { class: 'hourbar', role: 'img', 'aria-label': `${label}: Sun and Earth up ${c[0]} hours, Sun only ${c[1]}, Earth only ${c[2]}, neither ${c[3]}` },
    ...runs(st, a, b).map(r => el('i', { class: 'hb-' + STATES[r.state], style: `width:${(r.hours / n * 100).toFixed(3)}%` })));
}
async function openDossier() {
  const p = point(S.sel), sheet = $('sf-sheet'), w = p.when, name = ours(p) ? 'LunarHaul base' : p.name;
  const share = (v, label, chip) => el('li', {}, el('span', { class: 'big', text: pct(v) }), el('span', { class: 'label' }, label + ' ', el('span', { class: 'vchip', text: chip })));
  const bar = el('p', { class: 'sf-strip', text: 'Loading the hours.' });
  sheet.replaceChildren(...[
    el('div', { class: 'sf-sheet-head' }, el('div', {}, el('p', { class: 'eyebrow', text: 'One point, four layers' }), el('h2', { id: 'sf-sheet-h', text: name })),
      el('button', { class: 'btn', type: 'button', text: 'Close', onclick: () => sheet.close() })),
    p.source.confirmed === false ? el('p', { class: 'small sf-warn', text: "We have not yet checked this spot's position at its original source." }) : null,
    p.what ? el('p', { class: 'small details-only', text: `${p.what}. Position from: ${p.source.cited}.` }) : null,
    el('div', { class: 'sf-tiles' }, tile(p, null, 'The ground'), tile(p, 'flat', 'Flat ground'), tile(p, 'sun', 'Sunlight'), tile(p, 'earth', 'Earth in view')),
    el('p', { class: 'small', text: 'Each square is 800 metres wide. The circle is one kilometre around the point. The arrow points to the south pole.' }),
    el('h3', { text: 'How steep is the ground inside the circle?' }),
    el('ul', { class: 'sf-bins' }, ...slopeBins(p).map(b => el('li', { class: b.ok ? 'ok' : 'steep' }, el('span', { text: b.label }), el('span', { class: 'bar', 'aria-hidden': 'true' }, el('i', { style: `width:${b.pct.toFixed(1)}%` })), el('span', { text: pct(b.pct) })))),
    el('ul', { class: 'counts sf-shares' }, share(p.flat['8'], 'flat ground', 'under 8°'), share(p.sun, 'sunlight', 'long-term'), share(p.earth, 'Earth in view', 'long-term')),
    el('ul', { class: 'sf-longest' }, el('li', {}, el('b', { text: days(w.longest_night_h.hours) }), ' the longest night ', el('span', { class: 'vchip', 'data-kind': 'window', text: 'these 12 months' })),
      el('li', {}, el('b', { text: days(w.longest_earth_blackout_h.hours) }), ' the longest time without Earth ', el('span', { class: 'vchip', 'data-kind': 'window', text: 'these 12 months' }))),
    el('h3', { text: 'The first month, hour by hour' }), bar,
    el('ul', { class: 'hb-key' }, ...[['both', 'Sun and Earth up'], ['sun', 'Sun only'], ['earth', 'Earth only'], ['none', 'neither']].map(([k, t]) => el('li', {}, el('i', { class: 'hb-' + k }), t))),
    el('p', {}, el('button', { class: 'btn', type: 'button', 'data-go': 'when', 'data-one': p.id, text: 'See all 12 months' }))].filter(Boolean));
  sheet.showModal(); sheet.scrollTop = 0;
  try { const f = await when(p.id), [a, b] = monthSpan(f, 0); bar.replaceChildren(hourbar(f.st, a, b, 'The first month')); } catch (e) { bar.textContent = 'The hours did not load.'; }
}
$('sf-sheet').addEventListener('click', e => { if (e.target === $('sf-sheet')) $('sf-sheet').close(); });

// ---------------------------------------------------------------- When
async function renderWhen() {
  const t = $('sf-when-t'), pts = sites.points, one = S.mode === 'one';
  if (!S.one) S.one = S.sel && point(S.sel).when ? S.sel : pts[0].id;
  $('sf-all').setAttribute('aria-pressed', String(!one)); $('sf-one').setAttribute('aria-pressed', String(one));
  $('sf-pick-l').hidden = !one; $('sf-prev').hidden = $('sf-next').hidden = one;
  if (!$('sf-pick').options.length) $('sf-pick').replaceChildren(...pts.map(p => el('option', { value: p.id, text: ours(p) ? 'Our base' : p.name })));
  $('sf-pick').value = S.one;
  let files;
  try { files = await Promise.all((one ? [point(S.one)] : pts).map(p => when(p.id))); } catch (e) { t.replaceChildren(el('caption', { text: 'The hours did not load.' })); return; }
  const f0 = files[0], line = (name, f, m) => { const [a, b] = monthSpan(f, m); return el('tr', {}, el('th', { scope: 'row', text: name }), el('td', {}, hourbar(f.st, a, b, name)), el('td', { class: 'num', text: days(count(f.st, a, b, 3)) })); };
  const start = m => dateAt(f0.start_utc, monthSpan(f0, m)[0]);
  t.replaceChildren(el('thead', {}, el('tr', {}, el('th', { scope: 'col', text: one ? 'Month' : 'Place' }), el('th', { scope: 'col', text: 'One month on the Moon: 29½ days' }), el('th', { scope: 'col', class: 'num', text: 'Both up' }))),
    el('tbody', {}, ...(one ? f0.months.map((_, m) => line(start(m), f0, m)) : files.map((f, i) => line(ours(pts[i]) ? 'Our base' : pts[i].name, f, S.month)))));
  $('sf-month').textContent = one ? `${ours(point(S.one)) ? 'Our base' : point(S.one).name}: 12 months from ${start(0)}` : `Month ${S.month + 1} of ${f0.months.length}: from ${start(S.month)}`;
  $('sf-prev').disabled = S.month === 0; $('sf-next').disabled = S.month === f0.months.length - 1;
  const top = [...pts].sort((a, b) => b.when.both_pct - a.when.both_pct)[0];
  $('sf-when-note').textContent = `Over the twelve months, the Sun and Earth are up together most at ${ours(top) ? 'our base' : top.name}: ${pct(top.when.both_pct)} of the hours.`;
}
$('sf-prev').addEventListener('click', () => { S.month = Math.max(0, S.month - 1); renderWhen(); });
$('sf-next').addEventListener('click', () => { S.month = Math.min(sites.when.months - 1, S.month + 1); renderWhen(); });
$('sf-all').addEventListener('click', () => { S.mode = 'all'; renderWhen(); });
$('sf-one').addEventListener('click', () => { S.mode = 'one'; renderWhen(); });
$('sf-pick').addEventListener('change', e => { S.one = e.target.value; renderWhen(); });

// ---------------------------------------------------------------- How sure
const nth = n => ['first', 'second', 'third', 'fourth', 'fifth', 'sixth'][n - 1] || `${n}th`;
async function renderSure() {
  const r = [...sites.points.filter(p => p.ranked)].sort((a, b) => b.rank_probability[0] - a.rank_probability[0]), rob = sites.robustness.points, [a, b] = r;
  $('sf-sure-chart').replaceChildren(el('ul', { class: 'sf-first' }, ...r.map(p => el('li', {}, el('span', { class: 'name', text: p.name }),
    el('span', { class: 'bar', 'aria-hidden': 'true' }, el('i', { style: `width:${(p.rank_probability[0] * 100).toFixed(1)}%` })),
    el('span', { class: 'v', text: p.rank_probability[0] ? `first ${inHundred(p.rank_probability[0])}` : 'never first' }), el('span', { class: 'low', text: `never lower than ${nth(p.worst_rank)}` })))));
  $('sf-sure-means').replaceChildren(el('b', { text: 'What this means: ' }), `${a.name} came first ${inHundred(a.rank_probability[0])}. ${b.name} came first ${inHundred(b.rank_probability[0])}. So the answer does not hang on our own choice of weights.`);
  const tipped = sites.landings.filter(l => l.flat);
  $('sf-didnt').replaceChildren(el('h3', { text: 'What our map cannot see' }),
    el('p', { text: tipped.length ? `${tipped.map(l => l.name).join(' and ')} came down in this region and ended on ${tipped.length > 1 ? 'their sides' : 'its side'}. Our map has one slope for every 80 metres, so it calls that ground gentle. A good score here is a first step, not a safe landing.` : 'Our map has one slope for every 80 metres. It cannot show a rock or a small crater.' }),
    el('p', { text: 'Still to come: nine checks of our numbers against other people\'s numbers.' }));
  const lim = rob.limits_deg, firsts = lim.map(d => rob.first_by_limit[String(d)][a.id]), lo = Math.round(Math.min(...firsts) * 100), hi = Math.round(Math.max(...firsts) * 100);
  const deep = [el('p', { text: `We drew ${rob.weightings.toLocaleString('en-US')} mixes of the three sliders by chance. We used each mix with ${lim.length} limits for "flat": ${lim.join(', ').replace(/, (\d+)$/, ' and $1')} degrees. That makes ${rob.scenarios.toLocaleString('en-US')} ways.` }),
    el('p', { text: `At every limit, ${a.name} came first most often: between ${lo} and ${hi} times in 100.` })];
  $('sf-sure-deep').replaceChildren(...deep);
  try {
    const f = await when(a.id), sp = f.share_pct;
    $('sf-sure-deep').append(el('p', { text: `The hours depend on what "up" means. At ${a.name} the Sun is up ${pct(sp['sun_centre_2.5m'])} of the time if its middle must clear the skyline, and ${pct(sp['sun_any_part_2.5m'])} if any part of it counts. On a Moon with no hills it would be ${pct(sp.sun_smooth_moon)}.` }));
  } catch (e) { /* the sentence is extra; the chart stands without it */ }
}

// ---------------------------------------------------------------- Sources
function renderSources() {
  const s = layers.sources, link = (u, t) => el('a', { href: u, rel: 'noopener', text: t });
  const items = [
    ['The shape of the ground', 'NASA\'s LOLA laser heights near the south pole, one height every 80 metres.', s.dem.url, s.dem.file],
    ['How steep the ground is', 'Slopes made from the same heights.', s.slope.url, s.slope.file],
    ['Sunlight over many years', 'How often the Sun is in view from each spot, by Mazarico and others (2011).', s.sun.url, s.sun.file],
    ['Earth in view over many years', 'The same for Earth.', s.earth.url, s.earth.file],
    ['Where the Sun and Earth stand each hour', 'NASA JPL\'s tables of the Sun, Earth and Moon (DE440), read with NASA\'s SPICE toolkit.', 'https://naif.jpl.nasa.gov/naif/', 'naif.jpl.nasa.gov'],
    ['The landing regions', `${sites.regions.length} regions NASA named for Artemis III, from a US Geological Survey data release (McClernan, 2024). The dashed boxes are the survey's map sheets, not NASA's own outlines.`, 'https://doi.org/10.5066/P1MEQ6UK', 'doi.org/10.5066/P1MEQ6UK'],
    ...sites.landings.map(l => [`${l.name}`, 'Where the lander came to rest, as the LROC camera team published it.', l.source.url, 'LROC image']),
  ];
  $('sf-src').replaceChildren(...items.map(([t, d, u, a]) => el('li', {}, el('b', { text: t + '. ' }), d + ' ', u ? link(u, a) : null)));
  $('sf-papers').replaceChildren(...sites.points.filter(p => p.ranked).map(p => el('li', {}, el('b', { text: p.name + '. ' }), p.source.cited + '. ', p.source.url ? link(p.source.url, 'Open it') : null,
    p.source.confirmed === false ? ' We have not yet read it ourselves.' : '')));
}

const ENTER = {
  where() { renderRank(); renderCard(); if (!mapLoading) mapLoading = loadMap(); else requestAnimationFrame(placePins); },
  when: renderWhen, sure: renderSure, sources: renderSources,
};

(async () => {
  try { [sites, layers] = await Promise.all([json('sites.json'), json('layers.json')]); }
  catch (e) { console.error(e); for (const n of [$('sf-load'), $('sf-best')]) n.textContent = 'The data for this page did not load. Try again in a while.'; return; }
  G = grid(layers); S.w = layers.default_weights.map(Number); S.sel = rank(sites.points, S.w)[0].point.id;
  S.w.forEach((v, i) => { $(`sf-w${i}`).value = v; $(`sf-w${i}-o`).textContent = String(v); });
  renderStart(); renderLayers(); renderPins(); renderStatus();
  go(location.hash.slice(1) || 'start', { push: false, focus: false });
})();
