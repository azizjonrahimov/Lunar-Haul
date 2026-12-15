# Phase 8 — Frontend plan: professional 3D, fixed site bugs, and the Network Intelligence window

Written 2026-12-13, before any Phase 8 site change. Inputs: `research_notes/phase8/R4_3d_visualisation.md` (audit of
`site/` with file:line), R2 (competitors) and R3 (network). The site stays on Vite 8 + three.js r186; build and
tests are green at the start (195/195 node tests).

## 0. Rules that stay in force

* Every number on a page comes from a results file through a build macro (`lib/*.mjs`); none is typed by hand.
* Rebuilt pages keep the Phase 7 rules: Simple/Details depth, plain words, the length and reading-level tests
  (`site/tests/site-*.test.mjs`), keyboard and reduced-motion support.
* No NASA insignia or logotype; credits: "Terrain: NASA LRO LOLA (Barker et al. 2021, 2023). No NASA endorsement
  implied."
* Laptop budget (R4 §7): ≤ 16.7 ms p95 frame at tier 2, ≤ 150 draw calls, ≤ 1 M visible triangles, no main-thread
  task > 50 ms at start-up.

## 1. P0 — bugs in the 3D code (fix first)

| ID | File:line | Bug | Fix | Check |
|---|---|---|---|---|
| F1 | `src/stage/terrain.js:223` | terrain `DoubleSide`: every triangle rasterised twice in main and shadow passes; back faces self-shadow | `FrontSide` (skirt winding verified outward) | visual check of skirt; `renderer.info` triangles halve |
| F2 | `src/stage/terrain.js:233-236` | far tile sunk 40 m under the 5 m patch: dark ledge at grazing views, extra overdraw | cut the hole: drop far-grid triangles whose 4 corners are inside `patch.bounds` | no ledge from low camera |
| F3 | terrain (`hh1/hh2/h1`), `sky.js h3`, `effects/dust.js h1`, `lighting.js rnd` | `fract(sin(x)·43758)` hashes band on mediump GPUs at world-metre inputs | Hoskins sin-free `hash12/hash22` (already used as `hk()`) | grep: no `sin(` hash left |
| F4 | `src/stage/sky.js` starVert | star size ignores device pixel ratio | `gl_PointSize *= uPixelRatio` | same look at DPR 1 and 2 |
| F5 | `explore/index.html:30`, `src/world/v2.js:127` | Explore canvas `tabindex=-1` while the label promises arrow keys | `tabindex=0` + `:focus-visible` ring for every stage canvas | keyboard-only test |
| F6 | `package.json` | `postprocessing` declared, never imported | remove (we keep `three/addons`) | build size unchanged or smaller |
| F7 | `src/finder/globe.js`, `src/finder/cap3d.js` | own renderers never disposed → up to 3 live contexts | `dispose()` + `forceContextLoss()` on teardown/pagehide | context count |
| F8 | `src/stage/terrain.js:198-203` | PNG16 heightmap decoded on the main thread (100–300 ms) | decode in a module Worker (generalise `rover/terrain-worker.js`) | no long task in performance trace |
| F9 | `src/stage/effects/dust.js` layerFrag | `atan` streak seam at ±π | integer streak count around the circle | no seam |
| F10 | `site/src/rover/physics.js:17` | teleop speed negative above 60.8 s RTT (same as backend U5) | clamp with move-and-wait law | `node --test` case |

## 2. P1 — the visible professional jump

1. **Regolith that looks lunar.** McEwen lunar-Lambert + Hapke shadow-hiding opposition surge in one shared GLSL
   chunk `regolithBRDF`, used by the terrain and (via `onBeforeCompile`) by rocks, so ground and rocks share a BRDF;
   the bright halo around the camera's shadow when looking down-sun appears as in Apollo photographs.
2. **Terrain-aware ambient.** Sky-view factor from the existing horizon map; crater floors and PSR interiors read
   deep instead of flat grey.
3. **Earth that is Earth.** Atmosphere limb, day/night terminator, ocean glint, real rotation from the SPICE hour.
   Texture: a 2k Blue Marble (NASA Earth Observatory, free, credited) self-hosted under `public/sky/`; the
   procedural Earth stays as the fallback if the image is missing.
4. **Rocks.** 5 seeded rock shapes instead of one, ±15 % albedo, chunked into 50 m tiles so frustum culling
   works, distance fade.
5. **Tone mapping.** AgX for on-site views from one camera-EV constant per preset (today `neutral, 2` is repeated
   in three files); Neutral kept for exhibit/product shots.
6. **Contact shadows.** A soft AO blob under every vehicle and lander so objects outside the shadow frustum stay
   anchored.

## 3. P2 — structure (as time allows, each behind the tier system)

CSM object shadows; terrain-captured PMREM so metal reflects the real horizon; merged display-LOD vehicles;
soft-particle dust. (CDLOD terrain and KTX2 are recorded as later work; they are large and the P0 fixes already
remove most of the cost.)

## 4. The Network Intelligence window (new page `/intelligence/`)

Opened from the Systems menu and from a "Open in a new window" button on Cargo Dispatch, Findings and the home
page (`window.open('…/intelligence/', 'haulnet', 'popup=no')`). It is a full page of its own with the Simple/Details
depth.

### 4.1 Sections

1. **Hero — "A second brain for the rover fleet".** Live 3D base (the shared stage, Moon Base scene) with rovers
   taking jobs. Each job offer floats a small card: HaulNet's score, ETA band, and three risk lights (night, fault,
   landing spray). A toggle switches between *marketplace* and *HaulNet* and a counter shows "handed back to the
   marketplace: n %". All decisions come from the exported model run in the browser (`haulnet.js`), on a stored
   E72 trace so it is the real network, not an animation.
2. **What it does — in four steps.** Diagram (inline SVG): offers → attention over all offers in the call → score,
   ETA, risks, value → gate → job or hand-back.
3. **Try it.** A small interactive panel: pick a moment of a stored day, see every offer the marketplace made,
   HaulNet's ranking, the risk bars, and which one the gate chose. Sliders for load multiplier (×1 … ×128) re-run the
   in-browser engine (`/simulator/engine/`) with HaulNet as a mechanism.
4. **How it was trained.** Rollout expert explained in one picture; training and validation loss curves, ensemble
   members; calibration (reliability diagram before/after temperature scaling); ETA band coverage.
5. **How it did (E72).** Load ladder chart: mean delay vs load for random, each-owner-alone, pooled greedy,
   batched assignment, marketplace, HaulNet (gated), expert; 95 % CIs. Pre-registered hypotheses H26–H29 with their
   outcome badges (supported / not supported), stated plainly — including where it does **not** help (×1).
6. **Benefits.** Safety (risk lights before a job starts), efficiency where load is high, graceful fallback, runs
   on a laptop in the browser (parameter count, ms per decision).
7. **What is different from others.** Capability × player table built from `research_notes/phase8/R2_competitors.md`
   (data file `data/site/competitors.json`, each cell with its source link): Lunar Outpost (Stargate), Astrolab,
   Intuitive Machines, JPL CADRE, NASA LuCCI, LunaNet, Chovet et al. 2024 (the multi-company auction — and why our
   random-ties-marketplace result differs), OmniLRS/Space ROS/Isaac Sim, MIT SpaceNet. Eight differentiators and the
   gaps where others are ahead, both shown.
8. **Built on a corrected engine (E71).** The Phase 8 bug fixes as a table: what was wrong, what changed, how much
   each headline number moved (from `results/E71_bug_impact.json`).

### 4.2 Files

`site/intelligence/index.html`, `site/src/intelligence/{main.js, haulnet.js, offers3d.js, charts.js, intelligence.css}`,
`site/lib/intelligence.mjs` (build macros reading `results/E71*.json`, `results/E72*.json`,
`results/haulnet/haulnet-v1.json`, `data/site/competitors.json`), site-map entry under Systems, tests
`site/tests/intelligence.test.mjs` (JS forward pass equals the Python check vectors; every number on the page comes
from a results file; page passes the length/reading rules).

## 5. P3 — UI polish across pages

Status shown by colour **and** shape (Astro UXDS six states) for rover states; tabular numerals for live readouts;
`prefers-contrast: more` raises overlay line opacity and turns AO/bloom off; label plates for 4.5:1 contrast over
sunlit ground.

## 6. Verification

`npm run build`; `node --test site/tests/*.test.mjs`; `python tools/ci/budgets.py pages`; a headless smoke test that
each 3D page renders a frame without console errors (Playwright if available, otherwise the existing `?bench` hook
by hand); screenshots of before/after for the report.

## 7. Order of work

F1–F10 → build + tests → P1 items 1–6 → `/intelligence/` (after E72 results exist) → P3 → verification.
