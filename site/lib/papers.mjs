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
export const PAPER_IDS = ['p1', 'p2', 'p3', 'r1', 'v3', 'v2'];
export function pdfFile(id) {
  if (FIXED[id]) return existsSync(join(ROOT, FIXED[id])) ? FIXED[id] : null;
  const dir = join(ROOT, 'paper', id), pdfs = existsSync(dir) ? readdirSync(dir).filter(f => f.endsWith('.pdf')) : [];
  if (pdfs.length > 1) throw new Error(`paper/${id}: more than one PDF (${pdfs.join(', ')})`);
  return pdfs.length ? `paper/${id}/${pdfs[0]}` : null;
}
export function stagePapers(PUB) {
  const out = join(PUB, 'papers'), names = [];
  mkdirSync(out, { recursive: true });
  for (const id of PAPER_IDS) { const f = pdfFile(id); if (!f) continue; copyFileSync(join(ROOT, f), join(out, basename(f))); names.push(basename(f)); }
  console.log(`prepare-data: ${names.length} paper PDFs staged in public/papers/`);
  return names;
}
const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
// the day the PDF was made, from its own /CreationDate ("D:20261205082521+00'00'"): "5 December 2026"
export function pdfDate(file) {
  const m = /\/CreationDate\s*\(D:(\d{4})(\d{2})(\d{2})/.exec(readFileSync(file).toString('latin1'));
  if (!m) throw new Error(`${file}: no creation date in the PDF`);
  return `${+m[3]} ${MONTHS[+m[2] - 1]} ${m[1]}`;
}
// <!--@paper:<id>:pdf--> the button to the site's own copy of the paper's PDF, with its page count and size read from the file
function paperPdf(id) {
  const rel = pdfFile(id);
  if (!rel) return PENDING;
  const f = join(ROOT, rel), mb = (readFileSync(f).length / 1e6).toFixed(1);
  return `<a class="btn pub-pdf" href="<!--@base-->papers/${basename(rel)}" type="application/pdf">PDF, ${pdfPages(f)} pages, ${mb} MB</a>`;
}

// <!--@paper:<id>:title|main|sub|abstract|keywords|bibtex|pdf|version-->
export function paperField(id, field) {
  if (field === 'pdf') return paperPdf(id);
  if (field === 'version') { const rel = pdfFile(id); return rel ? `version of ${pdfDate(join(ROOT, rel))}` : PENDING; }
  const { html } = load(id);
  if (!html) return PENDING;
  const title = one(new RegExp(`<h1 id="${id}-title">([\\s\\S]*?)</h1>`), html);
  if (field === 'title') return title ? finished(id, 'title', title) : PENDING;
  // F-91: a card shows the title up to its colon (main); the rest (sub) is shown at Details depth and in the citation
  if (field === 'main' || field === 'sub') {
    if (!title) return PENDING;
    const t = finished(id, 'title', title), k = t.indexOf(': ');
    return field === 'main' ? (k < 0 ? t : t.slice(0, k)) : (k < 0 ? '' : t.slice(k + 2));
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
