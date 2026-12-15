# Phase 8 — results

13 December 2026. Everything here is simulation on stated inputs; nothing was measured on hardware. Every number
below is read from a results file named beside it. The plans this work followed are `BACKEND_PLAN.md` and
`FRONTEND_PLAN.md` in this folder; the reading behind them is in `research_notes/phase8/`.

## 1. In one paragraph

Reading the simulator line by line found twelve mistakes in its book-keeping that no test looked for, and six
smaller faults (a crash, a possible endless loop, a validator, a false nightfall, a negative speed, a wrong range).
The twelve are corrected behind an opt-in switch, so the published results stay reproducible, and a study of
16,380 simulated years shows what each correction moves: operator hours were overstated in most cases, fleet energy
was understated where vehicles are staged, and published "marketplace against random" readings change. On the corrected engine we then
built **HaulNet**, a network of 123,864 numbers that sits beside the marketplace, learned from a teacher that plays
each choice a week ahead, and overrules the marketplace only when its four members agree. On 30 years it had never
seen it delivers urgent cargo 2.6 h sooner at 128 times NASA's landings and 1.1 h sooner at 64 times, makes no
difference at NASA's own rate (as predicted), and is never slower. One of five predictions written down beforehand
did not hold, and is reported as such.

## 2. The engine

### 2.1 What was wrong (`lunarsim/p8.py`, `tests/test_p8_engine.py`)

| Fix | What the published engine did | File |
|---|---|---|
| `battery` | charged only the shortfall, then credited a full pack; a team's charge times were added, not run in parallel | `engine.py` `_start_job`, `_abort_job` |
| `operator_hours` | billed operator time, operator booking and the job's price through charging, repair and the whole night of hibernation (about 106 h) | `engine.py` `_start_job` |
| `reposition_costs` | staging drives used no energy, no operator, and could not fault | `engine.py` `_reposition` |
| `delivery_times` | gave each stop of a round an even share of the trip's whole duration, delays included | `engine.py` `_start_job` |
| `multi_night` | a job ran into at most one night | `engine.py` |
| `load_energy` | charged every leg for the starting load; a return load a flat +30 % | `engine.py` `_job_plan`, `_job_plan_p3` |
| `night_backhaul` | added the return load after the night check | `dispatch.py` `marketplace` |
| `bundle_shrink` | a bundle too long to finish before dark cost its rover the whole dispatch call (the comment promised to shrink it) | `dispatch.py` `marketplace` |
| `backhaul_pack` | packed return loads for several pads, then dropped all but one pad's | `dispatch.py` `marketplace` |
| `idle_charge` | parked rovers recharged in the dark and far from power | `engine.py` `_advance_to` |
| `driving_hours` | counted charging and road waits as driving for the fault clock | `engine.py` |
| `teleop_rtt_bin` | a round trip half way between two driving-table columns (the default 5 s) used the faster column | `phase3.py`, `engine.py` `_p3_leg` |

Switch: `Scenario.p8 = {"fixes": "all"}` or a list of names; `lunarsim run --p8 all`. With `p8` unset every result is
the published one, value for value (`lunarsim.vv8` row A; the byte-identity tests are unchanged and pass).

Fixed in place, because no published number could depend on them (`tests/test_p8_unconditional.py`): the crash when
`illumination` meets a comms start year from 2032; a zero step in the search for a moment when two links are both
up; the link-file check that accepted touching windows; a false nightfall at the seam of the tiled sun series; the
teleoperated moving speed, negative above a 60.8 s round trip (Python and site); `sphere_range` returning "never
lands" below escape speed; stale docstrings and one dead expression.

Looked at and left, with the reason: `Site.night_dark` (true for every site, read by nothing; the "PSR" site is a
crater rim); the site's `postprocessing` dependency (the audit called it unused; `n8ao` imports it).

One more, found while fixing the 3D rocks and not in any audit: the rock mesh is not indexed, and its corners were
moved one copy at a time, so every rock on the site had open cracks (`site/src/stage/terrain.js`).

### 2.2 What the corrections move: E71 (`results/E71_bug_impact.json`)

39 cells (scenario x rule) x 30 seeds x 14 engines (published, corrected, each fix alone) = 16,380 years, paired by
seed, 95 % bootstrap intervals.

- **The study checks itself:** its published-engine arm gives E70's stored reading at 128 times the landings to the
  ninth decimal (-1.68155 h; `lunarsim.vv8` row F). Largest mass imbalance in any run 2e-8 kg; no battery outside
  its range.
- **Operator hours:** with every correction on, lower in 33 of 39 cells (by 5 to 25 %) and no change shown in six. The fix for dormant rovers alone lowers them in all 39; staging drives now cost operator time, which works the other way.
- **Energy:** higher in 9 cells, by up to 23 % (first-phase Moon Base, marketplace), from staging drives.
- **Delay of urgent cargo, marketplace, library scenarios:** understated by about 9 % (delivery times of bundles).
- **The driving-table column** moves Moon Base delays by up to about 10 % and operator hours by up to 13 %.
- `driving_hours` and `multi_night` move no headline number in these scenarios.

Marketplace minus random allocation, delay of urgent cargo (h), paired by seed:

| Cell | Published engine | Corrected engine | Reading changes? |
|---|---|---|---|
| MB-1 | +1.92 [+0.36, +3.89] random faster | +1.14 [+0.32, +2.16] random faster | no |
| MB-2 | -0.38 [-1.75, +1.19] no difference | -1.21 [-2.40, -0.23] marketplace faster | **yes** |
| MB-3 (NASA's cadence) | +1.53 [+0.24, +3.62] random faster | +0.12 [-2.44, +2.33] no difference | **yes** |
| MB-3 x 16 | +0.15 [-0.14, +0.42] no difference | +0.43 [+0.13, +0.75] random faster | **yes** |
| MB-3 x 64 | -0.27 [-0.73, +0.18] no difference | +0.06 [-0.36, +0.47] no difference | no |
| MB-3 x 128 | -1.68 [-2.32, -0.99] marketplace faster | -1.94 [-2.72, -1.20] marketplace faster | no |

### 2.3 The correction: E73 and the notice (`results/E73_corrected_readings.json`, `paper/CORRECTION_2026-12-13.md`)

E71 ran four of E70's nine loads and did not keep E70's own outcome columns, so the two experiments behind the
changed readings were run again in full on both engines (`tools/phase8/run_e73.py`; 1,980 simulated years), with
E63's and E70's outcome measures, bootstrap and reading rule imported, not copied. The as-published arm gives the
stored E70 differences at all nine loads to 7e-16 h, the same loads read and the same crossover (`lunarsim.vv8` rows
M), and the stored E63 means to their rounding.

Corrected ladder, marketplace minus random allocation, delay of urgent cargo:

| Landings | As published | Corrected | Reading, corrected |
|---|---|---|---|
| x 1 | +1.53 h, random faster | +0.12 h [-2.42, +2.32] | no difference shown |
| x 2 | -0.08 h, no difference | -0.27 h [-1.16, +0.37] | no difference shown |
| x 4 | -0.17 h, no difference | +0.44 h [+0.07, +0.82] | random faster |
| x 8 | -0.11 h, no difference | -0.11 h [-0.51, +0.27] | no difference shown |
| x 16 | +0.15 h, no difference | +0.43 h [+0.13, +0.75] | random faster |
| x 32 | -0.01 h, no difference | +0.59 h [+0.28, +0.91] | random faster |
| x 64 | -0.27 h, no difference | +0.06 h [-0.37, +0.46] | no difference shown |
| x 128 | -1.68 h, marketplace faster | -1.94 h [-2.74, -1.21] | marketplace faster |
| x 256 | not read: neither keeps up | not read: neither keeps up | |

**What stands:** pooling ahead of in-house fleets in every phase; the crossover at 128 times with the fleet busy
about a third of the year; the conclusion that at NASA's cargo pooling is what pays and the rule matters only on a
far busier base. **What does not:** "random allocation was as fast as the marketplace or faster" on NASA's numbers
(the marketplace is faster in the second phase); "random is ahead by 1.5 h at NASA's cadence" (no difference
shown); "no difference from 2 to 64 times" (random is ahead by 0.4 to 0.6 h at 4, 16 and 32 times). In the third
phase the marketplace is not shown to have become faster: its own delay moves by -1.11 h with an interval that
holds zero; what changed is that its difference from random allocation is no longer shown.

**Where the correction was made.**
- A dated correction notice for papers P1 and P3, with their sentences quoted from the built text, the tables
  above, what does not change and what was not run again: `paper/CORRECTION_2026-12-13.md` and `.pdf`, written by
  `tools/phase8/correction_notice.py` from the results files.
- The site: the second finding of The Moon Base and the line on Cargo Dispatch are corrected; a note "Set right on
  13 December 2026" stands under the busier-base text, which is kept as published; Publications says what changed.
  Each corrected sentence is guarded on the results file (`site/lib/correction.mjs`).
- The README's two Phase 7 findings carry dated notes.

**What was not done.** The papers' PDFs were not rebuilt: both article editions are at the limits their format
sets (P1 at 11,999 of 12,000 words, P3 at 30 of 30 pages), so a note inside them needs a cut that is the author's
to make. The stored results of E63 and E70 are untouched. No other experiment of the four papers was run again on
the corrected engine; the notice lists them. The published engine remains the default.

## 3. HaulNet

### 3.1 Design (`lunarsim/haulnet/`, `docs/phase8/BACKEND_PLAN.md` section 4)

- **Where it sits.** Inside the marketplace's own auction, through the selector hook that exists since Phase 5. It
  sees only offers that already passed every hard check (capacity, standards, team rules, night, links, reach) and
  can only choose among the six lowest bids. Offer 0 is the marketplace's pick.
- **What it sees.** 24 numbers per offer, 11 for the state of the base; nothing hidden inside the simulator.
- **The network.** A rank tower (offer and context encoders, one self-attention layer over the offers, a score per
  offer) and a job tower (a time band and two risks per offer). Four members, 30,966 numbers each.
- **The teacher.** At a decision it copies the simulation once per offer (same random streams), commits the offer,
  runs the marketplace for 168 h and scores the priority-weighted hours cargo waited. One simulated year at 128
  times the landings takes it about 16 minutes; it is a reference, not a rule one could run.
- **The gate.** Another offer is taken only if all four members put it below the marketplace's pick and the mean
  predicted gain exceeds one standard deviation plus a margin (0.05, chosen on tuning seeds). Otherwise the
  decision is the marketplace's.

### 3.2 Was there anything to learn? (`results/haulnet/headroom.json`, tuning seeds 2000-2007)

Teacher as the dispatch rule for a whole year, minus the marketplace, delay of urgent cargo: x 1 -0.20 h
[-0.40, +0.02]; x 16 -0.35 h [-1.12, +0.41]; x 64 -1.86 h [-2.65, -1.14]; x 128 -5.14 h [-5.93, -4.32].

### 3.3 Training (`results/haulnet/training.json`)

130,365 labelled decisions and 134,190 finished jobs from training seeds; 44,001 decisions and 89,549 jobs from
tuning seeds. 12.4 minutes on a laptop CPU. On the tuning decisions the network's first pick is the teacher's in
39 % of cases, and the offer it would take is worth 2.8 priority-weighted hours against the teacher's 29.3: one
step at a time it recovers about a tenth. In closed loop it does far better (next section), because the choices
compound. **An ablation we report against ourselves:** one member without attention scored slightly better on the
tuning decisions (-2.47) than the first member with it (-2.02). On this evidence attention is not what makes it
work; the week-ahead teacher is.

### 3.4 The evaluation: E72 (`results/E72_haulnet.json`, `paper/atc/PREREG8.md`)

Seeds 1-30, never used in training or tuning; engine revision 8; one pass, model frozen beforehand (SHA-256 in
`results/haulnet/haulnet-v1.json.sha256`). Gated HaulNet minus the marketplace, delay of urgent cargo:

| Base | Marketplace | HaulNet minus marketplace | Reading | Choices changed | Teacher (seeds 1-8) |
|---|---|---|---|---|---|
| MB-3 x 1 (NASA) | 14.18 h | -0.12 h [-0.59, +0.51] | no difference | 5 % | |
| MB-3 x 16 | 12.37 h | -0.46 h [-0.82, -0.09] | sooner | 5 % | |
| MB-3 x 64 | 15.49 h | -1.07 h [-1.33, -0.81] | sooner | 10 % | -2.22 h [-2.75, -1.75] |
| MB-3 x 128 | 21.85 h | -2.58 h [-2.96, -2.17] | sooner | 18 % | -4.68 h [-5.59, -3.73] |
| MB-2 x 64 (a load it was not trained at) | 11.51 h | -0.22 h [-0.38, -0.06] | sooner | 4 % | |
| P2 x 4 (a base it was never trained on) | 8.15 h | -0.88 h [-1.31, -0.44] | sooner | 2 % | |

At 128 times that is 11.8 % sooner, about half of what the teacher gains, at about 80 times the teacher's speed
(12 s a simulated year). Always following the network (no gate) gives -2.77 h at 128 times: the gate costs little
and changes 18 % of choices where the ungated network changes 66 %. Other measures at 128 times, HaulNet minus the
marketplace: mean delay of all cargo -0.59 h (lower), energy -10 kWh (lower), rovers caught by the night and the
spread between owners no difference shown, share delivered unchanged. At P2 x 4 energy is 19 kWh a year higher.

Pre-registered hypotheses:

| | Claim | Outcome |
|---|---|---|
| H26 | no difference at NASA's rate | **supported** |
| H27 | sooner at x 64 and x 128 (rungs named before training) | **supported** |
| H28 | both risk heads calibrated (error at most 0.05) **and** the time band holds 70-90 % of jobs | **not supported** |
| H29 | never shown slower on the ladder | **supported** |
| H30 | not shown slower away from its training | **supported** |

**H28 in full.** On 215,267 evaluation-seed jobs the night risk is calibrated (error 0.0002) and sharp (AUROC
0.999; Brier 0.00036 against 0.00239 for the base rate). The fault risk is calibrated (error 0.0010) but has no
skill (AUROC 0.53; Brier equal to the base rate's): faults in this engine strike at random, so there is nothing to
predict beyond exposure. The time band holds 99.1 % of jobs, outside the 70-90 % we registered. The clause was
badly posed: 98.7 % of jobs take exactly their planned time, and no band that contains that value can hold only
80 % of them. We report it as not supported and do not re-fit.

### 3.5 What is and is not new

Not new, and not claimed: attention for assignment, ensembles, learned values beside a matching solver. As far as
our searches of 13 December 2026 found (`research_notes/phase8/R2_competitors.md`, `R3_network_intelligence.md`):
a learned dispatcher for a fleet of several owners at a lunar base that hands uncertain decisions back to a checked
mechanism and reports how often; that is trained on a forward-looking teacher after a one-step teacher failed; that
gives calibrated lunar risks beside its choice; and that is published with the load at which it stops helping.

## 4. The site

- **Network Intelligence** (`/intelligence/`, Systems menu; "Open in its own window"): the network runs in the
  browser on 60 real choices of one evaluation year; the choice is shown on the real terrain in 3D and on a map;
  each offer carries its score, time band and two risks; a diagram shows the attention between offers, and three
  sliders change one offer and run the network again; charts and tables of sections 2 and 3; a table of other
  teams with sources, including where they are ahead. The JavaScript forward pass reproduces the Python check
  vectors, and all 60 replayed choices come out as the Python run decided (`site/tests/intelligence.test.mjs`).
- **3D fixes:** front faces only for the terrain, with the skirt wound outwards; the far tile no longer drawn under
  the 5 m patch; sin-free hashes; star size by pixel ratio; the Explore, landing-lab and traffic-sandbox canvases
  reachable by keyboard; the finder's renderers released; no seam in the dust and scour streaks; rocks as closed
  solids in five shapes.
- **3D look:** lunar-Lambert shading with an opposition surge; shadows that are not one flat grey; the real Earth
  (NASA Blue Marble) with clouds, an atmosphere limb, phases and rotation.
- Not done, and still open in `FRONTEND_PLAN.md`: the heightmap decode in a Worker, AgX tone mapping, cascaded
  shadows, terrain level of detail, a star catalogue, status by shape as well as colour.
  (15 December 2026: the Worker decode, status by shape and the P3 contrast items were done, and AgX was tried and
  not adopted; see the Phase 9 entry of `CHANGELOG.md`. Cascaded shadows, terrain level of detail and the star
  catalogue followed the same day: `docs/render/RESULTS.md`.)

## 5. Checks

| Suite | Result |
|---|---|
| `pytest tests` (all extras installed) | 988 passed, 2 skipped (847 passed and 17 skipped before the phase, without the extras) |
| `node --test site/tests/*.test.mjs` | 205 of 205 |
| `python -m lunarsim.vv8` | 16 of 16 (`results/vv_phase8.json`) |
| `python -m lunarsim verify` | 20 of 20 (unchanged) |
| Headless Chrome on the 3D pages | no console or shader error |

## 6. Limits

- Simulation only. The cargo multipliers above 1 are our experiment, not NASA's plan.
- HaulNet was trained and judged in the same simulator. Its gain is the gain of a week of look-ahead in a model
  whose faults are memoryless and whose jobs almost always take their planned time.
- The teacher scores waiting time only; energy and operator time are reported, not optimised.
- Evaluation covers two scenario families beyond the training one, at one load each.
- The existing learned models (lander, rover, wrong-position detector, skyline) were re-tested, not retrained.
- No outside review. The competitor table rests on public pages and papers read on one day.
