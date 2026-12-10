# P1 article: notes

The article edition of P1 (`paper/ARTICLE_FORMAT.md`): `article.html` and
`working_together_without_earth_article.pdf`, built by `build_article.py` from the five part files, the figures of
`figures.py` and the values of the extended report's build (`paper/p1/build_p1.py`, imported, not copied).

Built state when these notes were written: 28 pages, 11,652 words of running text
(abstract to conclusion, without tables, captions and equations; the captions hold 1,623 more),
abstract 247 words, 13 figures (2 schematics, 10
of results, one of the setting), 8 tables, 53 references, 4 numbered
equations, no appendix. `article_report.json` holds the counts of the last build.

## 1. What the article is, against the extended report

The article is a rewrite, not a cut. It states one question (does the gain from sharing survive when decisions move
onto the robots?), gives six findings each with its figures, names the checks that matter in a sentence or two, and
sends the reader to the extended report for the rest. It says less than the report and nothing that the report does
not say; every number is filled by the build from the same results files.

Section numbers below are those of the extended report (`paper/p1/paper.html`).

| What the article leaves out or shortens | Where it lives in the extended report |
|---|---|
| The per-regime table of every cell at three loads (urgent wait, 95th percentile, within 24 h, tonnes, backlog, utilisation) | 5.1, Table 5. The article shows the urgent wait as Figure 4 |
| The confirmatory family with differences, intervals and raw p | 5.6, Table 7. The article gives the verdicts and Holm's p in Table 6 and the differences in the figures |
| Every team-lift cell (39 cells: timeouts 0.5 and 2 h, the base-arbitrated variant, owners alone at each share) | 5.7, Table 8. The article keeps the share delivered, failed meetings and the cost of the commit step (Figure 11) |
| The byte table by rate and fleet size, with and without authentication; the spread geometry table; framing in Proximity-1; the driving-only draws; the link-budget aside | 5.8, Tables 9 and 10. The article keeps Figure 12 and three sentences |
| The replay table (award delay, grants, worst vehicle, ledgers to Earth, the corrections of 13 and 14 November) | 5.9, Table 11. The article keeps Figure 13 and the unconfirmed-segment count |
| The out-of-range table for the linear bids, the guard runs by cargo class, the re-evaluations on two engine states | 5.6, Table 6; 4.6. One sentence each in the article |
| The linear policy's weights in words, the imitation statistics beyond the agreement share, the monotonicity probes | 5.6, 5.11. The weights are printed on Figure 10 |
| Message loss per regime in percent per point of loss; bursty loss; the second mast; the leader-against-auction equivalence in ten cells | 5.5. The article keeps Figure 8 and the lost-link rule switched off |
| Hopper refuelling (no effect) | 5.10 |
| "What did not work" as a section: the cargo-id defect, the list of failed checks by name | 5.11. The article gives the count of failed checks and what they are in 3.8 |
| The model in detail: cargo classes and masses, hand coordination of apron conflicts, leader election and base-computer failures, the count of rounds, bundle claims | 3.1 to 3.9 |
| The protocol in detail: the layers table, the 15 messages with rates and sizes, the manifest and its matching rule, versioning rules, conformance vectors, the receiver's checks, the two failure rules and why decisions sit on the Moon, the comparison with CADRE | 3.12, 3.13, Appendix A. The article has Table 5, Figure 3 and Figure 12a |
| The six propositions and their proofs (greedy auction round, channel rate, age of a relayed report, hand-over after a failure, operator workload, size of a position report) | Appendix B. The article states the channel rate as Equation 4 and the handshake probabilities as Equation 2, without calling them propositions |
| The before-and-after of the engine fix; the withdrawn interim reading; the seed rule that was not applied; distinct-run counts per cell | 4.2, 4.6, 7, Appendix C |
| The five changes to the registered plan and four departures, one by one | 4.6. The article names the change that matters (the yardstick of the second expectation), the late entry of the linear model and the three controls |
| The full table of claims (30 rows, with propositions) | 6.6, Table 12. The article has 12 rows (Table 7) |
| Related work in full: the taxonomy of two-robot tasks, more learned allocators, freight cooperation, DARPA SubT, more logistics position papers, the CCSDS and middleware precedents, NASA's swarm survey | 2.1 to 2.6. The article keeps what its argument and its honesty need |
| Future work | 6.5 |

## 2. Things a reader of the article should know were cut

- The lost-link rule's development history (58 t against 1,487 t in a five-seed run) is not in the article; the
  article reports the registered experiment with the rule switched off instead.
- NASA's white paper on lunar mobility (the "cadence" quotation) and the swarm survey are not cited in the article.
- Restored on LEAD's review (5 December): the counter-case of the radio calculation (status and intent reports at
  once a second, 4.8), the arithmetic of the replay's five-try cap (4.9) and the size of the original yardstick (3.8).
- The second mast, bursty loss and hopper refuelling are not mentioned.

## 3. One entry that the extended report does not cite

`clps2`, NASA's CLPS 2.0 notice, is cited in the Introduction and in 5.3 for NASA's question to industry about
"mobility-as-a-service (e.g., fixed-price per distance/mass)". It is quoted from research note 07 (section 5.4), which
read the notice text. The article says that it does not answer that question. The entry and its reading status are
in `paper/p1/NOTES.md` under "Article edition", with the key `clps2` in place of a number, so the extended report's
reference list does not print it; `build_article.py` reads it from there (ARTICLE_ONLY).

## 4. References: reading status

Numbered as the article prints them (order of first citation). "Report no." is the number in the extended report
(`paper/p1/NOTES.md`), which is also the citation key in the part files. The status is carried from that file and
from the research notes it names; nothing was read anew for the article.

| Article no. | Report no. | Entry | Reading status |
|---|---|---|---|
| 1 | 37 | NASA. News release on Lunar Terrain Vehicle Phase 1 task orders, 26-27 May 2026, https://www ... | research note on vehicles and communications (VCI), High; NASA web pages |
| 2 | 82 | NASA. Moon Base User's Guide. NP-2026-04-6806-HQ, April 2026, 16 pages. https://www.nasa.gov ... | Moon Base note 01; 16 pages, read in full |
| 3 | 83 | C. Garcia-Galan. "Building the Moon Base." Slides of NASA's Ignition event, 24 March 2026, 6 ... | Moon Base note 01; all text read; slides 17, 27 and 36 are pictures without a legend, read as images |
| 4 | clps2 | NASA, CLPS 2.0 notice 80JSC026CLPS2 (2026) | Moon Base note 07, section 5.4; the notice text read, the draft request for proposals (169 pages) searched by keyword. Cited by the article only (paper/p1/NOTES.md, section Article edition) |
| 5 | 93 | NASA's Moon Base, research notes 01 (NASA's Moon Base programme), 02 (the Moon to Mars archi ... | the research notes themselves (notes 01, 02 and 04) |
| 6 | 42 | A. Rahimov. What Earth's Horizon Costs a Lunar Base: Terrain-Masked Communication Windows in ... | own earlier paper |
| 7 | 95 | NASA. NASA's Lunar Communications and Navigation Architecture. Moon to Mars Architecture whi ... | Moon Base note 02; read |
| 8 | 38 | J. Esper, G. Heckler, J. Verville, G. Ryden. "NASA's Lunar Communications Relay and Navigati ... | taken from the first paper's reference list, graded High there |
| 9 | 40 | A. Rahimov. Who Hauls the Habitat? A Verified Simulation Testbed, a Pooled Dispatch Marketpl ... | own earlier paper |
| 10 | 10 | J. Lott, B. Honary. "Bundle Length Tradeoffs in Decentralized Multi-Robot Task Allocation Un ... | MOA, High |
| 11 | 11 | J. Lott, B. Honary. "Decentralized Multi-Robot Task Allocation Under Degraded Communication: ... | MOA, High |
| 12 | 31 | G. Rabideau et al. "Multi-Robot Cooperative Autonomy on the Moon: The CADRE Technology Demon ... | MOA, High |
| 13 | 71 | Rabideau, Russino, Branch, Dhamani, Stegun Vaquero, Chien, de la Croix, Rossi. "Planning, Sc ... | protocol note 04; opened |
| 14 | 18 | J. Rodriguez, Tarawneh, Koenig, Dong, Lu. "Auction-Consensus Algorithm with Learned Bidding  ... | MOA, Medium; abstract only, and the article says so |
| 15 | 86 | R. L. Baima, L. Chovet, E. Hartwich, A. Bera, J. Sedlmeir, G. Fridgen, M. A. Olivares-Mendez ... | Moon Base note 04; full text (arXiv) |
| 16 | 87 | L. Chovet, R. L. Baima, A. Bera, M. A. Olivares-Mendez, G. Fridgen. "Coopetitive Lunar Mappi ... | Moon Base note 04; full text, in the authors' copy |
| 17 | 41 | A. Rahimov. Where the Lander Lands: Landing Precision, Pad Standoff, Plume Keep-Out and Rove ... | own earlier paper |
| 18 | 43 | Pre-registration: paper/atc/PREREG.md in the repository, https://github.com/azizjonrahimov/L ... | the pre-registration file in the repository |
| 19 | 39 | NASA. LunaNet Interoperability Specification, version 5, 29 January 2025. https://www.nasa.g ... | VCI, High; Moon Base note 05 read it in part (version 5; the documents it points to were not published) |
| 20 | 96 | B. O'Hagan. Lunar Command and Control Interoperability (LuCCI) Project Overview. NASA Johnso ... | Moon Base note 05; all ten slides read as text |
| 21 | 98 | R. D. Lambert, M. L. Visinsky, T. J. Jerome, R. Z. Amick, N. B. Dunkelberger, M. D. Wright.  ... | Moon Base note 05; read for its list of documents (page 11 of the file); M2M-43025 itself was not obtained |
| 22 | 44 | A. Rahimov. "The Vehicles, the Network and the Market: What Lunar ATC Puts Inside Each Lunar ... | companion paper, in preparation |
| 23 | 45 | A. Rahimov. "Rules of the Road on the Moon and Mars: Traffic Rules for Surface Robots of Dif ... | companion paper, in preparation |
| 24 | 1 | B. P. Gerkey, M. J. Matarić. "A formal analysis and taxonomy of task allocation in multi-rob ... | research note on multi-owner allocation (MOA), graded High |
| 25 | 2 | S. Koenig, C. Tovey, M. Lagoudakis, V. Markakis, D. Kempe, P. Keskinocak, A. Kleywegt, A. Me ... | MOA, High |
| 26 | 4 | H.-L. Choi, L. Brunet, J. P. How. "Consensus-Based Decentralized Auctions for Robust Task Al ... | MOA, Medium; abstract page only: the full text was not opened, and the article quotes no bound from it |
| 27 | 5 | A. K. Whitten, H.-L. Choi, L. B. Johnson, J. P. How. "Decentralized Task Allocation with Cou ... | MOA, High |
| 28 | 8 | M. Otte, M. J. Kuhlman, D. Sofge. "Auctions for multi-robot task allocation in communication ... | MOA, High |
| 29 | 17 | A. Krawciw et al. "Sharing the Load: Autonomous Multi-Rover Cargo Transport." arXiv:2510.187 ... | MOA, High |
| 30 | 23 | Eshkevari et al. "Reinforcement Learning in the Wild: Scalable RL Dispatching Algorithm Depl ... | MOA, High; abstract only |
| 31 | 26 | L. Accorsi, A. Lodi, D. Vigo. "Guidelines for the computational testing of machine learning  ... | MOA, Medium |
| 32 | 28 | D. Kondor, I. Bojic, G. Resta, F. Duarte, P. Santi, C. Ratti. "The cost of non-coordination  ... | MOA, High |
| 33 | 30 | Open-RMF. "The State of Open-RMF." ROSCon 2024. https://roscon.ros.org/2024/talks/The_State_ ... | MOA, Medium (slides) |
| 34 | 73 | Brinkmann. "NASA expects one lunar launch this year, Moon Base manager says." Aerospace Amer ... | protocol note 04; opened (a news report) |
| 35 | 88 | K. Ho. "Space Logistics Modeling and Optimization: Review of the State of the Art." Journal  ... | Moon Base note 04; abstract read, and the arXiv text searched by keyword |
| 36 | 91 | A. Krawciw, N. A. Olmedo, F. Rehmatullah, M. Desjardins-Goulet, P. Toupin, T. D. Barfoot. "L ... | Moon Base note 04; full text (arXiv) |
| 37 | 101 | NASA TechPort. "Capability-Aware Planning and Control of Multi-Robot Teams for Resilient Lun ... | Moon Base note 03; the database page read on 4 December 2026 |
| 38 | 102 | NASA TechPort. "Heterogeneous Autonomy for Robotic Multi-agent Operations through learNed ad ... | Moon Base note 03; the database page read on 4 December 2026 |
| 39 | 103 | NASA's Moon Base, research notes 03 (the NASA Technical Reports Server and TechPort) and 05  ... | the research notes themselves (notes 03 and 05) |
| 40 | 55 | Consultative Committee for Space Data Systems. Space Packet Protocol. CCSDS 133.0-B-2, Blue  ... | protocol note 03; opened |
| 41 | 58 | Consultative Committee for Space Data Systems. Proximity-1 Space Link Protocol: Data Link La ... | protocol note 03; opened |
| 42 | 60 | Internet Engineering Task Force. Bundle Protocol Version 7. RFC 9171, January 2022. https:// ... | protocol note 03; opened |
| 43 | 97 | J. Cavender. Turbocharging Systems Engineering: Speeding Up ConOps, Requirements and Simulat ... | Moon Base note 05; all 32 slides read as text, images not read; the documents it describes are not public |
| 44 | 99 | NASA. International Communication System Interoperability Standards (ICSIS), Revision B, M2M ... | Moon Base note 05; sections 1.1, 3.2.2.5, 3.2.2.7 to 3.2.2.9 and 4 read, the rest searched by keyword |
| 45 | 64 | Verband der Automobilindustrie (VDA) and VDMA. VDA 5050, version 3.0.0, 19 March 2026. https ... | protocol note 03; opened |
| 46 | 72 | Saboia, Rossi, Nguyen, Lim, Aguilar, de la Croix. "CADRE MoonDB: Distributed Database for Mu ... | protocol note 04; read in part |
| 47 | 24 | S. Ross, G. Gordon, D. Bagnell. "A Reduction of Imitation Learning and Structured Prediction ... | MOA, Medium; title to confirm against the publisher's record |
| 48 | 53 | B. Efron, R. J. Tibshirani. An Introduction to the Bootstrap. Chapman & Hall, 1993. | added by LEAD; a standard reference, not re-read |
| 49 | 52 | S. Holm. "A simple sequentially rejective multiple test procedure." Scandinavian Journal of  ... | added by LEAD; a standard reference, not re-read |
| 50 | 46 | D. J. Schuirmann. "A comparison of the two one-sided tests procedure and the power approach  ... | writing guide; journal details confirmed by LEAD on 28 October 2026; title to check against the journal page |
| 51 | 54 | Pre-registration of the protocol experiments: paper/atc/PREREG6.md in the repository, writte ... | the second pre-registration file in the repository |
| 52 | 94 | Pre-registration of the Phase 7 experiments (the Moon Base scenarios; terrain-aware landing  ... | the third pre-registration file in the repository; its experiments are not in the article |
| 53 | 85 | NASA. "NASA Mission Needs at the Moon: Communications, PNT, and Observability." 28 August 20 ... | Moon Base note 01; 7 pages, read in full |

Entries still to check against the publisher's record before submission (as in the extended report): 24 (title),
46 (title). Entries read in abstract only: 4, 18, 23 and, for the full text, 88.

## 5. Layout

`article_layout.json` holds how far each figure and table is moved down from the paragraph that first cites it, so
that text fills the page before it (written by `build_article.py --reflow`). After a change of text, run the build
once; if it reports pages that end early, run it with `--reflow`.
