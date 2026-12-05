// One small popover for two things (F-82): "Where this comes from" on every number (components/num.js writes data-kind
// and data-src) and the one-sentence meaning of a glossary term (lib/glossary.mjs writes data-def). It opens on hover,
// keyboard focus or tap, stays while the pointer is over it, and closes on Escape, on a tap outside and when focus
// leaves. While open it sits right after its trigger in the page, so Tab reaches the file link inside it; the trigger
// gets aria-describedby, so screen readers read the text as a description. Events are delegated: numbers drawn later
// by a page's own script work without any call. src/main.js loads this module on the first such event.

// the four kinds of number (components/num.js: FLAGS) in plain words
const KIND = {
  Measured: 'From a published test or flight record.',
  Spec: 'From a published design figure.',
  Modelled: 'From our computer simulation.',
  Assumed: 'A value we chose for this study.',
};

const REPO = 'https://github.com/azizjonrahimov/Lunar-Haul/blob/main/';
const FILE = /\b(?:results|data|paper|figures|lunarsim|tests|site|experiments|research_notes|reports|web)\/[\w./@-]*\.[a-z0-9]+\b/i;
const SEL = '.num[data-src], .term[data-def]';
const GAP = 8, EDGE = 8;

const pop = document.createElement('span');
pop.className = 'pop'; pop.id = 'src-pop'; pop.setAttribute('role', 'note'); pop.hidden = true;
let owner = null, pinned = false, timer = 0;

const p = (cls, text) => { const e = document.createElement('span'); e.className = cls; e.style.display = 'block'; e.textContent = text; return e; };
function fill(t) {
  pop.replaceChildren();
  if (t.dataset.def !== undefined) {
    pop.append(p('pop-title', t.dataset.term || t.textContent), p('', t.dataset.def));
    return;
  }
  const src = t.dataset.src || '', file = (src.match(FILE) || [])[0];
  pop.append(p('pop-title', 'Where this comes from'), p('', KIND[t.dataset.kind] || ''));
  if (file) {
    const line = p('', 'File: '), a = document.createElement('a');
    a.href = REPO + file; a.textContent = file; a.rel = 'noopener'; line.append(a); pop.append(line);
  }
  pop.append(p(`pop-more${file ? ' details-only' : ''}`, src));   // the full technical note at Details depth; shown at once when no file is named
}
function place() {
  if (!owner) return;
  const r = owner.getBoundingClientRect(), w = pop.offsetWidth, h = pop.offsetHeight;
  let top = r.top - h - GAP < EDGE ? r.bottom + GAP : r.top - h - GAP;
  if (top + h > innerHeight - EDGE) top = Math.max(EDGE, innerHeight - h - EDGE);
  const left = Math.min(Math.max(EDGE, r.left + r.width / 2 - w / 2), Math.max(EDGE, innerWidth - w - EDGE));
  pop.style.transform = `translate(${Math.round(left)}px, ${Math.round(top)}px)`;
}
function show(t) {
  clearTimeout(timer);
  if (owner === t && !pop.hidden) return;
  hide();
  owner = t; fill(t);
  t.after(pop); pop.hidden = false; t.setAttribute('aria-describedby', pop.id);
  place();
}
function hide() {
  clearTimeout(timer);
  if (owner) owner.removeAttribute('aria-describedby');
  pop.hidden = true; pop.remove(); owner = null; pinned = false;
}
// the first use, handed over by src/main.js once this module has loaded
export function open(t, pin = false) { if (t.isConnected) { show(t); pinned = pin; } }
const later = () => { clearTimeout(timer); timer = setTimeout(() => { if (!pinned) hide(); }, 180); };
const trig = e => e.target instanceof Element ? e.target.closest(SEL) : null;

document.addEventListener('pointerover', e => { if (e.pointerType === 'touch') return; const t = trig(e); if (t) show(t); else if (pop.contains(e.target)) clearTimeout(timer); });
document.addEventListener('pointerout', e => { if (e.pointerType === 'touch' || pinned) return; if (trig(e) || pop.contains(e.target)) later(); });
document.addEventListener('focusin', e => { const t = trig(e); if (t) show(t); else if (owner && !pop.contains(e.target)) hide(); });
document.addEventListener('click', e => {
  const t = trig(e);
  if (pop.contains(e.target)) return;
  if (!t) { if (owner) hide(); return; }
  if (owner === t && pinned) hide(); else { show(t); pinned = true; }
});
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && owner) { const t = owner; hide(); if (pop.contains(document.activeElement)) t.focus(); }
  else if ((e.key === 'Enter' || e.key === ' ') && trig(e) === e.target) { e.preventDefault(); if (owner === e.target && pinned) hide(); else { show(e.target); pinned = true; } }
});
addEventListener('scroll', place, { passive: true, capture: true });
addEventListener('resize', place, { passive: true });
