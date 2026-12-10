// Text measures for the Phase 7 page rules (F-82): what a visitor reads at Simple depth, its word count, its reading
// grade (Flesch-Kincaid) and the words that must not appear. Used by site-pages.test.mjs (built HTML) and
// site-length.test.mjs (the page as a browser lays it out).

// Words and codes a visitor must not meet at Simple depth, in the page or inside "Go deeper" (inbox F-82, section 3;
// LEAD's answer 3: at Details depth a technical word may appear where a sentence needs it).
export const BANNED = [
  /\bmodell?ed\b/i, /\bmeasured\b/i, /\bspec\b/i, /\bassumed\b/i, /\btested\b/i, /\bverified\b/i, /\bverification\b/i, /\bvalidated\b/i,
  /\bcalculated\b/i, /\bproved\b/i, /\bpre-?registered\b/i, /\bseeds?\b/i, /\b95\s*%\s*(confidence\s+)?interval/i, /\bconfidence interval/i, /\bbootstrap\b/i,
  /\bdiscrete-event\b/i, /\bprovenance\b/i, /\bH\d{1,2}'?(?![\w.])/, /\bE\d{2}[a-z]?\b/, /\b[BF]-\d{2,3}\b/,
];
export function banned(text) {
  const hits = [];
  for (const re of BANNED) { const m = re.exec(text); if (m) hits.push(`"${m[0]}" in "…${text.slice(Math.max(0, m.index - 30), m.index + m[0].length + 30).replace(/\s+/g, ' ')}…"`); }
  return hits;
}

const BLOCK = new Set(['p', 'li', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'div', 'summary', 'dt', 'dd', 'td', 'th', 'figcaption', 'button', 'label', 'section', 'tr', 'ol', 'ul', 'dl', 'details', 'br', 'option']);
const DROP = new Set(['script', 'style', 'svg', 'template', 'noscript', 'select', 'canvas']);
const VOID = new Set(['area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr']);
const decode = s => s.replace(/&nbsp;/g, ' ').replace(/&ndash;/g, '–').replace(/&mdash;/g, '—').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&[a-z]+;/g, ' ');

// Text of the built page's <main> at Simple depth. shown: what is on the page with every "Go deeper" closed (the
// summaries count); all: the same plus the text inside the expanders. Details-only and screen-reader-only text is left out.
// plain: `all` without the one block whose job is to explain the papers' own words (an element marked data-explains-words,
// F-91: "How to read these papers" on Publications); explained: that block's text. The word ban is held on `plain`.
export function simpleText(html) {
  const m = /<main\b[^>]*>([\s\S]*?)<\/main>/.exec(html);
  if (!m) throw new Error('no <main> in the page');
  const stack = [];   // {name, drop, deep}
  let shown = '', all = '', plain = '', explained = '';
  const drop = () => stack.some(x => x.drop), deep = () => stack.some(x => x.deep), explains = () => stack.some(x => x.explains);
  const put = s => { if (drop()) return; all += s; if (!deep()) shown += s; if (explains()) explained += s; else plain += s; };
  m[1].replace(/<!--[\s\S]*?-->|<\/?([a-zA-Z][\w-]*)\b([^>]*)>|[^<]+/g, (tok, tag, attrs) => {
    if (tok.startsWith('<!--')) return '';
    if (!tag) { put(decode(tok)); return ''; }
    const name = tag.toLowerCase();
    if (tok[1] === '/') { const top = stack.pop(); if (BLOCK.has(name)) put(' \n'); if (top && top.name !== name) stack.push(top); return ''; }
    if (BLOCK.has(name)) put(' \n');
    if (VOID.has(name) || /\/\s*$/.test(attrs)) return '';
    const cls = (/\bclass="([^"]*)"/.exec(attrs) || [])[1] || '';
    const bare = attrs.replace(/"[^"]*"/g, '""');   // the attribute names, without their values
    stack.push({ name, drop: DROP.has(name) || /\b(details-only|visually-hidden)\b/.test(cls) || /\b(hidden|popover)\b(?!=)/.test(bare),   // a popover is closed until asked for
      deep: /\bdeeper-body\b/.test(cls), explains: /\bdata-explains-words\b/.test(bare) });
    return '';
  });
  return { shown, all, plain, explained };
}

export const words = text => (text.match(/[A-Za-z0-9][A-Za-z0-9'’.,%-]*/g) || []).filter(w => /[A-Za-z0-9]/.test(w));

// one sentence per line break or full stop, question mark or exclamation mark
export function sentences(text) {
  return text.split(/\n+|(?<=[.!?…])\s+(?=[A-Z0-9"“(])/).map(s => s.replace(/\s+/g, ' ').trim()).filter(s => words(s).length > 0);
}

export function syllables(word) {
  const w = word.toLowerCase().replace(/[^a-z]/g, '');
  if (!w) return 1;                         // a number reads as one beat
  if (w.length <= 3) return 1;
  const core = w.replace(/(?:[^laeiouy]es|[^aeiouy]ed|[^laeiouy]e)$/, '').replace(/^y/, '');
  const groups = core.match(/[aeiouy]{1,2}/g);
  return Math.max(1, groups ? groups.length : 1);
}

// Flesch-Kincaid grade level of a text; also the longest sentence, for the 20-word rule
export function reading(text) {
  const sents = sentences(text), ws = sents.flatMap(words);
  if (!ws.length) return { grade: 0, words: 0, sentences: 0, longest: { n: 0, text: '' } };
  const syl = ws.reduce((a, w) => a + syllables(w), 0);
  let longest = { n: 0, text: '' };
  for (const s of sents) { const n = words(s).length; if (n > longest.n) longest = { n, text: s }; }
  return { grade: 0.39 * ws.length / sents.length + 11.8 * syl / ws.length - 15.59, words: ws.length, sentences: sents.length, longest };
}
