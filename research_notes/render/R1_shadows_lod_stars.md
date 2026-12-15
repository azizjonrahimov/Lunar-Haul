# R1 — Cascaded shadows, terrain level of detail and a real star sky (15 December 2026)

The three items left open by Phase 8 (`docs/phase8/RESULTS.md` section 4, `docs/phase8/FRONTEND_PLAN.md` P2).
Read before any code was written; the plans are in `docs/render/`.

## 1. Shadows

**What the site does now** (`site/src/stage/lighting.js` `fit()`): one directional sun with one 2048-4096 texel shadow
map, fitted every frame to the focused object (a square of 2.3 x the object's radius). Things outside that square cast
no shadow: on the base scene (Explorer, Cargo Dispatch, Moon Base, ...) only the habitat area (a 70 m box) has object
shadows; a rover 1 km away has none, nor does a lander on a far pad. The terrain's own shadows come from the horizon
map and are not affected.

**The sun is 1.5 degrees up.** A shadow is 1 / tan(1.5 deg) = 38 times as long as its caster is tall: a 3 m rover
throws 115 m, a 20 m habitat 760 m. A shadow-map texel of size s (light space, across the light) covers s / sin(1.5 deg)
= 38 s of ground along the sun's direction. So what matters is texels across the light's *vertical*, and a square
light box wastes them: the ground of a 300 m square occupies only 300 x sin(1.5 deg) = 8 m of the light's vertical.

**Options read.**
- three.js `CSM` (`three/addons/csm/CSM.js`, r186): one directional light per cascade, cascades split along the camera's
  depth; replaces the global `lights_fragment_begin` chunk for every material and needs `setupMaterial()` on each
  material; each cascade light also *lights* the scene, so the scene's own sun must go. Our terrain is a custom
  ShaderMaterial that reads `directionalShadowMap[0]` itself and would need the same rewrite.
- Cascades chosen by *coverage* instead of depth ("map-based cascade selection", Microsoft, "Cascaded Shadow Maps",
  Windows DirectX docs; Engel, "Cascaded Shadow Maps", ShaderX5, 2006): sample the finest map whose box contains the
  point. No split uniforms, works for any receiver, including our custom terrain.
- A second light with intensity 0: three still renders its shadow map and binds it (`WebGLShadowMap` renders for every
  visible light with `castShadow`), but it adds no light. So the sun keeps lighting the scene, and extra cascades only
  supply depth maps.

**Chosen:** keep the focused fit as cascade 0 (centimetre texels on the subject, as now), add two wider cascades as
zero-intensity directional lights that share the sun's direction, and pick per fragment the finest cascade that
covers it. Each cascade's box is fitted in light space to a ground square round the camera's target *and* a height
range, so the box's vertical is a few tens of metres, not the square's width. On, only for on-site views at tier 2+.

## 2. Terrain level of detail

**Now** (`site/src/stage/terrain.js`): the 5 m patch (2 x 2 km, 400 x 400 posts at tier 2: 320,000 triangles) at full
resolution everywhere, set into the 16 km tile drawn at one stride (80 m at tier 2, 160 m at tier 1). Close to the
camera outside the patch the ground is 80 m facets; far patch corners cost as much as the ground under the camera.

**Options read.**
- CDLOD (Strugar, "Continuous Distance-Dependent Level of Detail for Rendering Heightmaps", JGT 2009): a quadtree of
  nodes, vertex morphing in the vertex shader between levels. Large: needs the heights in a texture.
- Geometry clipmaps (Losasso & Hoppe, SIGGRAPH 2004; GPU Gems 2 ch. 2): nested rings round the camera. Large, and our
  ground is two data sets (5 m patch, 20 m tile) with a hole.
- Chunked LOD with skirts (Ulrich, "Rendering Massive Terrains using Chunked Level of Detail Control", SIGGRAPH 2002
  course): fixed chunks, a level per chunk from its distance, vertical skirts hide the cracks between levels.

**Chosen:** chunked LOD with skirts, done with *indices only*: each data set keeps one vertex buffer at its finest
resolution (plus skirt vertices under every chunk edge), and the index buffer is rebuilt from the chunks' levels when
the camera has moved far enough to change one. One draw call per data set, as now. A chunk takes the coarsest stride
whose cell, seen from the camera, stays under a set angle. The tile's finest stride becomes 20 m at tier 2+ (40 m at
tier 1), so the ground just outside the patch is 4 times finer than today.

## 3. Stars

**Now** (`site/src/stage/sky.js`): 3,000 seeded random directions, magnitudes 0.5 to 6.5, colours from three bins. Not
any real sky; shown only on the design page's long exposure.

**Catalogue:** the Yale Bright Star Catalogue, 5th revised edition (Hoffleit & Warren 1991; CDS catalogue V/50):
9,110 entries, 9,096 with positions, complete to about V = 6.5, the naked-eye sky. J2000 positions, V magnitude, B-V
colour. Copy used: `tdc-www.harvard.edu/catalogs/bsc5.dat.gz` (D. Mink's distribution of the V/50 file, same fixed
format; CDS's own FTP path returned 404 on 15 December 2026). Checked on Vega, Sirius and Canopus.

**Where the stars are in our sky.** J2000 directions turn into the Moon's mean-Earth frame (`MOON_ME`) with NASA SPICE
(`pxform`, the lunar orientation kernel `moon_pa_de440_200625.bpc` and frame kernel `moon_de440_250416.tf`, as
`tools/comms/earth_link.py`), then into the scene frame at BASE with the Earth track's own convention: grid bearing =
local azimuth + east longitude (`earth_link.py` line 32). The Moon turns 13.2 deg a day, so the rotation is stored every
6 hours over the track's four years (2028-2031) and blended between samples. Stellar aberration (about 20 arcsec) and
proper motion since 2000 (under 10 arcsec for almost all) are left out; both are far below a screen pixel.

**Colour:** B-V to temperature (Ballesteros, EPL 97, 34008, 2012), then to an RGB white point by a blackbody fit.

**When stars show.** Any exposure that suits sunlit regolith hides them (as now). In lunar night the sun is down and
the ground is lit only by earthshine, so a camera exposed for the ground would show them: the base scene turns them
on at night.
