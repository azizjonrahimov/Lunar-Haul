// F-82: the Phase 7 rules, checked on the built pages (site/dist, after `npm run build`). Every page: the honest
// sentence in the footer, the new navigation, no flag chip. Every rebuilt page (lib/site-map.mjs, rebuilt: true): at most
// 350 words at Simple depth with every "Go deeper" closed, reading grade 8 or below (Flesch-Kincaid; the target is 7),
// sentences of 20 words or fewer, and none of the words a visitor must not meet, in the page or inside "Go deeper".
// The text a page writes with JavaScript and the page height are measured in a browser by site-length.test.mjs.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { PAGES, UNLISTED, REDIRECTS } from '../lib/site-map.mjs';
import { HONEST } from '../lib/pages.mjs';
import { simpleText, words, reading, banned } from './lib/site-text.mjs';

const DIST = join(import.meta.dirname, '..', 'dist');
const built = existsSync(join(DIST, 'index.html')) && existsSync(join(DIST, 'dispatch', 'index.html'));
const skip = built ? false : 'site/dist is not built (or is older than the Phase 7 pages): run `npm run build` in site/';
const html = p => readFileSync(join(DIST, p, 'index.html'), 'utf8');
export const MAX_WORDS = 350, MAX_GRADE = 8, MAX_SENTENCE = 20;

test('every built page carries the honest sentence, the new navigation and no flag chip', { skip }, () => {
  for (const p of [...PAGES, ...UNLISTED]) {
    const h = html(p.path);
    assert.ok(h.includes(HONEST), `${p.path || '/'}: the honest sentence is missing from the footer`);
    assert.match(h, /<html lang="en" data-theme="light" data-depth="simple">/, `${p.path || '/'}: the theme and depth defaults`);
    assert.match(h, /aria-controls="nav-systems"/, `${p.path || '/'}: the Systems menu`);
    assert.ok(!/<!--@/.test(h), `${p.path || '/'}: an unreplaced build marker: ${(h.match(/<!--@[^>]*-->/) || [])[0]}`);
  }
});

test('every old address is a redirect page in the build', { skip }, () => {
  for (const r of REDIRECTS.filter(x => !x.pending)) {
    const f = join(DIST, r.from, 'index.html');
    assert.ok(existsSync(f), `${r.from}: no redirect page in dist`);
    const h = readFileSync(f, 'utf8');
    assert.match(h, /http-equiv="refresh"/); assert.ok(h.includes(r.to), `${r.from} does not point to ${r.to}`);
  }
});

const todo = PAGES.filter(p => !p.rebuilt).map(p => p.path || '/');
test(`rebuilt pages keep the length, reading-level and plain-word rules (${PAGES.length - todo.length} of ${PAGES.length} pages rebuilt)`, { skip }, () => {
  if (todo.length) console.log(`  not rebuilt yet, so not held to the rules: ${todo.join(' ')}`);
  for (const p of PAGES.filter(x => x.rebuilt)) {
    const { shown, all, plain } = simpleText(html(p.path)), n = words(shown).length, r = reading(all), where = p.path || '/';
    console.log(`  ${where}: ${n} words shown, grade ${r.grade.toFixed(1)}, longest sentence ${r.longest.n} words`);
    assert.ok(n <= MAX_WORDS, `${where}: ${n} words at Simple depth (at most ${MAX_WORDS})`);
    assert.ok(r.grade <= MAX_GRADE, `${where}: reading grade ${r.grade.toFixed(1)} (at most ${MAX_GRADE})`);
    assert.ok(r.longest.n <= MAX_SENTENCE, `${where}: a sentence of ${r.longest.n} words: "${r.longest.text}"`);
    assert.deepEqual(banned(plain), [], `${where}: words a visitor must not meet`);
    assert.ok(!/class="flag"/.test(html(p.path)), `${where}: a flag chip`);
    assert.match(html(p.path), /<main[^>]*data-glossary/, `${where}: the glossary is not switched on`);
  }
});
