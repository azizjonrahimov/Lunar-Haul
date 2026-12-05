// Cargo Dispatch (F-82): the bids behind the figure. Pure functions, used by the page (main.js) and a node test.
// A bid is the time until the load is at its destination: the road distance from where the rover stands to the pickup,
// plus the pickup-to-destination distance, over the rover's speed. A rover that cannot carry the load does not bid.
// The roads come from the page's one road file (dispatch/roads.json, lib/dispatch-data.mjs), read two ways:
//   terrain(file): the routes drawn on the ground, each with its own length (one way: a route and its return differ a little);
//   roadList(file): the same edges at the lengths of the study's road list (data/site_graph.json), shown at Details depth.
// Speed and capacity are the catalogue's (lunarsim/catalog-v1.json, km/h and kg).

// shortest road distance and path between every pair of sites (Dijkstra per source; nine sites)
// graph: { sites: [{name}], edges: [{a, b, dist}] }; directed: an edge is one way only (its return is its own edge)
export function roads(graph, { directed = false } = {}) {
  const adj = new Map(graph.sites.map(s => [s.name, []]));
  for (const e of graph.edges) { adj.get(e.a).push([e.b, e.dist]); if (!directed) adj.get(e.b).push([e.a, e.dist]); }
  const from = src => {
    const dist = new Map([[src, 0]]), prev = new Map(), open = new Set(adj.keys());
    while (open.size) {
      let u = null;
      for (const n of open) if (dist.has(n) && (u === null || dist.get(n) < dist.get(u))) u = n;
      if (u === null) break;
      open.delete(u);
      for (const [v, d] of adj.get(u)) { const nd = dist.get(u) + d; if (!dist.has(v) || nd < dist.get(v)) { dist.set(v, nd); prev.set(v, u); } }
    }
    return { dist, prev };
  };
  const all = new Map([...adj.keys()].map(n => [n, from(n)]));
  return {
    km(a, b) { const d = all.get(a).dist.get(b); if (d === undefined) throw new Error(`no road from ${a} to ${b}`); return d; },
    path(a, b) { const { prev } = all.get(a), p = [b]; while (p[0] !== a) { const q = prev.get(p[0]); if (q === undefined) throw new Error(`no road from ${a} to ${b}`); p.unshift(q); } return p; },
  };
}

// bids(rovers, job, road) -> one answer per rover, in the order given.
// rover: {id, at, speedKmh, capacityKg, away}; job: {from, to, kg}
export function bids(rovers, job, road) {
  const out = rovers.map(r => {
    if (r.away) return { id: r.id, why: 'away' };
    if (job.kg > r.capacityKg) return { id: r.id, why: 'heavy' };
    const km = road.km(r.at, job.from) + road.km(job.from, job.to);
    return { id: r.id, km, hours: km / r.speedKmh, path: [...road.path(r.at, job.from), ...road.path(job.from, job.to).slice(1)] };
  });
  let best = null;
  for (const b of out) if (b.hours !== undefined && (best === null || b.hours < best.hours)) best = b;
  if (best) best.wins = true;
  return out;
}

// the page's road file as the terrain routes: km(a, b), path(a, b) and line(a, b), the points of the whole way (metres)
export function terrain(file) {
  const E = file.edges.filter(e => e.pts), key = (a, b) => `${a}>${b}`, by = new Map(E.map(e => [key(e.a, e.b), e]));
  const r = roads({ sites: Object.keys(file.sites).map(name => ({ name })), edges: E.map(e => ({ a: e.a, b: e.b, dist: e.m / 1000 })) }, { directed: true });
  return { ...r, line(a, b) { const p = r.path(a, b), out = []; for (let i = 1; i < p.length; i++) out.push(...by.get(key(p[i - 1], p[i])).pts.slice(out.length ? 1 : 0)); return out; } };
}
// the same file as the study's road list: every edge at its listed length, either way
export function roadList(file) {
  return roads({ sites: Object.keys(file.sites).map(name => ({ name })), edges: file.edges.map(e => ({ a: e.a, b: e.b, dist: e.road_km })) }, { directed: true });
}

// "57 min", "1 h 50 min"
export function duration(hours) {
  const m = Math.round(hours * 60);
  return m < 90 ? `${m} min` : `${Math.floor(m / 60)} h ${String(m % 60).padStart(2, '0')} min`;
}
