# 12. The NEURON Lunar Navigator: what it is, how it works, and what LunarHaul takes from it

Read on 4 December 2026 by LEAD, at the owner's request (a poster, a 20-second clip and ten slides the owner sent,
then the sources they name). Everything below comes from the documents listed in section 7; nothing is from memory.

## 1. What it is
- **NEURON Lunar Navigator**, by Ahmet Duyar (Team NEURON., Bregenz, Austria), built alone for the NASA Space Apps
  Challenge 2026, challenge "lunar landing sites and dates": a tool with which "mission planners, educators and the
  public can compare landing sites and dates side by side" (paper, section 1).
- An R/Shiny web application with a three.js globe; live at
  https://kw1fpt-ahmet-duyar.shinyapps.io/neuron-lunar-navigator/ ; code, derived data, a 14-page technical paper
  and a 7-slide presentation at https://github.com/AhmetDuyar/Lunar-Landing-Site-Navigator-NEURON. (the repository
  name ends with a full stop).
- The paper: *Where and When to Land Near the Lunar South Pole: An Open, Validated Tool for Comparing Landing Sites
  and Dates* (14 pages, 20 references).
- The slides say the entry was not eligible for global judging: "Global Judging needs a team of at least 2
  members", and the author's lesson is "read the rules before you write the first line of code".
- Developed with an AI assistant (Claude, Anthropic); the paper has a section on the workflow and one rule: "the AI
  never types a result. Every number in the app and in this paper is produced by a script from the cited data and
  can be rerun."
- Licence: the repository has **no licence file** (GitHub reports none). Its code and derived data are therefore not
  ours to copy. We read it, cite it, and build our own from the public NASA products it names.

## 2. The three questions it answers
**Where** (long-term, terrain-aware). An absolute score from three criteria, each in percent:
- flat ground c1: the share of LOLA 80 m pixels within 1 km (about 491 pixels) with slope below a limit, 8 degrees
  by default (paper eq. 5);
- long-term sunlight c2 and long-term Earth view c3: the 18.6-year average visibility maps of Mazarico et al.
  (2011), 120 m, read at the exact coordinate by bilinear interpolation (paper section 3.4);
- S = (w1 c1 + w2 c2 + w3 c3) / (w1 + w2 + w3), default weights 4 : 3 : 3, range 0 to 100 (paper eq. 6).
The same formula colours the map, fills the site table and scores NASA's regions. The author first used TOPSIS and
dropped it because "adding a site could reorder the others"; the absolute score depends only on the place itself.

| Point | Latitude | Mean slope | Flat ground | Sun | Earth | Score |
|---|---|---|---|---|---|---|
| Mons Mouton (IM-2 landing position) | 84.79 S | 3.3 deg | 100.0 % | 46.5 % | 91.8 % | 81 |
| Haworth | 86.81 S | 4.8 deg | 78.9 % | 41.4 % | 60.4 % | 62 |
| Connecting Ridge | 89.47 S | 9.1 deg | 45.2 % | 70.9 % | 58.1 % | 57 |
| Nobile Rim 1 | 85.54 S | 9.8 deg | 35.0 % | 66.5 % | 57.9 % | 51 |
| Nobile Rim 2 | 84.20 S | 8.3 deg | 43.5 % | 34.6 % | 32.9 % | 38 |
(paper Table 4; weights 4:3:3, slope limit 8 degrees, values within 1 km). Connecting Ridge, the site of all our
other work, is one of the five: 89.466667 S, 223.333333 E, from Koebel et al. 2012 (the repository's `sites.csv`).

### 2.1 The five points as the reference's `data/sites.csv` states them (to be confirmed at each primary source before use)
| Point | Latitude | East longitude | What the point is, in the reference's words | Primary source it cites |
|---|---|---|---|---|
| Connecting Ridge | -89.466667 | 223.333333 | "Published landing-site point (89°28′S, 136°40′W)"; "NASA 2022 candidate region; not in Oct 2024 list of nine" | Koebel et al. 2012 |
| Haworth | -86.80555 | 338.23425 | "Published landing-site point (highest Sun visibility in region)"; "NASA Oct 2024 candidate region" | ICES-2024-211 |
| Nobile Rim 1 | -85.54419 | 37.62660 | "Published landing-site point" | ICES-2024-211 |
| Nobile Rim 2 | -84.20156 | 60.69989 | "Published optimum of TOPSIS ranking (1,247 points)" | Peña-Asensio et al. 2025 |
| Mons Mouton | -84.7906 | 29.1957 | "Measured landing position of IM-2 Athena (LROC)"; "IM-2 landed here 2025-03-06" | LROC featured image 1408, "IM-2 Athena seen obliquely" (2025) |
The file also carries two literature illumination values: Connecting Ridge 85.7 % ("Integral solar illumination,
Kaguya LALT DEM, 2016 epoch", Koebel et al.) and Haworth 70.32 % ("Sun visibility fraction reported for this
point", ICES-2024-211). These coordinates are a third party's transcription: each is opened at its primary source
by BACKEND before it enters our files, and a point whose source cannot be opened is marked so.

**When** (hour by hour, never used to rank a site). JPL DE421 with librations, hourly from 2026 to 2030 (43,824
epochs), light-time corrected, rotated to the Moon's Mean Earth frame; Earth's direction taken from the surface
point (parallax up to 0.28 degrees); a body counts as up when its centre is above the **real skyline**. The skyline:
for each azimuth, march along the great circle from 2 m above the ground to 150 km on the LOLA 80 m elevation model
(LDEM_80S_80MPP_ADJ), with the Moon's curvature; steps of 80 m to 5 km, 320 m to 30 km, 1,280 m beyond; 1 degree
azimuth steps (paper eq. 3). Reported per window: the shares of time with Sun, with Earth and with both; the
longest night, the longest radio blackout, the longest window with both; the time left until sunset and Earthset.
Examples in the slides: Mons Mouton's longest unbroken window with power and radio is 374 h; at Connecting Ridge
the Sun stays above the skyline the whole month of 14 Nov to 13 Dec 2026; at Nobile Rim 2 both are up 5.2 % of
the time where a smooth Moon says 43.5 %.
Two bounds explain the pole: the Sun's highest elevation is 90 - |lat| + 1.59 degrees and Earth's is at most
90 - |lat| + 6.86 degrees (paper eq. 2); on a smooth Moon the Sun is up about half the time everywhere, so the
differences between sites come from terrain.

**How sure.** (a) Robustness: 10,000 weight vectors drawn uniformly on the simplex (Dirichlet(1,1,1)), each with
slope limits of 5, 8, 10 and 15 degrees: 40,000 scenarios; reported as the probability of each rank per site (paper
eq. 7). Mons Mouton is first in 82.6 % and never below third. For NASA's nine regions: Mons Mouton Plateau first in
84.5 %, Slater Plain in 15.0 %. (b) Seven checks against data the author did not produce (paper Table 7):
1. Ephemeris: DE421 directions against the IAU 2015 rotation model, 43,824 epochs: largest difference 0.00403
   degrees (tolerance 0.01); the eclipse of 3 March 2026 reproduced.
2. A published study: 12 points on Nobile Rim 2 (Peña-Asensio et al. 2025): Earth visibility r = 0.998, mean
   difference 0.9 points.
3. Two code paths: stratified samples against all 80 m pixels within 1 km: at most 0.28 degrees of mean slope and
   3.6 points of flat ground apart.
4. Literature: illumination at Connecting Ridge 83.4 % against 85.7 % (Koebel et al.); at Haworth 50.0 % against
   70.3 %, "unresolved" (reported, not tuned away).
5. NASA's regions: the score inside the nine regions against outside: median 41.7 against 34.4, AUC 0.60,
   p = 1.5e-90 (3,609 against 58,175 cells).
6. Landings: the 80 m slope at IM-1's measured position is 11 degrees against about 12 reported after it tipped
   over; IM-2 landed on 2.7 degrees and tipped in a small crater one 80 m pixel cannot resolve.
7. NASA's light maps: sunlight and Earth view counted with the author's own skylines at 1,500 random points
   against Mazarico et al.: Sun r = 0.997 (mean difference 0.8 points), Earth r = 0.997 (1.2 points); the same
   comparison without terrain gives r = -0.13.

## 3. The small neural network
The full elevation model is 231 MB, too large for a web page. A network with two hidden layers of 48 units (3,121
parameters, 68 kB) predicts the skyline from a 1.28 km version of the model (under 1 MB): 14 inputs per azimuth,
mainly the elevation angles of eight coarse terrain samples between 1 km and 128 km, and it predicts the correction
to the largest of them. Trained on 20,000 random points between 83.5 and 90 S (720,000 point-azimuth pairs),
validated by five-fold cross-validation over 30 km blocks so test terrain is never near training terrain: mean
error 0.94 degrees against 1.47 for the coarse terrain alone and 5.5 with no terrain; 0.26 ms per full skyline.
Compared with a linear model, a random forest (391 MB) and gradient boosting (2.2 MB, 5.8 ms). Where it did not
help is stated: on the seven curated summits it is not better than coarse terrain (1.54 against 1.40 degrees), so
curated sites always use the exact horizon. A classifier trained on NASA's regions was left disabled because it
would have made check 5 circular.

## 4. The interface (from the clip, the slides and the paper's section 7)
- A start page, then three steps: **Where**, **When**, **How sure**, plus Sources.
- Where: the south-polar cap on a globe, coloured by a chosen layer (landing score, flat ground, long-term
  sunlight, long-term Earth view, window Sun, window Earth); display options (graticule, site labels, Sun shading,
  imagery, LOLA relief, Artemis regions, previous landings); a slope-limit control; three weight sliders (terrain
  safety, power, direct-to-Earth); a ranked site comparison (flat, Sun, Earth, score); a card for the selected site
  with position, flat ground, long-term Sun and Earth, longest night and blackout, and an "Open dossier" button.
- The dossier: "Ground truth around the site": a map of the surroundings with a 1 km circle and four layers at one
  point (relief, flat ground, light, slope, with a 2 km scale bar and an arrow to the pole), a slope histogram
  coloured below and above the limit, the three shares; then "When to land": bars for 12 lunar months and the
  selected window hour by hour.
- When: all sites over the same window, or one site over twelve months; the start date moves by one lunar month.
- How sure: the checks and the rank distributions.
- Each value is labelled as computed with terrain, measured, or from the literature, and each window value says
  whether its skyline is exact or predicted.
- 35 earlier and planned landings as pins (NSSDCA table, LROC positions), and the outlines of NASA's nine regions
  (USGS 1 km grids, McClernan 2024, doi:10.5066/P1MEQ6UK, CC0).

## 5. Its stated limits
The elevation model ends at 80 S, so skylines to the north miss terrain beyond the edge for sites near 84 S; the
network extrapolates outside 83.5 to 90 S and is weak on summits; the map's window layers still use a smooth Moon;
80 m cannot resolve boulders or small craters (IM-2); "site certification requires 5 m or 1 m data and LROC images";
any weighting is a choice. "Research prototype, not for operational mission planning. No NASA endorsement implied."
The README adds that since February 2026 Artemis III is an Earth-orbit test and the first crewed landing is planned
as Artemis IV (2028).

## 6. What LunarHaul takes from it, and what ours adds
**Take (as method, with citation; no code or data copied):**
1. Three questions on one page: where, when, how sure. Site comparison (long-term averages) kept strictly apart
   from timing (hour by hour).
2. The absolute score, not a relative ranking, with the weights and the slope limit in the visitor's hands.
3. Rank distributions over 40,000 scenarios instead of one ranking.
4. Checks against data we did not produce, including the ones that come out badly, reported as they are.
5. Every value labelled with where it comes from, and whether a skyline is exact or predicted.
6. The lesson on rules: the Moon Base Challenge requires teams of two to five U.S.-based students with a coach
   (note 04 section 2). It is the same kind of rule that made this entry ineligible.
**We already have, independently** (`tools/illumination/sun_link.py`, `tools/comms/earth_link.py`): SPICE with DE440
and the mean-Earth frame, the same LOLA 80 m model, full-circle horizons every 0.5 degrees out to 250 km with the
5 m site tile inside 8 km, the visible fraction of the solar disc, and a check against the PGDA average-illumination
map. So ours is a second, independent implementation, and the two can be compared point by point.
**Ours adds:**
1. An eighth check that neither side could do alone: our values for the same five points against the paper's Table 4.
2. The 5 m terrain (PGDA product 90) inside the 1 km disc where it exists, beside the 80 m value, so the page can
   show what the coarser map hides (the IM-2 lesson).
3. Logistics, which no site tool has: for a site with 5 m terrain, whether a landing pad can stand where the base is
   out of reach of its spray (the ejecta shadow map, E60/E61), and what the haul between pad and base costs.
4. The Moon Base question rather than the single landing: a base wants flat ground, light and Earth, and also room
   for pads, roads between them, and shelter on landing day.
5. A reading level for a 12-year-old, in our own design.
**A stretch, if time allows:** a small skyline network of our own for "any point" timing in the browser, trained and
tested the way section 3 describes, and reported the same way: where it helps and where it does not.

## 7. Sources read
| Source | What | Status |
|---|---|---|
| The owner's poster, 20-second clip and ten slides (4 Dec 2026) | the interface and the story | viewed in full (frames kept unpublished in `.team/drafts/reference_site_explorer/`) |
| https://github.com/AhmetDuyar/Lunar-Landing-Site-Navigator-NEURON. | README.md (pushed 15 Nov 2026) | read in full |
| same, `docs/NEURON_technical_paper.pdf` | the 14-page paper | read: pages 1 to 8 and 11 to 13 in full; pages 9, 10 and 14 (figures, the surrogate appendix, references 1 to 20) in part |
| same, `data/sites.csv` | the five candidate points and their sources | read in full |
| same, `ANALYSIS.md`, `DATA_PROVENANCE.md`, `data/sources.json`, `data/landings.csv`, the validation JSON files, `docs/NEURON_presentation.pdf` | analysis notes, provenance of every dataset, the 35 landings | downloaded; not yet read (queued for the data-sources reader) |
| The live application | the running tool | not yet opened |
Primary data products it names, to be opened from their own archives: JPL DE421 (Folkner et al. 2009); NAIF
`moon_080317.tf`; IAU WGCCRE 2015 (Archinal et al.); LOLA south-pole slope, hillshade and elevation at 80 m (Smith
et al.; Barker et al., PGDA); Mazarico et al. 2011 average visibility (PGDA product 69); USGS Artemis III region
grids (McClernan 2024); the NSSDCA landing table (Williams); LROC landing coordinates (Wagner et al.); NASA's news
release of 28 October 2024 on the nine regions; George et al., LPSC 2026; Koebel et al. 2012; ICES-2024-211;
Peña-Asensio et al. 2025; Thomson et al. on IM-1; NASA SVS CGI Moon Kit (base map).
