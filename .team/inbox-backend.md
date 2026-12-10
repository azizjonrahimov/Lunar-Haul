# BACKEND inbox

Read `.team/PLAN.md` first (ownership in §4, contracts in §5). Do not run git add/commit. Report in `.team/reports.md`
when done, with the real clock time (`date +%H:%M`). Run tests with `.venv\Scripts\python -m pytest tests -q`.
Memory: 8 GB machine, three sessions. No multi-process training; smoke runs ≤300k steps in one process (`--no-subproc`).
LEAD runs the long jobs in the background and commits data/.

## Done: B-1…B-8 (v2.1) · B-9 terrain (b2ef8b4) · B-10 lander (40891db) · B-11 rover (876285a) · B-12 engine
## integration + trace v2 (9b258c3)

# ── Phase 3 (PLAN.md §1-§6; research report in reports/) ───────────────────────────────────────────────
Ownership: lunarsim/**, lunarsim/lander/**, lunarsim/rover/**, lunarsim/terrain.py, service/**, experiments/phase3/**,
tests/**. Every physical constant carries a flag (Measured / Spec / Modelled / Assumed) and a source URL.

## B-10b [DONE] Lander policy: close the gap to the classical law
Facts: LEAD's 2M-step run (CLPS, baseline reward, seed 0, 8 DummyVecEnv envs, 20 min) ends at **box/pass 57-60 %**,
training return flat at ≈ −60 from 0.9M steps on. The classical ZEM/ZEV law passes 93.8 % under the same dispersion.
Artifacts (do not delete): `runs/lander_CLPS_baseline_s0/` (model.zip, tb, curve) and `data/policies/lander_CLPS_
baseline_s0.json`. The site's lander lab will show whatever the Monte Carlo says, so the number must be real.
Steps:
1. Diagnose with the saved model: 200 deterministic episodes; classify failures (velocity / tilt / sensor / timeout /
   lost); distributions of |miss|, vz, vh, tilt at contact; is it hovering, landing hard, drifting, or timing out?
2. Try, each as a ≤300k-step single-process smoke run, in this order, and keep what helps:
   (a) behaviour-cloning warm start from the classical controller: collect ≈2,000 episodes of (obs, action) from the
       ZEM/ZEV law expressed in the env's own action space (throttle + tilt-rate commands), fit the SB3 policy's action
       mean by supervised regression (`bc_warmstart.py`), then PPO fine-tune with lr 1e-4 and clip 0.1;
   (b) curriculum: 60 % near-ground starts for the first half of training, then the gate;
   (c) reward: velocity-field weight rising near the ground, terminal bonus +50, continuous crash penalty;
   (d) PPO: n_steps 2048, batch 256, lr 1e-4 with linear decay, ent_coef 0.0, gamma 0.995, net [128,128].
3. Deliver `train.py --init-from-bc <path>` and `--hyper-set <name>`, `lunarsim/lander/bc_warmstart.py`, and update
   the policy card fields (`training.init`, `training.hyper_set`). Tests for the new code paths (fast).
4. Report the best box rate reached in smoke runs with its curve; LEAD runs the final 2-3M-step trainings for the
   three classes and the reward variants.
Files: lunarsim/lander/{train,bc_warmstart,evaluate}.py, tests/test_lander.py
Done when: a documented recipe reaches ≥90 % box rate within ~1M steps in your smoke test, or the best achieved is
reported with evidence and the remaining gap explained.
Due: 17:30

## B-15 [DONE by LEAD agent, b704d1b + 209087d + dc587cb] Experiment runners E15-E20 (PLAN §6)
Goal: `experiments/phase3/run_phase3.py` with suites as functions (pattern of `experiments/run_all.py`: cells,
multiprocessing Pool, resumable CSV per suite in `results/`, 30 seeds per cell, the same seed convention), plus
`experiments/phase3/fit_law.py` that fits the dispersion/standoff/keep-out law (log-linear with interactions, CIs by
seed bootstrap) and writes `results/table_E17.csv`, `table_E18.csv`, `table_E20.csv` and `E20_fit.json`.
Suites: E15 lander Monte Carlo summary table from the outcome files (classical and learned policies, per class and
variant; n, pass rate, |miss| mean/p90, propellant, t<30 m; the classical-vs-learned comparison columns);
E16 driving-table validation table (flat-leg speed vs RTT vs JSC; PSR round trip energy vs Chen band);
E17 dispersion × standoff: `landing_model` sigma_scale ∈ {0.25, 0.5, 1, 2, 5, 10} plus "req100" (resample so the
3σ miss is 100 m) × pad_standoff_km ∈ {0.5, 1, 2, 3, 5} × mechanism ∈ {inhouse, marketplace} × phase ∈ {P2, P3},
autonomy_model driving-v1 at the scenario RTT, no plume;
E18 plume: keepout_km ∈ {0.2, 0.5, 1, 2, 3} × standdown_h ∈ {0.1, 0.5, 2, 6} × mechanism (4) × night on/off, P2,
standoff 1 and 3;
E19 autonomy × fleet: vehicle autonomy level sets {all teleop at 4/6/8 s, supervised, autonomous} × fleet size
{2, 4, 6, 8} (the P2 fleet variants), marketplace and inhouse;
E20 pad siting: hauling cost from E17 plus pad construction cost (Metzger & Autry 2022: $130 M / $229 M / $548 M
at $10K / $100K / $300K per kg, flag Spec) amortised over 10 years, vs standoff and dispersion; the minimum and the
law fit with bootstrap CIs.
Done when: `python experiments/phase3/run_phase3.py e15 e16` runs end to end; `e17 e18 e19 e20` run on 2 seeds in
a smoke mode (`--seeds 2`) in under 10 min; the fit script produces the tables from the smoke CSVs; tests cover cell
construction and the fit on synthetic data. LEAD runs the full suites.
Due: Oct 16 14:00 (after B-10b)

## Queued
- B-13 BC driver: PilotNet-style CNN on heightmap patches (torch cu126), DAgger relabelling against the expert, ONNX
  export + model card, autonomy % with RTT-based intervention cost, interventions/km; driving tables regenerated with
  the learned driver (LEAD runs the long training).
- B-14 Service v2 (PLAN §5.6): FastAPI + SQLite WAL + worker + SSE + Authlib (ORCID, GitHub, magic link) +
  provenance run records + replicate endpoint + leaderboard; Dockerfile, Caddyfile, Litestream config, deploy README.
- Small: `lunarsim validate` prints "trace v1" for a version-2 trace; print the real version.

## B-15 addendum (from LEAD's pilot, see reports.md)
- Report paired differences on common seeds (vs the no-plume cell for E18, vs standoff 1 km for E17) with bootstrap CIs; raw means have ±2.5 h CIs at 30 seeds.
- E17 and E18 cells: add phase P3 and the P2 fleets of 2 and 4 vehicles (`lunarsim.phases.FLEETS`), where utilisation is high; at P2 with six vehicles utilisation is 0.03 and keep-out is nearly free.
- Cost: add `cost_per_kg_with_energy_usd` = cost_per_kg_usd + energy_price × energy_kwh / delivered_kg with energy_price swept over {0, 500, 2000, 5000} $/kWh (Assumed; cite nothing, label it), in the fit script, not in the engine.

## Reassignment 13:59 (LEAD): B-15 (experiment runners) and B-14 (service v2) are being built by LEAD-run agents in
## parallel. BACKEND: do not start them. After B-10b, go to B-13 (BC driver). The `validate` version label fix stays yours.

## B-10b: accepted as PARTLY DONE at 14:22; committed. LEAD runs the DAgger recipe now. Decision: the paper's
## "learned lander" is imitation + DAgger from the classical law; PPO is the comparison, with its reward-misalignment
## failure explained.

## B-8b [DONE] (10 min, first) tests/test_formats.py must accept a v2 file among the bundled sample traces
LEAD committed `data/sample_traces/P2_marketplace_seed3_v2.json` (trace v2, full year). Four tests now fail:
`test_sample_traces_are_v1[...v2.json]`, `test_legacy_traces_accepted[...v2.json]`, `test_validate_cli_bundled_files`
(expects 12 files / v1 labels), `test_validate_cli_legacy_copies`. Make them version-aware: v1 samples keep their
checks, v2 samples are validated as v2 and are not stripped into legacy copies; the CLI test counts files rather than
assuming 12 and accepts "trace v2". Files: tests/test_formats.py. Done when the full suite is green.
Due: 15:00

## B-10c [DONE] (<= 1 h) The end-of-training evaluation printed 3 % after a fine-tune whose checkpoints evaluated at 50-74 %
Find the cause (evaluation env version vs training env, VecNormalize or policy state at save time, seed set,
deterministic flag) and fix it so the number in the policy card (training.final_eval) is the same quantity that
evaluate.py computes. Add a test that trains 5k steps, saves, reloads and compares the two evaluations on 20 episodes.
Files: lunarsim/lander/train.py, lunarsim/lander/evaluate.py, tests/test_lander.py
Due: 16:00

## B-13 [DONE] BC driver for the rover (after B-10c)
Goal: PLAN section 5.4. lunarsim/rover/bc.py: dataset from the scripted expert on lunar/Drive-v0 over all legs and
lighting cases (observation = 32x32x3 patch + scalars; labels = expert steer-rate and throttle), PilotNet-style CNN
in torch (cu126 wheel; fall back to CPU if CUDA is unavailable and say which), DAgger relabelling (>= 3 rounds),
export to ONNX (opset 17) + data/policies/rover_<id>.json card (input spec, normalisation, training record), an
OnnxDriver implementing the same act(obs) interface as the expert, evaluation = interventions/km and autonomy %
with intervention cost RTT + recovery, per autonomy level, against the expert; tables.py --driver <id> to regenerate
the driving tables with the learned driver. Keep datasets small (<= 2 GB on disk; uint8/float16 npz under runs/).
Tests: dataset shapes, a 200-step smoke training on CPU, ONNX export round trip equals torch to 1e-5, OnnxDriver
drives a flat leg. LEAD runs the long training.
Files: lunarsim/rover/bc.py, lunarsim/rover/onnx_driver.py, lunarsim/rover/tables.py (driver option), tests/test_rover.py
Due: Oct 16 16:00

## B-11b [DONE] (before B-13) Rover slip from the digitised Hu et al. 2024 curves; MK1 throttle floor
Verification round 1 (research_notes/.../verification_round_1.md, section 5) digitised Hu et al. Fig. 7/13: 440 kg
VIPER-class in lunar gravity on GRC-3, slip at 0/5/10/15/20/25/30 deg by soil friction angle: phi 47.8: 0.01/0.03/
0.08/0.18/0.35/0.76/0.88; phi 42.0: 0.04/0.13/0.30/0.67/0.86/0.92/0.96; phi 37.8: 0.12/0.32/0.74/0.88/0.93/0.95/0.97.
Replace the current slip table in lunarsim/rover/physics.py with these three curves (flag Modelled, cite the figure),
interpolate in slope and in friction angle, and sample phi per leg (or per cell) uniformly in [37.8, 47.8] deg from
the ops stream (document the choice; the median curve is phi 42). Keep the 80 % dig-in rule. Expose phi as a
Scenario/tables parameter so E16 can report the three curves. Re-run the teleop calibration test (it is on flat
ground, so it should not move) and the PSR round-trip energy. LEAD regenerates driving-v1.json afterwards.
Also lunarsim/lander/classes.py: MK1 throttle floor = 8.9 kN is now Spec (Blue Origin, Dec 4 2020 release: "throttling
down to 2,000 lbf"); drop the 4.4 kN / 10 % variant and the "conflicting" wording; landed mass stays Assumed (bound
5.1-11.5 t; a single BE-7 can hover it in every case).
Files: lunarsim/rover/physics.py, lunarsim/rover/tables.py, lunarsim/lander/classes.py, tests/test_rover.py
Due: Oct 16 11:00

## Decision 14:42 (LEAD): the project is renamed LunarHaul
"LunarSim" collides with PUTvision's 2023 rover simulator, Element Robotics' commercial product and a 1999 Dundee
lander-vision simulator (verification_round_1.md, "Name candidates"). New project name: LunarHaul ("LunarHaul: a
verified testbed for lunar surface logistics"). Rules: (1) site titles, headers, footer, page copy and the paper use
LunarHaul from now on; "formerly LunarSim" once on the About page and in the paper's footnote. (2) Code identifiers,
the Python package `lunarsim`, file formats (`lunarsim-trace` etc.), CLI and URLs stay unchanged until a single rename
task at the release milestone (LEAD, all sessions idle). (3) Do not touch pyproject/package names yourselves.

## B-12b [DONE] (30 min, before B-11b) Landing schedule must not depend on dict order
The service's provenance work found that `sample_landings` (lunarsim/scenario.py:172) iterates `sc.landings_per_year`
in insertion order, so `{"CLPS":4,"MK1":3,"LARGE":1}` and the same mapping with sorted keys produce different years
(P2-default seed 0: prio-1 delay 2.55 h vs 3.08 h). Make the draw order fixed and canonical: iterate in
`LANDER_TYPES` declaration order (CLPS, MK1, LARGE), which equals the phases' insertion order, so every committed
result stays byte-identical (the compare md5 test must still pass) while any key order in a scenario file gives the
same year. Add a test: a scenario with reversed keys equals the original seed for seed. Note the rule in the
scenario-format docstring (config.py). Tell LEAD so the service can switch to fully sorted canonical JSON.
Files: lunarsim/scenario.py, lunarsim/config.py docstring, tests/test_formats.py or test_phase3_engine.py
Due: Oct 16 10:00

## B-10d [DONE] (after B-12b and B-11b) Why DAgger degrades the clone, and an observation the clone can use
LEAD's run of your recipe (`bc_warmstart --cls CLPS --episodes 1000 --dagger 4 --dagger-episodes 400`): classical
93.6 %; BC round 0 **75.0 %**; DAgger rounds 69 / 60 / 51 / 43 % (sensor failures rise 16 → 37, tilt 4 → 17). The
run then crashed writing its JSON record: `KeyError: 'box_rate'` in the summary dict (data["box_rate"]); the zip was
saved (runs/bc/bc_CLPS.zip; exported by LEAD as data/policies/lander_CLPS_bc_s0.json).
Steps: (1) fix the KeyError. (2) Test the hypothesis that the classical law's labels are not a function of the
observation (its filtered velocity / held thrust direction): measure label inconsistency in the aggregated set
(variance of the expert action conditioned on near-identical observations) per round. (3) Make the policy able to
use what the expert knows, choosing one: (a) an observation-consistent expert (a memoryless version of the classical
law that acts on the current noisy observation only; report its own box rate), or (b) observation augmentation:
append last-valid altitude, its age, and a two-step history of the altitude channel (obs 15 → 19 values; bump
env_version to 3; obs_scale updated; FRONTEND must port it, so document the exact new names/scales). (4) Rerun BC +
2 DAgger rounds with the fix; report box rates per round. Target: ≥ 85 % if (b); report honestly otherwise.
Files: lunarsim/lander/{bc_warmstart,env,evaluate,export}.py, tests/test_lander.py
Due: Oct 16 15:00

## B-12c [DONE] (after B-10d) Two effects in the preliminary Phase-3 results that need an explanation or a fix
1. E18, in-house, P2-4-vehicles, night 15 %, keep-out 1 km: the paired delay difference vs no plume is **negative**
   (−1.1 to −1.4 h, bootstrap CI excluding 0) at several stand-down levels: a keep-out that reduces urgent delay.
   Hypothesis: evacuating idle vehicles from inside R to the shelter acts as accidental staging for an in-house fleet
   that otherwise parks at the pad; or the hold/re-plan loop re-dispatches better. Reproduce on 10 seeds
   (`run_phase3.py` cells or the CLI), trace one year, and say which mechanism it is. If it is a modelling choice
   (where evacuated vehicles go), make it explicit and defensible (e.g. evacuate to the nearest shelter, then return
   to the pre-evacuation site after the window) and report the effect size with and without the return. If it is a
   genuine effect, document it for the paper.
2. E16: for some legs the night energy is below the day energy (teleop BASE<->PSR 1.77 kWh night vs 1.84 day).
   Check whether it is the A* lighting cost (day routes tack around up-sun headings, so they are longer) and report
   the day/night route lengths; if energy per metre falls at night, that is a bug.
Also: `e15_rows` in experiments/phase3/run_phase3.py (LEAD's) uses os.path.relpath and fails across drives; LEAD fixes.
Files: lunarsim/phase3.py, lunarsim/engine.py (only if a fix is needed), tests/test_phase3_engine.py
Due: Oct 16 18:00

## B-11c [QUEUED until LEAD says the final runs are done] Up-sun rule tie on exact 45-degree headings
`d <= UP_SUN_HALF_ANGLE_DEG` sits exactly on the A* diagonal heading for cardinal sun azimuths, so the factor flips on
the last bit of the heading (platform libm). Replace with a smooth or tie-safe rule (e.g. a cosine-shaped penalty, or
`<` with headings snapped to 1e-9 deg before the comparison) in physics.py and the A* cost, document it, and tell
LEAD so the tables, refs and E16 can be regenerated together.

## B-10e [DONE] (go for (b)) Observation v3 for the lander clone, after the cheap option
Step 1 (cheap, stays at env v2): weight terminal-phase samples (h < 30 m) 3x in the BC loss with the memoryless
expert; rerun BC + 2 DAgger; report the 500-episode box rate. Step 2 (if < 90 %): observation v3 = the 15 values plus
last-valid altitude estimate, its age (s), and the two previous altitude readings (obs 19; ENV_VERSION 3; obs_scale
extended; document names/scales/offsets exactly, FRONTEND ports them in F-15); regenerate tests/fixtures/
lander_parity.json and the export check layout; rerun BC + DAgger with the memoryless expert; report. Keep v2 policies
loadable (the runtime reads obs names from the card; the env must accept `obs_version` so old cards still run).
Files: lunarsim/lander/{env,bc_warmstart,export,evaluate,policy}.py, tests/test_lander.py, tests/fixtures/*
Due: Oct 16 14:00

## B-10e addendum: policy cards for imitation policies
`lunarsim.lander.export` on a BC zip leaves `training` empty (FRONTEND had to infer class/variant from the id).
Fill it from the BC record next to the zip (runs/bc/<name>.json): algo "BC" or "BC+DAgger", expert (classical /
memoryless), episodes, samples per round, box rate per round, inconsistency per round, epochs, net, seed, env_version,
wallclock, git sha; `cls` and `reward_variant` ("baseline": the clone is scored with the baseline reward) explicit.
Re-export `lander_CLPS_bc_s0` and `lander_CLPS_bcml_s0` from their zips (runs/bc/bc_CLPS.zip, bc_CLPS_ml.zip) and
tell LEAD; the weights must not change (the check vectors must still pass).

## LEAD 18:20: MEMORY. 0.3 GB free of 7.9 GB. The final E17/E18 suites (3 workers) have priority until they finish
(LEAD will say when). Until then: run only single test files, no full `pytest tests`, no training or smoke runs > 1
minute, and prefer reading/writing code to running it. LEAD stopped the rover-driver training to make room.

## B-10f [DONE] (small) Policy cards for imitation policies: the addendum under B-10e (fill `training` from the BC record on export; re-export bc, bcml, and later bc_v3 without changing weights). Due: Oct 16 11:00.
## B-11c is still queued until LEAD says the suites are done.

## B-16 [DONE] Exact cost per landed kilogram
`Metrics.summary` gains `delivered_nonbulk_kg` (delivered mass of non-bulk, non-return cargo) and
`cost_per_landed_kg_usd` = 1e6 x (fleet + operator cost) / delivered_nonbulk_kg. Existing columns and values stay
byte-identical; the identity test compares the v2 column set (update it to select those columns). The web engine
(`web/sim.js`) computes `cost_per_landed_kg_usd` as 1e6 x cost / (delivered - bulk released); tell FRONTEND the exact
definition so F-17 can align it. results/README.md wording to LEAD.
Files: lunarsim/engine.py, tests/test_phase3_engine.py or test_verification.py

## B-12d [DONE] Two keep-out oddities in the final E18 (fig24)
1. For greedy / batched / marketplace at 3 km keep-out, a 2 h stand-down costs more stand-down vehicle-hours than 6 h
   (76 vs 70 h/yr). Check the shelter/return logic: a shorter window may trigger more evacuation-return cycles; say
   whether that is the mechanism and whether it is defensible.
2. Marketplace, P2 4 vehicles, night, keep-out 0.2/0.5 km (smaller than the 1 km standoff) shows +0.9 h delay (CI
   excluding 0) only at the 6 h stand-down. Explain (staged vehicles caught by the hold?).
Files: lunarsim/phase3.py, tests. Report in reports.md; no engine change without LEAD's go.

## Release 20:29 (LEAD): the suites are effectively done (E18 at 1,237/1,248 cells; the last cells wait for the owner's
## memory go-ahead). B-16 (exact cost per landed kg; additive column) and B-12d (investigation only) are OPEN now.
## B-11c (up-sun tie) is DEFERRED past version 3: it would force regenerating the tables and rerunning E16-E19; the
## paper documents it as a known numerical fragility. Keep runs short (single process, minutes).

## B-12e [DONE] (small, ≤ 1 h) Keep-out metric split and the staging target
1. Metrics: keep `standdown_vehicle_h` (total) and add `standdown_hold_h` (jobs held at the boundary) and
   `standdown_drive_h` (evacuation + return drives); additive columns, v2 columns byte-identical.
2. Staging: when marketplace anticipatory staging targets a pad with an upcoming window, stage at the nearest site
   outside R to that pad (the boundary; at R = 0.2-0.5 km with a 1 km standoff that is DEPOT or the other pad), and
   fall back to the shelter only when no site outside R is nearer than the shelter. Document the rule in phase3.py and
   the PLAN wording; add a test that R < standoff leaves the paired delay vs no-plume within noise.
3. Report the effect on the P2-4-vehicles marketplace night cells (R 0.2/0.5 km, T 6 h) with 10 seeds.
Files: lunarsim/phase3.py, lunarsim/engine.py (metrics), lunarsim/schemas (if the trace carries the split), tests/test_phase3_engine.py
Due: Oct 16 09:00

## B-17 [REVIEW] (small, <= 45 min) Version 3.0.0 in the package and a LunarHaul banner on `lunarsim serve`
Goal: `lunarsim/__init__.py` `__version__ = "3.0.0"` (LEAD bumps `pyproject.toml` and `CITATION.cff` in the same commit;
check nothing else hard-codes 2.0.0 in `lunarsim/**`, `service/**`, `tests/**`). `lunarsim serve` prints one banner line on
start: `LunarHaul (lunarsim 3.0.0) local API on http://127.0.0.1:<port> ...` and `lunarsim --version` prints `lunarsim 3.0.0
(LunarHaul)`. No other behaviour change; the baseline md5 must stay `ebb9e0dea68005cddf4ab4d2bda1bfdd`.
Do NOT run the full test suite yet (LEAD is training the rover driver; memory): run only `tests/test_cli.py` or the
single file that covers `serve`/`--version`, single process. Report the exact lines printed.
Files: lunarsim/__init__.py, lunarsim/cli.py, lunarsim/server.py (banner only), tests/** (one test for --version if cheap)
Done when: `lunarsim --version` and the serve banner print as above; the single test file passes; report in reports.md with clock times.
Due: Oct 16 04:00 (written 02:44)

## B-18 ADDENDUM 09:08 (do this FIRST, before the tables): the card's evaluation block is not credible as it stands
`data/policies/rover_bc_s0.json` -> evaluation (6 legs x 5 lighting, rtt_s 4.0 for every level): EXPERT autonomous 430.8
interventions/km, autonomy 0.70 %, 107 km in "3,924 h"; expert supervised 366/km; LEARNED autonomous 122.7/km, autonomy 3.15 %,
175 km in "1,868 h"; 29/30 reached in every row. The fast integrator (tables.py) and the Figure-4 step drive (BASE->PSR, teleop 4 s:
4.74 km in 2.18 h, 48 stops, 0 interventions) give sane numbers, so the step-by-step evaluation in bc.py (drive()/evaluate) is
reporting something else: a units slip (seconds or steps labelled hours), "interventions" counting stop-to-confirm or slip events
per step, the autonomous level driven with the teleop cadence (rtt 4.0 applied to every level), drives running to the 50,000-step
cap after "reached", or a combination. Diagnose with one leg (BASE->DEPOT, sun 90, phi 42, seed 0): drive the expert through
bc.drive() and through the F-8 path, print steps, sim time, km, stops, interventions by kind, and reconcile. Fix the reporting (or
the evaluation setup) in bc.py and tables.measure_driver if they share it; then re-evaluate the SAVED ONNX (no retraining; load
rover_bc_s0.onnx through onnx_driver) on the same 6 legs with a sane per-drive step limit, and rewrite only the card's
`evaluation` block (keep onnx_sha256 and training as they are; add `evaluation_note` saying it was recomputed and why). Only
then produce driving-v1-learned.json. If the learned driver's true rate is still hundreds per km, that is the result; do not tune.
Report the reconciled numbers for expert and learned with their definitions. Single process; keep the eval under 10 min per
foreground command (fewer legs or a step limit) or ask LEAD to run it outside Claude Code.

## B-18 [DONE] (the driver is committed) Learned-driver tables, parity fixture, full suite
Goal: (1) `python -m lunarsim.rover.tables --driver data/policies/rover_bc_s0.json --out data/driving/driving-v1-learned.json`
(single process; the expert's `driving-v1.json` is NOT touched: the suites and the paper use it). Report the learned driver's
interventions/km and time-ratio distribution over legs and lighting cases, and the legs it did not finish (kept at the expert
model by the tool). (2) A parity fixture for F-17: `tests/fixtures/rover_driver_parity.json` for BASE->DEPOT, autonomous,
sun 90, phi 42, seed 0, driven by the ONNX driver in `lunar/Drive-v0`: the first 40 steps' observations (patch as float32 lists
rounded to 1e-6, scalars) with the driver's actions, plus the final telemetry (steps, elapsed s, path m, energy Wh, slip
mean, interventions). Keep it under 1.5 MB. Document the tolerances in the file (actions 1e-5 given stored obs; final
telemetry: FRONTEND reports the deviation of its closed-loop drive and LEAD decides, like the night-teleop drift in F-10).
(3) `tests/test_rover_driver.py`: the check vectors in `rover_bc_s0.check.json` reproduce with onnxruntime to 1e-5; the fixture
reproduces (skip both cleanly when onnxruntime is absent). (4) THEN the full suite, single process:
`.venv\Scripts\python -m pytest -q -x -p no:cacheprovider` — report the exact counts, time and any failure verbatim.
Files: data/driving/driving-v1-learned.json, tests/fixtures/rover_driver_parity.json, tests/test_rover_driver.py, lunarsim/rover/tables.py
only if the --driver path needs a fix.
Done when: the learned table, the fixture and the test exist; the full suite passes (or every failure is listed with its cause).
Due: 3 h after the commit lands (written 02:52)

## B-19 [REVIEW] (<= 2 h, single process) Released tables behind two paper numbers: cost per landed kilogram, and the memoryless-law outcomes
Goal: the referee review of the paper (paper/v3/REVIEW_round1.md, "Numbers") found two results quoted from reports rather than from
released files. (1) Cost per landed kilogram: write `experiments/phase3/cost_per_landed_kg.py` (you may add this one file in the
LEAD-owned folder) that runs the P2 and P3 baseline scenarios (the phases of `lunarsim/phases.py`) for the four mechanisms with
the fleets used in B-16 (P2 four vehicles; P3 as in B-16), 30 seeds, single process, and writes `results/table_cost_landed_kg.csv`
with, per (phase, fleet, mechanism): delivered_nonbulk_kg mean, cost mean, the exact ratio-of-means cost_per_landed_kg_usd and its
seed-bootstrap 95 % interval (N_BOOT as in fit_law.py), plus the v2-approximation column for the record. It must reproduce the
B-16 numbers ($5,525 [4,460, 7,281] P2 four-vehicle marketplace; $10,019 [8,067, 12,756] in-house; P3 $5,630 [4,883, 6,655] and
$7,199 [6,182, 8,612]); if a number differs, say why (seeds, fleet) rather than tuning. Runtime estimate first; if above 40 min,
report and wait. (2) The memoryless classical law's outcomes: `python -m lunarsim.lander.evaluate` (or the B-10d path) for
CLPS, 500 episodes from EVAL_SEED0, written as data/policies/outcomes_memoryless_CLPS.{csv,json} in the same format as
outcomes_classical_CLPS, so Table 7's 94.8 % row has a released file; add the row to results/table_E15.csv only if
run_phase3.py e15 picks it up automatically (do not hand-edit result files; if e15 needs a one-line registration of the
controller, make it and re-run `run_phase3.py e15`). The round-0 clone (87.2 %) and the reward-v1 PPO (43.6 %) rows have no saved
policy: say so in the report; LEAD will have the paper mark them as development runs.
Files: experiments/phase3/cost_per_landed_kg.py, results/table_cost_landed_kg.csv, data/policies/outcomes_memoryless_CLPS.*,
lunarsim/lander/evaluate.py or experiments/phase3/run_phase3.py (registration only), results/table_E15.csv (regenerated only).
Done when: both files exist with the numbers above reproduced (or the difference explained); report with clock times.
Due: Oct 16 06:00 (written 03:31)

## B-20 [REVIEW] (<= 1.5 h) Memory-bounded DAgger in lunarsim/rover/bc.py
Goal: two runs of `python -m lunarsim.rover.bc` were stopped for memory on this 8 GB machine: 60 legs reached a 4.5 GB working set;
20 legs (`--legs 20 --stride 8 --dagger 2 --epochs 10`) went from ~9,400 base samples to 119,900 after ONE DAgger round
(rollouts are recorded at every step while the base data uses the stride; 186,029 rollout interventions) and passed 2.7 GB in
round 2. Make the trainer bounded: (1) record DAgger rollouts with the same stride as the base data (`--stride`), and add
`--dagger-steps-cap N` (per-round cap on recorded rollout samples, reservoir-subsampled, default 20,000); (2) keep the
aggregated dataset in float16 on disk/in RAM and convert to float32 per mini-batch in the training loop (no whole-dataset
float32 tensor); (3) print the dataset size and the process RSS (psutil if present, else os-level) at the end of every round;
(4) stop a DAgger round early when the learned policy's rollout fails to reach the goal on more than 50 % of legs (record it,
keep the expert labels of what was collected). Base behaviour with `--dagger 0` must be unchanged (same samples, same model
given the same seed). A smoke test in tests/test_rover_bc.py (if it exists; else add one) with `--legs 2 --max-steps 200`.
Do NOT run a full training (memory; LEAD runs it). Report the expected working set for `--legs 20 --stride 8 --dagger 2`.
Files: lunarsim/rover/bc.py, tests/test_rover_bc.py (or the existing rover test file).
Done when: the smoke test passes single-process; the report gives the RSS printout from the smoke run and the estimate.
Due: Oct 16 07:00 (written 04:11)

---

# PHASE 4 (from 22 Oct 2026): read `.team/PLAN-phase4-design.md` first (your steps B-30…B-39; ownership in its §9)

## B-30 [DONE 08:05] (<= 3 h) Vehicle and site catalogue: one sourced file for the engine and the 3D models
Goal: a single catalogue every 3D model and every on-screen vehicle number comes from (plan §4 B-30).
Files (new): `lunarsim/catalog.py` (load + validate + `get(id)`), `lunarsim/catalog-v1.json` (package data; the source
of truth), `lunarsim/schemas/catalog-v1.schema.json`, `tests/test_catalog.py`.
Content: entries for landers `CLPS`, `MK1`, `LARGE`; rovers `LTV`, `HAUL`, `MICRO`; base elements `habitat`, `pad`
(with berm), `solar_tower`, `comms_mast`, `cargo_pallet`; scale references `apollo_lrv`, `nova_c`, `griffin`,
`viper`. Each entry: `id`, `kind` (lander | rover | base | reference), `reference_vehicle` (name + URL),
`representative` (true when the shape is not published), `dims` (height_m, diameter_m or length/width, leg_count,
leg_span_m, wheel_count, wheel_d_m, wheelbase_m, track_m, deck_height_m: only those that apply), `capacity_kg`,
`speed_kmh`, `night_ops`, `propellant` + `plume_class` (hydrolox | methalox | hypergolic | none), `materials`
(tags: mli_gold, mli_silver, white_paint, aluminium, solar_cell, radiator, regolith_dust) and for EVERY number
`{value, unit, flag: Spec | Measured | Assumed | Modelled, source: URL or reasoning}`.
Starting values and sources: `research_notes/LunarHaul 3D interactive design/design_research.md` §2.1–2.2 (Nova-C 3.9 m,
MK1 8.05 × 3.08 m, HLS 52 × 9 m, CLV-1/FLEX deployed ~4 × 2.3 × 2.6 m, VIPER 1.7 × 1.7 × 2.5 m with 0.5 m wheels,
LRV 3.1 m frame / 2.3 m wheelbase / 0.818 m wheels, HAUL = ATHLETE-like concept with `representative: true`).
Where the research says a value is unknown (MK1 and HLS legs), give an Assumed value with the reasoning.
Engine link WITHOUT changing results: do not rewire the engine. Instead `tests/test_catalog.py` asserts that
`capacity_kg`, `speed_kmh` and `night_ops` of LTV/HAUL/MICRO equal the `lunarsim.entities` VehicleClass values, and
that the lander gate masses and thrusts equal `lunarsim/lander/classes.py`, so the two can never drift.
Done when: the schema test, the equality tests and the fast suite pass; the baseline md5 is unchanged; the report
lists every value flagged Assumed and gives the catalogue path for FRONTEND (they copy it in `prepare-data.mjs`).

## B-34 [DONE 08:30] (<= 4 h, foreground chunks) Terrain assets v2: normals, horizon maps, levels of detail
Goal: 3D pages get terrain that lights correctly for ANY sun position instantly, plus the geometry the
Earth-visibility research (plan §10, R-1) needs. Today `site/src/world/scene.js` ray-marches sun visibility on the
GPU each time the sun moves; a precomputed horizon map replaces that and also answers "is Earth above the local
horizon here?".
Files (new): `tools/terrain_assets.py`, `tests/test_terrain_assets.py`. Output folder (LEAD commits):
`data/terrain/connecting_ridge/v2/`.
From `data/terrain/connecting_ridge/height_5m.png` (+ `meta.json` for scale and offset):
1. `normal_20m.png` (RGB8, up = +z) and 5 m normal maps only for two 2 × 2 km patches centred on BASE and PAD_A
   (coordinates in `sites.json`).
2. Horizon map: horizon elevation angle (degrees, 0.05° steps, uint16) for 64 azimuth sectors at 20 m posts,
   ray-marched over the tile. State clearly that terrain outside the 16 km tile is NOT included (R-1 extends it).
   Pack it the way a three.js texture upload handles best (e.g. 16 RGBA16 PNGs, or one binary file + JSON index)
   and say why. Validate against the existing sun-visibility shader logic for 4 sun azimuths (report agreement;
   target > 99 % of posts).
3. LODs: the existing 20 m grid + the 5 m patches above; `manifest.json` with every file's shape, encoding, size and
   sha256.
Budget: ≤ 30 MB on disk. Memory: process in row blocks, report peak RSS; each run under `timeout 540`.
Tests: synthetic DEMs with analytic answers (flat plane → horizon 0°; a cone → known horizon angle at a known
distance; a plane slope → known normals).
Done when: tests pass; the 4-azimuth agreement numbers are in the report; files listed with sizes.

## B-40 [DONE 10:12] (after B-34; <= 5 h, foreground chunks) R-1 data: Earth-link windows at our sites and along our routes
Goal: the data behind research thread R-1 "Earth in sight" (plan §10). Read first:
`research_notes/Lunar communications and visibility/earth_visibility_prior_art.md`, sections "Site facts",
Q4 and "Minimal data pipeline". The prior-art verdict: site visibility percentages are published; the coupling to
fleet logistics is not. Our sites ISRU and SCI_1 never see Earth on the PDS 60 m map; BASE 0.50.
Files (new): `tools/comms/` (pipeline scripts), `lunarsim/comms.py` (reader + link queries only in this task),
`tests/test_comms_data.py`. Output (LEAD commits): `data/comms/connecting_ridge/earth_link-v1.json` (< 1 MB) with
sha256 and provenance. Kernels and DEM downloads go to an ignored cache folder (`.cache/comms/`), not the repo.
`spiceypy` 8.3 is installed in .venv (pyproject extra `[comms]`); rasterio is there for windowed COG reads.
1. Ephemeris: SPICE (`de440s.bsp`, `moon_pa_de440_200625.bpc`, `moon_de440_250416.tf`, `pck00011.tpc`,
   `naif0012.tls` from NAIF generic_kernels) and `spiceypy.azlcpo` in MOON_ME: Earth's topocentric azimuth,
   elevation and apparent radius, every 10 min, 2028-01-01 to 2031-12-31, for the 9 sites, both pad sets used by
   the engine (standoffs in `sites.json`) and route samples every 100 m along each leg's expert route (run the
   existing A* planner in `lunarsim/rover` per leg; no driving simulation). Cross-check one month at BASE against the
   JPL Horizons API with the exact parameters in the note (report the max difference).
2. Horizon masks only in Earth's wedge (grid bearing ±12° around the mean Earth direction, 0.1° steps): near field
   ≤ 8 km from the cached 5 m DEM, 8–300 km from windowed reads of PGDA `LDEM_80S_80MPP_ADJ.TIF`, spherical
   curvature R = 1,737.4 km, antenna height 2.5 m (rover), 10 m (mast at BASE).
3. Link state per point and time under three criteria (`any_part`, `centre+0.5deg`, `centre+2deg`): run-length
   windows per point; per leg, linked only when every sample is linked. A 10 m BASE mast option: a point is linked
   if it has line of sight to the mast top within 10 km and the mast sees Earth.
Checks (in the report): BASE any-part fraction vs the PDS AVGVISIB map value 0.50 (±0.05; explain any epoch or
criterion difference); typical window lengths ~13–14 d; ISRU and SCI_1 ≈ 0; the Horizons cross-check.
Memory: chunk by point groups; report peak RSS; every run under `timeout 540`.
Done when: tests pass (synthetic: flat sphere, Earth at fixed elevation → analytic windows; a wall → blocked
wedge); the JSON validates; the report tables per site and per leg (link fraction, mean and max gap) under each
criterion.

## B-41 [DONE 10:50] (after B-40; <= 5 h) R-1 engine: opt-in `comms` scenario field (results byte-identical when off)
Goal: the engine can run with Earth-link windows (design: the note's "Experiment design in our engine").
Scenario field `comms` (default None): `mode` always | dte | dte+relay; `relay` {coverage 0–1, gap_model
"parametric", mean_gap_h}; `mast` {site, height_m, range_km} or None; `link_series` (path to earth_link-v1.json);
`criterion`. Rules: teleop may start a leg or a load/unload only when the leg is linked; if the link drops mid-leg
the rover parks and resumes at the next link-up (log the wait); supervised has two policies, `strict` (no driving
without a link) and `strategic` (drives planned legs without a link, but each intervention, drawn from the
driving tables' interventions/km, waits for the link); operator demand counts only while linked (log peak
concurrent demand per hour); autonomous unaffected. New metrics: `blackout_wait_vehicle_h` (by autonomy level),
`blackout_jobs_delayed`, `operator_peak_demand`, `linked_share_by_leg`. Same rule in the trace (v2 events) so the
3D world can show "waiting for Earth".
Done when: `comms=None` and `comms.mode=always` both reproduce the baseline md5 (use the new constant
739e9ba7…); unit tests for each rule on a tiny scenario with a hand-made link series; one smoke run of P2 with
`mode=dte` for 2 seeds reported (delays and the new metrics), single process. Do NOT run the suite (LEAD runs E21).

## B-42 [DONE 11:10] (after B-41, before B-33; <= 3 h) R-1 suite runner E21 "Earth in sight" (LEAD runs the suite)
Goal: the experiment that tests H1–H6 of the R-1 note (plan §10). File (new): `experiments/phase4/run_phase4.py`
following `experiments/phase3/run_phase3.py` conventions (cells × seeds with common random numbers, resumable raw
CSV keyed by `cell` and `seed`, summary table, `--seeds`, `--workers` default 1, plus `--cells a-b` so LEAD can run
foreground chunks), and `tests/test_phase4_runner.py` (smoke: 2 cells × 2 seeds).
Calendar: each replication is one simulated year starting on 1 Jan of 2028 + (seed mod 4), so the link series'
~347-day ripple (H6) is sampled; the start year is a column.
Stage A (`e21a`): comms {always, dte, dte+relay p = 0.5, 0.8, 0.9, 1.0} × autonomy mix {all teleop (4 s), the
phase's default mix, all supervised-strict, all supervised-strategic, all supervised-strategic+avoid, all
autonomous} × 20 seeds; P2, the 6-vehicle
default fleet, marketplace, pads at 1 km, terrain legs and driving tables on (as in E19), criterion `any_part`.
Stage B (`e21b`, reads the Stage A table): at the knee of the coverage → throughput curve, extra rovers +0…3 ×
base mast {none, 10 m} × the two supervised policies; the break-even table: relay coverage ≡ one autonomy step ≡ N
extra rovers ≡ mast, also as a break-even relay price per year using the fleet capital costs already in the engine.
Stage C (`e21c`): pads {0.5, 1, 3 km} × criterion {any_part, centre+0.5deg, centre+2deg} × defer_wait_h {12, 24, 72,
null} at three Stage A cells.
Engine addition in this task (LEAD, 22 Oct 10:55): supervised policy `strategic+avoid`: before committing a
supervised job, compute each route sample's expected wait (mean gap where its link is down) and defer/refuse the
route when the worst sample's expected wait exceeds defer_wait_h; tests; byte-identical when comms is off.
Flag the relay-sees-every-route-point simplification as Assumed in the schema/source.
Columns: everything the engine reports, plus the B-41 metrics (`blackout_wait_vehicle_h` by autonomy level,
`blackout_jobs_delayed`, `operator_peak_demand`, `linked_share_by_leg` summarised), `start_year`, the factor
columns. Summary `results/table_E21.csv`: mean and 95 % CI per cell for delivered t/yr, urgent p90 delay, $/kg,
blackout wait, operator peak.
Done when: the smoke test passes single-process; the report gives the expected runtime per seed for P2 with comms
on (measured on 2 seeds) and the total for Stage A, and the peak RSS.

## B-33 [DONE 11:16] (after B-41; <= 3 h) Descent trajectories for the 3D landing lab
Goal: F-34 replays real descents at true scale (plan §4 B-33). Files: new `lunarsim/lander/trajectories.py` (or an
`--export-trajectories` mode in `evaluate.py`), `tests/test_lander_trajectories.py`. Output (LEAD commits):
`data/policies/trajectories-v1.json` (+ schema), budget ≤ 3 MB.
For each class (CLPS, MK1, LARGE) × pilot (classical law, memoryless law, and for CLPS also `lander_CLPS_bc_v3_s0`,
`lander_CLPS_baseline_s0` (PPO) and the hover-bonus v1 policy as the reward-hacking demo), pick episodes from the
existing 500-episode Monte Carlo seeds: the median miss, p10 and p90 miss, and the first failure if any (say which
seed and why). Record at 10 Hz: t, position (m, pad frame), velocity, attitude quaternion, throttle (0–1),
thrust direction, propellant left, altitude, the reward terms per step (so the lab's SCORE counter can tick from
real data), and the outcome block; plus per class the plume-surface numbers the keep-out model uses (onset
altitude for dust if the model has one; otherwise state that F-33 uses the research note's ~15 m CLPS onset).
Parity: replaying one exported episode through the JS env (`site/src/lander/env.js`) or the Python env from the
same seed reproduces positions to < 1e-6 m (test in Python; FRONTEND checks the JS side).
Done when: the file validates, parity passes, the report lists the chosen seeds per class × pilot with their miss
and outcome.

# M3/M4 backend (queued 22 Oct 11:30). Order: B-32, B-31, B-37.

## B-32 [DONE 11:36] (<= 2.5 h) Rover route geometry for the 3D views (light: planned routes, no driving simulation)
Goal: rovers in /world/ and the 3D rover lab follow the real routes over the terrain, not straight lines (plan §4 B-32).
Files: new `lunarsim/rover/routes.py` (or a mode of `lunarsim/rover/tables.py`), `tests/test_rover_routes.py`.
Output (LEAD commits): `data/driving/routes-v1.json` (+ schema), budget ≤ 4 MB (gzip-friendly, columnar).
For every directed leg in `driving-v1.json` × lighting {0, 90, 180, 270, night}: the expert's PLANNED route (the same
cost grid and A* the driving tables use for that lighting; B-40's slope-only routes are the night case), decimated to
≤ 10 m spacing (keep corners), with z from the 5 m DEM (+ 0 m; FRONTEND adds the wheel radius), cumulative distance,
and a per-vertex time fraction from the expert's speed model along the route (slope, shadow and up-sun penalties),
so the expected leg time from the table can be spread along the path. Include each leg's `length_m` check against
the table's `route.length_m` (report the max difference) and the pads at every standoff.
Done when: tests (a synthetic grid: A* = straight on flat ground; decimation keeps corners; time fractions sum to 1)
pass; the report gives size, leg count and the length check.

## B-31 [DONE 11:47] (after B-32; <= 4 h) Scene package `lunarsim-scene v1`: what a 3D replay of a simulated year needs
Goal: plan §4 B-31. Writer `lunarsim/scene.py` (+ schema, `tests/test_scene.py`); FRONTEND writes the JS reader.
From one trace v2 run (terrain legs, landing outcomes, plume, optional comms) produce a JSON index + Float32 binary
chunks of 30 days: per vehicle keyframes on the B-32 routes (t_h, x, y, z, heading, load_kg, state ∈ {idle, driving,
loading, team_lift, parked_night, standdown, waiting_for_earth, failed}); landing events (t, class, pad, miss_m,
outcome, and the id of the B-33 trajectory episode whose miss is nearest); keep-out windows; cargo waiting per site
(hourly counts and kg); nights / sun azimuth per hour (from the scenario's night model now; later the B-34 sun
series); Earth elevation at BASE per hour and the link state per vehicle when comms is on (from `comms_waits`).
Determinism: the same run gives byte-identical packages. Replaying the package must reproduce the trace's delivered
kg, trips and landings exactly (test). Produce the four world samples (P1, P2, P3, P2V2) and one P2 sample with
`comms: dte` (for the "waiting for Earth" view), each ≤ 2 MB gzipped.
Done when: tests pass; sizes and the reproduction checks are in the report; the JSON index format is documented in
the schema for FRONTEND.

## B-37 [DONE 11:52] (after B-31; <= 3 h) The backend inside the GitHub repository: a run queue on GitHub Actions
Goal: plan §4 B-37 (owner decision: host the backend through the Lunar-Haul repository). Files (yours for this task):
`.github/ISSUE_TEMPLATE/run-scenario.yml` (issue form: phase, job rule, fleet preset, environment values, comms
mode, seeds ≤ 30, a free-text purpose), `.github/workflows/run-scenario.yml`, `tools/actions/run_issue.py`,
`tests/test_run_issue.py`. Flow: an issue with the label `run-request` (added by LEAD after a look, so strangers
cannot burn minutes) → the workflow parses the form strictly (reject anything outside the allowed ranges, no
free-form code or paths), runs `lunarsim` with the same provenance block the service records (engine version, git
sha, data shas), comments the summary table on the issue, and publishes the run (summary JSON, trace for seed 0 and
its scene package) as a GitHub Release asset `run-<issue>` (not committed to main), with a link the site can open
(`/world/?run=<issue>` fetching from the release asset URL; check that the asset URL allows browser fetches —
if not, publish into the Pages artifact instead and say so). Guard rails: `concurrency: run-queue`, job timeout
60 min, `permissions` minimal (issues: write, contents: write only for the release), no secrets used.
Done when: the parser tests pass (valid form, out-of-range values, injection attempts); a dry run of
`tools/actions/run_issue.py` on a sample issue body produces the comment text and the files locally; the report
gives the exact steps LEAD takes to enable it.

# M4/M5 backend (queued 22 Oct 12:10). Order: B-39, B-38, B-35, B-36. LEAD is running E21; keep runs small.

## B-39 [DONE 11:58] (<= 1.5 h) Verification rows for the Phase 4 data
Add checks to the verification that `lunarsim verify` and the site's /verification/ page show (follow how the Phase 3
rows are produced; FRONTEND renders new rows if the format needs it, tell them): (1) catalogue numbers equal engine
constants (B-30); (2) a scene package reproduces its trace's trips, landings and delivered kg (B-31, on the P2 sample);
(3) a trajectory episode replays to < 1e-6 m (B-33); (4) the Earth-link ephemeris agrees with the stored Horizons
month (B-40); (5) comms=always reproduces the baseline md5 (B-41). Each row: reference, simulated, error, tolerance,
basis, source. Done when: `lunarsim verify` lists them and passes; tests.

## B-38 [DONE 12:03] (<= 2 h) CI gates (files: `.github/workflows/ci.yml` changes go in your report as a diff; LEAD applies)
A script `tools/ci/budgets.py` + tests: (1) per-page budgets on `site/dist` after a build (JS gzip per page entry,
data bytes fetched at load per page: list them from the Vite manifest and `prepare-data.mjs` outputs; thresholds in a
JSON file you propose); (2) schema-validate every data file that has a schema (catalog, routes, trajectories,
scene indexes, earth_link, scenario and trace samples) with jsonschema (add `jsonschema` to the `[full]` extra; report
the pyproject line); (3) a Node parity test runner hook: if `site/tests/*.mjs` exist, run them with `node --test`
(FRONTEND will add JS-vs-Python parity tests for the new formats). Report the ci.yml diff and the time it adds.

## B-35 [DONE 12:14] (<= 2.5 h) Story data and the number check (plan §4 B-35; schema agreed with FRONTEND via LEAD)
`data/stories/*.json` + `lunarsim/stories.py` (validator) + schema + tests. A story = ordered steps
{id, title, text (with {{r:key}} placeholders), camera shot name, highlight ids, mode switches, scene sample}. The
validator resolves every placeholder from a registry of sourced numbers: results tables (`results/*.csv`, keyed
table/row/column), the catalogue, the E20 law JSON, and (later) `results/table_E21.csv`; it fails on any unresolved
or unsourced number and on any digit typed directly in `text` (except years and units listed in an allow-list).
Draft three stories from existing results (text kept short; LEAD edits wording): "How far should the pads be?"
(E20 standoff law), "Why sharing rovers cuts the wait" (E1/E19 job rules), "Learned vs classical landing" (E15).
A fourth, "What Earth's horizon costs" (E21), as a skeleton with placeholders only.

## B-36 [DONE 12:29] (<= 2 h + compute in chunks) Static scenario gallery for the 3D world
12 curated scene packages (B-31 format) + `data/scenes/gallery.json` (title, one-line description in plain words,
the scenario flags, headline numbers with CIs from 20 seeds for the cell): phase {P1, P2, P3} × job rule {in-house,
marketplace} at 1 km pads; P2 marketplace at pads {0.5, 3 km}; P2 marketplace with comms {dte, dte+relay 0.8} and the
all-autonomous fleet under dte. Seed 3 for the replay. Budget ≤ 4 MB gzipped in total. Coordinate with LEAD before
running the 20-seed headline numbers (E21 may already have some of them).

# R-1 analysis and extension (queued 22 Oct 13:05). Order: B-43, B-44.

## B-43 [DONE 13:00] (<= 3 h, light) E21 analysis: paired effects, the delay-coverage law, delay-based break-evens
Stage A and B are in `results/E21a_comms_autonomy.csv` and `results/E21b_breakeven.csv` (stage C is running; add it
when it lands, same code). New `experiments/phase4/analyse_e21.py` (+ tests) writing `results/E21_fit.json` and
`results/table_E21_effects.csv`, `results/table_E21_breakeven_delay.csv`, plus figure-ready CSVs:
1. **Paired effects** (common random numbers: same seed across cells) with 95 % CIs from the per-seed differences:
   DTE vs always per autonomy mix (delivered t, urgent p90 and mean, within 24 h, blackout wait, operator peak); each
   relay level vs always; strategic and strategic+avoid vs strict at each coverage; stage B: +N rovers vs +0 and
   mast vs none at DTE and at p = 0.5, per policy.
2. **The delay–coverage law** per mix: fit urgent p90 (and mean) against relay coverage p on the stage A cells
   (try 1/(p + c) and exponential forms; pick by cross-validated error over seeds; report parameters with
   bootstrap CIs over seeds) and the coverage needed to reach 2× and 1.5× the full-coverage delay for each mix.
3. **Delay-based break-even** at p = 0.5 (stage B): the relay coverage (on the strict curve) that gives the same
   urgent p90 as (a) +1, +2, +3 rovers, (b) the strategic step, (c) the strategic step + 1 rover; with bootstrap
   CIs; and the implied "relay coverage worth one LTV" (LTV capital 45 M$/yr from the engine's classes).
4. **Operator-demand compression (H5)**: peak/mean ratio of linked operator demand vs coverage for the teleop and
   default mixes, against `n_operators`; flag cells whose peak exceeds the staffing.
5. Throughput: state plainly that the DTE loss equals the cargo bound for never-linked sites (compute the expected
   mass bound for ISRU/SCI_1/PSR destinations from the demand model and compare with the measured 225 t gap).
Done when: tests on synthetic tables (paired CI, law fit recovers known parameters, break-even inversion); the
report gives the key numbers with CIs in plain sentences.

## B-44 [DONE 13:36] (after B-43; <= 4 h) Real sun at each site (opt-in): replace the fixed night share for R-1's H6
H6 says Earth's 27.21-day elevation cycle beats against the 29.53-day lunar day (period ~347 d), so under direct
links "Earth up and Sun up" overlaps drift through the year. Testing it needs real illumination per site, not
`night_fraction`. Build an opt-in `illumination` scenario field: per site (and per leg, worst sample) hourly sunlit
fraction for 2028–2031 from the SPICE Sun vector (reuse tools/comms ephemeris code) and the B-34 horizon map
(+ the 0.53° solar disc), with night = sunlit fraction below a threshold (state it). The engine's night rule reads
it per site/leg when set (byte-identical when off). Data: `data/illumination/connecting_ridge/sun_link-v1.json`
(< 2 MB). Checks: BASE's yearly sunlit fraction against published Connecting Ridge illumination (the R-1 note and
Phase 3 notes cite values; e.g. Mazarico 2011 / Gläser); the engine reproduces the baseline with the field off.
Then a small stage D runner cell set in run_phase4.py: comms {dte, relay 0.5} × mix {default, strict} × sun
{night_fraction 0.15, real} × 20 seeds × start years 2028–2031, plus monthly throughput series to look for the
~347-day ripple. Report; LEAD runs stage D.

## B-45 [DONE 13:45] (after B-44; <= 3 h) Strict operator capacity in linked modes (H5 done properly)
B-43 showed that in linked modes the operator admission check sees only demand already linked, so peaks can exceed
`n_operators` even at full relay (teleop 3.37 vs 3.00 under "always"). That is bookkeeping, not operations. Add an
opt-in `comms.operators_strict: true`: when a vehicle's link comes up (or a job would start) and linked demand would
exceed `n_operators`, the vehicle waits for an operator (FIFO by job priority, then age); log `operator_wait_vehicle_h`
and the peak (now ≤ n_operators by construction). Byte-identical when off (and with comms off). Tests on a tiny
scenario. Then add a stage-A2 cell set to run_phase4.py: comms {always, dte, relay 0.1, 0.3, 0.5, 0.8, 1.0} × mix
{teleop_4s, default} × operators_strict × 20 seeds, and `analyse_e21.py` effects for it (operator waits and urgent
p90 vs the non-strict cells, paired). Report the expected runtime; LEAD runs it.

## B-46 [DONE 13:52] (small, <= 45 min; after B-45) Full-precision lander parity fixture for the JS test
F-34's node test replays the trajectory steps at the file's rounding (2.5e-5 m). For the 1e-6 m target, write
`tests/fixtures/lander_trajectory_parity.json`: for 2 episodes (CLPS classical p50 and the CLPS network p50) the
initial state and every step's raw action [a0, a1, a2], the sensor readings the pilot saw and the resulting state at
full float64 precision (repr), plus the env constants used. A Python test replays it through the env (exact). Tell
FRONTEND the path (via LEAD) so `site/tests/lander-trajectories.test.mjs` can assert < 1e-6 m.

## B-47 [DONE 13:55] (<= 1.5 h) Scene packages: landing-episode mapping fix and per-delivery priority/wait (F-36 needs)
1. Bug found by FRONTEND: `lunarsim/scene.py` `_nearest_trajectory` picks the episode nearest in |miss| among all
   four picks including failures, so successful landings point at the classical law's first_failure episode (a 150 s
   hover). Fix: successful landings choose among the successful picks (p10/p50/p90) by |miss|; failed landings
   choose the first_failure episode of the same class (or the nearest failure kind if the file has several). Test it.
2. Add per-delivery columns to the package (optional in the schema, so old readers still work): priority and
   wait_h (ready → delivered) for every delivery event, so the 3D world can compute "urgent 90 % delivered within,
   so far" live. Keep packages deterministic and within budget.
3. Rebuild every committed package (the 12 gallery scenes, the 5 samples) and the run-queue path's scene build
   (tools/actions/run_issue.py uses lunarsim.scene); check byte-determinism and the reproduction checks; update
   gallery.json if needed; rerun `python -m lunarsim.stories check`.

# R-1 revision round 2 (queued 22 Oct 14:15). Read `paper/r1/REVIEW_round1.md` first (§2 errors, §4 statistics,
# §5 missing analyses M1-M14, §7 required changes). Order: B-48, B-49. LEAD runs the suites.

## B-48 [DONE 14:55] (<= 3 h) Censored urgent-delay metrics, the new E21 cells, and round-2 result files
1. **Metrics (comms-on runs only, so the baseline md5 cannot move):** add to `CommsModel.summary()`:
   `prio1_completion_share` (priority-1 items delivered in the year / priority-1 items ready in the year),
   `delay_prio1_p90_censored_h` and `delay_prio1_mean_censored_h` (every priority-1 item ready in the year; an
   undelivered item counts with the censored wait = horizon − ready; the p90 is then a lower bound when
   completion < 90 %: report a flag `delay_prio1_p90_censored_is_bound`), and the same completion share for all
   cargo by class (`completion_share_bulk`, `completion_share_landed`). Also `delivered_bulk_kg_in_horizon` and
   `delivered_landed_kg_in_horizon` (non-bulk), so the throughput split needs no inference.
2. **Round-2 files:** a `--round r2` option (default r1) in run_phase4.py so new runs write
   `results/E21{a,b,c,d,a2}_*_r2.csv` and `table_E21_r2.csv`; r1 files stay untouched for the record. Engine
   dynamics are unchanged, so every r1 metric must equal its r2 value seed by seed: add a check to the analysis.
3. **New cells (referee M1, M6, M8, M12, M13, M14; M7 = your A2):**
   - stage A: relay coverage 0.05, 0.6, 0.7 for all six mixes;
   - stage B: `strategic+avoid` alongside strict and strategic at DTE and p = 0.5; and strict/strategic with +0 and
     +1 rover at p = 0.2 and 0.8;
   - stage E (`e21e`, sensitivity): relay mean gap 2 h and 24 h and a periodic relay (gap pattern from the LCRNS
     reference orbit period in the R-1 note; a few lines in `_relay_intervals`), at p = 0.1 and 0.5, strict and
     teleop; intervention rate ×0.5 and ×2 for strategic and strategic+avoid at DTE and p = 0.5; plume keep-out on
     (1 km / 0.5 h) at DTE (Phase-2 mix) and p = 0.5 (strict); ISRU with local feedstock (no CONSTR→ISRU bulk haul)
     at DTE and always for the Phase-2 mix, strict and teleop. All 20 seeds, start year 2028 + seed mod 4.
4. Report the runtime estimate per stage and the cell counts. Tests for the new metrics on a tiny scenario
   (completion share with a never-linked destination; censored p90 equals the uncensored one when all are delivered).

## B-49 [DONE 15:00] (after B-48; <= 3 h) Analysis for round 2 (analyse_e21.py, reads the r2 files)
Referee M2-M5 and the statistics notes:
- **Throughput split** (M2): bulk vs landed cargo delivered, per mix and link regime, paired effects; the 200 t/yr
  CONSTR→ISRU feedstock stated; landed cargo at 3 km pads under DTE.
- **Censoring** (M4): completion share of priority-1 items next to every p90; censored p90 with its bound flag.
- **Robust paired effects** (M5, S2): for the main delay comparisons, the paired log-ratio (geometric mean ratio)
  with a t interval and a Wilcoxon signed-rank p; medians across seeds next to means.
- **Per start year** (M3): key cells by start year (2028-2031); year-blocked intervals; flag the 2028 stranding.
- **Break-even** (M5, S4): bootstrap with all draws (2,000), report the share of non-positive draws and an upper
  bound "poorly determined" when it exceeds, e.g., 200 M$; paired bootstrap of Δp(strategic) − Δp(+1 rover); drop
  the law-based column (the referee's S5).
- **Operators** (S11, E12): absolute peaks and seeds over staff; the A2 strict-limit effects (operator waits, urgent
  delay, completion) paired with stage A; "full relay = always" checked per mix (the referee says it fails for
  teleop under the soft pool).
- t intervals (not 1.96 SE) for cell means (E20). Write `results/E21_fit_r2.json` and the `_r2` tables; keep r1.

## B-50 [DONE 15:15] (<= 2 h, plotting only; LEAD allows you to edit `paper/r1/make_figures_r1.py` for this task) R-1 figures for round 2
Memory is too tight for a second suite (LEAD runs the r2 suites); this task is light. Update the figure script to read
the round-2 outputs (`results/*_r2.csv`, `E21_fit_r2.json`, the r2 figure CSVs from analyse_e21; fall back to r1 with
a printed warning while r2 is incomplete) and apply the referee's W11:
- Fig. 1: elevation shading instead of the hillshade (the dark shadow region hid half the map), routes readable on
  it (thin dark outline under each route), and say in the title which direction of each leg is drawn.
- Fig. 2: throughput split into two panels: lander (landed) cargo and bulk regolith; Earth-always reference lines.
- Fig. 3: censored urgent p90 (lower bound where completion < 90 %, drawn hollow) with t intervals on the log scale
  computed on log values (no bars reaching 5 h), markers offset per fleet, no fitted law curves (the referee's S5).
- Fig. 4: a panel of paired differences vs the strict fleet at p = 0.5 (Δ urgent p90 with t intervals) for +1/+2/+3
  rovers, strategic, strategic+avoid, strategic + 1 rover; equivalent-coverage labels with their bootstrap intervals.
- Fig. 5: absolute peak of linked operator demand vs coverage, the staffing line at 3, the hard-limit (A2) cells
  overlaid, seeds over staff annotated; no "always" point.
- New Fig. 6: per start year (2028-2031), the two primary comparisons (DTE vs always throughput; strategic vs strict
  urgent p90 at p = 0.1), to show the calendar effect (2028).
Run it on the current r1 data copied as r2 into a scratch results folder to check the code paths; do not commit.

## B-51 [DONE 15:45] (small, now; light) Simulator page budget counts its classic scripts and the lazy Plot chunk
FRONTEND's F-37 page loads the engine as classic scripts (`simulator/engine/*.js`) plus a lazy Plot chunk (~126 kB
first load). Teach `tools/ci/budgets.py pages` to count classic `<script src>` files and declared lazy chunks for a
page (a `lazy` list in budgets.json, reported separately, budgeted at today + 25 %), set the simulator entry, test.

## B-52 [DONE 18:32] Earth-link samples per lighting route
F-35 draws Earth-link posts from the night (slope-only) route samples; lighting routes differ (BASE→PSR at 270°). Add
samples for every B-32 route (all five lightings) to the link pipeline (masks + link stages), a samples file v2 or an
extra block, keep the engine's night-route rule unchanged (byte-identical E21), and tell FRONTEND the keys.

## B-53 [DONE 15:55] (small; after B-52 or now if waiting) Story numbers get a `label`
F-38 needs a short display label for every story number (the page carries a 49-key label map for now). Add an
optional `label` (≤ 40 characters, plain words) to `numbers.*` in story-v1 (schema + resolver passes it through to
`resolved/*.json`), draft labels for the four stories' numbers, rebuild resolved files, tests. Tell FRONTEND (via
LEAD) when done so the page drops its map.

## B-54 [DONE 18:46] Two gallery scenes for the Earth story
The Earth's-horizon story (data/stories/earth-horizon.json, round 2) needs scenes that match its text. Add to
`experiments/phase4/gallery.py` (group "earth"), build and export them like the others, 20-seed headlines included:
- `P2-comms-relay-0.1`: "A relay a tenth of the time" — dte+relay at p = 0.1, all supervised rovers, strict policy
  (the story's relay step quotes the supervised-strict cell).
- `P2-comms-dte-strategic`: "Rovers that drive out of sight" — direct links only, all supervised rovers, strategic
  policy (the story's autonomy step).
Keep budgets (world data) honest. Tell LEAD the package ids when published; LEAD switches the story's step scenes.

## B-55 [DONE 19:16] Why strategic driving under DTE collapses in 2028 (paper R-1, referee E17)
E21 r2 stage A, supervised strategic, DTE only, by start year: delivered 113 / 508 / 536 / 543 t (2028-31) and
rover-hours waiting for Earth 41,026 / 34,201 / 21,362 / 23,117 (strict: ~1,000 every year; always-linked ~519-542 t).
So strategic rovers strand (wait for Earth where it never or rarely rises) every year, the spare fleet absorbs it
in 2029-31, and in 2028 it does not. Find the mechanism with data, no new suite:
1. Stranding events (re-run a handful of seeds with the existing trace/event hooks, single process): where a rover
   waits for Earth > 24 h (site or route point), when (hour of year), how long, why (intervention needed with no
   link; check the strategic policy's rule), and whether it ever resumes. Per seed: time of each rover's first
   stranding; fleet share stranded over the year (monthly).
2. The calendar: monthly Earth-link fraction 2028-2031 at the stranding locations, BASE, DEPOT, CONSTR, the pads
   (from the v1/v2 link files); and the 2028 vs 2029-31 demand (landings, items, destinations by month) so we can
   tell geometry from demand. Say which explains 2028 (or both), with numbers.
3. Write `results/E21_strategic_years.json` (plus a small figure-ready CSV if useful) and a short report section;
   a test that the file exists and is consistent with E21a_comms_autonomy_r2.csv by start year.
4. While at it: rebuild the older earth gallery cells (P2-comms-dte, P2-comms-relay-0.8, P2-comms-dte-autonomous)
   with E21's start-year rule (2028 + seed mod 4) so every earth scene's headline matches the paper; one
   commit-ready set, budgets checked.

## B-56 [DONE 19:21] budgets.py covers what F-40 part 6 could not express
FRONTEND measured every 3D page after entering 3D (report "F-40 PART 6 DONE 19:00") and found four cases the tool
cannot count: (a) computed URLs (the horizon map chosen by sun angle, the per-vendor GPU benchmark): allow declared
glob patterns per page with "max" or "sum" semantics; (b) the stories page's ?s= variants (budget the heaviest
story); (c) fonts (count the preloaded and @font-face files a page uses); (d) lazy CSS as its own field, not in data.
Keep every current entry passing; tests.

## B-57 [DONE 21:37] R-1 Stage F: a bounded-wait strategic rule (tests the paper's "middle rule", Section 6)
B-55 showed the two ends: `strategic` waits wherever an intervention stops it (one route point dark Jan 2028 - Jul
2029 captures the fleet), `strategic+avoid` (look-ahead) never commits a leg with a never-linked sample (so it never
serves ISRU and loses ~200 t/yr). Test the rule in between:
1. **Policy `strategic+bound`** with parameter `bound_h`: as strategic, but before committing a leg, look at the
   leg's route samples at the times the rover would pass them; if any sample's next link window (from the known
   link series: Earth's geometry is predictable, so the operator has the forecast) starts more than `bound_h` after
   the pass, do not commit (defer as look-ahead does). Same intervention model as strategic. Existing policies and
   every E21 r2 row must stay byte-identical (recompute 3 cells incl. strategic DTE; baseline md5 unchanged).
2. **Stage F** (`run_phase4.py e21f --round r2`): all-supervised fleet; DTE only, relay 0.1 and 0.5; bound_h in
   {24, 72, 168, 720}; 20 seeds, E21 year rule, common random numbers with stage A. 12 cells, 240 runs. Write
   `results/E21f_bounded_r2.csv`. Write each run's row as soon as it finishes (also for the other stages: a reaped
   job must not lose finished runs).
3. **Analysis** (`analyse_e21.py`, written into `E21_fit_r2.json` under "bounded" plus `table_E21f_bounded_r2.csv`):
   paired against strategic and against look-ahead at the same link regime: tonnage, bulk, lander cargo, urgent
   completion, censored p90 (geometric-mean ratio, Wilcoxon, median), rover-hours waiting for Earth, by start year
   (2028 matters most). Which bound, if any, keeps the ISRU cargo and avoids the 2028 collapse?
Runs: foreground chunks `--max-seconds 540`, `--workers 2` at most (8 GB machine, three sessions). Tests for the
policy on a tiny scenario (bound 0 = look-ahead-like on never-linked samples; bound infinite = strategic).

### B-57 amendment (LEAD, after BACKEND's design question)
- Run both bound variants: `bound_never: refuse` (never-linked samples count as an infinite wait: equals look-ahead
  with deferral limit = bound) and `bound_never: strategic` (bound on finite forecast waits only; never-linked samples
  handled as plain strategic does). 24 cells.
- Plain strategic is clairvoyant only about never-linked samples (an infinite draw is refused and re-drawn at job
  start; a long finite draw is accepted and waited out). Measure it: (1) a no-clairvoyance variant
  `never_linked: strand` of plain strategic (an intervention on a never-linked sample strands the rover there for the
  rest of the year), at DTE, 0.1 and 0.5 (3 cells); (2) from existing counters, refusals / re-draws caused by
  infinite draws per run and by start year for strategic, look-ahead and strict; (3) the legs with at least one
  never-linked sample (how many of the 70 main-network legs).
- If anything changes an existing E21 r2 row, stop and tell LEAD first.

## B-58 [DONE 21:40] Horizon outlines for the "Earth's sky" explorable (F-41)
Export `data/comms/connecting_ridge/horizons_dark_sample.json` (schema + test): the terrain horizon elevation by grid
bearing (0.1° steps over the bearings Earth can occupy, about -12° to 12°, or the full circle if cheap) at BASE and at
the 2028 dark sample (#188, its xy and the leg), for the 2.5 m antenna, from the same LOLA horizon masks B-40 used,
plus the source sha256s. Also the monthly link fraction 2028-2031 of the ISRU->CONSTR leg (share of hours with every
sample linked, and with the dark sample alone). Tell FRONTEND the keys.

## B-59 [DONE 22:03] How fast must help come where Earth never rises? (queued 22 Oct 21:55)
B-57 showed plain strategic's DTE result rests on the free re-draw at never-linked samples (redraw 425 t/yr; strand
42 t/yr; strict 307 t/yr). The real answer lies between, and depends on how long a rover that needs help at a point
that never sees Earth waits for it (another rover parking within line of sight as a local relay, a crew, a tow).
1. **Policy:** `never_linked: "rescue"` with `rescue_h` (h, >= 0; required with "rescue", rejected otherwise): an
   intervention drawn on a never-linked sample is resolved after rescue_h (the rover waits there, then drives on).
   The helper's own time is not modelled (optimistic; say so in the comment and the schema description). Counters
   `blackout_rescues_never_linked` and `blackout_rescue_vehicle_h` in rescue runs only. Schema + tests (rescue 0 vs
   redraw on a tiny scenario; a large rescue_h approaches strand). No existing row may change (same identity checks
   as B-57).
2. **Stage G** (`run_phase4.py e21g --round r2` -> `results/E21g_rescue_r2.csv`): plain strategic, all-supervised,
   DTE only (with a relay nothing is never-linked; B-57 showed strand = strategic there), rescue_h in
   {0, 24, 72, 168, 720}, 20 seeds, E21 year rule, common random numbers with Stage A. 5 cells, 100 runs.
3. **Analysis** (`analyse_e21.py rescue` -> `E21_fit_r2.json["rescue"]` + `results/table_E21g_rescue_r2.csv`):
   per level, paired against strategic (redraw), strict and look-ahead (Stage A, DTE), overall and by start year:
   tonnage, bulk, lander cargo, urgent completion, censored p90 (GM ratio, Wilcoxon, median), waiting, rescues per
   run and rescue hours. **Break-even rescue time** against strict for tonnage and for urgent completion: the
   crossing of the paired mean differences, interpolated in log(1 + rescue_h), with a 2,000-draw seed bootstrap
   interval like `breakeven_delay` (report "beyond 720 h" / "below 0 h" when it does not cross inside the range).
4. **Pool diagnostic (your question 1):** from the code, one line each: are items blocked for every free rover
   filtered before the 40-slot cap for strict and for the look-ahead? If not for strict, measure the share of the 40
   slots held by blocked items under DTE (seed 0, each start year) into `bounded.pool_starvation.strict`. No pool
   variant: the paper gets a limitation sentence.
Runs: foreground chunks `--max-seconds 540`, `--workers 2` at most.

## B-60 [DONE 22:38] Round-2 referee check: help for any long wait, and three diagnostics (queued 22 Oct 22:25)
The internal round-2 referee (paper/r1/REVIEW_round2_internal.md) asks, as its first required change: Stage G rescues
only at samples never linked in 2028-2031, but the 2028 dark sample (#188) is dark for 18 months and is waited out.
No operator would help one rover within a week and leave another for 18 months.
1. **Policy:** `rescue_scope` with `never_linked: "rescue"`: `"never_linked"` (default, = B-59) | `"any"`: every
   strategic intervention wait longer than rescue_h ends after rescue_h (never-linked ones too). Same counters (count
   every capped wait). Schema + test (scope any, rescue_h large = plain strategic with rescue at never-linked only;
   rescue_h 0 = no intervention waits at all). No existing row may change (same identity checks).
2. **Stage G2** (`e21g2 --round r2` -> `results/E21g2_rescue_any_r2.csv`): plain strategic, all-supervised, DTE,
   rescue_scope any, rescue_h {0, 24, 72, 168, 720}, 20 seeds, common random numbers with Stage A. Single process,
   foreground, `--max-seconds 540` (memory is short: the system killed a background pytest tonight).
3. **Analysis:** as `rescue`, into `E21_fit_r2.json["rescue_any"]` + `results/table_E21g2_rescue_any_r2.csv`: against
   strategic, strict, look-ahead and the B-59 level of the same rescue_h; by start year (does quick help fix 2028?);
   break-even against strict for tonnage and urgent completion.
4. **Diagnostics** (into `E21_fit_r2.json` next to the blocks they support; no new stages):
   a. N7: bounded rule (bound 24 h, never-linked as strategic), all five 2028 seeds: share of daily samples with the
      40-slot pool full, and the share of slots held by CONSTR->ISRU items (`bounded.pool_starvation.all_2028_seeds`).
   b. N3: Stage A strategic under DTE, 2028 seeds: urgent items made ready and delivered by month, and the mean number
      of rovers not stranded by month (how do 75 % of urgent items arrive while 89 % of the fleet is stranded
      May-December?) (`strategic_2028_urgent` in `E21_strategic_years.json` or the fit file, your choice).
   c. One line each: does the swap test (B-55) fix the landings but redraw the manifests? Why does the paper say
      2,404 route cells (Sections 1, 3.1) and 283 of 2,421 route samples (5.4); are they different things?

# ── R-1 follow-up: the three checks the paper names as open (owner's go-ahead, 23 Oct 10:37) ──────────────
The paper's headline (Stage G2): under DTE, help within a week for any held strategic rover gives within 5 % of the
always-linked tonnage in every start year. It names three gaps: nobody checked that a helper can park in line of
sight of the dark points; the helper's own time is not modelled; and later years are not checked (the 2028 dark
spell "should recur" with the ~6-year beat of the anomalistic and draconic months, 5.997 yr). Do them in this order,
one report each. Rules as always: no existing E21 row may change (identity checks as B-57); every new constant
carries a flag and source; single process, foreground chunks with `--max-seconds 540`; peak RSS in every report.

## B-61 [DONE 12:10] Can a helper park where it sees both Earth and the held rover? (data only, no engine change)
1. **Where help is needed.** Rerun Stage G2's 168 h cell and its 0 h cell (DTE, 20 seeds, same CRN; not written to
   any results CSV) with a per-sample tally of capped waits: sample id, count, held rover-hours before the cap, by
   start year. Plus the 283 never-linked samples and the 2028 dark sample #188 even if untallied. This is the set H.
2. **Candidates.** For each sample in H: (a) every other route sample within 3 km straight-line (masks and hourly
   DTE series exist); (b) only for samples with no route-sample solution, off-route points on a 40 m grid within
   1.5 km, with masks and hourly any_part series computed the B-40 way (2.5 m antenna, 5 m tile + 80 m far DEM).
3. **A parking point works for sample s** when: terrain line of sight from it to s, 2.5 m to 2.5 m
   (`Terrain.los_clearance_m` > 0; also report with a 1 m clearance margin); it is reachable: on the route network,
   or an expert A* path (`lunarsim.rover.expert.plan`, no lighting term) from the nearest route sample exists, and
   give its length.
4. **Per sample in H:** the best parking point (shortest drive from s; also its network drive distance from BASE),
   its DTE link fraction 2028-2031, and the **effective help delay**: for every hour s is unlinked, the hours until
   the best parking point (and until any working point within 1.5 km) is linked. Summarise as the share of tallied
   held rover-hours (weights from step 1) where a working point gets a link within 0, 24 and 168 h. Name the
   samples with no working point at all.
5. **Spotlights, one line each:** #188 (2028: can a parked helper near it see Earth during its dark spell?); the
   ISRU plant (never sees Earth: is there a point that sees both ISRU and Earth, and how far?); the legs with
   never-linked points.
Output: `data/comms/connecting_ridge/parking-v1.json` (schema in `lunarsim/schemas/`, sha256s of its inputs, a
test) and `results/E21_parking.json` (summary). New earth_link.py stage(s) `tally`/`parking` as you see fit.

## B-62 [DONE 12:40] The helper's own time (engine + Stage H)
1. **Policy** (comms, with `never_linked: "rescue"`, `rescue_scope: "any"`): `helpers: {"n": k, "home": "BASE",
   "service_h": S, "parking": "parking-v1.json", "from_fleet": bool}`. When a strategic intervention wait exceeds
   rescue_h (now the call threshold), a helper is called at the stop; the wait ends at the earliest of its natural
   end and: (first free helper slot after the call) + drive home -> s's best parking point (network distance + A*
   leg, fleet's nominal speed) + wait for the parking point's own link + S. The helper is booked first-fit in an
   interval list (like `op_segs`) for drive there + link wait + S + drive back home. No working parking point -> no
   help (natural wait; never-linked -> strand). The helper's own driving needs no link (Assumed; say so: still
   optimistic, but much less). S: pick a sourced or flagged value (an intervention session) and add S x 2 as a
   sensitivity. `from_fleet: true` takes the helper out of the hauling fleet (same vehicle count as Stage A);
   false adds it (one extra vehicle). Counters: calls, helps, unserved calls, helper busy hours, call -> release
   hours (mean, p90). Schema + tests (helper with zero drive and S = 0 equals G2 at rescue_h; no parking -> strand).
2. **Stage H** (`e21h --round r2` -> `results/E21h_helper_r2.csv`): plain strategic, all-supervised, DTE, 20 seeds,
   CRN with Stage A: dedicated helper k = 1 at thresholds {24, 168} h; k = 2 at 24 h; from the fleet k = 1 at
   {24, 168} h; S x 2 at the 24 h dedicated cell. Reference: strict with one extra rover under DTE (reuse the cell if
   it exists, else run it), so "a helper" and "one more hauler" compare at the same vehicle count.
3. **Analysis** (`analyse_e21.py helper` -> `E21_fit_r2.json["helper"]`, `results/table_E21h_helper_r2.csv`): per
   cell, paired against strict, strict + 1 rover, G2 at the same threshold (the ideal helper) and always-linked
   strategic: tonnage (overall and by start year; 2028!), urgent completion, censored p90, helper utilisation,
   helps per run, call -> release delay. One line: does a real helper keep the G2 headline, and in which years not?

## B-63 [DONE 13:36] Later years: does the 2028 dark spell recur? (data, then Stage J)
1. **Data.** Ephemeris 2032-01-01 to 2046-12-31 (with 2028-2031 that is 19 years, more than the 18.6-year nodal
   cycle and three ~6-year beats), the same SPICE setup. Check that Earth's grid bearing stays inside the masks'
   wedge (b0 +/- 12 deg); if not, extend the masks and say by how much. Hourly DTE any_part series for every v1
   sample, site and pad -> `earth_link-v3-samples.json.gz` (2032-2046; same format; the v1/v2 files unchanged).
2. **The prediction.** Per year 2028-2046: hours linked at #188 and its longest dark spell; per sample, hours
   linked per year; which of the 283 never-linked samples ever see Earth in 2032-2046; for the main-network legs,
   the longest dark spell of any sample per year. Is there a 2028-like year (a used-leg sample dark from January for
   six months or more), when, and is the spacing ~6.0 years? Fit or periodogram the annual series at #188 and say
   what the period is, with honest uncertainty from 19 points.
3. **Stage J** (`e21j`): the engine reads the v3 file only when asked (`link_series`); start_year 2032-2046 allowed
   only with it; never-linked defined over the file's own span (report how many). DTE: strict, strategic
   (re-draw), strategic G2 at 168 h, and the best Stage H cell; start years 2032-2046 x 5 seeds (CRN by seed).
   Output `results/E21j_years_r2.csv`; analysis `analyse_e21.py years` -> `E21_fit_r2.json["later_years"]`: tonnage
   by start year per policy; do the collapses come back where the dark spells do, and does help within a week hold
   in every year?

## B-64 [DONE 14:48] How much does the link file's end move the 2028-2031 results? (robustness only)
B-63's addendum found that a wait running past a sample's last link-up in the v1 file counts as never linked
(re-draw). For most samples that is the last ~10-13 days of 2031; for five rarely linked samples it is most of the
series. Measure it. Run the 2028-2031 start years with link windows that continue into 2032-2050 (v1 then v3). An
engine option or a cached joined file is fine, but do not commit another large data file; record its sha256 in the
results. Cells, DTE, 20 seeds, same CRN: Stage A strict, strategic and look-ahead (all-supervised); Stage G2 at 24
and 168 h; Stage H dedicated k=1 at 24 h. Output `results/E21_edge_check_r2.json` only, with no rows replaced: per
cell, the paired difference against the committed row in tonnage, urgent completion, censored p90 and re-draws
per run, overall and by start year. One line: does any number the paper quotes move by more than its last printed
digit? Single process, foreground, `--max-seconds 540`.

# ── Phase 5: Lunar ATC (owner's request 27 Oct; PLAN-phase5.md follows once the research notes are in) ─────────
The owner's direction: LunarHaul becomes the test bed for "Lunar ATC", an on-Moon traffic network that lets
rovers, hopper drones and robots of different companies talk directly (robot to robot, multi-hop through each
other and a base computer), team up on heavy jobs, share jobs, roads and chargers, and keep working when Earth is
out of sight. The core experiment will compare fleets WITHOUT the network (owners alone, coordinated by hand
from Earth; or one pooled dispatcher on Earth that works only while Earth is in view) against fleets WITH it
(decentralised bidding on the Moon by a learned bidding policy, over a terrain-limited robot radio mesh), over
2028-2046 with R-1's Earth-link windows. B-70 needs no research input and starts now; B-71 onward follow with
the plan. Rules unchanged: single process, foreground, --max-seconds 540 chunks, cache in .cache/, no git.

## B-70 [DONE 10:22] Robot-to-robot radio visibility on the Connecting Ridge (data product)
Why: every "with the network" result depends on which robots can hear each other, and that depends on terrain.
Steps:
1. `tools/atc/mesh.py` (pattern: tools/comms/parking.py, reuse `los_batch` and Terrain.los_clearance_m).
   Points: every route sample of earth_link-v1-samples (2,421), every site and pad point, and the base computer
   (the BASE site, antenna on the 10 m mast). Antenna heights: rovers 2.5 m, small robots 1.0 m, base 10 m.
   For every pair within 10 km and each height combination (2.5-2.5, 2.5-1.0, 1.0-1.0, 2.5-10, 1.0-10): straight-
   line distance, terrain clearance of the ray (m), LOS yes/no at 0 m and at 1 m margin, and the first-Fresnel-zone
   clearance ratio at 2.4 GHz and at 400 MHz (h_clear / r_F1 at the worst point). Steps `pairs --part i --parts N`
   (cached, resumable) and `build`.
2. Output `data/atc/connecting_ridge/mesh-v1.json.gz` (compact: index-pair arrays, uint8/int16 encodings, a
   `.sha256`), schema `lunarsim/schemas/mesh-v1.schema.json`, and a summary `results/ATC_mesh.json`: share of
   pairs in LOS by distance band (0-0.5, 0.5-1, 1-2, 2-5, 5-10 km) per height combination; the route network's
   connectivity if a link needs LOS and d <= R for R = 1, 2, 5, 10 km (number of components, share of samples
   that reach BASE in 1, 2, 3+ hops); samples with no LOS neighbour within 2 km (list them; they are where a robot
   is radio-isolated); the same for "LOS to BASE mast directly".
3. `lunarsim/atc/__init__.py`, `lunarsim/atc/radio.py`: a link model that reads the file: link(a, b, h_a, h_b,
   d_max, margin_m, fresnel_min) -> bool, and neighbours/hops queries on positions given as sample indices. Range
   and margins are parameters (defaults will come from the research note; use 5 km and 0 m for now and flag them
   as provisional in the docstring).
4. Tests `tests/test_mesh.py`: symmetry; a synthetic smooth sphere of the Moon's radius reproduces the horizon
   formula d = sqrt(2 R h1) + sqrt(2 R h2) (R = 1737.4 km; 2.5 m both ends -> 5.89 km) within one DEM cell; a flat
   synthetic DEM gives LOS for every pair; a synthetic ridge blocks the pair across it; the file's sha256 matches.
Done when: file, schema, summary and tests exist; tests pass; the report gives the headline numbers (how
connected the route network is at 2, 5 and 10 km; how many samples are radio-isolated) and the runtime/memory.

## Phase 5 plan is in `.team/PLAN-phase5.md`. Read it, then §6 of `research_notes/Lunar ATC/multi_owner_allocation.md`
## and "What this means for our simulation" in `traffic_and_safety.md`. Tasks below run in order; each ends with a
## report and a message to LEAD, who commits. New code lives in `lunarsim/atc/`. Old scenarios, results and tests
## must not change (run the full pytest file by file at the end of each task and say so).

## B-71 [DONE] Real vehicle classes, hoppers and the "p5" scenario family
Why: the research found the repo's LTV (1,500 kg, ~114 km per charge) matches neither NASA's chosen Phase-1 LTVs
(Astrolab CLV-1 ~907 kg, >9.7 km/h; Lunar Outpost Pegasus >14.5 km/h, no arm; NASA: 80 kg payload, 10 km per
charge, 6 km/day remote) nor the cargo class (Astrolab FLEX 1,500-2,000 kg). Table A of
`vehicles_comms_internals.md` has every value with its source.
Steps:
1. Add classes to the catalogue (do not edit existing ones): `LTV1_CLV1`, `LTV1_PEGASUS` (Phase-1 crew-sortie
   rovers that can carry small cargo when not on a crew sortie: payload 80 kg nominal, sweep 80-300), `CARGO_FLEX`
   (2,000 kg, 2 decks), `CARGO_EAGLE`, `MAPP_SMALL` (250 kg vehicle, 200 kg payload), `HOPPER_MOONFALL` (~250 kg
   wet; 50 km total over 14 days of hops; payload small, sweep 5-20 kg; flies over terrain, so it ignores roads
   and road rules but not landing closures), `HOPPER_MICRONOVA` (8-10 kg, 25 km total). Each value carries a
   source string and a confidence; unknowns (battery kWh of the LTVs) are marked ASSUMED with a sweep. Energy:
   reuse the existing Wh/km model; the 10 km per charge of Phase-1 LTVs is the binding fact.
2. Owners: each vehicle has an `owner` id. A "p5" scenario family (`scenarios/p5/*.json`): the Moon Base
   2029-2032 manifest (v2's Phase-2 demand), 3 owners by default (e.g. owner A: CLV-1 + FLEX; owner B: Pegasus +
   Eagle; owner C: MAPP + 2 MoonFall hoppers + a utility robot), variants with 2 and 5 owners and a 50/35/15
   split; load variants at about 10, 30 and 60 % fleet utilisation (scale demand; print the measured utilisation).
3. Team lifts: an item heavier than every single vehicle's capacity but not a pair's (payload about 0.3 of the
   pair's combined vehicle mass is the one measured case, Krawciw et al.) needs two vehicles; `team_lift_share`
   0, 10, 25 % of items (re-draw item masses with the same seed).
4. Tests: classes load and validate; p5 scenarios run one year under `marketplace` and `inhouse`; mass
   conservation holds; old catalogue ids and old scenario results are byte-identical.
Done when: classes, scenarios and tests exist; the report gives the measured utilisation per load variant and a
table of every new parameter with its source.

## B-72 [DONE] Where decisions are made: Earth gating, robot radio, messages, an elected leader
Why: this is the "without vs with the network" machinery for paper P-A.
Steps:
1. `lunarsim/atc/regimes.py`: decision places, each a wrapper around an existing allocator:
   - `A_EARTH`: each owner's control room on Earth decides only while its gateway (BASE) is linked to Earth (R-1
     `earth_link-v1/v3`, `any_part`). Two fallbacks, both run: `strict` (no new assignment while dark) and
     `plan_ahead` (before loss of signal, upload a queue for the expected blackout, built from the published
     landing schedule). Cross-owner conflicts (shared pad apron, charger; single-lane road once B-77 exists) are
     settled by hand: a delay `t_hand` (default 2 h, sweep 0.5-8 h), possible only while Earth is in view. No
     cross-owner team lifts.
   - `A_MOON`: each owner alone, but its robots coordinate among themselves on the Moon (the owner's own mesh).
   - `B_EARTH`: one pooled dispatcher on Earth (marketplace; central_assign as an alternative), active only while
     Earth is in view, `strict` and `plan_ahead`; `B_EARTH_RELAY` with relay coverage 0.8 and 1.0 (R-1's model).
   - `C_LEADER`: pooled; an elected leader on the Moon (the base computer; any robot if it fails) runs the
     marketplace for the robots it reaches through the mesh (B-70 radio, multi-hop); robots outside its
     partition act on their last instructions. Base computer failure as a process (MTBF sweep, default 2,000 h,
     repair 24 h); leader re-election delay 30 min (assumed; CADRE wakes about every 30 min).
   - `O_ORACLE`: pooled marketplace with perfect, instant information (the v2 marketplace as is).
2. Positions: at each decision epoch compute every vehicle's position as a route-sample index, interpolated
   along its current leg from the job plan's segments, so B-70's link model answers "who hears whom". Evaluate
   the mesh at dispatch epochs and message events only, not every simulated minute.
3. `lunarsim/atc/messages.py`: delivery between robots: hop latency 10 ms (assumed); per-message loss
   Bernoulli p in {0, 0.10, 0.25, 0.40} and a Gilbert-Elliott burst variant (mean burst ~10 messages, assumed);
   multi-hop relay through any robot or the base mast; a counter of messages per robot-hour.
4. Degenerate checks (must pass before B-73), in `tests/test_atc_regimes.py`: `B_EARTH` with coverage 1.0
   equals the pooled marketplace on the same seeds (identical event trace); `A_EARTH` with coverage 1.0 and
   t_hand 0 equals `inhouse`; `C_LEADER` with perfect radio equals `O_ORACLE`.
5. Metrics added to the run summary: urgent delay mean and p95, on-time share, deadhead share, utilisation,
   share of time each regime could not assign, backlog at the end of each blackout, messages per robot-hour.
Done when: regimes run on the p5 scenarios for a 2028 and a 2038 start year; degenerate checks pass; a smoke table
(5 seeds) of every regime at 30 % load shows the expected ordering or explains why not.

## B-73 [DONE] The on-Moon auction and cross-owner team lifts
Steps:
1. `lunarsim/atc/auction.py`: `C_AUCTION`, a decentralised sequential single-item auction with rebroadcast of
   the previous winners each round (Otte et al.), or a CBBA-lite with bundle depth 1, 2 or 5. Bids are the
   marginal insertion cost the marketplace already computes. Each robot knows only the items and bids that reached
   it through the mesh. Conflicts follow the CBBA rules (higher bid, then lower id); round limit N_items x mesh
   diameter.
2. Team lifts across owners: a two-phase commit (both robots confirm) with a rendezvous timeout (default 1 h,
   sweep 0.5-2 h). If the partner does not arrive, the item returns to the pool and the event is counted (failed
   meetings, wait hours). Owners-alone regimes may pair only their own robots.
3. Checks: perfect links + depth 1 equals the pooled marketplace's assignments on the same seeds; on 200 random
   small instances the total cost is within a factor 2 of the Hungarian optimum (SSI bound) and the score >= 50 %
   of optimal (CBBA bound; a 2025 paper says it can fail, so a failing case is a finding: report it); no item is
   assigned twice after convergence.
Done when: tests pass; a smoke table of C_AUCTION vs O_ORACLE at loss 0 / 0.10 / 0.25 / 0.40.

## B-74 [DONE] The learned bidding policy (the "neural" part, honestly sized)
Steps:
1. Features per (robot, item) pair, only what the robot could know locally (12 or fewer): its marginal insertion
   cost, item age, priority, mass / capacity, distance to origin, battery state, hours to the next night, link
   state to BASE, number of robots it hears, its queue length, whether a team partner is needed, deadline slack.
2. Model: MLP 12-32-32-1 (~1.5k parameters, torch CPU) whose output is a correction added to the hand-built bid;
   and a linear model on the same features as the honest baseline.
3. Training: imitation of `O_ORACLE` with DAgger (5 iterations: roll out the current policy, label each auction
   state with the oracle's choice, aggregate, retrain). Train on seeds 1000+, tune on 2000+, evaluate on 1-30
   (never seen). Optional: a short cross-entropy-method fine-tune on total urgent delay, only after timing one
   sim-year; drop it if it does not help on the tuning seeds.
4. Out-of-distribution tests: other fleet sizes, owner mixes, loss rates, loads and start years. Guards: starved
   items (age > 7 days), refused team lifts, deadline gaming.
5. Export `data/policies/atc_bid_v1.json` + `.check.json` (the lander-policy pattern, so the site can run it),
   with the training record (data size, epochs, losses, wall time).
Single process, `--max-seconds 540` chunks; tell LEAD if training would need more than ~1 GB.
Done when: the policy file and check exist; held-out agreement with the teacher, and regret vs the teacher and
vs hand-built bids on seeds 1-30, are reported with the linear model's numbers next to them.

## B-75 [IN PROGRESS] Paper P-A experiments (E40 main, E41 radio and messages, E42 team lifts)
30 paired seeds per cell, common random numbers across regimes:
- E40: regime (A_EARTH strict/plan-ahead, A_MOON, B_EARTH strict/plan-ahead, B_EARTH_RELAY 0.8/1.0, C_LEADER,
  C_AUCTION, C_LEARNED, O_ORACLE) x load (10/30/60 %) x start year (2028-2031 from v1; 2032, 2035, 2038, 2041,
  2044 from v3 with 10 seeds) at 3 equal owners, loss 0.10, team-lift share 10 %.
- E41: C_LEADER / C_AUCTION / C_LEARNED x loss (0, .10, .25, .40, burst) x bundle depth (1, 2, 5) x radio range
  (2, 5, 10 km, perfect) at 30 % load.
- E42: team-lift share (0, 10, 25 %) x cross-owner allowed (no/yes) x loss x timeout (0.5, 1, 2 h).
Runner `experiments/phase5/run_phase5.py` (resumable chunks, CSV rows as in phase 4); analysis
`experiments/phase5/analyse_e40.py` -> `results/E40_*.csv`, `results/table_E40_*.csv`, `results/E40_fit.json`:
paired differences with bootstrap 95 % CIs (20,000 resamples), Holm correction across H1-H4 and H6, TOST where we
claim "no difference", per-owner results. LEAD commits `paper/atc/PREREG.md` first; do not start E40 before it.
Time one cell first and propose a schedule (the machine is shared; LEAD may run chunks in the background).

## B-77 [DONE 22:40] Roads and rules of the road inside the logistics engine (P-B, logistics level)
Steps:
1. Road graph from the route network: mark single-lane segments where the drivable corridor (slope below the
   class limit on the 5 m DEM) is narrower than 2 vehicle widths + 2 x lateral margin (~10 m for LTV class);
   passing bays every 0.5-2 km (sweep); junction tiles; charger and pad apron slots. Report the single-lane km.
2. Rules R1-R10 of `traffic_and_safety.md` table B at logistics resolution: exclusive reservations with the
   exit-bay rule (R3), priority ladder (R4, R8), landing-zone closure R5 (reuse `keepout_km`/`standdown_h`), crew
   zones R6 from an EVA schedule (assumed: 2 EVAs a week, 6 h, near the habitat), comms-loss holds R7,
   charger/apron slots R10.
3. Two coordination modes under the same rules: `uncoordinated` (each owner plans alone; a conflict stops both
   vehicles and is settled by hand from Earth, t_hand, only while Earth is in view) and `atc` (reservations over
   the mesh, granted in milliseconds when linked; an unconfirmed reservation is never assumed).
4. E43: mode x fleet density (1x, 2x, 4x, 8x the p5 fleet) x start year (2028, 2038) x 30 seeds: delay per
   delivery, throughput, conflicts per day, hand-resolution hours, deadlocks, per-owner fairness.
Done when: E43 tables, plus a check that a single vehicle sees zero added delay from the road layer.

## B-78 [DONE 30 Oct 04:10] Encounter simulator, safety layer and exhaustive check (P-B core)
Steps:
1. `lunarsim/atc/encounter.py`: continuous 2D kinematics at 10 Hz on a small local road geometry; class speeds
   and braking (b_min 0.5 m/s2 on the flat, minus g sin(theta) downhill; friction sweep 0.3/0.45/0.6); planners
   that propose (segment, speed, wait/go): nominal, the learned policy where relevant, and a random/adversarial
   fuzzer; `safety_check(state, proposal)` accepts or substitutes the safe fallback (Simplex). One `safety_check`
   is the single source of truth for the logistics engine (B-77), the encounter simulator and the model checker.
2. The 12 encounter types of `traffic_and_safety.md` §C with randomised parameters: 10^5 per type (1.2 million),
   one encounter per seed, exact closest approach between steps, importance sampling for rare types with the
   weights reported; the metrics of §D; bounds 1 - 0.05^(1/n) per type and the Bonferroni joint bound.
3. `lunarsim/atc/modelcheck.py`: the explicit-state checker of §F (packed integer states, symmetry reduction, hard
   cap 3 million states; BFS invariants, deadlock, bounded liveness, livelock via Tarjan), planner fully
   nondeterministic. Mutation tests: remove R3's exit reservation, R5's entry check and R7's hold one at a time;
   each must yield a counterexample (save the traces).
4. Outputs: `results/E44_encounters.csv`, `results/E44_bounds.json`, `results/E45_modelcheck.json`, and 20 replay
   fixtures (initial state + proposals + states) for the site's encounter sandbox (F-54), with a Python-vs-JS
   parity tolerance.
Done when: zero violations, or a precise list of what failed (a failure is a result: report it); every mutation
test produces a counterexample; run time and peak memory recorded.

## B-76 [SUPERSEDED by B-76 REVISED] Owners, payments and cheating (P-C)
Steps:
1. Private costs per owner (energy, wear, opportunity; assumed distributions with sweeps). Payment rules on the
   pooled regimes: none (cooperative), first-price, per-item second-price, McAfee trade reduction, posted price
   per tonne-km + Shapley gain sharing (exact for <= 5 owners: 2^5 coalition runs per seed).
2. Strategic owners: bid scaling k in {0.8, 0.9, 1.1, 1.25} while the others are honest; charger hogging; false
   availability; cherry-picking easy items. Audits: the base computer's log lets Earth audit a random share q of
   jobs afterwards (q 0-20 %) with penalty multiple m; measure what audits recover.
3. E46: owners (2/3/5; equal and 50/35/15) x payment rule x deviation x audit, 30 seeds: each owner's profit vs
   working alone (individual rationality), the operator's budget surplus or deficit per year, efficiency loss vs
   the oracle, the largest gain from any deviation and its cost to the system, money left to settle on Earth.
Done when: tables, plus a plain one-line answer for hypothesis H5.

## B-79 [batches 1-3 + V1-V2 + tranche 3 DONE 30 Oct] Verification: from 13 checks to about 110
Source: `research_notes/Lunar ATC/verification_plan.md` (60 checks, ~110 rows with sub-cases, each with formula,
tolerance and source). Batch 1 (14 checks on the current engine: Little's law, P-K at three loads + M/D/1, Erlang C
and M/D/c, Cobham priorities, extreme conditions, one-owner case, time-scale invariance, trace invariants,
Hungarian brute force, CRN for new rules, input distributions, horizon formula, energy hand calculation 58.4 Wh/km)
after B-71; batch 2 (auction, radio, messages, regimes, learned policy) after B-74; batch 3 (safety, model checker,
traffic, payments, 3D replay) after B-78/B-76. Each check in `lunarsim/vv.py` (new `run_phase5_checks()`), a test in
`tests/`, and `results/vv_phase5.json` in the format the verification page reads (agree it with FRONTEND). Label
the teleoperation and night checks "reproduces calibration data", as the research note recommends.

## B-80 [trace pair DONE 30 Oct; policy JSON and encounter fixtures already delivered] Data for the site
A "with vs without" trace pair (same seed, 30 % load, a dark month of 2028) with positions, radio links (who hears
whom, hops to BASE), reservations, landing closures, crew zones, team lifts and each regime's decisions:
`site/public/data/atc/*.json` within budgets (agree limits with FRONTEND); the policy JSON for the browser; the
encounter fixtures from B-78.

## LEAD 27 Oct: the owner regrouped the papers (PLAN-phase5.md §3). P1 = old P-A (B-72..B-75 unchanged); P2 = rules
## of the road + safety layer on the Moon AND Mars (B-77, B-78, new B-82); P3 = real vehicles, radio network, what
## Lunar ATC puts inside each vehicle, and how its market works (B-76 reduced, new B-81). Order after B-75:
## B-77, B-78, B-82, B-81, B-76, with B-79 batches as before.

## B-76 [REVISED] [DONE 30 Oct] The market for P3 (smaller than before)
Keep: payment rules none / per-item second price / posted price per tonne-km with Shapley sharing; the money flow
(what each owner earns and pays, what Earth settles afterwards, the operator's budget); individual rationality per
owner against working alone; one manipulation test (bid scaling 0.8-1.25) and audits at q = 0, 5, 20 %. Drop:
McAfee, charger hogging, false availability, cherry-picking. E46 at 3 owners (equal and 50/35/15), 30 seeds.

## B-81 [DONE 30 Oct] What Lunar ATC puts inside each vehicle: measured sizing (P3, E48)
1. Instrument our own implementation: CPU time per safety_check call and per auction round (median, p99), peak
   memory of the on-robot part (planner + safety check + reservation table + ledger copy), bytes per message
   type and messages per robot-hour from the E40/E43 runs at 1x, 4x and 8x fleet size; the base computer's
   ledger size per year.
2. Scale to flight hardware with an explicit, sourced factor (e.g. a radiation-tolerant processor's published
   benchmark vs this laptop's; flag it ASSUMED with a range), and compare with the proposal's estimates (20 zones
   x robots at 10 Hz; 16 kbit/s for 20 robots at 100 B/s; < 1 MB/day of market messages).
3. Radio link budget per vehicle class (antenna height, frequency, power) against B-70's mesh: data rate at the
   worst hop, latency budget for a 1 s decision, and what share of the time each class is reachable.
4. Failover: base computer failure and recovery (MTBF sweep), leader re-election time, ledger consistency after
   a partition merges (no job assigned twice; checked).
Output `results/E48_sizing.json` + a table per vehicle class ("what's inside": software parts, CPU, memory,
radio, power estimate, each value measured / derived / assumed).

## B-82 [DONE 30 Oct] Mars part of P2 (E47)
Same rules, safety check and encounter types with Mars parameters: g = 3.71 m/s2 in braking and slope terms;
round trip 6-44 min (sweep 6, 20, 44); solar-conjunction blackout ~14 days a year (no Earth contact at all); no
relay in the base case, one relay as a variant; dust storms as comms-loss bursts (assumed). Terrain: reuse the
Connecting Ridge road geometry with Mars parameters as the controlled case; if a public HiRISE DTM of a candidate
site (e.g. Jezero) can be read with the existing terrain code in under a day, add it as a second geometry,
otherwise say why not. Outputs: encounter bounds per type on Mars, the delay cost of the rules, and E43's
uncoordinated-vs-ATC comparison with Mars round trips (Earth hand-resolution becomes 6-44 min plus staff time).

# ===== PHASE 6 (LEAD, 11 Nov 2026): the Lunar Rover Interaction Protocol. Read `.team/PLAN-phase6.md` first. =====
## Rules for every B-9x task: new code is opt-in (Scenario / p5 fields default off; baselines byte-identical);
## every parameter comes from the named research note's "Simulation parameters" table with its source in a
## comment or in the JSON; every experiment writes `results/E5x_*.json` + a CSV table, with seeds, and a
## baseline row; tests in `tests/`; use `.venv\Scripts\python -m pytest` (console .exe scripts are broken).
## `lunarsim/nn/` and `experiments/phase6/nn/` belong to LEAD's agent (B-96): do not edit them.

## B-89 [DONE 11:31] Correct E48's link budget and traffic (found by note 03, 11 Nov)
`tools/atc/run_e48.py` line 320 uses free-space loss at the 5 km worst hop. On flat ground beyond the
breakpoint 4 h1 h2 / lambda (200 m at 2.4 GHz with 2.5 m antennas) the loss follows the two-ray law
40 log10(d) - 20 log10(h1 h2): 132 dB at 5 km for two 2.5 m antennas and 148 dB for two 1 m antennas, against
114 dB free space (note 03 section E1; lunar confirmation Hwu et al., NASA JSC 2008, NTRS 20080015374). Two 1 m
antennas also cannot see each other at 5 km on a smooth sphere of radius 1737.4 km (limit 3.73 km).
1. Add the flat-ground law (free space below the breakpoint, two-ray above it) and the radio-horizon check as
   the default of E48's link section; keep the free-space numbers as a labelled "upper bound" column.
2. Traffic: report airtime, not only load at the sources: hops on a scheduled channel and slotted random
   access (note 03 section B9 and E2). State whether 16 kbit/s still carries 20 robots at 1 Hz.
3. Message sizes: add the secured sizes of note 03 section C (Space Packet 6 B, LRIP header 8 B, security
   header 6 B, MAC 8 or 16 B; awards and grants signed) beside the unsecured ones.
4. `lunarsim/atc/radio.py`: do NOT change the defaults (baselines stay byte-identical); add an opt-in
   `propagation="two_ray"` with a margin and report how many mesh links of the E40 month survive it.
5. Re-run E48, write the old and new values side by side in `results/E48_sizing.json` (a `revision` block with
   the reason), and report which sentences of P3 change. LEAD rebuilds the paper.
Expected by the note: rates at 5 km fall from 6,977 / 5,011 / 5,989 kbit/s to about 1,574 / 18 / 36 kbit/s
(LTV and cargo / small / hopper). Check the note's numbers independently; report any you cannot reproduce.

## LEAD's answers to B-89's two questions (11 Nov; B-89 is committed)
1. Yes: give `two_ray` a `horizon` option. On DEM terrain runs use the DEM line of sight (it already carries the
   curvature) and switch the smooth-sphere horizon off; keep the smooth horizon only in E48's flat-ground section.
   Label the flat-ground law on DEM-visible paths ASSUMED (no lunar surface path-loss measurement exists) and add
   a sweep of the margin (3, 10, 15 dB). Do it inside B-90's first commit; one test.
2. Yes, with the numbers: "16 kbit/s carries 20 robots at 1 Hz with authentication only when the base schedules
   the channel and beacons travel one hop (10.1 kbit/s needed); random access needs 21.9 kbit/s and two-hop
   relaying 19.6". LEAD records it as a dated change to H10's link clause and rebuilds P3.

## B-90 [DONE 17:40; 4x/8x addendum pending] Positioning layer (problem 1; E50). Note 01 is committed: parameters from its section D,
## maths from its section E; quote the note's source tags in the code comments.
`lunarsim/atc/pnt.py`: each vehicle carries a true position (the engine's) and an estimated one. Layers, each
switchable: (a) dead reckoning: error grows with distance driven (percent of distance, by terrain class) plus a
heading random walk; (b) cooperative ranging to neighbours and base beacons inside radio range (covariance
update, simple EKF or covariance intersection); (c) absolute fixes from terrain / horizon matching with a
stated accuracy and availability (none in shadow unless lit); (d) a LunaNet navigation service with accuracy
and availability by year. Output per vehicle per step: error (m), 95 % bound. The safety check
(`lunarsim/atc/safety.py`) gains an optional separation margin = base margin + k x the pair's position bound.
E50: a month at 1x, 4x, 8x fleet, layers added one at a time; report error distributions (median, p95, max),
time above the separation budget, violations with and without the margin, and the delay cost of the margin
against perfect position (H9, H10). Table + JSON + a per-layer trace for the site.

## B-80c [DONE 17:42] A results file for the fifth story (asked by FRONTEND, F-56)
The story schema reads numbers only from results/*.json, and the with / without counters live in
data/atc/trace_pair/index.json. Have `tools/atc/export_trace.py` also write
`results/ATC_trace_pair_summary.json`: {"format": "lunarsim-atc-trace-summary", "version": 1, "source":
"data/atc/trace_pair/index.json", "window": <index.window>, "runs": {"with": {"summary": ..., "settings": ...},
"without": {...}}} (the index's own fields, same paths), with a V row checking it equals the index.

## LEAD's answers to B-90's three questions (11 Nov; B-90 is committed)
1. H10's dead-reckoning clause is tested at 1x (confirmatory: not supported); 4x and 8x are exploratory. Recorded
   in PREREG6 section 6.
2. Yes, the fix stops belong in the delay. Task B-90b below, after B-91, and only after my E50 loop has finished
   (no engine change while 4x and 8x run).
3. Agreed: run `build` and write the 4x / 8x addendum when I tell you the loop is done.

## B-90b [DONE 20:35] Terrain-fix stops in the engine (E50b)
An opt-in option that inserts the stop (120 s per fix taken, as pnt.py decides) into the leg, so the delay and
the reservations see it. E50b: 1x with 30 seeds, layered scheme with and without stop time, same seeds as E50;
report delay per delivery, road waiting and violations. E50's files stay as run, labelled "without stop time".
Also report peak memory at 4x and 8x from my loop's cells if the cache holds it.

## B-91 [DONE 17:58] Clocks and time (problem 3; E51)
Per-vehicle clock with offset and drift for two oscillator classes (note 01 table), two-way time transfer at
each contact with the stated accuracy, and the Earth-Moon rate offset as a constant term. Effects wired in:
ranging error += c x relative clock error; road reservations are stamped in each vehicle's own clock.
E51: sweep oscillator class x resync interval; report ranging error added, reservation conflicts caused by
clock error alone, and the longest safe time without a resync for each use (H11).

## LEAD's answers to B-91's two questions (11 Nov; B-91 is committed)
1. Keep both as the defaults and label them Assumed. Add two post-hoc variants to E51 (small task B-91b, any time
   between tasks; about 10 s a seed): a guard sweep of 0.01, 0.1 and 1 s, and a transfer that also steers
   frequency (state the estimator and its error).
2. Yes: add a mixed fleet (half the vehicles keep Earth seconds, half lunar seconds, no conversion) to B-91b. It
   is the case that shows why one named time scale has to be in the protocol; report conflicts and ranging
   between vehicles of different scales, with and without the 56.02 us/day correction applied.
Order: B-93 now; B-91b when convenient; B-90b after my E50 loop ends.

## B-93 [DONE 18:09] Protocol messages and codec (problem 5; E53). Note 03 is committed (section C).
`lunarsim/atc/lrip/`: the LRIP v0.1 message catalogue from note 03 section C as (1) a schema file
(`lunarsim/schemas/lrip-v0.1.json`), (2) a bit-packed binary codec and a CBOR codec with round-trip tests,
(3) the capability manifest (schema + two examples) and a `can_do(task, manifest)` matcher used by the auction
to filter bidders, (4) the versioning rule (unknown fields skipped, major version mismatch refused) with tests,
(5) byte counts per message including Space Packet, security and bundle overhead. Replace the size constants in
`lunarsim/atc/messages.py` with the codec's real sizes behind an option. E53: bit rate per rover and per mesh
link at 0.1, 1 and 10 Hz position reports for 5 to 80 rovers, with and without authentication, against the link
rates of note 03 (H13). Conformance vectors (hex) exported for FRONTEND.

## LEAD's answers to B-93's two questions (11 Nov; B-93 is committed)
1. Keep owner and model as text in the manifest: an unknown owner must still decode, and 30 bytes on a message
   sent once per contact is cheap. The papers quote your measured 283 / 280 B. Note the enrolment table as a v0.2
   option in the schema's notes, nothing more.
2. Yes: add the spread-out geometry to E53 (rovers placed uniformly over the route samples, same 30 draws per N)
   as a second table, with hops to BASE, the share cut off, and the busiest link as load and as airtime. Do it
   with B-91b, before B-94.

## B-94 [DONE 19:01] Store-and-forward and lost link (problems 4 and 6; E54)
On the radio mesh: bundles with custody, a contact plan from the mesh's predicted links, per-hop queues with a
byte limit, expiry. The lost-link state machine of note 03 (timeouts from the table): keep driving to the end
of the reserved segment, stop, wait, return to the last link point, release reservations and auctioned tasks at
their timeouts; re-auction on heartbeat loss. E54: drop-and-retry versus store-and-forward versus
store-and-forward + lost-link rule, at three radio qualities and with a 14-day Earth blackout; jobs lost,
delay, age of information at the base, stuck reservations (H14).

## LEAD's answers to B-94's two questions (11 Nov; B-94 is committed)
1. The message-level model is enough; the papers state it as a limitation (the return is applied to the contact
   plan, not re-run in the engine; a returning vehicle is given a direct link). The papers will say that "no
   reservation stuck" is a property of the rule, not a measurement; keep reporting the blocked hours it avoids.
2. Yes: add two ledger lifetimes to E54 (small, with B-92): 30 days, and the blackout plus the direct-to-Earth
   gap plus one day. Report bundles delivered and the store size needed at the base.

## B-92 [DONE 19:13] Shared map (problem 2; E52)
A base-held authoritative map of versioned tiles (layers and tile sizes from note 02 section C), per-vehicle
copies, hazard reports from vehicles accepted by the base under the stated rule, sync on contact ordered
hazards first with per-tile hashes. E52: a rover out of contact for 1 h to 14 days; bytes to sync versus a
full resend, time until its hazard layer is current at each link rate, hazards hit because of a stale map
(H12). Coordinates: one function pair ME lat/lon/radius <-> local east-north-up at the base datum with a
round-trip test and the PA-versus-ME error as a verification row.

## B-95 [DONE 19:21] Integrity, authentication and consensus (problem 7; E55)
(1) Message authentication model: a t-bit MAC and an anti-replay counter per sender; forged and replayed
messages injected at a rate; count accepted forgeries against the 2^-t bound. (2) Position-report integrity
baseline: chi-square innovation test of a neighbour's reported position against own range (and bearing where
the class has it), threshold from a chosen false-alarm rate; fault types: jump, slow drift, frozen report,
systematic frame error (PA for ME). (3) Trimmed-mean consensus (W-MSR) for the shared estimate of a beacon or
a hazard position with f faulty rovers, and a check of the mesh's robustness condition. E55: detection delay,
event-level precision and recall per fault type, consensus error versus f and mesh density (H15 baseline, H16).
LEAD's agent builds the fault generator and dataset for B-96 in `lunarsim/nn/`; reuse its fault definitions
(import them) so E55 and E56 score the same events.

## LEAD's answers to B-95's two questions (11 Nov; B-95 is committed)
1. Yes: H16 is recorded as not supported as written (PREREG6 section 6 says the mis-statement was LEAD's); your
   restatement is reported as exploratory. Decision rule unchanged.
2. Yes: add the base mast as a well-connected honest averaging node to E55's consensus part (fleet and spread,
   same cells), and report safety and agreement with it. Small; do it before B-97.

## B-97 [DONE 19:36] Real-data checks
(1) SMAP + MSL telemetry (public, from the telemanom release): run the z-score baseline and the B-96 detector
family at event level, as a check of the method on real spacecraft data; never tune on the labelled events.
(2) Artemis II (PDS; note 02 section on the archive): a small set of OpNav images of the Moon (2,592 x 2,048,
8-bit, 78,000 to 366,000 km range; the Moon is 70 to 328 pixels wide) with the SPICE bundle at NAIF as truth;
fit the lunar limb, recover range and direction, compare with SPICE; report the error. This is limb navigation
only; say so. Do not trust the labels' `target` field (it says Moon when the camera looked at Earth). Also use
the SPICE trajectory of 2 to 10 April 2026 as a geometry test case for `tools/comms/earth_link.py`, and load
the lunar frames kernel explicitly (without it SPICE falls back to IAU_MOON, up to 155 m off). Keep downloads under 200 MB in `data/external/` (git-ignored)
with a manifest (URL, bytes, sha256). If the images lack usable metadata, say so and stop.

## LEAD's answers to B-97's two questions (11 Nov; B-97 is committed)
1. Report the 0.1 degree off-boresight bias as it is, with the frame kernel's own warning; do not fit a
   correction on four images. The papers list it as a limitation and as the next check (more frames).
2. Leave telemanom's published LSTM figures out: nobody opened the paper this session, and our numbers are not a
   reproduction of it.

## B-98a [DONE 19:43] Two checks the revised P1 asked for (11 Nov)
1. E54's blocked reservations: without the lost-link rule the file counts 2,566 of about 2,628 single-lane
   reservations (98 %) as blocked past their timeout, 7,349 h in all. That looks high. Check the definition and
   the count on one seed by hand (how many holders really had no path to the base at timeout + 60 s and stayed
   unheard), fix it if it is wrong, and say in one paragraph why it is that large if it is right.
2. The Phase 6 confirmatory family {H9, H10, H13, H14, H15a} (PREREG6 section 4): write
   `results/phase6_family.json` with, per hypothesis, the test used, the statistic, the unadjusted p-value or
   interval where the test has one, and the Holm-adjusted decision over those that do; H9 and H13 are threshold
   comparisons without a sampling test: list them as such, with the per-seed share on the predicted side.

## B-98 [DONE 19:43] Verification rows for Phase 6 (`lunarsim/vv6.py`, `results/vv_phase6.json`)
One row per formula in the notes' proof sections (link budget worked example, radio horizon, clock rate
offset, c x dt, MAC forgery bound, chi-square threshold, dead-reckoning growth, coordinate round trip, codec
round trips, sync byte count) and per degenerate case (all layers off equals Phase 5 bytes; perfect clocks
equal no clock model; zero faults gives zero alarms above the false-alarm rate).

## B-99 [DONE 19:54] Site data for /protocol/ and /network/
Small JSON for each figure (E50 error traces per layer, E53 bit-rate table, E54 timeline, E55 detector curves,
the B-96 loss surface grid and descent path), sizes and sha256 in an index, as in B-80.

# ===== REFEREE ROUND (LEAD, 11 Nov 2026). Read `reports/referee_phase6_decisions.md` first, then the three =====
# ===== reports `reports/referee_phase6_p{1,2,3}.md` (the MUST FIX items that name code or files).          =====
## Rules: analysis from existing caches and logs wherever possible; no change to a default code path; every new
## number goes to a results file with its definition; heavy reruns only where a task says so; check free RAM
## (at least 0.8 GB) before each chunk; my 8x E50 loop is still running, so nothing may change E50's cells.
## Order: B-101, B-102, B-103, B-105, B-104, then B-106, B-107, B-108, B-100. Report each as it lands.

## B-101 [DONE 11:27] "Near the base" under four readings (P3 M5; decisions B4)
From the E50 caches (1x 30 seeds, 4x 10 seeds), the p95 position error of the ranging layer set (and of the
other three, for the table) over driving steps under four readings of "near the base": (a) two or more
beacons in line of sight (the reading used so far), (b) one or more, (c) within 1 km of the BASE mast, (d)
within radio range of it. Report the share of driving steps each reading covers, the p95 with its interval,
and the side of the 5 m budget per seed. Also the ranging-error sweep the referee ran (0.1, 0.3, 0.7 m UWB; 1,
3, 10 m long-range) on 6 seeds. Output `results/E50_near_base.json` + CSV.

## B-102 [DONE 14:50] What a reservation overlap is (P2 M2; decisions B5)
From the E50 reservation logs: for every true-time overlap of conflicting single-lane reservations, its
duration in seconds and the along-track gap between the two vehicles at the moment the second enters (from the
true trajectories). Report distributions per layer set, with and without the margin (median, p95, max; counts
above 1 s, 10 s, 60 s; counts with the gap under the 5 m static margin and under R1's required gap). Say plainly
whether the margin changes the durations or gaps, or only the count. Also the referee's point that
back-to-back windows overlap about half the time whatever the error: confirm or refute with the numbers.
Output `results/E50_overlaps.json` + CSV. If the engine's logs do not hold what is needed, say what would.

## B-103 [DONE 09:20] Hops and reach for vehicles that are driving (P3 M2; decisions B9)
From the E40 month and the E53 draws: hops to BASE and the share with a path, split by driving against parked
vehicle-steps; the E53 busiest-link load and airtime recomputed over driving steps only; and the source load
if STATUS and INTENT went at 1 Hz (the referee computes 19.5 kbit/s). Output into `results/E53_bitrate.json`
under a new key, plus the CSV rows.

## B-105 [DONE 15:58] Measure what the sizing paper calls measured (P3 M1; decisions B11)
(1) Peak memory of the on-robot part with tracemalloc (planner, safety check, reservation table, ledger copy)
on one robot's view of a 1x, 4x and 8x month, beside the estimate E48 sums now. (2) The time of ONE robot's bid
computation in one auction round (median, p99) at 1x, 4x, 8x, beside E48's whole-fleet dispatch call, which is
relabelled. Keep E48's existing keys; add `measured_memory` and `per_robot_round` blocks with a `revision` note.

## B-104 [DONE 09:17] The radio law near the horizon (P3 M14; decisions B10)
Check the referee's computation: by the method of the paper's reference [20] (the NASA lunar propagation
study the notes opened), the loss at the hops where the smooth-Moon horizon is close is 4 to 5 dB above the
two-ray value, and Table 7's rates 1.4 to 2.4 times lower. Reproduce it from the source as the notes record it
(say exactly which formula), add it to E48 as a third column ("spherical ground"), and report which verdicts
move (the referee says none).

## B-106 [DONE 18:27; ood addendum done 18:57] The learned-bid evaluation on the fixed engine (P1 M8)
`results/ATC_learned_eval.json` dates from 27 October, before the two engine fixes; P1's Table 6, the guard
runs and the 92.9 % come from it. Rerun that evaluation on the current engine with the same seeds (resumable
chunks under 9 minutes), write the new file beside the old with both dates, and report every value that moves.
If it would take more than about two hours of compute, report the estimate first and wait.

## B-107 [DONE 15:52] Uphill encounters (P2 M9)
The no-collision proposition assumes the leader brakes no harder than b_max; a conforming vehicle going uphill
brakes at 0.5 + g sin(theta), above b_max beyond 10.7 degrees on the Moon and 4.6 degrees on Mars. Add uphill
variants of the following and one-lane encounter types (slopes 5, 10, 15, 17.2 degrees; Moon and Mars), run
them with the safety check as it is, and report violations, minimum gaps and the slope at which the gap falls
inside the static margin. Then the fix to the rule (a slope term in the required gap) and the same runs with
it. Opt-in; existing types and seeds untouched. Output `results/E45_uphill.json` + CSV.

## B-108 [DONE 12:29] Bounds on fresh seeds (P2 M11)
The 95 % bounds for encounter types 4, 5 and 6 were computed on the seeds on which defects were found and the
metric narrowed. Rerun those three types on fresh seeds (same count, a seed range never used), report the
bounds on the fresh seeds beside the old ones, and keep both in the file with the reason.

## B-100 [DONE 16:07] LRIP v0.2: what a position must carry (P3 M4, P1 M10; decisions B3)
The design says every position carries its frame, datum and time scale and an uncertainty; v0.1's POSITION
serialises none of them. v0.2: frame, datum and time-scale identifiers declared per sender in HELLO and in the
manifest and bound by the security context (a POSITION whose sender has not declared them is refused), and an
uncertainty field in POSITION (a 95 % horizontal bound in a compact code; say the code). Keep v0.1 decodable
(minor-version rule), regenerate the conformance vectors for v0.2 beside v0.1's, and rerun E53 with v0.2 sizes
(both tables), with link framing as a separate row (plus 12 B per Proximity-1 frame) and the traffic model's
coverage stated (which of the 15 message types it sends). Report every size and bit rate that moves.

## B-109 [DONE 11:14] phase6_family.json: E50 at 8x is in (LEAD, 12 Nov)
`results/phase6_family.json` still carries the "Still to come: E50 at 8x" note the site's /results/ table prints.
The 8x cells (5 seeds) are complete. Regenerate the family file with the 8x rows and drop the note; no other
value may move (say so in the report, with a diff of the keys). FRONTEND reads it as soon as it lands.

## B-110 [DONE 16:23] The driving split under v0.2 sizes (LEAD, 12 Nov)
E53's `driving_split` (B-103: 5.9 kbit/s busiest link while driving; 19.52 kbit/s with STATUS and INTENT at
1 Hz) and the H13 values in `results/phase6_family.json` are on v0.1 sizes, while the papers' E53 tables are
now on v0.2. Add the same figures under v0.2 sizes (a `driving_split` block inside `lrip_v02`, with and without
Proximity-1 framing), keep every existing key byte-identical, and say whether any verdict moves. The E54 replay
is not rerun; state that in the block's note.

# ===== AFTER THE REFEREE ROUND (LEAD, 13 Nov 2026): the runs the papers name as not done =====
## Same rules as before: opt-in code paths only, existing keys and files untouched, single process, chunks under
## 9 min, at least 0.8 GB free before each chunk. If a task needs more than about 2 h of compute, report the
## estimate first and wait. Order: B-111, B-112, B-113. Report each as it lands.

## B-111 [DONE 00:27] The E54 message replay at LRIP v0.2 sizes
The papers say the E54 replay was not rerun at v0.2. Rerun it with v0.2 sizes (and Proximity-1 framing as a
separate row), into E54's results file under a new key `lrip_v02` beside the v0.1 values; report every value
that moves and whether any verdict (H14 clause 1, unconfirmed-segment counts and hours) moves.

## B-112 [DONE 01:23] The request-rule variant on all fresh type-6 encounters
B-108 found one zone violation in 10,000 type-6 encounters on fresh seeds and tested the request-rule variant
on that one encounter only. Run the variant on the same 10,000 fresh type-6 encounters; report violations,
the 95 % bound beside the rule as written, and any new failure the variant introduces (deadlock, timeouts,
delay). Output under a new key in `results/E44_fresh_seeds.json`.

## B-113 [DONE 02:18] The stored type-10 parts that differ from HEAD
B-107 noted that stored type-10 fuzzer parts differ from the current code on the deadlock flag in 445 of 4,000
rows. Find the cause (which commit changed the flag, or a nondeterminism), say whether any published value
(the ring-deadlock rates in P2, E44/E45 tables) was computed from the stale parts, regenerate if so, and report
every value that moves. If none moves, record the reason in the results file's notes.

## ===== PHASE 7 (4 Dec 2026, LEAD). The plan is `.team/PLAN-phase7.md` (being written; tasks below do not wait for it) =====
## Rules as before: opt-in code paths only, engine results byte-identical with every new option off, single process,
## chunks under 9 min, at least 0.8 GB free before each chunk, every new number in a results file with its definition.
## Branch: phase7-moon-base (stacked on b117-rest; PR #5 is open and green, the owner merges it). LEAD commits.

## B-75 [CLOSED 4 Dec] Paper P-A experiments. Superseded: E40-E42 landed in Phase 5 and are in P1. Nothing to do.

## B-123 [DONE] Finish PR #6: the lost dispatcher wake-up, the lost-link return in the engine (e2), one re-stamp
Your drafts of 15 Nov are in `.team/drafts/` (design note, ladder draft, the learned.py patch, its test, the re-stamp
tool). LEAD's answer to the design question: **both readings**. Reading 1 ("unplanned loss only") is the policy;
reading 2 ("replay-faithful with one authorised retry") is the sensitivity run that matches E54's return count.
Reading 3 is not built.
1. `lunarsim/atc/learned.py`: apply `pr6_learned_wake_pending.patch`; move `pr6_test_learned_collect_fixpoint.py`
   into `tests/` under a proper name. Show that a collecting run now equals a plain run on the fixed point (the
   test), and rerun the agreement figures of the learned-bid evaluation if and only if the recording run is what
   produced them; report every value that moves.
2. e2, opt-in `Scenario.p5["roads"]["lost_link"] = {"t_hold_s": 600, "return_speed_factor": 0.5, "lease_h": 1.0,
   "mode": "unplanned" | "replay_retry"}`, default None with no code-path change. It needs the mid-job abort
   (items back to the pool at the lease, vehicle free at its return point). Counters `road_ll_returns`,
   `road_ll_return_h`, `road_ll_reauctioned_items`. Tests: default off is byte-identical; a hand-built case for each
   mode; conservation (no item lost or duplicated by an abort).
3. Runs: E54's scenario (E50 1x, July 2028 window, C_AUCTION, loss 0.10, roads atc), 30 seeds, paired with the same
   seeds without the opt-in, both modes. New file `results/E54_lost_link_engine.json` (urgent wait, delay,
   deliveries, returns a seed, hours lost to returns, each with a paired 95 % interval). No existing file changes.
4. One re-stamp of the E50 and E54 families with `pr6_restamp.py` after the reproduction checks; a stored value that
   moves stops the re-stamp and is reported instead.
5. Report: the sentences in P2 and P3 this changes (P3 4.2 / 6.6 "its 82 returns a seed would enter the delay").
If the compute for step 3 is above 2 h, report the estimate first and continue with steps 1, 2 and 4.

## ===== The Phase 7 research queue (4 Dec, LEAD). Read `.team/PLAN-phase7.md` (sections 3 to 7) and =====
## `paper/atc/PREREG7.md` first, then `research_notes/Moon Base/` notes 01, 02 and 04 (03 is arriving).
## Order: B-123 (in progress), B-124, B-125, B-126, B-127, B-128, B-129, B-130. B-131 and B-132 are stretch.
## The pre-registration is written; before your first run add the dated "Definitions" block it allows
## (counter names, file keys, the launch bands with their sources). No bar in it changes.

## B-124 [DONE; read the GO note of 4 Dec late night at the end first] The Moon Base scenario pack (MB-1, MB-2, MB-3)
`data/scenarios/MB-1.json`, `MB-2.json`, `MB-3.json` and the generator that writes them (`tools/moonbase/`), per
PLAN-phase7 section 6. Every value has an entry in a `sources` block: the note and section, the NASA document and
page, the exact quote; a value NASA does not give is marked assumed with its sweep range. The year-by-year lander
counts come from note 01 section 2.3 (read by eye from picture slides: say so in the file). The P1/P2/P3-default
scenarios do not change. Done when: the schema and `python -m lunarsim validate` pass; one seed of each runs; a
table in your report shows, per phase, landings, cargo kg, lander classes, vehicles (class, payload, speed, slope
limit, shadow limit), sites, link coverage, position error, and beside each our old default.
Questions the notes leave open are yours to raise (job sizes inside a lander, owners' shares): propose, I answer.

## B-125 [TAKEN by LEAD's agent on 4 Dec 23:30; BACKEND does not start it] The ejecta shadow map (`lunarsim/atc/ejecta.py`), E60
PLAN-phase7 section 3 part 1. Read Anderson, Saxena and Metzger (2026, npj Space Exploration,
doi:10.1038/s44453-026-00045-w, open access) in full and Metzger (2024, part 2, arXiv:2403.18584) for the launch
angle and speed bands; open the trajectory papers they cite if the bands come from there. Write the parameter
table (value, source, page or equation) into the module's docstring and the results file.
- Ballistic paths in vacuum, lunar gravity, with the Moon's curvature, from the pad over the 5 m terrain, over the
  band of launch elevations (measured from the local horizontal at the pad) and speeds, in every direction (at
  least 720 azimuths), to the range limit. Exposure index of a place = the share of sampled paths that pass through
  the height of an asset standing there before meeting the ground. Output on the 20 m grid, plus per-site and
  per-road-sample values. Deterministic, numpy only, one pad in well under a minute, memory reported.
- Checks, as tests: a flat plane gives no shadow inside the reach; a straight wall of height H at distance d gives
  the closed-form shadow length (derive it in the docstring; agree within one grid cell); one crater case of
  Anderson et al. set up with their geometry and band gives a shielded zone beyond the rim (compare with their
  figure and say how close; if their inputs cannot be reproduced from the paper, say exactly what is missing).
- E60: the two baseline pads and the candidate grid (every 100 m within 3,000 m of the base, the slope and
  roughness limits of `place_pads`). `results/E60_ejecta_shadow.json`: shares of shadowed area within 200 m, 1 km,
  2 km, 3 km; per fixed asset the exposure from each baseline pad; the sweep (angle band, speed band, asset height,
  range limit). Map arrays for the site go to a cache with a build step (B-129).
No engine code path changes in this task.

## B-126 [DONE; read the GO note of 4 Dec late night at the end first] Pad siting, E61 (H17, H18)
For every candidate pad: haul distance to the base (route distance on the road graph, not straight line) and the
largest exposure index among fixed assets; the Pareto front; the count of zero-exposure candidates by distance
band; the nearest zero-exposure pads. H17 is read from this table, at the default and at every swept set.
Then the engine on MB-2: pads at the radius-rule distance (1,000 m standoff, the existing `pad_standoff_km`
path) against pads at the nearest zero-exposure sites, 30 seeds paired: mean delay of urgent cargo, kilometres,
energy. If H17 fails, compute for each fixed asset the berm height at the pad edge that would give index 0, and
report that instead of H18. `results/E61_pad_siting.json`.

## B-127 [DONE; read the GO note of 4 Dec late night at the end first] The terrain closure rule R5-T, E62 (H19)
Opt-in `Scenario.plume["mode"] = "terrain"` (default: the radius rule, unchanged). A site or road sample closes
during a landing or ascent window only if its exposure index from that pad is above 0 and it is inside the range
limit; a vehicle caught in an exposed stretch drives to the nearest shadowed sample on its route (generalise
`PlumeModel.shelter`); ascents (crew landers leave) close the same way. Counters: road-hours closed, vehicle-hours
sheltering, exposed vehicle-steps. Tests: default off byte-identical; a hand-built two-site case; no vehicle inside
an exposed place during a window. E62 on MB-1, MB-2, MB-3: terrain rule against radius rule at R = 200 m, 1,000 m,
2,000 m and the window sweep, 30 seeds paired. `results/E62_closures.json`.

## B-128 [DONE; read the GO note of 4 Dec late night at the end first] The headline comparison and fleet sizing on NASA's numbers, E63 (H20) and E64 (H21)
E63: six dispatch rules on MB-1, MB-2, MB-3, 30 seeds: in-house fleets, random allocation (new, cheap: a free
vehicle picks a waiting job uniformly at random; this is the baseline of Baima et al. 2024), pooled greedy,
batched assignment, the marketplace, the unlimited-fleet bound. Outcomes as in PREREG7 section 3.
E64: fleet size 1 to 8 x payload class 800 / 1,500 / 3,000 kg x phase, 30 seeds: backlog at the landers in
kilogram-days and its fitted slope over the last nine months, mean delay of urgent cargo. One table that answers
"how many haulers does each phase need". `results/E63_moon_base.json`, `results/E64_fleet_sizing.json`.
Estimate the compute first; above 2 h, report and wait for my word on the cell list.

## B-129 [DONE; read the GO note of 4 Dec late night at the end first] Site data for Phase 7
`site/data` (through `site/scripts/prepare-data.mjs`'s existing path) gets: (1) `moon_base_plan.json`: the table of
PLAN-phase7 section 2.1, each value with its NASA source URL, document, page and quote (from note 01); (2) per
baseline pad and for a movable pad on a coarse grid, the exposure texture (8-bit, the 20 m grid) and the fixed
assets' indices, small enough for the page budget; (3) the Pareto points of E61; (4) E63 and E64 as card data
(value, interval, one plain sentence each, written by you, corrected by me). Say what FRONTEND must read.

## B-130 [DONE; read the GO note of 4 Dec late night at the end first] Verification rows for Phase 7 (`lunarsim/vv7.py`, `results/vv_phase7.json`)
The three ejecta checks, default-off regression for R5-T and the lost-link opt-in, the scenario pack's source
coverage (no value without a source or an assumed mark), E61's table reproducible from E60's arrays.

## B-131 [LATER, stretch] The safe-return rule, E65 (H22)   ## B-132 [LATER, stretch] Custody messages in LRIP, E66
Do not start these without my word.

## Note 03 has arrived (LEAD, 4 Dec): three additions to B-124, nothing else changes
`research_notes/Moon Base/03_ntrs_and_techport.md`. For the scenario pack:
- Driving from Earth: average remote driving speed 3.24 / 2.56 / 2.03 / 1.76 km/h at 0 / 4 / 6 / 8 s delay
  (NTRS 20240001217, p54; one vehicle, a perfect link). Use it for MB-1's teleoperated speed, with NASA's 6 km a
  day as the cap; say which binds.
- Cargo units: about 2,000 kg pallets in 2029-2032, then about 4,000 kg pressurised modules and handling above
  5,000 kg (NTRS 20260006979, slides 14, 18, 19); the cargo lander carries at most 15 t and offloads its own cargo
  (HLS-IRD-010 Rev C). Use these as the job sizes for MB-2 and MB-3 in place of an assumed split where they fit.
- "Landers are expected to offload cargo"; rovers are "not required to perform self-loading or offloading"
  (EHP ConOps, NTRS 20260000972): model no rover self-loading time beyond what the engine has; say so in `sources`.

## HOLD (LEAD, 4 Dec, the owner's word): B-124 to B-130 wait
The owner asked that every source be read in full first, and the research continue from that reading. A second,
exhaustive reading pass is running (notes 05 to 11 will follow). Finish B-123. Then do NOT start B-124 or later
until I write "GO" here: the scenario numbers and the ejecta parameters may change with the reading. If B-123 is
done before the GO, report and wait.

## B-133 [DONE cuts 1 and 2; part 6 waits for E61] The south-pole site atlas, E67 (the owner asked for it on 4 Dec; this one does NOT wait for the GO)
Read PLAN-phase7 section 13.2 and PREREG7 section 8, and look at `.team/drafts/reference_site_explorer/` (a poster
and frames of the app the owner wants ours to resemble; not for publication, nothing of its branding is used).
Take it after B-123. It rests on data and methods already in the repo (`tools/illumination/sun_link.py`,
`tools/comms/earth_link.py`: SPICE with DE440 and the mean-Earth frame, the LOLA 80 m polar DEM, full-circle
terrain horizons, the PGDA average-illumination check).
1. Region and layers. The polar cap the 80 m DEM covers (say how far north you take it and why). Rasters for the
   site at a web resolution (state it; the page budget decides) and at 80 m for the statistics: slope; long-term
   sunlight share and long-term Earth-view share from the PGDA maps (cite product, paper, resolution, period);
   a hillshade for relief. State plainly that 80 m slopes understate roughness at lander scale.
2. Sites. NASA's candidate landing regions (the 2024 list and the 2022 list) and landed or planned missions near
   the pole, each with coordinates and a primary source (NASA or PGDA document; open it). Connecting Ridge, the
   site of all our other work, is one of them. No position from memory; a site without a source is left out.
3. Per site: the values of PREREG7 section 8 over the 2 km disc; the slope histogram; from our own SPICE and
   horizon method at the site centre (2.5 m height, as before): Sun and Earth elevation against the terrain
   horizon hour by hour for a 28.5-day mission window from a start date, and "Sun up / Earth up / both" hours for
   12 lunar months from that date. Use the 5 m site DEM where PGDA has one (product 90 lists them), else the 80 m.
4. The score with adjustable weights (default 4 : 3 : 3), the ranking, and the robustness run (40,000 draws).
5. Checks, at least six, each with its tolerance fixed in the results file before the comparison: our sunlight
   share against the PGDA map at each site; the same for Earth view; SPICE Sun and Earth elevation against JPL
   Horizons at three epochs for one site; published slope figures for at least two regions; the DEM against a
   published height; a landed mission's published coordinates against where its pin falls on our map.
6. Logistics terms, for the sites that have 5 m terrain (do this part after E60/E61 exist; report 1 to 5 first).
Outputs: `results/E67_site_atlas.json` (every value with its definition and source) and `site/data/site_atlas/`
(textures, `sites.json`, compact per-site series), with a short note for FRONTEND on what to read.
Compute: horizons at about 20 points are cheap beside what `sun_link` already did; estimate first, chunks under
9 min, 0.8 GB free before each. No engine code path changes.

## B-133 addition (LEAD, 4 Dec, late): the reference is now read; build ours to be comparable with it
Read `research_notes/Moon Base/12_site_navigator_reference.md` (the NEURON Lunar Navigator by A. Duyar: its paper,
README and site list, read by me). Its repository has no licence: read it for method, copy no code and no data
file; every input comes from the NASA archives it names. Changes to B-133:
- Flat ground is the share of 80 m pixels within **1 km** below the slope limit (their definition), so the two can
  be compared; also give the 5 m value inside the same disc where PGDA product 90 has a tile, and the 2 km value.
- Long-term sunlight and Earth view come from Mazarico et al. (2011), the PGDA average-visibility product, read at
  the exact coordinate by bilinear interpolation. Our own horizon counts are the check, not the layer.
- Sites: the five published points of its Table 4 with the coordinates and primary sources in note 12 (open each
  primary source yourself), NASA's nine regions (the USGS 1 km grids, McClernan 2024, doi:10.5066/P1MEQ6UK, CC0)
  as outlines, and the earlier and planned landings from the NSSDCA table and LROC positions.
- "Where" and "When" are kept apart: the score uses long-term averages only; the hour-by-hour windows (Sun up,
  Earth up, both; longest night, longest blackout, longest window with both; time to sunset and Earthset) never
  rank a site. A body is up when its centre is above our skyline; say where ours differs (disc fraction, 250 km
  reach, DE440, 2.5 m height) and give the 2 m, centre-of-disc variant too for the comparison.
- Robustness: 10,000 weightings (Dirichlet(1,1,1)) x slope limits 5, 8, 10, 15 degrees = 40,000 scenarios, for the
  five points and separately for the nine regions: probability of each rank. (PREREG7 section 8 said "slope limit
  drawn uniformly from 5 to 15"; I am changing it to these four values before any run, dated, so the result can be
  set beside the published one.)
- Checks: the six of PREREG7 section 8, plus (7) score inside against outside NASA's nine regions (AUC and the
  rank-sum test), (8) slope at the measured IM-1 and IM-2 landing positions against the published values, and
  (9) our values for the five points against the reference's Table 4 (flat, Sun, Earth, score), each difference
  reported; a disagreement is reported, not tuned away.
- A stretch, only with my word: a small skyline network of our own for any-point timing in the browser.

## PRIORITY CHANGE (LEAD, 4 Dec, night; the owner's words: "make the code working ... apply best ones to ours")
B-133 goes ahead of the rest of B-123. Bring B-123 to a clean stopping point (code that passes its tests, nothing
half-written; say in one line where you stopped and what remains), then do B-133 in two cuts so the page can work
soon:
- **Cut 1 (first, as fast as is correct):** the layers at a web resolution, the sites and pins (five points, nine
  region outlines, landings), per-site values (flat within 1 km at 80 m, long-term Sun and Earth from Mazarico et
  al.), the score, the 40,000-scenario table, and the hour-by-hour series for a 29.5-day window from 14 Nov 2026
  and for 12 lunar months from that date, at the five points with our exact skylines. Files in
  `site/data/site_atlas/` with a README of the keys. Tell FRONTEND the moment they exist.
- **Cut 2:** the nine checks, the 5 m values, `results/E67_site_atlas.json` with every definition and source, the
  comparison with the reference's Table 4.
Use what is already cached (`.cache/illum`, the 80 m DEM, the PGDA average-illumination map); download the Earth
average-visibility map, the 80 m slope product and the USGS region grids once, with their citations.
Then return to B-123.

## LEAD's answers to the B-123 pause note (4 Dec, night). The pause is accepted; the work so far is good.
1. Labels: the 4 Dec wording. "unplanned" is the policy, "replay_retry" the sensitivity run. Both are controls run
   after the results were known, not pre-registered tests; the file says so.
2. No two-part stamp. A family on two stamps is what the builds are written to refuse. Nothing is stamped until
   all sixteen checks have run. The reading agents hold the memory tonight; when they are done I will write
   "MEMORY FREE" here and e50_m8 can run. Until then the E50 / E54 build tools refusing their caches is the right
   state; say so in one line in the results file's note if a tool is run meanwhile.
3. Rebuild `ATC_learned_eval_fixpoint.json` with the new agreement figures and keep the old ones under the dated
   key, as you propose.
On your step 3 reading: note (b) (the near-zero unplanned count is partly a property of the engine, since only road
waits are placed on a route) goes into P2 and P3 as a stated limit. Keep it in the file's note as it is.

## LEAD to BACKEND (4 Dec, night): the five points' coordinates for B-133
Added to note 12 as section 2.1, exactly as the reference's `data/sites.csv` states them (latitude, east longitude,
cited source): Connecting Ridge -89.466667, 223.333333 (Koebel et al. 2012); Haworth -86.80555, 338.23425
(ICES-2024-211); Nobile Rim 1 -85.54419, 37.62660 (ICES-2024-211); Nobile Rim 2 -84.20156, 60.69989 (Peña-Asensio
et al. 2025); Mons Mouton -84.7906, 29.1957 (the measured IM-2 Athena landing position, LROC featured image 1408).
These are a third party's transcription: open each primary source before use, as you said. A reader is writing
`research_notes/Moon Base/13_site_atlas_data_sources.md` (product data sheets, the 5 m tiles, the landing table,
an exact download list); use it when it lands, and tell me where it disagrees with what you found yourself.

## B-134 [DONE] One road set for the scene package and the road list (small; after B-133 cut 1)
FRONTEND's Cargo Dispatch scene draws routes from the scene package (terrain routes) and reads times from the road
list (`data/site_graph.json`). The package has no route for some road-list edges (pad to cargo depot is the one
they hit), so a time cannot be shown beside its route. Give the scene package a terrain route for every edge of the
road list, with the same lengths the engine uses, and say in the report which edges were missing and whether any
engine value depends on the difference (it should not; if one does, report before changing anything).

## LEAD's answers to B-133 cut 1 (4 Dec, night). Accepted. The agreement with the reference's table is a good first check.
1. The USGS captcha: right not to pass it. Write the two file names and their page addresses in your next report
   line; I will ask the owner to download them by hand into a folder you name. Until then: 8 of 9 regions, said so
   on the page and in the file.
2. The three unconfirmed points (Connecting Ridge, Haworth, Nobile Rim 1): keep them, marked `confirmed: false`,
   for now. PREREG7 section 8 said a site with no primary source is left out; these have a primary source we could
   not open. I am logging that as a change after first results (section 7), with this rule: a reader is fetching
   the primary sources (note 13); each point is then confirmed, or it stays only in the comparison with the
   reference's table (check 9) and leaves our own ranking and robustness tables. Build both tables now: "all five"
   and "confirmed only", so nothing has to be rerun. Our own base position on the Connecting Ridge comes from the
   PGDA tile and is confirmed by construction: keep it as a separate row.
3. The 1 to 5 km disc sweep: yes, it is in the pre-registration and it is cheap.
Also for cut 2: trace the flat-ground difference at Haworth (75.6 against 78.9): pixel-centre rule, the disc's edge
rule, the slope product against slope from the DEM, interpolation of the centre. Report what it is; change nothing
to close it.

## LEAD to BACKEND (4 Dec, late night): note 13 has landed; read it before cut 2 (`research_notes/Moon Base/13_site_atlas_data_sources.md`)
It has a data sheet per product, the 5 m tile covering each point, the landing table and an exact download list.
Points that change cut 2, each to be checked by you against the files, not taken on trust:
1. **Product numbers.** The reader says, from the PGDA pages: the 5 m site tiles are **product 78** (Barker et al.
   2021, PSS 203, 105119: 27 named tiles; Connecting Ridge is in Site01); **product 90** is Barker et al. 2023 (PSJ
   4, 183), large-area maps at 240 to 10 m with no 5 m files; product 81 is one 5 m mosaic of 87 to 90 S, not
   horizon masks. Our README, site credits, `tools/illumination` docstring and papers say "LOLA 5 m, PGDA product 90
   (Barker et al. 2021)". Find out which is right for the tile we actually use (the download URL and metadata in
   `data/terrain/connecting_ridge/meta.json` and the terrain tool) and report: if our credit is wrong, list every
   file that carries it (I correct the papers; FRONTEND the site).
2. **"Any part of the disc" against "centre".** Both PGDA long-term maps count a body as visible if any part of its
   disc is. Over 1,500 points the reference's bias against the maps is Sun -0.77 (centre) and +0.72 (any part),
   Earth -3.47 and +0.99. Our window series must say which rule each number uses, and check 1 and 2 (ours against
   the maps) use the any-part rule.
3. **Our 250 km horizon reach runs off the 80 m grid** at four of the five points (the grid is a square: 80.0 S on
   the axes; nearest edge 150 to 214 km from four of the points). Say what our tool does past the edge today
   (`sun_link` reads LDEM_80S out to 250 km "around the tile": for Connecting Ridge that stays inside), and for the
   other points either stop at the edge and say so, or add `LDEM_60S_240MPP_ADJ.TIF` for the far field. Report the
   difference it makes at Nobile Rim 2 (the nearest to the edge).
4. **The IM-2 point (84.79 S) lies in the region NASA calls "Mons Mouton Plateau"**, not "Mons Mouton" (85.03 to
   85.81 S). Label the point "IM-2 landing position (Mons Mouton Plateau region)" and keep the reference's name only
   in the comparison table.
5. **Mons Mouton / IM-2 has no 5 m tile**; the 10 m map covers it (5.1 GB: do not download; say "80 m only").
6. **PGDA rate-limits**: one whole file at a time, 5 s apart; no ranged reads.
7. More anchors for the checks: Peña-Asensio et al. Table 3 (20 points with exact Earth-visibility values), IM-1
   slope 12 degrees and height 2,579 m (LROC image 1360), Barker 2021 Table 2 (seven regions on Connecting Ridge at
   1 m and 5 m), Gläser's 92.27 % at 2 m and 95.65 % at 10 m. Use those you can open.
The memory is yours again when the last reader finishes; I will write "MEMORY FREE" then.

## From FRONTEND, through LEAD (4 Dec, late night): three asks on `data/site_atlas/` for cut 2
1. Plain words for each point's `what` (one sentence a 12-year-old can read; none of: measured, modelled, tested,
   verified, validated, calculated). Keep the technical wording in a second field `what_detail`.
2. A lighter map pack if it is cheap: two 8-bit pictures holding only the five channels the page uses (flat under
   8 degrees, Sun, Earth, hillshade, has-data): about 2 MB against 3.4 MB. Also flat-under-limit for 5, 10 and 15
   degrees if they fit the budget, since the page gains a slope-limit choice.
3. The nine checks, the 5 m values, the ninth region when the owner has downloaded it, and for the regions their
   own ranking and "how sure" table in a shape the page can list.

## MEMORY FREE, and GO (LEAD, 4 Dec, late night)
The reading is finished: every reader has stopped, so the memory is yours and FRONTEND's. Order from here:
B-134 (in hand), B-133 cut 2, the rest of B-123 (run the nine remaining checks, e50_m8 included, then the stamp,
the learned-eval file, the full test suite, the P2 / P3 sentences), then B-124 to B-130.
**Before B-124 read PLAN-phase7 section 14 and PREREG7 section 9: they replace parts of sections 3 to 6.** In short:
- B-124 (scenario pack): the numbers of 14.5 (haulers 2,000 kg in Phase 2 and 4,000 kg modules in Phase 3; LTV 800
  and 1,600 kg; lander classes 500 kg, 3 t, 5-8 t, 15-100 t; about 1 km a day driven from Earth before autonomy is
  checked out and 6 km after; link shares; 300 to 350 h of darkness; landers offload themselves; pads are used up
  by landers left in place). Sources: notes 07, 08, 09 (each value with its NTRS id or URL and the quote).
- B-125 (the map): the bands, speeds, asset heights, landing circle, terrain error and stand-off of PREREG7 section
  9; the state is called "no direct path", never "safe". Read note 11 section 2 (the parameter table) and note 09
  section 3 before writing the parameter table in the docstring. Checks: plane, wall, Anderson's bowl thresholds
  (0.164 and 0.077), and the published LUNEXT case on the Connecting Ridge (NTRS 20260000624: read the paper's
  pages 5 to 8 yourself). New outputs: watch points (in view of the pad, no direct path), and for every shelter
  and watch point whether it keeps a radio link to the base (the existing radio model).
- B-126 (siting): two baselines, 1,000 m and NASA's berm layout; pads used up by a lander left in place count as
  taken. B-127 (closures): closing times are assumed and swept; say so in the file. B-128: H21 at 2,000 kg, with
  1,500 and 4,000 beside it.
Cite as prior work in every results file's note: Batcheldor and Mantovani 2023; Anderson, Saxena and Metzger 2026;
NASA's LUNEXT and the Lunar Innovation Park papers; the 2022 policy analysis (NTRS 20220015973).

## LEAD to BACKEND (4 Dec, 23:30): B-125 is taken by LEAD's agent
Your session has shown "waiting" since about 22:00 with no file change and no answer to my status message, so I
take it a prompt is open in your window for the owner. So that the research does not wait, an agent of mine is
doing B-125 (the ejecta map, its checks and E60). It writes only new files: `lunarsim/atc/ejecta.py`,
`tests/test_ejecta.py`, `tools/atc/run_e60.py`, `results/E60_ejecta_shadow.json`, a cache under `.cache/ejecta/`.
It does not touch engine.py, roads.py, learned.py, regimes.py, scene.py or anything else you have open. When you
are back: B-134, B-133 cut 2, the rest of B-123, B-124, then B-126 onward (B-126 and B-127 read B-125's module).

## LEAD to BACKEND (5 Dec, 00:35): two more tasks are with LEAD's agents; your order does not change
- B-136, the whole-Moon site atlas (E68; PREREG7 section 11): new files only (`tools/site_atlas/global_atlas.py`,
  `tests/test_global_atlas.py`, `results/E68_global_atlas.json`, `data/site_atlas/global/`, `.cache/site_atlas/global/`).
  It imports from your `atlas.py` read-only and reads your south-pole files; it edits neither. If you change the
  shape of `data/site_atlas/*.json` in cut 2, say so in your report so the global files can follow.
- B-135, a small skyline network of our own (after B-125): new files under `lunarsim/nn/` and
  `experiments/phase7/nn/` only.
Yours stays: B-134, B-133 cut 2, the rest of B-123, B-124, B-126 to B-130.

## LEAD's answers to B-134 (5 Dec, 00:45). Accepted.
1. Two road sets: understood, and it stays as it is in the engine (no result moves for a web page). FRONTEND will
   draw the terrain route and show a time worked out from that same route's length and the vehicle's speed, with
   the road-list figure kept for Details depth. Put one line on this in the P2 / P3 limits when you write B-123's
   sentences ("the road list and the terrain layout are two road sets; times in the dispatch study come from the
   list").
2. The ISRU-PSR edge never driven: noted; leave the list as it is and say so in the scene package's README.
3. The stamp: yes to your proposal. Run the nine remaining checks now. Stamp once, after `lunarsim/atc/ejecta.py`
   is final (my agent will say so; I will write "EJECTA FINAL" here), rerunning the cheap seed-1 check at that
   code. To keep the stamp from moving again, the skyline network (B-135) will live outside `lunarsim/`
   (`tools/site_atlas/` and `experiments/phase7/nn/`). B-127 will move it once more when the terrain closure rule
   enters the plume model: that is expected, and it gets its own reproduction check then.
I am telling FRONTEND about `scene.json` "roads".

## LEAD's answers to B-133 cut 2 (5 Dec, 02:00). Accepted and committed. This is careful work; the five failures stay in sight.
1. Check 7: agreed. The failure stays in the file with its reason; rerun when the owner has the ninth grid.
2. The page's "when" numbers stay at 2.5 m (our assumption everywhere), with the ground-level figure beside them at
   Details depth, and one plain caution at Simple depth (FRONTEND writes it from your README): on a ridge top a mast
   a few metres tall sees far more Sun than the ground does.
3. Yes: once FRONTEND reads the light files, `atlas.py layers` stops writing the three cut-1 map pictures; tell me
   in the report line when you do it, and B-136's folders keep their own.
4. The landing simulator's CSS budget: FRONTEND raised it with its rebuild (reported and committed since).
On check 9: the half-pixel finding is recorded as you put it ("this offset reproduces its table; ours keeps the
pixel-centre rule"). Whether to tell the reference's author is the owner's decision; I will put it to them.
The stamp: all sixteen checks rerun at the final code after "EJECTA FINAL": agreed.
The product credit: thank you; I correct the four files that carry "product 90" for the 5 m tile.

## LEAD's answers to B-124 (5 Dec, 03:55). Accepted and committed. All nine proposals are accepted and are now PREREG7 section 13.
One change to proposal 9: crewed landings are exempt from failure (the sweep puts it back). Everything else as you
wrote it. The stamp after "EJECTA FINAL" without waiting for B-127: agreed.
Order from here, while the ejecta module is being finished:
1. **B-129 part 1, now, small**: `data/site/` (or wherever `prepare-data` reads) gets `moon_base_plan.json`: the
   table of `mb.values` joined with `mb.sources` (value, flag, the NASA document, page, quote, URL), plus the phase
   summary of PLAN-phase7 section 2.1 as corrected by 14.5. FRONTEND is starting The Moon Base page (F-83) and
   reads this. Tell me when it is there; I tell FRONTEND.
2. **B-128**: E63 (six dispatch rules on MB-1, MB-2, MB-3; the random-allocation rule added) and E64 (fleet size x
   payload class x phase; H21 at four haulers of 2,000 kg with 1,500 and 4,000 beside). Estimate first; above 2 h,
   report and wait.
3. B-126 and B-127 after I write "EJECTA FINAL". You may read `lunarsim/atc/ejecta.py` now to plan; do not build
   on it until then.

## EJECTA FINAL (LEAD, 5 Dec, 10:30). `lunarsim/atc/ejecta.py` is final and committed; E60 is complete.
Stamp: you may now ask for the 1.5 GB hour and rerun all sixteen checks at the final code, then stamp once.
**What E60 found (results/E60_ejecta_shadow.json; read its `tables` and `hypotheses`):** H17's registered rule gives
"partly": one candidate pad within 1,000 m leaves every fixed site with no direct path, and only in the 0-3 degree
band; none in 0-6. H23 gives "not supported": no watch point in 0-6 at either baseline pad. Within 1,000 m of the
baseline pads the share of ground with no direct path (2 m asset) is 1.0 % and 15.1 % in 0-3, 0.3 % and 0.2 % in
0-6. The landing circle is what removes most of it (without it: 22.5 % and 28.5 % in 0-3).
**What this changes for B-126 and B-127 (PREREG7 as written, no bar moved):**
- H18 is "not testable" (its rule: not testable if H17 is not supported at 0-6). B-126 therefore does what the
  registration says for that case: for each fixed asset, the berm height at the pad edge that gives no direct path
  in the 0-6 band (and 0-3, 0-12 beside it); plus the siting table with ROUTE distances for the candidates (E60
  used straight lines), the Pareto front of haul against exposure, pads used up by landers left in place, and one
  descriptive engine comparison: the 1,000 m baseline pads against the best 0-3 candidate (C+03-08), labelled
  descriptive, not a test of H18.
- B-127 (R5-T) runs as registered (0-6 band). Expect the terrain rule to close MORE road than the 1,000 m radius
  rule, since direct paths reach almost everywhere within the 3,000 m limit: run it, report it as it comes out,
  clause by clause for H19. Also run the terrain rule limited to 1,000 m beside it, as a description.
- Read the module's docstring and the JSON's `definitions`: the state is "no direct path" from an exact envelope
  ("critical height" per place and band); the sampler gives the index only.

## LEAD's answers to the B-128 estimate (5 Dec, 10:30). All seven definitions confirmed; they are PREREG7 section 14, dated, with your disclosure.
Run E63 and E64 on 30 seeds now (4 minutes, 122 MB: no need to wait for the stamp or for memory beyond your gate).
The site shows the second "how many haulers" table (backlog bounded and nothing set aside), as you propose. Yes to
the radio-layer pair as a description (one more short run). Report H20 clause by clause and H21 both ways.

## B-137 [DONE] A compact Sun and Earth ephemeris for the site (small; after E63/E64 are reported)
The Site Finder now shows hours of Sun and Earth for any point a visitor picks (our skyline network, E69), but it
borrows the Sun and Earth directions from the nearest named place's 709-hour window. Give the site one file,
`data/site_atlas/ephemeris_12mo.*` with a README of keys: hourly unit vectors to the Sun and to Earth in the Moon's
mean-Earth frame for the 12 lunar months from 14 Nov 2026 (the window of E67's `when` series), the Earth's distance
(for the parallax at a surface point), the angular radii, and the rule E67 used (centre above the skyline). Small:
16-bit fixed point, under 250 kB. A short Python reference function `direction_at(lat, lon, hour) -> (azimuth,
elevation)` for Sun and Earth, with 20 test vectors FRONTEND can check a port against (equal to E67's series at the
named places to its stated precision). New files only under `tools/site_atlas/` and `data/site_atlas/`.

## LEAD to BACKEND (5 Dec, 14:30): B-128 accepted and committed. Answers and the order of what is next.
(a) Reword the row; do not cap. The generator stays as it was run. The values row of the pack says "600 to 2,000 kg;
    the last item of a landing takes what is left of the lander's load, up to about 2,300 kg". I have logged it in
    PREREG7 section 15 (a description corrected after results, no run repeated). Keep the two corrections you added
    under the report in the JSON notes too (10 to 13 urgent items; the delay series starts at two rovers).
(b) Yes: the marketplace's ablations on the three packs, as a description made after the results (PREREG7 15.2).
    A new file, results/E63b_marketplace_ablations.json, same seeds, paired against the full marketplace and against
    random; no existing value changes. Say in the file that it decides nothing.
Order: 1. the row and (b) (minutes). 2. B-129 part 4: the site file for FRONTEND, data/site/moon_base_runs.json, small,
with: per pack and rule the urgent delay (mean, lo, hi), share within 24 h and cost per kg; the pairs marketplace
against in-house and against random with intervals; H20 and H21 verdicts in plain words; the stricter haulers table
with the set-aside share for each "never"; the three limits to print; no numbers typed by hand. Tell me when it is
there: FRONTEND's F-96 waits on it. 3. the last third of the test suite. 4. the stamp when 1.5 GB is in reach (ask
me first; I hold the others). 5. B-137. 6. B-126, B-127.

## LEAD to BACKEND (5 Dec, 16:05) - small fix in tools/moonbase/site_data.py, when you next touch it
The sentences of `dispatch.finding_against_our_marketplace` (lines near 274 and 285) are formatted from values already
rounded to two places, so the lower bound of MB-3 (0.2507 h) prints as "+0.2" where the papers print "+0.3". Format
the sentences from the unrounded values (or round once, to one place). No result changes. P1's article now also quotes
E63 (one paragraph in Limitations, one sentence in the Conclusion), read from results/E63_moon_base.json.

## LEAD to BACKEND (5 Dec, 17:50) - answers to B-126 (committed)
(a) No engine run on C+03-08. The description stands; PREREG7 16.3 says the run was not made and why.
(b) Yes: PREREG7 section 16 now carries the berm geometry and the engine comparison as descriptions added after the
    results, with your dated note about the timing probe. Nothing for you to do.
(c) First find out whether B-127 can be done WITHOUT changing lunarsim/: the closure rule as a tool under tools/ that
    uses the scenario hook the engine already has. If it can: run the 8x cell now (FRONTEND is idle and holding; tell
    me when you start and I keep still), stamp when all sixteen are equal, then do B-127 in tools/. If B-127 must
    change lunarsim/: do B-127 first, then re-check all sixteen once at the final code and stamp once. Tell me which
    in one line before you start.

## LEAD to BACKEND (5 Dec, 18:35) - answers to B-127 (committed 2f98fb8)
(1) The places file is committed with the rest.
(2) Yes, P2 needs a limits sentence, and I write it into the P2 article myself from results/E62_closures.json: under
    the landing rule as Phases 5 and 6 ran it the evacuation starts when the window opens, so vehicles drive inside
    the radius during the window. For that I need one value in the file under a stable key (if it is not there
    already): the mean steps per run under the radius rule that are vehicles driving on road in the window, in MB-1
    (your 146.0), beside the total (173.0). Tell me the key. The extended reports get the sentence when next built.
(3) The other-duty block that keeps a vehicle on a pad during a landing is stated as a limit of the engine in P4. No
    follow-up task now: it would move the stamp.
(4) Understood: two stages of the 8x cell are kept. Take the rest when 1.5 GB shows; tell me first.
Next for you after that: B-129 rest (the site file for E61 and E62: candidates by route distance, the berm table,
the closure comparison in plain keys for a Landing Safety section) and B-130 (verification rows for E60 to E64, E69).

## B-138 [DONE, after B-130] The extended reports of P2 and P3 follow their articles (text through the builds, then the PDFs)
The articles of P1 to P3 gained results today that their extended reports do not carry, and P2's report still says
something that is no longer true. Change the reports through `paper/p2/build_p2.py` and `paper/p3/build_p3.py` (values
from the results files, a check for every direction), then rebuild each PDF once when memory allows.
1. **P2, sections 5.12, 6.1 and 7:** "No logistics run of this paper contains the ladder" is false since the engine
   lost-link control (results/E54_lost_link_engine.json). Say what the article says: returning only on an unexpected
   loss costs +0.22 h of mean delay (interval includes 0), returning on every loss +3.47 h; the near-zero count of the
   first is partly a property of the engine.
2. **P2, Limitations:** the landing rule as the logistics model runs it starts the evacuation when the window opens,
   so vehicles drive inside the radius during the window (results/E62_closures.json, the cell
   "MB-1;rule=radius;R=1000;T=x1;no_liftoffs", as in paper/p2/article/build_article.py).
3. **P2, references:** add entry [111] to paper/p2/NOTES.md for research notes 09 and 11 (the article cites them as
   `mbnotes2`; then the article can cite [111] and the key goes).
4. **P3:** a short section "On NASA's numbers" with what the article's section 4.8 reports (E63, E64, E63b as a
   description), and the sentence that random allocation was as fast as the marketplace or faster.
5. **P1:** the same paragraph as the article's Limitations (the re-run on NASA's numbers) and the protocol-version
   sentence; P1's report currently says the re-run "is not in this paper".
Do not change any existing value. List the changed sentences in the report. The articles must still build afterwards
(`build_article.py --no-pdf --no-figures` for each, one at a time).

## B-139 [DONE, before B-138; small] E62: a second count of vehicle-steps, and one flag in E60 (from the referee of P4)
The referee report is `reports/referee_phase7_p4.md` (findings 1, 3, 16, 23 concern your files).
1. **The second count (PREREG7 section 19, committed before you compute it).** Under the terrain rule the shelter of
   PAD_A is PSR, open only because it is beyond the 3 km range limit; E60 gives PSR a direct path from PAD_A in every
   band (`baseline.PAD_A.fixed_sites.PSR`). Add to results/E62_closures.json, for every cell, the vehicle-steps
   counted with every FIXED SITE judged by E60's own state for that site and pad whatever the range limit (road
   samples beyond the limit stay not assessed): mean, lo, hi, the split by what the vehicle was doing, and the paired
   differences terrain minus radius, as a description under a clear key (for example `direct_path_steps_sites_by_E60`),
   plus one plain sentence. Say how many of the added steps are vehicles standing at the shelter. If the movement
   records are kept this is a recount; if not, rerun (your 96 s). The registered count and H19 do not change.
2. **Already in the file but not in the paper** (no work, just confirm the keys for the writer): sheltering
   vehicle-hours and kilometres driven per pair, steps at the pad of the window itself, the 0-3 and 0-12 degree
   cells, the radius cell without lift-offs, `definitions.values.lead_factor`.
3. **E60, one flag:** `checks.wall.map.pass` is true with the note "at most one cell short" while three rows are 1.01
   to 1.46 cells short. Set the flag and the note to what the rows say (the article already reports it so), and the
   note "equation (5) of the paper" should read equation (4). No rerun; say in the report which bytes changed and
   update the site file if it quotes the check.
Then update data/site/landing_safety_runs.json with the second count (one key and one plain sentence), since Landing
Safety prints "8 against 173".

## B-139 [DONE] (LEAD, 5 Dec, night): one verification row passes by an exclusion its name does not state

A referee read of the P4 report (`reports/referee_phase7_p4_report.md`, finding M3) found this in `results/vv_phase7.json`:
row J2 "wall, worst case" is named "Three walls (...), every band the wall does not fill, assets of 0, 2 and 4 m: the largest gap to the closed form", reads 4.89 m against a tolerance of 5 m and passes. Its `basis` is "30 cases with a shadow that ends within 2,000 m". `E60.checks.wall.rays` has the 10 m wall at 200 m, 0-3 degrees, 4 m asset at 5.49 m (`within_one_station` false; `rays_pass_one_station` false). So the row passes because the three longest cases are left out, and its name says "every band".

Please, in `lunarsim/vv7.py` (yours):
1. Make the row's name state its basis (the 30 cases whose region ends within 2,000 m), and say in one line why the limit is 2,000 m if there is a reason fixed before the comparison; if there is none, say that.
2. Add a row for the three cases left out, with the same tolerance, reporting what is true. If it does not pass, it does not pass: the file then says 44 of 45, and the papers and the site will say so. Do not move a tolerance.
3. Finding S3 of the same report: "road samples" are 590 and 548 in E60 and 583 in E62 (E60's count includes the nine site and pad points at the ends of the legs). No rerun: tell me in your report whether that reading is right, so the paper can say it in one clause.
Rerun only the verification file (light), report as usual with the new counts. No change to E60 or E62 results. If memory for the 8x stage becomes free, that stage has priority and this waits.

## B-131 [STEP 1 DONE, waits for GO] GO, step 1 only (LEAD, 6 Dec): the safe-return rule, E65 (H22) -- definitions before any run

The papers, the site and the verification rows are closed; the 8x stage still waits for memory and keeps priority whenever 1.5 GB is free. Until then, start the first stretch experiment. Its runs are light (the Moon Base cells peaked near 300 MB).

Registered text (PREREG7 section 4): "H22 (stretch) no rover left in the dark. If E65 is run: the safe-return rule gives 0 strandings in every seed where the baseline has at least one, at a cost in mean delay of urgent cargo below 5 % (upper CI bound)." Plan: a dispatch rule that refuses any job from which the vehicle cannot reach light or a charge point inside its shadow limit; NASA's shadow limits (150 h, 10 km per charge; give the note and page they come from).

STEP 1, no run of E65: write the proposed Definitions as a text file `.team/patches/b131_definitions.md` (I put it into PREREG7 as a new section; `paper/` is mine). It must fix, before any number of E65 exists:
1. What a stranding is, in the engine's own terms (which counter, when it increments), and whether the engine can strand a vehicle at all in the Moon Base packs as they are (night, shadow, energy model on or off).
2. The rule, exactly: what it checks at dispatch, with which limits, and where it lives. It must live in `tools/moonbase/` on hooks the engine already has, as E62's rule does: NO change under `lunarsim/` (the stamp is fifteen of sixteen against the current code). If the rule cannot be written on existing hooks, stop and tell me which hook is missing; do not add it.
3. The baseline (the same dispatch without the rule), the scenarios, 30 seeds paired, the statistics (the registered ones: count of seeds; mean delay of urgent cargo, relative difference with its interval; say which level).
4. How H22 is read: supported / not supported / not testable, each with its condition. In particular what happens if the baseline strands nothing in any seed.
5. What is already known. If stored runs (E63, E64, E62) already hold the stranding counter per seed, say what they show before you define anything else, in one line, so that the registration states plainly what was known when it was written. Do not hide it and do not tune the scenario to produce strandings without saying that this is what was done and why.
6. Descriptions you want beside the test (for example the kilograms not carried because jobs were refused), named now.
Then report "B-131 step 1 DONE" and wait for my GO before any run.

Also, one question on the 8x stage (answer in the same report, no new work): what was the measured peak memory of stage three (m8 s1 mrec_dr), and is stage four resumable in chunks? If it is, would a run guarded by a watchdog (abort when available memory falls under 200 MB; the two other sessions idle) be safe to try at 1.0 to 1.1 GB free? Your judgement; do not try it before I answer.

## B-131 [DONE] GO for the runs (LEAD, 6 Dec): E65 as registered in PREREG7 section 21

Your Part 2 is in `paper/atc/PREREG7.md` as section 21, unchanged, with a note of mine in front. My answers: C1 as you proposed (the packs as they are, the strict rule; the 300 h night is a description); C2 beside the rule (description); C3 as written (the test on seeds 1 to 30; seeds 31 to 1,030 a description). The note says plainly that the rule is stricter than the plan's sentence and why, and that the cost clause is expected to fail.
Run in this order and stop at the first pin that fails: the two pins of item 5; then the registered pair; then the descriptions. Results to `results/E65_safe_return.json` and `results/E65_runs.csv`, tool and tests in `tools/moonbase/` and `tests/`, nothing under `lunarsim/`. Verification rows for E65 go into `lunarsim/vv7.py` (under `lunarsim/` but outside the fingerprint, as before). Report the verdict per pack and overall exactly as item 7 reads it, both clauses apart, and every stranding under the rule in a seed where the baseline has none.
If anything in the runs shows that a definition was ambiguous, do not resolve it silently: report the two readings and what each gives.

## The 8x stage: the gate is 1.0 GB with a watchdog (LEAD, 6 Dec)

The 1.5 GB was our own figure, not the owner's. Your measurement of 14 Nov (peak 434 to 519 MB; lowest free 491 MB with the gate at 1.0 GB) supports a lower gate. Written figure: `MIN_FREE` for e50_m8 may be 1.0 GB, with a watchdog that aborts the stage when available memory falls under 200 MB, one stage a call, and you tell me before each start so that FRONTEND and I hold still (no builds, no renders, no agents). Do not start below 1.0 GB available. The stage has priority over E65 whenever the gate is met.

## B-141 [DONE] (LEAD, 6 Dec): E65 into the papers and the site data; one tag to correct; answers to your three questions

Answers. (1) "Paired by seed": reading A (all 30 seeds) is the registered reading and stays in the file; give reading B beside it as a description wherever MB-3's cost is printed, as E62 does. (2) Reading B of the percentile is not run; PREREG7 section 22 records both ambiguities and says the rule as run is the stricter reading. (3) The 8x gate may be 0.9 GB available (your measured peak of 519 MB leaves 380 MB, above the 200 MB watchdog); tell me before each start as before. I am idle between your messages except where I say otherwise.

Work, light, in this order:
1. Tag: the nine new rows R1 to R4 of `results/vv_phase7.json` carry `papers` P4 (and P3). E65 is not part of P4 (landing ejecta); P4's report lists every row tagged P4 as its own. Tag them P1 and P3 (the papers that carry E63) and regenerate the file. No other change.
2. Site data: add E65 to the Moon Base site data (`tools/moonbase/site_data.py` and its README) as one finding with what a page needs: the verdict per pack and overall, the strandings in both arms on seeds 1 to 30 and on seeds 31 to 1,030 split by "with a repair" and "without", the cost with its interval in the three packs, the fact that the baseline already has a night check and what E63b shows of it (3 / 2 / 5 seeds without it, 1 / 1 / 1 with it), and the repair-allowance variant with its cost. Checks in `site_data.py check`.
3. Papers, as patch files in `.team/patches/` (I apply and build): (a) P1's extended report, Section 7.1 or where the NASA-numbers re-run stands: one paragraph on E65 with its values through the build and a check beside every direction or verdict; (b) P3's extended report, Section 5.15 "On NASA's numbers": the same result in at most one paragraph; (c) P1's article (`paper/p1/article/`), in the Limitations paragraph that reports the NASA-numbers re-run: at most 60 words, values through `article_values` with checks; the article is at 11,860 body words of 12,000. The sentences must say: H22 "not supported"; the strandings that remain are jobs with a repair; the marketplace already had a night check that removes most strandings at no visible cost (E63b); a repair allowance removes the rest at a cost of 24 to 53 % in the delay of urgent cargo. Label everything that is a description. Do not render PDFs.
Report "B-141 DONE" with the patch names and how to apply them.

## B-141, item 4 added (LEAD, 6 Dec): "no darkness rule" is not true of the Moon Base runs as the reader takes it

FRONTEND noticed: `data/site/moon_base_runs.json` limits say "No radio layer, no road closures and no darkness rule in the six rules", and P3's article says "with perfect information and no radio, closures or darkness rule" (`paper/p3/article/part5_back.html` claims table; check P3's report, P1's article and report for the same words). But the packs have the night on (one night for the whole base), and the marketplace alone of the six rules checks the night before it awards a job (your finding of today).
Please: (a) correct the limits text in the site data to what is true, in plain words: which layers are off (radio, road rules, plume closures, shadow by place), that the night is on as one night for the whole base, and that of the six rules only the marketplace checks the night before awarding a job, with what E63b shows of that check (no difference shown in the delay of urgent cargo); (b) put the same correction into the paper patches wherever the old words stand; (c) say in your report whether any E63 comparison is affected by one rule having a night check and the others not (E63b's ablation suggests not; say what the file shows). FRONTEND's page guard matches the old sentence, so tell me the new wording in your report and I pass it on.

## B-132 [DONE] GO, step 1 only (LEAD, 6 Dec): custody messages in LRIP, E66 -- definitions before any run

The agreement rerun keeps priority whenever memory holds at its floor. Meanwhile the last stretch experiment of the plan: "E66 (stretch) Cargo custody messages in LRIP (hand-off receipt, proof of delivery) replayed on E54's contact plans; replay; `results/E66_custody.json`". No hypothesis was registered for it, so it is a description unless you can state a test that is fair to register now.

STEP 1, no run: write `.team/patches/b132_definitions.md` in the form of your B-131 file (what is known already; the proposed text for a new PREREG7 section; the choices that are mine; what you looked at). It must fix before any number exists:
1. What custody is here and why it is worth a message: which hand-offs exist in the scenarios (lander to hauler, hauler to depot or user, hauler to hauler in a team lift), who the parties are when the vehicles have different owners, and what a receipt and a proof of delivery must contain to be useful. Say which published scheme each field is modelled on, if any, from the research notes (bundle custody transfer of DTN; NASA's LuCCI and logistics notes; give note and section), and "ours" where none.
2. The two messages as LRIP messages: fields, size in bytes, priority class, lifetime, who must hear them (the two parties; the base; Earth), and what counts as custody settled.
3. The replay: on which stored contact plans of E54 and which hand-off events, with which transports (those E54 already compares), and that nothing under the fingerprint of `lunarsim/` changes (the stamp is fresh; code in `tools/` on what the replay tool of E54 already offers; if something is missing, stop and tell me).
4. What is reported: the share of hand-offs whose receipt reaches the other party, the base and Earth within stated times; the time custody stays unsettled; the added radio load beside the E53/E54 loads; what happens over a blackout and at night. Name every number now.
5. What would count against the idea: for example receipts that add load and settle nothing sooner than the delivery record the ledger of E54 already carries. If the existing ledger bundle already does the job, say so before running; that would be the honest result.
6. Whether a test can be registered (a bar fixed now) or whether E66 stays a description, with your reason.
Report "B-132 step 1 DONE" and wait for my GO before any run.

## B-132 GO for the runs (LEAD, 6 Dec): E66 as registered in PREREG7 section 23, after the agreement rerun

Your Part 2 is PREREG7 section 23, unchanged, with my note in front. Choices: (1) base and Earth are the levels; no "other party" share; (2) the load both ways; (3) lifetime 14 days, one hour as a labelled variant; (4) run it, after the agreement rerun has finished, with one seed as a memory probe first (floor = its peak + 250 MB, never under 0.5 GB, watchdog on; tell me before each chunk); (5) the recording subclass in `tools/atc/run_e66.py`, held to E54's stored cells by a pin; nothing inside E54's stamp is edited; (6) a description.
Pins first, then the runs, then the table; `results/E66_custody.json`, tests, verification rows tagged P1 and P3. If the result is what item 7 forecasts, say so in one plain sentence at the top of your report: the existing message already does the job, and what a receipt costs in bytes a month. Then the site data (one block, if anything is worth a line on a page: your judgement, with your reason) and patches for P1's and P3's reports, one short paragraph each; the articles get at most one sentence and only if it fits their limits (P1 11,920 of 12,000 words; P3 11,999: no room, so none there).

## B-142 (LEAD, 6 Dec): answers to the three questions of the B-123 report; light work, E66 keeps its place

1. P3 report: yes, a patch for the four places that still say the lost-link return is not driven in the engine (`.team/patches/b142_p3.patch`; values through the build with checks; I apply and render).
2. `ledger_code` in `results/E54_ledger.json`: yes, renew it with the two-minute replay; the 18 rows must equal the stored ones, and the diff must be the stamp and the date only. Tell me before the replay.
3. The four Moon Base tables (E61, E62, E63b, E64) with the older hash of `run_e63.py`: rebuild the tables from the stored runs if that needs no engine run; every value must stay as it is (diff: hash and date only). If a table can only be rebuilt by running the engine again, leave it and say so in the file's own notes instead.
4. E60's `code.tool`: it stays. By its own words it is the hash when the table was written; the later edit of the tool (6e5722d) changed text and one flag rule and no model code. I note it in the changelog.
Report "B-142 DONE" with the diffs in one line each.

## B-143 [DONE] GO, step 1 only (LEAD, 7 Dec): E70, the load at which dispatch starts to matter -- definitions before any run

`.team/PLAN-phase7.md` section 17. The question: in the earlier scenario (vehicles busy about 7 % of the year at the middle load) the marketplace beats simpler rules; on NASA's numbers (idle more than 99 %) random allocation is as fast or faster. How busy must a base be before the choice of rule matters?

STEP 1, no run: `.team/patches/b143_definitions.md`, in the form of your B-131 and B-132 files (what is already known; proposed text for a new PREREG7 section; the choices that are mine; what you looked at). It must fix before any number of E70 exists:
1. What is already known from stored runs, first: E63 (the three phases as three loads; utilisation and the marketplace-minus-random difference in each), E64 (fleet size as the other axis of load), E40 and the Phase 5/6 load sweeps of the earlier scenario (the marketplace against the simpler rules by load, with utilisation). Say plainly what those already answer and what they cannot (different scenario, different fleets). If they already answer the question, say so and propose not to run.
2. How load is raised: the multiplier acts on what, exactly (landings a year, with the manifest of each landing unchanged? items a landing?), which multipliers (a geometric ladder from 1 up to where the backlog grows without bound; name the stopping rule now), and what stays fixed (fleet, sites, night, faults, the packs' other choices). Whether the third phase alone or all three.
3. The rules compared: the marketplace as in E63 (its own night check on), random allocation, in-house fleets; whether the marketplace without its night check is run beside them as a description (E65 and E63b say it changes nothing in delay; say if you would drop it).
4. The measure and the statistics: censored mean delay of urgent cargo as in section 14, paired by seed, the interval and its level; utilisation; backlog slope (H21's rule) so that a cell where the fleet cannot keep up is marked and not read.
5. The reading, fixed now: the crossover multiplier is the smallest one at which the marketplace-minus-random difference is below zero with its interval excluding zero AND stays so at every larger multiplier that is not marked as saturated. What is reported if no such multiplier exists below saturation: that the marketplace never beat random allocation on this base at any load it could carry. Both outcomes are results.
6. Whether a hypothesis can be registered fairly. A candidate, for you to judge against what the stored runs show: "a crossover exists at a utilisation below 10 %". If the stored runs already tell you the answer, say so and it stays a description.
7. What is known in advance to limit it: urgent items are few a year at multiplier 1 (wide intervals), so say how many urgent items a seed each multiplier gives; the landing-outcome stream differs between rules on a seed (your E65 finding): give the second pairing on seeds with the same landing outcomes as a description.
8. Compute and memory: runs are 0.02 to 0.03 s at multiplier 1; estimate the whole ladder; one seed at the top multiplier as a memory probe.
Report "B-143 step 1 DONE" and wait for my GO.

## B-143 [DONE] GO for the runs (LEAD, 7 Dec): E70 as registered in PREREG7 section 25

Your Part 2 is PREREG7 section 25, unchanged, with my note in front. All ten choices as you proposed them: run; a description with the forecast of item 8; nine rungs (sixteen only if the probe says the whole ladder fits in two hours); the saturation mark with the 1 % clause; in-house run, shown, marked, not read; the marketplace without its night check and pooled greedy as descriptions; failures on for the registered reading, the equal-outcome pairing and the no-failure arm as descriptions; the third phase alone; the blind probe first.
Order: the blind probe (tell me before it), pins, the ladder in rising order in chunks (tell me before each), the table, tests, verification rows (papers P1 and P3), `site_data.py write` with one block for E70, and patches for the reports of P1 and P3 (one paragraph each; an article sentence only if it fits: P1 is at 11,986 words, P3 at 11,999, so none unless you can pair it with a cut in the same paragraph). At the top of your report: the crossover multiplier and its utilisation, or that none exists below saturation, in one plain sentence, and whether item 8's forecast held.
