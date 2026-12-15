# Phase 9: backend plan — a fleet model a circuit board can run, for rovers of different makers

14 December 2026. Written the same day as the work; it records what was decided and why. Reading behind it:
`research_notes/phase9/R1_edge_inference.md` and `R2_fleet_interoperability.md` (sources read that day). The
evaluation's hypotheses were written before its runs: `PREREG9.md`. Results: `RESULTS.md`.

## 1. The requirement

"Train and test our own fleet intelligence model that can later be installed on a circuit board and used to connect
robots or rovers that run different software."

Read as three requirements:

1. **It runs on a board.** No floating point, no heap, no operating system, tens of kilobytes. The tightest board in
   R1 is the radiation-hardened VORAGO VA41630 (256 KB program memory, 64 KB data); the RP2040 has no floating-point
   unit; the LEON3 flight computers are 32-bit SPARC.
2. **It is our own.** Trained here, from our simulator's teacher, with weights and code in the repository.
3. **It does not care who made the rover.** The model must never read a maker's message.

## 2. What HaulNet v1 is, and why it is not that model

v1 (`lunarsim/haulnet/infer.py`): 123,864 float64 numbers, attention with a softmax, layer norm, a square root in the
gate. R1: integer attention on microcontrollers is future work in the runtimes we read (ExecuTorch's Cortex-M
backend lists it so), and Phase 8's own ablation found that attention was not what made v1 work. So we do not shrink
v1; we train a model built for the board.

## 3. HaulNet-Edge

- **Same place in the system.** Inside the marketplace's auction: it sees only offers that passed every hard check,
  at most the six lowest bids, and offer 0 is the marketplace's pick. Same 24 + 11 inputs as v1 (`features.py`).
- **Shape** (`lunarsim/haulnet/edge.py`): each offer through one layer; the mean and the largest over the offers on
  the table, so the order of the offers does not matter and no softmax is needed; a two-layer scorer; a separate
  three-layer tower for the time band and the two risks. Four members, 7,654 numbers each: 30,616 in all, a quarter
  of v1.
- **Teacher and data: v1's** (`.cache/haulnet/`, training seeds 1000-1999, tuning 2000-2999). Nothing is distilled
  from v1: R1 found no work on distilling an assignment policy, and learning from the teacher keeps the edge model's
  errors its own.
- **Integers** (R1 section 2): int16 inputs with 11 fractional bits; int8 weights, one scale per layer; int32 biases;
  sums proved to fit an int32 at export; int16 activations with power-of-two scales; one int64 multiply and one
  rounding shift per neuron. The gate "mean + z x spread < -margin" is compared as squares, so there is no square
  root. The only division is by the number of members.
- **Calibration and the gate are fitted on the integer model's outputs**, because that is the model that ships.
- **The four members stay.** R1: one distilled student would lose the disagreement the gate needs.

## 4. C for the board

`lunarsim/haulnet/edge_c.py` writes `firmware/haulnet_edge/haulnet_edge.{h,c}` from the model file: C99, weights as
const tables, no floating point, heap, recursion or C library, fixed loop bounds (R1 section 6: the Power of Ten and
MISRA rules a generated forward pass can meet). `tools/phase9/edge_c.py` builds it with a test program for this
computer and requires every check vector to come out as the Python integer model gave it, bit for bit; then compiles
it for five kinds of board and reads the sizes from the object files.

## 5. The fleet link (`lunarsim/haulnet/link.py`)

R2: VDA 5050, MassRobotics and Open-RMF each solve "many makers, one fleet manager" with a per-maker adapter and a
small neutral message; no standard does it for rovers on the Moon (LunaNet's interoperability specification, version
5, leaves surface-to-surface links open). So:

- **adapters** turn a maker's status message into one neutral record in SI units. Three: VDA 5050 state, MassRobotics
  statusReport, a ROS 2 style record. What no status message carries comes from a registry, one entry per vehicle.
- **features from neutral records**, held equal to the simulator's own features by a test.
- **a frame** of at most 320 bytes: version, a schema number (a hash of the feature list and scale), int16 values, a
  CRC-16. The board refuses any frame whose version, schema or checksum is not its own.
- **Every failure hands back.** Unknown fields are skipped and named; a stale status, a missing battery reading, an
  unknown vehicle or a bad frame gives the marketplace's choice (R2's closing section: reject on commands, skip on
  telemetry).

## 6. Evaluation (E74, `PREREG9.md`)

Seeds 3001-3030, read by nothing before. Six cells (those of E72). Arms: marketplace, v1, edge float, edge integer,
edge integer without the gate. Four hypotheses, written before the runs.

## 7. Not in this phase

- No board was flashed: there is none here. Sizes are of compiled object files; the time of a decision is measured
  on this laptop only.
- The adapters were run on messages written by hand to the public schemas, not on a maker's vehicle.
- The site is not changed for the edge model: Network Intelligence is within a few words of its limits.
- The published engine stays the default (Phase 8's decision, unchanged).
