// F-91: the Publications page. Four cards, newest first; the PDFs are the site's own copies; the fourth paper has no
// PDF yet; every number on a card is in that paper's abstract; the papers' three words (proved, tested, assumed) are
// explained in one expander and appear nowhere else at Simple depth.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync, mkdtempSync, rmSync, statSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { paperField, pdfFile, pdfDate, stagePapers, PAPER_IDS } from '../lib/papers.mjs';
import { simpleText, banned, BANNED } from './lib/site-text.mjs';

const SITE = fileURLToPath(new URL('..', import.meta.url)), ROOT = join(SITE, '..');
const page = readFileSync(join(SITE, 'publications', 'index.html'), 'utf8');
const card = id => { const m = new RegExp(`<article class="pub[^"]*" id="${id}"[\\s\\S]*?</article>`).exec(page); assert.ok(m, `no card ${id}`); return m[0]; };
const text = s => s.replace(/<!--[\s\S]*?-->/g, '').replace(/<[^>]+>/g, ' ').replace(/&nbsp;|&#8239;/g, ' ').replace(/\s+/g, ' ');

test('four cards, newest first; papers 1 to 3 carry three facts, the PDF, its date and a citation', () => {
  assert.deepEqual([...page.matchAll(/<article class="pub[^"]*" id="(p\d)"/g)].map(m => m[1]), ['p4', 'p3', 'p2', 'p1']);
  for (const id of ['p3', 'p2', 'p1']) {
    const c = card(id);
    assert.deepEqual([...c.matchAll(/<dt>([^<]+)<\/dt>/g)].map(m => m[1]), ['Asks', 'Found', 'Could not show'], id);
    for (const f of ['main', 'sub', 'pdf', 'version']) assert.ok(c.includes(`<!--@paper:${id}:${f}-->`), `${id}: ${f}`);
    assert.ok(c.includes(`popovertarget="cite-${id}"`), `${id}: no Cite button`);
    assert.match(page, new RegExp(`<div class="pub-cite" popover id="cite-${id}">[\\s\\S]*?<!--@paper:${id}:bibtex-->`), `${id}: no citation`);
    assert.equal((c.match(/<p class="pub-sum">([^<]+)<\/p>/)[1].match(/[.?!](\s|$)/g) || []).length, 2, `${id}: the summary is two sentences`);
  }
});

test('paper 4 is in preparation: its title, two sentences on the question, no PDF and no citation', () => {
  const c = card('p4');
  assert.match(c, /in preparation/); assert.match(c, /Results still to come\./);
  assert.ok(c.includes('<!--@paper:p4:main-->'));
  assert.doesNotMatch(c, /@paper:p4:pdf|popovertarget|\.pdf/);
  assert.doesNotMatch(c, /\bsafe\b/i, 'a place behind a hill is never called safe');
  assert.equal(pdfFile('p4'), null, 'paper/p4 has a PDF now: ask LEAD whether the card may link it');
});

test('every number on a card is in that paper\'s abstract', { skip: !existsSync(join(ROOT, 'paper', 'p1', 'paper.html')) && 'papers not built' }, () => {
  const spelled = { ten: 10, twelve: 12, four: 4 };
  for (const id of ['p3', 'p2', 'p1']) {
    const abstract = text(paperField(id, 'abstract')), facts = text(/<dl class="pub-facts">[\s\S]*?<\/dl>/.exec(card(id))[0]);
    for (const n of facts.match(/\d[\d,.]*\d|\d/g) || []) assert.ok(abstract.includes(n), `${id}: ${n} is not in the abstract`);
    for (const [w] of Object.entries(spelled)) if (new RegExp(`\\b${w}\\b`).test(facts)) assert.match(abstract, new RegExp(`\\b${w}\\b`, 'i'), `${id}: "${w}" is not in the abstract`);
  }
});

test('the papers\' three words are explained in one expander and nowhere else at Simple depth', () => {
  const { plain, explained } = simpleText(page);
  assert.deepEqual(banned(plain), [], 'outside "How to read these papers"');
  for (const w of ['Proved', 'Tested', 'Assumed']) assert.match(explained, new RegExp(`\\b${w}\\b`), w);
  const others = BANNED.filter(re => !['proved', 'tested', 'assumed'].some(w => re.test(w)));
  for (const re of others) assert.doesNotMatch(explained, re);
  assert.equal((page.match(/data-explains-words/g) || []).length, 1);
});

test('the PDFs: the date is read from the file, and staging copies every one', () => {
  const out = mkdtempSync(join(tmpdir(), 'lh-papers-'));
  try {
    const names = stagePapers(out);
    assert.ok(names.length >= 4);
    for (const id of PAPER_IDS) {
      const rel = pdfFile(id); if (!rel) continue;
      const name = rel.split('/').pop();
      assert.equal(statSync(join(out, 'papers', name)).size, statSync(join(ROOT, rel)).size, name);
      assert.match(pdfDate(join(ROOT, rel)), /^\d{1,2} [A-Z][a-z]+ 20\d\d$/);
    }
  } finally { rmSync(out, { recursive: true, force: true }); }
});

const DIST = join(SITE, 'dist');
test('the build: the PDFs are in dist/papers and the page links them with their date', { skip: !existsSync(join(DIST, 'publications', 'index.html')) && 'site not built' }, () => {
  const built = readFileSync(join(DIST, 'publications', 'index.html'), 'utf8');
  for (const id of PAPER_IDS) {
    const rel = pdfFile(id); if (!rel) continue;
    const name = rel.split('/').pop();
    assert.equal(statSync(join(DIST, 'papers', name)).size, statSync(join(ROOT, rel)).size, `${name} in dist is not this checkout's file`);
    assert.match(built, new RegExp(`href="[^"]*papers/${name}"`), name);
    assert.ok(built.includes(`version of ${pdfDate(join(ROOT, rel))}`), `${id}: the version date`);
  }
  assert.doesNotMatch(built, /github\.com\/[^"\s]*\.pdf/);
});
