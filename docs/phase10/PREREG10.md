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

## C. Wear-based faults (to be added before its runs)

## D. The corrected engine on the experiments not yet rerun (to be added before its runs)
