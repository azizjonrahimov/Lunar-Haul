# P4 source audit (6 December 2026, both editions, against the Moon Base research notes)

Checked against the checklist of `research_notes/Moon Base/04_literature_and_challenge.md`, section 1.2. Scope, in
the REPORT (`part1_front.html` to `part5_back.html`): Section 1 (Introduction) and Section 2 (Related work, with
Tables 1 and 2) sentence by sentence; the paragraphs of Sections 3.2 and 3.3 that quote the literature; and all 59
entries of the reference list in `NOTES.md`. In the ARTICLE (`article/part1_front.html`, `article/part2_related.html`):
Sections 1 and 2 with their two tables, and the same entries as the article prints them (57 of the 59; it renumbers
them). For every typed number, quotation, date, attribution and bibliographic field the question was: is it in the
research note that the entry's tag names, or in any note, as the paper prints it. The research notes
(`research_notes/Moon Base/` 01 to 13 and the registers A to G) are the only evidence used; no source was opened and
nothing was fetched. Numbers that the builds fill from results files (`{{P4-...}}`, `{{P4A-...}}`) are this study's
own results and are not listed. No result, placeholder key, Python file or quotation of the pre-registration was
changed.

Notes used for the fixes and the checks: 01, 02, 04, 06, 07, 08, 09, 10, 11, 12, 13 (MB01 to MB13) and the registers
A, B, C, D, E and F.

What was checked, counted by script on the text after this pass:

| Part | Quotation fragments | Citation groups (cited statements) | Typed numbers outside quotations and citations |
|---|---|---|---|
| Report, Section 1 | 23 | 42 | 58 |
| Report, Section 2 with Tables 1 and 2 | 154 | 124 | 227 |
| Report, Sections 3.2 and 3.3 | 14 | 36 | 50 |
| Article, Section 1 | 8 | 20 | 27 |
| Article, Section 2 with Tables 1 and 2 | 25 | 57 | 95 |
| Total | 224 | 279 | 457 |

Of the 224 fragments in quotation marks, 11 are not source quotations: the paper's own terms (5), column names of
its tables (3) and sentences of the pre-registration (3; the builds check those). The other 213 quote a source, and all 213 are in the notes word for word
(a script compared them after making quotation marks, dashes and spaces uniform; the attribution of each to its
source and page was then checked by reading). Ten of the 213 are section titles of NASA's concept of operations that
this pass added.

Result in one paragraph. No typed number from the literature was found wrong, and no quotation had a word changed.
Of the 279 cited statements, 8 said more than, or something other than, the note supports and were corrected (5 in
the report, 3 in the article); 5 stay open in section B (items 1, 2, 3, 6, 7); 266 match the notes as printed, and 34
of those in the report now carry a page, slide or section title that the notes give and the text lacked. Of the 59
entries, 53 match the notes, 4 were completed and 2 carry initials that no note gives (B, item 4). Every citation
number in both editions has an entry; the report cites all 59 entries; the article cites 57 and does not print
entries 42 and 43 (both title only). Neither edition says that terrain shielding of ejecta is new: the report says
"Terrain shielding of plume ejecta is not new", and what is missing is phrased in both as "we found no ... in ..."
with the searches named.

## A. Fixed in this pass

"MB" is the research note that proves the fix. Rows 1 to 14 are in the report only, rows 15 to 18 change the shared
reference list and so both editions, rows 19 to 21 are in the article only.

| # | Edition, where | Number or statement | What was wrong | Fix | Proof |
|---|---|---|---|---|---|
| 1 | Report, 1, paragraph 3 | "NASA's own white paper expects cargo to be moved 50 to 5,000 m" [4] | a 2024 figure, older than the Moon Base plan, printed as current and without its page | "The same white paper of 2024 expects ... [4, p. 3]" | MB02, section 8 (a), row "Haul distance" ([MOB24] pp. 3, 1), and its paragraph on naming (every white paper predates 24 March 2026) |
| 2 | Report, 1, paragraph 5 | two quotations from the concept of operations [16] | no section title, although the entry says the file is "cited by section title" | "[16, sections "DRM 6 Crew Landing Operations" and "Prep for Crew Arrival"]" | MB09 4.1 |
| 3 | Report, 2.1, paragraph after Table 1 | "NASA's white paper on landing says that the agency "currently lacks direct in-situ measurements of PSI phenomena"" [47, p. 4] | a sentence of the 2023 review printed as current; flight imagery exists since 2 March 2025 | "written for the architecture review of 2023, said that"; the project record beside it is dated ("a NASA project that began in October 2025") | MB02 section 9 ([LAND23]: file of 19 January 2024, 2023 review); MB10 4.3 item 3 and section 2c (projects 116401, 182469) |
| 4 | Report, Table 1 | the quotations of 13 rows | no page beside the source | pages or slides added in the first column: [24, pp. 1, 2, 6, 9], [26, pp. 3, 5, 7, 14, 17], [27, pp. 9-14], [28, pp. 3, 5], [8, p. 2], [8, p. 6], [30, pp. 3, 6, 8], [31, p. 5], [32, p. 2], [2, p. 23], [33, p. 12], [10, slides 6, 11], [11, pp. 5, 8-9] | MB11 2.1 (the first column of its table); MB09 3.1 and 3.2 for [11] |
| 5 | Report, Table 2 row "about 20 m", and the last sentence of 2.2 | "5-m landing accuracy" [11] | no page | [11, pp. 7-8] in both places | MB09 3.4, the paragraph on landing accuracy |
| 6 | Report, Table 2, last row | two quotations from [16] | no section title | sections "Prep for Crew Arrival" and "DRM 7 EVAs from Initial Surface Habitat without LTV" | MB09 3.4, 4.1 |
| 7 | Report, 2.3, Batcheldor and Mantovani | "largely negligible", the terrain step, "400 m/s ejecta at 3 degrees", the closing quotation | no slide numbers | [10, slide 5], [10, slides 8-11], [10, slide 11], "on their summary slide" | MB11 2.2 |
| 8 | Report, 2.3, Anderson, Saxena and Metzger | the definition of the umbrella zone, the three ratios, the rover's action, "rule of the road", the stated limits | one citation without pages for five quotations | [8, p. 2], [8, pp. 3-4], [8, p. 3], [8, p. 4], [8, pp. 4-6] | MB11 2.2 |
| 9 | Report, 2.3, the Park | "the sunk zones alone protect against ejecta angles "up to 6 degrees"" [11] | stronger than the source, which says the zones "have the potential to protect"; no pages | the source's own words are quoted: "have the potential to protect the surrounding region from PSI ejecta angles up to 6 degrees"; [11, pp. 5-9] | MB09 3.5 |
| 10 | Report, 2.3, "The same idea appears" | "Deployed surface assets will be impacted by the HLS Plume Field ..." [16] | no section title | [16, section "Deployed Surface Instruments"] | MB09 3.6 item 3 |
| 11 | Report, 2.4, first paragraph | five quotations from [16] | no section titles | each quotation is followed by its title: "Prep for Crew Arrival", "DRM 6 Crew Landing Operations", "DRM 5 Post EVA", "DRM 7 EVAs from Initial Surface Habitat without LTV", "Logistics Lander Operations"; one clause says why (the file has no page numbers) | MB09 4.1, 3.5 |
| 12 | Report, 2.4, third paragraph | "Reduce blast ejecta" "was allocated to cargo delivery in the earlier revision" [5, p. 3] | the briefing says Revision A; the current one is Revision C, so "the earlier revision" names the wrong one | "in Revision A, two revisions before the current one" | MB08 3.2 item 6 ("allocated ... to lunar surface cargo delivery in ADD Rev-A"); MB03 for Revision B |
| 13 | Report, 2.4, third paragraph | "the technology gap on precision landing" [20] | the gap was not named, and a spreadsheet has no page | "the technology gap on precision landing, gap 1101," | MB08 4.3 (gap 1101, rank 27, ADD p. 252) |
| 14 | Report, 3.3, "Collisions between grains" | "as far as the abstracts of two simulation studies show, a simulated fence is overtopped once the trapped grains meet the incoming stream [38, 39]" | the fence is in [38] only; the abstract of [39] says that "the dust sprays were found to be most sensitive to grain-grain collisions" and has no fence | "simulated dust sprays are most sensitive to collisions between grains [39] and a simulated fence is overtopped once the trapped grains meet the incoming stream [38]" | MB11 2.2 ("Shielding by fences, berms and terrain") and 2.3 item 6; register F, rows of Morris et al. 2015 and Sarwar et al. 2025 |
| 15 | Both, entry [32] (article no. 5) | Watkins et al., Bulletin of the AAS 53(4) | the journal DOI was missing; the entry did not say which copy was read | doi:10.3847/25c2cfeb.f9243994 added; "The arXiv copy was read, pages 1 to 7 of 8" | MB04 4.3 and 7.3; register D (the BAAS page returned 403, the arXiv copy was read) |
| 16 | Both, entry [44] (article no. 34) | "Akin" | the note gives the initials, and the list's rule is to print them where a note does | "D. L. Akin" | MB04 4.1, table of best papers |
| 17 | Both, entry [12] (article no. 10) | Hilburger et al., "April 2026" | no venue and no length | "ASCE Earth and Space 2026, April 2026, 16 pages" | register E (row of NTRS 20260000627); register D ("16 pages"); MB10 source list |
| 18 | Both, entry [16] (article no. 19) | "EHP-10033 Revision D, 24 February 2026" | the document ID was incomplete | "EHP-10033 Revision D, Administrative Change 1, 24 February 2026" | register D (row of NTRS 20260000972) |
| 19 | Article, 2.1, last paragraph | "NASA says that it "currently lacks direct in-situ measurements of PSI phenomena"" | as row 3 | "NASA's 2023 paper says it"; cut in the same paragraph: "taken" in "an assumed band taken from". Net change 0 words | as row 3 |
| 20 | Article, 2.4, last paragraph | "two studies of habitat siting list the distance to landing sites among their criteria" [52, 53] | [53] is not about a habitat and has no landing sites: it places solar power sites and trades the longest night against the "total distance between the sites" | "one lists nearness to landing sites for a habitat [52], and one trades distance between power sites [53]"; cut in the same paragraph: "own" in "Our own earlier work". Net change 0 words | MB11 section 6 (table of methods) and section 10 (b); register F |
| 21 | Article, Table 2, last row | "8 impacts, a 37 % and a 10 % chance of an impact per landing" [30] | the lander mass was left out; the law is for a 10 t lander (the coefficient is 18, not 8, for 40 t) | "A simulation of the fastest dust only, for a 10 t lander"; a table cell, not counted in the body words | MB11 2.2 (Wittal et al.); MB09 3.3 |

Fixes: 21 rows (14 in the report, 4 in the shared list, 3 in the article). The article's body is 11,996 words before
and after, its abstract 247.

## B. Open: statements that the notes do not settle, and fixes not made

| # | Edition, where | Number or statement | Problem | What would close it |
|---|---|---|---|---|
| 1 | Report, 3.2, "Launch points" | "we read both figures as radii, which NASA's text does not say" (50 m [20]; 100 m [2, 8]) | the policy analysis does say radius: "landing radius of 100m for HLS A and 50m for Option B and SLD" (MB09 3.4, p. 15), and the report quotes that sentence in 2.2. The technology gap says "50m landing accuracy" and does not say (MB08, gap 1101). Not fixed: the sentence repeats PREREG7 section 9 item 3 ("assumed: NASA's text does not say radius or diameter"), which is not ours to change | LEAD decides. Proposed: "we read both figures as radii; the policy analysis prints its two as a "landing radius" [2, p. 15], the technology gap prints 50 m as an accuracy and does not say which [20]" |
| 2 | Report, Table 2, row "2 km" | particles of 1 to 10 cm "could have traveled up to 1.5km", cited with the row as [2, pp. 19, 26] | MB09 gives two places: page 22 for the quoted words (section 3.2) and pages 19 and 26 for the row (section 3.4). The page of the quotation is not settled | pages 19, 22 and 26 of NTRS 20220015973 |
| 3 | Report, 2.3, the policy analysis | "take into account the geographical and other features ..." and "protective berms, landing pads, and siting such objects inside craters" [2, p. 32] | MB11 2.2 gives page 32; MB09 (3.6 item 2 and 4.3) gives page 60 for the same words. The paper follows MB11; both may hold (the body and the table of options) | pages 32 and 60 of the same file |
| 4 | Both, entries [2] and [32] | "G. Swiney, A. Hernandez"; "R. N. Watkins, P. T. Metzger, M. Mehta, D. Han, P. Prem, L. Sibille, A. Dove, B. Jolliff" | no Moon Base note gives these initials (the notes have surnames); they stand in `paper/p2/NOTES.md`, entries 2 and 96 | the title page of each document, or surnames only |
| 5 | Report, 2.3, 2.5, 3.3 and Table 2 | four quotations from [11] ("is driven by two competing requirements ...", "plume channelization", "vehicle attitude changes during flight may aim plumes out of the protected area", the sentence on how the Park's sites were scored) and "currently estimated" from [45] | the notes quote them with the NTRS number or the DOI only, without a page (MB10 2c, 2h, 4.3 item 7; MB04 4.1), so the citations carry none | the pages in NTRS 20260000624 and in arXiv:2601.03371 |
| 6 | Report, 1, paragraph 5 | "the standard south-pole illumination study" | a source named without an entry. MB11 has it: Mazarico et al. 2011, Icarus 211, 1066-1081, doi:10.1016/j.icarus.2010.10.030, title only. Not fixed: a new entry is a new source | name it in the sentence, or add a title-only entry |
| 7 | Report, 3.2, "Assets" | "by our notes, NASA's berm layout needs a berm of about 6 m to cover extended solar arrays" [11, 58] | MB10 4.3 item 5 says "The Park needs a 6.1 m berm just to cover extended solar arrays" with no quotation and no page from [11]. The sentence is hedged ("by our notes"); the number has no primary quotation | the sentence and page in NTRS 20260000624 |
| 8 | Both, Table 1, row of [29] | the launch grid of Fontes et al. (0.3 m, 19 radii from 1 to 10 m), from the abstract | a corrigendum of 2026 exists and was not obtained (MB11 section 1 and 12; register F). The entry and the table say so | the corrigendum, doi:10.1016/j.actaastro.2025.09.093 |
| 9 | Both, 2.3 | Batcheldor and Mantovani [9] | the paper is behind a paywall; every statement rests on the abstract and the slides, and the text says so | the paper |
| 10 | Article, 1, paragraph 4, and 2.4, paragraph 1 | three quotations from the concept of operations (article no. 19) | no section title, although the entry says "cited by section title". Article: not fixed, no room (the first adds 10 words, the second 5) | proposed wording: `[[cite:16\|sections &ldquo;DRM 6 Crew Landing Operations&rdquo; and &ldquo;Prep for Crew Arrival&rdquo;]]` in Section 1 and `[[cite:16\|section &ldquo;Prep for Crew Arrival&rdquo;]]` in 2.4, each with a cut of equal length |
| 11 | Article, 2.3 and Tables 1 and 2 | quotations whose page the notes give and the article does not print | article: not fixed. In the text, no room: "umbrella zone" needs `[[cite:8\|p.&nbsp;2]]` (2 words); "up to 12.0 degrees" needs "[11, pp. 8-9]" beside [12] and [14] (3 words). In the tables the pages do not count as body words, but a longer cell can move the layout, and no PDF was rendered to see it | proposed wording for the tables, as in the report: Table 1, first column, "[24, pp. 6, 9]", "[26, p. 3]", "[28, pp. 3, 5]", "[8, p. 2]", "[8, p. 6]", "[30, pp. 3, 6, 8]", "[33, p. 12]", "[10, slides 6, 11]", "[11, pp. 5, 8-9]"; Table 2, "[46, p. 3]", "[4, p. 1; 5, p. 7]", "[11, pp. 7-8]" in the row "about 20 m" |
| 12 | Article, 3.3 (outside the scope of this pass; seen while fixing row 14 of A) | "as far as the abstracts of two simulation studies show, collisions can carry grains over an edge" (article nos. 55, 56) | as row 14 of A in a weaker form: only the fence study shows grains carried over an edge | proposed, same length (17 words) and same order of first citation: "by their abstracts, a simulated fence is overtopped after collisions [[cite:38]] and sprays are most sensitive to them [[cite:39]]" |

Open items: 12.

## C. Currency of the NASA sources in these sections

NASA or NASA-hosted sources older than 2021, and whether a newer NASA document in the notes replaces them:

| Entry | Date | Used for | Newer NASA document in the notes | Verdict |
|---|---|---|---|---|
| [24] Immer et al. (author version on NTRS) | 2011 | the launch angle on five Apollo landings | none: NASA's data gap DN-017 of October 2026 still asks for the angles (MB08 4.6) | stays; a measurement not repeated |
| [28] Lane and Metzger (NTRS preprint 2010) | 2012 | speed by grain size | none measured; Blue Ghost gave 0.5 to 3 m/s for the slow grains only (MB11 2.2) | stays; both printed |
| [30] Wittal et al. (NTRS) | 2020 | the returning fast dust; the one hazard-against-distance law | none | stays; the caveats of MB09 3.3 are in Table 2 of the report |
| [43] Phillips, Simonds, Stump (NASA conference volume) | 1992 | "2 or 3 km", through [8] | none needed | stays; history, title only, said so |

NASA sources of 2021 or later that are older than the Moon Base plan of 24 March 2026, and how the text treats them
after this pass:

| Entry | Date | Used for | Status |
|---|---|---|---|
| [4] Lunar Mobility Drivers and Needs | June 2024 | ">1,000 m", 50 to 5,000 m | called "of 2024" at both uses in the report (row 1 of A) and in the article |
| [5] workshop briefing | February 2025 | ">1,000m", the function of Revision A | "a workshop briefing of 2025"; the revision is now named (row 12 of A) |
| [47] Safe and Precise Landing | 2023 review, file of January 2024 | "currently lacks direct in-situ measurements" | now dated in both editions (rows 3 and 19 of A); the flight imagery of 2025 and the tests of 2026 follow it in the text |
| [2] policy analysis | September 2022 | distances, landing radius, safety zones | "of 2022" at first use and in the heading of its paragraph; the 50 m of [20] (December 2025) is printed beside its radii |
| [17] Lunar Surface Data Book | March 2025 | advice to use topography; the analysis duty | no newer revision in the notes; unchanged |
| [48] poster, [10] slides, [46] habitat study | 2021, 2022, 2023 | launch angles, terrain matching, 3.5 km | dated in the text or the entry; no NASA document replaces them |

## D. Other points for the editor

- Section 1 of the report says that Section 2.2 lists every separation "from about 20 m to 5 km"; Table 2 starts at
  8 m (the stand-off behind a berm) and ends with the model distances of 1, 5 and 10 km. Not a source matter; not changed.
- "The erosion model ... puts the soil moved by one landing of that size at 11 to 26 t" (report) and "by one such
  landing" (article) can be read as a Moon Base landing; the source's figure is per Apollo landing (MB11 2.1). Both
  read correctly when "that size" and "such" are taken as Apollo. Proposed: "one Apollo landing" (the article keeps
  its length).
- "Google Scholar ... refused our network each time" (report, Section 1): MB11 section 1 records one attempt; the
  four attempts are in `.team/PLAN-phase7.md` 14.1, which is not a research note.
- Entry [22] says the excavator page is undated (MB06, register A); register B records "updated 2026-12-03" for the
  same address. Entry [3] follows the page for the episode number (436; the host says 439; MB07 section 7).
- Reading statuses differ between notes for [2], [11], [12], [30] and [32]; the entries print the fuller reading with
  its reader, as `NOTES.md` already explains. The quotations of [2] from pages 15, 19, 36, 59 and 61 lie outside the
  pages that note 11 read and rest on note 09's delegated reader.
- Abstract-only and title-only sources ([9], [29], [38], [39], [40], [42], [43], [44], [49], [50], [52], [53]) are
  marked where they are used: "by its abstract", "abstract only", "title only", "The last four we read in abstract
  only". No detailed statement was found resting on one of them without the mark, after rows 14 and 20 of A.
- Builds after the pass: `python paper/p4/build_p4.py --no-pdf` passes (27,090 words of running text, 59 references,
  0 pending); `python paper/p4/article/build_article.py --no-pdf --no-figures` passes (11,996 words, abstract 247, 57
  references). No PDF was rendered: both PDFs are older than these changes, and `article/article_report.json` has
  lost its `pages` field until the next render.
- Checklist steps covered for the sections named: 02, 03, 04 (currency), 05, 07, and the search statement of step
  03. Not covered: step 01, step 06, step 08 beyond the fields of the entries, step 07 for the abstract, the key
  points, the plain-language summary, Section 3.1, Sections 3.4 to 9 of the report and Sections 3 to 6 of the article.

## E. Checked and found right (only the ones that needed thought)

- Apollo 12 to Surveyor III: 155 m [32, p. 4], "about 160 meters" [31, p. 5], 180 m [8, p. 1]. Three sources, three
  values; both editions print the range and say so (MB11 2.4).
- 21, 24 and 28 landings and about 4,000, 60,000 and 150,000 kg [1]: the User's Guide, page 4; the pairing with the
  phases was confirmed from the slide layout (MB01 section 2; MB09 2.2).
- "about 2 m/s for millimetre grains that start several metres from the nozzle" [28]: 1.9 m/s at 6.72 m in MB11 2.1
  (the note's own summary sentence says "about 1 m/s"; the paper follows the table value).
- "a common assumption" for 1 km is in [12] (NTRS 20260000627, p. 6), not in [11]; both editions cite [12].
- "we figured you'll have to be at least a mile away from that site" [3]: exact; the entry says the transcript has no
  timestamps (MB07 section 7).
- The scour-hole sentence at [31, p. 6] and the berm sentence at [31, p. 5]: MB11 2.2 gives "p. 5 to 6" for the pair
  and 2.3 item 6 gives page 6 for the pit.
- The energy-flux measure [2, pp. 26, 59]: the definition is on page 26, the stand-off sentence on page 59 (MB09 4.3).
- Wittal et al.: 8 impacts, 37 % and 10 % at 1, 5 and 10 km for a 10 t lander on 1 km2, pages 7 to 8; the poster's
  40 t and the particle count that does not agree with the energy are stated in the report's Table 2 (MB09 3.3).
- The landing radii "100m for HLS A and 50m for Option B and SLD" [2, p. 15], 50 m as the target of gap 1101 [20],
  5 m in the Park [11] (MB09 3.4; MB08).
- DN-017, DN-018 (tier 1, phase 1) and DN-037 (tier 5, phase 3) [21], with their quoted words (MB08 4.6). The text
  says "first tier", not "priority", as the spreadsheet's definition asks.
- The use case on blast ejecta with no function, and the 208 function texts searched (MB08 3.2 items 5 and 6).
- The searches of Section 1: six phrasings in Crossref, five in NTRS, six in the IAF library with no result, one in
  Europe PMC, five citation lists; four search pages unavailable; four arXiv queries failed (MB11 sections 1 and 10).
- "Batcheldor and Mantovani ... were, in what we found, the first": MB11 section 9 and 11.2; an earlier trajectory
  model of the same group (2021) is known by title only, and the hedge covers it.
- Anderson et al.: 238 profiles, radii 65 to 630 m, 2 to 5 m per pixel, 0 to 20 degrees, 10 to 2,380 m/s, heights
  1, 5, 8 and 16 m, ratios 0.164, 0.077 and 0.044 (MB11 2.2).
- The Park: landing zones "15 m in diameter and separated by 20 m" (register E has 19.9 m), berms 2.5 m with a crest
  of 1 m, zones sunk 0.8 m, 8 m stand-off from "Preliminary PSI modeling", "up to 12.0 degrees", a circle of 115 m
  (MB09 3.4, 3.5; MB10 2c).
- Metzger and Autry: the two prices are one quotation of the abstract, cut at "... $300K/kg" (MB04 4.3).
- Site tools: weights 4 : 3 : 3 and flat ground within 1 km [51] (MB12 section 2); 1,247 locations in 13 regions [50]
  (MB11 section 6).
- Sections 3.2 and 3.3 of the report: height error 0.30 to 0.50 m and slope error 1.5 to 2.5 degrees RMS, "only ~10%
  of pixels" [41, pp. 1-2]; masts "up to 20m" [55]; 30 m for 10 km of radio coverage [54]; "the downward flux of
  scattered particles is significant" [27, p. 9]; the limit of the erosion theory [26, p. 16] (MB11 2.2, 2.3; MB10).

## F. What could not be checked

- Whether a note records its source correctly: no PDF, web page or record was opened. A wrong page or a wrong word in
  a note passes this audit.
- The rendered PDFs of both editions (not rendered, as instructed), so nothing about pages, table widths or the
  article's layout after the changes.
- Outside the scope named at the top: the report's front matter and Sections 3.1 and 3.4 to 9, the article's
  Sections 3 to 6 (one statement of its 3.3 is in B, item 12), captions, figure texts and the generated tables.
- The typed numbers were checked by reading, sentence by sentence; only the quotations were also compared by script.

## LEAD's decisions on the open rows (6 December 2026)
- B1 (landing radii): fixed in the report as proposed, with one sentence more: the registration assumed radii and said
  NASA's text does not say, which is true of the technology gap only. Recorded in `paper/atc/PREREG7.md` (the note at
  the end of section 20). No number changes: both circles were run as radii.
- B12 (the article's fence sentence): fixed with the proposed wording of the same length.
- The other rows of B stay open: each needs a source opened again (a page, an initial, a quotation), which this pass
  did not do, or room the article does not have.
