# P4 placeholders (draft 0, 4 Dec 2026; written before E60, E61 and E62 have run)

`build_p4.py` fills every `{{P4-...}}` in `part1`-`part5` and fails on any unfilled placeholder, on any nan/inf, and on
a placeholder in the parts that is not listed here. There are no key families in P4: every key is listed below by name.

**Stage.** No experiment of this paper has run. While none of the three results files exists the build passes with
`python paper/p4/build_p4.py --no-pdf`, prints every result key as a visible `[[PENDING ...]]` marker and reports
"N pending". When a results file lands, every key that reads it stops the build ("LANDED, composer not written") until
its composing function has been written in `build_p4.py` against the file's schema; `--allow-pending` then builds a
draft. `--strict` refuses pending keys at any stage. A pending key is never written to `values.json`.

**What is typed and what is a placeholder.** Results of this study are always placeholders. The one result of our
earlier work that the paper quotes is a placeholder read from its results file. Arithmetic on stated constants is a
placeholder computed by the build. Numbers and quotations from the literature, the registered conditions (bands,
speeds, heights, the landing circle, the terrain error, the stand-off, the range limit) and the registered hypotheses
are typed, with their citation; the build checks the quoted sentences against `paper/atc/PREREG7.md`.

**Results files (names from `.team/PLAN-phase7.md` section 5; no key is fixed yet).**
- E60 = `results/E60_ejecta_shadow.json` (the map, its checks, watch points, the radio check).
- E61 = `results/E61_pad_siting.json` (candidates, H17, the MB-2 engine runs, H18).
- E62 = `results/E62_closures.json` (the two closure rules in MB-1 and per phase, H19).
- E20 = `results/E20_fit.json` (exists; written by `experiments/phase3/fit_law.py`).

Where a row says **key to be fixed by BACKEND**, the file's schema does not exist yet. The column "What the build will
need" says what the composing function has to find; BACKEND is free to name the keys, and this table is then updated
with them. The pre-registration lets BACKEND add a dated "Definitions" block that fixes names of counters and file
keys before the first run; it may not change a bar.

## 1. Filled now

| Key | Source | Format |
|---|---|---|
| P4-E20-PCT-PER-KM | E20 `pooled.log_delay_prio1_mean_h.coef.standoff.coef`, as 100 (exp(b) - 1) | percent, 1 decimal, signed |
| P4-E20-CI | E20 `pooled.log_delay_prio1_mean_h.coef.standoff.ci95`, each bound as 100 (exp(b) - 1) | [lo, hi] percent, signed |
| P4-E20-N-ROWS | E20 `pooled.log_delay_prio1_mean_h.n` (rows of the fit; one row is one simulated year) | count |
| P4-REFERENCES | `paper/p4/NOTES.md`, entries `[n]`; each must carry a reading status | list |
| P4-REF-N-OTHERS, P4-REF-N-THIN | counted from the same entries: those that are not `Own work`; of these, those with `Abstract only` or `Title only` | count |

Checks on these: the coefficient and the lower bound are positive; the file's design block says the response is
ln(delay) and that 100 (exp(b) - 1) is percent per unit of the pad standoff in km.

## 2. Calculated by the build (not results)

| Key | Calculation | Format |
|---|---|---|
| P4-G-MOON | constant 1.62 m/s^2 (Anderson et al. 2026, p. 6, as note 11 section 11.1 records it) | 2 decimals |
| P4-R-MOON-KM | constant 1,737.4 km; checked equal to `MOON_RADIUS_M` of `lunarsim/terrain.py` | km, 1 decimal |
| P4-CALC-DROP-1KM, P4-CALC-DROP-3KM | s^2 / 2R at s = 1,000 m and 3,000 m | m |
| P4-CALC-EDGE-3DEG, P4-CALC-EDGE-1DEG | 0.5 m / tan(3 deg), 0.5 m / tan(1 deg) | m |
| P4-CALC-RANGE-100-3DEG, P4-CALC-RANGE-400-3DEG, P4-CALC-RANGE-1000-3DEG | v^2 sin(2 x 3 deg) / g on a plane at 100, 400 and 1,000 m/s | m; km |
| P4-CALC-V-CIRCULAR | sqrt(g R) | km/s |
| P4-CALC-CONE-6DEG-1KM | 1,000 m x tan(6 deg) + (1,000 m)^2 / 2R | m |
| P4-WALL-H, P4-WALL-D | the wall of the example: 10 m at 200 m (Assumed, an illustration) | m |
| TABLE:wall_example (Table 3) | equations (5), (6), (7) of Section 3.1 for that wall, bands 0-3, 0-6, 0-12, 0-20 degrees, asset 2 m | table |

Checks on these: the wall's shadow shortens as the band widens; the closed form exceeds H / tan(theta); the closed form
agrees with a direct search over 400 speeds and 200 angles to within 1 % of the wall distance in every band; the
bounding speed of the example lies inside 10 to 2,380 m/s; 0.5 m / tan(3 deg) is 9.5 m to one decimal.

## 3. Pending: results of E60 (`results/E60_ejecta_shadow.json`)

| Key | Where | What the build will need | File and key |
|---|---|---|---|
| P4-KP-WATCH | key points | the H23 verdict | E60; key to be fixed by BACKEND |
| P4-ABS-E60-CLAUSE | abstract | the four checks (pass or fail) and the share of ground with no direct path within 1,000 m, per band | E60; key to be fixed by BACKEND |
| P4-N-FIXED-ASSETS | 3.5 | the number of fixed assets of the scenario, with their names | E60 design block; key to be fixed by BACKEND |
| P4-DEFINITIONS-SENTENCE | 3.2 | the date and content of BACKEND's Definitions block: start height, eroded radius, the grid of azimuths, angles and speeds, how the stand-off is measured, antenna heights, tolerances of the checks | E60 design block; key to be fixed by BACKEND |
| P4-E60-CHECK-PLANE | 5.1 | per band: the number of places within the range limit given the state on a plane | E60 checks; key to be fixed by BACKEND |
| P4-E60-CHECK-WALL | 5.1 | per band and asset height: the map's shadow edge and equation (5), the difference in metres and cells, the tolerance | E60 checks; key to be fixed by BACKEND |
| P4-E60-CHECK-BOWL | 5.1 | the smallest depth-to-diameter ratio with a shielded zone for a 1 m object at 0-20 degrees; the one crater case of Anderson et al.; tolerances | E60 checks; key to be fixed by BACKEND |
| P4-E60-CHECK-LUNEXT | 5.1 | the case 1 km/s at 3 degrees: blocked directions inside the tile, share of paths leaving the tile, the words of the comparison | E60 checks; key to be fixed by BACKEND |
| P4-E60-MAP-SENTENCE | 5.2 | per baseline pad, band and asset height: share of ground with no direct path within 200, 1,000, 2,000, 3,000 m; fixed assets with a direct path | E60; key to be fixed by BACKEND |
| P4-E60-ERROR-SENTENCE | 5.2 | the same shares without the landing circle, without the terrain error and without the stand-off; with the 100 m circle; the range-limit sweep | E60; key to be fixed by BACKEND |
| P4-H23-VERDICT-SENTENCE | 5.2 | per baseline pad: the number of watch points within 1,000 m, the nearest, how many lie above the launch cone | E60; key to be fixed by BACKEND |
| P4-E60-RADIO-SENTENCE | 5.2 | shelter points and watch points, and of each the number with a line-of-sight link to the base; antenna heights | E60; key to be fixed by BACKEND |
| TABLE:E60_checks (Table 4) | 5.1 | one row per check | E60 checks; key to be fixed by BACKEND |
| TABLE:E60_area (Table 5) | 5.2 | band x asset height x distance, for both landing circles | E60; key to be fixed by BACKEND |
| TABLE:E60_watch (Table 6) | 5.2 | per baseline pad: watch points, shelter points, radio link | E60; key to be fixed by BACKEND |

## 4. Pending: results of E61 (`results/E61_pad_siting.json`)

| Key | Where | What the build will need | File and key |
|---|---|---|---|
| P4-KP-SHIELD | key points | the H17 verdict per band | E61; key to be fixed by BACKEND |
| P4-KP-SITING | key points | the H18 verdict, or "not testable" | E61; key to be fixed by BACKEND |
| P4-ABS-E61-CLAUSE | abstract | H17 per band with the nearest qualifying pad's haul; H18 with the paired relative difference and interval | E61; key to be fixed by BACKEND |
| P4-PLAIN-RESULT | plain-language summary | the same two findings, for the wording of two plain sentences | E61 (and E62 for the closures); key to be fixed by BACKEND |
| P4-N-CANDIDATES | 3.5 | the number of grid posts within 3,000 m that pass the slope and roughness limits, with the limits used | E61 design block; key to be fixed by BACKEND |
| P4-H17-VERDICT-SENTENCE | 5.3 | per band and asset height: whether a candidate within 1,000 m haul leaves every fixed asset with no direct path; if none, the berm height per fixed asset | E61; key to be fixed by BACKEND |
| P4-E61-SITING-SENTENCE | 5.3 | qualifying candidates by haul-distance band and launch band; the nearest; the trade-off front | E61; key to be fixed by BACKEND |
| P4-H18-VERDICT-SENTENCE | 5.3 | MB-2, per layout: mean delay of urgent cargo, km, energy; the paired relative difference with its 95 % interval; n seeds | E61; key to be fixed by BACKEND |
| P4-E61-BERM-SENTENCE | 5.3 | the haul and the simulated delay with pads at the separation NASA's berm layout prints (a description, not a test) | E61; key to be fixed by BACKEND |
| P4-E61-USEDUP-SENTENCE | 5.3 | the count of qualifying candidates per band, for comparison with 21, 24 and 28 landings | E61; key to be fixed by BACKEND |
| TABLE:E61_candidates (Table 7) | 5.3 | haul-distance band x launch band x asset height: number of qualifying candidates | E61; key to be fixed by BACKEND |
| TABLE:E61_engine (Table 8) | 5.3 | per pad layout: haul, delay, paired difference with interval, km, energy, n | E61; key to be fixed by BACKEND |

## 5. Pending: results of E62 (`results/E62_closures.json`)

| Key | Where | What the build will need | File and key |
|---|---|---|---|
| P4-KP-CLOSURES | key points | the H19 verdict | E62; key to be fixed by BACKEND |
| P4-ABS-E62-CLAUSE | abstract | H19 clause by clause | E62; key to be fixed by BACKEND |
| P4-INTRO-RESULTS | introduction | everything the results paragraph states: the checks, the shares, H17, H18, H19, H23 | E60, E61 and E62 (the key is pending on E62, the last to land); key to be fixed by BACKEND |
| P4-R5-T-DEFAULT | 3.4 | the engine's default closure window T, as run | E62 design block; key to be fixed by BACKEND |
| P4-N-SEEDS | 4.2 | seeds per cell as run, in E61 and E62 | E62 (and E61) design block; key to be fixed by BACKEND |
| P4-H19-VERDICT-SENTENCE | 5.4 | MB-1: (a) the TOST on the mean delay of urgent cargo with the 5 % margin; (b) the paired difference in road-hours closed with its interval; (c) vehicle-steps with a direct path under each rule, per seed | E62; key to be fixed by BACKEND |
| P4-E62-COST-SENTENCE | 5.4 | per rule and phase: road-hours closed, vehicle-hours sheltering, mean delay of urgent cargo, deliveries | E62; key to be fixed by BACKEND |
| P4-E62-SWEEP-SENTENCE | 5.4 | the radius rule at 200 m and 2,000 m; the sweep of the closing times | E62; key to be fixed by BACKEND |
| P4-AGAINST-SENTENCE | 6 | which of the three registered outcomes that count against the method occurred | E60, E61 and E62 (pending on E62); key to be fixed by BACKEND |
| P4-PTA-STATUS-SENTENCE | 8 | the verdict of H17, H18, H19, H23 and of the four checks | E60, E61 and E62 (pending on E62); key to be fixed by BACKEND |
| P4-CONCLUSION | 9 | the whole conclusion, 150 to 250 words, composed from the verdicts | E60, E61 and E62 (pending on E62); key to be fixed by BACKEND |
| TABLE:E62_closures (Table 9) | 5.4 | rule x phase: road-hours closed, vehicle-hours sheltering, vehicle-steps with a direct path, delay, deliveries, paired differences, n | E62; key to be fixed by BACKEND |

## 6. Rules for the composing functions (when the files land)

- Direction words ("lower", "equal within", "no") are chosen from the numbers; each fixed phrase in the parts that
  asserts a direction gets a `check(...)` against the data, as in `build_p3.py`.
- A figure from the engine is called simulated; a figure from the map is called calculated. The state is "no direct
  path". No sentence says that a place is safe; the build refuses it.
- Each launch band is reported on its own, the 0 to 3 degree band first. H17 is decided in the 0 to 6 degree band.
- H18 prints "not testable" if H17 is not supported at 0 to 6 degrees.
- The abstract must hold 250 to 300 words with the three clauses in; its fixed text is counted by the build now.
- The rows of Table 10 marked "To be tested" are static text in `part5_back.html` today; when the results exist they
  move into the build (as Table 18 of P3 did) so that each status is written from the files.
