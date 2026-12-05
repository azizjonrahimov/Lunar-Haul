# P1 source audit (4 December 2026, Phase 7 framing and related-work pass)

Checked against the checklist of `research_notes/Moon Base/04_literature_and_challenge.md`, section 1.2. Scope: the
Introduction (Section 1) and Related work (Section 2) of `part1_front.html` and `part2_related.html`, sentence by
sentence, for every number; and every NASA source in the reference list for its date. A "document ID" here is a DOI,
an arXiv ID, an NTRS or report number, a standard's number, or the address of the document itself. Journal volume
and pages alone do not count. Numbers that the build fills from results files (the `{{P1-...}}` placeholders) are
this study's own results and are not listed. No result value was changed; `values.json` is equal to the file
before the pass.

Sources used for fixes: Moon Base notes 01, 02 and 04 (MB01, MB02, MB04). Note 03 had not arrived.

## A. Fixed in this pass

| Where | Number or statement | What was wrong | Fix |
|---|---|---|---|
| 1, new paragraph 2 | 21 / 24 / 28 landings; about 4,000 / 60,000 / 150,000 kg; phase years | the paper had no NASA 2026 figures | added with [82] (User's Guide, NP-2026-04-6806-HQ) and [83] (Ignition slides); the web pages' different phase years are named, with [93] |
| 1, paragraph 3 | "about half of every month" | cited only to our own preprint [42] | NASA's white paper added beside it, [95] (MB02 [CN23] p.2: "only about half of every sidereal month") |
| 1, paragraph 3 | 17-43 % and 80-86 % [38] | a 2025 NASA source, older than the Moon Base plan, not labelled | labelled "in a paper of 2025"; NASA's 2026 coverage needs (50 %, over 90 %, 99 %) are in Section 7.1 with [85] |
| 1, paragraph 6 | 80 kg, 2,000 kg (fleet) | no source beside the figures | pointer to Table 2, which flags each figure |
| 2.5 | Kondor et al. [28], Séjourné et al. [27] | entries had no document ID | DOI and arXiv ID added (the ones `paper/p3/NOTES.md` carries for the same works) |
| 2.6 | de la Croix et al. [32] | paywalled, read in abstract, entry did not say so | entry and text now say "abstract only" (MB04 4.2) |
| 2.6 | Kim, Li, Wang [50] | no initials, pages or DOI | added from MB04 4.3 (Crossref record); "not read in full" printed |
| 2.5, 2.6, 2.7, Table 1 | prior lunar multi-owner auction; campaign logistics; surface cargo | not cited | [86] to [92] added, each with DOI or arXiv ID and its reading status |
| 2.7 | novelty statement | no statement of the search and its limits | "not found in OpenAlex, arXiv and Crossref with the search terms listed"; Google Scholar and Semantic Scholar unavailable (MB04 4.0, 5, 8) |

## B. Open: numbers in Sections 1 and 2 with no primary source and document ID beside them

| # | Where | Number or statement | Problem | What would close it |
|---|---|---|---|---|
| 1 | 1, paragraph 1 | cargo rovers "able to move a tonne or more exist so far only as company designs" | no citation | the makers' pages that P3 cites as [2, 3]; MB01 8.1 item 4 found no such figure on NASA's pages, so the source is the companies, and the sentence should say so |
| 2 | 1, paragraph 3 | 59 %, about 16 days, about 11 days, 1.2 km [42] | our own preprint; entry [42] has no DOI, arXiv ID or address (the same holds for [40], [41]) | an identifier for the three earlier preprints, or the repository path of each |
| 3 | 1, paragraphs 6 and contributions; 2.7 | "NASA's 5 m terrain" | no data-product ID in this paper's list (Section 3.1 names NASA Goddard's laser-altimeter tile; `paper/atc/PREREG7.md` calls it PGDA product 90, a wrong label corrected in its section 10.1: the 5 m tile is PGDA product 78, Barker et al. 2021) | add the data product with its ID, as P3 does in its entries [90], [92] |
| 4 | 1, paragraph 6 | "10 m mast" | an assumed input, no source or flag beside it (Section 3.4 flags it) | a pointer to Section 3.4 |
| 5 | 2.1 | "fewer than about 200 robots" [1] | entry [1] has volume and pages, no DOI | DOI from the publisher's record |
| 6 | 2.1 | Hungarian method optimal; greedy "within a factor of two" | no citation (NOTES.md already lists Kuhn 1955 as missing) | a primary reference for each |
| 7 | 2.1 | "at most twice the optimum" [2, 3]; "half the optimal score" [5, 74] | [2] and [5] have no DOI ([3] has an address, [74] an arXiv ID) | DOIs from the publisher's record |
| 8 | 2.5 | "about 20-30 %" [51]; the obstacles of [29] | no DOI; both titles still "to confirm" in NOTES.md | publisher's record |
| 9 | 2.6 | IM-3 "planned for the first quarter of 2027" [73] | a trade report of 15 September 2026 (secondary); the notes hold no NASA primary for the date (MB04 3.1 quotes "no earlier than early 2027" from the challenge page, also secondary) | a NASA or company primary statement |
| 10 | 2.6 | Kim, Li, Wang [50] | the one paper on lunar surface traffic; unread (MB04: title and metadata only) | obtain the GLEX 2025 proceedings paper |

Open items: 10.

## C. NASA sources older than 2021 that a newer NASA document in the notes supersedes

None. The NASA sources in the reference list are dated 2023 to 2026 ([37], [38], [39], [49] undated page,
[75], [76], [82] to [85], [95]).

NASA sources that are 2021 or later but older than the Moon Base plan of 24 March 2026, and how the text now treats
them (plan rule: read as the earlier plan and labelled so):

| Entry | Date | Used for | Newer NASA document in the notes | Status |
|---|---|---|---|---|
| [38] LCRNS paper, NTRS 20250003321 | 2025 | direct-to-Earth and one-relay coverage | [85], August 2026: relay coverage needs by phase | labelled in Section 1; both sets of numbers printed (Sections 1 and 7.1). They are different quantities and neither replaces the other |
| [84] Lunar Mobility Drivers and Needs | 2024 | the dispatch framing | none replaces the sentence quoted | labelled "written before the Moon Base plan" in text and entry |
| [95] Lunar Communications and Navigation Architecture | 2023 review | Earth visible about half of each month | none | entry gives the review year; not labelled in the text |
| [39] LunaNet Interoperability Specification v5 | January 2025 | what LunaNet leaves open | none: NASA's August 2026 paper still cites version 5 (MB01 5.5) | unchanged |

## D. Other points for the editor

- "Eight landings a year in three lander classes" (Section 7.1) is typed from the scenario code
  (`lunarsim/atc/p5.py` on `PHASES["P2"]`), flagged Assumed. It is an input, not a result, and no results file holds it.
- The year-by-year landing counts of [83] were read by eye from three picture slides with no legend (MB01 2.3);
  the text says so.
- NASA's documents give different phase years (MB01 2.1); the text names both and follows the slides.
- Checklist steps covered by this pass: 02 (NASA primary sources first, document IDs written out), 03 (novelty checked
  against the literature note and the check cited), 04 currency (dates and the earlier-plan label), 05 (abstract-only
  and title-only readings printed), 07 for Sections 1 and 2 only, the old name of the base. Not covered: step 01
  (one testable question with units in the first paragraph), step 06 (a reference manager), step 07 for Sections 3
  to 8, and one citation style across all 95 entries (older entries still lack initials or DOIs; NOTES.md lists them).
- The "Use of AI tools" section and Table 12 were not touched.

## E. Second pass of 4 December 2026: the protocol's novelty, and NASA's concurrent work (notes 03 and 05)

Sources: `research_notes/Moon Base/03_ntrs_and_techport.md` and `05_lucci_lunanet_and_lrip.md` (section 4, the
verdict). No result value was changed; `values.json` is the file as it was before the pass.

| Where | Statement before | Problem | Now |
|---|---|---|---|
| 1 | "no standard says what two vehicles of different owners tell each other" | NASA's LuCCI project has baselined requirements on this layer that are not public | "no published standard that we could read says"; the unpublished requirements named with [96, 98] |
| 2.6 | "the layer these documents leave open" with LunaNet only | LuCCI and ICSIS not treated | LuCCI's aim, scope and status quoted [96, 97, 98]; the ICSIS distress message [99]; surface standards as "Forward Work" [104]; what we could not obtain said in the text |
| 2.6 | LunaNet's messages "go from a service provider to a user" | the specification also has provider-to-provider messages | "between a service provider and a user or between two providers, never between two users" |
| 2.6 | no NASA-funded work on multi-robot lunar cargo transport cited | two TechPort grants of September 2026 and NASA's swarm survey absent | paragraph added with [100], [101], [102] |
| 2.7 | search statement names OpenAlex, arXiv and Crossref | NASA's own databases not named | "nor in NASA's report server and technology database [103]" |
| 6.3 | "which no current specification standardises" | as row 1 | "no published specification that we could read"; LuCCI named |
| 7 | no limitation on unread NASA work | the main risk to the protocol's standing | paragraph "The protocol may repeat work we could not read" |
| Table A1 | "None between vehicles of different owners"; "None for the lunar surface" | as row 1 | "None published ... that we could read"; the distress message [99] and M2M-43025 [96, 98] named |

Still open: M2M-43025 and the LuCCI concept of operations are not public. The abstract and the conclusion make no
claim that the message set is new and were not changed (300 and 250 words, at their limits).
