// Cargo Dispatch in 3D (F-82; LEAD's four scene rules), a lazy chunk. The base on the real terrain at one daylight moment
// of its second-phase year (scene/diorama.js), with the Fleet's rover models placed where this page's rovers stand, a
// name on every place a rover or the route touches, the low Sun, a slow drift and orbit by drag. play() runs the short
// film: the bids pop up one after another, the best lights and the others dim, its route lights up on the ground, the
// rover drives it, picks the load up at the pad and brings it in while a clock counts the Moon minutes.
// The lines on the ground are the terrain routes of the scene package (the ones the Explorer shows); the times are
// worked out by the page from the base's road list (bids.js), as the simulation does.
import * as THREE from 'three';
import '../ui/index.js';   // the label styles
import { reducedMotion } from '../ui/dom.js';
import { PLACE } from '../scene/places.js';
import { DAY, DIORAMA } from '../scene/diorama.js';

const BASE = import.meta.env.BASE_URL;
const STOP_M = 190, CRATE_M = 85, END_M = 170;   // metres along the road: where a rover waits by the pad, where the load lies, and how far short of the base's middle the drive ends (the buildings are drawn larger than life)
const VIEW = { az: 172, el: 30 };   // where the camera stands round the scene's middle (degrees; 180 is due north of it) and how high
const ease = u => (u < 0.5 ? 2 * u * u : 1 - 2 * (1 - u) * (1 - u));

// rovers: [{id, name, at, colour}], job: {from, to}
export async function createDispatchScene({ canvas, labelsHost, tier, rovers, job }) {
  const [{ createWorldScene }, { loadScene }] = await Promise.all([import('../world/v2-scene.js'), import('../world/scene-data.js')]);
  const sc = await createWorldScene({ canvas, labelsHost, tier });
  const pkg = await loadScene(`${BASE}scenes/${DAY.scene}/`), chunk = await pkg.chunk(pkg.chunkIndex(DAY.t));
  pkg.index.landings.sort((a, b) => a.t_h - b.t_h);
  const touched = new Set([job.from, job.to, ...rovers.map(r => r.at)]);
  sc.setPackage(pkg, null, { rovers: false, siteLabel: n => (touched.has(n) && PLACE[n] ? { text: PLACE[n] } : null) });
  sc.setIconSizes(DIORAMA);
  const still = () => sc.setTime(DAY.t, chunk);   // one moment: the Sun, the lander on its pad, the cargo waiting
  still();
  const ctl = sc.stage.director.controls;
  ctl.addEventListener('update', still);   // the lander keeps its size on screen as the camera moves
  ctl.mouseButtons.wheel = 0; ctl.touches.two = 0; ctl.touches.three = 0;   // the wheel and two fingers scroll and zoom the page

  // the roads: a leg of the package between two places (pads are named with their standoff there), either way round
  const S = pkg.index.sites, pad = n => (n.startsWith('PAD') ? n + '@1' : n);
  const leg = (a, b) => {
    let r = pkg.routes.find(q => q.leg === `${pad(a)}->${pad(b)}` && q.lighting !== 'night'); if (r) return sc.routePoints(r);
    r = pkg.routes.find(q => q.leg === `${pad(b)}->${pad(a)}` && q.lighting !== 'night'); if (r) return sc.routePoints(r).reverse();
    return [[S[a][0], S[a][1]], [S[b][0], S[b][1]]];   // no such road in the package: a straight line
  };
  const len = p => { let d = 0; for (let i = 1; i < p.length; i++) d += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); return d; };
  // the point d metres along a path, and the path cut there
  const along = (p, d) => { for (let i = 1; i < p.length; i++) { const s = Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); if (d <= s || i === p.length - 1) { const f = s ? Math.min(1, d / s) : 0; return { i, pt: [p[i - 1][0] + f * (p[i][0] - p[i - 1][0]), p[i - 1][1] + f * (p[i][1] - p[i - 1][1])] }; } d -= s; } return { i: 1, pt: p[0] }; };
  const from = (p, d) => { const c = along(p, d); return [c.pt, ...p.slice(c.i)]; };
  const upTo = (p, d) => { const c = along(p, d); return [...p.slice(0, c.i), c.pt]; };
  const out = (p => upTo(p, len(p) - Math.min(END_M, len(p) * 0.25)))(leg(job.from, job.to)), stopAt = Math.min(STOP_M, len(out) * 0.3), drop = from(out, stopAt), cratePt = along(out, Math.min(CRATE_M, stopAt * 0.45)).pt;

  const crate = sc.addProp(new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), sc.terrain.shadeWithHorizon(new THREE.MeshStandardMaterial({ color: '#ffb054', roughness: 0.6 }))), { px: 20, size: 1 });
  const cast = rovers.map(r => {
    // to the pad: the road from where the rover stands, stopping beside the load; a rover already at the pad waits there
    const toPad = r.at === job.from ? [] : (p => upTo(p, Math.max(0, len(p) - stopAt)))(leg(r.at, job.from));
    const pick = toPad.length ? [...toPad, drop[0]] : [], path = [...pick, ...drop.slice(pick.length ? 1 : 0)];
    const a = sc.addActor(r.id, { id: r.id, text: r.name, colour: r.colour });
    a.label.pill.style.borderColor = r.colour; a.label.pill.style.borderWidth = '2px';
    return { ...r, actor: a, path, pickAt: len(pick), total: len(path), start: path[0], line: null };
  });
  const heading = (p, d) => { const a = along(p, Math.max(0, d - 6)).pt, b = along(p, Math.min(len(p), d + 6)).pt; return Math.atan2(b[0] - a[0], b[1] - a[1]) * 180 / Math.PI; };

  // the camera: every touched place in view, the pad in front and the Sun to one side; a slow turn keeps it alive
  const P = [...touched].map(n => sc.sitePos(n)), c = P.reduce((s, p) => s.add(p), new THREE.Vector3()).multiplyScalar(1 / P.length);
  const spread = Math.max(...P.map(p => p.distanceTo(c)));
  const frame = (instant = true) => {
    const d = spread * (matchMedia('(max-width: 40rem)').matches ? 3.7 : 2.2), az = VIEW.az * Math.PI / 180, el = VIEW.el * Math.PI / 180;
    return ctl.setLookAt(c.x + Math.sin(az) * Math.cos(el) * d, c.y + Math.sin(el) * d, c.z + Math.cos(az) * Math.cos(el) * d, c.x, c.y, c.z, !(instant || reducedMotion()));
  };
  await frame();
  if (!reducedMotion()) sc.stage.director.autoRotate(0.5);
  canvas.tabIndex = 0; sc.stage.director.bindKeys(canvas);

  let run = 0;   // a newer reset() or play() ends the film before it
  function reset(state = {}) {
    run++;
    for (const r of cast) {
      r.line?.remove(); r.line = null;
      r.actor.place(r.start[0], r.start[1], heading(r.path, 0));
      const away = state.away?.includes(r.id);
      r.actor.label.setText(away ? `${r.name}: busy` : r.name); r.actor.dim(!!away); delete r.actor.label.pill.dataset.tone;
    }
    crate.place(cratePt[0], cratePt[1]); crate.mesh.visible = true;
    sc.stage.invalidate();
  }

  // bids: [{id, text, wins, out}] in the page's order; hooks: say(step, bid), clock(fraction of the drive, 0..1)
  // steps: 'bids', 'win', 'none', 'drive', 'done'. Resolves true when the film ran to its end.
  async function play(bids, hooks = {}, { instant = reducedMotion() } = {}) {
    reset({ away: bids.filter(b => b.away).map(b => b.id) });
    const me = run, live = () => me === run, wait = ms => new Promise(r => setTimeout(r, instant ? 0 : ms));
    const win = bids.find(b => b.wins), W = win && cast.find(r => r.id === win.id);
    hooks.say?.('bids');
    await wait(450);
    for (const b of bids) {
      if (!live()) return false;
      const r = cast.find(x => x.id === b.id);
      r.actor.label.setText(`${r.name}: ${b.text}`); r.actor.label.pill.dataset.tone = 'bid'; sc.stage.invalidate();
      await wait(620);
    }
    if (!live()) return false;
    for (const r of cast) { r.actor.dim(r !== W); r.actor.label.pill.dataset.tone = r === W ? 'win' : ''; }
    if (!W) { hooks.say?.('none'); return true; }
    hooks.say?.('win', win);
    await wait(650);
    if (!live()) return false;
    for (const b of bids) if (!b.away) cast.find(x => x.id === b.id).actor.label.setText(cast.find(x => x.id === b.id).name);   // no time beside the route (see main.js: film)
    W.line = sc.addPath(W.path, { colour: '#FF8B3D' });
    const drive = d => {
      const { pt } = along(W.path, d); W.actor.place(pt[0], pt[1], heading(W.path, d));
      if (d >= W.pickAt - 0.5 && !crate.carried) crate.onto(W.actor);
    };
    if (instant) { W.line.setProgress(1); drive(W.total); hooks.clock?.(1); hooks.say?.('done', win); return true; }
    await new Promise(done => { const t0 = performance.now(); sc.stage.animate((dt, now) => { if (!live()) { done(); return false; } const u = Math.min(1, (now - t0) / 450); W.line.setProgress(u); if (u >= 1) done(); return u < 1; }); });
    if (!live()) return false;
    hooks.say?.('drive', win);
    await new Promise(done => {
      const T = 4600, t0 = performance.now(); let last = 0;
      sc.stage.animate((dt, now) => {
        if (!live()) { done(); return false; }
        const u = Math.min(1, (now - t0) / T), d = ease(u) * W.total;
        drive(d); W.actor.roll(d - last); last = d; hooks.clock?.(ease(u));
        if (u >= 1) done();
        return u < 1;
      });
    });
    if (!live()) return false;
    hooks.say?.('done', win);
    return true;
  }

  reset();
  return { sc, reset, play, frame, pause: v => sc.stage.pause(v), dispose() { run++; sc.dispose(); } };
}
