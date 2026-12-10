// Cargo Dispatch's roads (B-134, LEAD's note of 5 Dec): one small file for the page, cut from the scene package the page's
// 3D view shows (data/scenes/<DAY.scene>/). For every edge of the study's road list, both directions: the terrain route
// the engine drives at the scene's lighting (its points and its length), and the edge's length in the road list. The
// flat map, the 3D view and the times all read this one file, so a drawn line and the time beside it are the same road.
// Pad to pad has no terrain route (pts: null); it stays in the list so the road-list distances are complete.
import { readFileSync, mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { ROOT } from './pages.mjs';
import { DAY } from '../src/scene/diorama.js';

// the driving tables' lighting case at time t (lunarsim.scene.light_key): "night", or the Sun's direction to the nearest
// quarter turn; read from the package's own hourly row (sun_az_deg, night)
export function lightingAt(dir, index, t) {
  const c = index.chunks.find(x => t >= x.t0 && t < x.t1);
  if (!c) throw new Error(`${dir}: no chunk holds t = ${t}`);
  const h = c.hourly, col = n => index.hourly_columns.indexOf(n), buf = readFileSync(join(dir, c.file));
  const at = n => buf.readFloatLE(h.offset + 4 * ((Math.floor(t) - h.first_hour) * h.cols + col(n)));
  if (at('night') > 0.5) return 'night';
  const az = at('sun_az_deg'), gap = b => Math.abs(((az - b + 180) % 360 + 360) % 360 - 180);
  return String([0, 90, 180, 270].reduce((best, b) => (gap(b) < gap(best) ? b : best)));
}

export function dispatchRoads(scene = DAY.scene, t = DAY.t) {
  const dir = join(ROOT, 'data', 'scenes', scene), index = JSON.parse(readFileSync(join(dir, 'scene.json'), 'utf8'));
  if (!index.roads) throw new Error(`data/scenes/${scene}/scene.json has no "roads" block (B-134): rebuild the package with --add-roads`);
  const rb = readFileSync(join(dir, index.routes.file)), lighting = lightingAt(dir, index, t), r1 = v => Math.round(v * 10) / 10;
  const edges = index.roads.items.map(it => {
    const k = it.routes[lighting], m = k === undefined ? null : index.routes.items[k];
    const pts = m && Array.from({ length: m.n }, (_, i) => [r1(rb.readFloatLE(m.offset + 16 * i)), r1(rb.readFloatLE(m.offset + 16 * i + 4))]);   // rows x, y, z, f
    return { a: it.a, b: it.b, road_km: Math.round(it.road_km * 1000) / 1000, m: m ? m.length_m : null, pts: pts || null };
  });
  return { source: `data/scenes/${scene}/scene.json (roads) and routes.bin`, scene, t, lighting, sites: Object.fromEntries(Object.entries(index.sites).map(([n, p]) => [n, [r1(p[0]), r1(p[1])]])), edges };
}

export function stageDispatchRoads(PUB) {
  const out = join(PUB, 'dispatch'), d = dispatchRoads();
  mkdirSync(out, { recursive: true });
  writeFileSync(join(out, 'roads.json'), JSON.stringify(d));
  console.log(`prepare-data: dispatch/roads.json staged (${d.edges.filter(e => e.pts).length} terrain routes at lighting ${d.lighting})`);
  return d;
}
