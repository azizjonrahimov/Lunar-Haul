# Phase 9: what we say before the evaluation of HaulNet-Edge (E74)

Written 14 December 2026, after the edge model was trained and its gate chosen on the tuning seeds (2000-2999), and
before any run on the evaluation seeds named below. The model file is frozen by its SHA-256
(`results/haulnet/haulnet-edge-v1.int.json.sha256`); `tools/phase9/run_e74.py` refuses to run if the file's hash is
not the stored one.

## What is tested

HaulNet-Edge is the fleet model in the form a circuit board runs: four members of 7,654 numbers each, integers only
(`lunarsim/haulnet/edge.py`). It sits where HaulNet v1 sits: inside the marketplace's auction, choosing among the
marketplace's own six lowest offers, with the same gate. The arm that matters is **edge_int**, gated: the integer
arithmetic that the generated C reproduces bit for bit.

## Design

- Engine revision 8 (`Scenario.p8 = all`), as E72.
- **Seeds 3001-3030.** They were used by nothing before: training read 1000-1999, tuning 2000-2999, E72 read 1-30.
  E72's seeds are not reused because v1 was judged on them and its numbers are known to us.
- Cells: MB-3 at 1, 16, 64 and 128 times the landings; MB-2 at 64 times; P2 at 4 times (a family neither model was
  trained on). The same six as E72.
- Arms: marketplace; haulnet (v1, gated); edge_float (gated); edge_int (gated); edge_int_ungated.
- Outcome: mean delay of urgent cargo, censored at the horizon (`urgent_delay_cens_h`), paired by seed, 95 %
  percentile bootstrap, 20,000 resamples, seed 20261215. "Sooner" means the whole interval of (arm minus
  marketplace) lies below zero; "slower" means it lies above; otherwise "no difference shown".
- One pass. No number of this document or of the model changes after the runs.

## Hypotheses

| | Claim | Supported if |
|---|---|---|
| H31 | The edge model is never shown slower than the marketplace. | edge_int is not "slower" in any of the six cells |
| H32 | It is sooner where there is something to gain. | edge_int is "sooner" at MB-3 x 64 and at MB-3 x 128 |
| H33 | Integers cost nothing that matters. | in every cell, edge_int minus edge_float is "no difference shown" and its mean is within 0.25 h of zero |
| H34 | A model a quarter of v1's size keeps at least half of v1's gain at the busiest rung. | at MB-3 x 128, (edge_int minus marketplace) is at most half of (haulnet minus marketplace), both means, both below zero |

We expect H31 to H33 to hold. H34 we do not know: on the tuning decisions the edge model's gated value is reported in
`results/haulnet/edge_training.json` beside v1's, and closed-loop results have differed from one-step results before
(Phase 8, section 3.3).

## What will be reported whatever happens

Every cell and arm with its interval; the share of choices each model changed and handed back; energy and operator
hours (not optimised, reported); the outcome of each hypothesis as written above, including "not supported".
