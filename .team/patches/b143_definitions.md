# B-143 step 1: proposed definitions for E70 (the load at which dispatch starts to matter)

Written by BACKEND on 7 December 2026, before any run of E70. Nothing was simulated to write it and no file under
`lunarsim/` or `tools/` is changed. Part 1 is what the stored runs already say. Part 2 is the text proposed for PREREG7
(a new section 25). Part 3 lists ten choices that are LEAD's. Part 4 says what was looked at.

The short of it, before the detail:

- **The stored runs do not answer the question, so I propose to run.** Random allocation was only ever run on the
  three Moon Base packs, where the vehicles are busy 0.1 to 0.5 % of the year. No stored run has random allocation at
  a higher load, in either scenario.
- **The stored runs change what to expect.** In the earlier scenario the marketplace's lead over the simple rules it
  was compared with is already there at 0.6 % utilisation and does not grow with load up to 5.8 %. At about half a
  percent utilisation the sign against pooled greedy is opposite in the two scenarios (-1.1 h in the earlier one,
  +1.0 h in MB-1). So the stored rows do not show an advantage that sets in with load; the two findings may differ by
  scenario and not by how busy the vehicles are. E70 can still settle it for the Moon Base pack.
- **Against in-house fleets nothing is left to find.** The marketplace is ahead at NASA's cadence in all three packs
  (H20), and in MB-3 in-house fleets already fail the backlog rule at multiplier 1. I propose to show in-house in the
  table and read no crossover for it.
- **Part of the 1.5 h that random allocation wins in MB-3 is not dispatch.** On the 22 seeds where both rules had the
  same landing outcomes the difference is +0.56 h, not +1.53 h (computed today from stored rows). I propose a second
  arm in which no landing fails, because the pairing "seeds with the same landing outcomes" will have no seeds left
  from about multiplier 8.
- **I recommend a description with a written forecast, not a hypothesis.** The candidate bar of 10 % can be
  registered fairly (no stored run tells the answer), but my rough arithmetic says a crossover, if there is one, is
  more likely above 10 % than below. That is said in Part 2 item 8 so that it is on record before the run.

## Part 1. What is already known (read this before the definitions)

Utilisation everywhere below is the engine's: busy vehicle-hours over all vehicle-hours of the year
(`lunarsim/engine.py`, `veh_hours_busy / veh_hours_avail`), nights and other duties in the denominator. It is the
measure behind "7 %" and "idle more than 99 %". Intervals marked "today" are my percentile bootstrap over seeds from
the stored rows (10,000 resamples, seed 20261207); the others are stored values.

**E63, the three phases (results/E63_moon_base.json, results/E63_runs.csv; 30 seeds, mean delay of urgent cargo,
censored, paired by seed).**

| Pack | Busy (marketplace / random) | Marketplace minus random | Minus pooled greedy (today) | Minus in-house |
|---|---|---|---|---|
| MB-1 | 0.46 % / 0.49 % | +1.92 h (0.36 to 3.82) | +0.96 h (0.20 to 1.79) | -4.81 h (-7.10 to -2.36) |
| MB-2 | 0.11 % / 0.15 % | -0.38 h (-1.78 to 1.17) | +0.14 h (-1.64 to 2.19) | -4.96 h (-6.90 to -3.27) |
| MB-3 | 0.29 % / 0.35 % | +1.53 h (0.25 to 3.60) | +0.44 h (-0.10 to 0.99) | -22.19 h (-49.29 to -3.83) |

The three phases are not a load ladder. They differ in fleet (two LTVs driven from Earth at 6 km a day; six mixed
vehicles; four logistics rovers), in cargo (1.33, 15 and 37.5 t a year) and in sites, and utilisation does not rise
with the phase (0.46, 0.11, 0.29 %). All three sit below half a percent.

**The same pairs on seeds with the same landing outcomes (today, from stored rows; not in any stored table).** Whether
a landing fails is drawn from the operations stream, which the rules use in a different order, so the cargo that
reaches the surface differs between rules on some seeds (the E63 file's own note; PREREG7 section 22). Keeping only
the seeds where failed landings, off-pad landings and lost cargo are equal under both rules: MB-1 14 seeds, +0.63 h
(-0.18 to 1.64); MB-2 23 seeds, -0.81 h (-1.55 to -0.35), the marketplace ahead; MB-3 22 seeds, +0.56 h (0.09 to
1.13). The choice of seeds is made after the fact and is a description only, but it says that a good part of the
hours lost to random allocation at NASA's cadence comes from different cargo and not from the rule.

**E63b, the marketplace with one part off (results/E63b_runs.csv; the report of 5 December).** No single part explains
the hours lost to random allocation; it stays unexplained. The night check changes nothing in delay at this load:
without it, minus the full marketplace, -0.01 h (-0.02 to 0.00), +0.08 h (0.00 to 0.23), -0.04 h (-0.12 to 0.01)
for the three packs. That is known at 0.1 to 0.5 % utilisation only.

**E64, fleet size as the other axis of load (results/E64_runs.csv).** One rule only, the marketplace: it has no
comparison between rules, so it cannot answer E70. It shows how little the fleet works: the busiest MB-3 cell (one
hauler of 4,000 kg) is at 0.87 %. With 2,000 kg haulers the urgent delay falls from 19.1 h with two to 15.3 h with
four and 14.3 h with eight.

**The earlier scenario, plain rules (results/E1_phases.csv, results/E2_fleet_size.csv; 30 seeds; mean delay of
delivered urgent cargo; intervals today).** The rules there are in-house, pooled greedy, central assignment and the
marketplace. There is no random allocation: `random_allocation` exists only in `tools/moonbase/rules.py`.

| Phase of the earlier scenario | Busy (marketplace) | Minus pooled greedy | Minus central assignment | Minus in-house |
|---|---|---|---|---|
| P1 | 0.59 % | -1.08 h (-2.53 to -0.08) | -1.01 h (-1.80 to -0.53) | -8.39 h (-11.12 to -5.97) |
| P2 | 2.66 % | -1.66 h (-2.87 to -0.59) | -1.52 h (-2.60 to -0.54) | -10.23 h (-14.48 to -6.62) |
| P3 | 5.84 % | -0.82 h (-1.54 to -0.17) | -0.82 h (-1.43 to -0.30) | -5.24 h (-6.48 to -4.10) |

The lead of about one hour is there at 0.6 % and is not larger at 5.8 %. With the fleet of P2 changed from two to
eight vehicles (5.8 % down to 1.9 % busy) the difference to pooled greedy is -0.32, -0.01, -1.02, +0.45, -1.66 and
-0.42 h, four of the six intervals holding zero: no trend with utilisation. These phases also differ in more than
load.

**The earlier scenario, with the radio layer (results/E40_runs.csv, results/E40_fit.json; loads at which the two
cargo rovers are busy 10, 30 and 60 %, the whole fleet 2.5, 7.6 and 15.7 %).** The "7 %" of plan section 17 is the
whole fleet at the middle load. The robots' auction minus the central rule with perfect information: +0.06 h (-1.35
to 1.62), -0.84 h (-2.91 to 0.95; H3a's stored value) and +10.36 h (4.40 to 16.36): equal at the low and the middle
load, behind at the high one. The auction minus owners alone is -1,070 to -1,230 h at the three loads, because owners
alone deliver 65 % of the cargo and the censored mean counts the rest as waiting to the end of the year. By the stored
means, what the auction is ahead of at 7 % is owners alone (1,244 h) and the two rules decided on Earth without a relay
(22 h and 98 h against 14 h; I computed no interval for those two); it is not ahead of a central rule with full
knowledge there. The road-rule sweeps of Phase 6 (E50) change the fleet multiple and compare road rules, not dispatch
rules.

**What these answer.** (1) Against in-house fleets the marketplace is ahead at every load in both scenarios, at
multiplier 1 already. (2) Against random allocation: one sign at 0.3 to 0.5 % busy (random ahead by 1.5 to 1.9 h, of
which part is different cargo) and equality at 0.1 %. **What they cannot answer:** what random allocation does when
the vehicles are busier than half a percent. No stored run has it.

**What queueing theory says to expect (two papers; I read the abstract of the first and a citing paper's account of
the second, not the papers).** Random allocation ignores priority. In a single queue the mean wait is the same for
every order of service that does not look at service times, random order included (Kingman 1962, "The effect of queue
discipline on waiting time variance", Proc. Cambridge Philos. Soc. 58, 163 to 164, as a later paper describes it).
With priorities the wait of the first class depends on the load of that class and not on the whole load (Cobham 1954,
"Priority assignment in waiting line problems", J. Oper. Res. Soc. Am. 2, 70 to 76; one channel with any service
time, several channels with exponential service). So a rule that serves urgent cargo first should gain on random
allocation as the queue grows. The marketplace is not a plain priority queue (it bundles, stages vehicles ahead and
refuses jobs that would run into the night), and at multiplier 1 its priority weights are worth 0.16 h in MB-3 and
nothing in the other packs (E63b), so the size of the gain is not known.

**The size of the thing in MB-3 (stored rows).** Seven landings a year (two medium, two heavy, three with crew),
35.5 jobs (marketplace) to 36.6 (random), 2.9 to 3.4 vehicle-hours a job, 12.6 urgent items a seed (7 to 22). A run
takes 0.020 s (random, in-house) to 0.029 s (marketplace). In-house fleets in MB-3: 83 % delivered, backlog slope
16.8 kg a day (11.2 to 22.8, today) against 106 kg landed a day, because a module needs two rovers of one owner and
two of the three owners have one rover.

## Part 2. Proposed text for PREREG7

### 25. Definitions for E70 (the load at which dispatch starts to matter), fixed on 7 December 2026 before any run of E70

E70 is plan section 17. This section fixes what is run, what is reported and how it is read before any number of
E70 exists. The scenario change is the experiment: no number of E70 above multiplier 1 is NASA's plan.

**1. The scenario.** The third-phase pack, MB-3, as `tools/moonbase/build_pack.py build(3)` gives it and as E63 ran
it: four logistics rovers of 2,000 kg (owners A, A, B, C), three operators, the pack's sites and pads, the night as
15 % of each lunar cycle with no vehicle working in the dark, faults on, other duties 30 %, the landing model with
crew landers exempt from failure; no radio layer, no road rules, no closures for landings, no shadow by place.

**2. What the multiplier acts on.** The multiplier m multiplies the number of landings a year of every lander class
(2, 2 and 3 become 2m, 2m and 3m). The cargo of one landing, the cargo classes, their shares, masses, destinations
and priorities are unchanged. Cargo a year is 37.5 t times m in expectation, urgent items about 12.6 times m a seed.
Multipliers are whole numbers, so the counts are exact. Landing times are uniform over the year and drawn anew at
each multiplier: m = 2 is not the landings of m = 1 with seven more. The same seed gives the same landings and
manifests under every rule at one multiplier; nothing is paired across multipliers. Everything in item 1 stays
fixed. The pads take any number of landers, as in E63; at high multipliers that is not physical and is said so.

**3. The ladder and where it stops.** Rungs 1, 2, 4, 8, 16, 32, 64, 128, 256, run in rising order. No rung is run
above the first one at which both the marketplace's cell and random allocation's cell are marked "cannot keep up"
(item 6). 256 is the ceiling whatever happens: by the stored rows a job takes 2.9 to 3.4 vehicle-hours and the four
rovers have at most 4 x 8,760 x 0.85 x 0.70 = 20,800 workable hours, which is the jobs of m = 170 to 200; operators,
charging and team lifts bring it lower. A rung is run only if, by the timing probe of item 10 (rungs between the
probed ones by interpolation), its 30 seeds of the marketplace and of random allocation fit in six chunks of nine
minutes; the description rules are left out at a rung before those two are. If the ladder ends this way the report
says it ended on time and not on saturation.

**4. The rules.** As in E63 (section 14 items 1 and 2): the marketplace with its own night check on, random
allocation, in-house fleets. Beside them as descriptions: the marketplace with its night check off (E63b's rule),
and pooled greedy, the one simple rule that was run in both scenarios. Team lifts as in section 14 item 2.

**5. What is reported, per multiplier and rule, seeds 1 to 30.** Mean delay of urgent cargo, censored (section 14
item 3), the uncensored mean beside it; share within 24 h; utilisation; urgent items a seed and those not delivered;
delivered share; backlog in kilogram-days, its slope over the last nine months and the slope as a share of the mass
landed a day; set-aside share; night strandings; jobs; kilometres; failed landings and lost cargo. Pairs by seed:
the marketplace minus each other rule, mean and 95 % interval (90 % beside it), percentile bootstrap over seeds,
20,000 resamples, seed 20261207. No correction is made for the number of rungs; the second clause of item 7 is the
guard against one chance interval.

**6. "Cannot keep up".** A cell is marked when the 95 % interval of its mean backlog slope lies wholly above zero
(H21's rule) and the mean slope is at least 1 % of the mass landed a day. The second clause is there because with
eighteen cells in the reading alone one interval in twenty lies above zero by chance, and because at high multipliers a slope of a few
kilograms a day can be told from zero without meaning anything. A pair is read only at rungs where neither of its
two cells is marked. In-house fleets are marked at multiplier 1 by the stored rows of E63 (slope 16 % of the landing
rate, 83 % delivered): the in-house pair has no rung that is read, and that is known now.

**7. The reading.** The crossover multiplier is the smallest m at which the marketplace minus random allocation is
below zero with its 95 % interval excluding zero and stays so at every larger rung that is read. Then are reported:
that multiplier, the utilisation of both rules there with intervals, the difference at each rung above it, and
whether each of those is below the one before ("the advantage keeps growing", a description). If there is no such
multiplier among the rungs read: "the marketplace never beat random allocation on this base at any load it could
carry." If the ladder ended on time before saturation: "no crossover up to m = ..., the fleet not yet saturated; not
settled." If one of the two rules is marked at a lower rung than the other, that is reported as its own result (the
load each rule carries) and not as a difference in delay. The same is reported the other way round: the rungs at
which random allocation is ahead with an interval that excludes zero. With rungs a factor of two apart the
crossover is located to a factor of two. Every outcome named here is a result.

**8. No hypothesis; a forecast, written before any run.** E70 is a description. What BACKEND expects, so that it can
be held against the result: (a) at multipliers 2 to 8 random allocation stays ahead or equal; (b) a crossover exists
below saturation, because random allocation ignores priority (Kingman 1962; Cobham 1954); (c) it lies between
m = 16 and m = 128, and more likely at a utilisation above 10 % than below, from rough arithmetic on stored rows
(landings are 1,250/m hours apart, a heavy landing's cargo takes the four rovers some eight hours, so queues from
different landings meet only from m of about 64; the cargo that lands during a night queues earlier, from m of about
16); confidence is low because the cause of the hours lost at multiplier 1 is not known; (d) the marketplace
without its night check differs from the full marketplace by less than half an hour at every rung read, with more
strandings; (e) in-house fleets are marked at every rung.

**9. Limits known in advance.** One pack, one fleet, one year that starts empty. Urgent items a seed by rung: about
13, 25, 50, 100, 200, 400, 800, 1,600 and 3,200; at multiplier 1 the interval of the difference is 3.4 h wide, and it
narrows more slowly than one over the square root of m, because items arrive by the landing. The landing-outcome
stream differs between rules on a seed: at multiplier 1 the two rules share their landing outcomes on 22 of 30
seeds, and with 4m landings that can fail the number falls to about 16, 9 and 2 or 3 seeds at m = 2, 4 and 8. The pairing
on seeds with the same landing outcomes is therefore given only where at least ten seeds remain. At every rung a
second arm is run for the marketplace and random allocation in which no landing fails (every lander class exempt,
the switch of section 13 item 9 set in the scenario data): there the cargo on the surface is the same under both
rules on every seed (whether a landing comes down off its pad can still differ). Both are descriptions; the reading
of item 7 uses the pack as it is. Utilisation counts nights and other duties in its denominator, so a fleet is
saturated far below 100 %.

**10. Order of work.** First a timing probe that shows no result: seed 1 of the marketplace and of random allocation
at m = 16, 64 and 256, each stopped at 300 s, printing seconds, peak memory and the number of jobs only; its rows
are not kept. Then a pin: the E70 tool at multiplier 1 gives E63's stored rows for the marketplace, random
allocation and in-house fleets on all 30 seeds (delay, delivered mass, kilometres, utilisation equal); if not, the
work stops and is reported. Then the ladder.

## Part 3. Ten choices that are LEAD's

1. **Run or not.** Proposed: run. The stored runs do not hold random allocation above 0.5 % busy. If you would
   rather not: Part 1 can go into the papers as it is, with the sentence that the two findings are not shown to
   differ by load.
2. **Description or hypothesis.** Proposed: a description with the forecast of item 8. If you want the hypothesis,
   the fair wording is: "H24: a crossover (item 7) exists, and the marketplace's mean utilisation at it is below
   10 %. Supported if both hold; not supported if the crossover is at 10 % or above or does not exist." No stored
   run tells the answer, so it is fair. Two things against it: the bar has no source outside our own runs, and with
   rungs a factor of two apart it comes to "the crossover is at m = 32 or lower" if utilisation stays in proportion
   (0.29 % x 32 = 9.3 %, x 64 = 18.6 %). My forecast is that it would not be supported.
3. **The ladder.** Proposed: nine rungs, powers of two. Alternative: sixteen rungs with the half-steps 3, 6, 12, 24,
   48, 96 and 192, which locates the crossover to a factor of 1.4 and makes the 10 % bar sharper; about twice the
   compute. I would take it only if the probe says the whole ladder fits in two hours. The time cap of item 3
   (six chunks a rung for the two rules of the reading) is also yours.
4. **The saturation mark.** Proposed: H21's rule plus the 1 % clause. You wrote "H21's rule"; as written it marks
   about one cell in twenty by chance. Alternative: H21's rule alone, with the slope share printed beside it.
5. **In-house fleets.** Proposed: run, shown, marked, not read. Alternatives: drop it (saves a fifth of the
   compute), or add MB-2 for it, where in-house keeps up at multiplier 1 (slope 0.07 kg a day, -0.09 to 0.23, today), at
   the cost of a second ladder on another fleet.
6. **The marketplace without its night check.** Proposed: keep as a description. E63b says it changes nothing in
   delay, but only at 0.1 to 0.5 % busy; at m the jobs that meet nightfall are m times as many. Dropping it saves
   a fifth.
7. **Pooled greedy.** Proposed: add as a description. It is the only simple rule run in both scenarios, so it is the
   one bridge between E70's ladder and the earlier tables. Not in your list; say no and it is out.
8. **The second pairing.** You asked for seeds with the same landing outcomes. Proposed: that where ten seeds remain
   (m = 1, 2, perhaps 4) and the arm in which no landing fails at every rung. Alternative: make the no-failure arm
   the registered reading; I advise against it, because E63 and H20 were read with failures on.
9. **Which phase.** Proposed: the third alone, as section 17 says. MB-1 is limited by 6 km a day from Earth and MB-2
   has six vehicles of three kinds; each would be another experiment.
10. **The blind probe.** Proposed as item 10. If you prefer a probe that shows its delays, the disclosure of section
    14 would be repeated for it.

Compute and memory, for your decision. If time grew in proportion to m, the nine rungs sum to 511 times one run: the
marketplace 0.029 x 511 x 30 = 7 minutes, random allocation 5, and all five rules with the no-failure arm about 40
minutes. Stored runs of the earlier scenario say it grows faster near saturation: the central rule took 0.48 s for
766 jobs and 28.9 s for 4,780 jobs (E40, loads 10 and 60: 6 times the jobs, 60 times the seconds; another scenario,
with the radio layer). If MB-3 went as the square of m, one run would take 2 minutes at 64, 8 at 128 and 32 at 256,
and by the cap of item 3 (54 minutes for the two rules of the reading) the ladder would end at 32. So the honest
range is from under an hour for everything to "the ladder ends at 32 on time". The probe settles it. Memory: the largest Moon Base run reported so far peaked at 291 MB (E62's); at
m = 256 a seed holds 1,792 landings and some ten thousand cargo items, which is small. I expect under 400 MB and
will report the probe's figure; floor as before (peak plus 250 MB), watchdog at 0.2 GB, single process, foreground,
chunks under nine minutes.

Files, if you say go: a new `tools/moonbase/run_e70.py` (it imports `run_e63` for the outcomes and the bootstrap;
`run_e63.py`, `rules.py` and `build_pack.py` are not edited, so no stamp of E61 to E64 moves and nothing inside the
engine's stamps changes), `results/E70_runs.csv`, `results/E70_load_ladder.json`, `tests/test_e70_load.py`, and
verification rows in `lunarsim/vv7.py` after the table exists. The site data is regenerated with the table.

## Part 4. What was looked at to write this (no run of E70, no engine run)

- `.team/PLAN-phase7.md` section 17; `paper/atc/PREREG7.md` sections 4 (H20, H21), 9 (H21 restated), 13, 14 and 15;
  section 22 only as `run_e65.py` cites it.
- `tools/moonbase/build_pack.py` (`PHASES`, `build`), `tools/moonbase/run_e63.py` (the docstring, `scenario`,
  `cells`, `outcomes`, `backlog_series`, the bootstrap), `tools/moonbase/rules.py` (`random_allocation`),
  `tools/moonbase/run_e65.py` (the pairing on equal landing outcomes), `lunarsim/moonbase.py` (`landings`),
  `lunarsim/engine.py` (utilisation, the night), `lunarsim/dispatch.py` (`_night_ok`).
- Stored files, read only: `results/E63_moon_base.json`, `E63_runs.csv`, `E63b_marketplace_ablations.json`,
  `E63b_runs.csv`, `E64_fleet_sizing.json`, `E64_runs.csv`, `E65_safe_return.json`, `E1_phases.csv`,
  `E2_fleet_size.csv`, `E40_runs.csv`, `E40_fit.json`, `ATC_p5_load.json`; the reports of B-128 in
  `.team/reports.md`.
- The scenario object of MB-3 was built to read its horizon, night share, other duties and lander counts
  (`build_pack.build(3)`); nothing was simulated.
- Two web searches today for the two queueing papers (the publisher's and RePEc's pages for Cobham 1954; the
  Cambridge page for Kingman 1962 and a later paper's description of his note on queue discipline). Neither paper
  was read in full.
- Not known today and named for the run: seconds and memory of a run above multiplier 1; the multiplier at which the
  four rovers stop keeping up; how many seeds keep equal landing outcomes above multiplier 1; whether utilisation
  stays in proportion to m.
