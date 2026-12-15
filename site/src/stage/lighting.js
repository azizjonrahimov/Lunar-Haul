// Lighting presets (research §1.6, §2.2). "exhibit": a dark studio stage lit by RoomEnvironment (PMREM) and a soft key
// light, for taking a vehicle apart. "onsite": the lunar south pole: black sky, one hard sun at az/el (el 1.5° by
// default), a dim environment that is only regolith bounce, a regolith ground (or a page's own lunar terrain, see
// terrain.js) and the sky (sky.js: Earth from its track, stars at a long exposure). Night: the sun off, faint earthshine.
// Directions: y up, north = -z, east = +x, azimuth clockwise from north.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { createSky } from './sky.js';

const DEG = Math.PI / 180;
export const EARTH_DIAMETER_DEG = 1.9;   // 12,742 km / 384,400 km (research §2.2)

// ---------- cascaded sun shadows (docs/render/FRONTEND_PLAN.md section 1) ----------
// The sun stays the one light that lights the scene, with its shadow map fitted to the focused object (cascade 0). Wider
// cascades are directional lights of intensity 0 along the sun: three renders and binds their shadow maps, but they add
// no light. sunShadow() samples, per fragment, the finest map that covers it (selection by coverage, so it needs no split
// distances and serves our custom terrain shader too). Compiled only where more than one directional light casts a
// shadow; every other page builds the same shaders as before.
const SUN_SHADOW_GLSL = /* glsl */`
#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 1 && defined( SHADOWMAP_TYPE_PCF )
float sunShadow() {
  float s = 1.0; bool found = false; vec3 p;
  #pragma unroll_loop_start
  for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
    p = vDirectionalShadowCoord[ i ].xyz / vDirectionalShadowCoord[ i ].w;
    if ( ! found && all( greaterThan( p.xy, vec2( 0.015 ) ) ) && all( lessThan( p.xy, vec2( 0.985 ) ) ) && p.z <= 1.0 ) {
      s = getShadow( directionalShadowMap[ i ], directionalLightShadows[ i ].shadowMapSize, directionalLightShadows[ i ].shadowIntensity, directionalLightShadows[ i ].shadowBias, directionalLightShadows[ i ].shadowRadius, vDirectionalShadowCoord[ i ] );
      found = true;
    }
  }
  #pragma unroll_loop_end
  return s;
}
#endif`;
const DIR_SHADOW_LINE = 'directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap[ i ], directionalLightShadow.shadowMapSize, directionalLightShadow.shadowIntensity, directionalLightShadow.shadowBias, directionalLightShadow.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;';
let shaderPatched = false;
function patchShaderChunks() {
  if (shaderPatched) return; shaderPatched = true;
  const C = THREE.ShaderChunk;
  if (!C.lights_fragment_begin.includes(DIR_SHADOW_LINE)) { console.warn('cascaded shadows: three.js lighting chunk changed; cascades off'); shaderPatched = 'failed'; return; }
  C.shadowmap_pars_fragment += SUN_SHADOW_GLSL;
  C.lights_fragment_begin = C.lights_fragment_begin.replace(DIR_SHADOW_LINE, `#if NUM_DIR_LIGHT_SHADOWS > 1 && defined( SHADOWMAP_TYPE_PCF )
		#if UNROLLED_LOOP_INDEX == 0
		directLight.color *= ( directLight.visible && receiveShadow ) ? sunShadow() : 1.0;
		#endif
		#else
		${DIR_SHADOW_LINE}
		#endif`);
}
patchShaderChunks();
export const cascadesAvailable = () => shaderPatched === true;
// Small casters (scattered rocks) are kept out of the wide cascades: their texels are tens of centimetres across and
// metres along the ground, so a 0.3 m stone's shadow would not show there, while drawing 8,000 stones into two more maps
// doubled the frame's triangles. three tests the *main* camera's layers in shadow passes, so a layer cannot do it; the
// object's onBeforeShadow hook sees which shadow camera is drawing and draws nothing into a wide one.
export function keepOutOfWideShadows(obj) {
  obj.onBeforeShadow = (r, o, cam, shadowCam) => {
    if (!shadowCam.userData.wide) return;
    if (o.isInstancedMesh) { o.userData.n = o.count; o.count = 0; } else { o.userData.dr = o.geometry.drawRange.count; o.geometry.drawRange.count = 0; }
  };
  obj.onAfterShadow = (r, o, cam, shadowCam) => {
    if (!shadowCam.userData.wide) return;
    if (o.isInstancedMesh) o.count = o.userData.n; else o.geometry.drawRange.count = o.userData.dr;
  };
  return obj;
}

export function dirFromAzEl(az, el) {
  return new THREE.Vector3(Math.sin(az * DEG) * Math.cos(el * DEG), Math.sin(el * DEG), -Math.cos(az * DEG) * Math.cos(el * DEG));
}

// Environment for on-site views: black sky; the lower hemisphere is faint grey regolith bounce, a little brighter
// towards the sun's azimuth (level ground gets sin(1.5°) ~ 2.6 % of the sun and reflects ~12 % of that).
function lunarEnvScene(sunDir) {
  const s = new THREE.Scene();
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false,
    uniforms: { sun: { value: new THREE.Vector2(sunDir.x, sunDir.z).normalize() } },
    vertexShader: 'varying vec3 vDir; void main() { vDir = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform vec2 sun; varying vec3 vDir;
      void main() {
        float below = smoothstep(0.02, -0.06, vDir.y);
        float toward = max(0.0, dot(normalize(vDir.xz + 1e-5), sun));
        vec3 c = vec3(0.010 + 0.030 * toward * toward) * below;
        gl_FragColor = vec4(c, 1.0);
      }`,
  });
  s.add(new THREE.Mesh(new THREE.SphereGeometry(10, 48, 24), mat));
  return s;
}

// Procedural regolith ground: a gently rolling plane (seeded value noise, +-0.6 m) so slopes facing the low sun catch
// light; flagged representative detail. Size in metres.
function groundMesh(size, segments) {
  const g = new THREE.PlaneGeometry(size, size, segments, segments);
  g.rotateX(-Math.PI / 2);
  const p = g.attributes.position, rnd = (x, z) => { const s = Math.sin(x * 127.1 + z * 311.7) * 43758.5453; return s - Math.floor(s); };
  const noise = (x, z) => {
    const xi = Math.floor(x), zi = Math.floor(z), xf = x - xi, zf = z - zi, u = xf * xf * (3 - 2 * xf), v = zf * zf * (3 - 2 * zf);
    const a = rnd(xi, zi), b = rnd(xi + 1, zi), c = rnd(xi, zi + 1), d = rnd(xi + 1, zi + 1);
    return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
  };
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), z = p.getZ(i), r = Math.hypot(x, z);
    const h = (noise(x / 18, z / 18) - 0.5) * 1.2 + (noise(x / 5, z / 5) - 0.5) * 0.25;
    p.setY(i, h * Math.min(1, Math.max(0, (r - 8) / 12)));   // flat apron under the subject
  }
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: new THREE.Color().setRGB(0.12, 0.118, 0.112), roughness: 1, metalness: 0 }));
  m.receiveShadow = true; m.name = 'ground'; m.userData.noPick = true;
  return m;
}

export function createLighting(renderer, scene, { onAssets = () => {} } = {}) {
  const pmrem = new THREE.PMREMGenerator(renderer);
  const group = new THREE.Group(); group.name = 'lighting';
  scene.add(group);
  const sun = new THREE.DirectionalLight(0xffffff, 3); sun.castShadow = true;
  const fill = new THREE.DirectionalLight(0x9fc8ff, 0.6);
  group.add(sun, sun.target, fill);
  let env = null, floor = null, sky = null, preset = 'exhibit', sunAzEl = { az: 135, el: 1.5 }, night = false, ground = true, groundY = null;
  let bounds = new THREE.Box3(new THREE.Vector3(-1, 0, -1), new THREE.Vector3(1, 2, 1));
  const SUN_ONSITE = 10;
  // cascades: [{light, half}] round the camera; yRange: the world heights the ground spans there (page-supplied)
  let cascades = [], casc = { yRange: null, reach: 800 };
  const _eye = new THREE.Vector3(), _c = new THREE.Vector3(), _p = new THREE.Vector3(), _fwd = new THREE.Vector3(), _lc = new THREE.Object3D();
  function fitCascades(camera) {
    // castShadow stays on (switching it changes every lit shader); at night the maps just stop being redrawn
    const off = preset !== 'onsite' || night;
    for (const k of cascades) k.light.shadow.autoUpdate = !off;
    if (!cascades.length || off) return;
    const d = dirFromAzEl(sunAzEl.az, sunAzEl.el), horiz = new THREE.Vector3(d.x, 0, d.z).normalize();
    camera.getWorldDirection(_fwd); _fwd.y = 0; if (_fwd.lengthSq() < 1e-6) _fwd.set(0, 0, -1); _fwd.normalize();
    for (const k of cascades) {
      const L = k.light, h = k.half;
      // a ground square ahead of the camera, stretched towards the sun by the longest shadow that can fall into it
      _c.copy(camera.position).addScaledVector(_fwd, h * 0.6);
      const yr = typeof casc.yRange === 'function' ? casc.yRange(_c.x, _c.z, h) : casc.yRange;
      const [y0, y1] = yr || [bounds.min.y - 60, bounds.max.y + 80];
      _c.y = (y0 + y1) / 2;
      _eye.copy(_c).addScaledVector(d, 10);
      _lc.position.copy(_eye); _lc.up.set(0, 1, 0); _lc.lookAt(_c); _lc.updateMatrixWorld(true);
      const inv = _lc.matrixWorld.clone().invert();
      let x0 = Infinity, x1 = -Infinity, v0 = Infinity, v1 = -Infinity, z0 = Infinity, z1 = -Infinity;
      for (const sx of [-1, 1]) for (const sz of [-1, 1]) for (const yy of [y0, y1]) for (const ext of [0, casc.reach]) {
        _p.set(_c.x + sx * h, yy, _c.z + sz * h).addScaledVector(horiz, ext).applyMatrix4(inv);
        x0 = Math.min(x0, _p.x); x1 = Math.max(x1, _p.x); v0 = Math.min(v0, _p.y); v1 = Math.max(v1, _p.y); z0 = Math.min(z0, _p.z); z1 = Math.max(z1, _p.z);
      }
      // texel-snapped bounds, so the shadows do not crawl as the camera moves
      const size = L.shadow.mapSize.x, tx = (x1 - x0) / size, ty = (v1 - v0) / size;
      x0 = Math.floor(x0 / tx) * tx; x1 = x0 + tx * size; v0 = Math.floor(v0 / ty) * ty; v1 = v0 + ty * size;
      // the light sits beyond the nearest corner towards the sun
      const back = Math.max(0, z1) + 20;
      L.position.copy(_eye).addScaledVector(d, back); L.target.position.copy(_c);
      const cam = L.shadow.camera;
      cam.left = x0; cam.right = x1; cam.bottom = v0; cam.top = v1; cam.near = 1; cam.far = back - z0 + 20;
      cam.updateProjectionMatrix();
      // a texel spans (x1 - x0) / size across and ty / sin(el) along the ground: biases scale with it
      L.shadow.bias = -0.0002; L.shadow.normalBias = Math.max(tx, ty) * 1.5;
    }
  }
  function setEnv(tex) { if (env) env.dispose(); env = tex; scene.environment = tex; }
  function clearExtras() {
    if (floor) { group.remove(floor); floor.geometry.dispose(); floor.material.dispose(); floor = null; }
    if (sky) { group.remove(sky.group); sky.dispose(); sky = null; }
  }
  function applyNight() {
    if (preset !== 'onsite') return;
    sun.intensity = night ? 0 : SUN_ONSITE; sun.castShadow = !night;
    scene.environmentIntensity = night ? 0.06 : 1;   // night: no regolith bounce, only faint earthshine
    sky?.setSun(dirFromAzEl(sunAzEl.az, sunAzEl.el), night ? 0 : SUN_ONSITE);
  }

  const api = {
    sun, get preset() { return preset; }, get sky() { return sky; }, get sunAzEl() { return sunAzEl; }, get night() { return night; },
    // opts: sun {az, el}; ground false when the page brings its own terrain
    apply(name, opts = {}) {
      preset = name; if (opts.sun) sunAzEl = { ...sunAzEl, ...opts.sun }; if (opts.ground !== undefined) ground = opts.ground;
      clearExtras();
      if (name === 'exhibit') {
        scene.background = new THREE.Color('#06090f');
        setEnv(pmrem.fromScene(new RoomEnvironment(), 0.04).texture);
        scene.environmentIntensity = 0.55;
        sun.color.set(0xfff1e0); sun.intensity = 2.4;
        fill.intensity = 0.7; fill.visible = true;
        floor = new THREE.Mesh(new THREE.CircleGeometry(1, 96), new THREE.MeshStandardMaterial({ color: '#141a24', roughness: 0.92, metalness: 0 }));
        floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; floor.name = 'floor'; floor.userData.noPick = true;
      } else {
        scene.background = new THREE.Color(0, 0, 0);
        const d = dirFromAzEl(sunAzEl.az, sunAzEl.el);
        setEnv(pmrem.fromScene(lunarEnvScene(d), 0, 0.1, 100).texture); api.envAz = sunAzEl.az;
        scene.environmentIntensity = 1;
        sun.color.set(0xffffff); sun.intensity = SUN_ONSITE;   // harsh: sunlit hull faces saturate, as in lunar photos; level ground stays dark
        fill.visible = false;
        if (ground) floor = groundMesh(600, 300);
        sky = createSky({ onAssets });
      }
      sun.castShadow = true;
      group.add(...[floor, sky?.group].filter(Boolean));
      applyNight();
      api.fit(bounds);
    },
    setNight(v) { night = !!v; applyNight(); },
    // move the on-site sun without a full apply(): the bounce-light environment is rebuilt only after a 30° turn
    // (a year's replay moves the sun every hour)
    setSun({ az, el = sunAzEl.el }) {
      if (preset !== 'onsite') return;
      const turned = Math.abs(((az - (api.envAz ?? az) + 540) % 360) - 180);
      sunAzEl = { az, el };
      if (api.envAz === undefined || turned > 30) { setEnv(pmrem.fromScene(lunarEnvScene(dirFromAzEl(az, el)), 0, 0.1, 100).texture); api.envAz = az; }
      applyNight(); api.fit(bounds);
    },
    // Aim the sun/key light and fit its shadow camera tightly to the subject (plus its shadow on the ground). On site a
    // page calls this every frame for the focused vehicle; groundY (scene) lets the shadow of a vehicle high above the
    // ground still land inside the shadow camera's depth range.
    fit(box, opts = {}) {
      bounds = box.clone(); if (opts.groundY !== undefined) groundY = opts.groundY;
      const c = box.getCenter(new THREE.Vector3()), size = box.getSize(new THREE.Vector3()), r = Math.max(0.5, size.length() / 2);
      const dir = preset === 'exhibit' ? new THREE.Vector3(-0.55, 0.75, 0.45).normalize() : dirFromAzEl(sunAzEl.az, sunAzEl.el);
      sun.target.position.copy(c);
      sun.position.copy(c).addScaledVector(dir, r + 5);
      fill.position.copy(c).addScaledVector(new THREE.Vector3(0.6, 0.4, -0.7).normalize(), r + 5);
      fill.target = sun.target;
      const cam = sun.shadow.camera, el = Math.asin(dir.y);
      const tall = groundY === null ? size.y : Math.max(size.y, box.max.y - groundY);
      const len = tall / Math.tan(Math.max(el, 0.5 * DEG));   // shadow length along the ground (38 h at 1.5°)
      cam.left = cam.bottom = -r * 1.15; cam.right = cam.top = r * 1.15;
      cam.near = 0.1; cam.far = r * 2 + 5 + len * Math.cos(el) + r;
      cam.updateProjectionMatrix();
      sun.shadow.bias = -0.0004; sun.shadow.normalBias = preset === 'onsite' ? 0.06 : 0.02;
      if (floor && preset === 'exhibit') { floor.scale.setScalar(r * 4); floor.position.set(c.x, box.min.y - 0.001, c.z); }
      return len;
    },
    setShadowSize(n) {
      if (sun.shadow.mapSize.x === n) return;
      sun.shadow.mapSize.set(n, n);
      if (sun.shadow.map) { sun.shadow.map.dispose(); sun.shadow.map = null; }
    },
    // the sky sits "at infinity": it follows the camera, just inside the far plane
    update(camera) { sky?.update(camera, renderer.getPixelRatio()); fitCascades(camera); },   // F4: stars keep their size on a 2x screen
    /* setCascades(halves, {mapSize, yRange, reach}): wider shadow cascades round the camera, one per ground half-size
       (m), finest first; [] removes them. yRange [lo, hi], or (x, z, half) -> [lo, hi]: world heights of the ground
       under a cascade centred at x, z; reach: the longest
       shadow (m) that may fall into a cascade from outside it. Returns false where the shader patch is unavailable. */
    setCascades(halves = [], { mapSize = 2048, yRange = null, reach = 800 } = {}) {
      casc = { yRange, reach };
      if (halves.length === cascades.length && cascades.every((k, i) => k.half === halves[i] && k.light.shadow.mapSize.x === mapSize)) return true;
      for (const k of cascades) { group.remove(k.light, k.light.target); k.light.shadow.map?.dispose(); k.light.dispose(); }
      cascades = [];
      if (!halves.length || !cascadesAvailable()) return !halves.length;
      for (const half of halves) {
        const light = new THREE.DirectionalLight(0xffffff, 0); light.castShadow = true; light.name = `sun-cascade-${half}`;
        light.shadow.mapSize.set(mapSize, mapSize); light.shadow.camera.userData.wide = true;   // see keepOutOfWideShadows
        group.add(light, light.target);   // after the sun, so the sun stays directional light 0 and shadow map 0
        cascades.push({ light, half });
      }
      return true;
    },
    get cascades() { return cascades.map(k => ({ half: k.half, camera: k.light.shadow.camera })); },
    dispose() { api.setCascades([]); clearExtras(); if (env) env.dispose(); pmrem.dispose(); scene.remove(group); sun.shadow.map?.dispose(); },
    rebuild() { api.apply(preset); },   // after a WebGL context restore: PMREM textures are lost
  };
  return api;
}
