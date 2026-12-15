# Correction notice, 13 December 2026

**Papers concerned.** P1, *Working Together Without Earth* (article and extended report), and P3, *The Vehicles, the
Network and the Market* (article and extended report). P2 and P4 make no statement that this notice changes; what was
not run again is listed in section 5.

**Status of the papers.** The papers and their PDF files are unchanged. This notice stands beside them. Both article
editions are at the limits of length their format sets (P1: 11,999 of 12,000 words; P3: 30 of 30 pages), so a note
inside them would need a cut elsewhere, which is the author's to make.

Everything here is simulation. Nothing was measured on lunar or flight hardware.

## 1. What was wrong

On 13 December 2026 a reading of the simulator's code found 12 mistakes in its book-keeping. No test looked for them
and every test passed. In short: a rover that charged part of its battery was credited a full one; a rover asleep
for the night still ran up operator hours and was priced for them; empty staging drives used no energy and no
operator; on a round with several stops each stop was given an even share of the whole trip's time; a job ran into
at most one night; every leg was charged energy for the starting load; the marketplace added return loads after its
night check; a bundle too long to finish before dark cost its rover the whole dispatch call; return loads for two
pads were packed and half left behind; parked rovers recharged in the dark; time on the charger counted towards the
next fault; and a radio delay half way between two driving tables used the faster one. Each is described, with the
line of code, in `lunarsim/p8.py` and `docs/phase8/RESULTS.md`, and has a test that shows the value before and after
(`tests/test_p8_engine.py`).

The corrections are opt-in (`Scenario.p8`, `lunarsim run --p8 all`). With the switch off the simulator gives the
published results value for value, so every number in the papers can still be reproduced.

## 2. How the correction was measured

- **E71** (`results/E71_bug_impact.json`): 39 cases of scenario and dispatch rule, 30 seeds, on the published engine,
  the corrected engine and each correction alone; 16,380 simulated years.
- **E73** (`results/E73_corrected_readings.json`): the two experiments behind the statements below, E63 (the three
  Moon Base phases, five rules) and E70 (the landings multiplied by 1 to 256), run again on both engines, with the
  outcome measures, the bootstrap and the reading rule of the original experiments, imported and not copied.
- **The control:** the published-engine arm of E73 gives the stored E70 differences at all nine loads to
  7e-16 h, the same loads read and the same crossover, and the stored E63 means to
  their rounding (0.048 h at most). So the two arms differ by the
  corrections and by nothing else.

## 3. What changes

### 3.1 The marketplace against random allocation, on NASA's numbers (delay of urgent cargo, marketplace minus random)

| | As published | Reading | Corrected | Reading | Corrected: marketplace minus in-house fleets |
|---|---|---|---|---|---|
| Phase 1 (MB-1) | +1.92 h (95 % interval +0.36 to +3.85 h) | random faster | +1.14 h (95 % interval +0.32 to +2.15 h) | random faster | -5.40 h (95 % interval -7.22 to -3.59 h) |
| Phase 2 (MB-2) | -0.38 h (95 % interval -1.77 to +1.17 h) | no difference shown | -1.21 h (95 % interval -2.42 to -0.24 h) | marketplace faster | -5.56 h (95 % interval -7.47 to -3.83 h) |
| Phase 3 (MB-3) | +1.53 h (95 % interval +0.24 to +3.66 h) | random faster | +0.12 h (95 % interval -2.41 to +2.32 h) | no difference shown | -25.66 h (95 % interval -58.00 to -4.65 h) |

**As published, P1:** "Over 30 seeds in each phase the marketplace kept urgent cargo waiting less than in-house fleets in every phase, and it was not faster than handing each item to a random vehicle that can carry it: the marketplace's urgent wait minus that of random allocation was +1.9 h (95 % interval +0.4 to +3.8 h) in the first phase, −0.4 h (95 % interval −1.8 to +1.2 h) in the second and +1.5 h (95 % interval +0.3 to +3.6 h) in the third."

**As published, P3:** "Random allocation, in which a free vehicle picks any waiting item that it can carry, kept urgent cargo waiting no longer than the marketplace: the marketplace's mean delay less that of random allocation was +1.9 h [0.4, 3.8] in the first phase, −0.4 h [−1.8, 1.2] in the second and +1.5 h [0.3, 3.6] in the third, so two of the three intervals lie above zero."

**Corrected.** Random allocation is still faster in the first phase. In the second phase the marketplace is faster,
where no difference was shown. In the third phase no difference is shown, where random allocation was faster. The
statement of both papers that random allocation was "as fast as the marketplace or faster" on NASA's numbers does not
hold for the second phase on the corrected engine; "the marketplace was no faster than random allocation" (P1) and
"two of the three intervals lie above zero" (P3) do not hold either: one interval lies above zero, one below, one
holds zero.

Sentences this reaches, as published:
- P1, conclusion: "On scenarios built from NASA's stated cargo, reported in the companion paper [22], pooling still beat in-house fleets, and the marketplace was no faster than random allocation."
- P3, abstract and conclusion: "On scenarios built from NASA's 2026 numbers, random allocation was as fast as the marketplace or faster."
- P3, claims table: "The first is not so: random allocation was level or faster (registered as reported, not tested)."

### 3.2 The load at which the rule starts to matter (E70)

| Landings | As published | Reading | Corrected | Reading |
|---|---|---|---|---|
| x 1 | +1.53 h (95 % interval +0.24 to +3.65 h) | random faster | +0.12 h (95 % interval -2.42 to +2.32 h) | no difference shown |
| x 2 | -0.08 h (95 % interval -1.16 to +0.93 h) | no difference shown | -0.27 h (95 % interval -1.16 to +0.37 h) | no difference shown |
| x 4 | -0.17 h (95 % interval -0.84 to +0.32 h) | no difference shown | +0.44 h (95 % interval +0.07 to +0.82 h) | random faster |
| x 8 | -0.11 h (95 % interval -0.66 to +0.36 h) | no difference shown | -0.11 h (95 % interval -0.51 to +0.27 h) | no difference shown |
| x 16 | +0.15 h (95 % interval -0.13 to +0.42 h) | no difference shown | +0.43 h (95 % interval +0.13 to +0.75 h) | random faster |
| x 32 | -0.01 h (95 % interval -0.31 to +0.31 h) | no difference shown | +0.59 h (95 % interval +0.28 to +0.91 h) | random faster |
| x 64 | -0.27 h (95 % interval -0.74 to +0.19 h) | no difference shown | +0.06 h (95 % interval -0.37 to +0.46 h) | no difference shown |
| x 128 | -1.68 h (95 % interval -2.34 to -1.00 h) | marketplace faster | -1.94 h (95 % interval -2.74 to -1.21 h) | marketplace faster |
| x 256 | -100.66 h (95 % interval -111.45 to -90.80 h) | not read: a rule cannot keep up | -144.46 h (95 % interval -160.47 to -128.96 h) | not read: a rule cannot keep up |

**As published, P1:** "At the cargo NASA states, pooling is what counts, and the bid rule that this paper uses as its yardstick earns nothing over a random choice; it first pays at 128 times that cargo, with the fleet busy 35 % of the year [22]."

**Corrected.** The reading changes at x 1, x 4, x 16, x 32. At NASA's own cadence no difference is shown, where random allocation was ahead by 1.53 h. Random allocation is ahead at x 4, x 16, x 32, by 0.43 to 0.59 h, where no difference was shown. The marketplace is ahead at x 128, by 1.94 h (1.68 h as published), with its vehicles busy 35.3 % of the year; at x 256 neither rule keeps up, as before.

## 4. What does not change

- **Pooling beats in-house fleets in every phase** (last column of the first table; the gaps are a little larger).
- **The crossover is at 128 times NASA's landings on both engines**, with the fleet busy about a third
  of the year. P1's sentence that the bid rule "first pays at 128 times that cargo, with the fleet busy 35 % of the
  year" stands.
- **The conclusion both papers draw** stands: at the cargo NASA states, what pays is pooling the vehicles; the rule
  that assigns them starts to matter only on a far busier base. It is no longer true that the marketplace never
  beats a random choice on NASA's numbers, and no longer shown that it loses to one at NASA's cadence in the third
  phase.
- **In the library scenarios** the corrected engine gives the marketplace a longer delay of urgent cargo than was
  published (+1.1 %, +9.3 % and +8.9 % in
  P1-default, P2-default and P3-default), from the delivery times of bundles; pooling still cuts the delay of urgent
  cargo against in-house fleets by more than two fifths in each (42 %, 59 % and 51 %).

## 5. What was not run again

The corrections touch accounting that many results use. Only the experiments named in section 2 were run again.
Readers should treat the following as results of the published engine, not checked on the corrected one:

- **Operator hours and cost figures in any experiment.** With every correction on, E71 found operator hours lower in
  33 of 39 cases, by 5 to 25 %, and no change shown in the others (the fix for dormant rovers
  alone lowers them in 39 of 39; staging drives now cost operator time, which works the other way). Fleet
  energy is higher in 9 cases, by up to 23 %, where vehicles are staged ahead of landings.
- P1's Earth-link, team-lift, learned-bid and protocol experiments; P2's traffic-rule and encounter experiments; P3's
  radio, position, market-design and fleet-sizing experiments (among them the number of haulers each phase needs);
  P4's pad-siting and road-closure runs in the engine. The ejecta maps of P4, the model checking of P2 and the
  protocol sizes of P3 do not use the engine's accounting and are not affected.
- The ablation of P3 that switched off one part of the marketplace at a time, and its sentence that the gap to
  random allocation in the third phase is unexplained. On the corrected engine that gap is no longer shown. E71 does
  not pin it on one correction: the marketplace's own delay there moves by -1.11 h (interval
  -3.27 to +0.24 h), most of it with the driving-table column alone (-1.13 h,
  interval -3.34 to +0.23 h; the default 5 s round trip had used the 4 s table), and both
  intervals hold zero. What changed is that the difference from random allocation is no longer shown, not that the
  marketplace is shown to be faster.

## 6. Files

`lunarsim/p8.py`; `tools/phase8/run_e71.py`, `run_e73.py`, `correction_notice.py`; `results/E71_bug_impact.json`,
`results/E73_corrected_readings.json`, `results/E73_runs.csv`; `docs/phase8/RESULTS.md`; the site's note on The Moon
Base page (`site/lib/correction.mjs`). This notice is written by `tools/phase8/correction_notice.py` from those
results files; no number in it is typed.
