// Fault Detection in 3D (F-82d; LEAD's four scene rules), a lazy chunk. The base on the real terrain at one daylight
// moment of its second-phase year (scene/diorama.js), close up: two of the Fleet's rovers on the road between the
// home base and the building site, a name on every place in view, the low Sun, a slow drift and orbit by drag. It
// draws what the page tells it (draw(state)); the page owns the film's clock, so the flat view and this one show the
// same moments. At this distance the rovers are drawn at their true size, so the metres of the drift are true metres.
import * as THREE from 'three';
import '../ui/index.js';   // the label styles
import { reducedMotion } from '../ui/dom.js';
import { PLACE } from '../scene/places.js';
import { DAY, DIORAMA } from '../scene/diorama.js';

const BASE = import.meta.env.BASE_URL;
const VIEW = { az: 45, el: 40 };   // the camera stands to the south-east of the two rovers, on the sunlit side
const COLOUR = { true: '#edf1f7', off: '#FF8B3D', flag: '#FF5A4F' };
const NEAR_M = 200;                // places this near the two rovers get their name

// G: the page's geometry { sites, road, A, B, range, u }; cast: { checker, hauler }: { id (vehicle class), name, colour }
export async function createFaultScene({ canvas, labelsHost, tier, G, cast, flagOffM }) {
  const [{ createWorldScene }, { loadScene }] = await Promise.all([import('../world/v2-scene.js'), import('../world/scene-data.js')]);
  const sc = await createWorldScene({ canvas, labelsHost, tier });
  const pkg = await loadScene(`${BASE}scenes/${DAY.scene}/`), chunk = await pkg.chunk(pkg.chunkIndex(DAY.t));
  const phone = () => matchMedia('(max-width: 40rem)').matches;
  const mid = [(G.A[0] + G.B[0]) / 2, (G.A[1] + G.B[1]) / 2];
  const named = new Set(Object.keys(G.sites).filter(n => PLACE[n] && Math.hypot(G.sites[n][0] - mid[0], G.sites[n][1] - mid[1]) < NEAR_M));
  sc.setPackage(pkg, null, { rovers: false, siteLabel: n => (named.has(n) ? { text: PLACE[n] } : null) });
  sc.setIconSizes({ ...DIORAMA, vehicle: 26, site: 44, landerDown: 44 });   // small floors: close up, everything is its true size
  const win = (pkg.index.keepout_windows || []).find(w => DAY.t >= w[0] && DAY.t < w[1]), now = win ? win[0] - 0.01 : DAY.t;
  const still = () => sc.setTime(now, chunk);
  still();
  const ctl = sc.stage.director.controls;
  ctl.addEventListener('update', still);
  ctl.mouseButtons.wheel = 0; ctl.touches.two = 0; ctl.touches.three = 0;   // the wheel and two fingers scroll and zoom the page

  // ---------- the pieces ----------
  const heading = Math.atan2(G.u[0], G.u[1]) * 180 / Math.PI;
  const actor = (r, p) => { const a = sc.addActor(r.id, { id: r.id, text: r.name, colour: r.colour }); a.label.pill.style.borderColor = r.colour; a.label.pill.style.borderWidth = '2px'; a.place(p[0], p[1], heading); return a; };
  const checker = actor(cast.checker, G.A), hauler = actor(cast.hauler, G.B);
  sc.addPath(G.road, { colour: '#6f7a90', width: 1.8 });
  const UP = 2.4;   // the lines hang at antenna height
  const ribbon = (p, q, colour, width) => { const A = sc.pos(p[0], p[1], UP), B = sc.pos(q[0], q[1], UP), P = []; for (let k = 0; k <= 12; k++) P.push(A.clone().lerp(B, k / 12)); return sc.addRibbon(P, { colour, width }); };
  const at = off => [G.B[0] + G.u[0] * off, G.B[1] + G.u[1] * off];
  ribbon(G.A, G.B, COLOUR.true, 0.5);
  // the measured line carries its length
  const midMark = new THREE.Object3D(); midMark.position.copy(sc.pos(mid[0], mid[1], UP)); sc.stage.scene.add(midMark);
  sc.stage.labels.add({ id: 'range', text: `Real distance: ${Math.round(G.range)} m`, object: midMark, anchor: new THREE.Vector3(0, 0.6, 0) });
  // the piece between the hauler and its report: drawn to its greatest length once, shown as far as the drift has come
  const MAX = Math.max(flagOffM * 1.6, 30), offLine = ribbon(G.B, at(MAX), COLOUR.off, 1.1);
  // the flag line: a low red bar across the drift's way, where the misfit reaches the limit
  const bar = new THREE.Mesh(new THREE.BoxGeometry(12, 0.5, 0.5), new THREE.MeshBasicMaterial({ color: COLOUR.flag, toneMapped: false }));
  bar.userData.noAO = true; bar.position.copy(sc.pos(...at(flagOffM), 0.6)); bar.rotation.y = Math.atan2(G.u[0], -G.u[1]) + Math.PI / 2; sc.stage.scene.add(bar);
  sc.stage.labels.add({ id: 'line', text: 'Flag line', object: bar, anchor: new THREE.Vector3(6, 1.5, 0) }).pill.dataset.tone = 'line';
  // the report: a ring on the ground, just outside the hauler's own ring, that slides away from the hauler
  const ringMat = new THREE.MeshBasicMaterial({ color: COLOUR.off, toneMapped: false, transparent: true, opacity: 0.95, side: THREE.DoubleSide });
  const ring = new THREE.Mesh(new THREE.RingGeometry(hauler.L * 1.12, hauler.L * 1.3, 48, 1).rotateX(-Math.PI / 2), ringMat);
  ring.userData.noAO = true; ring.renderOrder = 7; sc.stage.scene.add(ring);
  const report = sc.stage.labels.add({ id: 'report', text: 'Its report', object: ring, anchor: new THREE.Vector3(0, 2.5, 0) }); report.pill.dataset.tone = 'report';
  // the flag itself: a pole and a pennant on the checking rover, up when the check fails
  const flag = new THREE.Group(), red = new THREE.MeshBasicMaterial({ color: COLOUR.flag, toneMapped: false, side: THREE.DoubleSide });
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 5, 8), new THREE.MeshBasicMaterial({ color: '#edf1f7', toneMapped: false })); pole.position.y = 2.5;
  const pennant = new THREE.Mesh(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(0, 5, 0), new THREE.Vector3(2.4, 4.4, 0), new THREE.Vector3(0, 3.8, 0)]), red);
  flag.add(pole, pennant); flag.traverse(o => { o.userData.noAO = true; }); flag.position.copy(sc.pos(G.A[0], G.A[1], checker.size.y)); sc.stage.scene.add(flag);

  // the camera: both rovers and the flag line in view; a slow turn keeps it alive
  const c = sc.pos(mid[0] + G.u[0] * flagOffM / 2, mid[1] + G.u[1] * flagOffM / 2), spread = (G.range + flagOffM) / 2 + 18;
  const frame = (instant = true) => {
    const ph = phone(), d = spread * (ph ? 3.1 : 1.85), az = VIEW.az * Math.PI / 180, el = (VIEW.el + (ph ? 10 : 0)) * Math.PI / 180;
    const back = ph ? spread * 0.3 : 0, x = c.x - Math.sin(az) * back, z = c.z - Math.cos(az) * back;
    return ctl.setLookAt(x + Math.sin(az) * Math.cos(el) * d, c.y + Math.sin(el) * d, z + Math.cos(az) * Math.cos(el) * d, x, c.y, z, !(instant || reducedMotion()));
  };

  // state: { off (metres the report is off), flag (bool), started (bool) }
  function draw(state) {
    const off = Math.min(MAX, state.off), p = at(off), ph = phone();
    ring.position.copy(sc.pos(p[0], p[1], 0.35));
    offLine.show(off > 0.2); offLine.setProgress(off / MAX);
    const col = state.flag ? COLOUR.flag : COLOUR.off;
    ringMat.color.set(col); offLine.setColour(col);
    flag.visible = state.flag;
    sc.stage.labels.setHidden('report', off < 3); sc.stage.labels.setHidden('range', ph);   // at the start the report lies on the hauler: one name is enough
    // a phone has room for short names only; the flag line keeps its red bar and loses its name there
    checker.label.setText(state.flag ? (ph ? 'Flag raised' : `${cast.checker.name}: flag raised`) : ph ? 'Checks' : `${cast.checker.name}: checks`);
    hauler.label.setText(ph ? 'Hauler' : cast.hauler.name); sc.stage.labels.setHidden('line', ph);
    checker.label.pill.dataset.tone = state.flag ? 'flag' : '';
    still(); sc.stage.invalidate();
  }

  await frame(true);
  if (!reducedMotion()) sc.stage.director.autoRotate(0.5);
  canvas.tabIndex = 0; sc.stage.director.bindKeys(canvas);

  return { sc, draw, frame, animate: fn => sc.stage.animate(fn), pause: v => sc.stage.pause(v), dispose() { sc.dispose(); } };
}
