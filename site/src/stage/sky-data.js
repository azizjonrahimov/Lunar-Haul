// The real star sky's data (tools/sky/stars.py; docs/render/FRONTEND_PLAN.md section 3), free of three.js so Node
// tests can read it: the Yale Bright Star Catalogue (BSC5, 9,096 stars to about V 6.5) as J2000 unit vectors, and the
// rotation J2000 -> scene at BASE (x grid east, y up, z grid south) every 6 h from 2028-01-01 00:00 UTC (SPICE,
// MOON_ME), so the sky turns with the Moon. Hours are the Earth track's: a scene package's earth.start_h + t.

/* parseStars(ArrayBuffer) -> {n, dir: Float32Array(3n), mag: Float32Array(n), rgb: Float32Array(3n)} */
export function parseStars(buf) {
  const dv = new DataView(buf);
  if (String.fromCharCode(dv.getUint8(0), dv.getUint8(1), dv.getUint8(2), dv.getUint8(3)) !== 'LHST') throw new Error('not a star file');
  const n = dv.getUint32(6, true), dir = new Float32Array(3 * n), mag = new Float32Array(n), rgb = new Float32Array(3 * n);
  for (let i = 0, o = 10; i < n; i++, o += 12) {
    const x = dv.getInt16(o, true), y = dv.getInt16(o + 2, true), z = dv.getInt16(o + 4, true), l = Math.hypot(x, y, z) || 1;
    dir[3 * i] = x / l; dir[3 * i + 1] = y / l; dir[3 * i + 2] = z / l;
    mag[i] = dv.getInt16(o + 6, true) / 100;
    for (let c = 0; c < 3; c++) rgb[3 * i + c] = dv.getUint8(o + 8 + c) / 255;
  }
  return { n, dir, mag, rgb };
}

/* parseRotation(ArrayBuffer) -> {stepH, n, q: Float32Array(4n)} (quaternions x, y, z, w) */
export function parseRotation(buf) {
  const dv = new DataView(buf);
  if (String.fromCharCode(dv.getUint8(0), dv.getUint8(1), dv.getUint8(2), dv.getUint8(3)) !== 'LHRT') throw new Error('not a rotation file');
  const stepH = dv.getUint16(6, true), n = dv.getUint32(8, true);
  return { stepH, n, q: new Float32Array(buf.slice(12, 12 + 16 * n)) };
}

/* rotationAt(rot, hours) -> [x, y, z, w]: the normalised blend of the two nearest samples (the Moon turns 3.3 deg in
   6 h; the blend is within 0.001 deg of SPICE). Hours outside the track are wrapped onto it, as the scenes do. */
export function rotationAt(rot, hours) {
  const span = (rot.n - 1) * rot.stepH, h = ((hours % span) + span) % span, x = h / rot.stepH, i = Math.min(rot.n - 2, Math.floor(x)), f = x - i, q = rot.q;
  const a = 4 * i, b = a + 4, s = q[a] * q[b] + q[a + 1] * q[b + 1] + q[a + 2] * q[b + 2] + q[a + 3] * q[b + 3] < 0 ? -1 : 1;
  const r = [0, 1, 2, 3].map(k => q[a + k] * (1 - f) + s * q[b + k] * f), l = Math.hypot(...r);
  return r.map(v => v / l);
}

/* rotate([x, y, z, w], [vx, vy, vz]) -> the vector turned by the quaternion */
export function rotate(q, v) {
  const [x, y, z, w] = q, [vx, vy, vz] = v;
  const tx = 2 * (y * vz - z * vy), ty = 2 * (z * vx - x * vz), tz = 2 * (x * vy - y * vx);
  return [vx + w * tx + y * tz - z * ty, vy + w * ty + z * tx - x * tz, vz + w * tz + x * ty - y * tx];
}
