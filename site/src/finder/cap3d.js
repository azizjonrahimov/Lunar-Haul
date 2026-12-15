// Base Site Finder (F-88): the south-pole cap as a 3D dome. A grid of the height model laid on the sphere (heights
// times EXAG), unlit, with the page's own map picture as its texture (the hillshade is already in the picture), over a
// dark ball for the rest of the Moon. It draws only when something changes. Drag turns it, the wheel zooms once the
// canvas has focus, two fingers pinch; arrow keys turn, plus and minus zoom. Up close the colours give way to the
// plain grey ground.
import * as THREE from 'three';
import { onSphere, fromSphere } from './core.js';

const EXAG = 5, STEP = 4, CLOSE = 0.3, NEAR = 0.09, FAR = 1.4, HOME = 0.7, LIFT = 0.07;   // LIFT: the picture sits this share of its height above the middle, clear of the card at the foot
const rad = d => d * Math.PI / 180;

export function createCap({ canvas, grid, height, colour, grey, intro = true, onFrame = () => {}, onPick = null }) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false, powerPreference: 'high-performance' });
  renderer.setClearColor(0x070b14, 1);
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(35, 1, 0.01, 10);

  // the cap: one vertex every STEP map dots; cells with a corner outside the data are left out, so the rim is round
  const cols = [], rows = [];
  for (let c = 0; c < grid.w; c += STEP) cols.push(c); if (cols[cols.length - 1] !== grid.w - 1) cols.push(grid.w - 1);
  for (let r = 0; r < grid.h; r += STEP) rows.push(r); if (rows[rows.length - 1] !== grid.h - 1) rows.push(grid.h - 1);
  const nx = cols.length, ny = rows.length, pos = new Float32Array(nx * ny * 3), uv = new Float32Array(nx * ny * 2), has = new Uint8Array(nx * ny);
  const metres = v => -8000 + 0.25 * v;   // height_u16.png: 0 = no data
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    const k = j * nx + i, v = height.data[rows[j] * height.w + cols[i]], p = onSphere(grid.toMetres(cols[i], rows[j]), v ? metres(v) * EXAG : 0);
    has[k] = v ? 1 : 0; pos.set(p, 3 * k); uv[2 * k] = (cols[i] + 0.5) / grid.w; uv[2 * k + 1] = 1 - (rows[j] + 0.5) / grid.h;
  }
  const index = [];
  for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    const a = j * nx + i, b = a + 1, c = a + nx, d = c + 1;
    if (has[a] && has[b] && has[c] && has[d]) index.push(a, c, b, b, c, d);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); geo.setIndex(index);
  const tex = c => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy()); return t; };
  const maps = { colour: tex(colour), grey: tex(grey) }, mat = new THREE.MeshBasicMaterial({ map: maps.colour, side: THREE.DoubleSide });
  const cap = new THREE.Mesh(geo, mat); scene.add(cap);
  // the rest of the Moon: a dark ball just under the lowest ground
  scene.add(new THREE.Mesh(new THREE.SphereGeometry(1 - 8000 * EXAG / 1737400 - 0.002, 96, 48), new THREE.MeshBasicMaterial({ color: 0x1a1d24 })));

  // the camera circles the pole: az around the axis, tilt from straight above, dist from the pole (Moon radii)
  const target = new THREE.Vector3(0, 1, 0), view = { az: 0, tilt: rad(intro ? 4 : 38), dist: intro ? 0.9 : HOME };
  let dirty = true, raf = 0, close = false, w = 0, h = 0, last = 0;
  const stats = { frames: 0, ms: 0, worst: 0 };
  function place() {
    view.tilt = Math.min(rad(78), Math.max(rad(1), view.tilt)); view.dist = Math.min(FAR, Math.max(NEAR, view.dist));
    const s = Math.sin(view.tilt);
    camera.position.set(target.x + view.dist * s * Math.sin(view.az), target.y + view.dist * Math.cos(view.tilt), target.z + view.dist * s * Math.cos(view.az));
    camera.up.set(-Math.sin(view.az), 0, -Math.cos(view.az));   // straight above the pole, "up" on screen is the map's up
    camera.lookAt(target);
    if ((view.dist < CLOSE) !== close) { close = !close; mat.map = close ? maps.grey : maps.colour; mat.needsUpdate = true; }
  }
  function size() {
    const r = canvas.getBoundingClientRect(), dpr = Math.min(2, devicePixelRatio || 1);
    if (!r.width || !r.height) return false;
    if (r.width !== w || r.height !== h) { w = r.width; h = r.height; renderer.setPixelRatio(dpr); renderer.setSize(w, h, false); camera.aspect = w / h; camera.setViewOffset(w, h, 0, h * LIFT, w, h); }
    return true;
  }
  function frame(t) {
    raf = 0;
    if (anim) { const k = Math.min(1, (t - anim.t0) / anim.ms), e = k * k * (3 - 2 * k); for (const key of Object.keys(anim.to)) view[key] = anim.from[key] + (anim.to[key] - anim.from[key]) * e; if (k >= 1) anim = null; dirty = true; }
    if (!dirty || !size()) return;
    dirty = false; place(); renderer.render(scene, camera); onFrame();
    if (last) { const ms = t - last; if (ms < 2000) { stats.frames++; stats.ms += ms; stats.worst = Math.max(stats.worst, ms); } }
    last = anim ? t : 0;
    if (anim) kick();
  }
  const kick = () => { if (!raf) raf = requestAnimationFrame(frame); };
  const change = () => { dirty = true; kick(); };
  let anim = null;
  const glide = (to, ms) => { anim = { from: { ...view }, to, ms, t0: performance.now() }; kick(); };

  // pointer: one finger or the mouse turns and tilts; two fingers pinch; a click without a drag picks a spot (F-94)
  const down = new Map(), ray = new THREE.Raycaster(), ndc = new THREE.Vector2(); let pinch = 0, moved = 0, many = false;
  canvas.addEventListener('pointerdown', e => { down.set(e.pointerId, [e.clientX, e.clientY]); try { canvas.setPointerCapture(e.pointerId); } catch { /* a pointer the browser no longer tracks */ } anim = null; if (down.size === 1) { moved = 0; many = false; } if (down.size === 2) { many = true; const [a, b] = [...down.values()]; pinch = Math.hypot(a[0] - b[0], a[1] - b[1]); } });
  canvas.addEventListener('pointermove', e => {
    const p = down.get(e.pointerId); if (!p) return;
    const dx = e.clientX - p[0], dy = e.clientY - p[1]; down.set(e.pointerId, [e.clientX, e.clientY]); moved += Math.abs(dx) + Math.abs(dy);
    if (down.size === 2) { const [a, b] = [...down.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch && d) view.dist *= pinch / d; pinch = d; }
    else { view.az -= dx * 0.006; view.tilt -= dy * 0.005; }
    change();
  });
  const up = e => {
    const was = down.has(e.pointerId); down.delete(e.pointerId); pinch = 0;
    if (e.type !== 'pointerup' || !was || !onPick || many || moved > 6 || down.size) return;
    const r = canvas.getBoundingClientRect(); ndc.set((e.clientX - r.left) / r.width * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    place(); ray.setFromCamera(ndc, camera); const hit = ray.intersectObject(cap, false)[0];
    if (hit) onPick(fromSphere([hit.point.x, hit.point.y, hit.point.z]));
  };
  canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
  canvas.addEventListener('wheel', e => { if (document.activeElement !== canvas) return; e.preventDefault(); view.dist *= Math.exp(e.deltaY * 0.0012); change(); }, { passive: false });
  canvas.addEventListener('keydown', e => {
    const k = e.key, step = rad(10);
    if (k === 'ArrowLeft') view.az -= step; else if (k === 'ArrowRight') view.az += step; else if (k === 'ArrowUp') view.tilt -= step; else if (k === 'ArrowDown') view.tilt += step;
    else if (k === '+' || k === '=') view.dist *= 0.8; else if (k === '-' || k === '_') view.dist /= 0.8; else return;
    e.preventDefault(); anim = null; change();
  });
  const ro = new ResizeObserver(change); ro.observe(canvas);

  // Phase 8 (F7): give the GPU context back (see globe.js)
  let gone = false;
  function dispose() {
    if (gone) return; gone = true;
    if (raf) cancelAnimationFrame(raf); raf = -1; ro.disconnect();
    scene.traverse(o => { if (o.isMesh) { o.geometry.dispose(); o.material.dispose(); } });
    maps.colour.dispose(); maps.grey.dispose();
    renderer.dispose(); renderer.forceContextLoss();
  }
  addEventListener('pagehide', e => { if (!e.persisted) dispose(); }, { once: true });

  const v = new THREE.Vector3(), n = new THREE.Vector3();
  place();
  if (intro) glide({ az: rad(-25), tilt: rad(40), dist: HOME }, 2600); else change();

  return {
    view, stats, dispose,
    refresh() { maps.colour.needsUpdate = true; change(); },
    zoom(f) { glide({ ...view, dist: Math.min(FAR, Math.max(NEAR, view.dist * f)) }, 300); },
    // a point of the map (metres, height in m) on the canvas, in CSS px; show: on the near side and inside the picture
    project(xy, heightM = 0) {
      const p = onSphere(xy, heightM * EXAG + 300 * EXAG); v.set(p[0], p[1], p[2]); n.copy(v).normalize();
      const facing = n.dot(camera.position.clone().sub(v)) > 0; v.project(camera);
      return { x: (v.x + 1) / 2 * w, y: (1 - v.y) / 2 * h, show: facing && v.z < 1 && Math.abs(v.x) <= 1 && Math.abs(v.y) <= 1 };
    },
  };
}
