# R4: 3D visualisation, LunarHaul public site (site/)

Date: 2026-12-13. Scope: an audit of the current three.js code in `C:\Lunar Project\site`, which I only read and did not change, plus research on free NASA assets, lunar rendering techniques, mission-control UI patterns, running three.js without a build step, and performance budgets.

---

## 0. Summary

The 3D code is already well above the usual standard for a hobby site. It has one shared "stage" (`src/stage/`) with GPU tiers, on-demand rendering, adaptive resolution, GPU timer queries, context-loss recovery, parallel shader compilation, a reversed depth buffer, half-float post buffers, real LOLA terrain (a 5 m patch inside a 20 m tile), a Lommel-Seeliger regolith shader, horizon-map terrain shadows, ballistic GPU dust with Henyey-Greenstein scattering, and keyboard, reduced-motion and offscreen pausing.

So "professional-grade" here does not mean a rewrite. It means closing a short list of fidelity gaps that a trained eye spots at once:

- Earth is drawn from procedural noise and the stars are random.
- Rocks are a single shape.
- The ambient light is flat and directionless.
- The far terrain uses a fixed stride with no LOD.
- Vehicles get only one tight shadow frustum.
- The post chain is the older "addons" one.

There are also a handful of small bugs.

---

## 1. What is there now (inventory)

| Item | Finding | File |
|---|---|---|
| Build | Vite 8.3.4, multi-page. HTML is filled from `<!--@...-->` build macros. `npm run build` also rebuilds the Python simulator and copies it to `/simulator/v2/` | `site/package.json`, `site/vite.config.js`, `site/scripts/copy-simulator.mjs` |
| three.js | **0.186.1 (r186)** from npm. The latest upstream is r187 (30 Oct 2026) | `site/package.json` |
| Other 3D dependencies | `camera-controls` 3.1.2 (used in `stage/director.js`), `n8ao` 2.0.1 (optional AO), `detect-gpu` 5.0.70 (self-hosted benchmarks), `postprocessing` 6.39.5 (**declared but never imported**) | `package.json`, `src/stage/*` |
| Shared stage | `createStage()`: WebGL2 context, `reversedDepthBuffer` when `EXT_clip_control` is present, PCF shadows, Neutral/ACES/AgX tone mapping, render on demand, `ResolutionMonitor`, `GpuTimer`, `compileAsync`, context loss and restore | `src/stage/stage.js`, `perf.js`, `tier.js` |
| Tiers | Tier 1: 1.8 MP, FXAA, 1024 shadow, no AO or bloom. Tier 2: 3.3 MP, half-resolution GTAO and bloom, FXAA, outline. Tier 3: 5.2 MP, full-resolution AO and bloom, SMAA | `src/stage/tier.js` |
| Post-processing | `three/addons` EffectComposer: RenderPass or N8AO → GTAOPass → UnrealBloomPass → OutlinePass → OutputPass → FXAA/SMAA, on HalfFloat targets with stencil | `src/stage/post.js` |
| Lighting | Two presets. "exhibit" uses RoomEnvironment PMREM plus key and fill lights. "onsite" uses a black sky, a sun of intensity 10 at el 1.5°, and a PMREM built from a 2-tone gradient sphere (the "regolith bounce") | `src/stage/lighting.js` |
| Sky | Earth as a sphere with a procedural noise albedo (continents and clouds from value noise), clipped by a horizon profile. 3000 seeded random stars as GL points, shown only at "long exposure". Earth's position comes from an hourly SPICE track | `src/stage/sky.js` |
| Terrain loading | `lunarsim-terrain v1`: `meta.json` plus a uint16 greyscale PNG heightmap, decoded by a custom PNG decoder with `DecompressionStream('deflate')`. v2 adds RGB8 normal maps and RGBA16 horizon maps (sectors loaded two at a time, `horizon.js`). Assets live under `/terrain/hero/` | `src/terrain.js`, `src/horizon.js` |
| Terrain mesh | Two static grids: the 5 m patch (2×2 km, 1 or 2 px per vertex, with a 30 m skirt) and the 20 m tile (16 km, stride 1–8). Inside the patch the far tile is **pushed 40 m down** instead of being cut out | `src/stage/terrain.js` (`grid()`, lines 227–239) |
| Terrain shader | Lommel-Seeliger `2·A/π·μ0/(μ0+μ)`, phase `exp(-1.1α)`, horizon-map sun visibility with a soft edge for the solar disc, sampled shadow map for vehicles, spot-light headlights, procedural crater fields and gradient-noise detail normals, landing scour | `src/stage/terrain.js` (lines 24–167) |
| Rocks | `scatterRocks()`: one `IcosahedronGeometry(1,1)` jittered once and instanced up to 8000 times. Power-law sizes. `MeshStandardMaterial`, patched with the horizon shadow | `src/stage/terrain.js` (lines 278–299) |
| Vehicles | Fully procedural "kit" generators (CLPS, MK1, LARGE landers; LTV, HAUL, MICRO rovers; LRV; habitat, pad, solar tower, mast, pallet; astronaut). Catalogue-driven PBR materials, an MLI crinkle normal map generated in code, a "dust on lowest 40 cm" shader patch, and `THREE.LOD` with full, simple and icon levels | `src/models/*.js`, `src/models/kit/*.js` |
| Particles | Ballistic GPU points (no CPU work per frame, scrubbable), HG g=0.7 forward scattering, additive blending. Landing dust sheet plus 3 terrain-following obscuration discs. Wheel dust and engine glow | `src/stage/effects/*.js` |
| Moon Base page | `/moon-base/`: an SVG plan first, then lazy 3D built on the `/world/` v2 scene. A phase slider (1–3) shows and hides actors. Slow auto-rotate unless reduced motion is set | `moon-base/index.html`, `src/moonbase/main.js`, `src/moonbase/scene3d.js` |
| Simulators | Lander lab (`src/lander/lab3d-scene.js`), rover lab (`src/rover/lab3d-scene.js`, terrain in a Worker), mission simulator v3 (2D canvas plus Observable Plot) | `simulators/*/index.html` |
| Separate renderers | `src/finder/globe.js` and `src/finder/cap3d.js` (own `WebGLRenderer`, `antialias: true`). The legacy `src/world/scene.js` (OrbitControls plus CSS2DRenderer, still loaded by `world/main.js`) | – |

---

## 2. Concrete weaknesses in the current 3D code

### 2.1 Bugs and correctness

1. **The terrain is drawn double-sided.** `stage/terrain.js:223` sets `new THREE.ShaderMaterial({... side: THREE.DoubleSide})`. Nothing is culled, so roughly 1.3 M triangles across the patch and the far tile are rasterised twice in both the main pass and the shadow pass. The terrain's back faces also self-shadow wrongly with PCF. The fix is `FrontSide` after checking the skirt winding (the skirt quads are `a,c,b / b,c,d`, which are front-facing outward).
2. **The far tile is sunk by 40 m under the patch instead of having a hole cut** (`stage/terrain.js:235`). At grazing camera angles, and through gaps where the 30 m skirt is shorter than the local relief, the sunken tile shows as a dark ledge. It also costs a second layer of overdraw for the whole 2×2 km. The fix is to drop the far-grid triangles whose four corners all lie inside `patch.bounds` when building the index.
3. **Hashes use `fract(sin(x)*43758.5)`.** These appear in the craters (`hh1/hh2`), the scour (`h1`), the Earth (`sky.js h3`), the dust layer (`dust.js h1`) and the noise ground (`lighting.js rnd`). Their arguments reach about 10⁵ (world metres × 311). On mobile and Apple GPUs that compute `sin` at reduced precision, this gives visible banding or repeating tiles. F-57 already moved the fine-detail normal to Hoskins' sin-free `hash12`, and the crater and scour hashes should follow (snippet in §4.1).
4. **Stars ignore the pixel ratio.** In `sky.js` (starVert), `gl_PointSize = 1.5 + 2.0*b` is in device pixels. At DPR 2, stars come out half the size they are at DPR 1, so the "long exposure" view looks sparse on retina laptops. The fix is to pass `uPixelRatio` in and multiply by it.
5. **The Explore canvas cannot be reached by Tab.** `explore/index.html:30` has `<canvas id="w2-canvas" tabindex="-1" aria-label="... Arrow keys turn the view ...">`, and `world/v2.js:127` calls `bindKeys()` but never sets `tabIndex = 0`. Other pages do set it (for example `moonbase/scene3d.js:45`). The label promises a keyboard control that a keyboard user cannot reach without a mouse click. The view-pad buttons help, but the label is wrong as written.
6. **There is an unused dependency.** `postprocessing@6.39.5` is in `dependencies` but nothing imports it (post.js uses `three/addons`). Either adopt it (§4.6) or remove it.
7. **The PNG16 heightmap decode runs on the main thread** for the stage terrain (`stage/terrain.js:198-203` → `terrain.js decodePng` row-filter loop). The rover lab already uses a Worker (`rover/terrain-worker.js`), but the Moon Base, Explore, home hero and lander paths do not. This means 100–300 ms of main-thread blocking during 3D start-up on a laptop, which hurts INP and makes the "Loading" text stutter.
8. **The finder's renderers have no dispose path.** `finder/globe.js` and `finder/cap3d.js` create their own `WebGLRenderer({antialias:true})` with no `dispose()` or `forceContextLoss()`. With the stage page also open, that adds up to three live contexts. Browsers cap these at about 16, and older iGPUs lose them sooner.

### 2.2 Visual fidelity

9. **The photometry is close, but it is not lunar.** Pure Lommel-Seeliger (`terrain.js:154`) makes limbs and steep slopes facing the camera too bright, and `exp(-1.1α)` with α in radians is a monotone phase law with **no opposition surge**. Looking straight down-sun, real regolith brightens sharply near α≈0°; this "heiligenschein" around the camera shadow is the best-known look of Apollo photos. The vehicles use GGX/Lambert, so the regolith and the vehicles do not share a BRDF (rocks are `MeshStandardMaterial` sitting on a Lommel-Seeliger ground).
10. **The ambient light is a constant colour.** It is `uAmbient = (0.06,0.06,0.063)` everywhere on the terrain (`terrain.js:219`). It is not occluded by terrain and is not stronger facing the sunlit slopes. Crater floors in shadow are therefore uniformly grey, while the vehicles get a directional PMREM. The horizon map already holds what is needed for a sky-view and bounce factor (§4.2).
11. **The bounce environment is a 2-tone gradient sphere** (`lighting.js lunarEnvScene`), not the actual terrain. Metallic and MLI parts reflect a featureless grey band, which is why the vehicles look "studio" rather than "on site".
12. **Shadows: one directional shadow map is fitted tightly to the *focused* subject** (`lighting.fit`). Every other rover, lander, pallet and rock outside that box casts no real-time shadow, and only the horizon-map terrain shadow applies. With a sun at 1.5°, a 2 m boulder casts a 76 m shadow, so a field of shadowless rocks reads as fake. `PCFShadowMap` with a fixed bias also gives peter-panning at grazing angles.
13. **Rocks all share one mesh** (an icosahedron, detail 1, 80 triangles, jittered once), with uniform albedo and a single `InstancedMesh` whose bounding sphere covers 250–320 m. So all 8000 instances are drawn and shadow-cast even when 90% are off-screen, and the scene shows obvious clones up close.
14. **Earth is not Earth.** It uses procedural value-noise continents and clouds (`sky.js` earthFrag). It has no atmosphere limb, no specular glint and no city lights. Earth sits low on the horizon at the south pole and is the money shot, so it is the most noticeable placeholder on the site.
15. **The stars are seeded random directions** rather than a catalogue, so constellations are wrong. Physically correct "hidden at regolith exposure" behaviour is already handled.
16. **There is no terrain LOD.** The far tile is one static grid (stride 1–8). Tier 2+ in the rover lab uses stride 1, which is 800² ≈ 1.3 M triangles for terrain you mostly see beyond 2 km. There is no morphing, so changing tier pops.
17. **Post:**
    - **Bloom:** UnrealBloomPass is the older 5-mip Gaussian chain. It is heavier and smears more than the pmndrs mipmap bloom.
    - **Pass count:** OutlinePass renders the scene again (twice) whenever a selection exists.
    - **Anti-aliasing:** Tier 2 uses FXAA, which crawls on the high-contrast terrain silhouettes the 1.5° sun creates.
    - **Tone mapping:** On-site pages are hard-coded to `Neutral` with exposure 2 (`world/v2-scene.js`, `lander/lab3d-scene.js`, `rover/lab3d-scene.js`). Neutral clips sunlit white MLI and paint to flat white; AgX rolls them off better.
18. **The dust has no soft-particle depth fade.** The additive points and obscuration discs (`effects/dust.js`) cut hard lines where the discs meet the terrain. A depth-texture fade would fix this, but the RenderPass does not currently expose depth for it.

### 2.3 Performance

19. The always-DoubleSide terrain (#1), the 40 m sunken far tile (#2), the culling-free 8000-rock instancing (#13) and the no-LOD far tile (#16) are the main GPU costs. Each one is cheap to fix.
20. Material cloning per part (`models/materials.js get()` clones for every mesh so that clipping planes can be set per material) means one draw call per part, with no merging or BatchedMesh. A diorama with 16 vehicles can reach several hundred draw calls. The ballpark community budget for 60 fps on an iGPU is about 100–150.
21. Terrain normal and horizon textures are PNG (RGB8 and RGBA16). On the GPU they are uncompressed, so a 4k normal map is 64 MB with mips. KTX2 (BC5/EAC-RG for normals) would cut that about 4×.

### 2.4 Accessibility

This area is already good: aria-labels, text equivalents ("This moment in words"), a view-pad, the Tol colour-blind palette, reduced-motion checks, and the page wheel left free. The gaps are:

- #5 (the Explore canvas cannot be focused).
- Focus outline on the canvas: I could not confirm a visible `:focus-visible` ring on `.mb-canvas`, `#w2-canvas`, etc. This should be checked.
- Labels over the 3D view should keep 4.5:1 contrast against both a sunlit slope and the black sky (a backing plate or text-shadow).
- There is no `prefers-contrast: more` variant for overlay lines (the route and keep-out lines drawn at opacity 0.09–0.85).

---

## 3. Free and public assets (licensing checked)

| Asset | What it is | Licence and credit | Use on LunarHaul |
|---|---|---|---|
| **NASA SVS CGI Moon Kit** (SVS #4720) – https://svs.gsfc.nasa.gov/4720 | LROC colour map, 2025 version: 2k JPG, 4k/8k/16k 16-bit sRGB TIFF, float16 EXR. LOLA displacement: `ldem_4/16/64` float TIFF in km relative to 1737.4 km, or uint16 in half-metres with a +20,000 offset relative to 1727.4 km | No explicit licence. The page asks for credit to "NASA's Scientific Visualization Studio" and links NASA's reproduction guidelines. The page says the maps are "optimized for aesthetics, not science" | A whole-Moon globe for the site finder (`finder/globe.js`) and approach shots. **Not useful at the pole at metre scale**: equirectangular, pole-pinched, and at 64 px/deg it is about 470 m/px |
| **NASA SVS Moon 3D models** (SVS #14959, Jan 2026) – https://svs.gsfc.nasa.gov/14959/ | `.glb` and `.usdz` Moon globes: Flat (13–51 MB), 15k Grid, 8k Topo (78–299 MB) | Credit "NASA's Goddard Space Flight Center"; NASA guidelines. The pages note the poles are pinched | A drop-in globe for the finder (use `moon_small.glb`, 13 MB). Too heavy for the hero |
| **LOLA 20 m/px south pole** (PGDA product 90) – https://pgda.gsfc.nasa.gov/products/90 | `LDEM_80S_20MPP_ADJ.TIF` (2.6 GB COG), plus error, hillshade, slope and PSR (`LPSR_80S_20MPP_ADJ.TIF`). South polar stereographic, MOON_ME/DE421 | Cite Barker et al. 2023, PSJ 4:183, doi:10.3847/PSJ/acf3e1; data DOI 10.60903/gsfcpgda-lola-spole | Already the source of the 16 km tile. **The PSR layer** could draw permanently shadowed regions as an overlay |
| **LOLA 5 m/px 87–90°S mosaic** (PGDA product 81) – https://pgda.gsfc.nasa.gov/products/81, files at https://pgda.gsfc.nasa.gov/data/LOLA_5mpp/87S/ | `ldem_87s_5mpp.tif` (3.3 GB), hillshade, slope, ldec. 97 fields of 20×20 km, RMS 30–55 cm | Cite Barker et al. 2021, PSS 203:105119, doi:10.1016/j.pss.2020.105119 | Already the source of the 5 m patch. Extending the patch set (one per site, which v2 already supports) is the cheapest fidelity win. See also landing-site DEMs at https://pgda.gsfc.nasa.gov/products/78 |
| **NASA 3D Resources** – https://science.nasa.gov/3d-resources/ (old nasa3d.arc.nasa.gov now redirects here; GitHub mirror https://github.com/nasa/NASA-3D-Resources) | About 380 models, glb/stl/blend. Lunar items found: Apollo landing sites (printable), an LRO model (STL/Blend at https://nasa3d.arc.nasa.gov/detail/jpl-vtad-lro), Apollo LM/astronaut items | "free to download and use", "free and without copyright". **The NASA insignia, "worm" logotype and seal are not public domain** and may not be used without permission, and nothing may imply NASA endorsement (https://www.nasa.gov/nasa-brand-center/images-and-media/) | **No official VIPER, Artemis HLS or CLPS glTF was found.** VIPER models on TurboSquid and CGTrader are paid and "editorial use only", so **do not use them**. Keep the procedural kit (it is accurate to the catalogue and labelled "representative"). An LRO model from STL could fly over in the Moon Base intro. Strip any NASA logos from textures |
| **Blue Marble Next Generation** – https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/ | Monthly 500 m Earth composites | Free; credit "NASA Earth Observatory" | Replace the procedural Earth with a 2k×1k JPG (about 300 KB). At 1.9° Earth spans about 40 px on a 1080p 35° FOV, so 1k or 2k is ample |
| **NASA SVS Deep Star Maps 2020** (SVS #4851) – https://svs.gsfc.nasa.gov/4851 | Hipparcos-2, Tycho-2 and Gaia DR2 star map; half-float EXR 4K (34 MB) up to 64K | SVS credit; NASA guidelines | A 4K EXR converted to an RGBE/HDR or KTX2 cube for the long-exposure sky. Alternatively, use a point catalogue (next row) |
| **HYG / ATHYG star database** – https://github.com/astronexus/ATHYG-Database | Star positions, magnitudes, colour index | **CC BY-SA 4.0** (share-alike: the derived JSON must be CC BY-SA, so credit it in `/about/`) | Take about 5000 stars with V<6.5, from which B-V gives colour and the existing aMag/aCol attributes are filled. Correct constellations. The Yale BSC 5 is an alternative upstream source, but its copyright status is unclear |

The licence summary for the site footer would read: "Terrain: NASA LRO LOLA (Barker et al. 2021, 2023). Earth: NASA Earth Observatory Blue Marble. Stars: HYG (CC BY-SA 4.0). No NASA endorsement implied." Do not use the NASA meatball or worm in the UI.

---

## 4. Techniques, with code-level recommendations

### 4.1 Sin-free hash (fixes #3)

```glsl
// Dave Hoskins "hash without sine" (MIT), stable at large inputs and in mediump
float hash12(vec2 p){ vec3 p3 = fract(vec3(p.xyx) * .1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
vec2  hash22(vec2 p){ vec3 p3 = fract(vec3(p.xyx) * vec3(.1031,.1030,.0973)); p3 += dot(p3, p3.yzx+33.33); return fract((p3.xx+p3.yz)*p3.zy); }
```

Replace `hh1`, `hh2`, `h1` (terrain), `h3` (sky) and `h1` (dust) with these. The existing `hk()` is already this function.

### 4.2 Regolith BRDF: Lunar-Lambert plus a Hapke shadow-hiding opposition surge (fixes #9 and #10)

McEwen's lunar-Lambert form, as written in the USGS ISIS docs: `R = B(α)·[(1−L)·μ0 + 2L·μ0/(μ0+μ)]`. L runs from 0 (Lambert) to 1 (Lommel-Seeliger), and McEwen's weight falls with phase, roughly `L ≈ exp(−α/60°)`. For the surge, add Hapke's shadow-hiding opposition term `B_SH(α) = 1 + B0/(1 + tan(α/2)/h)`, with lunar-ish B0≈1.0 and h≈0.05. Coherent backscatter can be ignored for a real-time shader. Sources: McEwen 1991, Icarus 92:298 (https://pubs.usgs.gov/publication/70016679); ISIS LunarLambertMcEwen (https://isis.astrogeology.usgs.gov/6.0.0/Object/Programmer/class_isis_1_1_lunar_lambert_mc_ewen.html); Hapke overview (https://arunoruto.github.io/reflectance-models/hapke/overview.html).

```glsl
// replaces terrain.js line 153-154; alpha = phase angle (sun-surface-camera)
float cosA  = clamp(dot(sunL.direction, v), -1.0, 1.0);
float alpha = acos(cosA);                                     // radians
float L     = exp(-degrees(alpha) / 60.0);                    // McEwen weight
float lunar = (1.0 - L) * mu0 + 2.0 * L * mu0 / (mu0 + mu + 1e-4);
float Bsh   = 1.0 + uB0 / (1.0 + tan(0.5 * alpha) / uHsh);    // opposition surge (uB0~1.0, uHsh~0.05)
float phase = Bsh * exp(-0.6 * alpha);                        // keep a gentle monotone fall-off; tune against Apollo frames
col += alb * RECIPROCAL_PI * sunL.color * lunar * phase * vis * sh;
```

Put this in a `#include`-able chunk (`regolithBRDF`) and inject it into rocks and dusted vehicle parts through `onBeforeCompile` (`RE_Direct`), so the ground, rocks and dusted lower panels share one BRDF.

**Terrain-aware ambient from the existing horizon map.** The B-34 horizon map stores horizon elevation by azimuth sector. A cheap sky-view factor is `SVF ≈ 1 − mean(sin²(h_k))` over the sectors. Bake it per 20 m post into one R8 texture at build time (in `scripts/prepare-data.mjs`), then:

```glsl
float svf = texture2D(uSVF, uv).r;               // 1 open plain, ~0.6 crater floor
vec3 bounce = uAmbient * mix(0.35, 1.0, svf)     // occluded by surrounding walls
            * (1.0 + 2.0 * max(0.0, dot(nW, uSunHorizDir)));  // brighter on faces turned toward the sunlit far wall
vec3 col = alb * bounce;
```

This makes crater floors and PSR interiors read as deep instead of a flat grey.

### 4.3 A bounce environment built from the real terrain (fixes #11)

When the sun turns more than 30° (the existing check), render the actual terrain group once into a `CubeCamera` placed 2 m above the site, at 128 px, and pass the result through `PMREMGenerator.fromCubemap()`. Metal and MLI then reflect the real horizon, sunlit ridges and black sky. This costs one-off milliseconds and nothing per frame.

```js
const cubeRT = new THREE.WebGLCubeRenderTarget(128, { type: THREE.HalfFloatType });
const cubeCam = new THREE.CubeCamera(1, 20000, cubeRT);
cubeCam.position.set(0, 2, 0); cubeCam.update(renderer, terrainOnlyScene);
setEnv(pmrem.fromCubemap(cubeRT.texture).texture);
```

### 4.4 Shadows for everything near the camera (fixes #12)

- **Keep** the horizon map for terrain-on-terrain shadows. It is the right tool and there is no reason to replace it.
- **Add CSM** for objects. In r186 WebGL this is `three/addons/csm/CSM.js` (3 cascades, `lightMargin` large because of the 1.5° sun, `mode: 'practical'`, `maxFar: 1500`). On WebGPU the equivalent is `CSMShadowNode` (`three/addons/csm/CSMShadowNode.js`). Docs: https://threejs.org/docs/pages/CSM.html. Keep the existing tight-fit map as cascade 0 for the hero vehicle in the lab pages.
- At grazing sun, use `normalBias` scaled with `1/sin(el)` and `PCFShadowMap` with `shadow.radius` 2–3 (PCFSoft is gone in r186; VSM bleeds on long thin shadows).
- **A cheap alternative for rocks:** rocks smaller than about 30 cm do not need to cast into a shadow map. Give them a long dark ellipse decal in the sun's anti-direction, length `d/tan(el)`, as a second InstancedMesh with an additive-multiply material. 8000 rock shadows then cost one draw call.

### 4.5 Rocks and boulders (fixes #13)

- Make 4–6 base geometries: an icosahedron at detail 2–3 with seeded 3D-noise displacement, flattened bases, and a few with a sharp fracture plane. Pick one per instance. Use `BatchedMesh` (r186 supports multiple geometries in one draw call) or one InstancedMesh per variant.
- Give each instance an albedo of ±15% and a 0–30% burial depth (already done).
- Break the field into 50×50 m chunks, one InstancedMesh per chunk with a tight bounding sphere, so three's own frustum culling works. Alternatively use `@three.ez/instanced-mesh` (InstancedMesh2: per-instance BVH culling plus LOD), shown at https://threejs.org/examples/webgl_batch_lod_bvh.html.
- Fade instances out by distance (`d > 40·size`) in the vertex shader, which removes most of the cost.
- Shade them with the regolith BRDF (§4.2).

### 4.6 Post-processing chain (fixes #17)

There are two options. **A** is to adopt the already-installed `postprocessing` 6.39.5. Its `EffectPass` merges bloom, tone mapping, SMAA, vignette and noise into one fullscreen pass (https://github.com/pmndrs/postprocessing). **B** is to keep `three/addons` but trim it.

The recommended chain (option A):

```js
import { EffectComposer, RenderPass, EffectPass, BloomEffect, SMAAEffect, ToneMappingEffect, ToneMappingMode, NormalPass } from 'postprocessing';
const composer = new EffectComposer(renderer, { frameBufferType: THREE.HalfFloatType, stencilBuffer: true });
composer.addPass(new RenderPass(scene, camera));
// N8AO stays (it already supports the postprocessing composer)
composer.addPass(new EffectPass(camera,
  new BloomEffect({ mipmapBlur: true, luminanceThreshold: 8, intensity: 0.35, radius: 0.6 }),  // only lamps, glints, sun disc
  new ToneMappingEffect({ mode: ToneMappingMode.AGX }),
  new SMAAEffect()));                                    // SMAA on tier 2 too: cheaper than a second FXAA crawl fix
renderer.toneMapping = THREE.NoToneMapping;              // tone map once, in the effect
```

- **Tone mapping:** use AgX for on-site views. It is designed for a strongly HDR scene: a sun of intensity 10 on white MLI next to 12%-albedo ground. Keep Khronos PBR Neutral for "exhibit" product shots. Khronos says Neutral targets faithful base colours under neutral light, and filmic (ACES/AgX) suits strongly HDR scenes. Sources: https://discourse.threejs.org/t/tone-mapping-overview/75204, https://modelviewer.dev/examples/tone-mapping.
- **Exposure:** drive it from one "camera EV" constant per preset, instead of the `setToneMapping('neutral', 2)` literal repeated in three files.
- **Outline:** replace OutlinePass with a selection-only stencil or inverted-hull outline. It costs zero extra scene renders.
- **Soft particles (#18):** have the RenderPass write a depth texture (`composer` with `depthTexture`, or `NormalPass`). In the dust fragment shader, apply `alpha *= smoothstep(0.0, 1.5, sceneDepthLinear - fragDepthLinear)`.

### 4.7 Terrain LOD (fixes #16)

Use a CDLOD-style quadtree (Strugar; reference implementations at https://github.com/fstrugar/CDLOD via https://github.com/CarsF/CDLOD and a small JS demo at https://github.com/tschie/terrain-cdlod):

- One shared N×N grid patch (for example 33×33) is instanced per quadtree node. Each instance carries `(offset, scale, lodLevel)`.
- The vertex shader samples a height texture (the 20 m tile as an R16F or R32F `DataTexture`, plus the 5 m patch as a second texture) and **morphs** odd vertices toward even ones in the band between LOD ranges, so there are no pops and no cracks and no skirts are needed:

```glsl
// vertex shader (per instance: aNode = vec4(originX, originZ, size, lod))
vec2 gridPos = position.xz;                         // 0..1 on the 33x33 patch
vec2 world   = aNode.xy + gridPos * aNode.z;
float dist   = distance(cameraPosition.xz, world);
float morph  = clamp((dist - uRangeStart[int(aNode.w)]) / uRangeLen[int(aNode.w)], 0.0, 1.0);
vec2 frac    = fract(gridPos * 16.0 * 0.5) * 2.0 / 16.0;   // odd vertices -> 1/16 step
world       -= frac * aNode.z * morph;                       // collapse toward coarser grid
float h      = sampleHeight(world);                         // bilinear from uH20 / uH5
```

- With about 300k triangles visible at any time at tier 2 instead of 1.3 M, and one draw call, the 16 km tile can go to stride 1 everywhere.
- The CPU quadtree walk is trivial (4 levels for 16 km at 20 m). Re-run it only when the camera moves more than 5% of node size, which fits the existing on-demand loop.

### 4.8 Earth in the sky at the pole (fixes #14)

Replace `earthFrag` with a texture plus physically plausible lighting. At about 1.9° the Earth is about 40 px, so a single 2k Blue Marble JPG is enough. The camera is exposed for the regolith, so the lit Earth will saturate, and that is correct.

```glsl
uniform sampler2D uDay;  // Blue Marble 2k, sRGB
vec3 n = normalize(vObj);
vec2 uv = vec2(atan(n.z, n.x) / 6.2831853 + 0.5, asin(n.y) / 3.14159265 + 0.5);
vec3 alb = texture2D(uDay, uv).rgb;
float mu  = dot(n, uSun);
float day = smoothstep(-0.05, 0.1, mu);
vec3 v    = normalize(cameraPosition - vW);
float rim = pow(1.0 - max(dot(n, v), 0.0), 3.0);                         // thin atmosphere limb
vec3 atm  = vec3(0.3, 0.55, 1.0) * rim * smoothstep(-0.2, 0.3, mu);
vec3 spec = vec3(1.0) * pow(max(dot(reflect(-uSun, n), v), 0.0), 60.0) * 0.15 * day;  // ocean glint (mask by low albedo)
gl_FragColor = vec4((alb * max(mu, 0.0) / 3.14159 + atm + spec) * uSunE, 1.0);
```

- Rotate the UV by Earth's sidereal angle from the existing SPICE track hour, so the continents turn.
- Earth's phase from the pole is right already: `uSun` comes from `dirFromAzEl`.
- Keep the horizon cut-off (`belowHorizon`); it is a nice touch.

### 4.9 Starfield (fixes #4 and #15)

- Build `public/sky/stars.bin` at build time from ATHYG (V < 6.5, about 9000 stars) as RA/Dec → J2000 unit vectors, magnitude and B−V.
- Rotate the frame by the Moon's orientation (the MOON_ME → J2000 matrix for the scene epoch; the SPICE pipeline already exists for the Earth track).
- Colour from B−V using Ballesteros' formula for T, then a blackbody to RGB.
- Point size: `gl_PointSize = (1.0 + 2.0*b) * uPixelRatio;`, with intensity carrying most of the magnitude range and size only the brightest stars.
- Keep stars off at regolith exposure (correct), but add a visible "Long exposure" toggle that explains why they are hidden. It is a good teaching moment.

### 4.10 Dust and plume ejecta

The existing model (analytic ballistic points, HG g=0.7, additive) is better than most. To finish it:

- Add soft-particle depth fade (§4.6).
- Rotate a small 4-frame sprite atlas per grain, so grains near the camera are not perfect discs.
- Give the obscuration discs a screen-space noise flow-map instead of `atan` streaks: the streak function has a seam at ±π. You can see it in `dust.js layerFrag`, where `atan(vL.y, vL.x)` × non-integer streak counts gives a discontinuity at the −x axis. 40·6.366 is not an exact integer multiple of 2π-periodic cells, so check whether a seam is visible.
- Add a forward-scatter glow sprite at the sun position when the camera looks within 20° of the sun through dust. This is the "into the sun" camera's hero effect.

### 4.11 Vehicles

- Keep the procedural kit (licence-clean, catalogue-accurate).
- Run a **bake-once merge per vehicle per LOD**: merge parts that share a catalogue material (`BufferGeometryUtils.mergeGeometries`, groups by material) for the *display* level. Keep the per-part meshes only on pages that need pick and cutaway (`/fleet/`, `/design/`). This cuts draw calls about 5–10× on Moon Base and Explore.
- Use `BatchedMesh` for many identical pallets and pads.
- Add a small per-vehicle **contact shadow / AO blob** under each vehicle (a radial-gradient quad multiplied onto the terrain). It anchors vehicles that sit outside the shadow frustum.
- MLI: the crinkle normal map is good. Add an anisotropic sheen via `MeshPhysicalMaterial.anisotropy` (r186 supports it) for gold and silver Kapton.

### 4.12 Texture and asset delivery

- Use KTX2 with Basis UASTC for the terrain normal maps (two-channel normal, BC5/EAC-RG where supported). Load with `KTX2Loader` and host the transcoder (`three/examples/jsm/libs/basis/`) yourself. Docs: https://threejs.org/docs/pages/KTX2Loader.html; format guidance: https://www.donmccurdy.com/2024/02/11/web-texture-formats/.
- Keep horizon maps as RGBA16 PNG. They are data and must not be lossy-compressed. Instead, move PNG decoding and grid building to a module Worker for all pages, generalising `rover/terrain-worker.js`, and transfer `Float32Array` buffers.
- If any glTF is added (LRO, globe): `gltf-transform optimize in.glb out.glb --texture-compress ktx2 --compress meshopt`.

---

## 5. UI patterns for a "mission-control" look

| Pattern | Source | Apply to LunarHaul |
|---|---|---|
| **Status system**: six fixed states (Critical, Serious, Caution, Normal, Standby, Off), each a *colour plus a distinct shape*, with separate values for dark and light themes; dark values meet WCAG AA without a border; "do not add colours" | Astro UXDS, https://www.astrouxds.com/patterns/status-system/ and https://astrouxds.com/components/status-symbol | Rover state rings (`world/states.js`, `STATE_STYLE`) and the link-lost posts use colour only (cyan/red). Add shape (circle, triangle, diamond) and map them onto Astro's 6 states. For reference only (verify on the Astro page), the dark-theme values are about critical #FF3838, serious #FFB302, caution #FCE83A, normal #56F000, standby #2DCCFF, off #A4ABB6. The Tol palette is already colour-blind-safe; keep it for categories and use Astro-style colour plus shape for *state* |
| **Time conductor plus composable views** (plots, tables and layouts sharing one time cursor) | NASA Open MCT, https://nasa.github.io/openmct/about-open-mct, user guide https://nasa.github.io/openmct/docs/static/files/Open_MCT_Users_Guide.pdf | The `ui/timescale.js` and timeline should become a single global time cursor that the 3D view, Observable Plot charts and the event list all follow. Scrubbing anywhere moves everything. Show UTC and mission-elapsed time side by side in tabular monospace (JetBrains Mono is already a dependency) |
| **Only mission-critical data visible, secondary tucked away**; primary navigation within reach | SpaceX Crew Dragon display notes, https://blog.adobe.com/en/publish/2022/01/20/ux-in-space-the-role-of-human-centered-design-in-space-exploration and https://www.space.com/spacex-crew-dragon-touchscreen-astronaut-thoughts.html | Over the 3D stage show at most 4–5 live readouts (sun elevation, Earth visible yes/no, rovers moving, cargo waiting, time rate). Put the rest in a collapsible side panel. Controls go in a single bottom bar (already partly done with `stage-ui`) |
| **Typography** | General practice | Tabular numerals (`font-variant-numeric: tabular-nums`) for every changing number. Units in a lighter weight after the value. All-caps small labels with +0.06em tracking for panel headers only. Sora/Source Sans 3/JetBrains Mono are already installed, which is enough |
| **Dark theme** | General practice | The 3D canvas is near-black (`#000`), so panels should be `#0B0F16` to `#121824` with a 1px `rgba(255,255,255,.08)` border rather than drop shadows. Keep one accent (the site's orange `#FF8B3D`) for "selected/you are here" and never for status |
| **Data overlays in 3D** | General practice | Use screen-space labels with leader lines, sized to never overlap; keep the existing occluder test. Use a semi-opaque plate behind each label for 4.5:1 contrast on both sunlit and shadowed ground. Fade overlays out while the camera moves fast |

**Accessibility checklist for the 3D views:**

- **Keyboard:** every 3D stage gets `tabindex=0`, a visible `:focus-visible` ring and a keyboard hint (fixes #5).
- **Screen readers:** keep the existing text equivalents. Announce phase and time changes through the existing `aria-live` `#mb-say`, throttled to one message every 2 s or less.
- **Motion:** respect `prefers-reduced-motion` (done). Re-check it on `change` events, since a user can toggle it mid-session.
- **Contrast:** add `prefers-contrast: more`, which raises overlay line opacity to at least 0.9 and turns AO and bloom off.
- **Colour:** never encode state by colour alone (Astro shape-plus-colour).

Sources: https://discourse.threejs.org/t/accessibility-for-3d-websites/87092, https://quorumlanguage.com/tutorials/accessibility/accessibleGraphicsWebGL.html.

---

## 6. three.js without a build step (for demos, the v2 simulator and embeds)

The main site should **stay on Vite**. It already gives code-splitting, hashing, self-hosted detect-gpu tables and dead-code elimination. An import map is the right choice for stand-alone pages (`web/dist` simulator v2, quick prototypes, an embeddable widget).

```html
<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.186.1/build/three.module.min.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.186.1/examples/jsm/",
    "camera-controls": "https://cdn.jsdelivr.net/npm/camera-controls@3.1.2/dist/camera-controls.module.min.js"
  },
  "integrity": {
    "https://cdn.jsdelivr.net/npm/three@0.186.1/build/three.module.min.js": "sha384-<hash from `openssl dgst -sha384 -binary | openssl base64 -A`>"
  }
}
</script>
<link rel="modulepreload" href="https://cdn.jsdelivr.net/npm/three@0.186.1/build/three.module.min.js">
<script type="module">
  import * as THREE from 'three';
  import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
</script>
```

Notes:

- **Pin exact versions** and load `three` and `three/addons/` from the *same* version on the *same* CDN. Mixing them loads three twice and breaks `instanceof` checks (three.js manual: https://threejs.org/manual/en/installation).
- **Import-map `integrity`** is supported in Chrome/Edge 127+, Firefox 138+ and WebKit. It gives SRI for module imports (https://jspm.org/js-integrity-with-import-maps, https://caniuse.com/mdn-html_elements_script_type_importmap_integrity). es-module-shims is no longer needed for current evergreen browsers.
- **Self-hosting** is preferable for privacy and uptime. GitHub Pages serves `node_modules/three/build/three.module.min.js` copied into `/vendor/three@0.186.1/` just as well, and the site already self-hosts detect-gpu tables "so no third-party request". Keep that principle and use CDNs only for throwaway demos.
- Upgrading to r187 is low-risk. Keep `reversedDepthBuffer` and check the PCFSoft removal (already handled).

---

## 7. Performance budget for laptops (iGPU, such as Intel Iris Xe or Apple M1 at DPR 2)

| Budget | Target (tier 2, "a typical laptop") | Current status |
|---|---|---|
| Frame | ≤16.7 ms p95 at about 2–3.3 MP (DPR capped by `budgetRatio`) | The `ResolutionMonitor` already enforces this. Good |
| Draw calls | ≤150 (community guide: under 100 ideal, over 500 critical; https://www.utsubo.com/blog/threejs-best-practices-100-tips) | At risk on multi-vehicle scenes (#20). Check with `?bench` and `renderer.info.render.calls` |
| Triangles visible | ≤1 M, terrain ≤400k | The terrain alone is 0.6–1.3 M, and DoubleSide plus the sunken tile double the raster load (#1, #2, #16) |
| Shadow maps | One 2048² (tier 2), or CSM 3×1024² | One 2048² now. CSM at 3×1024² costs about the same |
| Post | ≤4 ms total (AO half-res about 1.5 ms, merged EffectPass about 1 ms) | GTAO renders its own normal pass and OutlinePass re-renders: merge (#17) |
| GPU memory | ≤300 MB on tier 2 | Measure with the existing `?gpumem`. KTX2 normals (#21) are the biggest win |
| Main thread at start-up | No task over 50 ms (INP) | PNG decode on the main thread (#7) |
| 3D JS chunk | ≤250 KB gzip, lazy (already lazy) | OK. three r186 core is about 170 KB gzip. Do not add `postprocessing` *and* keep addons; pick one |
| Battery | Stop rendering when idle or offscreen | Already done on most pages. `world/v2.js` (Explore) has no IntersectionObserver pause, but it is a full-page view, so this is low priority |

The project already has a `?bench` hook (`stage.benchmark()`) that returns GPU p50/p95 through timer queries. Add a CI-free "perf.md" table per page and tier to track these numbers release over release.

---

## 8. Prioritised upgrade list

**P0: small, safe fixes (a day or two total)**

1. Terrain `side: FrontSide` (`stage/terrain.js:223`).
2. Cut the far-tile hole under the 5 m patch instead of sinking it 40 m (`stage/terrain.js:233-236`).
3. Replace the sin hashes with `hash12/hash22` (terrain, sky, dust, lighting ground).
4. Star point size × pixel ratio (`stage/sky.js` starVert).
5. Make the Explore canvas focusable: `tabindex="0"` plus a `:focus-visible` ring (`explore/index.html:30`).
6. Remove or adopt the unused `postprocessing` dependency (`package.json`).
7. Give the finder's own renderers `dispose()` plus `forceContextLoss()` (`finder/globe.js`, `finder/cap3d.js`).

**P1: the visible "professional" jump (about a week)**

8. Earth from a Blue Marble 2k texture with atmosphere limb and rotation (§4.8).
9. Lunar-Lambert plus opposition surge in one shared regolith chunk, applied to terrain and rocks (§4.2).
10. Sky-view-factor ambient baked from the horizon map (§4.2).
11. Rock variants, chunked culling and cheap rock-shadow decals (§4.4, §4.5).
12. A terrain-captured PMREM environment for vehicles (§4.3).
13. AgX for on-site views, merged EffectPass (bloom mipmap, SMAA on tier 2), outline without re-render (§4.6).
14. A catalogue starfield from ATHYG, CC BY-SA credited (§4.9).

**P2: structural (1–2 weeks)**

15. CDLOD terrain with morphing, replacing the patch-plus-far-tile pair (§4.7).
16. CSM for object shadows across the view (§4.4).
17. Terrain decode and grid building in a Worker on every page, plus KTX2 normals (§4.12).
18. Merged display-LOD vehicles and BatchedMesh for pallets and pads (§4.11).
19. Soft-particle dust and fixing the dust-disc streak seam (§4.10).

**P3: UI polish**

20. Astro-style status colour plus shape for rover states; one global time cursor (Open MCT style); a tabular-numeral HUD with at most 5 live readouts (§5).
21. `prefers-contrast: more` mode; label plates for 4.5:1 contrast.
22. An optional LRO flyover (NASA 3D Resources, STL→glTF) for the Moon Base intro, with no NASA logos.

---

## 9. Sources

- NASA SVS CGI Moon Kit: https://svs.gsfc.nasa.gov/4720
- NASA SVS Moon 3D models (glb/usdz): https://svs.gsfc.nasa.gov/14959/
- PGDA LOLA 20 m south pole: https://pgda.gsfc.nasa.gov/products/90 (Barker et al. 2023, doi:10.3847/PSJ/acf3e1)
- PGDA LOLA 5 m 87–90°S mosaic: https://pgda.gsfc.nasa.gov/products/81, https://pgda.gsfc.nasa.gov/data/LOLA_5mpp/87S/ (Barker et al. 2021, doi:10.1016/j.pss.2020.105119)
- PGDA landing-site DEMs: https://pgda.gsfc.nasa.gov/products/78
- NASA 3D Resources: https://science.nasa.gov/3d-resources/, https://github.com/nasa/NASA-3D-Resources, LRO: https://nasa3d.arc.nasa.gov/detail/jpl-vtad-lro
- NASA media and brand guidelines: https://www.nasa.gov/nasa-brand-center/images-and-media/, https://www.nasa.gov/nasa-brand-center/nasa-logo-use/
- Blue Marble NG: https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/
- SVS Deep Star Maps 2020: https://svs.gsfc.nasa.gov/4851
- ATHYG / HYG (CC BY-SA 4.0): https://github.com/astronexus/ATHYG-Database, https://www.astronexus.com/hyg
- McEwen 1991 photometric functions: https://pubs.usgs.gov/publication/70016679; ISIS LunarLambertMcEwen: https://isis.astrogeology.usgs.gov/6.0.0/Object/Programmer/class_isis_1_1_lunar_lambert_mc_ewen.html
- Hapke overview: https://arunoruto.github.io/reflectance-models/hapke/overview.html; opposition surge: https://en.wikipedia.org/wiki/Opposition_surge; lunar sim using shadow-hiding only: https://arxiv.org/pdf/2410.04371
- three.js CSM / CSMShadowNode: https://threejs.org/docs/pages/CSM.html, https://threejs.org/docs/pages/CSMShadowNode.html
- CDLOD: https://github.com/CarsF/CDLOD, https://github.com/tschie/terrain-cdlod
- Instancing and culling: https://threejs.org/examples/webgl_batch_lod_bvh.html, https://discourse.threejs.org/t/three-ez-instancedmesh2-enhanced-instancedmesh-with-frustum-culling-fast-raycasting-bvh-sorting-visibility-management-lod-skinning-and-more/69344
- Tone mapping: https://discourse.threejs.org/t/tone-mapping-overview/75204, https://modelviewer.dev/examples/tone-mapping
- pmndrs postprocessing: https://github.com/pmndrs/postprocessing, https://pmndrs.github.io/postprocessing/manual
- KTX2: https://threejs.org/docs/pages/KTX2Loader.html, https://www.donmccurdy.com/2024/02/11/web-texture-formats/
- Import maps: https://threejs.org/manual/en/installation, https://jspm.org/js-integrity-with-import-maps, https://caniuse.com/mdn-html_elements_script_type_importmap_integrity
- three.js releases (r187, 30 Oct 2026): https://github.com/mrdoob/three.js/releases
- Performance budget guide: https://www.utsubo.com/blog/threejs-best-practices-100-tips, https://discourse.threejs.org/t/where-can-i-see-the-number-of-draw-calls-per-frame/4311
- Open MCT: https://nasa.github.io/openmct/about-open-mct
- Astro UXDS status system: https://www.astrouxds.com/patterns/status-system/, https://astrouxds.com/components/status-symbol
- Crew Dragon UI: https://blog.adobe.com/en/publish/2022/01/20/ux-in-space-the-role-of-human-centered-design-in-space-exploration, https://www.space.com/spacex-crew-dragon-touchscreen-astronaut-thoughts.html
- 3D accessibility: https://discourse.threejs.org/t/accessibility-for-3d-websites/87092, https://quorumlanguage.com/tutorials/accessibility/accessibleGraphicsWebGL.html
