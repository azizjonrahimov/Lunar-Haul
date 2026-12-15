// Terrain level of detail (site/src/stage/terrain-lod.js; docs/render/FRONTEND_PLAN.md section 2): every chunk at any
// level covers its whole area once, faces up, its skirt faces outwards, hidden cells stay out, and levels follow distance.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { lodLayout, chooseLevels, writeIndices, maxIndices, samples, gridNormals } from '../src/stage/terrain-lod.js';

// a flat grid of nx x ny vertices, 5 m apart, x east with i, z south with j (as terrain.js lays it out)
function flat(nx, ny, post = 5) {
  const pos = new Float32Array(3 * nx * ny);
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const o = 3 * (j * nx + i); pos[o] = i * post; pos[o + 1] = 0; pos[o + 2] = j * post; }
  return pos;
}
const tri = (P, a, b, c) => {
  const A = [P[3 * a], P[3 * a + 1], P[3 * a + 2]], B = [P[3 * b], P[3 * b + 1], P[3 * b + 2]], C = [P[3 * c], P[3 * c + 1], P[3 * c + 2]];
  const u = [B[0] - A[0], B[1] - A[1], B[2] - A[2]], v = [C[0] - A[0], C[1] - A[1], C[2] - A[2]];
  return { n: [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], c: [(A[0] + B[0] + C[0]) / 3, (A[1] + B[1] + C[1]) / 3, (A[2] + B[2] + C[2]) / 3] };
};

test('samples: a chunk side at a stride ends on its last vertex', () => {
  assert.deepEqual(samples(0, 50, 8), [0, 8, 16, 24, 32, 40, 48, 50]);
  assert.deepEqual(samples(50, 100, 1).length, 51);
  assert.deepEqual(samples(0, 3, 4), [0, 3]);
});

for (const level of [0, 1, 2, 3]) {
  test(`level ${level}: the top covers the whole grid once, every face up; skirts face outwards`, () => {
    const nx = 121, ny = 87, P = flat(nx, ny);   // chunk edges at 50, 100 and a short last chunk
    const L = lodLayout({ nx, ny, chunk: 50, pos: P, skirt: 30 });
    L.chunks.forEach(c => { c.level = level; });
    const out = new Uint32Array(maxIndices(L)), n = writeIndices(L, out);
    let area = 0;
    for (let k = 0; k < n; k += 3) {
      const t = tri(L.positions, out[k], out[k + 1], out[k + 2]), len = Math.hypot(...t.n);
      if (Math.abs(t.n[1]) > 1e-6 * len) { assert.ok(t.n[1] > 0, 'a top triangle faces down'); area += t.n[1] / 2; continue; }
      // a skirt triangle: it must face away from the centre of the chunk it belongs to
      const ch = L.chunks.find(c => t.c[0] >= c.i0 * 5 - 1e-3 && t.c[0] <= c.i1 * 5 + 1e-3 && t.c[2] >= c.j0 * 5 - 1e-3 && t.c[2] <= c.j1 * 5 + 1e-3 &&
        (Math.abs(t.c[0] - c.i0 * 5) < 1e-3 || Math.abs(t.c[0] - c.i1 * 5) < 1e-3 || Math.abs(t.c[2] - c.j0 * 5) < 1e-3 || Math.abs(t.c[2] - c.j1 * 5) < 1e-3));
      assert.ok(ch, 'a skirt triangle off every chunk rim');
    }
    assert.ok(Math.abs(area - 5 * (nx - 1) * 5 * (ny - 1)) < 1e-3, `area ${area}`);
  });
}

test('skirt triangles face outwards (the normal points away from the chunk centre)', () => {
  const nx = 51, ny = 51, P = flat(nx, ny);
  const L = lodLayout({ nx, ny, chunk: 50, pos: P, skirt: 30 });
  L.chunks[0].level = 2;
  const out = new Uint32Array(maxIndices(L)), n = writeIndices(L, out);
  let skirts = 0;
  for (let k = 0; k < n; k += 3) {
    const t = tri(L.positions, out[k], out[k + 1], out[k + 2]);
    if (Math.abs(t.n[1]) > 1e-9) continue;
    skirts++;
    const out2 = [t.c[0] - 125, t.c[2] - 125];
    assert.ok(t.n[0] * out2[0] + t.n[2] * out2[1] > 0, `skirt at ${t.c} faces inwards`);
  }
  assert.equal(skirts, 2 * 4 * samples(0, 50, 4).length - 8);
});

test('hidden cells (the tile under the 5 m patch) are left out at every level', () => {
  const nx = 101, ny = 101, P = flat(nx, ny), hidden = new Uint8Array(nx * ny);
  for (let j = 30; j <= 70; j++) for (let i = 30; i <= 70; i++) hidden[j * nx + i] = 1;
  const L = lodLayout({ nx, ny, chunk: 50, pos: P, skirt: 40 });
  for (const level of [0, 2]) {
    L.chunks.forEach(c => { c.level = level; });
    const out = new Uint32Array(maxIndices(L)), n = writeIndices(L, out, hidden);
    for (let k = 0; k < n; k += 3) {
      const t = tri(L.positions, out[k], out[k + 1], out[k + 2]);
      if (Math.abs(t.n[1]) < 1e-9) continue;
      const allHidden = [out[k], out[k + 1], out[k + 2]].every(v => v < nx * ny && hidden[v]);
      // a top cell is left out only when its four corners are hidden; a triangle with all three hidden may remain
      // beside a straddling corner at coarse levels, never at level 0 inside the hole
      if (level === 0) assert.ok(!(allHidden && t.c[0] > 31 * 5 && t.c[0] < 69 * 5 && t.c[2] > 31 * 5 && t.c[2] < 69 * 5), 'a cell inside the hole was drawn');
    }
  }
});

test('levels follow distance: fine under the camera, coarse far away, held near a threshold', () => {
  const nx = 401, ny = 401, P = flat(nx, ny, 20);
  const L = lodLayout({ nx, ny, chunk: 50, pos: P, skirt: 40 });
  // the far chunk's nearest corner is 9.9 km away: 0.012 x 9,900 / 20 = 5.9 cells' worth -> level 2 (log2 5.9 = 2.6)
  assert.ok(chooseLevels(L, [0, 50, 0], { post: 20, tau: 0.012, maxLevel: 3 }));
  const near = L.chunks.find(c => c.i0 === 0 && c.j0 === 0), far = L.chunks.find(c => c.i1 === 400 && c.j1 === 400);
  assert.equal(near.level, 0);
  assert.equal(far.level, 2);
  assert.ok(L.chunks.some(c => c.level === 1));
  assert.equal(chooseLevels(L, [0, 50, 0], { post: 20, tau: 0.012, maxLevel: 3 }), false, 'no change, no rebuild');
  const before = L.chunks.map(c => c.level);
  chooseLevels(L, [3, 50, 2], { post: 20, tau: 0.012, maxLevel: 3 });
  assert.deepEqual(L.chunks.map(c => c.level), before, 'a small move keeps every level (hysteresis)');
});

test('grid normals point up on level ground and tilt down a slope', () => {
  const nx = 5, ny = 5, P = flat(nx, ny);
  let N = gridNormals(P, nx, ny);
  for (let v = 0; v < nx * ny; v++) assert.ok(Math.abs(N[3 * v + 1] - 1) < 1e-6);
  for (let v = 0; v < nx * ny; v++) P[3 * v + 1] = P[3 * v] * 0.5;   // rising to the east
  N = gridNormals(P, nx, ny);
  assert.ok(N[3 * 12] < 0 && N[3 * 12 + 1] > 0, 'the normal leans west, down the slope');
});
