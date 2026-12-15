// The sky over on-site views (research §2.2). Black. Earth as a disc of its true apparent size (radius from the track,
// ~0.95°), lit by the sun so its phase is right, placed from Earth's hourly SPICE track seen from BASE (R-1, B-40) when
// the page loads it, else from a simple libration ephemeris; cut off below the terrain's horizon profile, so it sets
// behind ridges as it does for a rover. Stars only at a long exposure: any exposure that suits sunlit regolith hides
// them. They are the real sky: the Yale Bright Star Catalogue, turned by the Moon's orientation at the scene's hour
// (sky-data.js, tools/sky/stars.py). Everything sits "at infinity": the sky follows the camera, just inside the far plane.
// Directions: y up, grid north = -z, east = +x, azimuth clockwise from north (as lighting.js).
import * as THREE from 'three';
import { dirFromAzEl, EARTH_DIAMETER_DEG } from './lighting.js';
import { mulberry32 } from './effects/rng.js';
import { parseStars, parseRotation, rotationAt } from './sky-data.js';

const D = Math.PI / 180;
// horizon test shared by Earth and the stars: direction from the camera -> grid azimuth and elevation (degrees)
const HORIZON_GLSL = /* glsl */`
uniform sampler2D uHz; uniform float uUseHz;
float belowHorizon(vec3 dir) {
  if (uUseHz < 0.5) return 0.0;
  float az = atan(dir.x, -dir.z) / 6.2831853; az = fract(az);
  float el = degrees(asin(clamp(dir.y, -1.0, 1.0)));
  return step(el, texture2D(uHz, vec2(az, 0.5)).r);
}`;

const earthVert = /* glsl */`
varying vec3 vObj; varying vec3 vW;
void main() { vObj = position; vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`;
const earthFrag = /* glsl */`
${HORIZON_GLSL}
uniform vec3 uSun; uniform float uSunE; varying vec3 vObj; varying vec3 vW;
uniform sampler2D uDay; uniform float uUseDay, uSpin;
float h3(vec3 p) { vec3 p3 = fract(p * 0.1031); p3 += dot(p3, p3.zyx + 31.32); return fract((p3.x + p3.y) * p3.z); }   // Phase 8 (F3): sin-free (Hoskins hash13)
float n3(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
             mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
void main() {
  if (belowHorizon(normalize(vW - cameraPosition)) > 0.5) discard;
  vec3 n = normalize(vObj);
  // Phase 8: the real Earth. The surface is NASA's Blue Marble (a 1024 x 512 day map; the value-noise continents
  // remain as the fallback while it loads or if it is missing). Seen from the lunar south pole Earth hangs "upside
  // down": the map's north points to the local down. uSpin turns it once a day. Clouds are still drawn from noise,
  // drifting with the globe: a real cloud map would be one day's weather shown for ever.
  float cs = cos(uSpin), sn = sin(uSpin);
  vec3 e = vec3(cs * n.x + sn * n.z, -n.y, -sn * n.x + cs * n.z);              // Earth-fixed direction, north down
  float land = smoothstep(0.55, 0.62, n3(e * 2.3) * 0.7 + n3(e * 5.1) * 0.3);
  vec3 surf = mix(vec3(0.04, 0.09, 0.22), vec3(0.20, 0.18, 0.12), land);
  float ocean = 1.0 - land;
  if (uUseDay > 0.5) {
    // longitude jumps by one whole turn at the date line, which would send the GPU to its smallest mip there (a dark
    // line). u2 is the same longitude with the jump moved half way round: of the two, the smaller screen derivative
    // is the true one, and it is handed to the sampler directly.
    float u1 = atan(e.z, e.x) / 6.2831853 + 0.5, u2 = fract(u1 + 0.5) - 0.5, lat = asin(clamp(e.y, -1.0, 1.0)) / 3.14159265 + 0.5;
    vec2 gx = vec2(abs(dFdx(u1)) < abs(dFdx(u2)) ? dFdx(u1) : dFdx(u2), dFdx(lat));
    vec2 gy = vec2(abs(dFdy(u1)) < abs(dFdy(u2)) ? dFdy(u1) : dFdy(u2), dFdy(lat));
    vec3 day = textureGrad(uDay, vec2(u1, lat), gx, gy).rgb;
    surf = day * day * 1.15 + vec3(0.012, 0.028, 0.06);                         // about sRGB to linear, plus the air's blue haze over everything
    ocean = (1.0 - smoothstep(0.02, 0.10, max(day.r, day.g))) * step(day.r, day.b);   // dark and blue: open water
  }
  // clouds: five octaves, stretched along the latitude circles (weather bands), in broken fields rather than blobs
  vec3 cp = vec3(e.x, e.y * 1.9, e.z) * 3.1 + 3.0; float cl = 0.0, amp = 0.5;
  for (int o = 0; o < 5; o++) { cl += amp * n3(cp); cp = cp * 2.07 + 11.3; amp *= 0.55; }
  float cloud = smoothstep(0.50, 0.72, cl) * (0.75 + 0.25 * n3(e * 23.0));
  vec3 alb = mix(surf, vec3(0.70), cloud * 0.8);                                // mean ~0.3 (Bond albedo)
  float muS = dot(n, uSun), mu = max(muS, 0.0);
  vec3 v = normalize(cameraPosition - vW);
  float lit = smoothstep(-0.06, 0.12, muS);                                     // a soft terminator (twilight band)
  float rim = pow(1.0 - max(dot(n, v), 0.0), 2.5);
  vec3 air = vec3(0.30, 0.55, 1.0) * rim * 0.55 * smoothstep(-0.25, 0.3, muS);  // the thin blue limb of the atmosphere
  float glint = pow(max(dot(reflect(-uSun, n), v), 0.0), 260.0) * ocean * (1.0 - cloud) * 0.3;   // a small sun glint on open water
  vec3 col = alb * mu / 3.14159 * lit + air * (0.25 + 0.75 * mu) + vec3(1.0, 0.96, 0.9) * glint;
  gl_FragColor = vec4(col * uSunE, 1.0);
}`;

const starVert = /* glsl */`
${HORIZON_GLSL}
attribute float aMag; attribute vec3 aCol; varying vec3 vC; uniform float uPixelRatio;
void main() {
  vec4 w = modelMatrix * vec4(position, 1.0);
  gl_Position = projectionMatrix * viewMatrix * w;
  float b = min(pow(10.0, -0.4 * (aMag - 1.0)), 2.5);   // the catalogue reaches V -1.46 (Sirius): capped, or it would be a disc
  gl_PointSize = (1.5 + 2.0 * b) * uPixelRatio;   // Phase 8 (F4): in CSS pixels; was device pixels (half size on a 2x screen)
  vC = aCol * (0.15 + 2.5 * b);
  if (belowHorizon(normalize(w.xyz - cameraPosition)) > 0.5) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
}`;
const starFrag = /* glsl */`
varying vec3 vC; void main() { vec2 q = gl_PointCoord * 2.0 - 1.0; float d = dot(q, q); if (d > 1.0) discard; gl_FragColor = vec4(vC * (1.0 - d), 1.0); }`;

// Earth from BASE, simple model for when no track is loaded: libration in latitude (amplitude 6.7°, draconic month)
// moves its elevation, libration in longitude (7.9°, anomalistic month) its bearing; phases arbitrary (Modelled,
// placeholder). The track gives elevation -7.5..6.2° and bearing -8.1..8.0° at BASE.
export function earthSimple(hours) {
  const d = hours / 24;
  return { az: (360 + 7.9 * Math.sin(2 * Math.PI * d / 27.5546)) % 360, el: -0.6 + 6.7 * Math.sin(2 * Math.PI * d / 27.2122), radiusDeg: EARTH_DIAMETER_DEG / 2, source: 'simple libration model (placeholder)' };
}

// Earth track (lunarsim-earth-track v1, hourly from 2028-01-01 UTC, centidegrees): fetch and gunzip in the page
export async function loadEarthTrack(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url}: HTTP ${r.status}`);
  let buf = new Uint8Array(await r.arrayBuffer());
  if (buf[0] === 0x1f && buf[1] === 0x8b) buf = new Uint8Array(await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
  const j = JSON.parse(new TextDecoder().decode(buf));
  if (j.format !== 'lunarsim-earth-track') throw new Error('not a lunarsim-earth-track file');
  const n = j.time.n, step = j.time.step_h;
  const lerp = (arr, h) => { const x = Math.max(0, Math.min(n - 1.001, h / step)), i = Math.floor(x), f = x - i; return (arr[i] + (arr[i + 1] - arr[i]) * f) / 100; };
  return {
    meta: { site: j.site, start: j.time.start_utc, hours: n * step, note: j.note },
    // hours since the track's start -> {az (grid bearing, deg), el (deg), radiusDeg}
    at: h => ({ az: (lerp(j.grid_bearing_cdeg, h) + 360) % 360, el: lerp(j.elevation_cdeg, h), radiusDeg: lerp(j.radius_cdeg, h), source: `SPICE track from ${j.site} (R-1)` }),
  };
}

// earthMap: the day map's address (default: the site's Blue Marble copy; null = the noise Earth only). onAssets() is
// called when the map has arrived, so a render-on-demand stage can draw again.
// starCatalog: the folder of stars-bsc5.bin and moon-rotation.bin (null = the seeded stars only).
export function createSky({ stars = 3000, seed = 20281, earthMap = `${import.meta.env?.BASE_URL ?? '/'}sky/earth_day_1k.jpg`,
  starCatalog = `${import.meta.env?.BASE_URL ?? '/'}sky/`, onAssets = () => {} } = {}) {
  const group = new THREE.Group(); group.name = 'sky'; group.userData.noPick = true;
  const hzData = new Float32Array(360).fill(-90), hzTex = new THREE.DataTexture(hzData, 360, 1, THREE.RedFormat, THREE.FloatType);
  hzTex.wrapS = THREE.RepeatWrapping; hzTex.magFilter = hzTex.minFilter = THREE.LinearFilter; hzTex.needsUpdate = true;
  const shared = { uHz: { value: hzTex }, uUseHz: { value: 0 } };
  const sunDir = new THREE.Vector3(0, 0.03, -1).normalize();

  const earthU = { ...shared, uSun: { value: sunDir }, uSunE: { value: 10 }, uDay: { value: null }, uUseDay: { value: 0 }, uSpin: { value: 0 } };
  const earthMat = new THREE.ShaderMaterial({ vertexShader: earthVert, fragmentShader: earthFrag, uniforms: earthU });
  let dayTex = null, gone = false;
  if (earthMap && typeof document !== 'undefined') {
    new THREE.TextureLoader().load(earthMap, t => {
      if (gone) { t.dispose(); return; }
      t.wrapS = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 4;   // read as stored (sRGB); the shader squares it
      dayTex = t; earthU.uDay.value = t; earthU.uUseDay.value = 1; onAssets('earth');
    }, undefined, () => {});   // missing map: the noise Earth stays
  }
  const earth = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 24), earthMat); earth.name = 'earth'; earth.userData = { noPick: true, noAO: true };
  earth.renderOrder = -2;
  group.add(earth);

  // stars, until the catalogue arrives (or if it cannot): seeded directions, magnitudes 0.5-6.5 (counts rise ~3x per
  // magnitude), a spread of colour temperatures. Representative, not the real sky.
  const rnd = mulberry32(seed), pos = new Float32Array(3 * stars), mag = new Float32Array(stars), col = new Float32Array(3 * stars);
  for (let i = 0; i < stars; i++) {
    const z = 2 * rnd() - 1, a = 2 * Math.PI * rnd(), r = Math.sqrt(1 - z * z);
    pos.set([r * Math.cos(a), z, r * Math.sin(a)], 3 * i);
    mag[i] = 6.5 - 6 * Math.pow(rnd(), 2.2);
    const t = rnd(); col.set(t < 0.15 ? [0.75, 0.85, 1] : t < 0.75 ? [1, 0.97, 0.92] : [1, 0.82, 0.62], 3 * i);
  }
  const sg = new THREE.BufferGeometry();
  sg.setAttribute('position', new THREE.BufferAttribute(pos, 3)); sg.setAttribute('aMag', new THREE.BufferAttribute(mag, 1)); sg.setAttribute('aCol', new THREE.BufferAttribute(col, 3));
  // the real sky (render leftovers, section 3): the Yale Bright Star Catalogue as J2000 directions, turned into the
  // scene by the Moon's orientation at the scene's hour (SPICE, tools/sky/stars.py). Loaded only when stars are wanted.
  let catalog = null, rotation = null, skyHours = 0, catalogAsked = false;
  const rotQ = new THREE.Quaternion();
  function applyRotation() { if (!rotation) return; const [x, y, z, w] = rotationAt(rotation, skyHours); rotQ.set(x, y, z, w); }
  function loadCatalog() {
    if (catalogAsked || !starCatalog || typeof fetch !== 'function') return;
    catalogAsked = true;
    const get = f => fetch(starCatalog + f).then(r => { if (!r.ok) throw new Error(`${f}: HTTP ${r.status}`); return r.arrayBuffer(); });
    Promise.all([get('stars-bsc5.bin'), get('moon-rotation.bin')]).then(([s, q]) => {
      if (gone) return;
      catalog = parseStars(s); rotation = parseRotation(q);
      sg.setAttribute('position', new THREE.BufferAttribute(catalog.dir, 3)); sg.setAttribute('aMag', new THREE.BufferAttribute(catalog.mag, 1));
      sg.setAttribute('aCol', new THREE.BufferAttribute(catalog.rgb, 3)); sg.setDrawRange(0, catalog.n);
      applyRotation(); onAssets('stars');
    }).catch(() => {});   // the seeded stars stay
  }
  const starU = { ...shared, uPixelRatio: { value: 1 } };
  const starPts = new THREE.Points(sg, new THREE.ShaderMaterial({ vertexShader: starVert, fragmentShader: starFrag, uniforms: starU, depthWrite: false, transparent: true, blending: THREE.AdditiveBlending }));
  starPts.visible = false; starPts.frustumCulled = false; starPts.userData = { noPick: true, noAO: true }; starPts.renderOrder = -3;
  group.add(starPts);

  let earthAzEl = earthSimple(0);
  const api = {
    group, earth, stars: starPts,
    get earthPos() { return earthAzEl; },
    setEarth(p) { earthAzEl = { ...earthAzEl, ...p }; },
    setSun(dir, intensity = 10) { sunDir.copy(dir).normalize(); earthMat.uniforms.uSunE.value = intensity; },
    // horizon elevation (degrees) per degree of azimuth, from horizonProfile(); null switches the cut-off off
    setHorizon(profile) {
      if (!profile) { shared.uUseHz.value = 0; return; }
      for (let k = 0; k < 360; k++) hzData[k] = profile[Math.floor(k * profile.length / 360)];
      hzTex.needsUpdate = true; shared.uUseHz.value = 1;
    },
    // is Earth's upper limb above the horizon profile at its bearing?
    earthVisible() {
      if (!shared.uUseHz.value) return earthAzEl.el + earthAzEl.radiusDeg > 0;
      return earthAzEl.el + earthAzEl.radiusDeg > hzData[Math.round(earthAzEl.az) % 360];
    },
    setStars(v) { starPts.visible = v; if (v) loadCatalog(); },
    // hours on the scene's clock: Earth turns once in 24.84 h as seen from the Moon (the Moon's own motion included)
    setEarthHours(h) { earthU.uSpin.value = (2 * Math.PI * h / 24.84) % (2 * Math.PI); },
    // hours of the Earth track (since 2028-01-01 00:00 UTC): the real stars turn with the Moon, and Earth spins
    setSkyHours(h) { skyHours = h; applyRotation(); api.setEarthHours(h); },
    get starCatalogLoaded() { return !!catalog; },
    starRotation: () => rotQ.clone(),
    get earthMapLoaded() { return earthU.uUseDay.value > 0.5; },
    update(camera, pixelRatio = 1) {
      starU.uPixelRatio.value = pixelRatio;
      const R = camera.far * 0.9;
      group.position.copy(camera.position);
      starPts.scale.setScalar(R * 1.02);
      if (catalog) starPts.quaternion.copy(rotQ);   // J2000 -> scene at this hour
      earth.position.copy(dirFromAzEl(earthAzEl.az, earthAzEl.el)).multiplyScalar(R);
      earth.scale.setScalar(R * Math.tan(earthAzEl.radiusDeg * D));
    },
    dispose() { gone = true; dayTex?.dispose(); earth.geometry.dispose(); earthMat.dispose(); sg.dispose(); starPts.material.dispose(); hzTex.dispose(); },
  };
  return api;
}
