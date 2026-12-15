# Render leftovers — results (15 December 2026)

The three items left open by Phase 8: cascaded shadows, terrain level of detail, a real star sky. Research:
`research_notes/render/R1_shadows_lod_stars.md`; plans: `FRONTEND_PLAN.md`, `BACKEND_PLAN.md`.

## 1. Cascaded shadows

- The sun keeps its own map fitted to the focused object (centimetre texels, as before). Two more maps cover ground
  squares of 250 m and 1.5 km half-width ahead of the camera, each a directional light of intensity 0 along the sun
  (`lighting.setCascades`). Their boxes are fitted in light space to the ground's heights under them, so the nearer
  one is 687 m across and 158 m tall in the light's view: about 0.08 m across the sun and 3 m along it per texel.
- Every lit material and the terrain take, per fragment, the finest map that covers it (`sunShadow()`, a patch of
  three's lighting chunk compiled only where more than one light casts a shadow). Other pages compile what they did.
- On: the base scene (Explorer, Home, every Systems page that draws it) at tier 2+. `?nocascades` turns them off.
- Objects drawn larger than life as icons no longer cast shadows (an icon drawn 10 times life threw a shadow 10 times
  too long); they cast again at true size. Scattered rocks stay out of the wide maps (`keepOutOfWideShadows`).
- Seen: a rover 1.3 km from the habitat now throws its long shadow; with `?nocascades` it throws none.

## 2. Terrain level of detail

- `site/src/stage/terrain-lod.js`: each data set keeps its finest grid; chunks of 50 cells take a stride of 1, 2, 4 or
  8 by distance (a cell under 0.012 rad seen from the camera at tier 2+, 0.02 at tier 1); skirts hang from every chunk
  rim; the index buffer is rewritten only when a level changes. One draw call per data set, as before.
- The 20 m tile's finest stride is now half what it was drawn at (20 m on the base scene at tier 2+, was 40 m).
- `site/tests/terrain-lod.test.mjs`: at every level the top covers the grid once and faces up, skirts face outwards,
  cells under the 5 m patch stay out, levels follow distance with hysteresis.

## 3. Stars

- 9,096 stars of the Yale Bright Star Catalogue (BSC5), turned by the Moon's orientation from NASA SPICE every 6 h over
  2028-2031 (`tools/sky/stars.py`; `data/sky/README.md`). The rotation reproduces the Earth track's bearing and
  elevation of Earth within 0.005 deg at 24 hours (the track's own rounding).
- Shown in the lunar night on the base scene (the camera is then exposed for earthshine), cut off by the terrain
  horizon as Earth is; on the design page at a long exposure as before.

## Measurements (Explorer, Chrome, this laptop; `.tools/pw/bench.mjs`, 150 frames; live site = before)

| View | Triangles before | after | GPU ms p50 before | after |
|---|---|---|---|---|
| Whole base | 5,007,489 | 4,103,861 | 2.52 | 2.69 |
| Rovers | 3,686,417 | 3,507,509 | 1.54 | 2.07 |
| Home base | 3,694,953 | 3,780,845 | 1.86 | 2.32 |

Triangles count every pass (shadow maps, ambient occlusion). Level of detail alone (`?nocascades`): 3,940,709 /
3,500,909 / 3,763,957 triangles at 2.22 / 1.58 / 1.86 ms. The two extra shadow maps cost 0.2 to 0.5 ms a frame, well
inside the 16.7 ms budget.

Lazy JS budgets raised by 5 kB gzip on three pages (Home 280, Explorer 270, Fleet 175): the cascades, the level of
detail and the star loader add about 3 kB.

## Checks

`node --test site/tests/*.test.mjs` 227 of 227 (14 new); `pytest tests` (4 new); page budgets OK; 13 3D pages
smoke-tested with no console error.

## Limits

- Cascades only on the base scene; the rover and lander labs and the vehicle viewer keep the single fitted map.
- The wide cascades are fitted to a square ahead of the camera, not to its exact view; shadows further than about 2 km
  away come from the terrain's horizon map only, as before.
- Things placed on the far ground stand on the finest 20 m surface; far chunks drawn coarser can sit up to a few
  metres off it, too far away to see.
- The scenes' sun is a model (the synodic month), not the ephemeris, so the stars and the sun are not tied together;
  stars show only when the sun is down.
