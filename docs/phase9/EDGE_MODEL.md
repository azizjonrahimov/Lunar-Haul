# HaulNet-Edge: putting the fleet model on a board

What it is, what a board needs, how a rover of any maker reaches it, and how to make it again. Numbers are from
`results/haulnet/edge_training.json`, `results/haulnet/edge_c.json` and `results/E74_edge.json`. Simulation only: no
board was flashed and no maker's vehicle was connected.

## 1. What it does

For one delivery job the marketplace collects offers from rovers. The model looks at up to six of them (lowest bid
first) and at the state of the base, and answers: take offer k, or "I am not sure", which means the marketplace's own
choice (offer 0) stands. It also gives, per offer, a band for how long the job will really take and two risks (caught
by the night, a fault on the job). It cannot pick an offer the marketplace's safety checks did not pass, because it
never sees one.

## 2. What a board needs

| | |
|---|---|
| Flash | about 35 kB: 33.1 kB of tables and 1.9 to 3.5 kB of code, by processor (compiled, not linked) |
| RAM | no static RAM; about 1.4 kB of stack for the arrays of one decision |
| Arithmetic | 32-bit integers, and a 64-bit multiply (every 32-bit C compiler provides one). No floating point |
| Libraries | none: only `stdint.h` and `stddef.h` |
| Time | 11.6 microseconds for a decision with six offers on this laptop. Not measured on a board |

Compiled with `-std=c99 -Wall -Wextra -Wpedantic -Wconversion -Werror` for Cortex-M0+ (RP2040), Cortex-M4,
Cortex-M7, 32-bit RISC-V and SPARC LEON3. One compiler was used (zig 0.17.1's clang).

## 3. The files

```
firmware/haulnet_edge/haulnet_edge.h      the interface
firmware/haulnet_edge/haulnet_edge.c      weights and code; add these two files to a firmware project
firmware/haulnet_edge/test_vectors.c      24 decisions and 7 damaged frames with the answers; build it to check a port
```

```c
#include "haulnet_edge.h"

int16_t ctx[HE_C], x[HE_K * HE_F];
int k;
he_out out;

if (he_decode(frame, frame_len, ctx, x, &k) == HE_OK && he_decide(ctx, x, k, 1, &out) == HE_OK) {
    take_offer(out.pick);          /* 0 = the marketplace's choice */
} else {
    take_offer(0);                 /* anything wrong: the marketplace's choice */
}
```

To check a new compiler or board, build `haulnet_edge.c` with `test_vectors.c` and run it. It prints
`OK 24 vectors, 7 bad frames, 0 mismatches` or the first numbers that differ.

## 4. How a rover of any maker reaches it

```
maker's status message ──adapter──► neutral record (SI units) ──┐
fleet registry (capacity, battery size, ...) ───────────────────┼─► 24 + 11 numbers ─► frame (≤ 320 bytes) ─► board
marketplace's offers (bid, plan, bundle) ───────────────────────┘
```

- **Adapters** (`lunarsim/haulnet/link.py`): VDA 5050 `state`, MassRobotics `statusReport`, a ROS 2 style record
  (`sensor_msgs/BatteryState` and a pose). A new maker means one new function of about twenty lines; the model, the
  frame and the board do not change.
- **Units are the adapter's job.** VDA 5050 and MassRobotics give the battery as a percentage, ROS 2 as a fraction
  from 0 to 1 or as ampere-hours and volts. All become watt-hours. A value outside its range is refused, not clipped.
- **The registry** holds what no status message carries: capacity, battery size, mean hours between faults, whether
  the rover works in the dark, how it is driven.
- **The frame:** `'H' 'E'`, version, number of offers, schema number, the numbers as int16, CRC-16. The schema number
  is a hash of the feature names, their order and the fixed-point scale; a sender and a board built from different
  feature lists cannot exchange frames.
- **Failing safe:** unknown fields are skipped and listed; a status older than 60 s, a missing battery reading, a
  vehicle not in the registry, a frame with the wrong version, schema or checksum: each gives offer 0.

## 5. How good it is (E74, seeds no model had read)

Delay of urgent cargo, model minus marketplace, 30 simulated years per cell, 95 % intervals:

| Base | Marketplace | Edge, integers (ships) | HaulNet v1 (floats, 4 times the size) |
|---|---|---|---|
| MB-3 x 1 (NASA's rate) | 12.64 h | -0.15 h [-0.25, -0.07] | -0.16 h [-0.26, -0.08] |
| MB-3 x 16 | 11.89 h | -0.28 h [-0.50, -0.08] | -0.15 h [-0.35, +0.04] |
| MB-3 x 64 | 15.00 h | -1.13 h [-1.42, -0.87] | -1.19 h [-1.39, -0.99] |
| MB-3 x 128 | 22.06 h | -1.93 h [-2.29, -1.55] | -2.53 h [-2.95, -2.10] |
| MB-2 x 64 | 11.14 h | -0.30 h [-0.45, -0.13] | -0.25 h [-0.42, -0.08] |
| P2 x 4 (never trained on) | 7.30 h | -0.69 h [-1.11, -0.30] | -0.69 h [-0.95, -0.42] |

It changes 1 to 17 % of the choices it is offered. On another 45 to 74 % it leaned to a different offer, was not
sure, and handed the choice back. Limits and the one prediction that failed are in `RESULTS.md`.

## 6. Making it again

```
python tools/phase8/haulnet_data.py --split train      # the teacher's labels (slow: hours); and --split tune
python tools/phase9/edge_train.py                      # train, turn into integers, calibrate, set the gate, export
python tools/phase9/edge_c.py                          # write the C, prove it equal, measure sizes (pip install ziglang)
python tools/phase9/run_e74.py run && python tools/phase9/run_e74.py table
python -m pytest tests/test_edge.py
```

A new model changes `firmware/haulnet_edge/*`; a test fails until `edge_c.py` has been run again.
