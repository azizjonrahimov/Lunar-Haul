// Terrain level of detail by chunks with skirts, done with indices only (docs/render/FRONTEND_PLAN.md section 2;
// Ulrich 2002, "Rendering massive terrains using chunked level of detail control"). Free of three.js, so Node tests run it.
//
// A grid of nx x ny vertices (its finest resolution) is cut into chunks of `chunk` cells. Each chunk is drawn at a stride
// 2^level (0 = every vertex) chosen from its distance to the camera; the index buffer is rewritten when a level changes.
// Neighbours at different strides leave T-junction cracks, so every chunk hangs a skirt (a curtain of extra vertices
// below each chunk-edge vertex, made at layout time) round its rim, wound to face outwards as the 5 m patch's skirt
// always was (Phase 8, F1).

/* samples(a0, a1, s) -> [a0, a0 + s, ..., a1]: the indices a chunk side uses at stride s (the last step may be shorter) */
export function samples(a0, a1, s) {
  const out = [];
  for (let a = a0; a < a1; a += s) out.push(a);
  out.push(a1);
  return out;
}

/* lodLayout({nx, ny, chunk, pos, skirt}) -> {chunks: [{i0, i1, j0, j1, box}], skirtOf: Int32Array(nx*ny), positions, count}
   pos: Float32Array(3 nx ny), x y z of vertex (i, j) at 3 (j nx + i). The returned positions hold the grid and then one
   skirt vertex (skirt metres lower) for every vertex on a chunk edge; skirtOf[v] is its index, or -1. */
export function lodLayout({ nx, ny, chunk, pos, skirt }) {
  const cuts = n => { const c = []; for (let a = 0; a < n - 1; a += chunk) c.push(a); c.push(n - 1); return c; };
  const ci = cuts(nx), cj = cuts(ny), onI = new Uint8Array(nx), onJ = new Uint8Array(ny);
  ci.forEach(i => { onI[i] = 1; }); cj.forEach(j => { onJ[j] = 1; });
  const nv = nx * ny, skirtOf = new Int32Array(nv).fill(-1);
  let ns = 0;
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) if (onI[i] || onJ[j]) skirtOf[j * nx + i] = nv + ns++;
  const positions = new Float32Array(3 * (nv + ns));
  positions.set(pos.subarray(0, 3 * nv));
  for (let v = 0; v < nv; v++) { const k = skirtOf[v]; if (k >= 0) { positions[3 * k] = pos[3 * v]; positions[3 * k + 1] = pos[3 * v + 1] - skirt; positions[3 * k + 2] = pos[3 * v + 2]; } }
  const chunks = [];
  for (let b = 0; b + 1 < cj.length; b++) for (let a = 0; a + 1 < ci.length; a++) {
    const i0 = ci[a], i1 = ci[a + 1], j0 = cj[b], j1 = cj[b + 1], box = [Infinity, Infinity, Infinity, -Infinity, -Infinity, -Infinity];
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const o = 3 * (j * nx + i);
      for (let c = 0; c < 3; c++) { box[c] = Math.min(box[c], pos[o + c]); box[c + 3] = Math.max(box[c + 3], pos[o + c]); }
    }
    chunks.push({ i0, i1, j0, j1, box, level: -1 });
  }
  return { nx, ny, chunks, skirtOf, positions, count: nv + ns };
}

/* chooseLevels(layout, eye [x, y, z], {post, tau, maxLevel}) -> true when any chunk's level changed.
   A chunk takes the coarsest stride whose cell (post x 2^level, metres) stays under tau radians seen from the camera
   at the chunk's nearest point. Hysteresis: a level is kept until the wanted one is 15 % of a level away. */
export function chooseLevels(layout, eye, { post, tau, maxLevel }) {
  let changed = false;
  for (const c of layout.chunks) {
    const b = c.box, dx = Math.max(b[0] - eye[0], 0, eye[0] - b[3]), dy = Math.max(b[1] - eye[1], 0, eye[1] - b[4]), dz = Math.max(b[2] - eye[2], 0, eye[2] - b[5]);
    const d = Math.hypot(dx, dy, dz), raw = d > 0 ? Math.log2(tau * d / post) : -Infinity;
    let lv = Math.max(0, Math.min(maxLevel, Math.floor(raw)));
    if (c.level >= 0 && raw >= c.level - 0.15 && raw < c.level + 1.15) lv = c.level;
    if (lv !== c.level) { c.level = lv; changed = true; }
  }
  return changed;
}

/* writeIndices(layout, out, hidden) -> index count. out: Uint32Array large enough (maxIndices). hidden (optional,
   Uint8Array per grid vertex): a cell whose four corners are hidden is left out (the tile under the 5 m patch), and so
   is a skirt step whose two ends are hidden. */
export function writeIndices(layout, out, hidden = null) {
  const { nx, skirtOf } = layout;
  let n = 0;
  const quadSkirt = (a, b) => {   // a -> b along the rim, the chunk on the left seen from above: faces outwards
    if (hidden && hidden[a] && hidden[b]) return;
    const c = skirtOf[a], d = skirtOf[b];
    out[n++] = a; out[n++] = b; out[n++] = c; out[n++] = b; out[n++] = d; out[n++] = c;
  };
  for (const ch of layout.chunks) {
    const s = 1 << Math.max(0, ch.level), I = samples(ch.i0, ch.i1, s), J = samples(ch.j0, ch.j1, s);
    for (let q = 0; q + 1 < J.length; q++) for (let p = 0; p + 1 < I.length; p++) {
      const a = J[q] * nx + I[p], b = J[q] * nx + I[p + 1], c = J[q + 1] * nx + I[p], d = J[q + 1] * nx + I[p + 1];
      if (hidden && hidden[a] && hidden[b] && hidden[c] && hidden[d]) continue;
      out[n++] = a; out[n++] = c; out[n++] = b; out[n++] = b; out[n++] = c; out[n++] = d;   // the top faces up (+y)
    }
    // the rim, in the order of terrain.js's patch ring: along j0 with i rising, down i1 with j rising, back along j1,
    // up i0 (each step a -> b, its two triangles (a, b, a'), (b, b', a'))
    const at = (i, j) => j * nx + i;
    for (let p = 0; p + 1 < I.length; p++) quadSkirt(at(I[p], ch.j0), at(I[p + 1], ch.j0));
    for (let q = 0; q + 1 < J.length; q++) quadSkirt(at(ch.i1, J[q]), at(ch.i1, J[q + 1]));
    for (let p = I.length - 1; p > 0; p--) quadSkirt(at(I[p], ch.j1), at(I[p - 1], ch.j1));
    for (let q = J.length - 1; q > 0; q--) quadSkirt(at(ch.i0, J[q]), at(ch.i0, J[q - 1]));
  }
  return n;
}

/* maxIndices(layout): the index count with every chunk at level 0 (the buffer's size) */
export function maxIndices(layout) {
  let n = 0;
  for (const c of layout.chunks) n += 6 * (c.i1 - c.i0) * (c.j1 - c.j0) + 6 * 2 * ((c.i1 - c.i0) + (c.j1 - c.j0));
  return n;
}

/* gridNormals(pos, nx, ny) -> Float32Array(3 nx ny): vertex normals by central differences (one-sided at the edges) */
export function gridNormals(pos, nx, ny) {
  const nrm = new Float32Array(3 * nx * ny), P = (i, j, c) => pos[3 * (j * nx + i) + c];
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    const i0 = Math.max(0, i - 1), i1 = Math.min(nx - 1, i + 1), j0 = Math.max(0, j - 1), j1 = Math.min(ny - 1, j + 1);
    const tx = [P(i1, j, 0) - P(i0, j, 0), P(i1, j, 1) - P(i0, j, 1), P(i1, j, 2) - P(i0, j, 2)];
    const tz = [P(i, j1, 0) - P(i, j0, 0), P(i, j1, 1) - P(i, j0, 1), P(i, j1, 2) - P(i, j0, 2)];
    let x = tz[1] * tx[2] - tz[2] * tx[1], y = tz[2] * tx[0] - tz[0] * tx[2], z = tz[0] * tx[1] - tz[1] * tx[0];   // tz x tx: up on level ground
    const l = Math.hypot(x, y, z) || 1; x /= l; y /= l; z /= l;
    const o = 3 * (j * nx + i); nrm[o] = x; nrm[o + 1] = y; nrm[o + 2] = z;
  }
  return nrm;
}
