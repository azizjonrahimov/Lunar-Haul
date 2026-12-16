# Phase 10 — results: the five things that did not work, looked at again

Written 15 December 2026. Research: `research_notes/phase10/` (R1 what the files showed, R2 wear faults, R3 the rerun
inventory). Registered before each run: `PREREG10.md`. Owner's decisions (15 December 2026): rerun on the corrected
engine and then make it the default; add wear-based faults behind a switch.

## 1. "At NASA's cargo rate our marketplace showed no advantage over random allocation" — E75

On seeds read by nothing before (3101-3130), engine revision 8, marketplace minus random, urgent delay
(`results/E75_marketplace_random.json`):

| Cell | Difference (h) | Reading |
|---|---|---|
| MB-1, own rate | -0.68 [-1.61, +0.08] | no difference shown |
| MB-2, own rate | **-0.52 [-1.05, -0.10]** | **marketplace sooner** |
| MB-3, own rate | -0.16 [-0.54, +0.16] | no difference shown |
| MB-3 x 2, 4, 8, 16, 32, 64 | -0.35 to +0.32 | no difference shown in every rung |
| MB-3 x 128 | **-2.20 [-2.87, -1.52]** | **marketplace sooner** |

H35 (no difference at the packs' own rate) not supported: on MB-2 the marketplace is sooner. H36 supported: random is
never shown sooner (E73's random-ahead readings at 4, 16 and 32 times did not come back). H37 supported.

**What it means.** At the packs' own rate the fleet is idle more than 99 % of the time (utilisation 0.3 %), so any rule
finds a rover at once; the choice of rule matters little and nowhere hurts. The old sentence came from the published
engine; on the corrected engine and new seeds the marketplace is never worse and is better on MB-2 and when the base
is busy.

## 2. "We predicted the integer model would match its float version within 0.25 h everywhere" — E76

Seeds 3201-3230 (`results/E76_divergence.json`). Besides the integer model, an arm that takes the float model and flips
0.49 % of its choices at random: as often as integers and floats disagree, at random places.

| Cell | Integer minus float | Float with flips minus float |
|---|---|---|
| MB-3 x 64 | -0.03 [-0.24, +0.19] | -0.18 [-0.41, +0.05] |
| MB-3 x 128 | +0.24 [-0.08, +0.58] | -0.18 [-0.48, +0.11] |
| MB-2 x 64 | +0.07 [-0.03, +0.18] | +0.07 [-0.05, +0.20] |

H38 supported: changing 0.49 % of choices at random moves the busiest cell by up to half an hour. H39 supported: the
integer model is within that noise everywhere. **What it means.** One changed choice changes every later one; at 128
times the landings that alone moves the result by about as much as we saw. A 0.25 h bound was not one any model could
be held to there, so H33 was badly posed, not a cost of integers.

## 3. "HaulNet's fault-risk estimate has no real skill: faults in the model are random" — E77

The engine's faults were a memoryless clock: nothing could foresee them. Behind a new switch (`Scenario.wear`,
`lunarsim/wear.py`; off = the published faults, bit for bit) faults now come mostly from wear: a Weibull life (shape 2)
used up faster by load (bearing life, ISO 281) and slope (gear life, Townsend, Coy and Zaretsky, NASA), beside a 30 %
random share. Calibrated on seeds 4001-4030 to the published fault rate (1.69 against 1.71 per 1,000 driving hours).
`results/E77_wear.json`, `results/phase10/`.

| Fault risk on seeds 4301-4330 | With wear | Published faults (control) |
|---|---|---|
| AUROC, full model (exposure, wear age, wear rate, load) | **0.74** [0.68, 0.81] | 0.62 |
| AUROC, exposure only (HaulNet's present input) | 0.70 | 0.61 |
| Full minus exposure-only | +0.04 [-0.01, +0.08] | +0.02 [+0.00, +0.03] |

H40 not supported: faults became clearly easier to foresee (0.74 against 0.62), but with 104 faults on the evaluation
seeds the gain of the wear inputs over exposure alone is not shown. H41 not supported, and the bound was ours to blame:
even under memoryless faults a longer job is likelier to see one, so exposure alone gives 0.61; we had set 0.60.

**Safe return** (seeds 5001-6000, 1,000 years in each of three packs, `results/E77_sr_runs.csv`):

| | Fault strandings | Cost: urgent delay over the base rule (h, per pack) |
|---|---|---|
| base rule | 7 | 0 |
| E65's safe-return rule | 5 | 0.06-0.22 |
| the same, adding a repair's time when the fault risk is high | **3** | 0.13-0.23 |
| adding a repair's time to every job | 0 | 4.3-4.8 |

H42 supported, on few events: knowing the risk removes some of the strandings the rule could not (3 left of 5) at
about the rule's cost, a twentieth of the blanket arm's. With only a handful of strandings in 3,000 years this is weak
evidence. **What it means.** HaulNet's fault estimate had no skill because the model gave it nothing to see. With
faults that wear like real parts, a risk estimate does have skill and makes a safe-return rule worth more; how much
the wear inputs add beyond job length needs more faults than one month of data per seed gave.

HaulNet's choices do not use the risk, so its decisions are unchanged; its fault head's input (exposure only) is the
"exposure only" row above.

## 4. "A safe-return rule and cargo receipts added nothing" (R1, item 2)

Safe return: see section 3; with foreseeable faults it adds something. Cargo receipts (E66): their value is in what they
carry (a signature, the condition of the goods), which no replay of message timing can measure; we leave the sentence
as it is.

## 5. "Twelve accounting mistakes, fixed behind a switch" — E78

Every experiment the correction notice listed as not rerun was run again on the corrected engine (revision 8), in a
separate checkout of commit 39741ad, with its own runner, seeds, cells and reading rule (`PREREG10.md` D): Phase 5
(E40-E43, E47), E46 and its value-of-time sweep, E48, E50 and its follow-ups (E50b, near-base, overlaps, coverage),
E51, E53, E54, E61-E66, E70, the learned bid and B-117's checks, B-105. Every leaf that changed is in
`results/E78_rev8_moved.json`; the registered readings, with their numbers, in `results/E78_readings.json`
(`tools/phase10/moved.py`, `e78_readings.py`).

**Readings that changed** (revision 7 as published, then revision 8):

| Experiment | Reading | Published engine | Corrected engine |
|---|---|---|---|
| E40 (P1, P2) | H3a: the auction equals the oracle within 10 % | not supported as stated; -0.84 h [-2.91, +0.95] | **supported**; -0.03 h [-1.11, +1.06], margin 1.53 h |
| E40 (P1, P2) | Earth relay 0.8 against the oracle, load 60 | worse; +14.0 h [+7.9, +20.5] | unclear; +5.6 h [-3.7, +14.1] |
| E41 (P1) | H3c: cells where the leader rule matches the auction | 2 of 10 | **6 of 10** (loss 0.1, mast 2, range 2 and 10 km added) |
| E41 (P1) | radio loss at which the learned bid falls behind the oracle | 0.4 | 0.25 |
| B-122 (P1 5.6) | the learned bid's guard runs at 30 % load: the linear correction cuts the urgent wait | shown; -2.41 h [-4.71, -0.10] | not shown on the 10 guard runs alone; -1.85 h [-4.44, +0.74] (the evaluation itself still shows the cut: 17.6 % at 30 %, 38.0 % at 60 %) |
| E46 (P3) | H5 clause 1: an owner gains by misreporting under first price | not shown; $7.7M [-1.5, 18.5] (3 equal) | **shown**; $20.0M [2.0, 40.6] (3 equal), $15.8M [3.2, 29.2] (unequal) |
| E46 (P3) | H5, all three clauses | clauses 2 and 3 | **all three, both packs** |
| E50 (P2, P3) | H10 part 2: dead reckoning alone is slower than perfect positioning | not shown; [-0.10, +0.28] h | **shown**; [+0.16, +0.99] h |
| E50 (P2, P3) | H9 clause 2: ranging keeps the 95th-percentile error inside 5 m near the base, every seed (Phase 6 family) | supported, 30 of 30 seeds | **not supported**, 29 of 30 (H9 now holds in one clause of three) |
| E48 (P1, P3) | mean radio hops to BASE in E40's month | 1.024 | 1.001 |
| E54 (P2, P3) | H14 clause 1 at 10 tries, 180 s, loss 0.25 | supported; -0.13 jobs [-0.27, -0.03] | not supported; -0.13 [-0.30, 0.00] |
| E62 (P2, P4) | H19 (a): terrain rule's delay equals the radius rule's within 5 % | supported; +0.09 h | not supported; -0.23 h, 90 % ratio interval [-5.7 %, +1.8 %] |
| E62 (P2, P4) | where the terrain rule makes urgent cargo wait longer than the 1 km radius | Phase 2, +0.88 h [+0.18, +1.90] | Phase 3, +1.09 h [+0.04, +3.05]; Phase 2 +0.31 h [-0.56, +1.45] |
| E65 (P1, P3) | H22, MB-2 | not supported | not testable (the base rule no longer strands a rover there) |
| E66 (P1, P3) | receipts at drop-and-retry, loss 0.4: sooner at the site | no; +2.0 s [-5.6, +9.6] | yes, by seconds; -6.8 s [-12.8, -0.8] |
| E70 (P1, P3) | cells where the backlog grows | MB-3 x 32 pooled greedy among them | that cell no longer (slope interval holds zero) |

**Unchanged:** E43 H8 (supported at 1 and 2 times the traffic, not at 4 and 8); E47; E40 H6; E41 H3b; E46 H5
clauses 2 and 3 and the value-of-time sweep (clause 3 holds at every level); E50 H10 part 1; E51, E51b, E53, E54's
ledger and lost-link figures; E61 H17 (partly) and H18 (not testable); E62 H19 overall (not supported: clauses b and
c fail on both engines); E63 H20 (partly); E64 H21 (supported); E65 H22 MB-1 (not testable) and MB-3 (not
supported); the learned bid's evaluation (linear correction below zero at both loads, the network not distinguishable
from hand-built bids) and B-117's checks (numbers moved, no reading).

**What it means.** On the corrected engine the auction is as good as the oracle on P1's main test, a leader rule
matches it in more cells, first-price is shown open to misreporting (so P3's case for second price is stronger), and
dead reckoning alone is shown to cost delay. Two small claims weaken: P4's terrain rule is no longer shown to cost
the same as the radius rule, and P3's store-and-forward advantage at one retry budget is no longer shown. Nothing
that was a headline in the README changed sign.

**A mistake the change of default found.** Making revision 8 the default made one test fail: E65's safe-return rule
checked a drive against the driving table's 4 s round-trip column, while the corrected engine draws drive times from
the 5 s column (interpolated). The check and the engine now share one function (`Simulation._leg_entry`). E65 and
E77's safe-return runs were done again with it: no reading changed (E77: strandings 7, 5, 3, 0 as in section 3; the
first pass is in `results/phase10/legbug/`).

**A second mistake, in a tool.** The road-closure tool of E62 (`tools/moonbase/closures.py`) reads each vehicle's
movement records to count steps on closed road. On the corrected engine an empty drive that suffers a fault or needs
a charge is one record whose end includes the repair; the tool spread the vehicle over the road for the whole time,
so under the terrain rule a few vehicles appeared on closed road in a window (4 steps in MB-1, seed 1) that had in
fact arrived before it opened. The tool now reads the drive for its driving hours and the rest at the destination,
as the engine books a job's repair at its last stop. E62 was run again: every delay is the same, the counts of
steps with a direct path moved by under 0.3 %, and under the terrain rule no vehicle drives on closed road. On the
published engine no record has this shape, so nothing published changes.

**A third mistake, in the order of the reruns.** E63b (the marketplace with one part switched off at a time) compares
each ablation with the full marketplace of E63's runs. Its table was built on 15 December before E63 itself had been
run again, so the first pass set revision-8 ablations against revision-7 baselines: no seed matched the full
marketplace, where on either engine parts that are never used (backhaul, consolidation) leave every seed unchanged.
The table was built again after E63 (16 December). On the corrected engine Phase 1's marketplace is 1.14 h slower
than random allocation [+0.30, +2.16] and no single part switched off closes that gap; Phase 2's is 1.21 h faster
[-2.38, -0.23]; Phase 3 shows no difference [-2.44, +2.29]. The Moon Base page now says the unexplained gap is Phase
1's, with a guard on every ablation's reading.

**Timings measured under load.** B-105's per-robot bid timing is wall-clock time on this laptop. The first pass timed
it while other reruns were running, and at four times the fleet two of three passes came out at 1.31-1.32 s against
the one-second decision. Timed again with nothing else running, the three passes agree within 2 %: 0.08 s, 0.48-0.49 s
and 0.28-0.30 s at one, four and eight times the fleet, all under the decision at the central factor (as on revision
7). The timing passes, not the engine, had moved.

**Typed sentences.** The Phase 6 family (`results/phase6_family.json`) wrote its H9 and H10 decisions as fixed text,
whatever the numbers. Both are now written from the clauses: on the corrected engine H10's dead-reckoning clause holds
(p = 0.014) and H10 still fails as a whole, on "the gap grows"; H9's "ranging near the base" clause fails by one seed
of 30, so H9 holds in one clause of three, not two. The site's sentences that rest on these readings (the Moon Base
busier-base paragraph, the Landing Safety closure card, the line against random allocation) were rewritten to the
corrected readings, each with a guard that stops the build if the numbers stop fitting the words.

**Runs the first pass missed.** Several runners stop at their time budget and still exit 0, and some later steps
(B-105's timing passes, E53's and E54's v0.2 tables, E54's link shares, B-103) are separate commands. Each was found by
comparing the top-level keys and seeds of every rerun file with its revision-7 copy, and run.

**The default.** Since this phase an unset `Scenario.p8` is the corrected engine. The published engine is
`p8={"fixes": []}`, `--p8 none` on the command line, or `LUNARSIM_ENGINE_REV=7`. `results/ENGINE_REV.json` lists which
stored results are on which engine: Phases 1-4 (E1-E39) and the experiments that do not use the engine's accounting
were not rerun and reproduce with `LUNARSIM_ENGINE_REV=7`. The replaced revision-7 reading files are in
`results/rev7/`; the revision-7 run tables are at commit 39741ad.
