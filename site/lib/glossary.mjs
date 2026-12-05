// Glossary (F-82): content/glossary.json holds about 25 terms, one plain sentence each. At build time the first use of
// each term in a page's main text is wrapped in <dfn class="term" data-def="...">, which src/ui/popover.js opens as a
// small popover on hover, focus or tap; <!--@glossary--> lists every term (About). A page opts in with
// <main ... data-glossary>. Nothing here ships to the browser.
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

const FILE = join(import.meta.dirname, '..', 'content', 'glossary.json');
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
let _terms = null;
export function terms() {
  if (_terms) return _terms;
  const t = JSON.parse(readFileSync(FILE, 'utf8')).terms;
  for (const x of t) if (!x.term || !x.def || /\d/.test(x.def)) throw new Error(`glossary: "${x.term}" needs a one-sentence meaning with no number in it`);
  return (_terms = t);
}

// text inside these is never marked: links and controls (no nested interaction), headings, code, figures drawn as SVG
const SKIP = new Set(['a', 'button', 'h1', 'h2', 'h3', 'h4', 'summary', 'script', 'style', 'svg', 'code', 'pre', 'dfn', 'label', 'select', 'option', 'textarea', 'template', 'noscript', 'figcaption', 'th']);
const VOID = new Set(['area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr']);
const reEsc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

// Wrap the first use of each term inside <main data-glossary>. Returns the HTML unchanged when the page has not opted in.
export function glossarize(html) {
  const m = /<main\b[^>]*\bdata-glossary\b[^>]*>/.exec(html);
  if (!m) return html;
  const start = m.index + m[0].length, end = html.indexOf('</main>', start);
  if (end < 0) return html;
  // longest spellings first, so "landing pad" wins over "pad"
  const todo = terms().flatMap(t => [t.term, ...(t.also || [])].map(w => ({ w, t }))).sort((a, b) => b.w.length - a.w.length)
    .map(x => ({ ...x, re: new RegExp(`(^|[^\\w-])(${reEsc(x.w)}s?)(?![\\w-])`, 'i') }));
  const done = new Set(), stack = [];
  let skip = 0;
  const body = html.slice(start, end).replace(/<!--[\s\S]*?-->|<\/?([a-zA-Z][\w-]*)\b([^>]*)>|[^<]+/g, (tok, tag, attrs) => {
    if (tag) {
      const name = tag.toLowerCase();
      if (VOID.has(name) || /\/\s*$/.test(attrs)) return tok;
      if (tok[1] === '/') { const top = stack.pop(); if (top && top.skip) skip--; return tok; }
      const s = SKIP.has(name) || /\bclass="[^"]*\b(num|term|details-only|no-terms|eyebrow)\b/.test(attrs) || /\bdata-src=/.test(attrs);
      stack.push({ name, skip: s }); if (s) skip++;
      return tok;
    }
    if (tok.startsWith('<!--') || skip) return tok;
    let text = tok;
    for (const x of todo) {
      if (done.has(x.t.term)) continue;
      // only in plain text: never inside a term already wrapped in this token
      const parts = text.split(/(<dfn\b[\s\S]*?<\/dfn>)/);
      for (let i = 0; i < parts.length; i += 2) {
        const hit = x.re.exec(parts[i]);
        if (!hit) continue;
        const at = hit.index + hit[1].length;
        parts[i] = `${parts[i].slice(0, at)}<dfn class="term" tabindex="0" data-term="${esc(x.t.term)}" data-def="${esc(x.t.def)}">${hit[2]}</dfn>${parts[i].slice(at + hit[2].length)}`;
        done.add(x.t.term);
        break;
      }
      text = parts.join('');
    }
    return text;
  });
  return html.slice(0, start) + body + html.slice(end);
}

// <!--@glossary-->: every term with its sentence, alphabetical
export function glossaryList() {
  const t = [...terms()].sort((a, b) => a.term.localeCompare(b.term, 'en', { sensitivity: 'base' }));
  return `<dl class="glossary">${t.map(x => `<div><dt>${esc(x.term)}</dt><dd>${esc(x.def)}</dd></div>`).join('')}</dl>`;
}
