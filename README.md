# LunarHaul

**A simulator for moving cargo around a Moon base.** Landers bring the cargo down, rovers owned by different
companies carry it away, and the night, the terrain and the radio get in the way. We use it to ask simple
questions and publish the answers, including the ones that went against us.

[![tests](https://github.com/azizjonrahimov/Lunar-Haul/actions/workflows/ci.yml/badge.svg)](https://github.com/azizjonrahimov/Lunar-Haul/actions/workflows/ci.yml)
[![site](https://github.com/azizjonrahimov/Lunar-Haul/actions/workflows/pages.yml/badge.svg)](https://azizjonrahimov.github.io/Lunar-Haul/)

**[Open the live site](https://azizjonrahimov.github.io/Lunar-Haul/)** · [Papers](#papers) · [Results by phase](CHANGELOG.md) · [Run it yourself](#run-it)

[![The base in 3D: a rover delivers a load to the cargo depot](docs/img/dispatch.png)](https://azizjonrahimov.github.io/Lunar-Haul/dispatch/)

> Everything here is simulation on stated inputs. Nothing was measured on the Moon or on flight hardware.
> Every number below comes from a file in [`results/`](results/).

## What we found

### 1. Sharing rovers is what pays

NASA's plan lands cargo at the south pole in three phases. If each company hauls only its own cargo, urgent items
wait 19 to 40 hours. If the companies share one pool of rovers, they wait about 14 to 16.

![Hours urgent cargo waits, by phase and by who hauls it](docs/img/sharing.png)

### 2. A clever dispatch rule barely matters, until the base is very busy

We built a marketplace where rovers bid for each job. At NASA's own cargo rate it is no better than sending any
free rover: the rovers are idle more than 99 % of the year, so there is rarely a queue to be clever about. It pulls
ahead only at 128 times the planned landings.

![Marketplace against a random free rover as landings increase](docs/img/ladder.png)

### 3. A small learned model helps, and it fits on a circuit board

HaulNet looks at the marketplace's offers and gives a second opinion. It was trained by a slow "teacher" that plays
each choice a week ahead. When its four members disagree, it hands the choice back to the marketplace.

HaulNet-Edge is the same idea in a form a rover's computer can run: 30,616 whole numbers, about 35 kB of C, no
floating point. It keeps 76 % of the larger model's gain at the busiest load.

![HaulNet and HaulNet-Edge against the marketplace](docs/img/haulnet.png)

### Other results

- **Hills do little to shield a base from a landing's spray.** Within 1 km of our pads, at most 15 % of the ground
  is out of the direct line of fire, and under 1 % for the wider spray angle (paper 4).
- **How many haulers NASA's cargo needs:** one in 2028, one 2-tonne hauler in 2031, two in 2035.
- **Where to put a base:** an atlas of the whole Moon scored for flat ground, sunlight and a view of Earth.

### Things that did not work

We write these down too. In Phase 10 we looked at each again ([results](docs/phase10/RESULTS.md)).

- **At NASA's cargo rate our marketplace showed no advantage over random allocation.** On the corrected engine and
  new seeds it is never worse, and it is sooner in the second phase (by 0.5 h) and when the base is very busy. At
  NASA's rate the fleet is idle more than 99 % of the time, so any rule finds a rover at once.
- **We predicted the integer model would match its float version within 0.25 h everywhere; at the busiest load it
  was 0.30 h behind.** Flipping 0.49 % of the float model's choices at random moves that load by as much: the bound
  was one no model could be held to there. The integer model is within that noise everywhere.
- **HaulNet's fault-risk estimate had no real skill, because faults in the model were random.** With faults that come
  from wear (a new, optional switch) a risk estimate does have skill (AUROC 0.74), and a safe-return rule that uses it
  leaves 3 strandings where the plain rule left 5, at a twentieth of the cost of padding every job. That rests on
  few events.
- **Cargo receipts added nothing we could measure.** Still true: their value is in what they carry (a signature, the
  state of the goods), which a timing replay cannot see.
- **In December 2026 we found twelve accounting mistakes in our own engine by reading the code.** We fixed them
  behind a switch and published a [correction notice](paper/CORRECTION_2026-12-13.md). In Phase 10 we reran every
  other affected experiment on the corrected engine and made it the default. 18 of 26 readings changed, none of them a
  headline above: among them the auction now equals the oracle within 10 %, first-price bidding is shown open to
  misreporting, and the terrain closure rule is no longer shown to cost the same as the radius rule (notice,
  section 7). Phases 1 to 4 were not rerun; they reproduce with `LUNARSIM_ENGINE_REV=7`.

## What is in the box

| | |
|---|---|
| **Simulator** | A year at the base, hour by hour: landings, a mixed fleet, the lunar night, radio delay, faults, roads on NASA's 5 m terrain. `lunarsim/` |
| **Dispatch rules** | Each owner alone, pooled, batched, a marketplace, random, and HaulNet. `lunarsim/dispatch.py`, `lunarsim/haulnet/` |
| **Traffic rules and a rover protocol** | Who goes first on a narrow road, keep-out zones around a landing, 15 messages that rovers of different makers can share. `lunarsim/atc/` |
| **Board-ready model** | Generated C, checked bit for bit against Python, plus adapters for VDA 5050, MassRobotics and ROS 2 style messages. [`firmware/haulnet_edge/`](firmware/haulnet_edge/), [guide](docs/phase9/EDGE_MODEL.md) |
| **Public site** | Interactive pages in 3D on real lunar terrain, written for a reader of twelve. `site/` |
| **Papers** | Four, each as a short article and a full report. `paper/` |

## Run it

In the browser: open the [site](https://azizjonrahimov.github.io/Lunar-Haul/). The simulators run on your machine.

On the command line:

```
pip install -e .
lunarsim compare --scenario P2-default                       # every dispatch rule on one base
lunarsim run --scenario P2-4-vehicles --mechanism marketplace --seeds 30
lunarsim run --mechanism haulnet --p8 all                    # with the learned second opinion
```

In Python:

```python
from lunarsim import run, dispatch
from lunarsim.phases import PHASES

out = run(PHASES["P2"], dispatch.marketplace, seed=0)
print(out["delay_prio1_p90_h"], out["cost_per_kg_usd"])
```

## Papers

| | Article | Full report |
|---|---|---|
| **P1** Working Together Without Earth: sharing jobs between owners | [28 pages](paper/p1/article/working_together_without_earth_article.pdf) | [62 pages](paper/p1/working_together_without_earth_p1.pdf) |
| **P2** Rules of the Road on the Moon and Mars | [29 pages](paper/p2/article/rules_of_the_road_article.pdf) | [70 pages](paper/p2/rules_of_the_road_p2.pdf) |
| **P3** The Vehicles, the Network and the Market | [30 pages](paper/p3/article/vehicles_network_market_article.pdf) | [85 pages](paper/p3/vehicles_network_market_p3.pdf) |
| **P4** How Much Does Terrain Shield a Moon Base from Landing Ejecta? | [29 pages](paper/p4/article/terrain_and_landing_ejecta_article.pdf) | [82 pages](paper/p4/terrain_and_landing_ejecta_p4.pdf) |

P1 and P3 carry a [correction notice](paper/CORRECTION_2026-12-13.md) dated 13 December 2026. Earlier papers:
[*Where the Lander Lands*](paper/v3/where_the_lander_lands_v3.pdf) and
[*Who Hauls the Habitat?*](paper/lunar_logistics_marketplace_paper_v2.pdf). The papers were reviewed inside the
project only; nobody outside it has refereed them yet.

## How we keep ourselves honest

- **Predictions first.** Hypotheses are written down before the runs ([`paper/atc/`](paper/atc/),
  [`docs/phase9/PREREG9.md`](docs/phase9/PREREG9.md)), and "not supported" is reported as it is.
- **Numbers come from files.** The paper and site builders refuse a number that is not in a results file.
- **Runs repeat exactly.** Seeds are listed in every results file.
- **Tests.** 1,004 Python tests, 213 site tests and 21 checks of the engine against known answers.

```
python -m pytest tests -q
python -m lunarsim verify
cd site && npm ci && npm run build && node --test tests/*.test.mjs
```

## Limits

- It is a model. The Moon Base scenarios use NASA's published numbers where they exist, and each value is marked
  as NASA's, inferred or assumed. The busier bases (16 to 256 times the landings) are our test, not NASA's plan.
- "No direct path from the pad" does not mean safe. Slow dust and particles that come back down are not modelled.
- No board was flashed with HaulNet-Edge, and its adapters ran on hand-written messages, not on a real rover.
- HaulNet was trained and tested in the same simulator.

## More

- [`CHANGELOG.md`](CHANGELOG.md): what each phase added, in detail.
- [`docs/phase9/RESULTS.md`](docs/phase9/RESULTS.md) and [`docs/phase8/RESULTS.md`](docs/phase8/RESULTS.md): the two latest phases.
- [`results/README.md`](results/README.md) and [`data/README.md`](data/README.md): what every file holds.
- [`research_notes/`](research_notes/): the reading behind each phase.

LunarHaul was called Lunar Simulator until October 2026, so the Python package is still `lunarsim`.

MIT licence ([`LICENSE`](LICENSE)). To cite, use [`CITATION.cff`](CITATION.cff).
