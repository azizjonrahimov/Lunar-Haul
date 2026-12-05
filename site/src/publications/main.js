// Publications (F-91): the page is plain HTML written at build time (lib/papers.mjs). "Cite" opens the browser's own
// popover; this script adds the Copy button's work and opens an "Earlier papers" entry when a link points at it.
import './publications.css';
import '../styles/pictures.css';

for (const b of document.querySelectorAll('.pub-cite [data-copy]')) {
  b.addEventListener('click', async () => {
    const text = b.closest('.pub-cite').querySelector('pre').textContent;
    try { await navigator.clipboard.writeText(text); b.textContent = 'Copied'; }
    catch (e) {   // no clipboard permission: select the text, so one key press copies it
      const r = document.createRange(); r.selectNodeContents(b.closest('.pub-cite').querySelector('pre'));
      const s = getSelection(); s.removeAllRanges(); s.addRange(r); b.textContent = 'Selected: press Ctrl+C';
    }
    setTimeout(() => { b.textContent = 'Copy'; }, 2500);
  });
}

// a link to an older paper (#r1, #v3, #v2) or to an expander opens it first
function reveal() {
  const t = location.hash.length > 1 && document.getElementById(decodeURIComponent(location.hash.slice(1)));
  const d = t && t.closest('details');
  if (d && !d.open) { d.open = true; t.scrollIntoView(); }
}
addEventListener('hashchange', reveal); reveal();
