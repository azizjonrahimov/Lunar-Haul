# B-131 step 1: proposed definitions for E65 (H22, the safe-return rule)

Written by BACKEND on 6 December 2026, before any run of E65. No file under `lunarsim/` is changed and none needs to be.
Part 1 is what was known when this was written. Part 2 is the text proposed for PREREG7 (a new section). Part 3 lists
three choices that are LEAD's, with what each alternative would change. Part 4 says what was looked at to write this.

## Part 1. What is already known (read this before the definitions)

**The stranding counter is already in the stored runs, and it is almost always zero.** The engine's counter
`night_strandings` is a column of `results/E63_runs.csv`, `E64_runs.csv`, `E63b_runs.csv` and `E62_runs.csv`.

| Stored runs | Runs | Runs with at least one stranding | Strandings | Most in one run |
|---|---|---|---|---|
| E63, marketplace, MB-1 / MB-2 / MB-3 (30 seeds each) | 90 | 1 / 1 / 1 (seeds 1, 1, 26) | 1 / 1 / 1 | 1 |
| E63, in-house fleets | 90 | 2 / 4 / 2 | 2 / 4 / 2 | 1 |
| E63, random allocation | 90 | 2 / 3 / 3 | 2 / 4 / 4 | 2 |
| E63, batched | 90 | 2 / 1 / 4 | 3 / 1 / 4 | 2 |
| E63, pooled greedy | 90 | 2 / 1 / 4 | 3 / 1 / 4 | 2 |
| E63, the bound (twelve haulers, no faults) | 90 | 0 / 0 / 0 | 0 | 0 |
| E64, all 120 cells | 3,600 | 84 | 86 | 2 |
| E63b | 540 | 24 | 25 | 2 |
| E62 | 1,440 | 39 | 39 | 1 |

So under the marketplace, the rule of the papers, the baseline strands a vehicle in **one seed of thirty in each pack**.
H22's first clause ("0 strandings in every seed where the baseline has at least one") would rest on one seed a pack.

**The same stored marketplace cells also give the size of everything else.** A year has about 21, 23 and 36 jobs
(MB-1, MB-2, MB-3), 0.2 faults per seed, 12.5 / 10.8 / 12.6 urgent items per seed, and a censored mean delay of urgent
cargo of 16.3 / 13.8 / 15.3 h with a standard deviation over seeds of 11.0 / 13.7 / 11.3 h. One run takes 0.02 to
0.03 s.

**Not known:** which job was stranded in any of those runs, and why (a slow leg, a repair, the daily driving limit).
No stored file holds it, and I did not rerun a baseline cell to find out.

**What can be foreseen without a run, and was, before the choices of Part 2 were written:**
- The rule below refuses jobs in the last hours before each night. An urgent item that becomes ready in that stretch
  then waits out the night (106.3 h). With a stretch of about 5 h in 602 h of daylight and a baseline mean of about
  15 h, the expected cost is of the order of +1 h, that is +5 to +10 %. With the repair allowance of choice C2 the
  stretch is about 29 h and the expected cost is of the order of +35 %.
- With a standard deviation over seeds near the mean itself, an upper bound below +5 % (about 0.75 h) is unlikely
  to be reached on 30 seeds even if the true cost is small.
- So the second clause of H22 (cost below 5 %, upper bound) is more likely than not to fail. I state it now so that
  nobody reads the definitions as chosen to pass.

## Part 2. Proposed text for PREREG7

### 21. Definitions for E65 (the safe-return rule, H22), fixed on 6 December 2026 before any run of E65

Disclosure. The stored runs of E63, E64, E63b and E62 already hold the engine's stranding counter per seed. Under the
marketplace the baseline has one seed of thirty with a stranding in each pack (MB-1 seed 1, MB-2 seed 1, MB-3 seed
26; one stranding each); under in-house fleets 2, 4 and 2 seeds. No E65 run, no run with the rule, and no record of
which job was stranded existed when this was written. The expected cost of the rule was estimated by arithmetic from
the stored baseline (of the order of +5 to +10 % in mean delay of urgent cargo) before the definitions were fixed.

1. **A stranding** is the engine's own event and counter, `night_strandings`. Every vehicle class of the packs is
   marked as unable to work in the dark (Assumed in the files: NASA states no night driving). The engine offers such
   a vehicle no job while it is dark. When a job that started in the light is still running at the moment the next
   night begins, after its charging, its daily driving limit, its leg times as drawn and its repairs, the engine
   holds the vehicle where it is for the whole night, adds the night's length to the job, and adds one to the
   counter (at most one per job). The vehicle is not lost and no cargo is lost: the cargo on board arrives one night
   later. Repositioning drives are not jobs and are outside the counter; the engine already declines a reposition
   planned to end after dark.
2. **What the packs switch on.** Night: on, as one night for the whole base, the last 15 % of every 708.72 h cycle,
   106.3 h long (the engine's default of the earlier phases, not a NASA figure). Shadow by place (the illumination
   layer): off; no place is darker than another. Energy: the battery is kept (set in the packs so that a full charge
   gives NASA's kilometres per charge), but it cannot strand a vehicle: when a trip needs more than the battery
   holds, the engine charges the vehicle where it stands before it leaves and adds the charging time, at any site
   and even beyond a full charge. Driving tables with random leg times, faults (mean 500 driving hours between, 24 h
   to repair, Assumed), the landing model and, in MB-1, the daily limit of 6 km: on. Road rules, radio and plume
   closures: off.
3. **NASA's limits and where they come from.** "Survives up to 150 hours in shadow": NASA, Ignition briefing
   "Building the Moon Base", slide 11 (Lunar Terrain Vehicle) and slide 22 (pressurized rover); no figure is printed
   for the logistics rover. "Travel up to six miles (10 kilometers) on a single battery charge": NASA, "NASA Provides
   Progress Update on Moon Base Rovers", October 2026 (web article, no page); 18 km for the pressurized rover (NTRS
   20260000972). Darkness "lasting 300+ hours or more": NextSTEP-3 Appendix B, Directed Call 1, Attachment 1.
   A consequence fixed here: the packs' night (106.3 h) is shorter than 150 h, so by NASA's figure every stranding
   the engine can produce in the packs as they are is survivable. A rule that refused a job only when the dark
   would outlast the vehicle's limit would refuse nothing. The rule below is therefore the stricter one, no time
   in the dark away from a site, and the 150 h is used to classify strandings, not to permit them.
4. **The rule.** It wraps the dispatch rule: each time the engine asks for jobs, the base rule proposes them, and
   each proposed job is checked before it is returned. A job is refused if, on the safe estimate, (a) some vehicle
   of it would not be at the job's last stop before the next night begins, or (b) some vehicle would need more
   energy than one full charge of its class. Charge points are the sites and pads, as in the engine (Assumed; NASA's
   charger layout is not in the packs). The safe estimate of a job that starts now is the engine's own plan with
   every random draw at its 99.9th percentile: each drive leg's time and energy at the 99.9th percentile of the
   lognormal the driving table gives for it, the number of operator interventions on the leg at the 99.9th
   percentile of its Poisson count; plus the charging time before leaving for that energy; plus the daily-limit
   delay as the engine's own routine gives it. The 99.9th percentile is chosen here; no source gives a margin. A
   refused job's items are taken out and the base rule is asked again in the same call, so that a shorter job can
   go; the vehicles stay free and the items stay waiting. The engine asks again at every event and at the end of
   every night. No repair time is allowed for (variant in item 8).
5. **Where it lives.** `tools/moonbase/safe_return.py`, as a rule with the signature every dispatch rule has, passed
   to the engine's `Simulation` as its mechanism, the way `tools/moonbase/rules.py` wraps rules for team lifts. It
   reads the engine's plan (`job_plan`), the next dark (`next_dark`), the driving table (`drive.entry`), the vehicle's
   battery and class, and calls the daily-limit routine with its state put back afterwards. A recording subclass of
   `Simulation` in the same file notes, for each started job, whether the stranding counter and the fault counter
   rose; it changes nothing. Nothing under `lunarsim/` changes. Two pins before any E65 number is read: the baseline
   arm run through E65's runner equals E63's stored marketplace rows value for value, and the wrapper with the check
   switched off returns the base rule's jobs unchanged.
6. **Runs and statistics.** Baseline: the marketplace of E63 on MB-1, MB-2 and MB-3 as they are. Rule: the same with
   the safe-return check. Seeds 1 to 30, paired by seed (same landings and cargo; the leg draws differ after the
   first refused job). Strandings: per pack, the seeds in which the baseline has at least one, and the rule's count
   in each of those seeds. Cost: the censored mean delay of urgent cargo of section 14 item 3; the relative
   difference is the mean of the paired differences (rule minus baseline) over the baseline's mean; percentile
   bootstrap over seeds, 20,000 resamples, generator seed 20261205, as in E63. "Upper CI bound" is read as the upper
   end of the two-sided 95 % interval; the 90 % interval is printed beside it.
7. **How H22 is read**, per pack and then overall.
   - *Not testable* in a pack: the baseline has no stranding in any of the 30 seeds, or the rule refused no job in
     any seed. The cost is still reported.
   - *Supported* in a pack: the rule has 0 strandings in every seed where the baseline has at least one, and the
     upper bound of the relative difference in mean delay of urgent cargo is below +5 %.
   - *Not supported* in a pack: either clause fails. The two clauses are reported separately.
   - Overall: supported if it is supported in every pack where it is testable and testable in at least one; not
     testable if it is testable in none; otherwise not supported.
   - Said with the result whatever it is: the first clause rests on as many seeds as the baseline strands in (one a
     pack in the stored runs), and the rule's strandings in the other seeds are printed beside it.
8. **Descriptions beside the test**, named now, none of them a test:
   - jobs refused, by reason (dark, charge); items refused at least once and their mass; how many were urgent;
   - cargo delivered by the end of the year, rule minus baseline, in kilograms and as a share (the kilograms not
     carried because jobs were refused), and urgent items not delivered;
   - each stranding in either arm: the pack, the seed, the vehicle class, whether the job had a repair, by how much
     the job overran its safe estimate, the hours in the dark, and whether that is above the class's printed limit
     (150 h; "no printed limit" for the logistics rover);
   - strandings under the rule in seeds where the baseline has none;
   - mean delay of all cargo, share of urgent cargo within 24 h, kilometres, and vehicle-hours idle in daylight;
   - the same pair with one repair time per vehicle of the job (24 h each) added to the safe estimate;
   - the same pair with in-house fleets as the base rule;
   - the same pair with the night set to NASA's printed darkness, 300 h in every 708.72 h, where a stranding is
     above the 150 h limit. This changes the scenario and its baseline; it is run to show the case in which
     NASA's limit binds, not to produce strandings, and its numbers are not compared with E63;
   - the baseline and the rule on seeds 31 to 1,030, counts and rates only, because thirty seeds hold about one
     stranding a pack.

## Part 3. Three choices that are LEAD's

**C1. Which scenario carries the test.** Proposed: the packs as they are, with the strict rule (Part 2). Reasons: no
scenario is changed, the baseline is E63's stored cell and can be checked value for value, and H22 as registered counts
the engine's strandings, which exist in the packs as they are. The alternative is to carry the test on the packs with
a night of 300 h (NASA's printed darkness), where the registered sentence "inside its shadow limit" binds literally.
That would be a scenario change made for E65 and must be registered as one; in Part 2 it would move from item 8 to
item 6, and the present item 6 would become a description. The rule is the same in both. What is not an option: the
literal rule on the packs as they are. It refuses nothing (106.3 h is below 150 h), so the arm would equal the
baseline and H22 would be not testable by construction.

**C2. Repair allowance in the registered rule, or beside it.** Proposed: beside it. The registered sentence is about
what the vehicle can reach, and a breakdown is not that. The price: the rule cannot promise zero. A repair of 24 h
that falls across the start of a night strands the vehicle whatever the rule did; from the stored baseline that is of
the order of 0.2 seeds in 30. If LEAD wants the rule that can promise zero up to a leg slower than its 99.9th
percentile, the allowance moves into item 4 and the expected cost rises from about +5 to +10 % to about +35 %.

**C3. The reading when the baseline strands in one seed.** Proposed: item 7 as written, with the weakness stated and
the 1,000-seed description beside it. The alternative is to register the first clause on more seeds now (for example
seeds 1 to 300). The registered text says "30 seeds" (PLAN, section E65), so I kept 30 for the test.

## Part 4. What was looked at to write this (no run of E65, no run of any cell)

- Read: `lunarsim/engine.py` (the night rule, `_start_job`, the dispatch step, the driving-table draw),
  `lunarsim/atc/p5.py` (the daily limit), `tools/moonbase/rules.py`, `closures.py`, `run_e63.py`, the three pack
  files, PREREG7 sections 4, 13 and 14, the plan's lines on E65.
- Read from stored results: the stranding counter and the baseline columns named in Part 1.
- Built, without running it, one `Simulation` per pack to print which layers are on and the class parameters, and
  asked the engine's planner for one single-item job per pad and destination for each class. The largest uses 83 %
  of one LTV charge (PAD_B to PSR, which no pack uses as a destination); to SCI_1 it is 64 %. So clause (b) of the
  rule can bind only on multi-stop jobs, if at all.
- One entry of the driving table (DEPOT to PAD_A): the lognormal's shape is 0.105 for time and 0.059 for energy, so
  the 99.9th percentile is about 1.38 times the mean time and 1.20 times the mean energy.
