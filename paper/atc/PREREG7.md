# Pre-registration: Phase 7 experiments (the Moon Base scenarios; terrain-aware landing closures and pad siting)

Written 4 December 2026 by LEAD, before any Phase 7 result exists (git history dates this file). No ejecta shadow
map had been computed and no Moon Base scenario had been run when this was written. Changes made after the first
result row exists are listed at the end with the date and the reason; the original text stays. The general rules of
`PREREG.md` (common random numbers, percentile bootstrap 95 % CI with 20,000 resamples, TOST for "no practical
difference") apply unless stated. Before the first run BACKEND may add a dated "Definitions" block that fixes names
of counters and file keys; it may not change a bar below.

## 1. Questions
- **Q-E (terrain as a shield).** On the real terrain of the Connecting Ridge, how much of the ground near a landing
  pad is out of reach of the stones and sand a landing throws, and can a pad be placed where every fixed part of the
  base is out of reach?
- **Q-S (siting).** How much haul distance, and how much delay of urgent cargo, does a terrain-sited pad save
  against the distance rule NASA prints (">1,000 m")?
- **Q-C (closures).** What does closing roads and sites around each landing and ascent cost traffic at NASA's 2026
  cadence, under a radius rule and under a terrain rule?
- **Q-N (NASA's numbers).** Do our earlier headline results on sharing vehicles hold when the base is NASA's Moon
  Base of March 2026 (landings, cargo, vehicles, sites, links)?
- **Q-F (fleet).** How many cargo haulers does each phase need to keep cargo from piling up at the landers?

## 2. Conditions and data
- Terrain: the 5 m Connecting Ridge pack already in the repository (LOLA, PGDA product 90). [Wrong label, kept as written: the 5 m tile is PGDA product 78; see section 10.1.]
- Scenarios: MB-1 (year 2028), MB-2 (2031), MB-3 (2035), built from `research_notes/Moon Base/` notes 01 and 02;
  every value carries its source; a value NASA does not give is ASSUMED and swept. 30 seeds per cell, paired across
  conditions by seed. If run time forces fewer, the number is stated.
- Ejecta launch conditions: launch elevation band and speed band from the published work (Anderson, Saxena and
  Metzger 2026; Metzger 2024; earlier Lane and Metzger trajectory work as cited there). The default band and at
  least four swept bands (narrower and wider in angle; slower and faster in speed) are fixed in the Definitions
  block before the first map is computed. Asset height default 2 m, swept 0.5 m to 10 m. Range limit default
  3,000 m, swept 1,000 m to 5,000 m.
- Fixed base assets: the non-pad sites of the scenario (habitat, power, storage, ISRU and so on).
- Candidate pads: grid posts every 100 m within 3,000 m of the base that meet the slope and roughness limits of
  `place_pads`.
- Radius rule baseline: R = 1,000 m (NASA's printed figure), with R = 200 m and 2,000 m as the sensitivity; closure
  window T before and after touchdown at the engine's existing default, swept.

## 3. Outcomes
- E60: exposure index per grid cell and per fixed asset, per pad; share of the area within 200 m, 1,000 m, 2,000 m
  and 3,000 m of a pad that has exposure index 0; the three checks (flat plane: no shadow; a wall: the closed-form
  shadow length within one grid cell; one crater case of Anderson et al.: a shielded zone beyond the rim, compared
  with their figure).
- E61: for each candidate pad, haul distance to the base and the largest exposure index among fixed assets; the
  count of candidates with every fixed asset at index 0, by distance band; in the engine (MB-2), mean delay of
  urgent cargo, kilometres and energy for radius-rule pads against the nearest zero-exposure pads.
- E62: road-hours closed, vehicle-hours sheltering, exposed vehicle-steps (a vehicle inside a place with exposure
  index above 0 during a window), mean delay of urgent cargo, deliveries, under each rule and phase.
- E63: mean delay of urgent cargo, share delivered within 24 h, cost per kilogram moved, for six dispatch rules
  (in-house fleets, random allocation, pooled greedy, batched assignment, marketplace, the unlimited-fleet bound).
- E64: backlog at the landers (kilogram-days, and its slope over the year), mean delay of urgent cargo, by fleet
  size, payload class and phase.

## 4. Hypotheses and decision rules
- **H17 terrain shields.** At least one candidate pad within 1,000 m haul distance of the base leaves every fixed
  base asset with exposure index 0 at the default parameters AND at every swept parameter set.
  Supported: such a pad exists. Partly: it exists at the default but not at every swept set (reported with the sets
  that fail). Not supported: none at the default.
- **H18 closer pads pay.** In MB-2, pads at the nearest zero-exposure sites give a mean delay of urgent cargo at
  least 15 % below pads at the radius-rule distance (1,000 m), paired by seed, 95 % CI of the relative difference
  below 0 with the point estimate at or beyond -15 %. If H17 is not supported, H18 is not testable and is reported so.
- **H19 closures cost little either way.** In MB-1: (a) the mean delay of urgent cargo under the terrain rule equals
  that under the radius rule (R = 1,000 m) within ±5 % (TOST); (b) road-hours closed are lower under the terrain
  rule (paired CI excludes 0); (c) exposed vehicle-steps are 0 under both rules in every seed. All three for
  "supported"; each clause reported separately.
- **H20 sharing under NASA's numbers.** (a) In MB-2 and in MB-3 the marketplace's mean delay of urgent cargo is
  below that of in-house fleets (paired CI excludes 0). (b) In MB-1 the two are equal within ±10 % (TOST).
  Secondary, reported not tested: the marketplace against random allocation.
- **H21 NASA's rover count.** In MB-3 with four haulers of 1,500 kg, the backlog at the landers does not grow over
  the simulated year: the 95 % CI of the fitted backlog slope over the last nine months includes 0 or lies below it.
- **H22 (stretch) no rover left in the dark.** If E65 is run: the safe-return rule gives 0 strandings in every seed
  where the baseline has at least one, at a cost in mean delay of urgent cargo below 5 % (upper CI bound).

## 5. What would count against us
- No shadowed pad near the base: the method does not help at this site without a built berm. We then report the
  berm height that would shield each fixed asset, and say the site needs distance.
- Shadows that vanish when the launch band is widened within its published range: the method is not robust; said so.
- A terrain rule with any exposed vehicle-step where the radius rule has none: the rule is unsafe as written.
- The marketplace no better than in-house fleets at NASA's cadence: the sharing result does not carry to the Moon
  Base as planned; said so, with the fleet load at which it returns.
- Four haulers not enough (or one enough): reported as found.

## 6. Limits known in advance
Ballistic paths in vacuum from a point at the pad: no gas flow, no collisions between particles, no change of the
launch band with lander mass beyond the stated classes, no secondary ejecta. No lunar plume measurement exists to
check against; NASA calls its own predictions "largely qualitative and uncertain". The map answers "can a thrown
particle reach this place"; it does not say how much damage it would do.

## 7. Changes after first results
- 4 December 2026 (night), after E67's first build existed (five points scored; no Phase 7 hypothesis test run):
  section 8 said "a site with no primary source for its position is left out". Three of the reference's five
  points (Connecting Ridge, Haworth, Nobile Rim 1) have a cited primary source that we could not open (the
  publisher and a university repository refused the browser). They are kept, marked unconfirmed, and E67 reports
  two versions of every ranking and robustness table: "all five" and "confirmed only". When the primary sources
  have been read (research note 13), each point is confirmed or moves to the comparison with the reference's table
  only. Reason: the comparison with the published reference needs the same five points. E67 stays descriptive.
- 5 December 2026, E68 (the whole-Moon atlas), recorded from the results file's `departures_from_the_registration`:
  (a) the "ice nearby" layer counts permanently shadowed pixels only at and poleward of 65 degrees, decided after the
  first ice picture showed four lobes from the square maps' corners and before any place value existed; (b) the web
  pictures are 0.25 degree (the computing grid is 0.125) for the page budget; (c) three of E68's eleven checks fail
  and stay in the file as they are: a step of about 6 points in sunlight and Earth view at 65 degrees where the
  published maps meet the smooth-Moon values, one crest point where the map and a skyline count differ by 11
  points, and a rounding tolerance of 1e-6 that 32-bit storage misses at 2.6e-6. No tolerance was changed.
- 5 December 2026, E67: twelve checks were run; four were not blind (values seen before the tolerance was written)
  and the file says which. Five fail and stay in the file as they are.

## 8. Addition of 4 December 2026 (evening), before any Phase 7 run: E67, the south-pole site atlas
E67 is descriptive. It has no hypothesis and decides nothing in sections 4 and 5. Fixed before the first run:
- Layers: slope from the LOLA 80 m polar DEM (and from the 5 m site DEMs where PGDA publishes one); long-term
  sunlight share and long-term Earth-view share from the published PGDA maps where they exist, checked at each site
  against our own SPICE and terrain-horizon method; the same two shares over a stated mission window.
- Sites: NASA's published candidate landing regions and landed or planned missions, coordinates from NASA or PGDA
  documents only; a site with no primary source for its position is left out.
- Per-site values over a disc of radius 2 km (swept 1 to 5 km): share of ground below the slope limit (default
  8 degrees, swept 5 to 15), median slope, sunlight share, Earth-view share, longest night, longest Earth blackout.
- Score: the weighted mean of the three shares; default weights 4 : 3 : 3 (flat, sun, Earth).
- Robustness: 40,000 weightings drawn uniformly on the simplex, each with a slope limit drawn uniformly from 5 to
  15 degrees; reported: the share of draws in which each site ranks first, and each site's rank distribution.
- Checks (at least six, each against a published value or an independent tool, named in the results file with the
  tolerance set before the comparison is made).
- What it is not: NASA's site selection. NASA has not named the Moon Base site in the documents we read.

Change of 4 December 2026 (late evening), still before any Phase 7 run: E67's robustness draws use the slope
limits 5, 8, 10 and 15 degrees with 10,000 weightings each (40,000 scenarios), in place of a limit drawn uniformly
from 5 to 15, and flat ground is taken within 1 km (2 km as a second value). Reason: the published reference tool
(Duyar, NASA Space Apps 2026; research note 12) uses these, and E67 is to be set beside it. Three checks are added:
the score inside against outside NASA's nine regions; slope at the measured IM-1 and IM-2 positions; our values for
the reference's five points against its Table 4.

## 9. Revision of 4 December 2026 (late night), before any Phase 7 hypothesis test has been run
Only E67 (descriptive) has produced numbers. No ejecta map, no Moon Base scenario run, no test of H17 to H22 exists.
The full reading (research notes 05 to 13; PLAN-phase7 section 14) showed that the launch conditions, the asset
heights and the meaning of "exposure index 0" in sections 2 to 4 above were too loose. The original text stays;
these replace it.
- **Meaning.** "No direct path" replaces "exposure index 0" as the name of the state. It is not a statement of
  safety. Secondary ejecta, grain collisions, returning fast dust, plume gas, channelling and the flyover path are
  not modelled.
- **Conditions fixed now.** Launch angle bands 0-3, 0-6, 0-12 and 0-20 degrees, each reported on its own; speeds 10
  to 2,380 m/s; the named case 1 km/s at 3 degrees; asset heights 2, 4, 6, 20 and 30 m; landing circle 50 m (and
  100 m): a place has "no direct path" only if none exists from any point of the circle; terrain height error
  +/-0.5 m, applied against shielding (the terrain between pad and asset lowered by 0.5 m); a stand-off of 8 m
  behind any shielding crest; range limit 3,000 m (swept 1,000 to 5,000 m).
- **H17 (terrain shields), restated.** At least one candidate pad within 1,000 m haul of the base leaves every fixed
  base asset of height up to 6 m with no direct path in the 0-6 degree band, with the 50 m landing circle, the
  terrain error and the stand-off applied. Supported: such a pad exists. Partly: it exists in the 0-3 band only.
  Not supported: not even in the 0-3 band. Reported beside it, not tested: the 0-12 and 0-20 bands, and the 20 m
  and 30 m assets.
- **H18 (closer pads pay), restated.** In MB-2, pads at the nearest sites that meet H17's condition give a mean
  delay of urgent cargo at least 15 % below pads at 1,000 m, paired by seed, interval below 0. Not testable if H17
  is not supported at 0-6 degrees. Reported beside it: NASA's berm layout as a second baseline (pads at the
  distance its papers print), as a description, not a test.
- **H19 (closures), restated.** As in section 4, with "vehicle-steps with a direct path" for "exposed
  vehicle-steps", the 0-6 degree band, and closing times labelled assumed and swept (no source prints one).
- **H21, restated.** Four haulers of 2,000 kg (NASA's Phase 2 figure, cargo and carrier); 1,500 kg and 4,000 kg are
  reported beside it.
- **H23 (new) watch points.** For each baseline pad there is at least one place within 1,000 m that has line of
  sight to the pad and no direct path in the 0-6 degree band, at an observer height of 2 m, outside the landing
  circle. Supported if one exists for both pads; partly if for one.
- **Checks added to E60.** The published LUNEXT case on the Connecting Ridge, compared in words and extent with the
  figure NASA printed; Anderson et al.'s depth-to-diameter thresholds on an ideal bowl; the count of shelter and
  watch points that keep a radio link to the base.
- H20 and H22 are unchanged.

## 10. Definitions fixed on 4 December 2026 (late night), before any ejecta map or Moon Base run
Drafting P4 showed ten things sections 2 to 9 left open. Fixed now; no bar changes.
1. **Terrain.** The 5 m tile is PGDA product 78 (Barker et al. 2021), as the terrain pack's `meta.json` records.
   Section 2's "PGDA product 90" was a wrong label for it (product 90 is the 2023 large-area maps, used here only at
   80 m for far terrain). No data changes.
2. **Where a path starts.** At ground level on the rim of the eroded area, taken as a circle of radius 5 m around
   the touchdown point (swept 0 m and 20 m), in every direction; start height 0 m (swept 0.9 m, the value of
   Anderson et al.). The touchdown point ranges over the landing circle.
3. **Landing circle.** "50 m" and "100 m" are radii (assumed: NASA's text does not say radius or diameter).
4. **Stand-off.** 8 m measured horizontally from the last terrain point a grazing path touches (the shielding
   crest), on the side away from the pad: a place closer than that to the crest is not counted as having no direct
   path. NASA's figure is from a berm face to a medium lander, from preliminary modelling; ours is an adoption of
   the number, labelled assumed.
5. **Asset heights.** 2 m and 4 m are ours (assumed); 6 m, 20 m and 30 m follow NASA records named in research
   note 10 (a 6.1 m berm for extended arrays; solar masts "up to 20m"; 30 m towers). H17 uses up to 6 m.
6. **Haul distance** is route distance on the road graph, as the engine drives it; the straight-line distance is
   reported beside it.
7. **Closure window.** The baseline is the engine's existing default (one symmetric time before and after
   touchdown), read from the scenario, never typed; the sweep is 0.5, 1 and 2 times it. All closing times are
   assumed: no source prints one.
8. **Radio check.** Line of sight to the base mast with the existing radio routine and its antenna heights; a
   shelter or watch point "keeps a link" if that routine says so. Reported, not tested.
9. **Pads used up.** A lander left in place takes its pad out of the candidate set for later landings in E61's
   siting table. Reported, not tested.
10. **The bowl check** uses a 1 m object, as Anderson et al. do; 1 m is used for that check only.

## 11. Addition of 5 December 2026, before any whole-Moon number exists: E68, the site atlas for the entire Moon
The owner asked for the Base Site Finder to cover the whole surface. E68 is descriptive, like E67: no hypothesis.
- **Layers, same three criteria, same score.** Flat ground: the share of elevation-model pixels within 1 km below
  the slope limit (5, 8, 10, 15 degrees), from the finest global LOLA elevation model the machine can process
  (its pixel size is printed on the page; it is several times coarser than the 80 m polar map, so slopes are
  understated, and the two are compared along the seam at 80 S). Long-term sunlight and Earth view: the published
  PGDA maps where they exist (both polar regions); elsewhere computed from the ephemeris on a smooth Moon over one
  18.6-year cycle, with the same "any part of the disc" rule as the maps, and labelled "smooth Moon".
- **Two more criteria, off by default (weight 0), so that the default score stays the published one.** "Ice
  nearby": 100 where a mapped permanently shadowed region lies within 10 km, falling linearly to 0 at 100 km
  (assumed shape; the map of such regions from its published source). "Short nights" is NOT added as a map: on a
  smooth Moon it is the same almost everywhere and wrong at the poles, where terrain decides; the longest night is
  reported only at points where we have a real skyline.
- **What the page must say.** With the default weights the highest scores are flat near-side plains, not the
  poles: the three criteria do not contain the reasons NASA goes to the south pole (ice in permanent shadow, and
  rims that are lit most of the year). This is stated on the page and in the results file, not tuned away.
- **Places.** Landings and planned sites from the NSSDCA table and LROC positions; NASA's candidate regions; each
  with its source. Rank robustness (40,000 scenarios) for a named list fixed in the results file before the draw.
- **Checks**, each with its tolerance fixed in the file before the comparison: the share of the surface from which
  Earth is ever visible, against the published figure; sunlight near one half away from the poles; the global
  flat-ground layer against the 80 m polar layer along the seam; the pins of well-known landings against their
  published coordinates; the polar maps against our own skyline counts where both exist.

## 12. Addition of 5 December 2026, before any training: E69, a small skyline network of our own
**Question.** Can a small network give the terrain skyline (the elevation angle of the horizon in every direction)
at any point near the south pole from a coarse terrain file small enough for a web page, well enough that the
hours of Sun and Earth it implies can be shown for a place the visitor picks?
**Data.** Exact skylines from the LOLA 80 m model (2 m and 2.5 m above the ground, every 1 degree of azimuth, out to
150 km, the Moon's curvature included, the method of `tools/illumination`), at 20,000 random points between 83.5 S
and 90 S. Inputs: a block-mean version of the same model coarse enough to ship (state its size) and nothing else
(no coordinates).
**Split by what we generalise to.** Five folds of 30 km blocks: no test point lies in a block that holds a training
point. One held-out set kept apart from all tuning: the named places (the five published points, our base, the
landings) and 500 random points drawn with a different seed.
**Baselines first.** (a) no terrain (skyline at 0), (b) the coarse terrain alone, (c) a linear model on the same
inputs, (d) gradient boosting on the same inputs. The network must beat (b) to be used at all.
**Outcomes.** Mean and 95th-percentile absolute skyline error in degrees per fold; the error at the named places
reported separately; the error in the share of hours with Sun up, Earth up and both up over the 12 lunar months of
E67 (percentage points) at the held-out points, which is what the page shows; file size; time for one full skyline
in the browser.
**Hypotheses.** H24: on held-out blocks the network's mean absolute skyline error is below the coarse terrain's by
at least 20 % (fold-wise paired, all five folds in the same direction). H25: at the held-out points the share of
hours with both Sun and Earth up from the network's skyline is within 5 points of the exact one at 90 % of points.
H26 (expected to fail, registered because the reference tool reports it): at the named crest points the network is
no better than the coarse terrain; if so, named places always use the exact skyline and the page says so.
**What would count against us.** The network no better than the coarse terrain; errors in hours of light too large
to show (then the page offers hour-by-hour answers at named places only); an advantage that vanishes on the
held-out seed.
**Reporting.** Where it helps and where it does not, in the same table. The reference tool's published figures
(0.94 degrees against 1.47 for coarse terrain, on its own data and split) are quoted beside ours, not as a target.
The code lives outside `lunarsim/` (`tools/site_atlas/`, `experiments/phase7/nn/`); the browser file is ONNX.

## 13. Definitions for the Moon Base scenario pack, fixed on 5 December 2026 before any run of E63 or E64
The pack (MB-1, MB-2, MB-3: the years 2028, 2031, 2035) exists and has run only a smoke check (20 seeds, one
dispatch rule, no comparison between rules). Nine choices NASA's documents leave open are fixed here; each is marked
Assumed in the files and swept.
1. **Cargo to haul** is NASA's "payload to surface" for the phase divided by the phase's years (1.33, 15 and 37.5 t
   a year). It is an upper bound, because that payload includes vehicles and instruments; the sweep goes down to a
   quarter.
2. **Lander classes by icon**: small = 500 kg; two-box = 3 t in 2028, 5 t in 2031, 8 t in 2035; three-box = 15 t;
   a crew lander carries 300 kg of haulable cargo in 2028 and 1,000 kg later (no source; swept 0 to 2,000 kg).
3. **Job sizes**: 2028 items of 10 to 400 kg; 2031 pallets of 600 to 2,000 kg and science payloads of 50 to
   400 kg; 2035 the same plus modules of 3,500 to 4,000 kg; each range swept times 0.5 to 2.
4. **Owners**: two with equal cargo in 2028; three at 50 / 35 / 15 % in 2031 and 2035; swept over 2 equal, 3 equal,
   3 unequal, 5 equal. Lettered; no company is meant.
5. **Sites**: NASA's 1 / 3 / "3-5+" are read as the number of places cargo goes to inside our one base. NASA may
   mean places kilometres apart; the files and the papers say so.
6. **Fleets**: 2028 two LTVs (800 kg); 2031 three logistics rovers (2,000 kg), two LTVs, one pressurized rover
   (3,000 kg); 2035 four logistics rovers (H21's reading).
7. **Driving**: 2028 from Earth at 6 km a day (swept to 1 km a day); 2031 and 2035 supervised autonomy with no
   daily limit (the sweep puts 6 km back).
8. **No regolith lots**: landed cargo only.
9. **Landings**: the Phase 5 landing model, with crewed landings exempt from failure (a lost crew lander is not a
   logistics event we model); the sweep puts the failure back.
Carried in the files and not read by the engine, said so in each value: position error, relay coverage, slope
limits, shadow limits. The road list is not filtered by a vehicle's slope limit. The quotations in the files'
`sources` come from research notes 01 and 06 to 09; LEAD spot-checks them against the documents before a paper
prints one.

## 14. Definitions for E63 and E64, fixed on 5 December 2026 before any 30-seed run
Disclosure: while timing the runs, BACKEND saw seed 1 of each E63 cell and of 27 E64 cells (single runs, no interval,
no comparison between rules). Item 7 below was added after that, because a fleet too light for its cargo showed
"delivered 1.00": that is a gap in the measurement, not a preference about a result. No 30-seed run and no
comparison existed when this was written.
1. **The six rules** are plain allocation rules with perfect information (no message loss, no radio layer): in-house
   fleets, random allocation, pooled greedy, batched assignment, the marketplace, and the bound.
2. **Team lifts** are allowed under every rule; under in-house fleets only between vehicles of one owner. Cargo an
   owner cannot move alone stays as backlog and is counted.
3. **Mean delay of urgent cargo** is the censored mean of the earlier experiment family (an urgent item not
   delivered by the end of the year counts as waiting until then); the uncensored mean is reported beside it. Share
   within 24 h over the same items. Cost per kilogram is the engine's.
4. **The bound** is the marketplace on twelve haulers with no faults.
5. **E64**: payload classes 800, 1,500, 2,000, 3,000 and 4,000 kg; fleet sizes 1 to 8; the pack's own hauler
   otherwise; the marketplace rule.
6. **Backlog** is the mass waiting at the landers, in kilogram-days, and its slope is fitted over the last nine
   months, as BACKEND's report of 5 December defines them.
7. **Cargo too heavy for the fleet** is set aside by the engine at landing and enters no delay and no backlog. Its
   share is reported in every cell. H21 is decided by its registered rule as written AND reported a second time
   with set-aside cargo counted as backlog that never clears; the table "how many haulers each phase needs" is given
   both ways, and the second (backlog bounded and nothing set aside) is the one the site shows.
Added as a description, not a test: the radio-layer pair of the earlier papers (owners alone against the robots'
auction, with message loss) on the three packs.

## 15. After the E63 and E64 results (5 December 2026): one correction of a description, one added description
1. **A value row described the generator wrongly.** The Moon Base pack's values table gave crew supply pallets as 600
   to 2,000 kg. In MB-3 the last item of a landing takes what is left of the lander's load and can be heavier: over
   the 30 seeds 5 of 384 crew supply pallets were above 2,000 kg, the largest 2,683 kg (none in MB-2). [This item
   first said "about 2,300 kg (1 of 134 pallets in ten seeds)", from a count over ten seeds; corrected the same day
   to the count over all 30.] The generator is left as it was run; the row is
   reworded to say so. No run is repeated and no value changes. It matters for one reading: MB-3 needs two haulers
   of 2,000 kg, not one, because of those pallets and the modules.
2. **Added after the results, as a description and not a test:** the marketplace with one part switched off at a
   time (bundling, anticipation, the night rule) on the three packs, to see which part costs the hours against
   random allocation. It is outside the registration, decides no hypothesis and is labelled so wherever it is shown.

## 16. After the E61 results (5 December 2026): two descriptions that were not registered, and one run not made
H17 and H18 were read by their registered rules with route distance (section 10.6): H17 "partly", H18 "not testable".
What follows decides no hypothesis and is labelled as a description wherever it is shown.
1. **Berm heights (in place of H18).** The geometry is ours and was not registered: a ring wall whose inner face
   stands 8 m outside the landing circle (NASA's distance from a berm face to a medium lander, NTRS 20260000624
   p. 8), 5 m thick, with vertical faces, standing on the 5 m terrain; the registered 0.5 m terrain error lowers its
   top and the registered 8 m stand-off applies behind it. It was fixed in `tools/moonbase/run_e61.py` on 5 December
   after one timing probe of a berm at PAD_A (inner face at 55 m, heights 0 to 14 m in steps of 2 m) and before any
   other berm number existed; the probe showed that a face at the eroded rim puts the nearest launch point on the
   wall. The full text is in `results/E61_pad_siting.json`, `definitions.berm` and `definitions.dated`.
2. **Pad distance in the engine.** The marketplace rule of E63 on MB-2, 30 seeds paired, on the engine's five pad
   distances against the 1 km pads. It is not a test of H18, whose condition failed.
3. **Not run:** the engine on the one candidate pad that gives H17 its "partly" (C+03-08, 929 m by route). The
   engine drives only to pads with a row in the driving table; none was built for it. Where its delay lies between
   the 0.5 km and the 1 km pad sets is not measured.

## 17. Definitions for E62 (closures), fixed on 5 December 2026 before any run of E62
Proposed by BACKEND and confirmed by LEAD before the tool ran anything. Disclosure: E60 and E61 are known. Every base
site has a direct path from PAD_A at 0 to 6 degrees, so the terrain rule is likely to close more than the 1,000 m
circle does and clause (b) of H19 may well fail. The clauses are read as registered whatever comes out.
1. **Closing time.** Section 10.7 says "the engine's existing default, read from the scenario". The engine has no
   default of its own and the Moon Base scenario files carry no closure block, so the baseline is the block that
   Phases 5 and 6 ran with: 0.75 h before and after touchdown (`experiments/phase5/run_phase5.py`, `E43_PLUME`,
   imported, not typed). Sweep: 0.5, 1 and 2 times it. Assumed: no source prints a closing time.
2. **Radius rule:** the engine's, unchanged. The pad is closed in its window, idle vehicles at sites inside R drive
   to the shelter, and jobs are held so that no pad visit falls in a window. It does not stop a vehicle driving on a
   road inside R; counter (c) measures that. R = 200, 1,000 and 2,000 m.
3. **Terrain rule.** A place (a site, or a 100 m sample of the engine's road samples) is closed in a window of pad P
   if E60's routine gives a 2 m vehicle a direct path from P in the 0 to 6 degree band (50 m landing circle, 0.5 m
   terrain error, 8 m stand-off, 127 touchdown points as E60 used for road samples) and it lies within the 3,000 m
   range limit; "unknown" counts as closed. The shelter and the staging site of a pad are the nearest sites with no
   direct path from it. A job is planned so that no vehicle is at a closed place during a window: it waits at the
   last open place on its route until the window ends. Idle vehicles at a closed site leave before the window, 1.25
   times the longest planned drive to the shelter ahead of it (assumed), and no job may end at a closed site from
   then on. The 0 to 3 and 0 to 12 degree bands are run beside it at the baseline closing time, as descriptions.
4. **Where the rule lives.** The terrain rule is a class in `tools/moonbase/` on hooks the engine already has;
   nothing under `lunarsim/` changes. The terrain mode exists only in that class: no scenario file on disk carries
   it and the stock engine does not know it. A test pins the class to the engine: in radius mode it must give the
   engine's own summary, value for value.
5. **Ascents.** A crewed lander lifts off from its pad after the crew's stay, and that is a window like a landing,
   under both rules. The engine's own radius rule has no ascents: one extra cell without them is a description. Stay:
   6.5 days in MB-1, the midpoint of NASA's 6 to 7 days; the same 6.5 days in MB-2 and MB-3, assumed (NASA prints
   "up to 28 days" for a pressurised-rover mission, which is not a stay at the pad; H19 is read in MB-1 only).
6. **Counters.** (a) Road-hours closed: kilometres of road closed (road samples times 0.1 km, each sample once)
   times the window's hours, summed over a run's windows; under the radius rule, the samples within R of the pad.
   (b) Vehicle-hours sheltering: the engine's stand-down vehicle-hours plus the waits on the road that the terrain
   rule adds. (c) Vehicle-steps with a direct path: one vehicle at one place during a window of pad P, the place
   having a direct path from P by item 3, whatever rule is running; a stay counts once per window. Beside it: the
   same in vehicle-hours, and the vehicles at such a place at the instant of touchdown or lift-off.
7. **Runs and reading.** MB-1, MB-2, MB-3; the marketplace rule and the fleets of E63; 30 seeds, paired by seed;
   bootstrap as E63. H19 is read in MB-1 at the baseline closing time against R = 1,000 m: (a) equivalence within
   5 % on the mean delay of urgent cargo (two one-sided tests; 90 % interval of the ratio); (b) road-hours closed
   lower under the terrain rule, paired interval excluding 0; (c) zero steps with a direct path under both rules in
   every seed. All three for "supported"; each clause is reported separately.

## 18. After the E62 results (5 December 2026): one description that section 17 does not name
Beside the registered comparison, E62 ran the terrain rule limited to places within 1,000 m of the pad. Section 17
does not name it. It was asked for in LEAD's task note to BACKEND of 5 December (the GO note for B-127, "Also run the
terrain rule limited to 1,000 m beside it, as a description"), written before any run of E62, and it was run with the
other cells. It decides no hypothesis and is labelled a description wherever it is shown. What it is used for: it
closes the same road as the 1,000 m circle, so the difference in vehicle-steps between it and the circle is the
procedure (vehicles leave before the window opens and do not drive through it) and not the terrain.

## 19. After the E62 results and an internal referee read (5 December 2026): a second count of vehicle-steps, a description
The referee of the P4 article found that under the terrain rule the shelter for landings at PAD_A is the
shadowed-crater site (PSR), which is open only because it lies beyond the 3,000 m range limit of section 17.3; E60
evaluated it as a fixed site and gives it a direct path in every band. Counter (c) of section 17.6 therefore leaves
out the vehicles the rule parks there. The registered count stays as it is and H19 stays as read. Beside it a second
count is reported as a description: the same vehicle-steps with every fixed site judged by E60's own state for that
site and pad (`results/E60_ejecta_shadow.json`, `baseline.<pad>.fixed_sites`), whatever the range limit; road samples
beyond the limit stay not assessed. It decides no hypothesis. Written before the second count was computed.

## 20. After a referee read of the P4 report (5 December 2026, night): four choices that no section names, recorded
An internal referee of P4's extended report found four choices that the report presented without saying when they
were made. None decides a hypothesis and none is changed here; this section records what is true of each, and the
report's table of what was fixed when now carries them.
1. **Touchdown points and directions of the map.** The number of touchdown points per pad (61) and of compass
   directions were set after a convergence run on the two baseline pads (`results/E60_ejecta_shadow.json`,
   `definitions.dated` and `checks.convergence`). That run shows the share of ground with no direct path at 1 to 127
   touchdown points, so the choice was made with those shares in view. At the 61 used the share within 1,000 m of
   pad B in the 0-3 degree band is 15.10 %; at 127 it is 14.82 %.
2. **Ends of the speed sweep.** Section 2 said the swept bands would be fixed in the Definitions block before the
   first map was computed. Section 10 does not hold the ends of the speed sweep (0.5, 100, 800, 1,000 and
   2,500 m/s); they were set in the code and the results file gives them the status "assumed". The statement that
   the result rests on the slowest grains is read from this sweep and is a description.
3. **Vehicle-steps sorted by what the vehicle was doing.** Section 17.6 defines the count of vehicle-steps, the
   vehicle-hours and the count at the instant. Sorting the steps by activity (driving in the window, standing free,
   held by the engine, unable to drive in the dark) is not in it. The definitions block of
   the results file holds it beside the counters, but it was not registered; it is a description.
4. **The second pairing in E62.** Paired differences are also given on the seeds in which both cells had the same
   failed landings and the same landed mass. For E61 that is in the experiment's definitions; for E62 section 17
   does not name it and the results file calls it a description. It is one.
5. **The landing circle, a correction of fact (added 6 December 2026 after a source audit of P4).** Section 10 item 3
   says of the 50 m and 100 m landing circles "assumed: NASA's text does not say radius or diameter". The policy
   analysis does say it: "landing radius of 100m for HLS A and 50m for Option B and SLD" (NTRS 20220015973, p. 15, as
   research note 09 records it). The sentence is true only of the technology gap that prints "50m landing accuracy".
   Both circles were run as radii, so nothing changes; the report now says which source says what.

## 21. Definitions for E65 (the safe-return rule, H22), fixed on 6 December 2026 before any run of E65
LEAD's note, written with the definitions and before any run. Three things are decided here and are not BACKEND's.
(1) The rule tested is stricter than the sentence of the plan. The plan described "a dispatch rule that refuses any
job from which the vehicle cannot reach light or a charge point inside its shadow limit". With NASA's limit of 150 h
and the packs' night of 106.3 h that rule refuses nothing, so under it H22 would be not testable by construction. The
rule of item 4 allows no time in the dark away from a site; it is defined here, before any run, and every statement of
the result names it as this rule and not as the plan's. The scenario packs are not changed for the test; the night of
300 h is a description (item 8). (2) No repair allowance in the rule; the variant with one is a description. The rule
therefore cannot promise zero strandings, and that is said with the result. (3) The test stays on seeds 1 to 30 as
registered. The stored baseline strands in one seed of thirty in each pack, so the first clause of H22 will rest on
about one seed a pack; that weakness was known when this was written and is stated with the result, and the counts on
seeds 31 to 1,030 are a description, not a test. BACKEND's arithmetic, made before the definitions, expects the cost
clause (upper bound below +5 %) to fail more likely than not. The definitions follow as BACKEND proposed them
(`.team/patches/b131_definitions.md`, Part 2), unchanged.

Disclosure. The stored runs of E63, E64, E63b and E62 already hold the engine's stranding counter per seed. Under the
marketplace the baseline has one seed of thirty with a stranding in each pack (MB-1 seed 1, MB-2 seed 1, MB-3 seed
26; one stranding each); under in-house fleets 2, 4 and 2 seeds. No E65 run, no run with the rule, and no record of
which job was stranded existed when this was written. The expected cost of the rule was estimated by arithmetic from
the stored baseline (of the order of +5 to +10 % in mean delay of urgent cargo) before the definitions were fixed.

1. **A stranding** is the engine's own event and counter, `night_strandings`. Every vehicle class of the packs is
   marked as unable to work in the dark (Assumed in the files: NASA states no night driving). The engine offers such
   a vehicle no job while it is dark. When a job that started in the light is still running at the moment the next
   night begins, after its charging, its daily driving limit, its leg times as drawn and its repairs, the engine
   holds the vehicle where it is for the whole night, adds the night's length to the job, and adds one to the
   counter (at most one per job). The vehicle is not lost and no cargo is lost: the cargo on board arrives one night
   later. Repositioning drives are not jobs and are outside the counter; the engine already declines a reposition
   planned to end after dark.
2. **What the packs switch on.** Night: on, as one night for the whole base, the last 15 % of every 708.72 h cycle,
   106.3 h long (the engine's default of the earlier phases, not a NASA figure). Shadow by place (the illumination
   layer): off; no place is darker than another. Energy: the battery is kept (set in the packs so that a full charge
   gives NASA's kilometres per charge), but it cannot strand a vehicle: when a trip needs more than the battery
   holds, the engine charges the vehicle where it stands before it leaves and adds the charging time, at any site
   and even beyond a full charge. Driving tables with random leg times, faults (mean 500 driving hours between, 24 h
   to repair, Assumed), the landing model and, in MB-1, the daily limit of 6 km: on. Road rules, radio and plume
   closures: off.
3. **NASA's limits and where they come from.** "Survives up to 150 hours in shadow": NASA, Ignition briefing
   "Building the Moon Base", slide 11 (Lunar Terrain Vehicle) and slide 22 (pressurized rover); no figure is printed
   for the logistics rover. "Travel up to six miles (10 kilometers) on a single battery charge": NASA, "NASA Provides
   Progress Update on Moon Base Rovers", October 2026 (web article, no page); 18 km for the pressurized rover (NTRS
   20260000972). Darkness "lasting 300+ hours or more": NextSTEP-3 Appendix B, Directed Call 1, Attachment 1.
   A consequence fixed here: the packs' night (106.3 h) is shorter than 150 h, so by NASA's figure every stranding
   the engine can produce in the packs as they are is survivable. A rule that refused a job only when the dark
   would outlast the vehicle's limit would refuse nothing. The rule below is therefore the stricter one, no time
   in the dark away from a site, and the 150 h is used to classify strandings, not to permit them.
4. **The rule.** It wraps the dispatch rule: each time the engine asks for jobs, the base rule proposes them, and
   each proposed job is checked before it is returned. A job is refused if, on the safe estimate, (a) some vehicle
   of it would not be at the job's last stop before the next night begins, or (b) some vehicle would need more
   energy than one full charge of its class. Charge points are the sites and pads, as in the engine (Assumed; NASA's
   charger layout is not in the packs). The safe estimate of a job that starts now is the engine's own plan with
   every random draw at its 99.9th percentile: each drive leg's time and energy at the 99.9th percentile of the
   lognormal the driving table gives for it, the number of operator interventions on the leg at the 99.9th
   percentile of its Poisson count; plus the charging time before leaving for that energy; plus the daily-limit
   delay as the engine's own routine gives it. The 99.9th percentile is chosen here; no source gives a margin. A
   refused job's items are taken out and the base rule is asked again in the same call, so that a shorter job can
   go; the vehicles stay free and the items stay waiting. The engine asks again at every event and at the end of
   every night. No repair time is allowed for (variant in item 8).
5. **Where it lives.** `tools/moonbase/safe_return.py`, as a rule with the signature every dispatch rule has, passed
   to the engine's `Simulation` as its mechanism, the way `tools/moonbase/rules.py` wraps rules for team lifts. It
   reads the engine's plan (`job_plan`), the next dark (`next_dark`), the driving table (`drive.entry`), the vehicle's
   battery and class, and calls the daily-limit routine with its state put back afterwards. A recording subclass of
   `Simulation` in the same file notes, for each started job, whether the stranding counter and the fault counter
   rose; it changes nothing. Nothing under `lunarsim/` changes. Two pins before any E65 number is read: the baseline
   arm run through E65's runner equals E63's stored marketplace rows value for value, and the wrapper with the check
   switched off returns the base rule's jobs unchanged.
6. **Runs and statistics.** Baseline: the marketplace of E63 on MB-1, MB-2 and MB-3 as they are. Rule: the same with
   the safe-return check. Seeds 1 to 30, paired by seed (same landings and cargo; the leg draws differ after the
   first refused job). Strandings: per pack, the seeds in which the baseline has at least one, and the rule's count
   in each of those seeds. Cost: the censored mean delay of urgent cargo of section 14 item 3; the relative
   difference is the mean of the paired differences (rule minus baseline) over the baseline's mean; percentile
   bootstrap over seeds, 20,000 resamples, generator seed 20261205, as in E63. "Upper CI bound" is read as the upper
   end of the two-sided 95 % interval; the 90 % interval is printed beside it.
7. **How H22 is read**, per pack and then overall.
   - *Not testable* in a pack: the baseline has no stranding in any of the 30 seeds, or the rule refused no job in
     any seed. The cost is still reported.
   - *Supported* in a pack: the rule has 0 strandings in every seed where the baseline has at least one, and the
     upper bound of the relative difference in mean delay of urgent cargo is below +5 %.
   - *Not supported* in a pack: either clause fails. The two clauses are reported separately.
   - Overall: supported if it is supported in every pack where it is testable and testable in at least one; not
     testable if it is testable in none; otherwise not supported.
   - Said with the result whatever it is: the first clause rests on as many seeds as the baseline strands in (one a
     pack in the stored runs), and the rule's strandings in the other seeds are printed beside it.
8. **Descriptions beside the test**, named now, none of them a test:
   - jobs refused, by reason (dark, charge); items refused at least once and their mass; how many were urgent;
   - cargo delivered by the end of the year, rule minus baseline, in kilograms and as a share (the kilograms not
     carried because jobs were refused), and urgent items not delivered;
   - each stranding in either arm: the pack, the seed, the vehicle class, whether the job had a repair, by how much
     the job overran its safe estimate, the hours in the dark, and whether that is above the class's printed limit
     (150 h; "no printed limit" for the logistics rover);
   - strandings under the rule in seeds where the baseline has none;
   - mean delay of all cargo, share of urgent cargo within 24 h, kilometres, and vehicle-hours idle in daylight;
   - the same pair with one repair time per vehicle of the job (24 h each) added to the safe estimate;
   - the same pair with in-house fleets as the base rule;
   - the same pair with the night set to NASA's printed darkness, 300 h in every 708.72 h, where a stranding is
     above the 150 h limit. This changes the scenario and its baseline; it is run to show the case in which
     NASA's limit binds, not to produce strandings, and its numbers are not compared with E63;
   - the baseline and the rule on seeds 31 to 1,030, counts and rates only, because thirty seeds hold about one
     stranding a pack.

**Added to section 21 on 6 December 2026, still before any run of E65 (found by BACKEND while reading the marketplace's
code to wrap it).** The registered baseline is not a dispatch without any night rule. E63's marketplace already has a
night check of its own (`lunarsim/dispatch.py`, `marketplace(night_aware=True)`): a job whose plan, at the mean times,
ends after the next night begins is not awarded and the vehicle is left idle. It allows for no charging time, no daily
driving limit and no slow draw, and it is checked before a backhaul is added. In-house fleets, random allocation,
pooled greedy and batched have no such check. The stored ablation of E63b (`marketplace_no_night`, 30 seeds a pack)
already shows what that check does: without it the marketplace strands in 3 / 2 / 5 seeds of thirty (MB-1 / MB-2 /
MB-3; 4 / 2 / 5 strandings), with it in 1 / 1 / 1, and the mean delay of urgent cargo is the same to a tenth of an
hour (16.33 against 16.34 h, 13.92 against 13.84 h, 15.25 against 15.29 h). So a weaker safe-return rule is already
in the baseline and already removes most strandings at no visible cost. The registered pair stays as item 6 has it:
E63's marketplace as it is, its own night check on, against the same with the rule of item 4. What the rule of item 4
adds to the baseline is therefore only the allowance for slow draws, charging, the daily limit, the backhaul and the
charge clause, and every statement of the result says so. One description is added to item 8: the marketplace with
its own night check off (E63b's stored cell) as the baseline, against the rule of item 4 on top of it.

## 22. After the E65 results (6 December 2026): the reading, two ambiguities of section 21, and what is not run
E65 was run as section 21 has it; both pins passed before any number was read. **H22 reads "not supported"**: MB-1
not testable (the rule refused no job in any seed, so both arms are the same run), MB-2 fails both clauses (one
stranding under the rule in the one seed where the baseline strands; cost +1.8 %, 95 % interval -0.1 to +6.6 %),
MB-3 fails the first clause and passes the cost clause. Every stranding left under the rule is a job that had a 24 h
repair, which the registered rule does not allow for; section 21 said in advance that the rule could not promise
zero. Two places where section 21 can be read two ways were found in the runs and are recorded here, not resolved
after the fact:
1. **"Paired by seed" (item 6).** Whether a landing fails is drawn from a stream that moves once the dispatch
   differs, so in MB-3 seeds 15 and 27 the baseline loses a lander's cargo and the rule arm does not. The registered
   reading is all 30 seeds, and the results file holds it. The same difference on the 28 seeds with the same landing
   outcomes is given beside it as a description, as E62 does. The verdict is the same under both.
2. **"Every random draw at its 99.9th percentile" (item 4)** was applied to each leg, and within a leg to the time
   and to the intervention count apart, so the estimate of a whole job lies far beyond its own 99.9th percentile.
   That is the rule as run. The other reading (the 99.9th percentile of the job's total time) would refuse fewer
   jobs and cost less; it is not run, and the text says that the rule tested is the stricter of the two readings.
   Neither reading reaches a repair of 24 h, so neither would change the first clause.

## 23. Definitions for E66 (custody messages in LRIP, a replay), fixed on 6 December 2026 before any run of E66
LEAD's note, written with the definitions and before any run. E66 is a description: no hypothesis was registered for
it and none is added. BACKEND found, before any run, that the protocol already reports a pick-up and a delivery
(TASK_STATE, states "loaded" and "delivered", replayed by E54 at every job's end), so a proof of delivery leaves the
same vehicle at the same moment over the same contact plan and cannot settle anything sooner at the site. That
forecast is item 7 below and it is what the run is expected to show. It is run all the same, as the smallest of the
experiments, for four numbers that no stored file holds: how many hand-offs there are and how many are between
parties of different owners, what a receipt at the pick-up adds (E54 replays nothing at a pick-up), how long custody
stays unsettled over the blackout and the night, and the Earth leg item by item. My choices on BACKEND's six: (1) the
levels measured are the base and Earth; no share is printed for "the other party" at a fixed place, which would be
100 % by construction; (2) the load is given both ways, one message an item and one a stop; (3) lifetime 14 days,
with one hour as a labelled variant; (4) it is run, after the agreement rerun of the learned bid, with one seed as a
memory probe first; (5) a recording subclass in `tools/atc/run_e66.py`, held to E54's stored cells by a pin, and no
edit inside E54's code stamp; (6) a description. If the result is what item 7 forecasts, the papers say that the
existing message already does the job. The definitions follow as BACKEND proposed them
(`.team/patches/b132_definitions.md`, Part 2), unchanged.

E66 is in the plan as a stretch experiment with no hypothesis. This section fixes what is run and what is reported
before any number exists. **E66 is a description: it has no hypothesis and no verdict** (the reason is in item 7).

**1. What custody is here.** A cargo item is in the custody of whoever physically holds it and answers for it. Custody
changes at a hand-off. The scenarios have three kinds:

| Hand-off | Who hands over | Who takes | Where the engine has it |
|---|---|---|---|
| Pick-up of landed cargo | the lander (its provider) at the pad | the carrying vehicle | the vehicle leaves the item's origin pad with the item |
| Pick-up of a regolith lot or of a return load | the site's equipment (its operator) | the carrying vehicle | the same, at the construction site or at the last stop |
| Delivery | the carrying vehicle | the receiver at the destination (base, ISRU plant, pad for a return load) | the engine's `t_delivered` |

A team lift is not a hand-off: two vehicles hold one item jointly from pick-up to delivery, and each of them is a
taker at the pick-up and a giver at the delivery. The engine has no hand-off from one hauler to another on the way (no
transshipment), so every chain here has exactly two links. This is a limit of E66 and is stated wherever E66 is
reported.

The parties differ in owner whenever the vehicle's owner is not the cargo's owner, or the two vehicles of a team have
different owners. That is the case in which a receipt can matter, because one organisation's liability ends and
another's begins. The share of hand-offs with parties of different owners is reported (item 6).

**2. The two messages.** Both are LRIP messages with the common framing of LRIP v0.2 and a signature, sent as bundles.
They are defined here for the replay only: they are **not** added to `lunarsim/schemas/lrip-v0.2.json` or to the codec,
and their sizes are computed in the runner from the codec's fixed overhead for a signed message (84 B: 6 B packet
header, 8 B LRIP header, 6 B security header, 64 B signature; `codec.size_table()`, signed less payload).

| Field | Bits | Meaning | Modelled on |
|---|---|---|---|
| `task_id` | 16 | the task the hand-off belongs to | TASK_AWARD and TASK_STATE (note 03, C2) |
| `cargo_id` | 24 | the item's number in the site's cargo register | ours (NASA describes no cargo identity; Moon Base note 02, question 7) |
| `from_id` | 16 | the party handing over (a vehicle number, or the number of a lander or site in the same register) | the "source" copied into a custody signal (RFC 5050, 6.1.2); the number space is LRIP's `sender_id` |
| `place` | 16 | the pad or site | the `resource_id` of RESERVE_REQ (note 03, C2) |
| `kind` | 3 | lander to vehicle, site to vehicle, vehicle to receiver, vehicle to vehicle, joint | ours |
| `result` | 4 | accepted, accepted with a remark, refused | the "custody transfer succeeded" flag and its reason code (RFC 5050, 6.1.2) |
| `condition` | 4 | intact, seal broken, damaged, short | ours |
| `mass` | 12 | kg as the taker measures it, 0 to 4,095 | STATUS `cargo_mass` (11 bits, to 2,047 kg; note 03, C2), one bit more for 2,000 kg loads and team lifts |
| `co_id` | 16 | the second vehicle of a team lift, 0 if none | ours |
| `prev` | 32 | a truncated hash of the item's previous receipt, 0 at the first | ours (it makes the two links one chain) |
| `seq`, spare | 4, 5 | replaces an earlier receipt with a lower number | `award_seq` of TASK_AWARD |

The time of the hand-off is the header's `t_valid`; the taker is the header's `sender_id`.

- **CUSTODY_RECEIPT** is sent at a pick-up. Payload 152 bits = 19 B. It is signed by the taker (the vehicle), as a
  custody signal comes from the node that takes custody. On the air: 19 + 84 = **103 B**.
- **PROOF_OF_DELIVERY** is sent at a delivery. The same 19 B, signed by the receiver and countersigned by the carrying
  vehicle (a second signature of 64 B), because it closes the chain and is what a payment would rest on. On the air:
  19 + 84 + 64 = **167 B**. It is modelled on the "delivered" assertion of a bundle status report (RFC 9171, 6.1.1).

Both sizes are ours. With the 48 B of bundle overhead that note 03 (section D) gives, they are 151 B and 215 B; E54
counts LRIP packet bytes without that overhead, and E66 does the same so that its bytes can stand beside E54's, and
gives the figure with the overhead once.

Priority class: the class of TASK_STATE (a bundle, below alerts, awards and grants). The store-and-forward model of
`lunarsim/atc/dtn.py` has no priorities, so the class has no effect in the replay; this is said in the result.

Lifetime: **14 days** (note 03, section D, "logs 14 d"), not the one hour of TASK_STATE, because a receipt that expires
leaves custody unsettled for good. A variant with one hour is reported as a description, to separate the effect of the
lifetime from the effect of the message.

Who must hear them, and what "settled" means. Three levels, each with its own number:
- *Between the two parties.* They are within metres of each other at the hand-off, and a place is not a node of the
  contact plan. The exchange between them is taken as made at the hand-off. It is **not measured**, and no share is
  printed for it.
- *At the site.* Custody is settled at the site when the base holds the message. This is the level at which the base
  can release the earlier holder, and in the papers' market pay the carrier.
- *For the owners.* Custody is settled for the owners when Earth holds the message. The cargo's owner and the
  vehicle's owner are organisations on Earth and are reached through the base's direct link to Earth, as E54's ledger.

No acknowledgement from the base back to the vehicle is replayed: under store and forward the hop's own custody does
that job, and under drop and retry the vehicle does not know whether the message arrived, which is said in the result.

**3. The hand-off events.** One engine run a seed, E54's: `run_e54.prepare(seed)` unchanged, seeds 1 to 30, the same
window. The items are read with a recorder in `tools/atc/run_e66.py` that changes nothing in the run: a subclass of the
engine's `Simulation` that only notes, for every job the engine starts, its vehicles, its items (number, owner, mass,
origin, destination, priority), its return load and each vehicle's segments. `prepare` is called with that subclass in
place of `Simulation`.
- Pick-up time of an item: the time its carrying vehicle leaves the item's origin with it, read from the job's
  segments (the arrival at the origin plus the engine's loading time). The engine's `t_picked` is the time of the
  award and is not used.
- Delivery time: the engine's `t_delivered`.
- One message for each item at each hand-off, from each vehicle that carries it (two in a team lift). Hand-offs whose
  time lies in the window are replayed; the others are counted and left out.

**4. Two pins, before any custody message is replayed.**
- Pin 1: for every seed, the jobs, the reservations and the three contact plans made with the noting subclass give,
  replayed with E54's own messages and E54's random streams, the cells stored for that seed in
  `.cache/atc/e54/s<seed>.json`, value for value. If one value differs, E66 stops and the difference is reported.
- Pin 2: for every seed, every item delivered in the window has exactly one pick-up before its delivery, at its
  origin, by the vehicle that delivers it. If not, E66 stops.

**5. The replay.** `lunarsim.atc.dtn.simulate`, unchanged, on E54's three transports: drop and retry on the plain
contact plan, store and forward on the plain plan, store and forward on the plan with the lost-link rule (rule
"papers"). Per-hop loss 0.10, 0.25 and 0.40. E54's 14-day Earth blackout over days 8 to 22. Random streams of E66's
own (`[seed, 132, loss in percent, transport]`), apart from E54's.
- Site leg: each message from its vehicle, at the hand-off time, to the base.
- Earth leg, two ways. *Own bundle*: a bundle from the base to Earth created when the message reaches the base.
  *Daily ledger*: the message leaves with the next daily ledger bundle (E54's, one at each 24 h mark of the window).
  The Earth leg is simulated over 61 days from the window's start, as `run_e54.ledger` does, with lifetimes of 14 and
  30 days, so that a bundle created in the window arrives or truly expires.
- Beside it, from the same seeds: E54's stored TASK_STATE and ledger numbers of the same cell. They are the record
  that exists already.

Nothing under `lunarsim/` is changed; `run_e54.py` is imported and not edited, so E54's stamp does not move. The
result carries E54's code stamp and the hash of `run_e66.py`.

**6. What is reported** (every number is named here; each for the nine cells of transport and loss, mean over seeds
with a 95 % percentile bootstrap interval over seeds, 20,000 resamples, seed 20261206):

*Counts, per seed.* Hand-offs in the window by kind (pick-up from a lander, pick-up at a site, delivery); items per
job; team lifts; the share of hand-offs whose two parties have different owners, and the same for the two vehicles of
a team.

*Site leg.* The share of messages that the base holds within 60 s, within 600 s, within 1 h and within their
lifetime; the share lost (expired) and the share censored at the window's end, with E54's definitions; the time from
the hand-off to the base, mean, median, 95th percentile and largest, with censored messages counted up to the
window's end in a second, censored mean. All of it separately for pick-ups and deliveries.

*Custody unsettled.* For an item, the hours in the window during which someone holds it and the base does not yet
hold the message that says so (from each hand-off to the base holding its message; an expired message counts to the
window's end). Per seed: the sum over items, and the largest for one item.

*Earth leg.* The share of messages that Earth holds within 1 h, 24 h and 14 days of the hand-off, and the time from
hand-off to Earth, for the own bundle and for the daily ledger, at both lifetimes; the difference between the two
ways, paired by message.

*Over the blackout and at night.* The site-leg and Earth-leg numbers again for hand-offs whose time falls inside the
Earth blackout and outside it, and inside the engine's night (hours 4,854.7 to 4,961.0) and outside it; and the
number of hand-offs in each, which may be small or zero at night.

*Load.* Bytes of custody messages per seed and month (103 B and 167 B a message); the same with the 48 B bundle
overhead; as a multiple of the bytes of E54's task messages of the same seed (awards, grants and task states: 44 kB a
seed) and of its daily ledgers (310 kB a seed); and as a mean bit rate beside one rover's beacons in E53 (0.39 kbit/s
at one position report a second, `results/E53_bitrate.json`).

*The record that exists.* In the same table rows: E54's TASK_STATE (loss within its hour, delay to the base) and E54's
daily ledger (loss and delay to Earth), from the stored files.

*The lifetime variant.* The site-leg loss and delay with a lifetime of one hour in place of 14 days.

**7. What would count against the idea, and why there is no test.** Written before any run:
- (a) *Nothing sooner at the site.* A proof of delivery leaves the same vehicle at the same moment over the same plan
  as the TASK_STATE that E54 replays. If its time to the base is the same as TASK_STATE's in the same cell (within the
  interval over seeds), a receipt settles nothing sooner at the site than the report the protocol has. We expect this
  to be so, from the table of Part 1 and from how the replay is built.
- (b) *Nobody to settle with.* If the two parties of a hand-off have the same owner in most hand-offs, few receipts
  mark a change of liability.
- (c) *Nothing sooner on Earth.* If the own bundle reaches Earth less than one hour sooner than the daily ledger at
  the median outside the blackout, or if inside the blackout neither arrives sooner, the gain on the Earth leg is a
  matter of when the ledger is cut, not of the message.
- (d) *The existing record already does the job.* If (a) and (c) hold, then on transport the TASK_STATE and the
  ledger already carry the fact of a delivery as fast as a receipt could. What a receipt would still add is content:
  the receiver's signature, the item's identity and its condition. E66 does not measure the worth of that content,
  and its result is then stated as the price of it: so many bytes a month, nothing settled sooner at the site.

No hypothesis is registered. A bar fixed today would be fixed knowing the answer: for the site leg the answer is
implied by E54's stored rows, and for the Earth leg it is the arithmetic of a daily bundle against a bundle sent at
once. The one number that is open today, the share of hand-offs between different owners, is a property of the
auction and not of the messages. NASA's "95% (TBR)" delivery (SRD 3.0530) could serve as a bar, but under store and
forward with a 14-day lifetime the stored rows already put delivery above it.

## 24. After the E66 results (6 December 2026): the reading, and one sentence of section 23 that the runs do not bear out
E66 was run as section 23 has it, 30 seeds, both pins passing on each; it is a description and has no verdict. Read
against the forecast of item 7, cell by cell (three transports at three losses):
- (a) "nothing sooner at the site" holds in six of nine cells: under drop and retry and under store and forward with
  the lost-link rule the proof of delivery and the task-state report reach the base in the same time within the
  interval (3.3 s against 3.4 s with the rule at a loss of 0.25). Under store and forward without the rule the proof
  is LATER, by 108 s [94, 123] at the same lifetime of one hour. In no cell is it sooner.
- (b) "nobody to settle with" does not hold: the item's owner and the carrier's owner differ in 66.9 % [66.3, 67.6]
  of hand-offs, which is what three equal owners give by chance.
- (c) "nothing sooner on Earth" holds in the six store-and-forward cells and not under drop and retry, where the few
  bundles of their own that arrive (6.0 %) are 10.3 h ahead of the daily ledger at the median.
- (d) the existing record already does the job: in the three cells of the transport as designed. The price of a
  receipt at every hand-off is 67.9 kB a month for the fleet.
One sentence of section 23 was not exact and is corrected here, not there: item 7 (a) said a proof of delivery
"leaves the same vehicle at the same moment over the same plan as the TASK_STATE". A proof is sent for each item at
its hand-over (251.6 a seed); the report is sent once for each vehicle at the end of its job (200.7 a seed). Which
jobs make the difference of 108 s was not traced. Two readings in BACKEND's report are its own and were not traced
message by message (why proofs are lost more often than receipts under drop and retry; that 66.9 % is chance), and
the papers print the numbers without those readings. One field of the results file was added after the runs and is
labelled so (`proof_of_delivery_sooner_than_task_state`).

## 25. Definitions for E70 (the load at which dispatch starts to matter), fixed on 7 December 2026 before any run of E70
LEAD's note, written with the definitions and before any run. The question is plan section 17: in the earlier
scenario the marketplace is ahead of simpler rules, on NASA's numbers random allocation is as fast or faster; how
busy must a base be before the choice of rule matters? BACKEND's reading of the stored runs, made before the
definitions (`.team/patches/b143_definitions.md`, Part 1), is part of this registration: they do not answer the
question, because random allocation was run only at 0.1 to 0.5 % utilisation; but they show no advantage of the
marketplace that grows with load in the earlier scenario (about one hour over pooled greedy at 0.6 % and at 5.8 %),
and on the seeds with equal landing outcomes random allocation's lead in the third phase is +0.56 h, not +1.53 h.
My choices on BACKEND's ten: (1) it is run; (2) E70 is a **description with a forecast** (item 8), not a hypothesis:
a bar such as "a crossover below 10 % utilisation" has no source outside our own runs; (3) nine rungs, powers of
two, and the sixteen-rung ladder only if the probe says the whole ladder fits in two hours; (4) the saturation mark
as proposed (H21's rule with the 1 % clause); (5) in-house fleets are run, shown and marked, not read; (6) the
marketplace without its night check stays as a description; (7) pooled greedy is added as a description, the one
simple rule run in both scenarios; (8) the registered reading is with landing failures on, as E63 and H20 were read;
the pairing on seeds with equal landing outcomes (where ten seeds remain) and the arm in which no landing fails are
descriptions; (9) the third phase alone; (10) the blind probe as proposed. Raising the cargo is the experiment and
changes the scenario: no number of E70 is NASA's plan, and every statement of the result says so. Both outcomes are
results: a crossover with its utilisation, or that the marketplace never beat random allocation at any load the
fleet could carry. The definitions follow as BACKEND proposed them (Part 2), unchanged.

E70 is plan section 17. This section fixes what is run, what is reported and how it is read before any number of
E70 exists. The scenario change is the experiment: no number of E70 above multiplier 1 is NASA's plan.

**1. The scenario.** The third-phase pack, MB-3, as `tools/moonbase/build_pack.py build(3)` gives it and as E63 ran
it: four logistics rovers of 2,000 kg (owners A, A, B, C), three operators, the pack's sites and pads, the night as
15 % of each lunar cycle with no vehicle working in the dark, faults on, other duties 30 %, the landing model with
crew landers exempt from failure; no radio layer, no road rules, no closures for landings, no shadow by place.

**2. What the multiplier acts on.** The multiplier m multiplies the number of landings a year of every lander class
(2, 2 and 3 become 2m, 2m and 3m). The cargo of one landing, the cargo classes, their shares, masses, destinations
and priorities are unchanged. Cargo a year is 37.5 t times m in expectation, urgent items about 12.6 times m a seed.
Multipliers are whole numbers, so the counts are exact. Landing times are uniform over the year and drawn anew at
each multiplier: m = 2 is not the landings of m = 1 with seven more. The same seed gives the same landings and
manifests under every rule at one multiplier; nothing is paired across multipliers. Everything in item 1 stays
fixed. The pads take any number of landers, as in E63; at high multipliers that is not physical and is said so.

**3. The ladder and where it stops.** Rungs 1, 2, 4, 8, 16, 32, 64, 128, 256, run in rising order. No rung is run
above the first one at which both the marketplace's cell and random allocation's cell are marked "cannot keep up"
(item 6). 256 is the ceiling whatever happens: by the stored rows a job takes 2.9 to 3.4 vehicle-hours and the four
rovers have at most 4 x 8,760 x 0.85 x 0.70 = 20,800 workable hours, which is the jobs of m = 170 to 200; operators,
charging and team lifts bring it lower. A rung is run only if, by the timing probe of item 10 (rungs between the
probed ones by interpolation), its 30 seeds of the marketplace and of random allocation fit in six chunks of nine
minutes; the description rules are left out at a rung before those two are. If the ladder ends this way the report
says it ended on time and not on saturation.

**4. The rules.** As in E63 (section 14 items 1 and 2): the marketplace with its own night check on, random
allocation, in-house fleets. Beside them as descriptions: the marketplace with its night check off (E63b's rule),
and pooled greedy, the one simple rule that was run in both scenarios. Team lifts as in section 14 item 2.

**5. What is reported, per multiplier and rule, seeds 1 to 30.** Mean delay of urgent cargo, censored (section 14
item 3), the uncensored mean beside it; share within 24 h; utilisation; urgent items a seed and those not delivered;
delivered share; backlog in kilogram-days, its slope over the last nine months and the slope as a share of the mass
landed a day; set-aside share; night strandings; jobs; kilometres; failed landings and lost cargo. Pairs by seed:
the marketplace minus each other rule, mean and 95 % interval (90 % beside it), percentile bootstrap over seeds,
20,000 resamples, seed 20261207. No correction is made for the number of rungs; the second clause of item 7 is the
guard against one chance interval.

**6. "Cannot keep up".** A cell is marked when the 95 % interval of its mean backlog slope lies wholly above zero
(H21's rule) and the mean slope is at least 1 % of the mass landed a day. The second clause is there because with
eighteen cells in the reading alone one interval in twenty lies above zero by chance, and because at high multipliers a slope of a few
kilograms a day can be told from zero without meaning anything. A pair is read only at rungs where neither of its
two cells is marked. In-house fleets are marked at multiplier 1 by the stored rows of E63 (slope 16 % of the landing
rate, 83 % delivered): the in-house pair has no rung that is read, and that is known now.

**7. The reading.** The crossover multiplier is the smallest m at which the marketplace minus random allocation is
below zero with its 95 % interval excluding zero and stays so at every larger rung that is read. Then are reported:
that multiplier, the utilisation of both rules there with intervals, the difference at each rung above it, and
whether each of those is below the one before ("the advantage keeps growing", a description). If there is no such
multiplier among the rungs read: "the marketplace never beat random allocation on this base at any load it could
carry." If the ladder ended on time before saturation: "no crossover up to m = ..., the fleet not yet saturated; not
settled." If one of the two rules is marked at a lower rung than the other, that is reported as its own result (the
load each rule carries) and not as a difference in delay. The same is reported the other way round: the rungs at
which random allocation is ahead with an interval that excludes zero. With rungs a factor of two apart the
crossover is located to a factor of two. Every outcome named here is a result.

**8. No hypothesis; a forecast, written before any run.** E70 is a description. What BACKEND expects, so that it can
be held against the result: (a) at multipliers 2 to 8 random allocation stays ahead or equal; (b) a crossover exists
below saturation, because random allocation ignores priority (Kingman 1962; Cobham 1954); (c) it lies between
m = 16 and m = 128, and more likely at a utilisation above 10 % than below, from rough arithmetic on stored rows
(landings are 1,250/m hours apart, a heavy landing's cargo takes the four rovers some eight hours, so queues from
different landings meet only from m of about 64; the cargo that lands during a night queues earlier, from m of about
16); confidence is low because the cause of the hours lost at multiplier 1 is not known; (d) the marketplace
without its night check differs from the full marketplace by less than half an hour at every rung read, with more
strandings; (e) in-house fleets are marked at every rung.

**9. Limits known in advance.** One pack, one fleet, one year that starts empty. Urgent items a seed by rung: about
13, 25, 50, 100, 200, 400, 800, 1,600 and 3,200; at multiplier 1 the interval of the difference is 3.4 h wide, and it
narrows more slowly than one over the square root of m, because items arrive by the landing. The landing-outcome
stream differs between rules on a seed: at multiplier 1 the two rules share their landing outcomes on 22 of 30
seeds, and with 4m landings that can fail the number falls to about 16, 9 and 2 or 3 seeds at m = 2, 4 and 8. The pairing
on seeds with the same landing outcomes is therefore given only where at least ten seeds remain. At every rung a
second arm is run for the marketplace and random allocation in which no landing fails (every lander class exempt,
the switch of section 13 item 9 set in the scenario data): there the cargo on the surface is the same under both
rules on every seed (whether a landing comes down off its pad can still differ). Both are descriptions; the reading
of item 7 uses the pack as it is. Utilisation counts nights and other duties in its denominator, so a fleet is
saturated far below 100 %.

**10. Order of work.** First a timing probe that shows no result: seed 1 of the marketplace and of random allocation
at m = 16, 64 and 256, each stopped at 300 s, printing seconds, peak memory and the number of jobs only; its rows
are not kept. Then a pin: the E70 tool at multiplier 1 gives E63's stored rows for the marketplace, random
allocation and in-house fleets on all 30 seeds (delay, delivered mass, kilometres, utilisation equal); if not, the
work stops and is reported. Then the ladder.

## 26. After the E70 results (7 December 2026): the reading and the forecast
E70 was run as section 25 has it; the pins held for all five rules at multiplier 1. **The marketplace first beats
random allocation at 128 times NASA's landings a year**: mean delay of urgent cargo -1.68 h [-2.35, -1.01] (95 %,
30 paired seeds), with the marketplace's vehicles busy 35.3 % of the year and random allocation's 42.5 %. From 2 to
64 times every interval includes zero; at 1 time random allocation is ahead (+1.53 h, E63's pair); at 256 times both
rules are marked as unable to keep up and the rung is not read. The crossover therefore rests on one rung, the last
below saturation, and lies between 64 and 128 times. LEAD recomputed the reading independently from
`results/E70_runs.csv` before accepting it (the same differences; bootstrap intervals agree to 0.02 h).
Forecast of item 8: (a), (b), (c) and (e) held, (c) at the edge of its range. (d) did not: without its night check
the marketplace is 0.52 h [0.19, 0.84] slower at 64 times and 0.65 h [0.22, 1.07] at 128, with 6.9 and 14.2 more
strandings a year; so the night check, which costs nothing at NASA's cadence, starts to pay once the fleet is busy.
Every statement of the result says that the load is raised for the experiment and is not NASA's plan.

## 27. The ninth region of NASA's list enters E67 (10 December 2026), written before any rerun
E67 held eight of NASA's nine candidate regions: the USGS archive of Mons Mouton Plateau sits behind a captcha that
an automated client is not meant to pass. On 10 December 2026 the owner downloaded by hand the record's file
`A3_9regions-lonlat-simplified.zip` (637,136 bytes, the size the record lists; the record gives no checksum; SHA-256
a0ca63acc829f8e8188bc90217512a81ce4f09c88126ec45efb74be560091b42), which holds the outlines of all nine regions in
longitude and latitude on the 1,737.4 km sphere. This section fixes how the ninth region enters, before any value
of it is computed.

1. **The outline.** The file's polygon for Mons Mouton Plateau (four corners; 4,451.8 km2 in its own attribute
   table) is taken into our map frame with the same stereographic formula as every other position in E67.
2. **The 1 km grid.** USGS's grids for the other eight regions are 1 km cells in the Lunar Polar Stereographic grid
   (scale factor 0.994, false easting and northing 500,000 m). Taking each of the eight outlines into that grid and
   extending its extent outward to whole kilometres gives each USGS grid exactly (all four corners and the cell count,
   eight of eight; checked before this section was written). The ninth grid is made by that rule: E 548,000 to
   626,000 m, N 618,000 to 676,000 m, 78 x 58 = 4,524 cells. The tool repeats the eight-of-eight comparison on every
   run and stops if one differs. The data file says the ninth grid is rebuilt by us, not downloaded.
3. **What is rerun**: the region values, the regions' robustness ranking, check 7 (inside against outside), the
   site pack and the whole-Moon atlas's list of places (E68). Points, skylines, the hourly series and every other
   check are not rerun. The eight regions already held must come out equal to the stored values; if one moves, the
   work stops and is reported.
4. **Check 7.** Its tolerance (area under the curve at least 0.55) was fixed on 4 December and stays; the locked text
   in `results/E67_site_atlas.json` still says eight of the nine regions, and a dated note beside it says the check
   now uses all nine. The result with eight regions (0.4622, fail) is kept in the file beside the new one. The ninth
   region is larger than the other eight together (4,524 cells against 3,865), so it will dominate the inside
   pixels; the result is also given for the eight regions alone. No forecast is written: the eight-region result is
   known, and the reference tool reports 0.60 with all nine on its own 1.5 km cells.
5. E67 stays descriptive: nothing in sections 4 and 5 depends on it.
