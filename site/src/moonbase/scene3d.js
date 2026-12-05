// The Moon Base in 3D (F-83), a lazy chunk: our base on the real ground near the south pole at one daylight moment
// (scene/diorama.js), with the Fleet's models. setPhase(n) shows what stands in NASA's phase n (plan.js): the places
// and their names, the landers on the pads, the rovers, the radio mast and the cargo. A slow drift, orbit by drag.
import * as THREE from 'three';
import '../ui/index.js';
import { reducedMotion } from '../ui/dom.js';
import { PLACE } from '../scene/places.js';
import { DAY, DIORAMA } from '../scene/diorama.js';
import { SITES, ITEMS, inPhase } from './plan.js';

const BASE = import.meta.env.BASE_URL, VIEW = { az: 172, el: 34 }, CORE = ['BASE', 'DEPOT', 'CONSTR', 'POWER', 'PAD_A', 'PAD_B', 'SCI_1'];
const NAMED = new Set(['l1', 'l2', 'l3', 'viper', 'mast']);   // in 3D only these carry a name beside the places: the rest would pile up

export async function createMoonBaseScene({ canvas, labelsHost, tier }) {
  const [{ createWorldScene }, { loadScene }] = await Promise.all([import('../world/v2-scene.js'), import('../world/scene-data.js')]);
  const sc = await createWorldScene({ canvas, labelsHost, tier });
  const pkg = await loadScene(`${BASE}scenes/${DAY.scene}/`), chunk = await pkg.chunk(pkg.chunkIndex(DAY.t));
  pkg.index.landings.sort((a, b) => a.t_h - b.t_h);
  sc.setPackage(pkg, null, { rovers: false, siteLabel: n => (PLACE[n] ? { text: PLACE[n] } : null) });
  sc.setIconSizes({ ...DIORAMA, vehicle: 26, site: 46 });   // smaller than Dispatch's: sixteen pieces share one base
  sc.setLanders({ hidden: true }); sc.setRoutes(false);   // the package's own landers and rover tracks stay out: this page places its own
  const still = () => sc.setTime(DAY.t, chunk);
  still();
  const ctl = sc.stage.director.controls;
  ctl.addEventListener('update', still);
  ctl.mouseButtons.wheel = 0; ctl.touches.two = 0; ctl.touches.three = 0;   // the wheel and two fingers scroll the page

  const S = pkg.index.sites, cast = ITEMS.map(it => {
    const a = sc.addActor(it.cls, { id: 'mb-' + it.id, text: it.name, colour: '#FF8B3D', iconPx: it.icon ?? (it.kind === 'cargo' ? 12 : 22) });
    if (it.kind !== 'rover') a.ring(false);
    a.place(S[it.at][0] + it.off[0], S[it.at][1] + it.off[1], 200);
    return { it, a };
  });

  // the camera: phase 1 frames its three places out to the dark crater; later phases the base and the science site,
  // from the north like Cargo Dispatch (the Sun to one side). It glides between them as the slider moves.
  const phone = matchMedia('(max-width: 40rem)').matches;
  const frame = (names, smooth) => {
    const P = names.map(n => sc.sitePos(n)), c = P.reduce((s, p) => s.add(p), new THREE.Vector3()).multiplyScalar(1 / P.length);
    const d = Math.max(...P.map(p => p.distanceTo(c))) * (phone ? 3.7 : 2.2), az = VIEW.az * Math.PI / 180, el = VIEW.el * Math.PI / 180;
    return ctl.setLookAt(c.x + Math.sin(az) * Math.cos(el) * d, c.y + Math.sin(el) * d, c.z + Math.cos(az) * Math.cos(el) * d, c.x, c.y, c.z, smooth);
  };
  let framed = 0;
  if (!reducedMotion()) sc.stage.director.autoRotate(0.4);
  canvas.tabIndex = 0; sc.stage.director.bindKeys(canvas);

  function setPhase(n) {
    sc.setSitesShown(SITES[n - 1]);
    const shot = n === 1 ? 1 : 2; if (shot !== framed) { frame(shot === 1 ? SITES[0] : CORE, framed !== 0 && !reducedMotion()); framed = shot; }
    for (const { it, a } of cast) { const on = inPhase(it, n); a.show(on); if (on && !NAMED.has(it.id)) sc.stage.labels.setHidden('actor-mb-' + it.id, true); }
    still();
  }
  return { sc, setPhase, pause: v => sc.stage.pause(v), dispose() { sc.dispose(); } };
}
