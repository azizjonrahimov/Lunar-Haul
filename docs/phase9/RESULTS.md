# Phase 9 — results

14 December 2026. Everything here is simulation on stated inputs; nothing was measured on hardware. Each number is
read from the results file named beside it. Plans: `FRONTEND_PLAN.md`, `BACKEND_PLAN.md`. Reading:
`research_notes/phase9/`. Hypotheses, written before the evaluation: `PREREG9.md`.

## 1. In one paragraph

Rovers drove through the home base on Cargo Dispatch because the 3D scene stood each building, each place marker and
each waiting rover on the one point where the roads to that place end, and drew the habitat 26 times its size. That
is mended in the scene every page shares. Then we built **HaulNet-Edge**: the fleet model as 30,616 integers, a
quarter of HaulNet v1's size, with generated C that needs about 35 kB of flash, no floating point and no library,
and a link layer that turns status messages of three different message families into the same inputs. On 30
simulated years it had never seen it delivers urgent cargo sooner than the marketplace in all six cases, and keeps
76 % of v1's gain at the busiest load. One of four predictions written beforehand did not hold.

## 2. The scenes (`FRONTEND_PLAN.md`)

| Fault | Before | After |
|---|---|---|
| Habitat on the road point | the winner's route ran through it; the rover finished half inside | stands beside the point, airlock to the road, clear of every road by half a drawn rover |
| Habitat size | 26.3 times life (about 410 m long; the next place is 256 m away) | at most 14.5 times on Cargo Dispatch (half the way to the next place) |
| Waiting rovers | on the road point, driven through by the winner | beside the road, 1.3 rover lengths from every way driven |
| Place markers | a slab 11 m thick with the rover inside | a disc laid over the ground |
| Rovers on slopes | level: half under the ground | tilted to the slope |
| Two relays on Rover Communication | one inside the other | rover size held to the gap |

Checks: `site/tests/standing.test.mjs` (8 tests on the real roads); node tests 213 of 213; page budgets OK; film
strips of Cargo Dispatch (two loads), both Traffic Control scenes, Home, The Moon Base (phases 1 and 3), Rover
Communication, Fault Detection, Landing Safety, Network Intelligence and the Explorer, with no console error.

Left as it is, and why: rings of a parked and a passing rover can still cross where places are 256 m apart (the
bodies do not); the message on Rover Communication starts at the road point, 150 m from the drawn habitat.

## 3. HaulNet-Edge

### 3.1 Training (`results/haulnet/edge_training.json`)

Same data as v1: 130,365 labelled decisions and 134,190 jobs from training seeds, 44,001 and 89,549 from tuning
seeds. Four members, 7,654 numbers each. About 32 s a member on a laptop CPU (the run's wall clock also holds a stall
of 80 minutes before the first member that we did not diagnose).

On the tuning decisions (one step at a time, teacher's cost change of the offer taken; lower is better; the teacher
itself reaches -29.3):

| | Gated | Always followed | Choices changed (gated) |
|---|---|---|---|
| HaulNet v1 (123,864 floats) | -2.48 | -2.84 | 5.9 % |
| Edge, floats | -2.51 | -2.51 | |
| Edge, integers (30,616) | -2.59 | -2.42 | 5.4 % |

Gate margin chosen on these decisions: 0.15. Night risk: AUROC 0.999, calibration error 0.0000 to four places.
Fault risk: AUROC 0.63, Brier equal to the base rate's: no useful skill, as in v1 (faults in this engine strike at
random). The time band holds 96.8 % of jobs with no widening; as Phase 8 found, almost every job takes its planned
time, so a band cannot be asked to hold only 80 %.

### 3.2 What integers cost (`edge_training.json`, 44,001 tuning decisions)

- The gated pick differs from the float model's in 0.49 % of decisions; the ungated first choice in 5.0 %.
- A member's score moves by 0.006 on average and by 0.16 at most.
- At most: 0.33 in the log of the time ratio, 0.71 in a risk logit. These are single worst cases; we did not
  measure their means.
- The gate without a square root gives the float formula's answer in 99.995 % of decisions (2 of 44,001 differ).

### 3.3 The C (`results/haulnet/edge_c.json`, `firmware/haulnet_edge/`)

- 24 decisions and 7 damaged frames: the C gives the Python integer model's outputs **bit for bit** at `-O0` and
  `-O2`, and refuses each damaged frame with the right error.
- Flash, compiled with `-Os`, not linked:

| Processor | Code | Tables | Total |
|---|---|---|---|
| Cortex-M0+ (RP2040; no floating-point unit) | 1,896 B | 33,100 B | 34,996 B |
| Cortex-M4 (STM32F4, VORAGO VA41630) | 2,058 B | 33,100 B | 35,158 B |
| Cortex-M7 | 2,132 B | 33,100 B | 35,232 B |
| RISC-V 32 | 3,536 B | 33,100 B | 36,636 B |
| SPARC LEON3 | 3,312 B | 33,100 B | 36,412 B |

- No static RAM; 1,366 B of stack for the arrays of a decision (counted from the source).
- 11.6 microseconds a decision with six offers, on this laptop.

### 3.4 The fleet link (`lunarsim/haulnet/link.py`, `tests/test_edge.py`)

- Features built from neutral records equal the simulator's own features on the decisions of a simulated run (10 to
  40 of them): the context exactly, the offers to 1e-12.
- A fleet whose rovers speak three message families (VDA 5050, MassRobotics, ROS 2 style), with fields the adapters
  do not know, gets the decision the neutral records give, on up to 30 decisions of that run.
- Refused, each leaving the marketplace's choice: a status 61 s old, a message with no battery reading, a rover that
  sent nothing, an unknown message family, a percentage out of range, a frame with a flipped bit, a wrong version, a
  wrong schema, a wrong count, a cut-off frame.

### 3.5 The evaluation: E74 (`results/E74_edge.json`, `PREREG9.md`)

Seeds 3001-3030, engine revision 8, 900 simulated years, one pass, model frozen by hash. Delay of urgent cargo,
model minus marketplace:

| Base | Marketplace | v1 | Edge, floats | Edge, integers | Edge integers, no gate |
|---|---|---|---|---|---|
| MB-3 x 1 (NASA) | 12.64 h | -0.16 [-0.26, -0.08] | -0.15 [-0.25, -0.07] | **-0.15 [-0.25, -0.07]** | +0.07 [-0.32, +0.61] |
| MB-3 x 16 | 11.89 h | -0.15 [-0.35, +0.04] | -0.30 [-0.57, -0.05] | **-0.28 [-0.50, -0.08]** | -0.32 [-0.63, -0.04] |
| MB-3 x 64 | 15.00 h | -1.19 [-1.39, -0.99] | -1.17 [-1.43, -0.93] | **-1.13 [-1.42, -0.87]** | -1.30 [-1.54, -1.08] |
| MB-3 x 128 | 22.06 h | -2.53 [-2.95, -2.10] | -2.23 [-2.66, -1.81] | **-1.93 [-2.29, -1.55]** | -2.35 [-2.84, -1.86] |
| MB-2 x 64 | 11.14 h | -0.25 [-0.42, -0.08] | -0.17 [-0.32, -0.02] | **-0.30 [-0.45, -0.13]** | -0.40 [-0.56, -0.25] |
| P2 x 4 | 7.30 h | -0.69 [-0.95, -0.42] | -0.71 [-1.13, -0.32] | **-0.69 [-1.11, -0.30]** | -0.41 [-0.93, +0.16] |

| | Claim | Outcome |
|---|---|---|
| H31 | never shown slower than the marketplace | **supported** (sooner in all six) |
| H32 | sooner at x 64 and x 128 | **supported** |
| H33 | integers against floats: no difference shown and within 0.25 h in every cell | **not supported** |
| H34 | keeps at least half of v1's gain at x 128 | **supported** (76 %) |

**H33 in full.** Integer minus float: -0.002, +0.012, +0.047, **+0.296 [-0.06, +0.64]**, **-0.122 [-0.24, -0.01]**,
+0.021 h. At 128 times the mean is past the 0.25 h we allowed (its interval holds zero); at MB-2 x 64 the integer
model is shown *sooner* than its float parent. So rounding to integers does move a busy year by a few tenths of an
hour, in either direction: one changed choice changes every later one. It is reported as not supported and nothing
is re-fitted.

Other things the table shows:
- At NASA's own rate both gated models are sooner by 0.15 h. In E72, on other seeds, v1 showed no difference there
  (-0.12 h [-0.59, +0.51]). Two readings of a small effect; we do not claim it.
- The gate matters most where there is least to gain: without it the edge model shows no difference at NASA's rate
  and at P2 x 4, and uses more energy in every cell (up to 271 kWh a year more at P2 x 4).
- Energy, gated edge model minus marketplace: higher by 0.2 to 15 kWh a year in four cells, no difference shown in
  two. v1 uses 13 kWh less at 128 times; the edge model does not. Energy is not optimised by either.
- (In `E74_edge.json` the reading words "sooner" and "slower" are used for every measure; for energy read them as
  "lower" and "higher".)

## 4. Checks

| Suite | Result |
|---|---|
| `pytest tests` | 1,004 passed, 2 skipped (988 and 2 before the phase) |
| `pytest tests/test_edge.py` | 16 of 16 |
| `node --test site/tests/*.test.mjs` | 213 of 213 |
| `tools/ci/budgets.py pages` | OK |
| `tools/phase9/edge_c.py` | C equals Python at -O0 and -O2; five processors compile with warnings as errors |

## 5. Limits

- Simulation only. No board was flashed; flash sizes are of unlinked object files (a Cortex-M0+ build also links the
  compiler's 64-bit helper routines, which are not counted); the time of a decision is a laptop's.
- One C compiler was used.
- The adapters ran on messages written by hand to public schemas as read on one day, not on any maker's vehicle or
  message broker. The registry must be filled by a person.
- The model was trained and judged in the same simulator, by a teacher that scores waiting time only.
- The edge model was judged once on 30 seeds in six cells; v1 and the edge model share their training data.
- No radiation, memory-fault or timing analysis was done. This is not flight software.
- The site says nothing of the edge model yet.
