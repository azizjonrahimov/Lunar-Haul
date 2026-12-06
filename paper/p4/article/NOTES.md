# P4 article: notes

The article edition of P4 (`paper/ARTICLE_FORMAT.md`): `article.html` and `terrain_and_landing_ejecta_article.pdf`,
built by `build_article.py` from the five part files and the figures of `figures.py`. Title as fixed by LEAD on
5 December 2026 (`paper/p4/NOTES.md`, "Reframe after E60"): "How Much Does Terrain Shield a Moon Base from Landing
Ejecta? Direct-Path Maps, Pad Siting and Road Closures on South-Pole Terrain".

Built state of the last build (5 December 2026, no `--allow-pending`; `article_report.json` holds the counts):
29 pages, 11,980 words of running text (abstract to conclusion, without tables, captions and equations;
the captions hold 1,591 more), abstract 250 words, 14 figures (2 schematics, 1 of the setting,
11 of results), 7 tables (10, 10, 12, 6, 4, 4, 12 rows), 57 references, 6 numbered equations, no
appendix, 313 placeholders, 0 pending values. All three experiments (E60, E61, E62) are in.

Run:

    .venv/Scripts/python paper/p4/article/build_article.py [--no-pdf] [--no-figures] [--reflow] [--preview DIR]
    .venv/Scripts/python paper/p4/article/build_article.py --list-values          # every {{P4A-...}} value
    .venv/Scripts/python paper/p4/article/figures.py [fig04 ...]                  # one figure or all

`article_layout.json` was written by `--reflow` on the final text; a change of text needs `--reflow` again.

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
| The sweep of the range limit to 5,000 m | The results file (keys `P4A-SH-..-5K` exist and are not used) |
| The Pareto front of route distance against the exposure index | `results/E61_pad_siting.json`; the article shows candidates by route distance instead (Figure 10) |
| Berm heights per site (BACKEND's table in `.team/reports.md`, B-126) | Figure 13 shows them as small marks; the text gives the height for every site |
| The 0.5 km pads' berm heights, the 3.3 m reading of NASA's berm in its pit | The results file |
| Kilometres and energy by pad distance except for the 2 km pads | The results file |
| The radio-rule check, the launch-cone check per pad, the plane check with a speed cap | The results file; Figure 14a shows the last |
| Closures in the second- and third-phase scenarios in full, the 200 m circle, the 0-3 and 0-12 bands as closure rules, lift-off windows on and off, vehicle-hours sheltering, closures against no closures at all | `results/E62_closures.json` (`cells`, `pairs`, `descriptions_not_tests`); the article gives the first-phase scenario, Figure 12 and three sentences |
| NASA's architecture gaps in detail, the policy layer on safety zones, the site-selection tools in detail | Draft sections 2.4 and 2.5 |

## 2. Where the numbers come from

P4's report build holds almost no values, so `build_article.py` reads the results files itself:
`article_values` (E60), `siting_values` (E61) and `closure_values` (E62). There are about 200 `check(...)` statements,
several inside loops; the build stops if the wording is contradicted. Design constants (bands, speeds, landing circle,
terrain error, stand-off, asset heights, grid) are read from E60's `parameters`, the berm geometry from E61's
`berm.geometry`.

Typed numbers, all with a citation: figures quoted from the literature (the two tables of Section 2, the Apollo
angles, NASA's berm and landing-accuracy figures); the wording of the registration in Table 4 and in 3.7 (15 %, 5 %,
radii of 200 and 2,000 m for the radius rule, half and twice the default window, 20,000 resamples); the 100 m grid of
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
   records the check as passed with a note, the text says it as it is. The crater case of Anderson et al.'s figure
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

## 4. Assumptions and choices made by the writer

- The map figure (Figure 4) is drawn from E60's cached arrays `.cache/ejecta/map_PAD_A.npz` and `map_PAD_B.npz`
  (named by `design.map_arrays`; not in the repository). `figures.py` checks that the arrays give the shares of the
  results file and stops if the cache is missing or stale. `data/site/landing_safety.json` (60 m cells, one window)
  was not used; Data and Code Availability names it as not a registered result.
- Sites are numbered 1 to 7 in the maps (key in Figure 3b), because their names overlap near the base.
- "Pad A" and "pad B" are PAD_A and PAD_B; scenarios are called first-, second- and third-phase scenarios in the
  text (MB-1, MB-2, MB-3 once, in 3.6), because the format forbids codes in running text.
- The route distance of the baseline pads is not printed from E60 (976.8 and 1,074.3 m, one route of the network);
  E61's mean over five lighting cases (1,022 and 1,110 m) is used where a route distance of the 1 km pads is given.
- Relative differences of the engine description are printed with their sign ("changes by +25 %").
- Wording rules checked by the build (`check_wording`): outside quotation marks no "safe", "shielded from ejecta" or
  "protected"; every paragraph and caption that prints a share of ground says what is "not modelled"; no long dash.
  Table cells are exempt from the second rule.
- No appendix. Six equations.
- Figure 2 sits after the first equations of 3.1 (not right after its first mention), so that page 6 fills.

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
| 12 | fig14_closures | result | E62 cells (first-phase scenario, baseline window) |
| 13 | fig13_berm | result | E61 berm scans |
| 14 | fig10_checks | result | E60 checks |

File numbers follow the order in which the figures were written, not the order of the article.

## 7. References: reading status of each entry cited

57 of the 59 entries of `paper/p4/NOTES.md` are cited (not cited: 42 and 43, both title only). By status: read in
full 23, read in part 19, abstract only 10, own work 5. The status is printed with each entry. Statements that rest
on an abstract say so in the text where it matters (Sections 2.1, 2.3, 2.4, 3.7). "No." is the number in the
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
| 32 | 39 | Morris et al. 2015 | Abstract only |
| 33 | 38 | Sarwar et al. 2025 | Abstract only |
| 34 | 27 | Lane, Metzger 2015 | Read in part |
| 35 | 20 | NASA technology gaps | Read in part |
| 36 | 44 | Akin 2023 | Abstract only |
| 37 | 46 | NASA JSC, habitat transport | Read in part |
| 38 | 45 | Krawciw et al. 2026 | Read in full |
| 39 | 48 | Batcheldor, Mantovani, Wittal 2021 (poster) | Read in full |
| 40 | 14 | TechPort, site prep study | Read in full |
| 41 | 15 | Metzger, Autry 2023 | Read in part |
| 42 | 22 | NASA, IPEx page | Read in full |
| 43 | 56 | NASA, Lunabotics article | Read in full |
| 44 | 17 | NASA, Lunar Surface Data Book | Read in full |
| 45 | 18 | NASA, Architecture Definition Document | Read in part |
| 46 | 19 | NASA, objective mapping tables | Read in part |
| 47 | 23 | Garcia-Galan, Merancy et al. 2026 | Read in full |
| 48 | 7 | Rahimov, Rules of the Road | Own work |
| 49 | 50 | Peña-Asensio et al. 2025 | Abstract only |
| 50 | 51 | Duyar 2026 | Read in part |
| 51 | 49 | Menges, Cannon 2026 | Abstract only |
| 52 | 52 | O'Hara, Matty 2023 | Abstract only |
| 53 | 53 | Raya-Armenta et al. 2023 | Abstract only |
| 54 | 59 | Rahimov, Who Hauls the Habitat? | Own work |
| 55 | 55 | TechPort, VSAT | Read in part |
| 56 | 54 | TechPort, Tall Lunar Tower | Read in full |
| 57 | 40 | Qiao et al. 2023 | Abstract only |

Points where the writer was unsure of a source statement and kept to the long draft's wording: the "about a tenth"
of fast dust that falls back (Wittal et al., read in part); the 229 million dollars of Metzger and Autry (abstract
and one section); the two radii "100 m and 50 m for the crewed landers" (policy analysis, as the draft quotes it).
None was re-opened for the article; all rest on the research notes through the long draft.

## 8. Not verified

- The pages were looked at as images at low resolution (a few of them), not read line by line in the PDF.
- The sibling builds were not run: no shared module was changed.
- The test suite was not run (as asked).
- E61's and E62's files are used as committed on 5 December 2026 (`complete: true`); if BACKEND reruns one, the
  build recomputes the values and stops where a check no longer holds.
- Whether the "cut at 1,000 m" description was fixed before the closure runs is known only from LEAD's note to
  BACKEND of 5 December, 10:30 (`.team/inbox-backend.md`); PREREG7 section 17 does not name it.
