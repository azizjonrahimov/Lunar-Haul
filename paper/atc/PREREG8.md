# Pre-registration: Phase 8 experiment E72 (HaulNet, a learned second opinion beside the marketplace)

Written 13 December 2026, after the headroom gate and E71 and **before any network had been trained** and before
any E72 run. The training data were being generated (training seeds 1000-1011 and 1500-1502, tuning seeds
2000-2003 and 2500-2501) when this was written; no model file existed. Changes made after the first E72 row exists
are listed at the end with the date and the reason; the original text stays. The general rules of `PREREG.md`
(common random numbers, percentile bootstrap 95 % interval with 20,000 resamples) apply unless stated.

## 1. What was already known when this was written

Stated so that a reader can judge what the predictions could lean on.

- **E71 (bug impact, `results/E71_bug_impact.json`)** ran the comparison rules (random, each owner alone, nearest
  free rover, batched, marketplace) on the evaluation seeds 1-30 for MB-1, MB-2, MB-3 and MB-3 x 16, 64, 128, on
  the published engine and on the corrected one. So the **marketplace's and the baselines' outcomes on the
  evaluation seeds are known**: on the corrected engine the marketplace minus random allocation (delay of urgent
  cargo) is +0.12 h [-2.44, +2.33] at MB-3, +0.43 h [+0.13, +0.75] at x 16, +0.06 h [-0.36, +0.47] at x 64 and
  -1.94 h [-2.72, -1.20] at x 128. **No HaulNet run exists on any seed.**
- **The headroom gate (`results/haulnet/headroom.json`, tuning seeds 2000-2007)**: the forward-looking teacher used
  as the dispatch rule for a whole year, minus the marketplace, delay of urgent cargo: x 1 -0.20 h [-0.40, +0.02];
  x 16 -0.35 h [-1.12, +0.41]; x 64 -1.86 h [-2.65, -1.14]; x 128 -5.14 h [-5.93, -4.32]. The teacher changed 21 to
  30 % of the decisions that had a choice. It needs about 16 minutes for one year at x 128; it is a reference, not
  a rule one could run.
- **Our own earlier negative result (paper P1)**: a learned bid that imitated a one-job-ahead teacher did not beat
  a hand rule (-0.25 h, interval -1.69 to +1.20).

## 2. Questions

- **Q-L (learning).** Can a small network that imitates the week-ahead teacher, placed beside the marketplace and
  allowed to overrule it only when its members agree, deliver urgent cargo sooner than the marketplace alone at the
  loads where the teacher does?
- **Q-G (the gate).** Does handing uncertain decisions back keep the network from doing harm where there is
  nothing to gain (NASA's own landing rate) and away from its training?
- **Q-R (risk).** Are the network's risk estimates (caught by the night, a fault on the job) and its time band
  honest on years it has not seen?

## 3. Conditions and data

- **Engine:** revision 8 (`Scenario.p8 = {"fixes": "all"}`, `lunarsim/p8.py`) in every run.
- **Seeds:** training 1000-1999, tuning and calibration 2000-2999, evaluation 1-30. Nothing about the network
  (weights, calibration, the gate's margin) is fitted on an evaluation seed.
- **The network:** as `docs/phase8/BACKEND_PLAN.md` section 4 and `lunarsim/haulnet/`: 24 features per offer and
  11 of the base's state; a rank tower with one self-attention layer over the offers of a decision; a job tower
  for the time band and the two risks; four members; under 200,000 parameters in all. Candidates are the six
  lowest marketplace bids of a decision; offer 0 is the marketplace's pick.
- **The gate (fixed before any evaluation):** the network takes another offer than the marketplace's only if (a)
  the mean over members of that offer's predicted cost change, plus one standard deviation over members, is below
  minus the margin, and (b) every member puts that offer below the marketplace's pick. The margin is the value from
  {0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.6, 0.8, 1.0} with the lowest mean teacher label on the tuning
  decisions (`tools/phase8/haulnet_train.py`).
- **Cells:** the ladder MB-3 x 1, 16, 64, 128; out of family MB-2 x 64 (that family was trained at x 32 and x 96)
  and P2-default x 4 (a family never trained on).
- **Arms:** random, each owner alone, nearest free rover, batched, marketplace, **haulnet** (gated; the rule we
  propose), haulnet_ungated, and on seeds 1-8 of MB-3 x 64 and x 128 the teacher (expert).
- **The heads** are scored on evaluation-seed jobs (seeds 1-6) of four rules (marketplace, random, nearest free
  rover, the night-blind marketplace) in five cells, because the marketplace alone almost never strands a rover.

## 4. Outcomes

Primary: mean delay of urgent (priority 1) cargo, censored at the horizon (`urgent_delay_cens_h`, as E63 and E70),
gated HaulNet minus the marketplace, paired by seed. Secondary, reported for every arm: the teacher's own measure
over the year (priority-weighted waiting hours, `week_cost`), mean delay of all cargo, share delivered, rovers
caught by the night, energy, operator hours, and the spread of urgent delay between cargo owners (worst owner minus
best). The gate: share of decisions with a choice that the network changed, and the share of its wishes that were
handed back.

A paired difference is read as **lower**, **higher** or **no difference shown** by whether its 95 % interval lies
wholly below zero, wholly above, or holds zero.

## 5. Hypotheses and how each is read

- **H26 (nothing to gain at NASA's rate).** At MB-3 x 1 the gated network shows **no difference** from the
  marketplace. *Not supported* if the reading is lower or higher. (Expected: the fleet is idle more than 99 % of
  the year; the teacher itself showed -0.20 h with an interval holding zero.)
- **H27 (it helps where the teacher helps).** At MB-3 x 64 **and** x 128 the gated network's reading is **lower**.
  These two rungs are named here, before the run, as the rungs where the teacher's interval excluded zero on the
  tuning seeds (`results/haulnet/prereg8_rungs.json`). *Supported* only if both are lower; the rungs at which it is
  lower are listed either way.
- **H28 (honest risks).** On the evaluation-seed jobs the expected calibration error of each risk head is at most
  0.05, and the calibrated time band holds between 70 % and 90 % of jobs (aim 80 %). *Not supported* if any of the
  three fails; each number is printed.
- **H29 (the gate does no harm on the ladder).** At none of the four ladder rungs is the gated network's reading
  **higher**. *Not supported* if it is higher at any rung.
- **H30 (nor away from its training).** At MB-2 x 64 and at P2 x 4 the gated network's reading is not **higher**.

Not hypotheses, reported as descriptions: the ungated network at every cell (how much the gate costs or saves);
the share of the teacher's gain the gated network keeps at x 64 and x 128 (seeds 1-8); every baseline's reading;
the ablation without attention (tuning decisions only).

## 6. What would make us report "the network adds nothing"

If H27 is not supported at either rung and the ungated network is not lower there either, the report says that a
network of this size, trained on this teacher, did not capture the gain the teacher showed, and the page says so in
its first screen. The risk heads are judged separately (H28).

## 7. Run order

1. `tools/phase8/haulnet_data.py --split train`, then `--split tune`.
2. `tools/phase8/haulnet_train.py` (weights, calibration, the gate's margin; tuning seeds only).
3. `tools/phase8/run_e72.py run`, then `table`. One pass; no cell is rerun with another model. If the model is
   retrained for any reason after a first E72 row exists, the earlier rows are kept in `results/archive/` and the
   reason is written below.

## 8. Changes after the first result

(none when written)

## 9. Outcomes (added 13 December 2026, after the run; the text above is unchanged)

Order of events: this file; training (`results/haulnet/training.json`); a closed-loop look on the tuning seeds
2000-2007 only (`results/haulnet/tunecheck_v1.json`: -1.28 h at x 64, -2.99 h at x 128), after which the model
was frozen (`results/haulnet/haulnet-v1.json.sha256`); E72, one pass (`results/E72_haulnet.json`). The gate's
margin came out at 0.05. No cell was rerun and the model was not retrained.

| | Outcome | Evidence (gated HaulNet minus the marketplace, delay of urgent cargo, 30 seeds) |
|---|---|---|
| H26 | supported | x 1: -0.12 h [-0.59, +0.51], no difference shown |
| H27 | supported | x 64: -1.07 h [-1.33, -0.81]; x 128: -2.58 h [-2.96, -2.17]; both lower |
| H28 | **not supported** | night risk error 0.0002 and fault risk error 0.0010 (both within 0.05), but the time band holds 99.1 % of jobs, outside 70-90 % |
| H29 | supported | no ladder rung reads higher (x 16: -0.46 h [-0.82, -0.09], lower) |
| H30 | supported | MB-2 x 64: -0.22 h [-0.38, -0.06]; P2 x 4: -0.88 h [-1.31, -0.44]; both lower |

Notes we owe the reader:
- **H28's band clause was badly posed by us.** 98.7 % of the evaluation jobs take exactly their planned time, so
  any band that contains that value holds at least that share; 80 % was never reachable. We did not see this
  before the tuning data existed. It stays "not supported".
- **The fault head has no skill** (AUROC 0.53; Brier equal to the base rate's). It is calibrated only in the sense
  that it returns the base rate. The engine's faults are memoryless.
- **Descriptions:** the ungated network reads lower at every rung but x 1 and changes 39 to 66 % of choices against
  the gate's 2 to 18 %; the teacher on seeds 1-8 gains 2.22 h at x 64 and 4.68 h at x 128, so the gated network
  keeps about half; on the tuning decisions a member without attention scored slightly better than one with it.
- **One thing done out of order, with no effect on the result:** while E72's runs were still in progress, the
  page's replay file was made (`tools/phase8/site_data.py`: one evaluation year, MB-3 x 64, seed 1, the gated rule,
  with the frozen model) and one of its choices was looked at in a screenshot of the page. That year is one of
  E72's own 1,396 runs; no summary of it was read, the model was already frozen and E72 had already started.
  Nothing was changed because of it. Apart from this, no evaluation seed was read before E72's table.
