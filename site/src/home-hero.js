// Home stage (F-82c). First paint is a still of the base, a frame of the 3D scene, with the names of the things in it
// written on the picture. Six buttons name the same things: press one (or its name in the picture) and the line by the
// stage says what it does, in one sentence, and a ring marks it in the picture. Where the graphics can take it the base
// then starts in 3D by itself on the real terrain (home-hero-3d.js, a lazy chunk), opening on the still's own view: one
// year of the model playing, the places labelled on the ground, and each button also flies the camera to its place.
// The view can be paused (WCAG 2.2.2).
// The still: the P2 package at STILL.t, the camera below, the DIORAMA icon sizes, labels off, saved from the canvas as
// WebP (quality 0.8) at 1280 x 582 (wide) and 800 x 600 (tall). In a dev server, window.__hero.still('wide' | 'tall')
// returns the picture and the positions of the marks (index.html: --x/--y wide, --xn/--yn tall, in per cent).
// Its CSS (home-hero.css) is inlined into index.html at build time (<!--@hero-css-->).

import { DAY } from './scene/diorama.js';

// site: the place the camera flies to in 3D; kind: what the camera follows
export const SPOTS = [
  { id: 'pad', label: 'Landing pad', site: 'PAD_A', say: 'Landers touch down here, away from the base. That keeps their dust off the base.' },
  { id: 'lander', label: 'Lander', kind: 'landers', say: 'A lander brings cargo down from space and sets it on the pad.' },
  { id: 'rover', label: 'Rover', kind: 'rovers', say: 'Rovers carry the cargo from the pad to where it is needed.' },
  { id: 'base', label: 'Home base', site: 'BASE', say: 'The crew lives and works here. Most of the cargo ends up here.' },
  { id: 'power', label: 'Power station', site: 'POWER', say: 'Tall solar towers catch the low sunlight and turn it into power.' },
  { id: 'sun', label: 'The Sun', kind: 'sun', say: 'Near the south pole the Sun stays low. Shadows are long, and some craters never see light.' },
];

// the moment and the camera of the still: aimed at a point f of the way from the home base to the landing pad (lifted
// by lift metres), from az degrees round it and el degrees up, dist metres away
export const STILL = { t: DAY.t, f: 0.66, az: 136, el: 19, wide: { dist: 900, lift: -28, w: 1280, h: 582 }, tall: { dist: 980, lift: 40, w: 800, h: 600 } };

const root = document.querySelector('[data-home]');
if (root) {
  const say = root.querySelector('#home-say'), host = root.querySelector('#home-spots');
  const marks = [...root.querySelectorAll('.home-mark')];
  for (const m of marks) m.querySelector('button').addEventListener('click', () => pick(m.dataset.spot));
  let scene = null;   // set by the 3D chunk once the scene runs: {focus(spot), press(id)}
  const pick = id => {
    const s = SPOTS.find(x => x.id === id); if (!s) return;
    say.textContent = s.say;
    for (const b of host.children) b.setAttribute('aria-pressed', String(b.dataset.spot === id));
    for (const m of marks) m.toggleAttribute('data-on', m.dataset.spot === id);
    scene?.focus(s);
  };
  for (const s of SPOTS) {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'btn'; b.dataset.spot = s.id; b.textContent = s.label; b.setAttribute('aria-pressed', 'false');
    b.addEventListener('click', () => pick(s.id));
    host.append(b);
  }
  // F-93: until (or unless) the 3D view runs, the still is kept alive: a slow pan, and the rovers' lights moving along
  // the roads, at places taken from the 3D scene (public/hero/lights.json, inlined at build time when it exists; a few kB). Off under reduced motion, paused
  // off screen or in a hidden tab, and stopped for good once the 3D scene takes over.
  const stage = root.querySelector('.home-stage'), frame = root.querySelector('.home-frame');
  let lights = null;
  if (!matchMedia('(prefers-reduced-motion: reduce)').matches && frame)
    try { const el = document.getElementById('home-lights-data'); if (el && !stage.classList.contains('is-3d')) lights = alive(stage, frame, JSON.parse(el.textContent)); } catch { /* no lights: the still stays still */ }
  const stopLights = () => { lights?.stop(); lights = null; };
  // the 3D part is fetched after first paint, and not at all with Save-Data
  if (!navigator.connection?.saveData)
    (window.requestIdleCallback || (f => setTimeout(f, 400)))(() => import('./home-hero-3d.js').then(m => m.offer(root, { say, pick, onScene: s => { scene = s; stopLights(); } })), { timeout: 2500 });
}

// the moving lights: one glowing dot per rover, eased between the sampled places; a loop of `hours` of base time in 24 s
function alive(stage, frame, d) {
  const NS = 'http://www.w3.org/2000/svg', svg = document.createElementNS(NS, 'svg');
  svg.setAttribute('class', 'home-lights'); svg.setAttribute('viewBox', '0 0 100 100'); svg.setAttribute('preserveAspectRatio', 'none'); svg.setAttribute('aria-hidden', 'true');
  const tracks = Object.values(d.paths).map(p => { const c = document.createElementNS(NS, 'ellipse'); c.setAttribute('rx', '0.9'); c.setAttribute('ry', '1.2'); svg.append(c); return { p, c }; });
  frame.append(svg); stage.classList.add('alive');
  const LOOP = 24000; let raf = 0, t0 = performance.now(), on = true, seen = true;
  const step = now => {
    raf = 0; const f = ((now - t0) % LOOP) / LOOP * (d.n - 1), i = Math.floor(f), u = f - i;
    for (const { p, c } of tracks) {
      const a = p[i], b = p[Math.min(i + 1, d.n - 1)];
      if (!a || !b) { c.style.opacity = '0'; continue; }
      c.setAttribute('cx', a[0] + (b[0] - a[0]) * u); c.setAttribute('cy', a[1] + (b[1] - a[1]) * u); c.style.opacity = '1';
    }
    if (on && seen && !document.hidden) raf = requestAnimationFrame(step);
  };
  const kick = () => { if (!raf && on && seen && !document.hidden) raf = requestAnimationFrame(step); };
  document.addEventListener('visibilitychange', kick);
  const io = new IntersectionObserver(([e]) => { seen = e.isIntersecting; stage.classList.toggle('paused', !seen); kick(); }); io.observe(stage);
  kick();
  return { stop() { on = false; cancelAnimationFrame(raf); io.disconnect(); svg.remove(); stage.classList.remove('alive'); } };
}
