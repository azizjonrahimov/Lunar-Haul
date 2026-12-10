# LunarHaul: a tested simulation of cargo, traffic and landings at a Moon base, with four papers and a public site

LunarHaul was called Lunar Simulator until 15 October 2026. The Python package, the command (`lunarsim`) and the
file formats (`lunarsim-*`) keep the old identifier until the next release.

[![tests](https://github.com/azizjonrahimov/Lunar-Haul/actions/workflows/ci.yml/badge.svg)](https://github.com/azizjonrahimov/Lunar-Haul/actions/workflows/ci.yml)
[![simulator](https://github.com/azizjonrahimov/Lunar-Haul/actions/workflows/pages.yml/badge.svg)](https://azizjonrahimov.github.io/Lunar-Haul/)

**Live site:** https://azizjonrahimov.github.io/Lunar-Haul/
**Papers:** four, each as a 25-30 page article and a longer technical report ([list below](#the-papers)).
**Latest:** Phase 7, the Moon Base (4-7 December 2026). What changed is in [`CHANGELOG.md`](CHANGELOG.md).

Everything here is simulation, replay or calculation on stated inputs. Nothing was measured on lunar or flight
hardware. Every number in the papers and on the site comes from a results file in this repository.

## In one paragraph

NASA's Moon Base plan of 24 March 2026 lands cargo at the lunar south pole in three phases, in items from 10 kg
instruments to 15 t habitats, while the rovers under contract carry 0.8-1.6 t. LunarHaul is a discrete-event model of
that base: lander manifests, a fleet owned by several companies, the lunar night, Earth-Moon latency, faults, roads on
NASA's 5 m terrain, landing ejecta and radio. On it we compared ways to hand out jobs (each owner alone, pooled greedy,
batched assignment, a marketplace, random allocation), wrote and checked traffic rules and a message protocol for
robots of different owners, and mapped where terrain hides the base from a landing's spray. The results are in four
papers and on a public site written for a reader of twelve. Negative results are reported as plainly as positive ones.

## What we found (Phase 7, on NASA's own numbers)

- **Sharing the rovers matters; the clever dispatch rule mostly does not.** Sharing vehicles between owners beats each
  owner working alone in all three phases of NASA's plan. But random allocation is as fast as our marketplace or
  faster (E63, E64), because the rovers are idle more than 99 % of the year and a queue almost never forms.
- **The rule starts to matter only on a much busier base (E70).** With the landings multiplied from 1 to 256 times,
  random allocation is ahead by 1.5 h at NASA's cadence, no difference is shown from 2 to 64 times, the marketplace
  pulls ahead by 1.7 h at 128 times (fleet busy 35 % of the year), and at 256 times neither keeps up. The extra
  cargo is our test, not NASA's plan.
- **Terrain shields a base from landing ejecta only a little (E60-E62, paper 4).** Within 1 km of the baseline pads,
  1.0 % and 15.1 % of the ground has no direct path from the pad at 0-3 degrees, and 0.3 % and 0.2 % at 0-6 degrees.
  The 50 m landing circle, not the terrain, sets how high a berm must be. Road closures drawn from the terrain are
  not cheaper than the 1 km circle; what matters most is that vehicles leave before a landing. Shielding by terrain
  was already in the literature; paper 4 says so and builds on it.
- **Fleet size for NASA's cargo (E64):** with nothing left unhauled, 2028 needs one hauler, 2031 one of
  2,000 kg, and 2035 two of 2,000 kg.
- **A safe-return rule (E65) and cargo receipts (E66) add nothing the system did not already do:** the marketplace's
  own night check already prevents the same strandings, and the protocol's task-state report already arrives as
  fast as a dedicated receipt would.
- **Where to put a base (E67-E69):** a south-pole and a whole-Moon site atlas (flat ground, sunlight, Earth in
  view), checked against the published reference tool, and a small network that corrects the skyline of coarse
  terrain (mean error down 36.6 %). With all nine of NASA's regions, the regions score above the ground
  around them (check 7: area under the curve 0.60, as the reference tool reports).

Pre-registered hypotheses H17-H25 and their outcomes (several "not supported") are in
[`paper/atc/PREREG7.md`](paper/atc/PREREG7.md), written before each run.

## The papers

| Paper | Article (25-30 pages) | Extended technical report |
|---|---|---|
| **P1** Working Together Without Earth: Job Sharing, Team Lifts, Learned Bidding and a Message Protocol for Lunar Robots of Different Owners | [28 pages](paper/p1/article/working_together_without_earth_article.pdf) | [62 pages](paper/p1/working_together_without_earth_p1.pdf) |
| **P2** Rules of the Road on the Moon and Mars: Traffic Rules for Surface Robots of Different Owners, Checked and Priced | [29 pages](paper/p2/article/rules_of_the_road_article.pdf) | [70 pages](paper/p2/rules_of_the_road_p2.pdf) |
| **P3** The Vehicles, the Network and the Market: What Lunar ATC Puts Inside Each Vehicle and How Its Marketplace Works | [30 pages](paper/p3/article/vehicles_network_market_article.pdf) | [85 pages](paper/p3/vehicles_network_market_p3.pdf) |
| **P4** How Much Does Terrain Shield a Moon Base from Landing Ejecta? Direct-Path Maps, Pad Siting and Road Closures | [29 pages](paper/p4/article/terrain_and_landing_ejecta_article.pdf) | [82 pages](paper/p4/terrain_and_landing_ejecta_p4.pdf) |

Earlier papers: [*Where the Lander Lands*](paper/v3/where_the_lander_lands_v3.pdf) (v3, 75 pages; landing precision,
pad standoff, plume keep-out and rover autonomy) and [*Who Hauls the Habitat?*](paper/lunar_logistics_marketplace_paper_v2.pdf)
(v2, 44 pages; the marketplace and fleet sizing). Papers P1-P4 have each had an internal referee round; the reports and our
responses are in [`reports/`](reports/). The referees were internal to the project; no reader outside it has
reviewed the papers yet.

## The site

https://azizjonrahimov.github.io/Lunar-Haul/ (built from `site/`, deployed by `.github/workflows/pages.yml`). Each page
has a Simple and a Details depth, and each number keeps its source in a note.

- **Explore:** Moon Base Explorer (3D base on real terrain), Base Site Finder (whole Moon and both poles; a full year
  of Sun and Earth at any picked spot).
- **Systems:** The Moon Base (NASA's plan in plain words, with our runs on it), Cargo Dispatch, Traffic Control,
  Landing Safety (the ejecta map of paper 4), Rover Communication, Fault Detection, Fleet.
- **Simulators:** Landing Simulator, Driving Simulator, Mission Planner.
- **Findings**, **Our Approach**, **Publications** (all papers, both editions) and the verification checks.

## How the project grew

| Phase | When | What it added |
|---|---|---|
| 1-2 | Oct 2026 | The logistics engine, four dispatch rules, 13 verification checks, a browser port, paper v2. |
| 3 | Oct 2026 | NASA's LOLA 5 m terrain, a learned lander and rover models, pad standoff and plume rules, paper v3. |
| 4 | from 22 Oct 2026 | A professional 3D interactive site and a backend service (`service/`). |
| 5 | from 27 Oct 2026 | Lunar ATC: job sharing between owners, team lifts, learned bidding, traffic rules checked by a model checker and in simulated encounters, Mars; papers P1-P3. |
| 6 | Nov 2026 | The Lunar Rover Interaction Protocol (LRIP): position without GPS, clocks, a shared map, a 15-message protocol, lost link, integrity checks; referee rounds and corrections. |
| 7 | 4-7 Dec 2026 | The Moon Base: 4,429 sources read and registered, a scenario pack from NASA's numbers, E60-E70, paper P4, article editions of all four papers, the site rebuilt with a site finder. |

## Try it

- **Browser:** open the [live site](https://azizjonrahimov.github.io/Lunar-Haul/). The simulators run in your browser.
- **Command line:** `pip install -e .` then `lunarsim run --scenario P2-4-vehicles --mechanism marketplace --seeds 30`,
  `lunarsim compare --scenario P2-default`, `lunarsim verify`, `lunarsim trace --seed 3 --out year.json`,
  `lunarsim scenarios export --dir data/scenarios`, `lunarsim validate <file.json>`.
- **Local API:** `lunarsim serve` starts a JSON API on 127.0.0.1:8765 (standard library only); endpoints are listed
  at the top of `lunarsim/server.py`.
- **Phase 7 runs:** for example `python tools/moonbase/run_e70.py status` and `python tools/moonbase/site_data.py check`.

## What is here

| Path | Contents |
|---|---|
| `lunarsim/` | The simulator: `engine.py`, `dispatch.py`, `scenario.py`, `world.py`, `entities.py`, `assign.py`, `phases.py`, `config.py`, `cli.py`, `server.py`; terrain (`terrain.py`), lander and rover models (`lander/`, `rover/`), illumination, comms, the Moon Base scenarios (`moonbase.py`), and the verification checks (`vv.py`, `vv5.py`, `vv6.py`, `vv7.py`). |
| `lunarsim/atc/` | Lunar ATC: auction, safety layer and encounter model, roads, radio, delay-tolerant networking, position without GPS (`pnt.py`), clocks, integrity, ejecta, model checking, and the LRIP protocol (`lrip/`). |
| `lunarsim/nn/` | The wrong-position detector network, its training, baselines and loss landscape. |
| `tools/` | Experiment runners and builders: `atc/` (E44-E66), `moonbase/` (scenario pack, E61-E65, E70, site data), `site_atlas/` (E67-E69), `illumination/`, `comms/`, `ci/` (budgets). |
| `experiments/` | The earlier suites E1-E20 and their figures. |
| `results/` | Every results file the papers and the site read (`E*.json`, `E*.csv`, `vv_phase5.json`, `vv_phase6.json`, `vv_phase7.json`); columns in `results/README.md`. |
| `data/` | Parameters, manifests, scenarios, terrain, the Moon Base pack (`moonbase/`), the site atlas, sample traces and the site's data files (`site/`); see `data/README.md`. |
| `paper/` | The four papers (`p1/` to `p4/`, each with `article/`), v3 and v2, the builders (`article_build.py`, `build.py`), the pre-registrations (`atc/PREREG*.md`) and `ARTICLE_FORMAT.md`. The builders refuse a number that does not come from a results file. |
| `research_notes/` | The reading behind each phase, with registers of what was read in full, in part, or could not be read. |
| `reports/` | Referee reports and responses, the code review. |
| `site/` | The public site (Vite + three.js); `npm ci && npm run build` in `site/`. |
| `web/` | The original browser port of the engine (v2). |
| `service/` | The optional backend service (API, worker, deploy files). |
| `tests/` | The Python test suite (unit tests, verification, formats, server, every experiment's pins). |

## Reproduce and test

```
py -3 -m venv .venv
.venv\Scripts\python -m pip install -e ".[full]"
.venv\Scripts\python -m pytest tests -q -p no:cacheprovider     # the Python suite (about 940 tests)
.venv\Scripts\python -m lunarsim verify                          # the 21 engine checks
.venv\Scripts\python -m lunarsim validate data/scenarios/*.json data/sample_traces/*.json
.venv\Scripts\python tools\ci\budgets.py schemas
cd site && npm ci && npm run build && node --test tests/*.test.mjs   # the site and its tests
```

Runs are deterministic: seeds are listed in each results file, the demand and operations streams use common random
numbers, and each results file records the hash of the code that wrote it.

## Verification

| Set | Rows | Pass | Fail | Notes |
|---|---|---|---|---|
| Engine (`lunarsim verify`) | 21 | 21 | 0 | Analytic and published references: the M/G/1 queue, NASA JSC teleoperation speeds, mass conservation, Earth's position against JPL Horizons and others. |
| Phase 5 (`results/vv_phase5.json`) | 187 | 161 | 10 | 16 skipped; the failures are kept and reported. |
| Phase 6 (`results/vv_phase6.json`) | 56 | 56 | 0 | |
| Phase 7 (`results/vv_phase7.json`) | 69 | 68 | 1 | The wall check on single rays misses by 5.49 m against a 5 m tolerance in its three longest cases; reported as failing in every paper. |

## File formats

Python and the browser exchange two JSON formats, each versioned and described by a JSON Schema in `lunarsim/schemas/`:
**`lunarsim-scenario` v1** (a full and a compact form; both load in both places) and **`lunarsim-trace` v1** (one
simulated year: vehicles, trips, cargo, nights, landings). `lunarsim validate` checks either kind.

## Quick start in Python

```python
from lunarsim import run, dispatch, Simulation
from lunarsim.phases import PHASES
out = run(PHASES["P2"], dispatch.marketplace, seed=0)
print(out["delay_prio1_p90_h"], out["stranded_kg"] / out["landed_kg"], out["cost_per_kg_usd"])
```

## Caveats

- Simulation only. The Moon Base scenarios are built from NASA's published numbers, and every value is flagged as
  NASA's, inferred or assumed. Raised loads (E70) are our test, not NASA's plan.
- A place behind terrain has "no direct path" from the pad; it is not called safe. Slow lofted dust and returning
  fast particles are not modelled.
- Referee rounds and the source audits were internal; P4's source audit checked the text against our research notes,
  not against every source itself.
- NASA's ninth candidate region (Mons Mouton Plateau) is in the site atlas with a 1 km grid we rebuilt from NASA's
  outline (USGS's own grid file sits behind a captcha); the rule gives the other eight USGS grids exactly. Three
  published site positions could not be confirmed at their primary source and are labelled so.
- The 3D pages were measured only with software graphics.

## Licence and citation

MIT (see `LICENSE`). To cite, use `CITATION.cff`.
