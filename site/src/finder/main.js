// Base Site Finder (F-88): five steps on one page (Start, Where, When, How sure, Sources) over BACKEND's south-pole
// site atlas (public/site_atlas, from data/site_atlas). The map is a flat picture first; on a graphics card of tier 2
// or better, with motion allowed, it becomes a 3D dome by itself (cap3d.js, loaded only then).
// F-90: the Where step has three views of the same instruments: the whole Moon (a globe, globe.js, over the global
// atlas in site_atlas/global/), the south pole (as before) and the north pole (site_atlas/global/north/, the same
// shape as the south cap). Each view loads its pictures only when it opens. A fourth need, "ice nearby", starts at 0;
// the slope limit can be 5, 8, 10 or 15 degrees. Places whose scores agree to a tenth of a point share a rank (a tie).
import './finder.css';
import { score, tiers, grid, gridEq, latLon, mapXY, latLonNorth, mapXYNorth, states, monthSpan, runs, count, nextUp, nextText, STATES, slopeBins, days, pct, inHundred, dateAt, png16, RAMPS } from './core.js';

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
  ['ice', 'Ice nearby', 'far', 'close', 'Pale ground is close to a crater floor the Sun never reaches.'],
  ['score', 'Score', 'low', 'high', 'Bright ground does best on what matters, with the weights you set.']];
const S = { step: 'start', view: 'moon', which: 'places', layer: 'flat', w: [4, 3, 3, 0], limit: '8', sel: null, tie: null, pick: null, month: 0, mode: 'all', one: null };
// the three views; each fills in layers, G (its grid), L (its channels by name), colour (its picture), gl (its 3D view)
const VIEWS = {
  moon: { id: 'moon', dir: 'global/', file: 'layers_global.json', kind: 'globe', canvas: 'sf-gl-moon', name: 'Whole Moon' },
  south: { id: 'south', dir: '', file: 'layers.json', kind: 'cap', canvas: 'sf-gl', name: 'South pole' },
  north: { id: 'north', dir: 'global/north/', file: 'layers.json', kind: 'cap', canvas: 'sf-gl-north', name: 'North pole' },
};
for (const v of Object.values(VIEWS)) Object.assign(v, { layers: null, G: null, L: {}, files: {}, colour: null, gl: null, ready: null, tried3d: false });
const SOUTH = VIEWS.south, MOON = VIEWS.moon, V = () => VIEWS[S.view];
let sites, GS = null, gsLoading = null, tierInfo = null;
const whenCache = new Map();
const point = id => sites.points.find(p => p.id === id) || sites.landings.find(p => p.id === id) || regions().find(p => p.id === id) || (GS && GS.all.find(p => p.id === id));
// F-88b: NASA's landing regions as a second list at the south pole (sites.json regions_table, with each region's flat
// share at every slope limit and its centre from sites.json regions); a region's marks are averages over its whole box
let regionList = null;
function regions() {
  if (!regionList && sites) regionList = sites.regions_table.map(r => {
    const g = sites.regions.find(x => x.id === r.id), flat = g && typeof g.flat === 'object' ? g.flat : { 5: r.flat, 8: r.flat, 10: r.flat, 15: r.flat };
    return { ...r, id: 'rg_' + r.id, kind: 'nasa region', flat, xy_m: g ? mapXY(g.centre.lat, g.centre.lon) : null, size_km: g?.size_km, rebuilt: !!g?.source?.grid };
  });
  return regionList || [];
}
const ours = p => p.ranked === false;
const short = p => (ours(p) ? 'Our base' : label(p));
const when = async id => { if (!whenCache.has(id)) whenCache.set(id, json(`when/${id}.json`).then(w => ({ ...w, st: states(w) }))); return whenCache.get(id); };
// plain names on the page: the data's short name where it has one, and plain words for the parts a lander left behind;
// the full name stays in p.full_name (shown at Details depth)
const PLAIN = [[/ LM descent stage$/, ' lander'], [/ LM ascent stage$/, " lander's top half", ' ascent stage'], [/ S-IVB$/, ' rocket stage'], [/ subsatellite$/, ' small satellite'], [/Chandraya'an/, 'Chandrayaan'], [/^IM-2 landing position$/, 'Mons Mouton', 'IM-2 landing position']];   // F-93: "IM-2" means nothing at Simple depth; the place's own name does
// (LEAD: "lander's top half" at Simple depth, "ascent stage" at Details: p.name_d is the Details name where it differs)
function plainNames(list, short = {}) {
  for (const p of list) {
    if (p.full_name) continue; p.full_name = p.name; let n = short[p.id] || p.short_name || p.name, d = n;
    for (const [a, b, c] of PLAIN) { n = n.replace(a, b); d = d.replace(a, c || b); }
    p.name = n; if (d !== n) p.name_d = d; if (p.what && n !== p.full_name) p.what = p.what.split(p.full_name).join(n);
  }
}
const details = () => document.documentElement.dataset.depth === 'details';
const label = p => (details() && p.name_d) || p.name;
// the region a south-pole place lies in, as NASA names it (from the data's full name, e.g. "... (Mons Mouton Plateau region)")
const regionOf = p => (p.full_name || '').match(/\(([^)]+?) region\)/)?.[1];
const named = p => !!p.when || p.named === true;   // a dossier: the places with hour-by-hour data and the whole-Moon list's named places
const isLanding = p => p.kind === 'landing' || (!!p.date && !p.rank_probability && !ours(p));

// the whole-Moon places (sites_global.json): every place once; the north cap's own list; ice for the south places
function globalSites() {
  if (!gsLoading) gsLoading = json('global/sites_global.json').then(g => {
    g.all = [...g.points, ...g.regions, ...g.landings];
    plainNames(g.all, Object.fromEntries(sites.points.map(p => ['pt_' + p.id, p.name])));
    g.northList = g.all.filter(p => p.lat >= 75).map(p => Object.assign(p, { xy_n: mapXYNorth(p.lat, p.lon) })).filter(p => p.xy_n.every(v => Math.abs(v) < 304000));   // on the north map's square
    for (const p of sites.points) { const q = g.points.find(x => x.id === 'pt_' + p.id); if (q) p.ice = q.ice; }
    GS = g; return g;
  });
  return gsLoading;
}
function places(id = S.view) {   // the pins of a view
  if (id === 'south') return S.which === 'regions' ? regions() : [...sites.points, ...sites.landings.filter(l => !l.same_as_point)];
  if (!GS) return null;
  return id === 'north' ? GS.northList : GS.all;
}
function ranked(id = S.view) { return id === 'south' ? (S.which === 'regions' ? regions() : sites.points.filter(p => p.ranked)) : places(id); }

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
  const rk = sites.points.filter(p => p.ranked), best = [...rk].sort((a, b) => b.rank_probability[0] - a.rank_probability[0])[0];
  const big = (v, label) => el('li', {}, el('span', { class: 'big', text: v }), el('span', { class: 'label', text: label }));
  $('sf-counts').replaceChildren(big(String(rk.length), 'places near the south pole, hour by hour'), big(String(sites.when.months), 'months on the Moon'),
    big(sites.robustness.points.scenarios.toLocaleString('en-US'), 'ways of weighing the three needs'));
  const fact = (tone, v, u, label) => el('li', { class: 'fact', 'data-tone': tone }, el('span', { class: 'big' }, el('span', { class: 'v', text: v }), u ? el('span', { class: 'u', text: ' ' + u }) : null), el('span', { class: 'label', text: label }));
  const worst = [...rk].sort((a, b) => a.when.both_pct - b.when.both_pct)[0], night = best.when.longest_night_h.hours;
  $('sf-facts').replaceChildren(
    fact('good', String(Math.round(best.rank_probability[0] * 100)), 'in 100', `How often ${best.name} came first when we weighed the three needs in many ways.`),
    fact('caution', String(Math.round(night / 24)), 'days', `The longest night at ${best.name} in these twelve months. A base must store power for it.`),
    fact('bad', String(Math.round(worst.when.both_pct)), '%', `Share of hours with the Sun and Earth both up at ${worst.name}, the lowest of the places.`));
}

// ---------------------------------------------------------------- Where: the list, the card, the sliders
const ROWS = { moon: 8, north: 12, south: 12 };
let shownTiers = [];
const noun = () => (S.view === 'south' && S.which === 'regions' ? 'regions' : 'places');
function renderRank() {
  const list = ranked(), any = S.w.some(v => v > 0);
  if (!list) { $('sf-rank').replaceChildren(); $('sf-best').textContent = 'Loading the places.'; return; }
  const t = tiers(list, S.w, S.limit); shownTiers = t.slice(0, ROWS[S.view]);
  const row = (p, n, s) => el('li', {}, el('button', { type: 'button', class: 'sf-row', 'data-id': p.id, 'aria-pressed': String(S.sel === p.id && !S.tie) },
    el('span', { class: 'n', text: n }), el('span', { class: 'name', text: short(p) }),
    el('span', { class: 'bar', 'aria-hidden': 'true' }, el('i', { style: `width:${s.toFixed(1)}%` })), el('span', { class: 's', text: String(Math.round(s)) })));
  const tie = (x, i) => el('li', { class: 'tie' }, el('button', { type: 'button', class: 'sf-row', 'data-tie': String(i), 'aria-pressed': String(S.tie === i) },
    el('span', { class: 'n', text: String(x.rank) }), el('span', { class: 'name', text: `${x.places.length} ${noun()} tie` }),
    el('span', { class: 'bar', 'aria-hidden': 'true' }, el('i', { style: `width:${x.score.toFixed(1)}%` })), el('span', { class: 's', text: String(Math.round(x.score)) })));
  const base = S.view === 'south' && S.which === 'places' ? sites.points.find(ours) : null;
  $('sf-rank').replaceChildren(...shownTiers.map((x, i) => (x.places.length > 1 ? tie(x, i) : row(x.places[0], String(x.rank), x.score))),
    ...(base ? [el('li', { class: 'ours' }, row(base, '·', score(base, S.w, S.limit)).firstChild)] : []));
  const top = t[0], kids = [];
  if (!any) kids.push('Move a slider to the right to rank the places.');
  else if (top.places.length > 1) {
    const plains = top.places.every(p => p.earth >= 99 && Math.abs(p.lat) < 75);
    const few = top.places.length <= 3 ? top.places.map(short).join(' and ') : `${top.places.length} ${noun()}`;
    kids.push(el('b', { text: `${few} tie for first` }), plains ? ': flat plains on the near side, not the poles.' : '. Their order inside the tie means nothing.');
  } else kids.push(el('b', { text: short(top.places[0]) }), ' comes first with these weights.');
  if (base && any) kids.push(' Our base is in the list to compare. It is not ranked.');
  if (S.view === 'south' && S.which === 'regions' && any) kids.push(` Each region's marks are the average over its whole box. ${sites.regions_missing?.length ? `${sites.regions_missing.length} of ${sites.regions_table.length + sites.regions_missing.length} regions could not be loaded.` : ''}`);
  if (S.view === 'moon' && any && !S.w[3]) kids.push(' The poles matter for ice in craters that never see the Sun, and for rims lit most of the year.');
  if (S.view === 'moon' && any) kids.push(' ', S.w[3] ? el('span', { text: 'Ice nearby now counts.' }) : el('button', { class: 'btn sf-addice', type: 'button', text: 'Add ice to what matters', onclick: addIce }));
  $('sf-best').replaceChildren(...kids);
}
function addIce() { $('sf-w3').value = '5'; weightsChanged(); if (S.view === 'moon') MOON.gl?.lookAt(-72, 10, 3.4); }
const mark = (v, label, plain = false) => el('li', {}, el('b', { text: v == null ? '–' : plain ? String(Math.round(v)) : pct(v) }), ' ' + label);
const lonText = lon => (lon <= 180 ? `${lon.toFixed(1)}° E` : `${(360 - lon).toFixed(1)}° W`);
function marks(p) {
  const out = [mark(p.flat[S.limit], 'flat ground'), mark(p.sun, 'sunlight'), mark(p.earth, 'Earth in view')];
  if (p.flat_5m?.tile) out.splice(1, 0, mark(p.flat_5m[S.limit], 'flat on the 5 m map'));
  if (p.ice != null && (S.view !== 'south' || S.w[3] > 0)) out.push(mark(p.ice, 'ice nearby'));
  return el('ul', { class: 'sf-marks' }, ...out);
}
function renderCard() {
  const card = $('sf-card');
  if (S.tie != null && shownTiers[S.tie]) {   // a tie: its places, in no order
    const x = shownTiers[S.tie], names = x.places.map(short), cut = names.slice(0, 10);
    card.replaceChildren(el('div', { class: 'sf-card-main' }, el('p', { class: 'eyebrow', text: `${x.places.length} ${noun()} with the same score` }),
      el('h3', { text: `A tie at ${Math.round(x.score)}` }),
      el('p', { class: 'small', text: `${cut.join(', ')}${names.length > cut.length ? ` and ${names.length - cut.length} more` : ''}. The order inside a tie means nothing.` })));
    return;
  }
  if (S.pick?.south) { renderSouthPick(card); return; }
  if (S.pick) {   // a spot on the globe, from the layers
    const { lat, lon, v } = S.pick;
    card.replaceChildren(el('div', { class: 'sf-card-main' }, el('p', { class: 'eyebrow', text: 'This spot' }),
      el('h3', { text: `${Math.abs(lat).toFixed(1)}° ${lat >= 0 ? 'N' : 'S'}, ${lonText(lon)}` }),
      el('p', { class: 'small', text: Math.abs(lat) < 65 ? 'Sunlight and Earth here are for a Moon without hills.' : 'Sunlight and Earth here come from NASA\'s maps with the real hills.' })),
    el('ul', { class: 'sf-marks' }, mark(v.flat, 'flat ground'), mark(v.sun, 'sunlight'), mark(v.earth, 'Earth in view'), mark(v.ice, 'ice nearby'), mark(v.score, 'score', true)));
    return;
  }
  const p = S.sel && point(S.sel);
  if (!p) { card.replaceChildren(el('p', { class: 'small', text: 'Pick a place in the list or on the map.' })); return; }
  if (p.kind === 'nasa region') {
    card.replaceChildren(el('div', { class: 'sf-card-main' }, el('p', { class: 'eyebrow', text: "One of NASA's landing regions" }), el('h3', { text: p.name }),
      el('p', { class: 'small', text: `The marks are averages over its box, about ${Math.round(p.size_km?.[0] || 20)} km wide. Its best square scores ${Math.round(p.best_cell_score)}.` }),
      p.rebuilt ? el('p', { class: 'small details-only', text: "USGS's map grid for this region sits behind a captcha, so we rebuilt it from NASA's outline of the region. The same rule gives the other eight grids exactly." }) : null), marks(p));
    return;
  }
  const landing = isLanding(p), south = S.view === 'south';
  const text = south && landing ? `${p.name} landed here in ${new Date(p.date).getUTCFullYear()} and ended on its side. Our map calls ${pct(p.flat['8'])} of the ground around it flat. A map this coarse cannot see small craters.`
    : p.what || null;
  const kids = [el('div', { class: 'sf-card-main' }, el('p', { class: 'eyebrow', text: landing ? (p.outcome === 'Impact' ? 'A spacecraft hit the Moon here' : p.outcome === 'Crewed Landing' ? 'Astronauts landed here' : p.outcome === 'Rover' ? 'A rover drove here' : 'A lander came down here') : ours(p) ? 'The base in the rest of this site' : p.kind === 'region centre' ? "The middle of one of NASA's landing regions" : 'Picked place' }),
    el('h3', { text: ours(p) ? 'LunarHaul base' : label(p) }),
    text ? el('p', { class: 'small', text }) : null,
    p.full_name && p.full_name !== p.name ? el('p', { class: 'small details-only', text: `Full name: ${p.full_name}` }) : null,
    p.source?.confirmed === false ? el('p', { class: 'small sf-warn', text: 'Position not yet checked by us.' }) : null,
    south && p.when ? el('p', { class: 'small', text: 'Its skyline and hours are the exact ones, from the fine map. Click anywhere else on the map for the hours of that spot.' }) : null),
  marks(p)];
  if (named(p) && !(landing && south)) kids.push(el('button', { class: 'btn primary', type: 'button', id: 'sf-open', text: 'Open dossier', onclick: openDossier }));
  card.replaceChildren(...kids);
}
function select(id, { look = false } = {}) {
  S.sel = id; S.tie = null; S.pick = null;
  for (const b of document.querySelectorAll('#sf-rank .sf-row, #sf-pins .sf-pin')) { b.setAttribute('aria-pressed', String(b.dataset.id === id)); b.classList.remove('tied'); }
  renderCard();
  const p = point(id);
  if (look && p && S.view === 'moon') MOON.gl?.lookAt(p.lat, p.lon);
  placePins();
}
// F-94: a click on the south-pole map away from the named places: the skyline from BACKEND's small network (E69), fed
// the 800 m map. F-97: the Sun's and Earth's directions at the spot itself, for every hour of the twelve months, from
// BACKEND's ephemeris (B-137, ephemeris_12mo.json; src/finder/ephemeris.js), so the card shows the whole year. The
// terrain (781 kB), the weights and the ephemeris (180 kB) load on the first click only.
let NET = null;
const skyNet = () => NET || (NET = (async () => {
  const [mod, buf, w] = await Promise.all([import('./skyline.js'), fetch(DATA + 'skyline/coarse_terrain_800m.bin').then(r => { if (!r.ok) throw new Error('terrain: ' + r.status); return r.arrayBuffer(); }), json('skyline/skyline_net_weights.json')]);
  let bytes = new Uint8Array(buf);
  if (bytes[0] === 0x1f && bytes[1] === 0x8b) bytes = new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
  return { ...mod, z: mod.decodeCoarse(bytes), w };
})().catch(e => { NET = null; throw e; }));
let EPH = null, SPOT = null;   // F-98: the last picked spot's year, in the shape of a when file, for the When step
const SPOT_ID = '_spot';
const ephem = () => EPH || (EPH = Promise.all([import('./ephemeris.js'), json('ephemeris_12mo.json')]).then(([m, d]) => ({ ...m, E: m.decodeEphemeris(d) })).catch(e => { EPH = null; throw e; }));
const TRAINED_M = Math.hypot(...mapXY(-83.5, 0));   // the network learned on ground from 83.5 S to the pole
const SNAP_M = 1200;   // a click this close to a named place opens that place, with its exact skyline
async function pickSouth(xy) {
  const near = sites.points.filter(p => p.when && p.xy_m).map(p => [p, Math.hypot(p.xy_m[0] - xy[0], p.xy_m[1] - xy[1])]).sort((a, b) => a[1] - b[1]);
  if (near.length && near[0][1] < SNAP_M) { select(near[0][0].id); return; }
  const [lat, lon] = latLon(xy), P = { south: true, xy, lat, lon, loading: true };
  S.pick = P; S.sel = null; S.tie = null;
  for (const b of document.querySelectorAll('#sf-rank .sf-row, #sf-pins .sf-pin')) { b.setAttribute('aria-pressed', 'false'); b.classList.remove('tied'); }
  if (Math.hypot(xy[0], xy[1]) > TRAINED_M || !near.length) { P.loading = false; P.out = true; renderCard(); placePins(); showCard(); return; }
  renderCard(); placePins(); showCard();
  try {
    const [net, eph] = await Promise.all([skyNet(), ephem()]), t0 = performance.now(), sky = net.skyline(net.z, net.w, xy[0], xy[1]), ms = performance.now() - t0;
    const ground = net.sample(net.z, net.N, net.PX, xy[0], xy[1]), t1 = performance.now();
    // E67's rule at the spot: a body is up when its centre clears the skyline 2.5 m above the ground
    const st = eph.yearStates(eph.E, lat, lon, ground + eph.E.hObs, (az, el) => net.above(sky.at25, lon, az, el)), Y = eph.yearSummary(eph.E, st);
    Object.assign(P, { loading: false, st, Y, limit: eph.YEAR_LIMIT, start: eph.E.startUtc, ms, yearMs: performance.now() - t1, ground });
    SPOT = { id: SPOT_ID, lat, lon, st, months: Y.months, start_utc: eph.E.startUtc, limit: eph.YEAR_LIMIT };
  } catch (e) { console.error(e); Object.assign(P, { loading: false, err: true }); }
  if (S.pick === P) { renderCard(); placePins(); }
}
// on a phone the card sits under the map: bring it into view after a tap, so the answer is seen
function showCard() {
  const card = $('sf-card'), r = card.getBoundingClientRect();
  if (matchMedia('(max-width: 56.25em)').matches && (r.top > innerHeight - 80 || r.bottom < 0)) card.scrollIntoView({ block: 'nearest', behavior: reduced() ? 'auto' : 'smooth' });
}
function renderSouthPick(card) {
  const P = S.pick, kids = [el('p', { class: 'eyebrow', text: 'This spot' }), el('h3', { text: `${Math.abs(P.lat).toFixed(2)}° S, ${lonText(P.lon)}` })];
  let bar = null;
  if (P.out) kids.push(el('p', { class: 'small', text: 'We give hours only nearer the pole than 83.5° south. The network never saw ground farther out.' }));
  else if (P.loading) kids.push(el('p', { class: 'small', text: 'Working out the skyline here.' }));
  else if (P.err) kids.push(el('p', { class: 'small', text: 'The skyline did not load. The map and the list still work.' }));
  else {
    const Y = P.Y;
    kids.push(el('p', { class: 'small', text: "This skyline is a small network's best guess from a coarse map. On average it is off by about a third of a degree." }),
      el('ul', { class: 'sf-year-say' }, el('li', {}, el('b', { text: `Sun up ${pct(Y.sun_pct)}` }), ` of the year; longest dark spell ${days(Y.night_h)}.`),
        el('li', {}, el('b', { text: `Earth in view ${pct(Y.earth_pct)}` }), ` of the year; longest time without it ${days(Y.no_earth_h)}.`)),
      el('p', { class: 'small sf-year-limit', text: P.limit }));   // F-97b: how far off the guess can be (ephemeris.js YEAR_LIMIT, guarded by a test)
    const key = document.querySelector('#sf-when .hb-key');
    let a = 0;
    const rows = Y.months.map((m, k) => { const b = a + m.hours, label = dateAt(P.start, a), row = el('li', {}, el('span', { class: 'sf-year-m', text: label.replace(/ \d{4}$/, '') }), hourbar(P.st, a, b, `The month from ${label}`)); a = b; return row; });
    bar = el('div', { class: 'sf-card-bar' }, el('p', { class: 'small', text: 'Month by month, hour by hour:' }), el('ol', { class: 'sf-year', 'aria-label': 'The twelve months at this spot' }, ...rows), key ? key.cloneNode(true) : null,
      el('p', { class: 'small details-only', text: `The Sun's and Earth's directions here come from NASA's tables of where they are, worked out for this spot for every hour from ${dateAt(P.start)}.` }),
      el('p', {}, el('button', { class: 'btn', type: 'button', 'data-go': 'when', 'data-one': SPOT_ID, text: 'See all 12 months' })));
  }
  card.replaceChildren(...[el('div', { class: 'sf-card-main' }, ...kids), bar].filter(Boolean));
  if (P.ms != null) { card.dataset.skylineMs = P.ms.toFixed(1); card.dataset.yearMs = P.yearMs.toFixed(1); } else { delete card.dataset.skylineMs; delete card.dataset.yearMs; }
}
function selectTie(i) {
  S.tie = i; S.sel = null; S.pick = null;
  const ids = new Set(shownTiers[i].places.map(p => p.id));
  for (const b of document.querySelectorAll('#sf-rank .sf-row')) b.setAttribute('aria-pressed', String(b.dataset.tie === String(i)));
  for (const b of document.querySelectorAll('#sf-pins .sf-pin')) { b.setAttribute('aria-pressed', 'false'); b.classList.toggle('tied', ids.has(b.dataset.id)); }
  renderCard();
}
$('sf-rank').addEventListener('click', e => { const b = e.target.closest('.sf-row'); if (!b) return; if (b.dataset.tie != null) selectTie(+b.dataset.tie); else select(b.dataset.id, { look: true }); });
$('sf-pins').addEventListener('click', e => { const b = e.target.closest('.sf-pin'); if (b) { select(b.dataset.id); showCard(); } });

let composeQueued = false;
function pickTop() { const t0 = shownTiers[0]; if (!t0) renderCard(); else if (t0.places.length > 1) selectTie(0); else select(t0.places[0].id); }
// the weights or the slope limit changed: rank again; a picked tie or nothing picked follows the new top, a spot is read again
function rerank() {
  const wasTie = S.tie != null;
  const refresh = () => { S.tie = null; renderRank(); labelPins(); if (S.pick) pickAt(S.pick.lat, S.pick.lon); else if (wasTie || !S.sel) pickTop(); else renderCard(); };
  refresh();
  return S.w[3] > 0 ? iceReady().then(refresh) : Promise.resolve();
}
function weightsChanged() {
  S.w = [0, 1, 2, 3].map(i => +$(`sf-w${i}`).value);
  S.w.forEach((v, i) => { $(`sf-w${i}-o`).textContent = String(v); });
  rerank().then(() => { if (S.layer === 'score') queueCompose(); });
  if (S.layer === 'score') queueCompose();
}
const queueCompose = () => { if (!composeQueued) { composeQueued = true; requestAnimationFrame(() => { composeQueued = false; compose(); }); } };
for (const i of [0, 1, 2, 3]) $(`sf-w${i}`).addEventListener('input', weightsChanged);
$('sf-limit').addEventListener('change', async e => {
  S.limit = e.target.value; rerank();
  const v = V(); if (v.layers) { await need(v, [`flat_${S.limit}`]); compose(); }
});

function renderLayers() {
  $('sf-layers').replaceChildren(...LAYERS.map(([id, name]) => el('button', { class: 'btn', type: 'button', 'data-layer': id, 'aria-pressed': String(S.layer === id), text: name })));
  const [, , lo, hi, say] = LAYERS.find(l => l[0] === S.layer); $('sf-say').textContent = say;
  const stops = [0, 25, 50, 75, 100].map(v => `rgb(${RAMPS[S.layer](v).map(Math.round).join(' ')}) ${v}%`);
  const [bar, a, b] = $('sf-ramp').children;
  bar.style.background = `linear-gradient(90deg, ${stops.join(', ')})`; a.textContent = lo; b.textContent = hi;
}
$('sf-layers').addEventListener('click', async e => {
  const b = e.target.closest('[data-layer]'); if (!b) return;
  S.layer = b.dataset.layer; renderLayers();
  if (S.layer === 'ice' || (S.layer === 'score' && S.w[3] > 0)) await iceReady();
  compose();
});

// ---------------------------------------------------------------- Where: the views
function renderViews() {
  for (const b of $('sf-views').querySelectorAll('[data-view]')) b.setAttribute('aria-pressed', String(b.dataset.view === S.view));
  $('sf-moonnote').hidden = S.view !== 'moon'; $('sf-which').hidden = S.view !== 'south';
}
$('sf-which').addEventListener('click', e => {
  const b = e.target.closest('[data-which]'); if (!b || b.dataset.which === S.which) return;
  S.which = b.dataset.which; S.sel = null; S.tie = null;
  for (const x of $('sf-which').children) x.setAttribute('aria-pressed', String(x === b));
  $('sf-which').previousElementSibling.textContent = `The ${noun()}, best first`;
  renderRank(); renderPins(); pickTop(); placePins();
});
$('sf-views').addEventListener('click', e => {
  const b = e.target.closest('[data-view]'); if (!b || b.dataset.view === S.view) return;
  try { localStorage.setItem('lunarhaul.finderView', b.dataset.view); } catch { /* storage off */ }
  openView(b.dataset.view);
});

async function meta(v) {   // the view's layers.json and grid
  if (!v.layers) { v.layers = await json(v.dir + v.file); v.G = v.kind === 'globe' ? gridEq(v.layers) : grid(v.layers); }
  return v;
}
// a named channel: the file and the byte offset in its RGBA pixels (a grey + alpha file keeps its second channel in alpha)
function source(v, name) {
  for (const files of [v.layers.light?.files, v.layers.files]) if (files) for (const [file, f] of Object.entries(files)) {
    const i = (f.channels || []).indexOf(name); if (i >= 0) return { file, off: f.channels.length === 2 ? [0, 3][i] : i, channels: f.channels };
  }
  return null;
}
const image = f => new Promise((ok, fail) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => fail(new Error(`${f} did not load`)); i.src = DATA + f; });
async function need(v, names) {   // load the files that hold these channels; every channel of a loaded file is kept
  await meta(v);
  const wanted = names.filter(n => !v.L[n]).map(n => source(v, n)).filter(Boolean);
  await Promise.all([...new Set(wanted.map(c => c.file))].map(file => {
    if (!v.files[file]) v.files[file] = image(v.dir + file).then(im => {
      const { w, h } = v.G, c = el('canvas', { width: w, height: h }), x = c.getContext('2d', { willReadFrequently: true });
      x.drawImage(im, 0, 0); const d = x.getImageData(0, 0, w, h).data, chans = wanted.find(q => q.file === file).channels;
      chans.forEach((name, i) => { const a = new Uint8Array(w * h), off = chans.length === 2 ? [0, 3][i] : i; for (let k = 0, o = off; k < a.length; k++, o += 4) a[k] = d[o]; v.L[name] = a; });
    });
    return v.files[file];
  }));
}
const baseChannels = v => [`flat_${S.limit}`, 'sun', 'earth', 'hillshade', ...(v.kind === 'cap' ? ['has_data'] : [])];
// ice for a pole's map: the whole-Moon ice layer read at each square's latitude and longitude
async function iceReady() {
  await globalSites();
  const v = V();
  if (v.kind === 'globe') return need(v, ['ice']);
  await need(MOON, ['ice']); await meta(v);
  if (!v.L.ice) {
    const { w, h } = v.G, a = new Uint8Array(w * h), toLL = v.id === 'north' ? latLonNorth : latLon;
    for (let r = 0, k = 0; r < h; r++) for (let c = 0; c < w; c++, k++) { const [lat, lon] = toLL(v.G.toMetres(c, r)), [mc, mr] = MOON.G.toPixel(lat, lon); a[k] = MOON.L.ice[Math.min(MOON.G.h - 1, mr | 0) * MOON.G.w + Math.min(MOON.G.w - 1, mc | 0)]; }
    v.L.ice = a;
  }
  if (v.id === 'south') { const b = sites.points.find(ours); if (b && b.ice == null) { const [c, r] = v.G.toPixel(b.xy_m), q = v.L.ice[(r | 0) * v.G.w + (c | 0)]; b.ice = q ? (q - 1) / 2.54 : 0; } }
}

// one colour per byte value: 0 = no data (grey), else the layer's ramp at (v - 1) / 254 * 100
const LUT = {};
for (const id of Object.keys(RAMPS)) { const t = LUT[id] = new Uint8Array(768); t[0] = t[1] = t[2] = 96; for (let v = 1; v < 256; v++) { const c = RAMPS[id]((v - 1) / 2.54); t[3 * v] = c[0]; t[3 * v + 1] = c[1]; t[3 * v + 2] = c[2]; } }
function paint(v, ctx, colour) {   // colour: false paints the plain grey ground
  const { w, h } = v.G, n = w * h, im = ctx.createImageData(w, h), d = im.data, L = v.L, lut = LUT[S.layer], [a, b, c, e] = S.w;
  const flat = L[`flat_${S.limit}`], ice = L.ice, mask = L.has_data, shade = L.hillshade, useIce = e > 0 && ice, sum = a + b + c + (useIce ? e : 0);
  const layer = S.layer === 'flat' ? flat : S.layer === 'ice' ? ice : L[S.layer];
  for (let i = 0, o = 0; i < n; i++, o += 4) {
    d[o + 3] = 255;
    if (mask && !mask[i]) { d[o] = 7; d[o + 1] = 11; d[o + 2] = 20; continue; }
    const k = 0.42 + 0.8 * (shade && shade[i] ? (shade[i] - 1) / 254 : 0.5);
    if (!colour) { d[o] = d[o + 1] = d[o + 2] = Math.min(255, 215 * k); continue; }
    let q = layer ? layer[i] : 0;
    if (S.layer === 'score') { const f = flat[i], s = L.sun[i], t = L.earth[i]; q = f && s && t && sum > 0 ? Math.round((a * f + b * s + c * t + (useIce ? e * Math.max(1, ice[i]) : 0)) / sum) : 0; }
    d[o] = Math.min(255, lut[3 * q] * k); d[o + 1] = Math.min(255, lut[3 * q + 1] * k); d[o + 2] = Math.min(255, lut[3 * q + 2] * k);
  }
  ctx.putImageData(im, 0, 0);
  if (v.id === 'south') {   // the regions: the outline of each survey grid, a thin light line
    ctx.lineWidth = 1.6; ctx.strokeStyle = 'rgba(255,255,255,0.92)'; ctx.setLineDash([4, 2.5]);
    for (const r of sites.regions) { ctx.beginPath(); r.outline_xy_m.forEach((xy, i) => { const [x, y] = v.G.toPixel(xy); if (i) ctx.lineTo(x, y); else ctx.moveTo(x, y); }); ctx.closePath(); ctx.stroke(); }
    ctx.setLineDash([]);
  }
}
function compose() {
  const v = V(); if (!v.colour || !v.L.sun || !v.L[`flat_${S.limit}`]) return;
  paint(v, v.colour.getContext('2d'), true);
  if (v.gl) v.gl.refresh();
  else { const m = $('sf-map'); m.width = v.G.w; m.height = v.G.h; m.getContext('2d').drawImage(v.colour, 0, 0); m.classList.toggle('eq', v.kind === 'globe'); }
}

// pins: the ranked places (their rank inside), our base (a ring) and the landings (a diamond); on the whole Moon only
// the named places carry their names until picked
function renderPins() {
  const list = places() || [];
  const pin = (p, kind, quiet) => el('button', { type: 'button', class: `sf-pin ${kind}${quiet ? ' quiet' : ''}`, 'data-id': p.id, 'aria-pressed': String(S.sel === p.id) }, el('i', {}),
    el('span', { text: S.view === 'south' && kind === 'landing' ? p.name.replace(/^IM-\d\s+/, '') + ' lander' : short(p) }));
  $('sf-pins').replaceChildren(...list.map(p => S.view === 'south' ? pin(p, ours(p) ? 'ours' : p.rank_probability || p.kind === 'nasa region' ? 'place' : 'landing') : pin(p, p.kind === 'landing' ? 'landing' : 'place', S.view === 'moon' && !p.named)));
  labelPins();
}
function labelPins() {
  const list = ranked(); if (!list) return;
  const order = new Map(); for (const t of tiers(list, S.w, S.limit)) for (const p of t.places) order.set(p.id, t.rank);
  for (const b of $('sf-pins').children) {
    const p = point(b.dataset.id), n = order.get(p.id), landing = isLanding(p);
    b.firstChild.textContent = n && !landing && S.view !== 'moon' ? String(n) : '';
    b.setAttribute('aria-label', ours(p) ? 'Our base, not ranked' : n ? `${p.name}: place ${n} of ${order.size}` : `${p.name}: a lander came down here`);
  }
}
function xyOf(p) { return S.view === 'north' ? p.xy_n : p.xy_m; }
function placePins() {
  const v = V(), view = $('sf-view').getBoundingClientRect(), pins = [...$('sf-pins').children], spots = [];
  const flat = !v.gl && $('sf-map').getBoundingClientRect();
  for (const b of pins) {
    const p = point(b.dataset.id); let x, y, show = true;
    if (v.kind !== 'globe' && !xyOf(p)) show = false;
    else if (v.gl) ({ x, y, show } = v.kind === 'globe' ? v.gl.project(p.lat, p.lon) : v.gl.project(xyOf(p), p.height_m || 0));
    else if (v.G && v.L.sun) { const [c, r] = v.kind === 'globe' ? v.G.toPixel(p.lat, p.lon) : v.G.toPixel(xyOf(p)); x = flat.left - view.left + c / v.G.w * flat.width; y = flat.top - view.top + r / v.G.h * flat.height; }
    else show = false;
    b.hidden = !show || x < 0 || y < 0 || x > view.width || y > view.height;
    if (!b.hidden) { b.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`; spots.push({ b, x, y }); }
  }
  placeSpot(v, view, flat);
  // on a phone only the picked pin and the two nearest it carry names (F-88b), each only where it fits
  const phone = matchMedia('(max-width: 56.25em)').matches, picked = spots.find(s => s.b.getAttribute('aria-pressed') === 'true');
  for (const s of spots) s.b.classList.remove('near');
  if (phone && picked) spots.filter(s => s !== picked && !s.b.classList.contains('quiet')).sort((a, b) => Math.hypot(a.x - picked.x, a.y - picked.y) - Math.hypot(b.x - picked.x, b.y - picked.y)).slice(0, 2).forEach(s => s.b.classList.add('near'));
  spots.sort((a, b) => (b === picked) - (a === picked));   // the picked name is placed first
  // names: beside the dot where there is room (right, left, above, below), never on another dot or name
  const taken = spots.map(s => [s.x - 12, s.y - 12, s.x + 12, s.y + 12]);
  if (!phone) for (const q of document.querySelectorAll('#sf-stage > .fpanel, #sf-3d:not([hidden]), #sf-zoom:not([hidden])')) { const r = q.getBoundingClientRect(); taken.push([r.left - view.left, r.top - view.top, r.right - view.left, r.bottom - view.top]); }
  const hit = (r, own) => taken.some((t, i) => i !== own && r[0] < t[2] && r[2] > t[0] && r[1] < t[3] && r[3] > t[1]);
  spots.forEach((s, i) => {
    if (s.b.classList.contains('quiet') && s.b.getAttribute('aria-pressed') !== 'true') return;
    if (phone && s !== picked && !s.b.classList.contains('near')) return;
    const w = s.b.lastChild.offsetWidth || 90, h = 20;
    const at = { right: [s.x + 15, s.y - h / 2, s.x + 15 + w, s.y + h / 2], left: [s.x - 15 - w, s.y - h / 2, s.x - 15, s.y + h / 2], above: [s.x - w / 2, s.y - 15 - h, s.x + w / 2, s.y - 15], below: [s.x - w / 2, s.y + 15, s.x + w / 2, s.y + 15 + h] };
    const side = Object.keys(at).find(k => at[k][0] > 2 && at[k][2] < view.width - 2 && !hit(at[k], i)) || (S.view === 'moon' || (phone && s !== picked) ? 'none' : 'right');
    s.b.dataset.side = side; if (at[side]) taken.push(at[side]);
  });
}
let spotEl = null;
function placeSpot(v, view, flat) {   // the ring on a spot picked on the south-pole map (F-94)
  if (!spotEl) { spotEl = el('span', { class: 'sf-spot', 'aria-hidden': 'true' }); $('sf-view').append(spotEl); }
  const P = S.pick; let x, y, show = !!(P?.south && S.view === 'south');
  if (show && v.gl) ({ x, y, show } = v.gl.project(P.xy, P.ground || 0));
  else if (show && v.G) { const [c, r] = v.G.toPixel(P.xy); x = flat.left - view.left + c / v.G.w * flat.width; y = flat.top - view.top + r / v.G.h * flat.height; }
  spotEl.hidden = !show || !(x >= 0 && y >= 0 && x <= view.width && y <= view.height);
  if (!spotEl.hidden) spotEl.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
}
addEventListener('resize', () => { if (S.step === 'where' && sites) placePins(); });
document.documentElement.addEventListener('depthchange', () => { if (S.step === 'where' && sites && places()) { renderRank(); renderPins(); renderCard(); if (S.tie != null) selectTie(S.tie); placePins(); } else if (S.step === 'sure' && sites) renderSure(); });

// a click on the whole Moon: the marks at that spot, read from the layers
function pickAt(lat, lon) {
  const [c, r] = MOON.G.toPixel(lat, lon), k = Math.min(MOON.G.h - 1, r | 0) * MOON.G.w + Math.min(MOON.G.w - 1, c | 0);
  const val = a => (a && a[k] ? (a[k] - 1) / 2.54 : null), v = { flat: val(MOON.L[`flat_${S.limit}`]), sun: val(MOON.L.sun), earth: val(MOON.L.earth), ice: val(MOON.L.ice) };
  v.score = v.flat == null ? null : score({ flat: { [S.limit]: v.flat }, sun: v.sun, earth: v.earth, ice: v.ice || 0 }, S.w, S.limit);
  S.pick = { lat, lon, v }; S.sel = null; S.tie = null;
  for (const b of document.querySelectorAll('#sf-rank .sf-row, #sf-pins .sf-pin')) { b.setAttribute('aria-pressed', 'false'); b.classList.remove('tied'); }
  renderCard();
}
$('sf-map').addEventListener('click', e => {   // the flat maps (no 3D) answer a click too: the whole Moon and the south pole
  const v = V(); if (v.gl || !v.G || (S.view !== 'moon' && S.view !== 'south')) return;
  const r = e.currentTarget.getBoundingClientRect(), c = (e.clientX - r.left) / r.width * v.G.w - 0.5, row = (e.clientY - r.top) / r.height * v.G.h - 0.5;
  if (S.view === 'moon') pickAt(...v.G.toLatLon(c, row)); else pickSouth(v.G.toMetres(c, row));
});

async function openView(id) {
  S.view = id; S.tie = null; S.pick = null;
  const v = V(), note = $('sf-load');
  renderViews(); $('sf-say-spot').hidden = id !== 'south';
  for (const w of Object.values(VIEWS)) { const c = $(w.canvas); if (c) c.hidden = w !== v || !w.gl; }
  $('sf-map').classList.toggle('off', !!v.gl); $('sf-zoom').hidden = !v.gl; $('sf-3d').hidden = true;
  if (v.kind === 'globe' && v.gl && v.gl.view.dist < 1.6) v.gl.zoom(2.5);   // back from a pole: step out again
  note.textContent = 'Loading the map.'; note.hidden = false;
  try {
    if (id !== 'south' || S.w[3] > 0) await globalSites();
    renderRank(); const list = ranked();
    if (!S.sel || !list.some(p => p.id === S.sel)) { const t0 = shownTiers[0]; S.sel = t0 && t0.places.length === 1 ? t0.places[0].id : null; if (t0 && !S.sel) S.tie = 0; }
    renderCard(); renderPins(); renderStatus(); if (S.tie != null) selectTie(S.tie);
    await need(v, baseChannels(v));
    if (S.w[3] > 0 || S.layer === 'ice') await iceReady();
    if (!v.colour) v.colour = el('canvas', { width: v.G.w, height: v.G.h });
    if (S.view !== id) return;   // the visitor moved on while this loaded
    compose(); note.hidden = true; placePins();
  } catch (e) { console.error(e); note.textContent = 'The map did not load. The list of places still works.'; return; }
  if (!v.tried3d) { v.tried3d = true; start3dWhenAble(v); }
}
// 3D: the globe on any WebGL2 device; a pole by itself on tier 2 or better when motion is allowed, a button otherwise
async function start3dWhenAble(v) {
  if (!tierInfo) { const { detectTier } = await import('../stage/tier.js'); tierInfo = await detectTier(); }
  if (tierInfo.tier < 1 || S.view !== v.id) return;
  if (v.kind === 'globe' || (tierInfo.tier >= 2 && !reduced())) { start3d(v); return; }
  const b = $('sf-3d'); b.textContent = tierInfo.tier >= 2 ? 'Show it in 3D' : 'Try 3D anyway'; b.hidden = false;
}
const inflate = async z => new Uint8Array(await new Response(new Blob([z]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
async function start3d(v = V()) {
  const b = $('sf-3d'), note = $('sf-load'); b.hidden = true; note.textContent = 'Loading the 3D view.'; note.hidden = false;
  try {
    const canvas = $(v.canvas);
    if (v.kind === 'globe') {
      const { createGlobe } = await import('./globe.js');
      v.gl = createGlobe({ canvas, colour: v.colour, onPick: pickAt, onPole: pole => openView(pole), onFrame: placePins, lift: () => (matchMedia('(min-width: 56.25em)').matches ? 0.09 : 0), home: matchMedia('(min-width: 56.25em)').matches ? 5.6 : 4.3 });
    } else {
      const [{ createCap }, buf] = await Promise.all([import('./cap3d.js'), fetch(DATA + v.dir + 'height_u16.png').then(r => { if (!r.ok) throw new Error('heights: ' + r.status); return r.arrayBuffer(); })]);
      const height = await png16(buf, inflate), grey = el('canvas', { width: v.G.w, height: v.G.h }); paint(v, grey.getContext('2d'), false);
      v.gl = createCap({ canvas, grid: v.G, height, colour: v.colour, grey, intro: !reduced(), onFrame: placePins, onPick: v.id === 'south' ? xy => pickSouth(xy) : null });
    }
    if (S.view === v.id) { canvas.hidden = false; $('sf-map').classList.add('off'); $('sf-zoom').hidden = false; }
    canvas.tabIndex = 0; note.hidden = true; compose();
    if (import.meta.env.DEV) window.__finder = { VIEWS, S };
  } catch (e) { console.error(e); v.gl = null; $(v.canvas).hidden = true; note.textContent = 'The 3D view did not start here. The flat map shows the same.'; setTimeout(() => { note.hidden = true; }, 5000); compose(); placePins(); }
}
$('sf-3d').addEventListener('click', () => start3d());
$('sf-in').addEventListener('click', () => V().gl?.zoom(0.75));
$('sf-out').addEventListener('click', () => V().gl?.zoom(1 / 0.75));

// search: a place by name, on the whole Moon or near a pole
async function fillNames() {
  await globalSites();
  const seen = new Set(), opts = [];
  for (const p of [...sites.points.filter(q => q.ranked), ...GS.all]) if (!seen.has(p.name)) { seen.add(p.name); opts.push(el('option', { value: p.name })); }
  $('sf-names').replaceChildren(...opts);
}
async function find(q) {
  q = q.trim().toLowerCase(); if (!q) return;
  await globalSites();
  const hit = list => list.find(p => p.name.toLowerCase() === q) || list.find(p => p.name.toLowerCase().startsWith(q)) || list.find(p => p.name.toLowerCase().includes(q));
  const here = hit(places() || []);
  if (here) { select(here.id, { look: true }); return; }
  const southHit = hit(places('south')), any = hit(GS.all);
  if (!any && !southHit) { $('sf-search-say').textContent = 'No place by that name.'; return; }
  const p = southHit && !any ? southHit : any, to = southHit && !any ? 'south' : 'moon';
  S.sel = p.id; await openView(to); select(p.id, { look: true });
}
$('sf-search').addEventListener('change', e => { $('sf-search-say').textContent = ''; find(e.target.value); });
$('sf-search').addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); $('sf-search-say').textContent = ''; find(e.target.value); } });

function renderStatus() {
  if (S.view !== 'south') {
    $('sf-status').replaceChildren(el('span', {}, el('b', { text: 'Data: ' }), S.view === 'moon' ? "NASA LOLA ground heights for the whole Moon, NASA's maps of sunlight and Earth near both poles, and a Moon without hills elsewhere"
      : 'NASA LOLA ground heights near the north pole and long-term maps of sunlight and Earth view'), el('span', { text: `Built ${dateAt((GS?.made || sites.made) + ' 00:00')}` }));
    return;
  }
  const open = sites.points.filter(p => p.ranked && p.source.confirmed === false), missing = sites.regions_missing || [];
  const gaps = [open.length ? `the ${open.length === 1 ? 'position of 1 place is' : `positions of ${open.length} places are`} not yet checked by us` : '', missing.length ? `${missing.length} of ${sites.regions.length + missing.length} regions ${missing.length === 1 ? 'is' : 'are'} missing` : ''].filter(Boolean);
  $('sf-status').replaceChildren(el('span', {}, el('b', { text: 'Data: ' }), 'NASA LOLA ground heights and long-term maps of sunlight and Earth view'), el('span', { text: `Built ${dateAt(sites.made + ' 00:00')}` }),
    el('span', { text: `Dashed boxes: ${sites.regions.length} landing regions NASA named for Artemis III` }), ...(gaps.length ? [el('span', { class: 'sample', text: 'Still open: ' + gaps.join('; ') })] : []));
  $('sf-unchecked').textContent = open.length ? `The positions of ${open.map(p => p.name).join(', ').replace(/, ([^,]*)$/, ' and $1')} come from another tool's list. We could not yet open the papers they come from, so we have not checked them.` : 'Every position on this page was checked by us at the place it was first published.';
}

// ---------------------------------------------------------------- the dossier of one place
function tile(p, layer, title) {   // 16 map dots (12.8 km) around the place, each dot a square; the 1 km circle on top
  const G = SOUTH.G, L = SOUTH.L, data = layer === 'flat' ? L[`flat_${S.limit}`] : layer ? L[layer] : null;
  const N = 16, K = 11, size = N * K, c = el('canvas', { width: size, height: size, role: 'img', 'aria-label': `${title} around ${p.name}` }), x = c.getContext('2d');
  const [pc, pr] = G.toPixel(p.xy_m), c0 = pc - N / 2, r0 = pr - N / 2, lut = layer ? LUT[layer] : null;
  x.fillStyle = '#070b14'; x.fillRect(0, 0, size, size);
  for (let r = Math.floor(r0); r < r0 + N; r++) for (let q = Math.floor(c0); q < c0 + N; q++) {
    if (q < 0 || r < 0 || q >= G.w || r >= G.h) continue;
    const i = r * G.w + q; if (!L.has_data[i]) continue;
    const k = 0.42 + 0.8 * (L.hillshade[i] ? (L.hillshade[i] - 1) / 254 : 0.5), v = data ? data[i] : 0;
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
const share = (v, label, chip) => el('li', {}, el('span', { class: 'big', text: pct(v) }), el('span', { class: 'label' }, label + ' ', el('span', { class: 'vchip', text: chip })));
const bins = p => el('ul', { class: 'sf-bins' }, ...slopeBins(p).map(b => el('li', { class: b.ok ? 'ok' : 'steep' }, el('span', { text: b.label }), el('span', { class: 'bar', 'aria-hidden': 'true' }, el('i', { style: `width:${b.pct.toFixed(1)}%` })), el('span', { text: pct(b.pct) }))));
function openDossier() {
  const p = point(S.sel);
  if (!p.when) { openGlobalDossier(p); return; }
  openSouthDossier(p);
}
function openGlobalDossier(p) {   // a named place of the whole-Moon list: its marks, its ground and where its numbers come from
  const sheet = $('sf-sheet'), smooth = /smooth/i.test(p.sun_earth_kind || '');
  sheet.replaceChildren(...[
    el('div', { class: 'sf-sheet-head' }, el('div', {}, el('p', { class: 'eyebrow', text: 'One place on the whole-Moon map' }), el('h2', { id: 'sf-sheet-h', text: label(p) })),
      el('button', { class: 'btn', type: 'button', text: 'Close', onclick: () => sheet.close() })),
    regionOf(p) ? el('p', { class: 'small', text: `In the region NASA calls ${regionOf(p)}.` }) : null,
    p.what ? el('p', { text: p.what }) : null,
    el('ul', { class: 'counts sf-shares' }, share(p.flat[S.limit], 'flat ground', `under ${S.limit}°`), share(p.sun, 'sunlight', smooth ? 'no hills' : 'long-term'), share(p.earth, 'Earth in view', smooth ? 'no hills' : 'long-term'), share(p.ice, 'ice nearby', p.psr_km != null ? `${Math.round(p.psr_km)} km` : 'over 100 km')),
    el('p', { class: 'small', text: smooth ? 'Sunlight and Earth here are worked out for a Moon without hills. Real hills can block them.' : "Sunlight and Earth here come from NASA's long-term maps, with the real hills." }),
    el('p', { class: 'small', text: p.psr_km != null ? `A crater floor the Sun never reaches lies ${Math.round(p.psr_km)} km away. That does not say ice is there.` : 'No crater floor the Sun never reaches lies within 100 km.' }),
    el('h3', { text: 'How steep is the ground within one kilometre?' }), bins(p),
    el('p', { class: 'small', text: 'One square of this map is about half a kilometre, so the ground looks smoother than it is.' }),
    el('p', { class: 'small details-only', text: `${p.what_detail || ''} Position from: ${p.source?.cited || 'the NSSDCA table'}.` })].filter(Boolean));
  sheet.showModal(); sheet.scrollTop = 0;
}
async function openSouthDossier(p) {
  const sheet = $('sf-sheet'), w = p.when, name = ours(p) ? 'LunarHaul base' : p.name;
  const bar = el('p', { class: 'sf-strip', text: 'Loading the hours.' });
  await need(SOUTH, baseChannels(SOUTH));
  sheet.replaceChildren(...[
    el('div', { class: 'sf-sheet-head' }, el('div', {}, el('p', { class: 'eyebrow', text: 'One point, four layers' }), el('h2', { id: 'sf-sheet-h', text: name })),
      el('button', { class: 'btn', type: 'button', text: 'Close', onclick: () => sheet.close() })),
    p.source.confirmed === false ? el('p', { class: 'small sf-warn', text: "We have not yet checked this spot's position at its original source." }) : null,
    regionOf(p) ? el('p', { class: 'small', text: `In the region NASA calls ${regionOf(p)}.` }) : null,
    p.what ? el('p', { class: 'small' , text: p.what }) : null,
    el('p', { class: 'small details-only', text: `${p.full_name !== name ? `Full name: ${p.full_name}. ` : ''}Position from: ${p.source.cited}.` }),
    el('div', { class: 'sf-tiles' }, tile(p, null, 'The ground'), tile(p, 'flat', 'Flat ground'), tile(p, 'sun', 'Sunlight'), tile(p, 'earth', 'Earth in view')),
    el('p', { class: 'small', text: 'Each square is 800 metres wide. The circle is one kilometre around the point. The arrow points to the south pole.' }),
    el('h3', { text: 'How steep is the ground inside the circle?' }), bins(p),
    el('ul', { class: 'counts sf-shares' }, share(p.flat[S.limit], 'flat ground', `under ${S.limit}°`), share(p.sun, 'sunlight', 'long-term'), share(p.earth, 'Earth in view', 'long-term')),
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
const NET_SAY = "Your spot's skyline is a small network's best guess from a coarse map. On average it is off by about a third of a degree.";
const spotName = () => `Your spot, ${Math.abs(SPOT.lat).toFixed(2)}° S, ${lonText(SPOT.lon)}`;
async function renderWhen() {
  const t = $('sf-when-t'), pts = sites.points, one = S.mode === 'one';
  if (S.one === SPOT_ID && !SPOT) S.one = null;
  if (!S.one) S.one = S.sel && point(S.sel)?.when ? S.sel : pts[0].id;
  $('sf-all').setAttribute('aria-pressed', String(!one)); $('sf-one').setAttribute('aria-pressed', String(one));
  $('sf-pick-l').hidden = !one; $('sf-prev').hidden = $('sf-next').hidden = one;
  // the places, and the picked spot when there is one (F-98): its year from the network's skyline and the ephemeris
  $('sf-pick').replaceChildren(...pts.map(p => el('option', { value: p.id, text: ours(p) ? 'Our base' : p.name })), ...(SPOT ? [el('option', { value: SPOT_ID, text: 'Your spot' })] : []));
  $('sf-pick').value = S.one;
  const isSpot = one && S.one === SPOT_ID, name = (p, i) => (p === SPOT ? 'Your spot' : ours(pts[i]) ? 'Our base' : pts[i].name);
  let files;
  try { files = isSpot ? [SPOT] : [...await Promise.all((one ? [point(S.one)] : pts).map(p => when(p.id))), ...(!one && SPOT ? [SPOT] : [])]; } catch (e) { t.replaceChildren(el('caption', { text: 'The hours did not load.' })); return; }
  const f0 = files[0], line = (label, f, m, next) => {
    const [a, b] = monthSpan(f, m);
    return el('tr', {}, el('th', { scope: 'row', text: label }), el('td', {}, hourbar(f.st, a, b, label), next ? el('span', { class: 'sf-next', text: `${nextText(nextUp(f.st, a, 2), 'Sun')} · ${nextText(nextUp(f.st, a, 1), 'Earth')}` }) : null), el('td', { class: 'num', text: days(count(f.st, a, b, 3)) }));
  };
  const start = m => dateAt(f0.start_utc, monthSpan(f0, m)[0]);
  t.replaceChildren(el('thead', {}, el('tr', {}, el('th', { scope: 'col', text: one ? 'Month' : 'Place' }), el('th', { scope: 'col', text: 'One month on the Moon: 29½ days' }), el('th', { scope: 'col', class: 'num', text: 'Both up' }))),
    el('tbody', {}, ...(one ? f0.months.map((_, m) => line(start(m), f0, m, true)) : files.map((f, i) => line(name(f === SPOT ? SPOT : null, i), f, S.month)))));
  const who = isSpot ? spotName() : ours(point(S.one)) ? 'Our base' : point(S.one)?.name;
  $('sf-month').textContent = one ? `${who}: 12 months from ${start(0)}` : `Month ${S.month + 1} of ${f0.months.length}: from ${start(S.month)}`;
  $('sf-prev').disabled = S.month === 0; $('sf-next').disabled = S.month === f0.months.length - 1;
  // the same two sentences as on the spot's card wherever the spot is shown: a best guess, and how far off it can be
  const withSpot = isSpot || (!one && SPOT);
  $('sf-when-spot').hidden = !withSpot; $('sf-when-spot').textContent = withSpot ? `${NET_SAY} ${SPOT.limit}` : '';
  const top = [...pts].sort((a, b) => b.when.both_pct - a.when.both_pct)[0];
  $('sf-when-note').textContent = `Over the twelve months, the Sun and Earth are up together most at ${ours(top) ? 'our base' : top.name}: ${pct(top.when.both_pct)} of the hours.${one ? ' Under each bar: how long until the Sun and Earth are next up, from the start of that month.' : ''}`;
  try {   // the ground-level figures (Details depth): the Sun's middle above the skyline seen from the ground, and from 2.5 m up
    const all = await Promise.all(pts.map(p => when(p.id)));
    $('sf-when-ground').textContent = 'The Sun up, seen from the ground and from 2.5 m up: ' + pts.map((p, i) => `${ours(p) ? 'our base' : p.name} ${pct(all[i].share_pct.sun_centre_0m)} and ${pct(all[i].share_pct['sun_centre_2.5m'])}`).join('; ') + '.';
  } catch (e) { $('sf-when-ground').textContent = ''; }
}
$('sf-prev').addEventListener('click', () => { S.month = Math.max(0, S.month - 1); renderWhen(); });
$('sf-next').addEventListener('click', () => { S.month = Math.min(sites.when.months - 1, S.month + 1); renderWhen(); });
$('sf-all').addEventListener('click', () => { S.mode = 'all'; renderWhen(); });
$('sf-one').addEventListener('click', () => { S.mode = 'one'; renderWhen(); });
$('sf-pick').addEventListener('change', e => { S.one = e.target.value; renderWhen(); });

// ---------------------------------------------------------------- How sure
const nth = n => ['first', 'second', 'third', 'fourth', 'fifth', 'sixth'][n - 1] || `${n}th`;
const firstList = rows => el('ul', { class: 'sf-first' }, ...rows.map(([name, p, low]) => el('li', {}, el('span', { class: 'name', text: name }),
  el('span', { class: 'bar', 'aria-hidden': 'true' }, el('i', { style: `width:${(p * 100).toFixed(1)}%` })),
  el('span', { class: 'v', text: p ? `first ${inHundred(p)}` : 'never first' }), low ? el('span', { class: 'low', text: low }) : null)));
let skyCardP = null;
const skyCard = () => skyCardP || (skyCardP = json('skyline/skyline_card.json').catch(e => { skyCardP = null; throw e; }));
// "Go deeper" on the network: how its error fell while it learned (skyline_histories.json) and its five tries on ground
// it never saw, against four simpler ways (skyline_card.json errors_per_fold_deg_2.5m)
async function renderNetDeep() {
  const box = $('sf-net'); if (box.dataset.done) return; box.dataset.done = '1';
  try {
    const [c, h] = await Promise.all([skyCard(), json('skyline/skyline_histories.json')]);
    const lines = [...h.folds.map(f => ({ e: f.epochs, cls: 'fold' })), { e: h.final.epochs, cls: 'final' }];
    const all = lines.flatMap(l => l.e.map(e => e['val_mae_2.5m'])), ne = Math.max(...lines.map(l => l.e.length));
    const lo = Math.floor(Math.min(...all) * 20) / 20, hi = Math.ceil(Math.max(...all) * 20) / 20, W = Math.round(Math.min(560, Math.max(300, box.clientWidth || 560))), H = W < 420 ? 190 : 210, L = 44, R = 12, T = 10, B = 34;
    const X = i => L + (i - 1) / (ne - 1) * (W - L - R), Y = v => T + (hi - v) / (hi - lo) * (H - T - B);
    const ticks = []; for (let v = lo; v <= hi + 1e-9; v += 0.05) ticks.push(+v.toFixed(2));
    const svg = `<svg class="sf-net-fig" viewBox="0 0 ${W} ${H}" role="img" aria-label="The network's average error on ground it did not learn from, after each round of learning: it falls from about ${all[0].toFixed(2)} to ${Math.min(...all).toFixed(2)} degrees and then levels off.">`
      + ticks.map(v => `<line class="grid" x1="${L}" x2="${W - R}" y1="${Y(v).toFixed(1)}" y2="${Y(v).toFixed(1)}"/><text class="tick" x="${L - 6}" y="${(Y(v) + 4).toFixed(1)}" text-anchor="end">${v.toFixed(2)}°</text>`).join('')
      + [1, 10, 20, 30].filter(i => i <= ne).map(i => `<text class="tick" x="${X(i).toFixed(1)}" y="${H - B + 16}" text-anchor="middle">${i}</text>`).join('')
      + `<text class="tick" x="${(L + W - R) / 2}" y="${H - 4}" text-anchor="middle">round of learning</text>`
      + lines.map(l => `<polyline class="${l.cls}" points="${l.e.map(e => `${X(e.epoch).toFixed(1)},${Y(e['val_mae_2.5m']).toFixed(1)}`).join(' ')}"/>`).join('') + '</svg>';
    const fig = el('figure', { class: 'sf-net-figure' }); fig.innerHTML = svg;
    fig.append(el('figcaption', { class: 'small', text: 'Average error of the skyline after each round of learning, on ground held back from it. Thin lines: the five tries. Thick line: the network on this page.' }));
    const folds = c['errors_per_fold_deg_2.5m'], cols = [['network', 'Network'], ['coarse', 'Coarse map alone'], ['linear', 'Straight-line fit'], ['boosting', 'Tree method'], ['none', 'Flat horizon']];
    const table = el('table', { class: 'sf-net-t' }, el('caption', { class: 'small', text: 'Average error of the skyline, in degrees, on ground each try never saw.' }),
      el('thead', {}, el('tr', {}, el('th', { scope: 'col', text: '' }), ...cols.map(([, n]) => el('th', { scope: 'col', text: n })))),
      el('tbody', {}, ...folds.map((f, i) => el('tr', { class: typeof f.fold === 'number' ? null : 'mean' }, el('th', { scope: 'row', text: typeof f.fold === 'number' ? `Try ${f.fold + 1}` : 'Average' }), ...cols.map(([k]) => el('td', { text: f[k].mean.toFixed(2) }))))));
    const m = folds.find(f => typeof f.fold !== 'number') || folds[folds.length - 1], gain = Math.round((m.boosting.mean - m.network.mean) / m.boosting.mean * 100);
    box.replaceChildren(
      el('p', { text: "Away from our named places, a click asks a small network for the skyline. It learned from NASA's 80 m map but sees only the 800 m one. We tried it five times, each time on ground it never saw." }),
      fig, el('div', { class: 'sf-net-wrap' }, table),
      el('p', { text: `Most of the gain comes from what the network is fed, not from the network. It beats a plain tree method by ${gain} %.` }));
  } catch (e) { console.error(e); box.dataset.done = ''; box.textContent = 'This part did not load.'; }
}
$('sf-net-deep')?.addEventListener('toggle', e => { if (e.currentTarget.open) renderNetDeep(); });
async function renderSure() {
  const r = [...sites.points.filter(p => p.ranked)].sort((a, b) => b.rank_probability[0] - a.rank_probability[0]), rob = sites.robustness.points, [a, b] = r;
  $('sf-sure-chart').replaceChildren(firstList(r.map(p => [p.name, p.rank_probability[0], `never lower than ${nth(p.worst_rank)}`])));
  $('sf-sure-means').replaceChildren(el('b', { text: 'What this means: ' }), `${a.name} came first ${inHundred(a.rank_probability[0])}. ${b.name} came first ${inHundred(b.rank_probability[0])}. So the answer does not hang on our own choice of weights.`);
  const tipped = sites.landings.filter(l => l.flat);
  $('sf-didnt').replaceChildren(el('h3', { text: 'What our map cannot see' }),
    el('p', { text: tipped.length ? `${tipped.map(l => l.name).join(' and ')} came down in this region and ended on ${tipped.length > 1 ? 'their sides' : 'its side'}. Our map has one slope for every 80 metres, so it calls that ground gentle. A good score here is a first step, not a safe landing.` : 'Our map has one slope for every 80 metres. It cannot show a rock or a small crater.' }),
    ...$('sf-e67-failed').content.cloneNode(true).children, ...$('sf-e68-failed').content.cloneNode(true).children);
  const netList = el('ul', {}, el('li', { text: "At the named ridge-top places the network was no better than the coarse map, so we don't use it there." }));
  $('sf-didnt').append(el('h3', { text: 'What the skyline network gets wrong' }), netList);
  skyCard().then(c => {
    const p = c.hours_of_light.named_places.find(x => x.id === 'nobile_rim_1');
    if (p) netList.append(el('li', { text: `At Nobile Rim 1 its guess of sunlit hours was off by ${Math.round(Math.abs(p.network.sun - p.exact.sun))} points.` }));
  }).catch(() => { /* the first limit stands without the file */ });
  // F-88b: the twelve checks as they are; the technical line of each at Details depth
  $('sf-checks').replaceChildren(...sites.checks.map(c => el('li', {}, el('span', { class: c.pass ? 'ok' : 'no', text: c.pass ? 'As hoped' : 'Not as hoped' }), el('span', { text: c.plain }),
    el('span', { class: 'details-only', text: `${c.title}. Line we drew: ${c.tolerance}.` }))));
  const rt = [...sites.regions_table].sort((x, y) => y.first_pct - x.first_pct);
  $('sf-sure-regions').replaceChildren(firstList(rt.map(r => [r.name, r.first_pct / 100, `in the top three ${Math.round(r.top3_pct)} times in 100`])));
  const lim = rob.limits_deg, firsts = lim.map(d => rob.first_by_limit[String(d)][a.id]), lo = Math.round(Math.min(...firsts) * 100), hi = Math.round(Math.max(...firsts) * 100);
  const deep = [el('p', { text: `We drew ${rob.weightings.toLocaleString('en-US')} mixes of the three sliders by chance. We used each mix with ${lim.length} limits for "flat": ${lim.join(', ').replace(/, (\d+)$/, ' and $1')} degrees. That makes ${rob.scenarios.toLocaleString('en-US')} ways.` }),
    el('p', { text: `At every limit, ${a.name} came first most often: between ${lo} and ${hi} times in 100.` })];
  $('sf-sure-deep').replaceChildren(...deep);
  try {
    const f = await when(a.id), sp = f.share_pct;
    $('sf-sure-deep').append(el('p', { text: `The hours depend on what "up" means. At ${a.name} the Sun is up ${pct(sp['sun_centre_2.5m'])} of the time if its middle must clear the skyline, and ${pct(sp['sun_any_part_2.5m'])} if any part of it counts. On a Moon with no hills it would be ${pct(sp.sun_smooth_moon)}.` }));
  } catch (e) { /* the sentence is extra; the chart stands without it */ }
  // the whole Moon: the named places of sites_global.json, with three needs and with ice nearby; a tie counts as one row
  try {
    const g = await globalSites(), rb = g.robustness, byId = id => g.all.find(p => p.id === id);
    const rows = key => {
      const inTie = new Set(rb.tied_groups.flatMap(t => t.ids)), out = [];
      for (const t of rb.tied_groups) out.push([`${t.ids.length} places tie: ${t.ids.map(id => (byId(id) ? label(byId(id)) : id)).join(', ')}`, t.first_as_a_group[key]]);
      for (const [id, pr] of Object.entries(rb[key].rank_probability)) if (!inTie.has(id)) out.push([byId(id) ? label(byId(id)) : id, pr[0]]);
      return out.sort((x, y) => y[1] - x[1]).filter((x, i) => x[1] > 0 || i < 6);
    };
    $('sf-sure-moon').replaceChildren(el('h3', { text: 'The three needs alone' }), firstList(rows('three_weights')),
      el('h3', { text: 'With ice nearby as a fourth need' }), firstList(rows('four_weights')));
  } catch (e) { $('sf-sure-moon').textContent = 'The whole-Moon list did not load.'; }
}

// ---------------------------------------------------------------- Sources
async function renderSources() {
  const s = SOUTH.layers.sources, link = (u, t) => el('a', { href: u, rel: 'noopener', text: t });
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
  try {   // the whole Moon and the north pole
    const m = (await meta(MOON)).layers.sources, file = u => u.split('/').pop();
    const more = [['The shape of the whole Moon', 'NASA\'s LOLA heights for the whole Moon, one height every 474 metres.', m.ldem_64],
      ['The north pole', 'NASA\'s LOLA heights near the north pole, one height every 80 metres.', m.ldem_80n],
      ['Sunlight and Earth near the north pole', 'The same long-term maps as for the south pole, for the north.', m.sun_n],
      ['Craters the Sun never reaches', 'Published maps of the lasting shadows near both poles. "Ice nearby" is the distance to them.', m.psr_s]].filter(x => x[2]);
    $('sf-src').append(...more.map(([t, d, x]) => el('li', {}, el('b', { text: t + '. ' }), d + ' ', link(x.url, file(x.url)))));
  } catch (e) { /* the south-pole list stands without them */ }
}

const ENTER = {
  where() { renderLayers(); renderViews(); if (!V().colour && !V().ready) { V().ready = true; openView(S.view); } else { renderRank(); renderCard(); requestAnimationFrame(placePins); } fillNames(); },
  when: renderWhen, sure: renderSure, sources: renderSources,
};

(async () => {
  try { [sites, SOUTH.layers] = await Promise.all([json('sites.json'), json('layers.json')]); SOUTH.G = grid(SOUTH.layers); plainNames([...sites.points, ...sites.landings]); }
  catch (e) { console.error(e); for (const n of [$('sf-load'), $('sf-best')]) n.textContent = 'The data for this page did not load. Try again in a while.'; return; }
  // LEAD: the Where step opens on the whole Moon; the last view a visitor chose is kept (a ?view= address wins)
  let kept = null; try { kept = localStorage.getItem('lunarhaul.finderView'); } catch { /* storage off */ }
  const q = new URLSearchParams(location.search).get('view'); if (VIEWS[q]) S.view = q; else if (VIEWS[kept]) S.view = kept;
  S.w = [...SOUTH.layers.default_weights.map(Number), 0]; S.limit = String(SOUTH.layers.default_limit_deg);
  S.w.forEach((v, i) => { $(`sf-w${i}`).value = v; $(`sf-w${i}-o`).textContent = String(v); });
  $('sf-limit').value = S.limit;
  renderStart(); renderLayers(); renderViews(); renderStatus();
  go(location.hash.slice(1) || 'start', { push: false, focus: false });
})();
