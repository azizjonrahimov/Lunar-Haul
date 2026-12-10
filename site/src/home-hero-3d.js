// Home stage, the 3D part (F-82c), loaded by home-hero.js after first paint. On capable graphics it starts by itself
// (weaker graphics get a button): the /explore/ scene of the base's second-phase year on the real terrain, at 5 min a second with quiet stretches
// skipped and each landing slowed down (the shared time-scale label shows the speed). Every place carries its plain
// name on the ground; a name is a button, and so are the six buttons under the stage: each flies the camera to its
// place or follows a lander or a rover. A slow turn keeps the view alive; drag turns it; Pause stops everything.
import './ui/index.js';   // the label and time-scale styles
import { reducedMotion } from './ui/dom.js';
import { detectTier } from './stage/tier.js';
import { createTimescale, hoursText, landingX, landingPrefix } from './ui/timescale.js';
import { PLACE, VEHICLE } from './scene/places.js';
import { STILL } from './home-hero.js';
import { DAY, DIORAMA } from './scene/diorama.js';

const BASE = import.meta.env.BASE_URL;
const SITE_SPOT = { PAD_A: 'pad', BASE: 'base', POWER: 'power' };   // a place whose label presses a button under the stage

export async function offer(root, hooks) {
  const info = await detectTier();
  if (info.tier < 1) return;   // no 3D graphics here: the picture stays
  const go = root.querySelector('#home-3d');
  const start = async () => {
    go.disabled = true; go.textContent = 'Loading the base';
    try { await build(root, Math.min(2, info.tier), hooks); }
    catch (e) { console.error(e); hooks.say.textContent = 'The 3D view did not load here. The picture shows the same base.'; }
    go.hidden = true;
  };
  // good graphics and motion allowed: the scene starts by itself once the page is idle (LEAD's review of F-82c).
  // Weak or software graphics get a button to try it; so does a visitor who asked for less motion (it opens paused).
  if (info.tier >= 2 && !reducedMotion()) { (window.requestIdleCallback || (f => setTimeout(f, 600)))(start, { timeout: 2500 }); return; }
  go.textContent = info.tier >= 2 ? 'Show it in 3D' : 'Try 3D anyway';
  go.hidden = false;
  go.addEventListener('click', start, { once: true });
}

async function build(root, tier, hooks) {
  const [{ createWorldScene }, { loadScene }, { motionIndex, quietJump }] = await Promise.all([import('./world/v2-scene.js'), import('./world/scene-data.js'), import('./world/quiet.js')]);
  const canvas = root.querySelector('.hero-canvas');
  const sc = await createWorldScene({ canvas, labelsHost: root.querySelector('.hero-labels'), tier });
  const pkg = await loadScene(`${BASE}scenes/${DAY.scene}/`);
  const chunks = await Promise.all(pkg.index.chunks.map((_, k) => pkg.chunk(k)));
  pkg.index.landings.sort((a, b) => a.t_h - b.t_h);
  const motion = motionIndex(pkg, chunks), ts = createTimescale({ value: 300, picker: false, keys: false, url: false });
  root.querySelector('.home-stage').append(ts.el);
  sc.setPackage(pkg, null, { siteLabel: name => PLACE[name] ? { text: PLACE[name], onSelect: SITE_SPOT[name] ? () => hooks.pick(SITE_SPOT[name]) : undefined } : null,
    vehicleLabel: v => ({ text: VEHICLE[v.cls] || 'Rover', code: v.cls }) });
  // a diorama: buildings, rovers and landers are drawn larger than life so a visitor can see them from across the base
  sc.shots(); sc.setIconSizes(DIORAMA); sc.setSunDisc(true);
  const idx = pkg.index, night = t => idx.nights.some(([a, b]) => t >= a && t < b);
  let time = 0;
  const set = t => { time = Math.max(0, Math.min(idx.horizon_h - 0.01, t)); sc.setTime(time, chunks[pkg.chunkIndex(time)]); };
  // the scene opens on the still's own moment and view, so it fades in over the same picture
  const ctl = sc.stage.director.controls;
  const view = (v = STILL.tall) => {   // F-89: the stage is 4:3 at every width, so one crop
    const tgt = sc.sitePos('BASE').lerp(sc.sitePos('PAD_A'), STILL.f); tgt.y += v.lift;
    const az = STILL.az * Math.PI / 180, el = STILL.el * Math.PI / 180;
    return ctl.setLookAt(tgt.x + Math.sin(az) * Math.cos(el) * v.dist, tgt.y + Math.sin(el) * v.dist, tgt.z + Math.cos(az) * Math.cos(el) * v.dist, tgt.x, tgt.y, tgt.z, false);
  };
  set(STILL.t); await view();
  ctl.mouseButtons.wheel = 0; ctl.touches.two = 0; ctl.touches.three = 0;   // the wheel and two fingers scroll and zoom the page, not the scene
  if (!reducedMotion()) sc.stage.director.autoRotate(1.2);   // a full turn in five minutes
  let follow = null;   // 'landers' or 'rovers': the camera stays on it
  sc.stage.animate(dt => {
    const act = sc.activeLandings[0], landing = !!act, toTd = act ? (act.t_h - time) * 3600 : Infinity, lx = act ? landingX(toTd, ts.x) : 0, rate = landing ? lx / 3600 : ts.h;
    ts.override(landing ? lx : null, landingPrefix(toTd));
    let next = time + dt * rate;
    const s0 = !landing && sc.nextLandingStart ? sc.nextLandingStart(time) : Infinity;
    if (s0 <= next) next = s0 + 1e-4;
    else if (!landing) { const j = quietJump(time, rate, motion, s0); if (j !== null && j > next) { ts.toast(`Skipped ${hoursText(j - time)}, nothing moving`); next = j; } }
    set(next >= idx.horizon_h - 0.02 ? 0 : next);
    if (follow) { const tg = sc.followTarget(follow, time, null); if (tg) ctl.moveTo(tg.pos.x, tg.pos.y, tg.pos.z, true); }
    return true;
  });
  canvas.classList.add('on'); canvas.tabIndex = 0; root.querySelector('.home-stage').classList.add('is-3d');
  sc.stage.director.bindKeys(canvas);

  // the buttons under the stage and the names on the ground
  hooks.onScene({
    focus(s) {
      follow = null;
      sc.stage.labels.setPressed(s.site ? 'site-' + s.site : null);
      if (s.site) return sc.frameAt(sc.sitePos(s.site), 420, 20, 35);
      if (s.kind === 'sun') return sc.frameAt(sc.sitePos('BASE'), 900, 5, 180);   // from the shadow side, looking at the low Sun
      if (s.kind === 'landers' && !sc.activeLandings[0]) { const t0 = sc.nextLandingStart(time); if (Number.isFinite(t0)) set(t0 + 1e-4); }
      const tg = sc.followTarget(s.kind, time, null);
      if (tg) { follow = s.kind; sc.frameAt(tg.pos, s.kind === 'landers' ? 320 : 160, 18, 35); }
    },
  });

  // pause: the button, off screen, a hidden tab; under reduced motion the year opens paused (the button says Play)
  const btn = root.querySelector('#home-pause'); let user = reducedMotion();
  let hidden = document.hidden, offscreen = false;
  const apply = () => sc.stage.pause(user || hidden || offscreen), label = () => { btn.textContent = user ? 'Play' : 'Pause'; btn.setAttribute('aria-pressed', String(user)); };
  btn.hidden = false; label(); apply();
  btn.addEventListener('click', () => { user = !user; label(); apply(); });
  document.addEventListener('visibilitychange', () => { hidden = document.hidden; apply(); });
  new IntersectionObserver(([e]) => { offscreen = !e.isIntersecting; apply(); }, { threshold: 0.05 }).observe(root);
  hooks.say.textContent = 'The base, one year sped up. Drag to look around, or pick a thing below.';
  // dev only: take the still again. still('wide' | 'tall') -> {img: {width: data URL}, marks: per cent positions}
  if (import.meta.env.DEV) window.__hero = { sc, pkg, chunks, set, pause: v => sc.stage.pause(v), get time() { return time; },
    // F-93: the rovers' places in the still's own view, n steps over `hours` from the still's moment (per cent of the
    // frame, null when out of view), for the phone's moving lights (public/hero/lights.json)
    async lights(hours = 6, n = 120) {
      const raf = () => new Promise(r => requestAnimationFrame(r));
      // the stage at the still's own size, so the lights' per cent places land on the picture (as still() does)
      const v = STILL.tall, st = root.querySelector('.home-stage');
      sc.stage.pause(true); sc.stage.director.autoRotate(0);
      Object.assign(st.style, { width: v.w + 'px', height: v.h + 'px', maxHeight: 'none', aspectRatio: 'auto' });
      for (let i = 0; i < 5; i++) { set(STILL.t); await view(v); sc.stage.invalidate(); await raf(); }
      const [W, H] = sc.stage.size, paths = {};
      for (let i = 0; i < n; i++) {
        set(STILL.t + hours * i / n);
        for (const q of sc.vehicles) {
          if (!/^(LTV|HAUL|MICRO)/.test(q.cls)) continue;
          const p = q.group.visible && sc.project(q.group.position), key = q.cls + q.id;
          (paths[key] ||= Array(n).fill(null))[i] = p && p[0] >= 0 && p[0] <= W && p[1] >= 0 && p[1] <= H ? [+(p[0] / W * 100).toFixed(2), +(p[1] / H * 100).toFixed(2)] : null;
        }
      }
      for (const k of Object.keys(paths)) { const pts = paths[k].filter(Boolean); const moved = pts.length > 1 && Math.hypot(pts[0][0] - pts.at(-1)[0], pts[0][1] - pts.at(-1)[1]) + pts.reduce((m, p, i) => i ? m + Math.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1]) : 0, 0); if (!moved || moved < 3) delete paths[k]; }
      return { view: 'tall', t0: STILL.t, hours, n, paths };
    },
    async still(which = 'wide', widths = which === 'wide' ? [1280, 800] : [800, 480]) {
      const v = STILL[which], st = root.querySelector('.home-stage'), raf = () => new Promise(r => requestAnimationFrame(r));
      sc.stage.pause(true); sc.stage.director.autoRotate(0); sc.stage.labels.show(false);
      Object.assign(st.style, { width: v.w + 'px', height: v.h + 'px', maxHeight: 'none', aspectRatio: 'auto' });
      for (let i = 0; i < 5; i++) { set(STILL.t); await view(v); sc.stage.invalidate(); await raf(); }
      const [W, H] = sc.stage.size, pr = p => { const q = sc.project(p); return q && [+(q[0] / W * 100).toFixed(1), +(q[1] / H * 100).toFixed(1)]; }, img = {};
      for (const w of widths) { const c = document.createElement('canvas'); c.width = w; c.height = Math.round(w * H / W); const g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(canvas, 0, 0, c.width, c.height); img[w] = c.toDataURL('image/webp', 0.8); }
      return { img, marks: { sites: Object.fromEntries(Object.keys(idx.sites).map(n => [n, pr(sc.sitePos(n))])), rovers: Object.fromEntries(sc.vehicles.filter(q => q.group.visible).map(q => [q.cls + q.id, pr(q.group.position)])) } };
    } };
}
