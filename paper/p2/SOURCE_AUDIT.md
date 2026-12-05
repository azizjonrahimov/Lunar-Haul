# P2 source audit (4 December 2026, Phase 7 framing and related-work pass)

Checked against the checklist of `research_notes/Moon Base/04_literature_and_challenge.md`, section 1.2. Scope: the
Introduction (Section 1) and Related work (Section 2) of `part1_front.html` and `part2_related.html`, sentence by
sentence, for every number; and every NASA source in the reference list for its date. A "document ID" here is a DOI,
an arXiv ID, an NTRS or report number, a standard's number, or the address of the document itself. Numbers that the
build fills from results files (the `{{P2-...}}` placeholders) are this study's own results and are not listed. No
result value was changed; `values.json` is equal to the file before the pass.

Sources used for fixes: Moon Base notes 01, 02 and 04 (MB01, MB02, MB04). Note 03 had not arrived.

## A. Fixed in this pass

| Where | Number or statement | What was wrong | Fix |
|---|---|---|---|
| 1, new paragraph 2 | landings and cargo per phase; sites per phase; ">1,000 m"; "keep-out zones are respected" | the paper had no NASA 2026 figures and did not quote NASA's two sentences | added with [83], [84], [90] and the two white papers [85], [86], pages given |
| 1, new paragraph 2 | no traffic rule in NASA's documents | not stated | stated as "we found no rule ... in the documents we searched", with the 23 documents, the terms and the 15 papers not searched (MB02 8c), [87], [88] |
| 2.5 and Table 2 (rule R5) | lander ejecta separation "above 1,000 m" [38] | cited to an entry whose title and date the notes cannot confirm | the primary source added beside it: [85], Lunar Mobility Drivers and Needs, p.1 |
| 2.5 | "crater rims shelter a rover within about 200 m of a lander" [37] | not what the paper says in the full-text reading of MB04 4.3 | replaced by what MB04 reports: 238 craters, radii 65 m to 630 m, shielded zones; 200 m is a previously proposed base-to-landing-zone separation that the authors quote, beside "2 or 3 km" |
| 2.5 | "15 km/h on slopes to 20°" [16] | a figure of the earlier reference vehicle, printed as current | labelled as the earlier plan; NASA's 2026 figure (10 km/h, same slope) added with [84] |
| 2.5 | Mars blackout and delay | no citation | NASA's white paper added, [107] (MB02 [MCD23]: about 13 to 21 days; one-way delay up to 21 to 23 minutes) |
| [3] | Kim, Li, Wang | no initials, pages or DOI | added from MB04 4.3; entry and text now say what was read (the abstract, in the IAF archive) and what was not (the paper; the proceedings record gave title and metadata only) |
| [37] | Anderson, Saxena, Metzger | no initials or DOI | added from MB04 4.3 |
| [79] | Ashby and Patla | preprint only | journal title and DOI added from MB04 4.4 |
| 2.1, 2.5, 2.7 | reservation surveys, plume, roads, dust, shadow and charging literature | not cited | [91] to [106] added, each with DOI or arXiv ID and its reading status |
| 2.7 | novelty statement | no statement of the search and its limits | "not found in OpenAlex, arXiv and Crossref with the search terms listed"; Google Scholar and Semantic Scholar unavailable; [3] to be read before the statement is made firmer |

## B. Open: numbers in Sections 1 and 2 with no primary source and document ID beside them

| # | Where | Number or statement | Problem | What would close it |
|---|---|---|---|---|
| 1 | 1, paragraph 5; 2.5 | Mars gravity "2.3 times the Moon's" and 3.71 m/s²; conjunction "every 26 months"; round trip "6-44 minutes" | no citation; [107] now covers only the blackout length and the upper delay | a NASA primary source for Mars gravity, the synodic period and the range of light time |
| 2 | 1, paragraph 4 | "about six times the stopping distance" at 15 km/h [15, 16] | the factor is our arithmetic from the gravity ratio, with no equation beside it; the speed is the earlier reference vehicle's (NASA's 2026 figure is 10 km/h, [84]) | state the equation (Section 3.2 has it) and the speed's date in the sentence |
| 3 | 2.5; Table 2 | [38] S. Bhakta, "Lunar Logistics, Mobility, and Cargo", February 2025 | MB02 section 1 found no white paper of that title on NASA's page; the 2025 Architecture Update points to a 2024 paper "Lunar Logistics and Mobility" that is not listed either | verify the document and its ID, or drop the entry (the list must then be renumbered); [85] already carries the figure |
| 4 | 2.5 | "about 25 minutes without completing a call" [49] | trade press (secondary) | the Nokia release that P3 cites as [101], if it states the figure |
| 5 | 2.5 | IM-3 slipped "to the first quarter of 2027" [39, 77] | a trade report of an earnings call (secondary) | a NASA or company primary statement |
| 6 | 2.5 | "0.3 m/s" [58] | a vendor's summary of ISO 3691-4; the standard was not read (the text says so) | the standard itself |
| 7 | 1, paragraph 3; 2.5; Table 1 | Kim, Li, Wang [3] | unread. The earlier note read an abstract in the IAF archive; MB04 found "no abstract online" on 4 December. The two notes disagree | obtain the GLEX 2025 proceedings paper (three pages, doi:10.52202/080562-0026) |
| 8 | 2.5 | Apollo 12 and Surveyor 3, "155 m" [86] | Anderson et al. [37] give 180 m for the same event (MB04 4.3); the paper prints NASA's figure only | name both, or the primary Apollo source |
| 9 | 2.4 | "error traces 35 steps long" [31, 50] | [50] (a book) and [32] have no DOI; [31] has one | publisher's record |
| 10 | 2.6 | "parts in 10^10" [70] | a data sheet read as a copy on a third-party host | the maker's own address or document number |
| 11 | 1; 2.7 | "NASA's 5 m terrain" [41]; our earlier preprints [40] to [42], [44], [45] | no data-product ID for the terrain in this paper's list; the preprints have no DOI, arXiv ID or address | the data product with its ID (PGDA product, as in `paper/atc/PREREG7.md`); identifiers for the preprints |

Open items: 11.

## C. NASA sources older than 2021 that a newer NASA document in the notes supersedes

None is superseded. The NASA or NASA-hosted sources older than 2021 that Sections 1 and 2 cite, with the reason
each stays:

| Entry | Date | Used for | Newer NASA document in the notes | Verdict |
|---|---|---|---|---|
| [1] Artemis Accords | 13 October 2020 | safety zones, notification | none replaces the text (MB01 7.6 quotes NASA's 2026 FAQ on sharing information; it does not restate the Accords) | stays; a policy text, used as such |
| [8] UTM Concept of Operations, NTRS 20190000370 | 2016 | the structure of drone traffic management | none in the notes | stays; not a lunar source |
| [9] NASA/TM-2020-220462 | January 2020 | measured message latency in a field test | none in the notes | stays; a measurement not repeated |
| [15] Apollo 16 braking (Working on the Moon) | history page | a measurement on the Moon | none | stays; history |

NASA sources that are 2021 or later but older than the Moon Base plan of 24 March 2026, and how the text now treats them:

| Entry | Date | Used for | Newer NASA document in the notes | Status |
|---|---|---|---|---|
| [16] reference-vehicle teleoperation study, NTRS 20240011392 | 2024 or 2025 | 15 km/h, 20° | [84], March 2026: Lunar Terrain Vehicle 10 km/h, slopes of 20° | both printed in Section 2.5 and Section 7.1; rule R1 gives its distance at both 10 and 15 km/h |
| [38] | February 2025 (unconfirmed) | ">1,000 m" | [85] is the primary source of the figure | [85] cited beside it; see open item 3 |
| [85], [86], [107] white papers | 2023 and 2024 reviews | ejecta constraint, keep-out zones, Mars blackout | none replaces the sentences quoted; MB02 found no 2026 white papers | labelled "written before that plan" in the text and in the entries [85], [86] |
| [2] OTPS policy analysis | 30 September 2022 | corridors of 20-40 m, the 2 km Apollo boundary | none in the notes | unchanged |
| [51] LunaNet Interoperability Specification v5 | January 2025 | the surface link left to bilateral agreement | none: NASA's August 2026 paper still cites version 5 (MB01 5.5) | unchanged |
| [67], [68] navigation-service papers | 2024, 2025 | a 10-metre-class fix from about 2029 | [90], August 2026: position knowledge 50 m, 25 m, 10 m (3 sigma) by phase | both printed (Sections 2.6 and 7.1); not the same statistic |

## D. Other points for the editor

- Dresner and Stone [7] is described in detail from the earlier note (graded High there). MB04 4.6 reached its title
  only. The description was left as it is.
- "Eight landings a year in three lander classes" (Section 7.1) is typed from the scenario code, flagged Assumed.
- Section 7.1 also names E62 (landing closures at NASA's cadence) beside E63 and E64, because rule R5 is this paper's.
- The year-by-year landing counts of [84] were read by eye from picture slides with no legend (MB01 2.3).
- Title-only readings printed as such: [98], [104]. Abstract-only readings printed as such: [91], [92], [93], [95],
  [96], [100] to [102], [105], [106].
- Checklist steps covered: 02, 03, 04 currency, 05, 07 for Sections 1 and 2 only, the old name of the base. Not
  covered: step 01, step 06, step 07 for Sections 3 to 9, and one citation style across all 107 entries.
- The "Use of AI tools" section and the table of Section 8 were not touched.

## E. Second pass of 4 December 2026: NASA documents from notes 03 and 05

Sources: `research_notes/Moon Base/03_ntrs_and_techport.md` and `05_lucci_lunanet_and_lrip.md`. No result value
was changed; `values.json` is equal to the file before the pass.

| Where | Added | Source and pages |
|---|---|---|
| 2.5, paragraph 1 | remote-driving speeds of the Lunar Terrain Vehicle under delay: 3.24, 2.56, 2.03 and 1.76 km/h at 0, 4, 6 and 8 s; the study's assumptions | [78], NTRS 20240001217, pages 10, 13, 17 and 54 (Table 20), as note 03 section 2.2a gives them |
| 2.5, paragraph 1 | separation between two cooperating crew rovers left to flight rules, no value | [109], NTRS 20260000972, section on LTV-PR cooperative operations (no page numbers), note 03 section 2.2b |
| 2.5, paragraph 2 | plume: analyses per vehicle, mission and site; particle speeds; the 2 to 26 t range; relocation of mobile assets; landing again at the same place deferred to a later revision | [108], NTRS 20250002845, pages 41, 42 and 44, note 03 section 2.3a |
| 2.5, paragraph 3 | a path changes under repeated use; 10 % slip on Apollo 15 | [108], page 44, note 05 section 2.6 and note 03 section 2.3a |
| 7.1 | a sixth difference: who moves the cargo off the lander | [109], section on logistics transfer operations, note 03 section 2.1b; the phase statements from note 03 section 2.1c, cited as [110] |

Not changed: the statement of Section 2.5 that no separation in print is stated as a time window or tied to
traffic. The data book gives no distance, and note 03 found none in NASA's report server.
