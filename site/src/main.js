// Shared page script: styles, theme toggle, reading-depth toggle, menus, the source and glossary popover. (The home hero has its own module since F-39: src/home-hero.js.)
import './styles/tokens.css';
import './styles/base.css';
import './styles/components.css';

const store = { get: k => { try { return localStorage.getItem(k); } catch (e) { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch (e) { /* private mode */ } } };

// theme: light unless the visitor chose dark (the <html> tag carries data-theme; the inline head script applies a stored choice)
const root = document.documentElement, dark = () => root.dataset.theme === 'dark';
for (const b of document.querySelectorAll('[data-theme-toggle]')) {
  const sync = () => b.setAttribute('aria-pressed', String(dark()));
  b.addEventListener('click', () => { const t = dark() ? 'light' : 'dark'; root.dataset.theme = t; store.set('lunarhaul.theme', t); sync(); });
  sync();
}
// reading depth: Simple (default) or Details; the same numbers in both. Pages that draw with JavaScript listen for 'depthchange'.
const depthBtns = [...document.querySelectorAll('[data-depth-set]')];
const syncDepth = () => { const d = root.dataset.depth === 'details' ? 'details' : 'simple'; for (const b of depthBtns) b.setAttribute('aria-pressed', String(b.dataset.depthSet === d)); };
for (const b of depthBtns) b.addEventListener('click', () => {
  root.dataset.depth = b.dataset.depthSet; store.set('lunarhaul.depth', b.dataset.depthSet); syncDepth();
  root.dispatchEvent(new CustomEvent('depthchange', { detail: b.dataset.depthSet }));
});
syncDepth();
for (const b of document.querySelectorAll('[data-menu]')) {
  const nav = document.getElementById(b.getAttribute('aria-controls'));
  b.addEventListener('click', () => { const open = !nav.classList.contains('open'); nav.classList.toggle('open', open); b.setAttribute('aria-expanded', String(open)); });
}

// F-66, F-82: the Systems, Simulators and About menus (disclosure buttons): open on click / Enter / Space, close on Escape (focus back on
// the button), on a click outside, and when focus leaves the menu; one open at a time
const menus = [...document.querySelectorAll('.nav-menu')];
const closeMenu = (m, refocus = false) => {
  if (!m.classList.contains('open')) return;
  m.classList.remove('open');
  const b = m.querySelector('.nav-menu-btn'); b.setAttribute('aria-expanded', 'false'); if (refocus) b.focus();
};
for (const m of menus) {
  const b = m.querySelector('.nav-menu-btn');
  b.addEventListener('click', () => {
    const open = !m.classList.contains('open');
    for (const o of menus) if (o !== m) closeMenu(o);
    m.classList.toggle('open', open); b.setAttribute('aria-expanded', String(open));
  });
  m.addEventListener('keydown', e => { if (e.key === 'Escape' && m.classList.contains('open')) { e.preventDefault(); e.stopPropagation(); closeMenu(m, true); } });
  m.addEventListener('focusout', e => { if (e.relatedTarget && !m.contains(e.relatedTarget)) closeMenu(m); });
}
if (menus.length) document.addEventListener('click', e => { for (const m of menus) if (!m.contains(e.target)) closeMenu(m); });

// F-82: "Where this comes from" on a number and the meaning of a glossary term: the popover's code loads the first time
// a visitor points at, focuses or taps one (src/ui/popover.js), then handles every later one itself
const POP = '.num[data-src], .term[data-def]';
let popLoading = null;
const firstPop = e => {
  const t = e.target instanceof Element && e.target.closest(POP);
  if (!t || popLoading) return;
  popLoading = import('./ui/popover.js').then(m => { for (const ev of ['pointerover', 'focusin', 'click']) document.removeEventListener(ev, firstPop); m.open(t, e.type === 'click'); });
};
for (const ev of ['pointerover', 'focusin', 'click']) document.addEventListener(ev, firstPop);

// download buttons for static figures: loaded only where the page's HTML has one
if (document.querySelector('[data-figure]')) import('./components/figure.js').then(m => m.mountFigures());

