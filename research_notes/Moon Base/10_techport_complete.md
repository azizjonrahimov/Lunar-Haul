# 10. TechPort, the complete sweep: every NASA technology project that bears on a lunar surface base

Reader E, 4 December 2026. Source given by the owner: https://techport.nasa.gov/ . This note extends section 3 of note 03 (about a dozen projects read, 44 tabled) and the TechPort items of note 06 (13 records read). The register for this note is `register/E_techport.csv` (1044 rows).

## How to read this note

- Text in "double quotes" is copied from the source named beside it. A TechPort record is cited by its number; its address is https://techport.nasa.gov/projects/ followed by the number. Other sources are cited by their NTRS number (https://ntrs.nasa.gov/citations/ followed by the number) or a full address.
- TRL is printed as start / current / target, exactly as the record returns it. "–" means the field is empty. Where the three values do not fit together, section 1.4 says so.
- "None" in a table means the record gives no number that could be checked later.
- TechPort records are plans and self-reports. A statement here is NASA's or a contractor's claim, not a measured result, unless the sentence says "measured" or "flown".
- Themes: (a) surface mobility and autonomy; (b) cargo handling, offloading, logistics; (c) landing, plume, ejecta, pads, precision landing; (d) dust, trafficability, roads, construction, excavation; (e) surface communications; (f) navigation, localization, mapping, time; (g) power for mobile assets; (h) site selection, illumination, terrain data, digital twins; (i) traffic management, deconfliction, markets, multi-owner coordination.
- P1 to P4 are LunarHaul's four papers: P1 the cargo marketplace, P2 traffic and landing rules, P3 the rover message protocol, P4 terrain-aware landing closures and pad siting.

## 1. Coverage

### 1.1 The portfolio

One download on 2026-12-04 of https://techport.nasa.gov/api/projects/search : 116,136,202 bytes, 21,230 project records (the file ends with "total":21230). The endpoint ignores the search text and returns everything. The newest "modifiedDate" in the file is 2026-12-01. Status field: Completed 20,118; Active 1,022; Canceled 90. Largest programmes by number of records: SBIR/STTR 12,712; Space Technology Research Grants (STRG) 1,183; GSFC IRAD 860; Game Changing Development (GCD) 478; Flight Opportunities (FO) 429; NIAC 349; EPSCoR 345.

The file was read by a streaming script (never more than a few megabytes in memory) and then deleted. The file carries each project's description and benefits text, so the filter worked on full text, not on titles only.

### 1.2 Candidates

The filter kept a project that ended on or after 2022-01-01 if one of three rules held:

1. a lunar word (lunar, Moon, regolith, Artemis, CLPS, cislunar, LunaNet, LTV, south pole, permanently shadowed) in the title or at least twice in the text, and a theme word in the title, and the title not about a subject outside our scope (spectrometers, propellant, life support and similar) unless rule 3 also held;
2. the same lunar condition and at least three "strong phrases" in the text;
3. a strong phrase in the title (plume-surface, ejecta, landing pad, hazard detection, precision landing, terrain relative navigation, multi-robot, multi-agent, swarm, lunar or planetary rover, surface mobility, delay tolerant, LunaNet, power beaming, lunar night, wireless charging, site selection, traffic management, deconflict, excavat-, sinter-, dust mitigation, offload, cargo, crane, logistic-, lunar time, time transfer, 3GPP, LTE, 5G, Wi-Fi, mesh network, teleoperat-, digital twin, illuminat-, berm, paving, road) together with any lunar, planetary, surface, lander or rover word.

Older projects (ended 2010 to 2021) were kept only if they were not SBIR/STTR, were lunar, and had a strong phrase in the title (34 records).

Result: 987 records. I read all 987 titles. I then ran 15 text searches (VIPER; LTV; pressurized rover; MoonFall, PROMISE, Endurance; ejecta; landing pad; surface logistics and cargo; traffic, marketplace, deconflict; lunar time and LunaNet; site selection and Shackleton; Tipping Point and LSII; RASSOR and hopper; Wi-Fi, 3GPP, LTE, 5G; teleoperation and time delay; swarm and multi-robot) over the 9,023 records that had any lunar word or theme word, and added 24 projects by hand. **Registered: 1011 projects.**

Relevance marks: 3 (must use) 49; 2 (useful) 373; 1 (background) 78; 0 (keyword match, not about a surface base) 511. The 0s stay in the register so that nothing is dropped silently; examples are Earth-science "digital twins", satellite swarms, "offload" meaning gravity offloading, and sintering of unrelated materials. **The real candidate set is the 422 projects marked 2 or 3.** By theme: (a) 66, (b) 29, (c) 94, (d) 54, (e) 44, (f) 46, (g) 61, (h) 22, (i) 6. Of these, 102 are active.

Two things to know about the counts:

- SBIR/STTR awards often appear two or three times (Phase I, Phase II, and a renumbered copy; for example 158082 and 185533 are the same effort). Counts are of records, not of distinct efforts.
- For many SBIR/STTR Phase II records TechPort prints a NASA centre as "lead" and the company among the other organisations. Tables print the field as returned.

### 1.3 What was read

- **Project records: 100** complete records fetched one by one from https://techport.nasa.gov/api/projects/ followed by the number. **76 read in full** (all of the description, benefits, closeout text, outcomes and the library list) and **24 read in part** (the register says how far for each). The API has no separate "objectives" field; objectives sit inside the description. A closeout summary exists only on some records, as the text of a "Closed Out" outcome.
- Records covered by note 03 were not re-read unless they are among the 100; the tables mark their text "(text as quoted in note 03)".
- **Linked documents: 33 registered; 16 opened** (7 read in full, 8 in part, 1 abstract only); 8 failed; 9 listed and not opened. The target of 20 was not reached because TechPort stopped serving files after the first one (section 6).
- The four documents that matter most were all found through TechPort and are not in any earlier note: the Space Logistics Technology Catalog (64 pages, read in full), the two Lunar Innovation Park papers of April 2026 (NTRS 20260000624 and 20260000627, read in full), and the IPEx test-site paper (NTRS 20250000128, results section).

### 1.4 Fields that do not fit together (quoted as returned)

- PEKEER (182469): TRL 3 / 0 / 5; lead organisation empty. Proto lunar time scale (184927): all TRL fields and the lead empty.
- LSI Construction Site Prep Study (184616): TRL 3 / 3 / 0. Power connector task (184669): 0 / 4 / 0. Study tasks in GCD mostly carry 0 / 0 / 0.
- Lunar hopper (116372): TRL 5 / 5 / 7 although the text says it "flew to the lunar surface in early 2025". VSAT Astrobotic Testing (184667): 4 / 6 / 5 (target below current), the same oddity note 03 found for 116305.
- "Generative AI Rescheduling Assistant" (186307): the description field describes a different project (a capsule drop test); only the benefits field matches the title.
- "Lunar Surface Navigation" at JPL (116385): no description, no TRL.
- CADRE (116324): status "Completed", TRL 3 / 6 / 6, end date 2026-09-30, last updated 2026-11-13, and still no flight result and no outcome entry.
- M-Coor (147001) still shows current TRL 5 (note 06 found NASA's own page saying TRL 6).

## 2. By theme

Each table lists the projects read (not every candidate; the register has all of them).

### (a) Surface mobility and autonomy, multi-robot, teleoperation (422 candidates in all themes; 66 here)

| Project | ID | Lead | Partners | Dates | TRL start / current / target | Measurable target or key statement (quoted) | Status | URL |
|---|---|---|---|---|---|---|---|---|
| High-speed Intelligent Robust Autonomous Terrain Exploration (HI-RATE) | 184632 | Ames Research Center | Johnson Space Center, Jet Propulsion Laboratory | 2025-03 to 2028-09 | 3 / 3 / 6 | None stated. Today's pace is "measured in meters per hour"; "long-range demonstration in representative proving grounds" (text as quoted in note 03) | active | https://techport.nasa.gov/projects/184632 |
| Lunar Surface Mobility Coordinator Software (MCoor-TP) | 147001 | Ames Research Center | – | 2023-07 to 2026-07 | 5 / 5 / 6 | None stated. Path following plus per-wheel slip estimation and control (text as quoted in note 03) | completed | https://techport.nasa.gov/projects/147001 |
| Cooperative Autonomous Distributed Robotic Exploration (CADRE) | 116324 | Jet Propulsion Laboratory | Ames Research Center, Motiv Space Systems, Inc. | 2020-01 to 2026-09 | 3 / 6 / 6 | Map "a [20] meter x [20] meter area"; drive "in a line formation with [1] meter spacing for a distance of [20] meters taking a multi-static measurement every [0.2] meters"; "autonomy will be turned off on the lead agent ... forcing the re-election of a new leader" (brackets in the source). No flight result on the record | completed | https://techport.nasa.gov/projects/116324 |
| Lunar Surface Navigation | 157923 | Marshall Space Flight Center | – | 2024-01 to 2024-12 | 3 / 4 / 4 | Four MSFC technologies joined: lidar mapping rover, video docking sensor, "an Ultra-Wideband (UWB) based mesh network for localization and navigation", and software "for commanding multiple rovers from a central 'Queen' system". Test field "125 ft x 125 ft ... 500 tons of lunar regolith simulant" | completed | https://techport.nasa.gov/projects/157923 |
| Capability-Aware Planning and Control of Multi-Robot Teams for Resilient Lunar Cargo Transport | 186795 | University of Southern California | Jet Propulsion Laboratory | 2026-09 to 2030-08 | 2 / – / 3 | None. Capability "remains at a conceptual stage of maturity, or ... TRL 2" (text as quoted in note 03) | active | https://techport.nasa.gov/projects/186795 |
| Heterogeneous Autonomy for Robotic Multi-agent Operations through learNed adaptivitY (HARMONY) | 186786 | University of Southern California | Jet Propulsion Laboratory | 2026-09 to 2030-08 | 2 / – / 3 | None. "a fast scout rover, a cargo carrier, and a support rover" for logistics "with minimal Earth tactical planning" (text as quoted in note 03) | active | https://techport.nasa.gov/projects/186786 |
| Dynamic Multi-Objective Prioritization for Autonomous Robot Teams on the Moon and Mars | 186793 | Oregon State University | Jet Propulsion Laboratory | 2026-09 to 2030-09 | 2 / – / 3 | None. Robot teams "performing surface logistics tasks, such as caretaking and payload handling"; a runtime module that "autonomously selects strategies in response to team state and evolving mission constraints" | active | https://techport.nasa.gov/projects/186793 |
| Autonomous Swarming for Teams of Exploration Robots (ASTER) | 154817 | Jet Propulsion Laboratory | Worcester Polytechnic Institute, Charles River Analytics, Inc. | 2022-11 to 2025-05 | 4 / 6 / 6 | "We aim to reach TRL 6 during our Phase II effort"; task allocation in which "robots use what they know of others to plan their own next task" | completed | https://techport.nasa.gov/projects/154817 |
| PLUMMRS: A collection of Plan Ledgers and Unified Maps for Multi-Robot Safety | 113441 | TRACLabs, Inc. | Ames Research Center | 2021-08 to 2024-07 | 4 / 6 / 6 | None. Shared plan ledgers and maps used as "(1) an oracle of shared knowledge, (2) a safety monitor ..., and (3) an arbiter (and eventually a full scheduler)" for robots "sharing geometric space and physical resources" | completed | https://techport.nasa.gov/projects/113441 |
| Communicationless Coordination via Intent Estimation and Intent-Expressive Motion Planning in Multiagent Exploration | 113139 | Geisel Software, Inc. | Arizona State University-Tempe, Jet Propulsion Laboratory | 2021-05 to 2022-06 | 3 / 4 / 4 | None. "communicationless coordination of multi-robot systems via intent estimation and intention-expressive motion planning" | completed | https://techport.nasa.gov/projects/113139 |
| Distributed Collaboration and Coordination for Planetary Exploration Mission Support | 118472 | Massachusetts Institute of Technology | Ames Research Center | 2021-08 to 2023-08 | 2 / 3 / 3 | None numeric. "a scheduling and dispatching algorithm that combined event and communication uncertainty"; shown in a laboratory with a person and one robot arm under "communication delay and dropouts" | completed | https://techport.nasa.gov/projects/118472 |
| Coordination of Heterogeneous Robot Swarms for Planetary Logistics Operations | 94544 | Vecna Technologies, Inc. | Massachusetts Institute of Technology, Jet Propulsion Laboratory | 2018-07 to 2019-08 | 1 / 3 / 3 | None. "At pick-up and drop-off locations, there may be significant density of robots, requiring fast, real-time, coordinated motion planning to avoid collisions" | completed | https://techport.nasa.gov/projects/94544 |
| Multiple Rover Efficient Automated Mapping | 158339 | Kennedy Space Center | Stottler Henke Associates, Inc. | 2024-08 to 2025-02 | 2 / 2 / 5 | None. Rovers re-map the base as they work; "a RASSOR taking the same path from digging to the regolith processing site would be incentivized to take a slightly different route" | completed | https://techport.nasa.gov/projects/158339 |
| Modular Software Architecture and Algorithms for Fast and Efficient Lunar Mobility (M-SAFE) | 158082 | Johnson Space Center | Ames Research Center | 2025-07 to 2027-07 | 2 / 2 / 5 | None. Aims at "speed-made-good and reliability requirements" for the LTV; "Research will also advance understanding of speed limits for lunar systems" | active | https://techport.nasa.gov/projects/158082 |
| Autonomous Systems Study (AutoSys-STUDY) | 184625 | Langley Research Center | Stennis Space Center, Kennedy Space Center, Johnson Space Center, Goddard Space Flight Center (+1 more) | 2025-02 to 2025-12 | 0 / 0 / 0 | Study. "The team developed two roadmaps: High-Rate Mobility and Interoperability for Autonomous Multi-Agent Operation. For each roadmap, scheduled demonstration milestones with desired metrics are presented." The roadmaps are not attached to the record | completed | https://techport.nasa.gov/projects/184625 |
| Robotic Capability Study (RoboCap-STUDY) | 184610 | Johnson Space Center | Langley Research Center, Jet Propulsion Laboratory, Ames Research Center, Game Changing Development | 2024-12 to 2026-03 | 0 / 0 / 0 | Study. "The M2M Lunar Architecture Team identified delivery of crew-scale cargo from landers to use locations as an important early technical gap." Moved to the "AS&R Accelerator effective May 15, 2026" | completed | https://techport.nasa.gov/projects/184610 |
| Deployable Lunar Hopper (Hopper-TP) | 116372 | Johnson Space Center | Nokia of America Corporation, Intuitive Machines, Arizona State University-Downtown Phoenix | 2021-03 to 2025-05 | 5 / 5 / 7 | "carry up to a 10 kg payload (range dependent), and 'hop' the payload up to 25 km"; flew on IM-2 "in early 2025"; "it did not deploy from the lander" | completed | https://techport.nasa.gov/projects/116372 |
| Human Robotic Systems (HRS): Controlling Robots over Time Delay: Develop RAPID robot messaging for unified cross-center operations platform for TDM, xGDS, and CCSDS | 93146 | Johnson Space Center | Jet Propulsion Laboratory | 2012-10 to 2014-09 | 5 / 5 / 7 | None. Extends "the Robot Application Programming Interface Delegate (RAPID) system of common telerobotic monitoring & control messages and services" toward CCSDS | completed | https://techport.nasa.gov/projects/93146 |
| Coordinated Multi-Robot-Chain for Terrain Estimation and Exploration | 118484 | Arizona State University-Tempe | Ames Research Center | 2020-10 to 2025-10 | 2 / 2 / 3 | None. Rovers "coupled together serially via a tether" | completed | https://techport.nasa.gov/projects/118484 |

**State of the art.**
- One rover driving itself: HI-RATE (184632) is the main effort, TRL 3 now and 6 planned for September 2028, with no speed target printed. No NASA rover has used a lidar as its main driving sensor: "no past NASA surface rover mission has selected LIDAR as a primary navigation sensor" (184629). The rover lidar SQRLi reached "Technology Readiness Level 6" for its front-end box only (116315).
- Several robots as a team: CADRE (116324) is at TRL 6 on the ground; the record gives no flight result. MSFC's CASM (157923, TRL 3 / 4 / 4) commands several rovers "from a central 'Queen' system" over an ultra-wideband mesh. ASTER (154817, TRL 4 / 6 / 6) gives each robot a task-choice rule based on "what they know of others". PLUMMRS (113441, TRL 4 / 6 / 6) is a shared plan ledger and map with "a safety monitor" and "an arbiter (and eventually a full scheduler)"; it was written for robots inside a space station, not for rovers.
- Robot teams for lunar cargo are at TRL 2: three university grants started in September 2026 and run to 2030 (186795, 186786, 186793). All three assume one owner and one team.
- NASA's own 2025 study (184625) wrote two roadmaps, "High-Rate Mobility and Interoperability for Autonomous Multi-Agent Operation". They are not attached to the record and I did not find them on NTRS. The study worked from NASA's numbered shortfalls, among them "1543: Multi-Agent Robotic Coordination and Interoperability for Cooperative Task Planning and Performance" and "1546: Robotic Mobile-Manipulation for Autonomous Large-Scale Logistics, Payload Handling, and Surface Transport".
- Driving from Earth: the only messaging standard in TechPort is RAPID (93146, 2012 to 2014, TRL 5 / 5 / 7), "common telerobotic monitoring & control messages and services" between an operator and a robot.
- The lunar hopper (116372) flew on IM-2 but "did not deploy from the lander".

**What is missing.** No project lets vehicles of different owners coordinate. No project states rules for sharing a route. No record reports a multi-robot result from the Moon. Speed and distance targets are almost never printed.

### (b) Cargo handling, offloading, logistics (29)

| Project | ID | Lead | Partners | Dates | TRL start / current / target | Measurable target or key statement (quoted) | Status | URL |
|---|---|---|---|---|---|---|---|---|
| Integrated Logistics Technology Analysis Task (ILPPT) | 184606 | Kennedy Space Center | – | 2025-12 to 2026-09 | 0 / 0 / 0 | Deliverable: the Space Logistics Technology Catalog (64 pages, read in full). Examples: LSMS crane TRL 4, "Offloading (35 kg to 1000+ kg, reach 2.25 m to 8+ m)"; Telehandler TRL 3, "Offloading (2500 kg, reach 3.5 m)"; surface docking standard IDSS-S TRL 3, "TRL 9 estimated by 2031" | completed | https://techport.nasa.gov/projects/184606 |
| Surface Sustainability and Logistics Analysis Task (SSLA) | 184654 | Kennedy Space Center | – | 2025-09 to 2026-07 | 0 / 0 / 0 | Study. Closeout: "robotic excavation and construction systems are the critical-path technology gap for lunar surface infrastructure"; follow-on projects "IPEx ... and CPEx" | completed | https://techport.nasa.gov/projects/184654 |
| LUNARMBENCH - Benchmarking Robotic Manipulation for Lunar Surface Logistics & Infrastructure | 186271 | Ames Research Center | NVIDIA, Arizona State University-Tempe, University of California-Berkeley | 2026-10 to 2027-09 | 1 / – / 3 | None. Three task families incl. "logistics payload handling and staging" (text as quoted in note 03) | active | https://techport.nasa.gov/projects/186271 |
| Lightweight Surface Manipulation System (LSMS) AutoNomy capabilities Development for surface Operations and construction (LANDO) | 154854 | Langley Research Center | Virginia Polytechnic Institute and State University, Astrobotic Technology, Inc. | 2021-10 to 2024-09 | 2 / 5 / 5 | LSMS-L35, "35-kg wrist lift capacity"; LSMS-L1000, "1000-kg wrist lift capacity" (text as quoted in note 03) | completed | https://techport.nasa.gov/projects/154854 |
| Lightweight Surface Manipulation System (LSMS) | 116276 | Langley Research Center | – | 2020-10 to 2022-06 | 4 / 5 / 5 | None stated; cancelled (text as quoted in note 03) | canceled | https://techport.nasa.gov/projects/116276 |
| Robotic, Efficient Arm for Cargo Handling | 158043 | Johnson Space Center | Apptronik, Inc. | 2024-09 to 2025-02 | 4 / 4 / 4 | "manipulate payloads off-planet for 1/10 the lift weight"; "running off less than 50VDC". Catalog entry: "Offloading (115 kg, reach 2 m)" | completed | https://techport.nasa.gov/projects/158043 |
| Flexible Levitation on a Track (FLOAT) | 158449 | Jet Propulsion Laboratory | – | 2024-05 to 2026-05 | – / – / – | Robots carry ">30 kg/m^2" at ">0.5m/s"; a large system moves "up to 100,000s kg of regolith / payload multiple kilometers per day" | completed | https://techport.nasa.gov/projects/158449 |
| Cableway for Lunar Surface Operations (CLSO) | 158068 | Langley Research Center | – | 2024-10 to 2025-09 | 1 / 1 / 2 | None. An overhead cableway "set up around the lunar base camp that can move in X; Y; Z" | completed | https://techport.nasa.gov/projects/158068 |
| CC22 Moon Movers | 157151 | Marshall Space Flight Center | GrabCAD | 2022-11 to 2023-04 | – / – / – | None. Design contest for "standard logistics containers" moved "from a lunar lander to a pressurized, shirt sleeve environment" | completed | https://techport.nasa.gov/projects/157151 |
| CC23 Super-Heavy Logistics Transport for the Moon and Mars | 157155 | Johnson Space Center | GrabCAD | 2023-08 to 2023-10 | 1 / 3 / 3 | Design contest: move a habitat "15.6 meters in length, 8.4 meters in diameter, and massing 90 tons" a distance "of up to 5 kilometers" over "slopes up to 20 degrees" | completed | https://techport.nasa.gov/projects/157155 |
| RFID Enabled Autonomous Logistics Management (REALM) | 93175 | Johnson Space Center | Marshall Space Flight Center, University of Kentucky, NASA Headquarters, Ames Research Center (+3 more) | 2015-10 to 2030-09 | 2 / 7 / 7 | Not read in full. Catalog entry (REALM): TRL 7, "Automated localization and inventory of physical assets" | active | https://techport.nasa.gov/projects/93175 |
| Mixed Integer Programming for Moon to Mars Campaign Planning and Optimization | 184095 | Marshall Space Flight Center | Georgia Institute of Technology-Main Campus | 2025-01 to 2025-12 | 2 / 4 / 4 | None for the surface. Mixed-integer optimisation of whole campaigns (transport architecture), not of surface haulage | completed | https://techport.nasa.gov/projects/184095 |

**State of the art.**
- NASA's own summary is the Space Logistics Technology Catalog (June 2026, 64 pages, library item of 184606). For getting cargo off a lander it lists: the LSMS crane, TRL 4, "Offloading (35 kg to 1000+ kg, reach 2.25 m to 8+ m)"; a "Telehandler", TRL 3, "Offloading (2500 kg, reach 3.5 m) ... cargo transport"; an industrial arm, TRL 4, "(115 kg, reach 2 m)"; the ATHLETE rover, TRL 5, "Payload offloading (100s-1000s kg)". Only the small Mars arms are at TRL 9 ("9.5 kg", "45 kg"). For moving pressurized cargo between vehicles it lists one item, the surface docking standard IDSS-S, TRL 3, with "TRL 9 estimated by 2031". For tracking it lists RFID inventory (REALM), TRL 7.
- The catalog says what it leaves out: "Transportation, mobility, and communications technologies serve important functions within logistics; however, these domains are classified as distinct capability areas and will have their own technology catalogs." It has no entry on who carries what, on scheduling, or on traffic.
- The logistics chain NASA is defining: "conditioning and transporting consumables on the lunar surface from cargo landers to pressurized volumes" (184606). The robotics study names the business case "Lunar surface logistics automation services" and says "delivery of crew-scale cargo from landers to use locations" is "an important early technical gap" (184610).
- NASA redirected its logistics analysis during 2026: "NASA's strategic priorities shifted significantly with the introduction of the Ignition initiative and accelerated Moon Base planning directives ... the SSLA task was redirected from a broad analytical study toward actionable technology development projects" (184654).
- Alternatives to wheels are early concepts: a levitating track (158449, NIAC), a cableway (158068, TRL 1 / 1 / 2).

**What is missing.** Everything here is a mechanism (an arm, a crane, a connector). Nothing in TechPort decides which vehicle hauls which cargo, when, or in what order, and nothing models the haul from pad to point of use. The nearest tool is LUNEXT (146625), meant for planning "surface traversals, logistics transfers, maintenance, and repairs"; it is internal to NASA.

### (c) Landing, plume, ejecta, pads, berms, precision landing, hazard detection (94)

| Project | ID | Lead | Partners | Dates | TRL start / current / target | Measurable target or key statement (quoted) | Status | URL |
|---|---|---|---|---|---|---|---|---|
| Plume Surface Interaction (PSI) | 116277 | Marshall Space Flight Center | Kennedy Space Center, Jet Propulsion Laboratory, Langley Research Center, Glenn Research Center (+1 more) | 2020-05 to 2022-09 | 2 / 6 / 6 | None (text as quoted in note 03) | completed | https://techport.nasa.gov/projects/116277 |
| PSI Instrumentation (PSI-INST) | 147007 | UC Berkeley Space Science Laboratory | Langley Research Center, Glenn Research Center | 2021-10 to 2028-09 | 2 / 3 / 5 | None. Sensors and payloads "to collect plume-surface interaction data"; ejecta "velocity, energy, and particle sizes" | active | https://techport.nasa.gov/projects/147007 |
| Stereo CAmera for Lunar Plume-Surface Studies (SCALPSS) | 116401 | Langley Research Center | Marshall Space Flight Center | 2020-10 to 2028-03 | 6 / 7 / 7 | SCALPSS 1.0 flew in February 2024: "no science data was collected". SCALPSS 1.1 "landed on 2 March 2025 ... achieving its full measurement objectives". No number on the record | active | https://techport.nasa.gov/projects/116401 |
| SCALPSS 2 | 184628 | Langley Research Center | Marshall Space Flight Center, Johnson Space Center, Glenn Research Center | 2025-05 to 2030-06 | 5 / 5 / 6 | None. "new electronics ... and higher resolution cameras" | active | https://techport.nasa.gov/projects/184628 |
| PSI Ejecta Kinetic Energy Estimating Radar (PEKEER) | 182469 | not given | Johns Hopkins University: Applied Physics Laboratory | 2025-10 to 2027-10 | 3 / 0 / 5 | "a 94 GHz PSI ejecta kinetic energy estimating radar"; "there are no direct measurement of ... ejecta particles velocities or kinetic energies on the lunar or Martian surfaces" | active | https://techport.nasa.gov/projects/182469 |
| Modeling Plume-Surface Interactions for Landing Pads and Untreated Ground | 158736 | Marshall Space Flight Center | Blueshift, LLC | 2024-06 to 2026-06 | 4 / 4 / 6 | None numeric. Free open-source gas-and-grain model with "a damage calculator for identifying the location and extent of pitting and fracturing produced by soil ejecta impacting near- and far-field surfaces" | completed | https://techport.nasa.gov/projects/158736 |
| Optimization of Lunar Materials for Launch and Landing Pads | 158227 | Kennedy Space Center | Colorado School of Mines, Blueshift, LLC | 2024-08 to 2025-09 | 2 / 2 / 4 | Record not read in full. Its final report is the source, in NTRS 20260000624, of "a standoff distance of ≥ 8 m between the impacted berm face and lander" | completed | https://techport.nasa.gov/projects/158227 |
| A Scalable Gas-Particle Flow Simulation Tool for Lander Plume-Surface Interaction and Debris Prediction | 102526 | CFD Research Corporation | Mississippi State University, Langley Research Center | 2020-01 to 2023-10 | 4 / 6 / 6 | None. Gas-granular solver moved to the Loci framework; "successfully applied to the InSight landing reconstruction" | completed | https://techport.nasa.gov/projects/102526 |
| Tethered Lander Operation of Ejecta Backscattered Laser Albedo and Sizing Tracker | 158364 | Truventic, LLC | – | 2024-05 to 2027-08 | 4 / 4 / 6 | Laser instrument for ejecta particle sizes; tethered flight on the Xodiac rocket; "advance ... to TRL 6" | active | https://techport.nasa.gov/projects/158364 |
| Lunar and Planetary Plume Surface Interaction Environmental Test Rig | 183969 | Langley Research Center | Virginia Commonwealth University, University of Utah | 2025-11 to 2026-09 | 2 / – / 4 | None. A plasma-spray rig to test erosion of materials "near landing sites", "enabling more compact and efficient settlement designs" | completed | https://techport.nasa.gov/projects/183969 |
| Plume-Surface Interaction Experiments for Physics-Informed Ejecta Modeling | 186828 | University of Illinois at Urbana-Champaign | Langley Research Center | 2026-09 to 2030-08 | 2 / – / 3 | None. Measures "ejecta trajectories, velocities, and ejection angles" to build reduced-order models | active | https://techport.nasa.gov/projects/186828 |
| Large Vehicle Landing Surface Interaction (Lpad-ACO) | 116304 | SpaceX | University of Central Florida, Kennedy Space Center, CFD Research Corporation, Masten Space Systems, Inc. | 2019-10 to 2021-07 | 3 / 4 / 4 | Pad materials advanced "from a TRL 4 to a TRL 5"; ground test "differed from expected lunar conditions" | completed | https://techport.nasa.gov/projects/116304 |
| LSI Construction Site Prep Study (BRiMSPILs-STUDY) | 184616 | Glenn Research Center | Langley Research Center, Kennedy Space Center, Johnson Space Center, Ames Research Center | 2025-02 to 2026-03 | 3 / 3 / 0 | Study. Selected south-pole demonstration sites and a "Lunar Innovation Park"; pads "with adjacent berms"; "proximity landings (10s to 100s meters apart) to simplify and reduce costs associated with landings kilometers apart" | completed | https://techport.nasa.gov/projects/184616 |
| Bulk Regolith Handling Technologies for Landing/Launch Pad Site Preparation and Blast Shield Construction | 158598 | Kennedy Space Center | The University of Texas at San Antonio, Astroport Space Technologies, Inc. | 2024-02 to 2026-02 | 4 / 4 / 5 | None numeric. Pad construction plan with "LLP protective berm construction", "Site layout with traverse distance and path optimization", then "lander unloading and equipment delivery" | completed | https://techport.nasa.gov/projects/158598 |
| Deployable Surface Cover for Lunar Surface Operations During Launch and Landing | 158226 | Kennedy Space Center | Texas A&M Engineering Experiment Station, Astroport Space Technologies, Inc. | 2024-08 to 2025-09 | 3 / 3 / 4 | None. Fabric mat for "rocket plume blast mitigation during the return launch of a lunar lander from the unimproved surface" | completed | https://techport.nasa.gov/projects/158226 |
| Deflector Cone and Vented Launch Pad | 154392 | Cislune Company | Marshall Space Flight Center, Westmont College | 2023-08 to 2024-09 | 2 / 4 / 4 | None. A deflector cone "positioned autonomously under the engine(s) after landing but before launch" | completed | https://techport.nasa.gov/projects/154392 |
| Cislune Regolith Pathways and Landing Pads | 125453 | Cislune Company | Kennedy Space Center, University of Central Florida | 2022-07 to 2023-08 | 2 / 4 / 4 | None. "a small number of rovers and excavators working as a swarm to build durable lunar surfaces with size-sorted and then compacted lunar regolith" | completed | https://techport.nasa.gov/projects/125453 |
| Ground Technologies for Surface Operation Risk Mitigation | 185595 | Kennedy Space Center | – | 2025-09 to 2026-10 | 2 / – / 3 | None. Geocells for "trafficability of ground operation paths" and landing areas | completed | https://techport.nasa.gov/projects/185595 |
| Moon-to-Mars Planetary Autonomous Construction Technology (MMPACT) | 116319 | Marshall Space Flight Center | Colorado School of Mines, Kratos SRE, North Fracture, Defense Innovation Unit (+13 more) | 2020-07 to 2026-04 | 2 / 4 / 4 | Flight demonstration first targeted "in the 2027 timeframe", "full-size demonstration in the 2031 timeframe"; products include "berms, landing pads, blast shields ... and roads" | completed | https://techport.nasa.gov/projects/116319 |
| Safe & Precise Landing Integrated Capabilities Evolution (SPLICE) | 94114 | Johnson Space Center | The Charles Stark Draper Laboratory, Inc., University of Washington-Seattle Campus, Jet Propulsion Laboratory, Goddard Space Flight Center (+6 more) | 2017-10 to 2026-10 | 2 / 5 / 6 | Landing "within fifty meters of selected landing sites"; zones "as small as two adjacent football fields". Closeout (8 Oct 2026): "all KPP objective values were achieved" | completed | https://techport.nasa.gov/projects/94114 |
| LiDAR Hazard Detection for Safe and Precise Lunar Landing | 106719 | Astrobotic Technology, Inc. | – | 2022-05 to 2026-07 | 4 / 4 / 7 | "detect hazards as small as 15 cm and 10° slopes"; "During the final 1.5 km"; rocket flight test 2024-11-05 | completed | https://techport.nasa.gov/projects/106719 |
| Regolith Adaptive Modification System to Support Early Extraterrestrial Planetary Landings (and Operations) (RAMs) | 106043 | Texas A & M University-College Station | Colorado School of Mines | 2021-04 to 2021-12 | 2 / 3 / 3 | None. Capsules that "spot-weld anchor points" for "foldable landing pads, fixed landing pads or roads" | completed | https://techport.nasa.gov/projects/106043 |

**State of the art.**
- Models. NASA's plume project closed in 2022 at TRL 6 (116277). Two outside codes carry the work: CFD Research's gas-and-grain solver (102526, TRL 4 / 6 / 6) and Outward Technologies' free open-source coupled model with an ejecta damage calculator (158736, TRL 4 / 4 / 6, closed June 2026). Two university grants started in September 2026 to measure ejecta in the laboratory (186828: "ejecta trajectories, velocities, and ejection angles"; 186818) and run to 2030.
- Measurements. SCALPSS 1.1 "landed on 2 March 2025 ... achieving its full measurement objectives" (116401); it images the surface, it does not measure particle speed. PEKEER says it plainly: "To date, there are no direct measurement of Plume Surface Interaction (PSI) induced ejecta particles velocities or kinetic energies on the lunar or Martian surfaces" (182469); its radar is due in 2027. A laser particle sizer is being flown on a tethered rocket (158364).
- Pads and berms. The construction project MMPACT closed in April 2026 at TRL 4; its record speaks of an "original target" of a flight demonstration "in the 2027 timeframe" and of a full-size demonstration "in the 2031 timeframe" (116319). Small-business work covers bricks, mats, deflector cones and geocells (158598, 158226, 154392, 185595), all at TRL 2 to 5.
- **A NASA base layout built on shielding.** The site-preparation study (184616) and its two papers (NTRS 20260000624, 20260000627; April 2026) design a "Lunar Innovation Park" at the south pole. Its layout "is driven by two competing requirements: the need for protective shielding from plume surface interaction (PSI) and the desire to minimize the distance between landing zones". Landers set down about 20 m apart behind regolith berms 2.5 m high, in pads dug 0.8 m below grade. The authors ran a ballistic ejecta simulation "at the Connecting Ridge (with ejecta velocity of 1 km/s and angle of 3°)" with the LUNEXT tool and report that "A simplified PSI ejecta barrier ... effectively protects a large region behind the structure". Section 4.3 discusses what this means for P4.
- Precision landing. SPLICE closed on 8 October 2026 with "all KPP objective values ... achieved"; its goal is landing "within fifty meters" (94114). The Park assumes "5-m landing accuracy" once beacons from earlier landers are in place (NTRS 20260000624).

**What is missing.** NASA states the gap itself: "Accepted operational and scientific risk standoff distances to landing/launch events based on damage potential and science impacts have not yet been defined for various landers" (NTRS 20260000624). No project among the 94 turns ejecta reach into an operating rule for the vehicles on the ground (who moves, where to, for how long). No project uses natural terrain as the shield; the Park builds its own.

### (d) Dust, trafficability, roads, construction, excavation (54)

| Project | ID | Lead | Partners | Dates | TRL start / current / target | Measurable target or key statement (quoted) | Status | URL |
|---|---|---|---|---|---|---|---|---|
| ISRU Pilot Excavator (IPE) | 116320 | Kennedy Space Center | Astrobotic Technology, Inc., Jet Propulsion Laboratory, Caterpillar, Inc., University of Central Florida | 2020-10 to 2025-09 | 4 / 5 / 5 | "30 kg-class excavator"; "10,000 kg"; "traverse 100m between each digging and dumping operation". Closeout: "more than 58 km of simulated traverses"; bucket drum "licensed to 11 companies" | completed | https://techport.nasa.gov/projects/116320 |
| Autonomous Site Preparation: Excavation, Compaction, and Testing (ASPECT) | 118494 | Colorado School of Mines | Bechtel National, Lunar Outpost, Inc., Glenn Research Center, Michigan Technological University | 2022-05 to 2025-05 | 3 / 3 / 5 | None. "a fully autonomous rover with equipment for regolith excavation, boulder moving, and surface compaction" | completed | https://techport.nasa.gov/projects/118494 |
| Site Preparation Tooling for Operations on Mobility Platforms (STOMP) | 158513 | Kennedy Space Center | – | 2024-10 to 2025-09 | 2 / 2 / 4 | Roller compactor on the RASSOR 2 robot; compaction readiness "from 2 to 4" | completed | https://techport.nasa.gov/projects/158513 |
| Precision Regolith Emplacement, Compaction, and Integrated Smoothing Equipment | 185593 | Kennedy Space Center | – | 2025-09 to 2026-10 | 3 / – / 4 | None numeric. One rover-mounted unit for "controlled regolith deposition, smoothing, and vibratory compaction"; uses named: "landing pads, habitat foundations, roadways, and berms" | completed | https://techport.nasa.gov/projects/185593 |
| Lunar Construction Site Mapping for Exploitation of Geotechnical Features | 185594 | Kennedy Space Center | – | 2025-09 to 2026-10 | 3 / – / 4 | None. Ground-penetrating radar plus total station to "detect rocks or voids, gauge regolith thickness" | completed | https://techport.nasa.gov/projects/185594 |
| Terrain Regolith Evaluation And Degradation (TREAD) | 185562 | Johnson Space Center | – | 2025-09 to 2026-03 | 3 / – / 4 | Wheel and drivetrain wear model "with 20% less uncertainty than current methods" | completed | https://techport.nasa.gov/projects/185562 |
| Modeling of Tire and Regolith Interaction for Surface Mobility Applications | 185561 | Johnson Space Center | – | 2025-09 to 2026-03 | 2 / – / 3 | None. Says the LTVs have "required ranges of up to 5 km" | completed | https://techport.nasa.gov/projects/185561 |
| Adaptive Autonomy for Lunar Regolith Construction through Graph-Based Planning and Physics-Informed Surrogate Modeling | 186829 | Colorado School of Mines | Kennedy Space Center | 2026-09 to 2030-08 | 2 / – / 3 | "a potential 100x computational runtime advantage over discrete element methods"; "To date, a total of ten kilograms of lunar regolith has been excavated by NASA" | active | https://techport.nasa.gov/projects/186829 |
| Robotic Construction and Infrastructure Follow-on Study (ARC-LSI-STUDY) | 184617 | Langley Research Center | Motiv Space Systems, Inc., Lockheed Martin Inc., M3 Engineering, Lunar Resources, Inc. (+3 more) | 2025-01 to 2026-04 | 4 / 4 / 4 | Study. "dozens of design points"; findings: "the need for standardized interfaces across structures, robotics, and outfitting, the importance of maturing multirobot coordination in the lunar environments" | completed | https://techport.nasa.gov/projects/184617 |
| Dust Mitigation Standards (DM-Stndrd) | 116263 | Kennedy Space Center | Glenn Research Center, Marshall Space Flight Center, Langley Research Center, Johnson Space Center | 2019-10 to 2023-11 | 0 / 0 / 0 | Published "Lunar Dust Mitigation A Guide and Reference First Edition (2021)" (NTRS 20220018746). The dust classification standard task "was terminted in April 2022" (spelling as printed) | completed | https://techport.nasa.gov/projects/116263 |
| Environments and Dust Mitigation Analysis (EDM - Analysis Task) | 185742 | Glenn Research Center | – | 2026-01 to 2026-05 | – / – / – | Study of three items: "Compliant rover tires", "Dust-tolerant bearings", "low-leakage seals"; shape-memory tires take "30X more reversible deformation"; target "-240 oC" | completed | https://techport.nasa.gov/projects/185742 |
| Traction Enhancement Device for Robotic Excavation, Construction and Mining Platforms (TED) | 186280 | Kennedy Space Center | University of Wisconsin-Madison | 2026-10 to 2027-09 | 3 / – / 5 | None numeric. "TRL 5 Proof of Concept"; "superior slope climbing and descent capabilities" | active | https://techport.nasa.gov/projects/186280 |
| Dust Mitigation Demonstration (DM-DEM) | 116411 | Kennedy Space Center | Marshall Space Flight Center, Langley Research Center, Johnson Space Center, Jet Propulsion Laboratory (+4 more) | 2020-10 to 2025-06 | 3 / 3 / 6 | None (text as quoted in note 03) | completed | https://techport.nasa.gov/projects/116411 |

**State of the art.**
- Excavation and hauling of regolith is the most mature surface robot work: IPEx reached TRL 5, with "two qualification units and the storage of a flight-ready system for future missions" (116320). In a ground test the robot "operated continuously for 77 hours and 46 minutes", "traversed a total of 58.1 km across 334 mission repetitions between excavation and dump sites", reached "a maximum sustained drive speed of 40 cm/s" and "completed 35 automated docking and recharge procedures, with an average of 10 repetitions per battery charge" (NTRS 20250000128).
- NASA calls this the critical gap: "no current or planned NASA system provides the excavation throughput and operational endurance required to support infrastructure construction at the lunar surface. State-of-the-art robotic regolith operations have only achieved tens of kilograms of material movement, while Moon Base construction demands will scale to tens of thousands of kilograms and beyond" (184654). The follow-on is a next-generation robot called CPEx, whose attachments include a "logistics arm" (NTRS 20260000624).
- Site preparation: compaction on a small robot went from TRL 2 to 4 (158513); a combined spreader and compactor is at TRL 3 (185593). The site-preparation study lists NASA's shortfalls by number: "662 - Robotic Site Preparation; 394 - Autonomous rock clearing/collection; 395 - Autonomous grading and leveling; 396 - Autonomous surface compaction; 635 - Foundations; 674 - Road construction" (184616).
- Roads: no project builds or tests a road. Roads appear as one use among several ("compacted roadways and pathways, improving rover trafficability and reducing dust generation", 185593).
- Wear: a small-business model of wheel wear aims at "20% less uncertainty than current methods" (185562). The dust guide is published (NTRS 20220018746); the dust classification standard "was terminted in April 2022" for lack of budget (116263).

**What is missing.** No measured rate of dust raised or of wheel and road wear per kilometre on the Moon. No road standard. No project treats a road as something several vehicles share.

### (e) Surface communications, networking, DTN (44)

| Project | ID | Lead | Partners | Dates | TRL start / current / target | Measurable target or key statement (quoted) | Status | URL |
|---|---|---|---|---|---|---|---|---|
| Lunar 3rd Generation Partnership Project (Lunar 3GPP) | 157455 | Glenn Research Center | – | 2019-06 to 2027-09 | 4 / 5 / 6 | None (text as quoted in note 03) | active | https://techport.nasa.gov/projects/157455 |
| LTE Proximity Communications (LTE-TP) | 116365 | Johnson Space Center | – | 2021-05 to 2025-05 | 4 / 4 / 7 | None (text as quoted in note 03) | completed | https://techport.nasa.gov/projects/116365 |
| Maturation of Space-WiFi Network Subsystem for Lunar Science and Exploration | 157709 | Goddard Space Flight Center | – | 2024-10 to 2025-09 | 3 / 3 / 5 | None (text as quoted in note 03) | completed | https://techport.nasa.gov/projects/157709 |
| 5G-MOSAIC: 5G Mission-Critical Sidelink for Autonomous and Interoperable Communications in Lunar Networks | 158697 | Glenn Research Center | EpiSys Science, Inc. | 2024-06 to 2026-06 | 4 / 4 / 6 | None numeric. "3GPP compliant 5G Sidelink ... enables peer-to-peer communication when outside of a 5G base stations range"; "relay, multi-hop, and MANET capabilities"; "suit-to-suit and rover-to-suit" | completed | https://techport.nasa.gov/projects/158697 |
| Lunar Access Network Supporting 5G and Beyond | 158617 | Glenn Research Center | MTI Systems, Inc. | 2024-08 to 2026-02 | 4 / 4 / 6 | Handset-side 5G software "to TRL 6"; "autonomous management on the lunar surface, without access to traditional 3GPP management systems" | completed | https://techport.nasa.gov/projects/158617 |
| SPATIAM DTN Network Function for 3GPP Lunar System | 158120 | Glenn Research Center | SPATIAM CORPORATION | 2024-08 to 2025-02 | 2 / 2 / 4 | None. "NASA Artemis V mission, currently scheduled for 2029, plans to establish and use a 5G 3GPP surface network" | completed | https://techport.nasa.gov/projects/158120 |
| Lunar Surface Propagation | 157928 | Goddard Space Flight Center | Glenn Research Center | 2024-10 to 2027-09 | 3 / 5 / 8 | "validated propagation models ... publicly available approximately by the end of FY28" | active | https://techport.nasa.gov/projects/157928 |
| Wireless Channel Simulation and Coverage Analysis for Lunar Environments | 158767 | Glenn Research Center | REMCOM, INC. | 2024-06 to 2026-06 | 3 / 3 / 5 | Ray-tracing tool with lunar terrain import; speed-up "by an order of magnitude or more" | completed | https://techport.nasa.gov/projects/158767 |
| Software Development and Testing for an Autonomous Lunar Ground-Based Cognitive RF Network | 146966 | Marshall Space Flight Center | navXcom | 2023-10 to 2024-09 | 2 / 2 / 3 | Simulated "a Central Communications Terminal (CCT) and five edge nodes"; rovers "form a mesh topology RF NAVCOM network"; field test "postponed from November 2024" | completed | https://techport.nasa.gov/projects/146966 |
| Polaris Project: Tall Lunar Tower (TLT) | 116431 | Langley Research Center | NASA Headquarters, National On-orbit Servicing, Assembly and Manufacturing (OSAM), Advanced Exploration Systems, Exploration Systems Development Mission Directorate | 2021-05 to 2025-05 | 2 / 4 / 4 | Early Artemis voice and Wi-Fi "ranges on the order of 1.0 km and 100 m"; later missions "will require 10 km+ coverage", met by LTE or 5G "at a height of ~30 m"; built "a 3.5-meter-tall tower" in the laboratory | completed | https://techport.nasa.gov/projects/116431 |
| Deep Contact Graph Routing for lunar operations | 118482 | University of Washington-Seattle Campus | Glenn Research Center | 2022-01 to 2026-01 | 2 / 4 / 4 | None. "a joint communication / robot motion planner"; tests "in a relevant environment (a quarry on earth)" | completed | https://techport.nasa.gov/projects/118482 |
| Delay/Disruption Tolerant Networking (DTN) | 105772 | Johnson Space Center | The MITRE Corporation, Johns Hopkins University: Applied Physics Laboratory, Marshall Space Flight Center, Jet Propulsion Laboratory (+2 more) | 2019-10 to 2031-12 | 6 / 7 / 9 | None (text as quoted in note 03) | active | https://techport.nasa.gov/projects/105772 |
| LunaNet Network Layer Services | 157472 | Goddard Space Flight Center | – | 2019-06 to 2025-09 | 4 / 5 / 8 | None (text as quoted in note 03) | completed | https://techport.nasa.gov/projects/157472 |
| Cross Layer Spectrum Aware Cognitive Control Plane and Intelligent Routing Engine (CLAIRE) | 186049 | A10 Systems Inc. d/b/a AiRANACULUS | Glenn Research Center | 2026-04 to 2028-04 | 5 / – / 7 | Readiness "(5 to 7)"; heartbeat messages "over any IP-enabled network" | active | https://techport.nasa.gov/projects/186049 |
| 5G Network Management for Lunar and Deep Space Communications | 186272 | Glenn Research Center | – | 2026-10 to 2027-09 | 2 / – / 3 | None (text as quoted in note 03) | active | https://techport.nasa.gov/projects/186272 |

**State of the art.**
- The plan is cellular: Lunar 3GPP runs to 2027 (157455, TRL 4 / 5 / 6). One small-business text states the schedule: "NASA Artemis V mission, currently scheduled for 2029, plans to establish and use a 5G 3GPP surface network" (158120).
- Vehicle to vehicle without a base station: 5G sidelink "enables peer-to-peer communication when outside of a 5G base stations range" with "relay, multi-hop, and MANET capabilities" (158697, TRL 4 / 4 / 6, closed June 2026). Its stated use is "suit-to-suit and rover-to-suit".
- Range: early voice and Wi-Fi reach "on the order of 1.0 km and 100 m"; later missions "will require 10 km+ coverage", which LTE or 5G can give "at a height of ~30 m" (116431). The Innovation Park assumes "3GPP 5G 60-Mbps relay up to 10 km distance, WiFi6 short distance (<1 km)" (NTRS 20260000627).
- Propagation: NASA's validated models will be public "approximately by the end of FY28" (157928); a commercial ray-tracing tool now imports lunar terrain (158767).
- Store-and-forward networking (DTN) is the most mature item (105772, TRL 6 / 7 / 9), with small-business work on joining it to 5G (158120) and on routing (118482, 186049).

**What is missing.** All of this is the radio and network layer. No project defines the messages vehicles exchange about position, intent or right of way. That layer is P3's subject.

### (f) Navigation, localization, mapping, time (46)

| Project | ID | Lead | Partners | Dates | TRL start / current / target | Measurable target or key statement (quoted) | Status | URL |
|---|---|---|---|---|---|---|---|---|
| Lunar Position, Navigation, and Timing (PNT) | 157470 | Goddard Space Flight Center | – | 2019-06 to 2030-09 | 4 / 5 / 6 | None. "Lunar Navigation System" within LunaNet | active | https://techport.nasa.gov/projects/157470 |
| Lunar GNSS Receiver Experiment (LuGRE) | 157469 | Goddard Space Flight Center | – | 2019-06 to 2025-09 | 4 / 8 / 8 | Record: "100% successful". Linked paper (NAVIGATION 73(1), navi.756): on the surface "the range errors are 1–100 km in position"; "Lateral errors are more controlled, under 1 km in position" | completed | https://techport.nasa.gov/projects/157469 |
| Establishing a proto-LTC with Two-Way Satellite Time Transfer (TWSTT) at the Moon | 184927 | not given | – | 2026-04 to 2027-09 | – / – / – | A clock ensemble on the surface; "close the current gap in lunar timing service infrastructure in the next 3-5 years"; relay constellation "beginning in 2026 and ending in 2029 after the deployment of a minimum of 4 nodes" | active | https://techport.nasa.gov/projects/184927 |
| QTWTT as the Quantum Metrology Overlay for LunaNet Time-Scale Interoperability | 186257 | Goddard Space Flight Center | – | 2026-10 to 2027-09 | 2 / – / 3 | Go/no-go feasibility study (text as quoted in note 03) | active | https://techport.nasa.gov/projects/186257 |
| A low-SWaP timing system for distributed in-orbit and planetary surface platforms | 186814 | University of Colorado Boulder | Jet Propulsion Laboratory | 2026-09 to 2030-08 | 2 / – / 3 | None. "an ensemble of compact atomic clocks onboard and distributed across in-orbit and planetary surface platforms" | active | https://techport.nasa.gov/projects/186814 |
| SEARCHES: Surface EVA Aid for Range, Coordinates, and Heading with EVA SLAM | 186475 | Johnson Space Center | The University of Texas at Austin, CesiumAstro, Inc. | 2026-10 to 2027-09 | 3 / – / 6 | None numeric. "no LunaNet satellites have been launched, nor is there a high-TRL receiver for the AFS signals" | active | https://techport.nasa.gov/projects/186475 |
| High TRL Rover Lidar (HTRL) | 116315 | Goddard Space Flight Center | Johnson Space Center, Game Changing Development, Ames Research Center, Planetary Science Division | 2020-10 to 2024-09 | 4 / 6 / 6 | Closeout: "a 60-meter range and a 100x50 degree field of view"; boxes "weighing 1.85 kg and 4.82 kg"; "Technology Readiness Level 6 for the FEB" | completed | https://techport.nasa.gov/projects/116315 |
| LIDAR Line-up Assessment for Upcoming Navigation Challenges to Help Ease Risk (LIDAR LAUNCHER) | 184629 | Ames Research Center | Marshall Space Flight Center, Johnson Space Center, Jet Propulsion Laboratory, Goddard Space Flight Center | 2025-03 to 2027-09 | 0 / 0 / 0 | Survey and tests. "no past NASA surface rover mission has selected LIDAR as a primary navigation sensor" | active | https://techport.nasa.gov/projects/184629 |
| Lunar Rover LiDAR (ALSTAR) | 184636 | Langley Research Center | Johnson Space Center | 2025-04 to 2026-09 | 3 / 4 / 5 | Maps "up to 100 meters"; "less than 7 kg", "less than 50 W" (text as quoted in note 03) | completed | https://techport.nasa.gov/projects/184636 |
| LUMEN: Low-light Universal Mapping for Extreme eNvironments | 182467 | Ames Research Center | – | 2025-10 to 2027-10 | 2 / 2 / 4 | Maps shadowed terrain "at meter-scale" | active | https://techport.nasa.gov/projects/182467 |
| Day/Night Lunar Rover Obstacle Avoidance and Localization (LunarNav) | 116402 | Jet Propulsion Laboratory | Ames Research Center | 2020-10 to 2022-08 | 3 / 5 / 5 | "approximately 5 meters anywhere in sunlight and about 15 meters in permanently shadowed regions"; cancelled (text as quoted in note 03) | canceled | https://techport.nasa.gov/projects/116402 |
| Find me on the Moon: NASA Lunar Navigation Challenge | 182478 | Johnson Space Center | Freelancer | 2024-07 to 2025-03 | 1 / 3 / 3 | Prize contest, "$50,000 prize purse", for a navigation aid that "does not utilize power, electronics, or software" | completed | https://techport.nasa.gov/projects/182478 |
| Design of Broadcast Navigation Message for Lunar Navigation System Satellites | 158384 | Stanford University | Goddard Space Flight Center | 2024-08 to 2024-09 | 2 / 3 / 3 | None. Navigation message parameters "with reduced dependency on lunar ground infrastructure" | completed | https://techport.nasa.gov/projects/158384 |
| Lunar Surface Navigation | 116385 | Jet Propulsion Laboratory | – | 2021-10 to 2023-09 | – / – / – | Record has no description | completed | https://techport.nasa.gov/projects/116385 |

**State of the art.**
- Orbital navigation service: planned to 2030 (157470). One record gives the relay timetable: deployment "beginning in 2026 and ending in 2029 after the deployment of a minimum of 4 nodes" (184927). A November 2026 record says "at present no LunaNet satellites have been launched, nor is there a high-TRL receiver for the AFS signals" (186475).
- Earth's GNSS at the Moon: measured. LuGRE made "the first GNSS-based navigation fix on the lunar surface" on 3 March 2025. For single fixes on the surface "the range errors are 1–100 km in position ... Lateral errors are more controlled, under 1 km in position"; the authors say operational use "should instead focus on sequential navigation solutions" (NAVIGATION 73(1), navi.756).
- Time: a surface clock ensemble to realise a first lunar time scale is funded from April 2026 and aims to close the gap "in the next 3-5 years" (184927); two further timing projects started in autumn 2026 (186814, 186257).
- Rover localisation from terrain was cancelled in 2022 (116402); the replacement line is lidar (184636, 116315, 184629) and mapping in shadow (182467).

**What is missing.** Positions between vehicles (the ultra-wideband links in CADRE and CASM) are experiments, not a service. Before the relays exist, a base has no common position or time source better than what each vehicle carries.

### (g) Power for mobile assets: charging, beaming, night survival (61)

| Project | ID | Lead | Partners | Dates | TRL start / current / target | Measurable target or key statement (quoted) | Status | URL |
|---|---|---|---|---|---|---|---|---|
| Ultra Fast Proximity Charging (UFPC-TP) | 116292 | CLPS Rovers | Astrobotic Technology, Inc., University of Washington-Seattle Campus, WiBotic Autonomous Charging, Bosch (+1 more) | 2021-01 to 2025-03 | 4 / 5 / 6 | None (text as quoted in note 03). Catalog: TRL 5 | completed | https://techport.nasa.gov/projects/116292 |
| High Power Near-Field Wireless Transfer for Dust Intensive Applications | 113261 | Glenn Research Center | Astrobotic Technology, Inc. | 2021-09 to 2026-08 | 4 / 5 / 5 | "Charging rate of 400W"; "Charging range of 0-4cm (horizontal spacing), +/-5cm (lateral misalignment), 0-70deg (angular misalignment)"; "Mass of 8kg"; "-200C to +86C" | completed | https://techport.nasa.gov/projects/113261 |
| LunaGrid-Lite: Demonstration of Tethered, Scalable Lunar Power Transmission (LunaGrid-Lite-TP) | 147018 | Glenn Research Center | Astrobotic Technology, Inc. | 2023-07 to 2028-07 | 4 / 4 / 7 | "(100m - 500 m), high power (1 kW)" (text as quoted in note 03) | active | https://techport.nasa.gov/projects/147018 |
| Tethered Power Systems for Lunar Mobility and Power Transmission (TYMPO) | 116287 | Jet Propulsion Laboratory | ZIN Technologies Inc., Apogee Semiconductor, Inc., TE Connectivity, Linden Photonics (+2 more) | 2021-03 to 2026-09 | 2 / 4 / 5 | ">90 %" efficiency, "100 W – 10 kW" (text as quoted in note 03) | completed | https://techport.nasa.gov/projects/116287 |
| Surface Power Exchange Vehicle Interface | 184866 | Johnson Space Center | Glenn Research Center | 2025-10 to 2026-12 | 3 / 3 / 5 | "a unified, bidirectional 6kW (120 V, 50 A) power interface for all lunar and future Martian surface elements"; isolation "1 MΩ" | active | https://techport.nasa.gov/projects/184866 |
| DTC for Bidirectional Power Exchange (DTC PWRX-TASK) | 184669 | Johnson Space Center | – | 2025-08 to 2026-06 | 0 / 4 / 0 | None. Dust tests of two-way power connectors; reports delivered 2026-02-02 | completed | https://techport.nasa.gov/projects/184669 |
| Broadcast Energy Transmission (BET-STUDY) | 184670 | Glenn Research Center | Marshall Space Flight Center, Langley Research Center, Jet Propulsion Laboratory, Game Changing Development | 2025-07 to 2026-09 | 0 / 0 / 0 | Study. Compares beamed power with cabling; "Orbit to Surface and Surface to Surface" cases | completed | https://techport.nasa.gov/projects/184670 |
| Mobile Electric Energy Rover for Comprehensive Architecture Trades (MEERCAT) | 146402 | Glenn Research Center | – | 2021-10 to 2022-09 | 1 / 3 / 3 | None. "measuring the tractive performance of tethered power delivery rovers" | completed | https://techport.nasa.gov/projects/146402 |
| Lunar In-Situ Thermal Wadis | 185576 | Kennedy Space Center | – | 2025-09 to 2026-03 | 2 / – / 4 | None. A melted-regolith heat store so "assets like rovers ... survive the lunar night"; cites shortfall 1618 "Survive and operate through the lunar night" as "the #1 overall priority" | completed | https://techport.nasa.gov/projects/185576 |
| Lunar Night Survival and Long-Range Communications for Distributed Robotics Assets (LNS-SBIR SEQ) | 184640 | Ames Research Center | Astrobotic Technology, Inc. | 2022-09 to 2027-03 | 4 / 8 / 9 | "1 kilogram of payload capacity" (text as quoted in note 03) | active | https://techport.nasa.gov/projects/184640 |
| Moonbeam-Beamed Lunar Power | 118528 | University of California-Santa Barbara | Boeing-Spectrolab Inc., Glenn Research Center | 2021-05 to 2026-05 | 3 / 3 / 5 | "1W-1kW"; rovers "over long ranges (>1km)" (text as quoted in note 03) | completed | https://techport.nasa.gov/projects/118528 |
| Vertical Solar Array Technology (VSAT) | 116305 | Langley Research Center | Astrobotic Technology, Inc., Honeybee Robotics, Ltd., Lockheed Martin Inc., Virginia Military Institute (+1 more) | 2020-09 to 2024-12 | 3 / 6 / 5 | Masts "up to 20m" (text as quoted in note 03) | completed | https://techport.nasa.gov/projects/116305 |
| VSAT Astrobotic Testing (VSAT TEST-TASK) | 184667 | Langley Research Center | Astrobotic Technology, Inc., Johnson Space Center | 2026-06 to 2027-05 | 4 / 6 / 5 | Not read in full. Vendor text: "26 Lunar missions planned over the next six years" | active | https://techport.nasa.gov/projects/184667 |

**State of the art.**
- Wireless chargers are at TRL 5: the catalog lists Ultra Fast Proximity Charging at TRL 5; the Astrobotic and WiBotic unit targets "Charging rate of 400W" at "0-4cm" spacing and "+/-5cm" misalignment (113261). IPEx has already docked itself to a wireless charger 35 times in a ground test (NTRS 20250000128).
- A common power plug for every surface element is being written: "a unified, bidirectional 6kW (120 V, 50 A) power interface" (184866, TRL 3 / 3 / 5, to December 2026).
- The Innovation Park sizes a first base grid: "Two 5 kWe" arrays, "41 kWhr batteries", "seven 125W inductive chargers" for small rovers (NTRS 20260000627).
- Night survival is ranked first among NASA's shortfalls: 'Shortfall ID 1618 "Survive and operate through the lunar night" as the #1 overall priority' (185576). Projects: heaters, cold-tolerant batteries, heat stores, and one company that wants to sell "survive-the-night as a service" (185576).
- Beamed power is still being assessed against cables (184670).

**What is missing.** Nothing schedules a fleet around chargers and shadow. Every project is a device.

### (h) Site selection, illumination, terrain data, digital twins (22)

| Project | ID | Lead | Partners | Dates | TRL start / current / target | Measurable target or key statement (quoted) | Status | URL |
|---|---|---|---|---|---|---|---|---|
| Lunar DEM, Mapping, Modeling, and Validation (LuNaMaps) | 116299 | Goddard Space Flight Center | Jet Propulsion Laboratory, Ames Research Center, Georgia Institute of Technology-Main Campus | 2020-10 to 2025-03 | 1 / 4 / 4 | Closeout: "high resolution shape-from-shading 1-meter per pixel DEMs of sites of interest on the moon"; team moved into the "Artemis Geospatial Data Team" | completed | https://techport.nasa.gov/projects/116299 |
| Lunar Uncrewed Explorer Tool (LUNEXT) | 146625 | Kennedy Space Center | – | 2022-03 to 2023-03 | 3 / 4 / 4 | None numeric. Planning tool that "simulates illumination conditions" and "calculates potential plume ejecta impact points using orbital physics and trajectories equations" | completed | https://techport.nasa.gov/projects/146625 |
| Orbital Lunar Lidar for Early Site Assessment and Hazard-Mapping | 117130 | Goddard Space Flight Center | – | 2022-10 to 2025-09 | 2 / 3 / 3 | None. Orbital lidar "to map topography at hazards scale" | completed | https://techport.nasa.gov/projects/117130 |
| ShadowCam (SHC) | 96950 | Arizona State University-Tempe | Johns Hopkins University: Applied Physics Laboratory, II - VI Optical Systems, University of Arizona, Malin Space Science Systems (+3 more) | 2017-06 to 2024-07 | 5 / 6 / 9 | Camera on the Korean orbiter, launched August 2022; maps "surface reflectance within the Moon's permanently shadowed regions" | completed | https://techport.nasa.gov/projects/96950 |
| Simulating Lunar South Pole Lighting Environment for Task Analysis | 157939 | Marshall Space Flight Center | – | 2024-03 to 2025-02 | – / – / – | Sun azimuth changes "almost 13 degrees per day"; a virtual south-pole lighting scene and a "1/3rd scale" lander mock-up | completed | https://techport.nasa.gov/projects/157939 |
| Full Lunar Surface Visualization and Simulation Platform Year 1 of 2 | 117433 | Johnson Space Center | United States Space Force | 2022-10 to 2023-09 | 2 / 3 / 3 | None. "analogous to Google Earth in a lunar environment, with a full mission planning and analysis toolset" | completed | https://techport.nasa.gov/projects/117433 |
| Sub-centimeter Resolution Lunar Digital Twin for Collaborative and Immersive Mission Planning | 154351 | Alphacore, Inc. | Goddard Space Flight Center, Arizona State University-Polytechnic | 2023-08 to 2024-09 | 2 / 3 / 3 | "1 mm/pixel as an ideal target resolution"; "sub-centimeter scale being the milestone" | completed | https://techport.nasa.gov/projects/154351 |
| Lunar Digital Twin | 185459 | Glenn Research Center | – | 2025-09 to 2026-03 | 3 / – / 4 | None. A model of a lunar 5G network, not of the base | completed | https://techport.nasa.gov/projects/185459 |
| Quantifying Uncertainties in Exploration using Stereophotoclinometry with Topography (QUEST) | 185502 | Goddard Space Flight Center | – | 2025-09 to 2026-03 | 2 / – / 3 | None. Uncertainty of image-based terrain maps (for small bodies) | completed | https://techport.nasa.gov/projects/185502 |
| Improving Lunar Map Resolution With AI | 182199 | Johnson Space Center | CrowdPlat Inc. | 2024-06 to 2025-02 | 3 / 3 / 3 | Not read in full. "Currently available high resolution lunar maps are 5 m/pixel" | completed | https://techport.nasa.gov/projects/182199 |

**State of the art.**
- Terrain data: LuNaMaps delivered "wide-coverage significantly improved LOLA data and digital elevation maps (DEMs) at the lunar south pole, high resolution shape-from-shading 1-meter per pixel DEMs of sites of interest" and moved its people into the "Artemis Geospatial Data Team" (116299). Its public product is terrain at about 30 m per pixel along an approach path (https://pgda.gsfc.nasa.gov/products/92).
- NASA's own site scoring: for the Innovation Park, "Potential south polar sites for the Park were evaluated using LRO-derived data and a set of constraints including proximity to potential Artemis landing sites, illumination conditions, Earth visibility, slope, and distance to stable ice" (NTRS 20260000624). The slides name "Ave surface illumination", "Earth visibility", "Ave slope" (NTRS 20260002816). The thresholds and the list of sites are in a paper marked "manuscript in preparation"; they are not public.
- The same paper states the limit of the public terrain data: "the data's resolution is limited to 5 m per pixel which is of limited value when designing a site that spans only 115 m in diameter with sub- meter features."
- LUNEXT (146625, TRL 3 / 4 / 4) is the nearest thing to our tools: it "simulates illumination conditions" and "calculates potential plume ejecta impact points using orbital physics and trajectories equations". The paper calls it "an internal NASA tool".
- Height matters for sunlight: "at a height of 30 m, there are expansive areas that receive illumination 99% of the year" (116431).

**What is missing.** No public tool scores sites. "Digital twin" projects in TechPort are about astronauts' views, 5G coverage or single machines, not about a base and its traffic.

### (i) Traffic management, deconfliction, markets, multi-owner coordination (6)

| Project | ID | Lead | Partners | Dates | TRL start / current / target | Measurable target or key statement (quoted) | Status | URL |
|---|---|---|---|---|---|---|---|---|
| Lunar Operations Coordination (LOC) to enable Lunar Traffic Management and Surface Exploration | 158486 | Ames Research Center | – | 2024-10 to 2025-09 | 2 / 2 / 3 | None. "develop a framework for coordinating lunar operations; addressing a critical gap in current space governance" | completed | https://techport.nasa.gov/projects/158486 |
| Extensible Traffic Management (xTM) in the NAS | 182191 | Ames Research Center | Langley Research Center, Sceye, Japan Aerospace Exploration Agency, Federal Aviation Administration (+2 more) | 2021-09 to 2027-09 | 3 / 4 / 6 | None. Air traffic: "safe, efficient, and scalable operations of small UAS under 400 feet" with services supplied by industry | active | https://techport.nasa.gov/projects/182191 |
| Generative AI Rescheduling Assistant for Autonomous Deconfliction of Crew-Spacecraft Timelines | 186307 | Ames Research Center | – | 2026-10 to 2027-09 | 4 / – / 6 | None. The description field is about a capsule drop test ("8-12 instrumented entry capsules from approximately 60 m"); only the benefits field matches the title (crew timeline software) | active | https://techport.nasa.gov/projects/186307 |
| Lunar Sentinel | 185552 | Ames Research Center | – | 2025-09 to 2026-03 | 3 / – / 5 | None. Orbital collision warning at the Moon, not surface traffic | completed | https://techport.nasa.gov/projects/185552 |

**State of the art.** There is one project: Lunar Operations Coordination (158486), an Ames centre fund, one year, TRL 2 / 2 / 3, with no output on the record. Its text is about governance, not vehicles. The policy paper behind the subject is NASA's 2022 "Lunar Landing and Operations Policy Analysis" (NTRS 20220015973), which declines to give a distance: "We understand that a general rule—i.e., 'safety zones should be 2km wide'—would be simple to implement, but there is no technical basis for such blanket determination". The air-traffic analogue (182191) "utilizes industry’s ability to supply services under the FAA’s regulatory authority". Three 2025 small-business awards (185552, 185553, 185555) are about collision warning in lunar orbit.

The Innovation Park paper is the first NASA text found here that assumes several owners at one base: "The infrastructure and surface assets would be privately owned and operated, and NASA would serve as an anchor customer of Park services", with "goods and services to be offered for fee" and a wish to "establish interoperability standards and norms of operation" (NTRS 20260000627). It gives no mechanism.

**What is missing.** Everything. A search of all lunar records for marketplace, deconflict and traffic found no surface traffic rule, no marketplace and no multi-owner assignment project.

## 3. Funding picture

Candidates marked 2 or 3, by programme and theme (records, not distinct efforts):

| Programme | (a) | (b) | (c) | (d) | (e) | (f) | (g) | (h) | (i) | Total |
|---|---|---|---|---|---|---|---|---|---|---|
| GCD | 12 | 5 | 12 | 13 | 1 | 5 | 18 | 1 | · | 67 |
| SBIR/STTR | 31 | 9 | 47 | 19 | 26 | 7 | 25 | 9 | 3 | 176 |
| STRG | 7 | · | 14 | 6 | 2 | 5 | 3 | · | · | 37 |
| A-IRAD | 4 | 3 | 1 | 3 | 2 | 6 | 4 | · | 1 | 24 |
| FO | 1 | · | 10 | 2 | 2 | 1 | · | 1 | · | 17 |
| SCaN | · | · | · | · | 6 | 3 | · | · | · | 9 |
| ECI | · | 2 | 1 | 1 | · | 3 | 2 | · | · | 9 |
| MCO | 1 | 2 | · | · | 1 | 1 | 2 | 1 | · | 8 |
| NIAC | · | 2 | 2 | · | · | · | 1 | · | · | 5 |
| PCC | 1 | 2 | · | · | · | 1 | · | 1 | · | 5 |
| TDM | 1 | · | 1 | 1 | · | · | 1 | · | · | 4 |
| EHP | · | · | · | 4 | · | · | · | · | · | 4 |
| Centre funds and others | 8 | 4 | 6 | 5 | 4 | 14 | 5 | 9 | 2 | 57 |
| **All** | **66** | **29** | **94** | **54** | **44** | **46** | **61** | **22** | **6** | **422** |

What each programme pays for:

- **Game Changing Development (GCD)**: the flight-directed hardware (IPEx, SCALPSS, CADRE, HI-RATE, M-Coor, night-survival rover, tethered power) and, in 2025 and 2026, a set of one-year studies that feed NASA's base planning: autonomous systems (184625), robotics business cases (184610), robotic construction (184617), site preparation (184616), logistics catalogue (184606), surface logistics (184654), beamed power (184670), dust and environments (185742). Most carry TRL 0 / 0 / 0 and several closed during 2026.
- **SBIR/STTR**: breadth at TRL 2 to 6 in every theme; the largest groups are plume and pads (c), autonomy (a), communications (e) and power (g).
- **Space Technology Research Grants (STRG)**: university work at TRL 2 to 3, concentrated on plume physics (c) and, since September 2026, on robot teams for logistics (a).
- **A-IRAD** ("Agency Independent Research and Development", a label whose first starts in this set are November 2025): small one-year centre projects; 19 of the 35 starts of 2026.
- **Flight Opportunities (FO)**: rocket and parabolic flights for plume instruments and landing lidars.
- **SCaN**: lunar 3GPP, DTN, propagation, navigation service, LuGRE.
- **Early Career Initiative (ECI)**: PEKEER, the first lunar time scale, mapping in shadow, crane autonomy.
- **NIAC**: far concepts (levitating track, instant pads, power over fibre).
- "LSII" and "Tipping Point" are not programme names in TechPort. Tipping Point awards are filed under GCD or TDM (the hopper is "Hopper-TP", 116372); LSII appears inside project texts (for example 116319).

**Newest starts.** 97 of the candidates started in 2025 (by theme: (a) 9, (b) 6, (c) 17, (d) 14, (e) 10, (f) 11, (g) 22, (h) 5, (i) 3; by programme: SBIR/STTR 57, GCD 20, A-IRAD 5, MCO 3, ECI 3, FO 2, EHP 1, LaRC CIF 1). 35 started in 2026 (by theme: (a) 6, (b) 4, (c) 3, (d) 6, (e) 3, (f) 7, (g) 5, (i) 1; by programme: A-IRAD 19, STRG 9, GCD 2, SBIR/STTR 2, MSFC CIF 1, ECI 1, NIAC 1):

| Theme | ID | Programme | Start | Lead | Project | TRL start / current / target |
|---|---|---|---|---|---|---|
| (a) | 185909 | A-IRAD | 2026-06 | Goddard Space Flight Center | JOEEE: Scalable Enclosed Mobility System for Extreme Environment Exploration | – / – / – |
| (a) | 186795 | STRG | 2026-09 | University of Southern California | Capability-Aware Planning and Control of Multi-Robot Teams for Resilient Lunar Cargo Transport | 2 / – / 3 |
| (a) | 186786 | STRG | 2026-09 | University of Southern California | Heterogeneous Autonomy for Robotic Multi-agent Operations through learNed adaptivitY | 2 / – / 3 |
| (a) | 186793 | STRG | 2026-09 | Oregon State University | Dynamic Multi-Objective Prioritization for Autonomous Robot Teams on the Moon and Mars | 2 / – / 3 |
| (a) | 186222 | A-IRAD | 2026-10 | Marshall Space Flight Center | GN&C Modeling, Simulation, and Integration of ANTS | 3 / – / 4 |
| (a) | 186216 | A-IRAD | 2026-10 | Goddard Space Flight Center | JOEEE: Jumping Orientable Extreme Environment Explorer | 2 / – / 4 |
| (b) | 184851 | A-IRAD | 2026-02 | Johnson Space Center | Surface Power Cable Manipulation Test Campaign | 2 / – / 3 |
| (b) | 185852 | MSFC CIF | 2026-06 | not given | Cis-Lunar Space Logistics Analysis | – / – / – |
| (b) | 186271 | A-IRAD | 2026-10 | Ames Research Center | LUNARMBENCH - Benchmarking Robotic Manipulation for Lunar Surface Logistics & Infrastructure | 1 / – / 3 |
| (b) | 186761 | A-IRAD | 2026-11 | Ames Research Center | SPLICER - Surface Power for Lunar Infrastructure Capability Enhancement with Robotic | 3 / – / 5 |
| (c) | 186796 | STRG | 2026-09 | Georgia Institute of Technology-Main Campus | High-Precision Landing Using Visual-Inertial Odometry | 2 / – / 3 |
| (c) | 186818 | STRG | 2026-09 | Johns Hopkins University | Particle concentration and surface topography during plume-surface interaction | 2 / – / 3 |
| (c) | 186828 | STRG | 2026-09 | University of Illinois at Urbana-Champaign | Plume-Surface Interaction Experiments for Physics-Informed Ejecta Modeling | 2 / – / 3 |
| (d) | 185742 | GCD | 2026-01 | Glenn Research Center | Environments and Dust Mitigation Analysis | – / – / – |
| (d) | 186829 | STRG | 2026-09 | Colorado School of Mines | Adaptive Autonomy for Lunar Regolith Construction through Graph-Based Planning and Physics-Informed Surrogate Modeling | 2 / – / 3 |
| (d) | 186798 | STRG | 2026-09 | Colorado School of Mines | Standardizing Regolith Terramechanics Properties via Multi-Modal Characterization for Risk-Aware Navigation in Rovers | 2 / – / 3 |
| (d) | 186218 | A-IRAD | 2026-10 | Kennedy Space Center | Construction Implements for ISRU Construction | 3 / – / 4 |
| (d) | 186308 | A-IRAD | 2026-10 | Ames Research Center | Modeling Piezoelectric Materials for Active Dust Mitigation | 4 / – / 6 |
| (d) | 186280 | A-IRAD | 2026-10 | Kennedy Space Center | Traction Enhancement Device for Robotic Excavation, Construction and Mining Platforms | 3 / – / 5 |
| (e) | 186049 | SBIR/STTR | 2026-04 | A10 Systems Inc. d/b/a AiRANACULUS | Cross Layer Spectrum Aware Cognitive Control Plane and Intelligent Routing Engine | 5 / – / 7 |
| (e) | 186272 | A-IRAD | 2026-10 | Glenn Research Center | 5G Network Management for Lunar and Deep Space Communications | 2 / – / 3 |
| (e) | 186278 | A-IRAD | 2026-10 | Johnson Space Center | Compact Optical Method for Long-range, Inexpensive Network Communication | 3 / – / 6 |
| (f) | 184927 | ECI | 2026-04 | not given | Establishing a proto-LTC with Two-Way Satellite Time Transfer (TWSTT) at the Moon | – / – / – |
| (f) | 186814 | STRG | 2026-09 | University of Colorado Boulder | A low-SWaP timing system for distributed in-orbit and planetary surface platforms | 2 / – / 3 |
| (f) | 186264 | A-IRAD | 2026-10 | Goddard Space Flight Center | FPGA-Accelerated Precision Time Protocol | 1 / – / 3 |
| (f) | 186253 | A-IRAD | 2026-10 | Ames Research Center | MR Vision_Micro-Radar Vision System for Planetary Navigation & Hazard Detection | 4 / – / 5 |
| (f) | 186257 | A-IRAD | 2026-10 | Goddard Space Flight Center | QTWTT as the Quantum Metrology Overlay for LunaNet Time-Scale Interoperability | 2 / – / 3 |
| (f) | 186475 | A-IRAD | 2026-10 | Johnson Space Center | SEARCHES: Surface EVA Aid for Range, Coordinates, and Heading with EVA SLAM | 3 / – / 6 |
| (f) | 186268 | A-IRAD | 2026-10 | Goddard Space Flight Center | Small All-range LIdar for Moon and Mars | 4 / – / 5 |
| (g) | 186043 | SBIR/STTR | 2026-01 | Yank Technologies, Inc. | Wireless Power Receiver Converter | 4 / – / 6 |
| (g) | 184850 | A-IRAD | 2026-02 | Johnson Space Center | O2/CH4 Catalytic Heater for Lunar Night Survival | 2 / – / 3 |
| (g) | 185275 | NIAC | 2026-06 | not given | Power-over-Fiber to Enable a Lunar Underground eXplorer (LUX) | – / – / – |
| (g) | 184667 | GCD | 2026-06 | Langley Research Center | VSAT Astrobotic Testing | 4 / 6 / 5 |
| (g) | 186301 | A-IRAD | 2026-10 | Langley Research Center | Surviving Lunar Night with Solid State Battery Systems | 3 / – / 4 |
| (i) | 186307 | A-IRAD | 2026-10 | Ames Research Center | Generative AI Rescheduling Assistant for Autonomous Deconfliction of Crew-Spacecraft Timelines | 4 / – / 6 |

**What NASA is paying for now, in one paragraph.** Moving regolith and preparing ground (IPEx, then CPEx); surviving the night and a common power plug; measuring ejecta at last; a lunar time scale and clocks; 5G on the surface; and, through universities, robot teams for cargo at TRL 2. It is not paying, in TechPort, for traffic rules, for a marketplace, or for anything that assumes more than one owner on the ground.

## 4. What this adds for LunarHaul beyond notes 03 and 06

### 4.1 Prior and concurrent work each paper must cite (TRL as start / current / target)

**P1, the marketplace.**
- Robot teams for lunar cargo, one owner: 186795 and 186786 (University of Southern California with JPL, 2 / – / 3, 2026 to 2030), 186793 (Oregon State with JPL, 2 / – / 3, 2026 to 2030). These are the concurrent academic efforts; none prices work or has several owners.
- Task allocation without a market: ASTER (154817, 4 / 6 / 6); Vecna and MIT, "Coordination of Heterogeneous Robot Swarms for Planetary Logistics Operations" (94544, 1 / 3 / 3, 2018 to 2019), the earliest lunar logistics swarm project found.
- Central allocation by optimisation: "Task allocation and scheduling can be achieved via discrete optimization methods such as mixed integer programming and reinforcement learning" (NTRS 20260003388).
- The demand side: the Space Logistics Technology Catalog and RoboCap (184606, 184610), and the Innovation Park's ownership model (NTRS 20260000627). These justify the problem; they do not solve it.

**P2, traffic and landing rules.**
- Lunar Operations Coordination (158486, 2 / 2 / 3) and the 2022 policy analysis (NTRS 20220015973): the governance side.
- PLUMMRS (113441, 4 / 6 / 6): a shared ledger of plans with a safety monitor and an arbiter. It is the closest software idea to a rule-enforcing traffic layer.
- Coordination without radio: 113139 (3 / 4 / 4). Scheduling under uncertain communication: 118472 (2 / 3 / 3).
- "coarse, deconflicted waypoints for all agents simultaneously" from one central planner (NTRS 20260003388).
- CADRE (116324, 3 / 6 / 6) and CASM (157923, 3 / 4 / 4) as the team demonstrations; xTM (182191, 3 / 4 / 6) as the air-traffic model of services supplied by industry under a regulator.
- NASA's roadmap "Interoperability for Autonomous Multi-Agent Operation" and shortfall 1543 (184625): cite as the stated need.

**P3, the message protocol.**
- RAPID (93146, 5 / 5 / 7): NASA's existing robot message set, operator to robot. P3 must say how it differs (rover to rover, no Earth link).
- 5G sidelink (158697, 4 / 4 / 6) and the cellular plan (157455, 4 / 5 / 6): the radio layer P3 would ride on. DTN (105772, 6 / 7 / 9) and its 5G bridge (158120, 2 / 2 / 4): the store-and-forward layer.
- Heartbeat messages "over any IP-enabled network" (186049, 5 / – / 7).
- Position and time inputs: LuGRE (157469, 4 / 8 / 8) with its measured surface errors; the first lunar time scale (184927); clock ensembles (186814, 2 / – / 3); mesh positioning by ultra-wideband (157923).
- Joint planning of motion and radio contact: Deep Contact Graph Routing (118482, 2 / 4 / 4).

**P4, terrain-aware closures and pad siting.**
- The Lunar Innovation Park papers (NTRS 20260000624, 20260000627) and their study (184616, 3 / 3 / 0 as printed): built berms as shields, ballistic ejecta over real terrain, pads 20 m apart. This is the work P4 must be compared with first.
- LUNEXT (146625, 3 / 4 / 4): the ballistic ejecta tool.
- Outward Technologies' open model and pad design tool (158736, 4 / 4 / 6; 158227, 2 / 2 / 4): the physics code to compare against, and the source of the 8 m secondary-ejecta standoff.
- Measurements: SCALPSS (116401, 6 / 7 / 7), SCALPSS 2 (184628, 5 / 5 / 6), PEKEER (182469, 3 / 0 / 5 as printed), PSI instruments (147007, 2 / 3 / 5), the 2026 laboratory grants (186828, 186818, 2 / – / 3).
- Landing accuracy: SPLICE (94114, 2 / 5 / 6).
- Pads as construction: MMPACT (116319, 2 / 4 / 4), Astroport (158598, 4 / 4 / 5).

**Base Site Finder.**
- NASA's own criteria list for the Park (NTRS 20260000624): Artemis proximity, illumination, Earth visibility, slope, distance to stable ice. Ours has flat ground, sunlight and Earth view; theirs adds ice distance and Artemis proximity.
- LuNaMaps (116299, 1 / 4 / 4) and https://pgda.gsfc.nasa.gov/products/92 for terrain; "Improving Lunar Map Resolution With AI" (182199, 3 / 3 / 3); mapping in shadow (182467, 2 / 2 / 4); the tower result on sunlight at 30 m height (116431, 2 / 4 / 4).

### 4.2 Numbers to adopt

| Quantity | Value, quoted | Source |
|---|---|---|
| Ejecta launch angle | "the expected ejecta angle of 3° (Immer et al. 2011b)"; design to "6° which is approximately a 2x factor of safety"; a 2.5 m berm "protects landed assets from ejecta angles up to 12.0°" | https://ntrs.nasa.gov/citations/20260000624 |
| Ejecta speed | simulation "with ejecta velocity of 1 km/s and angle of 3°" | https://ntrs.nasa.gov/citations/20260000624 |
| Ejecta speed, upper | "PSIs can eject surface debris at speeds up to 2km/s"; studies disagree "by as much as 900m/s" | https://ntrs.nasa.gov/citations/20220015973 |
| Reach of large particles | "particles between 1 and 10cm in diameter ejected by PSIs could have traveled up to 1.5km" (Apollo footage); hence the 2011 rule of 2 km around Apollo sites | https://ntrs.nasa.gov/citations/20220015973 |
| Separation usually assumed | "landing assets with 1 km separation (a common assumption)" | https://ntrs.nasa.gov/citations/20260000627 |
| Separation with berms | landing zones "15 m in diameter and separated by 20 m"; centre points "separated by 19.9 m" | https://ntrs.nasa.gov/citations/20260000624 |
| Secondary ejecta off a barrier | "a standoff distance of ≥ 8 m between the impacted berm face and lander is adequate to minimize secondary ejecta impact risk for medium scale CLPS landers" (preliminary) | https://ntrs.nasa.gov/citations/20260000624 |
| Landing accuracy | "5-m landing accuracy" with landing aids on earlier landers; without them "within fifty meters of selected landing sites" | https://ntrs.nasa.gov/citations/20260000624 ; https://techport.nasa.gov/projects/94114 |
| Limit of 5 m terrain | "the data's resolution is limited to 5 m per pixel which is of limited value when designing a site that spans only 115 m in diameter with sub- meter features" | https://ntrs.nasa.gov/citations/20260000624 |
| Cost of slope | a 4° site gives a "~2.6 x increase in berm amount of regolith moved" | https://ntrs.nasa.gov/citations/20260000624 |
| Lander class of an early base | "five medium-scale (625 kg) CLPS missions" | https://ntrs.nasa.gov/citations/20260000627 |
| A small hauler, measured on the ground | "traversed a total of 58.1 km across 334 mission repetitions"; "maximum sustained drive speed of 40 cm/s"; "an average of 10 repetitions per battery charge" | https://ntrs.nasa.gov/citations/20250000128 |
| The same hauler, planned on the Moon | "excavating up to 10,000 kg of regolith, at a rate of 42 kg/hr, and covering a total distance of 70 km ... over 11 days"; "traverse 100m between each digging and dumping operation" | https://ntrs.nasa.gov/citations/20250000128 ; https://techport.nasa.gov/projects/116320 |
| Regolith moved to date | "tens of kilograms"; the need is "tens of thousands of kilograms and beyond" | https://techport.nasa.gov/projects/184654 |
| Offloading capacity and maturity | crane "35 kg to 1000+ kg, reach 2.25 m to 8+ m" at TRL 4; telehandler "2500 kg, reach 3.5 m" at TRL 3 | Space Logistics Technology Catalog, https://techport.nasa.gov/projects/184606 |
| Heaviest haul NASA has posed | "90 tons" over "up to 5 kilometers" on "slopes up to 20 degrees" | https://techport.nasa.gov/projects/157155 |
| Chargers at a first base | "seven 125W inductive chargers"; "41 kWhr batteries"; "Two 5 kWe" arrays | https://ntrs.nasa.gov/citations/20260000627 |
| Wireless charger | "Charging rate of 400W"; "0-4cm (horizontal spacing), +/-5cm (lateral misalignment)" | https://techport.nasa.gov/projects/113261 |
| Common power plug | "bidirectional 6kW (120 V, 50 A)" | https://techport.nasa.gov/projects/184866 |
| Radio range | "3GPP 5G 60-Mbps relay up to 10 km distance, WiFi6 short distance (<1 km)" | https://ntrs.nasa.gov/citations/20260000627 |
| Radio range, early | "ranges on the order of 1.0 km and 100 m" for voice and Wi-Fi video | https://techport.nasa.gov/projects/116431 |
| GNSS position on the surface, measured | "range errors are 1–100 km in position"; "Lateral errors ... under 1 km in position" (single fixes) | https://navi.ion.org/content/73/1/navi.756 |
| Relay timetable | "beginning in 2026 and ending in 2029 after the deployment of a minimum of 4 nodes" | https://techport.nasa.gov/projects/184927 |
| A science rover's month | "nine days of sunlit operations ..., four days of dark traverse in a permanently shadowed region ..., and fourteen days of hibernation" | https://ntrs.nasa.gov/citations/20260000627 |
| Sun's motion at the pole | "a change in azimuth of almost 13 degrees per day" | https://techport.nasa.gov/projects/157939 |

### 4.3 What contradicts or corrects `.team/PLAN-phase7.md` sections 2 to 4

1. **Section 2.2, "Terrain as a shield ... Nobody asks what the vehicles on the ground should do, or sites pads at a real base against haul cost."** This is no longer accurate as written. NASA's Lunar Innovation Park papers (April 2026) site landing zones at a south-pole base explicitly to shorten distances ("reduces power distribution cable lengths, reduces logistics complexity, and minimizes the transportation distance for excavated regolith") behind shields, and they ran a ballistic ejecta calculation over real terrain at the Connecting Ridge. What stays new in P4: natural terrain as the shield, not a built berm; a closure rule for traffic in time; the trade against haul computed for every candidate pad; the cost measured in a traffic simulation. The sentence should become: "NASA's Park study uses built berms and one ballistic run; nobody has used the natural terrain, written the rule for vehicles, or measured the cost to traffic."
2. **Section 3, "NASA's only printed rule is distance ('>1,000 m')".** NASA prints more than one figure and disowns a fixed one. In print: 2 km around Apollo sites and 0.5 km around impact sites (2011 recommendations, quoted in NTRS 20220015973); 1 km as "a common assumption" (NTRS 20260000627); about 20 m with berms (the Park); and the statement that a blanket distance has "no technical basis" (NTRS 20220015973). P4 should present ">1,000 m" as one of several figures.
3. **Section 3, "It has no measured lunar plume data behind it (NASA has none either)".** NASA now has flight imagery: SCALPSS 1.1 "landed on 2 March 2025 ... achieving its full measurement objectives" (116401). What NASA lacks is measured ejecta speed and energy (182469). Say "no measured ejecta speeds or angles from the Moon".
4. **Section 3, part 1, the parameter bands.** NASA's working values are narrower and lower than a general literature band: 3° expected, 6° for design, 1 km/s in the one published run. In their geometry a 2.5 m berm covers angles up to 12°, and 8 m is the standoff they keep for secondary ejecta. P4's default should include exactly these values so the two results can be laid side by side, and the sweep should go to 12° (their berm limit) and 2 km/s (the policy paper's upper speed).
5. **Hypothesis H17 ("leaves every fixed base asset with exposure index 0").** Asset height decides this. NASA's base assets include tall ones: solar masts "up to 20m" (116305), towers of 30 m for 10 km radio coverage (116431). The Park needs a 6.1 m berm just to cover extended solar arrays. A hill that hides a rover will not hide a 30 m tower. H17 should fix an asset height list before any run, or exclude towers by name.
6. **Hypothesis H18 (pads moved "from the radius-rule distance (1,000 m)").** Keep it, and add a second baseline: NASA's own study now argues for 10s to 100s of metres with berms (184616). Reviewers who know that study will ask for the comparison.
7. **Effects P4 leaves out that NASA lists as open.** The Park paper names four: secondary ejecta thrown off the shield itself, plume gas reaching beyond the shield, "plume channelization" by high relief, and the lander's flyover path ("vehicle attitude changes during flight may aim plumes out of the protected area"). The first applies to a natural hill as much as to a berm. P4's "What it is not" paragraph should list them.
8. **Section 2.1, LTV "10 km per charge".** One 2025 small-business record says the LTVs have "required ranges of up to 5 km" (185561). It is a contractor's sentence, not a NASA requirement; I flag it only because it differs.
9. **Section 2.2, "A rover message standard that works with no Earth link: nothing".** Still true for rover-to-rover messages. But NASA has a robot message set (RAPID, 93146), a shared plan ledger (PLUMMRS, 113441), a numbered shortfall on multi-agent interoperability (1543) and a roadmap for it (184625). "Nothing" should become "no surface standard; NASA lists the need and has operator-to-robot messages only".
10. **Section 2.2, "Who hauls which cargo when several owners share the surface".** Nothing contradicts it. Add that three NASA-funded university projects on robot teams for lunar cargo began in September 2026 (single owner, TRL 2), so P1 now has concurrent work to name.
11. **Section 2.1, position knowledge "50 m" in Phase 1.** Consistent with TechPort, with one caution: Earth's GNSS alone gave kilometre-level single fixes on the surface (LuGRE), and no relay satellite had been launched by November 2026 (186475). The 50 m figure depends on the relays.

Nothing in TechPort contradicts the landing counts, cargo masses or vehicle limits of section 2.1; TechPort does not carry such programme numbers.

### 4.4 The five teams that are the most natural partners or reviewers

1. **NASA Kennedy, Swamp Works (Granular Mechanics and Regolith Operations laboratory), with the STMD principal technologist for planetary construction.** Projects 184616, 116320, 146625, 158513; papers NTRS 20260000624 and 20260000627. They design a base layout around ejecta shields, own the ballistic ejecta tool, and state that standoff distances "have not yet been defined". P4 is the natural-terrain counterpart of their built-berm design, and our traffic engine measures the logistics cost they argue from. First choice as reviewers of P4.
2. **NASA Ames Research Center, the robotics and autonomy teams.** Projects 184632 (HI-RATE), 147001 (M-Coor), 158486 (Lunar Operations Coordination), 186271 (LunArmBench), and the mentor centre of PLUMMRS and the MIT work. They hold both the rover autonomy and the only "lunar traffic management" project. Natural reviewers of P2 and P3.
3. **University of Southern California and Oregon State University, each with JPL** (186795, 186786, 186793; 2026 to 2030). Their robot teams for lunar cargo need scenarios and baselines; our simulator and NASA-cadence scenario pack can serve as a shared benchmark, and their planners are the single-owner baseline P1 should beat or match.
4. **NASA Langley's plume instrument team with Johns Hopkins APL and UC Berkeley, and Outward Technologies (Blueshift)** (116401, 184628, 147007, 182469, 158736, 158227). They can tell us which ejecta angles and speeds are defensible, and their open-source model is the physics check on our geometric shadow map.
5. **NASA Goddard, the LuNaMaps team, now in the Artemis Geospatial Data Team** (116299; https://pgda.gsfc.nasa.gov/products/92). They make the terrain the Base Site Finder and P4 stand on, including the 1 m per pixel site models that would remove the 5 m limit NASA itself names.

Next in line: NASA Johnson's robotics capability team and its logistics testbed (184610) for cargo handling; NASA Glenn's lunar 3GPP and propagation teams (157455, 157928) for P3's radio assumptions; NASA Marshall's CASM team (157923) for mesh positioning.

## 5. Source list

Every project record below was opened through https://techport.nasa.gov/api/projects/ followed by its number; the address shown is the public page.

| Source | Last updated (as printed by TechPort) | Opened | Status |
|---|---|---|---|
| https://techport.nasa.gov/projects/93146, Human Robotic Systems (HRS): Controlling Robots over Time Delay: Develop RAPID robot messa | 2024-02-21 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/94544, Coordination of Heterogeneous Robot Swarms for Planetary Logistics Operations | 2026-01-22 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/113139, Communicationless Coordination via Intent Estimation and Intent-Expressive Motion Planning | 2026-01-22 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/113441, PLUMMRS: A collection of Plan Ledgers and Unified Maps for Multi-Robot Safety | 2026-01-22 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/116324, Cooperative Autonomous Distributed Robotic Exploration | 2026-11-13 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/116372, Deployable Lunar Hopper | 2026-05-08 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/118472, Distributed Collaboration and Coordination for Planetary Exploration Mission Support | 2025-12-18 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/118484, Coordinated Multi-Robot-Chain for Terrain Estimation and Exploration | 2026-05-06 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/154746, Radar Vision Systems for Enhanced Robotic Mobility, Precise Navigation, and Multi-Vehicle  | 2026-01-22 | 2026-12-04 | read_part |
| https://techport.nasa.gov/projects/154817, Autonomous Swarming for Teams of Exploration Robots (ASTER) | 2026-08-20 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/157923, Lunar Surface Navigation | 2025-12-18 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/158082, Modular Software Architecture and Algorithms for Fast and Efficient Lunar Mobility (M-SAFE | 2026-08-19 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/158090, Lunar Autonomy Enabled by Simultaneous Localization and Mapping for Space | 2026-08-20 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/158339, Multiple Rover Efficient Automated Mapping | 2026-08-20 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/183997, (GCA-5 with Noblis): Earned Trust Framework for Ad Hoc Multi-Agent Autonomous Machine Team | 2026-11-20 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/184610, Robotic Capability Study | 2026-11-02 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/184625, Autonomous Systems Study | 2026-10-29 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/186793, Dynamic Multi-Objective Prioritization for Autonomous Robot Teams on the Moon and Mars | 2026-11-10 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/157151, CC22 Moon Movers | 2026-05-20 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/157155, CC23 Super-Heavy Logistics Transport for the Moon and Mars | 2026-04-30 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/158043, Robotic, Efficient Arm for Cargo Handling | 2026-08-20 | 2026-12-04 | read_part |
| https://techport.nasa.gov/projects/158068, Cableway for Lunar Surface Operations | 2026-05-06 | 2026-12-04 | read_part |
| https://techport.nasa.gov/projects/158437, Lunar Assembly and Service by Autonomous Robotics (LASAR) | 2026-07-27 | 2026-12-04 | read_part |
| https://techport.nasa.gov/projects/158449, Flexible Levitation on a Track (FLOAT) | 2026-05-06 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/184095, Mixed Integer Programming for Moon to Mars Campaign Planning and Optimization | 2026-04-14 | 2026-12-04 | read_part |
| https://techport.nasa.gov/projects/184606, Integrated Logistics Technology Analysis Task | 2026-11-02 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/184654, Surface Sustainability and Logistics Analysis Task | 2026-11-02 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/94114, Safe & Precise Landing Integrated Capabilities Evolution | 2026-11-02 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/102526, A Scalable Gas-Particle Flow Simulation Tool for Lander Plume-Surface Interaction and Debr | 2026-01-22 | 2026-12-04 | read_part |
| https://techport.nasa.gov/projects/106043, Regolith Adaptive Modification System to Support Early Extraterrestrial Planetary Landings | 2025-12-18 | 2026-12-04 | read_part |
| https://techport.nasa.gov/projects/106719, LiDAR Hazard Detection for Safe and Precise Lunar Landing | 2026-10-30 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/116277, Plume Surface Interaction | 2025-12-18 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/116304, Large Vehicle Landing Surface Interaction | 2025-12-18 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/116319, Moon-to-Mars Planetary Autonomous Construction Technology | 2026-11-02 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/116401, Stereo CAmera for Lunar Plume-Surface Studies | 2026-11-02 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/125453, Cislune Regolith Pathways and Landing Pads | 2026-01-22 | 2026-12-04 | read_part |
| https://techport.nasa.gov/projects/147007, PSI Instrumentation | 2026-11-02 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/154392, Deflector Cone and Vented Launch Pad | 2026-01-22 | 2026-12-04 | read_part |
| https://techport.nasa.gov/projects/158226, Deployable Surface Cover for Lunar Surface Operations During Launch and Landing | 2026-08-20 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/158364, Tethered Lander Operation of Ejecta Backscattered Laser Albedo and Sizing Tracker | 2026-10-30 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/158598, Bulk Regolith Handling Technologies for Landing/Launch Pad Site Preparation and Blast Shie | 2026-08-20 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/158736, Modeling Plume-Surface Interactions for Landing Pads and Untreated Ground | 2026-08-20 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/182469, PSI Ejecta Kinetic Energy Estimating Radar (PEKEER) | 2026-07-28 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/183969, Lunar and Planetary Plume Surface Interaction Environmental Test Rig | 2026-06-15 | 2026-12-04 | read_part |
| https://techport.nasa.gov/projects/184616, LSI Construction Site Prep Study | 2026-11-02 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/184628, SCALPSS 2 | 2026-11-19 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/185595, Ground Technologies for Surface Operation Risk Mitigation | 2026-08-19 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/186828, Plume-Surface Interaction Experiments for Physics-Informed Ejecta Modeling | 2026-11-10 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/116263, Dust Mitigation Standards | 2026-02-13 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/116320, ISRU Pilot Excavator | 2026-11-02 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/118494, Autonomous Site Preparation: Excavation, Compaction, and Testing | 2026-04-13 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/158040, Lunar Surface Excavation; Excavated Regolith Transport | 2026-08-20 | 2026-12-04 | read_part |
| https://techport.nasa.gov/projects/158513, Site Preparation Tooling for Operations on Mobility Platforms | 2026-05-06 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/184617, Robotic Construction and Infrastructure Follow-on Study | 2026-11-02 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/185561, Modeling of Tire and Regolith Interaction for Surface Mobility Applications | 2026-08-19 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/185562, Terrain Regolith Evaluation And Degradation (TREAD) | 2026-08-19 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/185593, Precision Regolith Emplacement, Compaction, and Integrated Smoothing Equipment | 2026-08-19 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/185594, Lunar Construction Site Mapping for Exploitation of Geotechnical Features | 2026-08-19 | 2026-12-04 | read_part |
| https://techport.nasa.gov/projects/185742, Environments and Dust Mitigation Analysis | 2026-08-07 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/186280, Traction Enhancement Device for Robotic Excavation, Construction and Mining Platforms | 2026-11-17 | 2026-12-04 | read_part |
| https://techport.nasa.gov/projects/186829, Adaptive Autonomy for Lunar Regolith Construction through Graph-Based Planning and Physics | 2026-11-10 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/113341, Lunar Network Autonomous Routing (LEARN) | 2026-01-22 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/116431, Polaris Project: Tall Lunar Tower | 2025-12-18 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/118482, Deep Contact Graph Routing for lunar operations | 2026-05-06 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/146966, Software Development and Testing for an Autonomous Lunar Ground-Based Cognitive RF Network | 2026-02-15 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/157928, Lunar Surface Propagation | 2025-12-02 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/158120, SPATIAM DTN Network Function for 3GPP Lunar System | 2026-08-20 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/158617, Lunar Access Network Supporting 5G and Beyond | 2026-08-20 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/158697, 5G-MOSAIC: 5G Mission-Critical Sidelink for Autonomous and Interoperable Communications in | 2026-08-20 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/158767, Wireless Channel Simulation and Coverage Analysis for Lunar Environments | 2026-08-20 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/186049, Cross Layer Spectrum Aware Cognitive Control Plane and Intelligent Routing Engine | 2026-08-24 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/116315, High TRL Rover Lidar | 2026-02-13 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/116385, Lunar Surface Navigation | 2022-08-17 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/157470, Lunar Position, Navigation, and Timing | 2025-12-02 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/158384, Design of Broadcast Navigation Message for Lunar Navigation System Satellites | 2025-12-18 | 2026-12-04 | read_part |
| https://techport.nasa.gov/projects/182467, LUMEN: Low-light Universal Mapping for Extreme eNvironments | 2026-10-13 | 2026-12-04 | read_part |
| https://techport.nasa.gov/projects/182478, Find me on the Moon: NASA Lunar Navigation Challenge | 2026-05-06 | 2026-12-04 | read_part |
| https://techport.nasa.gov/projects/184629, LIDAR Line-up Assessment for Upcoming Navigation Challenges to Help Ease Risk | 2026-10-29 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/184927, Establishing a proto-LTC with Two-Way Satellite Time Transfer (TWSTT) at the Moon | 2026-07-28 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/186475, SEARCHES: Surface EVA Aid for Range, Coordinates, and Heading with EVA SLAM | 2026-11-17 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/186814, A low-SWaP timing system for distributed in-orbit and planetary surface platforms | 2026-11-10 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/113261, High Power Near-Field Wireless Transfer for Dust Intensive Applications | 2026-07-29 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/146402, Mobile Electric Energy Rover for Comprehensive Architecture Trades (MEERCAT) | 2025-12-18 | 2026-12-04 | read_part |
| https://techport.nasa.gov/projects/184669, DTC for Bidirectional Power Exchange | 2026-11-02 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/184670, Broadcast Energy Transmission | 2026-11-02 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/184866, Surface Power Exchange Vehicle Interface | 2026-05-27 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/185576, Lunar In-Situ Thermal Wadis | 2026-08-19 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/96950, ShadowCam | 2025-12-02 | 2026-12-04 | read_part |
| https://techport.nasa.gov/projects/116299, Lunar DEM, Mapping, Modeling, and Validation | 2026-07-31 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/117130, Orbital Lunar Lidar for Early Site Assessment and Hazard-Mapping | 2026-05-01 | 2026-12-04 | read_part |
| https://techport.nasa.gov/projects/117433, Full Lunar Surface Visualization and Simulation Platform Year 1 of 2 | 2025-12-18 | 2026-12-04 | read_part |
| https://techport.nasa.gov/projects/146625, Lunar Uncrewed Explorer Tool | 2023-09-11 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/154351, Sub-centimeter Resolution Lunar Digital Twin for Collaborative and Immersive Mission Plann | 2026-01-22 | 2026-12-04 | read_part |
| https://techport.nasa.gov/projects/157939, Simulating Lunar South Pole Lighting Environment for Task Analysis | 2025-12-02 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/185459, Lunar Digital Twin | 2026-08-19 | 2026-12-04 | read_part |
| https://techport.nasa.gov/projects/185502, Quantifying Uncertainties in Exploration using Stereophotoclinometry with Topography (QUES | 2026-08-19 | 2026-12-04 | read_part |
| https://techport.nasa.gov/projects/158486, Lunar Operations Coordination (LOC) to enable Lunar Traffic Management and Surface Explora | 2026-05-06 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/182191, Extensible Traffic Management (xTM) in the NAS | 2025-12-02 | 2026-12-04 | read_full |
| https://techport.nasa.gov/projects/185552, Lunar Sentinel | 2026-08-19 | 2026-12-04 | read_part |
| https://techport.nasa.gov/projects/186307, Generative AI Rescheduling Assistant for Autonomous Deconfliction of Crew-Spacecraft Timel | 2026-11-20 | 2026-12-04 | read_full |
| https://techport.nasa.gov/api/projects/search (whole portfolio, 21,230 records) | newest record modified 2026-12-01 | 2026-12-04 | scanned by script; titles of 1,011 matches read |
| https://techport.nasa.gov/api/file/presignedUrl/391452, Space Logistics Technology Catalog (NASA STMD; library item of TechPort 184606) | 2026-06-10 | 2026-12-04 | read_full |
| https://ntrs.nasa.gov/citations/20260000624, Lunar Innovation Park: Site Plan and Bulk Regolith Feature Design (Gelino et al., ASCE Earth and Space 2026) | 2026-04-13 | 2026-12-04 | read_full |
| https://ntrs.nasa.gov/citations/20260000627, Lunar Innovation Park: Initial Surface Infrastructure to Kickstart a Space Resource Based Economy (Hilburger,  | 2026-04-13 | 2026-12-04 | read_full |
| https://ntrs.nasa.gov/citations/20260002816, Lunar Innovation Park: Site Plan and Bulk Regolith Feature Design (slides) | 2026-04-13 | 2026-12-04 | read_part |
| https://ntrs.nasa.gov/citations/20260002820, Lunar Innovation Park (plenary slides) | 2026-04-13 | 2026-12-04 | read_part |
| https://ntrs.nasa.gov/citations/20260002824, Lunar Innovation Park (storyboard slides) | 2026-04-13 | 2026-12-04 | listed_not_read |
| https://ntrs.nasa.gov/citations/20260002724, Lunar Innovation Park: Initial Surface Infrastructure (slides) | 2026-04-13 | 2026-12-04 | listed_not_read |
| https://ntrs.nasa.gov/citations/20260003388, Autonomy for Lunar Surface Infrastructure Construction (Cooper et al., 2026) | 2026-05-30 | 2026-12-04 | read_full |
| https://ntrs.nasa.gov/citations/20220015973, Lunar Landing and Operations Policy Analysis (NASA Office of Technology, Policy, and Strategy, 30 Sep 2022) | 2022-09-30 | 2026-12-04 | read_part |
| https://ntrs.nasa.gov/citations/20250000128, The IPEx Autonomy Test-Site: Terrestrial Testing of Autonomous Excavation in Lunar South Pole Conditions (Clou | 2025-03-01 | 2026-12-04 | read_part |
| https://navi.ion.org/content/73/1/navi.756, GNSS Reception at the Moon: First Results of the Lunar GNSS Receiver Experiment (LuGRE), NAVIGATION 73(1) | 2026 | 2026-12-04 | read_part |
| https://pgda.gsfc.nasa.gov/products/92, Large-scale Lunar Elevation Models to Support Optical Navigation (GSFC Planetary Geodesy Data Archive, product | undated | 2026-12-04 | read_full |
| https://www.nasa.gov/directorates/stmd/niac/niac-studies/flexible-levitation-on-a-track-float/, Flexible Levitation on a Track (FLOAT), NASA NIAC page | 2024-05-01 | 2026-12-04 | read_full |
| https://www.nasa.gov/centers-and-facilities/jpl/nasas-trio-of-mini-rovers-will-team-up-to-explore-the-moon/, NASA's Trio of Mini Rovers Will Team up to Explore the Moon (CADRE) | 2023 | 2026-12-04 | read_full |
| https://www.nasa.gov/directorates/spacetech/game_changing_development/projects/CADRE, Cooperative Autonomous Distributed Robotic Explorers (CADRE), programme page | undated | 2026-12-04 | read_part |
| https://www.nasa.gov/centers-and-facilities/marshall/nasa-icon-advance-lunar-construction-technology-for-moon-missions/, NASA, ICON Advance Lunar Construction Technology for Moon Missions | undated | 2026-12-04 | read_part |
| https://www.nasa.gov/missions/artemis/clps/tiny-nasa-cameras-to-picture-interaction-between-lander-moons-surface/, Tiny NASA Cameras to Picture Interaction Between Lander, Moon's Surface (SCALPSS 1.0) | 2024-02-02 | 2026-12-04 | read_part |
| https://arxiv.org/abs/2412.02521, Optimisation of Categorical Choices in Exploration Mission Concepts of Operations Using Column Generation Meth | 2024-12 | 2026-12-04 | abstract_only |
| https://doi.org/10.1002/aisy.202100040, State and Unknown Terrain Estimation for Planetary Rovers via Interval Observers | 2021 | 2026-12-04 | failed |
| https://www.intuitivemachines.com/post/intuitive-machines-and-nasa-finalize-contract-for-extreme-lunar-mobility-spacecraft, Intuitive Machines and NASA Finalize Contract for Extreme Lunar Mobility Spacecraft | undated | 2026-12-04 | failed |
| https://techport.nasa.gov/api/file/presignedUrl/387016, Close-Out Documentation: Tall Lunar Tower (library item of TechPort 116431) | 2025-04 | 2026-12-04 | failed |
| https://techport.nasa.gov/api/file/presignedUrl/387026, Tall Lunar Towers: Systems Analysis of a Lunar-Surface-Assembled Power, Communication, and Navigation Grid (Ti | 2023-10 | 2026-12-04 | failed |
| https://techport.nasa.gov/api/file/presignedUrl/317664, Poster: FLOAT, Flexible Levitation on a Track (library item of TechPort 158449) | 2024-09-10 | 2026-12-04 | failed |
| https://techport.nasa.gov/api/file/presignedUrl/389678, Game Changing Development FY22 Annual Review Presentation (library item of TechPort 116372, lunar hopper) | 2022-08-23 | 2026-12-04 | failed |
| https://techport.nasa.gov/api/file/presignedUrl/386807, Relocatable 10 kW Solar Array for Lunar South Pole (library item of TechPort 116305) | undated | 2026-12-04 | failed |
| https://techport.nasa.gov/api/file/presignedUrl/387027, Tall Lunar Tower (TLT) Summary, one page (library item of TechPort 116431) | 2024-08-20 | 2026-12-04 | failed |
| https://ntrs.nasa.gov/citations/20220018746, Lunar Dust Mitigation: A Guide and Reference, First Edition (2021) | 2021 | 2026-12-04 | listed_not_read |
| https://ntrs.nasa.gov/citations/20240002264, Tall Lunar Tower Project (TLT) Robotic Tower Assembly Development (FISO talk, 20 Feb 2024) | 2024-02-20 | 2026-12-04 | listed_not_read |
| https://ntrs.nasa.gov/citations/20240014384, Hardware Systems and EDU Demonstration of the Tall Lunar Tower Project (AIAA SciTech 2025) | 2025-01-06 | 2026-12-04 | listed_not_read |
| https://ntrs.nasa.gov/citations/20230004222, LANDO: Developing Autonomous Payload Offloading Capabilities for Lunar Surface Operations (poster) | 2023-04-24 | 2026-12-04 | listed_not_read |
| https://ntrs.nasa.gov/citations/20230009418, Logistics Transfer on the Lunar Surface (M2M X-Hab 2023, University of Maryland) | 2023-06-20 | 2026-12-04 | listed_not_read |
| https://ntrs.nasa.gov/citations/20220004762, Modular Open Systems Approach (MOSA) for a Robust Commercial Lunar Ecosystem | 2022-05-08 | 2026-12-04 | listed_not_read |
| https://ntrs.nasa.gov/citations/20220019034, Lunar Landing and Operations Policy Analysis (LPSC 2023 abstract) | 2023-01-10 | 2026-12-04 | listed_not_read |

## 6. What failed, was not found, or should be checked

- **TechPort file downloads.** The file service returned one document (the logistics catalog) and then HTTP 429 for every other file: "Your daily dataset download allowance has been used up. Please try again after 24 hours." Not obtained for that reason: the Tall Lunar Tower closeout document and its systems-analysis paper (the likely source for tower spacing), the FLOAT poster, the hopper's programme review, a 10 kW solar array paper. Retry on another day.
- **Target of 20 linked documents not reached**: 16 opened, 7 of them read in full.
- **Two outside pages failed with plain curl**: Wiley (HTTP 403) and Intuitive Machines (HTTP 302 with an empty body). The browser was not used for them.
- **Not public**: the two AutoSys roadmaps (184625), the RoboCap summary report (184610), the robotic construction white paper (184617), the site-preparation study's own report, the Innovation Park site-selection paper and operations analysis (both "manuscript in preparation"), and the Compass study memorandum ("forthcoming"). NTRS searches for them returned nothing.
- **NTRS search behaviour**: queries of more than three or four words return zero results; short queries were used. A document whose title lacks the short query would be missed.
- **Read in part**: 24 of the 100 project records (the register gives the character counts); the 2022 policy analysis (plume section and safety-zone passage only, of 76 pages); the IPEx paper (mission profile and results only); the LuGRE paper (abstract, operations, surface error passage); two slide decks (text searched, figures not read).
- **Not re-read**: the records note 03 covered, apart from those among the 100.
- **Relevance marks 0 and 1 were given from the title** (and programme, dates and TRL), not from the text. A relevant project with an unhelpful title may sit among the 511 zeros.
- **The filter needs a lunar word or a strong phrase.** A general robotics or networking project that never mentions the Moon is not in the register, however relevant its method.
- **No measured flight result with a number was found on any TechPort record.** The measured numbers in this note come from linked papers (LuGRE, IPEx ground test).
- **CADRE**: whether it has flown cannot be told from TechPort or from the two NASA pages opened.
- **Scope**: NASA's TechPort only. Statements such as "no project does X" mean "none among the 1011 registered records".
