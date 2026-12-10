// The Phase 5 papers on /paper/ (F-56): title, abstract and keywords read at build time from each paper's built HTML
// (paper/<id>/paper.html, made by paper/<id>/build_<id>.py) and numbers from its values file (paper/<id>/values.json,
// the same values the paper's own build fills in). Nothing is typed into the site: content/paper.md holds
// <!--@paper:p1:abstract--> and <!--@v:p1:KEY--> markers, replaced here. The paper's HTML itself is not bundled.
// A paper not built yet (the files are build outputs) gives "(pending)" rather than failing the site build.
import { existsSync, readFileSync, readdirSync, mkdirSync, copyFileSync } from 'node:fs';
import { inflateSync } from 'node:zlib';
import { join, basename } from 'node:path';
import { ROOT } from './pages.mjs';

const PENDING = '<span class="stub">(pending)</span>';
const cache = new Map();
function load(id) {
  if (!cache.has(id)) {
    const dir = join(ROOT, 'paper', id), html = join(dir, 'paper.html'), values = join(dir, 'values.json');
    cache.set(id, { html: existsSync(html) ? readFileSync(html, 'utf8') : null, values: existsSync(values) ? JSON.parse(readFileSync(values, 'utf8')) : null });
  }
  return cache.get(id);
}
const one = (re, s) => { const m = re.exec(s); return m ? m[1].trim() : null; };
const strip = s => s.replace(/<[^>]+>/g, '');
// the built HTML must be finished: no unfilled {{KEY}} and no "pending" marks in what the site quotes
function finished(id, part, s) {
  if (/\{\{[\w-]+\}\}|class="pending"/.test(s)) throw new Error(`paper/${id}/paper.html: ${part} still has pending values`);
  return s;
}

// the PDF's page count: its /Type /Page objects in the file and in its deflated streams (Skia writes the page tree into
// compressed streams), checked against the largest /Count of a /Type /Pages node (the root)
function pdfPages(file) {
  const b = readFileSync(file), s = b.toString('latin1'), texts = [s], re = /stream\r?\n/g;
  for (let m; (m = re.exec(s));) {
    const end = s.indexOf('endstream', re.lastIndex); if (end < 0) break;
    try { texts.push(inflateSync(b.subarray(re.lastIndex, end)).toString('latin1')); } catch { /* not a deflated stream */ }
    re.lastIndex = end;
  }
  const leaves = texts.reduce((a, t) => a + (t.match(/\/Type\s*\/Page\b(?!s)/g) || []).length, 0);
  const root = Math.max(0, ...texts.flatMap(t => [...t.matchAll(/\/Type\s*\/Pages\b[^]*?\/Count\s+(\d+)|\/Count\s+(\d+)[^>]*?\/Type\s*\/Pages\b/g)].map(q => +(q[1] || q[2]))));
  if (!leaves || leaves !== root) throw new Error(`${file}: ${leaves} page objects but the page tree counts ${root}`);
  return leaves;
}
// The PDFs the site serves itself (F-91): every paper's PDF is copied into the build as papers/<file> (stagePapers, run by
// scripts/prepare-data.mjs), so the Publications page gives the file of this checkout and not the one on GitHub's main
// branch. A paper's folder holds one PDF; version 2 lies in paper/ itself beside version 1.
const FIXED = { v2: 'paper/lunar_logistics_marketplace_paper_v2.pdf' };
export const PAPER_IDS = ['p1', 'p2', 'p3', 'p4', 'r1', 'v3', 'v2'];   // F-105: p4's extended report
export function pdfFile(id) {
  if (FIXED[id]) return existsSync(join(ROOT, FIXED[id])) ? FIXED[id] : null;
  const dir = join(ROOT, 'paper', id), pdfs = existsSync(dir) ? readdirSync(dir).filter(f => f.endsWith('.pdf')) : [];
  if (pdfs.length > 1) throw new Error(`paper/${id}: more than one PDF (${pdfs.join(', ')})`);
  return pdfs.length ? `paper/${id}/${pdfs[0]}` : null;
}
// F-95: the article edition of a paper (paper/ARTICLE_FORMAT.md), paper/<id>/article/<name>_article.pdf. When it exists
// the card links it first ("Read the paper") and the long PDF second ("Extended report"); until then the long PDF is
// the paper's only one. Papers 2 to 4 pick theirs up the day the file appears; nothing here names a file.
export const ARTICLE_IDS = ['p1', 'p2', 'p3', 'p4'];
// F-100: papers whose long text is not finished. Their card links the article only and takes its title from the article's
// <h1>. Paper 4 was one until its extended report came (F-105, 329ccd3); none is now.
export const ARTICLE_ONLY = [];
function articleTitle(id) {
  const html = join(ROOT, 'paper', id, 'article', 'article.html');
  return existsSync(html) ? one(/<h1\b[^>]*>([\s\S]*?)<\/h1>/, readFileSync(html, 'utf8')) : null;
}
export function articleFile(id) {
  const dir = join(ROOT, 'paper', id, 'article'), pdfs = existsSync(dir) ? readdirSync(dir).filter(f => f.endsWith('_article.pdf')) : [];
  if (pdfs.length > 1) throw new Error(`paper/${id}/article: more than one article PDF (${pdfs.join(', ')})`);
  return pdfs.length ? `paper/${id}/article/${pdfs[0]}` : null;
}
// the article's figures as the paper prints them: [{ name, kind, caption }] from article.html, in the paper's order
export function articleFigures(id) {
  const html = join(ROOT, 'paper', id, 'article', 'article.html');
  if (!existsSync(html)) return [];
  const out = [];
  for (const m of readFileSync(html, 'utf8').matchAll(/<figure\b([^>]*)>([\s\S]*?)<\/figure>/g)) {
    const src = /(?:src|href|data)="(?:[^"]*\/)?(fig[\w-]+)\.svg"/.exec(m[2]), cap = /<figcaption[^>]*>([\s\S]*?)<\/figcaption>/.exec(m[2]);
    if (src) out.push({ name: src[1], kind: (/data-kind="([^"]+)"/.exec(m[1]) || [])[1] || '', caption: cap ? strip(cap[1]).replace(/&nbsp;|&#8239;/g, ' ').replace(/\s+/g, ' ').trim() : '' });
  }
  return out;
}
// the two or three figures a card shows (F-95): those chosen in site/content/paper-figures.json with a caption in plain
// words; for a paper with no entry yet, its first schematic and its first two results, each with the first sentence of
// its own caption (the figure number and anything in brackets dropped). Each must have its PNG beside the SVG.
const FIGS = join(ROOT, 'site', 'content', 'paper-figures.json');
export function paperFigures(id) {
  if (!articleFile(id)) return [];
  const all = articleFigures(id), chosen = existsSync(FIGS) ? JSON.parse(readFileSync(FIGS, 'utf8'))[id] : null;
  const firstSentence = c => (c.replace(/^Figure\s*\d+\.\s*/, '').replace(/\s*\([^()]*\)/g, '').match(/^.*?[.!?](?=\s|$)/) || [c])[0];
  const list = chosen ? chosen.map(f => { const a = all.find(x => x.name === f.fig); if (!a) throw new Error(`site/content/paper-figures.json: ${id} has no figure ${f.fig}`); return { ...a, plain: f.say }; })
    : [all.find(f => f.kind === 'schematic'), ...all.filter(f => f.kind === 'result').slice(0, 2)].filter(Boolean).map(f => ({ ...f, plain: firstSentence(f.caption) }));
  return list.map((f, i) => {
    const png = join(ROOT, 'paper', id, 'article', 'fig', `${f.name}.png`);
    if (!existsSync(png)) throw new Error(`paper/${id}/article/fig/${f.name}.png is missing`);
    const b = readFileSync(png), num = (/^Figure\s*(\d+)/.exec(f.caption) || [])[1] || String(all.indexOf(all.find(x => x.name === f.name)) + 1);
    return { ...f, n: num, png, file: `${id}-${f.name}.png`, w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
  });
}
export function stagePapers(PUB) {
  const out = join(PUB, 'papers'), names = [];
  mkdirSync(out, { recursive: true });
  for (const id of PAPER_IDS) { const f = pdfFile(id); if (!f) continue; copyFileSync(join(ROOT, f), join(out, basename(f))); names.push(basename(f)); }
  let figs = 0;
  for (const id of ARTICLE_IDS) {
    const a = articleFile(id); if (!a) continue;
    copyFileSync(join(ROOT, a), join(out, basename(a))); names.push(basename(a));
    for (const f of paperFigures(id)) { copyFileSync(f.png, join(out, f.file)); figs++; }
  }
  console.log(`prepare-data: ${names.length} paper PDFs and ${figs} figures staged in public/papers/`);
  return names;
}
const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
// the day the PDF was made, from its own /CreationDate ("D:20261205082521+00'00'"): "5 December 2026"
export function pdfDate(file) {
  const m = /\/CreationDate\s*\(D:(\d{4})(\d{2})(\d{2})/.exec(readFileSync(file).toString('latin1'));
  if (!m) throw new Error(`${file}: no creation date in the PDF`);
  return `${+m[3]} ${MONTHS[+m[2] - 1]} ${m[1]}`;
}
// <!--@paper:<id>:pdf--> the button to the site's own copy of the paper's PDF, with its page count and size read from the
// file; once the paper has an article this is its extended report, the second button
function paperPdf(id) {
  const rel = pdfFile(id);
  if (!rel) return PENDING;
  const f = join(ROOT, rel), mb = (readFileSync(f).length / 1e6).toFixed(1), href = `<!--@base-->papers/${basename(rel)}`;
  if (articleFile(id)) return `<a class="btn pub-ext" href="${href}" type="application/pdf" title="The long text with every table: PDF, ${pdfPages(f)} pages, ${mb} MB, version of ${pdfDate(f)}">Extended report</a>`;   // the pages in the title too: the page keeps its 350 words; F-111: and the report's own date (the card's date is the article's)
  return `<a class="btn pub-pdf" href="${href}" type="application/pdf">PDF, ${pdfPages(f)} pages, ${mb} MB</a>`;
}
// <!--@paper:<id>:read--> the article, first (F-95); nothing until it exists
function paperRead(id) {
  const rel = articleFile(id);
  if (!rel) return '';
  const f = join(ROOT, rel), mb = (readFileSync(f).length / 1e6).toFixed(1);
  return `<a class="btn pub-pdf pub-read" href="<!--@base-->papers/${basename(rel)}" type="application/pdf" title="PDF, ${mb} MB">Read the paper, ${pdfPages(f)} pages</a> `;
}
const esc = s => s.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');
// <!--@paper:<id>:figs--> two or three of the article's figures as thumbnails (F-95); each opens large with its caption
function paperFigs(id) {
  const figs = paperFigures(id);
  if (!figs.length) return '';
  return `<ul class="pub-figs" aria-label="Figures from the paper">${figs.map(f => `<li><a class="pub-fig" href="<!--@base-->papers/${f.file}" data-caption="${esc(f.plain)}" data-n="${f.n}"><img src="<!--@base-->papers/${f.file}" width="${f.w}" height="${f.h}" loading="lazy" decoding="async" alt="Figure ${f.n}: ${esc(f.plain)}"></a></li>`).join('')}</ul>`;
}

// <!--@paper:<id>:title|main|sub|abstract|keywords|bibtex|pdf|version-->
export function paperField(id, field) {
  if (ARTICLE_ONLY.includes(id) && ['pdf', 'bibtex', 'abstract', 'keywords', 'proved'].includes(field)) throw new Error(`paper ${id}: its long text is not finished; the card links the article only (F-100)`);
  if (field === 'pdf') return paperPdf(id);
  if (field === 'read') return paperRead(id);
  if (field === 'readline') { const r = paperRead(id); return r ? `<p class="pub-actions">${r.trim()}</p>` : ''; }   // a card with no other buttons (an ARTICLE_ONLY paper)
  if (field === 'figs') return paperFigs(id);
  if (field === 'version') { const rel = articleFile(id) || pdfFile(id); return rel ? `version of ${pdfDate(join(ROOT, rel))}` : PENDING; }
  const { html } = load(id);
  const title = ARTICLE_ONLY.includes(id) ? articleTitle(id) : html && one(new RegExp(`<h1 id="${id}-title">([\\s\\S]*?)</h1>`), html);
  if (!html && !title) return PENDING;
  if (field === 'title') return title ? finished(id, 'title', title) : PENDING;
  // F-91: a card shows the title up to its colon (main); the rest (sub) is shown at Details depth and in the citation.
  // F-100: or up to and with its question mark (paper 4: "How Much Does Terrain Shield ...? Direct-Path Maps, ...")
  if (field === 'main' || field === 'sub') {
    if (!title) return PENDING;
    const t = finished(id, 'title', title), c = t.indexOf(': '), q = t.indexOf('? '), k = c >= 0 && (q < 0 || c < q) ? c : q;
    if (k < 0) return field === 'main' ? t : '';
    return field === 'main' ? t.slice(0, t[k] === '?' ? k + 1 : k) : t.slice(k + 2);
  }
  if (field === 'abstract') {
    const box = one(new RegExp(`<div class="abstract" id="${id}-abstract">([\\s\\S]*?)</div>`), html);
    const p = box && one(/<p>([\s\S]*?)<\/p>/, box);
    return p ? finished(id, 'abstract', p.replace(/<!--[\s\S]*?-->\s*/g, '').replace(/^<b>Abstract\.<\/b>\s*/, '')) : PENDING;   // the paper's build notes stay out
  }
  if (field === 'keywords') {
    const kw = one(/<p class="kw">([\s\S]*?)<\/p>/, html);
    return kw ? kw.replace(/^<b>Keywords:<\/b>\s*/, '') : PENDING;
  }
  if (field === 'bibtex') {
    if (!title) return PENDING;
    const t = strip(title).replace(/&amp;/g, '&');
    // F-71: the dates from the paper's own byline ("Preprint, October 2026, revised November 2026"), not typed here
    const by = /Preprint, ([A-Z][a-z]+) (\d{4})(?:[,;] revised ([A-Z][a-z]+ \d{4}))?/.exec(html);
    if (!by) throw new Error(`paper/${id}: no "Preprint, <month> <year>" in the byline`);
    const note = `Preprint, ${by[1]} ${by[2]}${by[3] ? `, revised ${by[3]}` : ''}`;
    return `<pre><code>@misc{rahimov${by[2]}${id},\n  title  = {${t}},\n  author = {Rahimov, Azizjon},\n  year   = {${by[2]}},\n  note   = {${note}},\n  url    = {https://github.com/azizjonrahimov/Lunar-Haul}\n}</code></pre>`;
  }
  if (field === 'proved') return paperProved(id);
  throw new Error(`unknown paper field ${field}`);
}

// <!--@paper:<id>:proved--> (F-65): the paper's "Proved, tested, assumed" table, found by its heading (h2 to h4; "and"
// and commas optional) as the first <table> after it and before the next heading of the same or a higher level.
// Ids are dropped (the paper's own anchors would clash on /paper/) and the paper's caption kept; the reader is told the
// table is the paper's. Absent table or paper: "(pending)".
export const PROVED_HEADING = /proved,?\s+tested,?\s+(?:and\s+)?assumed/i;
export function provedTable(html, id = 'paper') {
  if (!html) return null;
  const heads = [...html.matchAll(/<h([2-4])\b[^>]*>([\s\S]*?)<\/h\1>/g)];
  const k = heads.findIndex(m => PROVED_HEADING.test(strip(m[2]).replace(/&(?:amp;)?nbsp;|\s+/g, ' ')));
  if (k < 0) return null;
  const level = +heads[k][1], from = heads[k].index + heads[k][0].length;
  const next = heads.slice(k + 1).find(m => +m[1] <= level), region = html.slice(from, next ? next.index : html.length);
  const t = /<table\b[\s\S]*?<\/table>/.exec(region);
  if (!t) return null;
  return finished(id, 'the proved, tested, assumed table', t[0].replace(/\s+id="[^"]*"/g, ''));
}
function paperProved(id) {
  const t = provedTable(load(id).html, id);
  return t ? `<div class="paper-proved">${t}<p class="small muted">From paper/${id}/paper.html when the site is built.</p></div>` : PENDING;
}

// <!--@v:<id>:KEY--> a value as the paper prints it (HTML with its own spaces and minus signs)
export function paperValue(id, key) {
  const { values } = load(id);
  if (!values) return PENDING;
  if (!(key in values)) throw new Error(`paper/${id}/values.json has no ${key}`);
  return finished(id, key, String(values[key]));
}
