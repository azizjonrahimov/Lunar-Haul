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
  assert.match(shown, /Our bidding rule did not\. A random free rover was as fast, or a little faster\./);
  assert.match(shown, /sit idle over 99 ?% of the year/);
  assert.match(all, /almost never a queue for a clever rule to sort/);
  // the phase tiles, at Simple depth: the fewest rovers of each size that needs that many
  const tiles = [...page.matchAll(/<li><b>(\d{4})<\/b> <span>([\s\S]*?)<\/span><\/li>/g)].map(m => `${m[1]}: ${text(m[2])}`);
  assert.deepEqual(tiles, ['2028: one of any size', '2031: two of 1,500 kg or one of 2,000 kg', '2035: two of 2,000 kg or one of 4,000 kg']);
  assert.match(all, /We do not know why yet\./);
  assert.doesNotMatch(all, /\bwins?\b/i, 'no word like "wins" for the marketplace');
  assert.deepEqual(banned(plain), []);
  // the limits: in plain words inside Go deeper, all three sentences of the file at Details depth
  assert.match(all, /leave out radio, road closures and darkness/);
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
  assert.equal(t, `In ${D.packs[0].year} one rover of any size is enough. By ${D.packs[2].year} it takes ${W[row('MB-3', 2000)]} of 2,000 kg. NASA plans ${W[D.packs[2].vehicles]}. Our runs leave out radio, road closures and darkness.`);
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
  bad(d => { d.dispatch.pairs.find(p => p.pack === 'MB-2' && p.b === 'random').reading = 'lower'; }, /ahead of random allocation/);
  bad(d => { d.dispatch.pairs.find(p => p.pack === 'MB-1' && p.b === 'inhouse').reading = 'no difference shown'; }, /owners alone in every phase/);
  bad(d => { for (const p of d.dispatch.pairs) if (p.b === 'random') p.reading = 'no difference shown'; }, /a little faster/);
  bad(d => { d.fleet.how_many_haulers.rows.find(r => r.pack === 'MB-1' && r.payload_kg === 800).haulers = 2; }, /Phase 1/);
  bad(d => { d.packs[2].vehicles = 8; }, /about twice/);
  bad(d => { d.fleet.how_many_haulers.rows.find(r => r.pack === 'MB-2' && r.payload_kg === 800).set_aside_share = null; }, /set-aside share/);
  bad(d => { d.limits = ['nothing here']; }, /limits/);
  bad(d => { d.version = 2; }, /version 1/);
});

test('the build: the three pages carry it', { skip: !existsSync(join(DIST, 'moon-base', 'index.html')) && 'site not built' }, () => {
  const page = p => readFileSync(join(DIST, p, 'index.html'), 'utf8');
  assert.match(page('moon-base'), /<table class="mb-need"/);
  assert.match(page('findings'), /NASA plans <span class="num"/);
  assert.match(page('dispatch'), /class="d-honest"/);
});
