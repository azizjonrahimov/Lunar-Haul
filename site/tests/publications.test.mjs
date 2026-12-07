// F-91: the Publications page. Four cards, newest first; the PDFs are the site's own copies; the fourth paper has its
// extended report and citation like the others (F-105; it was an article only, F-100); every number on cards 1 to 3 is in
// that paper's abstract (card 4's wall heights are the data file's, rounded: landing-runs and the test below); the papers'
// three words (proved, tested, assumed) are explained in one expander and appear nowhere else at Simple depth.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync, mkdtempSync, rmSync, statSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { paperField, pdfFile, pdfDate, stagePapers, PAPER_IDS, ARTICLE_IDS, ARTICLE_ONLY, articleFile, articleFigures, paperFigures } from '../lib/papers.mjs';
import { simpleText, banned, BANNED } from './lib/site-text.mjs';

const SITE = fileURLToPath(new URL('..', import.meta.url)), ROOT = join(SITE, '..');
const page = readFileSync(join(SITE, 'publications', 'index.html'), 'utf8');
const card = id => { const m = new RegExp(`<article class="pub[^"]*" id="${id}"[\\s\\S]*?</article>`).exec(page); assert.ok(m, `no card ${id}`); return m[0]; };
const text = s => s.replace(/<!--[\s\S]*?-->/g, '').replace(/<[^>]+>/g, ' ').replace(/&nbsp;|&#8239;/g, ' ').replace(/\s+/g, ' ');

test('four cards, newest first; each carries three facts, the PDF, its date and a citation', () => {
  assert.deepEqual([...page.matchAll(/<article class="pub[^"]*" id="(p\d)"/g)].map(m => m[1]), ['p4', 'p3', 'p2', 'p1']);
  for (const id of ['p4', 'p3', 'p2', 'p1']) {
    const c = card(id);
    assert.deepEqual([...c.matchAll(/<dt>([^<]+)<\/dt>/g)].map(m => m[1]), ['Asks', 'Found', 'Could not show'], id);
    for (const f of ['main', 'sub', 'pdf', 'version']) assert.ok(c.includes(`<!--@paper:${id}:${f}-->`), `${id}: ${f}`);
    assert.ok(c.includes(`popovertarget="cite-${id}"`), `${id}: no Cite button`);
    assert.ok(c.includes(`<span class="pub-ver details-only"><!--@paper:${id}:version-->`), `${id}: the date is at Details depth (F-105: the page keeps its 350 words)`);
    assert.match(page, new RegExp(`<div class="pub-cite" popover id="cite-${id}">[\\s\\S]*?<!--@paper:${id}:bibtex-->`), `${id}: no citation`);
    if (id !== 'p4') assert.equal((c.match(/<p class="pub-sum">([^<]+)<\/p>/)[1].match(/[.?!](\s|$)/g) || []).length, 2, `${id}: the summary is two sentences`);   // card 4 has none: the page keeps its 350 words
  }
});

// F-105: paper 4 has its extended report (paper/p4/terrain_and_landing_ejecta_p4.pdf): the article first, the report
// second, its page count from the file, a citation; nothing says the report is missing or to come; the title is the long
// text's and the article's alike
test('paper 4: the article and its extended report, a citation; nothing says the report is to come', () => {
  const c = card('p4');
  assert.match(page, /<p class="lead">Four papers are done\.<\/p>/);
  assert.doesNotMatch(c, /in preparation|still to come|pub-soon|readline/i);
  assert.deepEqual(ARTICLE_ONLY, [], 'no paper is an article only now');
  assert.ok(PAPER_IDS.includes('p4'), 'the report is staged with the others');
  assert.equal(pdfFile('p4'), 'paper/p4/terrain_and_landing_ejecta_p4.pdf');
  assert.match(paperField('p4', 'pdf'), /title="The long text with every table: PDF, \d+ pages, [\d.]+ MB, version of \d{1,2} [A-Z][a-z]+ 20\d\d">Extended report</);
  assert.ok(c.indexOf('@paper:p4:read') < c.indexOf('@paper:p4:pdf'), 'the article comes first');
  assert.match(page, /<div class="pub-cite" popover id="cite-p4">[\s\S]*?<!--@paper:p4:bibtex-->/);
  assert.doesNotMatch(c, /\bsafe\b/i, 'a place behind a hill is never called safe');
  const h1 = /<h1\b[^>]*>([\s\S]*?)<\/h1>/.exec(readFileSync(join(ROOT, 'paper', 'p4', 'article', 'article.html'), 'utf8'))[1].trim();
  assert.equal(paperField('p4', 'title'), h1, 'the long text and the article carry one title');
  assert.equal(`${paperField('p4', 'main')} ${paperField('p4', 'sub')}`, h1, 'split after its question mark');
  // "a wall would need 12 to 17 m": the walls at the two pads for landings within 50 m, NASA's design spray (E61)
  const S = JSON.parse(readFileSync(join(ROOT, 'data', 'site', 'landing_safety_runs.json'), 'utf8')).siting;
  const w = ['PAD_B', 'PAD_A'].map(p => Math.round(S.berm.scans.find(s => s.pad === p && s.pad_set_km === '1' && s.landing_circle_m === 50).wall_m_every_site_own_height['0-6']));
  assert.ok(text(c).includes(`A wall would need ${w[0]} to ${w[1]} m, unless landers hit the pad centre.`), `${w}`);
});

// "The four tables are below": the number follows the papers whose own table the Details text shows
test('the expander counts the papers\' tables shown below it', () => {
  const md = readFileSync(join(SITE, 'content', 'paper.md'), 'utf8'), n = new Set([...md.matchAll(/<!--@paper:(p\d):proved-->/g)].map(m => m[1])).size;
  const words = ['zero', 'one', 'two', 'three', 'four', 'five', 'six'];
  assert.equal(n, 4);
  assert.match(page, new RegExp(`The ${words[n]} tables are below, one for each paper\\.`));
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
    assert.ok(names.length >= 5);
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
    // F-111: the card's date is the date of what its first button opens: the article where there is one, else the report
    // (the row of buttons that holds this PDF's link also holds the paper's date)
    const first = articleFile(id) || rel, at = built.indexOf(`papers/${name}"`), row = built.slice(built.lastIndexOf('<p class="pub-actions">', at), built.indexOf('</p>', at));
    assert.ok(row.startsWith('<p class="pub-actions">'), `${id}: no row of buttons around ${name}`);
    assert.match(row, new RegExp(`<span class="pub-ver[^"]*">version of ${pdfDate(join(ROOT, first))}</span>`), `${id}: the card's date is not that of ${first}`);
    if (articleFile(id)) assert.ok(row.includes(`MB, version of ${pdfDate(join(ROOT, rel))}">Extended report<`), `${id}: the report's button carries the report's own date`);
  }
  assert.doesNotMatch(built, /github\.com\/[^"\s]*\.pdf/);
});

// F-95: the article edition. A paper with paper/<id>/article/*_article.pdf links it first ("Read the paper") and its long
// PDF second ("Extended report"), and shows two or three of the article's figures; a paper without one keeps its long PDF
// as the only one. Nothing names a file, so papers 2 to 4 pick theirs up when it appears.
test('the article first, the extended report second; a paper without an article keeps one PDF', () => {
  let n = 0;
  for (const id of ARTICLE_IDS) {
    const a = articleFile(id), read = paperField(id, 'read'), figs = paperField(id, 'figs'), c = card(id);
    assert.ok(c.includes(`<!--@paper:${id}:figs-->`) && (c.includes(`<!--@paper:${id}:read-->`) || c.includes(`<!--@paper:${id}:readline-->`)), `${id}: the card has no place for the article`);
    if (!a) { assert.equal(read, '', id); assert.equal(figs, '', id); if (pdfFile(id)) assert.match(paperField(id, 'pdf'), />PDF, \d+ pages/, id); continue; }
    n++;
    assert.match(read, new RegExp(`href="<!--@base-->papers/${a.split('/').pop()}"[^>]*>Read the paper, \\d+ pages<`), id);
    if (pdfFile(id)) { assert.ok(paperField(id, 'pdf').includes(`MB, version of ${pdfDate(join(ROOT, pdfFile(id)))}">Extended report<`), `${id}: the report's button carries the report's own date`); assert.ok(c.indexOf(`@paper:${id}:read`) < c.indexOf(`@paper:${id}:pdf`), `${id}: the article comes first`); }
    assert.equal(paperField(id, 'version'), `version of ${pdfDate(join(ROOT, a))}`, `${id}: the date is the article's`);
    const f = paperFigures(id), all = articleFigures(id);
    assert.ok(f.length >= 2 && f.length <= 3, `${id}: ${f.length} figures`);
    for (const x of f) {
      assert.ok(all.some(y => y.name === x.name), `${id}: ${x.name} is not a figure of the article`);
      assert.ok(x.plain && x.plain.split(/[.!?](?:\s|$)/).filter(Boolean).every(t => t.trim().split(/\s+/).length <= 20), `${id} ${x.name}: a caption sentence over 20 words`);
      assert.deepEqual(banned(x.plain), [], `${id} ${x.name}: a word Simple depth does not use`);
      assert.ok(figs.includes(`papers/${x.file}`) && figs.includes(`alt="Figure ${x.n}: `), `${id}: ${x.name} not on the card`);
    }
  }
  assert.ok(existsSync(join(ROOT, 'paper', 'p1', 'article')) ? n >= 1 : true, 'paper 1 has its article');
});

test('the build: articles and figure thumbnails are in dist/papers and linked', { skip: !existsSync(join(DIST, 'publications', 'index.html')) && 'site not built' }, () => {
  const built = readFileSync(join(DIST, 'publications', 'index.html'), 'utf8');
  for (const id of ARTICLE_IDS) {
    const a = articleFile(id); if (!a) continue;
    const name = a.split('/').pop();
    assert.equal(statSync(join(DIST, 'papers', name)).size, statSync(join(ROOT, a)).size, `${name} in dist is not this checkout's file`);
    assert.match(built, new RegExp(`href="[^"]*papers/${name}"[^>]*>Read the paper`), name);
    for (const x of paperFigures(id)) { assert.equal(statSync(join(DIST, 'papers', x.file)).size, statSync(x.png).size, x.file); assert.ok(built.includes(`papers/${x.file}`), x.file); }
  }
  assert.match(built, /<dialog class="pub-big"/);
});
