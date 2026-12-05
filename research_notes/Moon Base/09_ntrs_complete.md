# 09. NASA Technical Reports Server, completed: the whole "Moon Base" title search, the 2026 programme documents, ejecta physics, and the rules NASA has written down

Opened and written on 2026-12-04. Third reader of NTRS, after note 03 (first pass) and note 05 (LuCCI, LunaNet, ICSIS). This note does not repeat those two; it says where it corrects them.

## How to read this note

- **Citations.** `[20260000624 p8]` means NTRS record 20260000624 (`https://ntrs.nasa.gov/citations/20260000624`), page 8 of its PDF (the PDF page index, which can differ from the printed number). `slide N` for slide files. `[arXiv 2102.12312 p4]` is the one non-NTRS document.
- **Quotes** are exact. Where a number is my own arithmetic it is marked *(my arithmetic)*.
- **Depth of reading** is stated for each document in section 8 and in the register (`register/D_ntrs.csv`): *read in full*, *read in part* (pages named), *keyword search* (the extracted text was searched for sentences carrying numbers and those sentences were read in context; the document was not read end to end), *not read*.
- **Delegated readers.** Four long documents (the 2022 policy analysis, the EHP ConOps, the Lunar Surface Data Book, the swarm report) were read end to end by four separate reading agents that returned quotes with page numbers. I re-checked 22, 17, 12 and 6 of those quotes against the extracted text with an exact string search; all were found on the stated pages. Anything in a figure of those documents was not readable by them or by me.
- **A document NASA serves publicly but marks otherwise.** HLS-IRD-010 Rev C carries the footer "It is not approved for public release" on every page while being a public NTRS download. I give its numbers with requirement identifiers and quote only a few words.

## 1. Coverage

### 1.1 The owner's search, paged completely

- Query: title "Moon Base", through the API that the search page calls (`/api/citations/search?title=Moon%20Base&page.size=100&page.from=N`). The total the API reports is **4,764**.
- Paged twice, 48 pages of 100 each time: once in the default order (best match) and once sorted by publication date. The first paging returned 4,651 distinct records because the default order is not stable between pages; the union of the two pagings is **4,764 distinct records**, equal to the total. Every record's title, year, type and centre is stored (scratch file `title_all.json`).
- The search is a word match: any title with "Moon" or "Base". Only 95 NTRS records contain the phrase "Moon Base" anywhere (`q="Moon Base"`), 39 of them from 2025 or later.
- Records by year of publication (publication date, else meeting date, else NTRS distribution date): 1940s 10; 1950s 86; 1960s 680; 1970s 988; 1980s 830; 1990s 615; 2000s 334; 2010s 473; 2020 to 2023 356; **2024: 90; 2025: 78; 2026: 223; 2027: 1** (a paper for a January 2027 meeting).
- Caution on "2026": about 150 of the 223 records dated 2026 are journal reprints that NTRS harvested in 2026 and stamped with a 2026 publication date (for example an erratum to a 2021 paper). Their true publication years are earlier. The register gives the date NTRS gives.

### 1.2 What is in the register (`register/D_ntrs.csv`, 1,440 rows)

| Group | Rows | Rule |
|---|---|---|
| Title search, 2024 or later | 392 | every record, with a relevance mark |
| Title search, before 2024 | 555 | only titles about lunar bases, outposts, surface operations, logistics, mobility, landing, plume, dust, communications, navigation, power, site selection (a keyword rule applied to all 4,372 earlier titles) |
| Focused searches (section 1.3) | 477 further records | titles on topic; 417 off-topic hits (meteorite chemistry, crew health and the like, returned by loose word matching) are counted here and not listed |
| Other | 16 | classic plume papers found by an all-years search, the swarm report, the arXiv copy and the journal page of the Watkins white paper, the search page itself |

Relevance of the 392 records from 2024 onward (0 none, 1 background, 2 useful, 3 must use):

| Year | 0 | 1 | 2 | 3 | Total |
|---|---|---|---|---|---|
| 2024 | 18 | 38 | 34 | 0 | 90 |
| 2025 | 18 | 32 | 27 | 1 | 78 |
| 2026 | 96 | 93 | 30 | 4 | 223 |
| 2027 | 1 | 0 | 0 | 0 | 1 |

For 1,331 rows the mark comes from the title alone (status `title_only`); a keyword rule assigned it, and I read the 2024 to 2026 titles by eye. It is a sorting aid, not a judgement of content.

### 1.3 Focused searches

58 full-text queries (2019 onward; the first four from 2025 onward), up to 300 results each, plus three all-years queries for the classic plume papers: plume-surface interaction, ejecta, landing pads, berms, keep-out, separation distance, landing zone, repeated landings, the policy analysis, the Data Book, trafficability, Lunar Terrain Vehicle, pressurized rover, teleoperation, LSMS, LANDO, ATHLETE, cargo offloading, logistics, power grid, microgrid, site selection, illumination, Mazarico, Speyerer, terrain products, Coordinated Lunar Time, lunar time, LunaNet, LCRNS, LANS, grid reference system, reference frames, 5G, dust mitigation, Lunar Innovation Park and others. They returned **951 distinct records**. NTRS's `author=` parameter returned nothing; author names were searched as free text.

Zero or no useful hits: `lunar rover wheel slip sinkage rutting`, `lunar regolith path degradation repeated traverses`, `lunar rover charging wireless power`, `lunar excavation regolith transport hauling`, `lunar lander obstruction visibility line of sight`, `Rahimi lunar ejecta`, `Watkins plume effects decadal` (the white paper is not on NTRS), `lunar "keep-out"` (2 hits, neither about landings), `lunar "separation distance"` (1 hit, about power), `lunar repeated landings same site` (1 old hit), `lunar lost communication autonomous` (nothing new).

### 1.4 Documents opened

- Downloaded and text extracted: 99 documents (1.1 GB).
- **Read in full: 22** (16 by me, 6 by the delegated readers). **Read in part or by keyword search: 45.** **Downloaded or listed but not read: 35.** **Failed: 6** (three records without a file, two PDFs without a text layer, one journal page blocked).
- I did **not** read the abstracts of all 951 focused-search hits, as the task asked; I read their titles and opened the best. This is the largest gap in this pass.

## 2. The 2026 Moon Base programme documents, one by one

NTRS holds 39 records from 2025 to 2026 that use the phrase "Moon Base". Most are life-science, welding or outreach items that mention the programme in passing. The ones that describe the programme or its surface operations follow.

### 2.1 Building the Moon Base (20260009536) — N. Merancy, Chief Architect, Moon Base; LSIC, 14 October 2026

A 10-slide PowerPoint file of 208 MB. The size is two videos (104 MB on slide 1, 49 MB on slide 4), which I did not view. The text of all slides was read; slides 6, 7 and 8 are single pictures, which I extracted and looked at. Slide 5's three photographs were not viewed.

- Slide 5, "Phase One Goals": "RELIABLE ACCESS", "GROUND TRUTH DATA", "ENABLING TECHNOLOGIES", "NEW PRIORITY DATA GAPS".
- Slide 9, programme offices: Strategy and Integration; Implementation; Office of the Chief Architect; Mission & Systems Interoperability Office; Utilization Payloads Integration Office; Production and Supply Chain Office; Program Planning & Control Office; Product Assurance Office; Cargo Landers Office; Surface Mobility Office; Utility & Infrastructure Office; Transportation Office; Habitation Office.
- **Slides 6 to 8 are three maps titled "NOTIONAL PHASE 01 SITE LAYOUT", "NOTIONAL PHASE 02 SITE LAYOUT" and "NOTIONAL EARLY PHASE 03 SITE LAYOUT"**, each footed "REPRESENTATIONAL SITE // NOTIONAL LAYOUT // EXPORTED 08/26". They show the same patch of cratered terrain with icons. There is no scale bar and no site name. What I counted by eye:
  - Phase 1: a dashed hexagon "FUTURE CENTRAL HABITATION REGION" holding one "LTV via CLPS" and one "MOONFALL DRONE"; outside it, 12 icons labelled "CLPS LANDER", one "VIPER via CLPS", two "ROBOTIC MOBILITY via CLPS", a second "LTV via CLPS", three more MoonFall drones. Orbit: "CAPSTONE-2", "COMMUNICATIONS RELAY NETWORK 1" (three satellites drawn), "COMMUNICATIONS RELAY NETWORK 2" (one).
  - Phase 2: a solid hexagon "CENTRAL HABITATION REGION" with "LTV via CLPS", "LUNAR REACTOR-1 via CLPS", "POWER SYSTEM via CLPS"; at its edge "PRESSURIZED ROVER via HDL", "ANNUAL CREWED ARTEMIS MISSIONS via HLS" and "UTILITY ROVER via CLPS"; south-west of it two "LOGISTICS via CLPS" landers; two "REMOTE EXPLORATION REGION" hexagons (one with LTV, "SCIENCE & TECH" and a power system; one with a power system and a utility rover), each joined to the centre by a dashed line. Both relay networks are drawn with five satellites.
  - Early Phase 3: the centre now carries "HABITATION"; four remote exploration regions joined by dashed lines; three "ANNUAL LOGISTICS via CLPS" landers, all drawn outside and south of the central hexagon.
- What it decides: the base is a centre plus remote regions linked by routes, not one site; logistics landers are drawn outside the habitation region; the reactor is drawn inside the central region in Phase 2.
- What it leaves open: every distance. Being "representational", the maps cannot be measured.

### 2.2 Moon Base Surface Robotics (20260006979) — D. Gruntz, Moon Base Surface Mobility Office; 5 August 2026

22 slides (220 MB), all text read. Note 03 read it too; additions and one correction:

- **Slide 5, the phase table: note 03 asked for the pairing of numbers to phases to be checked.** I did not render the slide, but I read the position of every text box and picture in the slide file. The three phase icons above "PHASE 01/02/03" are the same three pictures that sit beside the three numbers in each row of the "PROGRESSION" column, in the same order. So: launches 25, 27, 29; landings 21, 24, 28; cargo to surface "~4,000 KG", "~60,000 KG", "~150,000 KG" for Phases 1, 2, 3. Phase dates on the slide: "NOW - 2029", "2029 - 2032", "2032 - BEYOND".
- LTV: "LTVs will traverse slopes up to ±20 degrees, survive up to 150 hours in shadow, maximum speed of 10 km/h" `[slide 8]`. Pressurized rover: "Supports two astronauts for up to 30 days", "Approximate 10-year lifespan", "Traverse slopes up to ±15 degrees", "Maximum speed of 3.5 km/h" `[slide 13]`.
- MoonFall: "Four highly mobile drones"; "Each drone can perform multiple propulsive flights and travel up to 50 kilometers (31 miles) total" `[slide 9]`. VIPER: "Scheduled for delivery in late 2027 ... aboard Blue Moon MK1" `[slide 10]`.
- **Phase 2 logistics** `[slide 14]`: "Initial logistics rover(s) to transport up to ~2,000kg (cargo+carrier) on surface"; "Unpressurized, palletized cargo delivered to surface by cargo lander(e.g., crew supplies for Pressurized Rover missions), transferred by EVA"; "Gross manipulation – rover handles/moves integrated pallet rather than individual cargo items"; "~100kg cargo/payload manipulation"; "Site clearing, regolith compaction/leveling".
- **Phase 3 logistics** `[slide 18]`: "End-to-end logistics services in support of crewed operations (primarily robotic)"; "Add capability for pressurized cargo module(s) (~4,000 kg) to support habitat (attached for shirt-sleeve transfer)". Habitats need "'Heavy' (>5,000kg) mobility & handling" `[slide 19]`. Cargo return "up to 500 kg" `[slide 20]`.
- The Phase 2 and Phase 3 scene pictures (slides 12 and 14/17) are artist's views: habitats and rovers in the foreground, landers standing beyond a crater and a low rise, wheel tracks converging on the landing area, and in the Phase 3 picture a lander descending there with a dust plume. They are art, not a layout.
- Decides: rover speeds and slopes; that Phase 2 cargo moves as pallets of about 2 t handled by a rover and by crew on EVA. Leaves open: how many logistics rovers, who owns them, the distance they drive.

### 2.3 Utility and Infrastructure for the Moon Base (20260009538) — D. Ise; LSIC, 14 October 2026

8 slides, read in full (also in note 03).

- Objectives include "Ensure resiliency and maximize power availability with a bi-directional power exchange capability" and "Provide brokered real-time access to TT&C and operations data between authorized elements" `[slide 2]`.
- Orbital strategy `[slide 5]`: LEGS "Utilizes six 20m dishes"; LCRNS "Utilizes five relays, capable of 150 Mbps of total throughput"; additional relay providers "with a target of >500 Mbps of total throughput"; optical "to confidently provide >1 Gbps ... Currently targeted for incorporation into Moon Base communications plans in late Phase 3".
- Surface `[slide 6]`: "The current baseline for surface communications utilizes a combination of 5G and Wi-Fi"; three cases: "ISOLATED ROVER" ("Limited RF communication via relay to Earth"), "HIBERNATION / UTILIZATION REGION" ("Single infrastructure asset in place ... Contingency RF comm for each rover"), "C&PNT / POWER GRID" ("Communication between permanent assets using wired connections. Communication to mobile assets using 5G / Wi-Fi").
- Leaves open: ranges, data rates on the surface, who operates the "brokered" data service.

### 2.4 Addressing the Environmental Challenges and Infrastructure Needs of the Lunar South Pole (20260008640) — García-Galán, Merancy et al.; IAC-26, 9 pages

Read in full. It is the programme's own statement of its approach; it gives almost no numbers.

- "The Moon Base will not reside in a single location on the lunar surface but rather provide access to multiple exploration zones" `[p2]`.
- Landing sites `[p5]`: "Landers require sites that are sufficiently clear of debris, offer favorable illumination, and are accessible by mobility assets."
- **Plume** `[p5]`: "The Moon Base will need to account for these plume-surface interactions (PSI) with a combination of additional data collection to further characterize the challenges; careful site selection to avoid damage to emplaced elements and infrastructure by vehicles arriving or departing; and potential regolith manipulation to build berms, landings pads, or other PSI mitigation features."
- **Landing-site reuse** `[p5]`: "If a lander is decommissioned in place, its landing site becomes unavailable for future use, unless the decommissioned lander can be relocated. Some landers, such as the Human Landing System, land and take off again, enabling the potential re-use of certain sites. Moon Base mission planning will require thorough analysis of available future landing sites to ensure that a near-term landing does not preclude future operations".
- Offloading `[p5]`: "Once landed, cargo must move from point of delivery to point of use. This will require robotic capabilities to offload, manipulate, and transport cargo." "Some deliveries may arrive well in advance of Artemis missions and will require access to external power for conditioning. Without this power, the cargo may not survive".
- Cargo mobility `[p6]`: robotic assets move logistics "to where they will need to either be picked up and brought into a habitat or docked with a receiving module".
- Navigation `[p6]`: "Users requiring higher fidelity navigation (i.e., greater than within 10 meters) would supplement these signals with additional sensors."
- Power `[p6-7]`: nuclear systems need "appropriate distance from habitation or crewed exploration sites", with "keep out zones and autonomous systems to operate" inside them; "Separation distances could range from several meters between co-located assets at a single site to several kilometers between remote exploration zones."
- Terrain `[p4]`: Apollo 16 terrain types: type two "steeper slopes up to 20 degrees", type three "slopes of around 25 degrees more common"; Shackleton's wall "average slope ... is 30 degrees". Temperature: "54 degrees Celsius (327 Kelvin)" maximum in sunlight; "lower than -200 degrees Celsius (70 Kelvin)" in permanent shadow (the paper's own pairing of units).
- One inconsistency between programme documents: this paper puts "a power grid (including initial nuclear power)" in Phase Three `[p2]`; the Phase 2 map in 20260009536 already draws "LUNAR REACTOR-1 via CLPS".
- Decides nothing numerically. Leaves open: plume stand-off, landing-site spacing, who moves cargo.

### 2.5 HLS-IRD-010 Rev C: Human-class Delivery Lander (HDL) System to Cargo IRD (20260007769) — 29 April 2026, 24 pages

Pages 1 to 12 read in full; for pages 13 to 24 every requirement statement was extracted. It is a requirements document ("shall"). Its two tables of open work (to-be-specified items, forward work) are both "N/A" `[p24]`.

- The HDL "will be delivered to support the Artemis Sustained Mission Phases beginning at Artemis VII"; two cargo types, Integrated Cargo (use case: surface habitat) and Offloaded Cargo (use case: pressurized rover) `[p5]`.
- Envelope (HDL-CP-032): a cylinder 6.35 m in diameter and 8.8 m high, or one 4.57 m in diameter and 7.8 m high `[p11]`. Mass (HDL-CP-033): not more than 15 t including adapters `[p11]`. Centre of mass (HDL-CP-056): 0 to 4.5 m above the reference plane, within 0.25 m of the centreline `[p11]`. Cargo that stays on the lander (HDL-CP-037): stable for a loaded mass up to 22 t `[p12]`.
- Transit (HDL-CP-023): not more than 210 days from launch to touchdown `[p11]`.
- **Offloading** (HDL-CP-020, -021, -022, -102): the lander must be able to put Offloaded Cargo on the surface; either side may do the active disconnect; the rationale names "crane or hoist" for the lander and "driving down a ramp" for the cargo `[p10-11]`.
- **The 48-hour rule** (HDL-CP-040, -041, -052, -054, -060 to -063): the lander supplies at least 2 kW of power, 2 kW of heat transport, a two-way data link and command relay from launch until at least 48 hours after it is ready for the cargo to start its post-offloading checkouts; the cargo may draw at most 2 kW for at most those 48 hours `[p12-16]`. Power quality follows the International Space Power Systems Interoperability Standard; the wired network layer is IPv4 (HDL-CP-103).
- Crew access to cargo on or near the lander (HDL-CP-090, -091); single fault tolerance to catastrophic hazards while mated (HDL-CP-100).
- **What is not in it.** The words "landing accuracy", "plume", "slope", "ejecta" and "landing site" do not occur. The only siting statement is in a rationale: "NASA is responsible for determining landing zone for each mission" `[p11]`. Landing accuracy, plume and site constraints must be in HLS-RQMT-007 (the HDL requirements document) or HLS-CONOP-007, neither of which is on NTRS.

### 2.6 EHP Integrated Concept of Operations (20260000972) — EHP-10033 Rev D, 24 February 2026

Read end to end (Word file, about 276,000 characters and 19 tables; no page numbers, so citations name the section). It predates the Moon Base announcement of 24 March 2026 and describes design reference missions 3 to 7 for suits, the LTV, the pressurized rover (PR) and the initial surface habitat (ISH). It is context for requirements held in EHP-10012, and it defers every numeric separation rule to flight rules that are not written yet. Its content is in sections 4 and 5 below.

### 2.7 Multi-Agent Swarm State of the Art Report (20260005089) — NASA Ames, June 2026, 61 pages

Read end to end. It is a survey of spacecraft swarms ("a multi-agent, coordinated, autonomous system distributed across multiple spacecraft" `[p7]`) with a "catalog of 50 known multi-agent systems" `[p14]`. The only surface system in it is CADRE.

- **Not in it** (exact-string search of the whole text, zero occurrences each): auction, bid, bundle, contract net, DTN, LunaNet, ROS, VIPER, IPEx, MMPACT, LANDO, cargo, logistic, excavat, landing pad, certif. "construction" occurs once, about a gravity map. No TRL number is given. Note 03 filed it under multi-rover coordination; it should not be cited as a review of market-based allocation or of surface traffic.
- Allocation methods that have flown: DSA on Starling ("uses a Mixed Integer Linear Program (MILP) solver ... All apps run on all spacecraft in a completely decentralized manner, enabled by a 'distributed consensus' approach" `[p29]`); CADRE ("uses a centralized planner on a designated lead rover to partition unexplored areas to individual rover agents, which in turn generate their own path plans independently" `[p29]`). "there are few examples of in-space multi-agent systems, and only one that is fully decentralized" `[p28]`.
- CADRE: "a team of three rovers and a base station" `[p29]`; ground test "explore efficiency of 2.4 m2/m ... and an explore rate of 0.08 m2/s ... in a test area of 15 m x 22.5 m" `[p34]`. The report contradicts itself on the date: "slated to fly in 2026" `[p29]` and "slated for late 2025" `[p33]`. It reports no flight result.
- Statements useful to P2 and P3: between operators, "adopting an interoperable standard would allow satellites from different commercial providers to not only warn each other of a possible collision in a timely manner but also negotiate who will make a collision avoidance maneuver" `[p16]`; "a more capable system would adopt an open standard that would allow their swarm to exchange data with agents from other swarms" `[p17]`; a swarm "can continue operating even in scenarios where communication between nodes is intermittent or disrupted" `[p11]`.
- Gaps it lists: "no flown multi-agent system has successfully demonstrated divide-and-conquer planning strategies, high-fidelity sensor fusion, or coordinated and distributed fault recovery" `[p15]`; lunar environments "where communications relays are sparse and often constrained by limited bandwidth" `[p39]`; "current operations architectures do not scale to large swarms without overwhelming human operators" `[p40]`.

### 2.8 Autonomous Operations on the Moon (20260008416) — J. Badger, Moon Base Surface Mobility deputy director; September 2026

11 slides, text read in full.

- Slide 4, "Prioritized Technology Gaps JULY 2026", in order: 1 "Autonomous Surface Mobility and Navigation" (0805); 2 "Payload Offloading, Handling, and Manipulation for Surface Assets" (0806); 3 "Systems to Survive and Operate through Extended Periods of Lunar Shadow" (0301); 4 dust (0801); ... 7 "Power Management and Distribution between Surface Elements" (0903); 10 "High-bandwidth, High-reliability Surface-to-Surface Communications" (0103); 18 "Trustworthy Autonomy for Planning and Decision-making" (1004); 21 "Relocation of Large Assets on the Lunar Surface" (0808); 22 "Lunar Regolith Excavation, Manipulation, and Transportation" (0605).
- Slide 5: "Autonomous traverses will be essential to move assets from landing sites for mission execution".
- Slides 7 and 8: each element (rover, LTV, ISRU plant, power plant, transport vehicle) has an "element manager" with fault, resource, mission and data management under a "Moon Base Manager"; "Ground creates the overall mission plan and uplinks objectives. Surface autonomy elements coordinate and manage nominal scheduling and fault management"; "Element managers may need to share data with other managers to execute their mission".
- Slides 9 and 10: verification by analysis, test, "Model checking" and a "runtime monitor"; "Control Barrier Functions", "Model Predictive Shielding" named as candidates.
- Leaves open: the content of what managers exchange. This is the nearest thing in NASA's 2026 documents to a rover-to-rover message layer, and it is a block diagram.

### 2.9 Other 2026 records

- **Moon Base Transportation – Deliveries to the Lunar Surface** (20260007150, 28 slides, read in full; abstract 20260005172 not re-read). A teaching-style concept of a single-launch lander with jettisonable propellant stages: payload "~5.5m ∅ x 6.6m" `[slide 14]`, payload plus vehicle mass of 11,000 kg before the first jettison (written as a formula on slide 11), total ΔV 4.67 to 6.59 km/s by route `[slide 9]`, terrain-relative navigation from 50 km altitude `[slide 12]`, two hovering periods at "~1000 m & ~80m" `[slide 15]`. Ground rules include "No other assets in landing site (so far)" `[slide 7]`: the logistics office's own lander concept does not yet treat landing next to a base.
- **Moon Base Lunar Surface Operations Induced Environments and Integration** (20260008800, poster; see note 03). Contamination process taken from the ISS; no distances.
- **Lunar Innovation Park** (KSC; 20260000624 site plan, 20260000627 infrastructure, three slide sets). Not a Moon Base programme document, but the only 2026 NASA paper with a dimensioned landing layout. See section 3.4.
- **HLS status paper** (20260008717): "both providers will be required to demonstrate autonomous landing accuracy within 100 m of a target landing site" in the uncrewed demonstrations `[p7]`; plume tests in "the 18-m (60-foot) vacuum sphere at NASA Langley" `[p5]`.
- **PSI investments and testing** (20260000074, 20260004959): PEKEER radar "Particle speed" threshold "Up to 2000 m/s", goal "Up to 3225 m/s" `[20260000074 slide 16]`; large-scale tests "through Dec. 2026", "Firing durations: 6 seconds per test run", BP-1 simulant `[20260004959 slides 7-9]`. The paper that will report speeds from the human-class lander ground test (20260004351) still shows a results format, not results `[p3]`.
- **Line-of-sight method** (20260009503, poster, read in full): viewsheds "within a 15km radius" for transmitter points in a "5 x 5 km" array "placed 250 m apart", points with slope "greater than 20°" omitted, "64 combinations of transmitter (Tx) & receiver (Rx) heights"; two example points cover "~16 sq km" and "~30 sq km" within 5 km. Done on north-pole terrain "analogous of the Lunar South Pole".
- **Power**: "Total Surface Power: ~100 kW (with losses) Transmission Power: 50 kW Linear Distance: ~10 km" `[20260002707 slide 18]`; converter "3000 VAC / 1000 Hz ... 120 VDC ... 10 kW" `[slide 32]`; fault reconfiguration "<100ms" `[slide 35]`; "Cable sized for transmission of 43 kW a distance of 3 km with 95% efficiency" `[20260004025 slide 4]`.
- **Time and frames** (20260001020, 20260001017): section 6.

## 3. Ejecta physics for a ballistic model

No NASA document on NTRS gives a measured lunar ejecta speed. Everything below comes from Apollo film, damage to Surveyor III, simulations, or vacuum-chamber tests. The 2021 white paper asks the same questions the model needs answered: "What is are the size distributions, volumes, and velocities of particles lofted by exhaust plumes? How far do they travel?" and "How far away from nearby hardware must a landing take place to ensure the safety of the emplaced infrastructure?" `[arXiv 2102.12312 p6-7]`.

### 3.1 Launch elevation angle

| Value | Basis | Source |
|---|---|---|
| Apollo 11: 2.6°; 14: 2.4°; 15: 8.1°; 16: 1.4°; 17: 2.0°; "avg 3.3" | shadow geometry in the landing films (Table 1) | Immer, Lane, Metzger, Clements `[20120000657 p1]` |
| "In general the ejection angle with respect to the surface is 1:3 degrees [1 to 3 in a scanned text], but Apollo 15 landed on an inclined surface of about 11 degrees" | same | `[20120000657 p1]` |
| Apollo 15 "had a 'blow out' with very high dust ejection angle, likely greater than 22 degrees" | same | `[20120000657 p1]` |
| "angles of 0-3° relative to the surface" | citing Immer et al. 2011b | Watkins et al. `[arXiv 2102.12312 p2]` |
| "between 1 and 3 degrees above the horizontal" | initial conditions of a simulation | `[20205007525]` |
| dust angle "≈ 3°" | used in the Apollo erosion estimate | Lane and Metzger `[20150000173 p2]` |
| "Video analysis of the Apollo landings [8] and simulations [9,10] limit initial angles to be below 15 degrees" | review statement | Batcheldor, Mantovani, Wittal `[20210016051]` |
| design case 3°, "approximately a 2x factor of safety" at 6°, berm protects "up to 12.0°" | a site design | Lunar Innovation Park `[20260000624 p8-9]` |

The angle is not a constant of the soil. "there are several cases where ejection angle changes with engine thrust" `[20120000657 p2]`; "the ejection angles of particles streaming out from individual craters are time-varying and correlated to the Lunar Module thrust" `[20120000658]`; local craters throw "particle at higher angles" `[20120000658, Fig. 1 caption]`. **Spread: 1.4° to 8.1° between five landings, with one episode above 22° and a review bound of 15°.** A model that uses only 0° to 3° leaves out the Apollo 15 cases.

### 3.2 Speed

| Value | Basis | Source |
|---|---|---|
| 400 m/s to 2500 m/s ("anywhere 400 rn/s to 2500 rn/s" in the scanned text) | damage to Surveyor III | `[20120000657 p1]` |
| "100 - 2,000 m/s" | Apollo 12 streaks, citing Lane and Metzger 2015 | `[20240011511 slide 2]` |
| "velocities reaching up to 3 km/s, in some cases exceeding the escape velocity" | citing Lane et al. 2008, Metzger et al. 2011 | `[arXiv 2102.12312 p2-3]` |
| "speeds exceeding 2 km s−1" (fine dust) | abstract | Wittal et al. `[20205003590 p1]` |
| simulated band "between 1.5 km s−1 and 2.7 km s−1" | simulation input | `[20205003590 p10]`, `[20205007525]` |
| "at speeds up to 2km/s" | summary | OTPS `[20220015973 p23]` |
| "different studies disagreeing about velocities of ejected particles by as much as 900m/s" | summary | OTPS `[20220015973 p23]` |
| 1 km/s at 3° | input to a NASA site study | `[20260000624 p5]` |
| radar designed for "Up to 2000 m/s" (goal 3225 m/s) | instrument requirement | `[20260000074 slide 16]` |

By size: "Particle velocities are roughly anticorrelated with particle mass; that is, smaller particles will tend to have the highest velocities, some of which may exceed the lunar gravitational escape velocity" `[20250002845 p42]`. Simulated speed depends on "their size, the distance from the centerline from which they were eroded, the lander thrust, and the lander height" `[20205003590 p4]`. Large pieces: Apollo 14's plume lofted two rocks "about 10-15 cm in diameter" `[20120000657 p2]`; "rocks as large as 10 cm or more" `[arXiv p3]`; "particles between 1 and 10cm in diameter ... could have traveled up to 1.5km" `[20220015973 p22]`. No source gives a speed for those large pieces; 1.5 km at 3° on flat ground corresponds to about 150 m/s *(my arithmetic, range = v² sin 2θ / g with g = 1.62 m/s²)*. **Spread: three orders of magnitude between rocks (order 100 m/s, inferred) and dust (2 to 3 km/s).**

What speed means for range on a smooth Moon `[20210016051]`: "for velocities <1:6 km/s [1.6], particles pose little risk. However, above 1:6 km/s the risks increase, and the results become highly sensitive to the initial angle"; "The largest changes are seen at velocities close to 1.68 km/s"; intersecting LRO's orbit with angles below 15° needs "greater than 1 km/s", Gateway's "greater than 2 km/s". The poster's velocity range stops at 2370 m/s. For orientation *(my arithmetic, flat ground)*: at 3°, 100 m/s reaches about 650 m, 400 m/s about 10 km, 1 km/s about 65 km.

### 3.3 Particle sizes, mass, and how they scale

- Sizes eroded: the Apollo-era belief was "on the order of 1 millimeter and smaller" `[20120000657 p2]`; the regolith's size distribution "averages about 70 µm" `[20205003590 p1]`. The Data Book gives no distribution and points to DSNE 3.4.2.2.1 (1 µm to 1 cm) and 3.4.1.4 (1 mm to 2 m) `[20250002845 p41]`.
- Dust-sheet density: 10^8 to 10^13 particles/m³ (printed "108-1013 particles/m3", superscripts lost in the text) `[arXiv p2]`; Roberts' theory predicts 10^6 `[20120000658]`.
- Mass eroded by one Apollo landing: "range from 2 to 26 mT" `[20250002845 p42]`; "Apollo 12 mass erosion estimate: 2600 kg" from film and "Eroded mass estimate from crater images: 1800 kg" `[20230012298 slides 21-22]`. Depth: "only excavated regolith to a depth of a few centimeters" `[arXiv p5]`.
- Scaling with lander mass: M = 0.762 · M_Lander^1.77 with the lander in tonnes (the text prints "M = 0.762M1.77 Lander") `[20205003590 p3, Eq. 1]`; the mass between 1.7 and 2.3 km/s is "594 kg" for a 10 t lander and "as much as 6,917 kg" for 40 t `[p6, p8]` (ratio 11.6 = 4^1.77, *my arithmetic*). "The area of the surface visibly disturbed by rocket exhaust increases quadratically with lander mass" `[arXiv p3, Fig. 2]`; visible disturbance extends "tens to hundreds of meters out from the lander" `[arXiv p3]`.
- With altitude: "Plume-surface interactions on the Moon generally begin when the spacecraft is ~30-40 m above the surface" `[arXiv p2]`. "As an engine approaches a surface, the pressure distribution resulting from its exhaust will tend to narrow in spatial extent and increase in peak pressure" `[20250002845 p41]`. In the Apollo 12 film the dust disc had radius "a0 = 46 m" at altitude "h = 34 m" and "a0 = 6.5 m" at "h = 11 m" `[20150000173 p4]`.
- With thrust and vehicle size: "Larger rocket plumes, and ones from engines closer to the lunar surface, will eject more particles at higher velocities" `[20220015973 p23]`. Pad design loads for landers of 10 t, 45 t and 100 t: maximum vertical plume pressure 25.0, 39.6, 42.9 kPa; horizontal shear 0.25, 1.13, 2.50 kPa `[20250011152 p12]`.
- A small lander with engines high above the ground barely marks the surface: on Blue Ghost Mission 1 (2 March 2025) SCALPSS found "minimal surface disturbance occurred in the region around the RCS thrusters", with terrain features "within ≈20 mm" of one another in depth `[20250010922 p4, p11]`.
- **The one published hazard-versus-distance law.** For "an exposed lunar base occupying 1 km2" and a 10 t lander, the expected number of impacts per landing is LI(r) = 8 r^−1.9 (r in km; exponents restored from the flattened text): "at 1 km, an unprotected base might expect as many as 8 impacts per landing, each with a kinetic energy of ∼23.5 J. At 5 km, one would expect a 37 % chance of impact, at 10 km ... a 10 % chance" `[20205003590 p7-8, Eq. 6]`. For 40 t the coefficient is 18: "1,800 %, 84 %, and 22 % chance of impact at 1 km, 5 km, and 10 km". General form: LI(r) = (−0.00085 M² + 0.39 M + 3.9) r^−1.9, M in tonnes `[Eq. 7]`. It covers only dust launched at 1.7 to 2.3 km/s that goes into orbit and falls back; slower material, which is most of the mass, is not in it.
  - **This law should be quoted with care.** The paper says the 537.5 kg that falls back is particles "10 µm or smaller" and "no fewer than ∼71,000 particles" `[p7]`. A 10 µm grain at the paper's 1,500 kg/m³ has a mass near 8 × 10⁻¹³ kg, so 537.5 kg is about 7 × 10¹⁴ grains, not 71,000; and 23.5 J at 2 km/s needs a 12 mg particle, about 2.5 mm across *(my arithmetic)*. The companion poster gives the same 8 impacts at 1 km "for a 40t Artemis lander" `[20205007525]`, not 10 t. NASA's policy study quotes the law unchanged `[20220015973 p25-26]`.

### 3.4 Published separation and keep-out figures

| Figure | What it is | Status | Source |
|---|---|---|---|
| 2 km | "descent/landing boundary" around Apollo landers, because 1 to 10 cm particles "could have traveled up to 1.5km" | NASA's 2011 heritage recommendations, as quoted in 2022 | `[20220015973 p19, p26]` |
| 0.5 km | boundary around impact sites (Ranger, LCROSS, S-IVB) | same | `[20220015973 p19]` |
| 75 m and 225 m | rover exclusion at the Apollo 11 and 17 sites | same | `[20220015973 p19]` |
| "safety zones should be 2km wide" | an example NASA rejects: "there is no technical basis for such blanket determination" | finding | `[20220015973 p31]` |
| "x meters" | "all CLPS missions should land x meters from currently-operating hardware", with x left blank | option some experts proposed | `[20220015973 p26]` |
| 1 km | "landing assets with 1 km separation (a common assumption)" | assumption named in a KSC paper | `[20260000627 p6]` |
| 3.5 km | landing zone to habitation zone, "used in Common Habitat architecture studies" | study assumption | `[20220018787 p3]` |
| about 20 m | landing zones "15 m in diameter and separated by 20 m" behind 2.5 m berms, in pits 0.8 m deep | design concept for medium CLPS landers | `[20260000624 p6, p8-9]` |
| 8.0 m | stand-off between a protected lander and the berm face the ejecta hits, against secondary ejecta | "Preliminary PSI modeling" | `[20260000624 p8]` |
| 155 m or 180 m | Surveyor III from Apollo 12: "pitting and cracking"; "0.5 and 5 divots/cm2" | the one observed case; the two sources give different distances | `[arXiv p4]`, `[20120000657 p1]`, `[20120000658]` |
| 8 impacts per km² at 1 km; 37 % at 5 km; 10 % at 10 km (10 t lander) | simulation, section 3.3 | model | `[20205003590 p8]` |
| no number | rovers go "outside of the landing range accuracy and plume impingement of the HLS" | concept of operations, forward work | `[20260000972, Prep for Crew Arrival]` |
| no number | ISH crew landing site "outside any blast zone ... within a 10-kilometer walk-back range" | concept of operations | `[20260000972, DRM 7]` |
| 1 km | radiation stand-off "currently baselined in the NASA FSP requirements" | nuclear, not plume | `[20260000627 p12]` |

Landing accuracy, which sets the minimum footprint: CLPS "landing ellipse 100m in diameter"; HLS "landing radius of 100m for HLS A and 50m for Option B and SLD" `[20220015973 p15]`; HLS uncrewed demonstration "within 100 m" `[20260008717 p7]`; "The current Artemis Program landing pad diameter requirement is 200m, but discussions ... have yielded an effort to reduce it to 100m" `[20220000334 p4]` (2022); the Common Habitat study's landing areas are "100 meters in diameter with a slope of five degrees or less" `[20220018787 p3]`; the Lunar Innovation Park assumes "5-m landing accuracy" with landing aids left by earlier landers `[20260000624 p7-8]`. NASA's policy study adds the rule for combining them: "The landing target radius should be combined with the safety distance, such that a lander touching down on the edge of its target radius remains far enough away" `[20220015973 p26]`.

The clearest sentence on the state of things: "Accepted operational and scientific risk standoff distances to landing/launch events based on damage potential and science impacts have not yet been defined for various landers." `[20260000624 p6]`

### 3.5 Berms and pads as shields

- A pad removes the source: "A well-designed/maintained landing pad ( large enough, does not fracture, etc. ) could eliminate ejecta-based PSI risks and only need to consider plume impingement" `[20240008942 slide 4]`. Open design questions listed there: "What size is necessary to prevent erosion?"; "What if the landing pad is flat but still has dust on it" `[slides 6-7]`. "Many ideas exist, but few are above a technology readiness level (TRL) of 2 or 3" `[arXiv p6]` (2021).
- The only dimensioned berm design on NTRS is the Lunar Innovation Park `[20260000624 p5-9]`: berms 2.5 m high ("matches the assumed height of the first lander"), crest 1 m wide, side slope 52°; landing zones sunk 0.8 m with vertical walls, which "have the potential to protect the surrounding region from PSI ejecta angles up to 6°" for a centred landing and "up to 3° at the furthest point" for a landing 5 m off centre; on a site sloping 4° the berm volume grows "~2.6 x". "penetration of ejecta through a berm is not expected unless significant erosion of the berm from plume gases takes place first." The whole park "fits within a 115-m diameter circle".
- Limits stated by NASA: "Secondary impacts, and thus secondary ejecta, mean that even geographic features such as mountains, craters, and berms will not provide absolute protection." `[20220015973 p25]`. Berms, trenches and pads "have not yet made it from planning studies to programmatic documentation" `[20220015973 p12]` (2022). In 2026 the EHP ConOps says: "Repeated logistics lander arrivals are anticipated to require landing site preparation such as regolith compacting, berm construction for plume mitigation, and landing site clearing" `[20260000972, Logistics Lander Operations]`, while its history table records "Future landing site prep is not baselined".

### 3.6 Natural terrain as a shield: what NASA has already said

This matters for P4's novelty claim. The idea is in at least seven NASA or NASA-cited documents, though none turns it into a rule:

1. Data Book (2025): "Landing events which occur on hills may affect a broader area than those located in valleys. Assets may want to take advantage of local topographic features to block particles originating from a landing event. Mobile assets may choose to relocate during later vehicle landing or ascent to minimize risk exposure." `[20250002845 p42]`
2. OTPS policy analysis (2022): safety zones should "take into account the geographical and other features of the target site (e.g., the presence or absence of ridges, boulders, etc. that could provide physical protection)"; "siting such objects inside craters, could be considered ... to minimize the size and need for safety zones"; "Safety berms and similar naturally occurring features might also be useful in decreasing this safety distance" `[20220015973 p60, p27]`.
3. EHP ConOps (2026): "Deployed surface assets will be impacted by the HLS Plume Field unless protected by terrain or located outside the interaction zone." `[20260000972, Deployed Surface Instruments]`
4. Watkins et al. (2021): Surveyor III "was positioned in a crater slightly below the main spray of dust from the Apollo 12 exhaust plume. Had Surveyor III been exposed to the direct spray, the damage would have been orders of magnitude greater" `[arXiv p4]`. This is the only observation of terrain shielding.
5. KSC poster (2021): "while local topography or artificial berms may mitigate trajectories with low initial angles, it remains important to place tight constraints on the potential launch angles" `[20210016051]`.
6. KSC slides (2022), "Mapping Lunar and Lander Plume Ejecta Trajectories to Lunar Surface Elevations" (the title in the NTRS record) `[20220005413]`: ballistic paths matched to terrain profiles to draw ejecta rings (read by note 03, not re-read here).
7. Lunar Innovation Park (2026): "A low-fidelity PSI ejecta trajectory simulation was conducted using Lunar UNcrewed EXplorer Tool (LUNEXT) (an internal NASA tool) ... a simulated landing event at the Connecting Ridge (with ejecta velocity of 1 km/s and angle of 3°). The image illustrates the potential wide extent of ejecta across the Moon's south polar region. A simplified PSI ejecta barrier ... effectively protects a large region behind the structure." `[20260000624 p5-6]`. **NASA has an internal tool that traces ejecta over south-pole terrain.** It is not public and the paper shows one case at one speed and one angle.
8. Common Habitat study (2023): "the actual needed separation distance is heavily influenced by terrain and would thus be a variable specific to the selection of both landing and habitation zones" `[20220018787 p3]`.

MSFC also states that its plume tools "are currently being used to support lunar site planning needs" and lists "Excessive cratering/slopes for landing reusability" among the outputs `[20240011435 slides 7, 9]`.

## 4. Landing and surface operations rules that exist in NASA documents

**REQ** = the document says "shall", "must" or "required". **PLAN** = intended operation in a concept of operations. **REC** = recommendation. **OPT** = an option offered. **TBD** = left open in so many words.

### 4.1 EHP Integrated ConOps (20260000972), by section title

Landing and ascent:
- PLAN: before crew arrival "the LTV is commanded to traverse to a location outside of the landing range accuracy and plume impingement of the HLS, yet still to be within range to video the HLS descent and landing <FWD-EHP-10033-011>" [Prep for Crew Arrival]. The forward-work item reads "Positioning the LTV in such a way that it will be out of range of plume impingement but also able to image ascent/descent may be difficult. Follow plume impingement work." **TBD**.
- PLAN: "Both the LTV and the PR are teleoperated to a location outside of the plume impingement and landing accuracy zones to video descent and landing. They will then be commanded closer to the HLS lander to perform remote visual inspections of the lander and landing site" [DRM 6 Crew Landing Operations].
- PLAN: after the crew boards, "the LTV will be remotely driven to a safe distance from HLS to protect for emergency aborts or nominal HLS departure" [DRM 5 Post EVA].
- REQ: "The chosen landing site must be situated outside any blast zone that could impact the ISH and, crucially, must be within a 10-kilometer walk-back range to the HLS." [DRM 7 EVAs from Initial Surface Habitat without LTV]. No size is given for the blast zone.
- PLAN: cargo lander emissions "would be pointed away from crew such that Keep Out Zones may not be required" [DRM 6: Lunar Surface Cargo Lander].

Distances (all tied to getting the crew back, none to plume):
- PLAN: on foot "up to 2 km away from HLS"; REQ: "The EVA crew must have the ability to return safely to the interior of a pressurized vehicle within a one-hour window" [DRM 3].
- PLAN: with the LTV "up to 10km away from HLS", crew "within ~500m" of it [DRM 5 EVA]; "a 5-hour walk back ... approximately 10 km when walking at a pace of 2 km/hr" [Lunar Walk Back Distance with LTV].
- PLAN: "If the PR and LTV are within close proximity, the maximum radial distance can be extended to 20 km. If the PR and LTV are not within close proximity, the distance remains 10 km." [DRM 6 Drive Back Distance]. "Close proximity" has no number.
- PLAN: "The ISH is not relocatable and could be up to 10 km away from HLS."

Vehicle separation and traverse rules:
- **TBD**: "flight rules will govern separation distances and/or times required to be maintained between cooperatively operating vehicles"; "The relative distance between LTV and PR will be specified in flight rules based on conditions such as terrain, natural lighting, science objectives" [DRM 6 LTV-PR Cooperative Exploration Overview]. "Flight rules will govern dual rover manual operations ... as well as rover teleoperations when the PR crew are in the vicinity of the teleoperated rover" [LTV Collision].
- PLAN: "the vehicles will stagger their outbound traversing"; the LTV may "arrive at the next recharge location and begin recharging itself before the PR continues" [DRM 6 LTV-PR Cooperative Exploration and Crew Contingency Protection].
- PLAN (uncrewed): "the rovers are not expected to remain in close proximity to each other during uncrewed periods ... because the rovers will be at lower risk of collision, shadowing one another, or obstructing one another's paths (for example, if one rover becomes stuck)" [DRM 6: Uncrewed PR Mission Excursion Objectives].
- PLAN: "When uncrewed, the vehicle will traverse to a selected waypoint or along a planned closed-loop route. It will navigate in a manner that ensures vehicle safety by avoiding both perceived hazards as well as pre-established keep-out zones ... If the vehicle cannot find a safe path to the waypoint, or reactive safety checks exceed limits, it will stop and wait for ground or remote operator intervention before continuing." [Autonomous, Remote, and Manual Operations on Lunar Surface]
- PLAN: "A control hierarchy will be in place to prioritize crew manual operation over autonomous, semi-autonomous, or remote operations." [same]
- PLAN: both rovers "will have automatic hazard detection and annunciation systems ... to identify hazardous terrain and other objects on the surface, including the crew and other rovers" [LTV Collision].
- REQ: "The LTV and PR are required to be at least 1-fault tolerant to catastrophic hazards" [Integrated Contingencies].
- ASSUMPTION: "an average actual-path-to-radial-distance ratio of 1.3:1"; the PR should drive "a minimum actual path distance of 18 km (13.8 km x 1.3 = 17.9 km) on a single charge" [DRM 6].

Lost communication:
- REQ: "If the LTV loses communication with Earth, it is required to execute all critical functions without communication with Earth." The same sentence is written for the PR.
- PLAN: behaviours the vehicle starts on its own include "Vehicle Safing in the Event of Unexpected Loss of Communications", "Hazard Detection and Response (including Collision Avoidance)", "Communications Signal Acquisition/Re-Acquisition and Relay".
- **TBD**: "The full definition of the order of operations in an unexpected loss of communication situation will be determined with input from LTV hardware provider details." No timer or fallback route is given for an uncrewed rover.
- PLAN: "flight rules may allow for continuation of the traverse under a degraded communication state, including LOS (loss of signal), for a specific period" (period not given).

Uncrewed periods:
- PLAN: uncrewed operation "4-8 months" a year; between crewed missions the rovers "(1) survive the lunar winter by relocating between hibernation points as needed; (2) relocate to a new exploration region ...; and (3) accomplish exploration objectives ... in an opportunistic fashion".
- REQ: "The LTV must also be able to 'follow the Sun' to allow for charging prior to periods of extended darkness".
- PLAN: "Until autonomous driving systems (e.g., collision avoidance), are fully checked out, remotely-operated driving speeds may be slower (e.g., approximately 1 km/day) than full-capability remote driving speeds." [DRM 6 Prep for Crew Arrival]
- Sharing between users, the only statement: "Industry has indicated the desire to use LTV for commercialization purposes which will be weighed with these seasonal periods and NASA utilization." No scheduling or priority mechanism is described.

### 4.2 HLS-IRD-010 Rev C (20260007769)

All **REQ**: section 2.5 above. Nothing on landing sites.

### 4.3 Lunar Landing and Operations Policy Analysis (20220015973), NASA OTPS, 30 September 2022

The closest policy document to P2 and P4. It is a study with options, not agency policy: its options are "inherently preliminary" `[p9]`, and wording moves between "could", "should consider" and "we recommend". It covers NASA and NASA-sponsored activity at the south pole "up to the establishment of a persistent human presence" `[p66-67]`. The findings come from interviews with NASA experts and seven partner agencies. Key content:

Landings:
- REC: "We recommend that missions increase the priority of obtaining PSI measurements when possible." `[p24]`
- OPT (REC in Table 5): "NASA could focus its investigations into this energy flux with the goal of identifying standoff distances from landing sites that will reduce the flux to tolerable levels. Mission planners could then refrain from landing craft within that distance from other operations" `[p59]`. The metric it proposes: "energy flux: the total energy transmitted by ejected particles at various distances from a landing site, taking into account the mass, velocity, and number of particles striking an object" `[p26]` (from an email by P. Metzger). No tolerable value is given.
- OPT: "NASA and partners should consider placing a priority on the development of landing and ascent infrastructure, such as prepared landing and ascent surfaces, in areas that are likely to experience multiple operations in close proximity." `[p60]`
- Finding: "Because of the substantial gaps in knowledge about PSIs, specific recommendations for lunar landings are difficult to provide." `[p25]`; "Absent accurate models, standoff distances will need to be larger than might be possible with accurate predictions." `[p28]`; "the hazards posed by landings to other ongoing operations will not materialize until multiple activities are occurring in proximity." `[p27]`
- Finding: "there is no distance that can entirely avoid the possibility of any impacts" `[p25]`.

Safety zones (Artemis Accords, section 11):
- Definition quoted from the Accords: "A safety zone should be the area in which nominal operations of a relevant activity or an anomalous event could reasonably cause harmful interference." `[p29]`. "they are not exclusion zones" `[p30]`: others "are to notify the creator of the zone before entering and consult in advance" `[p29]`. Zones are "temporary, ending when the relevant operation ceases" `[p31]`.
- OPT: "The design of safety zones could become a standard element of mission planning. Safety zones should be tailored to the specific circumstances of our activities, but also take into account the geographical and other features of the target site" `[p60]`.
- OPT: planners "identify a radius or other distance around each activity that can reasonably minimize (but likely not eliminate) those risks" `[p60]`, using a ten-item hazard checklist that includes "Regolith ejected from the surface as the result of rover travel or other movement" and "Shadowing caused by tall structures".
- Finding: "We are therefore unable to recommend a generalized design for safety zones." `[p31]`
- "Respect for safety zones entails designing overflight paths and descent trajectories in such a way as to avoid instantaneous impacts inside safety zones." `[p32]`

Moving across the surface:
- REC: "We recommend that mission planners optimize traversable pathways between landing sites and/or other sites of interest." `[p60-61]`
- OPT: "The creation and protection of 'transit corridors' in the south polar region could be considered." NASA could "(1) identify these corridors, (2) make their locations publicly known, (3) refrain from placing or disposing of equipment or facilities in these corridors ... and (4) request other space actors to exhibit the same restraint" `[p61]`. Sunlit corridors may be "as small as 20-40 meters wide" `[p36]`, from a model assuming "a fixed solar panel height of two meters above the surface and maximum speed of one to three kilometers per hour".
- REC: fixed facilities where vehicles operate should "be provided with visual and radio beacons and their locations made publicly known. In all cases, these facilities should be situated so as not to block mobile vehicles" `[p61]`.
- REC: on the Connecting Ridge ("approximately twenty-five by ten kilometers" `[p41]`), "exercising restraint when hardware is disposed in the area and consolidating operations sites when possible" `[p61]`.

Coordination between operators:
- REC: "develop mechanisms for consultation and coordination to deconflict operations on the Moon" `[p62]`.
- Finding: "ad hoc coordination on a mission-by-mission basis may be sufficient in the short and medium-term, but the adoption of standardized measures could ultimately reduce the need to engage in detailed coordination" `[p54]`. One partner agency held that "once three or more actors are involved, the difficulty of, for example, establishing overlapping safety zones, will compound" and asked whether one agency should act as a convenor "facilitating (but not deciding) solutions" `[p53-54]`.
- The operating area it has in mind: "fewer than ten sites ... contained within an area about 35km wide by 70km long" `[p17]`; "at least 22 lunar surface missions. Half of these ... in the Moon's south polar region" `[p2]`.
- Unknown: "It remains unclear how many U.S. and other activities will actually take place on the Moon close in time and space." `[p56]`

### 4.4 Lunar Surface Data Book, M2M-30044 Baseline (20250002845)

A reference, "not meant to be levied as a requirements document as a whole" `[p7]`; the governing environment specification is SLS-SPEC-159 (DSNE).
- **REQ-like**: "In the absence of surface infrastructure such as landing pads or berms that sufficiently mitigate landing hazards, detailed analyses must be conducted to assess plume-surface interaction effects for each vehicle, mission, and landing site." `[p41]`; "Mission planners must consider PSI effects in their own landing and ascent trade spaces ... and in operations near landing or ascending spacecraft." `[p42]`
- REC: the terrain-shielding and relocation advice quoted in section 3.6.
- **TBD**: "<TBD-30044-003>": "Discuss whether or not, or in what condition it is or is not, advantageous to travel the same path or land at the same location repeatedly" `[p44, p76]`. "<TBD-30044-002>": "desired and expected characteristics of the candidate south pole infrastructure locations" `[p76]`. Section 7.1 South Pole Exploration Sites and the hazard, illumination and Earth-visibility map sections are "Reserved".
- Definitions worth adopting `[p73-74]`: "Landing Ellipse | The dispersed area (either 3 sigma or 99%-tile) on the lunar surface where the is vehicle is estimated to land"; "Parking Lot | Larger area that can accommodate multiple landing ellipses"; "Vehicle Plume Ejecta | Material that has been moved across the surface because of engine firing".

## 5. Cargo, trafficability, driving under delay, power: the numbers

### 5.1 Cargo offloading and transfer

- Who offloads: "Landers are expected to offload cargo." "Rovers are not required to perform self-loading or offloading. There is no expectation that either LTV or PR load/unload payloads or cargo from the other." `[20260000972, DRM 6 Logistics Transfer Operations]`. "Cargo transfer to PR will be conducted via crew hand carry only. Neither telerobotic resupply, nor surface docking resupply methods are supported by PR." "Each supply event will require at least one full EVA." `[DRM 6 Two Crew Foundational Exploration]`. The PR carries "at least 14 days of cargo".
- Go/no-go tied to cargo: "the crew will not be committed to the surface until (1) the cargo lander(s) and associated contents are confirmed healthy ... and (2) the PR is confirmed able to receive these items" `[PR Inability to Support Cargo/Consumables Resupply]`.
- The Moon Base slides (August 2026) go further than the ConOps (February 2026): logistics rovers of "~2,000kg (cargo+carrier)" in Phase 2 and "primarily robotic" logistics in Phase 3 (section 2.2).
- Lander support after touchdown: 48 hours of 2 kW (HDL, section 2.5); the cargo lander's "LDE is only powered for two days and does not supply power to the Passenger payload" `[20260000972, DRM 6: Lunar Surface Cargo Lander]`.
- Cranes: LSMS-L35 "35 kg lifting capacity on the lunar surface at 2.25 m reach"; LSMS-L1000 "1000 kg lifting capacity at 8 m reach"; "Lander payload decks typically range in height from 1 m to 10 m off the ground, with payload capacities from 1 kg to 15,000 kg" `[20220013968 p2, p11]`. Protoflight LSMS: levels itself "up to ±15 degrees"; the largest group of payloads is "300 kg to 3000 kg, with a required reach of 5 m to 15 m" `[20210022100 p3, p6]`. LANDO's autonomy target: "management by consent" as the minimum, "management by exception" as the goal `[20210024207 p7]`.
- KSC's offloading trade study (keyword search only): cargo from "hundreds of kilograms to an estimated 6-14 metric tons" `[20220005086 p1]`; ramps were penalised for mass and because a ramp can "be blocked by a terrain obstacle" `[p10]`; factors to settle first include "surface transportation requirements to final staging area" and "handling interfaces and standards" `[p10]`. First-pass note 03 reported zero hits for cargo offloading; this paper and its duplicate record 20210023486 exist.
- Heavy transport: a chassis of "500 kg and a lunar payload capacity of 6000 kg, capable of traversing slopes up to 20 degrees"; "a 7,901 kg ATHLETE can lift and carry 15,000 kg on the Moon" `[20220018787 p6, p8]`.
- Not found: an offload time in minutes for any system; a measured transfer rate.

### 5.2 Trafficability and path wear

- Slopes at the pole (5 m baseline, poleward of 87° S): 0 to 5°: 25 % of area; 5 to 10°: 32 %; 10 to 15°: 23 %; 15 to 20°: 12 %; over 20°: 8 % `[20250002845 p39, Table 6.1-1]`; slope error "1.5 - 2.5°".
- Soil parameters "for Apollo LRV simulations" (Lunar Sourcebook; "not actual measured values"): n = 1; kc = 1400 N/m²; kφ = 830,000 N/m³; φ = 35°; c = 170 N/m²; γ = 2470 N/m³; K = 0.018 m `[20250002845 p40]`. "As of yet, no true 'Bekker values' have been collected on the lunar surface."
- Slip: "the LRV in Apollo 15 noted about 10% slippage during transit" `[p44]`.
- **Path wear**: "Expect a path traveled by foot, wheel, or track to change over repeated use as the act of stepping on or rolling over the regolith mixes, breaks down, casts aside, and packs down that top layer." `[p44]`. That sentence is all NASA has written; the discussion is TBD-30044-003. No rate, no rut depth, no number of passes. The focused searches for rutting and path degradation returned nothing.
- Apollo as-driven speeds (2 m/pixel terrain, Apollo 15 and 16): mean slope 5.6° and 4.5°; maximum slope 22.1° and 24.7°; mean speed made good 2.0 and 1.7 m/s; maximum 2.6 and 2.5 m/s; design speed "9 – 13 km/hr (2.5 – 3.6 m/s)"; "comparisons of SMG to the average slope and TRI did not result in any strong correlations" `[20250011301]`.
- Reference traverses `[20250002845 p50-68]`: Short Flat 1.3 km, under 50 m of elevation change, slope mean 3.3°, maximum 9.8°, described as "a maximum transport mass (cargo) over a shorter distance in the vicinity of fixed Artemis operating locations", between C1 (89.468° S, 222.6° E) and C2 (89.500° S, 222.1° E) on the connecting ridge; Long Gentle 46.6 km, maximum 20.2°, mean 4.0°, for "a vehicle three meters wide", avoiding "craters larger than 10 meters in diameter and blocks greater than 1 meter"; Long Challenging 47.8 km.
- Landing-site morphology of every successful landing so far: "NAC DTM slopes between 0° and 10°", terrain ruggedness "between 0.077 and 0.462 m", rock abundance "between 0.003 and 0.011" `[20200001796]`.

### 5.3 Driving under delay and human limits

- "approximately 1 km/day" for remote driving before autonomy is checked out `[20260000972]`; a teleoperated rover "will likely traverse slower than a manually operated one due to general remote operator caution, limited fields of view ... and Earth-Moon-Earth latency".
- Human response for emergency braking in a crewed rover: "Total Human Response Time + 95% Confidence Interval (CI): 1.6 s" to an audio warning; "3.5 s" by visual scan `[20250011439 slide 3]`; recommendation: "An incremental approach to planning traverses (distance, slope) and setting mean/max speed, with more modest initial plans". Apollo crew quoted: "[In] illuminated areas 10-12 km/hr is probably a good maximum speed" `[slide 12]`.
- Navigation accuracy on the vehicles: LTV "10-m ... absolute position and 5-deg absolute heading"; crew handheld "150 m/10deg" `[20260000972, Communications and Navigation]`.

### 5.4 Power and charging

- The PR "will not be capable of sending power to the LTV"; the LTV "has capability to receive power at a nominal voltage of 120Vdc and the Initial Surface Habitat will have the capability to send and receive power at 120Vdc" `[20260000972]`. No charge time, battery size or power in kW is given for either rover in the ConOps.
- Shadow: "A maximum of 150 hours of continuous darkness is presented as an appropriate design assumption for a mobile asset"; "Using an assumed MCD of 150 hours is not necessarily conservative" `[20250002845 p46-47]`; "A minimum shadow duration of 85 hours will be needed to complete a shorter traverse, ~10 km in distance, on the Connecting Ridge" `[p90]`.
- Grid figures: section 2.9. Users: habitat "~20kW (crewed) / ~2kW (un-crewed)"; ISRU "60+ kW" `[20230002896 slide 15]`. Cable carts in the Common Habitat study "deploy up to 200 meters of cable" to power landers `[20220018787 p3]`.
- A relay rover concept: LSR-Mobile gives "5G and UHF surface communications for Artemis assets at distances up to 5 km" `[20230012703 p2]`.
- Not found: any NASA document on scheduling several rovers at one charge point.

## 6. Site selection, illumination, navigation and time

Note 12 (the site navigator reference) is in the folder; note 13 was not when this was written. What NTRS adds:

- **Illumination.** "the highest the sun gets above the horizon in the lunar south polar region is 7.5 degrees"; the Sun moves "approximately 12.07 to 12.31 degrees in 24 hours" `[20250002845 p46]`. "there is no site with 100% illumination on the Connecting Ridge" `[p90]`. Illumination products: "60 m/pixel for latitudes above 85", 5 m on request, "solar illumination at 5 m above the surface" `[p36-37]`. South-pole illumination shifts "approximately 2-3 weeks per year" `[20250011660]`.
- **Terrain products.** LOLA 5 m grids: "97 individual 20 x 20 km fields with 2 km overlaps", "median RMS-Z error 0.30 to 0.50 m", "fraction of interpolated 5-meter pixels ... (about 90%)" `[20250002845 p29-30]`. NAC stereo: "2 to 4 meters per pixel", stereo covers "approximately 3% of the lunar surface". "traverse design should start with the highest resolution digital elevation model ... 1-5 m/pixel" `[p51]`; one cannot "eliminate the risk that hazards up to 1m diameter still exist on the traverse" `[p67-68]`. The KSC site designers say the same of pads: 5 m data "is of limited value when designing a site that spans only 115 m in diameter with sub- meter features" `[20260000624 p4]`. For P4 this means that berm-scale shielding (2.5 m) cannot be read from the 5 m terrain; only hills and crater rims can.
- **Sites.** 26 sites of interest with coordinates "accurate to 5 to 10 meters" `[20250002845 p48, p75]`, for example "R01 or Site01 | Connecting Ridge | -89.4632 | -137.49". Artemis III: nine candidate regions (Peak near Cabeus B, Haworth, Malapert Massif, Mons Mouton Plateau, Mons Mouton, Nobile Rim 1, Nobile Rim 2, de Gerlache Rim 2, Slater Plain); "more than one landing regions must be maintained"; surface stay "approximately 5.75 to 6.25 days"; the list "does not affect site selection for Artemis IV and later" `[20250011660]`. No NTRS record names the Moon Base site.
- **Line of sight** as a siting input: 20260009503 (section 2.9) and the Celestial Mapping System, which does "3D line-of-sight (LOS) and visibility analysis" with a "2-meter-tall" observer `[20250009664]`.
- **Grid coordinates.** The Lunar Grid Reference System: a 25 km grid; crews use a condensed form, "6-character ACC coordinate achieves 10x10-meter precision"; maps carry "100-meter ACC grids" `[20250002180 slide 8]`. The ConOps expects "a grid coordinate system (similar to the Military Grid Reference System (MGRS))". The Data Book's own appendix on it is empty (FWD-30044-015). A P3 position field could carry an ACC string beside metres.
- **Reference frame.** LunaNet Applicable Document 5 will name the "International Lunar Reference Frame (ILuRF)", a principal-axes frame from three ephemerides, with a transformation to a mean-Earth frame "(DE421_ME (TBD))" `[20260001017 slide 6]`. The Data Book does not choose a frame `[20250002845 p93]`.
- **Time.** NASA's February 2026 position: a lunar time scale with "Traceability to Coordinated Universal Time (UTC)", "Resilience to loss of contact with Earth", referenced "to the equipotential surface", which "Supports differential corrections from the surface"; open questions include "the equation that represents the translation from lunar time ... to UTC" and who will be "responsible for coalescing inputs for establishing the lunar time reference (akin to BIPM's role for UTC ...)" `[20260001020 slides 3-5]`. The Artemis timing paper: clocks drift apart by "tens of microseconds per day" if relativity is ignored, and missions will "initially use mathematical representations of lunar time for surface system operations by the second lunar surface mission" `[20250003455]` (keyword search only). The ConOps names "Network Time Protocol Version 4 (NTPv4)" on the surface network. The phrase "Coordinated Lunar Time" still returns no relevant NTRS record.
- **Relay build-up**: section 2.3.

## 7. What this adds for LunarHaul beyond notes 03, 05 and 08

### 7.1 Numbers to adopt (each with its quote in the sections above)

| Use | Number | Source |
|---|---|---|
| Ejecta elevation, default band | 1° to 3° | `[20120000657 p1]`, `[arXiv p2]` |
| Ejecta elevation, sweep | up to 8.1° (Apollo 15 mean), 15° (review bound), 22° (Apollo 15 blow-out) | `[20120000657 p1]`, `[20210016051]` |
| Ejecta elevation depends on thrust and on local craters | qualitative | `[20120000657 p2]`, `[20120000658]` |
| Dust speed band | 400 to 2,500 m/s; sweep 100 to 3,000 m/s | `[20120000657 p1]`, `[20240011511]`, `[arXiv p2]` |
| NASA's own site-study case | 1 km/s at 3° | `[20260000624 p5]` |
| Large particles | 1 to 10 cm reach 1.5 km; rocks of 10 to 15 cm are lofted | `[20220015973 p22]`, `[20120000657 p2]` |
| Range limit | none for dust; 1.5 km for centimetre pieces; 2 km heritage boundary | `[20220015973 p19, p25]` |
| Onset altitude | 30 to 40 m | `[arXiv p2]` |
| Eroded mass, Apollo class | 2 to 26 t; 2,600 kg and 1,800 kg for Apollo 12 | `[20250002845 p42]`, `[20230012298]` |
| Scaling with lander mass | exponent 1.77 | `[20205003590 Eq. 1]` |
| Landing accuracy by class | CLPS 100 m ellipse; HLS 100 m and 50 m radius; 5 m with landing aids | `[20220015973 p15]`, `[20260000624 p8]` |
| Berm and pit geometry | 2.5 m berm, 0.8 m pit, 8 m stand-off for secondary ejecta, 20 m spacing | `[20260000624 p8-9]` |
| Separation assumptions in print | 1 km ("common assumption"), 2 km (heritage), 3.5 km (habitat study) | section 3.4 |
| Logistics rover | about 2,000 kg cargo plus carrier, pallets | `[20260006979 slide 14]` |
| HDL cargo | 15 t; envelopes 6.35 × 8.8 m and 4.57 × 7.8 m; 48 h of 2 kW after offload readiness; 210 days in transit | `[20260007769 p11-12]` |
| Remote driving before autonomy | about 1 km/day | `[20260000972]` |
| LTV and PR on one charge | 26 km and 18 km actual path (ratio 1.3 to radial) | `[20260000972]` |
| Crew rescue radii that bound where pads and rovers can be | 2 km on foot, 10 km with LTV, 20 km with LTV and PR together | `[20260000972]` |
| Slope distribution at the pole | 25 / 32 / 23 / 12 / 8 % in 5° bins | `[20250002845 p39]` |
| Apollo speed made good | 2.0 and 1.7 m/s mean | `[20250011301]` |
| Shadow survival | 150 h (LTV); 85 h minimum for a 10 km ridge traverse | `[20260006979 slide 8]`, `[20250002845 p90]` |
| Surface coordinates | 10 m (ACC, LTV navigation, PNT threshold) | `[20250002180]`, `[20260000972]`, `[20260008640 p6]` |

### 7.2 Prior work each paper must cite

- **P4 (terrain-aware closures and pad siting).** Immer, Lane, Metzger and Clements for the angles (20120000657; journal versions 2011); Lane and Metzger 2015 for the Apollo 12 erosion rate; Wittal et al. AAS 20-511 (20205003590) for the only hazard-versus-distance law, with the caveat in 3.3; Batcheldor, Mantovani and Wittal 2021 (20210016051) for closed-form ballistic ranges and the remark on topography; **the KSC 2022 slides that map ejecta onto terrain profiles (20220005413) and the Lunar Innovation Park paper with its LUNEXT terrain run and berm design (20260000624, Gelino et al. 2026)**; the Data Book sentence on topographic shielding and relocation (20250002845 p42); the OTPS 2022 study (20220015973) for energy flux as the metric, stand-off combined with landing radius, and the warning on secondary ejecta; Watkins et al. 2021 (arXiv 2102.12312) for the open question and for Surveyor III in its crater; Fontes, Mantovani and Metzger 2022 (Acta Astronautica 195, cited by OTPS; not on NTRS, not read here); the MSFC tool chain for site planning (20240011435); the IAC-26 programme paper for the statement that the Moon Base will use "careful site selection" and berms (20260008640 p5).
- **P2 (traffic and landing rules).** OTPS 2022 for safety zones, transit corridors, beacons on fixed facilities and the convenor idea; the EHP ConOps for the relocation of rovers before landing and ascent, the stop-and-wait rule, the control hierarchy and the deferral of separation distances to flight rules; the Data Book's TBD on repeated use of a path or landing site; the IAC-26 paper on landing-site reuse and decommissioning.
- **P1 (marketplace).** The EHP ConOps sentence on commercial use of the LTV; the Moon Base Surface Robotics slides for pallets, 2 t logistics rovers and "primarily robotic" Phase 3 logistics; KSC's offloading trade study (20220005086); the swarm report for the state of flown task allocation (MILP with distributed consensus on Starling; a central planner on CADRE) and for the fact that it reviews no market method; the July 2026 gap list that ranks "Payload Offloading, Handling, and Manipulation" second.
- **P3 (message protocol).** The EHP ConOps requirement to "execute all critical functions without communication with Earth" and its undefined order of operations; rovers as 3GPP base stations and relays; NTPv4; the element-manager diagram in 20260008416; the swarm report's call for "an open standard" between swarms and for negotiated collision avoidance; the lunar time and reference-frame slides.

### 7.3 Where this contradicts or sharpens `.team/PLAN-phase7.md` sections 2 to 4

1. **Section 2.2, "Terrain as a shield ... Nobody asks what the vehicles on the ground should do, or sites pads at a real base against haul cost."** Too strong. NASA's Data Book already tells assets to use topography and mobile assets to relocate; the ConOps already moves the rovers out before every landing and ascent; OTPS already proposes zones shaped by ridges and siting inside craters; KSC has traced ejecta over south-pole terrain with an internal tool and designed berms against it. What remains unpublished, as far as NTRS shows: a closure rule in time and space for traffic computed from terrain, its cost to cargo delay, and pad siting traded against haul distance on a real terrain model. The novelty sentence should be narrowed to that and should cite the eight items in section 3.6.
2. **Section 3, "NASA's only printed rule is distance ('>1,000 m')."** NTRS has several more distances (section 3.4): 2 km and 0.5 km (heritage), 1 km "a common assumption", 3.5 km (a study), about 20 m with berms, and NASA's statement that a blanket 2 km has "no technical basis". The plan's sentence should say "the only figures in print are distances".
3. **Section 3, part 1: "A place is exposed if any path passes through the height of an asset" and H17's "exposure index 0".** Three published points cut against treating a geometric shadow as safe: secondary ejecta ("even geographic features such as mountains, craters, and berms will not provide absolute protection"; KSC keeps 8 m behind a berm for that reason); angles are not confined to 0° to 3° (8.1° mean on Apollo 15, above 22° in a blow-out, and "Landing events which occur on hills may affect a broader area"); and dust above about 1.68 km/s travels around the Moon and falls back from above (Wittal's fall-back law). H17 should be stated for a named angle and speed band, with the 15° and 22° cases reported, and the papers should say "shadowed from direct, first-flight ejecta", not "safe".
4. **Section 3: "the count of vehicle-steps inside an exposed place during a window (which must be zero under both rules)".** NASA's ConOps wants the opposite for at least one vehicle: the LTV and PR are placed "within range to video the HLS descent and landing". A terrain rule that also keeps line of sight to the pad would match the operation NASA describes; this is a new, checkable requirement (shadowed from ejecta and in view of the pad at once are in tension, as FWD-EHP-10033-011 says).
5. **Section 3, "5 m terrain".** Berm-scale relief is below the data's resolution (section 6). The method can claim hills and crater rims, not pads' own berms; berms should enter as an added parameter using the KSC geometry.
6. **Section 2.1 vehicle limits: "6 km a day when driven from Earth".** The ConOps gives "approximately 1 km/day" until autonomous driving is checked out. Both figures should be carried, the lower one for early Phase 1.
7. **H21: "haulers of 1,500 kg".** NASA's August 2026 slides give "up to ~2,000kg (cargo+carrier)" for the first logistics rovers and pallets as the unit of cargo; Phase 3 adds pressurized modules of about 4,000 kg and handling above 5,000 kg. The scenario pack should use pallet-sized jobs and state the carrier mass assumption.
8. **Section 2.1 phase years.** The NTRS slides (August 2026) say "NOW - 2029", "2029 - 2032", "2032 - BEYOND" with 21, 24, 28 landings; the pairing is now confirmed from the slide's layout. This agrees with the plan's own caveat.
9. **Section 2.2, "How vehicles share a route: nothing for the Moon beyond a three-page policy paper."** Add the OTPS 2022 study: transit corridors 20 to 40 m wide, kept clear of equipment, with beacons on fixed facilities; and the ConOps reason for keeping uncrewed rovers apart (collision, shadowing, blocking a path).
10. **Section 2.2, "A rover message standard that works with no Earth link: nothing."** Still true on NTRS. The ConOps makes it a requirement on each vehicle and leaves the procedure undefined; the swarm report asks for an open inter-swarm standard and names none.
11. Nothing on NTRS contradicts H18 to H20 or H22. H22 has support: "follow the Sun", hibernation points, and the 85 and 150 hour figures are NASA's own framing.

### 7.4 Gaps we could answer

Each is stated by NASA as open, with the place it says so:
- The stand-off distance as a function of terrain, lander class and landing accuracy: "have not yet been defined" `[20260000624 p6]`; OTPS options 2 and 8 `[20220015973 p59-60]`; white paper question `[arXiv p7]`.
- Whether to reuse a landing site or a path: TBD-30044-003; "Are hazards mitigated or increased with repeated landings/launches?" `[arXiv p7]`; site reuse and decommissioning planning `[20260008640 p5]`.
- Where the rovers should stand during a landing so that they are out of the plume yet can film it: FWD-EHP-10033-011.
- Separation distances and times between cooperating vehicles: deferred to flight rules that do not exist.
- The order of operations after loss of communication for an uncrewed rover.
- How commercial use of a shared rover is "weighed" against NASA use: one sentence, no mechanism.
- Transit corridors: where they are, how wide, and what it costs to keep them clear `[20220015973 p61]`.
- Characteristics of the infrastructure locations at the pole: TBD-30044-002.

## 8. Source list

All opened on 2026-12-04. Status: **F** read in full; **F\*** read in full by a delegated reader, quotes re-checked; **P** read in part (pages named); **K** keyword search only; **N** downloaded, not read; **X** failed. The register has one row per record with the same status.

| NTRS id | Title (short) | Document date | Status |
|---|---|---|---|
| 20260009536 | Building the Moon Base | 2026-10-14 | P: all text; slides 6-8 viewed; two videos and slide 5 pictures not viewed |
| 20260006979 | Moon Base Surface Robotics | 2026-08-05 | F (text of 22 slides; slide 5 layout from the file; two scene pictures viewed) |
| 20260009538 | Utility and Infrastructure for the Moon Base | 2026-10-14 | F |
| 20260008640 | Addressing the Environmental Challenges ... Lunar South Pole (IAC-26) | 2026-10 | F |
| 20260007769 | HLS-IRD-010 Rev C, HDL System to Cargo IRD | 2026-04-29 | P: p1-12 in full; p13-24 requirement statements |
| 20260000972 | EHP Integrated ConOps, EHP-10033 Rev D | 2026-02-24 | F\* |
| 20260005089 | Multi-Agent Swarm State of the Art Report | 2026-06 | F\* |
| 20260008416 | Autonomous Operations on the Moon | 2026-09 | F |
| 20260007150 | Moon Base Transportation – Deliveries to the Lunar Surface | 2026-08-31 | F |
| 20260008800 | Moon Base Induced Environments (poster) | 2026-10-05 | P (first 2,600 characters; in full in note 03) |
| 20260000624 | Lunar Innovation Park – Site Plan and Bulk Regolith Feature Design | 2026 | P: p1-2, p4-9 of 15 |
| 20260000627 | Lunar Innovation Park – Initial Surface Infrastructure | 2026 | K |
| 20260009503 | Line of Sight Visibility on the Lunar Surface (poster) | 2026 | F |
| 20260008717 | NASA's Human Landing System (status paper) | 2026 | K |
| 20260000074, 20260004959 | NASA PSI investments; PSI testing | 2026-01; 2026 | K |
| 20260004351 | PSI Ejecta Speeds, Human-Class Lander Ground Test | 2027-01 (meeting) | P: p1-3 |
| 20260002608 | PEKEER | 2026 | P |
| 20260002707, 20260004025 | Lunar power grid; power distribution | 2026 | K |
| 20260001020, 20260001017 | Lunar timing needs; reference frames | 2026-02-11 | P: slides 1-6; 1-7 |
| 20260006278, 20260006374, 20260008411 | Maintenance; refueling test; LARA-CRAFT | 2026 | K, K, P |
| 20260004665 | Enhanced Topography Models ... Shape-from-Shading | 2026 | X: no text layer |
| 20260009350 | PSI-Net | 2026 | X: no file |
| 20260002724, 20260002816, 20260010077, 20260008758, 20260007688, 20260005673, 20260002415, 20260001012, 20260008871 | slide sets and others | 2026 | N |
| 20250002845 | Moon to Mars Lunar Surface Data Book, M2M-30044 | 2025-03-18 | F\* |
| 20250011301 | Apollo LRV As Traversed Performance Metrics | 2026 (LPSC abstract) | F |
| 20250011439 | Human Sensorimotor Limitations for Lunar Rover Driving | 2025 | K; slides 3-4 in full |
| 20250011660 | Artemis III Site Selection Update | 2026 | P |
| 20250009664 | Terrain Obstruction and Visibility Analysis (CMS) | 2025 | F |
| 20250002180 | Lunar Grid Reference System Overview | 2025 | K |
| 20250003455 | Artemis Integrated Timing Architecture | 2025 | K |
| 20250010922, 20250010973 | SCALPSS 1.1 terrain measurements; overview | 2026-01 | K |
| 20250011152 | Lunar Landing and Launching Pad Design Considerations | 2025-12-02 | K |
| 20240011435 | PSI Modeling for Lunar Site Planning and Design Applications | 2024-09 | F |
| 20240008942 | Plume Surface Interaction Modeling | 2024-07-23 | F |
| 20240011511 | Mechanisms of Ejecta Streak Formation | 2024 | P |
| 20240014431, 20240003511 | GGFS ejecta validation; hybrid model slides | 2025; 2024 | K |
| 20230012298 | Overview of PSI Testing and Research | 2023-08-24 | K |
| 20230013532, 20230015629 | Hybrid CFD/engineering erosion model | 2024; 2023 | K |
| 20230012703 | Lunar Surface Relay – Mobile | 2023 | K |
| 20230002896 | NASA Lunar Surface Operations & Power Grid | 2022-03-29 | K |
| 20230012255 | Near-Term Policy Considerations for Lunar Missions | 2023 | F\* |
| 20220015973 | Lunar Landing and Operations Policy Analysis (OTPS) | 2022-09-30 | F\* |
| 20220019034 | same, conference abstract | 2023 | F\* |
| 20220018787 | Surface Transportation of the Common Habitat | 2023 | K |
| 20220005086 | Lunar Surface Cargo Offloading Concepts | 2022 | K |
| 20220013968, 20210022100, 20210024207 | LSMS-L35; protoflight LSMS; LANDO | 2022; 2021; 2022 | K |
| 20220010599 | HLS approach direction to a south-pole site | 2022 | K |
| 20220000334 | In-situ pad construction, regolith-polymer | 2022 | K |
| 20220010984 | Introduction to PSI | 2022 | K |
| 20220005413 | Mapping Lunar and Lander Plume Ejecta Trajectories to Lunar Surface Elevations | 2022-04-26 | N here (read by note 03) |
| 20220004927 | Uncrewed Lunar Surface Operations and Support Activities | 2022 | X: no file |
| 20210022361 | Surface Systems Capability Gaps | 2022 | K |
| 20210021530 | PSI: Surface Excavation and Construction Impacts (Munk) | 2021-08-20 | F |
| 20210016051 | Lunar Regolith Trajectories as a Result of PSI (poster) | 2021 | F |
| 20205003590 | The Behavior of High-Velocity Dust Generated by Lander Plumes (AAS 20-511) | 2020 | P: p1-10 of 12 |
| 20205007525 | Understanding the Impact of High-Velocity Dust (poster) | 2020 | F |
| 20205008550 | Lunar Landing and Launch Pad Construction: Concepts and Criteria | 2020 | K |
| 20200001796 | Morphologic Parameters for Successful Lunar Landing Sites | 2020 | P |
| 20150000173 | Image Analysis Based Estimates of Regolith Erosion | 2014 | K |
| 20120000657 | Apollo Video Photogrammetry Estimation of Plume Impingement Effects | 2008 | F |
| 20120000658 | Modification of Roberts' Theory | 2008 | F |
| 20120008778 | Lunar Rocket Exhaust Phenomenology | 2012 | X: images only |
| 20120008644 | Trajectory Modeling ... Multi-Engine Rocket Plume | 2012 | X: no file |
| arXiv 2102.12312 | Watkins, Metzger, Mehta et al., Understanding and Mitigating Plume Effects (decadal white paper) | 2021-02-24 | F (p1-7; p8 is references) |
| baas.aas.org/pub/2021n4i089 | same, journal page | 2021-05 | X: HTTP 403 |
| 19 further records | downloaded, not read (listed in the register) | various | N |

## 9. What failed, was not done, or should be checked

- **Abstracts of all focused-search hits were not read.** 951 records were found; titles were read; 99 documents were opened. A relevant paper with an uninformative title may have been missed.
- **1,331 register rows carry a relevance mark from the title only**, assigned by a keyword rule.
- **Four long documents were read by delegated readers.** Their quotes were spot-checked (57 checks, all found), not all of them.
- **Many documents were searched, not read** (status K): numbers were pulled from sentences that matched a keyword and a unit. A statement phrased without a number, or a number in a table that the text extraction broke up, will have been missed. The cargo offloading trade study (20220005086) and the Artemis timing paper (20250003455) deserve a full read.
- **Figures were not readable** in any PDF: the range diagrams in the ConOps, the traverse profiles in the Data Book, Figures 4 to 6 of the policy analysis (including "Current State of Knowledge Regarding PSIs"), Wittal's impact-distance plots.
- **Building the Moon Base**: the two videos (153 MB of the file) and slide 5's photographs were not viewed. The three site-layout maps were viewed at reduced size; icon counts are by eye.
- **Not on NTRS and not obtained**: HLS-RQMT-007 (HDL requirements) and HLS-CONOP-007 (HDL ConOps), where landing accuracy and site constraints for the cargo lander would be; EHP-10140 (operational ground rules and constraints); LTV-CONOP-001; NASA's 2011 "Recommendations to Space-Faring Entities" (quoted here only through the 2022 study); Fontes, Mantovani and Metzger 2022; Lane and Metzger 2015; Metzger 2024 (Icarus 417); the LUNEXT tool; the full paper behind 20260004351.
- **The Watkins white paper's journal page** was blocked (HTTP 403); the arXiv copy, version 1, was read. Differences between the arXiv and published versions, if any, are unknown.
- **NTRS dates.** Harvested reprints carry harvest-year publication dates; counts "by year" for 2026 are inflated by about 150 science reprints.
- **HLS-IRD-010** is marked not approved for public release while served publicly.
- **Internal inconsistencies in sources, reported as found**: Surveyor III at 155 m or 180 m from Apollo 12; Wittal's particle count and impact energy against its stated grain size, and 10 t against 40 t for the same 8 impacts; CADRE's flight date within the swarm report; the reactor in Phase 2 on a map and in Phase 3 in the IAC paper; slopes that "do not exceed 11" degrees in the text against table maxima of 20.5° and 28.3° for the Data Book's illuminated traverse `[20250002845 p55-59]`; crew-to-PR distance "~500m" in text and "up to 2km" in a caption of the ConOps.
