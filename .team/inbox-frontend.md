# FRONTEND inbox

Read `.team/PLAN.md` first (ownership in §4, site contract in §5.7). Do not run git add/commit. Report in
`.team/reports.md` when done, with the real clock time.

## Done: F-1…F-4 (v2.1) · F-5 site skeleton + hero (5e7f117) · F-6 3D world viewer (15c8f86)
## Decision (PLAN §2): the browser engine (web/sim.js) stays at v2; the world viewer reads Python v2 traces and
## browser v1 traces. F-10 does not port the Phase-3 engine features.

# ── Phase 3 (PLAN.md §1, §2, §5.7) ──────────────────────────────────────────────────────────────────────
Ownership: site/** and web/** (engine in web/sim.js frozen except exportTrace()/worker block).

## F-7 [DONE] Lander lab
Goal: `/lab/lander`: port `lunarsim/lander/physics.py` to `site/src/lander/physics.js` line by line (actions are
throttle + two tilt-rate commands; 15 observations scaled by `obs_scale(cls)`: see `lunarsim/lander/env.py`,
`classes.py`); load a policy JSON through `site/src/policy.js` (MLP forward pass; must match `<id>.check.json` to
1e-6 and show the check result on the page); run episodes in the browser with the trained policy: side view of the
descent over the terrain, live telemetry (T+, altitude, vertical and horizontal speed, throttle, propellant, miss
distance) and a large score counter in the spirit of the reference reel (red while negative, green once the SPLICE
box is met); a "reward rules" panel with sliders for the shaping terms that re-scores the last episode; a "hover
hack" button loading the hover_bonus policy (LEAD trains it; until then disable the button with a note); a Monte
Carlo panel plotting miss-distance scatter and the touchdown-box pass rate from `outcomes_<id>.json` (Observable
Plot, CI bands, CSV download). Lander classes selectable; every constant shown with its flag and source.
Policy files in `data/policies/`: `lander_CLPS_baseline_s0.json` + `.check.json` (the first trained policy; its
Monte Carlo pass rate is about 60 %, the classical law's 94 %: show both honestly, side by side), and the outcome
tables `outcomes_classical_{CLPS,MK1,LARGE}.json` and `outcomes_lander_CLPS_baseline_s0.json` (LEAD commits them as
they finish). Better policies will replace the file under the same id scheme; read the card's `training` record for
the numbers you display.
Files: site/src/lander/**, site/src/policy.js, site/lab/lander/index.html
Done when: a deterministic JS episode equals Python's trajectory for the same seed within 1e-6 (ask BACKEND for a
fixture in reports.md: initial state + action sequence + states); 60 fps; numbers traceable.
Due: Oct 16 12:00

## Queued
- F-8 Rover lab: port `lunarsim/rover/physics.py`, run the ONNX driver with onnxruntime-web (after B-13), a
  teleop-latency slider, autonomy % and interventions/km, lighting toggle, drive-it-yourself mode with latency.
- F-9 Accounts, saved runs, replicate badge, leaderboard against service v2 (PLAN §5.6); nothing gated for viewers.
- F-10 Verification page (Python-vs-JS checks for policy, physics, driving tables), the three simulator fixes
  (negative rect width, favicon, tooltip name), polish, performance tiers, Pages deploy of `site/dist`.

## Notes from LEAD for F-7 / F-8 (visual language of the two reference reels, seen today)
- Reel 1 (rocket): a cinematic 3D scene with ONE big live number (SCORE, red while negative, green once positive),
  cut with hand-drawn "whiteboard" explainers: a film strip of attempts (#1, #500, #3,000) with reward arrows, and a
  score-vs-attempt curve. For F-7: the score counter, and a sketch-style strip of episodes next to the learning curve.
- Reel 2 (driving): the camera frame shown as a GRID OF NUMBERS ("a picture is numbers"), a strip of frames feeding a
  DATASET box, a small network diagram over the road, "ONE NUMBER −15°" on a steering wheel, then the guess drawn on
  the road as the car "steers by itself". For F-8: show the 32×32 heightmap patch as a number grid that updates as the
  rover drives, the network's two outputs on a wheel + throttle dial, and the predicted path drawn on the terrain.
- Keep the research tone: these are explanatory devices, drawn in the site's own palette and type, not cartoon assets.
- New bundled sample: `data/sample_traces/P2_marketplace_seed3_v2.json` (full year, all Phase-3 features on); please
  add it to the World page's sample list and replace the test fixture option.

## F-8 [DONE] Rover lab (expert driver now; learned driver when B-13 lands)
Goal: `/lab/rover`: port `lunarsim/rover/physics.py` (bicycle model, autonomy speed caps, Hu slip table, energy model,
lighting penalties, teleop command delay + stop-to-confirm cadence) and `lunarsim/rover/expert.py` (A* on the 20 m
slope/lighting cost grid + pure pursuit at 5 m) to `site/src/rover/`, line by line, using `site/src/terrain.js` for
heights, slopes and shadows (the rover env's observation is the body-aligned 32×32 patch of relative height, slope and
roughness plus the scalars: see `lunarsim/rover/env.py`). Page: pick a leg (any ordered pair of the nine sites, pads
from the standoff selector), autonomy level (teleop at 0/4/6/8 s RTT, supervised, autonomous), lighting (sun azimuth
0/90/180/270 or night); "Drive" runs the leg in the browser and plays it on the terrain (plan view + a 3D or profile
view, your call) with live telemetry: speed made good, slip, grade, energy used, interventions, elapsed time, and
the reel-style explainer: the 32×32 patch shown as a grid of numbers updating as the rover moves, the controller's two
outputs (steer rate, throttle) on a wheel + throttle dial, the planned path drawn ahead. Compare against the table:
load `data/driving/driving-v1.json` and show the table's mean/p90 for the same leg/level/lighting beside the live
result (they come from the same physics; the live run uses one seed). A "drive it yourself" mode: arrow keys with the
chosen RTT delaying your commands (teaching what latency does), autonomy % computed with intervention cost = RTT +
recovery. Hook for B-13: a controller interface `{act(obs) -> [steer, throttle]}`; the expert implements it now; the
ONNX driver (onnxruntime-web, lazy-loaded only when chosen) plugs in later. Every constant with flag and source.
Files: site/src/rover/**, site/lab/rover/index.html, site/scripts/prepare-data.mjs (stage driving-v1.json or a slice)
Done when: a flat-leg teleop drive reproduces 3.24/2.56/2.03/1.76 km/h at 0/4/6/8 s within 2 %; BASE→PSR energy is
within 5 % of the table mean for the same seed convention (or you explain the difference); no console errors;
Lighthouse 100/100 kept.
Due: Oct 16 18:00

## F-7b [DONE] (small, do before or alongside F-8) Lander lab: env reward v2 and the new parity fixture
B-10b changed `lunarsim/lander/env.py` to reward v2 (ENV_VERSION 2): kappa 50, crash penalty −5 per m/s outside the
box, and the velocity-tracking term multiplied by `near = 1 + 3·max(0, 1 − z/30)`. Observations and dynamics are
unchanged. Update `site/src/lander/env.js` rewards and the reward-rule sliders/presets to v2, show the env version on
the page, and re-run parity against `tests/fixtures/lander_parity.json` (629 kB: physics steps incl. propellant
run-out, target_velocity samples, deterministic episodes per class). Also: `<id>.check.json` now stores the float64
numpy-runtime actions as `act` (match to 1e-6) and SB3's float32 actions as `sb3_act` (tolerance 1e-4); adjust
`checkPolicy`. Report the parity numbers.
Due: Oct 16 11:00

## F-10 [DONE] Verification page, simulator fixes, polish, deploy readiness
Goal: `/verification`: (1) the existing checks moved in: the 13 engine checks and the Python-vs-browser cross-check
(reuse the simulator's worker code; embed or link the simulator's Verification tab if embedding is heavy); (2) new
Phase-3 checks run in the page: policy check vectors for every published policy (`<id>.check.json`, float64 `act`
to 1e-6), lander parity against `tests/fixtures/lander_parity.json` (physics steps, target_velocity, deterministic
episodes per class), rover parity (flat-leg speeds vs the JSC values; BASE->PSR autonomous integrator vs table;
the known night-teleop trig drift listed as a documented difference with its magnitude), terrain decoding vs
meta.json stats (z range), shadow grid checksum; each check shows reference, computed, tolerance, pass/fail, and
the page shows a summary badge "N of M checks pass" like the simulator does; (3) the three simulator fixes from F-5
(negative rect width, favicon, tooltip accessible name); (4) polish: consistent headers across pages, the footer
credit line everywhere, phone-width check on every page, theme-switch test, `prefers-reduced-motion` behaviour
described on the About page; (5) deploy readiness: `npm run build` with `SITE_BASE=/lunar-logistics-research/`
produces working absolute links on every page (test with `npx vite preview --base`), the 404 page, and a short
`site/README.md` (dev, build, data staging, where each page's data comes from).
Files: site/**, web/** (the three fixes only)
Done when: /verification lists every check with its numbers and passes; Lighthouse 100/100 accessibility and best
practices on all pages; the prefixed build serves correctly.
Due: Oct 16 14:00 (after F-7b)

## Decision 14:42 (LEAD): the project is renamed LunarHaul
"LunarSim" collides with PUTvision's 2023 rover simulator, Element Robotics' commercial product and a 1999 Dundee
lander-vision simulator (verification_round_1.md, "Name candidates"). New project name: LunarHaul ("LunarHaul: a
verified testbed for lunar surface logistics"). Rules: (1) site titles, headers, footer, page copy and the paper use
LunarHaul from now on; "formerly LunarSim" once on the About page and in the paper's footnote. (2) Code identifiers,
the Python package `lunarsim`, file formats (`lunarsim-trace` etc.), CLI and URLs stay unchanged until a single rename
task at the release milestone (LEAD, all sessions idle). (3) Do not touch pyproject/package names yourselves.

## F-11 [DONE] (after F-10 is committed) Apply the LunarHaul name to the site and the simulator page
Exactly as you proposed: titles, meta descriptions, header brand ("LunarHaul · lunar surface logistics"), footer,
landing copy, h1/intro text, site/README.md, "formerly LunarSim" once on About; the simulator page title too
("LunarHaul simulator" or similar; web/index.html, title and header text only). Unchanged: identifiers, formats,
localStorage keys, URLs, paths. Also on About: drop "or focus" (flags stay mouse/screen-reader only).
Then F-9 (accounts UI) against the service that now exists: `service/README.md` has the API table and the local
run commands (`python -m service --port 8800` + `python -m service worker`); CSRF header `X-Requested-With:
lunarsim`; bearer mode for the github.io origin (`mode=bearer` login → `#login_code` → `POST /v2/auth/token`).
Due: F-11 Oct 16 10:00; F-9 Oct 16 18:00

## F-12 [DONE] (small) Browser engine: landing draw order independent of key order
B-12b made Python draw landings in LANDER_TYPES order (CLPS, MK1, LARGE) regardless of the scenario's key order.
`web/sim.js scheduleDemand` iterates `sc.landings` in insertion order. Make it iterate the fixed order
['CLPS','MK1','LARGE'] (skipping absent types), which leaves the page's own PHASES results unchanged (check: the
Verification page's 24-cell cross-check and the engine checks must still pass) and makes imported files with
reordered keys match Python. This is an exception to the frozen-engine rule, specified by LEAD.
Files: web/sim.js (that loop only), site/verify refs if needed
Due: Oct 16 10:00

## F-13 [DONE] Rover lab follows the new slip model (B-11b, committed)
`lunarsim/rover/physics.py` now has `SLIP_CURVES` (three digitised Hu et al. 2024 curves by soil friction angle
phi 37.8 / 42.0 / 47.8 deg, 0-30 deg in 5 deg steps), `slip(grade, phi)` linear in slope and phi (clipped), the flat
reference `FLAT_SLIP_REF` = slip(0, 42) = 0.04 used by the speed caps and the energy calibration (rolling coefficient
now 0.178), dig-in counted once per contiguous stretch, and phi drawn per episode in `env.py` (`options["phi"]` fixes
it; tables draw per run). Port these to `site/src/rover/physics.js` / `env.js`, add a soil selector to the rover lab
(phi 37.8 / 42 / 47.8 / sampled) with the flag Modelled and the source, re-run your parity checks (flat-leg speeds
must be unchanged; BASE->PSR autonomous energy per phi against Python), and update the Verification page's rover
rows once LEAD commits the regenerated `site/verify/refs.json` and `data/driving/driving-v1.json` (coming within the
hour). Files: site/src/rover/**, site/lab/rover/index.html, site/src/verify/** (rover rows).
Due: Oct 16 12:00

## F-14 [DONE] Results page and the simulator footer
Goal: `/results`: a page that renders the Phase-3 figures from `figures/fig20_*.png` … `fig27_*.png` with the
captions in `figures/phase3_captions.json` (status produced/skipped/stale shown as a small note; skipped figures
show their reason), the E15 and E16 summary tables from `results/table_E15.csv` and `table_E16.csv` (rendered at
build time; flags and n stated), and links to the raw CSVs. Also the v2 figures (`figures/fig01…fig19`) in a
collapsed "Version 2 results" section with their existing captions from the v2 paper if easy to obtain, else
titles only. prepare-data.mjs stages the PNGs; PDFs link to the repository. Add "Results" to the nav after
"World". Also rename the simulator footer line in web/index.html to "LunarHaul (engine: lunarsim) · Roatify
Research · MIT licence · …". The figures on disk are preliminary and will be regenerated by LEAD after the final
runs (same file names); the page must not hard-code numbers.
Files: site/results/index.html (new), site/src/results/** (new), site/scripts/prepare-data.mjs, site/lib/pages.mjs
(nav), web/index.html (footer only)
Done when: the page builds with whatever figures exist; Lighthouse 100/100; prefixed build works.
Due: Oct 16 14:00

## F-15 [DONE] Pipeline diagram for the Method page and the paper
Goal: one inline SVG (hand-authored, responsive, both themes, no text as paths) showing how the three models feed the
logistics engine: PGDA LOLA tile → terrain pack → (a) lander env → classical law / imitation + DAgger / PPO →
outcome tables; (b) rover env → expert / learned driver → driving tables; (c) plume module (R, T swept) → engine
(dispatch rules) → metrics → experiments E15-E20 → law; with the "Python ⇄ browser, one physics" cross-check marked.
Place it on /method (after the first section) with a caption and a text equivalent (an ordered list) for screen
readers; also export it as `figures/v3_fig02_pipeline.svg` + a 200-dpi PNG via a small script in site/scripts/ (the
paper's Figure 2 placeholder expects that path; see paper/v3/NOTES.md "Figures"). Style: the site's type and Tol
palette, hairline arrows, no icons from stock sets.
Files: site/src/components/pipeline.svg (or inline in content rendering), site/content/method.md hook, site/scripts/,
figures/v3_fig02_pipeline.{svg,png}
Due: Oct 16 16:00

## Note for the lander lab (apply with F-16 or now if idle): policy ids after today's retraining
- Best learned lander: `lander_CLPS_bcml_s0` (imitation + DAgger from the memoryless classical law; 81.2 %): make it the
  default "trained policy"; show `lander_CLPS_bc_s0` (58.2 %) and `lander_CLPS_baseline_s0` (PPO, reward v2, 63.2 %) as
  the comparison. The hover-hack button should load `lander_CLPS_hover_bonus_v1_s0` (reward v1: hovers, 5 % landings,
  positive score), with the v2 `lander_CLPS_hover_bonus_s0` (51 %) available in the list. Cards carry env_version.

## F-16a [DONE] (small) Lander lab policy defaults per the note above (bcml default; hover demo = hover_bonus_v1).
Files: site/src/lander/lab.js. Due: Oct 16 10:00.

## LEAD 18:20: MEMORY. 0.3 GB free of 7.9 GB. The final E17/E18 suites (3 workers) have priority until they finish
(LEAD will say when). Until then: run only single test files, no full `pytest tests`, no training or smoke runs > 1
minute, and prefer reading/writing code to running it. LEAD stopped the rover-driver training to make room.

## F-16 [DONE] Lander lab and verification: observation v3 (B-10e, committed)
Port `alt_history_step` and the obs v3 construction to `site/src/lander/env.js` (`obsVersion` 2|3; names, scales 30/2/30/30,
offsets 0, taken before the new reading shifts the history; "held" = dropout hold below 30 m with the sensor on; no
new random draws), infer the version from a card's `obs.names`, and run v3 policies when LEAD commits
`lander_CLPS_bc_v3_s0.json` (after the suites). Verification page: add the `alt_history` and `episodes_v3` fixture
checks (tests/fixtures/lander_parity.json, env_version 3). Keep v2 cards working. Report parity numbers.
Files: site/src/lander/{env,lab}.js, site/src/policy.js, site/src/verify/checks.worker.js
Due: Oct 16 12:00

## F-18 [DONE] Landing page and Method/Paper copy with the results
Rewrite the landing page's three sections and headline numbers around the Phase-3 findings (numbers from
`.team/reports.md` entries "first final-data findings", "findings from E16 and E19", "learned-lander ladder", "fit and
siting on the near-complete data"; the E18/E20 values may shift in the last decimal after the final fit, so read them
from `results/table_E20.csv` / `E20_fit.json` at build time where you can and label them Modelled with n). Headline
trio proposal: urgent delay +40 % per km of pad standoff [37, 43]; a keep-out radius costs +12 %/km and a stand-down
+2.3 %/h; the best learned lander lands 89.0 % vs the classical law's 93.8 %. "What is new" states the three
contributions as results, not aims; "Try it" points to World, the labs, Results and Verification. Update
`site/content/paper.md` to say the v3 draft exists (title "Where the Lander Lands…", in preparation, figures on
/results) and `site/content/method.md` where it still speaks in the future tense. Keep the voice plain.
Files: site/index.html (copy), site/lib/pages.mjs (headline sources), site/content/{paper,method}.md
Due: Oct 16 12:00

## F-19 [REVIEW] (<= 1 h) Site rebuild on the final results; headline and results-page numbers checked against the tables
Goal: the final Phase-3 results are committed (77b53cc: `results/table_E15.csv` … `table_E20*.csv`, `E20_fit.json`,
figures fig20-fig27 and `figures/phase3_captions.json`, all rebuilt at 02:36 on the complete E18). Rebuild the site
(`npm run build` with `SITE_BASE=/lunar-logistics-research/`) and check, page by page, that every number read at build
time (F-18) matches the tables: landing-page headline figures, Method, Paper (`standoff_pct` etc.), Results (every table,
caption and figure file), and the verification page still at its full pass count. Expected values from `table_E20.csv`
(pooled, log delay): standoff +39.7 % per km [36.6, 43.4]; keep-out +12.1 % [10.4, 13.8]; stand-down +2.3 % per h
[1.8, 2.8]; log miss +1.6 % [-0.4, +3.9]; mechanisms -46.6 / -46.1 / -53.2 % vs in-house. If a number is formatted
from a different column or rounded inconsistently with the paper (one decimal for percentages, integers for hours
over 10), fix the formatter, not the copy. No console errors; Lighthouse 100/100 kept; `vite preview --base` links work.
Files: site/** (no changes to web/**)
Done when: the rebuilt site shows the final numbers everywhere, with the list of pages and values checked in the report.
Due: Oct 16 04:30 (written 02:44)

## F-17 [DONE] Learned rover driver in the rover lab
Goal: a "Learned driver (rover_bc_s0)" option in the rover lab's controller selector, next to the scripted expert, through the
existing `{name, act(obs, env)}` interface (`site/src/rover/lab.js` "B-13 hook"). The driver is the ONNX export of B-13:
`data/policies/rover_bc_s0.onnx` + card `rover_bc_s0.json` (lunarsim-policy v1, kind "cnn": inputs "patch" [N,3,32,32] float32
and "scalars" [N,5] float32, output "action" [N,2] in [-1, 1]; the card carries the input spec, the normalisation, the
training record, the onnx sha256) + `rover_bc_s0.check.json` (onnxruntime outputs for stored inputs; match to 1e-5, show the
check on the page and on /verification like the lander policies). Runtime: onnxruntime-web (WASM, from the npm package
`onnxruntime-web`, pinned; lazy-loaded only when the learned driver is chosen; never on page load; keep Lighthouse 100).
The observation the env.js already builds (body-aligned 32x32 patch of relative height / slope / roughness + the five scalars,
`lunarsim/rover/env.py`) must be fed in exactly the Python order and normalisation of the card; verify on the check vectors
first, then on one leg: the browser drive of BASE->DEPOT (autonomous, sun 90) must reproduce the Python `lunarsim.rover.bc`
drive of the same leg and seed to the tolerance LEAD states with the commit (LEAD will add a fixture
`tests/fixtures/rover_driver_parity.json`: obs sequence + actions + final telemetry).
Page: the explainer (number grid, wheel + throttle dial, predicted path) now shows the NETWORK's outputs; beside the live
telemetry show the measured values from `data/driving/driving-v1-learned.json` (interventions/km and time ratio per leg and
lighting, produced by `lunarsim.rover.tables --driver`) against the expert's `driving-v1.json` for the same leg. A sentence on
the page says what the learned driver is (an imitation of the scripted expert from 20 legs with two DAgger rounds capped at 20,000 samples each) and that the
suites in the paper use the expert's tables, not this driver. Flags and sources on every constant.
Files: site/src/rover/**, site/lab/rover/index.html, site/verification/** (the two new checks), site/package.json (the dependency),
site/scripts/prepare-data.mjs (stage the .onnx, both cards and driving-v1-learned.json).
Done when: check vectors pass at 1e-5 in the page and on /verification; the BASE->DEPOT parity fixture passes; the learned
option loads in under 2 s on a warm cache and does nothing until chosen; no console errors; Lighthouse 100/100 on /lab/rover.
Due: 4 h after the commit lands.

## F-20 [DONE] (<= 1.5 h) Site copy for the re-fitted law; the v3 paper on the Paper page
Goal: the law was re-fitted with the utilisation covariate centred (commit 533589f; results/table_E20.csv now has a
`util_center` column, 0.0462 pooled). The main effects are now the effects at the typical fleet load, and they changed:
standoff +35.0 % per km [32.6, 37.6] (was 39.7); keep-out -0.5 % per km [-1.5, +0.8] and stand-down -0.8 % per hour
[-1.1, -0.3] (both were positive; now "no measurable cost at the simulated loads of 2-8 % utilisation, growing only at
lighter loads"); landing dispersion +8.2 % per e-fold of mean miss [6.2, 10.5] (was "no smooth effect"), acting only
through landings that miss the pad. The formatters read the same rows, so the numbers update on rebuild, but the COPY
around them is now wrong: (1) landing-page headline: keep the standoff item, add "at the typical fleet load; the relation
is concave: about 0.52 per km below 1 km, 0.10-0.19 per km beyond 2 km" to its context; replace the keep-out/stand-down
item by "A plume keep-out radius and a stand-down add no measurable delay at these loads" with the two values and
intervals in the context line and the sentence "the fleets, at 2-8 % utilisation, absorb the evacuations; a cost appears
only in the lightest-loaded night cells at 2-3 km radii"; add a third item for dispersion (+8.2 % per e-fold; "through
landings off the pad; a 100 m pad absorbs today's 50 m accuracy, a 25 m pad does not"). (2) "What is new", Method and
Paper copy: same corrections wherever the old numbers or the "no smooth effect" sentence appear (grep for "12.1",
"2.3 %", "smooth", "keep-out"). (3) Results page: the law table/figure (fig27) is rebuilt; the caption JSON is current.
(4) Paper page: when LEAD commits paper/v3/where_the_lander_lands_v3.pdf (this morning), link it as "Version 3 (draft,
October 2026, PDF)" with the page count, keep "A draft; not yet posted with a DOI", and update the Cite block to version
3.0.0 with the v3 title; until then leave the paper link part and do the rest.
Files: site/content/*.md, site/lib/pages.mjs (copy only), site/lab/** untouched.
Done when: no page shows +39.7, +12.1 or +2.3 as the law; the rebuilt site passes the F-19 checks; report the sentences
you changed. Due: Oct 16 06:00 (written 03:37)

## F-21 [DONE] Port the env's intervention resume (v2) to the rover lab
Goal: B-18 found that env version 1 re-intervened on every step when the planned route crossed a hazard cell (slope or roughness
above R.INTERVENTION limits), which produced thousands of interventions per drive; version 2 (`lunarsim/rover/env.py`, `_hazard()`
and the resume loop in the intervention handler, `HAZARD_CLEAR_M = 25.0`) resumes at the first route point past the hazard that is
clear of both limits and more than 25 m from the hazard cell's centre, adds the skipped route distance to `dist_m`, and counts ONE
intervention per hazard. Port that logic line by line to `site/src/rover/env.js`, show "env v2" where the lab shows the env version,
and re-run the rover parity rows on /verification/ (the BASE->DEPOT fixture has 0 interventions, so it must stay identical; add one
documented check on a leg with a hazard: PSR->PAD_A at 3 km, night, autonomous, expert: interventions count and distance vs Python,
values from BACKEND's B-18 report: PSR->PAD_A@3 night, expert autonomous: 1 intervention on cell (333, 368), rtt 4 s; and the flat-route unit case in tests/test_rover.py: one rough cell on a 1.2 km route = exactly 1 intervention, distance 1,200 m within 2 %). Also: the card's `evaluation` block is now credible (recomputed under env v2 by B-18): quote its four rows in the lab's "learned driver" section (reached, km driven vs route km, elapsed h, interventions per km, autonomy %) with the card's `evaluation_note` definitions, and the plain interpretation (finishes every drive, rarely needs an intervention, but 1.77x the distance and 3.5x the expert's time at the autonomous level). Then add the learned-vs-expert column from `data/driving/driving-v1-learned.json` when it exists.
Files: site/src/rover/env.js, site/src/rover/lab.js, site/src/verify/checks.worker.js, site/scripts/prepare-data.mjs.
Done when: the parity rows pass, the hazard-leg check matches Python's intervention count, no console errors, Lighthouse 100 kept.
Due: 2 h after the commit lands (written 09:55)

---

# PHASE 4 (from 22 Oct 2026): read `.team/PLAN-phase4-design.md` (your steps F-30…F-40; ownership in its §9) and `research_notes/LunarHaul 3D interactive design/design_research.md` first.

## F-30 [DONE 08:16, accepted] (<= 4 h) Design system v2: the "instrument" theme and the shared UI components
Goal: the look of every Phase 4 3D page (plan §3, §5 F-30). Reading pages keep today's light theme and dark toggle.
Owner decisions: dark "instrument" theme on 3D pages; keep Source Sans 3 for reading text; add **Sora** (display) and
**JetBrains Mono** (all numbers, tabular), both OFL, self-hosted unmodified from npm (Fontsource packages); check the
OFL text for a Reserved Font Name and report. You may A/B Sora against Space Grotesk on the demo page and say which
reads better at 12–14 px.
Files: `site/src/styles/tokens.css` (+ an instrument scope, e.g. `.instrument` on <body>), new `site/src/ui/*`, new
page `site/design/index.html` (+ the `vite.config.js` PAGES entry; `noindex`, not in the nav), `site/package.json`.
Tokens: near-black blue background; glass panels at ≥ 0.85 opacity wherever small text sits on them (research §3.3:
the reference's translucent panels fail AA over sunlit regolith); 1 px light border; radius 16–18 px; ink and muted
pass 4.5:1; "faint" only for ≥ 24 px text or decoration; cool cyan (data, guidance) and warm amber (thrust, heat)
accents; Tol bright for categories; focus ring ≥ 3:1; 24 px minimum targets.
Components (vanilla JS, no framework; keyboard support and ARIA on each): segmented pill control (radiogroup, arrow
keys), stat chip (label, value, unit, flag + source via the existing `components/num.js`), narrative card (title,
text, step dots, polite live region with final text only), callout label (a DOM API the 3D stage will position:
dot + leader + pill), scene-switcher chips, timeline (range + event ticks), loading door (real byte progress,
Enter button, skip link), big animated counter (sign colours, tabular digits, instant under
prefers-reduced-motion), glass panel, tooltip.
The /design/ page shows every component in the instrument and the reading theme, and a live contrast table (computed
from the CSS variables, pass/fail per pair) over three backgrounds: black, mid grey, sunlit-regolith grey.
Done when: every contrast pair in use passes AA; a keyboard-only walkthrough works; Lighthouse accessibility 100 on
/design/; no console errors; existing pages unchanged (spot-check /, /world/, both labs).

## F-31 [DONE, accepted] (<= 6 h) The shared 3D stage (`site/src/stage/`) and one demo scene with the full pipeline
Goal: plan §5 F-31. Every later 3D page builds on this; M1 is reviewed on the demo scene.
API sketch (adapt it, report the final one): `createStage({canvas, preset: 'exhibit' | 'onsite', tier, sun: {az, el}})`
→ `{scene, camera, renderer, director, labels, cutaway, explode, setTier, setToneMapping, renderOnce, dispose}`.
- Renderer: three r186 `WebGLRenderer` (decision: no WebGPU this phase), `stencil: true`, reversed depth buffer when
  supported (capability check), colour management on; tone mapping switchable Neutral / ACES / AgX for an A/B.
- Lighting presets: exhibit (RoomEnvironment PMREM, soft studio key) and onsite (black sky, one sun at az/el, el
  default 1.5°, dim lunar environment, Earth as a 1.9° disc placeholder near the horizon).
- Post-processing by tier (detect-gpu with the existing self-hosted benchmarks): tier 1 = render + output + FXAA or
  SMAA; tier 2 = + AO (try r186 GTAO and N8AO (npm, MIT); measure both) + bloom on emissive parts; tier 3 = all +
  SMAA. An adaptive pixel-ratio monitor holding a frame-time target; render-on-demand when nothing moves.
- Camera director on `camera-controls` (npm, MIT): named shots, smooth `setLookAt` moves, orbit limits, instant cuts
  under prefers-reduced-motion; one pause button stops all motion.
- Labels: F-30 callouts anchored to 3D points, hidden when occluded, simple overlap avoidance.
- Cutaway helper: clipping plane(s) with solid stencil caps (three example `webgl_clipping_stencil`), optional
  wedge; exploded-view helper (named parts, explode axes, 0–1 animation).
- Hover/pick outline (OutlinePass on tier ≥ 2, emissive tint fallback); WebGL context-loss recovery; `dispose()`.
- Demo page `site/design/stage/` (noindex): a procedural test object (a tank with a feed line and a bell nozzle,
  named parts) with Whole / Cutaway / Exploded, both presets, callouts, a tier switcher, the tone-mapping A/B and an
  on-screen frame-time readout (ms, p50 and p95 over 5 s).
Done when: the demo runs at tiers 1–3; the report gives measured frame times per tier on this RTX 3050 laptop at the
default view (target: tier 2 p95 ≤ 16.7 ms) and which AO you chose and why; reduced motion respected; no console
errors; /world/ and the labs unchanged. Stop the dev server and close heavy tabs when done.

# M2 (vehicles and effects): start after F-31 is reported. Read plan §5 F-32/F-33 and research §1.4, §1.7, §2.1–2.2.

## F-32 [DONE, accepted] (after F-31; <= 8 h, may report in two parts a/b) The procedural vehicle kit and the `/vehicles/` exhibit page
Goal: the first page in the reference reel's pattern, for our own fleet (plan §5 F-32). Everything at true scale from
`lunarsim/catalog-v1.json` (your copy in `site/public/catalog/`); no glTF downloads.
**F-32a the kit** (`site/src/stage/models/` or `site/src/models/`, your call): one generator per catalogue id —
`CLPS` (Nova-C-like: hexagonal body, 6 legs, top-deck solar panel, one bell), `MK1` (8.05 m × 3.08 m cylinder,
4 representative legs, BE-7 bell, side solar panels), `LARGE` (52 × 9 m HLS-like: no flaps, a solar band, an
airlock and an elevator from the deck to the ground, 6 representative legs, mid-body landing thrusters), `LTV`
(CLV-1/FLEX-like: 4 large wheels with chevron treads, deck, crab-steer pivots, solar panel, small robotic arm),
`HAUL` (the concept: low flat-bed, 6 wheels of 1.5 m, pallet interface, radiators, headlights, no solar mast),
`MICRO` (VIPER-scale, 4 wheels of 0.5 m with grousers, mast with lights), base elements `habitat`, `pad` (with berm),
`solar_tower`, `comms_mast`, `cargo_pallet` (instanced). Rules: real dimensions from `dims.*.value` (metres); named
parts with an explode axis each; closed meshes (caps work in Cutaway); materials from the catalogue's material map
(gold and silver MLI with a crinkle normal map generated in code, white paint, aluminium, dark solar cells,
regolith dust on the lower 30–50 cm); three levels of detail (full, simplified, today's constant-size icon for the
far view); triangle budget per vehicle at full detail ≤ 60k (report the counts); one `buildVehicle(id, {lod})`
entry point. Representative parts carry `userData.representative = true` so the page can say so.
**F-32b the page** `site/vehicles/index.html` (+ nav entry "Vehicles", `<body class="instrument">`): the Exhibit
lighting preset; scene chips Landers · Rovers · Base, then one chip per vehicle; View [Whole | Cutaway | Exploded];
Follow [Propellant | Power | Cargo] (animated flow along feed lines, cables or the load path); a narrative card per
vehicle × mode (plain words, numbers from the catalogue through `{{…}}`-style lookups, never typed in HTML); stat
chips (e.g. "Carries 1.5 t · 6 km/h · parks in the dark", each with its flag and source); callouts for 4–6 parts;
a component tree and a properties panel (OpenRocket-style, collapsible on phones); a scale reference toggle (an
astronaut silhouette 1.8 m and the Apollo LRV); the loading door; a DOM mirror (part list, current numbers) for
screen readers; the "representative model" label wherever `representative` is true.
Done when: every catalogue vehicle renders at its catalogue size (report: measured bounding boxes vs catalogue);
Cutaway shows solid caps; Exploded separates parts cleanly; tier 1 holds ≥ 30 fps and tier 2 p95 ≤ 16.7 ms on
this laptop at the default view (report numbers); keyboard and reduced motion work; Lighthouse accessibility
≥ 95 and performance ≥ 85 (desktop); no console errors; 390 px layout works.

## F-33 [DONE, accepted] (after F-32; <= 6 h) Lunar light and effects; /world/ terrain on the horizon map
Goal: plan §5 F-33 and the B-34 finding (the horizon map is more accurate than today's shader off-axis).
1. **/world/ terrain lighting from `data/terrain/connecting_ridge/v2/`** (copy via `prepare-data.mjs`): sample the
   16 RGBA16 horizon textures (manifest for encoding; frame note: normal (nx, ny, nz) → scene (nx, nz, −ny)) so the
   sun can sit at any azimuth instantly (no re-bake), with a soft edge for the 0.53° solar disc; use `normal_20m`
   and the 5 m patches near BASE and PAD_A. Keep the current shader as the fallback if textures fail to load.
2. **Engine glow and landing dust** (stage module `effects/`): a faint near-nozzle glow by `plume_class` (hydrolox
   almost none, methalox and hypergolic faint), no shock diamonds; a deterministic dust sheet (seeded particles on
   ballistic paths, g = 1.62 m/s², no drag, launched at 1–3°, starting below an onset height that scales with
   thrust, ~15 m for CLPS-class), an obscuration layer that peaks in the last seconds and vanishes at engine
   cut-off, and a scour decal left on the terrain. Particle budget by tier (≈ 2k / 10k / 30k).
3. **Long shadows and night**: a tight shadow camera on the focused vehicle (shadows ≈ 38× height at 1.5°), the
   terrain shader samples that shadow map; headlight cones for rovers at night; wheel dust behind moving rovers.
4. **Sky**: black; Earth as a 1.9° disc placed by a simple ephemeris for now (R-1 will supply the real series)
   and hidden when below the horizon map; stars off at sunlit exposure (an "exposure" toggle may show them).
Done when: a /design/stage/ "effects" scene shows each effect with the tier switch and frame times; /world/ uses
the horizon map (side-by-side screenshots old vs new at sun azimuth 30°, where the old shader is weakest);
determinism: the same seed gives the same dust frames; reduced motion pauses particles; no console errors.

# M3/M4 frontend (queued 22 Oct 12:35). Order: F-34, F-36, F-35, F-37. Data now committed: trajectories-v1 (B-33),
# routes-v1 (B-32), scene packages + earth_track (B-31), earth_link (B-40).

## F-34 [DONE, accepted] (after F-33; <= 6 h) Lander lab in 3D: "The last 500 metres"
Plan §5 F-34. Upgrade `/lab/lander/` to an instrument page on the shared stage (on-site preset), keeping the 2D side
view as tier 0 and as the accessible mirror. Replay `data/policies/trajectories-v1.json` episodes at true scale over
the terrain at PAD_A (5 m patch from B-34): the catalogue lander model, attitude from the quaternion, the F-33
engine glow and dust sheet (onset per the file), touchdown box drawn in 3D, the 500-landing scatter from the
outcomes tables on the pad. Controls: Pilot [Network | Classical | Memoryless | PPO | Hover hack] (only what exists
per class), Lander [Small | Medium | Large], View [Chase | Side | Pad camera], Show [Guidance | Thrust | Sensors]
(velocity-field arrows, thrust vector, altimeter beam with dropouts), phase chips Approach / Hover / Touchdown, the
big SCORE counter driven by the per-step reward terms (red/green with sign; the hover-hack episode shows the clock
running out), and a chalkboard card (KaTeX rendered at build time: thrust, gravity, the reward sum) for reward
shaping, linking to the existing reward-rules section. JS parity: replay one exported episode through
`site/src/lander/env.js` from its seed and compare positions with `pos_m` (< 1e-6 m; add as a `site/tests/*.mjs`
node test for B-38's CI hook). Done when: every pilot × class in the file plays; parity test passes; tiers;
reduced motion; Lighthouse ≥ 85 performance desktop; no console errors.

## F-36 [DONE, accepted] (after F-34; <= 8 h, may report in parts) World v2: the flagship (plan §5 F-36)
`/world/` on the shared stage, instrument theme, reading the B-31 scene packages (write the JS reader
`site/src/world/scene-data.js`; the five samples in `data/scenes/` and the run-queue path `runs/<id>/scene/`):
loading door → fly-in; scene chips Overview · Pads & keep-out · Rover legs · Base · Night; true-scale / icon toggle;
rovers on their routes (f-interpolation per the schema) with states shown (parked at night, stand-down,
"waiting for Earth" from the comms sample); landers descending along the nearest B-33 trajectory with glow, dust
and keep-out rings; pallets stacking at sites from the hourly waiting series; Earth at its real elevation from the
hourly series, hidden by the horizon map, with a "comms" chip (direct / relay only / none) when the sample has
comms; timeline with event ticks (landings, nightfall, strandings, Earth set/rise); stat chips (delivered, waiting,
trips, urgent 90 % wait so far); a narrative card for the current event; Follow [Cargo | Rovers | Landers | Night];
a split view comparing two samples on the same seed (e.g. P2 always vs P2 DTE-only). Keep the 2D plan view as
tier 0. Done when: all five samples play a full year; `?run=<id>` loads a run-queue scene; position checks against
the Python reader (`lunarsim.scene.position`) at 20 random times (node test); tiers, reduced motion, keyboard,
Lighthouse ≥ 85 desktop.

## F-36d [DONE, accepted] (next, before F-35; <= 3 h) World v2 polish: make the flagship read like the reels
LEAD's browser review of F-36 (22 Oct 14:40), P2 scene: the data, controls and chips work; the look is not there yet.
1. **Routes:** today every planned route (all lighting variants) is drawn bright cyan, so the network reads as
   spaghetti and hides the terrain. Draw each leg once as a thin, low-contrast line (night route), brighten only the
   legs in use now (and fade them back), and colour by state when Follow/Earth-link is on.
2. **Scene chips must move the camera and the story:** "Pads & keep-out" should frame the pads with their keep-out
   rings (and play to the next landing), "Rover legs" a busy leg at rover scale, "Base" the base cluster, "Night" a
   site in the dark with headlights; the narrative card rewrites itself per chip (today it stays on "0 driving").
3. **Show the rovers:** at overview distance the icons are hard to find; make them larger, brighter, with a short
   trail, and make "True scale" obviously true scale.
4. **First frame:** Enter should open on a lit, framed view with something happening (a landing or a convoy), not an
   idle moment; pick the start time from the package's events.
Check in the browser at 1440 and 390 px; frame times per tier; no console errors.

## F-35 [DONE, accepted] (after F-36; <= 5 h) Rover lab in 3D (plan §5 F-35)
`/lab/rover/` on the stage: drive the chosen leg on the terrain along the B-32 route for the chosen lighting, chase
and cockpit cameras, a "ghost" rover where your delayed command will take effect, the low-sun glare cone and long
shadows, slip indicator, interventions as 3D markers with callouts, expert vs neural-network race on the same leg,
Earth visibility along the route (from earth_link samples: where on the leg a teleoperated rover would lose the
link). 2D plan view stays as tier 0 and mirror.

## F-35d [DONE, accepted] (after F-37 if F-37 is under way, else before; <= 2 h) Rover lab 3D polish (LEAD browser review 22 Oct)
1. Open on a sunlit stretch of the leg (today the first frame is in terrain shadow); pick the start from the leg's
   lighting so the rover and ground are lit, then let the drive reach the shadow.
2. The flat cyan disc and yellow ring around the rover are too heavy: make the glare cone and command marker subtle
   (thin outline, low alpha), the ring only when it means something.
3. Earth-link posts must not spear the rover: shorter, offset to the route side, fading near the camera.
4. Close-up craters look stamped and repetitive: vary size, rotation and depth, lower the density near the camera.
5. Label the Earth-link posts as computed for the leg's night route (BACKEND adds per-lighting samples later).
Check at 1440 and 390 px; no console errors.

## F-37 [DONE, accepted] (after F-35; <= 5 h) Simulator v3 on the design system (plan §5 F-37)
The `/simulator/` page rebuilt on the site's design system (glass panels, segmented controls, the plain labels of
22 Oct kept word for word unless clearer), engine files `web/sim.js` and `web/worker.js` untouched; results as stat
chips and Observable Plot charts; Compare as four answer-style cards (one per job rule, the SpaceX-reel pattern);
"Watch this year in 3D" opens /world/ with the run; the v2 page stays reachable at `/simulator/v2/` for one release.

# M5 (stories, landing page, quality). Order: F-38, F-39, F-40. Queued 22 Oct 15:45.

## F-38 [REVIEW] (<= 5 h) Guided stories (explorable explanations), plan §5 F-38
Data: `data/stories/resolved/*.json` (+ `index.json`), format in `lunarsim/schemas/story-v1.schema.json` (B-35).
Published stories only (four: pads distance, sharing rovers, learned landing, Earth's horizon). New page `/stories/`
(list) and `/stories/<id>/` (one page per story, or one page with ?s=<id>): each step drives the matching 3D stage
(world scenes from the gallery, the lander lab's episodes, rover legs), switches modes, moves the camera to the named
shot (map the B-35 shot and mode names to your stage; tell LEAD if any name should change in the data), shows the
step's text with every number as a stat chip carrying its flag and source (the resolved file has value, text,
unit, flag, source per number), Next / Back and a step bar, keyboard, a text-only twin of every step (the `visual`
field), reduced motion = cuts. Nav: "Stories" after World. Lighthouse ≥ 85 performance desktop; no console errors.

## F-39 [REVIEW] (<= 2 h) Landing page hero, plan §5 F-39
The home page opens with the loading door and a slow cinematic orbit of the base under the low sun (on-site preset,
the gallery's P2 scene, landers and rovers moving), three big counters from the results (sourced: simulated years
in the law fit, cost per landed kg at the marketplace, and the Earth's-horizon headline from the published story's
numbers), and entry chips to World, Vehicles, Labs, Simulator and Stories. Keep LCP ≤ 2.5 s on mobile: the hero
3D starts after first paint and only on capable tiers; tier 0 shows a still image.

## F-40 [DONE 6f30967] (<= 4 h, then continuous) Quality pass, plan §5 F-40, plus the notes collected in reviews
Closed 24 Oct by LEAD after part 17. Status pruned 23 Oct 15:50 (FRONTEND, from the reports and commits; LEAD's call in part 15):
- [DONE] Tier measurements: RTX 3050 foreground frame intervals for /world/, /lab/lander/, /lab/rover/, /vehicles/,
  home hero and /stories/ (part 1, 596fcfc); GPU memory per tier (part 11, e707865); /world/trace/ frame cost, 3D and
  2D plan (part 17, 6f30967). The owner tested on a phone (23 Oct) and is happy.
- [DONE] Lander lab: Approach framed with the lit pad in view (part 1, 596fcfc; code re-read in part 15, no change).
- [DONE] Rover lab: brown streak = the glare wedge's fill, now off (part 1, 596fcfc; re-read in part 15, no change).
- [DONE] World: Earth-link legs red while rovers wait, "waiting for Earth" card; urgent chip live, "none delivered yet"
  early (part 1, 596fcfc; re-read in part 15, no change).
- [DONE] Simulator: "Full 3D replay on GitHub" opens run-scenario.yml prefilled by field ids; "Trace replay of this
  run" kept (part 1, 596fcfc).
- [DONE] /verification/: Phase 4 rows from phase4[] (part 1, 596fcfc; checked live in part 13: 8 / 8).
- [DONE] Light-theme Tol yellow/cyan/grey: tokens (part 1, 596fcfc), leftovers on light surfaces (part 13, 5f49f55).
- [DONE] Stories: highlight rings and no-link red legs (part 3, a6ba5d9; step 7 highlight, 5f49f55); vehicle labels
  off in story views, no step names a vehicle; chips use B-53's `label` (part 1, 596fcfc; re-read in part 15).
- [DONE] Keyboard, screen-reader mirror, reduced motion, contrast: walks of every page (part 5, 9c11572: Lighthouse
  accessibility 100 on all 18 pages; part 7, d8e38f1). /research/earth-sky/ came later and was checked in F-41-F-43.
- [DONE part 17, 6f30967] Lighthouse table. Targets (LEAD, 23 Oct):
  - Performance, desktop (as before): >= 85 on 3D pages, >= 95 on reading pages.
  - Performance, mobile: >= 70 on 3D pages (/, /world/, /world/trace/, /vehicles/, /lab/lander/, /lab/rover/,
    /simulator/, /stories/), >= 90 on reading pages (/results/, /research/*, /verification/, /about/ and the like).
  - Accessibility and best practices: >= 95 on every page, desktop and mobile.
  Status: fresh table on the live site, all 17 pages, desktop and mobile (part 17 in reports.md). Two misses, both
  fixed and re-measured on the production build: /world/trace/ mobile 47 -> 73 and /lab/lander/ mobile 65 -> 92 (the
  terrain and policy downloads now start after the text's first paint). /verification/ mobile is now 100 (was 82).
  Accessibility and best practices 100 on every page.
- Known items (LEAD, 24 Oct: recorded, not to be fixed):
  - /world/trace/ mobile performance 73 passes the 70 target by 3 points; its TBT of 1.26 s is the scene build (one
    ~1 s task). Not split: the owner is happy on a phone, and the page is the older viewer.
  - Desktop CLS above 0.1 on /simulator/ (0.130) and /stories/ (0.104); both pages pass their targets (96 and 97).
- Screenshot set under `site/design/shots/`: NOT wanted, keep them out of git (standing rule).

## F-41 [DONE cdb4c58] (<= 4 h) "Earth's sky, year by year": an explorable for R-1's 2028 finding (light reading page)
The finding (B-55, paper §5.4): one 100 m route point on the regolith haul ISRU->CONSTR sees Earth at no hour from
Jan 2028 to Jul 2029; strategic rovers stopped there wait, and in 2028 the fleet is captured (113 t vs ~530 t in
2029-31). The cause is where Earth stands when it is high: west of grid north in 2028, east of it in 2030.
New page `/research/earth-sky/` (chalkboard explainer style, light theme, Plot/SVG, no 3D needed):
1. **Earth's track in the sky from the base**, grid bearing (x) vs elevation (y), one curve per year 2028-2031
   (`data/comms/connecting_ridge/earth_track-v1.json.gz`: elevation_cdeg, grid_bearing_cdeg, hourly), a year
   picker and a month scrubber; overlay the terrain horizon at BASE and at the dark sample (B-58 exports them).
2. **The dark spot's calendar**: monthly link fraction 2028-2031 for the dark sample, BASE, ISRU, CONSTR and the
   ISRU->CONSTR leg (`results/E21_strategic_years.json` → stranding_2028_top_samples[0].monthly_linked_2028_2031,
   calendar.places_linked_fraction; `results/E21_strategic_years_monthly.csv`).
3. **The fleet captured**: stranded fleet share by month, 2028 against 2030 (stranding.<year>.stranded_fleet_share_by_month),
   and tonnage by start year (e21_by_start_year).
Every number a stat chip with flag and source (Modelled; SPICE + LOLA), text twin for each chart, keyboard, 390 px.
Link it from the Earth story's step 7 (a "Why 2028?" link; tell LEAD the URL so the story data can carry it) and
from /research/ or Results. NOTE: the strategic policy's results are being re-examined (B-57); show the geometry
and the stranding as measured, and do not add claims about which policy is best. Budget entry for the page.

## F-41 part 2 [DONE 200ab2f] (<= 1.5 h) B-58's skylines and the haul road on /research/earth-sky/; the rule's result (queued 22 Oct 21:55)
- **Data:** stage `data/comms/connecting_ridge/horizons_dark_sample.json` (keys in BACKEND's B-58 report) and the
  `bounded` block of `results/E21_fit_r2.json` (only what the page shows) in prepare-data; budget data entry.
- **Figure 1:** draw the skylines at BASE and at the dark spot over Earth's path (same grid-bearing convention).
  Earth is in view at the dark spot when its path rises above that skyline (5.9-8.6° against a ~6.2° peak); make
  that the caption and keep or drop the dashed patch as you judge clearer. Table twin: skyline at the highest point's
  bearing, per year.
- **Figure 2:** add the haul road ISRU->CONSTR row: `all_samples_that_ever_link` ("its points that ever see Earth");
  say in the caption that its point at the oxygen plant never does, so the whole road is never linked at once.
- **Replace the note under section 3** (no task IDs on public pages) with the result, numbers from the staged data:
  "The strategic rule has a second chance the model gives for free: when help would be needed at a point that never
  sees Earth, the job is drawn again. Without that second chance (the rover waits there for the rest of the year), the
  strategic fleet delivers 42 t a year (30 to 58 t by start year)." Add a fourth chip for it. A rescue-time result
  follows from BACKEND (B-59); leave room for one more sentence.
- Small (F-40 list): task IDs such as "(B-36)" in visible source text on /world/ chips: replace with the file name.

## F-42 [DONE 6476a54] (<= 45 min) /research/earth-sky/ section 3: help for any long wait fixes 2028 (B-60) (queued 22 Oct 22:45)
B-60 (`results/E21_fit_r2.json` -> `rescue_any`, same layout as `rescue`): when help comes for ANY strategic rover held
longer than the rescue time, not only at points that never see Earth, 2028 recovers. Help within a week (168 h): 507 t
in 2028, 516 t a year over all start years (always linked: about 532 t); help after a month: 302 t in 2028.
- Replace "None of this changes 2028: ..." with two sentences, numbers from the data: help only at points that never
  see Earth leaves 2028 as it is (the dark spot sees Earth again in July 2029, so a rover stopped there waits it out:
  86-208 t); help for any rover held longer than a week fixes it (507 t in 2028; 516 t a year, close to the 532 t with
  Earth always in view).
- Say the cost: help would be needed about 148 times a year at 168 h (`rescue_any.levels[168].rescues_per_run`), and
  the helper's own time is not counted.
- One chip: "Help for any long wait, 2028 sky" (507 t). Stage `rescue_any` into rescue.json (only what is shown).

## F-43 [DONE 7da0ef6] (<= 60 min) /research/earth-sky/: a real helper, Earth's cycle, and the years ahead (B-61/62/63)
Three new results are committed (paper 598bc15). The page's section 3 still says "help within a week (helper's time
not counted)". Update it, and add a short section 4. Every number comes from staged data with its flag and source;
no task IDs on the page; same light/dark, 390 px and budget checks as F-42.
1. **Section 3, result text and chips** (replace the help-within-a-week sentences; keep the strand / never-linked
   sentences):
   - `results/E21_fit_r2.json` -> `helper.cells[label = "dedicated k=1, 24 h"]`: one helper rover, called once a rover
     has been held a day, keeps the fleet within 5 % of always-linked tonnage in every start year (523 t a year; worst
     year 97 % of always-linked). It spends most of its working time parked, waiting for its own view of Earth
     (`helper.busy_split_share.parked_waiting_for_earth`, ~95 %). One more hauling rover adds under 1 t
     (`helper.references`, "strict + 1 rover" minus "strict"). Called after a week instead, 2029 falls to 85 %.
   - `results/E21_parking.json` -> `uncovered_calls["0|all"]`: a parking spot in sight of the stuck rover exists
     everywhere, but ~29 % of calls still wait over a week, because Earth is below every nearby horizon for days at a
     time (Earth's monthly cycle). One sentence; it is the page's own subject.
   - Chips: replace "Help within a week" with "One helper, called after a day" (523 t); keep "No help" (42 t); keep
     or drop the others as space allows (max four).
2. **New section 4, "The years ahead"** (one figure + table twin + two sentences):
   - Bars: the dark spot's (#188) linked hours per year, 2028-2050 (`results/E21_later_years.json` ->
     `dark_sample_188.linked_h_by_year`), with its dark spells over 180 days shaded (`dark_spells_188_over_180_days`;
     the last one is censored at the end of 2050; the first began Nov 2025, before the chart).
   - A second small panel or overlay: tonnes a year by start year for strict, strategic (no help) and the one-helper
     fleet: 2028-2031 from `results/E21_strategic_years.json` / the Stage A and Stage H rows you already stage, 2032-2046
     from `E21_fit_r2.json` -> `later_years.by_policy_year` (`mean_t`; five seeds each, say so; 2028-2031 have 20).
     If mixing seed counts on one axis looks misleading, draw 2032-2046 only and say 2028-2031 are in section 3.
   - Text: the dark spells recur about every six years (`period_188.annual`: 5.95 years, 95 % 5.79-6.11), each 3.6-4.0
     years long; without help the fleet collapses in 9 of the 15 start years 2032-2046; with one helper called after a
     day it stays within 5 % of always-linked in every year.
3. **Data:** prepare-data stages only what the page shows into `research/earth-sky/` (extend rescue.json or a new
   `years.json`); add the new files to the page's source list. Budget: data stays under the page's 100 KB.
Files you own as usual; report with the file list. LEAD updates the Earth story separately.

## F-40 part 15 [DONE, no change] The 3D items, one page at a time (owner asked to continue; ~0.58 GB free)
Memory rules for this part: one 3D page open at a time; before opening each, check free RAM
(`(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory`) and stop and report if it is under 0.4 GB; close the
tab and stop the preview server after each page; never two dev servers. Order, each its own short report line:
1. Lander lab: the Approach phase's first frame shows the ground (no black first frame).
2. Rover lab: the stretched brown streak on the ground near the camera (chase view, first frame).
3. World: the Earth-link scenes show "waiting for Earth" clearly; the urgent chip's live value updates.
4. Stories: in story views show only the vehicles a step talks about (declutter labels), using the data's `label`.
Skip the tier measurements and Lighthouse for now. Report with the file list as usual.

# ── Phase 5: Lunar ATC (owner's request 27 Oct; PLAN-phase5.md follows once the research notes are in) ─────────
The owner's direction: LunarHaul becomes the test bed for "Lunar ATC", an on-Moon traffic network that lets
rovers, hopper drones and robots of different companies talk directly, team up on heavy jobs, share jobs, roads
and chargers, and keep working when Earth is out of sight. The owner also asked for (1) slower motion, so people
can follow each vehicle, (2) clear "inside" and "on its own" views of every vehicle, rocket and rover, (3) every
part of the 3D site improved. F-50 needs no research and starts now; F-51 onward follow with the plan.
Rules unchanged: do not git add/commit (LEAD commits; list your files), report in .team/reports.md with the real
clock time, check free RAM >= 0.4 GB before any browser or build, one page at a time.

## F-50 [DONE, uncommitted 27 Oct 10:25] Slower, easier-to-follow motion on every animated page
Why: at today's default (/world/ 1 day/s) a rover crosses a 2 km leg in well under a second. The owner wants to
see clearly how each vehicle and rocket moves.
Steps:
1. Inventory: list every place that turns real seconds into simulated time (grep speed/rate/replay.t in
   site/src/world/v2.js, world/main.js (trace), simulator/v3.js, stories/*, home-hero-3d.js, vehicles/*,
   lander and rover labs). Put the list in your report with the current default of each.
2. One shared time-scale helper (site/src/ui/timescale.js): named speeds
   real time (1x), 1 min/s (60x), 5 min/s (300x), 15 min/s, 1 h/s, 6 h/s, 1 day/s, 3 days/s; a label that always
   reads "1 s on screen = 5 min on the Moon" style text; ?speed= in the URL; keyboard: [ and ] step slower/faster,
   space pauses.
3. Defaults: overview shots 1 h/s; any close shot, "follow vehicle" or story step 5 min/s; landings keep the
   existing slow-motion and get a "landing: real time" note on screen. /simulator/ and /world/trace/ replays start
   at 5 min/s with the same control.
4. "Skip quiet time": when no vehicle is moving and no landing is due within the next screen-minute, jump ahead
   to the next event with a short visible "skipped 6 h 20 min, nothing moving" toast, so slow speeds are not dull.
   A checkbox turns it off.
5. Motion quality at slow speeds: ease in/out at the start and end of each leg (no instant full speed), heading
   turns at a limited yaw rate, wheels turn with ground speed, hoppers climb, cruise and descend on a visible arc,
   landers' engine plume follows throttle. Fading trail of the last 2 sim-hours behind each moving vehicle (toggle).
6. Respect prefers-reduced-motion (no camera glides; vehicles still move) and keep the tier limits.
Files: site/src/ui/timescale.js (new) and the pages from step 1.
Done when: at the close-shot default a 2 km rover leg takes 10-25 s on screen; every animated page uses the
helper and shows the speed label; skip-quiet-time works on /world/; build, node tests and budgets.py pages pass;
no console errors on the pages you touched; report lists files, defaults before/after and how you checked.

## Phase 5 plan is in `.team/PLAN-phase5.md`; read it and the research note relevant to each task. Tasks in order
## after F-50. Each ends with a report (files, how checked, before/after numbers) and a message to LEAD.

## F-51 [DONE, parts 1-3 committed; part 4 uncommitted 27 Oct 12:19] Every vehicle "on its own" and "inside"
Why: the owner wants to see each vehicle, rocket and rover clearly, separately and from inside. The existing
`site/src/stage/cutaway.js` (stencil caps) and `explode.js` are the base; use them everywhere.
Source of parts: `research_notes/Lunar ATC/vehicles_comms_internals.md` Table B (part, position, size, source,
confidence). Anything not High there is drawn but labelled "schematic" in the part list.
Steps:
1. Vehicle set (new models in `site/src/models/`, reuse `parts.js` and `materials.js`): Astrolab CLV-1 and
   Lunar Outpost Pegasus (Phase-1 LTVs, crew seats, no arm on Pegasus), Astrolab FLEX cargo rover (2 top decks,
   underslung bay, 6-axis arm), Lunar Outpost Eagle, a small MAPP-class rover, VIPER (reference, best documented),
   Apollo LRV (historic reference), MoonFall hopper drone, Micro-Nova hopper, landers Blue Moon MK1, Griffin,
   Nova-C, Blue Ghost, Starship HLS cargo, plus the Lunar ATC parts: the base computer box and a plug-in radio
   unit with antenna. Keep the existing models; replace a model only if the new one is better, and say which.
2. A viewer at `/vehicles/` with deep links `?v=<id>&view=<mode>`: modes
   - **On its own**: the vehicle alone on a neutral lunar pad, turntable, orbit, a 1.8 m astronaut silhouette and
     a 1 m scale bar, key dimensions drawn as measured lines (from the table, e.g. MK1 8.05 x 3.08 m).
   - **Inside (cutaway)**: a movable section plane with solid caps (existing method) and preset cuts per vehicle
     (lander: vertical through tanks and engine; rover: horizontal through the warm box).
   - **Exploded**: parts slide along their own axes (legs out, tanks up, engine down), labelled with leader lines.
   - **X-ray**: shell at low opacity, internals solid, so the layout reads at a glance.
   - A part list beside the view: name, what it does in one plain sentence, size, source link, confidence
     ("published" or "schematic"); hovering a part highlights it and vice versa; keyboard accessible.
3. "Compare sizes": all vehicles side by side on one line at true scale (a Starship HLS next to a VIPER).
4. In /world/ and the stories, clicking a vehicle opens the same viewer in a side panel ("look inside").
5. Performance: lazy-load models per vehicle (one chunk each), instancing where useful; tier 1 shows On its
   own + part list and a static cutaway image; budgets.py entries for the new chunks.
Done when: every vehicle above has all four modes, a part list with sources, and a deep link; no console errors;
budgets pass; screenshots kept out of git; the report lists any part you had to invent and how it is labelled.

## F-52 [DONE, d00140b; the terrain detail texture moved to F-57] 3D audit and upgrade of every page
For each 3D page (/, /world/, /world/trace/, /stories/, /vehicles/, /lab/lander/, /lab/rover/, /simulator/, and
any new page): a checklist with before/after notes: lighting (sun at the true low south-pole elevation, long
shadows, earthshine), terrain detail near the camera (normal map, small rocks), materials (foil, regolith dust on
lower bodies), labels that never overlap, camera presets that frame what the text talks about, a legend, motion
per F-50, mobile tier behaviour, keyboard and screen-reader paths, and the frame time per tier (part 1 method).
Fix what is small; list what is big for LEAD. One page at a time with the memory guard.

## F-53 [QUEUED, needs B-80] Lunar ATC on /world/: "with vs without the network"
Scenes from B-80's trace pair: radio links between robots as thin lines (solid = linked, dashed = lost), hops to
the base computer, the Earth link chip (in view / hidden for N more days), road reservations as coloured
segments, single-lane roads and passing bays, landing-zone closures as domes with a countdown, crew EVA zones,
cross-owner team lifts (two owner-coloured rovers under one crate, the meeting point and its timeout), and a
split screen "without the network" | "with the network" on the same seed and clock, with counters underneath
(urgent items waiting, hours robots sat idle, messages per hour, hand-coordination hours on Earth). Owner colours
from the existing Tol palette; every counter traceable to the trace file. Default speed per F-50.

## F-54 [IN PROGRESS: explainer, inside-each-vehicle placeholders, market walk-through (E46 block DONE 30 Oct 09:58, uncommitted); encounter sandbox DONE 30 Oct 04:36 (committed 0a36875); learned bid policy (item 3) DONE 30 Oct (uncommitted); Mars toggle DONE 30 Oct 06:34 (committed); inside-each-vehicle sizing from E48 DONE 30 Oct 07:20 (uncommitted)] /atc/ page: what Lunar ATC is, and an encounter sandbox
1. Plain explainer: the three parts (safety program on each robot, the robots' shared job market with learned
   bids, the base computer with failover), "the AI suggests, the safety program decides", what Earth still does.
   A diagram (inline SVG, both themes).
2. Encounter sandbox (3D, small scene): pick one of the 12 encounter types, play it with and without the safety
   layer, see the closest approach, the rule that fired and the delay it cost. Port `safety_check` to JS from
   Python and pass B-78's 20 replay fixtures within the stated tolerance (show the parity result on the page).
3. The learned bid policy runs in the browser from `data/policies/atc_bid_linear_v1.json` (LEAD 27 Oct: the linear model is the one that helps; the MLP file atc_bid_v1.json stays as the record and is not shown as the method) (pattern: site/src/policy.js)
   with its check file.

## F-55 [FRAME DONE; reader ported to BACKEND's vv5.py names 30 Oct 09:58 (uncommitted); fills in as B-79 lands] Verification page, phase 5
Show the new checks from `results/vv_phase5.json` grouped by component (engine, auction, radio, safety, traffic,
energy, learned policy, 3D replay), each with formula, tolerance, measured value, pass/fail and source; label the
calibration-reproduction checks as such; keep the existing 37 rows.

## F-56 [IN PROGRESS: P1 on /paper/ DONE 30 Oct (uncommitted); P2, P3, /results/ ATC section and the fifth story as they land] The three paper pages, results and a new story
/paper/ lists v2, v3, R-1 and the three new papers (P-A, P-B, P-C) with PDF links and abstracts; /results/ gains a
Lunar ATC section with the headline numbers (from the papers' values files, never typed); a fifth story,
"A month without Earth" (story-v1 format, numbers by `{{r:key}}`), following the with/without pair.

## F-57 [QUEUED, last] Quality pass
Lighthouse table for every page (targets as recorded in F-40), budgets, accessibility, link check, and the
Pages deploy check.
- [DONE 27 Oct 13:06, uncommitted] (from F-52, LEAD 27 Oct) The close-up terrain detail on /world/ and the rover lab: a tiling detail normal map that
  fades with distance, tier 2+ only.

## LEAD 27 Oct: the owner regrouped the papers (PLAN-phase5.md §3): P1 job sharing, team-ups, direct talk and
## learned matching; P2 rules of the road and safety on the Moon and Mars; P3 the real vehicles, the radio network,
## what Lunar ATC puts inside each vehicle, and its market. Effects on your queue:
## - F-51 part 3: the ATC parts (base computer, plug-in radio unit) get their own cutaways, and every rover and
##   lander viewer gains a "Lunar ATC inside" layer that highlights where the safety program, planner and radio
##   unit sit (labelled as our design, not the maker's).
## - F-54 (/atc/) gains a section "inside each vehicle" fed by B-81's table, a "how the market works" walk-through
##   (a job posted, bids, the winner, payment, settlement on Earth later) fed by B-76, and a Mars toggle in the
##   encounter sandbox once B-82 lands.
## - F-56 lists the papers as P1, P2, P3 with the new titles.

# ===== PHASE 6 (LEAD, 11 Nov 2026): the Lunar Rover Interaction Protocol. Read `.team/PLAN-phase6.md` first. =====
## Style reference for every new figure: `research_notes/Lunar Rover Interaction Protocol/sources/
## explainer_style_reference.jpg` and note 00 section 3: the title is a question; the object is cut open or
## taken apart; every label carries a real number from the model that drives the motion; one calm interaction.
## The `anatomy` skill is installed for all projects (`~/.claude/skills/anatomy`): use it for isometric
## cutaways. Numbers come from data files, never typed. Finish the open Phase 5 items (F-54, F-55, F-56) first
## where their data exists; F-57 stays last.

## F-64 [DONE 11 Nov 10:48, uncommitted] UI/UX review of every page, then fixes
Run a design review of each page (home, /world/, /atc/, /vehicles/, /lab/, /stories/, /results/, /paper/,
/verification/, /method/, /about/) at 1280 and 390 px, light and dark where the page has both: hierarchy,
spacing, type scale, contrast (WCAG AA), motion, loading and empty states, keyboard use. Write the findings as
a table in the report (page, issue, severity, fix), fix the high and medium ones, keep the budgets.

## F-66 [DONE 11 Nov 11:26, uncommitted] LEAD's answers to the three F-64 questions (11 Nov); F-64 is committed (baa90b6)
1. Navigation: yes, group it as you proposed. Top level: World, Lunar ATC, Protocol (new), Network (new), Vehicles,
   Stories, Results, Verification, then two menus: "Labs" (Lander lab, Rover lab, Simulator) and "About" (Method,
   Paper, Data, About). Menus open on click and on Enter/Space, close on Escape and on focus leaving, work without
   JavaScript as plain links in the footer, and collapse into the existing phone menu at 390 px. Add the two new
   links now, pointing at stub pages that say what is coming (vite PAGES entries and budget lines included).
2. 3D above the fold: on /world/, /vehicles/ and both labs bring the 3D view into the first screen at 1280 x 800:
   a tighter page head (title and one-line lead beside or over the view, controls in a strip under it). The loading
   door must be at least half visible without scrolling at 1280 x 800 and at 390 x 844. Measure and report it.
3. /atc/ eyebrow: drop the phase number: "Our design, being tested in the simulation".
Also add the /lab/ hub page you listed as L7 (two cards, one per lab), since "Labs" is now a menu.

## F-67 [DONE 11 Nov, uncommitted] /atc/ sizing section after B-89 (committed)
`results/E48_sizing.json` changed: `classes.*.link.worst_hop_kbps` is now the flat-ground value and is 0 for SMALL
and HOPPER, flagged by `link.beyond_horizon_at_worst_hop`. In `site/src/atc/main.js` (about lines 44-49) show for
those two "beyond the 3.7 km horizon at 5 km; <longest_hop_kbps> kbit/s at <longest_hop_m> m" (values from the
file). Name the law in the caption (flat ground, two-ray; free space is an upper bound, in
`link_free_space_upper_bound`). The 20-robot sentence: 7.86 kbit/s secured load
(`h10.link_kbps_needed_20_robots_secured_mac8`), 10.06 needed on a scheduled channel (fits 16), 21.87 on random
access (does not); read them from the `airtime` block. /verification/ will show 186 rows: check it renders.

## F-60 [DONE 11 Nov 11:50, uncommitted] /protocol/ page: eight problems, eight answers
One section per problem group (positioning, map, time, communication, the protocol, coordination, reliability
and security, market). Each section: the question in the owner's words, our answer in two sentences, the method,
who we would work with, one interactive figure, and a link to the paper section. Figures (data from B-99, mock
clearly marked until then): (1) a rover's position error growing with distance and collapsing at each fix,
layers switchable; (2) map tiles syncing hazards first when a rover returns; (3) two clocks drifting and a
resync, with the metres of ranging error they cause; (4) a link budget you can drag (distance, antenna height,
band) with the hill in the way and the relay path; (5) a message taken apart byte by byte, and a capability
manifest matched to a task; (6) an auction, a failure and the takeover on one timeline; (7) a wrong position
report being caught, with the test statistic crossing its threshold; (8) a table of who has flown what.

## F-61 [DONE 11 Nov 16:38, uncommitted] /network/ page: the network, its loss landscape and the descent path
Data (all committed): `data/atc/integrity/landscape.json` (42 x 42 loss grid in the PCA plane of the training
path, the path with epochs and losses, explained variance 86.5 % + 9.5 %, the architecture as layers), the
policy `data/policies/integrity_net_v1.json` with `integrity_net_v1.check.json` (10 windows, tolerance 1e-6: a
browser port must pass them, as policy.js does), `results/E56_integrity.json` and `results/table_E56.csv`
(test and out-of-distribution numbers per fault type and detector), `results/E56_README.md` (read it first),
reference figures in `figures/phase6/`. Say on the page, in plain words: the optimiser is Adam, so the path is
Adam's; the data are simulated faults on simulator motion; where the network wins (noise inflation, jumps
against chi-square and CUSUM, overall 0.90 against 0.71 to 0.86) and where it does not (not better than a
logistic regression on jumps, about 40 % of slow drifts found by nobody, and out of distribution it finds fewer
small jumps and slow drifts than CUSUM while its false alarms rise 26 times). Numbers from the files, never typed.
A 3D surface of the loss over two directions in weight space with the training path drawn on it and a scrubber
over epochs; beside it the network's layers with live activations for a chosen example, the baseline it is
compared with, the test metrics (event-level precision and recall, detection delay), and "where it runs": the
vehicle cutaway with the computer highlighted, the inputs it reads (ranging radio, odometry) and the output it
gates (the safety check). Tier 0 fallback: a 2D contour plot. Follow the dataviz rules for colour.

## F-62 [DONE 11 Nov 12:51, uncommitted] Cutaways of the navigation, radio and clock hardware
With the anatomy skill: the rover's navigation stack as a physical object (cameras, IMU, star tracker or sun
sensor, ranging radio and antenna, clock, computer), each part labelled with its measured or sourced number
from note 01 and E48; labelled "our design" where it is ours and "published" where it is the maker's.

## F-68 [DONE 11 Nov 13:16, uncommitted] Make the cutaway read like the reference (LEAD looked at it at 1280, light)
What LEAD saw: the drawing is correct and calm, but pale: near-white solids on a near-white stage, so the parts
do not separate, and the numbers live only in the side list. The reference (note 00 section 3,
`sources/explainer_style_reference.jpg`) puts the numbers ON the drawing and has strong tone separation.
1. Tone: use the kit's four-tone shading with real separation between top, left and right faces and a darker
   ground shadow; give each subsystem a restrained accent (cameras, clock, computer, radio) from the site's
   palette; check it in dark too (dark stage, light line work, like the bicycle drivetrain slide).
2. Labels on the drawing: a leader line from each main part to a short label with its key number and unit
   ("cameras: drift 2 % of distance", "clock: 26 us/day", "UWB: 0.3 m to 100 m", "computer: 40 ms per safety
   check"), values from params.js and E48 as now, flags kept. At 390 px the labels may collapse to numbered
   pins with the list below.
3. One calm interaction that explains something: an "open" control that lifts the lids / separates the
   layers (exploded view) with the kit's eased motion; reduced motion shows the open state without motion.
4. Your question 3: yes, add the radio (antenna, front end, two-ray path to a neighbour with the breakpoint
   and horizon marked, numbers from E48) and the clock (crystal against chip-scale atomic clock, drift per day,
   resync) as Fig 1c and 1d, in sections 4 and 3, where they belong.
5. Weight: move the cutaway SVGs out of the HTML into files loaded when their section comes into view (your
   note 1), with a static fallback image for no-JS; CSS is at 11.9 of 12 kB, so put the figure styles in a
   file loaded with the figures. Report sizes before and after, and screenshots at 1280 and 390, light and dark.

## F-63 [DONE 11 Nov 13:23, uncommitted] Higgsfield stills (no clips yet)
Budget: z_image costs 0.15 credits per image, nano_banana_2 2, gpt_image_2 6.5, a Seedance video 35 (not
affordable). Use z_image only, at most 20 images (3 credits), and run `higgsfield generate cost` before each
new model or size. No video until the owner adds credits.
Hero stills and one short clip per story, generated with the Higgsfield CLI, each captioned "illustration,
AI-generated". Never used as evidence and never in a results figure. Keep within the page weight budgets.

## F-69 [DONE 11 Nov, uncommitted] /verification/ for Phase 6 (B-98 is committed)
`results/vv_phase6.json` (54 rows, all pass, same format as vv_phase5: groups P, M, C, G) joins the page: a
Phase 6 block with the same reader, the count in the badge, and the G1 row (every Phase 6 option off gives the
Phase 5 run, 0 of 128 values differ) named in the lead. Also show `results/phase6_family.json` (the confirmatory
family with Holm: which hypotheses held, which did not, which are threshold comparisons) as a small table on
/results/ under the Lunar ATC section, with the failed ones as visible as the supported ones. Node tests; browser
check when free RAM is at least 1.0 GB.

## F-70 [DONE 11 Nov, uncommitted] The site says what the referee round left standing (your audit of 29 items is accepted)
Apply every item of your "REFEREE AUDIT FOR F-70" as proposed, following reports/referee_phase6_decisions.md:
- /results/ hypothesis table: H9' "depends on the reading" (four readings come with B-101; until then say so),
  H10' did not hold, H13 "design calculation" (not a test), H14 split by clause (lost jobs: held; the
  stuck-reservation clause: not testable as written), H15a held; H12 and H11's ranging half labelled
  calculations wherever they appear.
- Lost link (problem 6 and /atc/'s failure rule): the rule is the new one: a silent holder's segment is marked
  unconfirmed and entered only at caution speed; remove the "0 stuck" row and the "release on time" readout;
  show the unconfirmed segments and their hours as what the replay counts.
- "41 B on the air" in all four places becomes "41 B before link framing and coding (53 B in a Proximity-1
  frame)", and say that v0.1's position report carries no frame, time-scale or uncertainty field (v0.2 adds
  them).
- /network/: the deck no longer shows the network's output gating the safety check; say that no detector is
  qualified for the safety path on this evidence; the out-of-distribution text reports false-alarm rates and
  recall side by side and says they are not comparable.
- Problem 3: no "met" chip from the guard result; state it as observed (no conflict in 303 reservation pairs
  with clocks up to 0.845 s off; outside the guard proposition); drop "ample".
- Problem 1: fix-stop cost from results/E50b_summary.json (+0.63 h per delivery, a lower bound), not the
  0.007 h; overlap counts are not shown as a safety result.
- Problem 2 and 5: H12's 1.06 % and the E53 loads are labelled calculations from assumed inputs.
- The P1 card on /results/: wait to delivery; 5,480 simulated years with 2,029 distinct runs in the main
  experiment; the 16.5 % with "the linear model, secondary to the registered network"; drop the 99.5 % until
  the revised P1 lands, then quote what it says.
- /atc/: memory and market-round rows are "estimated" and "the simulator's whole-fleet call", not measured.
Numbers still come from files. Node tests for each changed reader; browser check when free RAM is at least
1.0 GB. When the revised papers and B-100 to B-108 land I will send a short data update.

## F-65 [DONE 11 Nov, uncommitted] Paper pages and results
/paper/ shows the revised P1-P3 with the proved / tested / assumed tables; /results/ gains the Phase 6 numbers.

## ===== PHASE 7 (4 Dec 2026, LEAD). The plan is `.team/PLAN-phase7.md` (being written; F-82 does not wait for it) =====
## The owner's brief, verbatim: "update the webpage and its design into professional one get rid off all testes,
## modeled, verified and other words like it, use way more professional UI/UX design, make it more interactive and
## illustrative, apply 3d visuals and illustrations as well, change the evey page/window of the website to
## professional name according to what it does and shorten the webpages (don't make it overcomplicated) make it very
## clear and simple that even 12-year old student could understand about it even if he has no idea about the Moon."
## Branch: phase7-moon-base. LEAD commits. One dev server at a time; check free RAM before a build.

## F-82 [IN PROGRESS] The site, rebuilt for a 12-year-old reader and a professional eye
**The test of success.** A 12-year-old who knows nothing about the Moon opens any page and, within one minute, can
say what the page is about and has moved something with a finger or a mouse. An engineer finds the page clean and
can still reach every number's source in two clicks.

### 1. What the live site measures today (LEAD, 4 Dec, 1366 px wide)
| page | height px | words | provenance tags shown |
|---|---|---|---|
| / | 3,127 | 1,193 | 15 |
| /atc/ | 9,230 | 3,461 | 193 |
| /protocol/ | 14,237 | 4,378 | 169 |
| /network/ | 4,254 | 1,032 | 43 |
| /results/ | 16,160 | 6,995 | 477 |
| /verification/ | 49,099 | 20,218 | 19 |
| /paper/ | 27,455 | 10,039 | 188 |
| /method/ | 5,174 | 1,875 | 14 |
| /lab/lander/ | 5,420 | 1,652 | 22 |
The others are under 3,200 px. The home page opens with "A discrete-event simulator of how landed cargo...".

### 2. Pages and names (each page is named for what it does; old addresses must keep working as redirects)
Top navigation, six items: **Explore · Systems ▾ · Fleet · Simulators ▾ · Findings · About ▾**
| new name | new address | replaces | the one job of the page |
|---|---|---|---|
| Home | / | / | what LunarHaul is, in one sentence, one 3D scene, three numbers, four steps |
| Moon Base Explorer | /explore/ | /world/, /world/trace/, /stories/ | fly around the base in 3D; guided tours replace "Stories" |
| Cargo Dispatch | /dispatch/ | the market parts of /, /atc/, /results/ | how a delivery job finds a rover |
| Traffic Control | /traffic/ | /atc/ | how rovers and landers share roads and pads without crashing |
| Rover Communication | /communication/ | /protocol/ | how rovers of different makers talk and stay in step |
| Fault Detection | /fault-detection/ | /network/ | how the base spots a rover that reports the wrong position |
| Fleet | /fleet/ | /vehicles/ | the vehicles, each on a 3D turntable with three facts |
| Landing Simulator | /simulators/landing/ | /lab/lander/ | land a cargo lander yourself |
| Driving Simulator | /simulators/driving/ | /lab/rover/ | drive a rover yourself |
| Mission Planner | /simulators/mission/ | /simulator/ | set up a base and run a year |
| Findings | /findings/ | /results/ | six things we learned, one card each |
| Publications | /publications/ | /paper/ | the three papers: title, two-sentence summary, PDF |
| Our Approach | /approach/ | /method/, /verification/, /verify/, /data/ | how the research is done, in five steps; data downloads |
| About | /about/ | /about/, /changelog/ | who, why, credits, what changed |
/account/ stays as it is, linked from the footer only. /lab/ and /research/earth-sky/ fold into the pages above
(the Earth-sky view becomes a tour stop or a "go deeper" block on Rover Communication). Development pages stay
unlisted. Every old address serves a small redirect page to its new one (GitHub Pages has no server redirects),
anchors included where a paper or the README links to them (grep the repo for site links first).
After LEAD's research notes land there will be one or two more pages (the NASA Moon Base in plain words; the new
method): leave room in "Systems" for one more item.

### 3. Words
- Remove from everything a visitor reads by default: Modelled, Modeled, Measured, Spec, Assumed, Tested, Verified,
  Verification, Validated, Calculated, Proved, pre-registered, hypothesis codes (H1...), experiment codes (E20, B-117),
  "seeds", "95 % interval", "bootstrap", "discrete-event", "provenance" and the like. The `num()` flag chip
  (`src/components/num.js`) is no longer drawn; the number keeps its source in a small "where this comes from"
  popover on click/hover/focus (text: the file and what it is, in plain words) and the build still refuses a number
  with no source.
- One honest sentence stays, in the footer of every page and on About, in plain words:
  "LunarHaul is a research project. Its numbers come from computer simulations of a future Moon base, built on NASA
  terrain data. Nothing here has flown on the Moon yet." This sentence is not optional and is not softened.
  Do not write any sentence that says or suggests a result was obtained on real hardware.
- Reading level: default text at US grade 7 or below (Flesch-Kincaid), sentences of 20 words or fewer, no
  undefined term. A node test measures it per page from the built HTML and fails the build above grade 8.
- A glossary: about 25 terms (lander, rover, regolith, south pole, lunar night, payload, relay, mesh, ...), each one
  sentence, shown as a tooltip on first use per page and listed on About.
- Two reading depths on every page: the default ("Simple") and "Details" (a toggle in the header, remembered in
  localStorage, guarded with try/catch). Details reveals the technical caption, the interval and the link to the
  paper section. The numbers are the same in both.

### 4. Length (measured at 1366 px, default depth, by a node test on the built pages)
- Every page: at most 2,800 px tall and at most 350 words of body text. Home: at most 2,400 px.
- One headline that is a question or a plain statement; one interactive figure above the fold; at most three
  numbers; a "what this means" line; then at most three short sections; "Go deeper" expanders hold the rest.
- Findings: six cards at most (LEAD will name the six after the research notes; start with the current headline
  results). Publications: three cards. Our Approach: five steps with one picture each; the long check tables are
  not on the page: they load on demand inside one "All checks" expander and stay downloadable as JSON/CSV.

### 5. Design
- A real design system first (`site/src/styles/`): colour tokens (dark "space" theme by default, light theme kept),
  a type scale, spacing scale, radii, elevation, motion tokens, one accent colour, focus styles; components: header
  with the two menus, footer, hero, fact card, finding card, glossary term, source popover, depth toggle, stepper,
  expander, 3D stage frame with a still-image fallback. Write the tokens and components down on /design/.
  Look at how NASA's own Moon Base pages and good science museums' sites explain things to children before you
  draw (gstack browser, your own `--session frontend`); borrow the clarity, not the branding. No NASA insignia.
- 3D on every "Systems" page and on Home, built on the three.js stack already in the repo, lazy-loaded, with the
  GPU-tier fallback to a still image and `prefers-reduced-motion` respected:
  - Home: the base as a small living diorama (pads, a lander coming down, rovers hauling, habitat, mast, the low
    Sun). Hotspots: click one, get one sentence.
  - Cargo Dispatch: a job appears, rovers answer with a price and a time, the best one lights up and drives.
    The visitor can add a second job or take a rover away and watch the choice change.
  - Traffic Control: two rovers reach a narrow road from both ends; the visitor picks who arrives first and sees
    who waits and why; a second scene shows the ring around a landing pad closing before a lander arrives.
  - Rover Communication: rovers behind a hill pass a message hand to hand; a switch turns the Earth link off and
    the base keeps working.
  - Fault Detection: one rover's reported dot drifts away from its true place; the monitor raises a flag; the
    visitor drags the drift speed. The loss-landscape view moves into "Go deeper".
  - Fleet: one turntable per vehicle with three facts and a person for scale.
  Numbers that drive the motion come from the data files, as now.
- Illustrations: isometric cutaways with the `anatomy` skill in one consistent style; one per section at most.
- Every figure answers one question written above it. No figure needs its caption to be understood.
- Quality bars: WCAG AA contrast in both themes, full keyboard use, 390 px phone layout, no console errors, the
  page budgets of `tools/ci/budgets.py pages` (raise a budget only with LEAD's word), 60 fps on the RTX 3050 for
  each 3D scene with the frame time reported.

### 6. Order of work (report after each)
F-82a the map of the work: list every page's current sections and say where each goes (kept, moved to "Go deeper",
      moved to a download, dropped), the redirects table, and the component list. One screen of text. LEAD answers
      fast; do not wait for the answer to start F-82b.
F-82b the design system, header/footer/nav with the new names, the depth toggle, the source popover (flag chips
      gone), the glossary, the honest footer line, redirects, the length and reading-level tests.
F-82c Home and Moon Base Explorer.
F-82d the four Systems pages with their 3D scenes.
F-82e Fleet, the three simulators (rename, tidy, short intro; engines untouched).
F-82f Findings, Publications, Our Approach, About.
F-82g quality pass: both themes, 390 px, keyboard, budgets, frame times, every old link.

## LEAD's answers to F-82a's five questions (4 Dec; the map of the work is accepted as written)
1. Keep the trace viewer as the unlisted `/explore/replay/`.
2. Three menus (Systems, Simulators, About): yes.
3. Counting rule accepted. Banned words apply at Simple depth and inside "Go deeper". At Details depth a technical
   word may appear where a sentence needs it (interval, simulation run), but no tag chips and no experiment codes
   in running text; a code may appear only inside the source popover.
4. "Traffic Control" in headings, "Lunar ATC" named once as the papers' name: yes.
5. New page budgets at measured + 25 %: yes, with the list in your report.

## ===== After F-82: the Phase 7 research pages (4 Dec, LEAD). Read `.team/PLAN-phase7.md` sections 2, 3 and 9 =====
## These wait for BACKEND's data (B-129); until then build against a clearly marked mock with the same keys.

## F-83 [OPEN] "The Moon Base" page (`/moon-base/`)
NASA's plan in plain words, first item under Systems (or its own nav item if the header has room; your call, say
which). One scene the visitor scrubs through: three phases, and with each step the landings, the cargo, the
vehicles, the sites and the radio coverage grow (numbers: `site/data/moon_base_plan.json`, PLAN-phase7 section
2.1). Five sentences a 12-year-old can follow open the page (note 01 section 1 has a draft). Each number's
popover names the NASA document and page. One closing block: "what NASA has not decided yet" (who hauls what, how
vehicles share a road, what happens on landing day, what rovers say to each other) with a link from each line to
our page that works on it. No NASA insignia; NASA images only where the licence allows, credited. The page says
plainly that this is NASA's published plan as of December 2026 and that dates differ between NASA documents.

## F-84 [OPEN] "Landing Safety" page (`/landing-safety/`, in Systems)
The new method (PLAN-phase7 section 3), shown as light and shadow. Scene 1: the pad is a lamp on the real terrain;
where its light falls the landing's spray reaches; shadows are safe. The visitor drags the pad; the lit and
shadowed ground, the base assets' status and the haul distance update (precomputed textures from B-129, no physics
in the browser). Scene 2: a landing day: the countdown, vehicles on exposed roads move into shadow, the lander
comes down, the roads reopen; a switch compares "keep a kilometre away" with "hide behind the hill". Three
numbers at most. A "Go deeper" block states the limits in plain words (geometry on terrain with published launch
conditions; no measured lunar plume data exists; it does not predict damage).

## F-85 [OPEN] Findings: the six cards of PLAN-phase7 section 9, each with one figure behind "Go deeper"
## F-86 [OPEN] Publications gains P4; About gains "How we do research" (the eight steps of note 04 section 1, as a stepper)
## F-87 [OPEN] Quality pass on the new pages and the deploy check (after LEAD's word)

## LEAD's review of F-82b (4 Dec, looked at /dispatch/ on the preview at 1366 x 850, dark, Simple)
Accepted: the design system, the nav and names, the depth switch, the source note, the glossary, the footer line,
the redirects and the three tests. The words on /dispatch/ are right: a child can read every sentence. Keep that.
Four things to change on /dispatch/, and to carry as rules into F-82c to f and F-83/F-84:
1. **It must be 3D.** The scene is a flat line graph with small box icons. The owner asked for 3D visuals and
   illustration. Every Systems scene and Home is a three.js scene on a patch of the real terrain (the pack already
   in the repo), with the parametric vehicle models the Fleet viewer uses, the pad, the base, the low Sun and long
   shadows, a slow camera drift, orbit by drag. The winning route lights up on the ground and the winner drives it.
   The flat graph may stay only as the still/reduced-motion/low-GPU fallback.
2. **The first screen must hold the whole interaction.** At 1366 x 850 the question "Pick a load" is at the top and
   the load buttons are about 1,100 px down, under a mostly empty stage. Put the choices and the answer in or beside
   the stage (stage at most 520 px tall at this width), so title, scene, choices and the result line are all
   visible without scrolling. Add this to the length test: on each rebuilt page the main figure's controls are
   inside the first 850 px at 1366 wide (and inside the first 780 px at 390 wide).
3. **Name every place.** The grey dots have no labels. Each place a rover or a route touches carries a short label
   on the ground ("Oxygen plant", "Building site", "Power station"), and the three rovers are told apart by shape
   and colour as well as by their time bubble.
4. **Show it happening.** "Send it" should run a short film: the bids pop up one after another, the best one lights,
   the others dim, the rover drives, the cargo arrives, the clock shows the minutes. "Take the winner away" replays
   it with the next rover. Under ten seconds, replayable, skipped under reduced motion.
Order: apply 1 to 4 to /dispatch/ as the reference scene before the other Systems pages copy it; Home and the
Explorer (F-82c) can go first since the Explorer already is 3D.

## LEAD's answers and review of F-82c (4 Dec; Home and the Explorer looked at on the preview, 1366 x 850, dark, Simple)
Accepted: the two pages, the tours, the first-screen test, the place names. The text is right.
Answers: (1) plain names at Simple depth ("Rover 1", "Hauler 3"); the class code appears at Details depth and in
the source note. (2) Yes: the "one month with and without the rover network" pair moves to Traffic Control
("Go deeper") in F-82d.
Frame time: noted that software graphics cannot show it. Leave a line in each report with the software figure
marked as such; I will ask the owner to look at the pages on the GPU. Do not print 60 fps anywhere until measured.
Three changes:
1. **Home's first picture shows bare ground.** A child sees grey terrain and six buttons, and nothing the buttons
   name. The still must be a rendered frame of the base with the things in it and their names on the ground
   (Landing pad, a lander on it, two rovers on a road, Home base, Power station, the low Sun), framed close enough
   that they are large. Regenerate the still from the 3D scene at that camera; pressing a button highlights that
   thing in the still too (an outlined overlay is enough when 3D is off).
2. **3D starts by itself** on graphics tier 2 or better when motion is allowed: no "Watch it in 3D" button to find.
   The button stays only for the lower tiers ("Try 3D anyway"). Same on every Systems scene.
3. **The Explorer opens on an empty black box** with a loading card. Show the still behind the card from first
   paint, and start by itself when ready on tier 2 or better; keep "Skip to the text version".

## F-88 [DONE, report in reports.md] "Base Site Finder" page (the owner asked for it on 4 Dec with a poster and a clip)
Read PLAN-phase7 section 13.2 and look at `.team/drafts/reference_site_explorer/` (poster.jpg and seven frames of
the clip). The owner wants this "as it shows in the video". Ours uses our design system and our words; nothing of
the reference's name, logo or styling is copied; the frames are not published.
Address `/site-finder/`, in the nav beside the Explorer (make "Explore" a menu: Moon Base Explorer, Base Site
Finder, The Moon Base; say if you prefer another place). Headline: "Where should a Moon base go?"
- First screen: the Moon's south pole as a 3D cap you can turn and zoom (three.js; relief from the DEM texture;
  starts by itself on tier 2 or better; still fallback). A colour layer over it: green where the ground is flat
  enough to land, orange where it is too steep; a switch changes the layer to "Sunlight" or "Can see Earth" or
  "Score". Pins with names for the candidate sites and for earlier and planned landings.
- Three sliders in plain words: "Flat ground", "Sunlight", "Can see Earth" (the weights; default 4 : 3 : 3), and a
  ranked list of sites that reorders as they move, with the best one named in a sentence.
- Click a pin or a row: the site's dossier in a side sheet: a slope map and bar chart around the site, the share of
  flat ground, of sunlight, of Earth view, the longest night and the longest time without Earth, and a strip
  showing hour by hour when the Sun and Earth are up. Zooming in close switches from colours to the plain grey
  relief, as in the clip.
- "How sure?": one small chart: in how many of 40,000 ways of weighting does each site come first.
- "Go deeper": where the data comes from (NASA's LOLA terrain, the JPL ephemeris through SPICE), the checks, and
  the limits in plain words (the map's slopes are measured over 80 m, so small rocks and craters do not show; this
  is not NASA's choice of site; NASA has not named one).
Data: `site/data/site_atlas/` from BACKEND's B-133; build against a marked mock with the same keys until it lands.
The length, reading and first-screen rules of F-82 apply. Order: after F-82d (the Systems scenes), before F-83.

## F-88 addition (LEAD, 4 Dec, late): ten more slides and the reference's paper are in; shape the page on them
`.team/drafts/reference_site_explorer/slide_01.jpg` to `slide_10.jpg` (the owner's "better version") and
`research_notes/Moon Base/12_site_navigator_reference.md` section 4 (its interface, read from the paper and the
clip). Its repository has no licence: copy no code, asset or text; ours is our own design and words. What to take:
- Three steps on one page, as tabs or a stepper: **Where** (the cap, layers, sliders, ranking), **When** (hour by
  hour: when the Sun and Earth are above the real skyline, for a start date the visitor moves by one lunar month;
  all sites side by side, or one site over twelve months), **How sure** (in how many of 40,000 ways of weighting
  each site comes first; the checks, with the ones that came out badly shown as they are).
- The site dossier: "one point, four layers" (relief, flat ground, light, slope) around the site with a 1 km
  circle, a 2 km scale bar and an arrow to the pole; a slope bar chart coloured below and above the limit; the
  three shares; the longest night and the longest time without Earth; then the when-to-land strips.
- The opening picture of slide 02 as our first illustration: a low Sun, a lit rim with the lander on it, a crater
  floor in permanent shadow, Earth low over the far rim. Draw it ourselves (isometric or 3D), with the three needs
  in one sentence: sunlight for power, Earth in view for radio, flat ground to stand on.
- Three fact cards like slide 02: the highest the Sun gets at the pole, how many candidate regions NASA has, and
  that a few kilometres decide between months of light and permanent shadow (numbers from BACKEND's file).
- Credit on the page ("Go deeper", sources): the idea of this page follows A. Duyar's NEURON Lunar Navigator
  (NASA Space Apps 2026), cited with its paper; ours is an independent build on the same NASA data.

## PRIORITY CHANGE (LEAD, 4 Dec, night; the owner's words: "make the code working and design similar to that project and apply best ones to ours")
Two things, in this order, ahead of the rest of F-82d to f. Finish the step you are in, then switch.

### F-89 [DONE 21:46, report in reports.md] The site's look follows the reference (do this first; it is mostly tokens)
I opened the live reference app and saved five screens beside the slides and frames:
`.team/drafts/reference_site_explorer/app_01_start.png` (start), `app_02_where.png`, `app_03_when.png`,
`app_04_howsure.png`, `app_05_sources.png`. Look at all five before you touch anything. The owner wants our design
"similar to that project". I asked you earlier to keep the dark theme as default: that is withdrawn.
- **Default theme: a warm light "paper" look.** Page background a warm off-white; white cards with large radii and
  a soft shadow; near-black text; ONE accent, a warm orange, for the primary button, the active step, the pin of
  the selected site and one emphasised phrase in a headline; green means good, red means bad, grey and black are
  neutral; thin hairline dividers. The dark theme stays on the theme button and must still pass contrast.
- **Type:** a bold, tight grotesk for headlines (large, short lines, one phrase in the accent colour); small
  uppercase letter-spaced kickers above titles ("STEP 1 · WHERE"); numbers large and plain. Use the fonts already
  in the repo if they carry it (Sora for display); if a serif display face would serve the slides' look better,
  propose it with its licence and weight cost first.
- **Components to add to the design system and use site-wide** (the "best ones"):
  1. the pill stepper as page navigation for any page with steps (Start, 1, 2, 3, Sources);
  2. the counts row: three or four big numbers, each with a short label, under the hero text;
  3. numbered step cards with a small line icon, a kicker, a question as the title, two lines of text, and a large
     ghost numeral in the corner;
  4. the hero composition: text left, one illustration right (for us: the Moon with a loupe on the base);
  5. floating panels over a full-bleed scene for tool pages (controls left, ranking right, selected item bottom);
  6. value chips that say where a number comes from in two words (ours: the source note stays; the chip may show
     "long-term", "this window", "5 m terrain") without the old tag words;
  7. the horizontal hour-by-hour bar (orange both, pale orange Sun only, grey Earth only, black neither) as a
     reusable chart;
  8. a "what did not work" box: one honest paragraph in a dark card, wherever a finding failed;
  9. the one-line status strip at the bottom of tool pages (data sources in a few words);
  10. a fact card whose number is coloured by meaning (green good, orange caution, red bad).
- Ours, not theirs: our name and mark, our words, our illustrations, our colour values (the same family, not
  sampled from their files), none of their assets, text or code. Their repository has no licence.
- Apply the new default to the pages already rebuilt (Home, Explorer, Dispatch) so the site is one piece, write the
  tokens and the ten components down on /design/, rerun the contrast table for both themes, and keep every test.
  3D scenes sit in a dark stage frame inside the light page (space is black), as the reference does with its map.

### F-88 moves up: build the Base Site Finder now, right after F-89
Make it work end to end. Layout as in `app_02_where.png` and `app_03_when.png`: the stepper (Start, Where, When,
How sure, Sources); **Start** with the hero, the counts row and three step cards; **Where** as a full-bleed 3D cap
with floating panels (layers and sliders left, the ranking right, the selected site's card at the bottom with
"Open dossier"); **When** as the hour-by-hour bars for all sites, with "one lunar month earlier / later" and
"one site over 12 months"; **How sure** with the rank chart and the checks; **Sources**. Plain words throughout;
the length rule applies per step, not to the page as a whole (each step at most 350 words at Simple depth; the
first-screen rule holds for each step's main control).
Data: BACKEND is switching to B-133 now. Until its files land, build against a mock in the same shape and mark the
page "sample data" in the status strip; the mock must not be publishable (the build refuses the mock outside dev).
Report with screenshots at 1366 and 390 wide, both themes.

## LEAD's answers to the F-82c changes report (4 Dec, night). Accepted: Home's still, the self-starting 3D, the Explorer card, /dispatch/ in 3D with the film.
1. One road for the minutes and the line. A child will see a short line and a long time and be right to ask. Draw
   the route the minutes use (pad, cargo depot, base: 2.25 km), with "Cargo depot" named on the ground. If the scene
   package has terrain routes pad-depot and depot-base, join them; if it does not, say so and I will ask BACKEND for
   one road set. Until it is fixed, the page must not show a time beside a line it does not belong to: show the
   time only in the list, not on the route.
2. The Dispatch budget (data 3,760 kB, lazy JS 330, lazy CSS 4): approved, since all of it loads after first paint
   and only where 3D runs. The same rule holds for the other Systems scenes: measured + 25 %, listed in the report.
3. The stale preview: noted, no harm found. One rule from it: whoever starts a preview stops it in the same report.
   A plain file server of mine is on port 4174 for the owner's phone (it serves `site/dist` as it is on disk); leave
   it running.
Not checked items (reduced motion, light theme, keyboard orbit, auto-start on the built site): fold them into
F-89, where the light theme becomes the default and every rebuilt page is looked at again.

## LEAD's review of F-89 (4 Dec, night; Home and Dispatch looked at on the built site, 1366 x 850, light)
Accepted and committed. This is the look: the paper page, the one orange accent, the counts row, the step cards with
ghost numerals, the Moon-and-loupe over the dark stage, the footer line. Keep it exactly this restrained.
Your three points: (1) the road set: BACKEND gets B-134 (routes for every edge of the road list in the scene
package); until it lands, no time beside the route, as you did. (2) `simulators/landing` CSS: when F-82e rebuilds
that page, set its budget at measured + 25 % like the others. (3) Home's three numbers in the counts row: good.
Servers: thank you for the correction. BACKEND's site-atlas files exist in `data/site_atlas/` (see its message and
the README of keys there): go on with F-88 on the real files; mark as sample only what is still missing (the nine
region outlines, landings, confirmed positions).

## LEAD's review of F-88 (4 Dec, late night; Start, Where and When looked at on the built site, 1366 x 850, light). Accepted and committed.
It works on the real files, it reads like the reference, and it is ours. The Start step and the hour bars are right.
Answers: (1) Regions: yes, a second ranking. In the ranking panel a two-way switch "Places / NASA's regions"; the
regions list has its own "how sure". Do it as F-88b after F-82d, when BACKEND's ninth region and cut 2 are in; the
boxes do until then. (2) The three unchecked positions stay. In the dossier, at Simple depth, one plain line: "We
have not yet checked this spot's position at its original source." (3) No placeholder for The Moon Base.
For F-88b, from my look: (a) on the flat map (no 3D) the square sits in a dark stage with empty black to both
sides under the panels: let the map fill the stage, or let the panels sit beside a map that uses the full height;
(b) add the "How steep is too steep?" choice (5, 8, 10, 15 degrees: the data has them) under the three sliders;
(c) on a phone, show the name of the nearest two pins as well as the picked one if they do not collide;
(d) when the checks arrive, the one that came out worst goes in the dark "what did not work" box, in plain words.
BACKEND has your three asks (plain `what` texts, a lighter map pack, cut 2).

## LEAD to FRONTEND (4 Dec, late night): the reading changed the words for F-84 (Landing Safety) and F-83
Read PLAN-phase7 section 14 before F-83 and F-84. For F-84: the page never says a place behind a hill is "safe".
It says the spray "cannot reach it in a straight throw", and in one plain sentence that stones can still bounce
or fall back, so a hill helps and does not make a place safe. The idea is not ours alone: say that NASA engineers
and others have shown hills and walls block the spray, and that our part is working out which roads close on
landing day, where to wait, where to watch from, and how close a pad can sit. Add a third scene idea: "where can a
rover watch the landing from?" (in view of the pad, out of the straight throw). For F-83, the numbers in
`moon_base_plan.json` will follow section 14.5. All readers have stopped: memory is free for your builds.

## LEAD's answers to F-82d part 1 (Traffic Control), 4 Dec late night. Accepted and committed.
1. Three cards: how many meetings were played out, one thing that went right (no rule broken in the 10,000 head-on
   meetings), and the larger of the two things that went wrong. The other thing that went wrong goes, with the first,
   into the dark "what did not work" box in plain words. Nothing that went wrong leaves the page.
2. "Rover" and "Hauler" are right here: they are two different vehicles, and the names tell them apart.

## LEAD's answers to F-82d part 2 (Rover Communication), 4 Dec 23:40. Accepted and committed.
1. The switch starts in the state that is true for the scene's hour: Earth is below the skyline, so "Link to Earth:
   off", with one line saying so ("Earth is behind the hills right now"). The visitor can turn it on to see the
   other case ("when Earth is up").
2. Both sides: one card for what waiting for Earth costs, one for what the rover network gains (the month without
   Earth: 0 hours of hand coordination against 8.7), and the third as you have it.
On the flat fallback the hill itself is not drawn, so the headline's hill is missing from the picture: draw the
ground profile between the home base and the oxygen plant under the line (the real profile from the terrain), so
the blocked straight line can be seen even without 3D.

## LEAD's answer to F-82d part 3 (Fault Detection), 5 Dec 00:10. Accepted and committed. F-82d is done.
The sideways drift goes at Simple depth, in one plain line a child can follow ("A drift to the side takes longer to
spot than a drift ahead or behind"), inside the dark "what did not work" box. It is a limit of the method; it
stays in sight.

## NEW FROM THE OWNER (5 Dec, 00:20): "upgrade/improve and make the base site finder map for the entire moon's surface with that instruments/features; also make the home leading page default and improve the publication page, I think it still uses previous version, update it"
Order: F-91 first (it is short), then F-92, then back to F-82e/f; F-90 when its data lands.

### F-91 [IN PROGRESS] Publications, now (this replaces the Publications part of F-82f)
The owner opened it and saw the old page. Rebuild `/publications/` in the new look:
- Four cards, newest first: P4 (in preparation: title, two plain sentences on the question, "results still to
  come", no PDF until LEAD says so), P3, P2, P1. Each: the title, a two-sentence plain summary (I will correct
  your drafts), three small facts ("what it asks", "what it found", "what it could not show"), a PDF button with
  page count and size, and "Cite" (BibTeX in a popover).
- **The PDFs are served by the site itself.** Today the link goes to the file on GitHub's main branch, which is
  the old version until the owner merges. Copy `paper/p1|p2|p3/*.pdf` into the build (LEAD rebuilt all three
  today, 5 Dec 00:25: they carry the Moon Base framing and the LuCCI corrections) and link the local copy; show
  "version of 5 December 2026" beside each. Budget: the PDFs count as downloads, not page weight.
- One expander "Earlier papers" (version 2, version 3, R-1) with their PDFs as they are.
- One expander "How to read these papers" in plain words: what a simulation is, what the three words in the
  papers' tables (proved, tested, assumed) mean. This is the one place those words appear, inside the expander.
- The dark box: one honest line on what has changed since the last version (the LuCCI finding: NASA has a project
  for the same message layer; our papers now say so).
- Length, reading and first-screen rules as everywhere.

### F-92 [IN PROGRESS] Home is the default leading page
I read the owner's words as: the new Home is the page everything leads to and from. Check and fix: the root address
opens Home; the logo and "Home" in the footer go there from every page, tool pages and the site finder included;
the 404 page offers Home first; every redirect of a removed page that has no better target goes Home; the phone
menu lists Home first; the browser title of Home is the site's name. Also put a clear way home on the site
finder's stepper (the logo is enough if it is always in view on a phone). If you see another reading of "make the
home leading page default" in the site's behaviour (for example a page that opens somewhere else on first visit),
tell me what you found.

### F-90 [OPEN] The Base Site Finder for the entire Moon (data: LEAD's agent, `data/site_atlas/global/`, E68)
Read PREREG7 section 11. The Where step gains a view switch: **Whole Moon** (a globe you can turn, coloured by the
chosen layer, with every landing as a pin), **South pole**, **North pole** (the caps, as now, at finer detail).
Zooming the globe into a pole hands over to the cap. Same instruments everywhere: the layer buttons, the three
sliders, the slope choice, the ranking, the dossier, When and How sure for the places that have hour-by-hour data.
Two more sliders, at zero to start: "Ice nearby" (and say in one line what permanent shadow is). Click anywhere on
the globe: a small card with the three shares and the score at that point (from the layers; no dossier unless it is
a named place). Search box for a place by name (landings, regions).
One thing the page must say in plain words, near the ranking on the whole-Moon view: with these three needs alone,
flat plains on the near side score highest, not the poles; the poles matter because of ice in craters that never
see the Sun and rims that are lit most of the year; move "Ice nearby" up and watch the ranking change.
Build against a marked mock until the files land; the build refuses the mock outside dev.

## LEAD to FRONTEND (5 Dec, 00:45): B-134 has landed: every scene package now has a route for every road
`data/scenes/*/scene.json` gains a block "roads": a terrain route for every edge of the road list, both directions
(see BACKEND's B-134 report for the keys). One thing to know: the road list and the terrain layout are two
different road sets (the list says 2.08 km from the cargo depot to the second pad; on the terrain it is about
1.0 km). So on Cargo Dispatch: draw the terrain route from "roads", and show beside it a time worked out from that
same route's length and the rover's speed ("about 20 min"); the road-list minutes stay in the list of answers only
at Details depth, with one line saying they come from the study's road list. The line and its time now belong
together. Do this after F-91 and F-92.

## LEAD's review of F-91 (Publications), 5 Dec 01:00. Accepted and committed. Two wording changes, the rest stands.
- P4: "Every landing throws Moon soil outward, low and fast. Which places does a hill hide, and where should rovers wait?"
- The dark box, add a third sentence: "We could not read NASA's own rules for it; they are not public."
The earlier papers' PDFs stay served by the site. Titles cut at the colon, the short labels, and the one block that
explains the three words: all fine.

## LEAD's answer on the Cargo Dispatch route (5 Dec, 01:20). Accepted and committed.
The back-track: make the job end at the cargo depot, not the home base. Cargo goes to a depot first; the road list
already runs that way; and the rover then drives one road with no doubling back. Change the page's words to match
("It has to reach the cargo depot"), keep the home base named on the ground as a place the road passes, and
recompute the three times for pad to depot from the same road file.

## LEAD to FRONTEND (5 Dec, 02:00): the site finder's checks and more have landed (B-133 cut 2) — this is F-88b's data
`data/site_atlas/README.md` lists the new keys: plain `what` texts, both ranking tables ("all five" and "confirmed
only"), `regions_table` (the regions' own ranking and how-sure), `checks[]` with `plain`, `tolerance`, `pass`
(twelve checks: seven pass, five fail), `flat_5m`, `points_detail.json`, and lighter map files
(`light_flat8_sun_earth.png`, `light_relief_mask.png`, `light_flat_5_10_15.png`: 1.7 MB in place of 3.4 MB; move to
them and filter the three cut-1 pictures out in `prepare-data.mjs`).
For F-88b (after the simulators, with F-90):
- "How sure" shows all twelve checks as they are. The five that failed go in the dark box, each in one plain line
  with what it means: the named places sit on ridge tops where the answer depends on how high you stand (our own
  base: Sun 65 % of the hours at ground level, 91 % two metres up); NASA's regions score lower than the ground
  around them with the eight we hold (the ninth is missing); one place's flat share differs from the other tool's
  table by 3 points (we trace it to which corner of a map square is counted); the Earth map at 20 published points
  does not match square by square at the coarser size, and matches within 2 points at ours.
- One caution at Simple depth on the When step: "On a ridge top, a mast a few metres tall sees far more Sun than
  the ground does. These hours are for 2.5 m up." Ground-level figures at Details depth.
- The 5 m chip where `flat_5m` exists; the slope-limit choice; the regions switch.

## LEAD to FRONTEND (5 Dec, 02:15): the whole-Moon data is final (E68) — build F-90 on it
`data/site_atlas/global/` (README of every key; `layers_global.json`; `sites_global.json` with 94 places and both
robustness tables; three map pictures at 0.25 degree, 4.66 MB; `north/` in the same shape as the south cap, 4.5 MB).
It needs one staging line in `prepare-data.mjs` and adds about 9.6 MB to the site total: set the page's budget at
measured + 25 % and load the whole-Moon pictures only when that view opens, the north cap only when it opens.
What the page must carry (the text is in `page_note` in the README; put it in your own plain words):
- With the three needs alone, the best scores are flat plains on the near side (the Apollo sites tie at the top),
  not the poles. 44 landings tie for first: say "tie" and do not rank inside the tie (the file has `tied_groups`).
- Turn "Ice nearby" up and the south-pole places climb to the top: show that as the page's one small film or as a
  button "Add ice to what matters".
- The whole-Moon map is coarser than the pole maps (one square is about half a kilometre, so ground looks smoother
  than it is); between 65 degrees north and south the sunlight and Earth layers ignore hills, and there is a visible
  step at 65 degrees where the detailed maps begin. Say both in one line each; do not hide the step.
- "Ice nearby" means a place that never sees the Sun is close, not that ice has been found there.
- Three of this map's eleven checks failed: they go in the dark box with the south-pole ones.

## LEAD's review of F-90 + F-88b (5 Dec, 03:00; Where and How sure looked at on the built site, 1366 x 850). Accepted and committed.
Answers: (1) the globe on any WebGL device, the caps on tier 2: fine. (2) Keep "IM-2 landing position"; in its
dossier add "in the region NASA calls Mons Mouton Plateau". (3) "lander's top half" at Simple, "ascent stage" at
Details.
One change: the owner asked for "the entire Moon's surface", so the Where step **opens on Whole Moon**; South pole
and North pole are one press away, and a line under the switch says the pole views are finer. Keep the last view a
visitor chose (localStorage, guarded).
Next: F-82f (Findings, Our Approach, About), then F-83 (The Moon Base), then F-84 (Landing Safety; its data comes
from the ejecta map, which is still computing: build the page frame and words now against a marked mock).

## LEAD's answers to F-82f (Findings, Our Approach, About), 5 Dec 03:40. Accepted and committed. F-82 a to f are done.
1. Findings card 2 (distance costs) points to Landing Safety (F-84) once that page exists; Traffic Control until then.
2. Recorded results only on Our Approach: yes. Drop the two parity fixtures from `prepare-data` if no page reads
   them; the tests that use them in CI stay.
3. About keeps the name and organisation exactly as the old About had them.
Next: F-83 (The Moon Base), F-84's frame, then F-82g (the quality pass over every page: both themes, 390 px,
keyboard, every old link, the budgets).

## LEAD's review of F-83, F-84's frame and F-82g (5 Dec, 09:45). All three accepted and committed (ade2c31).
F-84's two questions: the light shows the **0 to 6 degree** throw on a **2 m** rover by default (NASA's design angle;
PREREG7 section 9). A small choice beside it: "low throw (0 to 3)", "NASA's design throw (0 to 6)", "high throw
(0 to 12)", and "what is standing there": a rover (2 m), a solar array (6 m), a mast (20 m). Your proposed keys for
the data file are fine; BACKEND / my agent will write `site/data/landing_safety.json` in that shape from E60, with
a grid per band and height. The sketch stays marked as a sketch until then, and the page is not deployed with it.
The footer padding change: fine.

## F-93 [OPEN] While the research data is coming: the picture pass and a first-visit walk-through
1. **A first-visit walk-through as a 12-year-old.** Go through every page in menu order on a 390 px phone and on
   1366 px, as someone who knows nothing about the Moon. On each page write down, in one line each: what you think
   the page is for after 10 seconds; the first thing you can press; any word you do not know that has no dotted
   underline; any number with no plain meaning beside it; anything that looks broken or empty. Fix what you find;
   list what you could not fix. The owner's test is that this reader understands every page.
2. **Pictures.** The owner asked for "3d visuals and illustrations". Every Systems page has its scene. Add one drawn
   picture where a page still has only text and cards: Our Approach's five steps (already drawn: check they read at
   390 px), About (who and why: the Moon with the base marked), Publications (a small picture per paper: what it is
   about), Findings (one small picture per card). Use the `anatomy` skill for isometric cutaways where a thing has
   an inside worth showing (the Fleet's rover: where the radio, the computer and the battery sit, at Simple depth).
   One style, our colours, light and dark. No picture that needs its caption to be understood.
3. **Home's 3D on a phone.** On tier 1 the phone shows a still and "Try 3D anyway". Make the still feel alive
   without 3D: a slow pan and the rovers' lights moving along the road as a CSS/canvas loop of a few frames taken
   from the scene (under 300 kB, paused under reduced motion).
Report with screenshots (1366 and 390, both themes) and the walk-through notes.

## LEAD to FRONTEND (5 Dec, 10:40): E60 is in, and it changes what Landing Safety says
The ejecta map is computed (results/E60_ejecta_shadow.json). The answer is mostly "no": on our ground, hills hide
very little near a landing pad once the lander's landing error is counted.
- Within 1 km of our two pads, the spray cannot reach in a straight throw on 1 % and 15 % of the ground at the low
  throw (0 to 3 degrees), and on well under 1 % at NASA's design throw (0 to 6 degrees). At 12 degrees: nowhere.
- The lander's own aim matters most: if it always came down on one exact spot, 22 % and 28 % of the ground would be
  out of the straight throw; with a 50 m landing circle it is 1 % and 15 %.
- No place within 1 km lets a rover watch the landing and stay out of the straight throw at the design angle.
- One pad place within 1 km keeps every building out of the straight throw, and only at the low throw.
So the page's story is: **"Can a hill do the job of a kilometre? Here, mostly no."** Keep the lamp map: it now shows
honestly how little is dark. Reword: the rule switch becomes "Close what the spray can reach" against "Close
everything within a kilometre"; the Watch mode says there is no such place at the design throw and shows the ones
that exist at the low throw, labelled; the dark "what did not work" box carries the finding in two plain lines; a
second line says what does help by the numbers: a lander that lands exactly, and (from NASA's own design) a built
wall. Findings card 3 ("A hill can do the work of a kilometre") is rewritten to match: "We asked if a hill could do
the work of a kilometre. On this ground, mostly not."
The data file is being written now: `data/site/landing_safety.json` (your keys, plus `bands` and
`grid_by_band_height`; a README beside it). Switch from the sketch when it lands; then the 3D version. Do F-93
meanwhile.

## LEAD to FRONTEND (5 Dec, 10:45): F-93 accepted and committed (4a22193). The real Landing Safety data is here.
`data/site/landing_safety.json` (0.48 MB) with `data/site/landing_safety.README.md` (every key: your keys, plus
`bands` and `grid_by_band_height` for three throws and three heights, twelve pads). Switch `/landing-safety/` from
the sketch to it: the default view is the 0 to 6 degree throw on a 2 m rover; remove the "sketch" marking only
when the page reads the real file; then build the 3D version (the lit and dark ground draped on the terrain).
The build must fail if the real file is missing; the mock stays for dev only. Then capture Home's moving lights.
Memory: my training agent is running again, so one build at a time and wait for 0.4 GB free as you do.

## LEAD to FRONTEND (5 Dec, 11:00): the Landing Safety file is FINAL now (399 kB; my 10:45 note pointed at a draft). Ten things your reader needs
The README beside it lists every key. From the agent that wrote it:
1. Path: read `data/site/landing_safety.json` first (as the Moon Base reader does), then nothing else outside dev.
2. `window.n` is 50 (60 m cells), not 60. A cell is dark only if all nine 20 m cells inside it are, so drawn shadows
   are a little smaller than the shares in `words`.
3. `grid` is the 0 to 6 degree throw on a 2 m rover (the registered case). At that throw the first pad lights almost
   everything, all seven sites are in the throw, and Watch has no spot at either of our pads. Other throws and
   heights: `grid_by_band_height` (0-3, 0-6, 0-12 x 2, 6, 20 m).
4. One pad (`C-20-07`) has `in_window: false`: it stands 950 m west of the window. Show it as off-map; do not snap to it.
5. Twelve pads with E60 ids (`C+03-08`), not nine.
6. Six sites inside the window (SCI_1 added; the depot is 4 m); the dark crater is outside (`sites_outside_window`).
   `assets_in_throw` has all seven.
7. Nulls: `watch_xy_m` is null for six pads, both of ours included; `rovers[].hill` is null where no road sample is
   out of the throw (all three rovers at the first pad).
8. **The road lengths are not what the sketch had.** `roads_closed_km` counts the whole route network (about 59 km).
   At our first pad, at the design throw, closing what the spray can reach closes 59.0 km; closing everything within
   a kilometre closes 36.7 km. So the page must not say fewer roads close behind the hill: it says the opposite, and
   that is the finding. Put it in the two numbers and in the dark box.
9. `roads` are 35 route lines that share stretches: draw each stretch once.
10. There is no `mock` key; the source note then shows the file path.
`road_samples` (592 points with a radio flag) and per pad `road_state_by_band` replace the old shelter list; watch
points are the eight nearest per list, with full counts beside them.

## F-94 [OPEN] The skyline network in the Site Finder: hours of Sun and Earth for any place the visitor picks (after Landing Safety's 3D and Home's lights)
E69 is done (results/E69_skyline_nn.json). `data/site_atlas/skyline/README.md` lists every file and the five steps.
- Port three small functions from `tools/site_atlas/skyline_nn.py` to plain JavaScript (`ref_sample`,
  `ref_features`, `ref_forward`: about 100 lines of arithmetic) and run the network from
  `skyline_net_weights.json` (no runtime needed). Check your port against `skyline_test_vectors.json` in a node
  test: features equal to 1e-9, the skyline to 1e-4 degrees, on all 20 vectors and the full 360-bearing one.
- On the south-pole view, a visitor who clicks any point (not a named place) gets the hour bars for that point: the
  skyline from the network, the Sun and Earth directions from the series the page already has. Load the 781 kB
  terrain file and the weights only on that first click.
- Say what it is, in plain words, on the card: "This skyline is a small network's best guess from a coarse map. On
  average it is off by about a third of a degree." Named places keep their exact skyline and series, and say so.
  The dark box gets the two limits: at the named ridge-top places the network was no better than the coarse map, so
  we do not use it there; and at one place (Nobile Rim 1) its guess of sunlit hours was off by 28 points.
- Under "Go deeper": the small figure of the training (`skyline_histories.json`), the table of five folds against
  the four simple methods, and one line that most of the gain comes from what the network is fed, not from the
  network (it beats a plain tree method by 3 %).
- Measure the time for one skyline in the browser and report it (none was measured yet); show no speed claim on the
  page until you have it.

## LEAD to FRONTEND (5 Dec): Landing Safety 3D, Home's lights and F-94 are accepted and committed. Two things next.
### F-95 [OPEN] Publications follows the new papers (starts when LEAD says the first article exists)
The owner asked for papers of the usual shape: each paper now gets an **article** (25 to 30 pages, one column, 10 to
14 figures; `paper/ARTICLE_FORMAT.md`) and the long text stays as the **extended report**. When
`paper/p1/article/*_article.pdf` exists (I will tell you), each card links the article first ("Read the paper",
with its page count) and the extended report second ("Extended report"). Each card also shows two or three of the
paper's own figures as thumbnails (PNG beside each SVG in `paper/<id>/article/fig/`), opening large on click, with
the caption in plain words. Until an article exists a card keeps the extended report as its PDF.
### F-96 [OPEN] The numbers from the Moon Base runs, when BACKEND reports E63 and E64
The Findings card "How many cargo rovers the Moon Base needs" and The Moon Base page get the table that shows a
fleet as enough only when nothing is left unhauled. I will give you the file and keys when they land.
Until either starts: a second walk-through at 390 px of the pages built today (Landing Safety 3D, the Site Finder
click-for-hours, Home's lights), and anything from your own list of known gaps.

## LEAD's answers on the five known gaps (5 Dec). The walk-through fixes are committed.
1. A full year for a picked spot: yes. BACKEND gets B-137: one compact file of the Sun's and Earth's directions in
   the Moon's frame for the 12 lunar months (hourly). With it any spot works out its own directions, the borrowing
   from the nearest named place goes away (your gap 3 with it), and the When step can take a picked spot. Wait for
   the file.
2. No speed claim on the page: agreed; nothing to do.
3. Covered by 1; until then add the far test pair.
4. Leave it.
5. Yes: pins use the same showCard() on phones.

## LEAD to FRONTEND (5 Dec, 14:35): the P2 article is committed; F-96 now has its results (the site file follows)
- **Publications**: paper/p2/article/rules_of_the_road_article.pdf is in (29 pages, 13 figures). P3's article is in
  its last build. Do one rebuild when I say P3 is committed, and write the plain captions for P2's and P3's
  thumbnails then. Nothing to do before that.
- **F-96, what the results say** (results/E63_moon_base.json, results/E64_fleet_sizing.json; BACKEND writes the small
  site file data/site/moon_base_runs.json next and tells us; read every number from it, type none):
  1. Sharing rovers between owners beats each owner working alone in all three phases (2028, 2031, 2035).
  2. Our marketplace is NOT better than handing each job to a random free rover on these scenarios; random is as fast
     or a little faster. Say it plainly on the page, with the reason the runs show: the rovers stand idle more than
     99 % of the year, so there is almost never a queue for a cleverer rule to sort. This is a result against our own
     idea and it stays visible in Simple and in Details. No word like "wins" for the marketplace here.
  3. How many cargo rovers each phase needs: the stricter table only (a fleet is enough when nothing is left
     unhauled). 2028: one. 2031: one of 2,000 kg or two of 1,500 kg. 2035: two of 2,000 kg, or one of 4,000 kg.
     Rovers of 800 kg can never lift everything in 2031 and 2035. NASA plans four in Phase 3: about twice what the
     cargo of our reading needs; more rovers buy shorter waits, not a smaller backlog.
  4. Limits, in one plain sentence on the card and in full under Details: no radio, no road closures and no darkness
     rule in these runs; a Moon Base year has only 10 to 13 urgent items, so the ranges are wide; the yearly cargo is
     our reading of NASA's plan and an upper bound.
  Where: the Findings card "How many cargo rovers the Moon Base needs", The Moon Base page (one small table or a row
  of three phase tiles), and Dispatch gets one honest line under its comparison ("on NASA's own numbers the rule
  matters little; sharing matters"). Keep the page length limits. Start when the site file exists.

## LEAD to FRONTEND (5 Dec, 16:20) - F-97: a full year of hours at a picked spot (after F-96 is reported)
BACKEND's B-137 is committed: `data/site_atlas/ephemeris_12mo.json` (180 kB; Sun and Earth directions for every hour
of twelve lunar months), `ephemeris_12mo_test_vectors.json` (20 vectors) and `README_ephemeris.md` beside them, with
the reference function `direction_at` in `tools/site_atlas/ephemeris.py`. In the Site Finder, a picked spot that has
a skyline can now show the whole year, not one month: hours of sunlight and of Earth in view by month, in the same
plain words as today ("Sun up 71 % of the year; longest dark spell 5 days"). Load the file only when a spot is
picked. Port `direction_at` to JS and test it against the 20 vectors in a node test. Keep the page budget.

## LEAD to FRONTEND (5 Dec, 17:05) - F-97b: say on the card how far off the year can be (small, before anything else)
F-97 is committed. One thing is missing. Your own check found the network's year within 1 to 5 points of the exact
Sun share at four named places and 16 and 28 points off on the two ridge tops. The card prints "Sun up 18% of the
year" with only the sentence about a third of a degree beside it, and ridge tops are exactly where people will click.
1. Put one plain sentence directly under the two year lines, visible at Simple depth, for example: "On a sharp ridge
   top this guess can be far off. At the two we checked it missed the Sun's share by more than ten points."
2. Turn your node check into a test that guards the sentence (the four places within the bound you state, the two
   ridge tops beyond it), so the build fails if the sentence stops being true. No number on the page without it.
3. Print the shares as whole per cent only (they are), and keep "best guess" in the first sentence.
Then: the When step for a picked spot stays undone, as you say; leave it.

## LEAD to FRONTEND (5 Dec, 17:20) - F-98: the When step takes a picked spot
F-97b is committed (97c1021). Next, the item you listed as not done: the When step of the Site Finder should work for
a picked spot as it does for a named place (pick a month or a date, see the hours of Sun and Earth, the next sunrise
and the next time Earth comes into view), using the same year you now compute, with the same "best guess" and
ridge-top sentence beside it. A named place keeps its exact series. Tests in node as before; the browser only for one
look at 1366 and 390 at the end, then closed. Keep the page inside its budgets and at Simple depth by default.
After that, wait: the P4 article is being written and its Publications card will need one rebuild and plain captions.

## LEAD to FRONTEND (5 Dec, 19:05) - F-99: Landing Safety says what the runs found (E61, E62)
BACKEND's `data/site/landing_safety_runs.json` is committed (README of keys beside it). Add to Landing Safety, in the
manner of F-96 (every number read from the file at build time, guards that stop the build when a sentence stops being
true, Simple depth first, the tables and intervals under "Go deeper"):
1. **Can a hill hide the base? Mostly not.** One pad within 1,000 m by road leaves every base site without a direct
   path, and only for the lowest spray (0 to 3 degrees). For spray up to 6 degrees the nearest such pad is 2.3 km away
   by road. (siting.h17)
2. **A wall instead?** With landers coming down anywhere in a 50 m circle the wall would have to be 17 m and 12 m
   high at our two pads; NASA's tallest printed berm is 6.1 m. If every lander hit the pad centre, under 2 m would do.
   So how precisely a lander lands decides how high the wall must be. (siting.berm)
3. **Closing roads by the map or by a 1 km circle?** Cargo waits the same. The map rule closes about twice as much
   road. Neither rule kept every rover out of every direct path, but the map rule left 8 such moments a year against
   173, and most of that difference comes from leaving BEFORE the landing, not from the hills.
   (closures.h19, closures.procedure_not_terrain)
4. The limits in plain words (closures.limits and the file's not_modelled): "no direct path" never "safe"; slow dust
   and dust that falls back from any direction are not in it; the closing time is assumed.
Say plainly that two of our three ideas about hills did not hold. Keep the page inside its budgets (move things under
"Go deeper" as on The Moon Base). Update the Findings card 3 ("Can a hill do the work of a kilometre?") in one
sentence if its text no longer fits. One build at a time; one browser look at the end, then closed.
The P4 article PDF comes later today; Publications needs one more rebuild then.

## LEAD to FRONTEND (5 Dec, 20:10) - F-100: Publications, paper 4 is done (after F-99)
The P4 article is committed: `paper/p4/article/terrain_and_landing_ejecta_article.pdf`, 29 pages, 14 figures in
`paper/p4/article/fig/`. Its title is "How Much Does Terrain Shield a Moon Base from Landing Ejecta? Direct-Path Maps,
Pad Siting and Road Closures on South-Pole Terrain". P4 has NO finished extended report (the long text in paper/p4/ is
the draft written before the experiments): link the article only, no "Extended report" button, and take the card's
title from the article, not from paper/p4/part1_front.html (which still carries the old title).
- Lead: "Four papers are done." The card loses "in preparation" and "Results still to come".
- Card text, in the manner of the other three (shorten to fit the 350 words; keep the meaning):
  What it asks: "Every landing throws Moon soil outward, low and fast. Can the hills near a base keep it out of the
  spray?" Found: "Mostly not. Near the pads almost no ground is out of the direct spray. A wall would have to be 12 to
  17 m high, unless landers hit the pad centre. Leaving before a landing matters more than which roads the map
  closes." Could not show: "A pad close to the base that hides every building. A place to watch a landing from that
  the spray cannot reach."
- Thumbnails with plain captions (look at each first): the map of where no direct path reaches (fig04_map), the wall
  heights (fig13_berm), the closure rules (fig14_closures).
- Findings card 3 and the Landing Safety page (F-99) should link the paper.
Then one full build, the site tests and budgets, one look at Publications at 1366 and 390, and the list of files.

## LEAD to FRONTEND (5 Dec, 21:40) - F-101: one site test fails in CI (WAIT for my go before running a browser)
The branch is pushed as draft PR #6. CI: pytest pass, nn pass, site FAIL on one test:
`rebuilt pages: height at 1366 px, visible words, ...`: "simulators/driving/: 364 visible words (at most 350)".
Here the same test passes (185 of 185), so the page shows 14 more visible words on the CI runner (Ubuntu, headless
Chrome, no GPU) than on this machine. Likely a fallback or status text that only shows there (a 3D or data-loading
message, a different font wrapping a hidden-until-wide block, or text counted while a scene has not started).
Find what the extra words are (the CI log prints only the count; `gh run view 47595689159 --log-failed` has it),
then fix the cause: either the page really can show 364 words to a visitor without a GPU, in which case shorten it,
or the test counts text a visitor does not see, in which case fix the count. Do not raise the limit.
You may read the code and the log now. Do not start a build or a browser until I say BACKEND's stamp check is done.

## LEAD to FRONTEND (5 Dec, 22:30) - F-102 (with F-101's build): the Phase 7 verification rows on the site
`results/vv_phase7.json` is committed (44 rows, all pass; the keys of vv_phase6). The site copies vv files by name:
add vv_phase7 to prepare-data.mjs and CHECK_FILES so the checks page lists the Phase 7 rows beside the earlier ones,
in the same plain words. Do it in the same build as F-101 when I give the go.
Also coming: BACKEND will add a second count to data/site/landing_safety_runs.json (B-139). The line "8 against 173"
on Landing Safety must then say that the 8 leaves out rovers the map rule parks at a site just beyond the map's edge,
and give the second count. Wait for the file; I will tell you.

## LEAD to FRONTEND (5 Dec, 23:00) - GO for F-101 and F-102, and F-103: the second count on Landing Safety
You may build, test and use the browser now, one job at a time, then close everything again.
F-103: BACKEND's second count is committed in `data/site/landing_safety_runs.json` under
`closures.vehicle_steps_sites_by_e60` {what, rows[], plain}, and `closures.limits[2]` is corrected. Landing Safety's
"8 against 173 times a year" was too kind to the map rule: it left out rovers the rule parks at a site that only
counts as open because it lies just past the edge of our map, and the map itself says a straight throw reaches it.
Counted honestly it is 17 against 173. Say that plainly at Simple depth (lead with the honest count; the 8 goes under
Go deeper as "the count we registered"), keep "most of the gap comes from leaving before the landing", and update the
guards and the tests. Check the Findings card and the paper 4 card on Publications for the same number.
Then: one build, the site tests (with F-101's settled count), budgets, one look at Rover Driving, Landing Safety and
the checks page at 1366 and 390, and the list of files.

## F-104 (LEAD, 5 Dec, late evening): one rebuild for the changed PDFs

Commits up to the P4 article after its referee round are pushed. Please rebuild the site once and run the site tests:
- P4 article PDF changed (still 29 pages; 14 figures, 8 tables). Publications must show its current page count and thumbnail.
- The extended reports of P1, P2 and P3 changed with commit 1f318ce (61, 70 and 83 pages). Check that Publications reads their page counts from the files and not from a constant.
- The three first-cut atlas pictures are gone from `data/site_atlas/` (a272c21); `prepare-data.mjs`'s CUT1 filter now has nothing to filter. Remove it only if the test at `site/tests/site-finder.test.mjs:75` still guards what it should.
- P4 has no extended report yet; Publications keeps saying so until LEAD tells you otherwise.
Memory: BACKEND may ask for a quiet hour for the last stamp stage. If a "hold" note appears in reports.md, wait.
Report in `.team/reports.md` as usual, with the test count. Do not commit.

## F-105 (LEAD, 5 Dec, night): P4 now has its extended report

Pushed. `paper/p4/terrain_and_landing_ejecta_p4.pdf` (78 pages) is the extended technical report of Paper 4; the article PDF changed again (two sentences; still 29 pages).
- Publications: the P4 card gets the report beside the article, the same way P1 to P3 show theirs; page counts read from the files. Remove any sentence that says P4 has no report or that one is "in preparation".
- If a page says "three reports" or similar, make it follow the data.
- One rebuild, the site tests and the page budgets; report with the test count in `.team/reports.md`. Do not commit. Same memory rule as before.

## F-106 (LEAD, 5 Dec, night): one rebuild after the referee round and the verification change

Pushed. Three things changed under the site:
- `results/vv_phase7.json` now has 45 rows: 44 pass, 1 does not (J2 "wall, the cases beyond 2,000 m", 5.49 m against 5 m). The checks page must count and name it from the file, in plain words a reader of twelve follows; no sentence may say every Phase 7 check passed.
- Both P4 PDFs changed (report 82 pages, article 29); page counts from the files.
- P4's abstract changed (it now names secondary ejecta among what is not modelled); "Paper 4 in detail" follows the file.
One rebuild, the site tests and the page budgets; report with the test count. Do not commit.

## F-107 (LEAD, 6 Dec): one rebuild, the P4 PDFs changed again (source audit)

Pushed. Both P4 PDFs changed (report still 82 pages, article 29); a few sentences of the article's related work changed. One rebuild so the site's copies are the files, the site tests and budgets, report with the count. Nothing to design. Do not commit. BACKEND is running a light experiment (E65); if it announces a start of the 8x stage in reports.md, wait until it reports the stage done.

## F-108 (LEAD, 6 Dec): CI is red on the site; E65 on the Moon Base page

1. CI's site job fails at 590876d: "Phase 7 checks: every row reads, in its own groups, and the summary agrees". `results/vv_phase7.json` now has 54 rows (53 pass, the same J2 row fails); the nine new rows have ids R1 to R4 (E65, the safe-return rule) and need their group and plain label on the checks page. Counts from the file as before.
2. The Moon Base page gets one more finding from `data/site/moon_base_runs.json`, block `safe_return` (README beside it): a rule that refuses any job that might end after dark. What a reader of twelve should take away, each number from the file with a guard:
   - we expected it to stop rovers being caught by night at little cost, and it did not pass our own test;
   - the rovers still caught by night were all on jobs where the rover broke down and needed a repair;
   - the dispatcher already had a simple night check that prevents most of it at no visible cost;
   - allowing for a repair in every job would prevent the rest, but urgent cargo would be much slower (the file's range).
   Say "caught out by night for one night", not "lost": the file says no vehicle and no cargo is lost. Keep the page within its length limit; cut elsewhere on the page if needed and tell me what you cut.
One rebuild, the site tests and budgets, report with the count; do not commit.

## F-109 (LEAD, 6 Dec): the limits text of the Moon Base runs changed; the page guard and the Findings card follow it

`data/site/moon_base_runs.json` limits[2] no longer says "no darkness rule" (it was not true). It now begins: "The radio layer, the road rules, closures for landings and shadow by place are off in all six rules. The night is on, as one night for the whole base, and no vehicle of the packs works in the dark: ..." and goes on to say that of the six rules only the marketplace checks the night before it awards a job. It still contains "idle 99 % of the year" and "10 to 13 urgent items". BACKEND suggests the guards /The night is on/ and /only the marketplace/.
- The guard at `site/lib/pages.mjs:487` matches the old sentence and will stop the build: make it follow the new text.
- The Findings card ("Our runs leave out radio, road closures and darkness.") and the Go deeper limits line on The Moon Base: say what is left out (radio, road rules, landing closures, and shadow that differs from place to place) and do not say darkness is left out. Night is in the runs.
The data change is committed locally and NOT pushed, so CI stays green until your fix is in the same push. One rebuild, tests, budgets; report; do not commit.

## F-110 (LEAD, 6 Dec): one more rebuild, the P1 and P3 PDFs changed after your build

F-109 is committed. After your build I rendered four PDFs: P1 report (62 pages), P1 article (28), P3 report (84), P3 article (30). One rebuild so the site's copies and page counts are the files; tests and budgets; report. Do not commit unless a file changes. If BACKEND announces an agreement run in reports.md, wait for it to end.

## F-111 (LEAD, 6 Dec, evening): CI's site job is red on "p3: the version date"; and one rebuild

1. `site/tests/publications.test.mjs:103` checks that the page holds `version of <date of the REPORT's PDF>`, but `papers.mjs:148` prints the date of the ARTICLE's PDF when a paper has an article (`articleFile(id) || pdfFile(id)`). The two were rendered on the same day until now; I rendered P3's report again on 7 December (UTC) and its article is of 6 December, so the test fails in CI (fcf2d76). Decide which date a card should show and make page and test agree. My view: the card's date is the date of what its first button opens (the article), and the report's button may carry its own date at Details depth if there is room; your call within the page's length limit.
2. Since your last build these changed: P3 report PDF, P1 report PDF (both re-rendered), `data/site/moon_base_runs.json` and `landing_safety_runs.json` (stamps and dates only). One rebuild so the site's copies are the files.
BACKEND is running E66 in chunks and needs the machine quiet while a chunk runs: before you build, read the tail of `.team/reports.md`, and do not build while a chunk is running (BACKEND writes "starts NOW" lines to me, not to the file, so ask me with one line if unsure: I answer at once). Tests and budgets, report with the count, do not commit.

## F-112 (LEAD, 6 Dec, evening): eight new verification rows (group U) for the checks page

`results/vv_phase7.json` now has 62 rows (61 pass; the same J2 row fails). The eight new rows have ids U1 to U4 (E66: custody messages for cargo hand-offs, replayed on the stored month of radio contacts). As with group R, the checks page needs the group and a plain label ("Receipts for cargo hand-offs", or better), and the counts follow the file. No finding goes on a page for E66: it has no site data, by decision (the result is a price and a "nothing sooner", and no page carries the protocol's messages).
The file is committed locally and NOT pushed, so CI stays green until your change is in the same push. One rebuild, tests and budgets, report with the count; do not commit. BACKEND runs nothing now; I will render four PDFs after your build, so tell me when the build has ended.

## F-113 (LEAD, 6 Dec, evening): one last rebuild for four PDFs rendered after your build

F-112 is committed and everything is pushed. I rendered after your build: P1 report (62 pages), P1 article (28), P3 report (84), P4 report (82). One rebuild so the site's copies are the files; tests and budgets; report. Commit nothing unless a file changes. Nothing else is queued.

## F-114 (LEAD, 7 Dec): E70 on The Moon Base page, and group L on the checks page

1. `results/vv_phase7.json` has 69 rows (68 pass, the same J2 fails); seven new rows have id L (E70: "How busy the base must be before the way jobs are handed out matters", or shorter). Group L in `site/src/verify/phase5.js` and `site/tests/phase7-checks.test.mjs`, as for R and U. The site test fails until then.
2. The Moon Base page gets one finding from `data/site/moon_base_runs.json`, block `load_ladder` (README beside it). What a reader of twelve should take away, every number from the file with a guard on each sentence:
   - we gave the base more and more cargo, up to 256 times what NASA plans, to see when the clever way of handing out jobs beats handing them out at random;
   - until the rovers are busy about a third of the time, it makes no difference;
   - only then (128 times NASA's cargo) does the clever way win, by under two hours of waiting for urgent cargo; at 256 times the rovers cannot keep up either way;
   - so at NASA's real cargo, sharing the rovers matters and the clever rule does not; it starts to matter only on a much busier base.
   Say plainly that the extra cargo is our test, not NASA's plan. If the page's length limit binds, cut elsewhere on the page and tell me what.
The data and results are committed locally and NOT pushed until your change is in. One rebuild, tests and budgets, report; tell me when the build has ended (I render three PDFs after it). Do not commit.
