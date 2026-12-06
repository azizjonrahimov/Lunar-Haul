# Changelog

All results are simulation, replay or calculation on assumed inputs. Nothing is measured on lunar or flight hardware.

## Phase 7 in progress: the Moon Base reading, a rebuilt site, a site finder (5 December 2026, not yet deployed)

Work on the branch `phase7-moon-base`. Nothing here is on the public site until it is merged.

### Reading
- NASA's Moon Base plan of 24 March 2026 and the sources around it were read and registered: 13 research notes and seven registers listing 4,429 resources as read in full, read in part or failed (`research_notes/Moon Base/`). Google Scholar refused automated access on every attempt; the literature rests on other indexes and many papers were read from the abstract.
- **A claim we would have made was wrong.** Terrain shielding of landing ejecta is not new: it has been computed on lunar terrain (Batcheldor and Mantovani 2023; Anderson, Saxena and Metzger 2026), NASA Kennedy has an internal tool for it and a base layout built on berms (2026), and NASA's 2022 policy analysis names natural features. The fourth paper is planned around what we did not find in print: an open map with asset heights and landing error, a closure rule in time and its cost to traffic, pad siting against haul, and places to watch a landing from.
- **NASA has a project for the message layer our protocol addresses** (LuCCI, with baselined requirements that are not public). Papers P1 and P3 no longer say no standard exists there.

### Papers
- P1, P2 and P3: the Moon Base framing, the prior work found in the reading with each source's reading status, a section on where our scenarios differ from NASA's 2026 plan, and a source audit. No value changed. PDFs rebuilt on 5 December.
- **P4 is written as an article**: "How Much Does Terrain Shield a Moon Base from Landing Ejecta?" The answer it reports is "little". Of its four registered expectations one came out "partly", two "not supported" and one "not testable", and the abstract says so. An internal referee read gave 29 findings (2 must-fix); all were accepted and applied (`reports/referee_phase7_p4.md`), and the revised article is 29 pages with 14 figures and 8 tables.
- **The P4 report was refereed** by a fresh internal reader (`reports/referee_phase7_p4_report.md`): no verdict and no number of the map was wrong; 23 findings (3 must-fix), all accepted and applied, in the article too where the same sentence stood. The main ones: two corrections of the third proposition needed a range condition that the code enforces and the text did not state; two sentences of the plain-language summary held in the 0-6 degree band only; the proof of the second proposition had a gap; and four choices were not labelled with when they were made, among them the number of touchdown points of the map, which was set after a convergence run that showed the headline shares (recorded in `paper/atc/PREREG7.md` section 20).
- **Source audit of P4** (`paper/p4/SOURCE_AUDIT.md`, both editions): 279 cited statements, 213 quotations and all 59 reference entries checked against the research notes. No typed number from the literature was wrong and no quotation had a word changed; eight statements were corrected (an attribution to the wrong one of two studies, a 2023 sentence of NASA's printed as current, a claim about built berms stronger than its source, a habitat-siting study that is about power sites) and 34 citations gained their page or slide. One correction of fact reaches the pre-registration: it said NASA's text does not say whether the 50 m and 100 m landing circles are radii; the policy analysis does say radius (PREREG7 section 20, item 5). Nothing was run differently.
- **The stored E50 and E54 results are re-stamped** for the code that holds the lost-link return and the scenario hook. All sixteen reproduction checks are equal at that code, the fleet at eight times included (it ran in six stages with a peak of 460 MB once the memory gate was lowered from our own 1.5 GB to 0.9 GB with a watchdog). The stamp moved the code field in twenty run families and in seventeen fields of fourteen results files; no stored value moved. A first attempt stopped on a bug in the tool before it wrote anything; the tool was fixed and the whole stamp rehearsed on a copy before it ran.
- **The lost-link control run in the engine is rerun at the stamped code** (`results/E54_lost_link_engine.json`, quoted by the P2 and P3 articles; it was not one of the sixteen checks). All 30 seeds: every stored value equals the run of 4 December (15,266 values compared); the file differs in its two code fields, its date and its compute fields only.
- **The held-out agreement of the learned bid is rerun at the stamped code** (90 runs). Every run equals its cell's stored outcome run and equals the run of 4 December to the last digit; the recording run now equals the outcome run in 30 of 30 seeds for each bid (0 of 30 before, when a lost dispatcher wake-up made them differ). Agreement with the teacher at 30 % load: hand rule 0.8840 as before, network 0.8633 (0.8638 before), linear 0.7072 (0.7028 before). No outcome value moved.
- **The safe-return rule (E65, hypothesis H22) is not supported.** A rule that refuses any job that might end after dark, on a safe estimate, wraps the marketplace on scenarios built from NASA's numbers (definitions in PREREG7 section 21, before any run). First phase: not testable, the rule refused no job. Second phase: one stranding remains and the cost in the delay of urgent cargo is +1.8 % with an interval of -0.1 to +6.6 %, against a bound of 5 %. Third phase: one stranding remains. Every stranding left is a job with a 24 h repair, which the rule does not allow for; over 1,000 further seeds (a description) it removes all 8 strandings without a repair and none of the 17 with one. Allowing for a repair removes them all at 24 to 53 % more delay. The marketplace already had a simple night check that prevents the same strandings at no visible cost, which the stored ablation shows. A stranding here is one night's delay; nothing is lost.
- **Verification of the Phase 7 experiments** (`results/vv_phase7.json`): 54 rows, 53 pass and one does not (45 and 44 before the nine rows of E65). The one is the wall check on single rays in its three longest cases (a 10 m wall at 200 m in the 0-3 degree band): the far edge of the region with no direct path is 5.49 m from the closed form at worst, against a tolerance of one station, 5 m. An earlier version of the file had 44 rows that all passed, because the wall row left those three cases out under a limit set after E60's result was known; a referee read of the P4 report found it, and the row now says what it covers.
- **P4 has its extended technical report** (82 pages, 42 tables, the article's 14 figures, 59 references; `paper/p4/terrain_and_landing_ejecta_p4.pdf`): the full survey of prior work, the model with three propositions and their proofs, the registered sentences quoted and checked against the pre-registration, every cell of E60 to E62 with both counts of vehicle-steps, and the checks, one of which does not pass and is reported so. It rewrites the draft made before the experiments; the old title and its premise are gone. The table of pairs sharpens one result: against the 1 km circle the terrain rule's delay is equal within 5 % in the first-phase scenario at the baseline window and at twice it, not shown at half of it, and it is 6 to 9 % slower in the second-phase scenario at all three windows.
- **Each paper gets an article edition** of 25 to 30 pages, with 10 to 14 figures drawn from the results files, at most 8 tables and 40 to 60 references (`paper/ARTICLE_FORMAT.md`); the long text stays as the extended technical report. Done: P1 (28 pages, 13 figures, 53 references), P2 (29 pages, 13 figures, 56 references) and P3 (30 pages, 14 figures, 59 references, with the Moon Base runs). P4 waits for its experiments and is reframed: the ejecta map shows the terrain shelters very little, so its old title is dropped. No value changed; the build refuses a number that does not come from a results file.
- The pre-registration for this phase (`paper/atc/PREREG7.md`) was written before any run and revised, with dates, before any hypothesis test: launch-angle bands, speeds, asset heights, the landing circle, the terrain's own error and a stand-off are fixed; a place behind terrain is described as having "no direct path", not as safe.
- After an internal read of the three articles against each other: P1 now reports the re-run on NASA's numbers (it said the re-run was not in the paper) and says which protocol version its radio-traffic figures are for; P3 has two caveats back that had been cut for length (the whole-fleet dispatch call above one second; ledger bundles that expire during the Earth outage).

### New results
- **Lost link in the engine** (a control run named by the referees): returning only on an unexpected loss of link costs +0.22 h of mean delay (interval -0.03 to +0.68); returning on every loss costs +3.47 h. The near-zero count of the first rule is partly a property of the engine, which places only road waits on a route.
- **South-pole site atlas (E67, descriptive)**: flat ground, long-term sunlight and Earth view for five published points and NASA's regions, with 40,000 weighting scenarios and twelve checks. Seven checks pass and five fail; the failures are kept. Our values equal the published reference tool's (Duyar 2026) for sunlight and Earth view to 0.1 point. At ridge-top points the hours of sunlight depend on the height above ground (our base: 65 % at ground level, 91 % at 2 m).
- **Whole-Moon site atlas (E68, descriptive)**: with flat ground, sunlight and Earth view alone, flat near-side plains score highest (44 landings tie), not the poles; with permanently shadowed regions nearby as a fourth criterion the south-pole points lead. Slopes come from 474 m pixels and are understated. Eight of eleven checks pass.
- **Moon Base scenario pack** (2028, 2031, 2035) built from NASA's numbers, every value flagged as NASA's, inferred or assumed.
- **Landing ejecta on the terrain (E60)**: the registered rules give "partly" for H17 (a pad that leaves every base asset without a direct path exists only in the 0 to 3 degree band) and "not supported" for H23 (no place within 1 km sees the pad and has no direct path). Within 1 km of the two baseline pads, 1.0 % and 15.1 % of the ground has no direct path at 0 to 3 degrees, and 0.3 % and 0.2 % at 0 to 6 degrees. At one baseline pad a closure drawn from the spray (0 to 6 degree band) closes 59.0 km of road against 36.7 km for the 1 km circle; this is the site's data file, and the registered closure comparison (E62) is not run. A place behind terrain is "no direct path", not "safe".
- **Skyline network (E69)**: a small network that corrects the skyline of 800 m terrain cuts the mean skyline error by 36.6 % against the coarse terrain alone (lower in all five folds; H24 supported), and reproduces the share of time with Sun and Earth both up within 5 points at 98 % of held-out points (H25 supported). At the seven named places it is no better than the coarse terrain (0.71 against 0.66 degrees; H26, which predicted this, supported).
- **Dispatch rules and fleet size on NASA's numbers (E63, E64; 30 seeds)**: sharing rovers between owners beats each owner working alone in all three phases, so the registered hypothesis H20 comes out "partly" (its clause that 2028 would show no difference failed: the marketplace is 23 % faster there). **Against our own marketplace: random allocation is as fast or faster** (+1.9 h, -0.4 h and +1.5 h for the marketplace in 2028, 2031 and 2035; the first and third intervals exclude zero). The rovers are idle more than 99 % of the year, so a queue almost never forms; switching off one part of the marketplace at a time (a description added after the results) explains about a quarter of the gap in 2028 and the rest is unexplained. H21 is supported: four haulers of 2,000 kg keep up with the 2035 cargo; four of 1,500 kg fail once the cargo too heavy for them is counted. With nothing left unhauled, 2028 needs one hauler, 2031 one of 2,000 kg, 2035 two of 2,000 kg. No radio, road closures or darkness rule in these runs.
- **Pad siting with route distance (E61)**: H17 stays "partly" and H18 is not testable by its registered rule. One candidate pad within 1,000 m by route leaves every base asset without a direct path, in the 0 to 3 degree band only (929 m), and it serves one lander that stays; at 0 to 6 degrees the nearest such pad is 2,299 m away. Two descriptions were added after the results and are labelled so: with the registered 50 m landing circle a berm must be 17.25 m and 11.5 m high at the two 1 km pads for no direct path at 0 to 6 degrees, and 1.25 to 1.75 m with a landing at the pad centre, so the landing circle sets the berm; in the engine, pads at 2 km cost +3.47 h of urgent delay against 1 km and pads at 0.5 km save 1.19 h. "No direct path" is geometry: slow lofted dust and returning fast particles are not modelled.
- **Closures drawn from the terrain against the 1 km circle (E62; 30 seeds)**: the registered hypothesis H19 is not supported; one clause of three holds. In the first-phase scenario, where the hypothesis is read, the delay of urgent cargo is equal within 5 % (+0.6 %, 90 % interval -0.9 to +2.6 %); in the second-phase scenario the terrain rule is about 6 % slower. The terrain rule closes about twice the road of the circle (1,094 against 528 km h), which the pre-registration said in advance might happen. Vehicles stand at places a direct path reaches during landing windows in every seed under both rules: 7.8 a run under the terrain rule, 173.0 under the circle. An internal referee found that the 7.8 leaves out vehicles the rule parks at a site that is open only because it lies beyond the map's 3 km range; a second count, registered as a description before it was computed (PREREG7 section 19), judges every fixed site by the map's own state and gives 17.4 against 173.0, about ten times fewer. A description beside the test: most of that fall comes from the procedure (vehicles leave before the window opens and do not drive through it), not from the terrain. The rule lives in a tool on hooks the engine has; the engine itself is unchanged.
- **A limit of our own landing rule, found on the way**: as the logistics model has run it since Phase 5, the evacuation starts when the window opens, so vehicles drive inside the closed radius during the window. P2's article now says so.

### Site
- Rebuilt for a reader of twelve: 17 pages named for what they do, each at most about three screens, a Simple and a Details depth, a glossary, one plain sentence on every page saying the numbers come from simulation. The provenance chips are gone; each number keeps its source in a note.
- The Site Finder shows a full year at any picked spot (share of the year with Sun and with Earth in view, the longest dark spell, twelve monthly hour bars, and the When step), with a sentence on the card saying that on sharp ridge tops the guess missed the Sun's share by more than ten points.
- New pages: the Base Site Finder (whole Moon and both poles), The Moon Base (NASA's plan in plain words), Landing Safety (a frame on a marked sketch; not to be deployed before the real map replaces it).
- The default look is light; 3D scenes on Home and the Systems pages. Frame rates were measured only on software graphics.
- A data file of the Sun's and the Earth's directions for every hour of twelve lunar months (180 kB), so the Site Finder can show a full year at a picked spot.

### Known gaps
- P4's referee was internal: the three propositions were read line by line and checked by brute force, but by no reader outside the project. Its source audit (`paper/p4/SOURCE_AUDIT.md`) checked the text against our research notes, not against the sources themselves, and leaves ten rows open (pages, initials and two unsourced values).
- NASA's ninth candidate region (behind a captcha) is missing from the site atlas; three published site positions could not be confirmed at their primary source and are labelled so.
- The project has two road sets (the dispatch study's road list and the routes on the terrain); times in the dispatch study come from the list.
- The version 3 paper's siting cost applied an assumed line-of-sight shield to an impact law that describes fast dust returning from any direction, which terrain does not stop; P4 does not reuse it.
- The 5 m terrain tile is PGDA product 78; the four files that credited it as product 90 are corrected (the pre-registration keeps its original line with a note).

## Four more control runs named by the referees (15 November 2026)

Control runs B-117 f, g, j1 and j3, run after the results were known and labelled as controls, not pre-registered tests. Each wrote a new results file; no existing value and no pre-registered decision changed.

### Changed text
- **Value of time (P3, f)**: E46 rerun with the value of time multiplied by 0.2, 0.5, 2 and 5 (30 seeds; factor 1 reproduces E46). H5's third clause holds at every factor in both cost splits. The efficiency loss against the oracle depends strongly on the value of time: below zero at 0.2, 13 % and 36 % at the scenario's value, 101 % and 223 % at five times. The payment rules, and with them H5's first two clauses, were not run at other values.
- **Is the error inside the bound? (P2, g)**: with ranging, a vehicle's error was inside its own 95 % bound in 97 to 98 % of driving steps, at least 96 % in every seed. With dead reckoning alone it was 96.7 % on average, 76 % in one seed. In the margin runs the bound filed from the perfect-position run covered 99.4 % of the layered run's steps, so the overlaps that remain are not explained by a bound that is too small. P2 had said they might be.
- **Ranging inputs near the base (P2, P3, j1)**: swept on 30 seeds (was 6). The number of beacons in line of sight decides: 4.28 m with two or more, 21.6 m with one, 69 m with none. A beacon survey error of 1 m holds the 5 m budget in 16 of 30 seeds, and there the bound covers 94.5 % of steps, which is not traced.
- **Clocks at four times the fleet (P2, P3, j3)**: H11's rule is met at the same resync intervals (10 s to 6 h), 10 seeds. A daily resync gives 5 conflicts in 2 of 10 seeds on the lunar time scale (1 in 1 of 30 at today's fleet).

### Known gaps
- Control run e2 (the lost-link return driven in the engine) and the fix for the lost dispatcher wake-up in the learned-bid recording run are drafted and will land separately, with a re-stamp of the E50 and E54 families after reproduction checks.

## Control runs named by the referees (15 November 2026)

Seven of the control runs the referees asked for (B-117 a, b, c, d, e1, h, j2) and a rerun of the learned-bid evaluation on the right engine. All were run after the results were known and are labelled as controls, not pre-registered tests. No pre-registered decision changed.

### Changed results and text
- **Learned bids (P1)**: the 12 November rerun of the learned-bid evaluation ran without the dispatch fixed point (PREREG change 5), which is opt-in and was never switched on for it; P1 called it the corrected engine. Rerun on the fixed point: linear minus hand -2.32 h at 30 % load (was -2.49 h) and -31.5 h at 60 % (was -30.3 h). The check that other cargo does not pay for the gain now comes out clean at 30 % load; on the engine without the fixed point it did not. The bids were trained without the fixed point and not retrained.
- **What the linear bid learned (P1)**: its whole gain over the hand rule is the slack weight. A hand rule tuned with the same search budget beat the linear bids at 30 % load and cut their lead at 60 %, where the linear bids stay ahead by 12.8 h.
- **The auction's lead (P1)**: with the auction's own return move, the marketplace matched the auction (difference +0.01 h, -0.98 to 0.96); the auction's 0.84 h point lead is the return move.
- **Auction depth (P1)**: most of the depth penalty is there without message loss; the part due to loss is significant only at depth 5 and loss 0.40.
- **Short retry budget (P2)**: 3 tries every 20 s, run on the replay, lost 6.7 % of grants at loss 0.25. P2 had given 1.6 % by arithmetic, which assumed a path at every try; the contact plan's 60 s steps put the three tries in one step.
- **Moon-Mars conflict gap (P2, exploratory)**: one road segment holds 96 to 97 % of conflicts; fewer conflicts arise while a pair waits for Earth; the higher rate per traversal on Mars is not traced.
- **Sweeps (P3)**: H14's first clause holds at 10 of 12 retry budgets; H12 holds in all 17 map settings.
- **Site**: the /results/ P1 card reads the fixed-point evaluation.

### Known gaps
- Control runs g, j1, j3, e2 and f are still running and will land separately.
- On the fixed point, the learned-bid evaluation's recording run loses a dispatcher wake-up (cause found in `lunarsim/atc/learned.py`, fix not applied); outcomes come from runs without recording, and the agreement figures come from the recording runs.

## Phase 6 corrections after a code review (14 November 2026)

A code review of the Phase 6 work found defects in the positioning model, the delay-aware safety count and the lost-link accounts. The affected experiments were rerun; the earlier values are kept in each results file under a `superseded_…` block with the reason.

### Changed results
- **Position without GPS (E50)** was regenerated at 1x (30 seeds), 4x (10) and 8x (5) the fleet after a fix to the positioning model. Every H9, H10, H14 and H15a decision is as it was; H10 as a whole is still not supported. Dead-reckoning error p95 is 610 / 883 / 988 m (was 643 / 793 / 906 m). With the layered margin the violation count rises with the fleet: 0, 2.3 and 3.6 a month.
- **Uphill keep-distance (E45)**: with a 1 s actuation delay the R1 breach is now counted against the delayed command. The rate is 0 in all 16 delay cells under both rules (five were 0.05 % to 15 %). With the slope term, a gap up to 0.14 m inside the margin remains in two Mars cells; its cause is not known.
- **Lost link (E54)**: an Earth ledger whose 14-day life ends exactly when the 31-day window ends is counted expired, not censored: 300 expired and 390 censored (was 270 and 420); 690 undelivered either way. Awards, grants, reports, age of information and H14 did not move.
- **Stored encounter parts (E44)** whose deadlock flag was stale were regenerated (40 batches, 70,000 rows): 14,071 rows with a random fuzzer go from set to unset, none the other way, and no published value changes.

### Fixed
- Stored cells of E50, E45 and E54 carry a fingerprint of the code that produced them, and the builds refuse a missing, mixed or old one.
- The detector evaluation no longer drops two stored blocks on a rerun and refuses unstamped score caches.
- The LRIP codec reports every decode fault as its own error type and refuses a NaN or infinite clock.
- The G1 regression comparison is exact (0 of 144 values differ; one scenario, one seed, 30 days).
- CI: the detector-network job fails when a test fails, not only when one is skipped.
- Site: results files are read through one helper that stops the build on a missing file or block; `/network/` follows the system colour scheme; pages state the corrected values and name the earlier ones with their cause.
- Papers P1, P2 and P3 follow the corrected results, and several sentences that had no check behind them are now tied to the results files or reworded.

### Known gaps
- Control runs named by the referees (B-117) are still not run.
- Open follow-ups from the review are listed in `reports/review_phase6_code.md`, section O.
- The pre-registration file gained a dated correction log; no bar in it was changed.

## Phase 6: the Lunar Rover Interaction Protocol (deployed 13 November 2026, `b96361e`)

### Added
- **Position without GPS** (`lunarsim/atc/pnt.py`, E50): dead reckoning, terrain fixes and ranging as layers, with the position error carried into the keep-distance margin. Runs at 1x, 4x and 8x the fleet.
- **Clocks** (E51): a per-vehicle clock model and the reservation guard it needs.
- **Shared map and coordinates** (E52): one frame and datum, and how fast map changes spread.
- **LRIP, the message protocol** (`lunarsim/atc/lrip/`, E53): 15 message types with a bit-packed codec and conformance vectors. Version 0.2 declares frame, datum and time scale in HELLO and carries a position uncertainty code.
- **Lost link** (E54): store-and-forward with custody. A silent vehicle's reservation is not released; the segment is marked unconfirmed.
- **Integrity and consensus** (E55) and a **wrong-position detector** (E56): a 9,529-parameter network with its loss landscape.
- **Real-data checks** (B-97): spacecraft telemetry (SMAP, MSL) and Artemis II optical navigation, shown for what they are.
- **Site**: `/protocol/` and `/network/` pages, a Phase 6 block on `/verification/` (54 checks), and the `/results/`, `/atc/` and `/paper/` pages reading results files at build time.
- **Papers**: P1, P2 and P3 revised with Phase 6 and then again after an internal referee round (three reports, each "major revision"). P1 has a new title: "Working Together Without Earth: Job Sharing, Team Lifts, Learned Bidding and a Message Protocol for Lunar Robots of Different Owners".

### Changed after the referee round
- Results that could not have come out otherwise are called design calculations or properties, not tests.
- "Near the base" is reported under every reading; the verdict depends on the reading.
- The count of reservation overlaps is no longer used as a safety measure.
- The keep-distance rule gained a slope term for uphill driving.
- The learned-bid evaluation was rerun on the corrected engine. The linear model's gain holds; the check that it is free for other cargo at 30 % load does not come out clean.
- Encounter types 4, 5 and 6 were rerun on fresh seeds: one zone violation in 10,000 type-6 encounters under the rule as written. A request-rule variant removes it but is exploratory.
- "Measured" memory and timing in the sizing paper are now measured (one seed, on a laptop, scaled by an assumed factor).

### Fixed
- CI on `main`, red since 30 October: the `cryptography` dependency was missing from the `full` extra, three recorded file hashes were of CRLF copies, two tests needed files or packages CI does not have, and four experiment design records were validated as scenarios.

### Known gaps
- Lighthouse was not measured for this release, and the light theme was checked on 5 pages only.
- Several control runs named by the referees were not run; each paper lists them under Limitations.
- The repository was renamed `Lunar-Haul`. Schema identifiers and the older papers (v2, v3) still carry the old name; GitHub redirects it.
