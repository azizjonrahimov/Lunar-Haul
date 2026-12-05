// Moon Base Explorer (/explore/; F-36, rebuilt in F-82c): one year of the base from a scene package (B-31), in 3D on the
// real terrain. The first screen holds it all: the view, one line that says what is happening, the guided tours
// (tours.js; they replace the Stories page, ?tour=<id>), five places to look at and Play. "More controls" keeps the
// rest: speed, the timeline with landings, nights and Earth set/rise, Follow, a second year to compare, a link to this
// moment, the other years of the gallery (B-36; or ?run=<id> from the run queue). "This moment in words" is the text
// version. The 3D scene loads on Start (v2-scene.js); without 3D (tier 0) the same controls drive a flat map of the
// package (plan-v2.js). Speed (F-50): the shared time scale; overview 1 h/s, close shots and Follow 5 min/s until the
// visitor picks a speed, landings at 10 s a second with their last 60 s at real time, quiet time skipped.
import './v2.css';
import { door, segmented, sceneChips, statChip, timeline, h, reducedMotion, viewPad } from '../ui/index.js';
import { num } from '../components/num.js';
import { PLACE } from '../scene/places.js';
import { TOURS, tourById, tourHtml } from './tours.js';
import { detectTier } from '../stage/tier.js';
import { STATE_STYLE } from './states.js';
import { createTimescale, hoursText, landingX, landingPrefix } from '../ui/timescale.js';
// F-52: the scene reader, the landing recordings and Skip quiet time load with the year (lazy chunks), not with the page
const lazy = { scene: () => import('./scene-data.js'), quiet: () => import('./quiet.js') };
let Q = null;   // quiet.js once loaded

const $ = id => document.getElementById(id);
const BASE = import.meta.env.BASE_URL;
// F-53: Lunar ATC with and without the network (B-80's trace pair), a lazy chunk loaded on a click or with ?view=atc
function openPair() {
  $('atc-pair-go').disabled = true;
  import('./atc-pair.js').then(m => m.mount($('atc-pair-view'), BASE)).then(() => $('atc-pair-go').remove())
    .catch(e => { $('atc-pair-go').disabled = false; $('atc-pair-view').textContent = `The comparison could not be loaded: ${e.message}`; });
}
$('atc-pair-go')?.addEventListener('click', openPair);
if (new URLSearchParams(location.search).get('view') === 'atc') { $('atc-pair').open = true; openPair(); $('atc-pair').scrollIntoView(); }
// a link to something inside a closed "Go deeper" opens it first (the door's "Skip to the text version")
document.addEventListener('click', e => { const a = e.target.closest?.('a[href^="#"]'), d = a && document.getElementById(a.getAttribute('href').slice(1))?.closest('details'); if (d) d.open = true; });
const q = new URLSearchParams(location.search);
// the old entry points (simulator hand-off, service runs, bundled traces, the 2D plan) belong to the trace viewer
if (q.has('from') || q.has('sample') || q.get('view') === '2d') location.replace(`${BASE}explore/replay/${location.search}`);

const fmt = (v, d = 0) => (Number.isFinite(v) ? v.toLocaleString('en-GB', { minimumFractionDigits: d, maximumFractionDigits: d }) : '–');
const day = t => `day ${Math.floor(t / 24)}, ${String(Math.floor(t % 24)).padStart(2, '0')}:${String(Math.floor((t % 1) * 60)).padStart(2, '0')}`;
const GROUP_LABEL = { phases: 'Base size, own or shared rovers', pads: 'Pad distance', earth: 'Link to Earth', fleet: 'Fleet' };
const place = p => PLACE[p] || p.replace('_', ' ');
// F-50: the default speed per shot (simulated seconds per second) until the visitor picks one
const SHOT_SPEED = { overview: 3600, pads: 300, legs: 300, base: 300, night: 300 }, CLOSE = 300;

// the year shown first: ?scene=, else the first year of the tour in the address (so a tour link loads one year, not two), else the reference year
const tour0 = tourById(q.get('tour'));
const ui = { scene: q.get('scene') || tour0?.steps[0].scene || tour0?.scene || 'p2-marketplace', run: q.get('run'), shot: 'overview', icons: true, follow: 'none', compare: '' };
// F-40: a moment of the year in the URL hash, written by "Copy link to this moment" (the scene or run stays in the query):
// #t=812.5021&view=pads&follow=rovers&compare=p2-inhouse&cam=x,y,z,tx,ty,tz (hours; camera position and target in metres)
const SHOTS = ['overview', 'pads', 'legs', 'base', 'night'], FOLLOWS = ['none', 'cargo', 'rovers', 'landers', 'night'];
function readHash() {
  const h = new URLSearchParams(location.hash.slice(1)), t = parseFloat(h.get('t')), cam = (h.get('cam') || '').split(',').map(Number);
  return { t: Number.isFinite(t) ? t : null, view: SHOTS.includes(h.get('view')) ? h.get('view') : null, follow: FOLLOWS.includes(h.get('follow')) ? h.get('follow') : null,
    compare: h.get('compare') || '', cam: cam.length === 6 && cam.every(Number.isFinite) ? cam : null };
}
let moment = readHash();
if (moment.follow) ui.follow = moment.follow;
if (moment.compare) ui.compare = moment.compare;
// module state, declared before any await: the buttons of the first screen can be pressed while the gallery loads
let sc = null, pkg = null, chunks = [], traj = null, tl = null, followSeg = null, gate = null, chips = {}, pkgB = null, chunksB = [], chipsB = null, linkChip = null, linkText = '', followStart = false;
let lastSlow = 0, lastStory = '', ts = null, motion = null;   // module state is declared before the tier-0 path runs open() at load
const time = { t: 0, playing: false };
const shotChips = { set(v) { for (const b of $('w2-shots').children) b.setAttribute('aria-pressed', String(b.dataset.shot === v)); } };
// Start, from any button pressed before the year is loaded (the door's own button does the same)
function enterWorld() { const b = gate?.el.querySelector('.ui-door-actions .ui-btn'); if (b && !b.disabled) b.click(); }
// the line in the stage: what is happening now, in one or two plain sentences; a guided tour writes its step there instead
let tour = null;   // {t: the tour, i: step index, numbers, landing}
const sayEl = $('w2-say'); let START_TEXT = sayEl.textContent;
const story = { set(text) { if (!tour) sayEl.textContent = text; } };
const status = m => { $('w2-status').textContent = m; if (m && !pkg && !tour) sayEl.textContent = m; };   // before the year is loaded the stage line carries it too
let whenOpen; const opened = new Promise(r => { whenOpen = r; });   // the first year is loaded and shown
// the tours and the views, drawn before anything is fetched so the first screen has its buttons at once
const SHOT_LABEL = { overview: 'Whole base', pads: 'Landing pads', legs: 'Rovers', base: 'Home base', night: 'Night' };
for (const t of TOURS) $('w2-tours').append(h('button', { class: 'btn', type: 'button', 'data-tour': t.id, onclick: () => startTour(t.id) }, t.label));
for (const [v, label] of Object.entries(SHOT_LABEL)) $('w2-shots').append(h('button', { class: 'btn', type: 'button', 'data-shot': v, 'aria-pressed': 'false', onclick: () => { if (pkg) { shotChips.set(v); chooseShot(v); } else enterWorld(); } }, label));
$('w2-play').addEventListener('click', () => { if (pkg) setPlaying(!time.playing); else enterWorld(); });
$('w2-back').addEventListener('click', () => tour && tour.i > 0 && showStep(tour.i - 1));
$('w2-next').addEventListener('click', () => { if (!tour || !pkg) return; if (tour.i < tour.t.steps.length - 1) showStep(tour.i + 1); else endTour(); });
$('w2-end').addEventListener('click', () => endTour());

let gallery = null;
try { gallery = await (await fetch(BASE + 'scenes/gallery.json')).json(); } catch (e) { status(`Could not load the scene gallery (${e.message}).`); }
const entry = () => gallery?.scenes.find(s => s.id === ui.scene) || gallery?.scenes[0];
if (gallery && !ui.run) drawGallery();
headline();

const tierInfo = await detectTier();
if (tierInfo.tier === 0 && !tierInfo.forced || q.get('view2d') === '1') {
  const mod = await import('./plan-v2.js');
  $('w2-still').hidden = true;
  sc = mod.createPlanScene({ host: $('w2-view'), canvas: $('w2-canvas') });
  status('No 3D on this device, so a flat map shows the same year.');
  controls(true);
  await open();
} else {
  gate = door({ title: 'A year at the base', subtitle: 'Rovers, landers, the long night and Earth, on the real ground.',
    skip: { href: '#w2-mirror-h', label: 'Skip to the text version' }, enterLabel: 'Start', see: true, onEnter: () => { $('w2-still').hidden = true; },
    // good graphics and motion allowed: the year starts by itself (LEAD's review of F-82c); otherwise the visitor presses Start
    autoEnter: tierInfo.tier >= 2 && !reducedMotion(), beforeOpen: () => start(gate) });
  if (!(tierInfo.tier >= 2 && !reducedMotion())) START_TEXT = sayEl.textContent = 'Press Start to load the base. Then watch a year of its life.';
  $('w2-view').append(gate.el); gate.ready();
}
// a tour from the address (?tour=<id>, also where the old /stories/?s=<id> lands): it begins once the year is loaded
if (tourById(q.get('tour'))) startTour(q.get('tour'), false);

function drawGallery() {
  const host = $('w2-gallery'); host.replaceChildren();
  for (const [g, label] of Object.entries(GROUP_LABEL)) {
    const scenes = gallery.scenes.filter(s => s.group === g); if (!scenes.length) continue;
    const chips = sceneChips({ label, scenes: scenes.map(s => ({ value: s.id, label: s.title })), value: scenes.some(s => s.id === ui.scene) ? ui.scene : null,
      onChange: id => { ui.scene = id; { const u = new URL(location.href); u.searchParams.set('scene', id); u.hash = ''; history.replaceState(null, '', u); } drawGallery(); headline(); if (sc) open(); } });
    // F-64: the group's name shown above its chips (it was only the toolbar's aria-label), so the 14 chips read as 4 groups
    host.append(h('div', { class: 'w2-group' }, h('span', { class: 'ui-label', 'aria-hidden': 'true' }, label), chips.el));
  }
}
function headline() {
  const e = entry(), host = $('w2-headline');
  if (ui.run) { host.replaceChildren(h('p', {}, `Run ${ui.run} from the run queue.`)); return; }
  if (!e) return;
  $('w2-scene-title').textContent = e.title; $('w2-scene-desc').textContent = e.description;
  const m = gallery.metrics.filter(k => e.headline?.[k.key]);
  host.replaceChildren(...m.map(k => statChip({ label: k.label, value: e.headline[k.key].mean, unit: k.unit, digits: k.digits, flag: k.flag,
    source: `${e.source || 'data/scenes/gallery.json'}; mean of ${gallery.common.seeds} seeds ± ${fmt(e.headline[k.key].ci95, k.digits)} (95 %)` }).el));
}

// ---------- start: the 3D scene, the trajectories, the package ----------
async function start(gate) {
  const fetchFn = label => url => gate.fetch(url, { label });
  const [mod, tj] = await Promise.all([import('./v2-scene.js'), import('../lander/trajectories.js').then(m => m.loadTrajectories(BASE + 'lab/policies/trajectories-v1.json', { fetchFn: fetchFn('landing recordings') })).catch(() => null)]);
  traj = tj;
  sc = await mod.createWorldScene({ canvas: $('w2-canvas'), labelsHost: $('w2-labels'), tier: Math.max(1, tierInfo.tier), fetchFn: fetchFn('catalogue'),
    onStatus: s => status(s === 'lost' ? 'The graphics context was lost; it will come back by itself.' : '') });
  if (import.meta.env.DEV) window.__w2 = { sc, ui, time, get pkg() { return pkg; } };
  sc.stage.director.bindKeys($('w2-canvas')); { const pad = viewPad(sc.stage.director); pad.classList.add('top'); $('w2-view').append(pad); }   // F-40: orbit and zoom without a drag
  { let down = null; const cv = $('w2-canvas');   // F-51: a click (not a drag) on a rover or lander opens Look inside
    cv.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; });
    cv.addEventListener('click', e => { if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 5) return; const hit = sc.pickAt?.(e.clientX, e.clientY); if (hit) { picked = hit; openInside(hit); } }); }
  sc.stage.director.limits({ minDistance: 20, maxDistance: 22000, maxPolar: 88 });
  controls();
  await open(fetchFn('the year'));
}

async function open(fetchFn = fetch) {
  setPlaying(false);
  const base = ui.run ? `${BASE}runs/${encodeURIComponent(ui.run)}/scene/` : `${BASE}scenes/${entry().package}/`;
  status('Loading the year…');
  try {
    const [{ loadScene }, q] = await Promise.all([lazy.scene(), lazy.quiet()]); Q = q;
    pkg = await loadScene(base, { fetchFn });
    chunks = await Promise.all(pkg.index.chunks.map((_, k) => pkg.chunk(k)));
  } catch (e) { status(`Could not load ${ui.run ? 'run ' + ui.run : 'the scene'} (${e.message}).`); return; }
  pkg.index.landings.sort((a, b) => a.t_h - b.t_h);   // the code below takes the next landing in array order
  motion = Q.motionIndex(pkg, chunks);
  sc.setPackage(pkg, traj, { siteLabel: name => ({ text: place(name) }) }); sc.shots();
  sc.setNoLink(!!pkg.index.comms && pkg.index.comms.mode !== 'off');   // F-40: legs a rover waits to start for want of an Earth link turn red
  linkChip?.el.remove(); linkChip = null; linkText = '';
  if (ui.compare) { compareSelect.fill?.(); await openCompare(); }
  if (urgentP90(pkg.index, 0) === null) chips.urgent.el.querySelector('.ui-label').textContent = 'Urgent: 9 in 10 arrive within (whole year)';
  const idx0 = pkg.index, L0 = idx0.landings.find(L => L.ok && !nightAt(L.t_h)) || idx0.landings[0];
  time.t = L0 ? Math.max(0, L0.t_h - 0.1) : 0;
  update(true);
  if (moment.t !== null) { await applyMoment(moment); moment.t = null; drawTimeline(); update(true); status(`The moment from the link: ${day(time.t)}. Press Play to go on.`); whenOpen(); return; }
  if (L0 && sc.frameAt) { ui.shot = 'pads'; shotChips?.set('pads'); await sc.frameAt(sc.sitePos(L0.pad), 600, 22, 35, true); }
  else await sc.go(ui.shot, true);
  shotSpeed();
  drawTimeline(); update(true); status('');
  if (!reducedMotion()) setPlaying(true);
  whenOpen();
}

// ---------- controls ----------
function controls(plan = false) {
  shotChips.set(ui.shot);
  const r1 = $('w2-row1');
  ts = createTimescale({ value: CLOSE, skip: true, onPlayPause: () => { if (pkg) setPlaying(!time.playing); } });
  r1.append(ts.el,
    plan ? '' : segmented({ legend: 'Vehicles', options: [{ value: 'icons', label: 'Easy to see' }, { value: 'true', label: 'True size' }], value: 'icons', onChange: v => {
      ui.icons = v === 'icons'; sc.setIcons(ui.icons); update(true);
      if (!ui.icons) { const f = sc.followTarget?.('rovers', time.t, pkg.hourly(chunks[pkg.chunkIndex(time.t)], time.t)); if (f) sc.frameAt(f.pos, 45, 18, 35);
        status(`True size: an LTV rover is ${fmt(sc.catalog.entry('LTV').dims.length_m.value, 1)} m long. From far away it would be a dot.`); }
      else { sc.go(ui.shot); status(''); }
    } }).el,
    plan ? '' : (followSeg = segmented({ legend: 'Follow', options: [{ value: 'none', label: 'Free' }, { value: 'cargo', label: 'Cargo' }, { value: 'rovers', label: 'Rovers' }, { value: 'landers', label: 'Landers' }, { value: 'night', label: 'Night' }],
      value: ui.follow, onChange: v => { ui.follow = v; sc.clearFollow?.(); followStart = true; if (v === 'night') nextNight(); if (v === 'none') status(''); shotSpeed(); update(true); } })).el,
    plan ? '' : h('label', { class: 'w2-check' }, h('input', { type: 'checkbox', checked: true, onchange: e => sc.setTrails?.(e.target.checked) }), ' Trails (last 2 h)'),
    compareSelect(), h('button', { class: 'ui-btn', type: 'button', id: 'w2-copy', onclick: copyMoment }, 'Copy link to this moment'),
    plan ? '' : h('button', { class: 'ui-btn', type: 'button', id: 'w2-inside', onclick: () => openInside(picked || insideDefault()) }, 'Look inside a vehicle'));
  const host = $('w2-chips');
  chips = {
    delivered: statChip({ label: 'Delivered so far', value: 0, unit: 't', digits: 1, flag: 'Modelled', source: "Sum of the deliveries up to this moment (the scene package's scene.json → deliveries)", tone: 'cool' }),
    waiting: statChip({ label: 'Waiting now', value: 0, unit: 't', digits: 1, flag: 'Modelled', source: 'Cargo waiting at all sites this hour (scene package hourly series)', tone: 'warm' }),
    trips: statChip({ label: 'Trips done', value: 0, unit: '', digits: 0, flag: 'Modelled', source: 'Jobs finished up to this moment (scene package job list)' }),
    urgent: statChip({ label: 'Urgent: 9 in 10 arrive within', value: NaN, unit: 'h', digits: 1, flag: 'Modelled', source: "90th percentile of the wait (ready to delivered) of the priority-1 deliveries so far (the scene package's scene.json → deliveries)", tone: 'warm' }),
  };
  host.append(...Object.values(chips).map(c => c.el));
  // F-52: what the rings round the rovers mean (the 3D view and the plan use the same colours)
  $('w2-controls').append(h('ul', { class: 'w2-legend', 'aria-label': 'Ring colour under each rover' },
    Object.values(STATE_STYLE).map(([col, words]) => h('li', {}, h('span', { class: 'w2-swatch', style: `background:${col}`, 'aria-hidden': 'true' }), words))));
}
// F-50: overview 1 h/s, close shots and Follow 5 min/s, unless the visitor (or ?speed=) chose a speed
function shotSpeed() { if (ts && !ts.touched) ts.set(ui.follow !== 'none' ? CLOSE : SHOT_SPEED[ui.shot] ?? CLOSE); }
// F-51 part 4: Look inside: the vehicle viewer in a side panel (lazy), for the clicked vehicle, else a driving rover;
// the year pauses while it is open (two 3D views at once are heavy)
let picked = null;
const insideDefault = () => { const v = sc.vehicles.find(q => q.state === 'driving') || sc.vehicles[0]; return v ? { cls: v.cls, what: `${v.cls} ${v.id}` } : { cls: 'LTV', what: 'LTV' }; };
async function openInside(hit) { setPlaying(false); const { lookInside } = await import('../ui/look-inside.js'); lookInside(hit.cls, { name: hit.what }); }
function nightAt(t) { return pkg.index.nights.some(([a, b]) => t >= a && t < b); }   // hoisted: the tier-0 path calls open() at load
// Pads: play up to the next landing and frame the pads with their rings; Rover legs: a driving rover at rover scale;
// Base: the base cluster; Night: the next night, framed on a rover that works in the dark (its headlights) or the base
function chooseShot(v) {
  ui.shot = v; lastStory = '';
  const idx = pkg.index, hrNow = () => pkg.hourly(chunks[pkg.chunkIndex(time.t)], time.t);
  if (v === 'pads') { const n = idx.landings.find(L => L.t_h > time.t + 0.15) || idx.landings[0]; if (n) seek(n.t_h - 0.12); sc.go('pads'); }
  else if (v === 'legs') {
    // nobody driving now: play ahead (up to 3 days, quarter-hour steps) to the next moment a rover is on the road
    const driving = t => { const ch = chunks[pkg.chunkIndex(t)]; return pkg.index.vehicles.some(q => pkg.position(ch, q.id, t)?.driving); };
    if (!driving(time.t)) for (let t = time.t + 0.25; t < Math.min(pkg.horizon - 1e-3, time.t + 72); t += 0.25) if (driving(t)) { seek(t + 0.05); break; }
    let f = sc.followTarget?.('rovers', time.t, hrNow());
    if (f && sc.frameAt) sc.frameAt(f.pos, 260, 30, 35); else sc.go('legs');
  } else if (v === 'night') {
    nextNight();
    const hn = sc.vehicles.find(q => q.night_ops && q.group?.visible);
    if (sc.frameAt) sc.frameAt(hn ? hn.group.position : sc.sitePos('BASE'), hn ? 320 : 800, 20, 35); else sc.go('night');
  } else sc.go(v);
  shotSpeed(); update(true);
}
function nextNight() { const n = pkg.index.nights.find(([, b]) => b > time.t) || pkg.index.nights[0]; if (n && !(time.t >= n[0] && time.t < n[1])) seek(n[0] + 2); }
function compareSelect() {
  if (!gallery || ui.run) return '';
  const sel = h('select', { id: 'w2-compare', class: 'w2-select' }, h('option', { value: '' }, 'nothing'));
  const fill = () => { sel.replaceChildren(h('option', { value: '' }, 'nothing'), ...gallery.scenes.filter(x => x.id !== ui.scene).map(x => h('option', { value: x.id }, x.title))); sel.value = ui.compare; };
  fill(); compareSelect.fill = fill;
  sel.addEventListener('change', () => { ui.compare = sel.value; openCompare(); });
  return h('label', { class: 'w2-compare' }, h('span', { class: 'ui-label' }, 'Compare with (same seed)'), sel);
}
async function openCompare() {
  chipsB?.forEach(c => c.el.remove()); chipsB = null; pkgB = null; chunksB = []; sc.setCompare?.(null);
  const e = gallery?.scenes.find(x => x.id === ui.compare);
  if (!e) { update(true); return; }
  status(`Loading ${e.title} to compare…`);
  try { const { loadScene } = await lazy.scene(); pkgB = await loadScene(`${BASE}scenes/${e.package}/`); chunksB = await Promise.all(pkgB.index.chunks.map((_, k) => pkgB.chunk(k))); }
  catch (err) { status(`Could not load ${e.title} (${err.message}).`); pkgB = null; return; }
  if (pkgB.index.seed !== pkg.index.seed) status(`Note: ${e.title} is seed ${pkgB.index.seed}, this scene seed ${pkg.index.seed}.`); else status('');
  sc.setCompare?.(pkgB);
  const src = `${e.title}, same seed (scene package)`;
  chipsB = [statChip({ label: `B · delivered so far`, value: 0, unit: 't', digits: 1, flag: 'Modelled', source: src, tone: 'cool' }),
    statChip({ label: `B · waiting now`, value: 0, unit: 't', digits: 1, flag: 'Modelled', source: src, tone: 'warm' })];
  $('w2-chips').append(...chipsB.map(c => c.el));
  update(true);
}
// numpy-style (linear) 90th percentile of the priority-1 waits delivered by time t; null when the package has no columns
function urgentP90(idx, t) {
  const cols = idx.delivery_columns || [], pi = cols.indexOf('priority'), wi = cols.indexOf('wait_h');
  if (pi < 0 || wi < 0) return null;
  const w = idx.deliveries.filter(d => d[pi] === 1 && d[0] <= t).map(d => d[wi]).sort((a, b) => a - b);
  if (!w.length) return NaN;
  const r = 0.9 * (w.length - 1), lo = Math.floor(r);
  return w[lo] + (w[Math.min(lo + 1, w.length - 1)] - w[lo]) * (r - lo);
}
// direct when any part of Earth's disc is above the horizon at BASE; otherwise relay only (if the scene has a relay) or none
function linkState(idx, hr) {
  if (!idx.comms) return null;
  if (hr.earth_el_deg + hr.earth_radius_deg > 0) return 'direct to Earth';
  return idx.comms.mode.includes('relay') ? 'relay only' : 'none';
}

function setPlaying(v) {
  time.playing = v; const b = $('w2-play'); if (!b) return;
  b.textContent = v ? 'Pause' : 'Play'; b.setAttribute('aria-pressed', String(v));
  if (v) { if (time.t >= pkg.horizon - 1) time.t = 0; sc.stage.animate(tick); }
}
function tick(dt) {
  if (!time.playing) return false;
  // a descent at 10 sim-seconds per second, its last 60 s at real time (the shared landing rule), so the landing is seen
  const act = sc.activeLandings[0], landing = !!act, toTd = act ? (act.t_h - time.t) * 3600 : Infinity, lx = act ? landingX(toTd, ts.x) : 0;
  const rate = landing ? lx / 3600 : ts.h;
  ts.override(landing ? lx : null, landingPrefix(toTd));
  // one frame at 1 day/s is ~0.4 h and a descent ~0.05 h: stop at the next descent's start instead of stepping over it
  let next = time.t + dt * rate;
  const s0 = !landing && sc.nextLandingStart ? sc.nextLandingStart(time.t) : Infinity;
  if (s0 <= next) next = s0 + 1e-4;
  // F-50: nothing driving and no landing near: jump to a second before the next drive or landing
  else if (!landing && ts.skip && motion) { const j = Q.quietJump(time.t, rate, motion, s0); if (j !== null && j > next) { ts.toast(`Skipped ${hoursText(j - time.t)}, nothing moving`); next = j; } }
  time.t = Math.min(pkg.horizon - 1e-3, next);
  update();
  if (time.t >= pkg.horizon - 1e-3) setPlaying(false);
  return time.playing;
}
// a moment from the hash: that hour, view, follow mode and camera, paused (a shared link shows what was shared)
async function applyMoment(m) {
  time.t = Math.max(0, Math.min(pkg.horizon - 1e-3, m.t)); tl?.set(time.t);
  if (m.view) { ui.shot = m.view; shotChips?.set(m.view); }
  if (m.follow) { ui.follow = m.follow; followSeg?.set(m.follow); followStart = !m.cam; }
  update(true);
  const c = sc.stage.director.controls;
  if (m.cam && c) c.setLookAt(...m.cam, false); else await sc.go(ui.shot, true);
  update(true);
}
async function copyMoment() {
  if (!pkg) return;
  const c = sc.stage.director.controls, r = v => Math.round(v * 10) / 10;
  let hash = `t=${time.t.toFixed(4)}&view=${ui.shot}${ui.follow !== 'none' ? '&follow=' + ui.follow : ''}${ui.compare ? '&compare=' + encodeURIComponent(ui.compare) : ''}`;
  if (c) { const v = sc.stage.camera.position, p = c.getPosition(v.clone()), g = c.getTarget(v.clone()); hash += '&cam=' + [p.x, p.y, p.z, g.x, g.y, g.z].map(r).join(','); }
  const url = `${location.origin}${location.pathname}${ui.run ? '?run=' + encodeURIComponent(ui.run) : '?scene=' + ui.scene}#${hash}`;
  history.replaceState(null, '', url);
  status(`The link to ${day(time.t)} is in the address bar.`);   // stays if the clipboard is refused or never answers
  try { await navigator.clipboard.writeText(url); status(`Link to ${day(time.t)} copied.`); } catch { /* the address bar has it */ }
}
addEventListener('hashchange', () => {   // a pasted link on the open page
  const m = readHash(); if (m.t === null || !pkg) return;
  setPlaying(false);
  if (m.compare !== ui.compare) { ui.compare = m.compare; compareSelect.fill?.(); openCompare(); }
  applyMoment(m);
});
function seek(t) { time.t = Math.max(0, Math.min(pkg.horizon - 1e-3, t)); tl?.set(time.t); update(true); }   // F-40: the timeline follows a seek while paused

// ---------- timeline: landings, nights (bands), Earth set and rise, Earth-link waits ----------
function drawTimeline() {
  const idx = pkg.index, ev = idx.landings.map(L => ({ t: L.t_h, kind: 'landing', label: `${L.cls} lander at the ${place(L.pad).toLowerCase()}${L.ok ? '' : ' (failed: ' + L.failure_kind + ')'}` }));
  // Earth set/rise at BASE from the hourly series (upper limb against the geometric horizon)
  let up = null;
  for (const ch of chunks) for (let i = 0; i < ch.hRows; i++) {
    const t = ch.firstHour + i, hr = pkg.hourly(ch, t + 0.5), now = hr.earth_el_deg + hr.earth_radius_deg > 0;
    if (up !== null && now !== up) ev.push({ t, kind: 'info', label: now ? 'Earth rises' : 'Earth sets' });
    up = now;
  }
  for (const w of idx.comms_waits || []) if (w[4] === 'start') ev.push({ t: w[1], kind: 'strand', label: `Rover ${w[0]} waits for Earth (${w[3]})` });
  ev.sort((a, b) => a.t - b.t);
  const el = timeline({ label: 'Time in the year', min: 0, max: pkg.horizon, step: 'any', value: time.t, format: day, events: ev,
    bands: idx.nights.map(([a, b]) => ({ from: a, to: b })), bandLabel: 'Night', onInput: v => { setPlaying(false); seek(v); } });
  if (tl) tl.el.replaceWith(el.el); else $('w2-time').append(el.el);
  tl = el; ui.events = ev;
}

// ---------- the moment ----------
function update(force = false) {
  if (!sc || !pkg) return;
  const t = time.t, k = pkg.chunkIndex(t), ch = chunks[k];
  sc.setTime(t, ch, pkgB ? chunksB[pkgB.chunkIndex(t)] : null);
  const now = performance.now();
  if (!force && now - lastSlow < 250) return;
  lastSlow = now;
  const idx = pkg.index, hr = pkg.hourly(ch, t);
  const delivered = idx.deliveries.reduce((s, d) => s + (d[0] <= t ? d[2] : 0), 0) / 1000;
  const waiting = Object.values(hr.waiting).reduce((s, w) => s + w.kg, 0) / 1000;
  const trips = idx.jobs.reduce((s, j) => s + (j[1] !== 'reposition' && j[5] <= t ? 1 : 0), 0);
  chips.delivered.set(delivered); chips.waiting.set(waiting); chips.trips.set(trips);
  const u = urgentP90(idx, t); chips.urgent.set(u === null ? idx.summary?.delay_prio1_p90_h : u);
  if (u !== null) { const lab = Number.isNaN(u) ? 'Urgent: none delivered yet' : 'Urgent: 9 in 10 arrive within', le = chips.urgent.el.querySelector('.ui-label'); if (le.textContent !== lab) le.textContent = lab; }   // F-40: say why there is no value early in the year
  const link = linkState(idx, hr);
  if (link !== null && link !== linkText) {
    linkText = link; linkChip?.el.remove();
    linkChip = statChip({ label: 'Earth link now', text: link, flag: 'Modelled', source: `Earth's hourly elevation at BASE (terrain horizon not applied here); link mode ${idx.comms.mode}${idx.comms.mode.includes('relay') ? ', relay up about 80 % of hours (its windows are not in the package)' : ''} (the scene package: scene.json → comms, the hourly chunks → earth_el_deg)` });
    $('w2-chips').insertBefore(linkChip.el, chips.urgent.el.nextSibling);
  }
  if (pkgB && chipsB) {
    const chB = chunksB[pkgB.chunkIndex(t)], hb = pkgB.hourly(chB, t);
    chipsB[0].set(pkgB.index.deliveries.reduce((a, d) => a + (d[0] <= t ? d[2] : 0), 0) / 1000);
    chipsB[1].set(Object.values(hb.waiting).reduce((a, w) => a + w.kg, 0) / 1000);
  }
  if (ui.follow !== 'none' && sc.followTarget) {
    const f = sc.followTarget(ui.follow, t, hr), c = sc.stage.director.controls;
    if (f) {
      c.moveTo(f.pos.x, f.pos.y, f.pos.z, !reducedMotion());
      if (followStart) { c.dollyTo(f.dist, !reducedMotion()); followStart = false; }
      status(`Following ${f.what}.`);
    }
  }
  if (tl && time.playing) tl.set(t);
  narrate(t, hr);
  mirror(t, hr, delivered, waiting, trips);
}

function narrate(t, hr) {
  if (tour) return;
  const idx = pkg.index, act = sc.activeLandings[0], vs = sc.vehicles, count = st => vs.filter(v => v.state === st).length;
  const last = idx.landings.filter(L => L.t_h <= t && t - L.t_h < 6).pop(), waitE = count('waiting_for_earth');
  let s;
  if (act) s = `A lander is coming down at the ${place(act.pad).toLowerCase()} with ${fmt(act.cargo_kg)} kg of cargo. The rovers keep clear.`;
  else if (last) s = last.ok ? `The lander is down at the ${place(last.pad).toLowerCase()}. Its cargo waits there for a rover.` : `A landing at the ${place(last.pad).toLowerCase()} failed. Its cargo is lost.`;
  else if (hr.night > 0.5) s = `It is night. ${count('parked_night')} of ${vs.length} rovers are parked until the Sun comes back.`;
  else if (waitE) s = waitE > 1 ? `${waitE} rovers cannot see Earth. They wait for it to rise.` : 'One rover cannot see Earth. It waits for Earth to rise.';
  else if (count('standdown')) s = 'A lander is due. The rovers wait outside the landing zone.';
  else s = shotLine(t, hr, count);
  if (s === lastStory) return; lastStory = s; story.set(s);
}

// nothing special going on: one line about the place the visitor chose to look at
function shotLine(t, hr, count) {
  const idx = pkg.index, inH = h => h > 48 ? `${fmt(h / 24)} days` : h >= 1 ? `${fmt(h)} h` : `${fmt(Math.max(1, h * 60))} min`;   // F-52: minutes under an hour (was "0.0 h")
  if (ui.shot === 'pads') {
    const n = idx.landings.find(L => L.t_h > t);
    return n ? `The next lander comes down at the ${place(n.pad).toLowerCase()} in ${inH(n.t_h - t)}. It brings ${fmt(n.cargo_kg)} kg of cargo.` : 'No more landers come this year. Cargo on the pads waits for a rover.';
  }
  if (ui.shot === 'legs') {
    const v = sc.vehicles.find(q => q.state === 'driving');
    return v ? `Rover ${v.id} is on the road${v.load > 0 ? ` with ${fmt(v.load)} kg of cargo` : ', empty'}. The bright line is its route.` : 'No rover is on the road right now. The faint lines are their routes.';
  }
  if (ui.shot === 'base') {
    const w = hr.waiting.BASE || { items: 0, kg: 0 };
    return w.items ? `${fmt(w.kg)} kg of cargo waits at the home base for a rover.` : 'Nothing waits at the home base. The rovers have kept up.';
  }
  if (ui.shot === 'night') {
    const n = idx.nights.find(([, b]) => b > t);
    return n && n[0] > t ? `The next night begins in ${inH(n[0] - t)}. Only rovers with lights and big batteries drive in the dark.` : 'Only rovers with lights and big batteries drive in the dark.';
  }
  const moving = count('driving') + count('team_lift');
  return `${moving === 1 ? 'One rover is' : `${moving} rovers are`} driving and ${count('loading')} ${count('loading') === 1 ? 'is' : 'are'} loading. Cargo moves between the pads and the base.`;
}

// ---------- guided tours (tours.js) ----------
// press: the visitor pressed a tour button, so the year loads at once; a tour from the address waits for Start
async function startTour(id, press = true) {
  const t = tourById(id); if (!t) return;
  tour = { t, i: 0, numbers: {}, landing: null };
  tourUi(press);
  sayEl.textContent = pkg || press ? `Loading the tour "${t.label}".` : `Press Start to begin the tour "${t.label}".`;
  if (!pkg && press) enterWorld();
  await opened;
  if (t.numbers) try { tour.numbers = (await (await fetch(`${BASE}story-data/${t.numbers}.json`)).json()).numbers || {}; } catch (e) { /* the step then shows a dash */ }
  if (!tour || tour.t !== t) return;
  await showStep(0);
  if (document.activeElement === $('w2-end')) $('w2-next').focus();   // focus waited on End while Next was not ready
}
async function showStep(i) {
  const t = tour.t, s = t.steps[i], scene = s.scene || t.scene;
  tour.i = i; tourUi();
  if (scene !== ui.scene && !ui.run && gallery?.scenes.some(x => x.id === scene)) {
    ui.scene = scene; drawGallery(); headline(); sayEl.textContent = 'Loading this year at the base.';
    await open();
    if (!tour || tour.t !== t || tour.i !== i) return;
  }
  const idx = pkg.index;
  ui.follow = s.follow || 'none'; followSeg?.set(ui.follow); sc.clearFollow?.(); followStart = !!s.follow;
  if (s.shot) { shotChips.set(s.shot); chooseShot(s.shot); }
  const theLanding = () => tour.landing || (tour.landing = idx.landings.find(L => L.ok && !nightAt(L.t_h)) || idx.landings[0]);
  if (s.at === 'landing') { const L = theLanding(); if (L) seek(L.t_h - 0.12); }
  else if (s.at === 'landed') { const L = theLanding(); if (L) seek(L.t_h + 0.03); }
  else if (s.at === 'earth-wait') { const w = (idx.comms_waits || []).find(x => x[4] === 'start'); if (w) seek(w[1] + 0.2); }
  if (s.site) {
    const name = s.site === 'landing' ? theLanding()?.pad : s.site;
    if (name && sc.frameAt) sc.frameAt(sc.sitePos(name), s.dist || 600, 22, 35);
  }
  sayEl.innerHTML = `<b class="w2-step">Step ${i + 1} of ${t.steps.length}.</b> ${tourHtml(s.say, tour.numbers, num)}`;
  if (!reducedMotion()) setPlaying(true);
  update(true);
}
function endTour() {
  tour = null; tourUi(true); lastStory = '';
  ui.follow = 'none'; followSeg?.set('none'); sc?.clearFollow?.();
  if (pkg) update(true); else sayEl.textContent = START_TEXT;
}
// the tour buttons give way to Back, Next and End; focus: moves with them when the visitor pressed a button
function tourUi(focus = false) {
  const on = !!tour, tours = $('w2-tours'), nav = $('w2-tour-nav'), was = on ? tours.hidden : nav.hidden;
  tours.hidden = on; nav.hidden = !on; $('w2-tours-l').textContent = on ? tour.t.label : 'Tours';
  if (on) { $('w2-back').disabled = tour.i === 0; $('w2-next').textContent = tour.i === tour.t.steps.length - 1 ? 'Finish' : 'Next'; $('w2-next').disabled = !pkg; }
  if (focus && !was) (on ? ($('w2-next').disabled ? $('w2-end') : $('w2-next')) : tours.firstElementChild)?.focus();
  const u = new URL(location.href); if (on) u.searchParams.set('tour', tour.t.id); else u.searchParams.delete('tour');
  if (u.href !== location.href) history.replaceState(null, '', u);
}

function mirror(t, hr, delivered, waiting, trips) {
  const idx = pkg.index, rows = [
    ['Year shown', ui.run ? `run ${ui.run}` : entry().title], ['Time', day(t)],
    ['Sun', hr.night > 0.5 ? 'below the horizon (night)' : `bearing ${fmt(hr.sun_az_deg)}°, 1.5° up`],
    ['Earth seen from the home base', `${fmt(hr.earth_el_deg, 1)}° up, bearing ${fmt(hr.earth_bearing_deg, 1)}°${hr.earth_el_deg + hr.earth_radius_deg > 0 ? '' : ' (below the horizon)'}`],
    ['Delivered so far', `${fmt(delivered, 1)} t`], ['Waiting now', `${fmt(waiting, 1)} t`], ['Trips done', fmt(trips)],
    ...sc.vehicles.map(v => [`${v.cls} ${v.id} (${v.owner})`, `${(sc.STATE_STYLE[v.state] || [0, v.state])[1]}${v.load > 0 ? `, carrying ${fmt(v.load)} kg` : ''}`]),
    ...Object.entries(hr.waiting).filter(([, w]) => w.items > 0).map(([s, w]) => [`Waiting at the ${place(s).toLowerCase()}`, `${fmt(w.items)} items, ${fmt(w.kg)} kg`]),
  ];
  $('w2-mirror').replaceChildren(...rows.flatMap(([a, b]) => [h('dt', {}, a), h('dd', {}, b)]));
}
