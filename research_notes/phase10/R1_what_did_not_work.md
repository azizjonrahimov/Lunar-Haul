# R1 — The README's five "things that did not work": what the files show (15 December 2026)

Read-only review of the results and the engine, before any new run. File:line references are to the repository at
commit `6d5fe76`. Inference is marked.

## 1. Marketplace vs random at NASA's cargo rate
- E63 (`results/E63_moon_base.json`, seeds 1-30): marketplace minus random, urgent delay: MB-1 +1.92 h [+0.36, +3.82],
  MB-2 -0.38 [-1.78, +1.17], MB-3 +1.53 [+0.25, +3.60]. E70 load ladder (MB-3): the marketplace is ahead only at 128x
  (-1.68 [-2.35, -1.01]).
- The fleet is idle: utilisation 0.29 % (marketplace) and 0.35 % (random) at m = 1; 35 % and 43 % at the crossover.
- E63b's one-at-a-time ablations move MB-3 by at most 0.15 h; the gap was called unexplained. E70's no-failure arm cuts
  the m = 1 gap to +0.47 [+0.12, +0.92]: part of it is landing outcomes drawn from a shared random stream consumed in a
  different order by different rules.
- On the corrected engine (E73): MB-1 +1.14 [+0.32, +2.16]; **MB-2 -1.21 [-2.40, -0.23], marketplace faster**; MB-3
  +0.12 [-2.42, +2.32]; random ahead by 0.43-0.59 h at 4x, 16x, 32x; the 128x crossover stands (-1.94).
- Inference: with the fleet over 99 % idle, every rule finds a vehicle at once; the rule hardly matters.

## 2. Safe-return rule (E65, H22) and cargo receipts (E66)
- E65: not supported. The baseline marketplace already refuses a job whose mean plan ends after nightfall
  (`lunarsim/dispatch.py:209-215`). Seeds 31-1030: strandings fall 6->4, 10->7, 9->7 at a cost of 0.05-0.23 h urgent
  delay; **every stranding left involves a fault repair** (overrun about the 24 h repair time). Covering one repair per
  vehicle removes them all and costs 3.9-7.8 h.
- E66: receipts arrive no sooner than the existing task-state report (6 of 9 cells; later in 3). Their value would be
  in content (signature, condition), which E66 does not measure.
- Inference: the safe-return rule can only beat the existing night check if faults can be foreseen (item 3).

## 3. HaulNet's fault risk has no skill
- E72: fault head AUROC 0.529, Brier equal to the base rate's; E74 tuning AUROC 0.631.
- The engine draws each vehicle's next fault from an exponential in driving hours (`lunarsim/engine.py:323`), redrawn
  after each 24 h repair (`engine.py:1226-1234`); MTBF 500 h, "Assumed" (`tools/moonbase/build_pack.py:170-171`).
  The hazard is constant and memoryless; it depends on nothing observable but exposure. No predictor can have skill
  beyond exposure: this is a property of the model, not of HaulNet.

## 4. The integer model's 0.30 h gap (E74, H33)
- MB-3 x128: +0.296 h [-0.060, +0.644] (no difference shown, mean past the 0.25 h bound); MB-2 x64: -0.122
  [-0.242, -0.006] (integer *sooner*). H33 needed both inside 0.25 h and no shown difference everywhere.
- Post-training quantisation, int8 per-tensor weights, no quantisation-aware training (`lunarsim/haulnet/edge.py`).
  Gated picks differ in 0.49 % of decisions; at 128x about 78,000 choices a year, so hundreds differ, and each changes
  every later decision (divergence).
- Inference: the noise floor of "the same model, one tiny change" at 128x was never measured; if it is near 0.3 h, a
  0.25 h bound could not be met by any model.

## 5. The twelve accounting fixes
- `Scenario.p8` (default off: the published engine). E71 measured each fix; E73 reran E63 and E70 on both engines.
- Not rerun on the corrected engine: operator-hour and cost figures, P1's Earth-link, team-lift, learned-bid and
  protocol experiments, P2's traffic and encounter experiments, P3's radio, position, market-design and fleet-sizing
  (E64) experiments, E63b, P4's engine runs, and E65 (made before the switch existed; inference from its date).
- Making the corrected engine the default changes published results and breaks the byte-identity tests by design:
  the owner's decision.

## Seeds already spent
1-30 (E63, E70-E73), 31-1030 (E65), 1000-2999 (HaulNet training and tuning), 3001-3030 (E74). A new evaluation
starts at 3031 or above.
