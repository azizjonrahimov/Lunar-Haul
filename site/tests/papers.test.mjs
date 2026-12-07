// F-56: /paper/ reads the Phase 5 papers' title, abstract and keywords from paper/<id>/paper.html and their numbers
// from paper/<id>/values.json at build time (lib/papers.mjs); nothing is typed into the site.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { paperField, paperValue, pdfFile, PAPER_IDS } from '../lib/papers.mjs';

const P1 = new URL('../../paper/p1/', import.meta.url), have = existsSync(new URL('values.json', P1)) && existsSync(new URL('paper.html', P1));

test('P1: title, abstract, keywords and citation come from the built paper', { skip: !have && 'paper/p1 not built' }, () => {
  for (const f of ['title', 'abstract', 'keywords', 'bibtex']) assert.doesNotMatch(paperField('p1', f), /\(pending\)|\{\{/, f);
  assert.doesNotMatch(paperField('p1', 'abstract'), /^<b>Abstract/);
  assert.match(paperField('p1', 'bibtex'), /title {2}= \{Working Together Without Earth/);
});

test('P1: every value the paper page quotes exists in values.json', { skip: !have && 'paper/p1 not built' }, () => {
  const md = readFileSync(new URL('../content/paper.md', import.meta.url), 'utf8');
  const keys = [...md.matchAll(/<!--@v:p1:([\w-]+)-->/g)].map(m => m[1]);
  assert.ok(keys.length >= 10);
  const values = JSON.parse(readFileSync(new URL('values.json', P1), 'utf8'));
  for (const k of keys) assert.equal(paperValue('p1', k), String(values[k]), k);
  assert.throws(() => paperValue('p1', 'P1-NO-SUCH-KEY'), /has no P1-NO-SUCH-KEY/);
});

test('a paper that is not built gives (pending), not a failed build', () => {
  assert.match(paperField('p9', 'title'), /\(pending\)/);
  assert.match(paperValue('p9', 'ANY'), /\(pending\)/);
});

const R1 = new URL('../../paper/r1/paper.html', import.meta.url);
test('R-1: title, abstract and keywords from the built paper, without its build notes', { skip: !existsSync(R1) && 'paper/r1 not built' }, () => {
  for (const f of ['title', 'abstract', 'keywords', 'bibtex']) assert.doesNotMatch(paperField('r1', f), /\(pending\)|\{\{|<!--/, f);
  assert.match(paperField('r1', 'title'), /^What Earth's Horizon Costs/);
});

// F-91: the site serves the papers' PDFs itself (public/papers/, staged by lib/papers.mjs); no link goes to GitHub's copy
test('every paper PDF is a file of this checkout, linked as the site\'s own copy with its page count and size', () => {
  const page = readFileSync(new URL('../publications/index.html', import.meta.url), 'utf8'), md = readFileSync(new URL('../content/paper.md', import.meta.url), 'utf8');
  assert.doesNotMatch(page + md, /github\.com\/[^"\s)]*\.pdf/, 'a PDF link to GitHub');
  let n = 0;
  for (const id of PAPER_IDS) {
    const rel = pdfFile(id);
    if (!rel) continue;
    assert.ok(existsSync(new URL(`../../${rel}`, import.meta.url)), rel);
    assert.ok(page.includes(`<!--@paper:${id}:pdf-->`), `${id}: no PDF button on the page`);
    const m = /href="<!--@base-->papers\/([^"]+\.pdf)"[^>]*(?:>PDF, (\d+) pages, (\d+\.\d) MB<|PDF, (\d+) pages, (\d+\.\d) MB, version of \d{1,2} [A-Z][a-z]+ \d{4}">Extended report<)/.exec(paperField(id, 'pdf'));
    assert.ok(m, paperField(id, 'pdf')); assert.ok(rel.endsWith('/' + m[1])); assert.ok(+(m[2] || m[4]) > 0 && +(m[3] || m[5]) > 0, id);   // F-95: with an article, the pages and size are in the title
    assert.match(paperField(id, 'version'), /^version of \d{1,2} [A-Z][a-z]+ \d{4}$/);
    n++;
  }
  assert.ok(n >= 4, `${n} PDFs`);
});
