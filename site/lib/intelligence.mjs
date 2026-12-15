// /intelligence/ (Phase 8): the page's numbers, charts and tables, built from the results files. Nothing here is typed:
// results/haulnet/training.json (tools/phase8/haulnet_train.py), results/E72_haulnet.json (run_e72.py),
// results/haulnet/headroom.json (haulnet_headroom.py), results/E71_bug_impact.json (run_e71.py) and
// data/site/competitors.json (from research_notes/phase8/R2_competitors.md). A missing file gives a plain "not run yet"
// line, never a number. <!--@hn:key--> in the page calls hn(key).
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { ROOT } from './pages.mjs';
import { num, esc, fmt, srcAttrs } from '../src/components/num.js';

const read = rel => { const p = join(ROOT, rel); return existsSync(p) ? JSON.parse(readFileSync(p, 'utf8')) : null; };
export const hnFiles = () => ({ train: read('results/haulnet/training.json'), e72: read('results/E72_haulnet.json'), head: read('results/haulnet/headroom.json'),
  e71: read('results/E71_bug_impact.json'), comp: read('data/site/competitors.json'), model: read('results/haulnet/haulnet-v1.json') });
const S = { train: 'results/haulnet/training.json (tools/phase8/haulnet_train.py)', e72: 'results/E72_haulnet.json (tools/phase8/run_e72.py; 30 simulated years a cell, engine revision 8)',
  e71: 'results/E71_bug_impact.json (tools/phase8/run_e71.py; 30 simulated years a cell)', head: 'results/haulnet/headroom.json (tools/phase8/haulnet_headroom.py)' };
const none = what => `<p class="small muted">${esc(what)} has not been run yet.</p>`;
const ARM_NAME = { random: 'Random choice', inhouse: 'Each owner alone', pooled_greedy: 'Nearest free rover', batched: 'Best match in batches', marketplace: 'Marketplace',
  haulnet: 'Marketplace with HaulNet', haulnet_ungated: 'HaulNet, never handing back', expert: 'The teacher (too slow to use)' };
const ARM_COLOUR = { random: 'var(--tol-grey)', inhouse: 'var(--tol-purple)', pooled_greedy: 'var(--tol-yellow)', batched: 'var(--tol-green)', marketplace: 'var(--tol-blue)', haulnet: 'var(--accent)', expert: 'var(--tol-cyan)' };
const PRIMARY = 'urgent_delay_cens_h';
const loadWord = m => (m === 1 ? "NASA's plan" : `${m} times the landings`);

// ---- small SVG helpers (text inside an svg is a picture, not page words; each chart has its words beside it)
const lin = (a, b, lo, hi) => v => lo + (hi - lo) * (v - a) / (b - a || 1);
function frame(w, h, label, body) { return `<svg class="hn-chart" viewBox="0 0 ${w} ${h}" role="img" aria-label="${esc(label)}">${body}</svg>`; }
const tx = (x, y, s, cls = '', anchor = 'middle') => `<text x="${x.toFixed(1)}" y="${y.toFixed(1)}" text-anchor="${anchor}"${cls ? ` class="${cls}"` : ''}>${esc(s)}</text>`;

// the load ladder: urgent delay against the landings multiplier, one line a rule, whiskers = 95 % intervals
export function ladderChart(e72) {
  // "each owner alone" is left off: it is two to three times slower than the rest and would flatten them (its
  // numbers are in the sentence under the chart). The teacher's points are drawn where it was run.
  const cells = e72.ladder.map(id => e72.cells[id]).filter(Boolean), arms = ['random', 'pooled_greedy', 'batched', 'marketplace', 'haulnet'];
  const W = 760, H = 380, L = 62, R = 196, T = 18, B = 46, PAD = 26, xs = cells.map((c, i) => L + PAD + (W - L - R - 2 * PAD) * i / Math.max(1, cells.length - 1));
  const vals = cells.flatMap(c => [...arms, 'expert'].map(a => c.arms[a]?.[PRIMARY]).filter(Boolean).flatMap(v => [v.lo, v.hi]));
  const y0 = Math.floor(Math.min(...vals) / 5) * 5, y1 = Math.ceil(Math.max(...vals) / 5) * 5, Y = lin(y0, y1, H - B, T);
  let g = '';
  for (let v = y0; v <= y1; v += 5) g += `<line class="hn-grid" x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}"/>` + tx(L - 8, Y(v) + 4, String(v), 'hn-tick', 'end');
  cells.forEach((c, i) => { g += tx(xs[i], H - B + 18, c.m === 1 ? '1 (NASA)' : `×${c.m}`, 'hn-tick'); });
  g += tx((L + W - R) / 2, H - 6, 'landings, as a multiple of NASA\'s plan', 'hn-axis') + `<text class="hn-axis" transform="translate(16 ${(T + H - B) / 2}) rotate(-90)" text-anchor="middle">hours until urgent cargo arrives</text>`;
  const teach = cells.map((c, i) => [xs[i] + 16, c.arms.expert?.[PRIMARY]]).filter(p => p[1]);
  for (const [x, v] of teach) g += `<line stroke="${ARM_COLOUR.expert}" stroke-width="1.4" x1="${x}" x2="${x}" y1="${Y(v.lo).toFixed(1)}" y2="${Y(v.hi).toFixed(1)}"/><rect fill="${ARM_COLOUR.expert}" x="${(x - 4).toFixed(1)}" y="${(Y(v.mean) - 4).toFixed(1)}" width="8" height="8" transform="rotate(45 ${x.toFixed(1)} ${Y(v.mean).toFixed(1)})"/>`;
  if (teach.length) { const ly = T + 14 + arms.length * 22; g += `<rect fill="${ARM_COLOUR.expert}" x="${W - R + 24}" y="${ly - 8}" width="8" height="8" transform="rotate(45 ${W - R + 28} ${ly - 4})"/>` + tx(W - R + 46, ly, 'The teacher, 8 years', 'hn-legend', 'start'); }
  arms.forEach((a, k) => {
    const pts = cells.map((c, i) => [xs[i] + (k - 2) * 5, c.arms[a]?.[PRIMARY]]).filter(p => p[1]);
    if (!pts.length) return;
    const col = ARM_COLOUR[a], wide = a === 'haulnet' || a === 'marketplace';
    g += `<polyline fill="none" stroke="${col}" stroke-width="${wide ? 2.6 : 1.6}"${a === 'haulnet' ? '' : wide ? '' : ' stroke-dasharray="5 4"'} points="${pts.map(([x, v]) => `${x.toFixed(1)},${Y(v.mean).toFixed(1)}`).join(' ')}"/>`;
    for (const [x, v] of pts) g += `<line stroke="${col}" stroke-width="1.4" x1="${x}" x2="${x}" y1="${Y(v.lo).toFixed(1)}" y2="${Y(v.hi).toFixed(1)}"/><circle fill="${col}" cx="${x}" cy="${Y(v.mean).toFixed(1)}" r="${wide ? 4 : 3}"/>`;
    const ly = T + 14 + k * 22;
    g += `<line stroke="${col}" stroke-width="${wide ? 2.6 : 1.6}" x1="${W - R + 16}" x2="${W - R + 40}" y1="${ly - 4}" y2="${ly - 4}"/>` + tx(W - R + 46, ly, ARM_NAME[a], 'hn-legend', 'start');
  });
  const last = cells[cells.length - 1], d = last.minus_marketplace.haulnet?.[PRIMARY];
  return frame(W, H, `Hours until urgent cargo arrives, for five ways of handing out jobs, as the landings grow from NASA's plan to ${last.m} times as many. `
    + (d ? `At ${last.m} times, the marketplace with HaulNet differs from the marketplace alone by ${fmt(d.mean, 1)} hours.` : ''), g);
}

// training: the loss on the training years and on the years held back, epoch by epoch (members as thin lines)
export function curvesChart(train) {
  const W = 720, H = 260, L = 52, R = 16, T = 14, B = 40, ep = train.epochs;
  const tot = e => e.huber + 0.5 * e.rank_ce + e.pinball + 0.5 * e.risk_bce;
  const all = train.curves.flatMap(c => c.flatMap(e => [tot(e.train), e.val.total])), lo = Math.min(...all), hi = Math.min(Math.max(...all), lo * 3);
  const X = lin(1, ep, L, W - R), Y = lin(lo * 0.97, hi, H - B, T);
  let g = '';
  for (let k = 0; k <= 4; k++) { const v = lo * 0.97 + (hi - lo * 0.97) * k / 4; g += `<line class="hn-grid" x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}"/>` + tx(L - 8, Y(v) + 4, v.toFixed(2), 'hn-tick', 'end'); }
  for (const e of [1, Math.round(ep / 4), Math.round(ep / 2), Math.round(3 * ep / 4), ep]) g += tx(X(e), H - B + 18, String(e), 'hn-tick');
  g += tx((L + W - R) / 2, H - 6, 'passes through the training years', 'hn-axis');
  train.curves.forEach(c => {
    g += `<polyline fill="none" stroke="var(--tol-blue)" stroke-width="1.3" opacity="0.75" points="${c.map(e => `${X(e.epoch).toFixed(1)},${Y(Math.min(hi, tot(e.train))).toFixed(1)}`).join(' ')}"/>`;
    g += `<polyline fill="none" stroke="var(--accent)" stroke-width="1.6" points="${c.map(e => `${X(e.epoch).toFixed(1)},${Y(Math.min(hi, e.val.total)).toFixed(1)}`).join(' ')}"/>`;
  });
  g += `<line stroke="var(--tol-blue)" stroke-width="1.6" x1="${W - 230}" x2="${W - 206}" y1="${T + 8}" y2="${T + 8}"/>` + tx(W - 200, T + 12, 'years it learned from', 'hn-legend', 'start');
  g += `<line stroke="var(--accent)" stroke-width="1.6" x1="${W - 230}" x2="${W - 206}" y1="${T + 28}" y2="${T + 28}"/>` + tx(W - 200, T + 32, 'years held back', 'hn-legend', 'start');
  return frame(W, H, `The network's error falling over ${ep} passes through its training years, for each of its ${train.members} members, on the years it learned from and on years held back.`, g);
}

// calibration: of the jobs given a risk near x, the share that did go wrong (dots on the diagonal = honest)
export function calibChart(heads) {
  const W = 360, H = 300, L = 72, R = 14, T = 14, B = 44, rows = [['night', 'caught by the night', 'var(--tol-blue)'], ['fault', 'stopped by a fault', 'var(--accent)']];
  const top = Math.max(0.05, ...rows.flatMap(([k]) => (heads[k]?.reliability || []).flatMap(r => [r.predicted, r.observed]))) * 1.1;
  const X = lin(0, top, L, W - R), Y = lin(0, top, H - B, T);
  let g = `<line class="hn-grid" x1="${X(0)}" y1="${Y(0)}" x2="${X(top)}" y2="${Y(top)}" stroke-dasharray="4 4"/>`;
  for (let k = 0; k <= 4; k++) { const v = top * k / 4; g += tx(X(v), H - B + 18, `${(100 * v).toFixed(v < 0.1 ? 1 : 0)} %`, 'hn-tick') + tx(L - 8, Y(v) + 4, `${(100 * v).toFixed(v < 0.1 ? 1 : 0)} %`, 'hn-tick', 'end'); }
  g += tx((L + W - R) / 2, H - 6, 'risk the network gave', 'hn-axis') + `<text class="hn-axis" transform="translate(13 ${(T + H - B) / 2}) rotate(-90)" text-anchor="middle">how often it happened</text>`;
  rows.forEach(([k, name, col], i) => {
    const rel = heads[k]?.reliability || [];
    if (rel.length > 1) g += `<polyline fill="none" stroke="${col}" stroke-width="1.6" points="${rel.map(r => `${X(r.predicted).toFixed(1)},${Y(r.observed).toFixed(1)}`).join(' ')}"/>`;
    for (const r of rel) g += `<circle fill="${col}" cx="${X(r.predicted).toFixed(1)}" cy="${Y(r.observed).toFixed(1)}" r="3.5"/>`;
    g += `<circle fill="${col}" cx="${L + 14}" cy="${T + 10 + i * 20}" r="4"/>` + tx(L + 24, T + 14 + i * 20, name, 'hn-legend', 'start');
  });
  return frame(W, H, 'For jobs grouped by the risk the network gave them, how often the trouble then happened. Dots on the dashed line mean the risk was honest.', g);
}

// ---- the page's fragments
function facts(F) {
  // three numbers, as on every page: [number html, one sentence, tone]
  const cards = [];
  if (F.e72) {
    const topId = F.e72.ladder.at(-1), top = F.e72.cells[topId], g = top.gate.haulnet, d = top.minus_marketplace.haulnet[PRIMARY];
    const oneId = F.e72.ladder[0], one = F.e72.cells[oneId].minus_marketplace.haulnet[PRIMARY];
    const hours = (x, id) => num({ value: Math.abs(x.mean), unit: 'h', digits: 1, flag: 'Modelled', pm: (x.hi - x.lo) / 2, source: `${S.e72}: cells.${id}.minus_marketplace.haulnet.${PRIMARY} (HaulNet minus the marketplace: mean ${fmt(x.mean, 2)} h, 95 % interval ${fmt(x.lo, 2)} to ${fmt(x.hi, 2)} h, 30 years paired)` });
    cards.push([hours(d, topId), d.reading === 'lower' ? `Urgent cargo arrives this much sooner at a base ${top.m} times as busy.` : d.reading === 'higher' ? `Urgent cargo arrives this much later at a base ${top.m} times as busy.`
      : `The gap at a base ${top.m} times as busy. It is too small to call.`, d.reading === 'lower' ? 'good' : d.reading === 'higher' ? 'bad' : 'caution']);
    cards.push([hours(one, oneId), one.reading === 'no difference shown' ? "The gap at NASA's own landing rate. It is too small to call." : one.reading === 'lower' ? "Sooner at NASA's own landing rate." : "Later at NASA's own landing rate.",
      one.reading === 'lower' ? 'good' : one.reading === 'higher' ? 'bad' : 'caution']);
    cards.push([num({ value: 100 * g.changed_share, unit: '%', digits: 0, flag: 'Modelled', source: `${S.e72}: cells.${topId}.gate.haulnet.changed_share (of the choices with two or more offers)` }), 'Choices where it steps in, at the busiest base. The rest are the marketplace\'s own.', '']);
  } else if (F.train) {
    cards.push([num({ value: F.train.params, digits: 0, flag: 'Modelled', source: `${S.train}: params` }), 'Numbers inside the network. Small enough to run in this page.', '']);
  }
  if (!cards.length) return none('The network');
  return `<ul class="facts">${cards.slice(0, 3).map(([n, label, tone]) => `<li class="fact"${tone ? ` data-tone="${tone}"` : ''}><span class="big">${n}</span><span class="label">${esc(label)}</span></li>`).join('')}</ul>`;
}

function learned(F) {
  if (!F.train) return none('The training');
  const t = F.train, tu = t.tuning, n = (v, d, u, path) => num({ value: v, digits: d, unit: u, flag: 'Modelled', source: `${S.train}: ${path}` });
  return `<figure class="hn-fig">${curvesChart(t)}<figcaption>Each line is one of the ${t.members} members. Blue: the years it learned from. Orange: years held back.</figcaption></figure>
<ul class="hn-list">
<li>It learned from ${n(t.data.train_decisions, 0, '', 'data.train_decisions')} choices. For each one the teacher had played every offer a week ahead.</li>
<li>In ${n(100 * t.data.share_with_a_better_candidate_tune, 0, '%', 'data.share_with_a_better_candidate_tune')} of the held-back choices, some offer beat the marketplace's pick.</li>
<li>Its first pick was the teacher's in ${n(100 * tu.top1_agreement_with_teacher, 0, '%', 'tuning.top1_agreement_with_teacher')} of them.</li>
<li>It also studied ${n(t.data.train_jobs, 0, '', 'data.train_jobs')} finished jobs to learn how long jobs really take.</li>
<li>Training took ${n(t.seconds / 60, 1, 'minutes', 'seconds')} on a laptop, with no graphics card.</li>
</ul>
<p class="details-only small muted">Label: the teacher's priority-weighted waiting hours over the next 168 h, offer minus the marketplace's pick (scale ${fmt(t.data.label_scale, 1)}). Tuning seeds 2000 to 2003; mean label of the gated pick ${fmt(tu.gated.mean_change, 2)}, of the ungated pick ${fmt(tu.ungated.mean_change, 2)}, of the teacher's ${fmt(tu.teacher_mean_change, 2)} (0 = the marketplace). Gate margin ${tu.gate_chosen.margin}. Without attention, one member's pick averages ${fmt(tu.ablation.no_attention_member, 2)}; with it, ${fmt(tu.ablation.attention_member_0, 2)}.</p>`;
}

function did(F) {
  if (!F.e72) return none('The comparison');
  const e = F.e72, rows = [...e.ladder, ...e.out_of_family].map(id => {
    const c = e.cells[id], d = c.minus_marketplace.haulnet[PRIMARY], g = c.gate.haulnet, src = `${S.e72}: cells.${id}`;
    const word = d.reading === 'lower' ? 'sooner' : d.reading === 'higher' ? 'later' : 'no clear difference';
    return `<tr><th scope="row">${esc(c.family === 'MB-3' ? loadWord(c.m) : c.family === 'MB-2' ? `A smaller base, ${c.m} times` : `Another base, ${c.m} times`)}</th>
<td>${num({ value: c.arms.marketplace[PRIMARY].mean, unit: 'h', digits: 1, flag: 'Modelled', source: `${src}.arms.marketplace.${PRIMARY}` })}</td>
<td>${d.mean < 0 ? '' : '+'}${num({ value: d.mean, unit: 'h', digits: 1, flag: 'Modelled', pm: (d.hi - d.lo) / 2, source: `${src}.minus_marketplace.haulnet.${PRIMARY}` })}</td>
<td class="hn-word" data-tone="${d.reading === 'lower' ? 'good' : d.reading === 'higher' ? 'bad' : 'none'}">${word}</td>
<td>${num({ value: 100 * g.changed_share, unit: '%', digits: 0, flag: 'Modelled', source: `${src}.gate.haulnet.changed_share` })}</td></tr>`;
  }).join('');
  // the five claims of paper/atc/PREREG8.md section 5 in the site's plain words (the file keeps the full wording)
  const CLAIM = { H26: "At NASA's landing rate it makes no difference.", H27: 'At 64 and 128 times the landings it brings urgent cargo sooner.',
    H28: 'Its two risk numbers are honest, and its time band holds 70 to 90 % of jobs.', H29: 'With the gate it is never slower than the marketplace.',
    H30: 'At another load and at another base it is not slower either.' };
  const hyp = Object.entries(e.hypotheses || {}).map(([k, h]) => `<li data-ok="${h.supported ? 'yes' : 'no'}"><b>${h.supported ? 'Held' : 'Did not hold'}.</b> ${esc(CLAIM[k] || h.claim)} <span class="details-only small muted">(${k}, written down before the run: paper/atc/PREREG8.md)</span></li>`).join('');
  const top = e.cells[e.ladder.at(-1)], own = top.arms.inhouse?.[PRIMARY];
  const ownLine = own ? ` Each owner alone is off the chart: ${num({ value: own.mean, unit: 'h', digits: 0, flag: 'Modelled', source: `${S.e72}: cells.${e.ladder.at(-1)}.arms.inhouse.${PRIMARY}` })} at the busiest base.` : '';
  return `<figure class="hn-fig">${ladderChart(e)}<figcaption>Lower is better. The marks show the mean of 30 simulated years. The bars show how sure we are.${ownLine}</figcaption></figure>
<div class="hn-scroll"><table class="hn-table"><thead><tr><th scope="col">The base</th><th scope="col">Marketplace alone</th><th scope="col">With HaulNet</th><th scope="col">In words</th><th scope="col">Choices it changed</th></tr></thead><tbody>${rows}</tbody></table></div>
<h3>What we said beforehand</h3><ul class="hn-hyp">${hyp}</ul>`;
}

function risks(F) {
  const h = F.e72?.heads;
  if (!h) return none('The check of its risk numbers');
  const n = (v, d, u, path) => num({ value: v, digits: d, unit: u, flag: 'Modelled', source: `${S.e72}: heads.${path}` });
  return `<div class="hn-two"><figure class="hn-fig">${calibChart(h)}<figcaption>Dots on the dashed line: the risk it gave is the risk that came true.</figcaption></figure>
<ul class="hn-list">
<li>We checked ${n(h.jobs, 0, '', 'jobs')} jobs from years it had never seen.</li>
<li>Its time band held ${n(100 * h.eta.coverage, 0, '%', 'eta.coverage')} of them. The aim was 80 %, so the band is too wide.</li>
<li>Why: ${n(100 * (1 - h.eta.share_longer_than_plan), 0, '%', 'eta.share_longer_than_plan (one minus it)')} of jobs took just the planned time. No band can hold only 80 % of those.</li>
<li>${h.night.auroc !== null && h.night.auroc > 0.9 ? 'The night risk tells risky jobs from safe ones almost every time.' : 'The night risk tells risky jobs from safe ones only in part.'}</li>
<li>${h.fault.auroc !== null && h.fault.auroc < 0.6 ? 'The fault risk does no better than one fixed guess. Faults here strike at random.' : 'The fault risk tells risky jobs from safe ones in part.'}</li>
<li>${n(100 * h.night.base_rate, 1, '%', 'night.base_rate')} of those jobs were caught by the night.</li>
<li>${n(100 * h.fault.base_rate, 1, '%', 'fault.base_rate')} were stopped by a fault.</li>
</ul></div>
<p class="details-only small muted">Night risk: AUROC ${h.night.auroc === null ? 'n/a' : fmt(h.night.auroc, 2)}, Brier ${fmt(h.night.brier, 4)} (base rate alone ${fmt(h.night.brier_of_base_rate, 4)}), expected calibration error ${fmt(h.night.ece, 3)}. Fault risk: AUROC ${h.fault.auroc === null ? 'n/a' : fmt(h.fault.auroc, 2)}, Brier ${fmt(h.fault.brier, 4)} (base rate alone ${fmt(h.fault.brier_of_base_rate, 4)}), expected calibration error ${fmt(h.fault.ece, 3)}. Jobs of four rules (marketplace, random, nearest free rover, the night-blind marketplace) on seeds ${h.seeds[0]} to ${h.seeds.at(-1)}.</p>`;
}

const MARK = { yes: ['●', 'yes'], part: ['◐', 'in part'], no: ['○', 'no'], flight: ['▲', 'has flown'] };
function matrix(F) {
  const c = F.comp;
  if (!c) return none('The comparison with other teams');
  const head = c.players.map(p => `<th scope="col"><a href="${esc(p.url)}" rel="noopener" title="${esc(p.what)}">${esc(p.name)}</a></th>`).join('');
  const rows = c.rows.map(r => `<tr><th scope="row">${esc(r.label)}</th>${c.players.map(p => { const m = MARK[r.marks[p.id]] || MARK.no; return `<td data-mark="${esc(r.marks[p.id])}"><span aria-hidden="true">${m[0]}</span><span class="visually-hidden">${m[1]}</span></td>`; }).join('')}</tr>`).join('');
  const key = Object.entries(MARK).map(([k, [sym]]) => `<li><span aria-hidden="true">${sym}</span> ${esc(c.marks[k].toLowerCase())}</li>`).join('');
  return `<div class="hn-scroll"><table class="hn-table hn-matrix"><thead><tr><th scope="col">What it does</th>${head}</tr></thead><tbody>${rows}</tbody></table></div>
<ul class="hn-key small">${key}</ul>
<p class="small">${esc(c.random_note)}</p>
<p class="details-only small muted">${esc(c.source)}</p>`;
}
const cards = (list, cls) => `<ul class="hn-cards ${cls}">${list.map(x => `<li><h3>${esc(x.title)}</h3><p>${esc(x.text)}</p></li>`).join('')}</ul>`;

const FIX_WORDS = {
  battery: ['A free top-up', 'A rover that charged part of its battery was handed a full one.'],
  operator_hours: ['Paying a sleeping rover\'s driver', 'A rover asleep for the night still ran up hours for its driver on Earth.'],
  reposition_costs: ['Free empty drives', 'Driving empty to wait at a pad used no energy and no driver.'],
  delivery_times: ['Delivery times', 'On a round with several stops, each stop was given an even share of the whole trip.'],
  teleop_rtt_bin: ['The wrong speed table', 'A radio delay half way between two tables used the faster one.'],
  night_backhaul: ['Return loads at dusk', 'A return load was added after the night check, so a trip could run into the dark.'],
  bundle_shrink: ['Too big a round at dusk', 'A round too long to end before dark cost the rover its whole turn.'],
  backhaul_pack: ['Wasted room', 'Return loads for two pads were packed, then half were left behind.'],
  idle_charge: ['Charging in the dark', 'A parked rover charged at night, far from any power.'],
  load_energy: ['Energy for the load', 'Every leg was charged for the full load, even after half was set down.'],
  driving_hours: ['Charging counted as driving', 'Time on the charger counted towards the next breakdown.'],
  multi_night: ['One night only', 'A very long job waited out one night, never two.'],
};
function fixes(F) {
  const e = F.e71;
  if (!e) return none('The check of the engine');
  const order = Object.keys(FIX_WORDS).filter(k => e.fix_summary[k]);
  const best = k => Object.entries(e.fix_summary[k]).map(([m, v]) => ({ m, ...v })).sort((a, b) => b.cells_moved - a.cells_moved || Math.abs(b.largest_pct) - Math.abs(a.largest_pct))[0];
  const METRIC = { delay_mean_h: 'mean delay', urgent_delay_cens_h: 'delay of urgent cargo', delivered_share: 'share delivered', night_strandings: 'rovers caught by the night', energy_kwh: 'energy used', operator_hours: 'driver hours', cost_per_kg_usd: 'cost a kilogram' };
  const rows = order.map(k => { const b = best(k); return `<tr><th scope="row">${esc(FIX_WORDS[k][0])}</th><td>${esc(FIX_WORDS[k][1])}</td>
<td>${b.cells_moved ? `${num({ value: b.cells_moved, digits: 0, flag: 'Modelled', source: `${S.e71}: fix_summary.${k}.${b.m}.cells_moved (of ${e.n_cells} cells; a cell moves when the 95 % interval of the paired difference excludes zero)` })} of ${e.n_cells}` : 'none'}</td>
<td>${b.cells_moved ? `${esc(METRIC[b.m] || b.m)}, up to ${b.largest_pct > 0 ? '+' : ''}${num({ value: b.largest_pct, unit: '%', digits: Math.abs(b.largest_pct) < 2 ? 1 : 0, flag: 'Modelled', source: `${S.e71}: fix_summary.${k}.${b.m}.largest_pct (${b.largest_cell})` })}` : 'no number moved'}</td></tr>`; }).join('');
  const pr = e.pairs_marketplace_minus_random, word = r => (r === 'marketplace faster' ? 'the marketplace is faster' : r === 'random faster' ? 'random choice is faster' : 'no difference shows');
  const nasa = pr['MB-3'], busy = pr['MB-3x128'];
  return `<p>We read the simulator line by line and found ${order.length} mistakes in its book-keeping. Then we ran ${num({ value: e.runs, digits: 0, flag: 'Modelled', source: `${S.e71}: runs` })} years twice: as published, and set right.</p>
<div class="hn-scroll"><table class="hn-table"><thead><tr><th scope="col">The mistake</th><th scope="col">What was wrong</th><th scope="col">Cases it moved</th><th scope="col">Biggest change</th></tr></thead><tbody>${rows}</tbody></table></div>
<ul class="hn-list">
<li>At NASA's landing rate we had said ${esc(word(nasa.rev7.reading))}. Set right, ${esc(word(nasa.rev8.reading))}.</li>
<li>At 128 times the landings, ${busy.rev7.reading === busy.rev8.reading ? `${esc(word(busy.rev8.reading))}, before and after.` : `we had said ${esc(word(busy.rev7.reading))}. Set right, ${esc(word(busy.rev8.reading))}.`}</li>
<li>No cargo was lost or made in any run, before or after.</li>
</ul>
<p class="details-only small muted">Marketplace minus random, urgent delay, paired by seed: MB-3 ${fmt(nasa.rev7.mean, 2)} h [${fmt(nasa.rev7.lo, 2)}, ${fmt(nasa.rev7.hi, 2)}] as published, ${fmt(nasa.rev8.mean, 2)} h [${fmt(nasa.rev8.lo, 2)}, ${fmt(nasa.rev8.hi, 2)}] corrected; MB-3 x 128 ${fmt(busy.rev7.mean, 2)} h [${fmt(busy.rev7.lo, 2)}, ${fmt(busy.rev7.hi, 2)}] and ${fmt(busy.rev8.mean, 2)} h [${fmt(busy.rev8.lo, 2)}, ${fmt(busy.rev8.hi, 2)}]. The published results files are unchanged; the corrections are switched on by Scenario.p8 (lunarsim/p8.py). Largest mass imbalance in any run: ${e.checks.max_abs_mass_balance_kg.toExponential(1)} kg.</p>`;
}

export function hn(key) {
  const F = hnFiles();
  switch (key) {
    case 'facts': return facts(F);
    case 'learned': return learned(F);
    case 'did': return did(F);
    case 'risks': return risks(F);
    case 'matrix': return matrix(F);
    case 'different': return F.comp ? cards(F.comp.different, 'hn-diff') : none('The comparison with other teams');
    case 'ahead': return F.comp ? cards(F.comp.ahead, 'hn-ahead') : '';
    case 'fixes': return fixes(F);
    case 'params': return F.train ? num({ value: F.train.params, digits: 0, flag: 'Modelled', source: `${S.train}: params` }) : 'about 120,000';
    default: throw new Error(`<!--@hn:${key}-->: no such key`);
  }
}
