// F-102: the Phase 7 checks (results/vv_phase7.json, lunarsim/vv7.py, B-130) on the checks page, beside the earlier
// ones: read with the same reader and their own groups, staged by prepare-data, loaded by the "All checks" list, and
// counted in the page's "did not pass" line.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { read, COMPONENTS, COMPONENTS_6, COMPONENTS_7 } from '../src/verify/phase5.js';
import { approachText, phase7Failed } from '../lib/pages.mjs';
import { banned, words } from './lib/site-text.mjs';

const R = p => new URL(`../../${p}`, import.meta.url), S = p => new URL(`../${p}`, import.meta.url);
const J = p => JSON.parse(readFileSync(R(p), 'utf8'));
const has = existsSync(R('results/vv_phase7.json'));

test('Phase 7 checks: every row reads, in its own groups, and the summary agrees', { skip: !has && 'vv_phase7 missing' }, () => {
  const D = J('results/vv_phase7.json'), doc = read(D, COMPONENTS_7);
  assert.ok(doc.ok, doc.error);
  assert.deepEqual(doc.groups.map(g => g.id), ['J', 'D', 'S', 'T', 'C', 'M', 'N', 'R', 'U', 'L']);
  assert.ok(!doc.groups.some(g => /^Other/.test(g.label)), 'a row whose letter has no group');
  assert.equal(doc.totals.errors, 0);
  assert.equal(doc.mismatch, '');
  assert.equal(doc.totals.rows, D.summary.rows);
  assert.equal(doc.totals.pass, D.rows.filter(r => r.passed).length);
});

test('the checks page counts Phase 7 with the rest, and the list and downloads load its file', { skip: !has && 'vv_phase7 missing' }, () => {
  const n = d => d.checks.length + d.phase4.length, v1 = J('data/verification/verification-v1.json');
  const total = n(v1) + read(J('results/vv_phase5.json'), COMPONENTS).totals.rows + read(J('results/vv_phase6.json'), COMPONENTS_6).totals.rows + read(J('results/vv_phase7.json'), COMPONENTS_7).totals.rows;
  assert.match(approachText('didnt').replace(/<[^>]+>/g, ''), new RegExp(`of ${total} checks`));
  assert.match(approachText('didnt'), /results\/vv_phase7\.json/, 'the count opens its sources, Phase 7 among them');
  assert.match(readFileSync(S('src/approach/main.js'), 'utf8'), /p7: 'verify\/vv_phase7\.json'[\s\S]*\[d7, COMPONENTS_7, FILES\.p7\]/);
  assert.match(readFileSync(S('scripts/prepare-data.mjs'), 'utf8'), /'vv_phase7\.json'/);
  assert.match(readFileSync(S('approach/index.html'), 'utf8'), /verify\/vv_phase7\.json" download>/);
});

const DIST = new URL('../dist/', import.meta.url);
test('the build stages the Phase 7 file', { skip: !existsSync(new URL('approach/index.html', DIST)) && 'no build' }, () => {
  assert.ok(existsSync(new URL('verify/vv_phase7.json', DIST)), 'dist/verify/vv_phase7.json');
});

// F-106: one Phase 7 row does not pass (J2, B-139). The checks page counts it, names it in plain words from the file, and
// no sentence says every Phase 7 check passed; each sentence has a guard
const plain = h => h.replace(/<span class="u">|<\/p>/g, ' ').replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim();
test('the checks page names the Phase 7 check that did not pass, from the file, in plain words', { skip: !has && 'vv_phase7 missing' }, () => {
  const D = J('results/vv_phase7.json'), t = plain(approachText('didnt')), r = D.rows.filter(x => x.passed === false);
  if (!r.length) { assert.doesNotMatch(t, /newest checks/); return; }
  assert.equal(r.length, 1); assert.equal(r[0].id, 'J2');
  assert.ok(t.includes(`Of the ${D.summary.rows} newest checks, for the Moon Base, ${D.summary.failed} did not pass.`), t);
  assert.ok(t.includes(`There the map’s edge was up to ${r[0].simulated.toFixed(1)} m off, and we allow ${r[0].tolerance} m.`), t);
  assert.match(t, /In 3 cases the hidden ground reaches past 2 km\. /);
  assert.match(t, /That is less than one 20 m square of the map\./);
  assert.doesNotMatch(t, /(every|all)[^.]*(Phase 7|newest|Moon Base)[^.]*pass/i, 'no sentence says every Phase 7 check passed');
  assert.deepEqual(banned(t), []);
  for (const x of t.split(/(?<=[.?!])\s+/)) assert.ok(words(x).length <= 20, `over 20 words: ${x}`);
});

test('every Phase 7 sentence has a guard: a file that no longer fits it stops the build', { skip: !has && 'vv_phase7 missing' }, () => {
  const D = J('results/vv_phase7.json'), J2 = d => d.rows.find(r => r.id === 'J2' && r.sub === 'wall, the cases beyond 2,000 m');
  if (!J2(D) || J2(D).passed !== false) return;
  const d0 = JSON.parse(JSON.stringify(D)); assert.doesNotThrow(() => phase7Failed(d0, read(d0, COMPONENTS_7)));
  const cases = [
    ['a second row fails', d => { d.rows.find(r => r.passed).passed = false; d.summary.failed++; d.summary.passed--; }, /2 rows fail/],
    ['another row fails instead', d => { J2(d).passed = true; const o = d.rows.find(r => r.id !== 'J2'); o.passed = false; }, /not J2/],
    ['the gap is within what we allow', d => { J2(d).simulated = 4; }, /above what we allow/],
    ['the gap is over one cell', d => { J2(d).simulated = 25; J2(d).tolerance = 5; }, /under one cell/],
    ['the cases are not said', d => { J2(d).basis = J2(d).basis.replace(/below the 20 m cell of the map/, 'small'); }, /under one cell/],
    ['the count and the name disagree', d => { J2(d).name = J2(d).name.replace(/^The 3 cases/, 'The 4 cases'); }, /disagree/],
  ];
  for (const [what, edit, msg] of cases) { const d = JSON.parse(JSON.stringify(D)); edit(d); assert.throws(() => phase7Failed(d, { totals: { fail: d.rows.filter(r => r.passed === false).length, rows: d.rows.length } }), msg, what); }
});
