# R3 — What must be rerun on the corrected engine before it becomes the default (15 December 2026)

Read-only inventory (commit `9c72c1c`). The correction notice (`paper/CORRECTION_2026-12-13.md` section 5) lists what was
not rerun on engine revision 8; here each item is an experiment, its runner, its cost and its readers. "Engine" = it
builds `lunarsim.Simulation`. Seeds 1-30 unless stated. Compute = summed single-core run seconds as stored.

| Experiment | What | Paper | Engine | Runner | Runs | Compute |
|---|---|---|---|---|---|---|
| E40 | Earth-link regimes x load (H1, H2, H4) | P1, P2 | yes | `experiments/phase5/run_phase5.py --exp E40 --fixpoint` | 2,750 | 38,074 s |
| E41 | radio and messages (H3) | P1 | yes | same, E41 | 1,560 | 9,035 s |
| E42 | team lifts (H6) | P1 | yes | same, E42 | 1,170 | 6,643 s |
| B117a, B117b | oracle rally; depth at loss 0 | P1 | yes | `tools/atc/b117a_*.py`, `b117b_*.py` | ~120 each | ~0.7 h |
| learned bid, B117c | C_LEARNED evaluation, ablation | P1 | yes | `train_bid.py evaluate|ood`, `b117c_*.py` | ~240 + OOD | ~1-2 h |
| E54 (+ b117de, b123) | store-and-forward, lost link | P1-P3 | yes | `run_e54.py`, `b117de_retry.py`, `b123_ll_engine.py` | 30 | 1,795 s |
| E66 | custody receipts | P1, P3 | yes | `run_e66.py` | 30 | 5,012 s |
| E43 | road coordination (H8) | P2 | yes | `run_phase5.py --exp E43` | 650 | 5,560 s |
| E47 (roads) | Mars roads | P2 | road part | `run_phase5.py --exp E47` | 210 | 759 s |
| B117h | Earth-referred conflicts | P2 | yes | `b117h_conflict_trace.py` | ~120 | - |
| E50 family, E51 | position without GPS, clocks | P2, P3 | yes (E50 record) | `tools/atc/run_e50.py`, `run_e51.py` | 30 / 10 / 5 | ~4-6 h |
| E53 | bitrate | P1, P3 | via E50, E48 | `run_e53.py` | - | small |
| E46 (+ VOT) | market design, payments (H5) | P3 | yes; prices use operator hours | `run_e46.py`, `b117f_e46_vot.py` | 1,080 + ~1,440 | 7,668 s + ~3 h |
| E48 (+ b105) | message counts per robot-hour | P1, P3 | yes (timings not redone) | `run_e48.py`, `run_b105.py` | 21 | 378 s |
| E64 | fleet sizing (H21) | P3 | yes | `tools/moonbase/run_e63.py --exp E64` | 3,600 | 100 s |
| E63b | marketplace ablation | P1, P3 | yes | `run_e63.py --exp E63b` | 540 | 13 s |
| E65 | safe return (H22) | P1, P3 | yes | `run_e65.py` | 6,810 | 199 s |
| E61 (engine stage) | pad siting | P4 | `run_e61.py engine` only | `run_e61.py engine` | 150 | 6 s |
| E62 | road closures (H19) | P4, P2 | yes | `run_e62.py` | 1,440 | 60 s |

Not touched by the engine, so they cannot move: E44 and E47's encounters (`atc/encounter.py` uses `safety` only), E45,
E52, E55-E56 (geometry; E55's fleet reads the E50 trace), E60, E61's routes and berms. E73 also left E63's `bound` rule,
its cost columns and E70's no-failure arm on revision 7.

## Mechanics

- No legacy runner knows `p8`. The one place every run passes through is `Simulation.__init__` (`P8.fixes(sc)`), so an
  environment switch read there reaches every runner and every subclass (ClosureSim, SafeSim, NoteSim); Windows'
  spawned workers inherit the environment.
- Runners resume by skipping rows already in their output; revision-8 output must go to separate paths.
- Code stamps (`run_e50.code_fingerprint`) hash `lunarsim/` but not the engine revision: add it. The stored E50 and
  E54 stamps no longer match the current code, and `.cache/atc` does not exist here, so the E50/E54/E66 chain is
  rebuilt from scratch on both revisions.
- Making revision 8 the default: `Scenario.p8` default (`scenario.py`), `config.py` drops `p8` from JSON when None
  (revision 7 then needs an explicit marker), the schema description, the CLI. Nothing records an engine revision in
  results today: add `engine_rev` to every output.
- Tests that pin revision 7 (break by design): the md5 of `compare P2-default x3` (`tests/test_phase3_engine.py`,
  `lunarsim/vv.py`, `tests/test_comms_engine.py`), `tests/test_p8_engine.py`, `tests/test_e70_load.py`,
  `tests/test_moonbase_closures.py`, `lunarsim/vv7.py` (E62-E65 rows), `lunarsim/vv8.py` row A, runner pins.

## Cost

About 35 core-hours for revision 8 alone (~70 with the revision-7 arms rerun as E73 did; the E50/E54 caches must be
regenerated anyway). 16 logical CPUs: about 3-6 hours wall with a 14-process wrapper.
