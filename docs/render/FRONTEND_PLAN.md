# Render leftovers — frontend plan (15 December 2026)

Research: `research_notes/render/R1_shadows_lod_stars.md`. Backend (star data): `BACKEND_PLAN.md`.

## 1. Cascaded shadows (`site/src/stage/lighting.js`, `stage.js`, `terrain.js`)

1. `lighting.setCascades(n)` (0 = off): n directional lights, intensity 0, `castShadow`, added to the lighting group
   after the sun (so the sun stays light 0 and shadow map 0). Each follows the sun's direction.
2. `lighting.update(camera)` fits cascade k to a ground square of half-size `S_k` round the camera's target (or the
   point below the camera), and a height range (page-supplied `yRange`, default target y -60 .. +80 m): the 8 corners
   go to light space, the box is their min/max, the light far plane grows by the longest shadow. S = 250 m and 1,500 m
   for two cascades; 2048-texel maps at tier 2, 4096 at tier 3.
3. GLSL: a global `sunShadow()` appended to `ShaderChunk.shadowmap_pars_fragment`, compiled only when
   `NUM_DIR_LIGHT_SHADOWS > 1`: the first map (0, 1, 2) whose shadow coordinate lies inside it (a 2 % margin) is sampled.
   `lights_fragment_begin`: the directional loop uses `sunShadow()` for light 0 and skips the shadow of the other
   (zero) lights. The terrain shader calls `sunShadow()` the same way. Pages with one shadow light compile the same
   shader as before.
4. On: on-site preset, tier 2+, on the base scene (`v2-scene.js`). Off: exhibit views, the rover and lander labs.
5. Checks: filmed scene with a far rover's shadow visible; frame time (`?bench`) before and after; draw calls.

## 2. Terrain level of detail (`site/src/stage/terrain.js`)

1. One vertex buffer per data set at its finest stride (patch 5 m at tier 2+, 10 m at tier 1; tile 20 m at tier 2+,
   40 m at tier 1), plus skirt vertices below each chunk's edge. Chunks: the patch in 8 x 8, the tile in 16 x 16.
2. Per chunk a level l (stride 2^l, up to 3): the coarsest with (post x 2^l) / distance < tau (tau = 0.012 at tier 2,
   0.02 at tier 1); distance from the camera to the chunk's box.
3. Indices rebuilt when any chunk's level changes (checked when the camera has moved 5 % of its height or 20 m).
   Tile cells wholly under the patch are skipped at every level; their straddling neighbours keep the 40 m dip.
4. `surfaceAt()` reads the finest tile heights (things stand on the true ground). `triangles` becomes a getter.
5. Checks: the standing tests; screenshots from low and high cameras with no cracks; triangles before and after.

## 3. Stars (`site/src/stage/sky.js`)

1. `createSky({catalog})` loads `sky/stars-bsc5.bin` (fallback: today's seeded stars) and `sky/moon-rotation.bin`.
2. Points from the catalogue (J2000 unit vectors, V, colour); `setSkyHours(h)` (track hours, 2028-01-01 UTC) sets the
   rotation J2000 -> scene from the two nearest samples, normalised blend.
3. Size and brightness by magnitude as now; colour from the file.
4. `v2-scene.js`: stars on at night, rotation from the package's `earth.start_h + t`; Earth spin from the same hours.
5. Checks: a node test that the JS rotation puts Earth's J2000 direction where the Earth track has it (from the
   backend's test vectors); the night view screenshot.
