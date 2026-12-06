# P4 article: notes

The article edition of P4 (`paper/ARTICLE_FORMAT.md`): `article.html` and `terrain_and_landing_ejecta_article.pdf`,
built by `build_article.py` from the five part files and the figures of `figures.py`. Title as fixed by LEAD on
5 December 2026 (`paper/p4/NOTES.md`, "Reframe after E60"): "How Much Does Terrain Shield a Moon Base from Landing
Ejecta? Direct-Path Maps, Pad Siting and Road Closures on South-Pole Terrain".

Built state of the last build (5 December 2026, after the referee revision of section 9; no `--allow-pending`;
`article_report.json` holds the counts): 29 pages, 11,996 words of running text (abstract to conclusion, without
tables, captions and equations; the captions hold 1,749 more), abstract 247 words, 14 figures (2 schematics, 1 of the
setting, 11 of results), 8 tables (10, 10, 12, 6, 4, 7, 4, 12 rows), 57 references, 6 numbered equations, no
appendix, 330 placeholders, 819 values, 0 pending. All three experiments (E60, E61, E62) and the second count of
vehicle-steps (PREREG7 section 19, in `results/E62_closures.json`) are in.

Since the extended technical report exists (`paper/p4/terrain_and_landing_ejecta_p4.pdf`, built by `paper/p4/build_p4.py`,
which imports this build's values), the date line and the last sentence of the introduction point to it, as the
articles of P1 to P3 do; the layout file is unchanged (29 pages, no layout note).

After the referee read of the report (`reports/referee_phase7_p4_report.md`) the sentences that the article shares with it were
corrected here too, each addition with a cut of the same length nearby: the corrections for the speed band are "exact within the
map's range" (M1); equation (6) is called an upper value (S2); "(95 % intervals)" in 4.5 and the level in Tables 7 and 8 (S4);
"an unregistered sorting", "a description" for the same-landings value and three more descriptions in Table 4 (S5); "This agrees
with the cone result: nearly every place ..." (S6); "almost the same road ... 525 km h against 528 km h" (N8); 9.5 steps in place
of 9.2 (N9); "secondary ejecta" in the abstract, the conclusion and the other short forms (N11). Cut for it: "The argument is
short.", "as in NASA's layout", "that are not tests", "by route" in the conclusion, the tails "in any of these" and "in any
variant", and wording in the abstract and in one sentence of 4.5. `P4A-CLO2-T-FREE` is no longer printed.

Run:

    .venv/Scripts/python paper/p4/article/build_article.py [--no-pdf] [--no-figures] [--reflow] [--preview DIR]
    .venv/Scripts/python paper/p4/article/build_article.py --list-values          # every {{P4A-...}} value
    .venv/Scripts/python paper/p4/article/figures.py [fig04 ...]                  # one figure or all

`article_layout.json` was written by `--reflow` on the revised text, with one value set by hand afterwards:
`fig-checks` is 1, not the 2 that `--reflow` finds, because 2 puts Figure 14 under the heading of 4.8. A later
`--reflow` writes 2 again; set it back to 1 and build once more (no layout note results, 29 pages).

## 1. What the article is, against the long draft

The long draft (`paper/p4/part1_front.html` to `part5_back.html`) was written before E60 ran, around the premise
"hide behind the hill". The article is a new text around the question of the reframe: how much of a base terrain
takes out of the direct path, and what a closure rule drawn from the terrain costs. From the draft it reuses the
survey of prior work (shortened to two tables and four subsections), the equations of the path, the wall and the
cone, the list of what is not modelled and the reference list. It does not reuse the framing, the key-points box,
the plain-language summary or Proposition numbering.

| What the article leaves out or shortens | Where it lives |
|---|---|
| The full table of launch conditions in print (15 rows) and of separation distances (17 rows) | Draft sections 2.1 and 2.2; the article keeps 10 rows of each |
| The proof of the wall result in full, the per-speed form and its two limits, the proof of the cone | Draft section 3.1; the article gives the argument in five sentences and the cone in two |
| The exposure index (a count of sampled paths) | `results/E60_ejecta_shadow.json`; one sentence in the article's 3.2 and the sampler check in 4.7 |
| Shares for the 4 m, 6 m and 20 m assets, and within 200 m and 2,000 m, per variant | The results file; Figure 5 shows 2 m and 30 m, the text a few values |
| The sweep of the range limit to 5,000 m | The results file (keys `P4A-SH-..-5K` exist and are not used); one sentence in 3.8 with a check |
| The Pareto front of route distance against the exposure index | `results/E61_pad_siting.json`; the article shows candidates by route distance instead (Figure 10) |
| Berm heights per site (BACKEND's table in `.team/reports.md`, B-126) | Figure 13 shows them as small marks; the text gives the height for every site |
| The 0.5 km pads' berm heights, the 3.3 m reading of NASA's berm in its pit | The results file |
| Kilometres and energy by pad distance except for the 2 km pads | The results file |
| The radio-rule check, the launch-cone check per pad, the plane check with a speed cap | The results file; Figure 14a shows the last |
| Closures in the second- and third-phase scenarios in full, the 200 m circle, the 0-3 and 0-12 bands as closure rules, lift-off windows on and off, vehicle-hours sheltering, closures against no closures at all | `results/E62_closures.json` (`cells`, `pairs`, `descriptions_not_tests`); the article gives the first-phase scenario, Figure 12 and three sentences |
| NASA's architecture gaps in detail, the policy layer on safety zones, the site-selection tools in detail | Draft sections 2.4 and 2.5 |

## 2. Where the numbers come from

P4's report build holds almost no values, so `build_article.py` reads the results files itself:
`article_values` (E60), `siting_values` (E61) and `closure_values` (E62). There are 227 `check(...)` statements,
several inside loops; the build stops if the wording is contradicted. Design constants (bands, speeds, landing circle,
terrain error, stand-off, asset heights, grid) are read from E60's `parameters`, the berm geometry from E61's
`berm.geometry`.

Typed numbers, all with a citation: figures quoted from the literature (the two tables of Section 2, the Apollo
angles, NASA's berm and landing-accuracy figures); the wording of the registration in Table 4 and in 3.7 (15 %, 5 %, half and twice the default window; the radii of 200 and 2,000 m, the 20,000 resamples and the
bracket of the bowl check now come from keys); the 100 m grid of
candidate posts, the 5 degree slope test over a 100 m disc and the 100 m spacing of road samples, which the results
file gives only inside sentences; "1 km" where it names NASA's circle. `--list-literals` lists them all.

Computed by the build from file values, not stored in a file: the cone heights per kilometre (equation 5), the drop
of the sphere at 1 and 3 km, level-ground ranges at 10 and 100 m/s, the plane range of NASA's case, the elevation of
the base seen from the pads, the road-sample counts inside 1,000 m and with a direct path (from
`road_samples_detail`), and the launch-cone description of 4.4 (the share of pad-site pairs with no direct path
whose site is above the cone as seen from the pad centre). The last is labelled in the text as a description added
after the results.

## 3. What E60 and E61 made the text say differently from the reframe note

1. **"Little" holds within 1 km of the two baseline pads, not everywhere.** Within 3,000 m of PAD_B 28.4 % (0-3) and
   21.9 % (0-6) of the ground has no direct path for a 2 m asset, and 0.7 % at 0-12. Under PAD_B the base itself has
   no direct path at its own 4 m in the 0-3 and 0-6 bands (critical height 5.3 m at 0-6), as have five and three of
   the seven sites. The text says so (4.1) and explains it by height: the base is 78 m above PAD_B.
2. **The landing circle removes "most" at PAD_A (22.5 % to 1.0 %), about half at PAD_B (28.5 % to 15.1 %).** The
   stand-off removes nothing at PAD_A and 0.08 points at PAD_B; the terrain error 0.2 and 3.8 points.
3. **Watch points: none in the registered 0-6 band, but 130 at PAD_B in the 0-3 band** (503 with a sight line to a
   4 m lander body), all 130 above the launch cone. The reframe's "no watch point exists within 1 km" is true of the
   registered band only; the text reports the 0-3 band beside it.
4. **The result rests on the slow end of the speed band.** With speeds from 100 m/s instead of 10 m/s, 59.9 % and
   75.8 % of the ground within 1 km would have no direct path (0-3), and about 60 % in every band. Nothing else in
   the sweeps matters. The text makes this a finding (4.2) and a limitation.
5. **Among the 296 candidates the ground varies widely**: the 0-6 share within 1 km of the pad has a median of 3.7 %
   and a maximum of 98.8 % (a pad in a hollow 366 m below the base). 65 candidates leave every site with no direct
   path at 0-6, all beyond 2 km and at least 236 m below the base. The text's reading: terrain helps with distance
   and height, not instead of distance.
6. **The order of findings**: kept as in the reframe note (map, conditions, watch points, siting, closures, berms).
   Finding 5 (closures) opens with the geometry from E60 and E62's places, then the registered test clause by clause,
   then the descriptions; its headline is "the circle is not a shield, and the procedure matters more than the map".
7. **Checks that did not pass as registered**: on the gridded wall map, three of nine edges (regions shorter than
   two cells) are 1.0 to 1.5 cells short, beyond the registered one cell, on the side of "direct path"; the file
   recorded the check as passed with a note when the text was written; since BACKEND's correction of 5 December
   (B-139) `checks.wall.map.pass` is false, and the build checks that flag. The crater case of Anderson et al.'s figure
   was not compared (its profile is not in their paper). PAD_B's 0-3 share is not fully converged in the number of
   touchdown points (15.1 % with 61, 14.8 % with 127).

8. **E62 (closures), against LEAD's orientation note.** The file agrees with it: H19 "not supported", clause (a)
   holds (+0.6 %, 90 % interval -0.9 to +2.6 %), (b) fails (1,094 against 528 km h), (c) fails (7.8 against 173.0
   steps per run, in 30 of 30 seeds under both rules). Said differently or added in the text: (i) the terrain rule
   "cut at 1,000 m" is not named in PREREG7 section 17 (its descriptions are the 0-3 and 0-12 bands and the radius
   rule without lift-off windows); the text calls it "a further description, which the registration does not name";
   (ii) in the second-phase scenario the delay under the terrain rule is higher by +6.2 % (90 % interval +2.0 to
   +10.3 %), not equal within the margin; the text says so in one sentence; (iii) the closing time is "the window of
   the radius rule in our companion paper" (0.75 h), because section 17 says that the engine has no default of its
   own, where section 10.7 said "the engine's existing default"; (iv) the geometry sentence of 4.5 gives road length
   from E62's places (58.2 of 58.3 km at pad A against 36.2 km in the circle) beside E60's road samples (590 of
   590), which count sites and both directions of a leg slightly differently; (v) the unit is road kilometre-hours
   per run, and the registered wording "road-hours closed" is kept only in Table 4 and explained in 3.7.

9. **The second count of vehicle-steps (PREREG7 section 19; referee finding 1).** For pad A the terrain rule has no
   open site within the range limit and sends idle vehicles to the shadowed-crater site, 3,111 m from the pad, which
   is open only because it lies beyond the limit and which has a direct path in every band when E60 evaluates it as
   a fixed site. The registered count (clause c) judges a place as the rule does and leaves those vehicles out: 7.8
   against 173.0 steps per run, "22 times fewer". The second count judges every fixed site by E60's own state: 17.4
   against 173.0 (difference -156, 95 % interval -179 to -132), about 10 times fewer; 9.5 of the 9.7 added steps are
   vehicles standing at the rule's own shelter, 9.1 of them sent there by the rule. The cut rule and the 1,000 m
   circle gain nothing, so the share of the fall reached by the procedure is 99 % by the second count (93 % by the
   registered). The text gives both counts wherever 7.8, "22 times" or 93 % appears and leads with the second count
   in the introduction, 5.1 and the conclusion. H19 is unchanged.

## 4. Assumptions and choices made by the writer

- The map figure (Figure 4) is drawn from E60's cached arrays `.cache/ejecta/map_PAD_A.npz` and `map_PAD_B.npz`
  (named by `design.map_arrays`; not in the repository). `figures.py` checks that the arrays give the shares of the
  results file and stops if the cache is missing or stale. `data/site/landing_safety.json` (60 m cells, one window)
  was not used; Data and Code Availability names it as not a registered result.
- Sites are numbered 1 to 7 in the maps (key in Figure 3b), because their names overlap near the base.
- "Pad A" and "pad B" are PAD_A and PAD_B; scenarios are called first-, second- and third-phase scenarios in the
  text (no MB code is printed), because the format forbids codes in running text.
- The route distance of the baseline pads is not printed from E60 (976.8 and 1,074.3 m, one route of the network);
  E61's mean over five lighting cases (1,022 and 1,110 m) is used where a route distance of the 1 km pads is given.
- Relative differences of the engine description are printed with their sign ("changes by +25 %"); the abstract
  alone prints the 2 km value without sign after "raise" (`P4A-ENG-PCT-2K`, with a check that the interval is above zero).
- Wording rules checked by the build (`check_wording`): outside quotation marks no "safe", "shielded from ejecta" or
  "protected"; every paragraph and caption that prints a share of ground says what is "not modelled"; no long dash.
  Table cells are exempt from the second rule.
- No appendix. Six equations.
- Figure 2 sits after the first equations of 3.1 (not right after its first mention), so that page 6 fills.
- In 4.4 Table 5 stands before Figure 9 in the part file, although Figure 9 is cited first: with the figure first,
  page 16 ended 60 mm early and the reflow could not move the figure past the table.

## 5. Pending

None. `PENDING` in `build_article.py` and `PENDING_FIGS` in `figures.py` are empty; the mechanism stays (a key or a
figure listed there prints as a marked `[[PENDING name]]` or a grey slot only with `--allow-pending`, and the build
stops when its file lands without a composer or a drawing function).

## 6. Figures

| No. in article | File | Kind | Source |
|---|---|---|---|
| 1 | fig01_geometry | schematic | E60 parameters (labels); shapes are a sketch |
| 2 | fig02_method | schematic | E60 design, checks, hypotheses (counts, verdicts); H18 from E61, H19 from E62 |
| 3 | fig03_site | setting | E60 design and candidates; terrain pack; route samples |
| 4 | fig04_map | result | E60 map arrays (cache), checked against the results file |
| 5 | fig05_shares | result | E60 baseline, area shares |
| 6 | fig07_sites | result | E60 baseline, fixed sites |
| 7 | fig06_conditions | result | E60 baseline variants and sweeps |
| 8 | fig09_roads_watch | result | E60 road samples, watch points |
| 9 | fig08_candidates | result | E60 candidates, H17 table |
| 10 | fig11_siting_route | result | E61 candidates, counts, pads used up |
| 11 | fig12_pad_distance | result | E61 engine description |
| 12 | fig14_closures | result | E62 cells (first-phase scenario, baseline window); panel (c) adds the steps of the second count from `direct_path_steps_sites_by_E60.cells[]` as a cross-hatched segment |
| 13 | fig13_berm | result | E61 berm scans |
| 14 | fig10_checks | result | E60 checks |

File numbers follow the order in which the figures were written, not the order of the article.

## 7. References: reading status of each entry cited

57 of the 59 entries of `paper/p4/NOTES.md` are cited (not cited: 42 and 43, both title only). By status: read in
full 23, read in part 19, abstract only 10, own work 5. The status is printed with each entry. Statements that rest
on an abstract say so in the text where it matters (Sections 2.1, 2.2, 2.3, 2.4, 3.3, 3.7, 5.3). "No." is the number in the
article, "Key" the number in `paper/p4/NOTES.md`.

| No. | Key | Entry | Status |
|---|---|---|---|
| 1 | 1 | NASA, Moon Base User's Guide | Read in full |
| 2 | 24 | Immer et al. 2011 | Read in part |
| 3 | 26 | Metzger 2024, part 2 | Read in part |
| 4 | 25 | Metzger 2024, part 1 | Read in part |
| 5 | 32 | Watkins et al. 2021 | Read in full |
| 6 | 31 | Metzger et al. 2009 | Read in part |
| 7 | 8 | Anderson, Saxena, Metzger 2026 | Read in full |
| 8 | 4 | NASA, Lunar Mobility Drivers and Needs | Read in full |
| 9 | 5 | NASA, briefing on mobility and logistics | Read in full |
| 10 | 12 | Hilburger et al. 2026 | Read in full |
| 11 | 3 | NASA podcast, The Moon Base | Read in full |
| 12 | 2 | Swiney, Hernandez 2022, policy analysis | Read in full |
| 13 | 6 | Rahimov, Where the Lander Lands | Own work |
| 14 | 9 | Batcheldor, Mantovani 2023 (paper) | Abstract only |
| 15 | 10 | Batcheldor, Mantovani 2022 (slides) | Read in full |
| 16 | 13 | TechPort, LUNEXT | Read in full |
| 17 | 11 | Gelino et al. 2026 | Read in full |
| 18 | 58 | Research notes, NASA's Moon Base | Own work |
| 19 | 16 | NASA, EHP concept of operations | Read in full |
| 20 | 41 | Barker et al. 2021 | Read in part |
| 21 | 57 | Pre-registration PREREG7 | Own work |
| 22 | 28 | Lane, Metzger 2012 | Read in part |
| 23 | 33 | Weisberger et al. 2026 | Read in part |
| 24 | 34 | Danehy et al. 2026 | Read in part |
| 25 | 29 | Fontes et al. 2022 | Abstract only |
| 26 | 30 | Wittal et al. 2020 | Read in part |
| 27 | 47 | NASA, Safe and Precise Landing | Read in full |
| 28 | 37 | TechPort, PEKEER | Read in full |
| 29 | 35 | Kemmerer et al. 2026 | Read in part |
| 30 | 36 | NASA article on plume tests | Read in full |
| 31 | 21 | NASA data gaps CY26 | Read in part |
| 32 | 20 | NASA technology gaps | Read in part |
| 33 | 44 | Akin 2023 | Abstract only |
| 34 | 46 | NASA JSC, habitat transport | Read in part |
| 35 | 45 | Krawciw et al. 2026 | Read in full |
| 36 | 48 | Batcheldor, Mantovani, Wittal 2021 (poster) | Read in full |
| 37 | 14 | TechPort, site prep study | Read in full |
| 38 | 15 | Metzger, Autry 2023 | Read in part |
| 39 | 22 | NASA, IPEx page | Read in full |
| 40 | 56 | NASA, Lunabotics article | Read in full |
| 41 | 17 | NASA, Lunar Surface Data Book | Read in full |
| 42 | 18 | NASA, Architecture Definition Document | Read in part |
| 43 | 19 | NASA, objective mapping tables | Read in part |
| 44 | 23 | Garcia-Galan, Merancy et al. 2026 | Read in full |
| 45 | 7 | Rahimov, Rules of the Road | Own work |
| 46 | 50 | Peña-Asensio et al. 2025 | Abstract only |
| 47 | 51 | Duyar 2026 | Read in part |
| 48 | 49 | Menges, Cannon 2026 | Abstract only |
| 49 | 52 | O'Hara, Matty 2023 | Abstract only |
| 50 | 53 | Raya-Armenta et al. 2023 | Abstract only |
| 51 | 59 | Rahimov, Who Hauls the Habitat? | Own work |
| 52 | 55 | TechPort, VSAT | Read in part |
| 53 | 54 | TechPort, Tall Lunar Tower | Read in full |
| 54 | 27 | Lane, Metzger 2015 | Read in part |
| 55 | 38 | Sarwar et al. 2025 | Abstract only |
| 56 | 39 | Morris et al. 2015 | Abstract only |
| 57 | 40 | Qiao et al. 2023 | Abstract only |

The three source statements the referee asked to be checked or hedged (finding 27): the "about a tenth" of fast
dust that falls back (Wittal et al., read in part) is no longer printed, the sentence of 3.3 says only that the
fastest dust returns from any direction; the 229 million dollars of Metzger and Autry is printed as "by its
abstract" and is a quotation in research note 04 ("a budgeted line-item cost of $229M"); the radii "100 m and 50 m
for the crewed landers" are a quotation of the policy analysis in research note 09 ("landing radius of 100m for HLS A
and 50m for Option B and SLD", p. 15) and are kept. The sources themselves were not re-opened.

## 8. Not verified

- The pages that hold Figure 12 and Table 6 (19 and 20), and pages 16, 18, 21 and 22, were looked at as images
  after the last render; the other pages were not looked at again, and no page was read line by line in the PDF.
- Only Figure 12 (`fig14_closures`) was redrawn for the referee revision. A full run of `figures.py` on the same day
  left the other 13 figure files byte for byte as committed.
- The sibling builds were not run: no shared module was changed.
- The test suite was not run (as asked).
- E61's and E62's files are used as committed on 5 December 2026 (`complete: true`); if BACKEND reruns one, the
  build recomputes the values and stops where a check no longer holds.
- Whether the "cut at 1,000 m" description was fixed before the closure runs is known only from LEAD's note to
  BACKEND of 5 December, 10:30 (`.team/inbox-backend.md`); PREREG7 section 17 does not name it.

## 9. The referee revision (5 December 2026)

`reports/referee_phase7_p4.md`: 29 findings, all accepted by LEAD, all applied. Every new number is a placeholder with
a check in `build_article.py`.

| No. | What changed, and where |
|---|---|
| 1 | The shelter of pad A and the lower bound: 3.7 (no site within the range limit is open for pad A; vehicles go to the shadowed-crater site, open only because it is 3,111 m away, with a direct path in every band as a fixed site; the registered count is a lower bound; the second count defined), 4.5 (clause c "by the registered count"; a paragraph with the second count; the procedure share by both counts), Table 6 (a column for each count), Figure 12 caption, Table 7 (H19 row), Table 8 (two rows), 5.1, 5.5, the introduction and the conclusion. Keys `P4A-CLO2-*`, `P4A-CLO-FOLD-REG`, `P4A-CLO-SHELTER-A-M` |
| 2 | "at equal delay in the first-phase scenario and about 6 % more in the second": abstract, introduction, 5.1, conclusion, Table 8; 4.5 gives +0.88 h [0.18, 1.90] (`P4A-CLO-P2-*`) |
| 3 | 4.5: vehicle-hours sheltering 33.1 against 12.1, 64 km more driven per run (+61 %), deliveries do not differ, steps at the pad itself 2.2 against 5.1; Table 6 has a sheltering column |
| 4 | 4.4 (slope 3.9 degrees, the base 91 m above at 6.1 degrees, the Apollo sheet at 8.1; "partly" is a verdict under the registered definition) and 5.5 (bands measured from the horizontal) |
| 5 | Abstract ("the layout's two pads, placed by distance", the candidates' medians beside them); 4.4 has a paragraph with median and maximum in both bands and "only 16 candidates have less such ground than pad A" |
| 6 | "removes 95 % ... at one pad and about half at the other": abstract, introduction, 4.2, conclusion, Table 8 |
| 7 | 4.4 (five candidates 806 to 985 m from the base fail only at the oxygen plant and the shadowed crater; computed in the build from `candidates.critical_height_m`) and 5.1 ("Under the registered condition, which counts the two outlying sites, ...") |
| 8 | 4.1 (the lowest path passes 5.3 m above the base: over a habitat of 4 m and through a mast of 10 m or a tower of 30 m) and 5.5 |
| 9 | Introduction: the searches that were not available are named; "no closure rule drawn from terrain and priced in traffic" |
| 10 | 5.3 ("as far as the abstracts and the one paper that we read show"), 3.3 ("as far as the abstracts of two simulation studies show"), 5.2 ("we made no comparison with their case"), 2.4 |
| 11 | 4.7: "has a single threshold ... which falls inside the bracket"; "their one crater case is not reproduced" |
| 12 | 4.7: "The numerical choices pull in two directions", with both directions and their numbers |
| 13 | Abstract and conclusion: "Described after the results, not tested" for the pad-distance delay and the berm heights; 3.6 and the Figure 13 caption describe the probe as PREREG7 section 16 does; 4.6 names the band of the centred-landing heights and gives the 3 m of the 0 to 20 degree band; 5.5 |
| 14 | 4.3 heading and "Road samples with no direct path are as scarce"; 4.4 heading "the pads that meet the condition"; 4.3 no longer says "is reached by no grain"; conclusion "check the launch cone first"; introduction "a berm can cut the direct path where the terrain does not"; 3.5 gives "shelter point" only as the registration's name and says why it is avoided; 4.2, second paragraph, names what is not modelled |
| 15 | 3.2 and Table 3: "one RMS ... not a bound, and no larger value was swept"; 5.5: a state decided by less would change, with the science site's margin of 0.04 m |
| 16 | 3.8, new paragraph (the "shadows that vanish" clause happened; NASA's berm layout as a second engine baseline was not run; the range-limit sweep); Table 6 carries the three descriptions of section 17.3; the lead factor 1.25 is named as assumed in 3.7 and 5.5 |
| 17 | 4.5: "Another 18.5 are vehicles standing free at a place with a direct path; the file does not record where" |
| 18 | 4.5 prints the 95 % interval of the second-phase difference (+6.2 % [+1.5 %, +11.1 %]) |
| 19 | 4.4: the interval of the 0.5 km pads "reaches beyond the 15 % that the untested expectation named, and a description is not read against the threshold" |
| 20 | Introduction, third finding: Figure 8 only |
| 21 | 4.4: "under all three readings by route, as under the four by straight line of Table 5" |
| 22 | 4.6: 11.9 m (the unrounded value rounded half up) |
| 23 | Nothing in the text; the build now checks that `checks.wall.map.pass` is false |
| 24 | 2.1 "In the sources we read, no ..."; 2.4 "The NASA documents that we read say ..." |
| 25 | Data and Code Availability names sections 10 and 17 and the descriptions of sections 16, 18 and 19; the reference entry of the registration is reworded (`INTERNAL` in the build) |
| 26 | Figure 1 caption: "radially outward, in every compass direction" |
| 27 | Section 2 prints 57 references and 10 abstracts from keys; the three source statements: see section 7 |
| 28 | All ten: the stand-off is defined where it first appears (3.2); "the logistics engine" and "urgent cargo" are defined in the introduction, the marketplace dispatch rule in 3.6, "baseline pads" in the introduction; no MB code; "For a taller asset the share is smaller"; the watch-point and the vehicle-step sentences are rewritten; "a scheduled block of other work"; "the 0 to 6 degree band, the band of the registered test" |
| 29 | The radii 200 and 2,000 m, the 20,000 resamples and the bowl bracket come from keys |

What was cut to make room (the referee's additions took the body to 13,016 words; it is 11,990). No limitation, no
failed check and no verdict was cut.

- 2.1: the paragraph on three effects that a geometric model leaves out (125 words); the same effects with the same
  sources are in 3.3. The other paragraphs of Section 2 were shortened by 30 to 55 words each (wording, second
  examples, repeated attributions).
- Introduction: the paragraph "Several things are outside this paper" is two sentences; the paragraphs on the
  distance in print and on prior work lost about 20 words each.
- 3.8: the list of the checks (it is in 4.7); 3.1, 3.2, 3.4, 3.5: wording.
- 4.7: the largest wall difference, the radii of the bowl check, the details of NASA's printed case (directions
  stopped near the launch point, where the rest first meet ground on coarser terrain) and "the map never shows the
  state beyond the closed form" (kept as "on the side of 'direct path'"). The three map edges that fail the
  registered tolerance, the crater case that was not compared and the share that has not settled stay.
- 4.4: the delays of the 3 and 5 km pads are "change it by more" (Figure 11 shows them); the paragraph on pads used
  up by parked landers is shorter.
- 4.1, 4.2, 5.2, 5.3 and the closing paragraph of the conclusion: wording; repeated statements of what is not
  modelled where the same paragraph already had one.

## 10. The source audit (6 December 2026)

`paper/p4/SOURCE_AUDIT.md` covers Sections 1 and 2 of the article and the reference entries. Three changes in
`part2_related.html`, each with a cut of the same length in its paragraph, so the body stays at 11,996 words:

- 2.1: "NASA says that it" is "NASA's 2023 paper says it" (the white paper predates the flight imagery of March 2025);
  cut: "taken" in "an assumed band taken from".
- 2.4: "two studies of habitat siting list the distance to landing sites among their criteria" is "one lists nearness
  to landing sites for a habitat, and one trades distance between power sites" (the second study places solar power
  sites; research note 11, section 6); cut: "own" in "Our own earlier work".
- Table 2, last row: "for a 10 t lander" added to the impact law (a table cell, not counted in the body words).

Entries 12, 16, 32 and 44 of `paper/p4/NOTES.md` were completed (venue and pages, the administrative change, a DOI,
initials); they print here as numbers 10, 19, 5 and 34. Not changed for want of room, with the wording proposed, in
section B of the audit: the section titles of the concept of operations and four page numbers. The build without the
PDF passes; `article_report.json` loses its `pages` field until the next render writes it again. The PDF was not
rendered after these changes.
