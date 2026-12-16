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

## 5. "Twelve accounting mistakes, fixed behind a switch" — E78 (running)

The experiments not yet rerun on the corrected engine are being rerun in a separate checkout with their own seeds and
reading rules (`PREREG10.md` D). The table of what moved, the correction notice's new section and the change of
default follow when they finish.
