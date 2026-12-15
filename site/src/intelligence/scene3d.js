// Network Intelligence in 3D (Phase 8), a lazy chunk: the choice on screen on the real terrain of the base. Each rover
// that made an offer stands where it stood at that moment of the simulated year, with its name; the marketplace's route
// is lit blue and HaulNet's orange (dashed in words only: a route the network leaned to but handed back is drawn
// thinner). The picture is rebuilt for every choice; nothing drives. Built on the same scene as Cargo Dispatch
// (world/v2-scene.js with the day scene of scene/diorama.js), with the Fleet's rover models.
import * as THREE from 'three';
import '../ui/index.js';   // the label styles
import { reducedMotion } from '../ui/dom.js';
import { PLACE } from '../scene/places.js';
import { DAY, DIORAMA } from '../scene/diorama.js';

const BASE = import.meta.env.BASE_URL;
const VIEW = { az: 168, el: 34 };
// the run's vehicle classes drawn with the Fleet's models: a cargo hauler of the Moon Base pack is the heavy hauler
const MODEL = cls => (cls === 'LTV' || cls === 'MICRO' || cls === 'HAUL' ? cls : /LTV/i.test(cls) ? 'LTV' : 'HAUL');

// fleet: [{veh, owner, cls}]; line(a, b): the points of the terrain road from a to b (metres);
// colours: {owner: {A: '#...'}, mk, hn}
export async function createIntelScene({ canvas, labelsHost, tier, fleet, line, colours }) {
  const [{ createWorldScene }, { loadScene }] = await Promise.all([import('../world/v2-scene.js'), import('../world/scene-data.js')]);
  const sc = await createWorldScene({ canvas, labelsHost, tier });
  const pkg = await loadScene(`${BASE}scenes/${DAY.scene}/`), chunk = await pkg.chunk(pkg.chunkIndex(DAY.t));
  pkg.index.landings.sort((a, b) => a.t_h - b.t_h);
  let touched = new Set(Object.keys(PLACE));
  sc.setPackage(pkg, null, { rovers: false, siteLabel: n => (PLACE[n] ? { text: PLACE[n] } : null) });
  sc.setIconSizes(DIORAMA);
  const still = () => sc.setTime(DAY.t, chunk);
  still();
  const ctl = sc.stage.director.controls;
  ctl.addEventListener('update', still);
  ctl.mouseButtons.wheel = 0; ctl.touches.two = 0; ctl.touches.three = 0;   // the wheel and two fingers scroll and zoom the page

  const cast = new Map(fleet.map(v => {
    const a = sc.addActor(MODEL(v.cls), { id: `hn-${v.veh}`, text: `Rover ${v.veh + 1}`, colour: colours.owner[v.owner] || '#888888' });
    a.show(false);
    return [v.veh, { ...v, actor: a }];
  }));
  let ribbons = [];
  const len = p => { let d = 0; for (let i = 1; i < p.length; i++) d += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); return d; };
  const way = o => { const stops = [o.at, o.from, ...o.route]; let out = []; for (let i = 1; i < stops.length; i++) if (stops[i] !== stops[i - 1]) out = [...out, ...line(stops[i - 1], stops[i]).slice(out.length ? 1 : 0)]; return out; };

  function frame(names, instant = true) {
    const P = [...names].map(n => sc.sitePos(n)), c = P.reduce((s, p) => s.add(p), new THREE.Vector3()).multiplyScalar(1 / P.length);
    const spread = Math.max(120, ...P.map(p => p.distanceTo(c)));
    const d = spread * (matchMedia('(max-width: 40rem)').matches ? 3.7 : 2.3), az = VIEW.az * Math.PI / 180, el = VIEW.el * Math.PI / 180;
    return ctl.setLookAt(c.x + Math.sin(az) * Math.cos(el) * d, c.y + Math.sin(el) * d, c.z + Math.cos(az) * Math.cos(el) * d, c.x, c.y, c.z, !(instant || reducedMotion()));
  }

  let first = true;
  // d: a choice of the replay file; r: the network's answer to it ({pick, wanted, handedBack})
  function show(d, r) {
    for (const rb of ribbons) rb.remove();
    ribbons = [];
    for (const c of cast.values()) c.actor.show(false);
    const at = new Map();   // rovers standing at one place sit side by side, 45 m apart
    const lead = r.pick !== 0 ? r.pick : r.handedBack ? r.wanted : -1, seen = new Set();
    d.offers.forEach((o, k) => {
      if (seen.has(o.veh)) return; seen.add(o.veh);
      const c = cast.get(o.veh); if (!c) return;
      const n = at.get(o.at) || 0; at.set(o.at, n + 1);
      const p = line(o.at, o.at === o.from ? o.route[0] : o.from), s = p[0], nx = p[Math.min(1, p.length - 1)];
      const head = Math.atan2(nx[0] - s[0], nx[1] - s[1]) * 180 / Math.PI;
      c.actor.show(true); c.actor.place(s[0] + 45 * n, s[1] - 30 * n, head);
      // the network's rover first: when both picks are the same rover (two loads, one rover) the label says HaulNet's
      const isMk = d.offers[0].veh === o.veh, isLead = lead > 0 && d.offers[lead].veh === o.veh;
      const tone = isLead ? (r.handedBack ? (isMk ? 'mk' : 'maybe') : 'hn') : isMk ? 'mk' : '';
      c.actor.label.setText(`Rover ${o.veh + 1}${tone === 'mk' ? ': marketplace' : tone === 'hn' ? (isMk ? ': HaulNet, another load' : ': HaulNet') : tone === 'maybe' ? ': handed back' : ''}`);
      if (tone) c.actor.label.pill.dataset.tone = tone; else delete c.actor.label.pill.dataset.tone;
      c.actor.dim(!tone);
      void k;
    });
    const mkWay = way(d.offers[0]);
    if (len(mkWay) > 1) ribbons.push(sc.addPath(mkWay, { colour: colours.mk, width: 8 }));
    if (lead > 0) { const w = way(d.offers[lead]); if (len(w) > 1) ribbons.push(sc.addPath(w, { colour: colours.hn, width: r.handedBack ? 5 : 11 })); }
    touched = new Set(d.offers.flatMap(o => [o.at, o.from, ...o.route]));
    frame(touched, first); first = false;
    sc.stage.invalidate();
  }

  await frame(touched);
  if (!reducedMotion()) sc.stage.director.autoRotate(0.4);
  canvas.tabIndex = 0; sc.stage.director.bindKeys(canvas);
  return { sc, show, pause: v => sc.stage.pause(v), dispose() { for (const rb of ribbons) rb.remove(); sc.dispose(); } };
}
