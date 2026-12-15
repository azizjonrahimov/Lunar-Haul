# Phase 10 — backend plan (15 December 2026)

The README's five "things that did not work". Research: `research_notes/phase10/R1-R3`. Owner's decisions (15 December
2026): rerun what is not yet rerun on the corrected engine, then make it the default; add wear-based faults behind a
switch. Pre-registration: `PREREG10.md`.

## A, B (done 15 December): E75 marketplace against random on new seeds; E76 the integer gap against divergence

## C: E77 wear-based faults (`lunarsim/wear.py`, `tools/phase10/run_e77.py`)
calibrate -> job logs -> risk models -> p* -> safe return on 1,000 seeds -> table. HaulNet's fault head: its present
input is exposure only; the risk model is the head retrained on the inputs wear makes meaningful (job-level logistic
regression, `results/phase10/fault_risk.json`). HaulNet's choices do not use the risk, so its decisions are unchanged.

## D: the corrected engine everywhere (after C, so the two do not compete for the processors)
1. `LUNARSIM_ENGINE_REV` (environment, read in `lunarsim/p8.py fixes()` when `Scenario.p8` is None): `8` turns every
   fix on. Every runner and subclass passes through `Simulation.__init__`, so no runner changes.
2. `tools/phase10/rerun.py <exp>`: runs a legacy runner with `LUNARSIM_ENGINE_REV=8`, its outputs redirected to
   `results/rev8/` (a copy of the runner's paths), and the engine revision added to code stamps.
3. Order (R3): E64, E65, E63b, E61 engine, E62 (minutes); E46 and VOT; E40-E42, B117a/b, learned bid, B117c; E43, E47,
   B117h; E48, E50 family, E51, E53, E54, E66, b117de, b123 (rebuilding the E50/E54 caches).
4. `tools/phase10/moved.py`: for every result, revision 7 (stored) against revision 8 with the experiment's own reading
   rule; a table of what moved -> `results/E78_rev8_moved.json` and a section of the correction notice.
5. Then the default: `Scenario.p8` None means revision 8; `{"fixes": []}` (and `LUNARSIM_ENGINE_REV=7`) is the
   published engine. Every output records `engine_rev`. Tests that pin revision 7 pin it explicitly; the md5 pins get
   a revision-8 value beside the revision-7 one. The papers' values files and the site are rebuilt from revision 8.

## E: the README and the site
"Things that did not work" rewritten from A-D's results, each line with its file.
