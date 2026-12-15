// Network Intelligence (Phase 8): HaulNet at work on real choices of one simulated year.
// The page loads three files and types no number of its own:
//   intelligence/haulnet-v1.json  the network as trained (tools/phase8/haulnet_train.py)
//   intelligence/replay.json      choices of one evaluation year, each with the base's state and every offer's
//                                 features (tools/phase8/site_data.py)
//   dispatch/roads.json           the base's roads on the real ground (as Cargo Dispatch)
// For the choice on screen it runs the network here, in the browser (haulnet.js: the same arithmetic as the Python
// code, held to the same check vectors), and draws what comes out: a score for each offer against the marketplace's
// pick, a time band, two risks, and whether the gate lets it step in. The sliders under "look inside" change one
// offer's features and run it again.
import './intelligence.css';
import { HaulNet } from './haulnet.js';
import { terrain, duration } from '../dispatch/bids.js';
import { PLACE } from '../scene/places.js';
import { srcAttrs, esc, fmt } from '../components/num.js';

const BASE = import.meta.env.BASE_URL, $ = id => document.getElementById(id), NS = 'http://www.w3.org/2000/svg';
const el = (name, attrs = {}, ...kids) => { const e = document.createElementNS(NS, name); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); e.append(...kids); return e; };
const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const OWNER = { A: '#4477AA', B: '#CCBB44', C: '#EE6677', NASA: '#4477AA', CoA: '#CCBB44', CoB: '#EE6677' };
const MK = '#4477AA', HN = '#FF8B3D';
const SRC_NET = 'Worked out in this page by the network (intelligence/haulnet-v1.json) from this choice\'s features (intelligence/replay.json; one year of the third-phase Moon Base at 64 times the landings, engine revision 8)';
const SRC_RUN = 'intelligence/replay.json: what the simulated year then did (tools/phase8/site_data.py)';

const say = $('hn-say'), svg = $('hn-svg'), list = $('hn-offers'), stageEl = $('hn');
let net, replay, road, file, feat, view = null;
let order = [], pos = 0, only = false, gate = true, tweak = null;   // tweak: {k, values: {featureIndex: value}}

const rover = o => `Rover ${o.veh + 1}`;
const place = id => PLACE[id] || id;
const tonnes = kg => (kg >= 1000 ? `${fmt(kg / 1000, 1)} t` : `${fmt(kg, 0)} kg`);
const pct = p => (p < 0.005 ? '<1 %' : `${fmt(100 * p, 0)} %`);
// a time band in hours, short: "1.5 h" when both ends round alike, else "1.5 to 1.9 h"
const band3 = (a, b) => (fmt(a, 1) === fmt(b, 1) ? `${fmt(a, 1)} h` : `${fmt(a, 1)} to ${fmt(b, 1)} h`);

// the choice on screen, its features (with the sliders' changes) and the network's answer
function current() {
  const d = replay.decisions[order[pos]], X = d.offers.map(o => o.x.slice());
  if (tweak) for (const [j, v] of Object.entries(tweak.values)) X[tweak.k][+j] = v;
  return { d, X, r: net.decide(d.ctx, X, gate) };
}
// an offer's whole way: from where the rover stands to the pickup, then stop by stop
function way(o) {
  const stops = [o.at, o.from, ...o.route]; let out = [];
  for (let i = 1; i < stops.length; i++) if (stops[i] !== stops[i - 1]) out = [...out, ...road.line(stops[i - 1], stops[i]).slice(out.length ? 1 : 0)];
  return out;
}

// ---------- the flat map (first paint, and the picture when 3D cannot run) ----------
let X0, Y0;
function fit() {
  const S = Object.values(file.sites), xs = S.map(s => s[0]), ys = S.map(s => s[1]), W = 800, H = 500, padX = 70, padTop = 70, padBot = 96;
  const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  const k = Math.min((W - 2 * padX) / (x1 - x0), (H - padTop - padBot) / (y1 - y0)), ox = (W - k * (x1 - x0)) / 2, oy = (H - padTop - padBot - k * (y1 - y0)) / 2;
  X0 = x => ox + k * (x - x0); Y0 = y => H - padBot - oy - k * (y - y0);
}
const at = name => { const s = file.sites[name]; return [X0(s[0]), Y0(s[1])]; };
const pts = line => line.map(p => `${X0(p[0]).toFixed(1)},${Y0(p[1]).toFixed(1)}`).join(' ');

function drawMap({ d, r }) {
  svg.replaceChildren();
  const g = el('g', { class: 'hn-roads' });
  for (const e of file.edges) if (e.pts && e.a < e.b) g.append(el('polyline', { points: pts(e.pts) }));
  svg.append(g);
  const touched = new Set(d.offers.flatMap(o => [o.at, o.from, ...o.route]));
  svg.append(el('polyline', { class: 'hn-route mk', points: pts(way(d.offers[0])) }));
  const lead = r.pick !== 0 ? r.pick : r.handedBack ? r.wanted : -1;
  if (lead > 0) svg.append(el('polyline', { class: `hn-route hn${r.handedBack ? ' maybe' : ''}`, points: pts(way(d.offers[lead])) }));
  for (const name of Object.keys(file.sites)) {
    const [x, y] = at(name), main = touched.has(name);
    svg.append(el('circle', { class: main ? 'hn-site main' : 'hn-site', cx: x, cy: y, r: main ? 9 : 4 }));
    if (main) { const t = el('text', { class: 'hn-label', x, y: y + 26, 'text-anchor': 'middle' }); t.textContent = place(name); svg.append(t); }
  }
  const seen = new Map();   // rovers standing at one place sit side by side
  const drawn = new Set();
  d.offers.forEach(o => {
    if (drawn.has(o.veh)) return; drawn.add(o.veh);
    const n = seen.get(o.at) || 0; seen.set(o.at, n + 1);
    const [x, y] = at(o.at), mine = d.offers.findIndex(q => q.veh === o.veh);
    const cls = ['hn-rover', mine === 0 ? 'mk' : '', (r.pick !== 0 && d.offers[r.pick].veh === o.veh) ? 'hn' : ''].filter(Boolean).join(' ');
    const body = el('g', { class: cls, transform: `translate(${(x + n * 30).toFixed(1)}, ${(y - 4).toFixed(1)})` },
      el('circle', { class: 'hn-tag', r: 15, stroke: OWNER[o.owner] || '#888' }),
      el('rect', { class: 'hn-body', x: -11, y: -7, width: 22, height: 11, rx: 3 }), el('circle', { class: 'hn-wheel', cx: -7, cy: 6, r: 3.5 }), el('circle', { class: 'hn-wheel', cx: 7, cy: 6, r: 3.5 }));
    const t = el('text', { class: 'hn-rname', y: -22, 'text-anchor': 'middle' }); t.textContent = rover(o); body.append(t);
    svg.append(body);
  });
}

// ---------- the offers, one card each ----------
function drawOffers({ d, X, r }) {
  const rel = r.rel.mean, span = Math.max(0.3, ...rel.map(Math.abs), ...r.rel.std.map((s, k) => Math.abs(rel[k]) + s));
  const iPlan = feat.offer.indexOf('plan_h');
  list.innerHTML = d.offers.map((o, k) => {
    const plan = X[k][iPlan] * 24, band = r.out.eta[k], risk = r.out.risk[k];
    const tags = [k === 0 ? '<b class="hn-tagc mk">marketplace</b>' : '', r.pick === k && k !== 0 ? '<b class="hn-tagc hn">HaulNet</b>' : '', r.handedBack && r.wanted === k ? '<b class="hn-tagc maybe">handed back</b>' : ''].join('');
    const w = Math.min(50, 50 * Math.abs(rel[k]) / span), side = rel[k] < 0 ? 'better' : 'worse', sd = Math.min(50, 50 * r.rel.std[k] / span);
    const bar = k === 0 ? '<span class="hn-bar zero" aria-label="This is the marketplace\'s pick: the others are scored against it"><i class="mid"></i></span>'
      : `<span class="hn-bar ${side}" role="img" aria-label="Scored ${side} than the marketplace's pick"><i class="mid"></i><i class="fill" style="width:${w.toFixed(1)}%"></i><i class="sd" style="width:${(2 * sd).toFixed(1)}%;${side === 'better' ? 'right' : 'left'}:calc(50% + ${w.toFixed(1)}% - ${sd.toFixed(1)}%)"></i></span>`;
    return `<li class="${r.pick === k ? 'pick' : ''}"><i class="hn-dot" style="background:${OWNER[o.owner] || '#888'}"></i>
<span class="hn-name">${esc(rover(o))}</span>${tags}
<span class="hn-job">${o.items} ${o.items === 1 ? 'box' : 'boxes'}, ${esc(tonnes(o.kg))}, to ${esc(o.route.map(s => 'the ' + place(s).toLowerCase()).join(', then '))}</span>
${bar}
<span class="hn-nums"><span class="num"${srcAttrs('Modelled', SRC_NET + ': the 10 % and 90 % ends of the time band, as multiples of the planned hours')}><span class="v">${esc(band3(plan * band[0], plan * band[2]))}</span></span>
<span class="hn-risk" title="Chance the night catches this job">night <span class="num"${srcAttrs('Modelled', SRC_NET + ': the night-risk head, calibrated')}><span class="v">${esc(pct(risk[0]))}</span></span></span>
<span class="hn-risk" title="Chance of a fault on this job">fault <span class="num"${srcAttrs('Modelled', SRC_NET + ': the fault-risk head, calibrated')}><span class="v">${esc(pct(risk[1]))}</span></span></span></span></li>`;
  }).join('');
}

// an offer in words: the rover and where its load is going (two offers can be the same rover with different loads)
const trip = o => `${rover(o)} to the ${place(o.route[o.route.length - 1]).toLowerCase()}`;
function words({ d, r }) {
  const mk = trip(d.offers[0]);
  if (d.offers.length < 2) return `One offer only: ${mk}.`;
  if (r.pick !== 0) return `The marketplace would send ${mk}. All four members prefer ${trip(d.offers[r.pick])}, so HaulNet steps in.`;
  if (r.handedBack) return `HaulNet leans to ${trip(d.offers[r.wanted])}, but its members do not all agree. It hands back: ${mk}.`;
  return `HaulNet agrees with the marketplace: ${mk}.`;
}

function when({ d, r }) {
  const day = Math.floor(d.t_h / 24) + 1, same = !tweak && r.pick === d.pick && d.outcome;
  const then = same ? ` It took <span class="num"${srcAttrs('Modelled', SRC_RUN)}><span class="v">${esc(duration(d.outcome.real_h))}</span></span>${d.outcome.night ? ', with a night in the middle' : d.outcome.fault ? ', with a fault on the way' : ''}.` : '';
  $('hn-when').innerHTML = `Choice ${pos + 1} of ${order.length}, day ${day}, at ${replay.multiplier} times NASA's landings.${then}`;
}

// ---------- inside the network: who looks at whom ----------
function drawNet({ d, r }) {
  const s = $('hn-net'); if (!s) return;
  s.replaceChildren();
  const K = d.offers.length, cx = 260, cy = 170, R = 104, A = r.out.attn;
  const P = d.offers.map((_, k) => { const a = -Math.PI / 2 + 2 * Math.PI * k / K; return [cx + R * Math.cos(a), cy + R * Math.sin(a)]; });
  for (let i = 0; i < K; i++) {
    s.append(el('line', { class: 'hn-att ctx', x1: P[i][0], y1: P[i][1], x2: cx, y2: cy, 'stroke-width': (0.5 + 9 * A[i + 1][0]).toFixed(2), opacity: (0.25 + 0.75 * A[i + 1][0]).toFixed(2) }));
    for (let j = 0; j < K; j++) if (i !== j) {
      const w = A[i + 1][j + 1];   // offer i looking at offer j; drawn as a curve that bends one way, so i->j and j->i are two lines
      const mx = (P[i][0] + P[j][0]) / 2, my = (P[i][1] + P[j][1]) / 2, nx = -(P[j][1] - P[i][1]) * 0.12, ny = (P[j][0] - P[i][0]) * 0.12;
      s.append(el('path', { class: 'hn-att', d: `M${P[i][0].toFixed(1)} ${P[i][1].toFixed(1)} Q${(mx + nx).toFixed(1)} ${(my + ny).toFixed(1)} ${P[j][0].toFixed(1)} ${P[j][1].toFixed(1)}`, 'stroke-width': (0.4 + 10 * w).toFixed(2), opacity: (0.15 + 0.85 * Math.min(1, 2.5 * w)).toFixed(2) }));
    }
  }
  s.append(el('circle', { class: 'hn-node ctx', cx, cy, r: 36 }));
  const c = el('text', { class: 'hn-nlabel', x: cx, y: cy + 4, 'text-anchor': 'middle' }); c.textContent = 'the base'; s.append(c);
  d.offers.forEach((o, k) => {
    const cls = ['hn-node', k === 0 ? 'mk' : '', r.pick === k && k ? 'hn' : '', r.handedBack && r.wanted === k ? 'maybe' : ''].filter(Boolean).join(' ');
    s.append(el('circle', { class: cls, cx: P[k][0], cy: P[k][1], r: 22, stroke: OWNER[o.owner] || '#888' }));
    const t = el('text', { class: 'hn-nlabel', x: P[k][0], y: P[k][1] + 4, 'text-anchor': 'middle' }); t.textContent = `R${o.veh + 1}`; s.append(t);
    const sc = el('text', { class: 'hn-nscore', x: P[k][0], y: P[k][1] + (P[k][1] > cy ? 40 : -30), 'text-anchor': 'middle' });
    sc.textContent = k === 0 ? 'the pick to beat' : `${r.rel.mean[k] < 0 ? 'better' : 'worse'} by ${fmt(Math.abs(r.rel.mean[k]), 2)}`; s.append(sc);
  });
}

// ---------- the sliders: change one offer and run the network again ----------
const SL = [['slack', 'dark_slack', v => `${fmt(v * 24, 0)} h`], ['load', 'load_frac', v => `${fmt(100 * v, 0)} %`], ['age', 'oldest_age', v => `${fmt(v * 48, 0)} h`]];
function syncSliders() {
  const { d, X } = current(), sel = $('hn-pickoffer'); if (!sel) return;
  const k = tweak ? tweak.k : Math.min(1, d.offers.length - 1);
  sel.innerHTML = d.offers.map((o, i) => `<option value="${i}"${i === k ? ' selected' : ''}>${esc(trip(o))}${i === 0 ? ' (marketplace)' : ''}</option>`).join('');
  for (const [id, name, show] of SL) { const j = feat.offer.indexOf(name), v = X[k][j]; $(`hn-s-${id}`).value = v; $(`hn-o-${id}`).textContent = show(v); }
}
function onSlide() {
  const { d } = current(), k = +$('hn-pickoffer').value, values = {};
  for (const [id, name, show] of SL) { const v = +$(`hn-s-${id}`).value; values[feat.offer.indexOf(name)] = v; $(`hn-o-${id}`).textContent = show(v); }
  tweak = { k, values };
  const c = current(); render(c, false);
  const base = net.decide(d.ctx, d.offers.map(o => o.x), gate);
  $('hn-what-say').textContent = c.r.pick === base.pick ? `Still ${trip(d.offers[c.r.pick])}.` : `Now ${trip(d.offers[c.r.pick])}, not ${trip(d.offers[base.pick])}.`;
}

function render(c = current(), sliders = true) {
  drawMap(c); drawOffers(c); drawNet(c); when(c);
  say.textContent = words(c);
  if (sliders) { syncSliders(); const w = $('hn-what-say'); if (w) w.textContent = ''; }
  view?.show(c.d, c.r);
}

function refilter() {
  const all = replay.decisions.map((_, i) => i);
  const keep = only ? all.filter(i => { const d = replay.decisions[i], r = net.decide(d.ctx, d.offers.map(o => o.x), gate); return r.pick !== 0 || r.handedBack; }) : all;
  order = keep.length ? keep : all; pos = Math.min(pos, order.length - 1);
}
const step = n => { tweak = null; pos = (pos + n + order.length) % order.length; render(); };

// 3D where the graphics can take it: the same choice on the real ground (scene3d.js, a lazy chunk)
async function offer3d() {
  const { detectTier } = await import('../stage/tier.js'), info = await detectTier();
  if (info.tier < 1) return;
  const go = $('hn-3d');
  const start = async () => {
    go.disabled = true; go.textContent = 'Loading the base';
    try {
      const { createIntelScene } = await import('./scene3d.js');
      view = await createIntelScene({ canvas: $('hn-canvas'), labelsHost: $('hn-labels'), tier: Math.min(2, info.tier), fleet: replay.fleet, line: (a, b) => road.line(a, b), colours: { owner: OWNER, mk: MK, hn: HN } });
      stageEl.classList.add('is-3d'); $('hn-canvas').classList.add('on');
      const c = current(); view.show(c.d, c.r);
      new IntersectionObserver(([e]) => view.pause(!e.isIntersecting || document.hidden), { threshold: 0.05 }).observe(stageEl);
      document.addEventListener('visibilitychange', () => view.pause(document.hidden));
      if (import.meta.env.DEV) window.__hn = { view, net, replay };
    } catch (e) { console.error(e); }
    go.hidden = true;
  };
  if (info.tier >= 2 && !reduced()) { start(); return; }
  go.textContent = info.tier >= 2 ? 'Show it in 3D' : 'Try 3D anyway';
  go.hidden = false; go.addEventListener('click', start, { once: true });
}

async function main() {
  const get = async name => { const r = await fetch(BASE + name); if (!r.ok) throw new Error(`${name}: HTTP ${r.status}`); return r.json(); };
  const [model, rep, f] = await Promise.all([get('intelligence/haulnet-v1.json'), get('intelligence/replay.json'), get('dispatch/roads.json')]);
  net = new HaulNet(model); replay = rep; file = f; road = terrain(f); feat = model.features;
  fit(); refilter();
  // start on a choice where the network steps in, if the year has one
  const first = order.findIndex(i => { const d = replay.decisions[i]; return net.decide(d.ctx, d.offers.map(o => o.x), true).pick !== 0; });
  pos = Math.max(0, first);
  $('hn-prev').addEventListener('click', () => step(-1));
  $('hn-next').addEventListener('click', () => step(1));
  $('hn-only').addEventListener('click', e => { only = !only; e.currentTarget.setAttribute('aria-pressed', String(only)); tweak = null; refilter(); render(); });
  $('hn-gate').addEventListener('click', e => { gate = !gate; e.currentTarget.setAttribute('aria-pressed', String(gate)); refilter(); render(); });
  $('hn-window').addEventListener('click', () => window.open(location.href, 'haulnet', 'popup=yes,width=1320,height=920'));
  if (window.name === 'haulnet') { $('hn-window').hidden = true; document.documentElement.classList.add('hn-own-window'); }
  for (const [id] of SL) $(`hn-s-${id}`)?.addEventListener('input', onSlide);
  $('hn-pickoffer')?.addEventListener('change', () => { tweak = null; const k = +$('hn-pickoffer').value; const { X } = current(); for (const [id, name, show] of SL) { const v = X[k][feat.offer.indexOf(name)]; $(`hn-s-${id}`).value = v; $(`hn-o-${id}`).textContent = show(v); } });
  $('hn-reset')?.addEventListener('click', () => { tweak = null; render(); });
  render();
  if (!navigator.connection?.saveData) (window.requestIdleCallback || (fn => setTimeout(fn, 400)))(() => offer3d().catch(e => console.error(e)), { timeout: 2500 });
}
main().catch(e => { say.textContent = `The network could not be loaded (${e.message}).`; console.error(e); });
