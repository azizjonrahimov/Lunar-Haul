# Phase 10: what we say before the runs

Written 15 December 2026, before any run named here. Research: `research_notes/phase10/`. Each section is fixed before
its own runs; a section added later says so and is dated. No number in a section changes after its runs.

Common to every section: paired by seed; 95 % percentile bootstrap, 20,000 resamples, seed 20261216; "sooner" means
the whole interval of (arm minus reference) lies below zero, "slower" above, otherwise "no difference shown". Primary
outcome: mean delay of urgent cargo, censored at the horizon (`urgent_delay_cens_h`). Seeds used before: 1-30, 31-1030,
1000-2999, 3001-3030.

## A. E75: the marketplace against random allocation, again, on seeds nothing has read

Why: the README says "at NASA's cargo rate our marketplace showed no advantage over random allocation" (E63, E70, on
the published engine). On the corrected engine (E73) the readings changed: MB-2 marketplace sooner, MB-3 no difference
shown, random ahead by 0.43-0.59 h at 4, 16 and 32 times the landings, marketplace ahead at 128 times. These were read
on seeds 1-30 after the readings on the same seeds were known.

Design: engine revision 8 (all twelve fixes). **Seeds 3101-3130.** Cells: MB-1, MB-2, MB-3 at their own landing rate
(m = 1); MB-3 at m = 2, 4, 8, 16, 32, 64, 128. Arms: marketplace, random (`tools/moonbase/rules.py`). Reported with
each cell: fleet utilisation of each arm.

| | Claim | Supported if |
|---|---|---|
| H35 | At the packs' own landing rate the rule does not matter: the fleet is almost always idle. | in all three packs at m = 1, marketplace minus random is "no difference shown" |
| H36 | E73's random-ahead readings at 4, 16 and 32 times were noise. | marketplace minus random is not "slower" at m = 4, 16 or 32 |
| H37 | The marketplace's advantage when the fleet is busy is real. | marketplace minus random is "sooner" at m = 128 |

We expect H35 and H37 to hold; H36 we do not know.

## B. E76: how far the integer model's 0.30 h gap is from what divergence alone gives

Why: H33 (E74) said the integer model would be within 0.25 h of its float parent in every cell; at MB-3 x 128 the mean
was +0.296 h [-0.060, +0.644], at MB-2 x 64 the integer model was sooner (-0.122 [-0.242, -0.006]). The gated picks of
the two differ in 0.49 % of decisions (`results/haulnet/edge_training.json`), and a changed pick changes every later
decision. Nobody measured how large a difference that alone produces.

Design: engine revision 8. **Seeds 3201-3230.** Cells: MB-3 at 64 and 128 times, MB-2 at 64 times. Arms:
- edge_float (gated), the float model of E74 (`results/haulnet/haulnet-edge-v1.json`, unchanged since E74);
- edge_int (gated), the frozen integer model (sha256 as E74);
- **edge_float_flip**: edge_float, except that each decision with a choice is changed, with probability 0.0049, to
  another pick (a pick of the marketplace's offer becomes the network's wanted offer, or the second offer if it wanted
  none; any other pick becomes the marketplace's). The coin comes from its own generator seeded from the run's seed;
  no stream of the engine is touched. It changes picks as often as integers do, at random places: divergence alone.

| | Claim | Supported if |
|---|---|---|
| H38 | Divergence alone moves the busiest cell by as much as the gap we saw. | at MB-3 x 128 the interval of (edge_float_flip minus edge_float) reaches 0.25 h or beyond on either side |
| H39 | Integers are no further from floats than divergence alone. | in each of the three cells, the interval of (edge_int minus edge_float) contains zero |

If H38 holds, a 0.25 h bound on (integer minus float) was never one any model could be held to at that load, and
H33 is reported as badly posed, not as passed. If H38 fails, the 0.30 h stands as a cost of integers.

## C. E77: faults that can be foreseen (added 15 December 2026, after A and B were run, before any run of C)

Why: the engine's faults are memoryless (R1 item 3), so HaulNet's fault risk has no skill (E72: AUROC 0.53) and the
safe-return rule's remaining strandings are all fault repairs (E65). The owner chose to add wear-based faults behind
a new switch. The model, its sources and what is assumed: `research_notes/phase10/R2_wear_faults.md`,
`lunarsim/wear.py` (`Scenario.wear`; None = the published results, byte for byte). Fixed here: beta = 2,
f_random = 0.3, and the other constants of `wear.DEFAULTS`.

Engine revision 8 throughout. Cells: MB-1, MB-2 and MB-3 at their own landing rate, and MB-3 at 16 times (more
driving, more faults). Seeds, each set read by nothing before:

| Step | Seeds | What |
|---|---|---|
| 1. Calibration | 4001-4030 | `calib` set (by bisection) so that faults per 1,000 driving hours with wear equal those without, over all four cells and the marketplace and random rules pooled, within 2 %. Then frozen. |
| 2. Training data | 4101-4200 | job logs (each started job: exposure = driving hours / the class's MTBF, the lead vehicle's wear age over its class's scale, the job's wear rate, its payload share; label: a fault during the job), marketplace and random rules. Model inputs: log exposure, log wear rate, wear age, its square, payload share. |
| 3. Tuning | 4201-4250 | the risk model's regularisation, and the threshold p* of the risk-aware safe-return arm |
| 4. Evaluation of the risk model | 4301-4330 | AUROC |
| 5. Evaluation of safe return | 5001-6000 | strandings are rare (E65 needed a thousand seeds) |

The risk model: logistic regression, trained on step 2. Two forms: **full** (all the features above) and
**exposure-only** (exposure alone, as HaulNet's present fault input). The same pipeline is run once more as a control
with the published faults: the switch on with f_random = 1, which is the published exponential clock in distribution
(`tests/test_wear.py`) and still records the same features (with the switch off there are none to record).

Safe return (step 5, MB-1, MB-2, MB-3 at their own rate; base rule the marketplace): arms **base**; **rule** (E65's
registered rule); **blanket** (E65's variant that adds one repair time for every vehicle of every job); **risk**
(adds one repair time only to jobs whose full-model fault probability is at least p*). p* is chosen on step 3 as the
smallest value whose urgent-delay cost there is at most half of the blanket arm's.

| | Claim | Supported if |
|---|---|---|
| H40 | With wear, faults can be foreseen. | on step 4 the full model's AUROC is at least 0.70 and the lower end of the 95 % interval (bootstrap over seeds) of (full minus exposure-only) is above zero |
| H41 | The skill comes from wear, not from a leak in the pipeline. | under the control (f_random = 1), the full model, refitted on its own step-2 data, has an AUROC below 0.60 on the same step-4 seeds |
| H42 | Knowing the risk makes safe return worth having. | summed over the three packs, the risk arm leaves at most 70 % of the rule arm's fault strandings, and in each pack its urgent-delay cost (risk minus base, mean) is at most half of the blanket arm's |

We expect H40 and H41 to hold. H42 we do not know.

## D. E78: the corrected engine on the experiments not yet rerun (added 15 December 2026, before any of its runs)

Why: the owner decided (15 December 2026) that the corrected engine becomes the default once every experiment the
correction notice lists as not rerun (`paper/CORRECTION_2026-12-13.md` section 5; `research_notes/phase10/R3`) has
been rerun on it and what moved is published.

Method, as E73: each experiment's own runner, unchanged, its **original seeds, cells, arms and reading rule**, run on
engine revision 8 (`LUNARSIM_ENGINE_REV=8`, read in `lunarsim/p8.py`) in a separate checkout of this commit, so that
the stored revision-7 results are not touched. The experiments that do not run the engine (R3) are not rerun.
For every registered hypothesis or reported reading of those experiments, `results/E78_rev8_moved.json` gives the
revision-7 value (as stored), the revision-8 value and whether the reading changed (e.g. "supported" to "not
supported", "sooner" to "no difference shown"). No new hypothesis; nothing is decided by the outcome: the default
changes either way, and every reading that changed is listed in a new section of the correction notice.
