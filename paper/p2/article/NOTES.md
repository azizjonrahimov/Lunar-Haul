# P2 article: notes

The article edition of P2 (`paper/ARTICLE_FORMAT.md`): `article.html` and `rules_of_the_road_article.pdf`, built by
`build_article.py` from the five part files, the figures of `figures.py` and the values of the extended report's
build (`paper/p2/build_p2.py` with `phase6.py`, imported, not copied).

Built state when these notes were written: 29 pages, 11,772 words of running text (abstract to conclusion, without
tables, captions and equations; the captions hold 1,492 more), abstract 249 words, 13 figures (3 schematics, 9 of
results, one of the setting), 8 tables (10, 12, 10, 12, 10, 11, 12 and 6 rows), 56 references, 4 numbered equations,
no appendix. `article_report.json` holds the counts of the last build.

## 1. What the article is, against the extended report

The article is a rewrite, not a cut. It states one question (can simple rules of the road keep surface robots of
different owners apart without Earth, and what do the rules cost?), gives six findings each with its figures, names
the checks that matter in a sentence or two, and sends the reader to the extended report for the rest. It says less
than the report, with one exception named in section 3 below; every number is filled by the build from the same
results files.

Most numbers of the extended report sit inside composed sentences that carry its own section and table numbers, so
the article could reuse only its short values (`{{P2-...}}`, 58 of them). The other 192 values are `{{P2A-...}}`,
computed in `build_article.py` (`article_values`) from the same results files with the report's number formats, each
with a check of the direction the article's sentence asserts where it asserts one (68 check statements, several inside loops). All of them were compared by eye with
the numbers printed in `paper/p2/paper.html`.

Section numbers below are those of the extended report (`paper/p2/paper.html`).

| What the article leaves out or shortens | Where it lives in the extended report |
|---|---|
| Every cell of the logistics experiment (27 cells: delay, 90th percentile, items, bay wait, conflicts, referred to Earth, hours waited) and every paired difference (36 rows) | 5.1 to 5.5, Tables 4 and 5. The article shows the delay and the added share as Figure 8 and the Earth referral as Figure 9 |
| The 90th percentile, items delivered, urgent wait and operator hours at today's fleet; bay wait per owner; bays every 0.5 and 2 km; the 5 % share | 5.1, 5.2, 5.5 |
| The per-type encounter table (generated, driven, effective n, near misses, minimum margin, deadlocks, blocked by a fault, finished, incomplete, emergency brake), for the Moon and for Mars | 5.6 Table 6, 5.8 Table 7. The article keeps the bound and the violations per type (Figure 5) and three counts in the text |
| The history of the simulator's defects: the stopped first run and its counts, the three passes of the landing-closure type, the gap metric narrowed, the stall classifier, the spot reruns, the regenerated deadlock flags | 3.5, 5.6, 7. One sentence in the article's 3.7 |
| The unweighted Clopper-Pearson limit for the fresh-seed landing closure and why it is not comparable; the paired delay change under the request rule; gaps below R1's distance that are not hard violations | 5.6 |
| The checker's four counterexamples found in development (three in the checker, one in the reading of R3) | 5.7 |
| Mars in detail: the bound per type at 2,000 encounters, the ring and closure deadlocks on Mars in the text, the conflict trace (rate per 1,000 traversals, the factors 1.18 and 1.51), the hardware reading of the 7.7 degree limit by friction value | 5.8 Tables 7 and 8, 6.1. The article keeps Figure 9, Figure 6b and four sentences |
| The position table by layer set and fleet (median, 95th percentile, share of steps with the bound over the budget, fix stops), the eight-times cells, the control sweep of the four ranging inputs, the coverage of the vehicle's own bound | 5.9 Table 9, 7 |
| Reservation overlaps in true time: the counts with and without a margin, the analysis that showed the count to be a property of how back-to-back windows are filed, durations, the gap at entry | 3.9, 5.9 Table 10. One sentence in the article's 4.5 |
| The equivalence test of the margin clause, the Wilcoxon test, the values before the correction of the position model | 5.9 |
| The clock table (14 rows by four guards), one-way ranging errors, the no-guard column, the four-times control, frequency steering, the two time scales | 5.10 Table 11. The article keeps Figure 11 |
| The detector table (five detectors by five fault types in five blocks, with delays), the realised false-alarm intervals, results by ranging class, the events with an alarm already on, the looser rate, the single test without the persistence rule | 5.11 Table 12. The article keeps Figure 13 |
| The check on real spacecraft telemetry (SMAP and MSL channels) | 5.11 Table 13. Not in the article at all: it is not position data and supports no choice of detector |
| Agreement by trimmed averaging in detail (cells, the base mast as a node, two faulty rovers) | 5.11. Two sentences and a row of Table 6 in the article |
| Lost link in detail: twelve retry budgets, ledgers to Earth, the age of the base's picture, hours waiting at the return point, the corrections of 13 and 14 November | 5.12. The article keeps Figure 12a and the counts of unconfirmed reservations |
| The 8 failed and 9 skipped verification checks by name; the cargo-id defect and its fix; the Phase 6 verification rows | 3.8, 5.13. Counts only in the article's 3.7 |
| The seven propositions with proofs and their numbers (dead-reckoning growth, the margin rule, maximum safe speed, reservations and the gap, the chi-square test, the clock guard, trimmed-mean agreement) | Appendix A. The article states the gap (Equation 2), the margin (Equation 4) and the bound (Equation 3) without calling them propositions |
| The full table of claims (44 rows) | 8, Table 14. The article has 12 rows (Table 7) |
| The five changes to the first pre-registration and the dated changes of the second, one by one; the Holm correction over the confirmatory family | 4.5, 4.6. The article names the three that matter and the controls made after the results |
| Related work in full: conflict-based search and the large-scale planners, the European U-space rule, control barrier functions, reachability, TLA+, signal temporal logic, the remote-driving study, the cellular and CADRE radio status, roads, dust and shadow planning | 2.1 to 2.6 |
| Future work | 6.5 |

## 2. Things a reader of the article should know were cut, and what I would not have cut

- **The caution speed and what a driver on Earth costs** (Proposition 3: 14.4 km/h with an on-board reaction against
  8.6 km/h with a driver on Earth at 20 m of sight). It is the report's one quantitative link to NASA's remote-driving
  study and to the lost-link rule's caution speed. It needs the proposition, the study and a paragraph; there was no
  room. I would put it back first.
- **The overlap analysis** (5.9). The article says in one sentence that the count is not a safety result. The report's
  account of how a result was first misread and then withdrawn is a negative finding in its own right.
- **The conflict trace on Mars** (why Mars has 94 conflicts against 53): the article gives one sentence and the share
  of the year with a waiting pair.
- **The real-telemetry check** is absent. Nothing in the article depends on it.
- **Bay spacing and the per-owner bay wait** (owner A waited most). Not in the article.
- The second Mars geometry "planned and not run" is one clause; the reason (the terrain reader) is in the report.
- H11's second condition "could not have failed" is said; the one-way ranging numbers behind it are not.

## 3. What the article has that the extended report does not

1. **The lost-link return driven in the engine** (`results/E54_lost_link_engine.json`, B-123, made 4 December 2026):
   article section 4.7, Figure 12b and 12c, one row of Table 7, one sentence in 5.1 and one in 5.3. It is labelled each
   time as a control run added after the results were known, with both stated limits: the near-zero count of the
   "unplanned" reading is partly a property of the engine (only road waits are placed on a route), and the "every
   loss" reading counts only the direct view of the mast, so its cost is an upper bound on the replay's rule. The
   values are `{{P2A-LLE-...}}`. The extended report still says "No logistics run of this paper contains the ladder";
   the article says instead that entry at caution speed into an unconfirmed segment is not priced. LEAD: the report's
   sentences in 5.12, 6.1 and 7 need the same result when it is next revised.
2. **Three quotations from NASA documents taken from research notes 09 and 11**, which the report's notes (88, 110) do
   not cover: the lost-communication requirement of the EHP concept of operations ("execute all critical functions
   without communication with Earth", order of operations to be determined; note 09 section 4.1), the policy
   analysis's "are not exclusion zones", "there is no technical basis for such blanket determination" and "transit
   corridors" (note 09 sections 3.4 and 4.3, pages 30, 31 and 61 of the report), and the content of the abstract of
   Kim, Li and Wang (2025) as policy only: priority of passage, direction of mutual bypass, signals (note 11 section
   3). They are cited to the documents themselves (report entries 109, 2 and 3) together with a new entry,
   `mbnotes2`, for the two notes; the entry is typed in `build_article.py` (EXTRA_REFS). If LEAD prefers, add it to
   `paper/p2/NOTES.md` as entry 111 and cite it by number.
3. **Figures.** The report has three; the article has thirteen, all drawn from results files by `figures.py`. Two
   show things the report gives only in words: the map of where the one-lane road and the conflicts are (Figure 2,
   from `ATC_roads_corridor.json`, `B117h_conflict_trace.json` and the road layer's own segment builder) and the
   uphill sweep (Figure 7, from `E45_uphill.json`).

Nothing else is new. Where the article's wording differs from the report's it is weaker or the same; the checks in
`article_values` stop the build if a direction is contradicted.

## 4. Layout

- `article_layout.json` was written by `--reflow`. Two pages still end about 44 mm early (page 7, before the map;
  page 25, before the last table), because a figure or table cannot pass the next one.
- The table of registered expectations (Table 6) stands at the head of Results, cited from the section's first
  paragraph, and section 4.9 refers back to it. At the end of Results it left a third of a page empty and pushed the
  article to 30 pages.
- Figure files are numbered as the article numbers them (`fig02_roads` is Figure 2).

## 5. References: reading status

Numbered as the article prints them (order of first citation). "Report no." is the number in the extended report
(`paper/p2/NOTES.md`), which is also the citation key in the part files. The status is carried from that file and
from the research notes it names; nothing was read anew for the article.

| Article no. | Report no. | Entry | Reading status |
|---|---|---|---|
| 1 | 54 | NASA. News release on Lunar Terrain Vehicle Phase 1 task orders, 26-27 May 2026. https://www ... | taken from the reference list of the companion paper P1 (its entry 37), High |
| 2 | 42 | A. Rahimov. What Earth's Horizon Costs a Lunar Base: Terrain-Masked Communication Windows in ... | taken from the reference list of the companion paper P1 (its entry 42) |
| 3 | 83 | NASA. Moon Base User's Guide. NP-2026-04-6806-HQ, April 2026, 16 pages. https://www.nasa.gov ... | Moon Base notes 01 and 02; 16 pages, read in full |
| 4 | 84 | C. Garcia-Galan. "Building the Moon Base." Slides of NASA's Ignition event, 24 March 2026, 6 ... | Moon Base note 01; all text read; slides 17, 27 and 36 are pictures without a legend, read as images |
| 5 | 85 | NASA. Lunar Mobility Drivers and Needs. Moon to Mars Architecture white paper, 2024 Architec ... | Moon Base note 02; read in full (the figure of more than 1,000 m is on page 1) |
| 6 | 86 | NASA. Safe and Precise Landing at Lunar Sites. Moon to Mars Architecture white paper, 2023 A ... | Moon Base note 02; read (pages 2 and 4) |
| 7 | 109 | NASA. Extravehicular Activity and Human Surface Mobility Program (EHP): Integrated Concept o ... | Moon Base note 03: a Word file without page numbers, searched by keyword and cited by section. The two statements on lost communication used in the article are from Moon Base note 09 (section 4.1), whose reader read the document end to end and re-checked 17 quotations by exact search |
| 8 | mbnotes2 | NASA's Moon Base, research notes 09 and 11 (4 December 2026) | the research notes themselves (notes 09 and 11). NOT in the extended report's list: added for the article |
| 9 | 88 | NASA's Moon Base, research notes 01 (NASA's Moon Base programme), 02 (the Moon to Mars archi ... | the research notes themselves (notes 01, 02 and 04) |
| 10 | 1 | The Artemis Accords: Principles for Cooperation in the Civil Exploration and Use of the Moon ... | research note on traffic and safety (TAS), High |
| 11 | 2 | G. Swiney, A. Hernandez. Lunar Landing and Operations Policy Analysis. NASA Office of Techno ... | research note on traffic and safety (TAS), High; for the article the quotations on safety zones, the blanket distance and transit corridors are from Moon Base note 09 (sections 3.4 and 4.3), whose reader read the report end to end and re-checked 22 quotations by exact search |
| 12 | 3 | K. Kim, B. Li, Y. Wang. "Lunar Surface Space Traffic Management: Considerations for Future R ... | research note on traffic and safety (TAS), High for the abstract; full paper not available: the paper cites the abstract and says so; Moon Base note 11 (section 3) gives the content of the abstract (policy only); the three pages were not read |
| 13 | 4 | D. Silver. "Cooperative pathfinding." AIIDE 2005, pp. 117-122. | research note on traffic and safety (TAS), High |
| 14 | 5 | W. Hönig, S. Kiesel, A. Tinka, J. W. Durham, N. Ayanian. "Persistent and robust execution of ... | research note on traffic and safety (TAS), High |
| 15 | 6 | J. Li, A. Tinka, S. Kiesel, J. W. Durham, T. K. S. Kumar, S. Koenig. "Lifelong multi-agent p ... | research note on traffic and safety (TAS), High |
| 16 | 7 | K. Dresner, P. Stone. "A multiagent approach to autonomous intersection management." Journal ... | research note on traffic and safety (TAS), High |
| 17 | 8 | P. Kopardekar, J. Rios, T. Prevot, M. Johnson, J. Jung, J. E. Robinson. "Unmanned Aircraft S ... | research note on traffic and safety (TAS), High; DOI to check |
| 18 | 13 | K. L. Hobbs, M. L. Mote, M. C. L. Abate, S. D. Coogan, E. M. Feron. "Runtime assurance for s ... | research note on traffic and safety (TAS), High for the abstract |
| 19 | 14 | S. Shalev-Shwartz, S. Shammah, A. Shashua. "On a formal model of safe and scalable self-driv ... | research note on traffic and safety (TAS), High |
| 20 | 15 | NASA. Working on the Moon, Lunar Roving Vehicle performance page (Apollo 16 braking). https: ... | research note on traffic and safety (TAS), Medium |
| 21 | 40 | A. Rahimov. Who Hauls the Habitat? A Verified Simulation Testbed, a Pooled Dispatch Marketpl ... | taken from the reference list of the companion paper P1 (its entry 40) |
| 22 | 41 | A. Rahimov. Where the Lander Lands: Landing Precision, Pad Standoff, Plume Keep-Out and Rove ... | taken from the reference list of the companion paper P1 (its entry 41) |
| 23 | 43 | Pre-registration: paper/atc/PREREG.md in the repository at github.com/azizjonrahimov/Lunar-H ... | taken from the reference list of the companion paper P1 (its entry 43) |
| 24 | 59 | Pre-registration of the Phase 6 experiments (positioning, time, lost link, integrity): paper ... | the file itself |
| 25 | 44 | A. Rahimov. Working Together Without Earth: Job Sharing, Team Lifts, Learned Bidding and a M ... | companion paper (its article edition exists) |
| 26 | 45 | A. Rahimov. The Vehicles, the Network and the Market: What Lunar ATC Puts Inside Each Vehicl ... | companion paper |
| 27 | 19 | M. Čáp, P. Novák, A. Kleiner, M. Selecký. "Prioritized planning algorithms for trajectory co ... | research note on traffic and safety (TAS), Medium |
| 28 | 23 | E. G. Coffman, M. J. Elphick, A. Shoshani. "System deadlocks." ACM Computing Surveys 3(2):67 ... | research note on traffic and safety (TAS), High |
| 29 | 9 | J. Rios et al. UAS Service Supplier Network Performance: Results and Analysis from Flight Te ... | research note on traffic and safety (TAS), High |
| 30 | 28 | M. Alshiekh, R. Bloem, R. Ehlers, B. Könighofer, S. Niekum, U. Topcu. "Safe reinforcement le ... | research note on traffic and safety (TAS), High |
| 31 | 29 | S. Mitsch, K. Ghorbal, D. Vogelbacher, A. Platzer. "Formal verification of obstacle avoidanc ... | research note on traffic and safety (TAS), Medium |
| 32 | 33 | J. A. Hanley, A. Lippman-Hand. "If nothing goes wrong, is everything all right? Interpreting ... | research note on traffic and safety (TAS), High |
| 33 | 35 | D. Zhao, H. Lam, H. Peng, S. Bao, D. J. LeBlanc, K. Nobukawa, C. S. Pan. "Accelerated evalua ... | research note on traffic and safety (TAS), High |
| 34 | 94 | P. T. Metzger. "Erosion rate of lunar soil under a landing rocket, part 2: Benchmarking and  ... | Moon Base note 04; full text (arXiv) |
| 35 | 95 | L. Qiao, M. Hess, L. Xu, C. Wöhler, J. W. Head, J. Chen, Y. Wang, R. Bugiolacchi et al. "Ext ... | Moon Base note 04; abstract only (the publisher blocked the PDF), and the entry says so |
| 36 | 96 | R. N. Watkins, P. T. Metzger, M. Mehta, D. Han, P. Prem, L. Sibille, A. Dove, B. Jolliff et  ... | Moon Base note 04; abstract only, and the entry says so |
| 37 | 37 | S. L. Anderson, P. Saxena, P. T. Metzger. "Mitigating plume surface interactions using lunar ... | research note on traffic and safety (TAS) via novelty_prior_art.md, Medium; initials, DOI and the full-text reading from Moon Base note 04 |
| 38 | 108 | NASA. Moon to Mars (M2M) Lunar Surface Data Book, M2M-30044, Baseline, NASA/TP-20250002845,  ... | Moon Base notes 03 and 05; pages 40 to 46 and 49 to 51 of 93 read |
| 39 | 107 | NASA. Mars Communications Disruption and Delay. Moon to Mars Architecture white paper, 2023  ... | Moon Base note 02; read |
| 40 | 67 | Gramling, Crenshaw, Murata, Swinden, Melman, Stallo, Ventura-Traveset. "Towards LunaNet Luna ... | protocol note 01 (INTEROP25), opened |
| 41 | 60 | Maimone, Cheng, Matthies. "Two years of visual odometry on the Mars Exploration Rovers." Jou ... | protocol note 01 (MAIM07), opened; volume and pages to add |
| 42 | 62 | Daftry et al. "LunarNav: Crater-based localization for long-range autonomous lunar rover nav ... | protocol note 01 (DAF23), opened |
| 43 | 64 | Janicijevic et al. "Demo: Small PLaNS towards Mars: Exploiting ultra-wideband for self-local ... | protocol note 01 (PLANS18), opened |
| 44 | 73 | Federal Aviation Administration. Notice N JO 7110.724, UAS Lost Link, effective 11 October 2 ... | protocol note 03 (FAA16), opened |
| 45 | 75 | VDA, VDMA. VDA 5050: Interface for the communication between automated guided vehicles and a ... | protocol note 03 (VDA5050), opened; title to check |
| 46 | 72 | LeBlanc, Zhang, Sundaram, Koutsoukos. "Consensus of multi-agent networks in the presence of  ... | protocol note 03 (LEBLANC12), opened; proves the conditions for the continuous-time protocol; the discrete-time journal paper of 2013 was not opened and is not cited |
| 47 | 76 | Rabideau, Russino, Branch, Dhamani, Stegun Vaquero, Chien, de la Croix, Rossi. "Planning, sc ... | protocol note 04 (C1), opened |
| 48 | 57 | C. J. Clopper, E. S. Pearson. "The use of confidence or fiducial limits illustrated in the c ... | research note on traffic and safety (TAS), High |
| 49 | 69 | Parker et al. "GNSS reception at the Moon: First results of the Lunar GNSS Receiver Experime ... | protocol note 01 (LUGRE26), open-access copy opened |
| 50 | 70 | Microchip. CSAC SA65 Chip-Scale Atomic Clock, data sheet. https://gps-world.biz/wp-content/u ... | protocol note 01 (CSAC), a copy of the data sheet opened |
| 51 | 80 | Lunar Rover Interaction Protocol, research notes 01 (positioning and time), 03 (communicatio ... | the notes themselves; each lists the sources it opened and those it could not verify |
| 52 | 55 | B. Efron, R. J. Tibshirani. An Introduction to the Bootstrap. Chapman & Hall, 1993. | taken from the reference list of the companion paper P1 (its entry 53) |
| 53 | 56 | D. J. Schuirmann. "A comparison of the two one-sided tests procedure and the power approach  ... | taken from the reference list of the companion paper P1 (its entry 46); title to check |
| 54 | 89 | Pre-registration of the Phase 7 experiments (the Moon Base scenarios; terrain-aware landing  ... | the third pre-registration file in the repository; its experiments are not in the article |
| 55 | 90 | NASA. "NASA Mission Needs at the Moon: Communications, PNT, and Observability." 28 August 20 ... | Moon Base note 01; 7 pages, read in full |
| 56 | 110 | NASA's Moon Base, research notes 03 (the NASA Technical Reports Server and TechPort) and 05  ... | the research notes themselves (notes 03 and 05) |

Entries read only in abstract, by title, or through a vendor's summary are marked so in the printed list (the
extended report's entries carry that wording). Entries 17 (the unmanned-aircraft traffic concept), 41 (visual odometry),
45 (VDA 5050) and 53 (the two one-sided tests) of the article's list have bibliographic details still to be checked
against the publisher's record, as `paper/p2/NOTES.md` records; the article prints none of those notes.
