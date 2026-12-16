// Build-time HTML for every page: shared header/footer, Lucide icons, markdown content, headline numbers.
// Used by the Vite plugin in vite.config.js (transformIndexHtml); nothing here ships to the browser.
import { readFileSync, existsSync } from 'node:fs';
import { join, relative, sep } from 'node:path';
import { picture } from './pictures.mjs';
import { marked } from 'marked';
import { fix, corrected } from './correction.mjs';   // Phase 8: the correction of 13 December 2026
import { num, esc, srcAttrs, fmt } from '../src/components/num.js';
import { NAV, FOOT } from './site-map.mjs';
import { read as readChecks, COMPONENTS, COMPONENTS_6, COMPONENTS_7 } from '../src/verify/phase5.js';

export const SITE = join(import.meta.dirname, '..');
export const ROOT = join(SITE, '..');
export const REPO = 'https://github.com/azizjonrahimov/Lunar-Haul';

// ---------- icons (Lucide, ISC) ----------
const iconCache = {};
export function icon(name, cls = 'icon') {
  if (!iconCache[name]) {
    const svg = readFileSync(join(SITE, 'node_modules', 'lucide-static', 'icons', `${name}.svg`), 'utf8');
    iconCache[name] = svg.replace(/<!--[\s\S]*?-->/g, '').replace(/\s*\n\s*/g, ' ').trim()
      .replace(/class="[^"]*"/, '').replace(/\s(width|height)="24"/g, '');
  }
  return iconCache[name].replace('<svg', `<svg class="${cls}" aria-hidden="true" focusable="false"`);
}

// ---------- navigation (F-82: names and addresses from lib/site-map.mjs) ----------
// Six top-level items, three of them disclosure menus (Systems, Simulators, About). A menu opens on click and on
// Enter/Space (it is a button), closes on Escape, on a click outside and when focus leaves it (src/main.js). Without
// JavaScript the footer lists every link; at phone width the menus fold open inside the phone menu as plain groups.
export { NAV, FOOT };

// The one honest sentence: in the footer of every page and on About, never softened (inbox F-82, section 3).
export const HONEST = 'LunarHaul is a research project. Its numbers come from computer simulations of a future Moon base, built on NASA terrain data. Nothing here has flown on the Moon yet.';

// Inline head script: the stored theme and reading depth, before first paint (the <html> tag carries the defaults)
export const boot = () => `<script>(function(){var d=document.documentElement;try{var t=localStorage.getItem('lunarhaul.theme');if(t==='light'||t==='dark')d.dataset.theme=t;if(localStorage.getItem('lunarhaul.depth')==='details')d.dataset.depth='details'}catch(e){}})()</script>`;

const MARK = '<svg class="brand-mark" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M12 2.5a9.5 9.5 0 1 0 0 19a6.5 9.5 0 0 1 0-19z" fill="currentColor"/></svg>';

// F-92: Home is the page everything leads to: the logo on every page, and the first item of the phone menu (hidden on a
// wide screen, where the logo does that job).
export function header(base, path) {
  const here = path.replace(/^\//, '').replace(/index\.html$/, '');
  const link = ([href, label]) => `<li><a href="${base}${href}"${here === href ? ' aria-current="page"' : ''}>${label}</a></li>`;
  const items = NAV.map(n => Array.isArray(n) ? link(n) : `<li class="nav-menu${n.items.some(([h]) => h === here) ? ' has-current' : ''}">`
    + `<button class="nav-menu-btn" type="button" aria-expanded="false" aria-controls="${n.id}">${n.label}${icon('chevron-down')}</button>`
    + `<span class="nav-group" aria-hidden="true">${n.label}</span>`
    + `<ul class="nav-sub" id="${n.id}" aria-label="${n.label}">${n.items.map(link).join('')}</ul></li>`).join('');
  return `<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap bar">
  <a class="brand" href="${base}"${here === '' ? ' aria-current="page"' : ''}>${MARK}LunarHaul</a>
  <button class="theme-btn menu-btn" type="button" aria-expanded="false" aria-controls="site-nav" data-menu>${icon('menu')}<span class="visually-hidden">Menu</span></button>
  <nav aria-label="Main"><ul class="nav" id="site-nav"><li class="nav-home"><a href="${base}"${here === '' ? ' aria-current="page"' : ''}>Home</a></li>${items}</ul></nav>
  <div class="bar-tools">
    <div class="depth" role="group" aria-label="How much detail to show"><button type="button" data-depth-set="simple" aria-pressed="true">Simple</button><button type="button" data-depth-set="details" aria-pressed="false">Details</button></div>
    <button class="theme-btn" type="button" data-theme-toggle title="Switch light or dark theme">${icon('sun', 'icon i-light')}${icon('moon', 'icon i-dark')}<span class="visually-hidden">Switch light or dark theme</span></button>
  </div>
</div></header>`;
}

export function footer(base) {
  // every page in plain links (the menus need JavaScript; these do not)
  const a = ([href, label]) => `<li><a href="${base}${href}">${label}</a></li>`;
  const col = (title, items) => `<div><p class="foot-group">${title}</p><ul>${items.map(a).join('')}</ul></div>`;
  const tops = NAV.filter(Array.isArray), menus = NAV.filter(n => !Array.isArray(n));
  return `<footer class="site-footer"><div class="wrap">
  <p class="honest">${HONEST}</p>
  <nav aria-label="All pages" class="foot-cols">
    ${col('LunarHaul', [['', 'Home'], ...tops])}
    ${menus.map(n => col(n.label, n.items)).join('')}
  </nav>
  <p class="foot-small">Moon terrain and Earth picture: NASA (Lunar Orbiter Laser Altimeter; Blue Marble). The vehicles are our own drawings, not any company's design. · <a href="${REPO}">Source code</a> (MIT licence) · ${FOOT.map(([h, l]) => `<a href="${base}${h}">${l}</a>`).join(' · ')}</p>
</div></footer>`;
}

// ---------- markdown pages ----------
export function markdown(name) {
  const p = join(SITE, 'content', `${name}.md`);
  if (!existsSync(p)) return `<p class="stub">Content file content/${esc(name)}.md is missing.</p>`;
  const src = readFileSync(p, 'utf8').replace(/^---[\s\S]*?---\s*/, '');  // drop optional front matter
  return marked.parse(src, { gfm: true });
}

// ---------- headline numbers ----------
// results/table_main.csv is the paper's main table (experiments/make_figures.py): one row per phase x mechanism,
// cells "mean ± 95% CI half-width" over the 30 E1 seeds. The landing page shows three Phase-2 cells.
export function csv(text) {
  const rows = []; let row = [], cell = '', q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) { if (c === '"' && text[i + 1] === '"') { cell += '"'; i++; } else if (c === '"') q = false; else cell += c; }
    else if (c === '"') q = true; else if (c === ',') { row.push(cell); cell = ''; }
    else if (c === '\n' || c === '\r') { if (c === '\r' && text[i + 1] === '\n') i++; row.push(cell); rows.push(row); row = []; cell = ''; }
    else cell += c;
  }
  if (cell || row.length) { row.push(cell); rows.push(row); }
  const [head, ...body] = rows.filter(r => r.length > 1 || r[0]);
  return body.map(r => Object.fromEntries(head.map((h, i) => [h.trim(), (r[i] ?? '').trim()])));
}

const MAIN = 'results/table_main.csv';
export function headlineItems() {
  const rows = csv(readFileSync(join(ROOT, MAIN), 'utf8'));
  const cell = (phase, mech, col) => {
    const r = rows.find(x => x.phase === phase && x.mechanism === mech);
    const m = r && String(r[col] || '').match(/^\s*([-+0-9.eE]+)\s*±\s*([-+0-9.eE]+)\s*$/);
    if (!m) throw new Error(`${MAIN}: no "mean ± ci" cell for ${phase} / ${mech} / ${col}`);
    return { mean: +m[1], ci: +m[2], source: `${MAIN}, ${phase} · ${mech} · ${col}: mean ± 95% CI over 30 seeds (experiment E1)` };
  };
  const MK = 'Marketplace (ours)', IN = 'In-house fleets';
  const d = cell('P2', MK, 'delay_prio1_mean_h'), di = cell('P2', IN, 'delay_prio1_mean_h');
  const s = cell('P2', MK, 'sl24_prio1'), si = cell('P2', IN, 'sl24_prio1');
  const c = cell('P2', MK, 'cost_per_kg_usd'), ci = cell('P2', IN, 'cost_per_kg_usd');
  return { file: MAIN, items: [
    { label: 'Mean delay of urgent cargo, pooled marketplace', value: d.mean, pm: d.ci, unit: 'h', flag: 'Modelled', digits: 1, source: d.source, inhouse: di,
      context: `In-house fleets: ${di.mean.toFixed(1)} ± ${di.ci} h.` },
    { label: 'Urgent cargo delivered within 24 h, marketplace', value: 100 * s.mean, pm: 100 * s.ci, unit: '%', flag: 'Modelled', digits: 1, source: s.source,
      context: `In-house fleets: ${(100 * si.mean).toFixed(1)} ± ${(100 * si.ci).toFixed(1)} %.` },
    { label: 'Surface transport cost per kilogram moved, marketplace', value: c.mean, pm: c.ci, unit: 'USD/kg', flag: 'Modelled', digits: 0, source: c.source,
      context: `In-house fleets: ${ci.mean.toFixed(0)} ± ${ci.ci} USD/kg. Fleet amortisation plus operator time.` },
  ] };
}

// ---------- F-82: fact cards (one number, one line; at most three per page) ----------
// <!--@facts:name-->. Each number goes through num(), so it carries its source for the popover; the ± half-width shows
// at Details depth only.
export function facts(name, as = 'cards') {
  let items;
  if (name === 'dispatch') {
    const h = headlineItems().items, own = h[0].inhouse, shared = h[0], day = h[1];
    items = [
      { n: { value: own.mean, pm: own.ci, unit: 'h', flag: 'Modelled', digits: 1, source: own.source }, label: 'Wait for urgent cargo when each owner uses only its own rovers.', tone: 'bad' },
      { n: { value: shared.value, pm: shared.pm, unit: 'h', flag: 'Modelled', digits: 1, source: shared.source }, label: 'Wait for the same cargo when all owners share their rovers.', tone: 'good' },
      { n: { value: day.value, pm: day.pm, unit: '%', flag: 'Modelled', digits: 0, source: day.source }, label: 'Share of urgent cargo that arrives within a day, with shared rovers.', tone: 'good' },
    ];
  } else if (name === 'home') {
    const shared = headlineItems().items[0], fit = results3().fit;
    const yrs = JSON.parse(readFileSync(join(ROOT, 'data', 'stories', 'resolved', 'pads-distance.json'), 'utf8')).numbers.fit_years;
    if (!fit) throw new Error('facts home: the pad-distance fit (results/table_E20.csv) is missing');
    items = [
      { n: { value: yrs.value, flag: yrs.flag, digits: 0, source: yrs.source }, label: 'Years of base life we played out in the computer.', short: 'years of base life, played out in the computer' },
      { n: { value: shared.value, pm: shared.pm, unit: 'h', flag: 'Modelled', digits: 1, source: shared.source }, label: 'Wait for urgent cargo when all owners share their rovers.', short: 'wait for urgent cargo with shared rovers', tone: 'good' },
      { n: { value: fit.standoff.pct, unit: '%', flag: 'Modelled', digits: 0, source: fit.standoff.source }, label: 'Longer wait for each extra kilometre between the landing pad and the base.', short: 'longer wait for each extra kilometre to the pad', tone: 'caution' },
    ];
  } else if (name === 'traffic' || name === 'traffic-didnt') {
    // F-82d: the encounter runs of the traffic rules (results/E44_bounds.json; Python writes NaN where a mean is empty).
    // LEAD's answer: how many meetings were played out, one thing that went right, the larger thing that went wrong;
    // both things that went wrong go, in plain words, into the dark box (<!--@facts:traffic-didnt-->).
    const SRC = 'results/E44_bounds.json', T = Object.values(JSON.parse(readFileSync(join(ROOT, SRC), 'utf8').replace(/\bNaN\b/g, 'null')).types);
    const sum = f => T.reduce((n, t) => n + f(t), 0), broke = T.filter(t => t.violations > 0), headOn = T.find(t => /^head-on on a single-lane segment/.test(t.title));
    if (T.length !== 12 || broke.length !== 1 || !/nonconforming vehicle/.test(broke[0].title)) throw new Error(`facts traffic: ${SRC} no longer has its rule breaks in the broken-rover encounters alone; rewrite the text`);
    if (!headOn || headOn.violations !== 0) throw new Error(`facts traffic: ${SRC} no longer shows the head-on encounters without a rule break; rewrite the card`);
    const stuck = { value: sum(t => t.outcomes.deadlock), flag: 'Modelled', digits: 0, source: `${SRC}: outcomes.deadlock, summed over the types` };
    const close = { value: sum(t => t.violations), flag: 'Modelled', digits: 0, source: `${SRC}: violations, summed over the types (all in "${broke[0].title}")` };
    if (stuck.value < close.value) throw new Error('facts traffic: the card shows the larger of the two things that went wrong; the order has changed, rewrite the text');
    if (name === 'traffic-didnt') return `<p>In ${num(stuck)} meetings the rovers got stuck, each waiting for another. In ${num(close)} meetings a rover came too close to one that had broken down ahead.</p><p>The rules stop crashes between working rovers. They do not yet stop every jam.</p>`;
    items = [
      { n: { value: sum(t => t.n), flag: 'Modelled', digits: 0, source: `${SRC}: n, summed over the ${T.length} encounter types` }, label: 'Meetings between rovers that we played out in the computer.' },
      { n: { value: headOn.n, flag: 'Modelled', digits: 0, source: `${SRC}: "${headOn.title}": n (violations: ${headOn.violations})` }, label: 'Head-on meetings on a narrow road. No rule was broken in any of them.', tone: 'good' },
      { n: stuck, label: 'Times the rovers got stuck, each waiting for another.', tone: 'bad' },
    ];
  } else if (name === 'communication') {
    // F-82d: what waiting for Earth costs (the Earth-link study's year) and what the rover network gains (the month
    // without Earth); data/stories/resolved/*.json carry each number with its source. LEAD's answer: both sides.
    const story = f => JSON.parse(readFileSync(join(ROOT, 'data', 'stories', 'resolved', `${f}.json`), 'utf8')).numbers, E = story('earth-horizon'), M = story('month-without-earth');
    const n = (N, k, unit, digits) => { if (!N[k]) throw new Error(`facts communication: no number ${k} in the story`); return { value: N[k].value, unit, flag: N[k].flag, digits, source: N[k].source }; };
    if (M.with_hand.value !== 0) throw new Error('facts communication: the month with the network now needs hand coordination through Earth; rewrite the card');
    if (E.done_always.value < 90) throw new Error('facts communication: "nearly all" no longer fits the year with Earth always in view; rewrite the card');
    items = [
      { n: n(E, 'base_link', '%', 0), label: 'Share of the time Earth is in view from the home base.' },
      { n: n(E, 'done_dte', '%', 0), label: 'Urgent cargo delivered in a year when rovers wait for Earth. With Earth always in view it is nearly all.', tone: 'bad' },
      { n: n(M, 'without_hand', 'h', 1), label: 'Hand work through Earth in the darkest month. With rovers that talk to each other it was zero.', tone: 'good' },
    ];
  } else if (name === 'fault-detection' || name === 'fault-detection-didnt') {
    // F-82d: the fault-detection study's test runs (site/public/network/e56.json, staged from results/table_E56.csv by
    // lib/network.mjs: every method set to one false alarm a day for each pair of rovers)
    const D = JSON.parse(readFileSync(join(ROOT, 'site', 'public', 'network', 'e56.json'), 'utf8')), T = D.sets.test, O = D.sets.ood, SRC = 'results/table_E56.csv';
    const drift = Object.entries(T).map(([d, v]) => [d, v.drift.recall]).sort((a, b) => b[1] - a[1])[0];
    const fa = { value: O.net.all.fa_per_pair_day, flag: 'Modelled', digits: 0, source: `${SRC}: out of distribution, network, all faults, false alarms per pair-day (test set: ${T.net.all.fa_per_pair_day})` };
    if (T.net.all.fa_per_pair_day > 1 || O.net.all.fa_per_pair_day < 5) throw new Error('facts fault-detection: the false alarms no longer rise well past the target of one a day; rewrite the card');
    if (Object.keys(T).length !== 5) throw new Error('facts fault-detection: the text says five methods');
    if (Object.values(O).some(v => v.all.fa_per_pair_day < 5)) throw new Error('facts fault-detection: "every method raised far more false alarms" no longer holds; rewrite the dark box');
    const missed = { value: (1 - drift[1]) * 100, unit: '%', flag: 'Modelled', digits: 0, source: `${SRC}: 1 minus the best method's share of slow drifts found (test set, ${drift[0]})` };
    if (name === 'fault-detection-didnt') return `<p>Slow drifts beat every method. Even the best one missed ${num(missed)} of them.</p><p>When conditions changed, every method raised far more false alarms. None is good enough yet to stop a rover on its own.</p>`;
    items = [
      { n: { value: T.net.all.recall * 100, unit: '%', flag: 'Modelled', digits: 0, source: `${SRC}: test set, network, all faults, share found` }, label: 'Share of faulty reports the network caught in our test runs.', tone: 'good' },
      { n: { value: drift[1] * 100, unit: '%', flag: 'Modelled', digits: 0, source: `${SRC}: test set, slow drift, the best of the five methods (${drift[0]}), share found` }, label: 'Share of slow drifts caught by the best of the five methods.', tone: 'caution' },
      { n: fa, label: 'False alarms a day, for each pair of rovers, once conditions changed. The target was one.', tone: 'bad' },
    ];
  } else if (name === 'landing') {
    // F-82e: the landing tables of the small lander (data/policies/outcomes_*.json, written by lunarsim.lander.evaluate):
    // the classic autopilot against the best learned pilot, the one the Landing Simulator offers first
    const read = id => { const f = `data/policies/outcomes_${id}.json`, d = JSON.parse(readFileSync(join(ROOT, f), 'utf8')); return { f, n: d.n, ok: d.episodes.filter(e => e.ok).length }; };
    const classic = read('classical_CLPS'), learned = read('lander_CLPS_bc_v3_s0');
    if (classic.n !== learned.n) throw new Error('facts landing: the two pilots no longer flew the same number of landings; rewrite the text');
    if (learned.ok >= classic.ok) throw new Error('facts landing: the learned pilot now lands at least as often as the classic autopilot; rewrite the page');
    items = [
      { n: { value: classic.n, flag: 'Modelled', digits: 0, source: `${classic.f}: n (the same starts for every pilot)` }, label: 'Landings each pilot flew, all from the same starts.' },
      { n: { value: classic.ok, flag: 'Modelled', digits: 0, source: `${classic.f}: episodes that met every touchdown limit` }, label: 'Safe landings by the classic autopilot.', tone: 'good' },
      { n: { value: learned.ok, flag: 'Modelled', digits: 0, source: `${learned.f}: episodes that met every touchdown limit` }, label: 'Safe landings by the best learned pilot.', tone: 'caution' },
    ];
  } else if (name === 'driving') {
    // F-82e: the driving table (data/driving/driving-v1.json, lunarsim.rover.tables) for the Driving Simulator's first
    // drive: home base to the dark crater, low Sun from grid west, 4 s round trip. Driving time excludes the help from
    // Earth; the rate of that help is the table's hazard model, which is a guess (the card says so).
    const SRC = 'data/driving/driving-v1.json', D = JSON.parse(readFileSync(join(ROOT, SRC), 'utf8')), cell = (lv, rtt) => D.legs['BASE->PSR'].autonomy[lv].rtt_s[rtt].lighting['270'];
    const earth = cell('teleop', '4'), self = cell('autonomous', '4'), at = `leg BASE->PSR, lighting 270, 4 s round trip, ${D.seeds} runs`;
    const ratio = earth.time_h.mean / self.time_h.mean;
    if (ratio < 2.5 || ratio > 3.5) throw new Error(`facts driving: steering from Earth is now ${ratio.toFixed(1)} times slower, not "about three times"; rewrite the sentence`);
    if (self.interventions.lambda <= earth.interventions.lambda) throw new Error('facts driving: the rover that drives itself no longer needs more help; rewrite the page');
    items = [
      { n: { value: earth.time_h.mean, unit: 'h', flag: 'Modelled', digits: 1, source: `${SRC}: teleop, ${at}: time_h mean (without the help from Earth)` }, label: 'Driving time when a person on Earth steers, four seconds behind.', tone: 'bad' },
      { n: { value: self.time_h.mean, unit: 'h', flag: 'Modelled', digits: 1, source: `${SRC}: autonomous, ${at}: time_h mean (without the help from Earth)` }, label: 'Driving time when the rover drives itself.', tone: 'good' },
      { n: { value: self.interventions.lambda, flag: 'Assumed', digits: 1, source: `${SRC}: autonomous, ${at}: interventions lambda (the hazard model is Assumed: there are no lunar data on interventions per km)` }, label: 'Times a person on Earth must step in, on average, when it drives itself. This rate is our own guess.', tone: 'caution' },
    ];
  } else throw new Error(`facts: no set named ${name}`);
  if (items.length > 3) throw new Error(`facts ${name}: at most three numbers on a page`);
  // <!--@counts:name-->: the same numbers as a counts row under the hero text (big plain numbers, short labels)
  if (as === 'counts') return `<ul class="counts">${items.map(it => `<li><span class="big">${num(it.n)}</span><span class="label">${esc(it.short || it.label)}</span></li>`).join('')}</ul>`;
  return `<ul class="facts">${items.map(it => `<li class="fact"${it.tone ? ` data-tone="${it.tone}"` : ''}><span class="big">${num(it.n)}</span><span class="label">${esc(it.label)}</span></li>`).join('')}</ul>`;
}

// ---------- figures (static SVG at build time; site/src/components/figure.js adds the downloads) ----------
const FLAG_TIP = { Modelled: 'Modelled: produced by the LunarHaul simulation' };
export function figure(id) {
  if (id !== 'delay-by-rule') throw new Error(`unknown figure ${id}`);
  const rows = csv(readFileSync(join(ROOT, MAIN), 'utf8')).filter(r => r.phase === 'P2').map(r => {
    const m = String(r.delay_prio1_mean_h).match(/^\s*([-+0-9.eE]+)\s*±\s*([-+0-9.eE]+)/);
    return { phase: 'P2', mechanism: r.mechanism, delay_prio1_mean_h: +m[1], ci95_h: +m[2] };
  });
  const W = 640, rowH = 34, top = 8, left = 196, right = 70, H = top + rows.length * rowH + 34;
  const max = Math.max(...rows.map(r => r.delay_prio1_mean_h + r.ci95_h)), xMax = Math.ceil(max / 5) * 5;
  const x = v => left + (W - left - right) * v / xMax;
  const ticks = Array.from({ length: xMax / 5 + 1 }, (_, i) => i * 5);
  const bars = rows.map((r, i) => {
    const y = top + i * rowH, cy = y + rowH / 2, mk = /Marketplace/.test(r.mechanism);
    return `<g><text class="lab" x="${left - 10}" y="${cy}" text-anchor="end" dominant-baseline="middle">${esc(r.mechanism)}</text>
<rect class="${mk ? 'bar hi' : 'bar'}" x="${left}" y="${y + 7}" width="${(x(r.delay_prio1_mean_h) - left).toFixed(1)}" height="${rowH - 14}"/>
<line class="ci" x1="${x(Math.max(0, r.delay_prio1_mean_h - r.ci95_h)).toFixed(1)}" x2="${x(r.delay_prio1_mean_h + r.ci95_h).toFixed(1)}" y1="${cy}" y2="${cy}"/>
<text class="val" x="${(x(r.delay_prio1_mean_h + r.ci95_h) + 6).toFixed(1)}" y="${cy}" dominant-baseline="middle">${r.delay_prio1_mean_h.toFixed(1)} h</text></g>`;
  }).join('');
  const axis = ticks.map(t => `<line class="grid" x1="${x(t)}" x2="${x(t)}" y1="${top}" y2="${H - 26}"/><text class="tick" x="${x(t)}" y="${H - 12}" text-anchor="middle">${t}</text>`).join('');
  const svg = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="fig-delay-title" aria-describedby="fig-delay-cap"><title id="fig-delay-title">Mean delay of urgent cargo by dispatch rule, Phase 2</title>${axis}${bars}</svg>`;
  const table = `<div class="visually-hidden"><table><caption>Mean delay of urgent cargo by dispatch rule, Phase 2 (hours, ±95% CI)</caption><tr><th>Rule</th><th>Mean (h)</th><th>±95% CI (h)</th></tr>${rows.map(r => `<tr><td>${esc(r.mechanism)}</td><td>${r.delay_prio1_mean_h}</td><td>${r.ci95_h}</td></tr>`).join('')}</table></div>`;   // a table ignores a 1 px width, so the wrapper hides it
  return `<figure class="fig fig-delay" data-figure="delay-by-rule" data-flag="Modelled"><div class="fig-body">${svg}</div>${table}
<figcaption id="fig-delay-cap">Mean delay of urgent (priority-1) cargo from release to delivery, Phase-2 base, hours; whiskers are 95% confidence intervals over 30 seeds. "Unconstrained fleet" is a bound with unlimited vehicles, not a rule. <span class="flag" data-flag="Modelled" title="${esc(FLAG_TIP.Modelled)}. Source: ${MAIN}">Modelled</span> Source: <code>${MAIN}</code>.</figcaption>
<script type="application/json" data-rows>${JSON.stringify(rows)}</script></figure>`;
}

// ---------- Phase-3 results (read at build time; any missing file leaves its values null) ----------
// E20: pooled OLS of ln(urgent mean delay) on standoff, keep-out, stand-down, dispersion and controls over every
// simulated year of E17 + E18 (results/table_E20.csv); % per unit = 100 (e^b - 1), interval = the percentile bootstrap
// over seeds mapped the same way. Lander: the outcome tables of the learned and classical CLPS controllers.
const E20 = 'results/table_E20.csv', OUT = id => `data/policies/outcomes_${id}.json`;
const BEST_LANDER = ['lander_CLPS_bc_v3_s0', 'lander_CLPS_bcml_s0'], CLASSICAL = 'classical_CLPS';
function wilson(p, n, z = 1.96) { const d = 1 + z * z / n, c = p + z * z / (2 * n), h = z * Math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)); return [(c - h) / d, (c + h) / d]; }
let _r3 = null;
export function results3() {
  if (_r3) return _r3;
  const r = { fit: null, lander: null };
  if (existsSync(join(ROOT, E20))) {
    const rows = csv(readFileSync(join(ROOT, E20), 'utf8')).filter(x => x.response === 'log_delay_prio1_mean_h' && x.subset === 'pooled');
    const term = t => { const x = rows.find(y => y.term === t); if (!x) return null; const pct = b => 100 * (Math.exp(+b) - 1);
      return { pct: pct(x.coef), lo: pct(x.ci_lo), hi: pct(x.ci_hi), n: +x.n, seeds: +x.n_seeds, r2: +x.r2, source: `${E20}, pooled fit of ln(urgent mean delay), term ${t}: 100(e^b − 1) with a 95% bootstrap interval over seeds; n = ${(+x.n).toLocaleString('en-GB')} simulated years, ${x.n_seeds} seeds (experiment E20)` }; };
    // since 533589f the utilisation covariate is centred (util_center): main effects are read at the typical fleet load
    const f = { standoff: term('standoff'), keepout: term('keepout'), standdown: term('standdown'), dispersion: term('log_miss'),
      utilCenter: rows.length && rows[0].util_center !== undefined && rows[0].util_center !== '' ? +rows[0].util_center : null };
    if (f.standoff && f.keepout && f.standdown && f.dispersion) r.fit = f;
  }
  const outcome = id => { const p = join(ROOT, OUT(id)); if (!existsSync(p)) return null; const t = JSON.parse(readFileSync(p, 'utf8')), s = t.summary || {};
    const n = s.n ?? t.n, pr = s.pass_rate; if (!n || pr === undefined) return null; const [lo, hi] = wilson(pr, n);
    return { id, pct: 100 * pr, lo: 100 * lo, hi: 100 * hi, n, source: `${OUT(id)}: share of ${n} dispersed CLPS landings (altimeter model on, seeds from ${t.seed0}) inside the SPLICE touchdown box, Wilson 95% interval (experiment E15)` }; };
  const best = BEST_LANDER.map(outcome).find(Boolean), classical = outcome(CLASSICAL);
  if (best && classical) r.lander = { best, classical };
  const e16 = join(ROOT, 'results', 'table_E16.csv');   // teleop calibration: largest |error| of the flat-ground speed made good vs JSC
  if (existsSync(e16)) { const fl = csv(readFileSync(e16, 'utf8')).filter(x => x.check === 'speed_made_good_vs_rtt_flat' && x.rel_err !== ''); if (fl.length) r.teleopErr = 100 * Math.max(...fl.map(x => Math.abs(+x.rel_err))); }
  return (_r3 = r);
}
const ci = t => `${pctS(t.lo)} to ${pctS(t.hi)} %`;   // 95% interval as text, with a real minus sign
const pct1 = v => v.toFixed(1), pctS = v => (v < 0 ? '−' : '') + Math.abs(v).toFixed(1);   // the copy says 'adds', so no plus sign
/* <!--@r:key--> in page copy: the same build-time values as plain text (the headline above carries the flags) */
export function resultText(key) {
  const r = results3(), f = r.fit, l = r.lander;
  const map = {
    standoff_pct: f && `${pctS(f.standoff.pct)} %`, keepout_pct: f && `${pctS(f.keepout.pct)} %`, standdown_pct: f && `${pctS(f.standdown.pct)} %`,
    dispersion_pct: f && `${pctS(f.dispersion.pct)} %`, util_center: f && f.utilCenter !== null && `${(100 * f.utilCenter).toFixed(1)} %`,
    keepout_ci: f && ci(f.keepout), standdown_ci: f && ci(f.standdown), standoff_ci: f && ci(f.standoff), dispersion_ci: f && ci(f.dispersion),
    fit_n: f && f.standoff.n.toLocaleString('en-GB'), lander_best: l && `${pct1(l.best.pct)} %`, lander_classical: l && `${pct1(l.classical.pct)} %`,
    lander_n: l && String(l.best.n), teleop_err: r.teleopErr !== undefined && `${r.teleopErr.toFixed(1)} %`,
  };
  if (!(key in map)) throw new Error(`unknown result key ${key}`);
  return map[key] ? esc(map[key]) : '<span class="stub">(pending)</span>';
}

export function headline() {
  const r = results3(), items = [], files = new Set();
  const v2 = headlineItems();   // version-2 cells: the fallback while a Phase-3 source is missing
  if (r.fit) {
    // copy for the law read at the typical fleet load (E20 after 533589f); the concave-slope figures are the paper's
    // piecewise reading of the same data (writer's notes, LEAD 03:09), not a column of the table
    const s = r.fit.standoff, k = r.fit.keepout, d = r.fit.standdown, m = r.fit.dispersion;
    items.push({ label: 'Added delay of urgent cargo per kilometre of pad standoff', html: num({ value: s.pct, unit: '% per km', flag: 'Modelled', digits: 1, source: s.source }),
      ctx: `95% interval ${ci(s)}, at the typical fleet load, every fleet and dispatch rule. The relation is concave: a log-delay slope of about 0.52 per km below 1 km and 0.10–0.19 per km beyond 2 km.` });
    items.push({ label: 'A plume keep-out radius and a stand-down add no measurable delay at these loads', html: num({ value: k.pct, unit: '% per km', flag: 'Modelled', digits: 1, source: k.source }),
      ctxHtml: `95% interval ${esc(ci(k))}; stand-down ${num({ value: d.pct, unit: '% per hour', flag: 'Modelled', digits: 1, source: d.source })}, interval ${esc(ci(d))}. The fleets, at 2–8 % utilisation, absorb the evacuations; a cost appears only in the lightest-loaded night cells at 2–3 km radii.` });
    items.push({ label: 'Added delay per e-fold of the mean landing miss', html: num({ value: m.pct, unit: '%', flag: 'Modelled', digits: 1, source: m.source }),
      ctx: `95% interval ${ci(m)}. It acts through landings off the pad: a 100 m pad absorbs today's 50 m accuracy, a 25 m pad does not.` });
    files.add(E20);
  } else {
    for (const it of v2.items.slice(0, 2)) items.push({ label: it.label, html: num(it), ctx: it.context });
    files.add(v2.file);
  }
  if (r.lander && !r.fit) {   // with the fitted law the trio is standoff, keep-out, dispersion; the lander result stays in the copy
    const b = r.lander.best, c = r.lander.classical;
    items.push({ label: 'Best learned lander inside the touchdown box', html: num({ value: b.pct, unit: '%', flag: 'Modelled', digits: 1, source: b.source }),
      ctxHtml: `Classical guidance law: ${num({ value: c.pct, unit: '%', flag: 'Modelled', digits: 1, source: c.source })}; ${b.n} dispersed landings each. Imitation of the law, given the altimeter's recent history.` });
    files.add(OUT(r.lander.best.id)); files.add(OUT(CLASSICAL));
  } else {
    if (!r.fit) { const it = v2.items[2]; items.push({ label: it.label, html: num(it), ctx: it.context }); files.add(v2.file); }
  }
  const load = r.fit && r.fit.utilCenter !== null ? ` (${(100 * r.fit.utilCenter).toFixed(1)} % mean utilisation)` : '';
  const intro = r.fit
    ? `From version 3: one fit over every simulated year of the pad-standoff, landing-dispersion and plume keep-out experiments (${r.fit.standoff.n.toLocaleString('en-GB')} years, ${r.fit.standoff.seeds} seeds), read at the typical fleet load${load}. Each number is the change in the mean delay of urgent cargo, with its 95% interval and its source.`
    : `Version 3's experiment tables are not in this build yet; ${r.lander ? 'the lander result is from version 3 and ' : ''}the other numbers are the version-2 Phase-2 base (2029–32 demand, six vehicles owned by four organisations), means over 30 simulated years with 95% confidence half-widths.`;
  return `<p class="prose">${esc(intro)}</p>
<ul class="headline">${items.map(it => `<li><span class="label">${esc(it.label)}</span>
  <span class="big">${it.html}</span><span class="ctx">${it.ctxHtml || esc(it.ctx)}</span></li>`).join('')}</ul>
<p class="small muted">Read at build time from ${[...files].map(f => `<code>${esc(f)}</code>`).join(', ')}. Every number carries its flag; hover a flag for its source (screen readers read it out).</p>`;
}

// ---------- F-39: the home hero's three counters, read at build time ----------
// simulated years behind the distance law (the pads story), the paper's surface cost per landed kg (results/
// table_cost_landed_kg.csv, P2 / 4 vehicles / marketplace) and the Earth's-horizon story's headline number (the first number of
// its summary, so a rewritten story carries the counter with it); every one flagged and sourced
// the words under the Earth counter: the number's own label (B-53), lower-cased to read on from the number
const earthLabel = (key, n) => { const l = n.label || key; return l.charAt(0).toLowerCase() + l.slice(1); };
export function heroCounters() {
  const story = id => JSON.parse(readFileSync(join(ROOT, 'data', 'stories', 'resolved', `${id}.json`), 'utf8'));
  const pads = story('pads-distance').numbers.fit_years, es = story('earth-horizon'), en = es.numbers;
  const hk = (es.summary.match(/\{\{r:(\w+)\}\}/) || [])[1], earth = { ...en[hk] };
  if (earth.label === undefined) earth.label = hk;
  const COST = 'results/table_cost_landed_kg.csv', crow = csv(readFileSync(join(ROOT, COST), 'utf8')).find(r => r.phase === 'P2' && r.fleet === '4 vehicles' && r.mechanism === 'marketplace');
  if (!crow) throw new Error(`${COST}: no P2 / 4 vehicles / marketplace row`);
  // the exact ratio from the table's own columns (cost / delivered non-bulk kg); its cost column holds it rounded to 0.1
  const cost = 1e6 * +crow.cost_musd_mean / +crow.delivered_nonbulk_kg_mean, lo = +crow.ci_lo, hi = +crow.ci_hi, n = +crow.n;
  if (Math.abs(cost - +crow.cost_per_landed_kg_usd) > 0.5) throw new Error(`${COST}: cost ratio ${cost} disagrees with cost_per_landed_kg_usd ${crow.cost_per_landed_kg_usd}`);
  const item = (big, unit, label, flag, source) => `<li class="hero-counter"><span class="hc-big num"${srcAttrs(flag, source)}>${esc(big)}<span class="hc-unit">${esc(unit)}</span></span>` +
    `<span class="hc-label">${esc(label)}</span></li>`;   // F-82: the source opens from the number (popover), no flag chip
  const years = pads.text.replace(/\s*simulated years$/, '');
  return `<ul class="hero-counters" aria-label="Three numbers from the results">` +
    item(years, '', 'simulated years behind the law of pad distance', pads.flag, pads.source) +
    item(`$${Math.round(cost).toLocaleString('en-US')}`, '', `surface cost per landed kg, shared rovers (95 % interval $${Math.round(lo).toLocaleString('en-US')}–$${Math.round(hi).toLocaleString('en-US')}, ${n} seeds)`, 'Modelled', `${COST}, row P2 / 4 vehicles / marketplace, column cost_per_landed_kg_usd (ci_lo, ci_hi); ${n} seeds, exact cost ratio`) +
    item(earth.text.replace(/\s*%$/, ''), /%$/.test(earth.text) ? '%' : '', earthLabel(hk, earth), earth.flag, earth.source) + `</ul>`;
}

// ---------- F-82f: Findings ----------
// The six findings of PLAN-phase7 section 9, one card each, in plain words. Three cards carry a number (the page's three);
// a card whose study has not come out yet says so, and will say what came out, fail or pass. Every number goes
// through num(), so its file and column stay one click away; the guards below stop the build when the data no longer
// fits the sentence.
const story = f => JSON.parse(readFileSync(join(ROOT, 'data', 'stories', 'resolved', `${f}.json`), 'utf8')).numbers;
export function findings(base) {
  const S = story('sharing-rovers'), P = story('pads-distance'), M = story('month-without-earth');
  const cut = S.market_cut, km = P.standoff_pct;
  if (!(cut.value > 30)) throw new Error('findings: sharing no longer cuts the wait by much; rewrite card 1');
  if (!(km.value > 25 && km.value < 45)) throw new Error('findings: the wait per km is no longer "about a third"; rewrite card 2');
  if (M.with_hand.value !== 0) throw new Error('findings: the darkest month now needs help through Earth even with the rover network; rewrite card 5');
  const SRC = 'results/E44_bounds.json', T = Object.values(JSON.parse(readFileSync(join(ROOT, SRC), 'utf8').replace(/\bNaN\b/g, 'null')).types);
  const headOn = T.find(t => /^head-on on a single-lane segment/.test(t.title)), stuck = T.reduce((n, t) => n + t.outcomes.deadlock, 0);
  if (!headOn || headOn.violations !== 0) throw new Error('findings: the head-on meetings no longer pass without a rule break; rewrite card 4');
  if (!(stuck > 0)) throw new Error('findings: the rovers no longer get stuck at all; card 4 says they sometimes do');
  const n = (x, unit, digits) => num({ value: x.value, unit, flag: x.flag, digits, source: x.source });
  const card = ({ eyebrow, title, big, label, text, href, link, open, pic }) => `<li class="finding${open ? ' open' : ''}">${pic ? picture(pic) : ''}<p class="eyebrow">${eyebrow}</p><h3>${title}</h3>${big ? `<p><span class="big">${big}</span> <span class="label">${label}</span></p>` : ''}<p>${text}</p>${href ? `<a class="more" href="${base}${href}">${link}</a>` : ''}</li>`;
  return `<ul class="findings">${[
    card({ pic: 'sharing', eyebrow: '1 · Sharing', title: 'Sharing rovers gets urgent cargo there sooner', big: n(cut, '%', 0), label: 'less waiting', text: "When any free rover can take any owner's job, urgent cargo waits far less.", href: 'dispatch/', link: 'Cargo Dispatch' }),
    card({ pic: 'distance', eyebrow: '2 · Distance', title: 'Each kilometre to the landing pad costs time', big: n(km, '%', 0), label: 'longer wait per kilometre', text: 'Each extra kilometre adds about a third to the wait. But a pad too close sprays the base.', href: 'landing-safety/', link: 'Landing Safety' }),   // F-84 exists now (LEAD, 5 Dec)
    // E60 (LEAD, 5 Dec 10:40): once the landing error is counted, hills hide very little near a pad
    card({ pic: 'hill', eyebrow: '3 · Hills', title: 'Can a hill do the work of a kilometre?', text: `We asked if a hill could do the work of a kilometre. On this ground, mostly not. Near a pad, hills hide very little from the spray. <a href="${base}publications/#p4">Paper 4</a>`, href: 'landing-safety/', link: 'Landing Safety' }),
    card({ pic: 'road', eyebrow: '4 · Road rules', title: 'Simple road rules stop rovers from crashing', big: num({ value: headOn.n, flag: 'Modelled', digits: 0, source: `${SRC}: "${headOn.title}": n (violations: ${headOn.violations})` }), label: 'head-on meetings, no rule broken', text: 'A few rules decide who goes first on a narrow road. Sometimes two rovers still wait for each other.', href: 'traffic/', link: 'Traffic Control' }),
    card({ pic: 'noearth', eyebrow: '5 · Without Earth', title: 'Rovers keep working when Earth is out of sight', text: 'Rovers pass messages hand to hand. Then the base needs no help through Earth, even in the darkest month.', href: 'communication/', link: 'Rover Communication' }),
    card({ pic: 'fleet', eyebrow: '6 · Fleet', title: 'How many cargo rovers the Moon Base needs', text: fleetCard(), href: 'moon-base/', link: 'The Moon Base' }),   // F-96: E64, data/site/moon_base_runs.json
  ].join('')}</ul>`;
}
// the pad-distance figure: the studied distances, the urgent wait against the nearest one (the fit's % per km) and the
// spray on the base per landing (results/E20_fit.json siting), each with its source, for src/findings/main.js
export function findingsFigure() {
  const P = story('pads-distance'), F = JSON.parse(readFileSync(join(ROOT, 'results', 'E20_fit.json'), 'utf8')).siting, I = F.impacts_per_landing_at_standoffs;
  const km = Object.keys(I).map(Number).sort((a, b) => a - b), k = 1 + P.standoff_pct.value / 100;
  if (km[0] !== 0.5 || km[km.length - 1] !== 5) throw new Error('findingsFigure: the studied pad distances are no longer 0.5 to 5 km; rewrite the figure text');
  if (!km.every((d, i) => !i || I[d] < I[km[i - 1]])) throw new Error('findingsFigure: the spray no longer falls with distance; rewrite the figure text');
  const data = { km, wait: km.map(d => k ** (d - km[0])), spray: km.map(d => I[d]),
    sources: { wait: `${P.standoff_pct.source}; the wait at each distance is (1 + ${P.standoff_pct.value.toFixed(1)} %)^(km − 0.5), against the 0.5 km pad`, spray: 'results/E20_fit.json: siting.impacts_per_landing_at_standoffs; ejecta impacts on the base per landing, from the Wittal et al. (2022) anchors' } };
  return `<script type="application/json" id="f-data">${JSON.stringify(data).replace(/</g, '\\u003c')}</script>`;
}

// ---------- F-82f: Our Approach ----------
// <!--@approach:didnt-->: the checks that did not pass, counted from the recorded check files at build time (the same
// files the "All checks" expander loads on demand). A count, never softened; the groups named in plain words.
const CHECK_FILES = { v1: 'data/verification/verification-v1.json', p5: 'results/vv_phase5.json', p6: 'results/vv_phase6.json', p7: 'results/vv_phase7.json' };
export function approachText(key) {
  const J = f => JSON.parse(readFileSync(join(ROOT, f), 'utf8'));
  const v1 = J(CHECK_FILES.v1), p5 = readChecks(J(CHECK_FILES.p5), COMPONENTS), p6 = readChecks(J(CHECK_FILES.p6), COMPONENTS_6), p7 = readChecks(J(CHECK_FILES.p7), COMPONENTS_7);
  if (!p5.ok || !p6.ok || !p7.ok) throw new Error(`approach: a check file no longer reads (${p5.error || p6.error || p7.error})`);
  const old = [...v1.checks, ...v1.phase4], total = old.length + p5.totals.rows + p6.totals.rows + p7.totals.rows;
  const fail = old.filter(c => c.passed === false).length + p5.totals.fail + p6.totals.fail + p7.totals.fail, notRun = p5.totals.notRun + p6.totals.notRun + p7.totals.notRun;
  // the parts in plain words (the expander's tables keep the files' own names)
  const PLAIN = { D: 'job sharing', A: "the rovers' bids", R: 'radio links', S: 'safety rules', T: 'road rules', E: 'batteries', L: 'rovers that learned to bid', V: 'the 3D scenes', X: 'the whole engine', P: 'finding position and time', M: 'maps', C: 'messages between rovers', G: 'simple cases' };
  const groups = [...p5.groups, ...p6.groups].filter(g => g.fail).map(g => PLAIN[g.id] || g.label.toLowerCase()).concat(p7.groups.filter(g => g.fail).map(g => g.label.toLowerCase()));   // Phase 7's letters mean other things: its own labels
  const src = `${CHECK_FILES.v1} (checks, phase4), ${CHECK_FILES.p5}, ${CHECK_FILES.p6} and ${CHECK_FILES.p7}: rows`;
  if (key === 'didnt') {
    if (!fail) return '<p>Every check we ran passed. The list below shows each one.</p>';
    const list = groups.length > 1 ? `${groups.slice(0, -1).join(', ')} and ${groups[groups.length - 1]}` : groups[0];
    return `<p>${num({ value: fail, flag: 'Modelled', digits: 0, source: `${src} whose result is "passed: false" (not counting the ${notRun} not run)` })} of ${num({ value: total, flag: 'Modelled', digits: 0, source: `${src}, all of them` })} checks did not pass. They are in these parts: ${esc(list)}.</p>${phase7Failed(J(CHECK_FILES.p7), p7)}<p>We show them as they came out, in the list below.</p>`;
  }
  throw new Error(`approachText: no key ${key}`);
}
// F-106: the Phase 7 check that does not pass (B-139: J2, the wall cases whose hidden ground ends past 2,000 m), named in
// plain words from the file. Each sentence has a guard: a file that no longer fits it stops the build, to be rewritten.
export function phase7Failed(D, doc) {
  const bad = m => { throw new Error(`approach (F-106): rewrite the Phase 7 sentence: ${m}`); };
  const rows = D.rows.filter(r => r.passed === false), f = 'results/vv_phase7.json';
  if (!rows.length) return '';
  if (rows.length > 1 || doc.totals.fail !== 1) bad(`${rows.length} rows fail now; the text names one`);
  const r = rows[0];
  if (r.id !== 'J2') bad(`the failing row is ${r.id}, not J2 (the landing spray map)`);
  const far = /more than ([\d,]+) m from the launch point/.exec(r.name), cases = (r.basis.match(/\(closed form [\d.]+ m/g) || []).length, cell = /below the (\d+) m cell of the map/.exec(r.basis);
  if (!far || r.unit !== 'm' || !cell) bad('the row no longer says how far out its cases lie, in metres, or that the gap is under one cell');
  if (!(r.simulated > r.tolerance) || +cell[1] <= r.simulated) bad('the gap is no longer above what we allow and under one cell');
  if (cases < 1 || !new RegExp(`^The ${cases} cases`).test(r.name)) bad(`the row's case count (${cases}) and its name disagree`);
  const n = (value, source, unit = '', digits = 0) => num({ value, unit, digits, flag: 'Modelled', source: `${f}: ${source}` });
  return `<p>Of the ${n(doc.totals.rows, 'rows')} newest checks, for the Moon Base, ${n(rows.length, 'rows with "passed: false"')} did not pass. `
    + `It is about the landing spray map, which shows the ground a hill hides from the spray. `
    + `In ${n(cases, `row ${r.id}, the cases in its basis`)} cases the hidden ground reaches past ${n(+far[1].replace(/,/g, '') / 1000, `row ${r.id}, name`, 'km')}. `
    + `There the map’s edge was up to ${n(r.simulated, `row ${r.id}, simulated`, 'm', 1)} off, and we allow ${n(r.tolerance, `row ${r.id}, tolerance`, 'm')}. `
    + `That is less than one ${n(+cell[1], `row ${r.id}, basis`, 'm')} square of the map.</p>`;
}

// ---------- F-83: The Moon Base ----------
// NASA's plan by phase: BACKEND's data/site/moon_base_plan.json (B-129) when it exists, FRONTEND's marked stand-in
// (site/data/mock/moon_base_plan.json, written from research note 01) until then. Each number leaves here with its
// popover text (the NASA document, its page and NASA's own words); the guards stop the build when the file no longer
// fits the page (three phases, yearly landings that add up to each phase's total).
export function moonBasePlan() {
  // BACKEND writes data/site/ (B-129, tools/moonbase/site_data.py); site/data/ is kept for a copy placed by hand
  const real = [join(ROOT, 'data', 'site', 'moon_base_plan.json'), join(SITE, 'data', 'moon_base_plan.json')].find(f => existsSync(f)), mock = join(SITE, 'data', 'mock', 'moon_base_plan.json');
  const file = real || mock, D = JSON.parse(readFileSync(file, 'utf8')), rel = relative(ROOT, file).split(sep).join('/');
  if (D.format !== 'lunarhaul-moon-base-plan' || D.version !== 1) throw new Error(`moonBasePlan: ${rel} is not version 1 of the plan format`);
  if (!Array.isArray(D.phases) || D.phases.length !== 3) throw new Error(`moonBasePlan: ${rel} must have three phases`);
  const cite = (v, what) => {
    const d = D.documents[v.doc]; if (!d) throw new Error(`moonBasePlan: ${what} names an unknown document ${v.doc}`);
    if (!v.page || !v.quote) throw new Error(`moonBasePlan: ${what} needs a page and NASA's words`);
    return `NASA, ${d.title}${d.id ? ` (${d.id})` : ''}, ${d.date}, ${v.page}: "${v.quote}". ${d.url}${D.mock ? ` [read from ${rel}, a stand-in until the plan file is ready]` : ` [${rel}]`}`;
  };
  const phases = D.phases.map(p => {
    const sum = Object.values(p.landings_by_year.values).reduce((a, b) => a + b, 0);
    if (sum !== p.landings.value) throw new Error(`moonBasePlan: phase ${p.phase}: the yearly landings add to ${sum}, not ${p.landings.value}`);
    const out = { phase: p.phase, years: p.years, sites: p.sites, crew: p.crew.text, vehicles: p.vehicles.text, byYear: p.landings_by_year.values, src: {} };
    for (const k of ['landings', 'cargo_kg', 'relay_coverage_pct']) { out[k] = { value: p[k].value, approx: !!p[k].approx, op: p[k].op || '' }; out.src[k] = cite(p[k], `phase ${p.phase} ${k}`); }
    for (const k of ['sites', 'crew', 'vehicles', 'landings_by_year']) out.src[k] = cite(p[k], `phase ${p.phase} ${k}`);
    return out;
  });
  return { mock: !!D.mock, asOf: D.as_of, phases, datesDiffer: D.dates_differ.text, datesSrc: D.dates_differ.sources.map(s => `${D.documents[s].title}, ${D.documents[s].date}: ${D.documents[s].url}`).join('; ') };
}
export const moonBaseData = () => `<script type="application/json" id="mb-data">${JSON.stringify(moonBasePlan()).replace(/</g, '\\u003c')}</script>`;

// ---------- F-96: what the Moon Base runs found (E63, E64; BACKEND's data/site/moon_base_runs.json, B-129) ----------
// Every number is read from the site file and leaves with its key as its source; small counts are written as words
// ("two") and still open their source. The guards stop the build when the file no longer fits the sentences: sharing
// ahead of owners alone in every phase, the marketplace never ahead of random allocation (LEAD: a result against our
// own idea, shown plainly), Phase 1 needing one rover of any size, NASA's Phase 3 fleet about twice what is needed.
const MBR_REL = 'data/site/moon_base_runs.json', MBR = join(ROOT, ...MBR_REL.split('/'));
const COUNT = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight'];
export function moonBaseRuns(given = null) {   // given: the file's object, for the tests of the guards
  if (!given && !existsSync(MBR)) throw new Error(`moonBaseRuns: ${MBR_REL} is missing (BACKEND: tools/moonbase/site_data.py write)`);
  const D = given || JSON.parse(readFileSync(MBR, 'utf8'));
  if (D.format !== 'lunarhaul-moon-base-runs' || D.version !== 1) throw new Error(`moonBaseRuns: ${MBR_REL} is not version 1 of the runs format`);
  const packs = D.packs;
  if (packs.map(p => `${p.id}:${p.phase}`).join() !== 'MB-1:1,MB-2:2,MB-3:3') throw new Error(`moonBaseRuns: ${MBR_REL} must hold MB-1 to MB-3, one per phase`);
  const find = (list, what, f) => { const x = list.find(f); if (!x) throw new Error(`moonBaseRuns: ${MBR_REL} has no ${what}`); return x; };
  const pair = (pack, b) => find(D.dispatch.pairs, `pair ${pack} marketplace - ${b}`, x => x.pack === pack && x.a === 'marketplace' && x.b === b);
  const cell = (pack, rule) => find(D.dispatch.cells, `cell ${pack} ${rule}`, x => x.pack === pack && x.rule === rule);
  const rows = D.fleet.how_many_haulers.rows, haul = (pack, kg) => find(rows, `haulers row ${pack} ${kg} kg`, r => r.pack === pack && r.payload_kg === kg);
  if (!packs.every(p => pair(p.id, 'inhouse').reading === 'lower')) throw new Error('moonBaseRuns: sharing is no longer ahead of owners alone in every phase; rewrite "in all three phases"');
  // Phase 10 (E78): the stored runs are on the corrected engine, so they must read as E73's corrected arm, which the
  // bullet (fix('mb-bullet')) and the dated note quote
  const C8 = corrected(), W = { 'marketplace faster': 'lower', 'random faster': 'higher', 'no difference shown': 'no difference shown' };
  if (C8 && packs.some(p => pair(p.id, 'random').reading !== W[C8.P(p.id).marketplace_minus_random.reading])) throw new Error('moonBaseRuns: the stored runs no longer read as the corrected E73 arm against random allocation; rewrite the finding against it');
  const L = D.limits.join(' '), idle = /idle (\d+) % of the year/.exec(L), urgent = /(\d+) to (\d+) urgent items/.exec(L);
  // F-109: the limits say what is left out (radio, road rules, landing closures, shadow by place) and that the night is in
  if (!idle || !urgent || !/The radio layer, the road rules, closures for landings and shadow by place are off in all six rules/.test(L) || !/The night is on, as one night for the whole base/.test(L) || !/only the marketplace/.test(L))
    throw new Error(`moonBaseRuns: ${MBR_REL} limits no longer say what the page says (idle share, urgent items a year, what is left out, the night is on, only the marketplace checks it)`);
  if (!/^What more haulers buy is delay, not backlog/.test(D.fleet.notes[0] || '')) throw new Error('moonBaseRuns: the note "more haulers buy delay, not backlog" is gone; rewrite "more rovers shorten the wait"');
  if (!rows.filter(r => r.pack === 'MB-1').every(r => r.haulers === 1)) throw new Error('moonBaseRuns: Phase 1 no longer needs one rover of any size; rewrite the card');
  const need = haul('MB-3', 2000), big = haul('MB-3', 4000), nasa = packs[2].vehicles;
  if (!need.haulers || !big.haulers || Math.abs(nasa / need.haulers - 2) > 0.25) throw new Error('moonBaseRuns: NASA\'s Phase 3 fleet is no longer about twice what the cargo needs; rewrite');
  for (const r of rows) if ((r.haulers === null) !== (typeof r.set_aside_share === 'number')) throw new Error(`moonBaseRuns: ${r.pack} ${r.payload_kg} kg: a "never" needs its set-aside share, and only a "never"`);
  // E78 (16 Dec 2026): on the corrected engine only Phase 1 is slower than the random pick, and no part switched off
  // alone (E63b, marketplace_parts) closes that gap; the Go deeper sentence says so
  const P1 = (D.descriptions_not_tests?.marketplace_parts?.rows || []).filter(r => r.pack === 'MB-1');
  if (pair('MB-1', 'random').reading !== 'higher' || !P1.length || !P1.every(r => r.minus_random_h?.reading === 'higher'))
    throw new Error('moonBaseRuns: in Phase 1 the random pick is no longer faster with every part of our rule switched off in turn; rewrite "None of them explains that gap"');
  return { D, packs, pair, cell, rows, haul, idle: +idle[1], urgent: [+urgent[1], +urgent[2]], need, big, nasa, safe: safeReturn(D), ladder: loadLadder(D) };
}
// F-114: E70, the base given more and more cargo (block load_ladder, B-143). Each sentence has a guard: random a little
// faster at NASA's cargo, no difference shown up to the rung below the crossover, the marketplace ahead there by under two
// hours with the rovers busy about a third of the year, both rules unable to keep up on the rung above, owners' own rovers
// unable to keep up at every rung; and the extra cargo is said to be our test, not NASA's plan
function loadLadder(D) {
  const bad = m => { throw new Error(`moonBaseRuns (F-114): rewrite the busier-base finding: ${m}`); }, B = D.load_ladder;
  if (!B) bad(`${MBR_REL} has no block load_ladder`);
  if (!/not\s+NASA's plan|no number above m = 1 is NASA's plan/.test(B.not_nasas_plan || '')) bad('the block no longer says the extra cargo is not NASA\'s plan');
  const rows = B.rows || [], X = B.crossover || {}, at = m => rows.find(r => r.m === m) || bad(`no rung m = ${m}`);
  const one = at(1), top = Math.max(...rows.map(r => r.m)), cross = X.m && at(X.m), below = X.located_between?.[0];
  // engine revision 8 (E78): no difference at NASA's cargo; below the crossover the random pick is a little faster on
  // some rungs (about half an hour) and no difference shows on the others
  if (!(one.read && one.marketplace_minus_random_h?.reading === 'no difference shown')) bad('a difference now shows at NASA\'s cargo');
  if (!cross || X.m < 16 || X.located_between?.[1] !== X.m || below !== Math.max(...rows.filter(r => r.m < X.m).map(r => r.m))) bad('there is no crossover on a far busier base');
  const under = rows.filter(r => r.m > 1 && r.m < X.m), ahead = under.filter(r => r.marketplace_minus_random_h.reading === 'higher').map(r => r.m);
  if (!under.every(r => r.read && ['no difference shown', 'higher'].includes(r.marketplace_minus_random_h.reading))) bad(`our rule is now ahead below ${X.m} times`);
  const lead = ahead.map(m => at(m).marketplace_minus_random_h.diff);
  if (!ahead.length || !(Math.min(...lead) > 0.3 && Math.max(...lead) < 0.7)) bad('the random pick is no longer ahead by about half an hour on some rungs below the crossover');
  const d = cross.marketplace_minus_random_h, busy = X.busy_pct?.marketplace?.mean;
  if (!(cross.read && d.reading === 'lower' && d.hi < 0 && -d.diff < 2)) bad('the marketplace is no longer ahead there by under two hours');
  if (!(busy >= 28 && busy <= 38)) bad(`the rovers are busy ${busy} % there, not about a third of the year`);
  const up = X.first_rung_that_cannot_keep_up || {};
  if (!(X.is_the_highest_rung_read === true && up.marketplace === top && up.random === top && top === 2 * X.m && at(top).read === false)) bad('the rung above is no longer the one where neither rule keeps up');
  if (!rows.every(r => r.inhouse?.cannot_keep_up === true)) bad('owners\' own rovers now keep up at some load');
  return { B, top, below, cross: X.m, busy, saved: -d.diff, ahead };
}
// F-108: E65, the rule that refuses any job that might end after dark (block safe_return, B-141). Each sentence of the
// finding has a guard: the verdict, "for one night" and nothing lost, every stranding left after a repair, the
// marketplace's own night check preventing most of it with no difference in the wait, a repair allowance preventing
// the rest at a much longer wait
function safeReturn(D) {
  const bad = m => { throw new Error(`moonBaseRuns (F-108): rewrite the night rule finding: ${m}`); }, S = D.safe_return;
  if (!S) bad(`${MBR_REL} has no block safe_return`);
  const ids = D.packs.map(p => p.id), by = (list, what) => ids.map(id => list.find(r => r.pack === id) || bad(`${what} has no row ${id}`));
  const sum = (list, f) => list.reduce((n, r) => n + f(r), 0);
  if (S.h22?.verdict !== 'not supported') bad(`the verdict is "${S.h22?.verdict}", not "not supported"`);
  if (!/holds the vehicle for the\s+whole night/.test(S.stranding) || !/No vehicle and no cargo is lost/.test(S.stranding)) bad('a stranding is no longer one night with nothing lost');
  const more = by(S.strandings.seeds_31_to_1030.rows, 'strandings.seeds_31_to_1030');
  const years = sum(more, r => r.seeds), left = sum(more, r => r.with_the_rule.strandings);
  if (S.strandings.every_stranding_left_had_a_repair !== true || left < 1 || sum(more, r => r.with_the_rule.with_a_repair) !== left
    || by(S.strandings.seeds_1_to_30, 'strandings.seeds_1_to_30').some(r => r.with_the_rule.without_a_repair !== 0)) bad('not every rover still caught by night had a repair');
  const chk = by(S.marketplace_night_check.rows, 'marketplace_night_check'), off = sum(chk, r => r.without_the_check.strandings), on = sum(chk, r => r.with_the_check.strandings);
  if (!(on > 0 && on * 2 < off)) bad(`the night check no longer prevents most of it (${off} without, ${on} with)`);
  if (!chk.every(r => r.without_minus_with_h.reading === 'no difference shown')) bad('the night check now shows a difference in the wait');
  const chkYears = sum(chk, r => r.without_minus_with_h.seeds);
  const rep = by(S.repair_allowance.rows, 'repair_allowance');
  if (!rep.every(r => r.with_the_allowance.strandings === 0)) bad('a repair allowance no longer prevents the rest');
  const cost = rep.map(r => r.cost_pct.mean), lo = Math.round(Math.min(...cost)), hi = Math.round(Math.max(...cost));
  if (!(lo >= 10 && rep.every(r => r.cost_pct.lo > 0))) bad(`with the allowance urgent cargo is no longer much slower (${lo} to ${hi} %)`);
  return { S, years, left, off, on, chkYears, lo, hi };
}
const E64 = 'from results/E64_fleet_sizing.json', E63 = 'from results/E63_moon_base.json';
const count = (n, source, flag = 'Modelled') => { if (!(n in COUNT)) throw new Error(`count: no word for ${n}`); return `<span class="num"${srcAttrs(flag, source)}>${COUNT[n]}</span>`; };
const haulSrc = r => `${MBR_REL}: fleet.how_many_haulers.rows, ${r.pack}, payload_kg ${r.payload_kg}: haulers, the smallest fleet whose waiting cargo does not grow and that lifts every item (${E64})`;
const kgNum = kg => num({ value: kg, unit: 'kg', flag: 'Assumed', digits: 0, source: `${MBR_REL}: fleet.payloads_kg, the rover sizes the runs tried (${E64})` });
const nasaNum = R => count(R.nasa, `${MBR_REL}: packs, MB-3: vehicles, from NASA's Phase 3 plan: ${moonBasePlan().phases[2].src.vehicles}`, 'Spec');
// the Findings card "How many cargo rovers the Moon Base needs"
export function fleetCard() {
  const R = moonBaseRuns(), [p1, , p3] = R.packs, one = R.rows.find(r => r.pack === 'MB-1');
  return `In ${p1.year} ${count(1, haulSrc(one))} rover of any size is enough. By ${p3.year} it takes ${count(R.need.haulers, haulSrc(R.need))} of ${kgNum(R.need.payload_kg)}. NASA plans ${nasaNum(R)}. ` +
    'Our runs leave out radio, road rules, landing closures and local shadows.';   // F-82: Findings keeps its 350 words; the rest is on The Moon Base
}
// <!--@mbruns:key-->: dispatch (one honest line under Dispatch's comparison),
// moonbase (The Moon Base: the section of what the runs found, with the table of rovers needed)
export function mbRuns(key, base = '/') {
  const R = moonBaseRuns();
  if (key === 'dispatch') return `<p class="d-honest">On NASA's own plan for the Moon Base, the rule matters little. ${fix('dispatch')} Sharing the rovers is what matters. <a href="${base}moon-base/">The Moon Base</a></p>`;
  if (key !== 'moonbase') throw new Error(`mbRuns: no key ${key}`);
  const { D, packs } = R, pct = s => `${Math.round(100 * s)} %`;
  const idle = num({ value: R.idle, unit: '%', flag: 'Modelled', digits: 0, source: `${MBR_REL}: limits, the share of the year the vehicles stand idle, at least (${E63})` });
  const urgent = R.urgent.map(v => num({ value: v, flag: 'Modelled', digits: 0, source: `${MBR_REL}: limits, urgent items a year on average, by pack and rule (${E63})` }));
  const head = `<tr><th scope="col">Each rover lifts</th>${packs.map(p => `<th scope="col">Phase ${p.phase}<span class="mb-yr">${p.year}</span></th>`).join('')}</tr>`;
  const body = D.fleet.payloads_kg.map(kg => `<tr><th scope="row">${kgNum(kg)}</th>${packs.map(p => {
    const r = R.haul(p.id, kg);
    return r.haulers === null ? `<td class="mb-never">never<span class="details-only"> (${pct(r.set_aside_share)} too heavy)</span></td>`
      : `<td>${num({ value: r.haulers, flag: 'Modelled', digits: 0, source: haulSrc(r) })}</td>`;
  }).join('')}</tr>`).join('');
  const RULES = [['inhouse', "Each owner's own rovers"], ['random', 'A random free rover'], ['marketplace', 'Our bidding rule']];
  const wait = RULES.map(([id, label]) => `<tr><th scope="row">${label}<span class="details-only"> (${esc((D.rules.find(r => r.id === id) || {}).label || id)})</span></th>${packs.map(p => {
    const c = R.cell(p.id, id).urgent_delay_h;
    return `<td>${num({ value: c.mean, unit: 'h', flag: 'Modelled', digits: 1, source: `${MBR_REL}: dispatch.cells, ${p.id}, ${id}: urgent_delay_h.mean (95 % interval ${c.lo} to ${c.hi} h; ${E63}, ${R.pair(p.id, id === 'marketplace' ? 'random' : id).seeds} seeds)` })}<span class="details-only mb-ci"> ${fmt(c.lo, 1)}–${fmt(c.hi, 1)}</span></td>`;
  }).join('')}</tr>`).join('');
  const parts = D.descriptions_not_tests.marketplace_parts;
  const detail = [D.dispatch.finding_against_our_marketplace, D.dispatch.h20.plain, D.fleet.h21.plain, D.fleet.notes[0], D.fleet.notes[2], parts.what];
  // F-108: the night rule (E65), every number from safe_return
  const { S, ...N } = R.safe, SR = `${MBR_REL}: safe_return`, E65 = 'from results/E65_safe_return.json';
  const sN = (value, key, unit) => num({ value, unit, flag: 'Modelled', digits: 0, source: `${SR}.${key} (${E65})` });
  const night = [
    'We tried a rule that turns down any job that might end after dark. We hoped it would stop rovers being caught out by night, at little cost. It did not pass our own test.',
    `In ${sN(N.years, 'strandings.seeds_31_to_1030.rows: seeds, summed over the three phases')} years played out in the computer, rovers were still caught out ${sN(N.left, 'strandings.seeds_31_to_1030.rows: with_the_rule.strandings, summed')} times, each for one night. Each time the rover had broken down and needed a repair.`,
    `Our bidding rule already had a simple night check. Without it, rovers were caught out ${sN(N.off, 'marketplace_night_check.rows: without_the_check.strandings, summed')} times in ${sN(N.chkYears, 'marketplace_night_check.rows: without_minus_with_h.seeds, summed')} years; with it, ${sN(N.on, 'marketplace_night_check.rows: with_the_check.strandings, summed')}. Urgent cargo waited no longer with it.`,
    `Allowing time for a repair in every job prevents the rest. But urgent cargo then waits ${sN(N.lo, 'repair_allowance.rows: cost_pct.mean, the lowest of the three phases')} to ${sN(N.hi, 'repair_allowance.rows: cost_pct.mean, the highest', '%')} longer.`,
  ];
  const nightDetail = [S.h22.plain, S.strandings.plain, S.marketplace_night_check.plain, S.repair_allowance.plain];
  // F-114: the busier base (E70), every number from load_ladder
  const LL = R.ladder, LR = `${MBR_REL}: load_ladder`, E70 = 'from results/E70_load_ladder.json';
  const lN = (value, key, unit, digits = 0) => num({ value, unit, flag: 'Modelled', digits, source: `${LR}.${key} (${E70})` });
  const busier = [
    `We gave the base more and more cargo, up to ${lN(LL.top, 'rows: m, the highest rung')} times what NASA plans. The extra cargo is our test, not NASA's plan.`,
    'We wanted to see when our bidding rule gets urgent cargo there sooner than a random free rover.',
    `At NASA's own cargo, we could show no difference. Up to ${lN(LL.below, 'crossover.located_between, the rung below')} times the cargo, the random pick was a little faster at ${((xs) => xs.length > 1 ? `${xs.slice(0, -1).join(', ')} and ${xs[xs.length - 1]}` : xs[0])(LL.ahead.map(m => lN(m, `rows, m = ${m}: marketplace_minus_random_h.reading, random faster`)))} times.`,
    'There it led by about half an hour. At the other rungs we could show no difference.',
    `Ours pulled ahead at ${lN(LL.cross, 'crossover.m')} times, when the rovers were busy about a third of the year (${lN(LL.busy, 'crossover.busy_pct.marketplace.mean', '%')}). Even then, urgent cargo waited only ${lN(LL.saved, `rows, m = ${LL.cross}: marketplace_minus_random_h.diff, as hours saved`, 'h', 1)} less.`,
    `At ${lN(LL.top, 'crossover.first_rung_that_cannot_keep_up')} times, the rovers could not keep up under either rule.`,
    "So at NASA's real cargo, sharing the rovers matters and our bidding rule does not. It starts to matter only on a much busier base.",
  ];
  // the phase tiles: for each phase the fewest rovers of each size that is the smallest to need that many (2035: two of
  // 2,000 kg or one of 4,000 kg); a phase that one rover of any size serves says so
  const tile = p => {
    const ok = R.rows.filter(r => r.pack === p.id && r.haulers !== null);
    if (ok.length === D.fleet.payloads_kg.length && ok.every(r => r.haulers === 1)) return `${count(1, haulSrc(ok[0]))} of any size`;
    const best = [], seen = new Set();
    for (const r of [...ok].sort((x, y) => x.payload_kg - y.payload_kg)) if (!seen.has(r.haulers) && !best.some(b => b.haulers < r.haulers)) { seen.add(r.haulers); best.push(r); }
    return best.map(r => `${count(r.haulers, haulSrc(r))} of ${kgNum(r.payload_kg)}`).join(' or ');
  };
  return `<section class="sec mb-runs" aria-labelledby="h-runs">
    <h2 id="h-runs">What our runs found</h2>
    <ul class="mb-found">
      <li><b>Sharing helps.</b> Shared rovers got urgent cargo there sooner in every phase.</li>
      <li>${fix('mb-bullet')}</li>
      <li><b>Our rule for the dark did not pass.</b> After a breakdown, rovers were still caught out for one night.</li>
    </ul>
    <h3 id="h-need">Rovers needed, with nothing left behind</h3>
    <ul class="mb-tiles">${packs.map(p => `<li><b>${p.year}</b> <span>${tile(p)}</span></li>`).join('')}</ul>
    <details class="deeper">
      <summary>Go deeper: every rover size, the waits, the limits <span class="hint">two tables</span></summary>
      <div class="deeper-body">
        <div class="mb-need-wrap"><table class="mb-need" aria-describedby="h-need-say"><caption>Rovers needed in each phase, by what one rover lifts</caption><thead>${head}</thead><tbody>${body}</tbody></table></div>
        <p class="small mb-need-say" id="h-need-say">A fleet counts only if it moves every item. Never: some loads are too heavy even for two of these rovers together.</p>
        <p>NASA plans ${nasaNum(R)} rovers in Phase 3, about twice what this cargo needs. More rovers shorten the wait; they do not move more cargo.</p>
        <div class="mb-need-wrap"><table class="mb-wait"><caption>Hours urgent cargo waits, on average</caption><thead><tr><th scope="col">Who moves it</th>${packs.map(p => `<th scope="col">Phase ${p.phase}</th>`).join('')}</tr></thead><tbody>${wait}</tbody></table></div>
        <p>The rovers sit idle over ${idle} of the year. So there is almost never a queue for a clever rule to sort. In Phase 1 the random pick is still a little faster. We switched off one part of our bidding rule at a time. None of them explains that gap. We do not know why yet.</p>
        <h3 id="h-night">The rule for the dark</h3>
        ${night.map(s => `<p>${s}</p>`).join('\n        ')}
        <div class="details-only">${nightDetail.map(s => `<p>${esc(s)}</p>`).join('')}</div>
        <h3 id="h-busy">A much busier base</h3>
        ${busier.map(s => `<p>${s}</p>`).join('\n        ')}
        <div class="details-only">${[LL.B.plain, LL.B.crossover.sentence].map(s => `<p>${esc(s)}</p>`).join('')}</div>
        ${fix('mb-note', base)}
        <p>These runs leave out radio, road rules, landing closures and shadow that differs from place to place. They do have night, one for the whole base. A year has only ${urgent[0]} to ${urgent[1]} urgent loads, so the numbers are rough. The cargo is the most we read in NASA's plan.</p>
        <div class="details-only">${detail.map(s => `<p>${esc(s)}</p>`).join('')}<ul>${D.limits.map(s => `<li>${esc(s)}</li>`).join('')}</ul><p>Source: ${MBR_REL} (${Object.values(D.sources).map(s => s.file).join(', ')}).</p></div>
        <p><a href="${base}dispatch/">Cargo Dispatch</a> · <a href="${base}findings/">See all findings</a></p>
      </div>
    </details>
  </section>`;
}

// ---------- F-84: Landing Safety ----------
// Where a landing's throw of sand and stones can fly straight to, for each pad a visitor can pick: BACKEND's
// data/site/landing_safety.json (E60, tools/atc/e60_site_data.py; keys in the README beside it). A build fails without
// it; only the dev server falls back to FRONTEND's old marked sketch (site/data/mock/landing_safety.json), which the page
// labels as such. The page gets a compact copy: pads inside the window, each grid packed as bits (base64), per band
// (launch angles) and asset height, with what the page draws and says for each.
const LS_REAL = join(ROOT, 'data', 'site', 'landing_safety.json'), LS_MOCK = join(SITE, 'data', 'mock', 'landing_safety.json');
const packGrid = rows => { const t = rows.join(''), b = Buffer.alloc(Math.ceil(t.length / 8)); for (let i = 0; i < t.length; i++) if (t[i] === '1') b[i >> 3] |= 128 >> (i & 7); return b.toString('base64'); };
export function landingSafety({ allowMock = !process.argv.includes('build') } = {}) {
  const real = existsSync(LS_REAL);
  if (!real && !allowMock) throw new Error('landingSafety: data/site/landing_safety.json is missing (E60, tools/atc/e60_site_data.py); the sketch is for the dev server only');
  const file = real ? LS_REAL : LS_MOCK, D = JSON.parse(readFileSync(file, 'utf8')), rel = relative(ROOT, file).split(sep).join('/');
  if (D.format !== 'lunarhaul-landing-safety' || D.version !== 1) throw new Error(`landingSafety: ${rel} is not version 1 of the format`);
  if (!!D.mock === real) throw new Error(`landingSafety: ${rel} says mock: ${!!D.mock}`);
  const n = D.window.n, check = (g, what) => { if (g.length !== n || g.some(r => r.length !== n || /[^01]/.test(r))) throw new Error(`landingSafety: ${rel} ${what}: the grid must be ${n} rows of ${n} 0s and 1s`); return packGrid(g); };
  const bands = D.bands || ['0-3'], heights = (D.grid_heights_m || [2]).map(String), def = D.grid_default ? { band: D.grid_default.band, h: String(D.grid_default.height_m) } : { band: '0-3', h: '2' };
  const pads = D.pads.filter(p => p.in_window !== false).map(p => {
    const gbh = p.grid_by_band_height || { [def.band]: { [def.h]: p.grid } }, by = (k, one) => p[k] || { [def.band]: one };
    const grids = {}; for (const b of bands) { grids[b] = {}; for (const h of heights) grids[b][h] = check(gbh[b][h] ?? gbh[b][Number(h).toFixed(1)], `pad ${p.id} ${b} ${h} m`); }
    const watch = {}, watchN = {};
    for (const b of bands) { const w = p.watch_points_by_band?.[b]; watch[b] = w ? w.to_lander_body_4m.map(q => q.slice(0, 2)) : p.watch_xy_m ? [p.watch_xy_m] : []; watchN[b] = w ? p.watch_point_counts_by_band[b].to_lander_body_4m : watch[b].length; }
    return { id: p.id, xy_m: p.xy_m, pad_to_base_m: p.pad_to_base_m, grids, share: p.share_no_direct_path_within_1000m || null,
      assets: by('assets_in_throw_by_band', p.assets_in_throw), roads: by('roads_closed_km_by_band', p.roads_closed_km),
      // rovers come per band only where a road sample is out of the throw (none at 0-12); shelters: such samples, per band
      rovers: Object.fromEntries(bands.map(b => [b, by('rovers_by_band', p.rovers)[b] || []])),
      shelters: Object.fromEntries(bands.map(b => [b, p.shelter_point_counts_by_band?.[b]?.shelter_points ?? null])), watch, watchN };
  });
  if (!pads.some(p => p.id === 'PAD_A')) throw new Error(`landingSafety: ${rel} has no PAD_A (the page opens on it)`);
  if (!bands.includes(def.band) || !heights.includes(def.h)) throw new Error(`landingSafety: ${rel}: the default view ${def.band} / ${def.h} m is not in the file`);
  const sites = Object.fromEntries(Object.entries(D.sites).filter(([k]) => !/^PAD_/.test(k)));
  const src = real ? `${rel} (from ${D.source.results}, model ${D.source.model}; ${D.source.registered_conditions})` : `${rel}: a stand-in sketch, not the ejecta map (${D.mock_note})`;
  const offMap = D.pads.filter(p => p.in_window === false).map(p => p.xy_m);   // shown at the map's edge, not offered
  return { mock: !real, file: rel, src, offMap, window: D.window, bands, heights, def, sites, asset_heights_m: D.asset_heights_m, roads: D.roads, pads,
    notModelled: D.words?.not_modelled || [] };
}
export const landingData = () => `<script type="application/json" id="ls-data">${JSON.stringify(landingSafety()).replace(/</g, '\u003c')}</script>`;
// the file's own list of what the map leaves out, at Details depth wherever the map's result is shown (README: words.not_modelled)
export const landingNotModelled = () => { const L = landingSafety().notModelled; return L.length ? `<ul class="details-only ls-notmod">${L.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : ''; };

// ---------- F-99: what the pad-siting and closure runs found (E61, E62; BACKEND's data/site/landing_safety_runs.json) ----------
// In the manner of F-96: every number is read from the site file and leaves with its key as its source; the guards stop
// the build when a sentence on the page stops being true of the file. "No direct path" is never "safe" on this page.
const dig = v => (Number.isInteger(v) ? 0 : Number.isInteger(2 * v) ? 1 : 2);
const LSR_REL = 'data/site/landing_safety_runs.json', LSR = join(ROOT, ...LSR_REL.split('/'));
const PACKS3 = ['MB-1', 'MB-2', 'MB-3'];
export function landingRuns(given = null) {   // given: the file's object, for the tests of the guards
  if (!given && !existsSync(LSR)) throw new Error(`landingRuns: ${LSR_REL} is missing (BACKEND: tools/moonbase/site_data.py write --only safety)`);
  const D = given || JSON.parse(readFileSync(LSR, 'utf8')), S = D.siting, C = D.closures, bad = m => { throw new Error(`landingRuns: ${m}`); };
  if (D.format !== 'lunarhaul-landing-safety-runs' || D.version !== 1) bad(`${LSR_REL} is not version 1 of the runs format`);
  const find = (list, what, f) => list.find(f) || bad(`${LSR_REL} has no ${what}`);
  // 1. a hill rarely hides the base: exactly one candidate within 1,000 m by road, in the flattest band only
  const nd = S.no_direct_path_at_any_site.by_band, low = nd['0-3'], design = nd['0-6'];
  if (!low || !design) bad('no_direct_path_at_any_site lacks the 0-3 or 0-6 band');
  if (low.within_1000m_by_route.length !== 1) bad(`${low.within_1000m_by_route.length} pads within 1,000 m by road hide the whole base in the 0-3 band, not one: rewrite "Only one pad"`);
  if (Object.entries(nd).some(([b, v]) => b !== '0-3' && v.within_1000m_by_route.length)) bad('a pad within 1,000 m by road now hides the whole base in a higher band: rewrite "only from the flattest spray"');
  if (S.h17.verdict !== 'partly') bad(`H17 reads ${S.h17.verdict}: rewrite "one held only for the flattest spray"`);
  // the watch points (E60, data/site/landing_safety.json): no place near a pad sees the landing with no direct path at 0-6
  const WP = (given ? given._watch : null) || JSON.parse(readFileSync(LS_REAL, 'utf8')).words.watch_points;
  if (WP.registered_band !== '0-6' || WP.count_0_6 !== 0) bad(`${WP.count_0_6} watch points near a pad in the 0-6 band: rewrite "Nor a rover watching" and "two did not hold"`);
  const nearest = design.nearest[0] || bad('no pad hides the whole base in the 0-6 band: rewrite "the nearest is ... away"');
  // 2. a wall: the lowest wall at each baseline pad, 0-6 band, landing circle 50 m and 0 m; NASA's tallest berm
  const scan = (pad, c) => find(S.berm.scans, `berm scan ${pad} circle ${c}`, s => s.pad === pad && s.pad_set_km === '1' && s.landing_circle_m === c);
  const wall = ['PAD_A', 'PAD_B'].map(p => [scan(p, 50), scan(p, 0)].map(s => s.wall_m_every_site_own_height['0-6']));
  const nasaTop = Math.max(...Object.keys(S.berm.nasa_berm_heights_m).map(Number));
  if (wall.some(([w]) => w === null || w <= nasaTop)) bad(`a wall at a baseline pad is no longer taller than NASA's tallest berm (${nasaTop} m): rewrite "would have to be tall"`);
  if (wall.some(([, w0]) => w0 === null || w0 >= 2)) bad('with landings on the pad centre a wall of 2 m or more is needed: rewrite "under 2 m would do"');
  // 3. closures: the map rule against the 1,000 m ring
  const row = (pack, rule) => find(C.rows, `closure row ${pack} ${rule}`, r => r.pack === pack && r.rule === rule);
  const pair = (pack, b) => find(C.pairs, `pair ${pack} terrain - ${b}`, p => p.pack === pack && p.a === 'terrain' && p.b === b);
  const h19 = C.h19, clause = k => find(h19.clauses, `H19 clause ${k}`, c => c.clause === k);
  if (h19.verdict !== 'not supported') bad(`H19 reads ${h19.verdict}: rewrite "two did not hold"`);
  // E78 (engine revision 8): H19 (a), "equal within 5 %", no longer holds (the 90 % interval of the ratio reaches -5.7 %),
  // so the card says only what the pair shows: no difference in the wait either way
  if (clause('a').supported) bad('H19 (a) holds again: the card may say "the same wait in Phase 1"');
  if (pair('MB-1', 'radius_1000').urgent_delay_h.reading !== 'no difference shown') bad('Phase 1 cargo now waits differently under the two rules: rewrite "no difference in the wait in Phase 1"');
  for (const p of PACKS3) { const k = row(p, 'terrain').road_km_h_closed.mean / row(p, 'radius_1000').road_km_h_closed.mean; if (k < 1.75 || k > 2.25) bad(`${p}: the map rule closes ${k.toFixed(2)} times the road of the 1 km ring, not about twice`); }
  if (clause('c').supported) bad('H19 (c) now holds: rewrite "Both left rovers in a straight throw"');
  // F-103: the honest count (closures.vehicle_steps_sites_by_e60, B-139) leads: it also counts the rovers the map rule
  // parks at its shelter for PAD_A, a site just past the map's edge that the map itself gives a direct path. The
  // registered count (closures.rows), which leaves them out, is said under Go deeper.
  const V = C.vehicle_steps_sites_by_e60 || bad(`${LSR_REL} has no closures.vehicle_steps_sites_by_e60 (the second count)`);
  const hon = (pack, rule) => find(V.rows, `second count ${pack} ${rule}`, r => r.pack === pack && r.rule === rule);
  for (const p of PACKS3) for (const rule of ['terrain', 'radius_1000']) if (hon(p, rule).registered_count !== row(p, rule).vehicle_steps.mean) bad(`${p} ${rule}: the second count's registered_count is not closures.rows' vehicle_steps`);
  const t1 = hon('MB-1', 'terrain'), k1 = hon('MB-1', 'radius_1000'), t1r = row('MB-1', 'terrain');
  if (!(t1.vehicle_steps.mean > t1.registered_count)) bad('the second count no longer adds rovers to the registered one: rewrite "the count we registered left out"');
  if (!(t1.added_standing_at_the_shelter > t1.added / 2)) bad('most added rovers no longer stand at the shelter: rewrite "parks just past the map’s edge"');
  for (const p of PACKS3) if (!(hon(p, 'terrain').vehicle_steps.mean < hon(p, 'radius_1000').vehicle_steps.mean)) bad(`${p}: the map rule no longer leaves fewer rovers in a straight throw than the 1 km ring`);
  const pnt = C.procedure_not_terrain.rows;
  for (const p of PACKS3) {
    const r = find(pnt, `procedure_not_terrain ${p}`, x => x.pack === p), t = hon(p, 'terrain').vehicle_steps.mean;
    const fromLeaving = (r.vehicle_steps.b_mean - r.vehicle_steps.a_mean) / (r.vehicle_steps.b_mean - t);
    if (fromLeaving <= 0.5 || Math.abs(r.road_km_h_closed.diff) / r.road_km_h_closed.b_mean > 0.05) bad(`${p}: leaving before the landing no longer explains most of the gap (${(100 * fromLeaving).toFixed(0)} %): rewrite "Most of that gap"`);
  }
  const rd = C.roads.per_pad.PAD_A.road_km_with_a_direct_path_2m['0-6'] / C.roads.road_km;   // "from Pad A, a straight throw reaches almost every road"
  if (!(rd > 0.9)) bad(`from PAD_A a direct path reaches ${(100 * rd).toFixed(0)} % of the road: rewrite "almost every road"`);
  // said under Go deeper: the phases where the map rule made cargo wait longer (engine revision 8, E78: Phase 3; on
  // revision 7 it was Phase 2), and that it is nowhere shorter
  const longer = PACKS3.filter(p => pair(p, 'radius_1000').urgent_delay_h.reading === 'higher');
  if (!longer.length) bad('no phase now waits longer under the map rule: rewrite the Go deeper sentence');
  if (PACKS3.some(p => pair(p, 'radius_1000').urgent_delay_h.reading === 'lower')) bad('the map rule now gets cargo there sooner in a phase: rewrite the Go deeper sentence');
  const p2 = longer.map(p => ({ pack: p, ...pair(p, 'radius_1000').urgent_delay_h }));
  // 4. the limits in plain words
  const NM = D.not_modelled.join(' ');
  if (!/secondary ejecta/.test(NM) || !/collisions between grains/.test(NM) || !/from any direction/.test(NM)) bad(`${LSR_REL} not_modelled no longer leaves out bouncing stones, grains knocked upward and dust from any direction`);
  if (!/^assumed/.test(C.values.closing_time_is)) bad('the closing time is no longer assumed: rewrite "The closing time is our guess"');
  return { D, S, C, low, design, nearest, wall, nasaTop, row, pair, p2, t1, k1, t1r, hon, V, watch: WP.sentence };
}
const E61 = 'from results/E61_pad_siting.json', E62 = 'from results/E62_closures.json';
// <!--@lsruns:landing-->: Landing Safety, the section of what the runs found
export function lsRuns(key, base = '/') {
  if (key !== 'landing') throw new Error(`lsRuns: no key ${key}`);
  const R = landingRuns(), { D, S, C } = R, W = S.berm.scans;
  const m = (v, src, digits = 0, flag = 'Modelled', unit = 'm') => num({ value: v, unit, flag, digits, source: `${LSR_REL}: ${src}` });
  const km = num({ value: R.nearest.route_m / 1000, unit: 'km', flag: 'Modelled', digits: 1, source: `${LSR_REL}: siting.no_direct_path_at_any_site.by_band, 0-6: nearest[0], ${R.nearest.id}, route_m ${R.nearest.route_m} (${E61})` });
  const wallNum = (i, c) => m(Math.round(R.wall[i][c ? 1 : 0] * (c ? 4 : 1)) / (c ? 4 : 1), `siting.berm.scans, ${['PAD_A', 'PAD_B'][i]}, landing circle ${c ? 0 : 50} m: wall_m_every_site_own_height, 0-6 = ${R.wall[i][c ? 1 : 0]} m (${E61})`, c ? 2 : 0);
  const nasa = m(R.nasaTop, `siting.berm.nasa_berm_heights_m: ${S.berm.nasa_berm_heights_m[String(R.nasaTop)]}`, 1, 'Spec');
  const steps = r => m(r.vehicle_steps.mean, `closures.vehicle_steps_sites_by_e60.rows, MB-1, ${r.rule}: vehicle_steps.mean, every site judged by the landing map (95 % interval ${r.vehicle_steps.lo} to ${r.vehicle_steps.hi}; ${E62})`, 0, 'Modelled', '');
  const reg = r => m(r.vehicle_steps.mean, `closures.rows, MB-1, ${r.rule}: vehicle_steps.mean, the registered count (95 % interval ${r.vehicle_steps.lo} to ${r.vehicle_steps.hi}; ${E62})`, 0, 'Modelled', '');
  // Go deeper: the wall table (0-6 band, by pad and landing circle) and the closures table (by phase and rule)
  const circles = [0, 50, 100];
  const wallRows = ['PAD_A', 'PAD_B'].map(p => `<tr><th scope="row">${p === 'PAD_A' ? 'Pad A' : 'Pad B'}</th>${circles.map(c => { const s = W.find(x => x.pad === p && x.pad_set_km === '1' && x.landing_circle_m === c), v = s?.wall_m_every_site_own_height['0-6'];
    return `<td>${v === null || v === undefined ? 'more than tried' : m(v, `siting.berm.scans, ${p}, landing circle ${c} m: wall_m_every_site_own_height, 0-6 (${E61})`, dig(v))}</td>`; }).join('')}</tr>`).join('');
  const RULES = [['terrain', 'Close what the spray can reach'], ['radius_1000', 'Close everything within 1 km']], P = ['MB-1', 'MB-2', 'MB-3'];
  const MEAS = [['urgent_delay_h', 'Urgent cargo waits, hours', 1, 'h'], ['road_km_h_closed', 'Road closed, km × hours a year', 0, ''], ['vehicle_steps', 'Times a rover stood in a straight throw', 1, '']];
  const cRows = MEAS.map(([k, label, dg, u]) => RULES.map(([rule, rl], j) => `<tr>${j ? '' : `<th scope="rowgroup" rowspan="2">${label}</th>`}<th scope="row">${rl}</th>${P.map(p => { const v = R.row(p, rule)[k];
    if (k === 'vehicle_steps') { const w = R.hon(p, rule).vehicle_steps; return `<td>${num({ value: w.mean, unit: u, flag: 'Modelled', digits: dg, source: `${LSR_REL}: closures.vehicle_steps_sites_by_e60.rows, ${p}, ${rule}: vehicle_steps.mean (95 % interval ${w.lo} to ${w.hi}; ${E62})` })}<span class="details-only ls-ci"> ${fmt(w.lo, dg)}–${fmt(w.hi, dg)}</span></td>`; }   // F-103: the honest count
    return `<td>${num({ value: v.mean, unit: u, flag: 'Modelled', digits: dg, source: `${LSR_REL}: closures.rows, ${p}, ${rule}: ${k}.mean (95 % interval ${v.lo} to ${v.hi}; ${E62})` })}<span class="details-only ls-ci"> ${fmt(v.lo, dg)}–${fmt(v.hi, dg)}</span></td>`; }).join('')}</tr>`).join('')).join('');
  const p2 = R.p2.map(q => `In Phase ${q.pack.slice(3)} it made urgent cargo wait ${num({ value: q.diff, unit: 'h', flag: 'Modelled', digits: 1, source: `${LSR_REL}: closures.pairs, ${q.pack}, terrain - radius_1000: urgent_delay_h.diff (95 % interval ${q.lo} to ${q.hi}; ${E62})` })} longer.`).join(' ');
  const detail = [S.h17.plain, R.watch, S.h18.plain, S.berm.plain, C.h19.plain, R.V.plain, C.procedure_not_terrain.plain, D.state_wording];
  return `<section class="sec stack ls-runs" aria-labelledby="h-runs">
    <h2 id="h-runs">What our runs found</h2>
    <p>We had three ideas about hills. Two did not hold, and one held only for the flattest spray.</p>
    <ul class="ls-found">
      <li><b>A hill rarely hides the base.</b> One pad within a kilometre by road does, for the flattest spray. For NASA's design spray, the nearest is ${km} away.</li>
      <li><b>Nor a rover watching.</b> No spot near a pad sees the landing and stays out of the spray.</li>
      <li><b>A wall would have to be tall.</b> It would need ${wallNum(0)} and ${wallNum(1)} at our two pads, as landers come down anywhere within 50 m. NASA's tallest wall is ${nasa}. If every lander hit the centre, under 2 m would do.</li>
      <li><b>Closing roads by the map showed no difference in the Phase 1 wait, but closed twice the road.</b> Both left rovers in a straight throw: ${steps(R.t1)} times a year against ${steps(R.k1)}. Most of that gap comes from leaving before the landing, not from the hills.</li>
    </ul>
    <p class="small">No straight throw does not mean safe; bouncing stones and returning dust are left out.</p>
    <details class="deeper">
      <summary>Go deeper: the wall, the roads, what the runs leave out <span class="hint">two tables</span></summary>
      <div class="deeper-body stack">
        <p>A lander never comes down on one exact spot. A shadow that works for one spot misses the next one. So how precisely a lander lands decides how high a wall must be.</p>
        <div class="ls-tablewrap"><table class="ls-t"><caption>The lowest wall at the pad's edge that hides the whole base, for NASA's design spray</caption><thead><tr><th scope="col">Pad</th><th scope="col">Lands on the centre</th><th scope="col">Within 50 m</th><th scope="col">Within 100 m</th></tr></thead><tbody>${wallRows}</tbody></table></div>
        <p>The map rule closes more road because, from Pad A, a straight throw reaches almost every road. Shut only within a kilometre, it closes the same road as the ring. Still, far fewer rovers stand in the throw. Its rovers leave before the landing and no job drives through. ${p2}</p>
        <p>The count we registered gave ${reg(R.t1r)} against ${reg(R.row('MB-1', 'radius_1000'))}. It left out rovers the map rule parks just past the map's edge, where a straight throw does reach.</p>
        <div class="ls-tablewrap"><table class="ls-t ls-t-c"><caption>The two rules for landing day, in each phase</caption><thead><tr><th scope="col" colspan="2">One year</th>${P.map((p, i) => `<th scope="col">Phase ${i + 1}</th>`).join('')}</tr></thead><tbody>${cRows}</tbody></table></div>
        <p>The closing time, ${Math.round(60 * C.values.closing_h_before_and_after)} minutes before and after each landing and lift-off, is our guess: no source gives one.</p>
        <div class="details-only">${detail.map(s => `<p>${esc(s)}</p>`).join('')}<ul>${C.limits.map(s => `<li>${esc(s)}</li>`).join('')}</ul><p>Left out of the map:</p><ul>${D.not_modelled.map(s => `<li>${esc(s)}</li>`).join('')}</ul><p>Source: ${LSR_REL} (${Object.values(D.sources).map(s => s.file).join(', ')}).</p></div>
        <p><a href="${base}publications/#p4">Paper 4, the full study</a> · <a href="${base}findings/">See all findings</a></p>
      </div>
    </details>
  </section>`;
}
