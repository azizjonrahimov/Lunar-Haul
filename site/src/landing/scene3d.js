// Landing Safety in 3D (F-84, LEAD's 10:45 note), a lazy chunk. The base on the real terrain at the scenes' daylight
// moment (scene/diorama.js), with the page's lit and dark map draped over the ground: where it glows, a stone thrown
// from the pad can fly straight to something standing there; where it is dark, it cannot. The page owns every state
// (pad, throw, height, mode, landing-day clock) and tells this view what to draw (draw(state), setLight(canvas)); the
// flat map and this view always show the same thing. A click or tap on the ground picks the nearest pad (onPick).
import * as THREE from 'three';
import '../ui/index.js';   // the label styles
import { reducedMotion } from '../ui/dom.js';
import { PLACE } from '../scene/places.js';
import { DAY, DIORAMA } from '../scene/diorama.js';

const BASE = import.meta.env.BASE_URL;
const VIEW = { az: 200, el: 50 };   // the camera stands south-south-west of the window's middle, this high (degrees)
const STEP_M = 20, LIFT_M = 3.5;    // the drape follows the ground on a 20 m grid (the terrain's own far grid), this far above it
const ROAD_W = 16, EYE_PX = 10;

// D: the page's data (window, sites, pads, offMap); onPick([x, y]) in terrain metres
export async function createLandingScene({ canvas, labelsHost, tier, D, onPick }) {
  const [{ createWorldScene }, { loadScene }] = await Promise.all([import('../world/v2-scene.js'), import('../world/scene-data.js')]);
  const sc = await createWorldScene({ canvas, labelsHost, tier });
  const pkg = await loadScene(`${BASE}scenes/${DAY.scene}/`), chunk = await pkg.chunk(pkg.chunkIndex(DAY.t));
  const phone = () => matchMedia('(max-width: 40rem)').matches;
  sc.setPackage(pkg, null, { rovers: false, siteLabel: () => null });   // the page names its own six places (below)
  sc.setLanders({ hidden: true });   // the page's own lander stands on whichever pad the visitor picks
  // the window is 3 km across: smaller buildings than the other scenes, so they do not hide the light on the ground
  sc.setIconSizes(phone() ? { ...DIORAMA, vehicle: 22, site: 26, landerDown: 30 } : { ...DIORAMA, vehicle: 28, site: 36, landerDown: 40 });
  // the scenes' moment, moved just ahead of any keep-out window so no ring of the package lies over the ground
  const win = (pkg.index.keepout_windows || []).find(w => DAY.t >= w[0] && DAY.t < w[1]), now = win ? win[0] - 0.01 : DAY.t;
  const still = () => sc.setTime(now, chunk);
  still();
  const scene = sc.stage.scene, ctl = sc.stage.director.controls, W = D.window;
  ctl.addEventListener('update', still);
  ctl.mouseButtons.wheel = 0; ctl.touches.two = 0; ctl.touches.three = 0;   // the wheel and two fingers scroll and zoom the page
  if (phone()) ctl.touches.one = 0;   // a phone scrolls the page with one finger; a tap still picks a pad
  const own = o => { o.userData.noAO = true; scene.add(o); return o; };

  // ---------- the drape: one mesh over the window, following the ground, textured with the page's map ----------
  const n = Math.round(W.size / STEP_M) + 1, pos = new Float32Array(n * n * 3), uv = new Float32Array(n * n * 2);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const x = W.x0 + i * STEP_M, y = W.y0 + j * STEP_M, p = sc.pos(x, y, LIFT_M), k = j * n + i;
    pos.set([p.x, p.y, p.z], 3 * k); uv.set([i / (n - 1), j / (n - 1)], 2 * k);   // v = 1 at the north edge: the canvas's top row
  }
  const tri = []; for (let j = 0; j + 1 < n; j++) for (let i = 0; i + 1 < n; i++) { const a = j * n + i, b = a + 1, c = a + n, d = c + 1; tri.push(a, c, b, b, c, d); }
  const dg = new THREE.BufferGeometry(); dg.setAttribute('position', new THREE.BufferAttribute(pos, 3)); dg.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); dg.setIndex(tri); dg.computeBoundingSphere();
  const dm = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, toneMapped: false, side: THREE.DoubleSide });   // lifted, not offset (stage.js reverses depth)
  const drapeMesh = own(new THREE.Mesh(dg, dm)); drapeMesh.renderOrder = 3; drapeMesh.frustumCulled = false;
  // the window's edge, so the visitor sees where the map ends
  const edge = []; for (let k = 0; k <= 4 * (n - 1); k++) { const s = k % (n - 1), side = Math.floor(k / (n - 1)) % 4, f = s * STEP_M;
    const [x, y] = [[W.x0 + f, W.y0], [W.x0 + W.size, W.y0 + f], [W.x0 + W.size - f, W.y0 + W.size], [W.x0, W.y0 + W.size - f]][side]; const p = sc.pos(x, y, LIFT_M + 1); edge.push(p.x, p.y, p.z); }
  const eg = new THREE.BufferGeometry(); eg.setAttribute('position', new THREE.Float32BufferAttribute(edge, 3));
  own(new THREE.Line(eg, new THREE.LineBasicMaterial({ color: '#ffd29a', transparent: true, opacity: 0.55, toneMapped: false })));

  // ---------- roads closed on landing day: flat ribbons along the given stretches, cut every 20 m to follow the ground ----------
  const roadMat = new THREE.MeshBasicMaterial({ color: '#ff5a3c', transparent: true, opacity: 0.92, depthWrite: false, toneMapped: false, side: THREE.DoubleSide });
  const roadMesh = own(new THREE.Mesh(new THREE.BufferGeometry(), roadMat)); roadMesh.renderOrder = 5; roadMesh.frustumCulled = false;
  let lastSegs = null;
  function setClosed(segs) {
    if (segs === lastSegs) return; lastSegs = segs;
    const P = [], I = [];
    for (const [a, b] of segs || []) {
      const L = Math.hypot(b[0] - a[0], b[1] - a[1]), m = Math.max(1, Math.ceil(L / STEP_M)), ux = (b[0] - a[0]) / L, uy = (b[1] - a[1]) / L, ox = -uy * ROAD_W / 2, oy = ux * ROAD_W / 2;
      for (let k = 0; k <= m; k++) {
        const x = a[0] + (b[0] - a[0]) * k / m, y = a[1] + (b[1] - a[1]) * k / m, l = sc.pos(x + ox, y + oy, LIFT_M + 0.8), r = sc.pos(x - ox, y - oy, LIFT_M + 0.8), base = P.length / 3;
        P.push(l.x, l.y, l.z, r.x, r.y, r.z);
        if (k) I.push(base - 2, base - 1, base, base - 1, base + 1, base);
      }
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I);
    roadMesh.geometry.dispose(); roadMesh.geometry = g;
  }

  // ---------- the kilometre rule's circle round the pad ----------
  const ringG = new THREE.BufferGeometry(); ringG.setAttribute('position', new THREE.BufferAttribute(new Float32Array(129 * 3), 3));
  const kmRing = own(new THREE.Line(ringG, new THREE.LineDashedMaterial({ color: '#ffd29a', dashSize: 40, gapSize: 30, toneMapped: false, transparent: true, opacity: 0.95 })));
  let ringAt = null;
  const placeRing = ([cx, cy]) => {
    if (ringAt && ringAt[0] === cx && ringAt[1] === cy) return; ringAt = [cx, cy];
    const a = ringG.attributes.position; for (let k = 0; k <= 128; k++) { const t = k / 128 * 2 * Math.PI, p = sc.pos(cx + 1000 * Math.cos(t), cy + 1000 * Math.sin(t), LIFT_M + 2); a.setXYZ(k, p.x, p.y, p.z); }
    a.needsUpdate = true; ringG.computeBoundingSphere(); kmRing.computeLineDistances();
  };

  // ---------- the pads a visitor can pick, the pad, the lander, three rovers ----------
  const ghostMat = new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: 0.55, depthWrite: false, toneMapped: false, side: THREE.DoubleSide });
  const ghostGeo = new THREE.RingGeometry(34, 46, 40).rotateX(-Math.PI / 2), ghosts = new THREE.Group(); own(ghosts);
  for (const p of D.pads) { const m = new THREE.Mesh(ghostGeo, ghostMat); m.position.copy(sc.pos(p.xy_m[0], p.xy_m[1], LIFT_M + 1.5)); m.renderOrder = 6; ghosts.add(m); }
  const pad = sc.addActor('pad', { id: 'ls-pad', text: 'Pad', colour: '#ffd29a', iconPx: 22 }); pad.ring(false);
  const lander = sc.addActor('MK1', { id: 'ls-lander', text: 'Lander', colour: '#ffd29a', iconPx: phone() ? 30 : 38 }); lander.ring(false);
  sc.stage.labels.setHidden('actor-ls-pad', true);
  const rovers = [0, 1, 2].map(k => { const a = sc.addActor('LTV', { id: 'ls-rover-' + k, text: 'Rover', colour: '#9fd3ff' }); a.show(false); return a; });
  // the six places, named by the page; a place the throw reaches gets the hit colour
  const siteLabel = {};
  for (const [name, [x, y]] of Object.entries(D.sites)) {
    const o = own(new THREE.Object3D()); o.position.copy(sc.pos(x, y, 6));
    siteLabel[name] = sc.stage.labels.add({ id: 'ls-site-' + name, text: PLACE[name] || name, object: o });
  }

  // ---------- the watch places: eyes kept a fixed size on screen, and a sight line to the lander ----------
  const eyeMat = new THREE.MeshBasicMaterial({ color: '#9fd3ff', toneMapped: false }), eyeRingMat = new THREE.MeshBasicMaterial({ color: '#9fd3ff', transparent: true, opacity: 0.7, toneMapped: false, side: THREE.DoubleSide, depthWrite: false });
  const eyeGeo = new THREE.OctahedronGeometry(0.6), ringOnlyGeo = new THREE.RingGeometry(0.8, 1, 24).rotateX(-Math.PI / 2);
  const eyes = new THREE.Group(); own(eyes);
  let sight = null;
  const cam = sc.stage.camera, tmp = new THREE.Vector3();
  const resize = () => { const k = 2 * Math.tan(cam.fov * Math.PI / 360) / Math.max(1, canvas.clientHeight); for (const m of eyes.children) m.scale.setScalar(Math.max(1, tmp.copy(m.position).distanceTo(cam.position) * k * m.userData.px)); };
  ctl.addEventListener('update', resize);

  // state: { pad: [x, y], lift: metres the lander hangs over the pad, rovers: [[x, y, headingDeg]], closed: [[a, b]] | null,
  //          km: bool, ghosts: bool, watch: [[x, y]], ringsOnly: bool, sight: [x, y] | null, hit: { site: bool } }
  function draw(s) {
    pad.place(s.pad[0], s.pad[1]); lander.place(s.pad[0], s.pad[1]); lander.group.position.y += s.lift || 0;
    setClosed(s.closed); roadMesh.visible = !!s.closed?.length;
    placeRing(s.pad); kmRing.visible = !!s.km;
    ghosts.visible = !!s.ghosts;
    rovers.forEach((a, k) => { const r = s.rovers[k]; a.show(!!r); if (r) a.place(r[0], r[1], r[2]); sc.stage.labels.setHidden('actor-' + a.id, true); });
    eyes.clear();
    for (const [i, q] of (s.watch || []).entries()) {
      const m = s.ringsOnly ? new THREE.Mesh(ringOnlyGeo, eyeRingMat) : new THREE.Mesh(eyeGeo, eyeMat);
      m.position.copy(sc.pos(q[0], q[1], s.ringsOnly ? LIFT_M + 1 : 8)); m.userData = { noAO: true, px: s.ringsOnly ? 12 : (i ? 7 : EYE_PX) }; m.renderOrder = 7; eyes.add(m);
    }
    if (sight) { sight.remove(); sight = null; }
    if (s.sight) { const A = sc.pos(s.sight[0], s.sight[1], 8), B = sc.pos(s.pad[0], s.pad[1], 8), P = []; for (let k = 0; k <= 24; k++) P.push(A.clone().lerp(B, k / 24)); sight = sc.addRibbon(P, { colour: '#9fd3ff', width: 6 }); }
    for (const [name, c] of Object.entries(siteLabel)) c.pill.dataset.tone = s.hit?.[name] ? 'hit' : '';
    resize(); still(); sc.stage.invalidate();
  }
  // a new texture for each map (a texture's storage keeps its first size)
  function setLight(c) {
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.minFilter = THREE.LinearFilter; t.generateMipmaps = false;
    dm.map?.dispose(); dm.map = t; dm.needsUpdate = true; sc.stage.invalidate();
  }

  // ---------- a click or tap on the ground (not a drag) picks the nearest pad ----------
  // the inverse of terrain metres -> scene: the map is a rotation and shift, read off two points of the window
  const o0 = sc.pos(W.x0, W.y0), ox = sc.pos(W.x0 + 1000, W.y0), oy = sc.pos(W.x0, W.y0 + 1000);
  const ex = [(ox.x - o0.x) / 1000, (ox.z - o0.z) / 1000], ey = [(oy.x - o0.x) / 1000, (oy.z - o0.z) / 1000], det = ex[0] * ey[1] - ex[1] * ey[0];
  const toMap = p => { const dx = p.x - o0.x, dz = p.z - o0.z; return [W.x0 + (dx * ey[1] - dz * ey[0]) / det, W.y0 + (ex[0] * dz - ex[1] * dx) / det]; };
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
  let down = null;
  canvas.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; });
  canvas.addEventListener('pointerup', e => {
    if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 6) { down = null; return; }
    down = null;
    const r = canvas.getBoundingClientRect(); ndc.set((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1);
    ray.setFromCamera(ndc, cam); const h = ray.intersectObject(drapeMesh, false)[0];
    if (h) onPick(toMap(h.point));
  });

  // ---------- the camera: the whole window in view from the south-south-west; a slow turn keeps it alive ----------
  const c = sc.pos(W.x0 + W.size / 2, W.y0 + W.size / 2);
  const frame = (instant = true) => {
    const ph = phone(), d = W.size * (ph ? 1.7 : 1.05), az = VIEW.az * Math.PI / 180, el = (VIEW.el + (ph ? 10 : 0)) * Math.PI / 180;
    // a phone's words sit over the lower part of the stage: look at a point nearer the camera, so the base sits higher
    const near = ph ? W.size * 0.32 : 0, x = c.x + Math.sin(az) * near, z = c.z + Math.cos(az) * near;
    return ctl.setLookAt(x + Math.sin(az) * Math.cos(el) * d, c.y + Math.sin(el) * d, z + Math.cos(az) * Math.cos(el) * d, x, c.y, z, !(instant || reducedMotion()));
  };
  await frame(true);
  if (!reducedMotion()) sc.stage.director.autoRotate(0.4);
  canvas.tabIndex = 0; sc.stage.director.bindKeys(canvas);

  return { sc, draw, setLight, frame, animate: fn => sc.stage.animate(fn), pause: v => sc.stage.pause(v),
    dispose() { dm.map?.dispose(); dg.dispose(); sc.dispose(); } };
}
