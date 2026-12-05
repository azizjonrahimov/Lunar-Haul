// Traffic Control in 3D (F-82d; LEAD's four scene rules), a lazy chunk. The base on the real terrain at one daylight
// moment of its second-phase year (scene/diorama.js), with the Fleet's rover models, a name on every place the two
// scenes touch, the low Sun, a slow drift and orbit by drag. It draws what the page tells it (draw(state)); the page
// owns the film's clock, so the flat map and this view show the same moments.
//   road: one road of the scene package with one stretch marked narrow, a rover at each end
//   ring: the keep-out ring round the landing pad at its true radius, a rover inside and one outside, and the lander
// The lander is the package's own model for that landing, lifted above its pad by the page (the package's descent
// recordings are 1.1 MB and are not loaded here).
import * as THREE from 'three';
import '../ui/index.js';   // the label styles
import { reducedMotion } from '../ui/dom.js';
import { PLACE } from '../scene/places.js';
import { DAY, DIORAMA } from '../scene/diorama.js';
import { beside, heading, len } from './model.js';

const BASE = import.meta.env.BASE_URL;
const VIEW = { road: { az: 158, el: 40 }, ring: { az: 172, el: 56 } };   // where the camera stands round each scene's middle (degrees) and how high
const RING_COLOUR = { open: '#8a94a8', closing: '#FFB054', closed: '#FF5A4F' };
const DROP_M = 700;   // how high above its pad the lander starts in the film

// G: the page's geometry { road: { pts, narrow, mid, ends }, ring: { circle, R, window, landH, paths: [in, out], sites } }
// rovers: [{ id, name, colour, loaded }]
export async function createTrafficScene({ canvas, labelsHost, tier, rovers, G }) {
  const [{ createWorldScene }, { loadScene }] = await Promise.all([import('../world/v2-scene.js'), import('../world/scene-data.js')]);
  const sc = await createWorldScene({ canvas, labelsHost, tier });
  const pkg = await loadScene(`${BASE}scenes/${DAY.scene}/`), chunk = await pkg.chunk(pkg.chunkIndex(DAY.t));
  pkg.index.landings.sort((a, b) => a.t_h - b.t_h);
  const touched = new Set([...G.road.ends, ...G.ring.sites]);
  sc.setPackage(pkg, null, { rovers: false, siteLabel: n => (touched.has(n) && PLACE[n] ? { text: PLACE[n] } : null) });
  // on a phone the stage is a third as wide: smaller models and a higher, farther camera keep the road readable
  const phone = () => matchMedia('(max-width: 40rem)').matches;
  sc.setIconSizes(phone() ? { ...DIORAMA, vehicle: 38, landerDown: 54, site: 50 } : DIORAMA);
  // the road scene's moment: just ahead of the keep-out window, so the package's own ring is off and the earlier lander stands on the pad
  const QUIET = G.ring.window[0] - 0.01;
  let now = QUIET, scene = 'road';
  const still = () => sc.setTime(now, chunk);
  still();
  const ctl = sc.stage.director.controls;
  ctl.addEventListener('update', still);   // the lander keeps its size on screen as the camera moves
  ctl.mouseButtons.wheel = 0; ctl.touches.two = 0; ctl.touches.three = 0;   // the wheel and two fingers scroll and zoom the page

  // the lines on the ground
  const L = {
    road: sc.addPath(G.road.pts, { colour: '#c9d2e3', width: 5 }), narrow: sc.addPath(G.road.narrow, { colour: '#FFB054', width: 12 }),
    ring: sc.addPath(G.ring.circle, { colour: RING_COLOUR.open, width: 12 }), ways: G.ring.paths.map(p => sc.addPath(p, { colour: '#c9d2e3', width: 5 })),
  };
  // a small marker in the middle of the narrow stretch carries its name
  const post = sc.addProp(new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ color: '#FFB054', toneMapped: false })), { px: 8, size: 1 });
  post.place(G.road.mid[0], G.road.mid[1]);
  const narrowLabel = sc.stage.labels.add({ id: 'narrow', text: 'Narrow road', object: post.mesh, anchor: new THREE.Vector3(0, 1.4, 0) });
  narrowLabel.pill.dataset.tone = 'narrow';

  const cast = rovers.map(r => {
    const a = sc.addActor(r.id, { id: r.id, text: r.name, colour: r.colour });
    a.label.pill.style.borderColor = r.colour; a.label.pill.style.borderWidth = '2px';
    if (r.loaded) sc.addProp(new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), sc.terrain.shadeWithHorizon(new THREE.MeshStandardMaterial({ color: '#ffb054', roughness: 0.6 }))), { px: 20, size: 1 }).onto(a);
    return { ...r, actor: a, last: null };
  });

  // the camera: the scene's places in view, the Sun to one side; a slow turn keeps it alive
  const centreOf = names => { const P = names.map(n => sc.sitePos(n)), c = P.reduce((s, p) => s.add(p), new THREE.Vector3()).multiplyScalar(1 / P.length); return { c, spread: Math.max(...P.map(p => p.distanceTo(c))) }; };
  const FRAME = { road: centreOf(G.road.ends), ring: { c: sc.sitePos(G.ring.sites[0]), spread: G.ring.R * 1.12 } };
  const frame = (instant = true) => {
    const { c, spread } = FRAME[scene], ph = phone();
    const d = spread * (scene === 'ring' ? (ph ? 3.9 : 2.75) : (ph ? 3.3 : 2.7)), az = VIEW[scene].az * Math.PI / 180, el = (VIEW[scene].el + (ph ? 12 : 0)) * Math.PI / 180;
    // a phone: the whole view moves away from the camera, so the scene sits below the text box at the top of the stage
    const back = ph ? spread * 0.34 : 0, x = c.x - Math.sin(az) * back, z = c.z - Math.cos(az) * back;
    return ctl.setLookAt(x + Math.sin(az) * Math.cos(el) * d, c.y + Math.sin(el) * d, z + Math.cos(az) * Math.cos(el) * d, x, c.y, z, !(instant || reducedMotion()));
  };

  // which scene is on stage
  function show(name, { instant = false } = {}) {
    scene = name;
    const road = name === 'road';
    L.road.show(road); L.narrow.show(road); L.ring.show(!road); for (const w of L.ways) w.show(!road);
    post.mesh.visible = road; sc.stage.labels.setHidden('narrow', !road);
    // a phone has room for the names of this scene's places only
    const mine = new Set(road ? G.road.ends : G.ring.sites);
    for (const n of touched) sc.stage.labels.setHidden('site-' + n, phone() && !mine.has(n));
    return frame(instant);
  }

  // state: { rovers: [{ path, d (metres along it), back (drives it the other way), side (metres beside the road), note }], ring: 'open' | 'closing' | 'closed', lander: null | 0..1 }
  function draw(state) {
    state.rovers.forEach((s, i) => {
      const r = cast[i], pt = beside(s.path, s.d, s.side, s.back), d = Math.max(0, Math.min(len(s.path), s.d));
      r.actor.place(pt[0], pt[1], heading(s.path, d) + (s.back ? 180 : 0));
      if (r.last !== null) r.actor.roll(Math.abs(s.d - r.last));
      r.last = s.d;
      r.actor.label.setText(s.note ? `${r.name}: ${s.note}` : r.name);
      r.actor.label.pill.dataset.tone = s.tone || '';
    });
    if (scene === 'ring') {
      L.ring.setColour(RING_COLOUR[state.ring]);
      const [w0] = G.ring.window, down = state.lander !== null;
      // before the ring closes: a moment just ahead of the window (the package's own ring is off); closed: inside it
      now = down ? G.ring.landH + 1e-4 : state.ring === 'closed' ? w0 + 0.01 : w0 - 0.01;
      sc.setLanders({ hidden: !down, lift: down ? (1 - state.lander) ** 2 * DROP_M : 0 });
    } else { now = QUIET; sc.setLanders(); }
    still(); sc.stage.invalidate();
  }

  await show('road', { instant: true });
  if (!reducedMotion()) sc.stage.director.autoRotate(0.5);
  canvas.tabIndex = 0; sc.stage.director.bindKeys(canvas);

  return { sc, show, draw, frame, animate: fn => sc.stage.animate(fn), pause: v => sc.stage.pause(v), dispose() { sc.dispose(); } };
}
