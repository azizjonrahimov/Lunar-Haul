# Rovers drawn through each other — findings, plan and results (15 December 2026)

Asked: "rovers are going through each other" on Cargo Dispatch, Traffic Control and the other Systems pages; find
and fix every cause.

## 1. How it was measured

`.tools/pw/overlap.mjs` opens a page, scrolls to its 3D view, presses its film button and samples, every 100-250 ms,
every visible rover (a group with a visible state ring: the package's rovers and the pages' own). Two rovers' drawn
bodies overlap when their centres are closer than the sum of their drawn half-lengths.

## 2. What was found (before)

| Page | Bodies overlapping | Closest (1.0 = touching) | What a visitor saw |
|---|---|---|---|
| Home | 68 of 79 samples for one pair, 7 pairs in all | 0 (on one point) | rovers stacked at a site, driving through each other |
| The Moon Base | every sample | 0.74 | two rovers inside each other at rest |
| Landing Safety | every sample | 0 | a rover on exactly the lander's point |
| Cargo Dispatch, three loads | 1-5 samples per film | 0.35 | the winner driving through the rovers waiting by its road |
| Traffic Control, narrow road | 13 samples | 0.10 | the waiting rover under the one passing it |
| Rover Communication | rings only | 1.83 | rings crossing (bodies clear) |

## 3. Causes

1. **Sizes and positions in different units.** The scenes draw rovers at a fixed size on screen (56 px on the
   Systems pages: 17 to 61 times life, 150-280 m on the ground at their camera distance), but place them by true
   metres: the simulation's positions (several rovers parked on one site point, two on one road), Traffic Control's
   9 m step aside (`PULL_M`) for the one-lane stretch, Cargo Dispatch's parking spots.
2. **Spacing fixed once, sizes not.** Cargo Dispatch chose its parking spots for the camera's first position; the
   slow turn and any zoom change every rover's drawn size, so spots clear at the start were not clear later.
3. **The load in Cargo Dispatch lay 85 m from the pad, where the winner stops 190 m out:** it jumped 105 m onto the
   rover.

## 4. Fix

- `site/src/world/declutter.js` (pure, Node-tested): every visible rover, at its true position and its size as drawn
  now, is moved by the least offset that keeps drawn bodies 15 % apart and out of the drawn buildings and landers. A
  moving rover keeps its line (it yields 8 % and only sideways; head-on rovers pass each to its right, rovers one
  behind the other take opposite sides); a standing one steps aside. Offsets carry over between frames and fade when
  there is room, so nothing jumps or drifts. Never more than three half-lengths from the true place.
- `site/src/world/v2-scene.js` runs it whenever rovers are drawn or the camera moves, for the package's rovers and the
  pages' own (wheeled actors only: landers, pads and loads stay where a page puts them and count as obstacles).
  One place for every page: Home, the Explorer and all the Systems scenes.
- `site/src/dispatch/scene3d.js`: the load lies where the winner stops for it.

## 5. After

| Page | Bodies overlapping | Closest |
|---|---|---|
| Home (30 s) | 2 of 193 samples | 0.98 |
| Explorer, Sharing rovers tour | 0 | 1.21 |
| The Moon Base, Landing Safety, Fault Detection, Network Intelligence | 0 | (no pair within reach) |
| Rover Communication | 0 | 1.83 |
| Cargo Dispatch, three loads | 0 | 1.15 |
| Traffic Control, both scenes | 0 | 1.15 |

The two samples on Home are a 2 % graze for a moment, where two rovers parked beside a drawn building are pushed
back by it in the last step. Rings can still cross (the Phase 9 choice the owner confirmed on 15 December 2026).
Tests: `site/tests/declutter.test.mjs` (8). The drawn position is a picture: the simulation and every number on the
pages are unchanged.
