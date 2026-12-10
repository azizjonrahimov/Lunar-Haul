# P4, extended technical report: placeholders

Every number of this study in `part1_front.html` ... `part5_back.html` is a placeholder that `build_p4.py` fills.
Nothing is typed by hand; numbers quoted from the literature are typed with their citation.

- `{{P4A-...}}`: a value of the article edition, composed with its checks in `article/build_article.py`
  (`article_values` reads `results/E60_ejecta_shadow.json`, `siting_values` reads `results/E61_pad_siting.json`,
  `closure_values` reads `results/E62_closures.json`). The report imports them and does not compose them again.
- `{{P4-...}}`: a value that only the report prints, composed in `report_p4.py` (from the three results files,
  `results/vv_phase7.json` and `reports/referee_phase7_p4.md`) or in `build_p4.py` (arithmetic on stated constants,
  the wall example, and the one figure of the earlier paper from `results/E20_fit.json`).
- No key is pending. A key that the parts use and this file does not list stops the build; run
  `python paper/p4/build_p4.py --no-pdf --write-placeholders` after adding one.

<!-- GENERATED BELOW by build_p4.py --write-placeholders; do not edit by hand -->

## Report-only values (`P4-...`)

| Key | From | What it is | Value now |
|---|---|---|---|
| `P4-BERM-RADIUS-25-6-E` | arithmetic on E60 and E61 constants | landing circle that a 2.5 m wall serves at 0-6 degrees with the eroded radius taken off | 8.0 m |
| `P4-BERM-RADIUS-61-6-E` | arithmetic on E60 and E61 constants | the same for a 6.1 m wall | 25.1 m |
| `P4-CALC-CONVEX-V` | arithmetic on stated constants, computed by build_p4.py | the speed from which the height above the sphere is convex along the ground, at 20 degrees | 1,587 m/s |
| `P4-CALC-DROP-1KM` | arithmetic on stated constants, computed by build_p4.py | how far the sphere falls below the tangent plane at 1 km | 0.29 m |
| `P4-CALC-DROP-3KM` | arithmetic on stated constants, computed by build_p4.py | the same at 3 km | 2.6 m |
| `P4-CALC-EDGE-1DEG` | arithmetic on stated constants, computed by build_p4.py | the same for 1 degree | 29 m |
| `P4-CALC-EDGE-3DEG` | arithmetic on stated constants, computed by build_p4.py | how far a 0.5 m height error moves a 3 degree straight-ray edge | 9.5 m |
| `P4-CALC-RANGE-100-3DEG` | arithmetic on stated constants, computed by build_p4.py | level-ground range at 100 m/s and 3 degrees | 645 m |
| `P4-CALC-RANGE-1000-3DEG` | arithmetic on stated constants, computed by build_p4.py | plane range at 1 km/s and 3 degrees | 65 km |
| `P4-CALC-RANGE-400-3DEG` | arithmetic on stated constants, computed by build_p4.py | level-ground range at 400 m/s and 3 degrees | 10.3 km |
| `P4-CALC-SAG-UM` | arithmetic on stated constants, computed by build_p4.py | the rise of the sphere above the chord over one 5 m station | 1.8 µm |
| `P4-CALC-SAMPLER-1KM` | arithmetic on stated constants, computed by build_p4.py | how far above the critical height a sampler with a 10 m/s step can miss a path at 1000 m, 0-6 degrees | 24 m |
| `P4-CALC-SAMPLER-3KM` | arithmetic on stated constants, computed by build_p4.py | how far above the critical height a sampler with a 10 m/s step can miss a path at 3000 m, 0-6 degrees | 41 m |
| `P4-CALC-V-CIRCULAR` | arithmetic on stated constants, computed by build_p4.py | circular speed at the surface | 1.68 km/s |
| `P4-CLO-N-CELLS` | E62 cells | cells of the closure experiment | 48 |
| `P4-CLO-N-DESC-CELLS` | E62 cells | described cells (checked against the file) | 12 |
| `P4-CLO-N-PAIRS` | E62 pairs | registered pairs | 27 |
| `P4-CLO-N-REG-CELLS` | E62 cells | registered cells (checked against the file) | 36 |
| `P4-CLO-N-RUNS` | E62 cells | runs of the closure experiment (cells times seeds) | 1,440 |
| `P4-CLO-P1-HALF-REL90` | E62 pairs | first-phase scenario at half the window: relative difference in delay with its 90 % interval | +2.6 % [−3.3 %, +11.3 %] |
| `P4-CLO-P2-REL-HI` | E62 pairs | second-phase scenario: the largest relative difference in delay over the three windows | 9 % |
| `P4-CLO-P2-REL-LO` | E62 pairs | second-phase scenario: the smallest relative difference in delay over the three windows | 6 % |
| `P4-CLO-P3-REL` | E62 pairs | third-phase scenario at the baseline window: relative difference in delay, terrain rule minus the 1,000 m circle, 95 % interval | −4.2 % [−17.9 %, +4.9 %] |
| `P4-CLO-PAIRS-EQUAL-1K` | E62 pairs | of the nine pairs against the 1,000 m circle, those with the delay equal within 5 % | two |
| `P4-CLO-PAIRS-FEWER-STEPS` | E62 pairs | pairs in which the terrain rule has fewer steps by the registered count, interval below zero | 27 |
| `P4-CLO-PAIRS-FEWER-STEPS-2` | E62 direct_path_steps_sites_by_E60.pairs | the same by the second count | 27 |
| `P4-CLO-PAIRS-MORE-ROAD-1K` | E62 pairs | pairs against the 200 m and 1,000 m circles in which the terrain rule closes more road, interval above zero | 18 |
| `P4-CLO-PAIRS-MORE-ROAD-2K` | E62 pairs | pairs against the 2,000 m circle in which the terrain rule closes more road, interval above zero | 9 |
| `P4-E20-CI` | results/E20_fit.json | its 95 % interval | [+32.6 %, +37.6 %] |
| `P4-E20-N-ROWS` | results/E20_fit.json | simulated years behind the fit | 62,640 |
| `P4-E20-PCT-PER-KM` | results/E20_fit.json | the earlier paper's fitted effect of pad distance on the delay of urgent cargo, per kilometre | +35.0 % |
| `P4-E60-CODE` | E60 code.stamp | hash prefixes of the map module, the terrain module and the heights | 872628b974a7+e8a47b47+9481a2de |
| `P4-E60-PEAK-MB` | E60 run.peak_mb_max | peak memory of the map experiment in megabytes | 680 |
| `P4-E60-RUN-H` | E60 run.seconds_total | computing time of the map experiment in hours | 3.1 |
| `P4-FRONT-N` | E61 pareto_front_route_against_exposure_index_6m | points on the four trade-off fronts | 52 |
| `P4-G-MOON` | constant (Anderson et al. 2026, p. 6) | lunar surface gravity in m/s^2 | 1.62 |
| `P4-N-PARAMS` | E60 parameters | the number of parameters the results file lists | 23 |
| `P4-PLANE-GAP` | E60 checks.plane.reach_with_a_speed_limit | the largest gap between the closed-form reach and the last station reached | 4.97 m |
| `P4-R-MOON-KM` | lunarsim/terrain.py MOON_RADIUS_M (checked) | radius of the reference sphere in km | 1,737.4 |
| `P4-RANGE-COND-KM` | arithmetic on E60 parameters | ground distance within which corrections (a) and (c) hold, registered band | 4,252 km |
| `P4-RANGE-COND-SWEEP-KM` | arithmetic on E60 parameters | the same for the slowest top speed of the speed sweep | 1,052 km |
| `P4-REF-N` | the reference list in NOTES.md | entries of the reference list | 59 |
| `P4-REF-N-OTHERS` | the reference list in NOTES.md | cited sources that are not our own | 54 |
| `P4-REF-N-THIN` | the reference list in NOTES.md | of these, read as an abstract or a title only | 12 |
| `P4-REFEREE-N` | reports/referee_phase7_p4.md | findings of the internal referee round | 29 |
| `P4-REFEREE-N-MINOR` | reports/referee_phase7_p4.md | minor findings | 10 |
| `P4-REFEREE-N-MUST` | reports/referee_phase7_p4.md | must-fix findings | two |
| `P4-REFEREE-N-SHOULD` | reports/referee_phase7_p4.md | should-fix findings | 17 |
| `P4-REFEREE2-N` | reports/referee_phase7_p4_report.md | findings of the referee round on the report | 23 |
| `P4-REFEREE2-N-MINOR` | reports/referee_phase7_p4_report.md | minor findings | 14 |
| `P4-REFEREE2-N-MUST` | reports/referee_phase7_p4_report.md | must-fix findings | three |
| `P4-REFEREE2-N-SHOULD` | reports/referee_phase7_p4_report.md | should-fix findings | six |
| `P4-REFERENCES` | the reference list in NOTES.md | the numbered reference list, each entry with its reading status | NASA. Moon Base User's Guide . NP-2026-04-6806-HQ, April 2026, 16 page |
| `P4-ROAD-N-E60` | E60 design.road_samples.count | samples of the route network as the map experiment counts them, end points of the legs included | 592 |
| `P4-ROAD-N-E62` | E62 places.road_samples | road samples of the whole network as the closure experiment counts them, without the end points | 583 |
| `P4-ROAD-N-ENDS` | E60 and E62 | the points at the ends of the legs, the sites and pads | nine |
| `P4-ROAD-N-ENDS-IN` | E60 baseline.<pad>.fixed_sites | end points within the range limit of each baseline pad | eight |
| `P4-VV-FAILED-SENTENCE` | results/vv_phase7.json | the rows of this paper that do not pass, named with their value and tolerance (empty when all pass) | Not passed: row J2 “wall, the cases beyond 2,000 m”, 5.49 against a to |
| `P4-VV-N` | results/vv_phase7.json rows with P4 among their papers | verification rows that belong to this paper | 31 |
| `P4-VV-N-ALL` | results/vv_phase7.json | all verification rows of the phase | 45 |
| `P4-VV-N-PASSED` | results/vv_phase7.json | of these, rows that pass | 30 |
| `P4-VV-WALL-SENTENCE` | results/vv_phase7.json (row J2, basis) and E60 checks.wall.rays | what the wall row of the verification table leaves out | The wall cases whose region ends beyond 2,000 m, those of the 10 m wal |
| `P4-WALL-D` | constant of the wall example | distance of the example wall | 200 m |
| `P4-WALL-H` | constant of the wall example | height of the example wall | 10 m |
| `P4-WALL-N-CMP` | E60 checks.wall.rays | wall cases compared with the closed form | 40 |
| `P4-WALL-N-FILL` | E60 checks.wall.rays | wall cases in which the wall fills the band | 4 |
| `P4-WALL-N-STATION` | E60 checks.wall.rays | wall cases in which the computed edge is within one 5 m station of the closed form | 39 |
| `P4-WALL-WORST` | E60 checks.wall.rays_largest_difference_m | the largest difference between the computed edge and the closed form | 5.49 m |
| `P4-WATCH-B3-BODY-BELOW` | E60 baseline.PAD_B.watch_points | watch points of the lander-body reading that are not above the launch cone | two |

## Values of the article used in the report (`P4A-...`)

Composed, with their checks, in `paper/p4/article/build_article.py` by the function named; the report prints them unchanged.

| Key | Composed by | Value now |
|---|---|---|
| `P4A-ANG3` | `article_values` | 3° |
| `P4A-ANG6` | `article_values` | 6° |
| `P4A-ANTENNA` | `article_values` | 2.5 m |
| `P4A-B12` | `article_values` | 0–12° |
| `P4A-B20` | `article_values` | 0–20° |
| `P4A-B3` | `article_values` | 0–3° |
| `P4A-B6` | `article_values` | 0–6° |
| `P4A-BASE-ABOVE-A` | `article_values` | 13 m |
| `P4A-BASE-ABOVE-B` | `article_values` | 78 m |
| `P4A-BASE-CRIT-B6` | `article_values` | 5.3 m |
| `P4A-BASE-ELEV-B` | `article_values` | 4.3° |
| `P4A-BASE-OWN` | `article_values` | 4 m |
| `P4A-BASE-TALL` | `article_values` | 30 m |
| `P4A-BERM-A12` | `siting_values` | 28 m |
| `P4A-BERM-A12-C0` | `siting_values` | 2.25 m |
| `P4A-BERM-A20` | `siting_values` | 43 m |
| `P4A-BERM-A3` | `siting_values` | 12.25 m |
| `P4A-BERM-A6` | `siting_values` | 17.25 m |
| `P4A-BERM-A6-C0` | `siting_values` | 1.75 m |
| `P4A-BERM-A6-C100` | `siting_values` | 24 m |
| `P4A-BERM-B12` | `siting_values` | 22 m |
| `P4A-BERM-B12-C0` | `siting_values` | 1.75 m |
| `P4A-BERM-B20` | `siting_values` | 38 m |
| `P4A-BERM-B3` | `siting_values` | 7.25 m |
| `P4A-BERM-B6` | `siting_values` | 11.50 m |
| `P4A-BERM-B6-C0` | `siting_values` | 1.25 m |
| `P4A-BERM-BEST-6` | `siting_values` | 4 m |
| `P4A-BERM-C0-MAX` | `siting_values` | 3 m |
| `P4A-BERM-FACE` | `siting_values` | 8 m |
| `P4A-BERM-FLAT-6` | `siting_values` | 11.9 m |
| `P4A-BERM-NASA-A6` | `siting_values` | seven |
| `P4A-BERM-NASA-B6` | `siting_values` | four |
| `P4A-BERM-NASA-HI` | `siting_values` | 6.1 m |
| `P4A-BERM-NASA-LO` | `siting_values` | 2.5 m |
| `P4A-BERM-NASA61-A6` | `siting_values` | six |
| `P4A-BERM-NASA61-B6` | `siting_values` | two |
| `P4A-BERM-RADIUS-25-6` | `siting_values` | 5.5 m |
| `P4A-BERM-RADIUS-61-6` | `siting_values` | 22.6 m |
| `P4A-BERM-THICK` | `siting_values` | 5 m |
| `P4A-BOWL-BR-HI` | `article_values` | 0.164 |
| `P4A-BOWL-BR-LO` | `article_values` | 0.077 |
| `P4A-BOWL-HI` | `article_values` | 0.121 |
| `P4A-BOWL-LO` | `article_values` | 0.100 |
| `P4A-BOWL-OBJECT` | `article_values` | 1 m |
| `P4A-CAND-BELOW-PADA-3` | `article_values` | 16 |
| `P4A-CAND-BEST-BELOW` | `article_values` | 91 m |
| `P4A-CAND-BEST-ELEV` | `article_values` | 6.1° |
| `P4A-CAND-BEST-M` | `article_values` | 854 m |
| `P4A-CAND-BEST-SLOPE` | `article_values` | 3.9° |
| `P4A-CAND-N-2K` | `article_values` | 135 |
| `P4A-CAND-OK-12` | `article_values` | 9 |
| `P4A-CAND-OK-1K-3` | `article_values` | one |
| `P4A-CAND-OK-1K-3-CAP` | `article_values` | One |
| `P4A-CAND-OK-2K-3` | `article_values` | eight |
| `P4A-CAND-OK-3` | `article_values` | 152 |
| `P4A-CAND-OK-6` | `article_values` | 65 |
| `P4A-CAND-OK-6-BASECONE` | `article_values` | 56 |
| `P4A-CAND-OK-6-BELOW-MIN` | `article_values` | 236 m |
| `P4A-CAND-OUTLYING-MAX` | `article_values` | 985 m |
| `P4A-CAND-OUTLYING-MIN` | `article_values` | 806 m |
| `P4A-CAND-OUTLYING-N` | `article_values` | Five |
| `P4A-CAND-ROUGH-MAX` | `article_values` | 0.42 m |
| `P4A-CASE-LEAVE-A` | `article_values` | 65 % |
| `P4A-CELL` | `article_values` | 20 m |
| `P4A-CELLS-1000` | `article_values` | 7,845 |
| `P4A-CELLS-3000` | `article_values` | 70,681 |
| `P4A-CIRCLE` | `article_values` | 50 m |
| `P4A-CIRCLE-2` | `article_values` | 100 m |
| `P4A-CIRCLE-CUT-A3` | `article_values` | 95 % |
| `P4A-CIRCLE-CUT-B3` | `article_values` | 47 % |
| `P4A-CLO-ATPAD-R` | `closure_values` | 5.1 |
| `P4A-CLO-ATPAD-T` | `closure_values` | 2.2 |
| `P4A-CLO-CUT-DELAY-DIFF` | `closure_values` | 0.00 h [−0.01, 0.01 h] |
| `P4A-CLO-CUT-FREE` | `closure_values` | 10.3 |
| `P4A-CLO-CUT-KMH` | `closure_values` | 525 km h |
| `P4A-CLO-DELAY-DIFF` | `closure_values` | +0.09 h [−0.21, 0.46 h] |
| `P4A-CLO-DELAY-DIFF-SAME` | `closure_values` | −0.08 h [−0.30, 0.09 h] |
| `P4A-CLO-DELAY-RADIUS` | `closure_values` | 16.2 h |
| `P4A-CLO-DELAY-REL` | `closure_values` | +0.6 % [−0.9 %, +2.6 %] |
| `P4A-CLO-DELAY-TERRAIN` | `closure_values` | 16.3 h |
| `P4A-CLO-FOLD-REG` | `closure_values` | 22 |
| `P4A-CLO-H19` | `closure_values` | not supported |
| `P4A-CLO-KM-DIFF` | `closure_values` | 64 km |
| `P4A-CLO-KM-PCT` | `closure_values` | +61 % |
| `P4A-CLO-KM-RADIUS-A` | `closure_values` | 36.2 km |
| `P4A-CLO-KM-RADIUS-B` | `closure_values` | 12.2 km |
| `P4A-CLO-KM-TERRAIN-A` | `closure_values` | 58.2 km |
| `P4A-CLO-KM-TERRAIN-B` | `closure_values` | 45.1 km |
| `P4A-CLO-KMH-DIFF` | `closure_values` | +566 [551, 581 km h] |
| `P4A-CLO-KMH-FOLD` | `closure_values` | 2.1 |
| `P4A-CLO-KMH-R2K` | `closure_values` | 1,042 km h |
| `P4A-CLO-KMH-RADIUS` | `closure_values` | 528 km h |
| `P4A-CLO-KMH-TERRAIN` | `closure_values` | 1,094 km h |
| `P4A-CLO-LEAD` | `closure_values` | 1.25 |
| `P4A-CLO-N-CLAUSES-OK` | `closure_values` | one |
| `P4A-CLO-N-SAME` | `closure_values` | 27 |
| `P4A-CLO-P2-DELAY-DIFF` | `closure_values` | +0.88 h [0.18, 1.90 h] |
| `P4A-CLO-P2-DELAY-REL95` | `closure_values` | +6.2 % [+1.5 %, +11.1 %] |
| `P4A-CLO-P2-PCT` | `closure_values` | 6 % |
| `P4A-CLO-PROCEDURE-PCT` | `closure_values` | 93 % |
| `P4A-CLO-R-DRIVING` | `closure_values` | 146.0 |
| `P4A-CLO-R-DRIVING-PCT` | `closure_values` | 84 % |
| `P4A-CLO-R-FREE` | `closure_values` | 18.5 |
| `P4A-CLO-R-HI` | `closure_values` | 2,000 m |
| `P4A-CLO-R-LO` | `closure_values` | 200 m |
| `P4A-CLO-ROAD-KM` | `closure_values` | 58.3 km |
| `P4A-CLO-SEEDS` | `closure_values` | 30 |
| `P4A-CLO-SHELTER-A-M` | `closure_values` | 3,111 m |
| `P4A-CLO-SHELTERING-DIFF` | `closure_values` | +21.0 [18.0, 24.1] |
| `P4A-CLO-SHELTERING-R` | `closure_values` | 12.1 |
| `P4A-CLO-SHELTERING-T` | `closure_values` | 33.1 |
| `P4A-CLO-STAY-D` | `closure_values` | 6.5 days |
| `P4A-CLO-STEPS-DIFF` | `closure_values` | −165 [−190, −141] |
| `P4A-CLO-STEPS-R2K` | `closure_values` | 382 |
| `P4A-CLO-STEPS-RADIUS` | `closure_values` | 173.0 |
| `P4A-CLO-STEPS-TERRAIN` | `closure_values` | 7.8 |
| `P4A-CLO-T-ENGINE` | `closure_values` | 7.6 |
| `P4A-CLO-TOST` | `closure_values` | 5 % |
| `P4A-CLO-WINDOW` | `closure_values` | 0.75 h |
| `P4A-CLO2-ADDED` | `closure_values` | 9.7 |
| `P4A-CLO2-ADDED-R2K` | `closure_values` | 7.3 |
| `P4A-CLO2-ADDED-SENT` | `closure_values` | 9.1 |
| `P4A-CLO2-ADDED-SHELTER` | `closure_values` | 9.5 |
| `P4A-CLO2-FOLD` | `closure_values` | 10 |
| `P4A-CLO2-PROCEDURE-PCT` | `closure_values` | 99 % |
| `P4A-CLO2-STEPS-CUT` | `closure_values` | 19.5 |
| `P4A-CLO2-STEPS-DIFF` | `closure_values` | −156 [−179, −132] |
| `P4A-CLO2-STEPS-RADIUS` | `closure_values` | 173.0 |
| `P4A-CLO2-STEPS-TERRAIN` | `closure_values` | 17.4 |
| `P4A-CONE-CELLS-B3` | `article_values` | 1,344 |
| `P4A-CONE-PER-KM-12` | `article_values` | 213 m |
| `P4A-CONE-PER-KM-20` | `article_values` | 364 m |
| `P4A-CONE-PER-KM-3` | `article_values` | 53 m |
| `P4A-CONE-PER-KM-6` | `article_values` | 105 m |
| `P4A-CONV-B3-CELL-STEP` | `article_values` | 0.9 percentage points |
| `P4A-CONV-B3-R2` | `article_values` | 17.3 % |
| `P4A-CONV-B3-R4` | `article_values` | 15.1 % |
| `P4A-CONV-B3-R6` | `article_values` | 14.8 % |
| `P4A-ENG-DELAY-1K` | `siting_values` | 13.8 h |
| `P4A-ENG-DELAY-1K-CI` | `siting_values` | [9.3, 18.9 h] |
| `P4A-ENG-N-2K-CLEAN` | `siting_values` | 25 |
| `P4A-ENG-N-SETS` | `siting_values` | five |
| `P4A-ENG-PCT-2K` | `siting_values` | 25 % |
| `P4A-ENG-REL-2K` | `siting_values` | +25 % [+13 %, +47 %] |
| `P4A-ENG-REL-2K-CLEAN` | `siting_values` | +18 % [+10 %, +31 %] |
| `P4A-ENG-REL-HALF` | `siting_values` | −9 % [−18 %, −3 %] |
| `P4A-ENG-ROUTE-2K` | `siting_values` | 2,236 and 2,507 m |
| `P4A-ENG-SEEDS` | `siting_values` | 30 |
| `P4A-ERODED` | `article_values` | 5 m |
| `P4A-ERODED-HI` | `article_values` | 20 m |
| `P4A-ERODED-LO` | `article_values` | 0 m |
| `P4A-ERR-CUT-A3` | `article_values` | 0.2 percentage points |
| `P4A-ERR-CUT-B3` | `article_values` | 3.8 percentage points |
| `P4A-H2` | `article_values` | 2 m |
| `P4A-H23` | `article_values` | not supported |
| `P4A-H30` | `article_values` | 30 m |
| `P4A-H4` | `article_values` | 4 m |
| `P4A-H6` | `article_values` | 6 m |
| `P4A-HEIGHTS` | `article_values` | 2, 4, 6, 20 and 30 m |
| `P4A-KM1` | `article_values` | 1,000 m |
| `P4A-KM2` | `article_values` | 2,000 m |
| `P4A-KM3` | `article_values` | 3,000 m |
| `P4A-M200` | `article_values` | 200 m |
| `P4A-MAST` | `article_values` | 10 m |
| `P4A-N-AZ` | `article_values` | 2,160 |
| `P4A-N-BANDS` | `article_values` | four |
| `P4A-N-BOOT` | `closure_values` | 20,000 |
| `P4A-N-CAND` | `article_values` | 296 |
| `P4A-N-CAND-1K` | `article_values` | 78 |
| `P4A-N-NOT-MODELLED` | `article_values` | eight |
| `P4A-N-POSTS` | `article_values` | 2,820 |
| `P4A-N-READINGS` | `article_values` | four |
| `P4A-N-SITES` | `article_values` | seven |
| `P4A-N-TD` | `article_values` | 61 |
| `P4A-N-TD-CAND` | `article_values` | 19 |
| `P4A-N-TD-R6` | `article_values` | 127 |
| `P4A-N-TD-ROADS` | `article_values` | 127 |
| `P4A-N-TD-SITES` | `article_values` | 331 |
| `P4A-N-TD-SWEEP` | `article_values` | 37 |
| `P4A-PAD-A-STRAIGHT` | `article_values` | 976 m |
| `P4A-PAD-B-STRAIGHT` | `article_values` | 1,032 m |
| `P4A-PAIRS-ALL` | `article_values` | 2,072 |
| `P4A-PAIRS-CONE-12-PCT` | `article_values` | 6 % |
| `P4A-PAIRS-CONE-3-PCT` | `article_values` | 64 % |
| `P4A-PAIRS-CONE-6-PCT` | `article_values` | 47 % |
| `P4A-PAIRS-NOPATH-6` | `article_values` | 1,156 |
| `P4A-PLANE-CELLS` | `article_values` | 70,688 |
| `P4A-POWER-OWN` | `article_values` | 6 m |
| `P4A-PSR-DIST-A` | `article_values` | 3,111 m |
| `P4A-QUANT` | `article_values` | 0.5 m |
| `P4A-RADIO-REACH` | `article_values` | 5,000 m |
| `P4A-RANGE` | `article_values` | 3,000 m |
| `P4A-RANGE-HI` | `article_values` | 5,000 m |
| `P4A-RANGE-V10-20` | `article_values` | 40 m |
| `P4A-RANGE-V100-3` | `article_values` | 645 m |
| `P4A-ROAD-DIRECT-A6` | `article_values` | 590 |
| `P4A-ROAD-DIRECT-A6-PCT` | `article_values` | 100 % |
| `P4A-ROAD-DIRECT-B6` | `article_values` | 456 |
| `P4A-ROAD-N-A` | `article_values` | 590 |
| `P4A-ROAD-N-B` | `article_values` | 548 |
| `P4A-SAMPLER-MISSED-PCT` | `article_values` | 42 % |
| `P4A-SCI-CRIT-A3` | `article_values` | 2.04 m |
| `P4A-SCI-MARGIN-A3` | `article_values` | 0.04 m |
| `P4A-SH-A20-1K-V100` | `article_values` | 59.9 % |
| `P4A-SH-A3-1K` | `article_values` | 1.0 % |
| `P4A-SH-A3-1K-C100` | `article_values` | 0.9 % |
| `P4A-SH-A3-1K-NOERR` | `article_values` | 1.2 % |
| `P4A-SH-A3-1K-PT` | `article_values` | 22.5 % |
| `P4A-SH-A3-1K-V100` | `article_values` | 59.9 % |
| `P4A-SH-A3-3K` | `article_values` | 7.1 % |
| `P4A-SH-A3-3K-H30` | `article_values` | 3.1 % |
| `P4A-SH-A6-1K` | `article_values` | 0.3 % |
| `P4A-SH-A6-1K-PT` | `article_values` | 0.5 % |
| `P4A-SH-A6-3K` | `article_values` | 1.3 % |
| `P4A-SH-B12-3K` | `article_values` | 0.7 % |
| `P4A-SH-B20-1K-V100` | `article_values` | 62.3 % |
| `P4A-SH-B3-1K` | `article_values` | 15.1 % |
| `P4A-SH-B3-1K-C100` | `article_values` | 12.6 % |
| `P4A-SH-B3-1K-ER0` | `article_values` | 18.0 % |
| `P4A-SH-B3-1K-NOERR` | `article_values` | 18.9 % |
| `P4A-SH-B3-1K-PT` | `article_values` | 28.5 % |
| `P4A-SH-B3-1K-ST09` | `article_values` | 13.0 % |
| `P4A-SH-B3-1K-V100` | `article_values` | 75.8 % |
| `P4A-SH-B3-3K` | `article_values` | 28.4 % |
| `P4A-SH-B6-1K` | `article_values` | 0.2 % |
| `P4A-SH-B6-1K-PT` | `article_values` | 0.3 % |
| `P4A-SH-B6-2K` | `article_values` | 13.9 % |
| `P4A-SH-B6-3K` | `article_values` | 21.9 % |
| `P4A-SH-B6-3K-H30` | `article_values` | 15.3 % |
| `P4A-SH-CAND-MAX-3` | `article_values` | 99.2 % |
| `P4A-SH-CAND-MAX-6` | `article_values` | 98.8 % |
| `P4A-SH-CAND-MED-3` | `article_values` | 25.9 % |
| `P4A-SH-CAND-MED-6` | `article_values` | 3.7 % |
| `P4A-SHELTER-A3` | `article_values` | 18 |
| `P4A-SHELTER-A3-NEAREST` | `article_values` | 1,016 m |
| `P4A-SHELTER-B3` | `article_values` | 258 |
| `P4A-SHELTER-B6` | `article_values` | 92 |
| `P4A-SHELTER-B6-1K` | `article_values` | three |
| `P4A-SHELTER-B6-LINK` | `article_values` | 70 |
| `P4A-SIT-BEST-ROUTE` | `siting_values` | 929 m |
| `P4A-SIT-H17` | `siting_values` | partly |
| `P4A-SIT-H18` | `siting_values` | not testable |
| `P4A-SIT-LANDINGS-ALL` | `siting_values` | 24 |
| `P4A-SIT-N-1K-ROUTE` | `siting_values` | 71 |
| `P4A-SIT-N-READINGS` | `siting_values` | three |
| `P4A-SIT-N-ROUTED` | `siting_values` | 296 |
| `P4A-SIT-NEAREST-12-ROUTE` | `siting_values` | 2,670 m |
| `P4A-SIT-NEAREST-6-ROUTE` | `siting_values` | 2,299 m |
| `P4A-SIT-NEAREST-6-STRAIGHT` | `siting_values` | 2,119 m |
| `P4A-SIT-ROUTE-CHECK-N` | `siting_values` | 50 |
| `P4A-SIT-ROUTE-RATIO-MAX` | `siting_values` | 1.42 |
| `P4A-SIT-ROUTE-RATIO-MED` | `siting_values` | 1.10 |
| `P4A-SIT-USED-3` | `siting_values` | 2,496 m |
| `P4A-SIT-USED-6` | `siting_values` | 2,727 m |
| `P4A-SIT-USED-K` | `siting_values` | 14 |
| `P4A-SIT-USED-K1` | `siting_values` | six |
| `P4A-SITES-NOPATH-A3` | `article_values` | one |
| `P4A-SITES-NOPATH-B3` | `article_values` | five |
| `P4A-SITES-NOPATH-B6` | `article_values` | three |
| `P4A-SO-CUT-B3` | `article_values` | 0.08 percentage points |
| `P4A-SPEEDS` | `article_values` | 10 to 2,380 m/s |
| `P4A-STANDOFF` | `article_values` | 8 m |
| `P4A-START-ALT` | `article_values` | 0.9 m |
| `P4A-STATION` | `article_values` | 5 m |
| `P4A-TERR-ERR` | `article_values` | 0.5 m |
| `P4A-TILE-KM` | `article_values` | 16 km |
| `P4A-V-FAST-LO` | `article_values` | 100 m/s |
| `P4A-V-MAX` | `article_values` | 2,380 m/s |
| `P4A-V-MIN` | `article_values` | 10 m/s |
| `P4A-V-SLOW` | `article_values` | 0.5 m/s |
| `P4A-V-TOP-HI` | `article_values` | 2,500 m/s |
| `P4A-V-TOP-LO` | `article_values` | 800 m/s |
| `P4A-WALL-N` | `article_values` | 40 |
| `P4A-WALL-N-WALLS` | `article_values` | three |
| `P4A-WALLMAP-N` | `article_values` | nine |
| `P4A-WALLMAP-OK-N` | `article_values` | six |
| `P4A-WALLMAP-SHORT-HI` | `article_values` | 1.5 |
| `P4A-WALLMAP-SHORT-LO` | `article_values` | 1.0 |
| `P4A-WALLMAP-SHORT-N` | `article_values` | three |
| `P4A-WATCH-B3` | `article_values` | 130 |
| `P4A-WATCH-B3-BODY` | `article_values` | 503 |
| `P4A-WATCH-B3-BODY-CONE` | `article_values` | 501 |
| `P4A-WATCH-B3-BODY-LINK` | `article_values` | 258 |
| `P4A-WATCH-B3-BODY-NEAREST` | `article_values` | 297 m |
| `P4A-WATCH-B3-LINK` | `article_values` | 81 |
| `P4A-WATCH-B3-NEAREST` | `article_values` | 542 m |
| `P4A-WATCH-CELLS` | `article_values` | 7,824 |
| `P4A-WATCH-NOPATH-A6` | `article_values` | 25 |
| `P4A-WATCH-NOPATH-B3` | `article_values` | 1,185 |
| `P4A-WATCH-NOPATH-B6` | `article_values` | 19 |

## Tables

Every `<!-- TABLE:name -->` marker is replaced by a table that `paper/p4/report_p4.py` writes from the results files (the wall example is written by `build_p4.py` from constants). Tables typed in the parts hold literature values with their citations, or placeholders.
