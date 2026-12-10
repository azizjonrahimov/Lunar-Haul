// About (F-82f): "What changed, and when" as a timeline. The dates become buttons along a track; one change shows at a
// time. Without JavaScript the six changes stay a plain list.
import './about.css';
import '../styles/pictures.css';

const list = document.getElementById('ab-list'), items = [...list.children], dots = document.getElementById('ab-dots');
items.forEach((li, i) => {
  const b = document.createElement('button'); b.type = 'button'; b.dataset.i = i;
  b.innerHTML = `<span class="dot" aria-hidden="true"></span><span class="d">${li.dataset.date}</span>`;
  b.setAttribute('aria-label', `${li.dataset.date}: ${li.querySelector('h3').textContent}`);
  dots.append(b);
});
function show(i) {
  items.forEach((li, k) => { li.hidden = k !== i; });
  [...dots.children].forEach((b, k) => { b.setAttribute('aria-pressed', String(k === i)); b.classList.toggle('past', k < i); });
}
dots.addEventListener('click', e => { const b = e.target.closest('button'); if (b) show(+b.dataset.i); });
dots.addEventListener('keydown', e => {
  const k = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0; if (!k) return;
  const i = Math.max(0, Math.min(items.length - 1, +(document.activeElement?.dataset.i ?? 0) + k));
  dots.children[i].focus(); show(i); e.preventDefault();
});
list.classList.add('on'); dots.parentElement.hidden = false;
show(items.length - 1);   // the newest change first
