# 06. The Moon Base Challenge resources, read in depth

Second-pass research note for LunarHaul (P1 logistics marketplace, P2 traffic and landing rules, P3 rover message protocol, P4 terrain-aware landing closures and pad siting). Everything here was opened on 2026-12-04. Text in quotation marks is copied exactly from the source. Each number is followed by a source tag in square brackets; the tags are resolved in section 9. Conversions and sums that are ours are marked "(our conversion)" or "(our sum)". Nothing is from memory. The register of every resource found is `register/A_challenge.csv` (181 rows).

Note 04 (sections 1 to 3) already holds the challenge rules and the exact text of the six topic pages. This note does not repeat them. It reports what the linked resources themselves say.

Contents: 1 Coverage. 2 Surface Mobility. 3 Communication Networks. 4 Power. 5 Astronaut Safety. 6 Habitat Construction. 7 Life Support. 8 What this adds for LunarHaul. 9 Source list.

---

## 1. Coverage

| Group | Found | Read in full | Read in part | Abstract or title only | Listed, not opened | Failed |
|---|---|---|---|---|---|---|
| Challenge site pages (16 pages plus one alias address) | 17 | 16 | 1 | 0 | 0 | 0 |
| Resources linked from the site (first level) | 73 | 51 | 10 | 6 | 0 | 6 |
| One level further (linked from those resources) | 91 | 24 | 17 | 2 | 47 | 1 |
| **Total** | **181** | **91** | **28** | **8** | **47** | **7** |

How links were collected: each site page was loaded in the browser and every `a[href]` was read with a JavaScript query, so links without visible text were not missed. The six topic pages carry 73 distinct outbound links between them and the guide, about, home and registration pages.

What "read in part" means is stated row by row in the register. The main cases: the rules page (re-fetched and spot-checked; its full text is in note 04); the 112-page NESC life-support memorandum (executive summary and findings only); the 53-page habitation memorandum (surface-habitat ground rules and Appendix A); the 2026 shortfall list (shortfalls 1 to 5, 13 to 16, 19, 22, 24 and 28 in full, the rest by title); the LunaNet specification (133 pages: pages 1 to 19, sections 3.3, 3.4, 4.5, Appendix D and the open-items table) and the relay requirements document (74 pages: service volumes, every requirement statement in section 3 and tables 3-1 to 3-12).

Failed (7), with reasons:

1. JPL CADRE page, https://www.jpl.nasa.gov/missions/cadre : HTTP 403 from CloudFront, in the browser and to one plain curl. NASA's own CADRE page and the TechPort record were read instead.
2. JPL MoonFall page, https://www.jpl.nasa.gov/missions/moonfall/ : same 403. MoonFall facts below come from two NASA pages.
3. JPL "Hello Universe" article: same 403. The same article was read at its nasa.gov address.
4. Nokia newsroom release on the 2025 lunar 4G test: HTTP 403 in the browser and to one plain curl. **This is the one loss that matters:** it is the only linked source for the measured result of the first cellular network on the Moon. Only NASA's one-sentence summaries are available (section 3.5).
5. "Moon to Mars Architecture White Papers" as linked from the research guide, https://www.nasa.gov/moontomarsarchitecture/white-papers/ : HTTP 404. The link on the challenge site is broken. The live index is https://www.nasa.gov/architecture-white-papers/ (HTTP 200, 35 PDF links counted).
6. Google Scholar: HTTP 429 (automated-traffic block). It is a search tool and was not needed.
7. A second-level news item, "NASA Provides Updates on Moon Base Cargo Landers, Tech Demonstrations": its headline is shown on NASA's IPEx page; the address guessed from the headline returned 404 and the true address was not captured.

Not opened (47): third-level documents (for example the Lunar 3GPP study final report and four propagation reports), vendor pages, podcasts, a video, older IPEx presentations and several TechPort records. Three LCRNS papers were downloaded but not read. All are in the register as `listed_not_read`.

One TechPort note: the public API returned the whole portfolio (21,230 records) regardless of the search text. One copy was filtered locally to 119 lunar-surface records and then deleted. Thirteen of those records were read.

---

## 2. Surface Mobility

### 2.1 The resources, one by one

**Lunar Mobility Drivers and Needs** (2024 white paper, 5 pages) [MOB24]. Read in full.
- Why cargo must move: "Separation from lander shadowing (tens of meters)"; "Lander blast ejecta constraints (>1,000 m) due either to separation between the lander and existing infrastructure or lander ascent"; "Support for aggregation of elements in ideal habitation zones from available regional landing areas (up to 5,000 m)" [MOB24 p.1].
- "Current capabilities planned for lunar surface operations are limited to transporting approximately 1,500 kg of cargo." [MOB24 p.1]
- "Traverses from landing zones to habitation zones could encounter slopes of up to 20 degrees." [MOB24 p.3] "Slopes of more than 10 degrees are common at the lunar South Pole (analogous to unimproved mountain passes)" [MOB24 p.4].
- Masses: demonstrations "in the 500-to-2,000 kg range"; logistics "2,000 to 6,000 kg per crewed surface mission"; habitation systems "in the 12,000-to-15,000 kg range"; the LTV "is limited to 800 kg of uncrewed cargo mass"; the Apollo rover held "an additional 490 kg" [MOB24 p.3].
- The gap: "current demand and mobility capacity are mismatched on the order of 1,000 to 15,000 kg per asset for ranges of 50 to 5,000 m." [MOB24 p.3] (The Key Takeaways box says "ranges of 5 to 5,000 m" [MOB24 p.5]; the two differ inside one paper.)
- How often: "from single operations for large elements to multiple trips per year for logistics containers" [MOB24 p.4].
- Scaling: "Wheel and soil interactions for large mobility systems do not scale linearly with transported mass ... Transportation becomes exponentially more difficult at the upper end of the mass range." [MOB24 p.4]
- Standards: "Establishing shared standards that support autonomy would empower mission planners to better stage cargo and assets prior to crew arrival"; "The ability of multiple robotic mobility systems to work together may also be an enabling feature ... additional motivation for standardization among robotic interfaces." [MOB24 p.4]
- Limit stated by the source: demands shown are for the human architecture only; science missions "could necessitate additional mobility needs" [MOB24 p.1].

**Lunar Surface Cargo** (2024 white paper, 6 pages) [CARGO24]. Read in full.
- "NASA forecasts a cargo demand range of 2,500 to 10,000 kg per year for annual recurring logistics and some frequency of small to large elements ... occasional large cargo deliveries of up to 15,000 kg" [CARGO24 p.2]. (Key Takeaways: "2,000 to 10,000 kg per year" [CARGO24 p.6].)
- Landers: CLPS current task orders "70 – 475" kg; HDL cargo lander "0 – 12,000 or 15,000"; ESA Argonaut "Up to 2,100"; "a gap in cargo lander delivery has been identified between 500 kg and 12,000 kg" [CARGO24 p.3].
- The lander reference mission includes two duties that touch traffic rules: it "Establishes safe conditions on the lunar surface for the crew to approach the lander" and "Performs any lander end-of-life operations — including potential relocation — ensuring that the cargo or other surface assets are not adversely affected by the lander after landing operations." [CARGO24 p.1]

**Surface EVA Architectural Drivers** (2023 white paper, 5 pages) [EVA23]. Read in full. No numbers. Useful statements: "Transferring logistics and consumables from logistics landers to habitable elements also presents a major challenge"; "The goal is to minimize logistics transfer in EVA timelines" [EVA23 pp.2-3]; site planning must address "terrain, illumination, distance, plume" together with "rovers, habitats, landers, driving range, charging" and "walk-back distance" [EVA23 p.4]; "distances the mobility elements can be driven or teleoperated before requiring charging affects the mission's mass requirements" [EVA23 p.4]; Earth-independent decisions need "a highly integrated network of data-sharing among mission assets (from different vendors)" [EVA23 p.3].

**Moon Base User's Guide** (NP-2026-04-6806-HQ, 16 pages) [UG26]. Read in full. Phase totals as in note 04. Additional items that bear on mobility:
- Phase 1 capability targets: "Demonstration of capabilities to unload and manipulate cargo (10kg) on the surface"; "Demonstration of remote mating/demating of cables"; "Deployment of large crewed and uncrewed rovers with speeds of 10 km/hr"; "Deployment of small utility rovers and hoppers"; "Deployment of landers with two metric ton cargo delivery capability" [UG26 pp.8-10].
- Functional gaps named: "FN-M-401 L Unload a limited amount of cargo (100s of kg)"; "FN-M-501 L Reposition a limited amount of cargo (100s of kg) in the south pole region"; "FN-A-302 L Provide safeguards for automated asset(s) operating near crew"; "FN-A-401 L Command and control asset(s) from Earth on the lunar surface during uncrewed periods" [UG26 p.8].
- "Moving Logistics: Manipulating and transferring lunar surface logistics requires robotic systems for off-loading and manipulating payloads, as well as long-duration packaging systems" [UG26 p.13].
- "Small Cargo Return: Returning cargo from the lunar surface ... requires a detailed understanding of how launch from the surface affects lunar regolith and nearby assets" (data gaps DN-017 L, DN-018 L) [UG26 p.12].

**Moon Base Systems** (NASA page, undated) [SYS]. Read in full. Qualitative only. "Robotic systems capable of lifting, manipulating, and transporting cargo will be essential"; "robotic vehicles could transport supplies from landing sites to habitation areas, position equipment for future use, and assist with the installation of infrastructure"; "Some equipment and supplies may arrive well in advance of crewed missions and require external power to maintain the conditions necessary for their survival until astronauts arrive." On plume, see section 5.

**Moon Base Phases** (NASA page, undated) [PH]. Read in full. Phase One items: Astrolab CLV-1 and Lunar Outpost Pegasus, delivered by Blue Origin "in 2028 under two task orders"; "The vehicles can be operated autonomously, by teleoperators, or by a single suited crewmember"; Blue Moon MK1 "Endurance" to "the Shackleton Connecting Ridge"; IPEx "delivered to Haworth Crater aboard Firefly Aerospace's Blue Ghost Mission 4"; MoonFall "four propulsive drones", arrival "in 2028", "multiple flights over the course of a single lunar day—about 14 Earth days"; PROMISE "planned 18-month mission"; VIPER "late 2027" on "Blue Origin's second Blue Moon MK1 lander". Phase Two: the pressurized rover "can support extended exploration missions lasting up to 28 days with up to 14 days between cargo resupplies" and "can be operated manually by a single crew member from the cabin, remotely by teleoperators on Earth, or via some autonomous operations".

**Lunar Terrain Vehicle** (NASA page) [LTVp]. Read in full. "Instead of owning the vehicle, NASA plans to contract it as a service from industry." "The LTV also can be operated remotely to transport cargo and science payloads to new landing sites between crew missions". No numbers. The figures of 20 degrees, 900 km a year and 150 hours that the challenge page gives for the LTV are not on this page (see 8.4).

**NASA Provides Progress Update on Moon Base Rovers** (20 October 2026) [ROV-OCT]. Second level. Read in full.
- "The LTVs will be remotely operated from Earth, traversing up to 3.7 miles (6 kilometers) a day".
- "The LTVs will be able to support up to three moonwalks per Artemis mission, transport up to 176 pounds (80 kilograms) of lunar samples and tools, and travel up to six miles (10 kilometers) on a single battery charge."
- Permanently shadowed regions "can reach minus 334°F (minus 203°C)".
- VIPER "will travel more than 18 miles (30 kilometers)".
- "Both companies are on schedule to deliver the flight-ready hardware to NASA at the end of 2027."
- "In 2025, Lunar Outpost's robotic exploration rover MAPP ... operated at the Moon's South Pole" as a test bed for thermal control, navigation cameras and mission control software.

**NASA Provides Update on Moon Base Rovers, Landers, Missions** (release 26-046, 26 May 2026) [ROV-MAY]. Second level. Read in full.
- Awards: "Astrolab $219 million and Lunar Outpost $220 million"; Blue Origin "$188 million with an option period worth $280.4 million".
- CLV-1: "a mass of about 2,000 pounds, and the ability to reach more than 6 mph on level terrain". Pegasus: "Operational for up to a year and capable of manual, autonomous, or teleoperated driving at speeds more than 9 mph". (More than 9.7 km/h and more than 14.5 km/h, our conversion.)
- LTV roles named: "characterize terrain hazards, move materials, pre-stage resources".
- Moon Base I (Blue Moon MK1 Endurance, with SCALPSS), II (Griffin with "more than 1,100 pounds of cargo" and the FLIP rover), III (Nova-C Trinity). MoonFall: "four drones to fly short hops", launch "targeted for 2028"; each drone's "survive-the-night payload will continue to operate for several months".

**NASA Awards Moon Base Transportation, Technology, Science Projects** (release 26-095, 7 November 2026) [AWD-NOV]. Second level. Read in full. CLPS 2: eight companies, "10-year ... master contract with a combined maximum value of $10 billion"; CLPS 1.0 raised "from $2.6 billion to $4.2 billion". PROMISE delivery: "$94 million base contract". "Orbital Transfer Vehicles (OTVs) act like long-distance freight trucks". New surface item: a "Mini-Communications and Solar Tower (miniCAST), including solar arrays, batteries, and wireless power-transfer hardware".

**PROMISE** (NASA mission page) [PROMISE]. Second level. Read in full. Six wheels, built from the Curiosity test-bed rover, powered by a multi-mission radioisotope thermoelectric generator, "late 2028 launch and an 18-month primary mission". It carries the autonomy package: "The HPSC will process SCAN-3D sensor data and enable real-time autonomous driving using the HI-RATE algorithms, with acceleration from a powerful commercial graphics processing unit (GPU) co-processor", "to drive farther within the dark conditions of permanently shadowed regions".

**CADRE** [CADRE-N], [TP-CADRE], [LST]. The JPL page failed. From NASA's page: three rovers and a base station on the lander; "Sharing knowledge between the multiple robots can be as simple as sharing position and map knowledge to improve their path planning"; the base station merges the robots' maps and sends them back ("high brain"); "a WiFi-based system" is one of the links studied; the aim is to "reduce the number of times when the rovers have to 'phone home'". From TechPort 116324: the rovers will "generate a navigable map of a [20] meter x [20] meter area" and drive "in a line formation with [1] meter spacing for a distance of [20] meters taking a multi-static measurement every [0.2] meters" (brackets in the source); stated benefits are cooperation (a team maps with less error than one rover), scalability ("capable of coordinating up to N agents without modification") and resilience to the loss of an agent; TRL 3 at start, 6 now; January 2020 to September 2026, completed. Limit: these are plans; CADRE had not flown on the day of this note, and no result is on either page.

**HI-RATE** (TechPort 184632, updated 29 October 2026) [TP-HIRATE]. Read in full. "Current missions use slow computers, stereo imaging cameras ... approaches that rely heavily on teams of operators, and achieve a mobility pace measured in meters per hour." No rover-capable lidar has flown. Ames lead, JPL and JSC supporting; March 2025 to September 2028; TRL 3 now, 6 planned. Infusion paths named: "the NextSTEP-2 Appendix R surface logistics studies", the LTV, the pressurized rover, the Endurance rover study. No speed or range target is stated.

**M-Coor** (TechPort 147001) [TP-MCOOR], [LST]. Read in full. Two layers: "Mobility coordination and control to meet path following requirements" and "Per-wheel state estimation and control". "there is currently no commercial offering for modular, mobility software". July 2023 to July 2026, completed. The record shows TRL 5 at start, 5 current, 6 at end; NASA's technology page says "Built to Technology Readiness Level 6 (TRL 6)" with "slip and embedding-detection algorithms already infused into VIPER flight software" [LST].

**COLDArm** [COLD], [LST]. Read in full. Works when temperatures "can drop below -280 degrees Fahrenheit (-173 degrees Celsius)"; "4 degrees of freedom", "approximately 6.5 feet (2 meters) long", "approximately 10 pounds of force". The arm is for a lander, not a rover. The challenge page's "two hours, and up to 30% of a day's energy" for Mars arms is not on this page.

**VIPER wheel dust tests** (7 April 2020) [VIPERW]. Read in full. Dust chamber "20 by 20 by 34 inches"; fans "repositioned every hour"; "None of it had snuck in through the sock". Each motor has "a winding labyrinth seal, a flexible felt seal and a spring-loaded Teflon seal"; heaters keep extremities "warmer than minus 112 degrees Fahrenheit"; normal operating temperature "about minus 40 degrees Fahrenheit". Limit: a 2020 test of one wheel module; the article predates VIPER's replanning.

**Wheel challenge** (17 August 2026) [WHEEL]. Read in full. "Five teams from 128 submissions and 49 countries"; wheels tested on "MicroChariot, a 45-kilogram test rover"; no performance numbers.

**IPEx as a small hauler** [IPEX-A], [TP-IPE], [IPEX-P]. The excavator is the only vehicle in these resources with a published haul duty cycle. "30 kg-class excavator"; "excavating up to 10,000 kg of regolith, at a rate of 42 kg/hr, and covering a total distance of 70 km ... over 11 days"; "a nominal driving speed of 30 cm/s"; "up to 30 kg of regolith per excavation cycle ..., with a minimum success threshold of 15 kg" [IPEX-A]. "IPE will traverse 100m between each digging and dumping operation"; it has "a wireless battery recharging system" [TP-IPE]. (30 cm/s is 1.08 km/h; 70 km in 11 days is 6.4 km a day; payload is about equal to vehicle mass. Our conversions.)

**The IAC 2026 paper** (NTRS 20260008640, pages 2 to 7 read) [IAC26]. Note 01 uses this paper heavily. Items worth repeating for mobility: the Apollo 16 highlands sort into three terrain types: one, "rolling hills with low slopes ... easily traversed"; two, "steeper slopes up to 20 degrees ... still moderately traversable"; three, "slopes of around 25 degrees more common ... challenging to traverse" [IAC26 section 3.2]. In lunar gravity, "an operation that would require one or two crew members in microgravity might require an entire multi-ton mobility and robotics system on the Moon" [IAC26 section 3.5].

**2026 Civil Space Shortfalls** (released 12 January 2026) [SF26]. The list has 32 shortfalls. Those on mobility:
- "16. Provide surface mobility and logistics for crew and assets on planetary surfaces." 16.01 "Autonomously maneuver and navigate to achieve faster mobility with an order of magnitude greater range." 16.02 "Offload, handle, and manipulate payloads from elevated heights on planetary surfaces." 16.03 "Relocate large assets on planetary surfaces."
- "15. Operate multi-agent robotic and crewed systems in cooperative planetary surface activities." 15.03 "Achieve safe, efficient human-robot interactions ..., secure command and control over high-latency, bandwidth-limited networks, or implement reliable automated safing sequences." 15.04 "Perform Earth-independent cooperative tasks on planetary bodies using autonomous software tools in multi-agent robotic systems."
- 2.05 "Operate surface assets efficiently for required durations, preventing extreme wear and tear to systems or mechanisms from lunar dust and regolith." 2.06 cold-tolerant mobility for shadowed regions. 1.05 "Provide crew mobility for traverses on lunar surface."

### 2.2 Synthesis: vehicles and their limits

| Vehicle | Figures | Source |
|---|---|---|
| LTV (requirement level) | top speed "10 km/hr"; uncrewed cargo "800 kg"; "up to 3.7 miles (6 kilometers) a day" when driven from Earth; "six miles (10 kilometers) on a single battery charge"; "176 pounds (80 kilograms)" of samples and tools with crew; "up to three moonwalks per Artemis mission" | [UG26 p.9], [MOB24 p.3], [ROV-OCT] |
| Astrolab CLV-1 | "about 2,000 pounds"; "more than 6 mph on level terrain" | [ROV-MAY] |
| Lunar Outpost Pegasus | "speeds more than 9 mph"; "Operational for up to a year" | [ROV-MAY] |
| Pressurized rover (JAXA) | missions "up to 28 days with up to 14 days between cargo resupplies"; crew, teleoperation or "some autonomous operations" | [PH] |
| VIPER | "more than 18 miles (30 kilometers)" of driving; 1 m drill; four steered wheels with active suspension | [ROV-OCT], [VIPERW] |
| PROMISE | six wheels; radioisotope power; "18-month primary mission"; drives in shadow with HI-RATE | [PROMISE] |
| IPEx | 30 kg class; 30 cm/s; 70 km in 11 days; 30 kg per load; 100 m haul legs | [IPEX-A], [TP-IPE] |
| CADRE rovers | three; mapping a "[20] meter x [20] meter area" | [TP-CADRE] |
| MoonFall drones | four; "short hops"; one lunar day of flight | [ROV-MAY], [PH] |
| FLIP (Astrolab) | leaves the lander "without a deployment ramp"; carries the first retroreflector on a rover | [ASTROLAB] |

Slope classes to use: over 10 degrees "common"; 20 degrees the stated traverse limit and the top of Apollo 16 terrain type two; about 25 degrees for terrain type three; "approximately 30 degrees" average into Shackleton [MOB24 p.4], [IAC26 3.2], [ENV].

### 2.3 Synthesis: autonomy state of the art

- Flown: nothing in these resources reports a multi-rover autonomy result on the Moon. The only flown rover named is MAPP in 2025 [ROV-OCT], with no figures.
- Today's pace: "meters per hour" with "teams of operators" [TP-HIRATE].
- Near term: LTVs driven from Earth at up to 6 km a day (2028) [ROV-OCT]; CADRE team mapping with shared maps and a base station [CADRE-N]; HI-RATE lidar autonomy flying on PROMISE in late 2028 [PROMISE]; M-Coor slip and embedding detection in VIPER's flight software [LST].
- Manipulation: Phase 1 target is 10 kg [UG26 p.8]; the gap statements say "100s of kg".

### 2.4 What NASA says is unsolved (mobility)

1. Moving 1,000 to 15,000 kg over 50 to 5,000 m [MOB24 p.3].
2. An order of magnitude more range with autonomy (16.01); relocating large assets (16.03); offloading from height (16.02) [SF26].
3. Cooperative work by several robots without Earth (15.04) and safe mixing of automated vehicles with crew (FN-A-302 L, 15.03) [SF26], [UG26 p.8].
4. Shared standards for robotic interfaces between mobility systems [MOB24 p.4].
5. Wear from regolith on wheels and mechanisms (2.05) [SF26], [MOB24 p.4].
6. Driving and seeing in long shadows [SYS], [IPEX-P] ("Harsh, low-angle sunlight, long and dark shadows, and a featureless terrain will make navigation difficult").

---

## 3. Communication Networks

### 3.1 Architecture papers

**NASA's Lunar Communications and Navigation Architecture** (2023 white paper, 5 pages) [CN23]. Read in full.
- Earth is "visible from the lunar South Pole for only about half of every sidereal month" [CN23 p.2].
- Three surface options under trade: an ultra-high-frequency voice system from the Shuttle and Station; "Wi-Fi for close-proximity high-rate video"; "terrestrial wireless cellular standards for scalable, longer range, high-throughput connectivity with PNT services" [CN23 p.3]. Figure 2 uses "a 2km extravehicular activity range".
- Needs: landing "within 100 meters of a planned landing site"; "surface position accuracy requirement of within 50 meters"; "surface sample location marking accuracy requirement of within 10 meters" [CN23 p.4].
- Early crews "rely largely on orienteering with use of maps, solar compass, and inertial measurement units" [CN23 p.4].

**Communications and Navigation Needs for the Foundational Exploration Segment** (2025 white paper, NTRS 20250010953, 8 pages) [CPNT25]. Read in full.
- "surface exploration elements (e.g., landing systems, rovers, habitats) will serve as C&PNT hubs for other lunar users"; "Certain hubs (e.g., Lunar Terrain Vehicle, Pressurized Rover) will have dual roles as network users and hubs." [CPNT25 p.2]
- Frequency plan: "Ka- and X-band connections with Earth"; "Ka- and S-band connections between lunar relays and surface assets"; "C- and S-band connections for lunar surface wireless networking"; on the surface NASA "plans to use Third Generation Partnership Project (3GPP) cellular and 802.11 Wi-Fi standards" [CPNT25 p.2].
- Accuracy: the sub-architecture "needs to offer a real-time absolute accuracy of 25-50 meters"; "NASA has procured systems to realize 10-meter or better accuracy" [CPNT25 p.4].
- Separation of assets is driven by "lunar blast ejecta from landing vehicles, long shadows that could impair solar array systems, and aggregation of elements" [CPNT25 p.4].
- Tighter accuracy may be needed for "multiple systems performing cooperative activities in close proximity" [CPNT25 p.4].
- Limit: the throughput and link-count figures are "notional" charts without values in the text.

**NASA Mission Needs at the Moon** (SCaN, 28 August 2026, 7 pages) [SCAN26]. Read in full. Note 01 carries its tables. Kept here for reference: sites 1, 3, "3-5+" and assets per site "Up to 3", "3-5", "5+" (Table 1); relay coverage and availability "50%", "> 90%", "99%"; relay return throughput "50 Mbps (2028)" rising to "850 Mbps (2034)" (Table 2); positional knowledge on the surface "50 m", "25 m", "10 m" (absolute, 3D, 3 sigma), time knowledge "1 μs", "0.1 μs", "0.1 μs", time to first fix "600 s", lunar time trace to UTC "1000 ns" then "100 ns" (Table 3); "During the early portion of Phase 1, there will be insufficient (< 4) relays". In Phases 2 and 3 "centralized surface communications station(s) will be erected to provide surface proximity communications (Wi-Fi, 3GPP) services" [SCAN26 p.2]. New to our notes from this paper's observation section: imaging of the Moon Base region every "3 hours" in Phases 1 and 2 and "1.5 hours" in Phase 3, at "50 cm (Threshold) 30 cm (Target)" then "≤30 cm" and "≤25 cm" (Table 4), including "engineering assessments of events such as plume surface interactions" [SCAN26 p.3].

**Lunar Reference Frames** (2024 white paper, 5 pages) [RF24]. Read in full. "Equivalent coordinates on the lunar surface for Mean Earth and Principal Axis frames can differ by as much as 875 meters"; both frames are accurate "to about the meter level, which is about 10% of the navigation accuracy budget for Artemis missions" [RF24 p.2]. The working group "endorsed the Mean Earth lunar reference frame as the standard for initial surface operations, including planning and user location data exchange" and recommended standards "for the exchange of surface location data" [RF24 p.3]. Satellites will broadcast "in a single reference frame (and data to support transformations by users)" [RF24 p.2].

### 3.2 LunaNet and the relays

**LunaNet page** [LUNANET]. Read in full. Four services: "networking, navigation, detection and information, and radio/optical science". "If a signal is disrupted between two LunaNet nodes, DTN lets them store data until a connection is available".

**LunaNet Interoperability Specification, Version 5** (29 January 2025, 133 pages, read in part) [LNIS5]. This is the standard itself. What it does and does not cover:
- Scope: "LNIS version 5 is LunaNet 1.0 specific" [LNIS5 Appendix D]. LunaNet 1.0 "will include LNSPs from ... NASA, ... ESA, and Japan and include Earth Ground-based and Lunar Orbiting systems" [LNIS5 section 1].
- **Surface links are outside it.** Appendix D lists the sections "LNSP-User Lunar Surface Interfaces" and "LNSP A-LNSP B Lunar Surface Interfaces" as "Removed". The open-items table says of the surface wireless network: "LS3 - Short-to-medium range wireless network with mobility and roaming utilizing 3GPP rel. 16 (and higher) (LTE and 5G TBD). Not a LunaNet 1.0 item" [LNIS5 Appendix ZZ]. Section 4.5 allows surface users "connected via UHF, Wi-Fi, or 3GPP links" to pass network-layer data, but those links are "not specified within LNIS".
- Also removed in Version 5: "Map Dissemination", "Conjunction Data", "Location Service", "Lunar Search and Rescue Services", "Space Weather Alerting Services" [LNIS5 Appendix D].
- Messages (Table 5). In LunaNet 1.0: network access information (MSG-G1), health and safety of the relay node (G2), ephemeris and clock (G4), almanac (G5), time of transmission (G8), maneuver (G10), observations (G13), ancillary reference-frame data (G17), time conversions (G30), "Differential corrections ... provided by a local differential station" (G31), "Coordinate Frame Conversions" (G32). **Not** in LunaNet 1.0: "S(ingle) OrbitState / Location" (G7), "Conjunction" (G14), "Maplet" (G15), "Map Comprehensive" (G16), "Search and Rescue Alert" (S18), "User Message Request" (G21), "Detection Alert" (G24), "FF Commands" (G29). Pulled messages (a request and a response) are "not part of LunaNet 1.0" [LNIS5 section 3.3].
- Networking: "The Bundle Protocol version 7 (BPv7) shall be used." [LNIS5 section 3.1.2]
- Time: relay products are referred to "LunaNet Reference Time (LRT)"; each provider must "estimate this offset and disseminate ... it to the user" [LNIS5 section 2.1].
- The navigation broadcast is centred at "2492.028 MHz", bandwidth "16.5 MHz" [LNIS5 Table 8].
- Governance "is under study in international fora and may not be established prior to initial operational LunaNet 1.0 lunar relay services" [LNIS5 section 1.2].

**Lunar Relay Services Requirements Document** (ESC-LCRNS-REQ-0090, Revision B with DCN 001, 5 December 2022, 74 pages, read in part) [SRD]. Many values are marked "(TBR)", to be resolved.
- Service volumes: SV1 "below -80 degrees south latitude and up to an altitude of 125 kilometers"; SV2 "below -75 degrees south latitude and up to an altitude of 200 kilometers"; SV3 "all latitudes" [SRD section 1.2].
- Availability by build stage: nominal "75% (TBR)", "85% (TBR)", "95% (TBR)" for stages A, B, C (Table 3-1); then "98% (TBR)" nominal and "99.5% (TBR)" critical (Table 3-2).
- Reference users (Table 3-6): crewed lander 36 kbps S-band, "50 Mbps" return and "10 Mbps" forward on Ka-band; **"Crewed Surface Vehicle (i.e., LTV)" 10 kbps S-band each way, "5 Mbps" return and "1 Mbps" forward on Ka-band**; small payload 1 kbps and 1 Mbps; "Quiescent Telemetry 0.25 kbps".
- Multipath: "service providers should build 8 dB of multipath fading loss into link calculations to and from users on the Lunar Surface" (Table 3-6 note 7).
- Latency: each relay node "less than 1.0 (TBR) seconds"; "The current estimate is 5 seconds end-to-end from users on earth to users on the lunar surface" (LCRNS.3.0280); "less than 3.0 (TBR) seconds each way" between user and network interface (LCRNS.3.0310).
- Surface-to-surface through the relay, without Earth: "The Lunar Relay Service shall provide services between endpoints in the lunar vicinity without routing data to and from Earth" (LCRNS.3.0270), and relay "between Lunar Users", real time (3.0070) and store-and-forward (3.0080). All three have effectivity "EOC", the last stage.
- Store and forward: "shall implement DTN BPv7 with custody transfer" (3.0520); "reliable delivery of bundles at or exceeding 95% (TBR)" (3.0530).
- Navigation signal error: "SISE Position 13.43 m (3-sigma)", "SISE Velocity 1.2 mm/s (3-sigma) @ 10 sec" (Table 3-11); dilution of precision "<6 (TBR)" (3.0130).
- Search and rescue: "probability of detection of 99% within 5 minutes [TBR] of activation" (3.0630); locate a beacon "with an accuracy of 50 meters [TBR]" without its own position (3.0680). Rationale: a "reverse GPS" for users with "PNT signal terrain masking".
- Integrity: "The lunar relay PNT service shall have the capability to provide authentication to users" against spoofing (3.0730); "anti-jamming capabilities" (3.0740).
- Crew time driver: navigation must support "a minimum of 24 hours of cumulative surface EVA time per crewmember per 7 Earth-day period" (3.0230).

**NASA's LCRNS, SpaceOps 2025** (NTRS 20250003321, 12 pages) [ESPER25]. Read in full.
- Coverage of south-pole landing sites, yearly average, from a ten-year line-of-sight simulation: direct to Earth "43% best case and 17% worse case" (Mount Malapert peak and Spudis Ridge peak); "A single lunar relay ... 80-86%"; with two more relays, 100% [ESPER25 section 3.4, Fig. 7].
- First study design: 6,500 km polar orbits, "a single spacecraft has a 41% coverage time of the lunar South Pole (324 min over a 784 min orbit period)"; "10 Mbps" to users and "50 Mbps" from users on Ka-band; S-band "50bps -100 kbps"; about 225 kg and 1.1 kW [ESPER25 section 3].
- Service brand: Intuitive Machines' "Lunar Data Network (LDN)". ESA's counterpart is Moonlight; JAXA's is the Lunar Navigation Satellite System [ESPER25 section 2].
- Frames: relay states "will be transformed into the Moon-PA (Principal Axis) body frame, fit into a broadcast message" [ESPER25 section 6]. (The surface standard is Mean Earth [RF24]; see 8.2.)
- Unlike the older relay system, the lunar relays do "Digital bundle/packet routing based on user data", routing is "Data-driven" not "Purely schedule-driven", and data services are "Real-time & store-and-forward" (Table 1).

**LCRNS Reference Constellation 3.1** (3 pages) [REFCON]. Read in full. Five satellites in elliptical lunar frozen orbits, "approximately 30 hours" period, reference epoch "March 01, 2027". Semi-major axes 11,305 to 11,326 km, eccentricity 0.691982, inclinations 52.5 to 59.4 degrees, three orbit planes (Table 1). "This reference design is not final; the final design choice belongs to Intuitive Machines". The table is enough to compute relay visibility from any site on our terrain.

**Relay contract** (release C24-032, 17 September 2024) [RELAY24]. "maximum potential value of $4.82 billion"; base period to "Sept. 30, 2029". NASA "anticipates these lunar relay services will be used with human landing systems, the LTV (lunar terrain vehicle), and CLPS ... flights".

**LCRNS page and NASA phases page** [LCRNSp], [PH]. Altus-1 is "the first satellite in a planned lunar relay network"; it flies on IM-3 with three payloads, among them NavCube3-mini.

### 3.3 Navigation and time

- **LuGRE** (4 March 2025) [LUGRE]. Read in full. "at 2 a.m. EST on March 3 ... LuGRE acquired and tracked signals on the lunar surface for the first time ever and achieved a navigation fix — approximately 225,000 miles away from Earth." Records: "209,900 miles" on 21 January and "243,000 miles" in lunar orbit on 20 February. Signals from GPS and Galileo. Limit: no accuracy is given; the mission was planned for 14 days.
- **NavCube3-mini** [NAVD], [MGNSS]. "weighing just 3.5 pounds"; "less than 20 watts"; "83% smaller, 73% lighter, and uses 57% less power" than the receiver that fixed at "116,300 miles (187,200 km)". It is a demonstration on the first relay; "Successful validation and adoption would establish a clear pathway ... to an operational PNT service on subsequent LCRNS satellites".
- **Lunar time** [TIME]. Read in full. "To an observer on the Moon, a clock on Earth will appear to lose an average of 58.7 microseconds per Earth day. Over lunar distances, timing offsets of that size could cause navigation errors of roughly 10.5 miles." Coordinated Lunar Time "will be determined by an ensemble of clocks working together at the Moon"; "NASA and its partners are researching which mathematical model will best establish lunar time."
- **Shortfalls** [SF26]: 24.01 "Achieve absolute localization of crew, mobile, and other surface assets in the lunar surface environment"; 24.02 "high-availability, Earth-independent tracking of position, navigation, and timing targeting continued coverage despite disruptions and/or blackout periods".
- **Timing between surface assets** [UG26 p.13]: "Timing systems must be capable of providing precise real-time synchronization between assets on the lunar surface with low latency and drift."

### 3.4 Surface network: Wi-Fi, 4G, 5G

- **Lunar 5G** [G5p], [G5-1p]. "In September 2026, NASA awarded Modul8 a $38 million contract to develop key elements of a lunar 5G communications system and demonstrate the technology on the lunar surface." Modul8 "is composed of the same team that developed the communications system within Nokia Bell Labs". Two test beds: Glenn's (terrain and propagation emulation) and Johnson's (simulated spacewalks).
- **3GPP Mobile Telecommunications Technology on the Moon** (IEEE Aerospace 2023, read in part; third level) [3GPP23]. "walking EVAs have a range limit of 2 km from HLS, and LTV-assisted EVAs have a range limit of 10 km"; "it is unlikely that Wi-Fi coverage will extend 2 km radially around the HLS"; the first design is "a single-BTS deployment designed to provide the desired service to an LTV at a 10 km cell edge". The 10 km limit exists "such that crew members can safely walk back to HLS". Model result: "a very wide area of coverage is not possible with a single BTS given the lunar south pole terrain". Suit-to-suit side links "still need to be worked out, and they may lean on vehicle-to-everything (V2X) / Proximity Services (ProSe)". The 2025 Nokia test hardware was not built for the night, "imposing a maximum ~2km traverse distance for the rover".
- **Tall Lunar Tower** (TechPort 116431) [TP-TLT]. "Early Artemis Communications will likely utilize legacy voice and Wi-Fi video systems with ranges on the order of 1.0 km and 100 m, respectively. However, missions in the 2026-2028 timeframe (Artemis V+) will require 10 km+ coverage and higher data rates."
- **FULCRUM** (TechPort 185458) [TP-FULCRUM]. A small-business study of "cognitive delay tolerant Networking leveraging disparate technologies such as 4G / 5G / 5G-NTN, Wi-Fi, and Legacy NASA Radios"; "providing optical fiber backhaul connectivity to various gNodeBs is extremely challenging".
- **miniCAST** [AWD-NOV]: a tower combining power and communications, with wireless power transfer, to be assembled at Marshall.
- **KaSTLE** [KASTLE]: a phased-array antenna so that "lunar vehicles ... send science data to Earth while driving".
- **Surface propagation** [LSPp], [LSP-1p]: reflections off terrain "can compromise communications if not proactively accounted for"; NASA "has partnered with Blue Origin to collect surface operations data during their MK1 lunar lander ... Endurance". Validated models are to be public "approximately by the end of FY28" (TechPort 157928).
- **Shortfall 15.01** [SF26]: "Provide scalable, reliable surface-to-surface communications between assets on the lunar surface that is usable by all participating elements."

### 3.5 Delay-tolerant networking, and results measured on or near the Moon

- **DTN** [DTN]. "With the completion of the agency's multi-center DTN Project in January 2026, DTN is now an operational service in both NASA's Near Space Network and the Deep Space Network." "In 2024, NASA's PACE mission became the first NASA Class-B mission to use DTN operationally ... Over 34 million bundles have been successfully transmitted to date with a 100% success rate." (PACE is an Earth orbiter.)
- **Measured at the Moon**, as far as these resources report: the LuGRE navigation fix (above); the Nokia 4G system, which "landed on the Moon in 2025, successfully powering up and transmitting operational data back to Earth, validating key operational aspects of the network" [LST] (the challenge page adds "about 25 minutes" and that the link to the hopper was never made; the Nokia release itself could not be opened); laser communications from Orion on Artemis II, "over 484 gigabytes of data" in ten days [SCANp]; the dust shield and SCALPSS (section 5). **No resource reports a measured rover-to-rover or rover-to-base radio link on the lunar surface.**
- **HPSC** [HPSC]: "up to 100 times the computational capacity of current spaceflight computers"; tests since February "show it operating at 500 times the performance of the radiation-hardened chips currently in use".
- **Ground stations** [LEGS]: coverage "between 36,000 kilometers and 2 million kilometers from Earth"; one partner to be selected "By 2027".

### 3.6 What NASA says is unsolved (communications)

1. A surface-to-surface network "usable by all participating elements" (15.01) [SF26]; the surface interface is not in LunaNet 1.0 [LNIS5].
2. Coverage in polar terrain: one base station is not enough [3GPP23]; multipath of 8 dB must be budgeted [SRD].
3. Navigation before four relays are up, and absolute localization of mobile assets (24.01, 24.02) [SCAN26], [SF26].
4. A lunar time scale: the model is still being researched [TIME].
5. Relay between lunar users without Earth arrives only at the last build stage [SRD].
6. Governance of the shared network [LNIS5 section 1.2].

---

## 4. Power

| Resource | Key numbers | What it means for cargo, vehicles, charging |
|---|---|---|
| Integrated Lunar Power Strategy Considerations (2025) [PWR25], read in full | "conventional lithium-ion batteries would account for more than one-fourth of the mass of a theoretical 15-metric ton habitation asset"; power transfer "from several meters ... to several kilometers"; Mars light-time "4 to 24 minutes" | A shared grid is said to improve "the range of mobility assets" (Figure Two caption). "NASA must emplace external power systems before landing assets that rely on external power": an ordering constraint on deliveries. "For close-proximity charging, wireless transfer with inductive coupling could eliminate the need for hard-wired power connectors." Cables must be handled "by astronauts and robotic systems". |
| User's Guide [UG26 p.10] | "Demonstrate 5 kW power generation and storage, as well as survival through 120+ hours of darkness" | Power "Provides a critical shared resource for: Recharging mobility assets." |
| Moon Base Phases [PH] | Lunar Reactor-1 "Designed to generate 20 kilowatts"; ready for launch "by 2030"; life "at least five years" | Electricity "could support habitats, communications systems, rovers". |
| Moon Base Systems [SYS], IAC paper [IAC26 7.1] | none | Nuclear systems need "appropriate separation from habitation and crewed exploration areas and the development of autonomous systems capable of operating in restricted areas surrounding nuclear power systems". |
| Vertical solar arrays [VSAT22], [LST] | "$19.4 million" to three companies; arrays "deploy up to 32 feet high and retract for relocation"; masts "of up to 20 meters" | A relocatable array is itself cargo. With fuel cells, the pair "enables supply and recharge of 10KW of power to permanently shadowed regions" [LST]. |
| Regenerative fuel cell [RFC26] | "nearly 270 sensors and 1,000 components"; "about as long as a sedan" | "ideal ... for habitats, exploration with rovers". No capacity figure. |
| SPEARS batteries [SPEARS] | worked "up to 176 F (80 C), down to minus 76 F (minus 60 C), and with slightly reduced performance down to minus 112 F (minus 80 C)"; survived "212 F (100 C) to minus 274 F (minus 170 C)"; night at the pole "minus 328 degrees Fahrenheit (minus 200 Celsius)" | Batteries "wouldn't need to be kept warm all the time, just warmed up to operational temperature": a rover can sleep cold and pay a warm-up cost. Coin cells only; project began 2026. |
| LunaGrid-Lite [LGL] | "500m of ultra-light cable"; "1 kilowatt"; flight-ready "by Q2 2026" | A CubeRover lays the cable: "the first rover ever to deliver near-permanent infrastructure". Cables on the ground are obstacles for traffic. |
| Fission surface power request [FSP25] | "at least 100 kilowatts"; "first quarter of fiscal year 2030" | Written in August 2025; the phases page now says 20 kW. |
| NASA and DOE [DOE26] | reactor "by 2030" | No figure. |
| Mars Surface Power Technology Decision [MARSPWR], read in part | "at least 10 kilowatts" for two crew for 30 days | "Power systems must be shielded or separated from debris ejected by arriving or departing vehicles. This could require more extensive power distribution systems (e.g., autonomously deployed cabling) or mobility capabilities." "plume-surface interactions can loft dust that can cover solar panels a significant distance from a landing site." |
| Wireless charging (TechPort 154605) [TP-WC] | "more than 5kWs to the receiver device" | Sealed near-field charger that can "power the receiver device while in movement". Phase I study. |
| Shortfalls [SF26] | 2.03, 2.04 | "scalable, multi-kWe-scale power generation and storage"; "robust and low-mass power management and distribution". |

---

## 5. Astronaut Safety (dust and plume first)

**What NASA says about landing plumes, in every resource that mentions them:**
- "NASA must also account for the interaction between spacecraft rocket exhaust and the lunar surface during landing and ascent. These interactions can displace lunar dust and larger debris, potentially affecting nearby equipment and infrastructure. Data collected during early Moon Base missions will help NASA better characterize these effects and inform the placement of landing sites relative to other Moon Base infrastructure. Potential mitigation measures include protective berms, prepared landing surfaces, and other features" [SYS].
- The same in the environment page, which adds that the knowledge will "help NASA determine how to safely distribute landing sites and surface infrastructure" [ENV].
- The IAC paper lists three responses: "additional data collection", "careful site selection to avoid damage to emplaced elements and infrastructure by vehicles arriving or departing", and "potential regolith manipulation to build berms, landings pads, or other PSI mitigation features" [IAC26 4.1].
- The only distance in any resource is ">1,000 m" [MOB24 p.1]. No resource gives a time window, an ejecta speed, an angle or a damage threshold.
- Shortfall 3.01: "Predict plume surface interaction (PSI) surface erosion, crater width/depth, and ejecta energy flux during landing." 3.04: "Provide surface support infrastructure to routinely land on and ascend from the lunar surface." 2.09: "Mitigate and survive high velocity impacts of small particles on lunar surface assets." [SF26]
- Data gaps: "Characterize and predict the properties of a plume-surface interaction (PSI) event, including ejecta trajectory, particle size distribution, and resulting surface site alterations to evaluate impact risk to mission and nearby assets" [UG26 p.12].

**SCALPSS 1.1 on Blue Ghost** (13 March 2025) [SCALPSS]. Read in full. Six cameras, "four short focal length and two long focal length", "8 frames per second". "The sequence ... begins roughly 91 feet (28 meters) above the surface. The descent images show evidence that the onset of the interaction between Blue Ghost's reaction control thruster plumes and the surface begins at roughly 49 feet (15 meters)." "the 3000-plus images". Aim: to model the effect "based on the number, size, thrust and configuration of the engines". "They plan to issue raw images from SCALPSS 1.1 publicly through NASA's Planetary Data System within six months." Limits: "the data is still preliminary"; the lander is small; the article gives no ejecta speed or range. The next unit flies on Blue Moon MK1 Endurance to the Shackleton Connecting Ridge [PH], [ROV-MAY]; this will be the first plume imagery at the south pole from a larger lander. TechPort lists SCALPSS 2 (184628) as a further step.

**Plume modelling tools** (TechPort, read in part). "Modeling Plume-Surface Interactions for Landing Pads and Untreated Ground" (158736, completed June 2026): free open-source software coupling a gas model and a grain model, with "a damage calculator for identifying the location and extent of pitting and fracturing produced by soil ejecta impacting near- and far-field surfaces" [TP-PSI]. "Maturing Ejecta STORM" (106706): a four-laser instrument for "regolith ejecta particle velocities and size distributions"; flight test 12 November 2020 [TP-STORM].

**Dust on hardware.**
- Electrodynamic Dust Shield [EDS]: on Blue Ghost Mission 1, "Dust was removed from both surfaces" (glass and a thermal radiator). No percentage. It is built into IPEx's camera modules [IPEX-P].
- LDES [ASTROLAB], [TP-LDES]: "Quantifies dust-induced degradation ..., including significant loss in radiator cooling, reduced solar array power generation, and potential loss of mission"; it "could be used to locally monitor surface systems ... and indicate when they need to be cleaned or replaced"; its data would "inform ground models, including plume surface interaction". Astrolab says it rides on the FLIP rover on Griffin-1; NASA's phases page lists it under IM-3 (see 8.4).
- Materials [LST]: "testing hundreds of samples" for "adhesion, abrasion, and erosion, whether from direct contact with lunar regolith or from plume-surface interactions during lander operations".
- Redwire [MASON]: regolith "can become a dangerous projectile when accelerated by a rocket's exhaust plume"; "Clouds of dust propelled into orbit during launch can create debris for orbiting satellites".
- Temperatures hardware must take: "lunar noon (up to 302 °F at the equator), night (down to -292 °F at the equator) ... permanently shadowed regions (down to -418 °F)" [LST]; at the pole "approximately 129 degrees Fahrenheit (54 degrees Celsius)" in sunlight and "below minus 328 degrees Fahrenheit (minus 200 degrees Celsius)" in shadow [ENV].

**Dust and health** (ICES 2025, read in part) [DUST25]. "a 30 day PEL of 0.4 mg/m3 for lunar dust is also equated to a 1.6 mg/m3 PEL that would apply over a shorter 7 day mission duration". Apollo stays were "3 days or less"; early Artemis stays are "6.5 day surface stays", "intended to be extended to 30 days and beyond". Crystalline silica minerals "are generally rare on the Moon". The habitation memorandum requires the habitat to "Protect against lunar dust from visiting rovers, EVAs, receiving lunar cargo" [HAB22, table of surface-habitat functions]: incoming cargo is a dust path.

**Radiation** [RAD25] (slides, read in part), [SUN]. "NASA career limit 600 mSv, short term limit 250 mSv". Surface plan for Artemis III: "Return to shelter after dose rate above threshold"; "Target control dose for EVA far below short term threshold - nominally 10 mGy"; "Potential to be exceeded for fast rise, large events especially with extended return to vehicle." Dose rate from cosmic rays "0.96 - 1.24 mSv/day (Nov 2022)". The challenge page's "about 150 mSv" and "up to four times" were not found in the slide text (they may sit in figures, which were not read).

**Other.** The pressurized rover can "be operated remotely, which will allow for positioning the rover at the next crew landing site" [PRp]. Human Health and Performance (2023) [HHP23], read in part: dust control by "adequate air filtration" and "an airlock for ingress/egress"; nothing on vehicles.

---

## 6. Habitat Construction (pads, berms, roads, sintering)

| Resource | Key numbers | Bearing on landing safety and haul |
|---|---|---|
| IPEx page [IPEX-P], read in full | "Demonstrate digging and transporting approximately 20,000 kilograms of lunar regolith over nine Earth days"; "up to 10,000 kg of regolith ... in a single lunar day"; "EST. LAUNCH: No earlier than 2029"; "Firefly Blue Ghost Mission 4" | "Functioning as both a bulldozer and a dump truck ... to prepare surface sites for landing and habitation." Also tests "building structures, moving rocks, and leveling surfaces". |
| NASA technology page [LST] | "a total of 10 metric tons of lunar regolith over the course of 100 meters and 11 days (200 times more than the state of art.)"; elsewhere "on the order of 20 metric tons ... over a single mission" | "landing pad preparation, berm building, and construction sites". Four different statements of the IPEx quantity exist; see 8.4. |
| IPEx design paper [IPEX-A], read in part | 10,000 kg, 42 kg/h, 70 km, 11 days, 30 cm/s, 30 kg per load | The size of earthwork one small machine can do in one mission: about 10 t. |
| MMPACT article (13 May 2025) [MMPACT-N], read in full | Duneflow: "simulated lunar gravity for approximately two minutes" (February 2025); Mars Dune Alpha "1,700 square-foot" | Processes named: Contour Crafting for "radiation shielding and rocket landing pads"; ICON's laser method making "ceramic-like structures". |
| MMPACT paper (IAC 2022) [MMPACT22], read in part | compressive strength "more than 4,000 psi" from raw highlands simulant; process power "~1.0 – 2.0 kW"; a test piece of 4 ft by 4 ft by 4 in planned in a 20 ft vacuum chamber | Goal: "landing pads, habitats, shelters, roadways, berms and blast shields". First flight demonstration from "the deck of a CLPS lander" (planned for December 2026 when written). The second "would focus on the construction of a subscale landing pad and blast shield section". Pad tests include a "plasma torch" for thermal load. |
| Mason [MASON], [TP-MASON], read in full | "$12.9 million"; critical design review passed (4 June 2025); TRL 4 to 6 | A grader, a compactor and a microwave sinter tool, "platform agnostic for use on different landers, rovers, or robotic arms", for "berms, landing pads and roads", "dust mitigation areas". "Redwire is currently exploring flight opportunities": no flight is booked. |
| ARMADAS [ARM-N], [ARMp], read in full | "three robots"; "hundreds of building blocks"; "a little over 100 hours of operations" (laboratory, January 2024) | Concept art caption: "Future lunar supply spacecraft will need landing pads with ejecta shields ... robots are disassembling the ejecta shield (foreground) and reassembling it in a new location"; cargo "offloaded from a lander onto a robotically built rail system". |
| Lunar Site Selection (2023) [SITE23], read in full | first crew site "sunlit for approximately 6–6.5 days"; best imagery "roughly a single meter"; "roughly 11 seasonal cycles per 10 Earth years"; lander viable in orbit "about 90 days" | "Reusable surface assets are likely to be consolidated at one or more locations, which will have an impact on where we land". No plume distance. |
| Habitation memorandum (January 2022) [HAB22], read in part | habitat "allowable landed mass will be 12 metric tons"; "a crew of two for approximately 30 days"; dormant "up to three years"; "one crewed mission per year for a minimum of 10 years" | "Habitat offloading to the surface is not required in the current NASA reference ConOps"; "Any desired offloading equipment should be counted against lander payload limits." Re-supply "must be transferred to the SH" through an airlock in "small logistics carriers". |
| Environment page [ENV], IAC paper [IAC26 4.3] | none | "Spacecraft that remain on the lunar surface after completing their missions may limit the future use of certain locations unless they can be relocated." "If a lander is decommissioned in place, its landing site becomes unavailable for future use". Crew landers "land and take off again, enabling the potential re-use of certain sites". |
| Molten regolith electrolysis [GALORE], [LST] | "$1.2 million per year for two years"; "more than 3,000 degrees Fahrenheit" | 2019 article. NASA's technology page says the follow-on project "completed in 2025" with oxygen extracted in vacuum. |
| Shortfalls [SF26] | 4.01, 4.03, 5.02 | "site preparation and bulk regolith manipulation for infrastructure construction, including landing pads, berms"; "Excavate and transport lunar regolith at a scale relevant for a demonstration mission". |

**Summary for P4.** NASA names two answers to ejecta: distance, and built shields (berms, blast shields, prepared pads). Every built answer is still a ground demonstration: no pad, berm or road has been made on the Moon, the first excavator flies no earlier than 2029 and moves about 10 t, and the sintering tools have no flight. Natural terrain used as the shield is not named in any of these resources.

---

## 7. Life Support, and the cargo each fact implies

| Resource | Key numbers | Cargo and logistics meaning |
|---|---|---|
| Lunar Logistics Drivers and Needs (2023) [LOG23], read in full | open loop: water and gases "about half of the total logistics needs"; food and crew consumables, and EVA items, "each ... about 20 percent"; with high closure, oxygen and water, "totaling almost 40 percent", "could be largely eliminated"; packaging and carriers "between 75 percent and 150 percent of the base logistics item mass" | Carrier mass roughly doubles what must be hauled. Figure values are not in the text. |
| Habitation memorandum, Appendix A [HAB22 pp.44-46], read in full | two crew, 28 days, regenerative life support: food 147 kg; other consumables 170 kg (our sum of thirteen lines); "Sub-System Spares 903" kg and maintenance items 58 kg; "TOTAL WATER 288"; "TOTAL OXYGEN 30"; "TOTAL NITROGEN 42" (kg). Volume unit: one cargo transfer bag equivalent is "0.053 m3"; consumables take 26 of them (our sum), spares 34, maintenance 2. Eight EVAs. | About 1,640 kg in all (our sum) before carriers, of which spares are more than half. Loads arrive as bags of about 0.05 m3 passed through an airlock: many small items, not one container. |
| Challenge page | "logistics deliveries of up to eight metric tons per 28-day mission"; "about 4 liters of water a day" | The linked article says "about a gallon of water per day" [WATER]. |
| ISS water recovery (20 June 2023) [WATER], read in full | "total water recovery of 98%", from "between 93 and 94%" | Sets the make-up water rate. |
| Bare Necessities (2015) [BARE]; ISS lessons (2015) [ISS15], read in full | recovery reduces resupply "by 15,000 pounds per year ... to support six crew members"; "more than 22,500 pounds" recycled since 2008, worth "more than $225 million" in launch cost; distillation assembly "5,394 hours" against "4,380" | Old figures; they show the scale of the saving. |
| ISS lessons white paper (2023) [ISSWP], read in part | air systems "will recover approximately 50 percent of the oxygen from carbon dioxide"; goal "more than 75 percent" | "no matter how much systems are ground tested, new issues are discovered": a reason for the large spares share. |
| ISS test-bed slides (2023) [ISS23], read in part | brine processor lifts recovery "to > 98%"; a scrubber ran "22 months" before a controller failure | Reliability data only. |
| NESC reduced-pressure study (2026) [ECLSS26], summary only | "nine subsystems are viable without modification at 10.2 psia, only three remain acceptable at 8.2 psia"; "70% of the assessed subsystems will require material replacements" | No logistics content. |
| CaRD [CARD]; VIPER page [VIPERp]; pressurized rover [PH] | none; VIPER to "Mons Mouton" on task order CS-7; rover "up to 14 days between cargo resupplies" | The rover's 14-day resupply is a recurring delivery job to a moving customer. |
| Shortfalls [SF26] | 18, 20 | "Manage logistics and waste streams to maximize reuse"; "Deliver food, supplements, and supplies in low-mass, interoperable containers". |

---

## 8. What this adds for LunarHaul beyond note 04

### 8.1 New numbers to adopt

| # | Number | Exact wording | Source | Use |
|---|---|---|---|---|
| 1 | LTV remote driving | "up to 3.7 miles (6 kilometers) a day"; "up to six miles (10 kilometers) on a single battery charge" | [ROV-OCT] | Confirms the plan's 6 km a day and 10 km per charge with a dated primary source. |
| 2 | LTV crew-mode payload | "up to 176 pounds (80 kilograms) of lunar samples and tools" | [ROV-OCT] | The 800 kg figure is for uncrewed cargo only. |
| 3 | LTV speeds and mass as built | "about 2,000 pounds", "more than 6 mph"; "more than 9 mph", "up to a year" | [ROV-MAY] | Two different vehicles, two owners: a real two-vendor fleet for P1. |
| 4 | Small hauler | "30 cm/s"; "70 km ... over 11 days"; "up to 30 kg ... per excavation cycle"; "traverse 100m between each digging and dumping" | [IPEX-A], [TP-IPE] | A slow vehicle class (about 1 km/h) sharing routes with 10 km/h LTVs. |
| 5 | Pressurized rover resupply | "up to 28 days with up to 14 days between cargo resupplies" | [PH] | Recurring job to a mobile customer. |
| 6 | Handling targets | "unload and manipulate cargo (10kg)"; gaps at "100s of kg" | [UG26 p.8] | Phase 1 manipulation is small; do not assume tonne-scale offloading before Phase 2. |
| 7 | Vehicle radio budget | LTV: 10 kbps S-band, "5 Mbps" return, "1 Mbps" forward; "8 dB of multipath fading loss" | [SRD Table 3-6] | Message sizes and rates for P3 over the relay. |
| 8 | Latency | relay node "less than 1.0 (TBR) seconds"; "5 seconds end-to-end" estimate | [SRD 3.0280] | Compare with the plan's "up to 14 s" (from note 01; a different source). |
| 9 | Coverage without and with relays | "17%" to "43%" direct to Earth; "80-86%" with one relay; 100% with three | [ESPER25 Fig. 7] | Site-dependent link availability for Phase 1. |
| 10 | Relay build stages | availability "75%", "85%", "95%", then "98%" (all TBR) | [SRD Tables 3-1, 3-2] | Finer than the 50 / >90 / 99 of [SCAN26]. |
| 11 | Relay orbits | five satellites, "approximately 30 hours", elements in Table 1 | [REFCON] | Compute outage windows on our own terrain instead of assuming them. |
| 12 | Frames | "can differ by as much as 875 meters"; broadcast in "Moon-PA"; surface standard "Mean Earth" | [RF24], [ESPER25] | See 8.2, item 4. |
| 13 | Navigation error floor | "SISE Position 13.43 m (3-sigma)"; user needs 50 / 25 / 10 m | [SRD Table 3-11], [SCAN26] | Position uncertainty per phase. |
| 14 | Time | "58.7 microseconds per Earth day"; time knowledge "1 μs" then "0.1 μs" | [TIME], [SCAN26] | Time-stamp tolerance in P3. |
| 15 | Surface radio ranges | voice "1.0 km", Wi-Fi "100 m"; "10 km+" needed; EVA "2 km", LTV "10 km" | [TP-TLT], [3GPP23] | Source for the plan's "about 10 km". |
| 16 | Store and forward | "DTN BPv7 with custody transfer"; "95% (TBR)" delivery | [SRD 3.0520, 3.0530] | Target for lost-link message delivery. |
| 17 | Terrain classes | low slopes; "up to 20 degrees"; "around 25 degrees"; "more than 10 degrees are common" | [IAC26 3.2], [MOB24 p.4] | Three-class route cost. |
| 18 | Logistics for two crew, 28 days | 147, 903, 58, 288, 30, 42 kg; bag "0.053 m3"; carriers "75 percent and 150 percent" | [HAB22], [LOG23] | Job sizes: many small bags; spares dominate. |
| 19 | Earthwork capacity | about 10 t per IPEx mission, no earlier than 2029 | [IPEX-A], [IPEX-P] | Upper bound on any berm in Phase 1 or early Phase 2. |
| 20 | Distress location | "99% within 5 minutes"; "50 meters" (TBR) | [SRD 3.0630, 3.0680] | Benchmark for an incident message. |

### 8.2 Facts that support the plan (PLAN-phase7 sections 2 and 3)

1. **"A rover message standard that works with no Earth link: nothing; LunaNet does not cover surface mobility."** Confirmed at the level of the standard. Version 5 removes the surface interfaces, calls the surface wireless network "Not a LunaNet 1.0 item", and leaves map, location, conjunction, alert and search-and-rescue messages out of LunaNet 1.0 [LNIS5]. Relay between lunar users without Earth is required only at the last stage [SRD 3.0270]. NASA lists the need as shortfalls 15.01 and 15.04 [SF26] and wrote in 2024 that standards for robots working together are wanted [MOB24 p.4].
2. **"A landing keep-out expressed in time and tied to traffic: nothing."** Confirmed across everything read in this pass: one distance (">1,000 m" [MOB24]) and no time window. NASA says the data to place landing sites will come from early missions [SYS].
3. **"Terrain as a shield."** NASA's own wording allows shielding as an alternative to distance: power systems "must be shielded or separated from debris ejected by arriving or departing vehicles" [MARSPWR]. All shields NASA names are built ones (berms, blast shields, movable ejecta shields) [SYS], [MMPACT22], [ARMp]. None can exist before an excavator flies (no earlier than 2029, about 10 t) [IPEX-P]. Natural terrain is the only shield available in Phase 1 and most of Phase 2. This is the strongest argument for P4 found in this pass.
4. **Position, time and map fields in P3.** The relay broadcasts in the Principal Axis frame [ESPER25] while surface location exchange is to use Mean Earth [RF24], and the two differ by up to 875 m. A rover message must therefore name its frame and its time scale. LunaNet 1.0 offers frame conversions (G32), time conversions (G30) and local differential corrections (G31), which a base station could rebroadcast [LNIS5].
5. **Ascent matters as much as descent.** The 1,000 m constraint covers "lander ascent" [MOB24]; data gaps DN-017 and DN-018 concern launch from the surface [UG26 p.12]; crew landers "land and take off again" [IAC26 4.3]. The plan's "Ascents close the same way" is right.
6. **Marketplace and several owners.** Two LTV vendors with different vehicles [ROV-MAY]; eight CLPS 2 lander companies [AWD-NOV]; NASA "is stimulating a new marketplace where multiple providers" supply communications [LCRNSp]; the LTV is bought "as a service" [LTVp].
7. **Operation without Earth is the normal case.** Direct-to-Earth coverage of a polar site is 17% to 43% of a year [ESPER25]; fewer than four relays early in Phase 1 [SCAN26]; the challenge excludes concepts needing constant Earth contact (note 04).

### 8.3 Facts that contradict or complicate the plan

1. **The one measured plume onset is from small thrusters.** SCALPSS saw the effect begin at about 15 m from "reaction control thruster plumes" of a small lander [SCALPSS]. No resource gives measured ejecta speeds or angles. The launch bands in our ejecta map must come from the modelling literature and be labelled so; nothing here can calibrate them. The raw SCALPSS images were due in the Planetary Data System within six months of March 2025; whether they are there was not checked.
2. **Pads are consumed.** A lander left in place blocks its site [ENV], [IAC26 4.3], and the lander reference mission includes "potential relocation" [CARGO24]. With 21 to 28 landings a phase, pad siting cannot assume a pad is reused unless the lander leaves or is moved. Section 3 of the plan does not model this.
3. **Dust travels beyond debris.** "plume-surface interactions can loft dust that can cover solar panels a significant distance from a landing site" [MARSPWR]. A terrain shadow stops ballistic grains on low paths; the plan should say whether fine dust on high paths is inside or outside the exposure index.
4. **Coverage by one base station is poor in polar terrain** [3GPP23]. The plan's "about 10 km" surface network is a cell-edge design figure on good terrain, not a coverage promise. Places shadowed from ejecta are, by the same geometry, likely to be shadowed from a radio mast near the pad. Shelter points may be radio-dark.
5. **Latency.** The relay requirement estimates 5 s end to end [SRD]; the plan says up to 14 s. Both may be right for different paths; the paper should cite each.
6. **Mixed speeds.** IPEx at 30 cm/s and LTVs at 10 km/h differ by a factor of about nine (our ratio). A single road speed is not realistic once excavators haul regolith.
7. **Phase 1 handling is tiny.** The target is 10 kg manipulation [UG26]; uncrewed offloading of tonnes is a Phase 2 matter.

### 8.4 Disagreements between the challenge pages and their own sources

These matter because note 04 copied the challenge pages' numbers.

| Item | Challenge page | Linked or NASA source |
|---|---|---|
| IPEx quantity | "about 10 metric tons ... in a single lunar day" | "approximately 20,000 kilograms ... over nine Earth days" and "up to 10,000 kg ... in a single lunar day" [IPEX-P]; "10 metric tons ... 100 meters and 11 days" and "on the order of 20 metric tons" [LST]; 10,000 kg in 11 days [IPEX-A] |
| LDES carrier | FLIP rover on Griffin-1 | Same in [ASTROLAB]; NASA's phases page lists LDES among IM-3 payloads and not under Griffin-1 [PH] |
| Griffin-1 owner | "Astrobotic's Griffin-1" | "Astrobotic's Griffin lander" [ROV-MAY], [ASTROLAB]; "Voyager Technologies' Griffin-1" [PH], [ROV-OCT] |
| M-Coor maturity | "has reached TRL 6" | TechPort record: current TRL 5, end 6 [TP-MCOOR]; NASA page: "Built to ... TRL 6" [LST] |
| LTV 900 km a year, 150 hours in shadow | stated | Not on the linked LTV page or any page read; probably from the procurement documents, which were not opened |
| IM-3 date | "no earlier than early 2027" | Moon Base III "Also targeted for this year" (2026) [ROV-MAY]; that release is from May 2026, so the date has probably slipped since |
| Molten regolith test (December 2024, 25 kg, 12 hours, 80% oxygen) | stated | Not in the linked 2019 article [GALORE] |
| ICON "$57.2 million contract in 2022" | stated | Not in the linked article [MMPACT-N] nor in the 2022 paper [MMPACT22] |
| Water per person | "about 4 liters" | "about a gallon" [WATER] |
| Reactor power | "at least 20 kilowatts-electric" | "Designed to generate 20 kilowatts" [PH]; the linked 2025 article says "at least 100 kilowatts" [FSP25] |
| White papers index | link given | HTTP 404 |
| MoonFall on TechPort | n/a | TechPort "MoonFALL" (145008) is a lidar landing sensor, not the drones [TP-MOONFALL] |

### 8.5 Prior work we must cite

- NASA, *Lunar Mobility Drivers and Needs* (2024) and *Lunar Surface Cargo* (2024): the 1,000 m constraint, the haul gap, lander relocation.
- NASA, *LunaNet Interoperability Specification*, Version 5 (2025), and *Lunar Relay Services Requirements Document*, Rev. B (2022): what the relay network does and does not standardise.
- Esper, Heckler, Verville, Ryden, "NASA's Lunar Communications Relay and Navigation Systems (LCRNS)", SpaceOps 2025 (NTRS 20250003321): coverage figures.
- Ryden and Volle, *LCRNS Reference Constellation 3.1*: relay orbits.
- Edwards, Wagner, Zemba, Millard, Braham, Gifford, Somerlock, "3GPP Mobile Telecommunications Technology on the Moon", IEEE Aerospace 2023: surface network ranges.
- NASA, *Lunar Reference Frames* (2024); NASA SCaN, *NASA Mission Needs at the Moon* (2026).
- NASA, *2026 Civil Space Shortfalls* (12 January 2026): shortfalls 3.01, 3.04, 15, 16, 24.01.
- CADRE (TechPort 116324 and NASA page) as the nearest multi-rover autonomy with shared maps; HI-RATE (TechPort 184632) and PROMISE; M-Coor (TechPort 147001).
- Schuler et al., "ISRU Pilot Excavator (IPEx) Technology Readiness Level 5 Design Overview", ASCEND 2024: haul duty cycle.
- Clinton et al., "NASA's Moon-to-Mars Planetary Autonomous Construction Technology Project: Overview and Status", IAC 2022 (NTRS 20220013524): pads, berms, blast shields.
- SCALPSS 1.1 (NASA, 13 March 2025) as the only flight plume observation; Outward Technologies' open-source plume and damage model (TechPort 158736) as the tool our geometric method should be compared with.
- Harris et al., *Moon to Mars (M2M) Habitation Considerations* (NTRS 20220000524): logistics by item.
- Garcia-Galan et al., IAC-26,B3,1,8,x107172 (NTRS 20260008640): terrain types, site blocking (already in note 01).

### 8.6 Ideas the resources suggest that we have not considered

1. **Pad occupancy and lander relocation as jobs.** Treat each landing as consuming a pad until the lander ascends or is towed; "Relocate large assets" is shortfall 16.03. The marketplace could price a relocation job.
2. **Size the berm we would otherwise need.** Use the ejecta shadow map in reverse: for a pad on flat ground, compute the height and length of berm that puts the base in shadow, turn it into regolith mass, and compare with about 10 t per excavator mission. This states the value of a natural rise in excavator-missions saved.
3. **Storm recall.** Crews return "to shelter after dose rate above threshold" [RAD25]. A solar-event recall is a second kind of closure: every crewed vehicle heads for shelter at once, with right of way. It reuses the landing-day machinery.
4. **Reactor zones.** NASA plans "restricted areas surrounding nuclear power systems" served by autonomous systems [SYS]. A permanent zone closed to crewed vehicles but open to robots is a new road class from 2030.
5. **Cargo that must reach power.** Early cargo may "require external power to maintain the conditions necessary for their survival" [SYS]. Jobs then carry a keep-alive deadline, and powered storage slots become a priced resource.
6. **Charging and radio at one tower.** miniCAST joins solar power, batteries, wireless power transfer and communications [AWD-NOV]; IPEx charges wirelessly [TP-IPE]. Charging queues and radio coverage share one location, which simplifies the model and matches NASA hardware.
7. **Radio shadow next to ejecta shadow.** Compute both maps from the same terrain and show where a sheltering vehicle keeps a link. No resource does this.
8. **Dust as a metered cost.** LDES would "indicate when they need to be cleaned or replaced" [TP-LDES]. A dust meter gives the shared-cost idea something measurable.
9. **Distress message aligned with LunaSAR.** The search-and-rescue alert is not in LunaNet 1.0 [LNIS5]; a rover-level distress message that maps onto MSG-S18 to S20 would fill a named hole.
10. **Map freshness.** Orbital imaging of the base region every 3 hours at 30 to 50 cm [SCAN26 Table 4] sets how old a shared hazard map may be.
11. **Rail.** ARMADAS shows cargo moved on "a robotically built rail system" [ARMp]: an alternative to wheeled haul for the last few hundred metres from pad to base.
12. **Who studies this at NASA.** HI-RATE names "the NextSTEP-2 Appendix R surface logistics studies" as an infusion path [TP-HIRATE]; those study results are the audience and the comparison for P1.

---

## 9. Source list

All opened 2026-12-04. Status: F read in full; P read in part; X failed. Full details and the items not opened are in `register/A_challenge.csv`.

| Tag | Source | Document date | URL | Status |
|---|---|---|---|---|
| [MOB24] | Lunar Mobility Drivers and Needs | 2024-06 | https://www.nasa.gov/wp-content/uploads/2024/06/acr24-lunar-mobility-drivers-and-needs.pdf | F |
| [CARGO24] | Lunar Surface Cargo | 2024-06 | https://www.nasa.gov/wp-content/uploads/2024/06/acr24-lunar-surface-cargo.pdf | F |
| [EVA23] | Surface EVA Architectural Drivers | 2024-01 | https://www.nasa.gov/wp-content/uploads/2024/01/surface-eva-architectural-drivers.pdf | F |
| [UG26] | Moon Base User's Guide | 2026-04 | https://www.nasa.gov/wp-content/uploads/2026/04/moon-base-architecture-users-guide.pdf | F |
| [SYS] | Moon Base Systems | undated | https://www.nasa.gov/moonbase-systems/ | F |
| [PH] | Moon Base Phases | undated | https://www.nasa.gov/moonbase-phases/ | F |
| [ENV] | The Lunar South Pole Region | undated | https://www.nasa.gov/reference/moonbase-environment/ | F |
| [LST] | Lunar Surface Technology | undated | https://www.nasa.gov/lunar-surface-technology/ | F |
| [LTVp] | Lunar Terrain Vehicle | undated | https://www.nasa.gov/suits-and-rovers/lunar-terrain-vehicle/ | F |
| [PRp] | Pressurized Rover | undated | https://www.nasa.gov/suits-and-rovers/pressurized-rover/ | F |
| [ROV-OCT] | NASA Provides Progress Update on Moon Base Rovers | 2026-10-20 | https://www.nasa.gov/missions/moon-base/nasa-provides-progress-update-on-moon-base-rovers/ | F |
| [ROV-MAY] | NASA Provides Update on Moon Base Rovers, Landers, Missions | 2026-05-26 | https://www.nasa.gov/news-release/nasa-provides-update-on-moon-base-rovers-landers-missions/ | F |
| [AWD-NOV] | NASA Awards Moon Base Transportation, Technology, Science Projects | 2026-11-07 | https://www.nasa.gov/news-release/nasa-awards-moon-base-transportation-technology-science-projects/ | F |
| [PROMISE] | PROMISE mission page | undated | https://www.nasa.gov/mission/promise/ | F |
| [CADRE-N] | CADRE (NASA page) | undated | https://www.nasa.gov/cooperative-autonomous-distributed-robotic-exploration-cadre/ | F |
| [TP-CADRE] | TechPort 116324, CADRE | modified 2026-11-13 | https://techport.nasa.gov/projects/116324 | P |
| [TP-HIRATE] | TechPort 184632, HI-RATE | updated 2026-10-29 | https://techport.nasa.gov/projects/184632 | F |
| [TP-MCOOR] | TechPort 147001, M-Coor | updated 2026-10-29 | https://techport.nasa.gov/projects/147001 | F |
| [TP-IPE] | TechPort 116320, ISRU Pilot Excavator | modified 2026-11-02 | https://techport.nasa.gov/projects/116320 | P |
| [TP-MOONFALL] | TechPort 145008, MoonFALL | modified 2026-05-06 | https://techport.nasa.gov/projects/145008 | P |
| [COLD] | COLDArm | undated | https://www.nasa.gov/cold-operable-lunar-deployable-arm-coldarm/ | F |
| [VIPERW] | When the Moon Dust Settles, It Won't Settle in VIPER's Wheels | 2020-04-07 | https://www.nasa.gov/centers-and-facilities/ames/when-the-moon-dust-settles-it-wont-settle-in-vipers-wheels/ | F |
| [WHEEL] | NASA Challenge Tests Wheel Designs for Moon Base Mobility | 2026-08-17 | https://www.nasa.gov/centers-and-facilities/johnson/nasa-challenge-tests-wheel-designs-for-moon-base-mobility/ | F |
| [IPEX-P] | Infrastructure Pilot Excavator page | undated | https://www.nasa.gov/infrastructure-pilot-excavator/ | F |
| [IPEX-A] | IPEx TRL-5 Design Overview (ASCEND 2024) | 2024 | https://www.nasa.gov/wp-content/uploads/2024/08/ascend24-ipex-trl-5-design-overview.pdf | P |
| [IAC26] | Addressing the Environmental Challenges and Infrastructure Needs of the Lunar South Pole | 2026-10-05 | https://ntrs.nasa.gov/citations/20260008640 | P |
| [SF26] | 2026 Civil Space Shortfalls | 2026-01-12 | https://www.nasa.gov/wp-content/uploads/2026/03/2026-civil-space-shortfalls.pdf | P |
| [CN23] | NASA's Lunar Communications and Navigation Architecture | 2024-01 | https://www.nasa.gov/wp-content/uploads/2024/01/lunar-communications-and-navigation-architecture.pdf | F |
| [CPNT25] | Communications and Navigation Needs for the Foundational Exploration Segment | 2025-12-12 | https://ntrs.nasa.gov/citations/20250010953 | F |
| [SCAN26] | NASA Mission Needs at the Moon: Communications, PNT, and Observability | 2026-08-28 | https://www.nasa.gov/wp-content/uploads/2026/08/scan-cislunar-industry-demand-signal.pdf | F |
| [RF24] | Lunar Reference Frames | 2024-12 | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-lunar-reference-frames.pdf | F |
| [LUNANET] | LunaNet page | undated | https://www.nasa.gov/communicating-with-missions/lunanet/ | F |
| [LNIS5] | LunaNet Interoperability Specification, Version 5 | 2025-01-29 | https://www.nasa.gov/wp-content/uploads/2025/02/lunanet-interoperability-specification-v5-baseline.pdf | P |
| [SRD] | Lunar Relay Services Requirements Document, Rev. B w/DCN 001 | 2022-12-05 | https://www.nasa.gov/wp-content/uploads/2025/08/lunar-relay-services-requirements-document-srd.pdf | P |
| [ESPER25] | NASA's Lunar Communications Relay and Navigation Systems (SpaceOps 2025) | 2025-05-26 | https://ntrs.nasa.gov/citations/20250003321 | F |
| [REFCON] | LCRNS Reference Constellation 3.1 | 2025-03 | https://www.nasa.gov/wp-content/uploads/2025/08/nasa-lunar-communications-relay-and-navigation-systems-lcrns-reference-constellation-3-1.pdf | F |
| [RELAY24] | NASA Selects Lunar Relay Contractor | 2024-09-17 | https://www.nasa.gov/news-release/nasa-selects-lunar-relay-contractor-for-near-space-network-services/ | F |
| [LCRNSp] | LCRNS project page | undated | https://www.nasa.gov/goddard/esc/lcrns/ | F |
| [SCANp] | SCaN & Moon to Mars | undated | https://www.nasa.gov/communicating-with-missions/scan-lunar-support/ | F |
| [LUGRE] | NASA Successfully Acquires GPS Signals on Moon | 2025-03-04 | https://www.nasa.gov/general/nasa-successfully-acquires-gps-signals-on-moon/ | F |
| [NAVD] | NASA Delivers Navigation System for Commercial Lunar Relay | 2026-08-03 | https://www.nasa.gov/technology/space-comms/nasa-delivers-navigation-system-for-commercial-lunar-relay/ | F |
| [MGNSS] | Lunar mGNSS | undated | https://www.nasa.gov/communicating-with-missions/lunar-mgnss/ | F |
| [TIME] | Lunar Time | undated | https://www.nasa.gov/communicating-with-missions/lunar-time/ | F |
| [DTN] | Delay/Disruption Tolerant Networking | undated | https://www.nasa.gov/communicating-with-missions/delay-disruption-tolerant-networking/ | F |
| [G5p] | Lunar 5G page | undated | https://www.nasa.gov/glenn/glenn-expertise-space-exploration/scan/lunar-3gpp/ | F |
| [G5-1p] | Lunar 5G one-pager | 2026-11 | https://www.nasa.gov/wp-content/uploads/2026/11/lunar-5g-one-pager-digital.pdf | F |
| [LSPp] | Lunar Surface Propagation page | undated | https://www.nasa.gov/glenn/glenn-expertise-space-exploration/scan/lunar-surface-propagation/ | F |
| [LSP-1p] | Lunar Surface Propagation one-pager | 2026-09 | https://www.nasa.gov/wp-content/uploads/2026/10/lsp-one-pager-digital.pdf | F |
| [3GPP23] | 3GPP Mobile Telecommunications Technology on the Moon | 2023 | https://www.nasa.gov/wp-content/uploads/2026/02/ieee-aerospace-2023-nasa-5g-ver-7.pdf | P |
| [TP-TLT] | TechPort 116431, Tall Lunar Tower | modified 2025-12-18 | https://techport.nasa.gov/projects/116431 | P |
| [TP-FULCRUM] | TechPort 185458, FULCRUM | modified 2026-08-05 | https://techport.nasa.gov/projects/185458 | P |
| [KASTLE] | KaSTLE | undated | https://www.nasa.gov/glenn/glenn-expertise-space-exploration/scan/kastle/ | F |
| [LEGS] | Lunar Exploration Ground Sites | undated | https://www.nasa.gov/glenn/glenn-expertise-space-exploration/scan/legs/ | F |
| [HPSC] | Hello Universe: NASA's Next-Gen Space Processor Undergoes Testing | 2026-05-12 | https://www.nasa.gov/technology/hello-universe-nasas-next-gen-space-processor-undergoes-testing/ | F |
| [PWR25] | Integrated Lunar Power Strategy Considerations | 2025-12-12 | https://ntrs.nasa.gov/citations/20250010948 | F |
| [MARSPWR] | Mars Surface Power Technology Decision | 2024-12 | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-mars-surface-power-decision.pdf | P |
| [VSAT22] | Three Companies to Help NASA Advance Solar Array Technology for Moon | 2022-08-23 | https://www.nasa.gov/news-release/three-companies-to-help-nasa-advance-solar-array-technology-for-moon/ | F |
| [RFC26] | NASA Fuel Cell Tests Pave Way for Energy Storage on Moon | 2026-05-08 | https://www.nasa.gov/general/nasa-regenerative-fuel-cell-testing/ | F |
| [SPEARS] | NASA Develops Batteries to Power Humanity's Return to Moon | 2026-10-14 | https://www.nasa.gov/centers-and-facilities/langley/nasa-develops-batteries-to-power-humanitys-return-to-moon/ | F |
| [LGL] | LunaGrid-Lite Completes Critical Design Review | 2025-08-20 | https://www.astrobotic.com/lunagrid-lite-completes-critical-design-review-flight-model-underway/ | F |
| [FSP25] | NASA Seeks Industry Feedback on Fission Surface Power | 2025-08-14 | https://www.nasa.gov/centers-and-facilities/glenn/nasa-seeks-industry-feedback-on-fission-surface-power/ | F |
| [DOE26] | NASA, Department of Energy to Develop Lunar Surface Reactor by 2030 | 2026-01-13 | https://www.nasa.gov/news-release/nasa-department-of-energy-to-develop-lunar-surface-reactor-by-2030/ | F |
| [TP-WC] | TechPort 154605, High Power Wireless Charging | modified 2026-01-22 | https://techport.nasa.gov/projects/154605 | P |
| [SCALPSS] | NASA Cameras on Blue Ghost Capture First-of-its-Kind Moon Landing Footage | 2025-03-13 | https://www.nasa.gov/general/nasa-cameras-on-blue-ghost-capture-first-of-its-kind-moon-landing-footage/ | F |
| [TP-PSI] | TechPort 158736, Modeling Plume-Surface Interactions for Landing Pads and Untreated Ground | modified 2026-08-20 | https://techport.nasa.gov/projects/158736 | P |
| [TP-STORM] | TechPort 106706, Ejecta STORM | modified 2026-02-18 | https://techport.nasa.gov/projects/106706 | P |
| [EDS] | NASA's Dust Shield Successfully Repels Lunar Regolith on Moon | 2025-03-27 | https://www.nasa.gov/image-article/nasas-dust-shield-successfully-repels-lunar-regolith-on-moon/ | F |
| [ASTROLAB] | Astrolab Announces NASA Payloads for Upcoming Mission to the Moon | 2026-05-18 | https://astrolab.space/2026/05/18/astrolab-announces-nasa-payloads-for-upcoming-mission-to-the-moon/ | F |
| [TP-LDES] | TechPort 154828, LDES | modified 2025-12-02 | https://techport.nasa.gov/projects/154828 | P |
| [DUST25] | Addressing the Myths: Human Health Risk Assessment Context for Lunar Dust | 2025-07-13 | https://ntrs.nasa.gov/citations/20250000173 | P |
| [RAD25] | Deep Space Radiation Measurements and Crew Radiation Protection for the NASA Artemis Program | 2025-03-31 | https://ntrs.nasa.gov/citations/20250002757 | P |
| [SUN] | To Protect Artemis II Astronauts, NASA Experts Keep Eyes on Sun | 2026-03-16 | https://science.nasa.gov/missions/artemis/artemis-2/to-protect-artemis-ii-astronauts-nasa-experts-keep-eyes-on-sun/ | F |
| [HHP23] | Human Health and Performance for Mars Missions | 2024-01 | https://www.nasa.gov/wp-content/uploads/2024/01/human-health-and-performance.pdf | P |
| [MMPACT-N] | NASA Enables Construction Technology for Moon and Mars Exploration | 2025-05-13 | https://www.nasa.gov/directorates/stmd/nasa-enables-construction-technology-for-moon-and-mars-exploration/ | F |
| [MMPACT22] | NASA's Moon-to-Mars Planetary Autonomous Construction Technology Project: Overview and Status | 2022-09-18 | https://ntrs.nasa.gov/citations/20220013524 | P |
| [MASON] | Redwire Receives NASA Approval to Advance ... Mason | 2025-06-04 | https://rdw.com/newsroom/redwire-receives-nasa-approval-to-advance-cutting-edge-manufacturing-technology-for-building-infrastructure-on-moon-and-mars/ | F |
| [TP-MASON] | TechPort 156392, Mason | modified 2026-10-22 | https://techport.nasa.gov/projects/156392 | F |
| [ARM-N] | Robot Team Builds High-Performance Digital Structure for NASA | 2024-01-17 | https://www.nasa.gov/general/robot-team-builds-high-performance-digital-structure-for-nasa/ | F |
| [ARMp] | ARMADAS project page | undated | https://www.nasa.gov/automated-reconfigurable-mission-adaptive-digital-assembly-systems-armadas/ | F |
| [GALORE] | NASA Kennedy to Develop Tech to Melt Moon Dust, Extract Oxygen | 2019-08-30 | https://www.nasa.gov/general/nasa-kennedy-to-develop-tech-to-melt-moon-dust-extract-oxygen/ | F |
| [SITE23] | Lunar Site Selection | 2024-01 | https://www.nasa.gov/wp-content/uploads/2024/01/lunar-site-selection.pdf | F |
| [HAB22] | Moon to Mars (M2M) Habitation Considerations | 2022-01 | https://ntrs.nasa.gov/citations/20220000524 | P |
| [LOG23] | Lunar Logistics Drivers and Needs | 2024-01 | https://www.nasa.gov/wp-content/uploads/2024/01/lunar-logistics-drivers-and-needs.pdf | F |
| [WATER] | NASA Achieves Water Recovery Milestone on International Space Station | 2023-06-20 | https://www.nasa.gov/missions/station/iss-research/nasa-achieves-water-recovery-milestone-on-international-space-station | F |
| [BARE] | The Bare Necessities: Surviving the Rigors of Space Travel | 2015-09-24 | https://www.nasa.gov/centers-and-facilities/marshall/the-bare-necessities-surviving-the-rigors-of-space-travel/ | F |
| [ISS15] | Space Station Teaches NASA Valuable Lessons About Life Support Systems | 2015-10-30 | https://www.nasa.gov/humans-in-space/space-station-teaches-nasa-valuable-lessons-about-life-support-systems/ | F |
| [ISSWP] | Exploration Lessons Learned from the Space Station | 2024-01 | https://www.nasa.gov/wp-content/uploads/2024/01/exploration-lessons-from-the-international-space-station.pdf | P |
| [ISS23] | ISS as a Testbed for Exploration ECLSS: 2023 Status | 2023-07-16 | https://ntrs.nasa.gov/citations/20230009137 | P |
| [ECLSS26] | Impacts of Reduced Pressure Atmospheres on ECLSS Architectures | 2026-05 | https://ntrs.nasa.gov/citations/20260003925 | P |
| [CARD] | Sunlight Extracts Oxygen From Regolith Using Solar Chemistry | 2026-02-13 | https://www.nasa.gov/centers-and-facilities/johnson/sunlight-extracts-oxygen-from-regolith-using-solar-chemistry/ | F |
| [VIPERp] | VIPER mission page | modified 2026-09-21 | https://science.nasa.gov/mission/viper/ | F |
| — | JPL CADRE page | — | https://www.jpl.nasa.gov/missions/cadre | X (403) |
| — | JPL MoonFall page | — | https://www.jpl.nasa.gov/missions/moonfall/ | X (403) |
| — | JPL "Hello Universe" article | — | https://www.jpl.nasa.gov/news/hello-universe-nasas-next-gen-space-processor-undergoes-testing/ | X (403) |
| — | Nokia newsroom release on the lunar 4G test | — | https://www.nokia.com/newsroom/nokia-and-intuitive-machines-deliver-first-cellular-network-to-the-moon-achieve-some-key-mission-objectives/ | X (403) |
| — | White papers index as linked by the challenge site | — | https://www.nasa.gov/moontomarsarchitecture/white-papers/ | X (404) |
| — | Google Scholar | — | https://scholar.google.com/ | X (429) |
| — | NASA Provides Updates on Moon Base Cargo Landers, Tech Demonstrations | — | address not captured | X (404 at the guessed address) |

Local copies of the PDFs and extracted text are in the session scratch folder and are not part of the repository.
