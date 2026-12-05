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
  // the 3D part is fetched after first paint, and not at all with Save-Data
  if (!navigator.connection?.saveData)
    (window.requestIdleCallback || (f => setTimeout(f, 400)))(() => import('./home-hero-3d.js').then(m => m.offer(root, { say, pick, onScene: s => { scene = s; } })), { timeout: 2500 });
}
