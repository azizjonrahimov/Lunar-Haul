// F-102: the Phase 7 checks (results/vv_phase7.json, lunarsim/vv7.py, B-130) on the checks page, beside the earlier
// ones: read with the same reader and their own groups, staged by prepare-data, loaded by the "All checks" list, and
// counted in the page's "did not pass" line.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { read, COMPONENTS, COMPONENTS_6, COMPONENTS_7 } from '../src/verify/phase5.js';
import { approachText } from '../lib/pages.mjs';

const R = p => new URL(`../../${p}`, import.meta.url), S = p => new URL(`../${p}`, import.meta.url);
const J = p => JSON.parse(readFileSync(R(p), 'utf8'));
const has = existsSync(R('results/vv_phase7.json'));

test('Phase 7 checks: every row reads, in its own groups, and the summary agrees', { skip: !has && 'vv_phase7 missing' }, () => {
  const D = J('results/vv_phase7.json'), doc = read(D, COMPONENTS_7);
  assert.ok(doc.ok, doc.error);
  assert.deepEqual(doc.groups.map(g => g.id), ['J', 'D', 'S', 'T', 'C', 'M', 'N']);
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
