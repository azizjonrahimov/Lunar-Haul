# R1: Running the fleet model on a circuit board (integer-only inference)

Written 2026-12-14. Every source in the list at the end was read on 2026-12-14. A tag such as [S3] points to that list.
"Snippet only" means I saw the fact in a search result quoting the page but could not open the page itself.

## 0. Bottom line

- A 31k-parameter model is about 31 kB as int8 and about 124 kB as float32 (my arithmetic: 1 or 4 bytes per parameter). A
  4-member ensemble is 4 times that. Every board in section 4 can hold the int8 version of one member.
- The smallest boards (RP2040) have no floating-point unit, and floating point is not bit-reproducible across compilers.
  Integer-only inference solves both.
- The standard recipe is well documented: int8 weights, int8 activations, int32 bias and accumulator, one fixed-point
  multiplier and shift per layer, lookup tables for softmax, tanh and sigmoid.
- Published 8-bit accuracy loss is usually under 1 percentage point on classification benchmarks. Nobody has published this
  for a dispatch or assignment policy, so we must measure it ourselves.
- Attention and layer-norm are the weak spot. The newest MCU backend I found (ExecuTorch Cortex-M, October 2026) lists them
  as future work. A plain MLP student is the low-risk shape.
- For a model this small a runtime library is optional. A generated, self-contained C file with constant arrays is enough and
  is easier to hold to flight coding rules. This is my judgement, not a sourced claim.

## 0.1 What the earlier notes already cover

`research_notes/phase8/R3_network_intelligence.md` covers the model side: attention and graph networks for dispatch, the
recommended "FleetBrain-S" (about 42k parameters per member, 4-member ensemble about 170k), the uncertainty gate, training
data, evaluation and the browser runtime. It does not cover quantization, microcontrollers or flight coding rules.
`phase8/R5_comms_spec.md` is a reconstruction of the `lunarsim.comms` module and is not relevant here.
`Lunar Rover Interaction Protocol/03_comms_protocol_security.md` covers links and message formats, not on-board inference.

## 1. How integer-only inference works

**The mapping.** A real number r is stored as an integer q with a scale S and a zero-point Z: r = S(q - Z) [S1]. LiteRT
writes the same thing as real_value = (int8_value - zero_point) x scale [S2].

**What LiteRT's 8-bit specification fixes** [S2]:

| Item | Rule |
|---|---|
| Weights | int8 in [-127, 127], zero-point 0 (symmetric) |
| Activations | int8 in [-128, 127], zero-point anywhere in that range (asymmetric) |
| Bias | int32, scale = input scale x weight scale, zero-point 0 |
| Per-tensor | one scale and zero-point for the whole tensor |
| Per-axis (per-channel) | one scale per slice of the chosen dimension |

The page's prose says per-axis is supported for Conv2d and DepthwiseConv2d, while its FULLY_CONNECTED table lists weights as
per-axis (dim = 0). The page is inconsistent on this; test before relying on per-axis dense layers [S2].

**Accumulator and rescale.** Products of 8-bit operands are summed in a 32-bit accumulator. The result is rescaled by
M = S1 x S2 / S3 (input scale times weight scale over output scale). M is stored as M = 2^-n x M0 with M0 in [0.5, 1), and M0
is kept as the int32 nearest to 2^31 x M0. So one layer is: integer multiply-accumulate, one fixed-point multiply, one shift,
one saturating cast [S1].

**Q-format.** The older fixed-point style uses power-of-two scales only. CMSIS-NN's original types are q7 (int8), q15 (int16)
and q31 (int32), where the value is the integer times 2^n [S3]. Scale/zero-point is the more general form and is what current
tools emit.

**Post-training quantization (PTQ).** Train in float, then run a small calibration set through the model to pick ranges.
Nagel et al. recommend symmetric weights and asymmetric activations, per-channel weights when the target supports them, and
say 500 to 1,000 unlabeled images are usually enough for calibration. Their 8-bit results [S4]:

| Model | Float | PTQ 8-bit per-tensor | PTQ 8-bit per-channel |
|---|---|---|---|
| ResNet18 (ImageNet top-1, %) | 69.68 | 69.60 | 69.56 |
| MobileNetV2 (ImageNet top-1, %) | 71.72 | 70.99 | 71.16 |
| BERT-base (GLUE) | 83.06 | 82.43 | 82.77 |

**Quantization-aware training (QAT).** The forward pass simulates rounding; backpropagation stays in float; activation
ranges are tracked with moving averages; activation quantization is switched on after a delay [S1]. The original 2017 results
lost more than modern ones: ResNet-50 76.4% float against 74.9% 8-bit [S1]. I-BERT (all-integer RoBERTa) reports a GLUE
average of 86.3 against a float baseline of 86.0 [S5].

**What this means for us.** Expect PTQ to be enough at 8 bits; keep QAT as the fallback. The figures above are for image
and language classification. A ranking policy cares about the order of 6 scores, so near-ties can flip under rounding.
The right test is the share of decisions that change, not top-1 accuracy. I found no published number for this.

## 2. What the runtimes do, and how big they are

| Runtime | What it is | Stated footprint | Notes |
|---|---|---|---|
| LiteRT for Microcontrollers (was TensorFlow Lite Micro) | C++17 interpreter for 32-bit MCUs; needs no OS, no C library, no dynamic allocation | "core runtime just fits in 16 KB on an Arm Cortex M3" [S6] | The paper says the interpreter alone is under 2 kB and all memory comes from one fixed arena, allocated at start-up only [S7] |
| CMSIS-NN | Arm's kernel library (not a runtime). int8 and int16 kernels following the TFLM spec; three builds: plain, DSP extension (Cortex-M4 class), Helium (Cortex-M55 class) [S8] | No single figure; you link only the kernels you call | Its softmax functions are documented as bit-accurate with TensorFlow Lite Micro [S9] |
| ExecuTorch | PyTorch's on-device runtime, with a Cortex-M backend that calls CMSIS-NN | Docs: core under 50 kB without kernels [S10]. October 2026 blog: core under 20 KiB of flash [S11] | No malloc in the core; tensor memory planned ahead of time [S10][S11] |
| microTVM | Ahead-of-time compiler to C | Not verified | Appears to have been removed from TVM's main branch; see below |

Measured examples for ExecuTorch on a Cortex-M55 at 400 MHz, all int8: keyword spotting 5.8 ms, 26.0 KiB peak RAM, 73.7 KiB
total flash; the anomaly-detection autoencoder 1.2 ms, 5.2 KiB RAM, 287 KiB flash [S11]. A conference deck gives a "tiny MLP"
digit classifier on a Raspberry Pi Pico 2 (Cortex-M33, 150 MHz): 29.1 KiB model, 58 KiB code, 11 KiB RAM, 3.5 ms [S12]. That
last row is the closest public match to our size. I could not identify the deck's authors.

TFLM's own table for a Cortex-M4 board: a small convolutional model used 9.04 kB of arena in total, a hotword model 12.80 kB,
and visual wake words 81.79 kB [S7].

**microTVM.** The design page in the current TVM docs returned 404. A December 2024 forum thread has a maintainer giving two
reasons for the phase-out (little maintenance; it was tied to the legacy Relay flow) and saying the community is open to
bringing it back. A user in the same thread says the last version supporting it was 0.18 [S13]. I did not find a release note
that confirms the version. Treat microTVM as not available.

## 3. Attention, softmax, layer-norm, tanh and sigmoid in integers

- **Fixed output scales.** LiteRT pins the output of softmax and logistic to scale 1/256 with zero-point -128, and tanh to
  scale 1/128 with zero-point 0 [S2]. This makes the lookup tables independent of the model.
- **Tanh and sigmoid.** CMSIS-NN uses table lookup over the input range [-8, 8], with the high bits choosing the entry and
  the low bits used for linear interpolation [S3]. With an int8 input a full table is at most 256 entries (my arithmetic).
- **Softmax.** CMSIS-NN's int16 softmax uses two 513-entry tables, one for exp(x) on [-10, 0] and one for 1/(1+x) on [0, 1],
  indexed by the top 9 bits and interpolated with the remaining 7 [S9]. I-BERT instead subtracts the row maximum, splits each
  exponent into a multiple of ln 2 (done as a bit shift) plus a remainder handled by a second-order polynomial; maximum error
  1.9e-3 [S5]. IntAttention uses a 32-entry table after clipping and reports that, once the matrix products are int8, the
  float softmax path takes 57% to 65% of attention time; this was measured on phone-class Arm chips, not MCUs [S14].
- **Layer-norm.** Needs a square root. I-BERT uses an integer Newton iteration that converges within 4 steps for int32
  inputs, at one integer division per step [S5].
- **Are small MLPs preferred?** In practice yes. The MLPerf Tiny models that ExecuTorch reports are three CNNs and one
  fully-connected autoencoder, and the same post lists "attention operators, layer normalization" under what is still to be
  added to the Cortex-M backend [S11]. I found no published integer-attention benchmark on a Cortex-M class chip.

For HaulNet the attention is over at most 6 offers, so one softmax row has 6 entries and the cost is trivial. The risk is not
speed; it is that no mainstream MCU tool will generate and test that layer for us. Options: (a) distil to a pure MLP student,
or (b) hand-write the 6-way attention with a small exp table and test it bit-for-bit against a Python integer reference.

## 4. Boards

| Board / chip | Core | Clock | Flash | RAM | FPU | Source |
|---|---|---|---|---|---|---|
| STM32F405/407 | Cortex-M4 | 168 MHz | up to 1 MB | 192 + 4 KB | yes | [S15] |
| STM32F745/746 | Cortex-M7 | 216 MHz | up to 1 MB | 320 + 16 + 4 KB | yes | [S16] |
| STM32H743/753 | Cortex-M7 | 480 MHz | up to 2 MB | 1 MB | not checked | [S17] |
| ESP32 | Xtensa LX6 | 240 MHz | not checked | 520 KB SRAM, 448 KB ROM | not verified | [S18] snippet only |
| RP2040 | 2 x Cortex-M0+ | 133 MHz | none on chip; up to 16 MB external | 264 kB | none listed | [S19] |
| RP2350 | 2 x Cortex-M33 (or 2 x RISC-V) | 150 MHz | external, up to 32 MB (RP2354: 2 MB stacked) | 520 kB | yes in Arm mode | [S19] |
| VORAGO VA41630 (rad-hard) | Cortex-M4 | 100 MHz | 256 KB non-volatile (snippet only) | 256 KB program + 64 KB data SRAM | yes | [S20] |
| GR712RC (rad-hard) | 2 x LEON3FT (SPARC V8) | 100 MHz | external | 192 kB on chip, with error correction | double precision | [S21] |
| GR740 (rad-hard) | 4 x LEON4FT (SPARC V8) | 250 MHz | external | external SDRAM; 2 MiB L2 cache | double precision, one per core | [S22] |
| RAD750 (rad-hard version) | PowerPC 750 | 200 MHz | board-level | board-level | not checked | [S23] |
| Snapdragon 801 (Ingenuity) | quad-core | 2.26 GHz | 32 GB | 2 GB | not checked | [S24] |
| NASA HPSC (Microchip PIC64-HPSC) | RISC-V with vector extension | not verified | not verified | not verified | not verified | [S25] |

Notes. The RAD750 datasheet gives over 400 Dhrystone MIPS at 200 MHz and 1 Mrad total dose for the rad-hard part, and
110 to 132 MHz, over 260 MIPS and 200 krad for the rad-tolerant part [S23]. Radiation figures: GR712RC and GR740 300 krad
[S21][S22]; VA41630 over 200 krad [S20]. Ingenuity ran Linux on the Snapdragon with guidance loops at 500 Hz [S24][S26]. HPSC
is not yet flight-qualified: tape-out was mid-2025, first processors late 2025, testing under way as of March 2026, with a
stated goal of over 100 times current space processors [S25]. Search snippets of Microchip's datasheet say eight SiFive X280
cores; Microchip's page refused my request (HTTP 403), so I could not confirm.

The binding constraint is RAM on the small rad-hard parts (64 KB data on the VA41630). An int8 model of 31 kB plus a few
hundred bytes of activations fits. The RP2040 has no FPU in its listing, which alone justifies integer-only code.

## 5. Coding rules for a generated inference file

**NASA/JPL "Power of Ten"** (Holzmann, IEEE Computer, 2006) [S27]. The rules that shape a generated file:

1. Simple control flow only: no goto, no recursion.
2. Every loop has a fixed upper bound that a tool can prove.
3. No dynamic memory allocation after initialization.
4. Functions fit on one page (about 60 lines).
5. About two assertions per function on average.
7. Check every return value; validate every parameter.
8. Preprocessor limited to includes and simple macros.
9. At most one level of pointer dereference; no function pointers.
10. Compile with all warnings on, zero warnings, plus daily static analysis.

**MISRA C:2025** has matching guidelines: Dir 4.12 (no dynamic memory allocation), Rule 21.3 (no stdlib allocation
functions), Rule 17.2 (no recursion), Rule 14.2 (well-formed for loops), Rule 12.2 (shift amount within the type's width),
Rules 10.1 to 10.8 (no implicit narrowing or mixed-type arithmetic), Rule 1.3 (no undefined behaviour), Dir 1.1
(implementation-defined behaviour documented) [S28]. I read a checker vendor's list, not the MISRA document, which is paid.
Secondary sources disagree on the total (223 or 225 guidelines); I did not resolve it.

A neural network forward pass fits these rules naturally: layer sizes are compile-time constants, so every loop bound is
fixed, all buffers are static, and there is no recursion. Points to watch in generated code: do the int8 x int8 products in
int32 with explicit casts (Rule 10.x), keep every shift count in range (Rule 12.2), and avoid right-shifting negative numbers
without a defined rounding helper, because C leaves that implementation-defined (from the C standard; not re-read today).

**Bit-exact results.** Compilers may fuse a multiply and an add into one FMA instruction, which skips a rounding step and
changes the result; GCC does this by default on some targets, and inlining changes can alter results too [S29]. Integer
addition, multiplication and shifts have one defined answer when no overflow occurs, so a Python integer reference, the
browser and the board can be required to agree exactly. That is how CMSIS-NN can be "bit-accurate" with TFLM [S9].

## 6. Distilling the ensemble into one small student

- **Ensemble to single model.** Hinton et al. train the student on the averaged output distribution of the ensemble,
  softened by a temperature. In their speech test a 10-model ensemble scored 61.1% frame accuracy, the baseline 58.9% and
  the single distilled model 60.8%, recovering most of the gain [S30].
- **Policies.** Rusu et al. distil DQN agents: KL divergence on a sharpened softmax of the teacher's action values beat
  mean-squared error and hard labels. Students with 25%, 7% and 4% of the teacher's parameters reached 108.3%, 101.7% and
  83.9% of the teacher's score [S31].
- **Rankers.** Tang and Wang train the student on the teacher's top-K items as extra positives, weighted by rank position
  and by how far the student's rank is from the teacher's. Students with roughly 40% to 54% of the parameters matched the
  teacher and about halved inference time [S32].
- **Not found.** I found no paper that distils an assignment policy (scores fed to a Hungarian solver) into an integer
  student, and none that reports decision-flip rates for it. Also, a single student loses the ensemble's disagreement
  signal, which R3 uses as the fallback gate. "Ensemble Distribution Distillation" (Malinin et al., arXiv 1905.00076) is
  aimed at that problem; I did not open it, so I make no claim about its results.

## 7. What this suggests for Phase 9

1. Distil to one student, MLP-first; keep a 6-way attention variant only if it measurably beats the MLP.
2. Distil on soft scores (KL with temperature), and report top-1 agreement and regret against the ensemble.
3. Quantize with PTQ first: int8 weights, int8 activations, int32 bias; QAT only if decision flips are too frequent.
4. Emit one C file: constant arrays, fixed loops, static buffers, no heap, no float; check it against Power of Ten and MISRA.
5. Keep one integer reference implementation in Python and require the C build and the browser to match it bit for bit.
6. Have the student output a second head for uncertainty, or keep the float ensemble on the ground as the monitor.

## Sources (all read 2026-12-14)

- [S1] Jacob et al., "Quantization and Training of Neural Networks for Efficient Integer-Arithmetic-Only Inference". https://ar5iv.labs.arxiv.org/html/1712.05877
- [S2] LiteRT 8-bit quantization specification. https://developers.google.com/edge/litert/conversion/tensorflow/quantization/quantization_spec
- [S3] Lai et al., "CMSIS-NN: Efficient Neural Network Kernels for Arm Cortex-M CPUs". https://ar5iv.labs.arxiv.org/html/1801.06601
- [S4] Nagel et al., "A White Paper on Neural Network Quantization" (first 100,000 characters read). https://ar5iv.labs.arxiv.org/html/2106.08295
- [S5] Kim et al., "I-BERT: Integer-only BERT Quantization". https://ar5iv.labs.arxiv.org/html/2101.01321
- [S6] LiteRT for Microcontrollers overview. https://developers.google.com/edge/litert/microcontrollers/overview
- [S7] David et al., "TensorFlow Lite Micro: Embedded Machine Learning on TinyML Systems". https://ar5iv.labs.arxiv.org/html/2010.08678
- [S8] CMSIS-NN documentation, main page. https://arm-software.github.io/CMSIS-NN/latest/index.html
- [S9] CMSIS-NN documentation, Softmax group. https://arm-software.github.io/CMSIS-NN/latest/group__Softmax.html
- [S10] ExecuTorch runtime overview. https://docs.pytorch.org/executorch/stable/runtime-overview.html
- [S11] "Bringing ExecuTorch to Arm Cortex-M CPUs", PyTorch blog, last updated 2026-10-15. https://pytorch.org/blog/bringing-executorch-to-arm-cortex-m-cpus/
- [S12] "ExecuTorch on Microcontrollers", slide deck, PyTorch Conference EU 2026. https://hosted-files.sched.co/pytorchconferenceeu2026/7b/ExecuTorch%20on%20Microcontrollers.pdf
- [S13] TVM forum, "Questions regarding the future development of MicroTVM", December 2024. https://discuss.tvm.apache.org/t/questions-regarding-the-future-development-of-microtvm/17926 (the page https://tvm.apache.org/docs/arch/microtvm_design.html returned 404)
- [S14] Zhong et al., "IntAttention: A Fully Integer Attention Pipeline for Efficient Edge Inference". https://arxiv.org/html/2511.21513v1
- [S15] STM32F405xx/407xx datasheet DS8626 Rev 12, March 2026. https://www.st.com/resource/en/datasheet/stm32f407vg.pdf
- [S16] STM32F745xx/746xx datasheet DS10916 Rev 5, July 2025. https://www.st.com/resource/en/datasheet/stm32f746zg.pdf
- [S17] ST, STM32H7 series product overview, August 2024. https://www.st.com/resource/en/product_presentation/microcontrollers_stm32h7_series_product_overview.pdf
- [S18] Espressif ESP32 datasheet (snippet only; the PDF redirected and was not opened). https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf
- [S19] Raspberry Pi microcontroller silicon documentation. https://www.raspberrypi.com/documentation/microcontrollers/silicon.html
- [S20] VORAGO VA41630 product page. http://www.voragotech.com/products/microcontrollers/arm-cortex-m4-family/va41630
- [S21] Gaisler GR712RC. https://gaisler.com/gr712rc
- [S22] Gaisler GR740. https://gaisler.com/GR740
- [S23] BAE Systems RAD750 component datasheet CS-16-F78 (2025). https://www.baesystems.com/en-us/dam/jcr:c297f318-c618-4015-9399-adf76ac5cf55/16-f78-RAD750-Component-datasheet-2025-web.2025-06-25-21-57-42.pdf
- [S24] Balaram et al., "Mars Helicopter Technology Demonstrator", AIAA 2018-0023, page 10. https://rotorcraft.arc.nasa.gov/Publications/files/Balaram_AIAA2018_0023.pdf
- [S25] NASA, High Performance Spaceflight Computing. https://www.nasa.gov/high-performance-spaceflight-computing-hpsc/ ; Microchip PIC64-HPSC (HTTP 403, snippet only). https://www.microchip.com/en-us/products/microprocessors/64-bit-mpus/pic64-hpsc
- [S26] IEEE Spectrum interview with Tim Canham on Ingenuity. https://spectrum.ieee.org/automaton/aerospace/robotic-exploration/nasa-designed-perseverance-helicopter-rover-fly-autonomously-mars
- [S27] "The Power of 10: Rules for Developing Safety-Critical Code" (summary of Holzmann, IEEE Computer 39(6), 2006, doi 10.1109/MC.2006.212). https://en.wikipedia.org/wiki/The_Power_of_10:_Rules_for_Developing_Safety-Critical_Code
- [S28] MathWorks Polyspace, MISRA C:2025 directives and rules. https://www.mathworks.com/help/bugfinder/misra-c-2025-reference.html
- [S29] K. Walfridsson, "-ffp-contract=fast" (snippet only). https://kristerw.github.io/2021/11/09/fp-contract
- [S30] Hinton, Vinyals, Dean, "Distilling the Knowledge in a Neural Network". https://ar5iv.labs.arxiv.org/html/1503.02531
- [S31] Rusu et al., "Policy Distillation". https://ar5iv.labs.arxiv.org/html/1511.06295
- [S32] Tang and Wang, "Ranking Distillation", KDD 2018. https://ar5iv.labs.arxiv.org/html/1809.07428

## Could not verify

- ESP32 FPU and flash size; STM32H743 FPU precision; RAD750 FPU and typical board memory.
- HPSC core count, clock and memory (Microchip page blocked).
- The exact TVM release that dropped microTVM.
- Any published accuracy or decision-flip figure for an int8 dispatch or assignment policy.
- The total guideline count of MISRA C:2025, and the MISRA text itself.
- Typical flash footprint of CMSIS-NN alone (no single figure published on the pages read).
