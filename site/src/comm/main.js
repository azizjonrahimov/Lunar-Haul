// Rover Communication (F-82d): "How do rovers talk behind a hill?" One scene: a message goes from the home base to
// the oxygen plant. No straight line joins the two (a hill stands between), so three rovers on the road pass the
// message hand to hand. The visitor sends the message, takes rovers away (then a rover keeps the message until a way
// opens) and switches the link to Earth off (the message never needed it).
// What is data: the road (scenes/P2 routes), the height map (terrain/hero/height_20m.png), Earth's bearing and height
// at the scene's moment (the package's hourly table). Who sees whom, where the three rovers must stand and where the
// hill blocks the direct line are worked out here from the height map (model.js); none of it is typed in.
// That there are rovers standing at just those places is the scene's setup. The switch for the link to Earth starts
// in the state that is true at the scene's hour (the package's hourly table against the base's skyline); the line to
// Earth points at Earth's true bearing at that hour, and how steeply it is drawn is not data.
// The picture (LEAD's scene rules): on good graphics the base opens in 3D by itself (scene3d.js, a lazy chunk); the flat
// map is the first paint and the fallback. The film runs under ten seconds; under reduced motion it cuts to its end.
import './comm.css';
import { srcAttrs, esc } from '../components/num.js';
import { PLACE, placeIn } from '../scene/places.js';
import { DAY, TRIO } from '../scene/diorama.js';
import { png16 } from '../finder/core.js';
import { heightField, sight, relays, links, relay, profile, project, earthState, MAST_M } from './model.js';

const BASE = import.meta.env.BASE_URL, $ = id => document.getElementById(id);
const NS = 'http://www.w3.org/2000/svg';
const el = (name, attrs = {}, ...kids) => { const e = document.createElementNS(NS, name); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); e.append(...kids); return e; };
const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const PHONE = matchMedia('(max-width: 40rem)');

// the rovers on the road, from the base outward: told apart by shape and colour, named as on Cargo Dispatch
const CAST = [{ id: 'MICRO', name: 'Small rover', colour: TRIO[0] }, { id: 'LTV', name: 'Mid-size rover', colour: TRIO[1] }, { id: 'HAUL', name: 'Heavy hauler', colour: TRIO[2] }];
const ENDS = ['BASE', 'ISRU'];   // the message goes from the home base to the oxygen plant, along the road between them
const FILM_S = 7, TRY = 0.22;    // the film's length; the share of it spent on the direct try
const SRC = `Worked out in this page from the height map (terrain/hero/height_20m.png, 20 m grid): a straight line between two antennas ${MAST_M} m above the ground`;

const say = $('c-say'), svg = $('c-svg'), out = $('c-out'), sendBtn = $('c-send'), earthBtn = $('c-earth'), stageEl = $('comm');
let G, present, earth = false, way, view = null, run = 0, sent = false;

const num = (text, src = SRC) => `<span class="num"${srcAttrs('Modelled', src)}><span class="v">${esc(text)}</span></span>`;
const nodeName = i => (i === 0 ? PLACE[ENDS[0]] : i === G.nodes.length - 1 ? PLACE[ENDS[1]] : CAST[i - 1].name);
const inText = i => (i === 0 ? placeIn(ENDS[0]) : i === G.nodes.length - 1 ? placeIn(ENDS[1]) : `the ${CAST[i - 1].name.toLowerCase()}`);
const cap = t => t[0].toUpperCase() + t.slice(1);

function compute() {
  way = relay(G.adj, [true, ...present, true], 0, G.nodes.length - 1);
}

// what the stage shows at film progress u (0..1); u < 0 is the scene before Send
function stateAt(u) {
  const hops = way.path.length - 1, a = u < 0 ? 0 : Math.min(1, u / TRY), b = u < TRY ? 0 : Math.min(1, (u - TRY) / (1 - TRY)) * hops;
  const done = Math.floor(b + 1e-9), holder = u < 0 ? -1 : way.path[Math.min(hops, done)];
  const stuck = `${cap(inText(way.held))} can see no rover further on. It keeps the message until a way opens.`;
  const text = u < 0 ? 'A message must go from the home base to the oxygen plant. Press Send a message.'
    : u < TRY ? 'The straight line fails. A hill stands in the way.'
    : !hops ? stuck
    : u < 1 ? `Hand to hand: ${inText(way.path[Math.min(hops - 1, done)])} passes the message on.`
    : way.ok ? `The message is at the oxygen plant after ${hops} hops. ${earth ? 'It never went by way of Earth.' : G.earth.now === 'down' ? 'Earth is below the skyline, and it still arrived.' : 'The link to Earth is off, and it still arrived.'}`
    : stuck;
  return { direct: a, hops: way.path.slice(1).map((v, k) => ({ a: way.path[k], b: v, f: Math.max(0, Math.min(1, b - k)) })), holder, present: [true, ...present, true], earth, hill: u >= 0, text };
}

// ---------- the flat picture: a side view along the straight line ----------
// The ground under the straight line from the base to the plant, from the height map, with the line itself and the
// rovers' links drawn between antenna tops. Heights are stretched (the label says by how much); a stretch keeps
// straight lines straight, so what is blocked in the picture is blocked on the ground. The rovers stand on the road,
// up to some 20 m to the side of the line, so a link can skim the drawn ground by under a metre.
let X, Y;
function drawFlat() {
  svg.replaceChildren();
  // the picture takes the stage's own shape, so the ground runs from edge to edge
  // (a phone draws it pixel for pixel, so the names keep their size; the rovers' names are on the buttons below)
  const ph = PHONE.matches, Hh = ph ? stageEl.clientHeight || 300 : 500, W = Math.round(Hh * (stageEl.clientWidth / stageEl.clientHeight || 1.6)), box = ph ? { l: 56, r: 56, t: 128, b: 56 } : { l: 230, r: 230, t: 190, b: 120 };
  svg.setAttribute('viewBox', `0 0 ${W} ${Hh}`);
  const P = G.side, D = P.D, zs = P.ground.filter(q => q[0] >= 0 && q[0] <= D).map(q => q[1]), z0 = Math.min(...zs) - 12, z1 = Math.max(...zs) + MAST_M + 6;
  const kx = (W - box.l - box.r) / D, ky = (Hh - box.t - box.b) / (z1 - z0);
  X = s => box.l + kx * s; Y = z => Hh - box.b - ky * (z - z0);
  const N = P.nodes, last = N.length - 1, top = i => [X(N[i].s), Y(N[i].z + MAST_M)];
  const text = (x, y, t, cls, anchor = 'middle') => { const e = el('text', { class: `c-label ${cls}`, x, y, 'text-anchor': anchor }); e.textContent = t; return e; };
  const ground = `M${X(P.ground[0][0]).toFixed(1)} ${Hh} ` + P.ground.map(q => `L${X(q[0]).toFixed(1)} ${Y(q[1]).toFixed(1)}`).join(' ') + ` L${X(P.ground[P.ground.length - 1][0]).toFixed(1)} ${Hh} Z`;
  const bx = X(P.block.s), by = Y(P.block.z);
  svg.append(el('path', { class: 'c-ground', d: ground }),
    el('line', { class: 'c-earthline', id: 'c-earthline', x1: top(0)[0], y1: top(0)[1], x2: top(0)[0] - (ph ? 26 : 60), y2: top(0)[1] - (ph ? 46 : 70) }), text(top(0)[0] - (ph ? 26 : 60), top(0)[1] - (ph ? 54 : 78), 'To Earth', 'earth'),
    el('line', { class: 'c-direct', id: 'c-direct', x1: top(0)[0], y1: top(0)[1], x2: top(0)[0], y2: top(0)[1] }),
    el('g', { id: 'c-hops' }),
    el('path', { class: 'c-hill', id: 'c-hill', d: 'M-8 6 L0 -9 L8 6 Z', transform: `translate(${bx.toFixed(1)} ${(by - 12).toFixed(1)})` }), text(bx, by - 28, 'Hill in the way', 'hill'),
    el('circle', { class: 'c-site', id: 'c-n0', cx: top(0)[0], cy: top(0)[1], r: 9 }), text(top(0)[0], top(0)[1] + 34, PLACE[ENDS[0]], '', ph ? 'start' : 'middle'),
    el('circle', { class: 'c-site', id: `c-n${last}`, cx: top(last)[0], cy: top(last)[1], r: 9 }), text(top(last)[0], top(last)[1] - 18, PLACE[ENDS[1]], '', ph ? 'end' : 'middle'),
    text(W - (ph ? 12 : 18), ph ? Hh - 10 : 34, `Side view. Heights drawn ${Math.round(ky / kx)} times taller.`, 'note', 'end'));
  for (let i = 1; i < last; i++) {
    const g = el('g', { class: 'c-rover', id: `c-n${i}`, transform: `translate(${top(i)[0].toFixed(1)} ${top(i)[1].toFixed(1)})` }, el('circle', { r: 10, fill: CAST[i - 1].colour }), el('text', { class: 'c-tag', y: i % 2 ? -17 : 30, 'text-anchor': 'middle' }));
    g.children[1].textContent = ph ? '' : CAST[i - 1].name;
    svg.append(g);
  }
  G.top = top;
}
function paintFlat(s) {
  const top = G.top, P = G.side, d = $('c-direct'), a = top(0), b = top(P.nodes.length - 1), f = s.direct * P.block.s / P.D;
  d.setAttribute('x2', a[0] + (b[0] - a[0]) * f); d.setAttribute('y2', a[1] + (b[1] - a[1]) * f);
  $('c-hill').style.visibility = s.hill ? 'visible' : 'hidden'; $('c-hill').nextSibling.style.visibility = s.hill ? 'visible' : 'hidden';
  $('c-earthline').style.visibility = s.earth ? 'visible' : 'hidden'; $('c-earthline').nextSibling.style.visibility = s.earth ? 'visible' : 'hidden';
  $('c-hops').replaceChildren(...s.hops.filter(h => h.f > 0).map(h => { const p = top(h.a), q = top(h.b); return el('line', { class: 'c-hop', x1: p[0], y1: p[1], x2: p[0] + (q[0] - p[0]) * h.f, y2: p[1] + (q[1] - p[1]) * h.f }); }));
  P.nodes.forEach((_, i) => { const n = $(`c-n${i}`); n.classList.toggle('has', s.holder === i); n.classList.toggle('gone', !s.present[i]); });
}

// ---------- one frame, both views ----------
function paint(u) {
  const s = stateAt(u);
  if (view) view.draw(s);
  paintFlat(s);
  say.textContent = s.text;
}

// the lines under the stage
function result() {
  const hops = way.path.length - 1, chain = way.path.map(nodeName).join(' → ');
  out.innerHTML = `<li><span class="c-name">Straight line:</span> blocked. The ground stands ${num(`${Math.round(G.block.over)} m`)} above it, ${num(`${Math.round(G.block.d0)} m`)} from the base.</li>`
    + `<li class="${way.ok ? 'win' : ''}"><span class="c-name">Hand to hand:</span> ${way.ok ? `${num(String(hops))} hops. ${esc(chain)}.` : `no way through. ${esc(cap(inText(way.held)))} keeps the message.`}</li>`
    + `<li><span class="c-name">Link to Earth:</span> ${earth ? `on, as when Earth is up. The message does not use it.` : `off. ${G.earth.now === 'down' ? 'Earth is below the skyline right now. ' : ''}The message does not need it.`}</li>`;
}

function update() {
  run++; compute(); result();
  sent = false; sendBtn.textContent = 'Send a message';
  paint(-1);
}

function send() {
  const me = ++run, T = FILM_S * 1000;
  sent = true; sendBtn.textContent = 'Send it again';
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
  const go = $('c-3d');
  const start = async () => {
    go.disabled = true; go.textContent = 'Loading the base';
    try {
      const { createCommScene } = await import('./scene3d.js');
      view = await createCommScene({ canvas: $('c-canvas'), labelsHost: $('c-labels'), tier: Math.min(2, info.tier), G, ends: ENDS, cast: CAST });
      stageEl.classList.add('is-3d'); $('c-canvas').classList.add('on');
      paint(sent ? 1 : -1);
      new IntersectionObserver(([e]) => view.pause(!e.isIntersecting || document.hidden), { threshold: 0.05 }).observe(stageEl);
      document.addEventListener('visibilitychange', () => view.pause(document.hidden));
      if (import.meta.env.DEV) window.__comm = { view, send };
    } catch (e) { console.error(e); }
    go.hidden = true;
  };
  if (info.tier >= 2 && !reduced()) { start(); return; }
  go.textContent = info.tier >= 2 ? 'Show it in 3D' : 'Try 3D anyway';
  go.hidden = false; go.addEventListener('click', start, { once: true });
}

async function main() {
  const { loadScene } = await import('../world/scene-data.js');   // the chunk the 3D scenes share
  const get = async (file, how) => { const r = await fetch(BASE + file); if (!r.ok) throw new Error(`${file}: HTTP ${r.status}`); return r[how](); };
  const inflate = async z => new Uint8Array(await new Response(new Blob([z]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
  const [pkg, meta, img] = await Promise.all([loadScene(`${BASE}scenes/${DAY.scene}/`), get('terrain/hero/meta.json', 'json'), get('terrain/hero/height_20m.png', 'arrayBuffer').then(b => png16(b, inflate))]);
  const H = heightField(img, meta), S = pkg.index.sites;
  const r = pkg.routes.find(q => q.leg === `${ENDS[0]}->${ENDS[1]}`); if (!r) throw new Error('the scene has no road between the two places');
  const road = []; for (let i = 0; i < r.n; i++) road.push([r.block[4 * i], r.block[4 * i + 1]]);
  const mid = relays(H, road); if (!mid || mid.length !== CAST.length) throw new Error(`the road needs ${mid ? mid.length : 'an unknown number of'} rovers in between, the page has ${CAST.length}`);
  const nodes = [road[0], ...mid, road[road.length - 1]], block = sight(H, nodes[0], nodes[nodes.length - 1]);
  if (block.ok) throw new Error('the two places see each other: the scene has no hill to show');
  // Earth at the scene's moment, from the package's hourly table
  const ch = await pkg.chunk(pkg.chunkIndex(DAY.t)), HC = pkg.hourlyColumns, row = (Math.floor(DAY.t) - ch.firstHour) * ch.hCols;
  const E = { bearing: ch.hourly[row + HC.earth_bearing_deg], top: ch.hourly[row + HC.earth_el_deg] + ch.hourly[row + HC.earth_radius_deg] }, eb = E.bearing * Math.PI / 180;
  E.now = earthState(E.top); earth = E.now === 'up';
  G = { sites: S, road, nodes, adj: links(H, nodes), block: { ...block, d0: Math.hypot(block.at[0] - nodes[0][0], block.at[1] - nodes[0][1]) }, earth: E };
  const A = nodes[0], B = nodes[nodes.length - 1];
  // the ground is drawn some way past both ends, along the same line
  const ux = (B[0] - A[0]) / block.d, uy = (B[1] - A[1]) / block.d, PAST = 1200, A0 = [A[0] - ux * PAST, A[1] - uy * PAST], B0 = [B[0] + ux * PAST, B[1] + uy * PAST];
  G.side = { D: block.d, ground: profile(H, A0, B0).map(q => [q[0] - PAST, q[1]]), nodes: nodes.map(q => project(H, A, B, q)), block: project(H, A, B, block.at) };
  earthBtn.setAttribute('aria-checked', String(earth)); earthBtn.textContent = `Link to Earth: ${earth ? 'on' : 'off'}`;
  present = mid.map(() => true);
  const box = $('c-rovers');
  mid.forEach((_, k) => {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'btn'; b.innerHTML = `<i style="background:${CAST[k].colour}"></i>${CAST[k].name}`; b.setAttribute('aria-pressed', 'true');
    b.addEventListener('click', () => { present[k] = !present[k]; b.setAttribute('aria-pressed', String(present[k])); b.setAttribute('aria-label', `${CAST[k].name}: ${present[k] ? 'on the road. Press to take it away' : 'taken away. Press to bring it back'}`); update(); send(); });
    box.append(b);
  });
  earthBtn.addEventListener('click', () => { earth = !earth; earthBtn.setAttribute('aria-checked', String(earth)); earthBtn.textContent = `Link to Earth: ${earth ? 'on' : 'off'}`; result(); paint(sent ? 1 : -1); });
  sendBtn.addEventListener('click', send);
  drawFlat(); update();
  PHONE.addEventListener('change', () => { drawFlat(); paint(sent ? 1 : -1); });
  let rw = stageEl.clientWidth; addEventListener('resize', () => { if (stageEl.clientWidth !== rw) { rw = stageEl.clientWidth; drawFlat(); paint(sent ? 1 : -1); } });
  if (import.meta.env.DEV) window.__commG = G;
  if (!navigator.connection?.saveData) (window.requestIdleCallback || (f => setTimeout(f, 400)))(() => offer3d().catch(e => console.error(e)), { timeout: 2500 });
}

// ---------- "Go deeper" ----------
// the Earth-sky figures and the eight questions of the protocol load when their block is opened
const lazy = (id, load) => $(id).addEventListener('toggle', () => { if ($(id).open) load().catch(e => console.error(e)); }, { once: true });
lazy('earth-sky', () => import('../research/earth-sky.js'));
lazy('protocol-deep', () => import('./deep-protocol.js'));
// an old address or a link that names something inside a block opens the block first
const target = location.hash.length > 1 && document.getElementById(location.hash.slice(1)), block = target && (target.matches('details') ? target : target.closest('details'));
if (block) { block.open = true; requestAnimationFrame(() => target.scrollIntoView()); }

main().catch(e => { say.textContent = `The map could not be loaded (${e.message}).`; console.error(e); });
