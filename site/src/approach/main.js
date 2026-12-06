// Our Approach (F-82f): the five steps as a stepper (one picture each; without JavaScript they stay a plain list), and
// the "All checks" expander, which loads the recorded check files only when it is opened and offers them as CSV.
import './approach.css';
import { read, COMPONENTS, COMPONENTS_6, COMPONENTS_7, fmtNum, tolText } from '../verify/phase5.js';
import { esc } from '../components/num.js';

const $ = id => document.getElementById(id), BASE = import.meta.env.BASE_URL;
const list = $('ap-steps'), steps = [...list.children], pills = $('ap-pills'), ctl = list.parentElement.querySelector('.ap-ctl');

// step 4's picture: many years played out (thin lines), one drawn bold; a fixed pseudo-random walk, the same on every visit
const runs = list.querySelector('.ap-runs'), NS = 'http://www.w3.org/2000/svg';
let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
for (let k = 0; k < 18; k++) {
  let y = 150 + (rnd() - 0.5) * 40; const pts = [];
  for (let x = 60; x <= 600; x += 18) { y = Math.max(50, Math.min(240, y + (rnd() - 0.5) * 22)); pts.push(`${x},${y.toFixed(1)}`); }
  const p = document.createElementNS(NS, 'polyline'); p.setAttribute('points', pts.join(' ')); p.setAttribute('class', k === 17 ? 'ap-run bold' : 'ap-run'); runs.append(p);
}

// the stepper: one step on the stage at a time; the pills name the steps by number, Next goes round
let cur = 0;
steps.forEach((li, i) => {
  const b = document.createElement('button'); b.type = 'button'; b.dataset.i = i;
  b.innerHTML = `<span class="n">${i + 1}</span><span class="t">${esc(li.dataset.short)}</span>`; b.setAttribute('aria-label', `Step ${i + 1}: ${li.querySelector('h2').textContent}`);
  b.setAttribute('aria-controls', li.id); pills.append(b);
});
function show(i, focus) {
  cur = (i + steps.length) % steps.length;
  steps.forEach((li, k) => { li.hidden = k !== cur; });
  [...pills.children].forEach((b, k) => b.setAttribute('aria-current', k === cur ? 'step' : 'false'));
  if (focus) steps[cur].querySelector('h2').focus({ preventScroll: true });
}
steps.forEach(li => li.querySelector('h2').setAttribute('tabindex', '-1'));
list.classList.add('on'); ctl.hidden = false;
pills.addEventListener('click', e => { const b = e.target.closest('button'); if (b) show(+b.dataset.i); });
$('ap-next').addEventListener('click', () => show(cur + 1));
list.querySelector('img[loading=lazy]')?.removeAttribute('loading');   // the next picture is one press away
show(0);

// ---------- All checks: loaded on first open ----------
const FILES = { v1: 'verify/verification-v1.json', p5: 'verify/vv_phase5.json', p6: 'verify/vv_phase6.json', p7: 'verify/vv_phase7.json' };
const STATUS = { pass: 'passed', fail: 'did not pass', not_run: 'not run', error: 'unreadable' };
let rows = null;
async function loadChecks() {
  if (rows) return;
  rows = [];
  try {
    const get = f => fetch(BASE + f).then(r => { if (!r.ok) throw new Error(`${f}: ${r.status}`); return r.json(); });
    const [v1, d5, d6, d7] = await Promise.all([get(FILES.v1), get(FILES.p5), get(FILES.p6), get(FILES.p7)]);
    const groups = [];
    const oldRow = c => ({ name: c.name, reference: fmtNum(c.reference, c.unit), ours: fmtNum(c.simulated, c.unit), tolerance: tolText({ ...c, mode: c.mode || 'rel' }), status: c.skipped ? 'not_run' : c.passed ? 'pass' : 'fail', file: FILES.v1 });
    groups.push({ label: 'Simulation engine', rows: v1.checks.map(oldRow) }, { label: 'Vehicle and site catalogue', rows: v1.phase4.map(oldRow) });
    for (const [doc, comps, file] of [[d5, COMPONENTS, FILES.p5], [d6, COMPONENTS_6, FILES.p6], [d7, COMPONENTS_7, FILES.p7]]) {
      const r = read(doc, comps); if (!r.ok) throw new Error(`${file}: ${r.error}`);
      for (const g of r.groups) groups.push({ label: g.label, rows: g.rows.map(x => ({ name: x.name + (x.sub ? ` (${x.sub})` : ''), reference: x.reference, ours: x.measured, tolerance: x.tolerance, status: x.status, file })) });
    }
    rows = groups.flatMap(g => g.rows.map(r => ({ group: g.label, ...r })));
    const n = s => rows.filter(r => r.status === s).length;
    $('ap-load').textContent = `${rows.length} checks: ${n('pass')} passed, ${n('fail')} did not pass, ${n('not_run')} not run.`;
    $('ap-tables').innerHTML = groups.map(g => `<section class="ap-group"><h3>${esc(g.label)} <span class="small muted">${g.rows.filter(r => r.status === 'pass').length} of ${g.rows.length} passed</span></h3>
      <div class="ap-scroll" tabindex="0" role="region" aria-label="${esc(g.label)}"><table class="w-table ap-table"><thead><tr><th>Check</th><th>Expected</th><th>Ours</th><th>Allowed gap</th><th>Result</th></tr></thead><tbody>
      ${g.rows.map(r => `<tr class="${r.status}"><td>${esc(r.name)}</td><td class="mono">${esc(r.reference)}</td><td class="mono">${esc(r.ours)}</td><td class="mono">${esc(r.tolerance)}</td><td><span class="ap-st ${r.status}">${STATUS[r.status]}</span></td></tr>`).join('')}
      </tbody></table></div></section>`).join('');
  } catch (e) { rows = null; $('ap-load').textContent = `The list of checks did not load (${e.message}). The files are in the downloads below.`; }
}
$('ap-checks').addEventListener('toggle', e => { if (e.target.open) loadChecks(); });
if (location.hash === '#checks') { $('ap-checks').open = true; }

// CSV of every row, made in the browser
$('ap-csv').addEventListener('click', async () => {
  await loadChecks(); if (!rows) return;
  const q = v => `"${String(v).replace(/"/g, '""')}"`, head = ['group', 'name', 'reference', 'ours', 'tolerance', 'status', 'file'];
  const text = [head.join(','), ...rows.map(r => head.map(k => q(k === 'status' ? STATUS[r.status] : r[k])).join(','))].join('\n');
  const a = Object.assign(document.createElement('a'), { href: URL.createObjectURL(new Blob([text], { type: 'text/csv' })), download: 'lunarhaul-checks.csv' });
  document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
});
