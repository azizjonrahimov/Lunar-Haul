# NASA Moon to Mars Architecture white papers: what they say about surface logistics, mobility, traffic and protocols

Research note 02, Moon Base series. Opened and written 2026-12-04.

Scope: every white paper listed on https://www.nasa.gov/architecture-white-papers/ on 2026-12-04, the latest Architecture Definition Document (ADD Revision C, December 2025) with its gap lists, and the two 2026 items on the Architecture Definition page (Moon Base User's Guide, CY26 data gaps spreadsheet).

Naming: NASA renamed its lunar surface plan "Moon Base" on 24 March 2026 (User's Guide p.2). Every white paper below predates that and says "Artemis", "Foundational Exploration segment" or "Artemis Base Camp" era terms. The User's Guide maps the older material onto three Moon Base phases.

How to read the references

- "p.N" is the page index inside the PDF file (first page of the file = p.1). Some 2024 papers print a different number on the page; for example the Mobility paper's PDF pages 2 to 5 are printed 3 to 6.
- Short keys in square brackets are defined in section 9.
- "By eye" means I read a value off a chart image; treat it as approximate.
- "My arithmetic" marks a number I derived. NASA did not print it.
- Text in double quotes is copied from the source. For ADD technology gaps I copied the wording from NASA's own spreadsheet of the same gaps (the PDF text layer has broken ligatures) and took the page number from the PDF catalog.

---

## 1. Index of white papers on the page (35 papers; no 2026 section exists yet)

Status words: **read** = read in full; **skimmed** = first pages plus keyword search; **not read** = title and NASA's one-line page description only.

### 2025 (6)

| # | Title | PDF URL | Status and what it says |
|---|---|---|---|
| 1 | Why Moon and Mars: Building an Evolutionary Architecture | https://www.nasa.gov/wp-content/uploads/2025/12/acr25-wp-why-moon-and-mars-v2.pdf | read. Crawl-walk-run case for the Moon before Mars. Gives annual lunar logistics of 5,000 to 6,000 kg for four crew for about 30 days, total comms latency up to 14 s, and over 24 h of maintenance crew time per 28-day mission. |
| 2 | Architecture Definition | https://www.nasa.gov/wp-content/uploads/2025/12/acr25-wp-architecture-definition-v3.pdf | skimmed. Process paper: six guiding questions, "key definition tasks", roadmapping. Supersedes "Systems Analysis of Architecture Drivers" (2022) and "Key Mars Architecture Decisions" (2023), which are no longer listed. No surface numbers. |
| 3 | Architecture-Driven Planetary Protection Considerations | https://ntrs.nasa.gov/api/citations/20250010949/downloads/ACR25%20-%20WP%20-%20Planetary%20Protection.pdf | skimmed. Forward and backward contamination policy, Mars focus. Nothing on logistics or traffic. |
| 4 | Architecture-Driven Data Gaps | https://www.nasa.gov/wp-content/uploads/2025/12/acr25-wp-data-gaps-v3.pdf | read. Defines "data gap", shows DN-001 (sub-metre imaging) in full, lists DN-002 (elevation maps), DN-007 (ice), DN-008 (regolith geotechnics), DN-017 (plume particle velocity). |
| 5 | Integrated Lunar Power Strategy Considerations | https://ntrs.nasa.gov/api/citations/20250010948/downloads/ACR25%20-%20WP%20-%20Lunar%20Power%20Strategy.pdf | read. Self-sufficient elements first, then "external power augmentation" (grid, fission, storage, cables or beaming). Power sources must be landed before the assets that depend on them. |
| 6 | Communications and Navigation Needs for the Foundational Exploration Segment | https://ntrs.nasa.gov/api/citations/20250010953/downloads/ACR25%20-%20WP%20-%20FE%20CPNT%20v2.pdf | read. Surface elements act as comms and PNT hubs; LunaNet frequency plan; 3GPP and Wi-Fi on the surface; real-time absolute position 25 to 50 m needed, 10 m procured; notional link and throughput growth charts. |

### 2024 (12)

| # | Title | PDF URL | Status and what it says |
|---|---|---|---|
| 7 | Lunar Surface Cargo | https://www.nasa.gov/wp-content/uploads/2024/06/acr24-lunar-surface-cargo.pdf | read. Cargo demand 2,500 to 10,000 kg per year with occasional items up to 15,000 kg; lander gap between 500 kg and 12,000 kg. |
| 8 | Lunar Mobility Drivers and Needs | https://www.nasa.gov/wp-content/uploads/2024/06/acr24-lunar-mobility-drivers-and-needs.pdf | read. Cargo must move 50 to 5,000 m from landing point to point of use; items of 500 to 15,000 kg; LTV carries 800 kg; slopes up to 20 degrees; autonomy and interface standards needed. |
| 9 | Priority Science Enabled through Architecture | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-artemis-enables-priority-science.pdf | not read (downloaded only). |
| 10 | Lunar Reference Frames | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-lunar-reference-frames.pdf | read. Mean Earth and Principal Axis frames differ by up to 875 m; Mean Earth endorsed for initial surface operations and location data exchange; no orbital standard endorsed. |
| 11 | Mars Crew Complement Considerations | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-mars-crew-complement.pdf | not read. |
| 12 | Mars Surface Power Technology Decision | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-mars-surface-power-decision.pdf | not read. |
| 13 | Mars Entry, Descent, and Landing Challenges | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-mars-edl-challenges.pdf | not read. |
| 14 | Mars Ascent Propellant Considerations | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-mars-ascent-propellant-considerations.pdf | not read. |
| 15 | Architecture-Driven Technology Gaps | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-architecture-technology-gaps.pdf | read. Defines "technology gap" and the four ranking metrics (criticality, urgency, breadth, depth). The actual list lives in the ADD. |
| 16 | Humans in Space to Accomplish Science Objectives | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-humans-in-space-accomplish-objectives.pdf | read (pp.1-3). What astronauts add to science compared with teleoperated robots. No logistics numbers. |
| 17 | International Partnerships | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-international-partnerships.pdf | not read. |
| 18 | Responsible Exploration | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-responsible-exploration.pdf | not read. |

### 2023 (12)

| # | Title | PDF URL | Status and what it says |
|---|---|---|---|
| 19 | Lunar Communications and Navigation Architecture | https://www.nasa.gov/wp-content/uploads/2024/01/lunar-communications-and-navigation-architecture.pdf | read. Earth visible from the South Pole only about half of each sidereal month; relays needed; surface network options; accuracy needs 100 m (landing), 50 m (surface), 10 m (samples); GPS weak at the Moon. |
| 20 | Lunar Site Selection | https://www.nasa.gov/wp-content/uploads/2024/01/lunar-site-selection.pdf | read. Lighting, slope, Earth visibility; later landings must respect hardware already on the surface (obstacle, plume, shadow). |
| 21 | Analytical Capabilities In-situ vs. Returned | https://www.nasa.gov/wp-content/uploads/2024/01/analytical-capabilities-in-situ-versus-mass-of-returned-lunar-samples.pdf | not read. |
| 22 | Safe and Precise Landing at Lunar Sites | https://www.nasa.gov/wp-content/uploads/2024/01/safe-and-precise-landing-at-lunar-sites.pdf | read. Precision landing within 50 to 100 m; keep-out zones; Apollo 12 sandblasted Surveyor 3 at 155 m; no in-situ plume data. |
| 23 | Surface Extravehicular Activity Architectural Drivers | https://www.nasa.gov/wp-content/uploads/2024/01/surface-eva-architectural-drivers.pdf | read. Dust, logistics transfer as "a major challenge", walk-back limits, site planning. |
| 24 | Lunar Logistics Drivers and Needs | https://www.nasa.gov/wp-content/uploads/2024/01/lunar-logistics-drivers-and-needs.pdf | read. Logistics classes; chart of kg by crew size and days; carriers add 75 to 150 percent. |
| 25 | Mars Communications Disruption and Delay | https://www.nasa.gov/wp-content/uploads/2024/01/mars-communications-disruption-and-delay.pdf | read. Mars blackouts of about 13 to 21 days and one-way delay up to 21 to 23 minutes; robots go to safe mode, crews cannot. |
| 26 | Mars Mission Abort Considerations | https://www.nasa.gov/wp-content/uploads/2024/01/mars-mission-abort-considerations.pdf | not read. |
| 27 | Mars Surface Power Generation | https://www.nasa.gov/wp-content/uploads/2024/01/mars-surface-power-generation-challenges-and-considerations.pdf | not read. |
| 28 | Round-Trip Mars Mission Mass Challenges | https://www.nasa.gov/wp-content/uploads/2024/01/round-trip-mars-mission-mass-challenges.pdf | not read. |
| 29 | Human Health and Performance for Mars Missions | https://www.nasa.gov/wp-content/uploads/2024/01/human-health-and-performance.pdf | not read. |
| 30 | Exploration Lessons Learned from the Space Station | https://www.nasa.gov/wp-content/uploads/2024/01/exploration-lessons-from-the-international-space-station.pdf | not read. |

### 2022 (5)

| # | Title | PDF URL | Status and what it says |
|---|---|---|---|
| 31 | Why NRHO: The Artemis Orbit | https://www.nasa.gov/wp-content/uploads/2023/10/acr22-wp-why-nrho-the-artemis-orbit.pdf | not read. |
| 32 | Why Artemis will Focus on the Lunar South Pole Region | https://www.nasa.gov/wp-content/uploads/2023/10/acr22-wp-why-lunar-south-polar-region.pdf | read (pp.1-4). Polar lighting: "oases of light", travel "along sunlit ridges", Earth-visible and Earth-hidden areas within "single to 10s of kilometers". |
| 33 | Gateway: The Cislunar Springboard for International and Sustainable Deep Space Exploration | https://www.nasa.gov/wp-content/uploads/2023/10/acr22-wp-gateway-the-cislunar-springboard.pdf | not read. |
| 34 | Mars-Forward Capabilities to be Tested at the Moon | https://www.nasa.gov/wp-content/uploads/2023/10/acr22-wp-mars-forward-capabilities-at-the-moon-0.pdf | skimmed (keyword search only). Lists autonomous operations, surface mobility and logistics management as things to rehearse at the Moon. |
| 35 | Mars Transportation | https://www.nasa.gov/wp-content/uploads/2023/10/acr22-wp-mars-transportation.pdf | not read. |

### Papers the task asked for that do not exist on the page

- No stand-alone white paper on autonomous systems and robotics. The subject is covered only inside the ADD and the User's Guide.
- No stand-alone white paper on plume-surface interaction or landing pads. Plume is one section of paper 22 and a set of data gaps.
- No white paper on lunar time. Time appears as one unallocated ADD function (section 4).
- No 2026 white paper. The page's newest section is 2025.
- The 2025 Architecture Update (pp.5, 9) points to a 2024 white paper called "Lunar Logistics and Mobility". No paper with that title is on the page; the closest are papers 7 and 8.
- Papers 7 (p.5) and 8 (p.4) both promise "a white paper on NASA's lunar surface strategy" at the close of the 2024 review cycle. It is not on the page.

### Related documents on https://www.nasa.gov/architecture-definition (read for the gap lists)

| Document | Year | URL | Status |
|---|---|---|---|
| Moon Base User's Guide (NP-2026-04-6806-HQ), 16 pp | 2026 | https://www.nasa.gov/wp-content/uploads/2026/04/moon-base-architecture-users-guide.pdf | read in full |
| Architecture-Driven Data Gaps, CY26 spreadsheet, 59 gaps | 2026 | https://www.nasa.gov/wp-content/uploads/2026/10/cy26-data-gaps.xlsx | titles of all 59 read; DN-017, DN-018, DN-030, DN-034 read in full |
| Architecture Definition Document, Revision C (ESDMD-001, NASA/TP-20250010956), 304 pp. This is the latest revision listed. | 2025 | https://www.nasa.gov/wp-content/uploads/2025/12/add-revision-c-20251211.pdf | read in part: pp.3-11, 27-33, 40-45, 56-67, 74-76, 90-93, 98-100, 156-160, 167-169, 192-198, 200-202, 304. By script only: function names on pp.117-126 and function IDs on pp.170-185. Gap catalog pp.204, 206, 227, 228, 234, 236, 239-243, 246, 250, 251: text read from the matching spreadsheet rows, page numbers and key figures checked against the PDF |
| Architecture-Driven Technology Gaps, Rev C spreadsheet, 57 gaps | 2025 | https://www.nasa.gov/wp-content/uploads/2025/12/2025-architecture-driven-technology-gaps.xlsx | all 57 titles and ranks read; 13 gaps read in full |
| Architecture-Driven Data Gaps, Rev C spreadsheet, 25 gaps | 2025 | https://www.nasa.gov/wp-content/uploads/2025/12/2025-architecture-driven-data-gaps.xlsx | titles only |
| Architecture Update, 2025 Architecture Concept Review (NP-2025-12-6698-HQ), 20 pp | 2025 | https://www.nasa.gov/wp-content/uploads/2025/12/2025-architecture-update-for-publication.pdf | read in full |

---

## 2. Mobility

### 2.1 The mobility functions NASA lists

From the ADD Rev C lunar function list (pp.122-123). These are the functions any mobility system is scored against.

| Function | Text | Mapped in Rev C to |
|---|---|---|
| FN-M-302 L | "Enable local unpressurized surface mobility in sunlit areas and non-PSRs in the south pole region on the lunar surface" | Lunar Terrain Vehicle (p.159) |
| FN-M-304 L | "Enable local unpressurized surface mobility in PSRs at the south pole region of the lunar surface" | Lunar Terrain Vehicle (p.159) |
| FN-M-305 L | "Enable pressurized surface mobility in sunlit areas and non-PSRs" | Pressurized Rover (p.162) |
| FN-M-401 L | "Unload a limited amount of cargo (100s of kg) on the lunar surface" | CLPS (p.148), Human Landing System (p.156) |
| FN-M-402 L | "Unload a moderate amount of cargo (1000s of kg) on the lunar surface" | I found this ID only in the function list (p.122): no element mapping and no entry in the unallocated list |
| FN-M-403 L | "Unload large assets on the lunar surface" | Human-Class Delivery Lander (p.156) |
| FN-M-501 L | "Reposition a limited amount of cargo (100s of kg) in the south pole region on the lunar surface" | Lunar Terrain Vehicle (p.159), Lunar Utility Rover (p.160) |
| FN-M-502 L | "Reposition a limited amount of cargo (100s of kg) at distributed sites on the lunar surface" | unallocated (p.181) |
| FN-M-503 L | "Reposition a moderate amount of cargo (1000s of kg) at the south pole region on the lunar surface" | Lunar Utility Rover (p.160) |
| FN-M-504 to 510 L | Reposition samples and containers, small (10s of kg) or large (100s of kg), unconditioned, refrigerated, frozen or cryogenic | LTV for the three "small amount" ones (p.159) |
| FN-M-601 L | "Relocate exploration assets at the south pole region of the lunar surface" | Lunar Terrain Vehicle (p.159), Pressurized Rover (p.162) |
| FN-M-602 L | "Relocate exploration assets at distributed locations outside of the south pole region on the lunar surface" | unallocated (p.174) |
| FN-M-701 L | "Operate mobility system(s) in uncrewed mode between crew surface missions" | LTV (p.159), Lunar Utility Rover (p.160), Pressurized Rover (p.162) |

NASA's size words are fixed (ADD Rev C p.304, "Quantity Descriptors"): for unloading and repositioning cargo, "Limited Amount" = "100s of kg", "Moderate Amount" = "1000s of kg", large exploration assets = "Assets greater than 6t in mass". For samples, "Small Amount" = "10s of kg" and "Large Amount" = "100s of kg".

### 2.2 Distances

| Quantity | Value | Source |
|---|---|---|
| Separation from lander shadowing | "tens of meters" | [MOB24] p.1 |
| Separation forced by lander blast ejecta | ">1,000 m", "due either to separation between the lander and existing infrastructure or lander ascent" | [MOB24] p.1 |
| Landing area to habitation zone (aggregation of elements) | "up to 5,000 m" | [MOB24] p.1 |
| Demand and capacity mismatch range | "for ranges of 50 to 5,000 m" | [MOB24] p.3 |
| Same, in the Key Takeaways box | "at ranges of 5 to 5,000 m" | [MOB24] p.5. The paper is inconsistent: 50 m in the body, 5 m in the takeaways. |
| Slope, landing zone to habitation zone | "Traverses from landing zones to habitation zones could encounter slopes of up to 20 degrees." | [MOB24] p.3 |
| Typical slopes | "Slopes of more than 10 degrees are common at the lunar South Pole (analogous to unimproved mountain passes)" | [MOB24] p.4 |
| Point of use for large elements | "Associated mobility elements would transport these systems (up to 15 tons) from landing sites to points of use, which can be kilometers away in mountainous terrain." | [ADD-C] p.43 |
| Power source to user separation | "Separation distances could range from several meters between co-located assets at a single site to several kilometers." | [PWR25] p.5 |
| EVA excursion example | "a 2km extravehicular activity range" | [CN23] p.3 |
| Uncrewed driving target for the Foundational Exploration segment | "the uncrewed surface mobility range target for FE segment is 1050 km/year at the lunar South Pole region" | [ADD-C] p.240, gap 0805 |

Why habitation sits uphill: "These conditions are easiest to minimize at higher elevations and on top of ridges, driving elements with high energy needs to higher elevations, or upslope." ([MOB24] p.3). Landers come down in the flatter areas; the base is on the ridge. This is the standing uphill haul.

### 2.3 Masses to be moved

| Item | Mass | Source |
|---|---|---|
| "Smaller deployed demonstrations" | "500-to-2,000 kg" | [MOB24] p.3 |
| Recurring logistics | "2,000 to 6,000 kg per crewed surface mission" | [MOB24] p.3 |
| Large crew elements such as habitation | "12,000-to-15,000 kg" | [MOB24] p.3 |
| Overall mismatch | "on the order of 1,000 to 15,000 kg per asset" | [MOB24] p.3 |
| Summary range | "transporting 500-to-15,000 kg elements or cargo and across distances of up to 5,000 m" | [MOB24] p.4 |
| What planned systems can carry | "Current capabilities planned for lunar surface operations are limited to transporting approximately 1,500 kg of cargo." | [MOB24] p.1 |
| LTV | "limited to 800 kg of uncrewed cargo mass" | [MOB24] p.3 |
| Apollo LRV | "designed to hold a payload of an additional 490 kg" | [MOB24] p.3 |
| Lunar Utility Rover (added 2025) | "can also transport a moderate amount of cargo (thousands of kg)" | [ADD-C] p.61 |
| Large-asset relocation gap | "Capability to manipulate and transport >6-metric ton asset over TBR distance." | [ADD-C] p.243, gap 0808 |

Items shown in the mobility demand chart ([MOB24] p.3, Figure 2; names only, bars carry no printed values): Vertical Solar Array Technologies, Lunar Surface Relay - Mobile, Sample Return Freezer, Fission Surface Power, Initial Surface Habitation, Surface Habitats, Logistics for 2 Crew (with Pressurized Rover), Logistics for 4 Crew (with Pressurized Rover and Habitat), In-Situ Resource Utilization Pilot Plant. The cargo chart ([CARGO24] p.2, Figure 1) adds Lunar Terrain Vehicle, IP Mobility System, Endurance Rover and Pressurized Rover.

### 2.4 How often

- "The frequency of relocation needs can range from single operations for large elements to multiple trips per year for logistics containers or smaller scientific cargo." ([MOB24] p.4)
- "The frequency of traverses between downslope and upslope locations would be driven by the cadence with which landers deliver cargo to the lunar surface and the mass that a given mobility system can carry on each traversal." ([MOB24] p.3)
- Sizing basis: "four crew members operating on the lunar surface for approximately 30 days" ([MOB24] p.3).
- NASA gives no trips-per-year figure and no cycle time.

### 2.5 Speeds

- The Mobility paper gives no speed. It only says autonomous navigation "can increase the speed of mobility elements, especially when crossing locations where terrain obscures communication links" ([MOB24] p.4).
- Moon Base Phase 1 capability target: "Deployment of large crewed and uncrewed rovers with speeds of 10 km/hr." ([UG26] p.9)
- State of the art for comparison: Perseverance "enables typical traverse distances of ~250m/sol or ~700m per multi-sol command cycle" ([ADD-C] p.240).
- 1050 km/year is about 2.9 km per Earth day on average (my arithmetic: 1050 / 365).

### 2.6 Classes of mobility system

| Class | What NASA says | Source |
|---|---|---|
| EVA suit | "For the Human Lunar Return segment, spacesuits provide local lunar surface mobility." | [ADD-C] p.43 |
| Lunar Terrain Vehicle (unpressurized, crewed or uncrewed) | "two suited crewmembers and cargo"; "can be operated autonomously, by teleoperators, or by a single suited crewmember"; "can also act as a surface communications relay and provide positioning, navigation, and timing data" | [ADD-C] p.60 |
| Pressurized Rover (Japan) | "two crew members inside a pressurized cabin"; "extended exploration missions lasting up to 28 days with up to 14 days between cargo resupplies"; operated by one crew member, "remotely by tele-operators on Earth, or via some autonomous operations" | [ADD-C] p.63 |
| Lunar Utility Rover (uncrewed, added at the 2025 review) | "an uncrewed, unpressurized rover that provides cargo and payload mobility, EVA support, and utilization support"; modes "local astronaut control, teleoperated (from Earth), semi-autonomous, and full autonomous control"; has a "manipulator arm"; "will provide power and data interfaces for transported cargo and payloads" | [ADD-C] p.61 |
| Small utility rovers and hoppers | Phase 1 target: "Deployment of small utility rovers and hoppers to conduct science, reconnaissance, and resource discovery." | [UG26] p.9 |
| High-capacity mobility | Listed as a partnership priority: "HIGH CAPACITY MOBILITY SYSTEMS", next to "SMALL MOBILITY AND ROBOTICS" | [UG26] p.15 |
| Independent or integrated | Elements can move away from landers "using independent or integrated mobility systems" (a separate carrier, or wheels built into the element) | [MOB24] p.3 |

Design warnings NASA attaches ([MOB24] p.4): "Wheel and soil interactions for large mobility systems do not scale linearly with transported mass or the size of the mobility system. Transportation becomes exponentially more difficult at the upper end of the mass range." Energy demand depends on "payload masses, desired surface traversal speed, and the ability for the system to survive lunar night conditions." Regolith threatens "wheel wear". And on interfaces: "A stated capability for mass relocation means little if the interfaces between the mobility element and the cargo are incompatible."

---

## 3. Cargo and logistics

### 3.1 The "logistics problem" as NASA frames it

1. Demand is large and recurring. "NASA forecasts a cargo demand range of 2,500 to 10,000 kg per year for annual recurring logistics and some frequency of small to large elements during the Foundational Exploration campaign segment. This includes occasional large cargo deliveries of up to 15,000 kg for elements like rovers or habitation modules." ([CARGO24] p.2). The Key Takeaways box of the same paper says "2,000 to 10,000 kg per year" (p.6): the lower bound differs inside one paper.
2. Landers do not cover the middle. "a gap in cargo lander delivery has been identified between 500 kg and 12,000 kg, for which significant demand exists" ([CARGO24] p.3).
3. Cargo lands in the wrong place. Landing points and points of use are separated by shadow, ejecta and terrain (section 2.2), so "cargo offloading and manipulation will need to be conducted before the crew arrives at each landing location (point of origin) and then again at local lunar exploration and habitation sites (point of use)" ([MOB24] p.1).
4. Crew time is the scarce resource. "This approach optimizes available crew time for tasks that require humans." ([MOB24] p.3). "The goal is to minimize logistics transfer in EVA timelines and maintain utilization objectives during EVAs." ([EVA23] p.3). Today's method is "Crew manual labor to manipulate logistics cargo and payloads that do not provide their own mobility systems. Small mechanical assist with pullies and crew carry." ([ADD-C] p.241).
5. The last metre is unsolved. "Transferring logistics and consumables from logistics landers to habitable elements also presents a major challenge." ([EVA23] p.2). The functions for transferring water and gases to habitats on the surface (FN-L-203 L, FN-L-205 L) and managing waste (FN-L-301 L) are unallocated ([ADD-C] pp.171, 173).

### 3.2 Logistics classes

[LOG23] p.1 defines logistics items as "all the equipment and supplies needed to support mission activities and are not part of a vehicle or element dry mass, with the exception of vehicle propellant and pressurants". Six categories: Consumables; Maintenance items; Spares; Utilization (payloads and research); Outfitting; Packaging, overhead, and carriers.

Mass split for an open-loop example ([LOG23] p.3): water and gases "represent about half of the total logistics needs"; "Crew food and other crew consumables and EVA support items each represent about 20 percent"; maintenance, spares and utilization are the rest. With high life-support closure, "the oxygen and water needs ... totaling almost 40 percent of overall needs, could be largely eliminated."

Carrier overhead ([LOG23] p.3): "this added overhead could be between 75 percent and 150 percent of the base logistics item mass."

### 3.3 Logistics mass by crew size and duration

[LOG23] p.2, Figure 1, axis "Total Required Logistics (kg). Does not include pressurized carriers or tank mass". Bar tops read by eye (the faded top of each bar is NASA's uncertainty band; my reading error is roughly plus or minus 100 kg):

| Days in element(s) | 2 crew | 4 crew |
|---|---|---|
| 7 | about 750 kg | about 1,300 kg |
| 14 | about 1,150 kg | about 1,900 kg |
| 21 | about 1,400 kg | about 2,500 kg |
| 28 | about 1,700 kg | about 3,000 kg |

"the increase is not linear, as certain fixed items are needed regardless of duration or crew size" ([LOG23] p.2).

Printed figures elsewhere:

- "NASA projects annual logistics needs of 5,000 to 6,000 kgs for four crew members operating on the lunar surface for approximately 30 days." ([WMM25] p.5)
- "2,000 to 6,000 kg per crewed surface mission" ([MOB24] p.3)
- Cross-check, my arithmetic: 3,000 kg for 4 crew and 28 days, plus 75 to 150 percent carrier overhead, is 5,250 to 7,500 kg delivered. That brackets the 5,000 to 6,000 kg figure.

### 3.4 Other cargo classes and landers

Cargo types named ([CARGO24] p.2): "many one-time delivery missions for habitation, various types of mobility systems, power augmentation, communications relays, and freezers, among many other potential science and technology development payloads", plus "recurring logistics delivery missions associated with projected crewed missions (assumed to occur on an annual basis)".

Landers ([CARGO24] p.3, Table 1):

| Lander type | Mass delivery capability (kg) | Provider |
|---|---|---|
| CLPS, current task orders | "70 – 475" | U.S. |
| HDL Cargo Lander | "0 – 12,000 or 15,000" | U.S. |
| ESA Argonaut Lander | "Up to 2,100" ("Delivered mass represents cargo platform element + payload") | International |
| JAXA Cargo Lander Capability | "Under Study" | International |

"HDL is the only lander currently expressed in the architecture that can deliver beyond 500 kg to the lunar surface." ([CARGO24] p.6). The ADD also carries a "lunar surface cargo lander" element (added in Revision B, per the revision table on p.3) "delivering moderate amounts of cargo" ([ADD-C] p.59), mapped to FN-T-202 L, "Transport a moderate amount of cargo (1000s of kg) from Earth to south pole region sites on the lunar surface" (p.158).

### 3.5 How many landers a year

No white paper states a number of cargo landers per year. What is stated:

- Crewed missions: "NASA will conduct integrated (combined orbital and surface operations) crew missions on an annual cadence" (LD-05-L, [ADD-C] p.75). "up to four crew members" (LD-06-L, p.75). Surface stays "of up to 33 consecutive Earth days for initial segments, with initial missions lasting for approximately 6 Earth days" (LD-07-L, p.75).
- Moon Base phases ([UG26] p.4). The Guide gives no calendar years or phase lengths and sends the reader to www.nasa.gov/ignition, which I did not open.

| Phase | Launches | Landings | Payload to surface | Lander capability | Crew |
|---|---|---|---|---|---|
| 1 | 25 | 21 | "~4,000 KG" | Phase 1 target: "landers with two metric ton cargo delivery capability" (p.10) | "First crewed Moon Base mission." |
| 2 | 27 | 24 | "~60,000 KG" | "Increase CLPS payload mass capability to 5MT." | "Semi-annual Crewed Missions." |
| 3 | 29 | 28 | "~150,000 KG" | "Increase CLPS payload mass capability to 8MT." | "Continuous Crew Presence." |

Mean payload per landing, my arithmetic: about 190 kg (Phase 1), 2,500 kg (Phase 2), about 5,360 kg (Phase 3).

### 3.6 Offloading and transfer

- Lander services: the cargo lander reference mission "Delivers non-offloaded and/or offloaded cargo", provides services until "the cargo is either offloaded from the lander or in an operational state", "Establishes safe conditions on the lunar surface for the crew to approach the lander", and "Performs any lander end-of-life operations — including potential relocation" ([CARGO24] p.1).
- Target for robotic handling: "Uncrewed logistics transfer methodologies. 100s to 1000s of kgs robotic load handling/transfer capacities. Expand from crew portable to large element-scale volumes. Access from surface level to elevated heights up to 10s of meters." ([ADD-C] p.241, gap 0806).
- First demonstration step: "Demonstration of capabilities to unload and manipulate cargo (10kg) on the surface." ([UG26] p.8).
- Carrier strategy decided (LD-102): "a hybrid strategy for delivering required logistics to elements on the lunar surface using a variety of solutions ranging from small portable carriers to large mated carriers" ([ADD-C] p.75; rationale p.192).
- Transfer distance: no number. Only the principle: "Whether using robotics or crew members to transfer logistics items, a reduction in distance means a reduction in transfer time and risk." ([LAND23] p.2).
- Habitat resupply: the initial surface habitat "can house two crew members ... from a minimum of 7 and up to 33 days with logistics resupply" ([ADD-C] p.57).

### 3.7 Crew time limits

No paper gives a cap in hours for logistics handling. The only printed crew-time number: "similar maintenance tasks could take up over 24 hours of crew time over the course of a 28-day lunar surface mission" ([WMM25] p.5). Tenet RT-4 says: "Maximize crew time available for science, research, and technology development activities within planned mission duration." ([ADD-C] p.92), and lists "pre-positioning assets with uncrewed operations" as a means (p.93).

---

## 4. Communications, navigation, time

### 4.1 What NASA plans

Links and coverage

- "Earth to be visible from the lunar South Pole for only about half of every sidereal month ... (approximately 14 days). This will require deployment of orbiting relays to maintain continuous communications." ([CN23] p.2). "when Earth is visible from the lunar South Pole, it is always seen near the Moon's horizon. The lunar terrain can also adversely affect communications signals traveling over it." (p.2)
- Relay service (LCRNS): "Initially, LCRNS will cover a service volume from 80° S to the South Pole of the Moon and up to 125 km altitude. One bidirectional S-band link, one simultaneous Ka-band return link, and a broadcast Augmented Forward Signal". Later "75° S and up to 200 km and include two bidirectional, simultaneous S-band and Ka-band links, as well as multiple Augmented Forward Signal links." ([ADD-C] p.66)
- Phase 1 target: "Deployment of a second orbital relay constellation with surface imaging capabilities and lunar surface ground stations to enable > 500Mbps capability." and "Deployment of orbital navigation and timing assets." ([UG26] p.8)
- Hubs: "surface exploration elements (e.g., landing systems, rovers, habitats) will serve as C&PNT hubs for other lunar users"; "Certain hubs (e.g., Lunar Terrain Vehicle, Pressurized Rover) will have dual roles as network users and hubs." Later, "NASA could add surface relays to aggregate and relay data, much like a terrestrial cell tower or wireless hub." ([CPNT25] p.2)
- Latency: "The light-time delay to the Moon and back is only a few seconds, but Artemis astronauts can expect total latencies of up to 14 seconds." ([WMM25] p.2)

Standards and radio

- LunaNet Interoperability Specification frequency plan: "Ka- and X-band connections with Earth", "Ka- and S-band connections between lunar relays and surface assets", "C- and S-band connections for lunar surface wireless networking" ([CPNT25] p.2). The paper cites LunaNet specification "Version 5" (p.8), which I did not open.
- Surface network decision (LD-103): "In 2025, the agency adopted a combination of Space-to-Space Communications Systems, WiFi 6, and 3GPP (5G) as the foundational technologies for the agency's lunar surface communication network." ([ADD-C] p.75; detail p.192)
- State of the art: "Ultra high frequency (UHF) systems from Shuttle that can support audio for a maximum of 5 users over a distance of 1.0 km." Target: "a surface network throughput of 25 to 50 Mbps within 10 km" ([ADD-C] p.206, gap 0103, ranked 5 of 57).
- Technologies named for later: optical links, "delay/disruption tolerant networking", "autonomous network management" ([CPNT25] p.6).

Demand (notional charts, [CPNT25] p.5, bar tops read by eye, early / mid / late Foundational Exploration)

| Chart | Early | Mid | Late |
|---|---|---|---|
| Aggregate links with Earth, all users | about 32 | about 45 | about 57 |
| Of which priority (crew-critical) links | about 11 | about 16 | about 18 |
| Cumulative throughput, all users (Mbps) | about 500 | about 860 | about 1,100 |
| Of which priority data (Mbps) | about 450 | about 770 | about 920 |

Maximum throughput by sub-architecture (same page): transportation about 690 Mbps, mobility about 330 Mbps, habitation about 1,020 Mbps, utilization about 280 Mbps. One suit link may carry "five unique data streams and/or service types, each with different data rates and priority" ([CPNT25] p.4).

Position and navigation

- Requirements quoted in 2023: "Human Landing System accuracy requirement of within 100 meters of a planned landing site, surface position accuracy requirement of within 50 meters, and surface sample location marking accuracy requirement of within 10 meters." ([CN23] p.4)
- 2025 finding: "the C&PNT sub-architecture needs to offer a real-time absolute accuracy of 25-50 meters. While NASA needs 25-50-meter accuracy early in the Foundational Exploration segment, NASA has procured systems to realize 10-meter or better accuracy" ([CPNT25] p.4)
- Technology target: "Achieve absolute real-time localization of crew, mobile, and in-place assets to within 10m, 3 sigma enabled by a navigation infrastructure (such as an orbital constellation) defined by a geometric dilution of precision (GDOP) of less than six with at least four broadcast PNT signals." Availability: "Initial navigation infrastructure capability for the FE segment is planned for 40% of 24 hours for the lunar South Pole region with slightly degraded performance during the remainder of the day." Without infrastructure: "crew within 150m and vehicles within 100m, both 3-sigma." ([ADD-C] p.204, gap 0101)
- Why not GPS: "Use of GPS at the Moon is limited by the weakness of GPS signals at lunar distances, GPS satellite geometry, and occultation". Early crews "rely largely on orienteering with use of maps, solar compass, and inertial measurement units." ([CN23] p.4)
- On-board sources: "cameras and optical sensors, light detection and ranging (lidar) payloads, solar compasses, and inertial measurement units" ([CN23] p.4).

Shared map and frames

- "Equivalent coordinates on the lunar surface for Mean Earth and Principal Axis frames can differ by as much as 875 meters" ([RF24] p.2).
- "Both the Mean Earth and Principal Axis frames are accurate to about the meter level, which is about 10% of the navigation accuracy budget for Artemis missions." ([RF24] p.2)
- "The working group endorsed the Mean Earth lunar reference frame as the standard for initial surface operations, including planning and user location data exchange." "The working group did not endorse a corresponding orbital standard" ([RF24] p.3).
- Navigation satellites will probably broadcast "in a single reference frame (and data to support transformations by users)" because of low bandwidth; receivers must do the transformations ([RF24] p.2).
- Map data wanted: imaging at "<0.5 m/pixel preferred", "at least 1-week intervals (every 48 hours preferred) over the course of an entire year" (DN-001, [DG25] p.3); elevation "gridded at < 1 m/pixel with less than 0.1 m relative height error" over "84°S-90°S" (DN-002, [DGX26]).

Time

- The sub-architecture is to "acquire and maintain accurate and precise time from a coordinated lunar time standard traceable to Earth's Coordinated Universal Time" ([ADD-C] p.41).
- Function FN-C-205 L, "Provide a coordinated lunar time scale", exists (p.123).

### 4.2 What NASA leaves open

- Lunar time has no owner. "All the use cases listed above share a single unallocated function for the Human Lunar Return segment, FN-C-205 L: “Provide a coordinated lunar time scale.”" ([ADD-C] p.167). The Guide's timing challenge has no numbers: "Timing systems must be capable of providing precise real-time synchronization between assets on the lunar surface with low latency and drift." ([UG26] p.13)
- Surface networking choice is made at the radio level (UHF, WiFi 6, 5G) but no surface routing, addressing or message layer is described in any document read here.
- Surface location data exchange has no standard yet: the working group "recommended that NASA work with the international community to establish standards for the exchange of surface location data" ([RF24] p.3).
- PNT outside the South Pole region and on the far side is unallocated (FN-C-202 L, FN-C-203 L, [ADD-C] p.169).
- Radio propagation over polar terrain is an open data gap: "there will be uncertainty regarding potential loss of communication between surface assets and/or navigation capability loss" (DN-034 L, [DGX26], Phase 2, Tier 2).
- Accuracy for cooperative work is left to the future: "Surface capabilities utilizing multiple fixed and mobile assets will require greater local and relative navigation accuracy, especially during coordinated operations in close proximity." ([ADD-C] p.204) No number.
- Priority users are named ("those supporting crewed missions", [CPNT25] p.4) but no pre-emption or admission rule is given.
- "Surface PNT Strategy", "Minimum Sustained Communications Capability" and "Maximum Allowable Crewed Communications Disruption" (MD-12) are open key definition tasks ([ADD-C] pp.194, 197). The open-task table is dominated by Mars tasks and does not label each row as lunar or Mars.

---

## 5. Autonomy and robotics: what must work without crew or constant Earth contact

How much of the time: "Assets on the surface of the Moon during the Foundational Exploration will likely spend most of the year uncrewed, but they can still perform utilization and operational activities." ([ADD-C] p.29)

What robots are expected to do uncrewed:

- "cargo unloading, logistics transfers, surface and/or sub-surface sample collection, and infrastructure development (e.g., landing site scouting or preparation)" ([ADD-C] p.29)
- "uncrewed relocation of mobility elements to landing sites around the lunar South Pole, and autonomous deployment of science and utilization packages" (p.29)
- "logistics resupply, outfitting, laying and connecting cables" ([ADD-C] p.43)
- Power system "offloading, emplacement, setup, and connection to a lunar power grid", by "Crew, autonomous systems, or some combination of the two" ([PWR25] p.3)
- Phase 1 demonstrations: cargo handling "(10kg)", "lunar site preparation capabilities", "remote mating/demating of cables" ([UG26] p.8)

Who controls them: three options appear. Earth ("Command and control asset(s) from Earth on the lunar surface during uncrewed periods", FN-A-401 L); crew in lunar orbit ("near–real-time robotic teleoperations" from NRHO, [ADD-C] p.30); or on-board autonomy.

Why teleoperation alone is not enough:

- "To allow for operations at the cadence and speed required to support crew, mobility assets will require sufficient autonomy and/or tele-robotic operation capability to operate throughout the year." ([MOB24] p.4)
- "Navigation without human intervention can increase the speed of mobility elements, especially when crossing locations where terrain obscures communication links. Terrain and obstacle recognition, path planning, and mapping capabilities would empower year-round mobility independent of crew" ([MOB24] p.4)
- "Without gap closure, robotic assets will rely on heritage teleoperation from Earth that has challenges navigating difficult and/or unmapped terrain in a timely manner." ([ADD-C] p.240, gap 0805, ranked 8 of 57)
- Target: "Capability for autonomous surface mobility and navigation to enable accurate location estimation and repositioning of surface assets while uncrewed." (p.240)

Robots near people: FN-A-302 L, "Provide safeguards for automated asset(s) operating near crew", is mapped to the LTV and the utility rover (pp.159-160). Gap 1005 asks for "safe command and control across high-latency and bandwidth-limited networks; built-in or automated safing sequences" and has a child gap "1005-03: In-situ command and control of multiple robotic assets" ([ADD-C] p.251).

Robots with each other: "The ability of multiple robotic mobility systems to work together may also be an enabling feature for future systems. This type of behavior would be additional motivation for standardization among robotic interfaces." ([MOB24] p.4). "Additional requirements to enable autonomy and cooperative operations between robotic systems and crew have been identified to be applied to new systems as part of their development." ([ADD-C] p.100). The requirements themselves are not published in the ADD.

Trust: "Autonomous decision-making with existing technology cannot be done in a way that is trusted to meet performance objectives." Target: software that "can explain their decision-making (or have it inspected) to build trust" ([ADD-C] p.250, gap 1004).

Loss of contact: the only explicit statement concerns crew return: "In the event of an unrecoverable loss of communication with Earth during lunar and Mars missions, onboard autonomy should provide a safe crew return" ([ADD-C] p.91). For Mars, robots "in safe mode and standing down" is the current practice in blackouts, an option "not available to a crewed mission" ([MCD23] pp.1-2). No document states what an uncrewed surface rover should do when its link drops mid-traverse.

Unallocated robotics functions in Rev C ([ADD-C] p.168): FN-A-101 L and FN-A-102 L (robots assisting crew, sunlit and in PSRs), FN-A-105 L ("Interface robotic system(s) with logistics carriers on the lunar surface", listed as unallocated for use case UC-A-103 L although the utility rover maps to it on p.160), FN-A-301 L ("Monitor robotic system(s) performance and health"), and FN-A-103 L reconnaissance (p.177).

---

## 6. Landing, plume and layout constraints

Numbers that exist

| Constraint | Value | Source |
|---|---|---|
| Ejecta separation between a lander and other infrastructure | ">1,000 m" | [MOB24] p.1 |
| Shadow separation from a lander | "tens of meters" | [MOB24] p.1 |
| Evidence of damage at short range | "Apollo 12 sandblasted the Surveyor 3 lander located 155 meters away." | [LAND23] p.4 |
| Precision landing example | "safely touch down within 50 to 100 meters of a given target" | [LAND23] p.1 |
| Landing ellipse example | radius 100 m versus 50 m; the smaller ellipse stays clear of a crater | [LAND23] p.4 |
| Human Landing System accuracy | "within 100 meters of a planned landing site" | [CN23] p.4 |
| Powered descent duration | "approximately 10 minutes"; Earth tracking updates "not feasible" during it | [LAND23] p.3 |
| Lander loiter before landing | HLS "viable to conduct a lunar landing for about 90 days" in NRHO | [SITE23] p.4 |
| Early landing site lighting | "sunlit for approximately 6–6.5 days" | [SITE23] p.2 |

Rules stated without numbers

- "As the number of government and commercial landers on the surface increases, there will be a critical need to ensure that associated keep-out zones are respected." ([LAND23] p.2). No radius, shape or duration is given.
- "The larger the engine, the higher the potential for PSI events that could damage existing surface assets." "surface assets will have to mitigate against PSI ejecta, which may require asset hardening." ([LAND23] p.2)
- "Hardware that remains on the surface could become an obstacle to future landings and surface operations; if that hardware remains in use, future landings will need to account for the plume surface interactions that landers create during descent and ascent. Furthermore, deployed hardware could become an obstacle for sun visibility for previously deployed elements." ([SITE23] p.5)
- "Reusable surface assets are likely to be consolidated at one or more locations, which will have an impact on where we land" ([SITE23] p.4). "subsequent landings might need to be conducted at or around the same locations multiple times" (p.5).
- Layout drivers: "lunar blast ejecta from landing vehicles, long shadows that could impair solar array systems, and aggregation of elements in general vicinity of each other" ([CPNT25] p.4). EVA "walk-back distance" and "distances the mobility elements can be driven or teleoperated before requiring charging" ([EVA23] p.4).
- Lander end of life: the lander may need "potential relocation — ensuring that the cargo or other surface assets are not adversely affected by the lander after landing operations" ([CARGO24] p.1).
- Power ordering: "NASA must emplace external power systems before landing assets that rely on external power" ([PWR25] p.3).

What is unknown

- "NASA currently lacks direct in-situ measurements of PSI phenomena, leaving predictions largely qualitative and uncertain." ([LAND23] p.4)
- DN-017 L and DN-018 L (plume particle velocity; landing site alteration) are Tier 1, Phase 1 in the CY26 list. DN-018 now includes "the cumulative landing site alteration from repeated landings at an established pad over time including progressive erosion of prepared surfaces and ejecta damage to nearby fixed assets" ([DGX26]).
- Mitigation by construction is a technology gap, not a plan: walls and barriers for "PSI ejecta mitigation" (gap 0504, [ADD-C] p.227) and "pathways, launch/landing pads, walls, and shelters" (gap 0505, p.228), ranked 30 and 29 of 57. Phase 3 lists "Regolith manipulation and site preparation." ([UG26] p.4)

No paper gives: a pad-to-pad separation, a pad-to-habitat distance other than ">1,000 m", an ejecta speed, a keep-out time window around a landing or ascent, or a rule for where rovers and crew must be during one.

---

## 7. Gaps and unmet needs, quoted exactly

| # | Topic | Exact quote | Paper, page |
|---|---|---|---|
| 1 | Mobility capacity | "In total, current demand and mobility capacity are mismatched on the order of 1,000 to 15,000 kg per asset for ranges of 50 to 5,000 m." | [MOB24] p.3 |
| 2 | Mobility technology | "This combination of factors creates a significant technological gap between existing systems and mobility demands for future exploration." | [MOB24] p.4 |
| 3 | Mobility capacity | "Currently, the surface mobility capability expressed in the architecture is limited to 800 kg. However, future mobility demands include aggregated logistics and larger elements as massive as 12,000 kg or more." | [MOB24] p.5 |
| 4 | Cargo landers | "Despite the capabilities currently in development, a gap in cargo lander delivery has been identified between 500 kg and 12,000 kg, for which significant demand exists." | [CARGO24] p.3 |
| 5 | Cargo return | "The capacity needed to achieve stated objectives greatly exceeds the return capability offered by existing elements." | [CARGO24] p.3 |
| 6 | Logistics transfer | "Transferring logistics and consumables from logistics landers to habitable elements also presents a major challenge." | [EVA23] p.2 |
| 7 | Offloading (gap 0806, rank 7) | "Without gap closure, crew would be required to manually move all payloads from landers, which will reduce crew time for other mission critical activities and extravehicular activities." | [ADD-C] p.241 |
| 8 | Autonomous mobility (gap 0805, rank 8) | "Current human-in-the-loop teleoperation for navigation and pathfinding may be insufficient for the level of support that robotic assets will be expected to provide for exploration missions." | [ADD-C] p.240 |
| 9 | Large asset relocation (gap 0808, rank 25) | "Payload and cargo manipulation systems currently in development do not address the need for a system capable of repeatedly moving large, human-rated assets across short to long distances on the lunar surface." | [ADD-C] p.243 |
| 10 | Conditioned logistics (gap 0701, rank 23) | "Capability to package and maintain environmentally conditioned supplies and commodities is lacking." | [ADD-C] p.234 |
| 11 | Surface docking (gap 0807, rank 15) | "No existing dust-tolerant berthing/docking fills the need." | [ADD-C] p.242 |
| 12 | Surface comms (gap 0103, rank 5) | "Neither technology has yet to be enabled on the lunar surface and there are some concerns towards multipath being difficult for UHF space-to-space communication systems that may reduce the useable distance." | [ADD-C] p.206 |
| 13 | Surface PNT (gap 0101, rank 20) | "Current positioning, navigation, and timing (PNT) systems for exploration assets and crew provide relative position but lack the ability to precisely determine their absolute location." | [ADD-C] p.204 |
| 14 | Lunar time | "All the use cases listed above share a single unallocated function for the Human Lunar Return segment, FN-C-205 L: “Provide a coordinated lunar time scale.”" | [ADD-C] p.167 |
| 15 | Trusted autonomy (gap 1004, rank 33) | "Autonomous decision-making with existing technology cannot be done in a way that is trusted to meet performance objectives." | [ADD-C] p.250 |
| 16 | Robot interface standard | "The International External Robotic Interface Interoperability Standards currently only addresses robotic attachments in a microgravity environment; it needs additional work to define requirements for operation on the lunar and Martian surfaces" | [ADD-C] p.100 |
| 17 | Common containers | "Identification of common equipment, container, loading and offloading solutions across the architecture is a priority to simplify the training on systems, reduce cargo sparing, and promote efficiency in sustaining missions." | [ADD-C] p.100 |
| 18 | Robotic maintenance | "3) automating or having robotics perform maintenance tasks where possible. The last item represents an architecture gap that needs additional development." | [ADD-C] p.93 |
| 19 | Power distribution (gap 0903, rank 24) | "There are no current PMAD options capable of distributing multi-kW power at high voltage over km-scale distances in harsh surface environments." | [ADD-C] p.246 |
| 20 | Plume | "NASA currently lacks direct in-situ measurements of PSI phenomena, leaving predictions largely qualitative and uncertain." | [LAND23] p.4 |
| 21 | Plume (DN-017 L, Tier 1) | "Plume surface interaction is a complex phenomenon, and current estimates are insufficient to accurately predict the behavior of regolith and its effects on vehicle performance." | [DGX26] row DN-017 L; Rev C version at [ADD-C] p.281 |
| 22 | Radio propagation (DN-034 L, Tier 2) | "Without characterization of how the lunar surface interferes with and propagates communication signals, there will be uncertainty regarding potential loss of communication between surface assets and/or navigation capability loss." | [DGX26] row DN-034 L |
| 23 | Interoperability | "RT-7 guides interface standardization for all elements, but specific designs and requirements for interoperability are still undergoing studies and refinement. In many cases, these studies focus on a subset of relevant elements and may fall short of architecture-wide coordination." | [ADD-C] p.100 |
| 24 | Dust (gap 0801, rank 1) | "Without gap closure, systems may be damaged by dust particles and unable to perform at expected reliabilities or for expected durations." | [ADD-C] p.236 |

Moon Base Phase 1 "functional gaps" ([UG26] pp.8-10). The Guide defines them as "architecture functions that are either currently unallocated to any existing elements, or functions that need additional performance to be fully satisfied" (p.9). Those in our area:

| Sub-architecture | Functional gaps listed | Page |
|---|---|---|
| Autonomous Systems and Robotics | FN-A-104 L "Perform robotic manipulation of payloads, logistics, and/or equipment on the lunar surface."; FN-A-105 L "Interface robotic system(s) with logistics carriers on the lunar surface."; FN-A-201 L "Control robotic system(s) in sunlit areas and non-PSRs on the lunar surface from Earth."; FN-A-302 L "Provide safeguards for automated asset(s) operating near crew."; FN-A-401 L "Command and control asset(s) from Earth on the lunar surface during uncrewed periods."; FN-M-401 L "Unload a limited amount of cargo (100s of kg) on the lunar surface."; FN-M-501 L "Reposition a limited amount of cargo (100s of kg) in the south pole region on the lunar surface." | p.8 |
| C&PNT | FN-C-101 L, FN-C-103 L "Provide communications and data exchange between assets on the lunar surface.", FN-C-105 L, FN-C-201 L "Provide position, navigation, and timing services at the south pole region on the lunar surface." | p.8 |
| Logistics | FN-L-101 L "Provide mating between pressurized assets on the lunar surface."; FN-L-201 L "Transfer pressurized cargo into habitable assets on the lunar surface."; FN-L-203 L water; FN-L-205 L gases | p.9 |
| Mobility | FN-M-302 L, FN-M-304 L (unpressurized mobility, sunlit and PSR); FN-A-103 L reconnaissance | p.10 |
| Transportation (cargo) | FN-T-201 L "100s of kg", FN-T-202 L "1000s of kg" from Earth to South Pole sites | p.10 |

"Moving Logistics" challenge ([UG26] p.13): "Manipulating and transferring lunar surface logistics requires robotic systems for off-loading and manipulating payloads, as well as long-duration packaging systems for protecting cargo." Linked technology gaps: #0701, #0806, #1001.

Top of the Rev C technology gap ranking ([ADD-C] p.200; rank numbers from [TGX25]): 1 Lunar Dust-Tolerant Systems and Dust Mitigation (0801); 2 Extreme Environment Avionics (0201); 3 Systems to Survive and Operate through Extended Periods of Lunar Shadow (0301); 4 Cryogenic Fluid Transfer (1107); 5 High-bandwidth, High-reliability Surface-to-Surface Communications (0103); 6 Mars Transportation Propulsion (1104); 7 Payload Offloading, Handling, and Manipulation for Surface Assets (0806); 8 Autonomous Surface Mobility and Navigation (0805). Three of the top eight are ours (5, 7, 8).

---

## 8. What this means for LunarHaul

### (a) Numbers our simulation should adopt

| Parameter | Value to adopt | Quote | Source |
|---|---|---|---|
| Haul distance, landing point to point of use | 50 m to 5,000 m; treat 1,000 m as the minimum for anything landed near existing assets | "for ranges of 50 to 5,000 m"; "Lander blast ejecta constraints (>1,000 m)" | [MOB24] pp.3, 1 |
| Grade on the haul route | up to 20 degrees; more than 10 degrees is normal | "slopes of up to 20 degrees"; "Slopes of more than 10 degrees are common" | [MOB24] pp.3, 4 |
| Job mass classes | 100s of kg, 1000s of kg, more than 6 t | "Limited Amount 100s of kg", "Moderate Amount 1000s of kg", "Assets greater than 6t in mass" | [ADD-C] p.304 |
| Job mass ranges | 500 to 2,000 kg (demos); 2,000 to 6,000 kg per crewed mission (logistics); 12,000 to 15,000 kg (habitats) | see section 2.3 | [MOB24] p.3 |
| Rover payload | 800 kg (LTV, uncrewed); "thousands of kg" (utility rover); about 1,500 kg planned overall | "limited to 800 kg of uncrewed cargo mass" | [MOB24] p.3; [ADD-C] p.61 |
| Rover speed | 10 km/h as the stated target for large rovers | "large crewed and uncrewed rovers with speeds of 10 km/hr" | [UG26] p.9 |
| Uncrewed driving per rover-year | 1,050 km | "1050 km/year" | [ADD-C] p.240 |
| Annual surface cargo, pre-Moon Base framing | 2,500 to 10,000 kg per year, with single items up to 15,000 kg | "cargo demand range of 2,500 to 10,000 kg per year" | [CARGO24] p.2 |
| Moon Base scenario scale | Phase 1: 21 landings, about 4,000 kg. Phase 2: 24 landings, about 60,000 kg. Phase 3: 28 landings, about 150,000 kg | "21 LANDINGS ~4,000 KG", "24 LANDINGS ~60,000 KG", "28 LANDINGS ~150,000 KG" | [UG26] p.4 |
| Lander payload classes | 70 to 475 kg; 2 t; 5 t; 8 t; 12,000 or 15,000 kg | Table 1; "two metric ton"; "5MT"; "8MT" | [CARGO24] p.3; [UG26] pp.4, 10 |
| Crew demand driver | 4 crew, about 30 days: 5,000 to 6,000 kg a year | "annual logistics needs of 5,000 to 6,000 kgs for four crew members ... approximately 30 days" | [WMM25] p.5 |
| Carrier overhead on logistics | plus 75 to 150 percent | "between 75 percent and 150 percent of the base logistics item mass" | [LOG23] p.3 |
| Crew presence | annual (baseline), twice a year (Phase 2), continuous (Phase 3); stays up to 33 days | "annual cadence"; "Semi-annual Crewed Missions."; "Continuous Crew Presence."; "up to 33 consecutive Earth days" | [ADD-C] p.75; [UG26] p.4 |
| Uncrewed share of the year | most of it | "will likely spend most of the year uncrewed" | [ADD-C] p.29 |
| Pressurized rover resupply interval | 14 days | "up to 28 days with up to 14 days between cargo resupplies" | [ADD-C] p.63 |
| Robotic handling capacity | 100s to 1000s of kg, reach up to 10s of metres above ground | "100s to 1000s of kgs robotic load handling/transfer capacities ... elevated heights up to 10s of meters" | [ADD-C] p.241 |
| Position error, with infrastructure | 10 m, 3 sigma (target); 25 to 50 m (early need) | "to within 10m, 3 sigma"; "real-time absolute accuracy of 25-50 meters" | [ADD-C] p.204; [CPNT25] p.4 |
| Position error, without infrastructure | 100 m vehicles, 150 m crew, 3 sigma | "crew within 150m and vehicles within 100m, both 3-sigma" | [ADD-C] p.204 |
| Navigation signal availability | 40 percent of each 24 h at first | "planned for 40% of 24 hours" | [ADD-C] p.204 |
| Direct-to-Earth availability at the pole | about half of each month | "for only about half of every sidereal month" | [CN23] p.2 |
| Earth round-trip latency for teleoperation | up to 14 s | "total latencies of up to 14 seconds" | [WMM25] p.2 |
| Surface network | 25 to 50 Mbps within 10 km; legacy UHF 5 users over 1 km | "25 to 50 Mbps within 10 km"; "maximum of 5 users over a distance of 1.0 km" | [ADD-C] p.206 |
| Map frame | Mean Earth for surface work; mixing frames costs up to 875 m | "can differ by as much as 875 meters" | [RF24] p.2 |
| Landing dispersion | 50 to 100 m | "within 50 to 100 meters of a given target" | [LAND23] p.1 |
| Plume damage precedent | damage observed at 155 m | "sandblasted the Surveyor 3 lander located 155 meters away" | [LAND23] p.4 |
| Shared power | 20 kW between elements (target); Phase 1 demo 5 kW and 120+ hours of darkness | "target surface power available between elements for FE segment is 20 kW"; "Demonstrate 5 kW power generation and storage, as well as survival through 120+ hours of darkness" | [ADD-C] p.246; [UG26] p.10 |
| Maintenance load on crew | more than 24 h per 28-day mission | "over 24 hours of crew time over the course of a 28-day lunar surface mission" | [WMM25] p.5 |

Caution: the ">1,000 m" ejecta figure is the only keep-out distance NASA prints, and NASA itself says plume predictions are "largely qualitative and uncertain". Use it as a default, sweep it, and say so.

### (b) NASA problem statements that match what we already study

P1, logistics marketplace

- The haul problem is stated as a dispatch problem: traverse frequency is "driven by the cadence with which landers deliver cargo to the lunar surface and the mass that a given mobility system can carry on each traversal" ([MOB24] p.3).
- Pre-positioning before crew arrival is the stated goal: "empower mission planners to better stage cargo and assets prior to crew arrival, increasing available crew utilization time" ([MOB24] p.4).
- NASA wants a market: "Fostering a marketplace for lunar logistics will empower government and industry to develop the capabilities and operational competencies" ([UG26] p.14); "LOGISTICS SERVICES" is a partnership priority (p.15); procurement by "bulk buys and multiple awards" (p.6); "commercial entities could create demand for additional services and find opportunities to supply them" ([AU25] p.9).
- Many owners, mixed fleet: "a mixed cargo lander fleet approach" for "dissimilar redundancy" ([CARGO24] p.3). The same logic applies to surface haulers, though NASA does not say so.
- Technology gap 0701 names "automated asset tracking" and a child gap "0701-03: Uncrewed robotic logistics management" ([ADD-C] p.234).

P2, Lunar ATC

- Keep-out zones: "there will be a critical need to ensure that associated keep-out zones are respected" ([LAND23] p.2).
- Repeated landings near standing hardware: [SITE23] p.5 (quoted in section 6).
- Ejecta separation of more than 1,000 m "due either to separation between the lander and existing infrastructure or lander ascent" ([MOB24] p.1): both arrivals and departures close the area.
- Robots near crew: FN-A-302 L and gap 1005 ("Safe Human-Robot Interaction and Teaming").
- Prepared "pathways, launch/landing pads" appear only as a construction technology gap ([ADD-C] p.228). Roads and pads are assumed to come; rules for using them are not discussed.

P3, LRIP

- Positioning without GPS: [CN23] p.4; gap 0101.
- Shared map: Mean Earth frame, exchange standard still to be made ([RF24] p.3); data gaps DN-001, DN-002.
- Time: unallocated function FN-C-205 L.
- Radio and mesh: rovers and landers as hubs, surface relays, 5G and WiFi 6, DTN ([CPNT25] pp.2, 6; [ADD-C] p.75); the LTV as a relay ([ADD-C] p.60).
- Lost link: "terrain obscures communication links" ([MOB24] p.4); Earth below the horizon half the month; propagation data gap DN-034.
- Interoperability across owners: "Solutions must be interoperable for multiple providers and users across NASA, international, and commercial assets." ([ADD-C] p.206). "Establishing shared standards that support autonomy" ([MOB24] p.4).

### (c) Problem statements nobody in these papers answers

Method: I searched the text of all 23 documents I downloaded (20 white papers, the User's Guide, the Architecture Update and the 304-page ADD) for traffic, deconflict, right of way, reservation, collision, congestion, queue, auction, dispatch, lost link, loss of communication, spoof, jamming, authentic, cybersecurity, keep-out, road, fleet, multi-robot, swarm. Hits were: "keep-out zones" once ([LAND23] p.2); "avoiding collisions" once, about landers ([LAND23] p.1); "space traffic coordination" once, in a policy quotation about orbit ([ADD-C] p.96); "cybersecurity" once, same quotation; "loss of communication" for crew return ([ADD-C] p.91) and suits (p.223); "marketplace" twice ([UG26] pp.6, 14); "fleet" for cargo landers ([CARGO24] pp.3, 5) and for Mars helicopters ([UG26] p.2); "collision" three times in the 2022 South Pole paper, about impacts in lunar history. Nothing on surface traffic, reservations, rights of way, auctions, authentication or spoofing. The claims below rest on that search and on the pages read. The search covered the whole ADD text; it did not cover the 15 white papers I never downloaded (mostly Mars).

1. Who decides which hauler moves which cargo when several owners share the surface? NASA states the demand (2,500 to 10,000 kg a year, 21 to 28 landings per phase), wants "a marketplace for lunar logistics", and stops. No allocation rule, price signal or priority scheme between NASA, partner and commercial cargo appears. This is the P1 question and it is open.

2. How do surface vehicles share a route? Every delivery climbs from the landing area to the ridge (up to 5,000 m, up to 20 degrees) and Phase 1 already targets large rovers at 10 km/h with utility rovers, hoppers and crew on foot in the same area. No document mentions right of way, passing, following distance, speed limits near people, or route reservation. P2 is open.

3. What is the landing and ascent keep-out, in metres and minutes, and who clears it? NASA prints ">1,000 m" and "keep-out zones" but no time window, no rule for rovers caught inside, no notice period, and no authority that closes and reopens the zone. With more than twenty landings per phase plus crew ascents, a time-windowed reservation of the landing zone and the haul corridor would help most here. The plume data gaps (DN-017, DN-018, Tier 1) mean any rule must carry an adjustable radius.

4. What should a rover do when it loses its link mid-haul? NASA expects links to drop behind terrain and Earth to be out of view half the month, and wants "automated safing sequences", but describes no agreed behaviour: stop, continue to the next waypoint, return, or hold a reservation for how long. A shared lost-link rule matters as soon as two owners' vehicles meet.

5. Who keeps time, and how good must it be between surface assets? The lunar time scale function is unallocated and the Guide asks for "low latency and drift" with no number. Any reservation or handshake protocol needs a stated clock error budget; none is published.

6. In what format do assets tell each other where they are and what they see? The frame is chosen (Mean Earth) but the "standards for the exchange of surface location data" are still a recommendation. Nothing is said about sharing hazard or map updates between vehicles, or about how to handle the 100 to 150 m position error when the navigation signal is absent 60 percent of the day.

7. What is the hand-off between lander, hauler and habitat? NASA says an incompatible interface makes carrying capacity meaningless, the robotic interface standard covers only microgravity, and "common ... container, loading and offloading solutions" are "a priority". No message-level custody transfer, cargo identity, or proof-of-delivery scheme is described. "Logistics Carrier and Interface Strategy" is an open task ([ADD-C] p.195).

8. How do several robots cooperate on one load or one site? NASA says this "may also be an enabling feature" and lists "In-situ command and control of multiple robotic assets" as a child gap. No coordination method, and no rule for robots from different providers.

9. How are commands and position reports trusted on a multi-provider network? The surface network target says "secure" once. Authentication, integrity checking and spoofed or faulty position reports are not discussed anywhere in the material read. For a protocol where a false "zone clear" message can put a rover under a descending lander, this is the gap with the highest consequence.

10. How is charging and shared power scheduled for mobile assets? NASA plans a grid ("Recharging mobility assets", wireless charging for rovers, 20 kW between elements) and notes that drive distance before charging shapes the layout. No queueing or booking of charge points, and no link between energy state and job assignment.

---

## 9. Sources

All opened 2026-12-04. "Document date" is the release date printed in the document where one exists; otherwise the PDF or spreadsheet creation or modification date from file metadata, marked (file).

| Key | Document | URL | Document date |
|---|---|---|---|
| page | Architecture white papers index page | https://www.nasa.gov/architecture-white-papers/ | live page |
| page | Architecture Definition page | https://www.nasa.gov/architecture-definition | live page |
| [UG26] | Moon Base User's Guide, NP-2026-04-6806-HQ | https://www.nasa.gov/wp-content/uploads/2026/04/moon-base-architecture-users-guide.pdf | April 2026 (publication number); file created 2026-05-01, modified 2026-07-01 |
| [DGX26] | Architecture-Driven Data Gaps, CY26 (xlsx) | https://www.nasa.gov/wp-content/uploads/2026/10/cy26-data-gaps.xlsx | 2026-10-06 (file modified) |
| [ADD-C] | Moon to Mars Architecture Definition Document, ESDMD-001 Revision C | https://www.nasa.gov/wp-content/uploads/2025/12/add-revision-c-20251211.pdf | 12/12/2025 (revision table, p.4) |
| [TGX25] | Architecture-Driven Technology Gaps in ADD Rev C (xlsx) | https://www.nasa.gov/wp-content/uploads/2025/12/2025-architecture-driven-technology-gaps.xlsx | 2025-12-09 (file) |
| - | Architecture-Driven Data Gaps in ADD Rev C (xlsx) | https://www.nasa.gov/wp-content/uploads/2025/12/2025-architecture-driven-data-gaps.xlsx | 2025-12-10 (file) |
| [AU25] | Architecture Update, 2025 Architecture Concept Review, NP-2025-12-6698-HQ | https://www.nasa.gov/wp-content/uploads/2025/12/2025-architecture-update-for-publication.pdf | December 2025; file 2025-12-31 |
| [WMM25] | Why Moon and Mars: Building an Evolutionary Architecture | https://www.nasa.gov/wp-content/uploads/2025/12/acr25-wp-why-moon-and-mars-v2.pdf | 2025-12-10 (file) |
| - | Architecture Definition (white paper) | https://www.nasa.gov/wp-content/uploads/2025/12/acr25-wp-architecture-definition-v3.pdf | 2025-12-11 (file) |
| - | Architecture-Driven Planetary Protection Considerations | https://ntrs.nasa.gov/api/citations/20250010949/downloads/ACR25%20-%20WP%20-%20Planetary%20Protection.pdf | 2025-12-02 (file) |
| [DG25] | Architecture-Driven Data Gaps (white paper) | https://www.nasa.gov/wp-content/uploads/2025/12/acr25-wp-data-gaps-v3.pdf | 2025-12-11 (file) |
| [PWR25] | Integrated Lunar Power Strategy Considerations | https://ntrs.nasa.gov/api/citations/20250010948/downloads/ACR25%20-%20WP%20-%20Lunar%20Power%20Strategy.pdf | 2025-12-01 (file) |
| [CPNT25] | Communications and Navigation Needs for the Foundational Exploration Segment | https://ntrs.nasa.gov/api/citations/20250010953/downloads/ACR25%20-%20WP%20-%20FE%20CPNT%20v2.pdf | 2025-12-03 (file) |
| [CARGO24] | Lunar Surface Cargo | https://www.nasa.gov/wp-content/uploads/2024/06/acr24-lunar-surface-cargo.pdf | June 2024 (URL); file 2024-08-23 |
| [MOB24] | Lunar Mobility Drivers and Needs | https://www.nasa.gov/wp-content/uploads/2024/06/acr24-lunar-mobility-drivers-and-needs.pdf | 2024-06-24 (file) |
| [RF24] | Lunar Reference Frames | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-lunar-reference-frames.pdf | 2024-12-10 (file) |
| [TG24] | Architecture-Driven Technology Gaps (white paper) | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-architecture-technology-gaps.pdf | December 2024 (URL); file re-issued 2025-06-25 |
| - | Humans in Space to Accomplish Science Objectives | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-humans-in-space-accomplish-objectives.pdf | 2024-11-22 (file) |
| [CN23] | NASA's Lunar Communications and Navigation Architecture | https://www.nasa.gov/wp-content/uploads/2024/01/lunar-communications-and-navigation-architecture.pdf | 2024-01-17 (file); 2023 review |
| [SITE23] | Lunar Site Selection | https://www.nasa.gov/wp-content/uploads/2024/01/lunar-site-selection.pdf | 2024-01-17 (file), modified 2024-07-23; 2023 review |
| [LAND23] | Safe and Precise Landing at Lunar Sites | https://www.nasa.gov/wp-content/uploads/2024/01/safe-and-precise-landing-at-lunar-sites.pdf | 2024-01-19 (file); 2023 review |
| [EVA23] | Surface EVA Architectural Drivers | https://www.nasa.gov/wp-content/uploads/2024/01/surface-eva-architectural-drivers.pdf | 2024-01-16 (file); 2023 review |
| [LOG23] | Lunar Logistics Drivers and Needs | https://www.nasa.gov/wp-content/uploads/2024/01/lunar-logistics-drivers-and-needs.pdf | 2024-01-24 (file); 2023 review |
| [MCD23] | Mars Communications Disruption and Delay | https://www.nasa.gov/wp-content/uploads/2024/01/mars-communications-disruption-and-delay.pdf | 2024-01-17 (file); 2023 review |
| - | Why Artemis will Focus on the Lunar South Pole Region | https://www.nasa.gov/wp-content/uploads/2023/10/acr22-wp-why-lunar-south-polar-region.pdf | 2023-04-17 (file); 2022 review |
| - | Mars-Forward Capabilities to be Tested at the Moon | https://www.nasa.gov/wp-content/uploads/2023/10/acr22-wp-mars-forward-capabilities-at-the-moon-0.pdf | 2023-04-18 (file); 2022 review |
| - | Priority Science Enabled through Architecture (downloaded, not read) | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-artemis-enables-priority-science.pdf | 2024-11-06 (file) |

### What failed or was not done

- Nothing failed to download. All 26 files fetched (23 PDF, 3 XLSX) returned valid content.
- The browser's link listing returned no PDF links for the white papers page, because the links there have no visible text. I recovered all 35 with a script query on the page. Titles and URLs in section 1 come from that query.
- Sixteen of the 35 white papers were not read (9 Mars papers, NRHO, Gateway, International Partnerships, Responsible Exploration, Analytical Capabilities, Priority Science, ISS Lessons; see the index). Three were only skimmed.
- ADD Revision C was read in part (page ranges listed in section 1), not cover to cover. In particular the use-case list, most element mapping pages, and the full text of 44 of the 57 technology gaps were not read.
- Chart values: four chart pages were rendered and read by eye ([LOG23] p.2, [MOB24] p.3, [CARGO24] p.2, [CPNT25] p.5). Other figures (for example [CN23] Figure 2 range comparison, [CARGO24] Figure 2 lander capability versus demand, [PWR25] Figure Three power needs) were not read; their numbers are not in this note.
- Not opened: www.nasa.gov/ignition (phase dates and details), the LunaNet Interoperability Specification v5, the International Communication System Interoperability Standard, the 2024 Civil Space Shortfall Ranking, the 2025 and 2024 objective mapping spreadsheets, ADD Revisions A and B.
- No ADD revision later than C and no 2026 white papers were listed on 2026-12-04. NASA has published each year's set in December, so this note should be re-checked after the 2026 review products appear.
