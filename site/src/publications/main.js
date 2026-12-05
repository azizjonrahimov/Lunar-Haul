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

// F-95: a figure thumbnail opens large, with its caption in plain words; without the script the link opens the picture
const big = document.getElementById('pub-big');
if (big?.showModal) {
  big.innerHTML = '<div class="pub-big-head"><h3 id="pub-big-h"></h3><button class="btn" type="button" data-close>Close</button></div><img alt=""><p class="pub-big-say"></p><p class="small"><a class="pub-big-png" href="">Open the picture by itself</a></p>';
  document.addEventListener('click', e => {
    const a = e.target.closest('.pub-fig'); if (!a || e.ctrlKey || e.metaKey || e.shiftKey) return;
    e.preventDefault();
    const card = a.closest('.pub'), title = card?.querySelector('h2')?.textContent.trim();
    big.querySelector('h3').textContent = `Figure ${a.dataset.n}${title ? ` of “${title}”` : ''}`;
    const img = big.querySelector('img'); img.src = a.href; img.alt = a.querySelector('img').alt;
    big.querySelector('.pub-big-say').textContent = a.dataset.caption; big.querySelector('.pub-big-png').href = a.href;
    big.returnTo = a; big.showModal();
  });
  big.querySelector('[data-close]').addEventListener('click', () => big.close());
  big.addEventListener('click', e => { if (e.target === big) big.close(); });   // a click on the backdrop
  big.addEventListener('close', () => big.returnTo?.focus());
}
