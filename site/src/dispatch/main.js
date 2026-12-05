// Cargo Dispatch (F-82): "Which rover takes the job?" One load waits at the landing pad; three rovers answer with the
// time each needs to bring it to the base; the fastest one that can carry it wins. The visitor picks the load, takes the
// winner away and sends the rover. Every number that drives the picture comes from two data files: the road distances of
// the base (data/site_graph.json) and each rover's speed and load limit (lunarsim/catalog-v1.json). Where the three
// rovers stand at the start is the scene's setup, written here.
// The picture (LEAD's scene rules): on good graphics the base opens in 3D by itself (scene3d.js, a lazy chunk) and
// "Send it" runs a short film: the bids pop up one after another, the best lights, its route lights up on the ground, the
// rover drives it and a clock counts the Moon minutes. "Take the winner away" plays it again with the next rover. The flat
// map below is the first paint and stays for weak graphics (with a button to try 3D) and when 3D fails.
import './dispatch.css';
import { loadCatalog } from '../catalog.js';
import { srcAttrs, esc, fmt } from '../components/num.js';
import { roads, bids, duration } from './bids.js';
import { PLACE } from '../scene/places.js';
import { TRIO } from '../scene/diorama.js';

const BASE = import.meta.env.BASE_URL, $ = id => document.getElementById(id);
const NS = 'http://www.w3.org/2000/svg';
const el = (name, attrs = {}, ...kids) => { const e = document.createElementNS(NS, name); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); e.append(...kids); return e; };
const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

// the scene: a load from the landing pad to the base; where each rover happens to stand
const JOB = { from: 'PAD_A', to: 'BASE' };
const ROVERS = [
  { id: 'MICRO', name: 'Small rover', at: 'PAD_A', where: 'at the landing pad', colour: TRIO[0] },
  { id: 'LTV', name: 'Mid-size rover', at: 'ISRU', where: 'at the oxygen plant', colour: TRIO[1] },
  { id: 'HAUL', name: 'Heavy hauler', at: 'CONSTR', where: 'at the building site', colour: TRIO[2] },
];
const LOADS = [['MICRO', 'Small box'], ['LTV', 'Fuel tank'], ['HAUL', 'Big machine']];   // each as heavy as that rover's limit
const TOUCHED = new Set([JOB.from, JOB.to, 'DEPOT', ...ROVERS.map(r => r.at)]);   // every place a rover or the route touches gets its name (the road from the pad runs by the cargo depot)
const SRC = "Worked out in this page: the road distance in data/site_graph.json divided by the rover's speed in lunarsim/catalog-v1.json";

const say = $('d-say'), svg = $('d-svg'), list = $('d-bids'), busyBtn = $('d-busy'), sendBtn = $('d-send'), clock = $('d-clock'), stageEl = $('dispatch');
let graph, road, rovers, loadIdx = 0, answers = [], anim = 0, sent = false, view = null;   // view: the 3D scene once it runs

const tonnes = kg => `${fmt(kg / 1000, kg % 1000 ? 1 : 0)} t`;

// site coordinates (km, y up) -> picture, fitted to the places the job touches (the roads to the rest of the base run
// off the edge). A phone gets a square picture so the map stays readable.
const PHONE = matchMedia('(max-width: 40rem)');
let X, Y;
function fit() {
  const near = graph.sites.filter(s => TOUCHED.has(s.name)), xs = near.map(s => s.x), ys = near.map(s => s.y), W = PHONE.matches ? 420 : 800, H = PHONE.matches ? 420 : 500, padX = PHONE.matches ? 50 : 70, padTop = PHONE.matches ? 96 : 80, padBot = PHONE.matches ? 50 : 104;   // wide screens: the buttons lie over the foot of the stage
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  const k = Math.min((W - 2 * padX) / (x1 - x0), (H - padTop - padBot) / (y1 - y0)), ox = (W - k * (x1 - x0)) / 2, oy = (H - padTop - padBot - k * (y1 - y0)) / 2;
  X = x => ox + k * (x - x0); Y = y => H - padBot - oy - k * (y - y0);
}
const at = name => { const s = graph.sites.find(x => x.name === name); return [X(s.x), Y(s.y)]; };

function draw() {
  svg.replaceChildren();
  const g = el('g', { class: 'd-roads' });
  for (const e of graph.edges) { const [x1, y1] = at(e.a), [x2, y2] = at(e.b); g.append(el('line', { x1, y1, x2, y2 })); }
  svg.append(g, el('polyline', { class: 'd-route', id: 'd-route', points: '' }));
  for (const s of graph.sites) {
    const [x, y] = at(s.name), main = TOUCHED.has(s.name) && PLACE[s.name];
    svg.append(el('circle', { class: main ? 'd-site main' : 'd-site', cx: x, cy: y, r: main ? 11 : 5 }));
    if (main) { const t = el('text', { class: 'd-label', x, y: y + 30, 'text-anchor': 'middle' }); t.textContent = main; svg.append(t); }
  }
  const [cx, cy] = at(JOB.from);
  svg.append(el('rect', { class: 'd-crate', id: 'd-crate', x: cx - 26, y: cy - 22, width: 13, height: 13, rx: 2 }));
  rovers.forEach((r, i) => {
    const [x, y] = at(r.at), dy = r.at === JOB.from ? -4 : 0;
    const body = el('g', { class: 'd-rover', id: `d-r-${r.id}`, transform: `translate(${x + (r.at === JOB.from ? 22 : 0)}, ${y + dy})` },
      el('circle', { class: 'd-ring', r: 22 }), el('circle', { class: 'd-tag', r: 16, stroke: r.colour }),
      el('rect', { class: 'd-body', x: -13, y: -8, width: 26, height: 13, rx: 4 }),
      el('circle', { class: 'd-wheel', cx: -8, cy: 7, r: 4 }), el('circle', { class: 'd-wheel', cx: 8, cy: 7, r: 4 }),
      el('rect', { class: 'd-bub', x: -38, y: -40, width: 76, height: 22, rx: 11 }), el('text', { class: 'd-bid', y: -25, 'text-anchor': 'middle' }));
    body.dataset.i = i;
    svg.append(body);
  });
}

function update() {
  cancelAnimationFrame(anim); sent = false; sendBtn.textContent = 'Send it';
  const kg = rovers.find(r => r.id === LOADS[loadIdx][0]).capacityKg;
  answers = bids(rovers, { ...JOB, kg }, road);
  const win = answers.find(a => a.wins);
  rovers.forEach((r, i) => {
    const a = answers[i], g = $(`d-r-${r.id}`), [x, y] = at(r.at);
    g.setAttribute('transform', `translate(${x + (r.at === JOB.from ? 22 : 0)}, ${y + (r.at === JOB.from ? -4 : 0)})`);
    g.classList.toggle('win', !!a.wins); g.classList.toggle('out', a.hours === undefined);
    g.querySelector('.d-bid').textContent = a.why === 'away' ? 'busy' : a.why === 'heavy' ? 'too heavy' : duration(a.hours);
  });
  const [cx, cy] = at(JOB.from);
  $('d-crate').setAttribute('x', cx - 26); $('d-crate').setAttribute('y', cy - 22);
  $('d-route').setAttribute('points', win ? win.path.map(n => at(n).join(',')).join(' ') : '');
  const name = id => rovers.find(r => r.id === id).name.toLowerCase();
  if (view) {   // 3D: the rovers wait at their places; the answers come with the film
    view.reset({ away: rovers.filter(r => r.away).map(r => r.id) }); clock.hidden = true;
    say.textContent = `A ${LOADS[loadIdx][1].toLowerCase()} waits at the landing pad. Press Send it to ask the rovers.`;
  } else say.textContent = win ? `The ${name(win.id)} wins. It can have the load at the base in ${duration(win.hours)}.`
    : 'No free rover can carry this load. The job waits until one comes back.';
  list.innerHTML = rovers.map((r, i) => {
    const a = answers[i];
    const ans = a.why === 'away' ? 'busy with another job' : a.why === 'heavy' ? `too heavy: it carries up to <span class="num"${srcAttrs(r.cap.flag, r.cap.source)}><span class="v">${esc(tonnes(r.capacityKg))}</span></span>`
      : `<span class="num"${srcAttrs('Modelled', SRC)}><span class="v">${esc(duration(a.hours))}</span></span>${a.wins ? ' <b class="d-won">wins the job</b>' : ''}`;
    return `<li class="${a.wins ? 'win' : ''}"><i class="d-dot" style="background:${r.colour}"></i><span class="d-name">${esc(r.name)}</span> <span class="d-where">${esc(r.where)}</span><span class="d-ans">${ans}</span></li>`;
  }).join('');
  sendBtn.disabled = !win && !view;
  const anyAway = rovers.some(r => r.away);
  busyBtn.textContent = !win && anyAway ? 'Bring the rovers back' : 'Take the winner away';
  busyBtn.disabled = !win && !anyAway;
}

// drive the winner along its road to the pad and on to the base (about six seconds; a cut under reduced motion)
function send() {
  const win = answers.find(a => a.wins);
  if (view) { film(); return; }
  if (!win) return;
  if (sent) { update(); return; }
  sent = true; sendBtn.textContent = 'Start again';
  const r = rovers.find(x => x.id === win.id), g = $(`d-r-${r.id}`), crate = $('d-crate');
  const pts = win.path.map(at), pick = road.path(r.at, JOB.from).length - 1;
  const seg = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1])), total = seg.reduce((a, b) => a + b, 0);
  const upTo = pick ? seg.slice(0, pick).reduce((a, b) => a + b, 0) : 0;
  const pos = d => { let i = 0; while (i < seg.length - 1 && d > seg[i]) d -= seg[i++]; const f = seg[i] ? Math.min(1, d / seg[i]) : 1; return [pts[i][0] + f * (pts[i + 1][0] - pts[i][0]), pts[i][1] + f * (pts[i + 1][1] - pts[i][1])]; };
  const frame = d => {
    const [x, y] = pos(d);
    g.setAttribute('transform', `translate(${x}, ${y})`);
    if (d >= upTo) { crate.setAttribute('x', x - 6.5); crate.setAttribute('y', y - 22); }
  };
  const done = () => { frame(total); say.textContent = `Delivered. On the Moon that drive takes ${duration(win.hours)}.`; };
  g.querySelector('.d-bid').textContent = 'on the way';
  say.textContent = `The ${r.name.toLowerCase()} is on its way.`;
  if (reduced()) { done(); return; }
  const T = 6000, t0 = performance.now();
  const step = now => {
    const u = Math.min(1, (now - t0) / T), e = u < 0.5 ? 2 * u * u : 1 - 2 * (1 - u) * (1 - u);   // ease in and out
    frame(e * total);
    if (u < 1) anim = requestAnimationFrame(step); else done();
  };
  anim = requestAnimationFrame(step);
}

// the film in 3D: under ten seconds, replayable; under reduced motion it cuts to the end
const bidText = a => (a.why === 'away' ? 'busy' : a.why === 'heavy' ? 'too heavy' : duration(a.hours));
async function film() {
  const win = answers.find(a => a.wins), name = id => rovers.find(r => r.id === id).name.toLowerCase();
  // The minutes come from the road list (pad, cargo depot, base); the 3D scene can only draw the terrain routes of its
  // package, which has no road between the pad and the depot. Until both use one road set (asked of BACKEND), the film
  // shows no time on or beside the lit route: the answers pop up before it lights, and the times stay in the list below.
  sendBtn.textContent = 'Play it again'; clock.hidden = true;
  await view.play(rovers.map((r, i) => ({ id: r.id, text: bidText(answers[i]), wins: !!answers[i].wins, away: answers[i].why === 'away' })), {
    say(step) {
      say.textContent = step === 'bids' ? 'Each free rover says how soon it can bring the load.'
        : step === 'none' ? 'No free rover can carry this load. The job waits until one comes back.'
        : step === 'win' ? `The ${name(win.id)} is fastest, so it wins the job.`
        : step === 'drive' ? `The ${name(win.id)} drives to the pad and picks up the load.`
        : 'Delivered. The list below shows how long each rover would take.';
    },
  });
}

// 3D where the graphics can take it: by itself on good graphics when motion is allowed, behind a button otherwise
async function offer3d() {
  const { detectTier } = await import('../stage/tier.js'), info = await detectTier();
  if (info.tier < 1) return;
  const go = $('d-3d');
  const start = async () => {
    go.disabled = true; go.textContent = 'Loading the base';
    try {
      const { createDispatchScene } = await import('./scene3d.js');
      view = await createDispatchScene({ canvas: $('d-canvas'), labelsHost: $('d-labels'), tier: Math.min(2, info.tier), rovers: ROVERS, job: JOB });
      cancelAnimationFrame(anim); stageEl.classList.add('is-3d'); $('d-canvas').classList.add('on');
      update();
      new IntersectionObserver(([e]) => view.pause(!e.isIntersecting || document.hidden), { threshold: 0.05 }).observe(stageEl);
      document.addEventListener('visibilitychange', () => view.pause(document.hidden));
      if (import.meta.env.DEV) window.__dispatch = { view, film };
    } catch (e) { console.error(e); }
    go.hidden = true;
  };
  if (info.tier >= 2 && !reduced()) { start(); return; }
  go.textContent = info.tier >= 2 ? 'Show it in 3D' : 'Try 3D anyway';
  go.hidden = false; go.addEventListener('click', start, { once: true });
}

async function main() {
  const [g, cat] = await Promise.all([fetch(BASE + 'world/site_graph.json').then(r => { if (!r.ok) throw new Error(`site graph: HTTP ${r.status}`); return r.json(); }), loadCatalog()]);
  graph = g; road = roads(g);
  rovers = ROVERS.map(r => { const e = cat.entry(r.id); return { ...r, speedKmh: e.speed_kmh.value, capacityKg: e.capacity_kg.value, cap: e.capacity_kg, away: false }; });
  fit(); draw();
  PHONE.addEventListener('change', () => { fit(); draw(); update(); });
  const loads = $('d-loads');
  LOADS.forEach(([id, label], i) => {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'btn'; b.textContent = `${label} · ${tonnes(rovers.find(r => r.id === id).capacityKg)}`;
    b.setAttribute('aria-pressed', String(i === loadIdx));
    b.addEventListener('click', () => { loadIdx = i; for (const o of loads.children) o.setAttribute('aria-pressed', String(o === b)); update(); });
    loads.append(b);
  });
  busyBtn.addEventListener('click', () => {
    const win = answers.find(a => a.wins);
    if (win) rovers.find(r => r.id === win.id).away = true; else for (const r of rovers) r.away = false;
    update();
    if (view && win) film();   // the same job again, with the next rover
  });
  sendBtn.addEventListener('click', send);
  update();
  if (!navigator.connection?.saveData) (window.requestIdleCallback || (f => setTimeout(f, 400)))(() => offer3d().catch(e => console.error(e)), { timeout: 2500 });
}
main().catch(e => { say.textContent = `The map could not be loaded (${e.message}).`; console.error(e); });
