// Base Site Finder, the whole Moon (F-90): a globe you can turn, with the page's own map picture (equirectangular,
// the hillshade already in it) as its texture. Unlit, it draws only when something changes. Drag turns it, the wheel
// zooms once the canvas has focus, two fingers pinch; arrow keys turn, plus and minus zoom. A click (not a drag) on
// the Moon reports its latitude and longitude. Zooming in close over a pole hands over to that pole's map (onPole).
import * as THREE from 'three';
import { onGlobe, fromGlobe } from './core.js';

const NEAR = 1.18, FAR = 8, HOME = 5.6, POLE_LAT = 70;

// lift(): the share of the canvas height to raise the Moon by (the place card covers the foot of the stage on wide screens)
export function createGlobe({ canvas, colour, onPick = () => {}, onPole = () => {}, onFrame = () => {}, lift = () => 0, home = HOME }) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false, powerPreference: 'high-performance' });
  renderer.setClearColor(0x070b14, 1);
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(30, 1, 0.01, 20);
  const tex = new THREE.CanvasTexture(colour); tex.colorSpace = THREE.SRGBColorSpace; tex.wrapS = THREE.RepeatWrapping;   // the picture's edge (longitude 0) joins without a seam
  tex.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  const ball = new THREE.Mesh(new THREE.SphereGeometry(1, 192, 96), new THREE.MeshBasicMaterial({ map: tex }));
  ball.rotation.y = Math.PI / 2;   // three's sphere starts its texture at -x; this puts longitude 0 at +z, east at +x (core.onGlobe)
  scene.add(ball);

  // the camera looks at the centre from above a point of the surface: lat, lon (degrees) and dist (Moon radii)
  const view = { lat: 10, lon: 0, dist: home };
  let dirty = true, raf = 0, w = 0, h = 0, last = 0, anim = null, handed = false;
  const stats = { frames: 0, ms: 0, worst: 0 };
  function place() {
    view.lat = Math.max(-88, Math.min(88, view.lat)); view.dist = Math.min(FAR, Math.max(NEAR, view.dist)); view.lon = ((view.lon % 360) + 360) % 360;
    camera.position.set(...onGlobe(view.lat, view.lon, view.dist)); camera.up.set(0, 1, 0); camera.lookAt(0, 0, 0);
  }
  function size() {
    const r = canvas.getBoundingClientRect(), dpr = Math.min(2, devicePixelRatio || 1);
    if (!r.width || !r.height) return false;
    if (r.width !== w || r.height !== h) { w = r.width; h = r.height; renderer.setPixelRatio(dpr); renderer.setSize(w, h, false); camera.aspect = w / h; camera.setViewOffset(w, h, 0, h * lift(), w, h); }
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
    // close in over a pole: that pole's own map is finer, so the page switches to it (once per approach)
    const near = view.dist < NEAR + 0.15 && Math.abs(view.lat) >= POLE_LAT;
    if (near && !handed) { handed = true; onPole(view.lat > 0 ? 'north' : 'south'); } else if (!near) handed = false;
  }
  const kick = () => { if (!raf) raf = requestAnimationFrame(frame); };
  const change = () => { dirty = true; kick(); };
  const glide = (to, ms) => { const from = { ...view }; if (to.lon !== undefined) { let d = to.lon - from.lon; d = ((d + 540) % 360) - 180; to = { ...to, lon: from.lon + d }; } anim = { from, to, ms, t0: performance.now() }; kick(); };

  // pointer: one finger or the mouse turns the Moon; two fingers pinch; a click without a drag picks a point
  const down = new Map(); let pinch = 0, moved = 0;
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
  canvas.addEventListener('pointerdown', e => { down.set(e.pointerId, [e.clientX, e.clientY]); anim = null; moved = 0; try { canvas.setPointerCapture(e.pointerId); } catch { /* a pointer the browser no longer tracks */ } if (down.size === 2) { const [a, b] = [...down.values()]; pinch = Math.hypot(a[0] - b[0], a[1] - b[1]); } });
  canvas.addEventListener('pointermove', e => {
    const p = down.get(e.pointerId); if (!p) return;
    const dx = e.clientX - p[0], dy = e.clientY - p[1], k = 0.11 * (view.dist - 0.95); down.set(e.pointerId, [e.clientX, e.clientY]); moved += Math.abs(dx) + Math.abs(dy);
    if (down.size === 2) { const [a, b] = [...down.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch && d) view.dist = 1 + (view.dist - 1) * pinch / d; pinch = d; }
    else { view.lon -= dx * k; view.lat += dy * k; }
    change();
  });
  const up = e => {
    const was = down.has(e.pointerId); down.delete(e.pointerId); pinch = 0;
    if (!was || moved > 6 || e.type === 'pointercancel') return;
    const r = canvas.getBoundingClientRect(); ndc.set((e.clientX - r.left) / r.width * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ndc, camera); const hit = ray.intersectObject(ball)[0];
    if (hit) onPick(...fromGlobe([hit.point.x, hit.point.y, hit.point.z]));
  };
  canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
  canvas.addEventListener('wheel', e => { if (document.activeElement !== canvas) return; e.preventDefault(); view.dist = 1 + (view.dist - 1) * Math.exp(e.deltaY * 0.0012); change(); }, { passive: false });
  canvas.addEventListener('keydown', e => {
    const k = e.key, step = 10;
    if (k === 'ArrowLeft') view.lon -= step; else if (k === 'ArrowRight') view.lon += step; else if (k === 'ArrowUp') view.lat += step; else if (k === 'ArrowDown') view.lat -= step;
    else if (k === '+' || k === '=') view.dist = 1 + (view.dist - 1) * 0.8; else if (k === '-' || k === '_') view.dist = 1 + (view.dist - 1) / 0.8; else return;
    e.preventDefault(); anim = null; change();
  });
  const ro = new ResizeObserver(change); ro.observe(canvas);

  // Phase 8 (F7): give the GPU context back. This renderer is the page's own (not the shared stage), and a browser
  // allows only a handful of live contexts: three finder views plus a stage page in another tab could lose one.
  let gone = false;
  function dispose() {
    if (gone) return; gone = true;
    if (raf) cancelAnimationFrame(raf); raf = -1; ro.disconnect();
    ball.geometry.dispose(); ball.material.dispose(); tex.dispose();
    renderer.dispose(); renderer.forceContextLoss();
  }
  addEventListener('pagehide', e => { if (!e.persisted) dispose(); }, { once: true });

  const v = new THREE.Vector3();
  place(); change();
  return {
    view, stats, dispose,
    refresh() { tex.needsUpdate = true; change(); },
    zoom(f) { glide({ dist: Math.min(FAR, Math.max(NEAR, 1 + (view.dist - 1) * f)) }, 300); },
    lookAt(lat, lon, dist = Math.min(view.dist, 2.6)) { handed = true; glide({ lat: Math.max(-80, Math.min(80, lat)), lon, dist }, 700); },
    // a place on the canvas, in CSS px; show: on the side of the Moon that faces the camera
    project(lat, lon) {
      const p = onGlobe(lat, lon, 1.002); v.set(p[0], p[1], p[2]);
      const facing = v.dot(camera.position) > 1.05; v.project(camera);
      return { x: (v.x + 1) / 2 * w, y: (1 - v.y) / 2 * h, show: facing && Math.abs(v.x) <= 1 && Math.abs(v.y) <= 1 };
    },
  };
}
