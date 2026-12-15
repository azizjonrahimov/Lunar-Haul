# Phase 8 — Backend plan: fix the simulation, correct the physics, build HaulNet

Written 2026-12-13, before any Phase 8 code change. Inputs: the five research reports in
`research_notes/phase8/` (R1 NASA and primary sources, R2 competitors, R3 network intelligence, R4 3D, R5 internal
digest and bug hunt). Every bug below was re-read in the code; line numbers are from the tree of 2026-12-13.

## 0. Baseline before Phase 8 (measured, not assumed)

| Check | Result |
|---|---|
| `pytest tests` (core deps) | 847 passed, 17 skipped (all skips = optional extras not installed) |
| Previously-skipped tests with `[ml]`, `[terrain]`, `[service]` extras | 103 passed |
| `lunarsim verify` | 20 of 20 checks passed (1 skipped: needs `[ml]`) |
| Site: `npm run build` + `node --test site/tests/*.test.mjs` | build ok, 195/195 pass |
| One simulated year, P2-default, marketplace | 0.08 s; `copy.deepcopy(sim)` is 0.016 s and replays bit-identically |

The tests are green, so the bugs are **logic and physics errors the tests do not look for**. Each fix in §2 ships
with a test that fails before the fix and passes after it.

## 1. Ground rule: published numbers stay reproducible

Papers P1–P4 and the site read pinned results files; `tests/test_phase3_engine.py` checks byte identity of v2 runs.
So the plan separates two kinds of change:

* **Class U (unconditional):** crashes, hangs, validators and dead code. No published result can depend on them
  (a crash produces no result). These are fixed in place.
* **Class R (engine revision 8):** fixes that change simulated numbers. They are switched on by a new opt-in
  scenario block `p8` (following the `p5`/`mb` pattern), with one flag per fix so their effects can be attributed:
  `Scenario.p8 = {"fixes": "all"}` or `{"fixes": ["battery", "night_backhaul", ...]}`. `p8=None` is byte-identical
  to today. Every **new** Phase 8 run (E71, E72, HaulNet) uses `p8={"fixes":"all"}`.
* **E71 bug-impact study** then reports, per headline metric, rev 7 vs rev 8 and each fix alone, so a reader can see
  exactly which published numbers move and by how much (§3).

## 2. Bug fixes

### 2.1 Class U — fixed in place

| ID | File:line | Bug | Fix | Test |
|---|---|---|---|---|
| U1 (R5 D1) | `engine.py:260`, `illumination.py:116` | `illumination` + comms `start_year` ≥ 2032 crashes inside `year_start_h` | validate the combination at scenario load with a clear message naming the sun-link coverage (2028–2031) | `test_p8_unconditional.py::test_illum_year_message` |
| U2 (R5 C2) | `comms.py:574-583` | `_And` step can be 0 → 100 000-iteration spin → false "never linked" | `e += max(step, _EPS)`; merge abutting intervals in `_Intervals.__init__` | abutting-interval case returns the true next link |
| U3 (R5 C1) | `comms.py:115, 157` | validator accepts zero-gap (adjacent) windows; `illumination.py:68` rejects them | `<=` as in illumination | consistent-summary adjacent case is rejected |
| U4 (R5 D2) | `illumination.py:149` | spurious nightfall at the seam of the tiled sun series | merge touching intervals after tiling | lit-across-seam window has no false dark |
| U5 (R5 E7) | `rover/physics.py:57`, `site/src/rover/physics.js:17` | teleop moving speed negative above 60.8 s RTT | clamp with the engine's move-and-wait law (`engine.teleop_speed_kmh`) | speed > 0 and monotone for RTT 0–1200 s |
| U6 (R5 E1) | `atc/ejecta.py:212-219` | `sphere_range` returns inf for bound sub-escape trajectories | `2R(π+atan2(u,den))` below escape speed, inf above | range continuous across `den=0` |
| U7 (R5 A7, E14, C4, C5, B4) | `engine.py:591,615,688`; `learned.py:4,101`; `comms.py:1160,769`; `dispatch.py:282` | stale docstrings, dead expression, unused variable | correct the docs, remove the dead code | existing tests |
| U8 (R5 E12) | `engine.py:433` | `next_dark` docstring says "t if dark now", v2 returns next night start | doc fix | – |

### 2.2 Class R — engine revision 8 (`p8` flags)

| Flag | ID | File:line | Bug (verified) | Rev 8 behaviour |
|---|---|---|---|---|
| `battery` | A1 | `engine.py:1119-1124`, `:1246-1251` | charging only the deficit, then crediting a full pack: free energy | charge the deficit, pack ends at `max(0, battery+charged-need)`; a job whose need exceeds the whole pack gets mid-route charge stops (`ceil(need/cap)-1` stops, each `cap/charge_kw` h) |
| `driving_hours` | A3 | `engine.py:1125` | `driving_h` includes charge time and road waits → faults while charging | `driving_h` taken from the plan before battery/roads additions |
| `operator_hours` | A2 | `engine.py:1186,1190,1195,1226` | operator hours, operator booking and price include hibernation, MTTR and charging (~106 operator-h for a dormant teleop rover) | book operators and price on *active* hours (plan + interventions), keep `dur` for vehicle busy time |
| `reposition_costs` | A4 | `engine.py:978-1016` | repositioning is free: no battery, energy, operator, fault | apply battery/energy, operator demand and the fault clock as a job does |
| `delivery_times` | A5 | `engine.py:1201-1205` | delivery times prorated over a duration that includes all delays | stop time from the plan's unload segment, shifted by delays inserted before it (charge, plume hold); faults/night shift only the stops after the event |
| `multi_night` | A6 | `engine.py:1145-1152`, `:1270-1276` | only one night per job | loop: every night start before `t_end` adds a night |
| `load_energy` | A8 | `engine.py:659,676`, `:558,578` | every loaded leg uses the starting load; backhaul flat ×1.3 | per-leg onboard mass; backhaul `1+0.6·bh/cap` |
| `night_backhaul` | B2 | `dispatch.py:395-414` | backhaul appended after the night check → committed job runs into the dark | re-check night/feasibility on the full job; drop backhaul if it fails |
| `bundle_shrink` | B1 | `dispatch.py:395-398` | comment promises shrinking; code drops the vehicle for the whole call | retry with shrinking prefixes of the bundle down to the seed item; mark used only if all fail |
| `backhaul_pack` | B3 | `dispatch.py:405-413` | packs across pads then discards → wasted capacity | choose the pad with the most waiting return mass, then pack |
| `idle_charge` | E5 | `engine.py:816-819` | idle vehicles recharge in the dark and anywhere | recharge only while lit (solar) or at a charger site (`BASE`, `POWER`, `DEPOT`) |
| `psr_dark` | E12 | `world.py:29,148` | the PSR site's `night_dark` flag is never read | solar-only vehicles may not plan a stop at a `night_dark` site |
| `teleop_rtt_bin` | A10 | `phase3.py:135-137` | default 5 s RTT ties between 4 s and 6 s tables and picks the faster 4 s | interpolate between the two bins |

Each flag has a unit test that shows the wrong number under rev 7 and the corrected one under rev 8, plus a
conservation test (mass delivered + waiting + stranded + lost = landed) across all fixes on 10 seeds × 4 mechanisms.

### 2.3 Parameter corrections from the research (opt-in through `p8.params`)

Sources and quotes are in `research_notes/phase8/R1_nasa_sources.md`.

| Parameter | Today | Rev 8 value | Source |
|---|---|---|---|
| one-way latency | 1.3 s | 1.282 s mean (1.21–1.35 range) | R1 §4 |
| LTV energy | 350 Wh/km (v2), 58.5 Wh/km (rover tables), 758 Wh pack (p5) | one basis: 67 Wh/km Apollo LRV scaled to mass (40–110 Wh/km for 1 t) | R1 §2, R5 E6 |
| landing success, new lander type | catalogue | 0.3–0.5 fully nominal; miss 100 m (precision) / ≥400 m (current commercial) | R1 §6 (IM-1, IM-2, Blue Ghost 1, ispace) |
| shared launch-vehicle delay | none | correlated delay of 6–9 months on all missions sharing a vehicle/pad (New Glenn 2026) | R1 §6 |
| night survival | fixed 15 % of cycle | site-based: Connecting Ridge dark periods 3–5 days (92.27 % lit at 2 m) | R1 §5 |

These are a **sensitivity block**, not a silent change: E71 reports the headline with and without them.

## 3. New experiments

* **E71 — bug impact.** Scenarios P1/P2/P3-default and the Moon Base phase packs × mechanisms {inhouse,
  pooled_greedy, central_assign, marketplace, random} × 30 seeds × {rev 7, rev 8, each fix alone}. Output
  `results/E71_bug_impact.json` (+ CSV): per metric mean and paired 95 % bootstrap CI of rev8−rev7. Headline
  question: does any published ranking of mechanisms change?
* **E72 — HaulNet** (pre-registered in `paper/atc/PREREG8.md` before the evaluation run). See §4.

## 4. HaulNet — our network intelligence

### 4.1 Design principle (from R3 and our own negative results)

Our earlier learned bid imitated a *myopic* oracle and did not beat the hand rule (P1); at NASA's cadence the fleet is
idle > 99 % of the year and random allocation ties the marketplace (E63/E64/E70). So HaulNet does **not** replace the
checked mechanism. It (a) learns the **cost** the marketplace is missing — the downstream effect of a decision —
from a **forward-looking rollout expert**, (b) predicts **calibrated risks** the operators care about, and (c) **hands
any decision it is unsure about back** to the marketplace. Hard feasibility (capacity, standards, night, links,
reach) stays in the existing code; the network can only reorder feasible offers.

### 4.2 Data: the rollout expert

* Engine snapshot = `copy.deepcopy(sim)` (verified deterministic).
* At a dispatch call with ≥ 2 feasible offers, the expert takes the marketplace's offers (vehicle, bundle, route,
  bid), and for each of the top-K (K = 6) commits it on a clone, continues with the marketplace for H = 168 h on the
  **same random streams**, and scores the realised cost: Σ waiting hours of all ready items weighted by priority
  value of time, + energy and operator cost, + a stranding penalty. Label = cost of each offer; target ranking =
  argmin.
* Load ladder: landings × {1, 4, 16, 64, 128} (the E70 range where the rule starts to matter), 3 scenarios.
* Seeds 1000–1199 train, 2000–2049 validation/calibration, 1–30 evaluation (never seen in training).
* Free labels from every executed job: realised duration (ETA target), night stranding, fault, plume hold.

### 4.3 Network (all numpy at inference; PyTorch only for training)

* Offer tokens: 22 features per (vehicle, bundle) offer — bid (normalised), planned hours, approach hours, bundle
  mass/cap, n items, priority mix, oldest age, energy need / battery, hours to next dark at origin and destination,
  night_ops, autonomy one-hot, team flag, pad-closure proximity, backhaul mass, owner-matches-carrier.
* Context token: 12 features — backlog kg by priority, free vehicles, landings due in 48 h, time to night,
  operators free, load multiplier (log).
* Encoder: offer MLP 22→64, context MLP 12→64, **one self-attention layer over the offers of the call (4 heads,
  d = 64) + cross term to context**, then heads:
  1. **score** (ranking among offers, listwise softmax loss to the expert cost),
  2. **ETA** three quantiles (10/50/90 %) of realised/planned duration ratio (pinball loss),
  3. **risk** sigmoid heads: night stranding, fault during job, plume hold (BCE, temperature-scaled after training),
  4. **value**: expert cost of the chosen offer (Huber), used for the gate.
* ≈ 40 k parameters per member; **ensemble of 4** with different seeds.
* **Gate:** if the ensemble's top choice disagrees (members' argmax not unanimous) or the predicted cost margin is
  inside the ensemble spread, the call falls back to the marketplace's choice. The fallback rate is reported.
* Export: `results/haulnet/haulnet-v1.json` (weights, feature normalisers, temperature, check vectors) so the same
  forward pass runs in Python (`lunarsim/haulnet/infer.py`) and in the browser (`site/src/intelligence/haulnet.js`);
  a test asserts identical outputs on the check vectors to 1e-6.

### 4.4 Integration

`lunarsim/haulnet/` package: `features.py`, `expert.py`, `model.py` (torch, training only), `infer.py` (numpy),
`train.py`, `evaluate.py`, `mechanism.py`. The mechanism `haulnet` re-uses the marketplace's offer generation via
its existing `selector` hook (Phase 5 B-73) — no fork of the auction code. Registered in `dispatch.MECHANISMS`
lazily so core installs without torch keep working.

### 4.5 Evaluation (E72, pre-registered)

* Arms: random, inhouse, pooled_greedy, central_assign, marketplace, **haulnet (gated)**, haulnet (ungated),
  rollout expert (upper reference, too slow to deploy).
* Metrics: mean delay, priority-1 p90 delay, delivered share, night strandings, energy, per-owner urgent-delay
  spread (fairness). Paired by seed, 95 % bootstrap CIs, Holm correction across rungs.
* Risk heads: AUROC, Brier score and reliability diagram before/after temperature scaling. ETA: coverage of the
  10–90 % band (target 80 %).
* OOD: a held-out scenario (P1-default) and a fleet size not in training.
* **Pre-registered hypotheses** H26 (no gain at ×1 — expected, same reason as E63), H27 (gated HaulNet beats the
  marketplace on mean delay at ×64–×128), H28 (risk heads calibrated: ECE < 0.05), H29 (gate never worse than the
  marketplace by more than the CI). Negative outcomes are reported as plainly as positive ones.

### 4.6 What is genuinely new (and what is not)

New relative to R2/R3's search: a learned dispatcher for a **multi-owner** lunar fleet that (1) hands uncertain
decisions back to a checked mechanism and reports the hand-back rate, (2) predicts calibrated lunar-specific risks
(night stranding, plume hold, fault) next to its scores, (3) learns from a forward-looking rollout expert instead of
a myopic oracle — directly motivated by our own P1 negative result, (4) is evaluated on a load ladder that shows where
learning helps and where it cannot. **Not** new, and not claimed: attention for assignment, deep ensembles,
learned values in matching (Kool 2019, DiDi, NeurADP — cited).

## 5. Re-training and re-testing the existing learned models

| Model | Action | Pass criterion |
|---|---|---|
| Wrong-position detector (`lunarsim/nn`, E56) | retrain from scratch with the stored config | recall at 1 FA/pair-day within the stored CI |
| Learned bid (`atc/learned.py`) | rerun the smoke train + the parity tests | tests pass |
| Rover BC, lander BC | `pytest` with `[ml]` | pass (done: 103/103) |
| Skyline net (E69) | onnxruntime parity test | pass |

## 6. Verification additions

* `lunarsim verify` gains a Phase 8 block (`vv8.py`): mass conservation under rev 8, battery never above capacity
  and never created, operator hours ≤ active hours, delivery time ≤ job end, HaulNet Python/JS parity, gate fallback
  ≤ 100 %.
* CI: the new tests run without torch (HaulNet inference is numpy).

## 7. Order of work

1. U1–U8 (in place) → full test run.
2. `p8` block + flags + tests → full test run (rev 7 byte-identical).
3. E71 runner + results.
4. HaulNet: features → expert → data generation → training → export → mechanism → E72 → PREREG8 outcomes.
5. `vv8.py`, docs, CHANGELOG, README section.
