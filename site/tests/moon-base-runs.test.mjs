// F-96: what the Moon Base runs found (E63, E64), from BACKEND's data/site/moon_base_runs.json. The Findings card
// "How many cargo rovers the Moon Base needs", The Moon Base page (the table of rovers needed, counting a fleet only when
// nothing is left behind) and one honest line on Dispatch. Every number is the file's; the finding against our own
// marketplace stays visible at Simple depth; the guards stop the build when the file no longer fits the words.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { moonBaseRuns, mbRuns, fleetCard, findings } from '../lib/pages.mjs';
import { simpleText, banned } from './lib/site-text.mjs';

const SITE = fileURLToPath(new URL('..', import.meta.url)), ROOT = join(SITE, '..'), DIST = join(SITE, 'dist');
const D = JSON.parse(readFileSync(join(ROOT, 'data', 'site', 'moon_base_runs.json'), 'utf8'));
const text = h => h.replace(/<span class="details-only[^"]*">[^<]*<\/span>/g, '').replace(/<span class="u">/g, ' ').replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim();
const cells = h => [...h.matchAll(/<td[^>]*>([\s\S]*?)<\/td>/g)].map(m => text(m[1]));
const clone = () => JSON.parse(JSON.stringify(D));

test('the table of rovers needed is the file\'s, row by row; "never" exactly where no fleet lifts everything', () => {
  const h = mbRuns('moonbase'), table = /<table class="mb-need"[\s\S]*?<\/table>/.exec(h)[0];
  const want = D.fleet.payloads_kg.flatMap(kg => D.packs.map(p => { const r = D.fleet.how_many_haulers.rows.find(x => x.pack === p.id && x.payload_kg === kg); return r.haulers === null ? 'never' : String(r.haulers); }));
  assert.deepEqual(cells(table), want);
  for (const r of D.fleet.how_many_haulers.rows.filter(x => x.haulers === null)) assert.ok(table.includes(`(${Math.round(100 * r.set_aside_share)} % too heavy)`), `${r.pack} ${r.payload_kg} kg: its share, at Details depth`);
  for (const p of D.packs) assert.ok(table.includes(`Phase ${p.phase}<span class="mb-yr">${p.year}</span>`));
  assert.match(h, /A fleet counts only if it moves every item\./);
});

test('the finding against our own marketplace is said plainly at Simple depth, with the reason and "we do not know why yet"', () => {
  const page = `<main>${mbRuns('moonbase')}</main>`, { shown, all, plain } = simpleText(page);
  // Phase 8, the correction of 13 December 2026: on the simulator set right the marketplace is faster than a random free
  // rover in one phase of three (results/E73_corrected_readings.json; lib/correction.mjs). Before: "Our bidding rule did
  // not. A random free rover was as fast or faster, until we made the base far busier." (F-114)
  assert.match(shown, /Our bidding rule mostly did not\. It beat a random free rover in one phase of three, until the base got far busier\./);
  assert.match(all, /Set right on 13 December 2026/);
  // Phase 10 (E78, 16 December 2026): the stored runs are on the corrected engine
  assert.match(all, /the tables and sentences above this note are from the simulator as set right/);
  assert.match(all, /sit idle over 99 ?% of the year/);   // F-108: inside Go deeper now, to make room for the night rule
  assert.match(all, /almost never a queue for a clever rule to sort/);
  // the phase tiles, at Simple depth: the fewest rovers of each size that needs that many
  const tiles = [...page.matchAll(/<li><b>(\d{4})<\/b> <span>([\s\S]*?)<\/span><\/li>/g)].map(m => `${m[1]}: ${text(m[2])}`);
  assert.deepEqual(tiles, ['2028: one of any size', '2031: two of 1,500 kg or one of 2,000 kg', '2035: two of 2,000 kg or one of 4,000 kg']);
  assert.match(all, /We do not know why yet\./);
  assert.doesNotMatch(all, /\bwins?\b/i, 'no word like "wins" for the marketplace');
  assert.deepEqual(banned(plain), []);
  // the limits: in plain words inside Go deeper, all three sentences of the file at Details depth
  assert.match(all, /These runs leave out radio, road rules, landing closures and shadow that differs from place to place\. They do have night, one for the whole base\./);   // F-109
  assert.doesNotMatch(all, /leave out[^.]*dark/i, 'night is in the runs');
  for (const s of D.limits) assert.ok(page.includes(s.replace(/&/g, '&amp;').replace(/'/g, '&#39;').replace(/"/g, '&quot;')), `limit at Details depth: ${s.slice(0, 40)}`);
  // the waits: the file's means for in-house, random and the marketplace in every phase
  const wait = cells(/<table class="mb-wait"[\s\S]*?<\/table>/.exec(page)[0]);
  const want = ['inhouse', 'random', 'marketplace'].flatMap(rule => D.packs.map(p => `${D.dispatch.cells.find(c => c.pack === p.id && c.rule === rule).urgent_delay_h.mean.toFixed(1)} h`));
  assert.deepEqual(wait, want);
});

test('the Findings card says the counts in words, each opening its source; Dispatch gets one line', () => {
  const card = fleetCard(), t = text(card);
  const row = (pack, kg) => D.fleet.how_many_haulers.rows.find(r => r.pack === pack && r.payload_kg === kg).haulers;
  const W = ['no', 'one', 'two', 'three', 'four'];
  assert.equal(t, `In ${D.packs[0].year} one rover of any size is enough. By ${D.packs[2].year} it takes ${W[row('MB-3', 2000)]} of 2,000 kg. NASA plans ${W[D.packs[2].vehicles]}. Our runs leave out radio, road rules, landing closures and local shadows.`);   // F-109: night is in the runs
  assert.equal((card.match(/data-src="/g) || []).length, 4, 'every count and size has its source');
  const f = findings('/');
  assert.match(f, /How many cargo rovers the Moon Base needs<\/h3><p>In /);
  assert.doesNotMatch(f, /We are running this study now/);
  assert.match(f, /href="\/moon-base\/">The Moon Base</);
  assert.match(mbRuns('dispatch', '/b/'), /the rule matters little[\s\S]*Sharing the rovers is what matters\. <a href="\/b\/moon-base\/">/);
  assert.throws(() => mbRuns('nope'), /no key/);
});

test('the guards: a file that no longer fits the words stops the build', () => {
  assert.doesNotThrow(() => moonBaseRuns(clone()));
  const bad = (f, re) => { const d = clone(); f(d); assert.throws(() => moonBaseRuns(d), re); };
  // E78: the stored runs are on the corrected engine and must read as E73's corrected arm against random allocation
  bad(d => { d.dispatch.pairs.find(p => p.pack === 'MB-2' && p.b === 'random').reading = 'higher'; }, /corrected E73 arm against random allocation/);
  bad(d => { d.dispatch.pairs.find(p => p.pack === 'MB-1' && p.b === 'inhouse').reading = 'no difference shown'; }, /owners alone in every phase/);
  bad(d => { for (const p of d.dispatch.pairs) if (p.b === 'random') p.reading = 'no difference shown'; }, /corrected E73 arm against random allocation/);
  bad(d => { d.descriptions_not_tests.marketplace_parts.rows.find(r => r.pack === 'MB-1').minus_random_h.reading = 'no difference shown'; }, /None of them explains that gap/);
  bad(d => { d.fleet.how_many_haulers.rows.find(r => r.pack === 'MB-1' && r.payload_kg === 800).haulers = 2; }, /Phase 1/);
  bad(d => { d.packs[2].vehicles = 8; }, /about twice/);
  bad(d => { d.fleet.how_many_haulers.rows.find(r => r.pack === 'MB-2' && r.payload_kg === 800).set_aside_share = null; }, /set-aside share/);
  bad(d => { d.limits = ['nothing here']; }, /limits/);
  bad(d => { d.limits[2] = d.limits[2].replace('The night is on', 'The night is off'); }, /limits/);   // F-109
  bad(d => { d.limits[2] = d.limits[2].replace('only the marketplace', 'every rule'); }, /limits/);
  bad(d => { d.limits[2] = d.limits[2].replace('and shadow by place are off', 'are off'); }, /limits/);
  bad(d => { d.version = 2; }, /version 1/);
});

// F-108: E65, the rule against ending a job after dark (safe_return): said at Simple depth in one line, the four points
// inside Go deeper, each number the file's, no "lost", short sentences, no banned word; each sentence has a guard
const SR = D.safe_return, sum = (list, f) => list.reduce((n, r) => n + f(r), 0);
test('the night rule: one line at Simple depth, four points inside Go deeper, every number from safe_return', () => {
  const page = `<main>${mbRuns('moonbase')}</main>`, T = simpleText(page), [shown, all, plain] = [T.shown, T.all, T.plain].map(x => x.replace(/\s+/g, ' '));
  assert.match(shown, /Our rule for the dark did not pass\. After a breakdown, rovers were still caught out for one night\./);   // F-114: two words shorter
  const more = SR.strandings.seeds_31_to_1030.rows, chk = SR.marketplace_night_check.rows, cost = SR.repair_allowance.rows.map(r => Math.round(r.cost_pct.mean));
  const n = v => v.toLocaleString('en-US');
  assert.ok(all.includes('It did not pass our own test.'));
  assert.ok(all.includes(`In ${n(sum(more, r => r.seeds))} years played out in the computer, rovers were still caught out ${sum(more, r => r.with_the_rule.strandings)} times, each for one night.`), all);
  assert.ok(all.includes('Each time the rover had broken down and needed a repair.'));
  assert.ok(all.includes(`Without it, rovers were caught out ${sum(chk, r => r.without_the_check.strandings)} times in ${sum(chk, r => r.without_minus_with_h.seeds)} years; with it, ${sum(chk, r => r.with_the_check.strandings)}.`), all);
  assert.ok(all.replace(/ ?% /g, ' % ').includes(`But urgent cargo then waits ${Math.min(...cost)} to ${Math.max(...cost)} % longer.`), all);
  assert.doesNotMatch(all, /\blost\b/i, 'caught out by night for one night, not lost');
  assert.deepEqual(banned(plain), []);
  const night = all.slice(all.indexOf('The rule for the dark') + 'The rule for the dark'.length, all.indexOf('These runs leave out')).trim();
  for (const s of night.split(/(?<=[.?!])\s+/)) assert.ok(s.split(/\s+/).length <= 20, `over 20 words: ${s}`);
  for (const s of [SR.h22.plain, SR.strandings.plain]) assert.ok(page.includes(s.replace(/'/g, '&#39;')), `at Details depth: ${s.slice(0, 40)}`);
});

test('the night rule guards: a file that no longer fits the words stops the build', () => {
  const bad = (f, re) => { const d = clone(); f(d.safe_return); assert.throws(() => moonBaseRuns(d), re); };
  bad(S => { S.h22.verdict = 'supported'; }, /verdict/);
  bad(S => { S.stranding = S.stranding.replace('No vehicle and no cargo is lost', 'Cargo is lost'); }, /one night with nothing lost/);
  bad(S => { S.strandings.every_stranding_left_had_a_repair = false; }, /had a repair/);
  bad(S => { const r = S.strandings.seeds_31_to_1030.rows[1].with_the_rule; r.with_a_repair--; r.without_a_repair++; }, /had a repair/);
  bad(S => { for (const r of S.marketplace_night_check.rows) r.with_the_check.strandings = r.without_the_check.strandings; }, /prevents most/);
  bad(S => { S.marketplace_night_check.rows[2].without_minus_with_h.reading = 'higher'; }, /difference in the wait/);
  bad(S => { S.repair_allowance.rows[0].with_the_allowance.strandings = 1; }, /prevents the rest/);
  bad(S => { S.repair_allowance.rows[0].cost_pct = { mean: 2, lo: -1, hi: 5 }; }, /much slower/);
  bad(S => { S.repair_allowance.rows.pop(); }, /no row MB-3/);
  bad(S => { delete S.marketplace_night_check; }, /./);
  const d = clone(); delete d.safe_return; assert.throws(() => moonBaseRuns(d), /no block safe_return/);
});

// F-114: E70, the base given more and more cargo (load_ladder): one clause at Simple depth, six points inside Go deeper,
// each number the file's, the extra cargo said to be our test, short sentences, no banned word; each sentence has a guard
const LL = D.load_ladder;
test('the busier base: one clause at Simple depth, six points inside Go deeper, every number from load_ladder', () => {
  const page = `<main>${mbRuns('moonbase')}</main>`, T = simpleText(page), [shown, all, plain] = [T.shown, T.all, T.plain].map(x => x.replace(/\s+/g, ' ').replace(/ ?% /g, ' % '));
  const X = LL.crossover, top = Math.max(...LL.rows.map(r => r.m)), d = LL.rows.find(r => r.m === X.m).marketplace_minus_random_h;
  assert.ok(!shown.includes('A much busier base'), 'the six points are inside Go deeper');
  assert.ok(all.includes(`We gave the base more and more cargo, up to ${top} times what NASA plans. The extra cargo is our test, not NASA's plan.`), all);
  // E78: on the corrected engine no difference at NASA's cargo; below the crossover the random pick leads on some rungs
  const ahead = LL.rows.filter(r => r.m > 1 && r.m < X.m && r.marketplace_minus_random_h.reading === 'higher').map(r => r.m);
  const list = xs => (xs.length > 1 ? `${xs.slice(0, -1).join(', ')} and ${xs[xs.length - 1]}` : `${xs[0]}`);
  assert.ok(all.includes(`At NASA's own cargo, we could show no difference. Up to ${X.located_between[0]} times the cargo, the random pick was a little faster at ${list(ahead)} times.`), all);
  assert.ok(all.includes('There it led by about half an hour. At the other rungs we could show no difference.'));
  assert.ok(all.includes(`Ours pulled ahead at ${X.m} times, when the rovers were busy about a third of the year (${Math.round(X.busy_pct.marketplace.mean)}%). Even then, urgent cargo waited only ${(-d.diff).toFixed(1)}h less.`), all);
  assert.ok(all.includes(`At ${top} times, the rovers could not keep up under either rule.`));
  assert.ok(all.includes("So at NASA's real cargo, sharing the rovers matters and our bidding rule does not."));
  assert.deepEqual(banned(plain), []);
  const busy = all.slice(all.indexOf('A much busier base') + 'A much busier base'.length, all.indexOf('These runs leave out')).trim();
  for (const s of busy.split(/(?<=[.?!])\s+/)) assert.ok(s.split(/\s+/).length <= 20, `over 20 words: ${s}`);
  for (const s of [LL.plain, X.sentence]) assert.ok(page.includes(s.replace(/'/g, '&#39;')), `at Details depth: ${s.slice(0, 40)}`);
  assert.ok((page.match(/load_ladder/g) || []).length >= 6, 'every number opens its source');
});

test('the busier-base guards: a file that no longer fits the words stops the build', () => {
  assert.doesNotThrow(() => moonBaseRuns(clone()));
  const bad = (f, re) => { const d = clone(); f(d.load_ladder); assert.throws(() => moonBaseRuns(d), re); };
  const at = (B, m) => B.rows.find(r => r.m === m);
  bad(B => { at(B, 1).marketplace_minus_random_h.reading = 'higher'; }, /a difference now shows at NASA/);
  bad(B => { at(B, 32).marketplace_minus_random_h.reading = 'lower'; }, /our rule is now ahead below/);
  bad(B => { for (const r of B.rows) if (r.m > 1 && r.m < B.crossover.m) r.marketplace_minus_random_h.reading = 'no difference shown'; }, /no longer ahead by about half an hour/);
  bad(B => { at(B, 128).marketplace_minus_random_h.diff = -2.5; }, /under two hours/);
  bad(B => { at(B, 128).marketplace_minus_random_h.reading = 'no difference shown'; }, /under two hours/);
  bad(B => { B.crossover.busy_pct.marketplace.mean = 55; }, /about a third/);
  bad(B => { B.crossover.m = null; }, /far busier/);
  bad(B => { B.crossover.located_between = [32, 128]; }, /far busier/);
  bad(B => { B.crossover.first_rung_that_cannot_keep_up.random = null; }, /neither rule keeps up/);
  bad(B => { B.crossover.is_the_highest_rung_read = false; }, /neither rule keeps up/);
  bad(B => { at(B, 1).inhouse.cannot_keep_up = false; }, /own rovers now keep up/);
  bad(B => { B.not_nasas_plan = ''; }, /not NASA's plan/);
  const d = clone(); delete d.load_ladder; assert.throws(() => moonBaseRuns(d), /no block load_ladder/);
});

test('the build: the three pages carry it', { skip: !existsSync(join(DIST, 'moon-base', 'index.html')) && 'site not built' }, () => {
  const page = p => readFileSync(join(DIST, p, 'index.html'), 'utf8');
  assert.match(page('moon-base'), /<table class="mb-need"/);
  assert.match(page('findings'), /NASA plans <span class="num"/);
  assert.match(page('dispatch'), /class="d-honest"/);
});
