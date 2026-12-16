// Phase 8, the correction of 13 December 2026 (lib/correction.mjs): the corrected sentences are built from
// results/E73_corrected_readings.json, every number carries its source, and each sentence has a guard that stops the
// build when the file no longer fits the words. The published sentences stay on the page under the note.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { corrected, fix, DATE } from '../lib/correction.mjs';
import { mbRuns } from '../lib/pages.mjs';
import { simpleText, words, sentences, banned } from './lib/site-text.mjs';

const ROOT = join(import.meta.dirname, '..', '..'), FILE = join(ROOT, 'results', 'E73_corrected_readings.json');
const skip = !existsSync(FILE) && 'results/E73_corrected_readings.json is not there (tools/phase8/run_e73.py)';
const copy = () => JSON.parse(readFileSync(FILE, 'utf8'));

test('the corrected sentences say what the correction run found', { skip }, () => {
  const R = corrected(), D = R.D;
  assert.equal(R.mkWins, 1); assert.equal(R.rdWins, 1);
  assert.equal(fix('mb-bullet'), '<b>Our bidding rule mostly did not.</b> It beat a random free rover in one phase of three, until the base got far busier.');
  assert.equal(fix('dispatch'), 'Our bidding beat a random free rover in one phase of three, and lost in one.');
  const note = fix('mb-note', '/x/');
  assert.ok(note.includes(`Set right on ${DATE}`));
  // each number of the note is the file's, to the digit shown
  const one = v => v.toLocaleString('en-GB', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
  for (const v of [D.packs['MB-1'].rev8.pairs.marketplace_minus_random.diff, -D.packs['MB-2'].rev8.pairs.marketplace_minus_random.diff, -D.ladder.rev8.rows['128'].marketplace_minus_random_h.diff])
    assert.ok(note.includes(`<span class="v">${one(v)}</span>`), `the note shows ${one(v)}`);
  for (const m of note.matchAll(/<span class="num"([^>]*)>/g)) assert.match(m[1], /data-kind="Modelled"[^>]*data-src="results\/E7[13][^"]{20,}"/, 'a number of the note without its source');
  assert.match(note, /href="\/x\/intelligence\/"/);
  assert.match(fix('pub', '/x/'), /href="\/x\/moon-base\/#set-right"/);
  assert.throws(() => fix('nope'), /no such key/);
});

test('the note keeps the page rules: short plain sentences, no code names outside Details depth', { skip }, () => {
  const { all, plain } = simpleText(`<main><div class="deeper-body">${fix('mb-note')}</div>${fix('pub')}<p>${fix('dispatch')}</p><ul><li>${fix('mb-bullet')}</li></ul></main>`);
  for (const s of sentences(all)) assert.ok(words(s).length <= 20, `a sentence of ${words(s).length} words: "${s}"`);
  assert.deepEqual(banned(plain), []);
});

test('the published sentences stay on The Moon Base page, under the note', { skip }, () => {
  const { all } = simpleText(`<main>${mbRuns('moonbase')}</main>`);
  // E78 (16 Dec 2026): the stored runs are on the corrected engine, so the page's own sentences are the corrected ones;
  // the published sentence is gone from the page and the note, after them, says so
  assert.ok(!all.includes("At NASA's own cargo, the random pick was a little faster."), 'the as-published sentence is no longer the page\'s');
  assert.ok(all.includes("At NASA's own cargo, we could show no difference."), 'the corrected sentence');
  assert.ok(all.indexOf('Set right on') > all.indexOf("At NASA's own cargo, we could show no difference."), 'the note comes after it');
  assert.ok(all.includes('the tables and sentences above this note are from the simulator as set right'));
});

test('each corrected sentence has a guard', { skip }, () => {
  const bad = (change, re) => { const d = copy(); change(d); assert.throws(() => corrected(d), re); };
  bad(d => { d.checks.rev7_against_stored_E70_max_abs_h = 0.01; }, /as-published arm no longer gives the stored/);
  bad(d => { d.packs['MB-2'].rev8.pairs.marketplace_minus_random.reading = 'no difference shown'; }, /three phases no longer read/);
  bad(d => { d.packs['MB-1'].rev8.pairs.marketplace_minus_inhouse.reading = 'no difference shown'; }, /sharing is no longer ahead/);
  bad(d => { d.ladder.rev8.rows['1'].reading = 'random faster'; }, /a difference now shows at NASA's own cargo/);
  bad(d => { d.ladder.rev8.crossover_m = 64; }, /no longer pulls ahead at 128 times/);
  bad(d => { d.ladder.rev8.random_ahead_at = [16]; }, /no longer ahead at 4, 16 and 32 times/);
  bad(d => { d.ladder.rev8.rows['32'].marketplace_minus_random_h.diff = 1.4; }, /about half an hour/);
  bad(d => { d.ladder.rev8.busy_pct_at_crossover = 12; }, /about a third of the year/);
  bad(d => { d.ladder.rev8.first_rung_that_cannot_keep_up = 128; }, /256 times is no longer/);
  assert.doesNotThrow(() => corrected(copy()));
});
