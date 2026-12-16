// The correction of 13 December 2026 on the site (Phase 8). The engine's accounting was set right (lunarsim/p8.py) and
// the two experiments behind "our bidding rule against a random free rover" were run again on it, read by their own
// rules (results/E73_corrected_readings.json, tools/phase8/run_e73.py). Three of the page's sentences no longer hold as
// they stood. This module writes their corrected form and a dated note; like the sentences they correct, each has a
// guard that stops the build when the results file no longer fits the words. <!--@fix:key--> in a page calls fix(key).
// Nothing is typed: every number is read from the file and carries it as its source.
// Since Phase 10 (16 December 2026, E78) the stored results of E63 and E70 are themselves on the corrected engine, so the
// page's tables and sentences built from them agree with the corrected arm (pages.mjs checks that they do).
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { num, esc } from '../src/components/num.js';

const ROOT = join(import.meta.dirname, '..', '..');
const REL = 'results/E73_corrected_readings.json', E71 = 'results/E71_bug_impact.json';
const COUNT = ['no', 'one', 'two', 'three'];
export const DATE = '13 December 2026';
export const DATE10 = '16 December 2026';   // Phase 10 (E78): the stored results were rerun on the corrected engine

export function corrected(given = null) {   // given: the file's object, for the tests of the guards
  const p = join(ROOT, ...REL.split('/'));
  if (!given && !existsSync(p)) return null;
  const D = given || JSON.parse(readFileSync(p, 'utf8'));
  const bad = m => { throw new Error(`correction (13 December 2026): rewrite the corrected sentences: ${m}`); };
  if (D.experiment !== 'E73') bad(`${REL} is not E73`);
  const C = D.checks || {};
  if (!(C.rev7_against_stored_E70_max_abs_h < 1e-9 && C.rev7_crossover_equals_stored && C.rev7_rungs_read_equal_stored && C.rev7_against_site_file_E63_within_rounding))
    bad('the as-published arm no longer gives the stored E63 and E70 numbers, so the corrected arm cannot be set beside them');
  const packs = ['MB-1', 'MB-2', 'MB-3'], P = k => D.packs[k].rev8.pairs, r8 = D.ladder.rev8, r7 = D.ladder.rev7;
  const reading = k => P(k).marketplace_minus_random.reading;
  // the guards: what the corrected sentences say
  if (!packs.every(k => P(k).marketplace_minus_inhouse.reading === 'marketplace faster')) bad('sharing is no longer ahead of owners alone in every phase');
  if (!(reading('MB-1') === 'random faster' && reading('MB-2') === 'marketplace faster' && reading('MB-3') === 'no difference shown'))
    bad(`the three phases no longer read "random faster, ours faster, no difference" (now ${packs.map(reading).join(', ')})`);
  if (r8.rows['1'].reading !== 'no difference shown') bad("a difference now shows at NASA's own cargo");
  if (!(r8.crossover_m === 128 && r7.crossover_m === 128)) bad('the bidding rule no longer pulls ahead at 128 times on both engines');
  if (r8.random_ahead_at.join() !== '4,16,32') bad(`the random pick is no longer ahead at 4, 16 and 32 times (now ${r8.random_ahead_at.join(', ') || 'nowhere'})`);
  if (!(r8.first_rung_that_cannot_keep_up === 256 && r8.rungs_not_read.join() === '256')) bad('256 times is no longer the one load neither rule can carry');
  if (!(r8.busy_pct_at_crossover >= 28 && r8.busy_pct_at_crossover <= 38)) bad('the rovers are no longer busy about a third of the year at 128 times');
  const small = r8.random_ahead_at.map(m => r8.rows[String(m)].marketplace_minus_random_h.diff);
  if (!(Math.min(...small) > 0.3 && Math.max(...small) < 0.7)) bad('the random pick\'s lead at 4, 16 and 32 times is no longer "about half an hour"');
  const mkWins = packs.filter(k => reading(k) === 'marketplace faster').length, rdWins = packs.filter(k => reading(k) === 'random faster').length;
  const e71 = existsSync(join(ROOT, ...E71.split('/'))) ? JSON.parse(readFileSync(join(ROOT, ...E71.split('/')), 'utf8')) : null;
  return { D, packs, P, r7, r8, mkWins, rdWins, fixes: e71 ? Object.keys(e71.fix_summary).length : null };
}

const n = (value, key, unit = 'h', digits = 1) => num({ value, unit, flag: 'Modelled', digits, source: `${REL}: ${key} (the simulator with its accounting set right, 30 years paired; tools/phase8/run_e73.py)` });
const iv = p => `95 % interval ${p.lo.toFixed(2)} to ${p.hi.toFixed(2)} h`;

export function fix(key, base = '/') {
  const R = corrected();
  // the two sentences this correction replaces, as they stood (shown if the correction run is not in the repository)
  const OLD = { 'mb-bullet': '<b>Our bidding rule did not.</b> A random free rover was as fast or faster, until we made the base far busier.',
    dispatch: 'Our bidding did no better than handing each job to a random free rover.' };
  if (!R) return OLD[key] ?? '';
  const { P, r8, mkWins, rdWins } = R, m1 = P('MB-1').marketplace_minus_random, m2 = P('MB-2').marketplace_minus_random, m3 = P('MB-3').marketplace_minus_random;
  const top = r8.rows['128'].marketplace_minus_random_h;
  switch (key) {
    // The Moon Base, the second of the three bullets (it said: "A random free rover was as fast or faster ...")
    case 'mb-bullet': return `<b>Our bidding rule mostly did not.</b> It beat a random free rover in ${COUNT[mkWins]} phase of three, until the base got far busier.`;
    // Cargo Dispatch, the honest line (it said: "Our bidding did no better than handing each job to a random free rover.")
    case 'dispatch': return `Our bidding beat a random free rover in ${COUNT[mkWins]} phase of three, and lost in ${COUNT[rdWins]}.`;
    // The Moon Base, a dated note under "A much busier base"
    case 'mb-note': return `<div class="didnt mb-fix" id="set-right">
        <h3>Set right on ${DATE}</h3>
        <p>We found ${R.fixes ? `${num({ value: R.fixes, digits: 0, flag: 'Modelled', source: `${E71}: fix_summary (the corrections of lunarsim/p8.py)` })} ` : ''}mistakes in how the simulator kept its books. We ran these years again. <a href="${base}intelligence/">What was wrong</a></p>
        <p>Sharing still helps in every phase.</p>
        <p>Our rule against the random pick now reads phase by phase. In Phase 1 the random pick is still faster, by ${n(m1.diff, `packs.MB-1.rev8.pairs.marketplace_minus_random (${iv(m1)})`)}.</p>
        <p>In Phase 2 our rule is now faster, by ${n(-m2.diff, `packs.MB-2.rev8.pairs.marketplace_minus_random, as hours saved (${iv(m2)})`)}. In Phase 3 no difference shows.</p>
        <p>On the busier base, no difference shows at NASA's own cargo now. The random pick leads by about half an hour at 4, 16 and 32 times.</p>
        <p>Our rule still pulls ahead at 128 times, by ${n(-top.diff, `ladder.rev8.rows.128.marketplace_minus_random_h, as hours saved (${iv(top)})`)}. At 256 times neither rule keeps up.</p>
        <p>Since ${DATE10} the tables and sentences above this note are from the simulator as set right. We ran every other affected experiment again and made it the default.</p>
        <p class="details-only small">Marketplace minus random allocation, delay of urgent cargo, paired by seed, as published and set right: Phase 3 ${esc(R.D.packs['MB-3'].rev7.pairs.marketplace_minus_random.diff.toFixed(2))} h and ${esc(m3.diff.toFixed(2))} h (${iv(m3)}). Ladder, set right: ${Object.entries(r8.rows).map(([m, r]) => `${m} times ${r.marketplace_minus_random_h.diff.toFixed(2)} h (${r.reading})`).join('; ')}. The as-published arm of the same run gives the stored results to ${R.D.checks.rev7_against_stored_E70_max_abs_h.toExponential(0)} h. Source: ${REL}; the notice for the papers is paper/CORRECTION_2026-12-13.md.</p>
      </div>`;
    // Publications, the "What changed" box
    case 'pub': return `<p>On ${DATE} we set right mistakes in the simulator's book-keeping. One finding of papers 1 and 3 changes. <a href="${base}moon-base/#set-right">What changed</a></p>`;
    default: throw new Error(`<!--@fix:${key}-->: no such key`);
  }
}
