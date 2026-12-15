// Rover Communication in 3D (F-82d; LEAD's four scene rules), a lazy chunk. The base on the real terrain at one
// daylight moment of its second-phase year (scene/diorama.js), with the Fleet's rover models on the road from the home
// base to the oxygen plant, a name on every place in view, the low Sun, a slow drift and orbit by drag. It draws what
// the page tells it (draw(state)); the page owns the film's clock, so the flat map and this view show the same moments.
// A radio link is drawn as a straight ribbon through the air between two antennas. The direct line from the base to
// the plant runs into the ground, and the ground hides it there: that is the hill, not a drawing of one.
import * as THREE from 'three';
import '../ui/index.js';   // the label styles
import { reducedMotion } from '../ui/dom.js';
import { PLACE } from '../scene/places.js';
import { DAY, DIORAMA } from '../scene/diorama.js';
import { MAST_M } from './model.js';

const BASE = import.meta.env.BASE_URL;
const VIEW = { az: 168, el: 46 };   // where the camera stands round the road's middle (degrees) and how high
const LIFT_M = MAST_M + 5;          // the links are drawn this far above the ground at their ends, clear of the rover models
const COLOUR = { hop: '#FF8B3D', direct: '#FF5A4F', earth: '#7FB2FF' };
const NEAR_M = 800;                 // places this near the road get their name

// G: the page's geometry { sites, road, nodes, adj, block: { at, d, d0 }, earth: { bearing } }
// cast: [{ id (vehicle class), name, colour }], one for each node between the two ends
export async function createCommScene({ canvas, labelsHost, tier, G, ends, cast }) {
  const [{ createWorldScene }, { loadScene }] = await Promise.all([import('../world/v2-scene.js'), import('../world/scene-data.js')]);
  const sc = await createWorldScene({ canvas, labelsHost, tier });
  const pkg = await loadScene(`${BASE}scenes/${DAY.scene}/`), chunk = await pkg.chunk(pkg.chunkIndex(DAY.t));
  const phone = () => matchMedia('(max-width: 40rem)').matches;
  const nearRoad = n => G.road.some(p => Math.hypot(p[0] - G.sites[n][0], p[1] - G.sites[n][1]) < NEAR_M);
  const named = new Set(Object.keys(G.sites).filter(n => PLACE[n] && (ends.includes(n) || nearRoad(n))));
  sc.setPackage(pkg, null, { rovers: false, siteLabel: n => (named.has(n) ? { text: PLACE[n] } : null) });
  // the road is little more than a kilometre long: smaller models than on the other scenes, so they do not hide the links
  sc.setIconSizes(phone() ? { ...DIORAMA, vehicle: 30, site: 42, landerDown: 44 } : { ...DIORAMA, vehicle: 40, site: 62, landerDown: 62 });
  // the scene's moment: if the day's moment lies inside a keep-out window of a pad, just ahead of it, so no ring lies over the base
  const win = (pkg.index.keepout_windows || []).find(w => DAY.t >= w[0] && DAY.t < w[1]), now = win ? win[0] - 0.01 : DAY.t;
  const still = () => sc.setTime(now, chunk);
  still();
  const ctl = sc.stage.director.controls;
  ctl.addEventListener('update', still);
  ctl.mouseButtons.wheel = 0; ctl.touches.two = 0; ctl.touches.three = 0;   // the wheel and two fingers scroll and zoom the page

  // ---------- the pieces ----------
  const N = G.nodes, last = N.length - 1;
  sc.addPath(G.road, { colour: '#c9d2e3', width: 5 });
  const actors = cast.map((r, k) => {
    const a = sc.addActor(r.id, { id: r.id, text: r.name, colour: r.colour });
    a.label.pill.style.borderColor = r.colour; a.label.pill.style.borderWidth = '2px';
    const i = k + 1, nx = N[Math.min(last, i + 1)], pv = N[i - 1];
    a.place(N[i][0], N[i][1], Math.atan2(nx[0] - pv[0], nx[1] - pv[1]) * 180 / Math.PI);
    return a;
  });
  // a straight line through the air between two points of the map, as a ribbon: 24 pieces, so the ground can hide a part
  const chord = (A, B, width, colour) => {
    const P = []; for (let k = 0; k <= 24; k++) P.push(A.clone().lerp(B, k / 24));
    return sc.addRibbon(P, { colour, width });
  };
  const top = i => sc.pos(N[i][0], N[i][1], LIFT_M);
  const hops = new Map();   // "a-b" -> ribbon, made when first needed
  const hop = (a, b) => { const k = `${a}-${b}`; if (!hops.has(k)) hops.set(k, chord(top(a), top(b), 11, COLOUR.hop)); return hops.get(k); };
  const direct = chord(top(0), top(last), 9, COLOUR.direct), blockF = G.block.d0 / G.block.d;
  // the line to Earth: Earth's true bearing at this hour; the rise (4 degrees) is how it is drawn, not data
  const eb = G.earth.bearing * Math.PI / 180, E0 = top(0), E1 = sc.pos(N[0][0] + Math.sin(eb) * 480, N[0][1] + Math.cos(eb) * 480, 0);
  E1.y = E0.y + 480 * Math.tan(4 * Math.PI / 180);
  const earth = chord(E0, E1, 6, COLOUR.earth);
  // small markers carry the two names that are not places: the hill in the way and the way to Earth
  const marker = (v, colour, id, text, tone) => {
    const m = new THREE.Mesh(new THREE.OctahedronGeometry(0.6), new THREE.MeshBasicMaterial({ color: colour, toneMapped: false }));
    m.userData.noAO = true; m.position.copy(v); sc.stage.scene.add(m);
    const l = sc.stage.labels.add({ id, text, object: m, anchor: new THREE.Vector3(0, 1.2, 0) }); l.pill.dataset.tone = tone;
    return m;
  };
  const hillAt = sc.pos(G.block.at[0], G.block.at[1], 14), hill = marker(hillAt, COLOUR.direct, 'hill', 'Hill in the way', 'hill');
  const earthM = marker(E1, COLOUR.earth, 'earth', 'To Earth', 'earth');
  // the message: a bright ball that travels along the hop in play
  const ball = new THREE.Mesh(new THREE.SphereGeometry(1, 20, 12), new THREE.MeshBasicMaterial({ color: '#FFD9A8', toneMapped: false }));
  ball.userData.noAO = true; ball.renderOrder = 7; sc.stage.scene.add(ball);
  const msg = sc.stage.labels.add({ id: 'msg', text: 'Message', object: ball, anchor: new THREE.Vector3(0, 1.6, 0) }); msg.pill.dataset.tone = 'msg';
  // the markers keep their size on screen
  const sized = [[hill, 9], [earthM, 9], [ball, 11]], cam = sc.stage.camera, tmp = new THREE.Vector3();
  const resize = () => { const k = 2 * Math.tan(cam.fov * Math.PI / 360) / canvas.clientHeight; for (const [m, px] of sized) m.scale.setScalar(Math.max(1, tmp.copy(m.position).distanceTo(cam.position) * k * px)); };
  ctl.addEventListener('update', resize);

  // the camera: the road in view from the sunlit side; a slow turn keeps it alive
  const c = sc.pos((N[0][0] + N[last][0]) / 2, (N[0][1] + N[last][1]) / 2), spread = top(0).distanceTo(top(last)) / 2;
  const frame = (instant = true) => {
    const ph = phone(), d = spread * (ph ? 3.8 : 2.6), az = VIEW.az * Math.PI / 180, el = (VIEW.el + (ph ? 12 : 0)) * Math.PI / 180;
    const back = ph ? spread * 0.3 : 0, x = c.x - Math.sin(az) * back, z = c.z - Math.cos(az) * back;
    for (const n of named) sc.stage.labels.setHidden('site-' + n, ph && !ends.includes(n));   // a phone has room for the two ends only
    return ctl.setLookAt(x + Math.sin(az) * Math.cos(el) * d, c.y + Math.sin(el) * d, z + Math.cos(az) * Math.cos(el) * d, x, c.y, z, !(instant || reducedMotion()));
  };

  // state: { direct: 0..1, hops: [{ a, b, f }], holder: node or -1, present: [bool per node], earth: bool, hill: bool }
  function draw(state) {
    direct.show(state.direct > 0); direct.setProgress(state.direct * blockF);
    for (const r of hops.values()) r.show(false);
    let at = state.holder >= 0 ? top(state.holder) : null;
    for (const h of state.hops) if (h.f > 0) { const r = hop(h.a, h.b); r.show(true); r.setProgress(h.f); if (h.f < 1) at = top(h.a).lerp(top(h.b), h.f); }
    if (state.direct > 0 && state.direct < 1) at = top(0).lerp(top(last), state.direct * blockF);
    ball.visible = !!at; sc.stage.labels.setHidden('msg', !at); if (at) ball.position.copy(at);
    hill.visible = state.hill; sc.stage.labels.setHidden('hill', !state.hill);
    earth.show(state.earth); earthM.visible = state.earth; sc.stage.labels.setHidden('earth', !state.earth);
    // a phone has no room for the rovers' names: the buttons under the stage carry them, in the same colours
    actors.forEach((a, k) => { const on = state.present[k + 1]; a.group.visible = on; sc.stage.labels.setHidden('actor-' + a.id, !on || phone()); });
    resize(); still(); sc.stage.invalidate();
  }

  await frame(true);
  // Rovers that relay stand where the radio needs them, and two of them can be nearer each other than a rover is drawn
  // long (Phase 9: the hauler stood inside the mid-size rover). Their size on screen is held to half the least gap.
  {
    const base = phone() ? 30 : 40, mid = N.slice(1, last), gap = Math.min(...mid.slice(1).map((p, i) => Math.hypot(p[0] - mid[i][0], p[1] - mid[i][1])), Infinity);
    const perPx = sc.drawnLength(N[1][0], N[1][1]) / base;
    if (Number.isFinite(gap) && perPx > 0) sc.setIconSizes({ vehicle: Math.max(14, Math.min(base, Math.floor(0.4 * gap / perPx))) });
    actors.forEach((a, k) => { const i = k + 1, nx = N[Math.min(last, i + 1)], pv = N[i - 1]; a.place(N[i][0], N[i][1], Math.atan2(nx[0] - pv[0], nx[1] - pv[1]) * 180 / Math.PI); });
  }
  if (!reducedMotion()) sc.stage.director.autoRotate(0.5);
  canvas.tabIndex = 0; sc.stage.director.bindKeys(canvas);

  return { sc, draw, frame, animate: fn => sc.stage.animate(fn), pause: v => sc.stage.pause(v), dispose() { sc.dispose(); } };
}
