# Internal referee report on the P4 article, with LEAD's decisions (5 December 2026)

Article: `paper/p4/article/` as committed in 972fd68 ("How Much Does Terrain Shield a Moon Base from Landing
Ejecta?"). The referee read the built text in full and checked each finding against the results files and
`paper/atc/PREREG7.md`; it edited nothing. Findings are in the referee's order, most serious first. LEAD's decision
follows each. "Accept" means: change the text as said, every number through a placeholder with a check.

## Must fix
1. **The terrain rule's shelter for pad A has a direct path, and vehicles sent there are not counted.** 3.7 says "The
   shelter of a pad is the nearest site with no direct path from it"; 5.5 says "where the map assessed nothing and a
   place not assessed counts as open". But 4.1 says that from pad A every site has a direct path at 0 to 6 degrees.
   The shelter is the shadowed-crater site (PSR), open only because it lies beyond the 3,000 m range limit; E60 did
   assess it as a fixed site and gives it a direct path in every band (E62 `places.per_pad.PAD_A.shelter_0_6` = PSR,
   `shelter_straight_m` 3110.8; E60 `baseline.PAD_A.fixed_sites.PSR`: `beyond_range_limit` true,
   `critical_height_m` 0.0 in all four bands). So the 7.8 steps a run, "22 times fewer" and "93 %" leave out the
   vehicles parked there.
   **LEAD: accept.** BACKEND is asked for a recount as a description added after the results (PREREG7 section 19):
   the steps when the fixed sites are counted by E60's own state for them, whatever the range limit. The text gives
   both counts, says the registered count is a lower bound, and rewrites 3.7 and 5.5 as the referee proposes: for pad
   A no site within the range limit is open, and the rule sends vehicles to a site that is open only because it lies
   beyond the limit. Every sentence that uses 7.8, "22 times" or "93 %" carries the second count or the caveat
   (4.5, 5.1, the abstract if it uses them, the conclusion, Tables 6 and 7).
2. **"No more delay" is stated without limit in four places and contradicted by 4.5.** Abstract "circle at equal
   delay"; introduction "circle at the same delay"; 5.1 "It costs no more delay and closes about twice the road";
   conclusion "cost no more delay than the". In the second-phase scenario the terrain rule is +0.88 h slower
   (95 % interval 0.18 to 1.90; +6.2 %); against no closures at all +9.3 %. Only clause (a) in the first-phase
   scenario holds. **LEAD: accept.** Say "at equal delay in the first-phase scenario and about 6 % more in the
   second" in all four places.

## Should fix
3. **Two costs of the terrain rule are left out, one a registered outcome.** Vehicle-hours sheltering is defined in
   3.7 and never reported (E62 pairs, MB-1, R 1,000 m, x1: 33.1 against 12.1, +21.0 [18.0, 24.1]); kilometres driven
   +64.4 km a run (+61 %); deliveries do not differ; steps at the pad of the window itself 2.2 (terrain) and 5.1
   (circle). **LEAD: accept**, one or two sentences in 4.5.
4. **The one pad behind "partly" stands on a slope steeper than the band in which it qualifies.** C+03-08: slope
   3.879 degrees, base 91 m above it at 854 m (6.1 degrees). The bands are measured from the horizontal
   (E60 `definitions.launch_elevation`); the Apollo landing on a slope threw its sheet at 8.1 degrees. **LEAD:
   accept**: say so in 4.4 and in Limitations; the "partly" is a verdict under the registered definition.
5. **"The answer: little" rests on two pads at the low end of the site.** Over the 296 candidates the share with no
   direct path within 1,000 m (2 m asset) has a median of 25.9 % and a maximum of 99.2 % at 0 to 3 degrees, and
   3.7 % and 98.8 % at 0 to 6 degrees; pad A's 1.0 % is lower than all but 16 candidates. **LEAD: accept.** The
   abstract says for which pads the answer holds ("the two pads of the base layout, placed by distance") and gives the
   candidates' median beside it; 4.4 gives both bands. The slow-grain condition stays in the limitations and gets one
   clause in the abstract only if the words allow.
6. **"The landing circle removes most" holds at pad A only**: 22.5 to 1.0 % at pad A (-95 %), 28.5 to 15.1 % at pad
   B (-47 %). **LEAD: accept**: "removes 95 % ... at one pad and about half at the other" in the abstract, 4.2, the
   conclusion and Table 7.
7. **"Terrain on this site is therefore not a way to bring a pad closer" is stronger than the data.** Five candidates
   806 to 985 m from the base leave the base, depot, power plant, construction site and science site with no direct
   path at 0 to 6 degrees (6 m asset); only the oxygen plant and the shadowed-crater site fail. **LEAD: accept**: add
   the sentence to 4.4 (computed in the build from `candidates.critical_height_m`, with a check) and qualify 5.1:
   "Under the registered condition, which counts those two outlying sites, ...".
8. **The base counts as "no direct path" at 4 m while the paper puts a mast there.** E60 `design.fixed_sites`:
   BASE own height 4.0 m, tall item 30 m; POWER 6.0 and 20 m; the radio check's mast 10 m; critical height at the
   base from pad B at 0 to 6 degrees 5.27 m. **LEAD: accept**: the sentence in 4.1 and one in Limitations.
9. **Search coverage is understated.** Research note 11: Google Scholar, NASA ADS, OpenAlex and Semantic Scholar
   search were not available, arXiv search failed on four queries, the IAF library returned nothing. **LEAD:
   accept**; and "no closure rule drawn from terrain and priced in traffic" (P2 prices a radius rule).
10. **Statements about a paper's content that rest on "Abstract only" entries**: 5.3 "the tools that we read carry
    neither" [49 to 51]; 3.3 "which can loft them over an edge" [32 to 34]; 5.2 "our named case agrees with theirs"
    (no comparison with Batcheldor and Mantovani's case exists in E60 `checks`). **LEAD: accept**, with the referee's
    wording ("as far as the abstracts ... show"; "we made no comparison with their case").
11. **"our ideal bowl reproduces their bracket"**: E60 `checks.bowl` has one threshold inside their bracket and says
    the crater case is not reproduced. **LEAD: accept**: "has a single threshold that falls inside their bracket".
12. **"The numerical choices lean the same way" is false.** More touchdown points remove ground (17.3 % at 19
    points, 15.1 % at 61, 14.8 % at 127 for pad B, 0 to 3 degrees), finer cells add ground (10 m cells: 18.1 against
    17.3 %). **LEAD: accept.**
13. **Descriptions added after results are unlabelled in the abstract and conclusion, and the berm geometry was not
    fixed blind.** PREREG7 section 16: one probe at pad A preceded the geometry. With a centred landing the 0 to 20
    degree band needs 3.0 m, so "under 2.5 m" is not true for every band. **LEAD: accept**: the abstract and the
    conclusion say "described after the results, not tested" for the berm heights and the pad-distance delay; 3.6 and
    the Figure 13 caption describe the probe as section 16 does; name the band for the centred-landing height.
14. **Wording that implies a place with no direct path is protected**: 4.3 "Shelter on the roads is as scarce"; 4.4
    "the pads that work"; 4.3 "is reached by no grain"; conclusion "before trusting a hill"; introduction "a berm can
    do what the terrain does not"; 3.5 the name "shelter point"; 4.2 second paragraph gives shares without naming
    what is not modelled. **LEAD: accept all**, with the referee's replacements.
15. **The terrain error is one RMS, described as "the upper end".** **LEAD: accept**: "one RMS, not a bound; no
    larger value was swept", and the Limitations sentence on states decided by less than 0.5 m.
16. **Registration items the article does not account for**: NASA's berm layout as a second baseline in the engine
    (PREREG7 section 9, not run); "shadows that vanish when the launch band is widened: the method is not robust;
    said so" (section 5; it happened); the section 17.3 descriptions announced in 3.7 with no result (0 to 3 degree
    rule 918 km h and 20.3 steps; 0 to 12 degree rule 1,179 km h and 7.7 steps; the circle without lift-offs 375 km h
    and 114.7 steps); the range-limit sweep; the lead factor 1.25 (assumed), which drives the procedure result.
    **LEAD: accept**: the paragraph the referee proposes for 3.8, the three descriptions in one sentence of 4.5 or a
    row of a table, the lead factor named as assumed in 3.7 and in Limitations.
17. **4.5 attributes steps to places the file does not record** ("standing free at sites beyond the circle": 18.5
    against 10.3). **LEAD: accept** the referee's wording.
18. **The second-phase interval is a 90 % interval, unlabelled.** **LEAD: accept**: print the 95 % interval.
19. **A description is read against the threshold of the untested H18** (the 0.5 km pads: -8.6 % [-17.9, -2.8]).
    **LEAD: accept** the referee's sentence.

## Minor
20. Introduction, third finding: cite Figure 8 only (Figure 6 shows fixed sites, not watch points). Accept.
21. 4.4 "three readings": say three by route, four by straight line (Table 5). Accept.
22. 4.6 the flat-ground rule: 11.85 m in the file prints as 11.8; print 11.9 (round the unrounded value). Accept.
23. E60 `checks.wall.map.pass` is true while three rows are 1.01 to 1.46 cells short; the article is right. The file
    also calls the wall formula "equation (5) of the paper"; it is equation (4). BACKEND corrects the file's flag
    and note without a rerun.
24. Unhedged absolutes in 2.1 and 2.4: "In the sources we read, no ..."; "The NASA documents that we read say ...".
    Accept.
25. Data availability: add PREREG7 section 18 (and 19); the reference entry for the registration names the later
    sections. Accept.
26. Figure 1 caption: "radially outward, in every compass direction". Accept.
27. Section 2 says 59 entries and 12 abstract only; the article has 57 references and 10. Three source statements not
    re-opened ("about a tenth" of fast dust falls back; "229 million dollars"; "100 m and 50 m" landing radii): the
    writer checks each against the research notes or hedges it. Accept.
28. Readability, the worst ten: "stand-off" before its definition; "the engine" before "logistics engine";
    "marketplace dispatch rule" and "urgent cargo" undefined; "MB-2" in running text; 4.1 "A taller asset has less";
    4.3 "all but two of the others; 81 and 258 of them"; 5.1 "times fewer vehicle-steps in one"; 4.5 "a block of
    other duty"; "the registered band" without the degrees; "baseline pads" before 3.4. Accept.
29. Typed numbers: sound. A few can come from keys that exist (the radii 200 and 2,000 m, the 20,000 resamples, the
    bowl bracket). Do so where it costs no words.

## What the referee found sound
No hypothesis verdict differs from the files. No sentence calls a place safe. The paper says terrain shielding is not
new and credits the prior work. The road unit is kilometre-hours throughout. Failed or undone checks are reported.
Not checked by the referee: the figures and the PDF, the two run tables, the cited sources themselves.
