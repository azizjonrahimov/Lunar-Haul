# 03. NASA Technical Reports Server and TechPort: what exists, with numbers

Opened and written on 2026-12-04. Reader: research note for LunarHaul (P1 cargo marketplace, P2 Lunar ATC, P3 LRIP).

## How to read this note

- **Sources.** Two NASA services only: the NASA Technical Reports Server (NTRS, ntrs.nasa.gov) and NASA TechPort (techport.nasa.gov). Nothing here comes from memory.
- **Citations.** `[NTRS 20240001217, p10]` means NTRS record 20240001217, page 10 of its PDF (page = PDF page index, which can differ from the printed page number). `[TP 184632]` means TechPort project 184632, text returned by `https://techport.nasa.gov/api/projects/184632`. An NTRS record is at `https://ntrs.nasa.gov/citations/<id>`; a TechPort project is at `https://techport.nasa.gov/projects/<id>`.
- **Depth of reading.** Each report is marked **read** (the pages named were read), **searched** (full text extracted and searched by keyword, hits read in context, not read end to end) or **abstract** (NTRS abstract only).
- **TRL** is NASA's technology readiness level, 1 (idea) to 9 (flown and proven). TechPort gives three values: at project start, now, and planned at project end. They are self-reported by the projects.
- **Limits of this note.** It covers NASA-held documents only. It does not cover journals, ESA, JAXA, CNSA or industry sources. "Not found" always means "not found in NTRS or TechPort with the searches listed in section 7".

## 1. First 25 NTRS results for title "Moon Base"

Query: `title=Moon Base`, best-match order, first 25 of 4,764 results. The NTRS web page did not render its result list in the browser (it showed only the filter counts and "1 – 25 of 4764"), so the list below is from the search API that the web page itself calls (`POST /api/citations/search` with `{"title":"Moon Base","page":{"from":0,"size":25}}`). The `GET` form of the API returned the same 25 records in the same order.

| # | NTRS ID | Year | Type, centre | Title | One line |
|---|---|---|---|---|---|
| 1 | 20260009536 | 2026 | Presentation, HQ | Building the Moon Base | Lunar Surface Innovation Consortium talk, 14 Oct 2026, by the Moon Base chief architect. The 208 MB file is almost all images; the extractable text gives the Phase One goals and the list of Moon Base programme offices (including a "Mission & Systems Interoperability Office" and a "Surface Mobility Office"). |
| 2 | 19940004536 | 1989 | Conference paper | Moon base reactor system | Student design of a 20 MW(e) liquid-metal fast breeder reactor for a lunar research facility, 12 to 15 year life. |
| 3 | 20260006979 | 2026 | Presentation, JSC | Moon Base Surface Robotics | Space Robotics Workshop talk, 5 Aug 2026. Three phases, rover speeds, logistics rover masses. Used heavily below. |
| 4 | 20210008856 | 2018 | Preprint, JPL | Principles for a Practical Moon Base | Policy and architecture essay. No file to download. |
| 5 | 20210007005 | 2018 | Presentation, JPL | Principles for a Practical Moon Base | Slides for item 4. Abstract field says "UNKNOWN". No file. |
| 6 | 19770068171 | 1977 | Reprint | Where do we locate the moon base | Argues for the polar regions: continuous sunlight next to cold traps. |
| 7 | 19910025522 | 1990 | Conference paper, JPL | Lunar Observer - Scouting for a moon base | Proposed 1996 orbiter to collect the data needed to choose a base site. |
| 8 | 20260009538 | 2026 | Presentation, HQ | Utility and Infrastructure for the Moon Base | LSIC talk, 14 Oct 2026. Power, communications and data "grids"; relay capacity; 5G plus Wi-Fi baseline. Used below. |
| 9 | 20260007150 | 2026 | Presentation, KSC | Moon Base Transportation - Deliveries to the Lunar Surface | Deep Space Logistics concept for a single-launch lander that delivers a payload of more than 4,000 kg. |
| 10 | 20230012024 | 2023 | Presentation, SSC | Autonomy Technologies for Systems of a Moon Base | LSIC autonomy workshop talk on trustworthy autonomy for many interacting systems (abstract only). |
| 11 | 20260005172 | 2026 | Abstract, KSC | Moon Base Transportation - Deliveries to the Lunar Surface | Two-page abstract of item 9. |
| 12 | 19910073664 | 1976 | Conference paper | The moon base power satellite: A preliminary analysis | MIT study. No abstract in the record. |
| 13 | 20260008800 | 2026 | Poster, JSC | Moon Base Lunar Surface Operations Induced Environments and Integration | How the programme will manage contamination, plume products and lofted dust. |
| 14 | 19900048386 | 1990 | Reprint | Degradation of the lunar vacuum by a moon base | Exhaust and habitat leakage from a 20-person base compared with the natural lunar vacuum. |
| 15 | 20160011115 | 2016 | Presentation, GSFC | X-Ray Computed Tomography of Tranquility Base Moon Rock | Not relevant (matched the words "Base" and "Moon"). |
| 16 | 20210020956 | 2021 | Conference paper, JSC | Common Habitat Base Camp for Moon and Mars Surface Operations | Habitat built from an SLS oxygen tank. |
| 17 | 19860045391 | 1985 | Proceedings | Geochemical and petrological sampling and studies at the first moon base | Sampling strategy. |
| 18 | 20260006358 | 2026 | Poster, MSFC | Laser Welds Contaminated With Lunar Regolith for Infrastructure on Artemis Moon Base | Effect of dust on aluminium laser welds. |
| 19 | 19930004785 | 1992 | Conference paper | Resources for a lunar base: Rocks, minerals, and soil of the Moon | Review of regolith as raw material. |
| 20 | 19930008249 | 1992 | Conference paper | A search for intact lava tubes on the Moon | 67 tube candidates in 20 rilles on the near side. |
| 21 | 19930057457 | 1992 | Conference paper | Towards a Mars base - Critical steps for life support on the moon and beyond | Life-support planning. |
| 22 | 20190027610 | 2019 | Conference paper, ARC | Moon Base Life Support Design Depends on Launch Cost, Crew Size, and Mission Duration | Storage versus recycling trade. |
| 23 | 19850010584 | 1984 | Book chapter | Moon | USGS geology chapter. |
| 24 | 20060042242 | 1994 | Preprint, JPL | Moon | Encyclopaedia entry. |
| 25 | 20060056385 | 2006 | Preprint, JSC | Food and Nutrition for the Moon Base | Lessons from 45 years of space food. |

Seven of the 25 are from 2026 and use "Moon Base" as the programme name. The rest match the words only.

**Moon Base phases, from item 3** `[NTRS 20260006979, slide 5]`: Phase 1 "Build, Test, Learn", now to 2029 (first crewed mission); Phase 2 "Establish Early Infrastructure", 2029 to 2032 (semi-annual crewed missions); Phase 3 "Sustained Human Presence", 2032 and beyond (continuous crew presence). The same slide lists three rows of three numbers: launches 25, 27, 29; landings 21, 24, 28; cargo to surface ~4,000 kg, ~60,000 kg, ~150,000 kg. I read these as Phase 1, 2, 3 from the order of the text in the file. The slide image itself was not rendered, so the pairing of numbers to phases should be checked by eye before it is quoted.

## 2. Best reports by topic

### 2.1 Surface logistics, cargo offloading and transfer

**Search result in one sentence:** NTRS has no report on how cargo is physically taken off a lander and moved, with times or rates. `q=lunar surface cargo offloading`, `lunar cargo offloading` (1 unrelated hit), `lunar payload offload` and `lunar cargo transfer handling lander offload` returned 0 relevant records. What exists is a requirements document, a concept of operations, programme slides and component tests.

**(a) Human-class Delivery Lander to Cargo interface requirements, HLS-IRD-010 Rev C** — NTRS 20260007769, released 29 April 2026, NASA MSFC (HLS Program). **Read** pages 1 and 7 to 15 of 24.
- What it is: the bounding interface between the large cargo lander and whatever it carries.
- Numbers:
  - Cargo mass at most 15 t including adapters (HDL-CP-033) `[NTRS 20260007769, p11]`.
  - Cargo envelope either 6.35 m diameter × 8.8 m high, or 4.57 m diameter × 7.8 m high (HDL-CP-032) `[p11]`.
  - Cargo centre of mass 0 to 4.5 m above the interface plane and within ±0.25 m of the centreline (HDL-CP-056) `[p11]`.
  - "The HDL shall be capable of transferring Offloaded Cargo to the lunar surface" (HDL-CP-021); the lander "may perform actions that enable offloading, e.g., crane or hoist"; the cargo "may perform actions that enable offloading, e.g., driving down a ramp" (HDL-CP-022) `[p10–11]`.
  - Lander gives cargo at least 2 kW of continuous power, a data link and 2 kW of heat rejection from launch until at least 48 hours after the lander is ready for the cargo's post-offloading checkout (HDL-CP-040, -052, -060) `[p12–15]`.
  - Transit from launch to touchdown no more than 210 days (HDL-CP-023) `[p11]`.
  - Cargo that stays on the lander: stable for a loaded mass up to 22 t (HDL-CP-037) `[p12]`.
  - Data link "may be via hardline, RF communication (low-rate and/or high-rate), Wi-Fi, and/or other" `[p14]`; IP is assumed where delay is "under 5 sec" `[p15]`.
  - "NASA is responsible for determining landing zone for each mission" `[p11]`.
- Limits stated: the physical interface plane and all cargo-specific details are deferred to a "unique ICD" per cargo `[p8]`. No offloading time, no crane capacity, no distance from lander to set-down point.
- Note: the page footer says "It is not approved for public release", but the title page says release is through the NASA STI process, and the file is served by public NTRS. Treat the citation as public; quote sparingly.

**(b) EHP Integrated Concept of Operations** — NTRS 20260000972, NASA/TM, March 2026, The Aerospace Corporation for NASA JSC. **Searched** (Word file of about 330,000 characters; it has no page numbers, so I cite section names).
- What it is: how suits, the Lunar Terrain Vehicle (LTV) and the Pressurized Rover (PR) are to be used together, by design reference mission (DRM).
- Statements on cargo (section "DRM 6 Logistics Transfer Operations (LTO)" and nearby):
  - "Landers are expected to offload cargo."
  - "Rovers are not required to perform self-loading or offloading. There is no expectation that either LTV or PR load/unload payloads or cargo from the other."
  - "Cargo transfer to PR will be conducted via crew hand carry only. Neither telerobotic resupply, nor surface docking resupply methods are supported by PR."
  - "Once cargo is offloaded from the landers (lander function) it is transferred to either the PR or LTV manually by crew."
  - "The PR will stow and transport at least 14 days of cargo"; "Each supply event will require at least one full EVA."
  - The cargo lander supplies services to the PR "for 48 hours after offloading".
- Limits stated: the document carries open "TBD/TBR/FWD" items; power exchange between the PR and future elements is "still being understood".

**(c) Moon Base Surface Robotics** — NTRS 20260006979, 5 Aug 2026, NASA JSC (Moon Base Surface Mobility Office). **Read** all 22 slides (text only).
- Phase 2 (2029 to 2032): "Initial logistics rover(s) to transport up to ~2,000kg (cargo+carrier) on surface"; palletised unpressurised cargo "transferred by EVA"; "Gross manipulation – rover handles/moves integrated pallet rather than individual cargo items"; fine manipulation demonstration of "~100kg cargo/payload" `[slide 14]`.
- Phase 3 (2032 on): "End-to-end logistics services ... (primarily robotic)"; pressurised cargo modules of "~4,000 kg" attached to the habitat for shirt-sleeve transfer `[slide 18]`; "'Heavy' (>5,000kg) mobility & handling" and surface mating `[slide 19]`; cargo return to Earth "up to 500 kg" `[slide 20]`.
- Limits: slides, labelled notional in places; no rates or times.

**(d) Lunar Logistics Drivers and Needs** — NTRS 20230016304, 2023 Architecture Concept Review white paper (NTRS date 16 Feb 2024), NASA HQ. **Read** in full (3 pages).
- Numbers: packaging, bags, tanks and pressurised carriers add "between 75 percent and 150 percent of the base logistics item mass" `[p3]`. For an open-loop life support example, water and gases are "about half" of the logistics mass, and crew consumables and EVA support "each represent about 20 percent" `[p2]`.
- Limits stated: an estimating process, "does not dictate requirements"; carrier mass "depends heavily on the design".

**(e) Moon to Mars Architecture Definition Document, ESDMD-001 Rev B** — NTRS 20240015571 (NTRS date 1 April 2025), NASA HQ. **Searched** (465 pages).
- Function names give the scale NASA plans by segment: "Unload a limited amount of cargo (100s of kg) on the lunar surface" (FN-M-401 L) and "Unload a moderate amount of cargo (1000s of kg)" (FN-M-402 L) `[NTRS 20240015571, p118]`; "Reposition a limited amount of cargo (100s of kg) in the south pole region" (FN-M-501 L) `[p145]`; "Reposition a moderate amount of cargo (1000s of kg) at the south pole region" `[p131]`.

**(f) Moon Base Transportation – Deliveries to the Lunar Surface** — NTRS 20260005172 (abstract) and 20260007150 (slides), Aug 2026, Aegis Aerospace and Astrion for NASA KSC Deep Space Logistics. **Read** abstract in full and slides 1 to 15 of 28.
- Numbers: payload "in excess of 4000 kg" to a precision landing; launch vehicle "in excess of 40,000 kg to orbit"; total ΔV "on the order of 6 km/s" beyond a 200 km orbit `[NTRS 20260005172, p1]`; payload "~5.5m ∅ x 6.6m" `[NTRS 20260007150, slide 14]`.
- Limit that matters to us: ground-rule "No other assets in landing site (so far)" `[slide 7]`. The study stops at touchdown.

**(g) Component-level work.**
- Robotic Interface Best Practices and Lessons Learned for Surface Operations — NTRS 20260001900, NASA/SP, March 2026, JSC. **Searched.** Guidance, not requirements. Its reference list names the documents a surface robot is expected to meet, including "M2M-43025 Baseline Lunar Surface Command and Control Interoperability (LuCCI) Project Interoperability Requirements" and the International External Robotic Interface Interoperability Standards `[NTRS 20260001900, p10–11]`.
- Interface Agnostic Robotic Grasping — NTRS 20260009856, Nov 2026, JSC and METECS. **Searched.** Compliant gripper for cargo carriers and power connectors. Performance thresholds: lateral load 36 N (goal 67 N), axial 27 N (goal 49 N), torque 1.2 N·m (goal 2.3 N·m) `[p3, Table I]`; about 100 N needed to mate the test connector `[p2]`. Limit: goals not met for axial load in one grasp orientation or for torque on the 50 mm article `[p5]`.
- NESC Lunar Rover Design Concepts Assessments — NTRS 20240014203, Nov 2024. **Read** pages 9 to 12. The lander mass target is "approximately 12 mt total for the rover, lander adapter, offloading device, logistics, utilization, and program reserves", with a 5 mt target for the rover `[p12]`.
- Autonomous Cargo Management and Distribution for Surface Logistics — NTRS 20230009414, 2023, University of Michigan student team. **Read** pages 1 to 8. Despite the title it is a stowage robot for the Gateway logistics module (5 tonnes in a 3.2 m × 6 m capsule, RFID tracking) `[p4]`. Not surface cargo handling.
- Found, not opened: 20230009418 (Logistics Transfer on the Lunar Surface, X-Hab 2023 student report); 20240007119 and 20240001448 (trajectory tracking for the LSMS cable-driven crane, LaRC, 2024).

### 2.2 Surface mobility, LTV autonomy, multi-rover coordination, teleoperation with delay

**(a) LTV Remote Teleoperation Studies Under Four Lunar Communication Latencies** — NTRS 20240001217, NASA/TM, January 2024, Aerospace Corporation and NASA JSC (conference version: 20240011392). **Read** executive summary, assumptions, results table.
- What was done: operators drove a simulated government-reference LTV on simulated south-pole terrain with one mast camera. Eight operators at 0 s and 4 s delay (April 2023); a second study at 6 s and 8 s (August 2023).
- Numbers `[NTRS 20240001217, p10 and p54, Table 20]`:

| Communication delay (as named in the report) | Average speed | Time to cover 6 km | 8 km | 20 km |
|---|---|---|---|---|
| 0 s | 3.24 km/h | 1:51:07 | 2:28:09 | 6:10:22 |
| 4 s | 2.56 km/h | 2:20:38 | 3:07:30 | 7:48:45 |
| 6 s | 2.03 km/h | 2:57:20 | 3:56:27 | 9:51:08 |
| 8 s | 1.76 km/h | 3:24:33 | 4:32:44 | 11:21:49 |

  - Requirements tested against: LTV-SYS-071, 6 km (threshold) or 8 km (goal) in 24 hours when driven remotely; LTV-SYS-029, range of at least 20 km without recharge `[p13]`.
  - Simulated vehicle could reach 12 km/h and ±20° slopes `[p17]`.
  - Operators settled on a cruise of about 1 to 1.5 km/h; estimated 20 to 100 hours of training to be about 60 % proficient `[p11]`.
- Limits stated: "continuous high-bandwidth communication" assumed; no time pressure; no autonomous hazard detection in the simulation `[p13]`; a "first-look" answer `[p11]`. One vehicle, one operator. No traffic.

**(b) EHP Integrated ConOps** — NTRS 20260000972 (see 2.1b). **Searched.**
- Uncrewed driving: the vehicle "will navigate in a manner that ensures vehicle safety by avoiding both perceived hazards as well as pre-established keep-out zones ... If the vehicle cannot find a safe path to the waypoint, or reactive safety checks exceed limits, it will stop and wait for ground or remote operator intervention" (uncrewed LTV operations section).
- Behaviours the vehicle must start by itself include "Vehicle Safing in the Event of Unexpected Loss of Communications" and "Hazard Detection and Response (including Collision Avoidance)" (autonomy section).
- "If the LTV loses communication with Earth, it is required to execute all critical functions without communication with Earth" (DRM 5 contingencies).
- Two rovers working together: "flight rules will govern separation distances and/or times required to be maintained between cooperatively operating vehicles" (LTV-PR cooperative operations). No value is given.
- LTV navigation: "10-m 3-D-RSS absolute position and 5-deg absolute heading accuracies (e.g., using LANS augmented with optical nav/IMU, pending vendor solutions)"; the crew's stand-alone navigation aid is "150-m/10-deg" (DRM 5 and DRM 3 contingency sections).
- Range rules: unpressurised rover stays within about 10 km of the lander, a 5-hour walk at 2 km/h; the LTV drives a path up to 1.3 times the straight-line distance without recharge; it runs for an 8-hour EVA, parks to recharge during crew sleep, and "Hibernate[s] during lunar night or extended shadowing events".
- Before autonomous driving is checked out, a remotely driven PR may move at "approximately 1 km/day".

**(c) Moon Base Surface Robotics** — NTRS 20260006979. LTV: slopes up to ±20°, survives up to 150 hours in shadow, maximum speed 10 km/h; contracts to Astrolab and Lunar Outpost `[slide 8]`. Pressurized Rover (JAXA): two crew for up to 30 days, about 10-year life, slopes up to ±15°, maximum speed 3.5 km/h `[slide 13]`. Four "MoonFall" scouting drones, up to 50 km total travel each `[slide 9]`. VIPER "Scheduled for delivery in late 2027" on Blue Moon MK1 `[slide 10]`.

**(d) Multi-Agent Swarm State of the Art Report** — NTRS 20260005089, NASA/TP, June 2026, NASA Ames Intelligent Systems Division. **Read** pages 7, 16 to 18, 34, 39 and 40 of 61; **searched** the rest (pages 29 to 33 read as search hits).
- What it is: a survey of multi-agent systems that have flown, mostly satellites, to plan a lunar swarm.
- CADRE (three rovers and a base station): a central planner on a lead rover splits the unexplored area; each rover plans its own path; leader and "designated survivor" are elected in a decentralised way `[p29]`. Rovers talk "via mesh network radios with each other and a base station located on the lunar lander". Ground tests: "explore efficiency of 2.4 m2/m" and "explore rate of 0.08 m2/s" in a 15 m × 22.5 m area `[p34]`.
- CADRE had not flown when the report was written: "slated to fly in 2026" `[p29]`, "currently in its planning and ground-testing phases" `[p32]`. An older Ames talk places it on Intuitive Machines IM-3, bound for Reiner Gamma `[NTRS 20240012890, slide 14]`. Neither NTRS nor TechPort gave me a flight result.
- Starling (four CubeSats, launched July 2023) routed crosslink traffic with the open B.A.T.M.A.N. Advanced mesh protocol `[p18]`.
- Open problems stated: "no multi-agent fault recovery system has yet been demonstrated in flight" `[p34]`; "No flown mission has demonstrated decentralized or distributed fault management" `[p39]`; mesh networking still lacks "quality of service capabilities and interoperability", especially "in lunar environments where communications relays are sparse" `[p39]`; operations "do not scale to large swarms without overwhelming human operators" `[p40]`.

**(e) NESC Lunar Rover Design Concepts Assessments** — NTRS 20240014203. Concept drive ranges of "16 to 20 km per day", the low end uncrewed, "would be a tall order based on JPL's current Mars autonomy experience" `[p20]`. Draft requirement: "10-year, 10,000 km life" `[p14]`.

**(f) A Survey of Autonomous Navigation Techniques Applicable to Lunar Surface Exploration** — NTRS 20250000720, Jan 2025, JSC. **Searched.** A compass cannot be used on the Moon; heading comes from an inertial unit that drifts and must be re-aligned on stars or the Sun `[p3]`. Apollo rover requirement: bearing to the lander ±6°, range ±600 m, distance travelled ±2 % `[p4]`. VIPER "enters contingency mode if this communication is ever lost" `[p9]`.

**(g) Abstract only.** South Pole Lunar Lighting Studies for Driving (20240011393, JSC, 2025): the Sun is 1 to 2° above the horizon at the south pole against about 8 to 50° for Apollo. Uncrewed Lunar Surface Operations and Support Activities (20220004927, KSC/LaRC, 2022; no file). A Method for Lunar Surface Autonomy Certification (20250010214, JSC, 2025). Lunar Rover Localization Using Craters as Landmarks (20230007028, JPL, 2022; no file).

### 2.3 Surface traffic, landing zone separation, plume ejecta

**Search result in one sentence:** I found no NASA document that gives a keep-out distance in metres around a landing, and none that sets rules for vehicles sharing a route. `q=lunar surface traffic` returns one record, the Lunar Surface Data Book, and it matches on the word "trafficability".

**(a) Moon to Mars Lunar Surface Data Book, M2M-30044 Baseline** — NTRS 20250002845, 18 March 2025, NASA JSC. **Read** pages 41 to 44 and 49 to 51 of 93.
- Plume: ejected particles "can be accelerated to a significant fraction of the plume gas velocity"; the smallest "may exceed the lunar gravitational escape velocity" and "can theoretically reach arbitrary locations on the lunar surface" `[p42]`.
- All predictions "are anchored to estimates of Apollo Lunar Module erosion", which "range from 2 to 26 mT" `[p42]`.
- Operational advice only: "Assets may want to take advantage of local topographic features to block particles"; "Mobile assets may choose to relocate during later vehicle landing or ascent to minimize risk exposure" `[p42]`. "In the absence of surface infrastructure such as landing pads or berms ... detailed analyses must be conducted ... for each vehicle, mission, and landing site" `[p41]`.
- Repeated use of a path: "A discussion of when, and in what conditions it is or is not advantageous, to travel the same path or land at the same location repeatedly will be added in a later revision. <TBD-30044-003>" `[p44]`.
- Driving: the Apollo 15 rover "noted about 10% slippage during transit"; lost fenders on Apollo 16 and 17 "showered" the crew with dust `[p44]`.
- Example traverses: "Short Flat", less than 50 m elevation change over 1.3 km; "Long Gentle", 46.6 km with slopes under 20°; "Long Challenging", 47.8 km with slopes over 20° `[p50]`. Traverse design should start from elevation models of 1 to 5 m per pixel `[p51]`.
- Limits stated: plume analyses "are limited by current modeling capabilities, natural environments knowledge gaps, and vehicle performance variability" `[p41–42]`. Section 7.1 (exploration sites) is "Reserved" `[p49]`.

**(b) Plume-Surface Interaction Ejecta Speeds and Kinetic Energy Estimates from the Human-Class Lunar Lander Ground Test** — NTRS 20260004351, extended abstract for a January 2027 meeting, NASA KSC and Astrion. **Read** pages 1 to 3 of 6.
- What was done: a 94 GHz Doppler radar, a laser dust monitor and an ejecta catcher were installed in the 60-ft vacuum sphere at NASA Langley for the HLS risk-reduction test. Plate-only runs on 10 and 11 February 2026 are shown `[p3]`.
- Statements: ejecta "redistribute surface material over tens to thousands of meters"; "To date, there have been no direct measurements to characterize PSI ejecta particles in situ on the lunar or Martian surface"; the stated purpose is "determining minimum safe distances for surface systems" `[p1]`.
- Limits: no ejecta speed is reported in this abstract; "The full paper will discuss the full test campaign results".

**(c) SCALPSS Payload Overview** — NTRS 20260000603, 27 Jan 2026, NASA LaRC. **Read** all 17 slides.
- Stereo cameras under a lander measure the crater its engines dig. SCALPSS 1.0 flew on IM-1 (four cameras; three returned images, which "were overexposed and partially obscured by dust") `[slide 15]`. SCALPSS 1.1 flew on Firefly Blue Ghost Mission 1 (six cameras, "8 plume surface interactions", "3 m primary cratering region") `[slide 7]`. SCALPSS 2.0 is planned for Blue Ghost Mission 4 and adds ejecta-sheet shape and particle motion `[slide 17]`.
- Limits: the slides give no erosion or velocity result.

**(d) Other evidence that the numbers are missing.**
- Architecture-Driven Data Gaps — NTRS 20250010951, Dec 2025 white paper. Lists as an open data need "DN-017 L In situ measurement of particle velocity during lunar plume surface interaction" `[p3]`.
- Mapping Lunar Lander Plume Ejecta Trajectories to Lunar Surface Elevations — NTRS 20220005413, April 2022, KSC. **Read** (13 slides). Ballistic ejecta paths matched to terrain profiles to draw "ejecta rings" around a landing site `[slide 12]`. "Risk assessments require knowledge of ejecta velocities, but no direct measures yet" `[slide 13]`.
- Communications and Navigation Needs white paper — NTRS 20250010953. "Specific factors affecting separation include lunar blast ejecta from landing vehicles, long shadows that could impair solar array systems" `[p4]`.
- ADD Rev B — use case UC-U-802 L "Reduction of blast ejecta to limit the migration of ejecta across the lunar surface" `[NTRS 20240015571, p375]`.
- EHP ConOps — a crew landing site "must be situated outside any blast zone that could impact the ISH and, crucially, must be within a 10-kilometer walk-back range" (initial surface habitat section). No blast-zone radius is given.
- Moon Base induced environments poster — NTRS 20260008800: capability "in-progress" for "lunar dust (regolith) erosion & deposition effects from ... descent, landing and ascent".
- Landing pads: Large Vehicle Lunar Landing Surface Interaction (NTRS 20210012836, 2021, KSC; 3-page abstract, read) tested pad materials under a sub-scale methane engine on 1 m² coupons. An Integrated Architecture Study for Autonomous Lunar Construction (NTRS 20240004101, 2024, MSFC; searched) sizes a demonstration pad at "25-foot diameter" and "2-4" thick" `[p5]`.

### 2.4 Surface communications, LunaNet, navigation and time

**(a) Communications and Navigation Needs for the Foundational Exploration Segment** — NTRS 20250010953, 2025 Architecture Concept Review white paper, 12 Dec 2025, NASA HQ. **Read** in full (8 pages).
- Positioning: the architecture "needs to offer a real-time absolute accuracy of 25-50 meters"; NASA "has procured systems to realize 10-meter or better accuracy" `[p4]`. Tighter needs are expected for "multiple systems performing cooperative activities in close proximity" `[p4]`.
- Standards: "On the lunar surface, NASA plans to use Third Generation Partnership Project (3GPP) cellular and 802.11 Wi-Fi standards"; the frequency plan gives "C- and S-band connections for lunar surface wireless networking" `[p2]`.
- Surface elements (landers, rovers, habitats) act as hubs; the LTV and PR are both users and hubs `[p2]`.
- Limits: the demand charts are "notional" and carry no values.

**(b) Utility and Infrastructure for the Moon Base** — NTRS 20260009538, 14 Oct 2026. **Read** all 8 slides.
- "The current baseline for surface communications utilizes a combination of 5G and Wi-Fi"; in the first stage there is a "Single infrastructure asset", wireless links to rovers, and "Contingency RF comm for each rover" `[slide 6]`.
- Relay: the lunar relay service "Utilizes five relays, capable of 150 Mbps of total throughput"; added providers target ">500 Mbps"; optical links for ">1 Gbps" are "targeted ... in late Phase 3"; a new ground segment uses "six 20m dishes" `[slide 5]`.
- Objective: "continuous high-accuracy PNT services within the Moon Base service area" `[slide 2]`. No accuracy value.

**(c) Envisioned Lunar Surface Communications Using 3GPP Cellular and Wi-Fi Technologies** — NTRS 20250001947, SpaceOps, May 2025, NASA HQ/JSC/GRC and Nokia Bell Labs. **Read** in full (6 pages).
- First lunar 4G/LTE system (lander "network in a box" plus a rover modem) planned on Intuitive Machines IM-2: links at "200-300m" and "up to 2km" from the lander `[p3]`.
- Artemis III suit demonstration: threshold 720p video at "2 km or max planned EVA distance", reach goals 2.5, 3 and 4 km `[p4, Table 1]`.
- Baseline suit Wi-Fi reaches "100-300m at most" `[p3]`. The legacy UHF suit radio gives time slots to "only five users" and needs no central hub; a 3GPP system must keep that ability to link suit to suit with no base station in view `[p5]`.
- Limit stated: "When the HLS leaves, however, so does the network" `[p5]`. The paper was written before IM-2 flew and reports no flight result.

**(d) Future Lunar Surface Network Study, final report** — NTRS 20240003815, Feb 2024, Nokia for NASA GRC. **Searched** (134 pages).
- Recommended: a network in a box on both the lander and the LTV, radios in the suits, minimum releases "Rel.12 for LTE, Rel.15 for 5G and Rel.17 for 5G SideLink" `[p9]`. If a suit loses the base station, "relay comms is enabled via the 3GPP SideLink"; if both lose it, suit-to-suit SideLink `[p16]`.
- Traffic: each helmet camera "3-12Mbps"; per suit uplink about 13 Mbps (one camera) or 26 Mbps (two); lander-to-LTV uplink about 22 Mbps; downlink under 1 Mbps `[p24]`. The network is "highly uplink demanding" `[p29]`.
- Limit: scoped to two astronauts and one rover; scaling "would need" network planning `[p9]`.

**(e) HLS Sustaining Phase RF Communications ConOps** — NTRS 20250003508, March 2025, NASA MSFC. **Searched** (74 pages).
- Surface: a "5 GHz 802.11ac Wi-Fi ad-hoc mesh network" between lander, portable access point and cameras `[p14]`; rovers may be up to 10 km from the lander and "Communications over these distances could involve the use of repeaters" `[p17]`.
- Outages: uncrewed landers operate under ground control "and/or a combination of automation and/or autonomy", and "the design of operational scenarios must consider communications latency and communications coverage" `[p15]`. No behaviour is specified.

**(f) Lunar LTE Studies DRATS 2022 Report** — NTRS 20230014072, NASA/TM, Oct 2023, NASA GRC. **Searched** (26 pages). Field propagation test on lava terrain near Flagstaff: 913 MHz, 30 dBm, 20 MHz OFDM, 6 Mbps `[p13, Table II]`; 10 m base mast, 2 m mobile antenna `[p10]`. Finding: multipath "likely had a greater influence than predicted" and loss-of-signal events occurred `[p17]`. Limit: an Earth analogue with unmeasured soil moisture.

**(g) LunaNet Interoperability Specification, version 5 draft** — NTRS 20230012811, 31 Aug 2023, NASA GSFC with ESA. **Searched** (97 pages).
- Navigation signal (Augmented Forward Signal): band 2483.5 to 2500 MHz; a service needs at least four provider nodes `[NTRS 20230013211, section on LANS; Word file, no pages]`; carrier 2492.028 MHz `[same]`.
- Time: "This common lunar reference time will be described in detail in Lunar Time System Standard (LNIS-TBD-3012)" `[NTRS 20230012811, p35]`. The reference-system and time standard is listed as "(TBD)" `[p15]`.
- Surface wireless: "LS3 - Short-to-medium range wireless network with mobility and roaming utilizing 3GPP rel. 16 (and higher) (LTE and 5G TBD)", frequency range "TBD" `[p12]`.
- Messages: the document for messaging services is "needed" (LNIS-TBD-3007) `[p10]`; alert content is "still TBD" `[p11]`.
- Limit: this is the draft held on NTRS. A later "Version 5 baseline" (Feb 2025) is cited by `[NTRS 20250010953, p8]` at a nasa.gov address; I did not open it, so the TBD items above may since have been closed.

**(h) Interoperability projects and standards.**
- **Lunar Command and Control Interoperability (LuCCI) Project Overview** — NTRS 20240003016, 29 Feb 2024, NASA JSC. **Read** all 10 slides. Objective: "Define, prototype, integrate, and evaluate an interoperable lunar command, control, data, and software reference architecture" and "Publish an interoperability specification" `[slide 2]`. Scope includes "Data Exchange and Formats ... commands, telemetry, Caution & Warning, voice, video" and a bridge between the cFS flight software and Space ROS `[slide 5]`. Its own gap table says the robotic interface standard is "HW only, no SW interop, no ROS", the communication standard has "No NTP or PTP", and for lunar surface systems is "in work" `[slide 9]`. Its notional data-exchange matrix has rows for rovers and for "Robotic Systems (cranes, loaders, etc.)" and is marked "Notional, not baseline" `[slide 10]`.
- A baselined LuCCI requirements document exists: "M2M-43025 Baseline" is cited in `[NTRS 20260001900, p11]`. I did not find it on NTRS.
- Interoperability Management on the Lunar Surface — NTRS 20240010829, Aug 2024, NASA STMD. **Read** slides 1 to 6. Standards are managed in two places: the Moon2Mars Interoperability Working Group for government and partner assets, and the LOGIC consortium (run from JHU APL) "for purely commercial use cases" `[slide 2]`.
- International Communication System Interoperability Standards (ICSIS) — NTRS 20240016079, April 2024. **Searched.** Lists Wi-Fi 802.11n/ac/ax/ah and CCSDS 883.0-B-1 "High Data Rate 3GPP and WI-FI Local Area Communications" among its standards.

**(i) Relay and navigation hardware.**
- LCRNS Reference Constellation 3.1 — NTRS 20250002698, April 2025, NASA GSFC. **Read** in full. Five satellites in elliptical lunar frozen orbits, semi-major axis about 11,305 to 11,326 km, eccentricity 0.691982, period "approximately 30 hours", epoch 1 March 2027. "This reference design is not final; the final design choice belongs to Intuitive Machines".
- Lunar Node-1: Initial Flight Results — NTRS 20240012274, Sept 2024, NASA MSFC. **Searched.** S-band navigation beacon on the IM-1 lander. From the surface it ran two passes, on 27 and 28 February (2024), "limited to about 15 minutes each", "a minimum level of success". Radio output 30 dBm.
- Abstract only: Lunar Surface Network Relay Terminal (20230013361, GRC, 2023), four designs of a surface relay for 3GPP and Wi-Fi; Lunar Surface Propagation Modeling (20260008961, GRC, Oct 2026), which says 3GPP performance "under lunar surface propagation conditions remains insufficiently understood"; Need for Portable EVA Navigation Solutions (20260002205, JSC, April 2026), early missions "will rely on traditional orienteering methods supported by tools such as a sun compass".

**(j) Lunar time.** `q=Coordinated Lunar Time` returned two unrelated records. NTRS has no report on a lunar time scale that I could find. The ADD lists the function "Provide a coordinated lunar time scale" (FN-C-205 L) `[NTRS 20240015571, p156]` and requires time "traceable to Earth's Coordinated Universal Time" `[p22]`. Work in progress is on TechPort only (section 3: projects 184927 and 186257).

### 2.5 Dust and mobility, lunar night, power for mobile assets

- **Surviving Night at the Lunar South Pole: Radioisotope Power Systems for a Crewed Rover** — NTRS 20230008341, Dec 2022, NASA JSC. **Searched** (17 pages). An early LTV proposal of 500 kg total mass "found that >400 kg of battery mass was required to survive the night" `[p3]`. Night-survival case: 125 hours of continuous darkness `[p8]`; heat deficit 204 W thermal; battery energy needed 26.29 kWh without radioisotope heaters and 17.44 kWh with them `[p14]`. During night the vehicle "would enter a hibernation mode and be immobile and unusable" `[p15]`. Limit stated: mass estimates rest on "engineering judgement" `[p15]`; analyses cover 85 to 125 hours, not the 354-hour night at the equator `[p15]`.
- **Enabling Universal Access to Power on the Lunar Surface** — NTRS 20240008802, Oct 2024, NASA GRC. **Searched.** Elements within 100 m can share power at 120 V DC under the international power standard; beyond 100 m the voltage must rise `[p2–3]`. A universal converter handles 10 kW (12 kW peak) `[p2]`. Transmission distance "up to 10 km during early Artemis missions" `[p1]`.
- **Lunar Laser Power Beaming Case Studies** — NTRS 20250009526, Nov 2025, NASA GRC. **Read** (1 page). Short-range demonstration "between TRL 4 and TRL 5"; longer ranges "roughly TRL 4".
- **Orbital Power Beaming (OPAL)** — NTRS 20250003718, April 2025, NASA LaRC. **Read** (1 page). Concept study; clients need "between tens and hundreds of watts". No performance numbers.
- **A Warm Garage for a Lunar Rover** — NTRS 20220017611, Dec 2022, University of Texas at El Paso with NESC. **Read** (poster). A 12.5 kg titanium-boron charge buried in 1,000 kg of regolith; after 14.5 days the core had lost 31 % of its heat at a regolith conductivity of 0.001 W/(m·K) and 77 % at 0.01 W/(m·K). Model only.
- Dust: the NASA Dust Mitigation Technology Roadmap Rev B slides (NTRS 20260002822, April 2026) are a two-page pointer with no data. Lunar Dust Mitigation: A Guide and Reference (NTRS 20220018746, GRC, 2023) was read as abstract only. The dust facts used in this note are from the Data Book `[NTRS 20250002845, p44]` (see 2.3a).

### 2.6 Regolith excavation and haul

- **ISRU Pilot Excavator (IPEx) TRL 5 Design Overview** — NTRS 20240008162, July 2024, NASA KSC. **Searched** (39 pages). A 30 kg-class excavator. Reference mission: excavate "up to 10,000 kg of regolith, at a rate of 42 kg/hr, and covering a total distance of 70 km ... over 11 days" `[p2]`; nominal driving speed 30 cm/s, rocks up to 7.5 cm, slopes up to 15° `[p5]`; up to 30 kg per dig cycle, minimum 15 kg `[p15]`. The driving rate "is significantly higher than what has been accomplished by previous planetary rovers" `[p5]`. Limit stated: the mission is "currently unmanifested" `[p2]`.
- **IPEx – Development of Autonomous Excavation Algorithms** — NTRS 20220005125, 2022, NASA KSC. **Read** (2 pages). "Due to bandwidth and latency constraints teleoperation will be kept to a minimum, with operators periodically confirming and verifying the excavator's high-level tasks". Software is built as ROS 2 nodes. Tested on a prototype in a simulant bin.
- **An Integrated Architecture Study for Autonomous Lunar Construction** — NTRS 20240004101, April 2024, NASA MSFC. **Searched.** Rovers "haul the regolith via trailers to the construction area" `[p2]`; local navigation from four "harpoon" beacons at the corners of the site `[p2, p5]`. A pre-Phase A study with an Earth field demonstration.
- No report on haul roads or on the logistics of many excavators was found (`q=lunar ISRU haul`, `regolith excavation haul`: no relevant hits).

## 3. TechPort projects

All values are as returned by the TechPort API on 2026-12-04. TRL is start / now / planned end; "–" means the field was empty. "Measurable target" quotes the project text; "none stated" means the page gives no number.

| Project | ID | Lead | TRL | Dates, status | Measurable target on the page |
|---|---|---|---|---|---|
| HI-RATE, High-speed Intelligent Robust Autonomous Terrain Exploration | 184632 | NASA Ames (with JPL, JSC) | 3 / 3 / 6 | 2025-03 to 2028-09, active | None stated. Aims to beat today's pace "measured in meters per hour" using rover lidar and new space computers; "long-range demonstration in representative proving grounds". |
| M-Coor, Lunar Surface Mobility Coordinator Software | 147001 | NASA Ames | 5 / 5 / 6 | 2023-07 to 2026-07, completed | None stated. Two software layers: path following, and per-wheel slip estimation and control. Matured for VIPER; delivered as off-the-shelf software. |
| CADRE, Cooperative Autonomous Distributed Robotic Exploration | 116324 | JPL | 3 / 6 / 6 | 2020-01 to 2026-09, completed | Map a "[20] meter x [20] meter area"; drive in line "with [1] meter spacing for a distance of [20] meters", radar measurement "every [0.2] meters"; re-elect a leader when the lead rover's autonomy is switched off. (Brackets are in the source.) |
| COLDArm | 116288 | JPL | 3 / 6 / 6 | 2019-10 to 2025-09, completed | Arm that works when "temperatures can drop below 100 Kelvin"; 4 degrees of freedom, about 6.5 ft long. |
| ISRU Pilot Excavator (IPEx) | 116320 | NASA KSC | 4 / 5 / 5 | 2020-10 to 2025-09, completed | "30 kg-class excavator"; excavate 10,000 kg; "traverse 100m between each digging and dumping operation"; full TRL 6 system "in FY27". |
| IPEx Bucket Drum Flow | 106738 | NASA KSC | 4 / 4 / 6 | 2021-09 to 2025-09, completed | Flight test on 4 Feb 2025: 6 scaled drums in "2 minutes of artificial lunar gravity". |
| Lunar Operations Coordination (LOC) to enable Lunar Traffic Management and Surface Exploration | 158486 | NASA Ames | 2 / 2 / 3 | 2024-10 to 2025-09, completed | None. "develop a framework for coordinating lunar operations; addressing a critical gap in current space governance". |
| Capability-Aware Planning and Control of Multi-Robot Teams for Resilient Lunar Cargo Transport | 186795 | Univ. of Southern California (with JPL) | 2 / – / 3 | 2026-09 to 2030-08, active | None. States that this capability "remains at a conceptual stage of maturity, or ... TRL 2". |
| HARMONY, heterogeneous multi-agent autonomy | 186786 | Univ. of Southern California (with JPL) | 2 / – / 3 | 2026-09 to 2030-08, active | None. Mixed teams ("a fast scout rover, a cargo carrier, and a support rover") for logistics "with minimal Earth tactical planning". |
| LunArmBench, benchmark for manipulation in lunar logistics | 186271 | NASA Ames | 1 / – / 3 | 2026-10 to 2027-09, active | None. Three task families: cable and connector mating; "logistics payload handling and staging"; payload placement. |
| Surface Sustainability and Logistics Analysis | 184654 | NASA KSC | 0 / 0 / 0 | 2025-09 to 2026-07, completed | Analysis task. Topics include "Prepared surfaces for enhanced mobility". |
| LSMS, Lightweight Surface Manipulation System | 116276 | NASA LaRC | 4 / 5 / 5 | 2020-10 to 2022-06, **cancelled** | Payload handling crane; none stated. |
| LANDO, autonomy for the LSMS crane | 154854 | NASA LaRC | 2 / 5 / 5 | 2021-10 to 2024-09, completed | LSMS-L35, "35-kg wrist lift capacity"; LSMS-L1000, "1000-kg wrist lift capacity ... sized for a Human Landing System". |
| Lunar Night Survival and Long-Range Communications for Distributed Robotics Assets | 184640 | NASA Ames (Astrobotic) | 4 / 8 / 9 | 2022-09 to 2027-03, active | CubeRover with a radioisotope heater and a long-range radio; "1 kilogram of payload capacity". |
| ALSTAR, Lunar Rover LiDAR | 184636 | NASA LaRC | 3 / 4 / 5 | 2025-04 to 2026-09, completed | Maps "up to 100 meters"; usable above 15 km/h and "even at 50 km/hr. (14 m/s)" with obstacles seen from more than 50 m at 1 s update; "less than 7 kg", "less than 50 W". |
| LunarNav, day/night rover localisation from craters | 116402 | JPL | 3 / 5 / 5 | 2020-10 to 2022-08, **cancelled** | "approximately 5 meters anywhere in sunlight and about 15 meters in permanently shadowed regions". |
| Lunar localization for rovers and EVAs using full scene panoramas | 105722 | NASA GSFC | 2 / 3 / 5 | 2021-10 to 2025-09, completed | None stated. |
| LTE Proximity Communications (Nokia) | 116365 | NASA JSC | 4 / 4 / 7 | 2021-05 to 2025-05, completed | None. Deploy 4G/LTE on an Intuitive Machines lander and rover and deliver "a post mission lunar propagation model". No result on the page. |
| Lunar 3GPP | 157455 | NASA GRC | 4 / 5 / 6 | 2019-06 to 2027-09, active | None. Supports Artemis III and IV 3GPP/Wi-Fi demonstrations and Artemis V requirements. |
| Maturation of Space-WiFi Network Subsystem | 157709 | NASA GSFC | 3 / 3 / 5 | 2024-10 to 2025-09, completed | None. Notes that 5 GHz Wi-Fi is "the only stated external wireless communications technology meant for use with HLS". |
| 5G Network Management for Lunar and Deep Space Communications | 186272 | NASA GRC | 2 / – / 3 | 2026-10 to 2027-09, active | None. |
| Lunar Position, Navigation, and Timing | 157470 | NASA GSFC | 4 / 5 / 6 | 2019-06 to 2030-09, active | None. "Lunar Navigation System" within LunaNet. |
| LunaNet Network Layer Services | 157472 | NASA GSFC | 4 / 5 / 8 | 2019-06 to 2025-09, completed | None. |
| Delay/Disruption Tolerant Networking | 105772 | NASA JSC | 6 / 7 / 9 | 2019-10 to 2031-12, active | None. |
| Cognitive routing for lunar delay-tolerant networks | 118269 | Univ. of Houston | 2 / 4 / 4 | 2022-01 to 2025-10, completed | None. |
| Lunar GNSS Receiver Experiment (LuGRE) | 157469 | NASA GSFC | 4 / 8 / 8 | 2019-06 to 2025-09, completed | "100% successful ... for cislunar and lunar surface ops". No accuracy on the page. |
| A Small Satellite Lunar Communications and Navigation System | 106832 | Univ. of Colorado Boulder | 3 / 6 / 6 | 2020-07 to 2024-06, completed | "30ns 1-sigma time transfer and better than 10m positioning accuracy". |
| Establishing a proto-LTC with Two-Way Satellite Time Transfer at the Moon | 184927 | not given | – / – / – | 2026-04 to 2027-09, active | A low-power clock ensemble on the surface to build a first lunar time scale and tie it to UTC; aims to close the timing gap "in the next 3-5 years". |
| Quantum two-way time transfer for LunaNet time-scale interoperability | 186257 | NASA GSFC | 2 / – / 3 | 2026-10 to 2027-09, active | Go/no-go feasibility study. |
| SCALPSS | 116401 | NASA LaRC | 6 / 7 / 7 | 2020-10 to 2028-03, active | None. Stereo imaging of plume effects under landers. |
| SCALPSS 2 | 184628 | NASA LaRC | 5 / 5 / 6 | 2025-05 to 2030-06, active | None. |
| Plume Surface Interaction (PSI) | 116277 | NASA MSFC | 2 / 6 / 6 | 2020-05 to 2022-09, completed | None. Modelling and ground tests. |
| PSI Ejecta Kinetic Energy Estimating Radar (PEKEER) | 182469 | not given (JHU APL listed) | 3 / 0 / 5 | 2025-10 to 2027-10, active | "94 GHz" radar for ejecta speed. |
| Dust Mitigation Demonstration (Electrodynamic Dust Shield) | 116411 | NASA KSC | 3 / 3 / 6 | 2020-10 to 2025-06, completed | None. Shield "will be demonstrated for the first time on the lunar surface". |
| Thermal Radiator with Electrodynamic Dust Shield | 183487 | NASA KSC | 4 / 4 / 5 | 2024-10 to 2027-09, active | None. |
| Electron Beam Dust Mitigation | 184151 | Space Dust Research & Technologies | 4 / 4 / 6 | 2025-06 to 2027-06, active | "cleaning efficacy up to 92%". |
| Ultra Fast Proximity Charging (wireless charging) | 116292 | listed as "CLPS Rovers" (Astrobotic, WiBotic, Bosch) | 4 / 5 / 6 | 2021-01 to 2025-03, completed | None. Magnetic-resonance charging base station and rover receiver. |
| LunaGrid-Lite, tethered power | 147018 | NASA GRC (Astrobotic) | 4 / 4 / 7 | 2023-07 to 2028-07, active | "(100m - 500 m), high power (1 kW)" over a cable; "first robotic unreeling of a 1 km cable". |
| TYMPO, tethered power and data | 116287 | JPL | 2 / 4 / 5 | 2021-03 to 2026-09, completed | ">90 %" efficiency, "100 W – 10 kW", tethers "< 10 km"; backup data link "10 Mb/s at 1 km". |
| Moonbeam, beamed lunar power | 118528 | Univ. of California Santa Barbara | 3 / 3 / 5 | 2021-05 to 2026-05, completed | Test options "1W-1kW"; rovers "over long ranges (>1km)"; long-term ">100km" and ">10kW". |
| High Efficiency Laser Power Beaming Receivers | 118529 | Rochester Institute of Technology | 2 / 2 / 3 | 2022-08 to 2026-07, completed | Best system efficiency today "23%, and most perform at less than 15%". |
| Orbital Power Beaming (OPAL study) | 158375 | NASA LaRC | 1 / 1 / 2 | 2024-10 to 2025-09, completed | None. |
| Vertical Solar Array Technology | 116305 | NASA LaRC | 3 / 6 / 5 | 2020-09 to 2024-12, completed | Masts "up to 20m"; follow-on "10kW" study for a flight demonstration "in the early 2030's". |

Notes on the table:
- **VIPER autonomy:** no TechPort project (outside the small-business programme) has "VIPER" in its title. The nearest is M-Coor (147001).
- **Lunar Surface Innovation Initiative:** it is not a project record. It appears inside project texts (for example 116411).
- **Odd TRL fields**, quoted as returned: Vertical Solar Array 3 / 6 / 5; LTE Proximity Communications "now" 4 although completed; PEKEER "now" 0.
- TechPort pages hold plans and summaries. None of the pages above reports a measured flight result with a number.

## 4. State of the art versus open problems

### (a) Many vehicles sharing routes and landing zones

**What exists.**
- One-vehicle driving rules: stop and wait for an operator if no safe path; avoid "pre-established keep-out zones" `[NTRS 20260000972]`.
- A statement that two cooperating rovers will have separation "distances and/or times" set by flight rules, with no values `[NTRS 20260000972]`.
- Physics of the hazard, without distances: ejecta travel "tens to thousands of meters" `[NTRS 20260004351, p1]`; Apollo erosion estimates span 2 to 26 t `[NTRS 20250002845, p42]`.
- Instruments to measure it: SCALPSS (TRL 7, flown twice) `[TP 116401]`; PEKEER radar (ground test in 2026) `[NTRS 20260004351]`.
- A governance study on "Lunar Traffic Management", TRL 2 to 3, completed September 2025, with no published output that I found `[TP 158486]`.
- Landing-pad construction studies at pre-Phase A `[NTRS 20240004101]`.

**What nobody has shown (in these sources).**
- A numeric keep-out radius or time window around a landing, for any lander.
- Any rule for right of way, spacing or route reservation between surface vehicles.
- Any analysis of when to reuse a path or a landing spot: explicitly "to be added in a later revision" `[NTRS 20250002845, p44]`.
- In-situ ejecta speed: an open data gap (DN-017) `[NTRS 20250010951, p3]`.
- More than one mobile asset in the same landing study: the 2026 delivery concept assumes "No other assets in landing site (so far)" `[NTRS 20260007150, slide 7]`.

### (b) Rover-to-rover and rover-to-base messaging standards

**What exists.**
- Link and network layers: 3GPP and Wi-Fi are the stated baseline `[NTRS 20250010953, p2; NTRS 20260009538, slide 6]`. Minimum releases are recommended `[NTRS 20240003815, p9]`. Lunar LTE: TechPort TRL 4 to 7 planned `[TP 116365]`.
- A mesh between small rovers, ground-tested (CADRE) `[NTRS 20260005089, p34]`.
- International standards for communications, power, robotic hardware interfaces and software packets `[NTRS 20240010829, slide 2]`.
- A NASA project whose stated job is the command, control and data layer across surface systems: LuCCI, with a baselined requirements document M2M-43025 `[NTRS 20240003016; NTRS 20260001900, p11]`.

**What nobody has shown.**
- A published, agreed set of application messages between vehicles (position reports, intent, reservations, hand-over of cargo). LuCCI's data-exchange matrix is "Notional, not baseline" `[NTRS 20240003016, slide 10]`; the LunaNet draft leaves messaging documents and alert content "TBD" `[NTRS 20230012811, p10–11]`.
- Software interoperability between robots: the robotic standard is "HW only, no SW interop, no ROS" `[NTRS 20240003016, slide 9]`.
- Quality of service and interoperability in a lunar mesh: named as a gap `[NTRS 20260005089, p39]`.
- A network that outlives the lander that carries it: "When the HLS leaves ... so does the network" `[NTRS 20250001947, p5]`.
- Caution: I could not open M2M-43025 or the 2025 LunaNet baseline. Either may already define part of this.

### (c) Positioning and time on the surface before LunaNet is complete

**What exists.**
- The need: 25 to 50 m real-time absolute early on; 10 m or better procured `[NTRS 20250010953, p4]`. LTV: 10 m and 5° `[NTRS 20260000972]`. Crew fallback: 150 m and 10°, then map, sun compass and sighting compass `[NTRS 20260000972]`.
- Methods with heritage: wheel odometry plus inertial unit plus star or Sun fixes (Apollo rover, VIPER) `[NTRS 20250000720, p4, p9–11]`.
- A relay design of five satellites with a 30-hour period, not final `[NTRS 20250002698]`.
- A surface beacon that transmitted for two 15-minute passes `[NTRS 20240012274]`.
- GPS signals received at the Moon (LuGRE, TRL 8) `[TP 157469]`.
- Crater-based localisation aiming at 5 m in sunlight and 15 m in shadow: reached TRL 5, then cancelled `[TP 116402]`.
- Time: a function "Provide a coordinated lunar time scale" in the architecture `[NTRS 20240015571, p156]`; a surface clock project running to September 2027 `[TP 184927]`.

**What nobody has shown.**
- A defined lunar time standard in the NTRS-held LunaNet draft: "(TBD)" `[NTRS 20230012811, p15, p35]`.
- Demonstrated rover positioning on the Moon at the 10 m level without ground-in-the-loop fixes.
- Shared positioning between vehicles (one rover's fix helping another). The only hint is that the "PR may reinitialize its navigation state with the LTV solution" `[NTRS 20260000972, change log]`.
- Any accuracy number for surface users from the relay constellation.

### (d) Cargo offloading and transfer

**What exists.**
- Requirements: lander must put cargo of up to 15 t on the surface and support it for 48 hours `[NTRS 20260007769, p10–12]`.
- Baseline concept: lander offloads; crew carry cargo by hand; rovers neither load themselves nor each other `[NTRS 20260000972]`.
- Plan: pallet-moving logistics rovers of about 2,000 kg capacity in 2029 to 2032; mostly robotic logistics after 2032 `[NTRS 20260006979, slides 14, 18]`.
- Hardware: a crane family, 35 kg and 1,000 kg lift, reached TRL 5; the main crane project was cancelled in 2022 `[TP 116276, TP 154854]`. Grippers at laboratory stage `[NTRS 20260009856]`. A manipulation benchmark starting at TRL 1 `[TP 186271]`.
- Research: multi-robot cargo transport planning, TRL 2, 2026 to 2030 `[TP 186795, TP 186786]`.

**What nobody has shown.**
- Robotic transfer of cargo from lander to rover to habitat, on the Moon or in an integrated Earth test, in any NTRS report.
- Any time, rate or queue figure for offloading or transfer.
- A standard pallet or cargo-to-rover interface (the lander-to-cargo interface is deferred to per-cargo documents `[NTRS 20260007769, p8]`).
- How jobs are assigned among several rovers. Nothing on markets, auctions or prices appeared in either database.

### (e) Working through lost communication

**What exists.**
- Requirements on one vehicle: safing on unexpected loss of communications; "execute all critical functions without communication with Earth" `[NTRS 20260000972]`.
- Practice on one vehicle: VIPER enters a contingency mode on loss of link `[NTRS 20250000720, p9]`.
- Fallback links: "Contingency RF comm for each rover" `[NTRS 20260009538, slide 6]`; 5G SideLink relay between suits `[NTRS 20240003815, p16]`.
- Delay-tolerant networking at TRL 7 `[TP 105772]`.
- In a team: CADRE re-elects a leader when the lead rover drops out, shown in ground tests `[NTRS 20260005089, p29; TP 116324]`.

**What nobody has shown.**
- Multi-agent fault recovery in flight: "no multi-agent fault recovery system has yet been demonstrated in flight" `[NTRS 20260005089, p34]`.
- What a vehicle that has lost its link should do about commitments it holds with others (a reserved road segment, a landing-zone slot, a cargo hand-over). No document addresses this.
- Teleoperation results under an imperfect link: the delay study assumed continuous high-bandwidth communication `[NTRS 20240001217, p13]`.

## 5. What this means for LunarHaul

### 5.1 Numbers to adopt

| Quantity | Value | Source | Use |
|---|---|---|---|
| LTV maximum speed | 10 km/h | NTRS 20260006979, slide 8 | P1, P2 vehicle model |
| LTV slope limit | ±20° | NTRS 20260006979, slide 8 | route feasibility |
| LTV survival in shadow | up to 150 hours | NTRS 20260006979, slide 8 | scheduling around shadow |
| Pressurized Rover maximum speed, slope | 3.5 km/h, ±15° | NTRS 20260006979, slide 13 | slow-vehicle class |
| Remote driving speed by delay | 3.24 / 2.56 / 2.03 / 1.76 km/h at 0 / 4 / 6 / 8 s | NTRS 20240001217, p54 | teleoperated speed; these are upper bounds (perfect link) |
| LTV remote daily range, range per charge | 6 km (threshold), 8 km (goal) per 24 h; 20 km | NTRS 20240001217, p13 | duty cycle |
| Path length over straight-line distance | 1.3 | NTRS 20260000972 | route length factor |
| Walk-back limit | 10 km at 2 km/h | NTRS 20260000972 | crewed-rover range rule |
| Excavator-class rover | 30 kg vehicle, 0.30 m/s, 30 kg per trip, 42 kg/h, 70 km in 11 days, 100 m dig-to-dump | NTRS 20240008162, p2, p5, p15; TP 116320 | small autonomous hauler |
| Logistics rover load | ~2,000 kg cargo plus carrier (2029–2032); ~4,000 kg pressurised modules and >5,000 kg handling later | NTRS 20260006979, slides 14, 18, 19 | job sizes |
| Fine manipulation load | ~100 kg | NTRS 20260006979, slide 14 | item-level handling |
| Cargo lander | up to 15 t cargo; 6.35 × 8.8 m or 4.57 × 7.8 m; 2 kW and data for 48 h after offload | NTRS 20260007769, p11–12 | arrival batch; a 48-hour clock on each delivery |
| Packaging overhead | 75 to 150 % of logistics mass | NTRS 20230016304, p3 | gross versus net cargo |
| Cargo to surface by phase | ~4,000 / ~60,000 / ~150,000 kg; landings 21 / 24 / 28 | NTRS 20260006979, slide 5 (pairing to phases to be checked by eye) | demand scenario |
| Positioning accuracy | 25–50 m needed early; 10 m procured; LTV 10 m and 5°; fallback 150 m and 10° | NTRS 20250010953, p4; NTRS 20260000972 | P3 error budget, normal and degraded |
| Apollo dead-reckoning requirement | distance ±2 %, bearing ±6°, range ±600 m | NTRS 20250000720, p4 | odometry-only bound |
| Wheel slip | about 10 % (Apollo 15) | NTRS 20250002845, p44 | odometry error |
| Surface radio reach | Wi-Fi 100–300 m; LTE 2 km threshold, 4 km reach goal | NTRS 20250001947, p3–4 | link model |
| Traffic per node | video 3–12 Mbps per camera; telemetry and voice under 1 Mbps | NTRS 20240003815, p24, p29 | P3 message budget against video |
| Relay capacity | 5 relays, 150 Mbps total | NTRS 20260009538, slide 5 | backhaul limit |
| Relay orbit | 5 satellites, ~30 h period, e = 0.691982 | NTRS 20250002698 | coverage gaps (reference design, not final) |
| Navigation signal | 2483.5–2500 MHz, carrier 2492.028 MHz, at least 4 nodes | NTRS 20230013211 | P3 positioning assumption |
| Ejecta reach | "tens to thousands of meters"; some particles above escape speed | NTRS 20260004351, p1; NTRS 20250002845, p42 | P2: treat keep-out as a parameter, not a constant |
| Erosion per landing (Apollo scale) | 2 to 26 t | NTRS 20250002845, p42 | uncertainty range (13-fold) |
| Night survival | 125 h darkness case; 26.29 kWh battery without heaters, 17.44 kWh with; vehicle immobile | NTRS 20230008341, p8, p14–15 | hibernation in schedules |
| Power sharing | 120 V DC within 100 m; 10 kW converter | NTRS 20240008802, p2–3 | charging-point model |
| Tethered power | 1 kW over 100–500 m | TP 147018 | charging-point model |
| Example routes | 1.3 km flat; 46.6 km under 20°; 47.8 km over 20° | NTRS 20250002845, p50 | test routes |

### 5.2 Prior work we must cite

- **P3 (LRIP):** LuCCI (NTRS 20240003016, and M2M-43025 once obtained) — closest NASA effort; our protocol must be placed relative to it. LunaNet Interoperability Specification (NTRS 20230012811 and the 2025 baseline). ICSIS (NTRS 20240016079). Future Lunar Surface Network Study (NTRS 20240003815). 3GPP and Wi-Fi paper (NTRS 20250001947). Communications and navigation needs (NTRS 20250010953). LCRNS reference constellation (NTRS 20250002698). Lunar Node-1 (NTRS 20240012274). Navigation survey (NTRS 20250000720). Interoperability management (NTRS 20240010829).
- **P2 (Lunar ATC):** Lunar Surface Data Book (NTRS 20250002845), including its open item TBD-30044-003. EHP ConOps (NTRS 20260000972). LTV teleoperation study (NTRS 20240001217). PSI ejecta ground test (NTRS 20260004351), SCALPSS (NTRS 20260000603), ejecta mapping (NTRS 20220005413), data gap DN-017 (NTRS 20250010951). TechPort LOC project (TP 158486).
- **P1 (marketplace):** HDL-to-Cargo IRD (NTRS 20260007769). Moon Base Surface Robotics (NTRS 20260006979). Lunar Logistics Drivers and Needs (NTRS 20230016304). EHP ConOps logistics transfer section (NTRS 20260000972). IPEx (NTRS 20240008162). TechPort projects 186795 and 186786 (multi-robot cargo transport) — the nearest NASA-funded research, started September 2026.
- **All three:** Multi-Agent Swarm State of the Art Report (NTRS 20260005089) and CADRE (TP 116324).

### 5.3 Gaps where a new method would be new

For each: why I believe it is not already done, and how sure I am. All confidence statements are limited to NASA's two databases.

1. **Numeric rules for sharing a route or a landing zone.** Evidence: the Data Book defers repeated path and landing use to a later revision `[NTRS 20250002845, p44]`; the ConOps says flight rules "will" set separations and gives none; the only traffic project is a TRL 2–3 governance study `[TP 158486]`. Confidence that NASA has published no such method: **high**. Confidence that nobody has: **medium** (other agencies and journals not searched).
2. **Landing reservations that take ejecta uncertainty as an input.** Evidence: no keep-out distance in any document opened; erosion estimates span 2 to 26 t; ejecta speed has never been measured in place. A method that turns an uncertain ejecta model into space and time windows, and updates when measurements arrive, is not in these sources. Confidence: **medium to high**. Risk: HLS-internal analyses exist but are not public; the 2027 full paper of NTRS 20260004351 may publish speeds.
3. **A vehicle-to-vehicle message set above the radio layer.** Evidence: LunaNet messaging "TBD"; LuCCI matrix "notional"; robotic standard has no software interoperability. Confidence that a public, complete message set exists: **low**. Confidence that LRIP is new: **low to medium**, because LuCCI has the same aim and a baselined document I could not read. Action before claiming novelty: obtain M2M-43025 and the 2025 LunaNet baseline.
4. **Fleet behaviour when one vehicle loses its link.** Evidence: single-vehicle safing is required; multi-agent fault recovery has not flown `[NTRS 20260005089, p34, p39]`; nothing covers reservations or hand-overs held by a silent vehicle. Confidence that this is open: **medium to high**.
5. **Positioning and time for a fleet in the interim period.** Evidence: no lunar time standard in the NTRS draft; the beacon demonstration was two 15-minute passes; crater localisation was cancelled at TRL 5; no document shows vehicles improving each other's position. A cooperative scheme with stated integrity (when to distrust a fix) between the 150 m fallback and the 10 m goal would be new here. Confidence: **medium**. Risk: LTV vendors' navigation designs are not public.
6. **A throughput model for offloading and transfer.** Evidence: no times, rates or queue figures anywhere; baseline is hand carry by crew; robotic transfer is planned for 2029 onward with masses only. Confidence that no public NASA model exists: **high**. It is easy for others to build, so the value lies in grounding it in the numbers of 5.1.
7. **Allocating cargo jobs among different rovers by price or auction.** Evidence: the only NASA work on multi-rover cargo transport is two university grants at TRL 2 started in 2026, both on capability-aware planning, not on markets. Confidence that NASA has not done this: **high**. Confidence that it is new in general: **low to medium**; auction-based task allocation is established in terrestrial robotics, so the claim must be limited to lunar constraints (shadow, 48-hour lander clock, link loss, ejecta windows).
8. **Remote driving of several vehicles at once under delay and link loss.** Evidence: the only study has one vehicle, one operator, perfect link. The swarm report says operations "do not scale ... without overwhelming human operators". Confidence that this is open: **medium to high**.

## 6. Source list

All opened on 2026-12-04. "Date" is the publication or meeting date in the NTRS record or on the document.

| NTRS ID | Title (short) | Date | Depth |
|---|---|---|---|
| 20260009536 | Building the Moon Base | 2026-10-14 | text of 10 slides (images not readable) |
| 20260006979 | Moon Base Surface Robotics | 2026-08-05 | read, 22 slides |
| 20260009538 | Utility and Infrastructure for the Moon Base | 2026-10-14 | read, 8 slides |
| 20260007150 | Moon Base Transportation – Deliveries (slides) | 2026-08-31 | read, slides 1–15 |
| 20260005172 | Moon Base Transportation – Deliveries (abstract) | 2026-08-31 | read |
| 20260008800 | Moon Base Induced Environments (poster) | 2026-10-05 | read |
| 20260007769 | HDL System to Cargo IRD, HLS-IRD-010 Rev C | 2026-04-29 | read p1, 7–15 |
| 20260000972 | EHP Integrated ConOps | 2026-03 | searched |
| 20260001900 | Robotic Interface Best Practices | 2026-03 | searched |
| 20260009856 | Interface Agnostic Robotic Grasping | 2026-11-03 | searched |
| 20230016304 | Lunar Logistics Drivers and Needs | 2024-02-16 | read |
| 20230009414 | Autonomous Cargo Management (X-Hab) | 2023-06 | read p1–8 |
| 20240014203 | NESC Lunar Rover Design Concepts Assessments | 2024-11 | read p9–12, searched |
| 20240015571 | Moon to Mars Architecture Definition Document Rev B | 2025-04-01 | searched |
| 20230013620 | Assessing the Relocation of Artemis Foundational Lunar Surface Concepts | 2023-07 | searched |
| 20240001217 | LTV Remote Teleoperation Studies | 2024-01 | read summary, assumptions, results |
| 20260005089 | Multi-Agent Swarm State of the Art Report | 2026-06 | read 7 pages, searched the rest |
| 20240012890 | Space Robotics: Astrobee, CADRE, and VIPER | 2024-10-11 | searched |
| 20250000720 | Survey of Autonomous Navigation Techniques | 2025-01-31 | searched |
| 20240011393 | South Pole Lunar Lighting Studies for Driving | 2025-03-01 | abstract |
| 20220004927 | Uncrewed Lunar Surface Operations and Support Activities | 2022-10-24 | abstract (no file) |
| 20250010214 | Method for Lunar Surface Autonomy Certification | 2025 | abstract |
| 20230007028 | Lunar Rover Localization Using Craters as Landmarks | 2022-03-05 | abstract (no file) |
| 20250002845 | Moon to Mars Lunar Surface Data Book, M2M-30044 | 2025-03-18 | read p41–44, 49–51 |
| 20260004351 | PSI Ejecta Speeds, Human-Class Lander Ground Test | 2027-01 (meeting) | read p1–3 |
| 20260000603 | SCALPSS Payload Overview | 2026-01-27 | read |
| 20220005413 | Mapping Lunar Lander Plume Ejecta Trajectories | 2022-04-26 | read |
| 20210012836 | Large Vehicle Lunar Landing Surface Interaction | 2021-11 | read |
| 20250010951 | Architecture-Driven Data Gaps | 2025-12-12 | searched |
| 20230016267 | Lunar Site Selection | 2024-02-16 | searched |
| 20240004101 | Integrated Architecture Study for Autonomous Lunar Construction | 2024-04-17 | searched |
| 20250011152 | Lunar Landing and Launching Pad Design Considerations | 2025-12-02 | abstract, searched |
| 20250010953 | Communications and Navigation Needs, Foundational Exploration | 2025-12-12 | read |
| 20250001947 | Envisioned Lunar Surface Communications, 3GPP and Wi-Fi | 2025-05-26 | read |
| 20240003815 | Future Lunar Surface Network Study | 2024-02-16 | searched |
| 20230014072 | Lunar LTE Studies DRATS 2022 Report | 2023-10 | searched |
| 20250003508 | HLS Sustaining Phase RF Communications ConOps | 2025-03-21 | searched |
| 20230012811 | LunaNet Interoperability Specification, v5 draft | 2023-08-31 | searched |
| 20230013211 | LunaNet PNT Services and Signals | 2023-09-21 | searched |
| 20250002698 | LCRNS Reference Constellation 3.1 | 2025-04-03 | read |
| 20240012274 | Lunar Node-1: Initial Flight Results | 2024-09-16 | searched |
| 20240016079 | ICSIS | 2024-04 | searched |
| 20240003016 | LuCCI Project Overview | 2024-02-29 | read |
| 20240010829 | Interoperability Management on the Lunar Surface | 2024-08-29 | read slides 1–6 |
| 20230013361 | Lunar Surface Network Relay Terminal | 2023-10-23 | abstract |
| 20260008961 | Lunar Surface Propagation Modeling | 2026-10-20 | abstract |
| 20260002205 | Need for Portable EVA Navigation Solutions | 2026-04-28 | abstract |
| 20250005978 | Low-altitude constellations for ad-hoc lunar PNT | 2025-07-22 | abstract |
| 20230008341 | Surviving Night at the Lunar South Pole | 2022-12 | searched |
| 20240008802 | Enabling Universal Access to Power on the Lunar Surface | 2024-10-14 | searched |
| 20250009526 | Lunar Laser Power Beaming Case Studies | 2025-11-05 | read |
| 20250003718 | Orbital Power Beaming (OPAL) | 2025-04-21 | read |
| 20220017611 | A Warm Garage for a Lunar Rover | 2022-12-06 | read |
| 20260002822 | NASA Dust Mitigation Technology Roadmap Rev B (slides) | 2026-04-28 | read (2 pages) |
| 20220018746 | Lunar Dust Mitigation: A Guide and Reference | 2023-09 | abstract |
| 20240008162 | IPEx TRL 5 Design Overview | 2024-07-30 | searched |
| 20220005125 | IPEx Autonomous Excavation Algorithms | 2022-06-07 | read |

TechPort: project IDs in section 3, each read through `https://techport.nasa.gov/api/projects/<id>` on 2026-12-04. The catalogue returned by `https://techport.nasa.gov/api/projects/search` held 21,230 projects on that date.

## 7. What failed, was not found, or should be checked

- **NTRS web page.** The search page loaded in the browser but showed only filter counts, not the result list. The 25 results are from the API with the same query and the same total (4,764).
- **NTRS date filter.** `published.gte=2021` hides records that have a meeting date but no publication date (many conference papers and 2026 talks). I re-ran the main searches without it. Some first-pass searches may still have missed such records.
- **Zero or no relevant hits on NTRS** for: `lunar surface cargo offloading`, `lunar payload offload`, `lunar ejecta keep-out`, `lunar lander separation distance`, `landing zone lunar base`, `lunar landing site spacing`, `Coordinated Lunar Time`, `lunar ISRU haul`, `regolith excavation haul`, `multi-agent lunar surface robots`, `CADRE multi-robot lunar`. `lunar surface traffic` gave one record (the Data Book).
- **CADRE.** The JPL records on NTRS have no downloadable file. I have no flight result and do not know from these sources whether it has flown.
- **Not obtained:** LuCCI requirements (M2M-43025); LunaNet Interoperability Specification v5 baseline (Feb 2025, on nasa.gov); the LTV and PR requirements documents; the full paper behind NTRS 20260004351; the white papers on lunar mobility and surface cargo (not found by NTRS title search).
- **"Building the Moon Base" (20260009536)** is a 208 MB slide file with almost no extractable text. Its charts were not read.
- **Slide text without layout.** Slide decks were read as extracted text. Where a number's meaning depends on position on the slide (section 1, phase numbers), this is flagged.
- **EHP ConOps (20260000972)** is a Word file with no page numbers; citations are by section. It and the other "searched" documents were not read end to end, so a relevant passage that uses different words may have been missed.
- **HDL IRD (20260007769)** carries a "not approved for public release" footer while being served on public NTRS.
- **TechPort.** The search endpoint ignored the query and returned the whole catalogue, which I filtered locally by title and acronym; a project whose title lacks the keywords would be missed. Project pages were read through the API, not the website. TRL fields are self-reported and sometimes inconsistent (noted under the table). No project page gave a measured flight result.
- **Scope.** NASA sources only. Section 5.3 states confidence accordingly.
