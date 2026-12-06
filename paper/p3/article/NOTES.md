# P3 article: notes

The article edition of P3 (`paper/ARTICLE_FORMAT.md`): `article.html` and `vehicles_network_market_article.pdf`,
built by `build_article.py` from the five part files, the figures of `figures.py` and the values of the extended
report's build (`paper/p3/build_p3.py`, imported, not copied).

Built state when these notes were written: 30 pages, 11,969 words of running text
(abstract to conclusion, without tables, captions and equations; the captions hold 1,951 more),
abstract 249 words, 14 figures (2 schematics, 11 of results, one of the setting),
8 tables (rows: tab-prior 10, tab-carries 11, tab-messages 7, tab-experiments 10, tab-haulers 5, tab-expect 12, tab-claims 12, tab-nasa 6), 59 references, 4 numbered equations,
no appendix. `article_report.json` holds the counts of the last build; `article_layout.json` holds how far each
figure and table is moved down (written by `--reflow`).

## 1. What the article is, against the extended report

The article is a rewrite, not a cut. It states one question (what must each vehicle carry so that vehicles of
different owners can find their place, keep time, talk and trade without Earth, and does it fit and pay?), gives six
findings each with its figures (position; time and the map; the radio traffic and the lost link; processor and
memory; the market; NASA's numbers), names the checks that matter, and sends the reader to the extended report for the rest. It says
less than the report; the five things it adds are listed in section 3.

Section and table numbers below are those of the extended report (`paper/p3/paper.html`).

| What the article leaves out or shortens | Where it lives in the extended report |
|---|---|
| The vehicle catalogue with every value's flag and source; the Micro-Nova hopper; the comparison of the capacity plateau with lander payloads | 3.2, Table 2. The article has Figure 2a and one paragraph |
| The radio network in detail: line of sight by distance band, the Fresnel test, the two-ray breakpoint, margins of 3, 10 and 15 dB on the mesh, why the horizon check is off on the mesh and on in the link budget | 3.3. The article has Figure 2b and one paragraph |
| The link budget per class (rates at the worst hop and at the horizon, free-space upper bound, spherical ground, latency, mast in reach) | 5.3, Table 7; Proposition 1. Three sentences in the article's 4.4 |
| What sits in each vehicle class, class by class, with what is timed, counted, estimated or derived; the lander's part | 3.4, Table 3. The article has Figure 1 and Table 2 |
| The sizing table; the assumed byte layouts before authentication; messages per robot-hour by type; the market's megabytes a day; the base computer's own reservation check; memory by part | 5.1, 5.2, Table 6. The article has Figure 11 and section 4.6 |
| Failover at three failure rates | 5.4. The article gives the default rate and the count of jobs assigned twice (none) |
| Position: what exists (the providers' schedules), the sensor table with sources, medians, the three fleet sizes in full, the coverage of the vehicle's own bound, the values before the code review | 3.5, Table 4; 5.8, Table 10. The article has Figures 4 and 5, Table 2 and the values at four and eight times the fleet for the clause that failed |
| Time: the three derivations of the lunar clock rate and the White House memorandum; the full clock table; the holdover table (seven uses); frequency steering and mixed time scales (post hoc variants) | 3.6; 5.9, Tables 11 and 12; Proposition 3 and 4. The article has Figure 6 and two holdover values |
| The frame: the 663 m shift at the south pole derived from the kernel, the silent default-frame trap (about 155 m); the maps that exist; the base's rules for accepting map contributions | 3.7; Proposition 5. The article quotes NASA's own 875 m and gives the declaration rule |
| The map table (bytes, tree walk, times at 16 and 100 kbit/s, hits after contact by order); the sweep's other three rates | 5.10, Table 13; Proposition 6. The article has Figure 7 |
| The stack layer by layer with issue dates; what has flown; why the freshness window does not apply to bundles; jamming | 3.8, Table 5. The article has Figure 3 and Table 3 |
| Agreement by averaging among rovers (the trimmed-mean rule, H16 not supported; the base mast as a node) | 5.11. Not in the article; it is the companion paper's subject |
| The traffic table (5 to 80 rovers, three rates, two geometries, with and without authentication, version 0.2, link frames); the split by driving positions at version 0.2 sizes | 5.11, Table 14; 5.2. The article has Figure 8 |
| The lost-link table (award delay, task states, age of information for the worst vehicle, by loss); the ledger at three lifetimes; the replay at version 0.2 sizes; the values before the code review | 5.12, Table 15. The article has Figures 9 and 10 |
| The market: money flow and settlement, how the second price is reconstructed, the audit model; every cell mean per rule and split; every owner in every coalition; the 50/35/15 split in numbers; audits at 5 %; what the alone loss is made of beyond owner C's delivered share | 3.9; 5.5 to 5.7, Tables 8 and 9. The article has Figures 12 and 13 |
| The checks on real data (limb navigation on six Artemis II frames; the Earth-link geometry against the toolkit; 77.4 m without the frame kernel) | 5.13. Not in the article |
| What did not work, item by item (the cargo-id defect, the nine checks not run by name, each corrected value) | 5.14. One sentence in the article's 3.9 |
| Experiment descriptions one by one; seeds and common random numbers; outcomes; statistics; every dated change | 4.1 to 4.7. The article has Table 4 and five paragraphs |
| Market and reality (the staged path from simulation to radio hardware, a yard test and an analogue campaign); future work | 6.5, 6.6, Table 16. Not in the article |
| The limitations in full | 7 and 7.1. The article has four paragraphs and Table 8 |
| The full table of claims (51 rows) and the eight propositions with their derivations | 8, Table 18; Appendix A. The article has Table 7 (12 rows) and Equations 1 to 4 without proofs |
| Related work in full: DARPA Subterranean Challenge, runtime-assurance costs, drone traffic management latency, ISO 23725, intent sharing, incident recorders, VCG and trade-reduction auctions, freight collaboration in detail | 2.1 to 2.5, Table 1. The article keeps what its argument and its honesty need |

## 2. Things a reader of the article should know were cut

- The checks on real data (5.13) are the only place where the extended report touches data from a spacecraft; the
  article does not mention them.
- The article does not report the agreement-by-averaging result (H16, not supported) nor the consequence the report
  draws from it (shared estimates are computed at the base, which is then the node that must not be wrong).
- The frame shift is given as NASA's quotation (up to 875 m), not as the report's own derivation (663 m at the pole).
- The post hoc clock variants (frequency steering, mixed time scales) and the failover sweep at the other two failure
  rates are not mentioned.
- The 50/35/15 split appears in Figures 12b and 13 and in a few values; its table rows are not printed.
- "Market and reality" (what would have to be shown on hardware, in which order) has no counterpart.

## 3. What the article has that the extended report does not

1. **The lost-link return driven in the engine** (`results/E54_lost_link_engine.json`, task B-123): section 4.5 and
   Figure 10b. Labelled as a control run made after the results were known, with its stated limit (the near-zero
   count of the reading "only an unplanned loss" is partly a property of the engine) and the second limit of the
   file's note (the engine counts only a direct view of the mast, so the cost under the other reading is an upper
   bound).
2. **Four NASA TechPort records** in Related Work (RAPID, the plan-ledger project PLUMMRS, the 2025 autonomy study
   with shortfall 1543, the 5G sidelink project), from research note 10; one sentence each, cited by the keys of the
   last section of this file.
3. One sentence that the January 2025 baseline of the LunaNet specification removed the draft's section on surface
   interfaces (research note 05, section 2.3; cited through the notes entry).
4. NASA's own quotation that the two lunar frames "can differ by as much as 875 meters" (the 2024 white paper,
   quoted in research note 06); the report prints the same bound from its own derivation.

5. **The dispatch rules and the fleet size on NASA's Moon Base numbers** (`results/E63_moon_base.json`,
   `results/E64_fleet_sizing.json`, `results/E63_runs.csv`, `results/E63b_marketplace_ablations.json`; BACKEND's report "B-128 DONE" of 5 December 2026 with
   its two corrections; definitions in `paper/atc/PREREG7.md`, sections 13 to 15): one clause in the abstract, the
   sixth finding in the Introduction, a paragraph in 3.9, section 4.8 with Figure 14 and Table 5, two rows of
   Table 6 (H20 "partly", H21 supported), one row of Table 7, and sentences in 5.1, 5.3, 5.5 and the Conclusion.
   What it says: random allocation is as fast as the marketplace or faster (a result against our own marketplace,
   registered as reported and not tested); only the reasons the rows show are given (fleets idle more than 99 % of
   the year, the excess comes from a few seeds, fewer jobs under the marketplace) and the rest is called
   unexplained; the haulers table is the stricter one (backlog bounded and nothing set aside); the radio-layer pair
   is one sentence, as a description. Limits printed: no radio and no closures, and (B-141, 6 Dec, corrected: the earlier words "no darkness
   rule" were not true as a reader takes them) the night is on and only the marketplace checks it before awarding a
   job; landing outcomes from a
   random stream that each rule consumes in a different order; wide intervals; the yearly cargo is an upper bound.
   The heavy crew pallets are given with the measured figure of `results/E63b_marketplace_ablations.json`
   (`item_masses`: 5 of 384 pallets above 2,000 kg in the third phase, the largest 2,683 kg; PREREG7 section 15.1),
   as the reason, with the modules, why the third phase needs two haulers of 2,000 kg and not one. The same file
   gives one sentence of 4.8, labelled as a description made after the results (PREREG7 section 15.2): the
   marketplace with each of six parts switched off in turn; without anticipation about a quarter of the first
   phase's gap to random allocation closes, no other part moves it, and the rest stays "unexplained".

When the article was first built, on 5 December 2026, `.team/reports.md` held only BACKEND's "B-128 ESTIMATE", so
these two files were left out; the report of the runs was entered at 14:14 and LEAD asked for them to be added.

### What was cut to pay for item 5 (about 650 words)

- Abstract: the list of layers after "We sized one design".
- Introduction: NASA's sentence on direct-with-Earth links and the navigation service's "Limited / Demonstration"
  level (the latter is in Table 8); the sentence that some expectations were arithmetic (it is in the paragraph on
  negative results); half of the paragraph on what is outside the paper.
- Related Work: the paragraph on what the public maps resolve; the 121.6 m figure without a terrain model; the
  ride-hailing percentages; "an oracle of shared knowledge" from the plan-ledger record; the sidelink's relaying.
- Methods: the transmit power of each class; the sentences that list the position layers one by one; the map's
  frame sentence and the base's rules for contributions; the last step of the lost-link ladder; details of the
  security header; the date of the code review; the list of control runs (each is named where it is reported).
- Results: the 1 s guard; two-way ranging errors; the atomic clock's holdover; the map's bytes after fourteen days;
  version 0.2 without link frames; the airtime for 40 rovers; the hop count of rovers drawn from driving steps; the
  ledger bundles that expire (11 of 31, a calendar calculation); the share of cut jobs on one leg in the engine run;
  the simulator's whole-fleet dispatch call (1.12 s, above the one-second decision, executed by no vehicle); the
  learned policy's share of the measured memory; ledger growth and the number of table rebuilds; what a 20 % audit
  recovers; the smallest lower bounds of the value-of-time sweep.
- Results, market: the sentence that owner C is still better off than alone under every rule (said two paragraphs
  earlier); the first sentence of 4.8 on when the scenario was fixed (it is in 5.5).
- Discussion: the comparison with CADRE's re-election and with Open-RMF's processor load; the comparison with the
  crater-matching work; the remedies for the two conditional layers; the sentence that the companion paper prices
  the position gap.

Of these, the two that carry a caveat were restored by LEAD on 5 December (one sentence each, three redundant
phrases cut to make room): the whole-fleet dispatch call at
1.12 s and the ledger bundles that expire during the Earth outage.

## 4. References: reading status

Numbered as the article prints them (order of first citation). "Report no." is the number in the extended report
(`paper/p3/NOTES.md`), which is also the citation key in the part files; a word in that column is an article-only
key. The status is carried from that file and from the research notes it names; nothing was read anew for the
article. Tags: VCI, MOA and TAS are the research notes on vehicles and communications, multi-owner allocation, and
traffic and safety, with the note's grade; LRIP-01 to LRIP-04 are the four protocol notes with the note's own key;
P1 and P2 mean that the entry and its grade come from that paper's list.

| Article no. | Report no. | Entry | Reading status |
|---|---|---|---|
| 1 | 1 | NASA. News release on Lunar Terrain Vehicle Phase 1 task orders, 26-27 May 2026, https://www ... | research-note tag: VCI, High; also the MoonFall award |
| 2 | 5 | NASA. Lunar Mobility Drivers and Needs. Architecture Concept Review 2024 white paper. https: ... | research-note tag: VCI, High |
| 3 | 122 | NASA. Moon Base User's Guide. NP-2026-04-6806-HQ, April 2026, 16 pages. https://www.nasa.gov ... | Moon Base notes 01 and 02; 16 pages, read in full |
| 4 | 123 | C. Garcia-Galan. "Building the Moon Base." Slides of NASA's Ignition event, 24 March 2026, 6 ... | Moon Base note 01; all text read; slides 17, 27 and 36 are pictures without a legend, read as images |
| 5 | 124 | NASA. "NASA Mission Needs at the Moon: Communications, PNT, and Observability." 28 August 20 ... | Moon Base note 01; 7 pages, read in full |
| 6 | 19 | J. Esper, G. Heckler, J. Verville, G. Ryden. "NASA's Lunar Communications Relay and Navigati ... | research-note tag: P1 [38], High |
| 7 | 58 | A. Rahimov. What Earth's Horizon Costs a Lunar Base: Terrain-Masked Communication Windows in ... | research-note tag: P2 [42] |
| 8 | 125 | NASA. Moon to Mars Architecture Definition Document. ESDMD-001 Revision C, NASA/TP-202500109 ... | Moon Base note 02; read in part (pages 167 and 206 among them) |
| 9 | 126 | NASA's Moon Base, research notes 01 (NASA's Moon Base programme), 02 (the Moon to Mars archi ... | the research notes themselves (Moon Base notes 01, 02 and 04) |
| 10 | 60 | A. Rahimov. Working Together Without Earth: Job Sharing, Team Lifts, Learned Bidding and a M ... | own companion paper (P1) |
| 11 | 61 | A. Rahimov. Rules of the Road on the Moon and Mars: Traffic Rules for Surface Robots of Diff ... | own companion paper (P2) |
| 12 | 77 | C. Gramling, Crenshaw, Murata, Swinden, Melman, Stallo, Ventura-Traveset. "Towards LunaNet L ... | research-note tag: LRIP-01 INTEROP25 |
| 13 | 26 | G. Rabideau, J. Russino, A. Branch, N. Dhamani, T. Stegun Vaquero, J.-P. de la Croix, F. Ros ... | research-note tag: MOA, High |
| 14 | 15 | NASA. LunaNet Interoperability Specification, version 5, 29 January 2025. https://www.nasa.g ... | research-note tag: VCI, High |
| 15 | 97 | CCSDS. High Data Rate Wireless Proximity Network Communications, CCSDS 883.0-B-2, May 2024.  ... | research-note tag: LRIP-03 WPN |
| 16 | 143 | B. O'Hagan. Lunar Command and Control Interoperability (LuCCI) Project Overview. NASA Johnso ... | Moon Base notes 05 (sections 1.1 to 1.3) and 03; all ten slides read as text |
| 17 | 145 | R. D. Lambert, M. L. Visinsky, T. J. Jerome, R. Z. Amick, N. B. Dunkelberger, M. D. Wright.  ... | Moon Base notes 05 and 03; read for its list of documents (page 11 of the file), which cites M2M-43025; M2M-43025 itself was not obtained |
| 18 | 29 | R. B. Myerson, M. A. Satterthwaite. "Efficient mechanisms for bilateral trading." Journal of ... | research-note tag: MOA, Medium |
| 19 | 56 | A. Rahimov. Who Hauls the Habitat? A Verified Simulation Testbed, a Pooled Dispatch Marketpl ... | research-note tag: P2 [40] |
| 20 | 59 | Pre-registration, paper/atc/PREREG.md in the repository, written 27 October 2026, with dated ... | research-note tag: P2 [43] |
| 21 | 67 | Pre-registration of the Phase 6 experiments, paper/atc/PREREG6.md in the repository, written ... | research-note tag: LRIP, own work |
| 22 | 144 | J. Cavender. Turbocharging Systems Engineering: Speeding Up ConOps, Requirements and Simulat ... | Moon Base note 05; all 32 slides read as text, images not read |
| 23 | 149 | NASA's Moon Base, research notes 03 (the NASA Technical Reports Server and TechPort) and 05  ... | the research notes themselves (Moon Base notes 03 and 05) |
| 24 | sidelink | NASA TechPort, project 158697. "5G-MOSAIC: 5G Mission-Critical Sidelink for Autonomous and I ... | Moon Base note 10; the TechPort project record, read in full. Cited by the article only |
| 25 | 101 | Nokia. Press release of 10 March 2025 on its cellular network on the IM-2 lander. https://ww ... | research-note tag: LRIP-03 NOKIA25 |
| 26 | 16 | M. C. Scardelletti et al. "Lunar Surface Network Relay Terminal: A Lunar Communications Plat ... | research-note tag: VCI, High; full author list and title to add |
| 27 | 82 | Parker et al. "GNSS Reception at the Moon: First Results of the Lunar GNSS Receiver Experime ... | research-note tag: LRIP-01 LUGRE26; an open-access copy was read |
| 28 | 70 | Daftry et al. "LunarNav: Crater-based Localization for Long-range Autonomous Lunar Rover Nav ... | research-note tag: LRIP-01 DAF23 |
| 29 | 71 | Atha et al. "ShadowNav: Autonomous Global Localization for Lunar Navigation in Darkness." 20 ... | research-note tag: LRIP-01 ATHA24 |
| 30 | 73 | NASA JPL. "NASA's Perseverance Now Autonomously Pinpoints Its Location on Mars." 18 February ... | research-note tag: LRIP-01 JPL26, NASH24, NASH26 |
| 31 | 75 | Janicijevic et al. "Demo: Small PLaNS Towards Mars: Exploiting Ultra-wideband for Self-local ... | research-note tag: LRIP-01 PLANS18, NUCH24 |
| 32 | 23 | N. Ashby, B. Patla. "A Relativistic Framework to Establish Coordinate Time on the Moon and B ... | research-note tag: VCI, High; title from LRIP note 01, where the preprint was opened |
| 33 | 89 | NASA. "Lunar Reference Frames." 2024 Moon to Mars Architecture Concept Review white paper. h ... | research-note tag: LRIP-02 ACR24 |
| 34 | 106 | G. Rabideau, J. Russino, A. Branch, N. Dhamani, T. Stegun Vaquero, Chien, J.-P. de la Croix, ... | research-note tag: LRIP-04 C1, C8 |
| 35 | 41 | Open-RMF. "The State of Open-RMF." ROSCon 2024. https://roscon.ros.org/2024/talks/The_State_ ... | research-note tag: MOA, Medium |
| 36 | 117 | VDA and VDMA. VDA 5050, version 3.0.0, 19 March 2026. https://github.com/VDA5050/VDA5050 | research-note tag: LRIP-03 VDA5050 |
| 37 | 118 | MassRobotics. AMR Interoperability Standard. https://github.com/MassRobotics-AMR/AMR_Interop ... | research-note tag: LRIP-03 MASSROB |
| 38 | rapid | NASA TechPort, project 93146. "Human Robotic Systems (HRS): Controlling Robots over Time Del ... | Moon Base note 10; the TechPort project record, read in full. Cited by the article only |
| 39 | plummrs | NASA TechPort, project 113441. "PLUMMRS: A collection of Plan Ledgers and Unified Maps for M ... | Moon Base note 10; the TechPort project record, read in full. Cited by the article only |
| 40 | autosys | NASA TechPort, project 184625. "Autonomous Systems Study (AutoSys-STUDY)." Langley Research  ... | Moon Base note 10; the TechPort project record, read in full; its two roadmaps are not attached and were not found. Cited by the article only |
| 41 | 147 | C. W. Thrasher. Overview of the M2M Communications Architecture. CCSDS Fall Technical Meetin ... | Moon Base note 05 (section 2.1); all 11 slides read |
| 42 | 146 | NASA. International Communication System Interoperability Standards (ICSIS), Revision B, M2M ... | Moon Base note 05 (sections 2.4 and 2.5); sections 1.1, 3.2.2.5, 3.2.2.7 to 3.2.2.9 and 4 read, the rest searched by keyword |
| 43 | 34 | P. Friedrich, Y. Zhang, M. Curry, L. Dierks, S. McAleer, J. Li, T. Sandholm, S. Seuken. "Sca ... | research-note tag: MOA, Medium |
| 44 | 36 | M. Gansterer, R. F. Hartl. "Collaborative vehicle routing: A survey." European Journal of Op ... | research-note tag: MOA, Medium-High; title to confirm |
| 45 | 39 | D. Kondor, I. Bojic, G. Resta, F. Duarte, P. Santi, C. Ratti. "The cost of non-coordination  ... | research-note tag: MOA, High |
| 46 | 30 | W. Vickrey. "Counterspeculation, auctions, and competitive sealed tenders." Journal of Finan ... | research-note tag: MOA, Low; standard result, not re-read; title to check |
| 47 | 37 | L. S. Shapley. "A value for n-person games." In Contributions to the Theory of Games II, Pri ... | standard reference, carried from the extended report's list without a grade; not re-read |
| 48 | 90 | M. Barker et al. "A New View of the Lunar South Pole from the Lunar Orbiter Laser Altimeter  ... | research-note tag: LRIP-02 BARKER23, PGDA78 |
| 49 | 47 | L. Sha. "Using simplicity to control complexity." IEEE Software 18(4):20-28, 2001. doi:10.11 ... | research-note tag: TAS, Medium |
| 50 | 121 | Cobham Gaisler. GR740 benchmark results, ESA DSP Day 2016 (as cited in the design file of ex ... | research-note tag: LRIP none |
| 51 | 86 | Microchip. CSAC SA65 chip-scale atomic clock, data sheet (a copy was read). https://gps-worl ... | research-note tag: LRIP-01 CSAC |
| 52 | 96 | CCSDS. Space Data Link Security, CCSDS 355.0-B-2, July 2022; SDLS Extended Procedures, CCSDS ... | research-note tag: LRIP-03 SDLS, SDLS-EP, CRYPTO |
| 53 | 100 | IETF. RFC 8032 (EdDSA); RFC 8949 (CBOR). https://www.rfc-editor.org/rfc/rfc8032.txt | research-note tag: LRIP-03 RFC8032, RFC8949 |
| 54 | 68 | Lunar Rover Interaction Protocol, research notes 01 to 04 (positioning and time; shared map  ... | research-note tag: LRIP, own work |
| 55 | 98 | IETF. RFC 9171, Bundle Protocol Version 7; RFC 9172 (BPSec); RFC 9173 (default security cont ... | research-note tag: LRIP-03 RFC9171, RFC9172, RFC9173, BP6, SABR |
| 56 | 105 | FAA Notice N JO 7110.724, "UAS Lost Link", 11 October 2016. https://www.faa.gov/documentLibr ... | research-note tag: LRIP-03 FAA16, CFR91185 |
| 57 | 127 | Pre-registration of the Phase 7 experiments (the Moon Base scenarios; terrain-aware landing  ... | the file itself (own pre-registration); cited only to say that its experiments are not in this paper |
| 58 | 62 | B. Efron, R. J. Tibshirani. An Introduction to the Bootstrap. Chapman & Hall, 1993. | research-note tag: P2 [55] |
| 59 | 20 | ITU-R Recommendation P.526. Propagation by diffraction. https://www.itu.int/rec/R-REC-P.526/ ... | research-note tag: VCI, High for the method; the knife-edge values are Computed |

## Article-only references

Entries cited by the article and not by the extended report. Each has a key in place of a number, so the extended
report's list (`paper/p3/NOTES.md`, numbered entries only) does not print them; `build_article.py` reads them from
here (ARTICLE_ONLY). All four are NASA TechPort project records as research note 10
(`research_notes/Moon Base/10_techport_complete.md`) read them on 4 December 2026; the quotations in the article are
the ones that note gives from the records.

[rapid] NASA TechPort, project 93146. "Human Robotic Systems (HRS): Controlling Robots over Time Delay: Develop RAPID robot messaging for unified cross-center operations platform for TDM, xGDS, and CCSDS." Johnson Space Center with the Jet Propulsion Laboratory, October 2012 to September 2014; the project record was read on 4 December 2026. https://techport.nasa.gov/projects/93146

[plummrs] NASA TechPort, project 113441. "PLUMMRS: A collection of Plan Ledgers and Unified Maps for Multi-Robot Safety." TRACLabs, Inc., with Ames Research Center, August 2021 to July 2024; the project record was read on 4 December 2026. https://techport.nasa.gov/projects/113441

[autosys] NASA TechPort, project 184625. "Autonomous Systems Study (AutoSys-STUDY)." Langley Research Center and four other centres, February to December 2025; the project record was read on 4 December 2026, and the two roadmaps it names are not attached to it. The study worked from NASA's numbered shortfalls, among them shortfall 1543. https://techport.nasa.gov/projects/184625

[sidelink] NASA TechPort, project 158697. "5G-MOSAIC: 5G Mission-Critical Sidelink for Autonomous and Interoperable Communications in Lunar Networks." EpiSys Science, Inc., with Glenn Research Center, June 2024 to June 2026; the project record was read on 4 December 2026. https://techport.nasa.gov/projects/158697
