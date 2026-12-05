# P3 source audit (4 December 2026, Phase 7 framing and related-work pass)

Checked against the checklist of `research_notes/Moon Base/04_literature_and_challenge.md`, section 1.2. Scope: the
Introduction (Section 1) and Related work (Section 2) of `part1_front.html` and `part2_related.html`, sentence by
sentence, for every number; and every NASA source in the reference list for its date. A "document ID" here is a DOI,
an arXiv ID, an NTRS or report number, a standard's number, or the address of the document itself. Numbers that the
build fills from results files (the `{{P3-...}}` placeholders) are this study's own results and are not listed. No
result value was changed; `values.json` is equal to the file before the pass.

Sources used for fixes: Moon Base notes 01, 02 and 04 (MB01, MB02, MB04). Note 03 had not arrived.

## A. Fixed in this pass

| Where | Number or statement | What was wrong | Fix |
|---|---|---|---|
| 1, new paragraph 3 | NASA's link, position and time needs by phase | absent | added with [124] (NASA, 28 August 2026): relay coverage 50 %, over 90 %, 99 %; surface position 50 m, 25 m, 10 m (3 sigma); time 1 µs then 0.1 µs; navigation service "Limited / Demonstration", 80 %, 99 % |
| 1, new paragraph 3 | "shared standards that support autonomy"; "interoperable for multiple providers" | NASA's two sentences not quoted | quoted with pages: [5, p.4] and [125, p.206] |
| 1, paragraph 1 | 2,500-10,000 kg a year, 500-15,000 kg [5, 6] | 2024 figures, older than the Moon Base plan, printed as current | "planning of 2024"; the 2026 phase totals added with [122] |
| 1, paragraph 1 | hoppers "about 250 kg" [7] | press reports only | NASA's own page added beside it, [142]: "About 550 pounds including propellant" (MB01 3.3) |
| 2.1 | Lunar Terrain Vehicle, 800 kg [5] | the paper said the requirement "asked for at least 800 kg"; MB02 and MB04 quote the white paper as "limited to 800 kg of uncrewed cargo mass" | the sentence now quotes the white paper |
| [23] | Ashby and Patla | journal DOI missing; the journal title differs from the preprint's | both titles and the DOI given (MB04 4.4) |
| [83] | Kopeikin and Kaplan | preprint only | journal and DOI added (MB04 4.4) |
| [53] | Kim, Li, Wang | no initials, pages or DOI | added from MB04 4.3; the reading status printed |
| [51] | NASA OTPS policy analysis | report number without an address | address added (the one `paper/p2/NOTES.md` entry 2 carries) |
| 2.2, 2.3 | LunaNet services, the deep-space interoperability standards, position, time, mesh, DTN, ISO 23725, intent sharing, incident recorders | not cited | [128] to [141] added, each with DOI or address and its reading status |
| 2.3 | novelty statement | no statement of the search and its limits | "not found in OpenAlex, arXiv and Crossref with the search terms listed"; Google Scholar and Semantic Scholar unavailable; LunaNet's alerts not checked against our hazard message |

## B. Open: numbers in Sections 1 and 2 with no primary source and document ID beside them

| # | Where | Number or statement | Problem | What would close it |
|---|---|---|---|---|
| 1 | 2.1 | hoppers "about 50 km in 14 days" [7] | press reports. MB01 3.3 holds NASA's own figures (Ignition slide 12: "up to 50km each in total"; the Phases page: "about 14 Earth days") | cite [123] for the distance and add NASA's Phases page for the days |
| 2 | 1, paragraph 1 | landers "between 150 kg and 3 t" [11 to 14] | the upper figure is from a secondary reference page (the text says so). NASA's 2026 lander classes are under 100 kg, 500 kg, 2 t, then 5 t and 8 t (MB01 3.7) | NASA's or the maker's primary figure for the 3 t lander |
| 3 | 1, paragraph 2; 2.2 | cellular network "about 25 minutes" [17]; "2-5 km", "3-5 m" | press as summarised; the primary page was not opened by the earlier note | the Nokia release of entry [101], if it states the figures |
| 4 | 1, paragraph 5; 2.4 | mechanism-design and freight figures: "20-30 %", "1 − 1/q", five phases, 120 studies [29] to [38], [65] | [29], [30], [31], [33], [35] to [38] have no DOI; several were read in abstract or not re-read (Section 7 says which) | DOIs from the publishers' records |
| 5 | 2.1 | Pegasus "lighter, arm-less" and the 907 kg of CLV-1 [1, 4] | [4] is trade press; NASA's slides give "500 kg maximum rover mass", the release about 2,000 pounds (MB01 3.1; now stated in Section 7.1) | NASA's design-review figures when published |
| 6 | 2.1 | "occasional deliveries of 12,000-15,000 kg" [6] | MB02 quotes [6] as "up to 15,000 kg"; the range 12,000 to 15,000 kg is quoted from [5] (habitation) and from the lander table of [6] | check the page and cite [5, 6] or reword |
| 7 | 1, paragraph 1; 2.1 | FLEX "2,000 kg", small rover "250 kg", "200 kg" [2, 3] | company pages (claims; the text says so); no NASA figure exists (MB01 8.1 item 4) | none available; keep the flag |
| 8 | 1, paragraph 4; 2.5 | our earlier preprints [56] to [58], [60], [61] | no DOI, arXiv ID or address | identifiers or repository paths |
| 9 | 2.3 | [140] Winfield and Jirotka; [141] Škerlj et al. | the notes give authors, venue and DOI but not the titles; [140] is title-only, [141] abstract-only | titles from the publisher's record; read both |
| 10 | 2.1 | Kim, Li, Wang [53] | unread | obtain the GLEX 2025 proceedings paper |

Open items: 10.

## C. NASA sources older than 2021 that a newer NASA document in the notes supersedes

None is superseded. The NASA or NASA-hosted sources older than 2021 that Sections 1 and 2 cite:

| Entry | Date | Used for | Newer NASA document in the notes | Verdict |
|---|---|---|---|---|
| [21] Hwu et al., NTRS 20080015374 | 2008 | a model of path loss over regolith | no measurement has replaced it: NASA's 2026 data-gap list still asks for it (DN-034 L, MB02 4.2) | stays; the text already says nothing is measured |
| [50] UTM Concept of Operations | 2016 | Table 1 only | none | stays |
| [66] NASA/TM-2020-220462 | January 2020 | measured message latency | none | stays; a measurement not repeated |
| [52] Artemis Accords | 13 October 2020 | safety zones | none replaces the text | stays |
| [64] NSSDC, Apollo Lunar Roving Vehicle | history page | the Apollo rover's batteries | none | stays; history |

NASA sources that are 2021 or later but older than the Moon Base plan of 24 March 2026, and how the text now treats them:

| Entry | Date | Used for | Newer NASA document in the notes | Status |
|---|---|---|---|---|
| [5], [6] mobility and cargo white papers | 2024 | demand per year, element masses, the mismatch | [122], April 2026: totals per phase | labelled as 2024 in Section 1; the 2026 totals added. The 2024 per-year range is not replaced by a 2026 per-year figure in the User's Guide (the fact sheet's "up to 38 tons of cargo per year" for the third phase is not cited here) |
| [19] LCRNS paper, NTRS 20250003321 | 2025 | direct-to-Earth and one-relay coverage | [124], August 2026: relay coverage needs by phase | both printed; different quantities |
| [15] LunaNet Interoperability Specification v5 | January 2025 | what LunaNet standardises | none: NASA's August 2026 paper still cites version 5 (MB01 5.5) | unchanged |
| [16] Lunar Surface Relay concept, NTRS 20230013361 | 2023 | 10 km from a 10 m mast | [123], March 2026: surface network of the second phase "~10km range" | consistent; the 2026 figure is in Section 7.1 |
| [77], [78], [114] navigation-service sources | 2024, 2025 | the service and its signal | [124]: position, time and availability needs by phase | both printed (Sections 3.5 and 7.1) |
| [89] Lunar Reference Frames | 2024 | the frame | none | unchanged |

## D. Other points for the editor

- Section 7.1 does not retype the model's inputs for the navigation service and the time transfer (the build
  composes them in Sections 3.5 and 3.6 from the code); it names them and points there.
- "Eight landings a year in three lander classes" (Section 7.1) is typed from the scenario code, flagged Assumed.
- Our accuracy for the navigation service is a 95 % figure and NASA's need a three-sigma figure; Section 7.1 says
  they are not the same quantity and does not convert one into the other.
- Abstract-only readings printed as such: [130] to [133], [135], [137] to [139], [141]. Title only: [140].
- Checklist steps covered: 02, 03, 04 currency, 05, 07 for Sections 1 and 2 only, the old name of the base. Not
  covered: step 01, step 06, step 07 for Sections 3 to 9, and one citation style across all 142 entries.
- The "Use of AI tools" section and Table 18 were not touched.

## E. Second pass of 4 December 2026: the novelty of the message set (notes 03 and 05)

Source: `research_notes/Moon Base/05_lucci_lunanet_and_lrip.md`, section 4 (the verdict), and note 03. No result
value was changed; `values.json` is equal to the file before the pass.

| Where | Statement before | Problem | Now |
|---|---|---|---|
| 1, two sentences | "is in no space standard"; "no space standard says what two rovers of different owners say to each other" | NASA's LuCCI project has baselined requirements on this layer that are not public | "no published space standard that we could read"; LuCCI named with [143, 145] |
| 2.3 | "We did not check LunaNet's alerts against the hazard message" | now checked in the specification's text | the detection alert is reserved, provider to users, outside LunaNet 1.0 [15, 149] |
| 2.3 | no NASA interoperability work cited beyond the standards site's home page | LuCCI, the LunaNet message list and ICSIS not treated | two paragraphs added with [143] to [149], each quotation as note 05 gives it |
| 3.8 | "What no space standard defines"; LRIP "fills" the gap | reads as a claim to be first | "no published space standard that we could read"; "one proposal for that layer"; three neighbours named (distress message, map message, reference time) |
| 3.8 | LunaNet "carries messages from a provider to a user only" | the specification also has provider-to-provider messages | "between a provider and a user or between two providers, never between two users" |
| Table 5, last row | "None in space standards" | as above | "None published that we could read", with LuCCI's M2M-43025 and the ICSIS distress message |
| 6.5 | no row for LuCCI | the body that holds the nearest requirements was absent | one row added |
| 7 | no limitation on unread NASA work | the main risk to the message set's standing | paragraph "The message set may repeat work we could not read" |

Still open: M2M-43025 and the LuCCI concept of operations are not public; LunaNet's message, time and security
documents are not published. The abstract and the conclusion make no claim about the message set and were not
changed (298 and 249 words, at their limits).
