# NASA architecture white papers and the Architecture Definition Document: the complete reading

Research note 08, Moon Base series. Opened and written 2026-12-04. Second pass on source 2 of the Phase 7 reading (https://www.nasa.gov/architecture-white-papers/ and the Moon to Mars Architecture pages one level out). It completes note 02 (`02_architecture_white_papers.md`) and does not repeat it: read note 02 first for mobility, cargo, communications, autonomy and landing numbers from the sixteen papers read there.

How to read the references

- "p.N" is the page index inside the PDF file (first page of the file = p.1). In ADD Revision C the index equals the printed page number. For the communications and rendezvous standards the printed page is given as well (for example "PDF p.110, printed 3-83").
- Keys in square brackets are defined in section 7. Keys from note 02 keep their meaning ([ADD-C], [TGX25], [DGX26], [UG26], [MOB24], [CARGO24], [LAND23], [SITE23], [MCD23] and so on).
- Text in double quotes is copied from the source. Where the PDF text layer breaks ligatures (for example "insuIicient") I restored the word. Gap texts are copied from NASA's spreadsheets.
- "My count", "by script" and "Transfer:" mark things I derived. NASA did not print them.
- Naming: NASA has called its lunar surface programme the Moon Base since 24 March 2026. Every document here except the CY26 data gap list and the 2026 pages predates that and speaks of Artemis and of "segments".

---

## 1. Coverage

| What | Total | Done in this pass | State after both passes |
|---|---|---|---|
| White papers on the page | 35 (6 of 2025, 12 of 2024, 12 of 2023, 5 of 2022) | 19 read in full (16 that note 02 had not read, 3 it had skimmed); 2 more finished (last page) | 35 of 35 read in full |
| ADD Revision C, 304 pages | 304 | read as running text: pp.21-40, 77-82, 95-98, 101-104, 189-193 (new), on top of note 02's pages | 91 pages read as text; 156 more pages processed by script and checked against NASA's spreadsheets (pp.110-185 lists and mappings, pp.203-261 technology gap catalog, pp.262-290 data gap catalog); 57 pages not read (pp.1-2, 12-20, 46-55, 68-73, 83-89, 94, 105-109, 186-188, 199, 291-303) |
| Lunar functions | 208 | all 208 tabulated with allocation (section 3); 140 judged to be surface functions | complete |
| Lunar use cases | 163 | the lists for transportation, mobility, communications, autonomy, logistics, power, resource utilization and the responsible-use group read | read for our areas; the science use cases (U-1xx to U-6xx) only by ID |
| Mars functions and use cases | 263 and 148 (by script) | searched; 66 functions and 11 use cases on mobility, autonomy, communications and landing read | partial |
| Technology gaps | 57 | all 57 listed with rank, bin, pages and child gaps; 24 read in full | complete list; full text for the 24 in our area |
| Data gaps, CY26 list | 59 | all 59 listed with tier and phase; 20 read in full | complete list; full text for the 20 in our area |
| Data gaps, Rev C list | 25 | IDs, titles, pages; wording compared for three | superseded by CY26 |
| Web pages opened in the browser | 12 | landing, Definition, White Papers, Standards, Historic Studies, Workshops, Multimedia, Moon Base, Humans to Mars, Ignition; two old addresses returned 404 | - |
| Documents downloaded in this pass | 104 | 15 white papers, 87 documents linked from the Definition, Workshops and Standards pages (six of them already held from the first pass), 2 strategy documents | none failed |
| Workshop slide files | 61 | 6 read in full, 7 read in part, 2 are images with no text, 46 only searched by script | see section 6.6 for what the search covered |
| Standards | 9 | communications standard read in part (surface section in full); rendezvous and robotics by keyword; 6 only searched | - |
| Resources in the register | 179 rows | read_full 52, read_part 21, title_only 2, listed_not_read 102, failed 2 | `register/C_white_papers_add.csv` |

Of the 102 "listed_not_read" rows: 46 workshop decks and 6 standards and 2 ADD revisions whose text was searched by script but not read; 16 videos and animations; 7 historic Mars studies; 6 superseded or unopened spreadsheets and records; 11 forms, galleries, stories and outside sites; 8 documents cited inside the white papers that lie outside this source.

What the page looked like on 2026-12-04: the White Papers page was last updated on Nov 04, 2026 and still lists 35 papers with no 2026 section. The Definition page lists three 2026 items (the User's Guide, the CY26 data gaps, a link to the Ignition page) and no ADD revision after C. The old "strategy and objectives" and "architecture concept review" addresses return 404; the site menu is now Definition, White Papers, Standards, Historic Studies, Workshops, Multimedia.

The three most useful things found, in one line each:

1. NASA's own decomposition has use cases for "Reduction of blast ejecta" and for dust and path erosion with no function under them, and Rev A's function "Reduce blast ejecta" is gone from Rev C (section 3.2).
2. NASA already uses zones, corridors and a time rule between vehicles of different owners in orbit (200 m keep-out sphere, 1 km approach sphere, 24 hours) and has nothing like it for the surface (section 6.6).
3. NASA names "shielded or separated" as the two ways to protect hardware from lander debris and prints a number only for "separated" (sections 2.1, 6.4).

---
## 2. The white papers read in this pass

Nineteen papers that note 02 marked "not read" or "skimmed" are read in full here, and two that note 02 read in part are finished (their last pages hold only the reference list and the Key Takeaways box). Each entry gives: what the paper says, the numbers with their page, and what transfers to our work. A line that starts "Transfer:" is my reading, not NASA's text.

### 2.1 Mars papers (9)

**[EDL24] Mars Entry, Descent, and Landing Challenges for Human Missions (2024, 6 pp.)**

- What it says: landing on Mars is the riskiest phase; the Viking-derived capsule and parachute design cannot be scaled to human landers; precision, hazard detection and plume effects all need new work; Mars systems cannot be fully tested on Earth.
- Numbers: "only 12 out of 19 attempted robotic landings have been successful" (p.1). Parachute "wind drift can add a kilometer or more of landing error" (p.2). Best orbital images "provide 25 cm resolution", so planners "can identify rocks and features as small as 1 meter in size" (p.3). "a 1-meter-tall boulder within 8 meters of Viking 1's landing location" (p.3). Flown landers "between 0.3 and 1 metric tons"; human class "in excess of 20 times greater, or over 20 metric tons" (p.4). Surface air density "comparable to Earth's atmospheric density at approximately 30 kilometers in altitude" (p.3).
- Plume: "PSI can lead to surface erosion below the lander and ejected debris, which pose a risk to the landing vehicle and nearby surface assets." (p.2). "Higher-thrust engines on human-scale landers will likely create significant PSI ejecta and obscure landing sites. Understanding and modeling PSI-induced changes to the surface will inform mitigations to protect landers and other assets close to the landing site. While lunar PSI data can be valuable, the Martian regolith behaves differently than the lunar regolith, requiring Marsspecific modeling and ground testing." (p.4). Landers are to be placed "near surface infrastructure such as habitats, supplies, surface mobility vehicles, and Earth-return vehicles" (p.1).
- Transfer: NASA wants Mars landers close to standing hardware, and says so in the same breath as the ejecta risk. Our Mars rules in P2 need a larger landing-position error than on the Moon (kilometres today, about 100 m as the target, see gap 1102 in section 4) and must not reuse the vacuum ballistic model of P4: air drag changes where ejecta goes.

**[MAP24] Mars Ascent Propellant Considerations (2024, 5 pp.)**

- What it says: ascent propellant is "the single largest category of mass that must be delivered to the Mars surface" (p.1). It can be brought from Earth, made partly from Mars resources, or made wholly there. Every option needs equipment placed before the crew and propellant moved and loaded without people.
- Numbers: Earth departure windows "roughly 26 months" apart (p.3). The 2009 study: "a campaign of three missions, with six crew each" (p.2). The 2024 study: "a single mission of four crew, two of whom would descend to the Martian surface" (p.2). Lead time: the most resource-intensive options "could require NASA to emplace and operate infrastructure years before a crewed mission" (p.3).
- Logistics: "A non-ISRU architecture will land fuel needed for ascent before the arrival of the crew for safety reasons" (p.2). "any mission that does not land a fully fueled ascent vehicle would need to devote some mass to systems for autonomous transportation and loading of propellant" (p.3). The 2021 study included "transporting propellant across the surface and loading that propellant into an ascent vehicle" (p.2). Mars materials could also serve as "building materials for landing/launch site berms" (p.1).
- Transfer: the first Mars haul job is propellant, between landers, with no crew on the planet and no real-time Earth link. That is a P1 and P2 scenario in its plainest form. "Berms" at the landing site is NASA naming a built shield; P4 uses the natural one.

**[MSP24] Mars Surface Power Technology Decision (2024, 5 pp.)**

- What it says: NASA chose nuclear fission as the primary surface power for the first crewed Mars missions, mainly to lower loss-of-mission risk in dust storms and at night. It updates the 2023 paper below.
- Numbers: "at least 10 kilowatts (kW) of surface power" for two crew for "no more than 30 days" in a pressurized rover; larger missions "would require hundreds of kW"; "Some architectures could require megawatt (MW)-class power systems" (p.2). Sunlight "at most 45 percent of typical Earth values"; "a 25-hour cycle and only illuminated for about 50 percent of that time" (p.2).
- Plume: "Power systems must be shielded or separated from debris ejected by arriving or departing vehicles. This could require more extensive power distribution systems (e.g., autonomously deployed cabling) or mobility capabilities. Additionally, plume-surface interactions can loft dust that can cover solar panels a significant distance from a landing site." (p.2). Solar arrays would also raise "radiation keep-out and large array offloading" questions (p.3; the phrase is about what would have to be studied for solar, and the keep-out wording is NASA's).
- Transfer: "shielded or separated" is NASA stating the two choices P4 compares. The price of separation is named too: longer cables or more driving.

**[MSPG23] Mars Surface Power Generation Challenges and Considerations (2023 review, 5 pp.; file re-issued 2024-12-10)**

- What it says: the problem statement behind the 2024 decision: dust storms, weak sunlight, wind loads, no repair parts, and plume debris.
- Numbers: in 2018 the sky went "from clear skies to as dark as Opportunity had ever previously recorded (4.9τ), within three Martian sols" (p.1). Highest measured wind "about 30 meters per second (m/s) at the Viking 2 Lander site", which feels like "a 4 m/s terrestrial wind" (p.2). Surface temperature "from as warm as 30 C to as cold as -140 C" (p.2). Power for propellant: "a few kW" to condition Earth-origin propellant, "tens of kW" to keep cryogens, "tens to hundreds of additional kW" to make propellant (p.3).
- Plume, with a distance: "Power system separation from arriving/departing vehicles may require longer power distribution systems (e.g., power cabling) or power system handling and surface mobility. Because power systems must be deployed in advance of crew arrival, power system handling, mobility, and power distribution must also be performed autonomously or remotely without crew assistance. If sufficient separation distance (currently estimated at about 1 kilometer) is possible, surface power systems may require additional debris protection to mitigate potential debris impact damage." (p.3). The last sentence is printed as "is possible"; the sense requires "is not possible". I quote it as printed.
- Also: "the crew could land farther away from the pre-deployed power source than planned" (p.3).
- Transfer: a second NASA document that prints "about 1 kilometer" as the separation between a lander and other hardware, this time for Mars, and that names "additional debris protection" as the fallback when the distance cannot be had.

**[MCC24] Mars Crew Complement Considerations (2024, 4 pp.)**

- What it says: the number of crew drives almost everything; it has usually been set by the vehicles and should instead be derived from the tasks; the crew must do work that mission control does today.
- Numbers: none of its own. Three crew concepts are drawn: "Crew to Vicinity Only", "Split Crew", "All Crew to Surface" (p.3, Figure 2).
- Quotes: "Autonomous technologies and systems could reduce crew burden and, ergo, the minimum crew complement needed to support exploration systems and functions." (p.3). "Sending a crew member on an EVA alone or leaving a crew member alone in a habitation element while others are on EVA may result in unacceptable risks." (p.3). "If the entire crew lands on the surface, any vehicles remaining in space would need to remain uncrewed and may increase vehicle autonomy needs" (p.3).
- Transfer: on Mars neither Earth nor a spare crew member can drive the haulers. Surface vehicles are on their own rules.

**[MMA23] Mars Mission Abort Considerations (2023 review, 3 pp.)**

- What it says: after the first weeks, an abort on the way to Mars takes about a year whatever the propulsion; abort during descent or ascent at Mars is barely possible.
- Numbers: example "roundtrip duration of 850 days" (p.1). "An abort initiated beyond about 30 days of Earth departure will require a year or more to return to Earth in all cases." (p.2). Fast-transit abort "is limited to about the first 40 days of the mission"; hybrid systems "through day 75 if NEP-only and through day 140 if NEP and chemical" (p.2).
- Quote: "Even a successful abort to the surface may leave crew stranded, far away from assets necessary for a safe return to Mars orbit." (p.1).
- Transfer: there is no way home early, so a stranded crew must be reached overland. A Mars rule set needs a rescue-traverse priority class above all cargo. Nothing on plume or delay.

**[RTM23] Round-Trip Mars Mission Mass Challenges (2023 review, 5 pp.)**

- What it says: gravity wells and transit time multiply launched mass; a round trip costs more than twice a one-way robotic mission; the multiplier ("gear ratio") is useful but not a stand-alone measure.
- Numbers: synodic period "780-day"; planet separation "between 56 and 400 million kilometers" (p.2). Minimum-energy missions have "a long (300 days or longer) loiter period at Mars and a round-trip mission duration of about 3 years" (p.3). Gear ratio: "approximately 10.6 kg of propellant mass for each kg" for an 1,100-day mission; "approximately 34.4" for an 850-day mission (p.4).
- Transfer: every kilogram of surface equipment costs tens of kilograms launched, so a Mars fleet is small and has no spares. Sharing vehicles between owners (P1) is worth more there than on the Moon. That last sentence is my inference.

**[MT22] Mars Transportation (2022 review, 6 pp.)**

- What it says: four propulsion options are compared on an 850-day reference mission; shorter trips cost far more propellant; lunar vehicles cannot be reused for Mars as they are; cargo, above all the ascent vehicle, goes first.
- Numbers: one round trip puts "about 1.8 to 2 billion kilometers on a Mars transportation system's odometer"; Artemis I "about 2.2 million kilometers" (p.1). Some opportunities need "20 to 60% more transportation energy" (p.1). Conjunction class "~1,000 days" with "more than 300 days loiter"; opposition class "~760 days or less" with "about 30- 50 days" at Mars (p.2). Reference surface mission: "two crew to the surface for 30 days, with limited surface infrastructure" (p.4). Stack mass "about 300 metric tons"; the space station "about 400t" (p.5). Mars round trip "about 950 times that to the Moon and back" (p.5). The 2009 reference architecture "required about 40 kiloWatts (kW) of surface power, operating for more than a year prior to crew arrival" (p.6). One megawatt "would require 25 each of the 40-kiloWatt (kW) fission surface power units" (p.6).
- Surface logistics: "in all analysis cases, NASA assumes surface mission cargo—most importantly a Mars Ascent Vehicle—will be pre-deployed prior to crew arrival" (p.4). Two lander types, a "flat bed" with a "readily accessible cargo deck" and a taller vertical lander; they differ in "the number of landers required and some differences in cargo operations, particularly Mars Ascent Vehicle propellant loading" (p.4). Later concepts need "robotic ice mining systems" and "equipment needed to robotically deploy and maintain the power infrastructure" (p.6).
- Transfer: Mars surface logistics runs for a year or more with no crew present. Lander deck height is a cargo-handling parameter.

**[MF22] Mars-Forward Capabilities to be Tested at the Moon (2022 review, 6 pp.; note 02 had only searched it)**

- What it says: the Moon is the rehearsal for Mars; it lists the operations to practise, among them autonomous operation, uncrewed relocation of vehicles, offloading, logistics resupply and precision landing next to standing hardware.
- Numbers: "up to 1.8 billion kilometers roundtrip" (p.2). Lunar and Mars systems have "system lifetimes for both of a decade or more" (p.2). Lunar expeditions "will eventually be about 30 days and the short-stay option for a Mars surface expedition is about 30 sols" (p.3). Human Lunar Return: "two crew to the lunar surface for 6 days" (p.4).
- Quotes: "Unlike the International Space Station, lunar and Martian systems will be uncrewed for longer periods of time than they will be crewed." (p.2). Systems "will need the ability to operate themselves with little Earth intervention, predict or identify failures in a rapid manner, and adjust operations or repair themselves in the total absence of crew" (p.2). "Landing location accuracy will be required to place habitats, power systems and mobility systems without disturbing previously placed infrastructure or contaminating science locations. Automated landing will be required for pre-deployed cargo because crew will not be present, and due to distance induced control latencies (for the Moon and Mars)." (pp.2-3). Listed as Mars-forward: "HLS autonomous terminal descent and landing including plume ejecta dynamics" (p.4); "Precision landing to assist in infrastructure buildup and mitigate rocket plume interaction with previously deployed infrastructure" (p.5); "Logistics management and planning" (p.5); "Uncrewed relocation of mobility elements to landing sites around the lunar South Pole" (p.5); "Unpressurized mobility to transport cargo, elements, logistics and crew both prior to and during crew missions" (p.5); "Offloading of large elements from the cargo lander", "Exercise of autonomous vehicle operations", "Exercise of teleoperated surface assets by the orbiting crew", "Surface logistics resupply of the crew systems with pre-deployed logistics carriers" (p.6). The infrastructure goal is a lunar infrastructure "without NASA as the sole user" (p.4).
- Transfer: NASA already treats lunar traffic and logistics practice as the test of what Mars needs. Our choice to write P2's rules for both bodies matches that.

### 2.2 Lunar and cross-cutting papers (10)

**[HHP23] Human Health and Performance: Keeping Astronauts Safe & Productive On a Mission to Mars (2023 review, 4 pp.)**

- What it says: five hazards (radiation, isolation, distance from Earth, altered gravity, closed environments) and what each asks of vehicle design.
- Numbers: large solar particle event probability "approximately 1 in 1,000"; shielding cuts cosmic radiation "by approximately 7–15 percent"; cancer mortality from "15 percent over a lifetime to approximately 20 percent after a 1,000-day Mars trip" (p.2). "Mars is, on average, 140 million miles from Earth, with a one-way communication delay of up to 22 minutes." (p.2). Bone loss "about 1–1.5 percent mineral density per month" (p.3).
- Quotes: "Human operators need to maintain situational awareness to work effectively with automation." (p.3). "Operational timelines should reduce the number of critical activities for a defined period after a gravity transition" (p.3). "lunar and Martian dust exposure could lead to serious health effects to the crew" (p.3).
- Transfer: one-way delay of up to 22 minutes (the 2023 delay paper says 21 to 23). A crew that has just landed should not be asked to drive or unload: the first days of cargo work fall to the robots.

**[ISS23] Exploration Lessons from the International Space Station (2023 review, 4 pp.)**

- What it says: the station is the test bed for life support, navigation, food, suits and human research.
- Numbers: urine processor "designed for 85 percent water recovery", now "87 percent"; the whole water system "a theoretical 98 percent" (p.2). Oxygen recovery "approximately 50 percent", later "more than 75 percent" (pp.2-3). Reliability work has cut the spares mass for a Mars mission "by more than 35 percent" (p.3). "more than 85 spacewalks" (p.4). Station operations "through 2030" (p.1).
- Navigation: Orion's optical navigation "can help Orion autonomously return home if the spacecraft loses communication with Earth" (p.3); an X-ray pulsar experiment showed navigation by pulsar timing "for the first time in space" (p.3).
- Transfer: high water recovery shrinks the water share of surface cargo (note 02 section 3.2 gives the open-loop split). Optical navigation is NASA's own lost-link fallback at vehicle level.

**[AC23] Analytical Capabilities In Situ Versus Mass of Returned Lunar Samples (2023 review, 6 pp.)**

- What it says: instruments on the Moon cannot replace returned samples; both are needed, case by case.
- Numbers: Apollo returned "more than 2,200 individual samples totaling 382 kg" (p.2); "over 3,380 separate studies" since (p.3). The first lunar dating instrument has "an estimated precision of ± 375 million years"; Earth laboratories "approximately 30 million years, 10 times better" (p.4). A small set of laboratory mass spectrometers "requires many metric tons" (p.5).
- Logistics: samples "can be collected either by crewed extravehicular activity or uncrewed rovers" (p.2). Biological specimens need "either live return or conditioned stowage (freezers)" (p.5). "if telemetry bandwidth is limited, the return of data recorders and memory cards will be required" (p.6).
- Transfer: sample return is a haul job in the other direction, with temperature classes (it is why the function list has seven functions for repositioning samples by temperature class, FN-M-504 L to FN-M-510 L, section 3). Physical carriage of data cards is a real cargo class when links are thin.

**[PS24] Priority Science Objectives Enabled through NASA's Moon to Mars Architecture (2024, 3 pp.)**

- What it says: six lunar science challenges; three depend on the architecture (South Pole-Aitken basin sample return, a geophysical network, cryogenic volatile sample return).
- Numbers: the geophysical network "would require 6 to 10 years of concurrent operations on the lunar surface at more than four nodes spread across the lunar globe" (p.2).
- Quotes: the basin sample-return concept "requires longlived, long-distance roving capabilities coupled with robotic sampling and large cargo sample return via crewed Artemis missions" (p.2). Some investigations can be done by "uncrewed human-rated platforms (e.g., Lunar Terrain Vehicle" (p.2).
- Transfer: science is a paying user of the haulers and of the crew lander's return capacity; a robot rover handing samples to a crew lander is a rendezvous job with a deadline (the ascent).

**[IP24] International Partnerships and NASA's Moon to Mars Architecture (2024, 4 pp.)**

- What it says: how another space agency gets an element into the architecture: study agreement, element initiation, mission concept review, acquisition strategy meeting, then a formal agreement.
- Numbers: none.
- Quotes: cooperation "typically occurs on a no-exchange-of-funds basis" (p.1). "Architecture gaps (i.e., use cases and functions that do not currently trace to an element) are areas ripe for collaboration and serve as excellent starting points for initial discussions on partnerships." (p.2).
- Transfer: the unallocated functions in section 3 are NASA's open invitation. Between agencies no money changes hands, so a P1 marketplace that includes agencies has to work as an exchange of services as well as for cash. That is my inference; NASA does not discuss it.

**[RE24] Responsible Exploration (2024, 4 pp.)**

- What it says: NASA wants ethical, legal and societal questions built into the architecture and has not yet decided how.
- Numbers: the 2023 workshop had "55 participants" and produced five themes, one of them "Balancing shared access to the lunar surface" (p.2). Two research awards on lunar surface sustainability were made "in July 2024" (p.2).
- Quotes: a 2022 NASA policy paper covered "protection of humanity's lunar exploration heritage and noninterference across lunar activities" (p.2). The Artemis Accords principles are "peaceful exploration, transparency, interoperability, emergency assistance, registration of space objects, release of scientific data, preserving heritage, space resources [utilization], deconfliction of activities, and orbital debris [mitigation]" (p.3). "A future volume of the space sustainability strategy will address similar considerations for cislunar space." (p.2).
- Transfer: "deconfliction of activities" and "interoperability" are treaty-level principles with no surface procedure behind them yet. P2 (rules) and P3 (messages) are procedures of exactly that kind. The paper's reference 7, "Lunar Landing and Operations Policy Analysis" (NASA, 2022), is the policy document closest to P2 and P4. It is outside this source; it was not opened in this pass.

**[NRHO22] Why NRHO: The Artemis Orbit (2022 review, 5 pp.)**

- What it says: why the crew staging orbit is a near-rectilinear halo orbit.
- Numbers: "roughly 6.5 day orbit period" (p.2); "synodic resonance (revs to months) of 9:2" (p.2); upkeep "on the order of 10 m/s per year" (p.4); low lunar orbit "approximately 100 km circular", "roughly 90 min" (p.1).
- Quote: the orbit gives "a significant line of sight and coverage of the lunar South Pole to support telerobotic operations, communication relay, science observation, and other activities for the majority of the orbit" (p.4).
- Transfer: crew descents and ascents come in windows about 6.5 days apart. A landing-day closure calendar for crew landers has that rhythm.

**[GW22] Gateway: The Cislunar Springboard (2022 review, 4 pp.)**

- What it says: what the lunar-orbit station is for.
- Numbers: "minimum 15-year design life" (p.2); "up to 30 days with a crew of 2 to 4" (p.3); communications "with over 85% coverage from assets on the surface back to earth" (p.3); "designed to operate uncrewed for up to three years" (p.3); nine interoperability standard areas (p.4).
- Quotes: software that integrates "contributions from multiple partners and providers as an integrated spacecraft", for "Mars missions with long communication gaps" (p.4). "The Gateway Logistics Services contract strategy was enabled by the strong marketplace that exists today in low-Earth orbit" (p.3).
- Transfer: a relay-coverage figure (85 percent) to set beside the phase figures in the plan (50, over 90, 99 percent). Gateway's standing in the 2026 plan is not addressed by this source.

**[AD25] Architecture Definition (2025, 6 pp.; note 02 had skimmed it)**

- What it says: six guiding questions; "key definition tasks" narrow the trade space; the Mars list is published.
- Numbers: "nearly 100 candidate definition tasks for the Mars architecture" (p.4). Twelve priority tasks MD-01 to MD-12 (p.5, Table One).
- In our area: "MD-12 Maximum Allowable Crewed Communications Disruption" is on the list (p.5) and is open (ADD Rev C p.197, note 02).
- Transfer: NASA has not fixed how long a crew may be out of contact. Our lost-link rules should take that duration as a swept parameter.

**[PP25] Architecture-Driven Planetary Protection Considerations (2025, 6 pp.; note 02 had skimmed it)**

- What it says: forward contamination (Earth life to Mars) and backward contamination (Mars material to Earth); robot-era cleanliness limits do not work for crews; the policy is still being written.
- Numbers: none that concern us.
- Quotes: "mission planners may wish to control crew access to (and avoid contamination of) regions that are more likely to harbor evidence of life, leaving those exploration tasks to “clean” robots." (p.4). "Activities like core sample drilling or nuclear fission power generation may require NASA to establish regions with special planetary restrictions beyond the baseline for other activities." (p.4). For a "Surface Mobility Element" the concerns are "Sample collection cleanliness, hardware cleanliness, leaks or venting into the atmosphere or surface from hardware" (p.4, Table One).
- Transfer: Mars will have zones that crewed vehicles may not enter and clean robots may. P2's zone model needs a permission by vehicle class, not only open or closed.

### 2.3 Two papers finished

- **[HIS24] Humans in Space to Accomplish Science Objectives** (4 pp.): note 02 read pp.1-3. Page 4 holds the references and the Key Takeaways ("well-designed partnerships between astronauts and robotic explorers"). No numbers.
- **[SP22] Why Artemis will Focus on the Lunar South Pole Region** (5 pp.): note 02 read pp.1-4. Page 5 holds the Key Takeaways and three references (Mazarico et al. 2011, Icarus 211, the source of the polar illumination maps). No numbers.

### 2.4 Papers that still do not exist on the page (checked 2026-12-04, page last updated Nov 04, 2026)

- No 2026 white papers. The newest section is 2025.
- No "lunar surface strategy" white paper, although papers 7 and 8 of 2024 promised one. The subject is covered instead by slides in the 2025 and 2026 workshop packages (section 6.5).
- No white paper on plume-surface interaction, landing pads, lunar time, or autonomous systems.

---

## 3. The complete table of lunar-surface functions (ADD Revision C)

### 3.1 How the table was made, and how far to trust it

- Source: ADD Rev C, Appendix B. The function list is on pp.117-126 ("B.2.2 List of Lunar Functions"), the element mappings on pp.148-166 (B.3 and B.4), the unallocated functions on pp.167-185 (B.5). A script read the text layer of those pages: every function ID and its text, every ID that appears under an element heading with its segment (HLR = Human Lunar Return, FE = Foundational Exploration), and every ID that appears in the unallocated list. Page numbers are PDF page indexes, which equal the printed page numbers in this document.
- Cross-check: NASA publishes the same decomposition as a spreadsheet, [LOX25] (sheets "HLR Functional Allocation" and "FE+ Functional Allocation"; the FE sheet carries the note "FORWARD WORK" in its first cell). For 208 functions and two segments, the script's result and the spreadsheet agree on all but 18 function-segment pairs. Those 18 are real differences between NASA's PDF and NASA's spreadsheet, or one page-boundary case (FN-U-414 L). Where a difference touches a surface function it is printed in the table as "Note: spreadsheet ...".
- Count ([ADD-C], by script): 208 lunar functions and 163 lunar use cases. Of the 208 functions, 127 are mapped to at least one element and not listed as unallocated, 73 are only in the unallocated list, 5 are in both (mapped for one use and unallocated for another), and 3 are in neither (FN-M-402 L, FN-G-106 L, FN-G-107 L).
- "Lunar-surface function": I marked 140 of the 208 as acting on or from the surface (the rest are cislunar, deep-space or Earth-ground functions). The marking is mine, by the wording of each function. The functions left out are listed by ID in section 3.5 so the table can be checked.
- In the seven sub-architectures the task named there are 100 surface functions: 57 allocated, 37 unallocated, 5 both, 1 in neither list.

Sub-architecture letters ([ADD-C] p.40): A Autonomous Systems and Robotics; C Communications and Positioning, Navigation, and Timing; D Data Systems and Management; H Habitation; X Human Systems; G Infrastructure Support; I In-situ Resource Utilization; L Logistics; M Mobility; P Power; T Transportation; U Utilization. Note that "I" is resource utilization, not infrastructure. "Infrastructure Support" is G and all nine G functions are Earth ground functions (launch, recovery), so none is in the surface table.

Element abbreviations: CLPS Commercial Lunar Payload Services; xEVA Exploration EVA Systems; EGS Exploration Ground Systems; GLE Gateway Logistics Element; HLS Human Landing System; HDL Human-Class Delivery Lander; ISH Initial Surface Habitat; LNFS Lunar Nuclear Fission System; LSCL Lunar Surface Cargo Lander; LTV Lunar Terrain Vehicle; LUR Lunar Utility Rover; PR Pressurized Rover; SCaN Space Communications and Navigation Networks (NSN+DSN = Near Space Network and Deep Space Network; LCRNS = Lunar Communications Relay and Navigation Systems); UPE utilization payloads and equipment.

### 3.2 What the table shows (read this first)

1. **The Lunar Utility Rover carries six functions** ([ADD-C] p.160): FN-M-501 L and FN-M-503 L (reposition 100s and 1000s of kg), FN-M-701 L (uncrewed operation between crew missions), FN-A-104 L (robotic manipulation), FN-A-105 L (interface with logistics carriers), FN-A-302 L (safeguards near crew). It is not mapped to FN-C-103 L (communications between surface assets) or FN-D-101 L (local data distribution); the LTV and the Pressurized Rover are.
2. **Unloading 1000s of kg has no owner.** FN-M-402 L "Unload a moderate amount of cargo (1000s of kg) on the lunar surface" is defined on p.122 and then appears neither under any element nor in the unallocated list of the PDF. The spreadsheet marks it "Unallocated". Unloading 100s of kg belongs to CLPS and HLS, unloading large assets to the HDL. The middle class, which is the class of the cargo landers NASA wants most (1000s of kg, FN-T-202 L, Lunar Surface Cargo Lander), can be delivered but not unloaded.
3. **Robot health monitoring is unallocated.** FN-A-301 L "Monitor robotic system(s) performance and health" (p.168). So is robotic help to crew in sunlight and in shadow (FN-A-101 L, FN-A-102 L).
4. **Lunar time.** FN-C-205 L "Provide a coordinated lunar time scale" is unallocated for the Human Lunar Return segment (p.167) and is mapped to no element anywhere in the PDF. The spreadsheet's FE sheet puts a mark under a column called "Communication/PNT Asset", which is a placeholder: no element of that name exists in the ADD. So the statement "no named element owns lunar time" holds.
5. **Three use cases about ejecta and dust have no function at all.** UC-U-802 L "Reduction of blast ejecta to limit the migration of ejecta across the lunar surface", UC-U-803 L "Reduction of path erosion, dust lofting, and sample contamination" and UC-U-804 L "Limitation of the spread of dust raised by lunar surface operations" (all p.117) are listed in [LOX25] with the function cell "BLANK". They serve objectives OP-12 LM ("Establish procedures and systems that will minimize the disturbance to the local environment ..."), SE-07 LM and LI-07 L. A use case with no function cannot be allocated to an element, so it is not even counted among the unallocated functions. Seventeen lunar use cases are in this state in the spreadsheet's "FE+ Functions to Use Cases" sheet; in our area also UC-U-807 L "Conduct of end-of-life operations" and UC-U-805 L "Landing of exploration missions at sites removed from sites of historic significance".
6. **An ejecta function existed and is gone.** The 2025 workshop briefing lists the functions NASA "allocated ... to lunar surface cargo delivery in ADD Rev-A", among the nine "Key" ones "FN-126-L Reduce blast ejecta", "FN-256-L Provide physical and electronic safeguards for automated asset(s) operating near crew" and "FN-122-L Decommission surface delivery system(s) and/or surface asset(s)" ([WS25-LM] p.3). In Rev C the safeguards function survives as FN-A-302 L; no Rev C lunar function contains the word ejecta, blast, plume or decommission (my search of the 208 function texts).
7. **All fifteen resource-utilization functions are unallocated** (FN-I-101 L to FN-I-207 L), including "Conduct autonomous construction ... operations on the lunar surface" (FN-I-205 L). Pads, roads and berms have no element.
8. **Surface power**: generation and distribution at the South Pole are mapped to the fission system and are also still listed as unallocated (FN-P-101 L, FN-P-301 L); storage is unallocated (FN-P-202 L). "Provide bi-directional power exchange capability" (FN-P-305 L) is mapped to HLS, HDL, the habitat, the LTV and the Pressurized Rover, and not to the utility rover.
9. **Everything outside the South Pole region is unallocated**: mobility (FN-M-303 L), cargo repositioning (FN-M-502 L), relocation (FN-M-602 L), navigation (FN-C-202 L, FN-C-203 L), power (FN-P-102 L, FN-P-201 L, FN-P-302 L).
10. **What no function covers.** I searched the 208 lunar function texts for these words: traffic, route, path, right of way, keep-out, schedule, track, inventory, charge, road, pad, warn, hazard, dust, ejecta, plume, blast, decommission, end-of-life. None of them occurs in any function. ("Monitor" occurs once, in FN-A-301 L; "safeguard" once, in FN-A-302 L; "manage" only for waste, propellant and ground consumables.) There is no function for managing surface traffic, clearing a landing zone, tracking cargo, scheduling shared assets, charging mobile assets, or warning assets of a landing. The nearest are FN-A-302 L (safeguards near crew), FN-P-305 L (power exchange) and the monitoring use case UC-U-720 L ("Monitoring, characterization, and advance warning for induced environmental threats on the lunar surface, e.g., ... high-energy debris ...", p.117), which is a use case about science instruments, not about traffic.
11. **The Sustained Lunar Evolution segment has no functions.** "At this time, there is insufficient depth to allocate functions beyond high-level capabilities associated with segment objectives." (p.33); "The functional mapping for this segment remains forward work." (p.35). Its listed future work includes "Supporting the development of policy and standards to enable many actors to explore the Moon together" and "Expanding demand signals for advanced technologies and services, including logistics, mobility, robotic servicing, ISRU, habitation, assembly and construction, science systems, and communications, data, and navigation" (p.36).
12. A slip in the source: the table for "B.3.9 Lunar Surface Cargo Lander" on p.158 is headed "Human-Class Delivery Lander". I attributed its four functions (FN-T-202 L, FN-T-204 L, FN-T-402 L, FN-T-403 L) to the cargo lander, as the section heading and the spreadsheet do.

### 3.3 The table: mobility, autonomy, communications and navigation, logistics, resource utilization, power, transportation

Bold marks a function that has no element. "p." numbers after an element are the ADD pages where the mapping is printed.

**M: Mobility Systems** (26 functions that act on or from the lunar surface)

| ID | Function text | Allocated to (segment, ADD page), or unallocated | Defined on |
|---|---|---|---|
| FN-M-101 L | Enable crew lunar surface extravehicular activity in sunlit areas and non-PSRs | xEVA (HLR, p.149); xEVA (FE, p.149) | p.121 |
| FN-M-102 L | Enable crew lunar surface extravehicular activity in PSRs | xEVA (HLR, p.149); xEVA (FE, p.149) | p.121 |
| FN-M-103 L | Enable crew lunar surface extravehicular activities at the lunar far side region | **unallocated (FE, p.182)** | p.122 |
| FN-M-201 L | Enable the cleaning of EVA equipment and tools | xEVA (HLR, p.149); xEVA (FE, p.149) | p.122 |
| FN-M-202 L | Enable maintaining and servicing of the EVA system in a habitable environment | HLS (HLR, p.154); HLS (FE, p.156); ISH (FE, p.157); PR (FE, p.162) | p.122 |
| FN-M-203 L | Ingress/egress from habitable asset(s) to lunar surface vacuum | HLS (HLR, p.154); HLS (FE, p.156); ISH (FE, p.157); PR (FE, p.162) | p.122 |
| FN-M-302 L | Enable local unpressurized surface mobility in sunlit areas and non-PSRs in the south pole region on the lunar surface | LTV (FE, p.159) | p.122 |
| FN-M-303 L | Enable local unpressurized surface mobility in sunlit areas and non-PSRs at distributed sites on the lunar surface | **unallocated (FE, p.173,181,182)** | p.122 |
| FN-M-304 L | Enable local unpressurized surface mobility in PSRs at the south pole region of the lunar surface | LTV (FE, p.159) | p.122 |
| FN-M-305 L | Enable pressurized surface mobility in sunlit areas and non-PSRs | PR (FE, p.162) | p.122 |
| FN-M-401 L | Unload a limited amount of cargo (100s of kg) on the lunar surface | CLPS (HLR, p.148); CLPS (FE, p.148); HLS (HLR, p.154); HLS (FE, p.156) | p.122 |
| FN-M-402 L | Unload a moderate amount of cargo (1000s of kg) on the lunar surface | **in neither list** (not mapped to an element and not in the unallocated list). Note: spreadsheet (FE) adds: unallocated | p.122 |
| FN-M-403 L | Unload large assets on the lunar surface | HDL (FE, p.156) | p.122 |
| FN-M-501 L | Reposition a limited amount of cargo (100s of kg) in the south pole region on the lunar surface | LTV (FE, p.159); LUR (FE, p.160) | p.122 |
| FN-M-502 L | Reposition a limited amount of cargo (100s of kg) at distributed sites on the lunar surface | **unallocated (FE, p.181,182)** | p.122 |
| FN-M-503 L | Reposition a moderate amount of cargo (1000s of kg) at the south pole region on the lunar surface | LUR (FE, p.160) | p.122 |
| FN-M-504 L | Reposition a small amount of unconditioned samples and containers (10s of kg) on the lunar surface | LTV (FE, p.159) | p.122 |
| FN-M-505 L | Reposition a large amount of unconditioned samples and containers (100s of kg) on the lunar surface | PR (FE, p.162) | p.122 |
| FN-M-506 L | Reposition a small amount of refrigerated samples and containers (10s of kg) on the lunar surface | LTV (FE, p.159) | p.122 |
| FN-M-507 L | Reposition a large amount of refrigerated samples and containers (100s of kg) on the lunar surface | PR (FE, p.162) | p.122 |
| FN-M-508 L | Reposition a small amount of frozen samples and containers (10s of kg) on the lunar surface | LTV (FE, p.159) | p.122 |
| FN-M-509 L | Reposition a large amount of frozen samples and containers (100s of kg) on the lunar surface | PR (FE, p.162) | p.123 |
| FN-M-510 L | Reposition a large amount of cryogenic samples and containers (100s of kg) on the lunar surface | PR (FE, p.162) | p.123 |
| FN-M-601 L | Relocate exploration assets at the south pole region of the lunar surface | LTV (FE, p.159); PR (FE, p.162) | p.123 |
| FN-M-602 L | Relocate exploration assets at distributed locations outside of the south pole region on the lunar surface | **unallocated (FE, p.174)** | p.123 |
| FN-M-701 L | Operate mobility system(s) in uncrewed mode between crew surface missions | LTV (FE, p.159); LUR (FE, p.160); PR (FE, p.162) | p.123 |

**A: Autonomous Systems and Robotics** (11 functions that act on or from the lunar surface)

| ID | Function text | Allocated to (segment, ADD page), or unallocated | Defined on |
|---|---|---|---|
| FN-A-101 L | Provide robotic systems to assist crew in sunlit areas and non-PSRs on the lunar surface | **unallocated (FE, p.168)** | p.124 |
| FN-A-102 L | Provide robotic systems to assist crew in PSRs on the lunar surface | **unallocated (FE, p.168)** | p.124 |
| FN-A-103 L | Provide a robotic system capable of conducting reconnaissance | PR (FE, p.162); **also unallocated** (FE, p.177,178). Note: spreadsheet (FE) adds: LTV; spreadsheet (FE) omits: unallocated | p.124 |
| FN-A-104 L | Perform robotic manipulation of payloads, logistics, and/or equipment on the lunar surface | LTV (FE, p.159); LUR (FE, p.160) | p.124 |
| FN-A-105 L | Interface robotic system(s) with logistics carriers on the lunar surface | LUR (FE, p.160); **also unallocated** (FE, p.168). Note: spreadsheet (FE) omits: unallocated | p.124 |
| FN-A-201 L | Control robotic system(s) in sunlit areas and non-PSRs on the lunar surface from Earth and/or cislunar space | SCaN (NSN+DSN) (FE, p.164) | p.124 |
| FN-A-202 L | Control robotic system(s) in PSRs on the lunar surface from Earth and/or cislunar space | SCaN (NSN+DSN) (FE, p.164) | p.124 |
| FN-A-301 L | Monitor robotic system(s) performance and health | **unallocated (FE, p.168)** | p.124 |
| FN-A-302 L | Provide safeguards for automated asset(s) operating near crew | LTV (FE, p.159); LUR (FE, p.160) | p.124 |
| FN-A-401 L | Command and control asset(s) from Earth on the lunar surface during uncrewed periods | SCaN (NSN+DSN) (FE, p.164) | p.124 |
| FN-A-403 L | Transition assets between crewed and uncrewed mode on the lunar surface | ISH (FE, p.157); LTV (FE, p.159); PR (FE, p.162) | p.125 |

**C: Communications and Positioning, Navigation, and Timing Systems** (9 functions that act on or from the lunar surface)

| ID | Function text | Allocated to (segment, ADD page), or unallocated | Defined on |
|---|---|---|---|
| FN-C-101 L | Provide communications and data exchange between the lunar surface and Earth | Gateway (HLR, p.151); Gateway (FE, p.152); ISH (FE, p.157); SCaN (NSN+DSN) (HLR, p.163); SCaN (LCRNS) (HLR, p.163); SCaN (NSN+DSN) (FE, p.164); SCaN (LCRNS) (FE, p.164). Note: spreadsheet (FE) adds: generic "Communication/PNT Asset" | p.123 |
| FN-C-103 L | Provide communications and data exchange between assets on the lunar surface | ISH (FE, p.157); LTV (FE, p.159); PR (FE, p.162). Note: spreadsheet (FE) adds: generic "Communication/PNT Asset" | p.123 |
| FN-C-105 L | Provide high bandwidth, high availability communications and data exchange between the lunar surface and Earth | Gateway (HLR, p.151); Gateway (FE, p.152); ISH (FE, p.157); SCaN (NSN+DSN) (HLR, p.163); SCaN (LCRNS) (HLR, p.163); SCaN (NSN+DSN) (FE, p.164); SCaN (LCRNS) (FE, p.164). Note: spreadsheet (FE) adds: generic "Communication/PNT Asset" | p.123 |
| FN-C-107 L | Provide high bandwidth, high availability communications and data exchange between assets on the lunar surface | ISH (FE, p.157). Note: spreadsheet (FE) adds: generic "Communication/PNT Asset" | p.123 |
| FN-C-108 L | Provide high bandwidth, high availability communications and data exchange between cislunar space and the lunar surface | Gateway (HLR, p.151); Gateway (FE, p.152); ISH (FE, p.157). Note: spreadsheet (FE) adds: generic "Communication/PNT Asset" | p.123 |
| FN-C-201 L | Provide position, navigation, and timing services at the south pole region on the lunar surface | SCaN (LCRNS) (HLR, p.163); SCaN (LCRNS) (FE, p.164) | p.123 |
| FN-C-202 L | Provide position, navigation, and timing services at distributed sites on the near side and outside of the south pole region on the lunar surface | **unallocated (FE, p.169,173,174,178,179)** | p.123 |
| FN-C-203 L | Provide position, navigation, and timing services at the far side and outside the south pole region on the lunar surface | **unallocated (FE, p.169,178,179,180)** | p.123 |
| FN-C-205 L | Provide a coordinated lunar time scale | **unallocated (HLR, p.167)**. Note: spreadsheet (FE) adds: generic "Communication/PNT Asset" | p.123 |

**L: Logistics Systems** (5 functions that act on or from the lunar surface)

| ID | Function text | Allocated to (segment, ADD page), or unallocated | Defined on |
|---|---|---|---|
| FN-L-101 L | Provide mating between pressurized assets on the lunar surface | ISH (FE, p.157) | p.120 |
| FN-L-201 L | Transfer pressurized cargo into habitable assets on the lunar surface | ISH (FE, p.157); PR (FE, p.162) | p.121 |
| FN-L-203 L | Transfer water to habitable assets on the lunar surface | **unallocated (FE, p.171,173)** | p.121 |
| FN-L-205 L | Transfer gases to habitable assets on the lunar surface | **unallocated (FE, p.171,173)** | p.121 |
| FN-L-301 L | Manage waste from habitable asset(s) on the lunar surface | HLS (HLR, p.154); **also unallocated** (FE, p.170,173) | p.121 |

**I: In-situ Resource Utilization Systems** (15 functions that act on or from the lunar surface)

| ID | Function text | Allocated to (segment, ADD page), or unallocated | Defined on |
|---|---|---|---|
| FN-I-101 L | Collect water/ice from the south pole region of the lunar surface | **unallocated (FE, p.171)** | p.125 |
| FN-I-102 L | Produce scalable quantities of oxygen from lunar regolith | **unallocated (FE, p.171)** | p.125 |
| FN-I-103 L | Produce scalable quantities of water from in-situ materials on the lunar surface | **unallocated (FE, p.171)** | p.125 |
| FN-I-104 L | Conduct ISRU utilization payload and/or equipment operations on the lunar surface | **unallocated (FE, p.170)** | p.125 |
| FN-I-105 L | Store oxygen on the lunar surface | **unallocated (FE, p.171)** | p.125 |
| FN-I-106 L | Store collected water/ice on the lunar surface | **unallocated (FE, p.171)** | p.125 |
| FN-I-107 L | Transport scalable quantities of oxygen produced to exploration elements | **unallocated (FE, p.171)** | p.125 |
| FN-I-108 L | Transport scalable quantities of water produced to exploration elements | **unallocated (FE, p.171)** | p.125 |
| FN-I-201 L | Collect regolith at sub-scale to support demonstration using scalable capability | **unallocated (FE, p.171,172)** | p.125 |
| FN-I-202 L | Conduct regolith recovery demonstration utilization payload and/or equipment operations on the lunar surface | **unallocated (FE, p.172)** | p.125 |
| FN-I-203 L | Provide storage for collected regolith | **unallocated (FE, p.171)** | p.125 |
| FN-I-204 L | Process and refine scalable quantities of in-situ feedstock resources on the lunar surface | **unallocated (FE, p.172)** | p.125 |
| FN-I-205 L | Conduct autonomous construction utilization payload and/or equipment operations on the lunar surface | **unallocated (FE, p.172)** | p.125 |
| FN-I-206 L | Conduct advanced manufacturing utilization payload and/or equipment operations on the lunar surface | **unallocated (FE, p.173)** | p.125 |
| FN-I-207 L | Conduct regolith-based additive/subtractive manufacturing utilization payload and/or equipment operations on the lunar surface | **unallocated (FE, p.172)** | p.125 |

**P: Power Systems** (9 functions that act on or from the lunar surface)

| ID | Function text | Allocated to (segment, ADD page), or unallocated | Defined on |
|---|---|---|---|
| FN-P-101 L | Generate power in the south pole region on the lunar surface | LNFS (FE, p.158); **also unallocated** (FE, p.174) | p.121 |
| FN-P-102 L | Generate power at multiple distributed locations outside of the south pole region on the lunar surface | **unallocated (FE, p.174)** | p.121 |
| FN-P-201 L | Store energy at multiple distributed locations outside of the south pole region on the lunar surface | **unallocated (FE, p.174)** | p.121 |
| FN-P-202 L | Store energy in the south pole region on the lunar surface | **unallocated (FE, p.174)** | p.121 |
| FN-P-301 L | Distribute power in the south pole region on the lunar surface | LNFS (FE, p.158); **also unallocated** (FE, p.174,178) | p.121 |
| FN-P-302 L | Distribute power at multiple distributed locations outside of the south pole region on the lunar surface | **unallocated (FE, p.174,178)** | p.121 |
| FN-P-305 L | Provide bi-directional power exchange capability | HLS (FE, p.156); HDL (FE, p.156); ISH (FE, p.157); LTV (FE, p.159); PR (FE, p.162) | p.121 |
| FN-P-401 L | Provide power for deployed surface utilization payloads(s) and/or equipment | ISH (FE, p.157); LNFS (FE, p.158) | p.121 |
| FN-P-402 L | Provide power for deployed external surface utilization payloads(s) and/or equipment for mid- (month+) to long-durations (year+) | ISH (FE, p.157) | p.121 |

**T: Transportation Systems** (25 functions that act on or from the lunar surface)

| ID | Function text | Allocated to (segment, ADD page), or unallocated | Defined on |
|---|---|---|---|
| FN-T-102 L | Transport crew from cislunar space to lunar surface sites in the south pole region | HLS (HLR, p.154); HLS (FE, p.155) | p.118 |
| FN-T-103 L | Transport crew from cislunar space to distributed sites outside of the south pole region on the lunar surface | HLS (FE, p.155) | p.118 |
| FN-T-104 L | Transport crew from the lunar surface to cislunar space | HLS (HLR, p.154); HLS (FE, p.155) | p.118 |
| FN-T-108 L | Enable crew habitation during transit from cislunar space to lunar surface sites in the south pole region | HLS (HLR, p.154); HLS (FE, p.155) | p.118 |
| FN-T-109 L | Enable crew habitation during transit from cislunar space to distributed sites outside of the south pole region on the lunar surface | HLS (FE, p.155) | p.118 |
| FN-T-110 L | Enable crew habitation during transit from the lunar surface to cislunar space | HLS (HLR, p.154); HLS (FE, p.155) | p.118 |
| FN-T-201 L | Transport a limited amount of cargo (100s of kg) from Earth to south pole region sites on the lunar surface | CLPS (HLR, p.148); CLPS (FE, p.148); HLS (HLR, p.154); HLS (FE, p.155) | p.118 |
| FN-T-202 L | Transport a moderate amount of cargo (1000s of kg) from Earth to south pole region sites on the lunar surface | LSCL (FE, p.158) | p.118 |
| FN-T-203 L | Transport a limited amount of cargo (100s of kg) from Earth to distributed sites outside of the south pole region on the lunar surface | CLPS (FE, p.148); HLS (FE, p.155) | p.118 |
| FN-T-204 L | Transport a moderate amount of cargo (1000s of kg) from Earth to distributed sites outside of the south pole region on the lunar surface | LSCL (FE, p.158) | p.118 |
| FN-T-205 L | Transport a limited amount of cargo (100s of kg) from Earth to the far side of the lunar surface | CLPS (FE, p.148) | p.118 |
| FN-T-206 L | Transport large asset(s) from Earth to the lunar surface | HDL (FE, p.156) | p.118 |
| FN-T-207 L | Transport a small amount of cargo (10s of kg) from the lunar surface to Earth | **unallocated (FE, p.175,176)** | p.118 |
| FN-T-208 L | Transport a large amount of cargo (100s of kg) from the lunar surface to Earth | **unallocated (FE, p.175,176)** | p.118 |
| FN-T-209 L | Transport a small amount of cargo (10s of kg) from the lunar surface to cislunar space | HLS (HLR, p.154); HLS (FE, p.155) | p.118 |
| FN-T-210 L | Transport a large amount of cargo (100s of kg) from the lunar surface to cislunar space | HLS (HLR, p.154); HLS (FE, p.155) | p.118 |
| FN-T-301 L | Provide resources to condition refrigerated sample containers during transit from the lunar surface to Earth | **unallocated (FE, p.175)** | p.119 |
| FN-T-302 L | Provide resources to condition frozen sample containers during transit from the lunar surface to Earth | **unallocated (FE, p.176)** | p.119 |
| FN-T-303 L | Provide resources to condition cryogenic sample containers during transit from the lunar surface to Earth | **unallocated (FE, p.176)** | p.119 |
| FN-T-304 L | Provide resources to condition refrigerated sample containers during transit from the lunar surface to cislunar space | HLS (FE, p.155) | p.119 |
| FN-T-305 L | Provide resources to condition frozen sample containers during transit from the lunar surface to cislunar space | HLS (FE, p.155) | p.119 |
| FN-T-306 L | Provide resources to condition cryogenic sample containers during transit from the lunar surface to cislunar space | **unallocated (FE, p.176)** | p.119 |
| FN-T-401 L | Provide precision landing for crew transport to the lunar surface | HLS (HLR, p.154); HLS (FE, p.155) | p.119 |
| FN-T-402 L | Provide precision landing for cargo transport to the lunar surface | HDL (FE, p.156); LSCL (FE, p.158). Note: spreadsheet (FE) adds: CLPS | p.119 |
| FN-T-403 L | Enable landing on the lunar surface under all lighting conditions | CLPS (HLR, p.148); CLPS (FE, p.148); HLS (HLR, p.154); HLS (FE, p.155); HDL (FE, p.156); LSCL (FE, p.158) | p.119 |

### 3.4 The other surface functions: data, habitation, human systems, utilization

Given for completeness. The utilization group is mostly sample handling and propellant demonstrations.

**D: Data Systems and Management** (5 functions that act on or from the lunar surface)

| ID | Function text | Allocated to (segment, ADD page), or unallocated | Defined on |
|---|---|---|---|
| FN-D-101 L | Collect, store, and locally distribute data on the lunar surface | HLS (FE, p.156); LTV (FE, p.159); PR (FE, p.162). Note: spreadsheet (FE) adds: ISH, generic "Communication/PNT Asset" | p.123 |
| FN-D-103 L | Collect, store, and locally distribute large volumes of data on the lunar surface sufficient to perform real time analysis for in situ decision making | **unallocated (FE, p.169)** | p.123 |
| FN-D-105 L | Provide data capabilities, including protection for communication, and interface to support crew medical care on the lunar surface | HLS (FE, p.156); ISH (FE, p.157); PR (FE, p.162) | p.124 |
| FN-D-201 L | Process data locally on the lunar surface | ISH (FE, p.157). Note: spreadsheet (FE) adds: generic "Communication/PNT Asset" | p.124 |
| FN-D-203 L | Process large volumes of data locally on the lunar surface sufficient to perform real time analysis for in situ decision making | **unallocated (FE, p.169)** | p.124 |

**H: Habitation Systems** (3 functions that act on or from the lunar surface)

| ID | Function text | Allocated to (segment, ADD page), or unallocated | Defined on |
|---|---|---|---|
| FN-H-101 L | Enable a pressurized, habitable environment on the lunar surface for short durations (days to weeks) | HLS (HLR, p.154); ISH (FE, p.157); PR (FE, p.162) | p.120 |
| FN-H-102 L | Enable a pressurized, habitable environment on the lunar surface for mid-duration (month+) use | **unallocated (FE, p.170)** | p.120 |
| FN-H-201 L | Operate habitation system(s) in uncrewed mode between crewed missions on the lunar surface | ISH (FE, p.157); PR (FE, p.162) | p.120 |

**X: Human Systems** (3 functions that act on or from the lunar surface)

| ID | Function text | Allocated to (segment, ADD page), or unallocated | Defined on |
|---|---|---|---|
| FN-X-101 L | Provide hardware for crew medical care on the lunar surface | ISH (FE, p.157); PR (FE, p.162) | p.120 |
| FN-X-103 L | Provide crew countermeasure system(s) to support the crew for mid-durations (month+) on the lunar surface | **unallocated (FE, p.183)** | p.120 |
| FN-X-201 L | Provide in-mission crew training on the lunar surface | **unallocated (FE, p.183,184)** | p.120 |

**U: Utilization Systems** (29 functions that act on or from the lunar surface)

| ID | Function text | Allocated to (segment, ADD page), or unallocated | Defined on |
|---|---|---|---|
| FN-U-101 L | Observe and sense the lunar surface from lunar orbit | **unallocated (FE, p.177)** | p.125 |
| FN-U-102 L | Capture imagery on the lunar surface | xEVA (HLR, p.149); xEVA (FE, p.149); HLS (HLR, p.154); HLS (FE, p.156); LTV (FE, p.159); PR (FE, p.163) | p.125 |
| FN-U-103 L | Conduct resource identification utilization payload and/or equipment operations on the lunar surface | **unallocated (FE, p.170,171,172,182)** | p.125 |
| FN-U-203 L | Provide extravehicular utilization accommodation, interfaces, and resources, operable during crewed and uncrewed increments, on the lunar surface | ISH (FE, p.157) | p.126 |
| FN-U-204 L | Provide intravehicular activity facilities, utilization accommodation, and resources, operable during crewed and uncrewed increments, on the lunar surface | ISH (FE, p.158) | p.126 |
| FN-U-301 L | Provide capability to recover and package subsurface samples, maintaining scientific integrity of the samples, from non-PSRs and sunlit regions on the lunar surface | xEVA (FE, p.149) | p.126 |
| FN-U-302 L | Provide capability to recover and package subsurface samples, maintaining scientific integrity of the samples, from PSRs on the lunar surface | xEVA (FE, p.149) | p.126 |
| FN-U-303 L | Provide capability to recover and package surface and/or shallow subsurface samples, maintaining scientific integrity of the samples, from non-PSRs and sunlit regions on the lunar surface | xEVA (HLR, p.149); xEVA (FE, p.149); UPE (HLR, p.166); UPE (FE, p.166) | p.126 |
| FN-U-304 L | Provide capability to recover and package surface and/or shallow subsurface samples, maintaining scientific integrity of the samples, from PSRs on the lunar surface | xEVA (FE, p.149); UPE (FE, p.166) | p.126 |
| FN-U-305 L | Provide capability to recover and package deep subsurface samples, including drill cores, maintaining scientific integrity of the samples, from non-PSRs and sunlit regions on the lunar surface | **unallocated (FE, p.173,179,180)** | p.126 |
| FN-U-306 L | Provide capability to recover and package deep subsurface samples, including drill cores, maintaining scientific integrity of the samples, from PSRs on the lunar surface | **unallocated (FE, p.173,179)** | p.126 |
| FN-U-401 L | Stow collected unconditioned samples on exploration assets while on the lunar surface, while maintaining scientific integrity of the samples | HLS (HLR, p.155); ISH (FE, p.158); LTV (FE, p.159); PR (FE, p.163) | p.126 |
| FN-U-402 L | Stow refrigerated samples during transport from the Lunar Surface to Earth, while maintaining scientific integrity of samples | UPE (FE, p.166) | p.126 |
| FN-U-403 L | Stow frozen samples during transport from the Lunar Surface to Earth, while maintaining scientific integrity of samples | UPE (FE, p.166) | p.126 |
| FN-U-404 L | Stow cryogenic samples during transport from the Lunar Surface to Earth, while maintaining scientific integrity of samples | **unallocated (FE, p.176)** | p.126 |
| FN-U-405 L | Stow refrigerated samples during transport from the Lunar Surface to cislunar space, while maintaining scientific integrity of samples | HLS (FE, p.156); UPE (FE, p.166) | p.126 |
| FN-U-406 L | Stow frozen samples during transport from the Lunar Surface to cislunar space, while maintaining scientific integrity of samples | UPE (FE, p.166) | p.126 |
| FN-U-407 L | Stow cryogenic samples during transport from the Lunar Surface to cislunar space, while maintaining scientific integrity of samples | **unallocated (FE, p.176)** | p.126 |
| FN-U-411 L | Stow collected refrigerated samples on exploration assets while on the lunar surface, while maintaining scientific integrity of the samples | LTV (FE, p.159) | p.127 |
| FN-U-412 L | Stow collected frozen samples on exploration assets while on the lunar surface, while maintaining scientific integrity of the samples | LTV (FE, p.159) | p.127 |
| FN-U-413 L | Stow collected cryogenic samples on exploration assets while on the lunar surface, while maintaining scientific integrity of the samples | **unallocated (FE, p.176)** | p.127 |
| FN-U-414 L | Provide resources to condition refrigerated sample containers on the lunar surface | HLS (HLR, p.155); ISH (FE, p.158). Note: spreadsheet (HLR) omits: HLS; spreadsheet (FE) adds: HLS | p.127 |
| FN-U-415 L | Provide resources to condition frozen sample containers on the lunar surface | HLS (FE, p.156); ISH (FE, p.158) | p.127 |
| FN-U-416 L | Provide resources to condition cryogenic sample containers on the lunar surface | **unallocated (FE, p.176)** | p.127 |
| FN-U-501 L | Provide capability to access residual propellant from surface assets | **unallocated (FE, p.183)** | p.127 |
| FN-U-502 L | Transfer propellant between assets on the lunar surface | **unallocated (FE, p.183)** | p.127 |
| FN-U-503 L | Provide storage of cryogenic propellant on the lunar surface | **unallocated (FE, p.180)** | p.127 |
| FN-U-506 L | Provide storage of non-cryogenic propellant on the lunar surface | **unallocated (FE, p.180)** | p.127 |
| FN-U-507 L | Conduct fluid and propellant transfer utilization payload and/or equipment operations on the lunar surface | **unallocated (FE, p.180)** | p.127 |

### 3.5 Lunar functions not counted as surface functions (68)

Listed by ID so that the table above can be checked. [alloc] mapped to an element; [unalloc] only in the unallocated list; [both]; [neither]. These are cislunar, deep-space, in-transit or Earth-ground functions.

- M (2): FN-M-104 [alloc]; FN-M-301 [alloc]
- A (5): FN-A-106 [alloc]; FN-A-203 [alloc]; FN-A-204 [alloc]; FN-A-402 [alloc]; FN-A-404 [alloc]
- C (4): FN-C-102 [alloc]; FN-C-104 [alloc]; FN-C-106 [alloc]; FN-C-204 [alloc]
- L (4): FN-L-202 [alloc]; FN-L-204 [alloc]; FN-L-206 [alloc]; FN-L-302 [alloc]
- P (2): FN-P-303 [alloc]; FN-P-304 [unalloc]
- T (16): FN-T-101 [alloc]; FN-T-105 [alloc]; FN-T-106 [alloc]; FN-T-107 [alloc]; FN-T-111 [alloc]; FN-T-112 [alloc]; FN-T-211 [alloc]; FN-T-212 [unalloc]; FN-T-213 [alloc]; FN-T-214 [alloc]; FN-T-215 [unalloc]; FN-T-216 [alloc]; FN-T-217 [alloc]; FN-T-307 [alloc]; FN-T-308 [alloc]; FN-T-309 [unalloc]
- D (5): FN-D-102 [alloc]; FN-D-104 [unalloc]; FN-D-106 [alloc]; FN-D-202 [alloc]; FN-D-204 [unalloc]
- H (4): FN-H-103 [alloc]; FN-H-104 [unalloc]; FN-H-105 [unalloc]; FN-H-202 [alloc]
- X (3): FN-X-102 [alloc]; FN-X-104 [unalloc]; FN-X-202 [unalloc]
- G (9): FN-G-101 [alloc]; FN-G-102 [alloc]; FN-G-103 [alloc]; FN-G-104 [alloc]; FN-G-105 [alloc]; FN-G-106 [neither]; FN-G-107 [neither]; FN-G-201 [alloc]; FN-G-202 [alloc]
- U (14): FN-U-201 [unalloc]; FN-U-202 [alloc]; FN-U-205 [alloc]; FN-U-206 [alloc]; FN-U-408 [alloc]; FN-U-409 [alloc]; FN-U-410 [unalloc]; FN-U-504 [unalloc]; FN-U-505 [unalloc]; FN-U-508 [alloc]; FN-U-509 [unalloc]; FN-U-510 [unalloc]; FN-U-601 [unalloc]; FN-U-602 [unalloc]

---

## 4. The 57 technology gaps and the 59 data gaps

### 4.1 Technology gaps: how to read the list

- Source: the Rev C spreadsheet [TGX25] for the text (the PDF text layer has broken ligatures), and ADD Rev C Appendix D for the pages (catalog pp.203-261, one gap per page from p.204). A script compared rank and bin in the spreadsheet with the "Rating" and "Bin" printed on each PDF page for all 57 gaps: no mismatch.
- How NASA ranks ([ADD-C] pp.77-78): four metrics, "criticality, urgency, breadth, and depth", weighted in that order. Cost is not used. Gaps fall into six "priority bins". "all gaps, even those in the lowest priority bin, are highly architecture driven" (p.78). A technology gap is narrow: "If NASA can initiate a project or program to meet an architectural need using existing technology, then that area is not a technology gap." (p.77). The gaps "do not trace to Human Lunar Return" (p.79).
- Count by bin (my count from [TGX25]): bin 1: 6 gaps, bin 2: 9, bin 3: 15, bin 4: 6, bin 5: 12, bin 6: 9. Thirty-two of the 57 apply to the Foundational Exploration segment.
- An asterisk on a child gap is NASA's mark for a child gap shared by more than one parent.
- Segments: FE Foundational Exploration, SLE Sustained Lunar Evolution, H2M Humans to Mars.
- "In our area" is my mapping to our four papers: P1 marketplace, P2 traffic and landing rules, P3 message protocol, P4 terrain-aware closures and pad siting.
- A former gap, "0602: In-Situ Resource Identification, Characterization, and Mapping", was removed in Rev C and "Replaced with Data Gaps" DN-006 L, DN-007 L, DN-008 L, DN-010 L, DN-013 L ([WS26] p.42). That is why the numbering has a hole.

### 4.2 All 57 technology gaps in rank order

| Rank | ID | Title | Bin | Segments | ADD p. | In our area | Child gaps |
|---|---|---|---|---|---|---|---|
| 1 | 0801 | Lunar Dust-Tolerant Systems and Dust Mitigation | 1 | FE, SLE | 236 | P2 road wear and dust, P4 | 0801-01: Lunar dust tolerant thermal systems; 0801-02: Mitigation of lunar dust transfer between surface vehicles/elements; 0801-03: Lunar surface EVA suit dust mitigation tools and systems; 0801-04: Lunar dust mitigation via surface coatings, treatments, and/or topography modifications of hardware; 0801-05: Lunar dust mitigation via active methods; 0801-06: Filtration and mitigation of lunar dust in habitable cabin volumes |
| 2 | 0201 | Extreme Environment Avionics | 1 | FE, SLE, H2M | 208 |  | 0201-01: Thermal management for electronics in extreme environments and temperatures; 0201-02: Cold- and dust-tolerant electronics interfaces and connectors; 0201-03*: Radiation-tolerant exploration computing systems; 0202-02*: Radiation-hardened data storage to enable autonomous operations |
| 3 | 0301 | Systems to Survive and Operate through Extended Periods of Lunar Shadow | 1 | FE, SLE | 210 | P1 (stranding, H22) | 0301-01: Freeze-tolerant thermal components; 0301-02: Extreme temperature-tolerant mechanisms and electronics; 0301-03: Energy storage for extreme temperatures; 0301-04: Heat rejection systems for the lunar thermal environment |
| 4 | 1107 | Cryogenic Fluid Transfer | 1 | FE, SLE, H2M | 258 |  | 1107-01: Dust-tolerant hardware components for low-loss cryogenic fluid transfer on the lunar and Martian surface; 1107-02: Thermal management to maintain low boil-off rates during transfer; 1107-03: Fluid management to enable efficient transfer of cryogenic fluid; 1107-04*: Hardware components for repeated reuse for low-loss cryogenic fluid transfer in space |
| 5 | 0103 | High-bandwidth, High-reliability Surface-to-Surface Communications | 1 | FE, SLE, H2M | 206 | P3 | 0103-01: Scalable wireless surface-to-surface communication systems; 0103-02: High-rate proximity communications between surface assets; 0103-03: Characterization of the lunar surface environment for reliable surface-to-surface communication |
| 6 | 1104 | Mars Transportation Propulsion | 1 | H2M | 255 |  | 1104-01: Nuclear thermal propulsion (NTP) for Mars transportation; 1104-02: Nuclear electric propulsion (NEP) for Mars transportation; 1104-03: Main stage chemical propulsion systems for Mars transportation; 1104-04: Solar electric propulsion (SEP) systems for in-space Mars transportation; 1104-05: Dynamic power conversion and management systems for exploration-class electric propulsion systems; 1104-06*: In-space transfer of electric propulsion (EP) propellant; 1107-04*: Hardware components for repeated reuse for low-loss cryogenic fluid transfer in space |
| 7 | 0806 | Payload Offloading, Handling, and Manipulation for Surface Assets | 2 | FE, SLE, H2M | 241 | P1 | 0806-01*: Affordance recognition, grasp planning, and execution for autonomous object and interface manipulation; 0806-02: Payload maneuvering tools for offloading, positioning, and delivery; 1001-01*: Robust robotic sensors; 1001-02*: Adaptable robotic end effectors for fine grasping and manipulation; 1001-03*: Efficient autonomous object detection, classification, and pose estimation |
| 8 | 0805 | Autonomous Surface Mobility and Navigation | 2 | FE, SLE, H2M | 240 | P2, P3 | 0804-01*: Perception and navigation sensors for extended operation in the lunar environment and dynamic lunar lighting conditions; 0805-01*: Software for robust perception in dynamic, suboptimal lunar lighting conditions; 0805-02: High-performance processors for deep space missions; 0805-03: Software for onboard localization, hazard detection, and path planning for surface mobility systems |
| 9 | 0305 | Food and Nutrition Capabilities for Long-Duration Missions | 2 | FE, SLE, H2M | 214 |  | 0305-01: Food and nutrition impact modeling for crew health and performance; 0305-02: Safe, acceptable, efficient, and nutritious food system; 0305-03: Earth-independent food intake tracking; 0305-04: Food preservation and storage for long-duration deep space missions; 0305-05: Food production for long-duration deep space missions |
| 10 | 1103 | Mars Entry, Descent, and Landing for Human Exploration | 2 | H2M | 254 |  | 1103-01: Supersonic retropropulsion engines for Mars descent; 1103-02: Low-L/D systems for Mars atmospheric entry and/or aerocapture; 1103-03: Mid-L/D systems for Mars atmospheric entry and/or aerocapture; 1103-04: Robust modeling and simulation for high-mass Mars atmospheric entry |
| 11 | 0304 | Habitat Environmental Monitors and Capabilities to Support Deep Space Missions | 2 | SLE, H2M | 213 |  | 0304-01: In-flight water quality monitors for quantification and identification; 0304-02*: In-flight identification and characterization of microbes in air, in water, and on surfaces in habitable volumes; 0304-03: Onboard particulate monitors to measure crew respiratory hazards, survive dormancy, and work in low pressures; 0304-04: Major constituent and trace contaminant gas monitoring for cabin air; 0304-05: Acoustic monitoring and control |
| 12 | 1105 | Mars Ascent Propulsion for Human Exploration | 2 | H2M | 256 |  | 1105-01: High-efficiency, high-thrust liquid rocket engine with storable propellant for Mars ascent propulsion; 1105-02: Robust liquid rocket engine with cryogenic propellant for Mars ascent propulsion; 1105-03: Reliable and human-rated solid propellant rocket engine for Mars ascent propulsion; 1105-04: High-efficiency, high-thrust rocket engine with hybrid propellant system for Mars ascent propulsion |
| 13 | 0901 | Scalable Lunar Surface Power Generation | 2 | FE, SLE | 244 |  | 0901-01: Nuclear power generation for the lunar surface; 0901-02: Solar power generation for the lunar surface; 0901-03: Fuel cell power for the lunar surface; 0901-04: Energy storage to enable robust and long-duration operations on Moon |
| 14 | 1001 | High-performance Actuators, Sensors, and Interfaces | 2 | SLE, H2M | 247 |  | 1001-01*: Robust robotic sensors; 1001-02*: Adaptable robotic end effectors for fine grasping and manipulation; 1001-03*: Efficient autonomous object detection, classification, and pose estimation |
| 15 | 0807 | Docking and Berthing between Surface Elements on the Moon and Mars | 2 | FE, SLE, H2M | 242 | P1 hand-off | 0807-01: Surface element docking sensors; 0807-02: Tools for aligning surface assets; 0807-03: Cold- and dust-tolerant interface seals to enable pressurized surface transfers and EVAs; 0807-04: Surface umbilicals to enable commodity transfer |
| 16 | 0303 | Dormancy Recovery for Habitat Water Storage, Distribution, and Reclamation | 3 | FE, SLE, H2M | 212 |  | 0303-01: Water recovery system with dormancy recovery; 0303-02: Robust water recovery systems for long-duration missions; 0303-03: Microbial control and mitigation during nominal and uncrewed operations |
| 17 | 0307 | Radiation Monitoring and Forecasting | 3 | FE, SLE, H2M | 216 |  | 0307-01: Forecasting and radiation models for solar particle events; 0307-02: Space radiation detectors for long-duration missions; 0307-03: Earth-independent space weather forecasting |
| 18 | 1003 | Integrated System Fault/Anomaly Diagnosis, Decision Support, and Response | 3 | FE, SLE, H2M | 249 | P3 lost link, P2 | 1003-01: Fault detection and diagnosis; 1003-02: Streamline sources of information for autonomous or semi-autonomous anomaly resolution; 1003-03: Automated control and safing sequences from system monitoring |
| 19 | 0804 | Robotic and Mobility Systems in Extreme Cold Environments on the Lunar Surface | 3 | FE, SLE | 239 | P2 (wheels, dark traverses) | 0804-01*: Perception and navigation sensors for extended operation in the lunar environment and dynamic lunar lighting conditions; 0804-02: Robotic actuation for extreme cold access; 0804-03: Rover wheels/tires for extended-duration surface missions in extreme lunar environments; 0804-04: Robotic mobility for robust, repeatable access to and through extreme terrain, surface topography, and harsh environmental conditions; 0804-05: Extreme-temperature electronics for exploration missions; 0805-01*: Software for robust perception in dynamic, suboptimal lunar lighting conditions |
| 20 | 0101 | Positioning, Navigation, and Timing for Lunar Surface Extreme Environments | 3 | FE, SLE | 204 | P3 | 0101-01: Positioning and navigation systems for lunar surface applications; 0101-02: Accurate and stable timing systems for surface exploration assets on the lunar surface; 0101-03: Robust positioning, navigation, and timing systems for the extreme lunar surface environment |
| 21 | 0702 | Waste Management | 3 | FE, SLE, H2M | 235 |  | 0702-01: Non-metabolic solid waste processes that reduce volume, stabilize, and recover water; 0702-02: Resource recovery and repurposing from trash; 0702-03: Compact low-logistics commode for exploration |
| 22 | 0302 | Fire Safety Upgrades for Surviving Exploration Mission Environments | 3 | FE, SLE, H2M | 211 |  | 0302-01: Material flammability and fire propagation in reduced and microgravity environments, and at exploration atmospheres; 0302-02: Non-flammable materials, additives, coatings for habitable volumes; 0302-03: Fire detection, fire suppression, and post-fire monitoring and clean-up; 0302-04: Fire emergency breathing mask |
| 23 | 0701 | Packing, Transport, and Use of Conditioned Supplies and Commodities | 3 | FE, SLE, H2M | 234 | P1 | 0701-01: Payload handling, manipulation, and transport; 0701-02: Large payload/logistics transfer into pressurized volume; 0701-03: Uncrewed robotic logistics management |
| 24 | 0903 | Power Management and Distribution between Surface Elements | 3 | FE, SLE, H2M | 246 | charging (not addressed) | 0903-01: Power management systems for long-duration lunar and Martian missions; 0903-02: Reliable, rad-hard electronic power converters; 0903-03: High-power energy transmission and distribution between surface assets; 0903-04: Power transfer in dusty surface environments |
| 25 | 0808 | Relocation of Large Assets on the Lunar Surface | 3 | FE, SLE | 243 | P1 | 0808-01: Robotic offloading and relocation for large-scale payloads |
| 26 | 0202 | High-Performance Onboard Computing | 3 | FE, SLE, H2M | 209 |  | 0202-01: High-performance processors for deep space missions; 0202-02*: Radiation-hardened data storage to enable autonomous operations; 0201-03*: Radiation-tolerant exploration computing systems |
| 27 | 1101 | Lunar Precision Landing and Hazard Avoidance for Human Exploration | 3 | FE, SLE | 252 | P4, P2 | 1101-01: Real-time mapping technologies for precision landing and hazard detection during lunar descent; 1101-02: Characterization and mitigation of plume surface interaction on lunar surface; 1101-03: Navigation sensors for lunar precision landing; 1101-04: Algorithms and onboard computing to enable lunar precision landing and hazard avoidance |
| 28 | 1005 | Safe Human-Robot Interaction and Teaming | 3 | FE, SLE, H2M | 251 | P2 | 1005-01: Situational awareness and safety controls for human-robot interaction; 1005-02: Task planning and execution software for autonomous systems; 1005-03: In-situ command and control of multiple robotic assets |
| 29 | 0505 | In-Situ Additive/Subtractive Construction on the Lunar Surface | 3 | FE, SLE | 228 | P4 (pads, berms) | 0502-02*: In-situ evaluation, verification, and validation of manufactured components; 0502-04*: Manufacturing of materials and components from ISRU-derived feedstock; 0806-01*: Affordance recognition, grasp planning, and execution for autonomous object and interface manipulation; 0505-01: Deposition of materials in low-pressure and low-gravity environment; 0505-02: Non-destructive in-situ verification and validation of constructed products and structures |
| 30 | 0504 | Autonomous Lunar Surface Structure Assembly and Construction | 3 | FE, SLE | 227 | P4 (walls) | 0806-01*: Affordance recognition, grasp planning, and execution for autonomous object and interface manipulation; 1001-01*: Robust robotic sensors; 1001-02*: Adaptable robotic end effectors for fine grasping and manipulation; 1001-03*: Efficient autonomous object detection, classification, and pose estimation; 0504-01: Structural joining methods for surface construction and assembly |
| 31 | 0803 | Extravehicular Activity (EVA) and Intravehicular Activity (IVA) Suit System and Capabilities for Mars Missions | 4 | H2M | 238 |  | 0803-01: Continuous CO2 removal systems for Mars surface EVA suit in Martian atmosphere; 0803-02: Thermal control systems for Mars surface EVA suit in non-vacuum; 0803-03: Mars surface EVA suit dust mitigation tools and systems; 0803-04: Earth-independent maintenance, reuse, and repair of Mars surface EVA suit |
| 32 | 1106 | Cryogenic Fluid Storage | 4 | FE, SLE, H2M | 257 |  | 1106-01: Thermal management for long-duration cryogenic fluid storage; 1106-02: Fluid management for long-duration cryogenic fluid storage; 1106-03*: High-efficiency cryo-coolers at 20K and 90K temperature class |
| 33 | 1004 | Trustworthy Autonomy for Planning and Decision-making | 4 | SLE, H2M | 250 | P1, P3 | 1004-01: High-performance processors for deep space missions; 1004-02: Data fusion tools to merge complex and disparate data for real-time autonomous decision-making; 1004-03: Earth-independent decision support tools; 1004-04: Capability to integrate planning resources into commanding tasks |
| 34 | 1002 | Autonomous Monitoring for Exploration Missions | 4 | FE, SLE, H2M | 248 | P3 | 1002-01: Autonomous monitoring software; 1002-02: High-performance processors for deep space missions |
| 35 | 0802 | Mars Dust-Tolerant Systems and Dust Mitigation | 4 | H2M | 237 | P2 Mars rules | 0802-01: Mars dust-tolerant thermal systems; 0802-02: Mitigation of Mars dust transfer between surface vehicles/elements; 0802-03: Mars dust mitigation via surface coatings, treatments, and/or topography modifications of hardware; 0802-04: Mars dust mitigation via active methods; 0802-05: Filtration and mitigation of Mars dust in habitable cabin volumes |
| 36 | 0501 | Robotic Inspection, Maintenance, and Repair | 4 | FE, SLE, H2M | 224 | not addressed | 0806-01*: Affordance recognition, grasp planning, and execution for autonomous object and interface manipulation; 1001-01*: Robust robotic sensors; 1001-02*: Adaptable robotic end effectors for fine grasping and manipulation; 1001-03*: Efficient autonomous object detection, classification, and pose estimation |
| 37 | 1102 | Mars Precision Landing and Hazard Avoidance for Human Exploration | 5 | H2M | 253 | P2 Mars rules | 1102-01: Real-time mapping technologies for precision landing and hazard detection during Mars descent; 1102-02: Characterization and mitigation of plume surface interaction on Mars surface; 1102-03: Navigation sensors for Mars precision landing; 1102-04: Algorithms and onboard computing to enable Mars precision landing and hazard avoidance; 1102-05: Atmospheric entry modeling and simulation to enable precision landing at Mars |
| 38 | 1201 | In-Situ Sample Storage and Processing | 5 | FE, SLE, H2M | 259 |  | 1201-01: Conditioned surface sample storage and return; 1201-02: High-capacity and high-efficiency cryocoolers for sample conditioning applications; 1106-03*: High-efficiency cryo-coolers at 20K and 90K temperature class |
| 39 | 0402 | Sensorimotor Countermeasures to Support Extended Habitation in Space | 5 | SLE, H2M | 219 |  | 0402-01: Sensorimotor and disorientation countermeasures and mitigation; 0402-02: Sensorimotor adaptation assessment tools |
| 40 | 0401 | Crew Exercise Countermeasures to Support Extended Habitation in Space | 5 | SLE, H2M | 218 |  | 0401-01: Crew health and performance countermeasure modeling; 0401-02: Exercise countermeasures for microgravity and reduced-gravity environments; 0401-03: Bone countermeasures for long-duration exploration missions; 0401-04: Cardiovascular countermeasures for microgravity and reduced-gravity environments |
| 41 | 0403 | Physiological Countermeasures for Extended Habitation in Space | 5 | SLE, H2M | 220 |  | 0403-01: Neuro-ocular countermeasures and mitigation; 0403-02: Microbially-induced disease countermeasures; 0403-03: Immune system dysregulation countermeasures |
| 42 | 0404 | Behavioral Countermeasures for Extended Habitation in Space | 5 | SLE, H2M | 221 |  | 0404-01: Behavioral health and performance countermeasures; 0404-02: Behavioral health and performance assessment tools |
| 43 | 0406 | Spacesuit Physiology for Deep Space Missions | 5 | SLE, H2M | 223 |  | 0406-01: Earth-independent health monitoring and decision support during exploration EVAs; 0406-02: Suited injury prevention and mitigation; 0406-03: Decompression stress prediction and mitigation |
| 44 | 1202 | Planetary Protection Technologies for Human Exploration | 5 | H2M | 260 |  | 0304-02* In-flight identification and characterization of microbes in air, in water, and on surfaces in habitable volumes; 1202-01: Methods to minimize forward contamination of Mars environment at crewed exploration sites; 1202-02: Mitigation of microbial growth and biofilms in spacecraft systems for planetary protection and crew health; 1202-03: Onboard systems to protect crew from backward contamination of potential bioactive molecules |
| 45 | 0902 | Scalable Mars Surface Power Generation | 5 | H2M | 245 |  | 0902-01: Nuclear power generation for the Martian surface; 0902-02: Solar power generation for the Martian surface; 0902-03: Fuel cell power for the Martian surface; 0902-04: Energy storage to enable robust and long-duration operations on Mars |
| 46 | 0405 | Exploration Medical Capabilities for Deep Space Missions | 5 | SLE, H2M | 222 |  | 0405-01: Medical treatment for high-risk and/or high-likelihood medical ailments; 0405-02: High-pressure oxygen generation for medical response; 0405-03: Probabilistic risk models and simulations for crew health; 0405-04: In-situ medical sample storage, processing, and analysis; 0405-05: Medical imaging, diagnostics, and decision support; 0405-06: Crew health & performance integrated data architecture |
| 47 | 0308 | Radiation Countermeasures | 5 | SLE, H2M | 217 |  | 0308-01: Solar Particle Event (SPE) radiation effects mitigation and shielding; 0308-02: Radiation risk models for crew health and performance; 0308-03: Biomedical countermeasures to mitigate health effects from exposure to space radiation; 0308-04: Galactic Cosmic Radiation (GCR) effects mitigation |
| 48 | 0104 | Earth-Independent Surface Positioning, Navigation, and Timing for Deep Space Missions | 5 | H2M | 207 | P3 on Mars | 0104-01: Earth-independent tracking systems for deep space missions; 0104-02: Earth-independent navigation systems for deep space missions; 0104-03: Earth-independent timing systems for deep space missions |
| 49 | 0306 | Advanced Structures and Materials to Enable Mass-Efficient Habitats | 6 | SLE, H2M | 215 |  | 0306-01: Inflatable softgoods for long-duration missions in extreme surface environments; 0306-02: Hard structure integration with inflatable softgoods; 0306-03: Lightweight metallic structures for habitation applications; 0306-04: Predictive models for long-term behavior of highly loaded inflatables |
| 50 | 0503 | In-Space & Surface Transfer of Earth-Storable Propellants | 6 | SLE, H2M | 226 |  | 0503-01: Cold- and dust-tolerant seals to enable surface transfer of high-pressure fluids; 0503-02: Compressors and pumps for filling or venting of high-pressure fluids in reduced gravity and microgravity; 0503-03: Autonomous commodity transfer and recovery; 1104-06*: In-space transfer of electric propulsion (EP) propellant |
| 51 | 0102 | High-bandwidth, High-reliability Deep Space Communications | 6 | H2M | 205 | P3 on Mars | 0102-01: High-bandwidth, high-availability forward link from Earth to Mars; 0102-02: High-bandwidth, high-availability return link from Mars to Earth; 0102-03: High-efficiency, high-power optical communications; 0102-04: High-efficiency, high-power radio frequency communications; 0102-05: High-stability timing systems for Mars related applications |
| 52 | 0606 | Mars ISRU to Support Human Exploration | 6 | H2M | 233 |  | 0606-01: Mars atmosphere collection and processing for ISRU; 0606-02: Mars surface and/or subsurface ice acquisition and processing for water; 0606-03: Methane production with ISRU; 0606-04: Carbon dioxide conversion to oxygen with ISRU; 0606-05: Long-duration water electrolysis for ISRU applications |
| 53 | 0605 | Lunar Regolith Excavation, Manipulation, and Transportation | 6 | SLE | 232 | P2 roads, P4 pads | 0605-01: Excavation of granular regolith for ISRU; 0605-02: Excavation of hard/icy regolith for ISRU; 0605-03: Robotic regolith manipulation and transportation for ISRU and site preparation |
| 54 | 0601 | Oxygen Extraction from Lunar Regolith | 6 | FE, SLE | 229 |  | 0601-01*: Preprocessing of granular regolith for ISRU; 0601-02: Sensors for monitoring of ISRU processes for oxygen extraction; 0601-03*: Regolith-tolerant components for long-duration ISRU processes; 0601-04: ISRU system modeling for oxygen extraction |
| 55 | 0603 | Water Recovery from Lunar Regolith/Ice | 6 | FE, SLE | 230 |  | 0603-01: Preprocessing of hard/icy regolith for ISRU; 0603-02: Sensors for monitoring of ISRU processes for water extraction; 0603-03: Regolith- and thermal-tolerant components for long-duration ISRU processes; 0603-04: ISRU system modeling for water extraction; 0603-05: In-situ resource extraction in Lunar PSRs |
| 56 | 0604 | Metal Extraction from Lunar Regolith | 6 | FE, SLE | 231 |  | 0604-01: Sensors for monitoring of ISRU processes for metal extraction; 0604-02: ISRU system modeling for metal extraction; 0601-01*: Preprocessing of granular regolith for ISRU; 0601-03*: Regolith-tolerant components for long-duration ISRU processes |
| 57 | 0502 | In-situ Manufacturing of Spares, Repairs, and New Parts | 6 | SLE, H2M | 225 |  | 0502-01: On-demand manufacturing of metals, electronic components, and tools in-situ; 0502-02*: In-situ evaluation, verification, and validation of manufactured components; 0502-03: Reuse/recycling of materials and components into usable manufacturing feedstock; 0502-04*: Manufacturing of materials and components from ISRU-derived feedstock |

### 4.3 Full text of the technology gaps in our area (24 gaps)

Text copied from [TGX25]. Order: by rank, lunar first, then the four Mars gaps. Thirteen of these were quoted in part in note 02; the other eleven (0301, 0804, 1003, 1101, 1002, 0501, 0605, 0802, 1102, 0104, 0102) are new here.

**0801 Lunar Dust-Tolerant Systems and Dust Mitigation** (rank 1 of 57, bin 1; ADD p.236; maps to: P2 road wear and dust, P4)

- Description: "Lunar dust has been established as a concern for EVA, mobility, and surface assets. Lunar dust particles are jagged and electrostatically charged, causing potential problems for systems regardless of mission or surface destination. Long-life lunar systems require solutions to ensure subsystems are operable and tolerant to dusty environments. Examples of affected subsystems include surface heat rejection, surface solar power, EVA, rovers, mechanisms, seals, and surface habitats. Additionally, dust mitigation technologies can be leveraged to reduce the impact of dust on systems/subsystems."
- If not closed: "Without gap closure, systems may be damaged by dust particles and unable to perform at expected reliabilities or for expected durations."
- State of the art: "Dust-tolerant systems used during Apollo missions. Terrestrial-based applications, such as flange couplings used in the oil and gas industry. These applications would need to be tested in the applicable environment first before being ready for use on a mission."
- Target: "Moon: Systems should be capable of operating efficiently for expected durations or longer, as well as preventing extreme wear and tear to the system or mechanisms from lunar dust. Prevention and/or removal of dust accumulation/adhesion is desired for external systems and for internal habitable spaces to allow for operational capability."
- Traces to: UC-U-804 L ; UC-M-101 L -- FN-M-101 L

**0301 Systems to Survive and Operate through Extended Periods of Lunar Shadow** (rank 3 of 57, bin 1; ADD p.210; maps to: P1 (stranding, H22))

- Description: "Assets on the surface of the Moon will be subjected to large variations in natural and induced environments. The ability to survive and operate through these extreme variations is required to enable long-duration surface operations. New or improved power, thermal management, and actuation technologies are required and will need to work together to accomplish this goal for science experiments, mobility assets, habitats, and more."
- If not closed: "Without gap closure, the inability to survive extended periods of lunar shadow will impact the operating lifespan of surface assets. There may also be an inability to reuse surface assets if systems cannot survive shadowed periods."
- State of the art: "Small spacecraft have survived extended periods of lunar shadow with damage to subsystems and degraded capability. There is currently no state of the art for any human-scale elements successfully functioning through extended lunar shadow periods."
- Target: "Moon: Survive continuous shadow for 350 hours or more several times a year for 10 years."
- Traces to: UC-H-105 L -- FN-H-201 L
- Definition tasks: Moon: (done) LD-03-L Lunar Landing Region Selection

**0103 High-bandwidth, High-reliability Surface-to-Surface Communications** (rank 5 of 57, bin 1; ADD p.206; maps to: P3)

- Description: "Surface communication technologies and systems for Moon and Mars need to provide reliable and secure communication and transmit/receive voice, video, and data through multiple surface assets (e.g., crew, autonomous robotics, habitable systems, fixed infrastructure, relays, and mobility systems) at a high bandwidth, over exploration distances. Solutions must be interoperable for multiple providers and users across NASA, international, and commercial assets. There are several trade studies being pursued for more advanced surface-to-surface communications technologies and systems to meet the exploration objectives and requirements."
- If not closed: "If advancements are not made toward gap closure, ​there will be a lack of reliable, high-bandwidth lunar and Martian surface communication systems for ​crew and other surface assets. Additionally, the communication infrastructure ​will not be robust, sustainable, and capable of scaling to support ​multiple users, service providers, and assets."
- State of the art: "Ultra high frequency (UHF) systems from Shuttle that can support audio for a maximum of 5 users over a distance of 1.0 km. WiFi has been demonstrated on the ISS supporting high data rates but is limited to non-critical applications. Neither technology has yet to be enabled on the lunar surface and there are some concerns towards multipath being difficult for UHF space-to-space communication systems that may reduce the useable distance."
- Target: "Moon: Advanced 3rd Generation Partnership Project (3GPP) cellular (e.g. 4G, 5G), Wi-Fi, and RF technology that supports video as well as mission critical voice, data, and other applications. Scalable, secure, and interoperable Communications technologies (e.g., rad-hard systems base stations, and user equipment) that provide a surface network throughput of 25 to 50 Mbps within 10 km, which is needed to simultaneously support multiple lunar users with voice, video, navigation, and data transfer services. Mars: Scalable, secure, and interoperable communications technologies to support multiple Martian users with voice, video, navigation, and data transfer services. Surface network throughput and range may differ from lunar performance due to differences in Martian regolith and atmospheric characteristics."
- Traces to: UC-C-102 L -- FN-C-107 L ; UC-C-102 M -- FN-C-101 M
- Definition tasks: Moon: (done) LD-103 Surface Communications Strategy Mars: ; Crew Communications Architecture ; Minimum Crew Communications Capability ; Minimum Sustained Communications Capability

**0806 Payload Offloading, Handling, and Manipulation for Surface Assets** (rank 7 of 57, bin 2; ADD p.241; maps to: P1)

- Description: "Human-scale robotic manipulation can enable a broad set of crew support, infrastructure support, and utilization tasks during crewed and uncrewed periods. As the surface architecture evolves and stay times increase, current offloading practices will no longer be sufficient to manage large amounts of logistics and utilization cargo without technology development. Greater multi-purpose material handling capabilities will be desired to manage the large amounts of cargo. This includes technologies such as those for larger-scale off- and on-loading, transfer, elevated access, robotic manipulators/end effectors, construction, assembly (including industrial scale power), and disassembly capabilities."
- If not closed: "Without gap closure, crew would be required to manually move all payloads from landers, which will reduce crew time for other mission critical activities and extravehicular activities."
- State of the art: "Crew manual labor to manipulate logistics cargo and payloads that do not provide their own mobility systems. Small mechanical assist with pullies and crew carry. Surface level access and lightweight ladders."
- Target: "Moon/Mars: Uncrewed logistics transfer methodologies. 100s to 1000s of kgs robotic load handling/transfer capacities. Expand from crew portable to large element-scale volumes. Access from surface level to elevated heights up to 10s of meters. Mars: In addition, increased autonomy and reliability compared to the lunar performance target."
- Traces to: UC-A-103 L -- All FN ; UC-A-105 M -- All FN
- Definition tasks: Moon: (done) LD-102 Lunar Logistics Strategy Mars: ; Small Cargo Delivery, Stowage, and Return Strategy ; Priorities for Crew vs. Robotic Tasks Strategy

**0805 Autonomous Surface Mobility and Navigation** (rank 8 of 57, bin 2; ADD p.240; maps to: P2, P3)

- Description: "Mobility assets' autonomous and semi-autonomous surface mobility and navigation capabilities are valuable to enable a sustained lunar presence and Mars missions. Challenging environmental characteristics (e.g., harsh lighting effects, feature-sparse terrain) require advanced perception sensing and new algorithms and control paradigms for autonomous mobility. Current human-in-the-loop teleoperation for navigation and pathfinding may be insufficient for the level of support that robotic assets will be expected to provide for exploration missions. Advances in human-in-the-loop operation, supervised autonomy, onboard autonomy, and autonomous and semi-autonomous operations are desired to achieve a faster cadence of continued operation over previously unmapped terrain, over an order of magnitude greater range, and in the presence of communication delays and data latency."
- If not closed: "Without gap closure, robotic assets will rely on heritage teleoperation from Earth that has challenges navigating difficult and/or unmapped terrain in a timely manner."
- State of the art: "Human-in-the-loop ground control solutions navigating at slow pace over communications delays and data latency. The VIPER project developed sensors for determining position and identifying hazards for future use on an exploration rover at the lunar South Pole region. Terrestrial autonomous navigation systems rely on high performance computing. Mars 2020 Rover Perseverance uses human-in-the-loop goal setting augmented by onboard autonomous navigation with hazard avoidance which enables typical traverse distances of ~250m/sol or ~700m per multi-sol command cycle."
- Target: "Moon/Mars: Capability for autonomous surface mobility and navigation to enable accurate location estimation and repositioning of surface assets while uncrewed. Moon: In addition, the uncrewed surface mobility range target for FE segment is 1050 km/year at the lunar South Pole region. Mars: In addition, increased autonomy and reliability compared to the lunar performance target."
- Traces to: UC-A-201 L -- FN-A-201 L ; UC-C-202 M -- FN-C-201 M ; UC-A-101 M -- All FN ; UC-A-403 M -- FN-A-401 M
- Definition tasks: Mars: ; Crew Surface Mobility Strategy ; Surface PNT Strategy ; Priorities for Crew vs. Robotic Tasks Strategy

**0807 Docking and Berthing between Surface Elements on the Moon and Mars** (rank 15 of 57, bin 2; ADD p.242; maps to: P1 hand-off)

- Description: "The ability for surface elements to share services and transfer commodities, cargo, and/or crew by establishing a pressurized environment and intravehicular activities (IVA) without performing extravehicular activities (EVA) has been identified for enabling sustained lunar operations. No existing dust-tolerant berthing/docking fills the need."
- If not closed: "Closing this docking and berthing gap will reduce the need to use EVA for crew and cargo transfer. This increases EVA time for exploration, reduces time moving carriers in tight quarters, reduces number of required EVAs, etc."
- State of the art: "Heritage ISS docking systems. Surface docking/mating systems for dusty surface environments do not currently exist."
- Target: "Moon/Mars: Dust-tolerant mating system and utilities/logistics connections that can facilitate the transfer of commodities and/or crew and cargo between elements in a shirtsleeve environment while maintaining pressure integrity for up to a decade of surface operations. Mars: In addition, increased reliability compared to the lunar performance target."
- Traces to: UC-L-201 L -- FN-L-101 L ; UC-L-201 L -- FN-L-205 L ; UC-M-101 L -- FN-M-203 L
- Definition tasks: Mars: ; Crew Surface Mobility Strategy ; Surface Ingress/Egress Strategy ; Small Cargo Delivery, Stowage, and Return Strategy

**1003 Integrated System Fault/Anomaly Diagnosis, Decision Support, and Response** (rank 18 of 57, bin 3; ADD p.249; maps to: P3 lost link, P2)

- Description: "Fault management provides detection, diagnosis, decision, response, and adjustment to off-nominal conditions to maintain mission objectives. Future missions with long element lifetimes, periods of dormancy, and potential communication delay may require improved software and hardware capability to enable system fault/anomaly detection, diagnosis, prognostics, decision support, automated safing/recovery, and response. Existing strategies and algorithms currently detect faults/anomalies through physics/statistical models, empirical knowledge, and sensor data diagnostics through expected coverage levels, false-positive/false-negative targets, and telemetry, tracking, and command (TTC) allocations per fault class."
- If not closed: "Without gap closure, missions will have to rely on ground (on a limited basis due to communication delays in deep space) or crew onboard to detect and diagnose faults and anomalies correctly and in a timely manner."
- State of the art: "ISS crew largely relies on ground support for off-nominal diagnosis and decision-making. Ad-hoc integrations are complex, costly, and difficult-to-maintain one-time implementations specific to a particular system."
- Target: "Moon/Mars: Safe, reliable, autonomous control of systems; autonomous detection and diagnosis of off-nominal conditions and events; automated control and safing sequences. Mars: In addition, increased autonomy, reliability, and communication delays compared to the lunar performance target."
- Traces to: UC-H-201 L ; UC-H-202 L ; UC-G-501 M -- FN-D-201 M
- Definition tasks: Mars: ; MD-12 Maximum Allowable Crewed Communications Disruption ; Priorities for Crew vs. Robotic Tasks Strategy

**0804 Robotic and Mobility Systems in Extreme Cold Environments on the Lunar Surface** (rank 19 of 57, bin 3; ADD p.239; maps to: P2 (wheels, dark traverses))

- Description: "Access to extreme cold surface environments including permanently shadowed regions (PSRs) presents several technology challenges. Extreme cold temperature robotic and mobility components such as actuators, wheels, electrical and electronic systems, and other subsystems including robust perception in low or no lighting are critical to enabling access to PSRs. Lunar regolith poses a significant challenge for the durability of mobility systems. Regolith mitigation technologies and strategies are vital to limit degradation to mobility systems, including actuators, wheel components, and power transmission systems."
- If not closed: "Without gap closure, robotic and mobility assets may not be able to survive/operate for required duration inside PSRs (TBR) or while transiting shadowed regions. With gap closure, robotic and mobility assets may enhance remote access to areas of scientific interest, and improve robotic reconnaissance (e.g., scouting, surveying, mapping, collecting samples)."
- State of the art: "Non-integrated subsystems tested independently between 220 K and 130 K, with limited operational lifetimes."
- Target: "Moon: Enable use cases for surveying and accessing PSRs for sample retrieval. Enable robotic operations in PSRs with minimum temperatures of ~20–30 K for a maximum duration of [TBR] hours. Enable robotic exploration of regions where landing or crew entry are not feasible or advisable (e.g., areas of darkness colder than TBD degrees Kelvin, slope greater than TBD degrees, or other difficult terrain)."
- Traces to: UC-A-101 L -- FN-A-202 L ; UC-A-106 L -- FN-A-202 L

**0101 Positioning, Navigation, and Timing for Lunar Surface Extreme Environments** (rank 20 of 57, bin 3; ADD p.204; maps to: P3)

- Description: "Current positioning, navigation, and timing (PNT) systems for exploration assets and crew provide relative position but lack the ability to precisely determine their absolute location. The state of the art is insufficient for long traverses across the lunar surface that will require absolute localization to facilitate path planning and execution. The state of the art is also insufficient for the expected extreme environments at the lunar surface over the mission durations. There is a need for absolute and relative PNT systems and technologies that accurately track crew and mobile surface assets and that are tolerant to radiation, extreme temperatures, and dust. For example, solar wind plasma and ultraviolet radiation can electrically charge lunar regolith to increase the electrostatic properties and amplify the regolith on the lunar surface. These charged particles introduce an electric field on the surface that can impact navigation and timing systems and science instruments."
- If not closed: "Without gap closure, the impacts may include reduced positioning, navigation, and timing systems accuracy. Additionally, due to the environment, there is a risk of PNT systems being compromised and unable to operate and perform at expected levels."
- State of the art: "Current Mars rovers possess state-of-the-art PNT capabilities for mobile assets on another planetary surface, primarily utilizing onboard sensors for relative navigation with minimal onboarding processing. However, lunar rovers will have an increased pace of exploration and operational range, which as a result will require technology advancement for absolute navigation, real-time accuracy, and increased onboard processing of sensor data, especially for crew manual control. Additionally, Mars rovers differ from lunar rovers due to variations in the environmental conditions, lighting, and signal latency. The VIPER project developed high fidelity navigation tools for future use on an exploration rover at the lunar South Pole region."
- Target: "Moon: Achieve absolute real-time localization of crew, mobile, and in-place assets to within 10m, 3 sigma enabled by a navigation infrastructure (such as an orbital constellation) defined by a geometric dilution of precision (GDOP) of less than six with at least four broadcast PNT signals. Given the line-of-sight and current infrastructure coverage requirements, systems on the lunar surface can determine their location within a short period of time. Once initialized, the systems can maintain this level of accuracy given a combination of navigation infrastructure signals, local sensors and onboard processing. Initial navigation infrastructure capability for the FE segment is planned for 40% of 24 hours for the lunar South Pole region with slightly degraded performance during the remainder of the day. The navigation infrastructure for the SLE segment can include expanded coverage and availability both in terms of surface area and percent time available. In addition to absolute localization, mobile assets may need to leverage relative measurements to meet a minimum close approach to distance.  Degraded performance: When C&PNT infrastructure is not available or inadequate, Artemis navigation systems can determine absolute location (within 3 sigma of targeted accuracy) for crew within 150m and vehicles within 100m, both 3-sigma.  Future performance: Surface capabilities utilizing multiple fixed and mobile assets will require greater local and relative navigation accuracy, especially during coordinated operations in close proximity."
- Traces to: UC-M-601 L -- FN-C-201 L ; UC-C-202 L -- FN-C-201 L ; UC-C-203 L -- FN-C-201 L

**0701 Packing, Transport, and Use of Conditioned Supplies and Commodities** (rank 23 of 57, bin 3; ADD p.234; maps to: P1)

- Description: "Capability to package and maintain environmentally conditioned supplies and commodities is lacking. Logistics systems for supplies and commodities should be low overhead mass, interoperable with surface elements, human-robotic compatible, transportable by robotic assets and/or crew, thermally and pressure stable, recyclable, and reusable. An efficient system solution may include soft-sided and rigid carriers, crew portable and other mated carriers, pallets, power systems, automated asset tracking, etc."
- If not closed: "With gap closure, the benefit is the more reliable and efficient point-to-point delivery of supplies and commodities. Maximize survivability of supplies and commodities with ability to expand coverage and flexibility to improve supportability and achievement of overall mission objectives."
- State of the art: "Apollo equipment carriers. ISS extravehicular robotics experience (e.g., SPDM). ISS systems for pressurized cargo (e.g., CTB, ZSR, fluid bags)."
- Target: "Moon/Mars: Minimize logistics footprint, system mass, crew handling, and delivery time. Maximize reuse and interoperability. Mars: In addition, increased efficiency compared to the lunar performance target."
- Traces to: UC-L-201 L -- FN-L-201 L ; UC-H-102 M -- FN-H-104 M ; UC-H-103 M -- FN-H-108 M
- Definition tasks: Moon: (done) LD-102 Lunar Logistics Strategy Mars: ; Logistics Carrier and Interface Strategy

**0903 Power Management and Distribution between Surface Elements** (rank 24 of 57, bin 3; ADD p.246; maps to: charging (not addressed))

- Description: "Traditional surface power infrastructure is limited to systems that could be packaged and deployed with surface assets in a single launch. Given the increased power requirements and larger distribution of surface assets, there is value in an independent power management and distribution (PMAD) infrastructure that can efficiently manage power transfers between assets at a variety of distances from each other while minimizing overall mass and power loss. It is desirable to have PMAD solutions that focus on reducing overall system mass and power loss while providing high reliability and long-duration operating lifetimes in extreme environments."
- If not closed: "Without gap closure, power systems would be required to run independently of each other and would need to carry their own energy storage/power generation/power support systems, which can cause penalties to the estimated launch and landing mass for all elements. With gap closure and the ability to interchange power, total system robustness and resiliency of elements can be increased, and risk decreased."
- State of the art: "ISS produces ~200 kW and distributes power at 120-160 Vdc across distances of 10s of meters. There are no current PMAD options capable of distributing multi-kW power at high voltage over km-scale distances in harsh surface environments."
- Target: "Moon/Mars: Robust power management and distribution solutions for long-duration operations in extreme environments. Consistent design guidelines for PMAD interfacing between surface power and surface assets, allowing for modularity and resiliency to off-nominal scenarios. Design to minimize system mass for PMAD transfer infrastructure (from power source to user). Moon: In addition, the target surface power available between elements for FE segment is 20 kW. Mars: In addition, increased reliability compared to the lunar performance target."
- Traces to: UC-P-301 L -- All FN ; UC-P-302 L -- All FN ; UC-P-301 M -- FN-P-303 M ; UC-P-302 M -- FN-P-303 M

**0808 Relocation of Large Assets on the Lunar Surface** (rank 25 of 57, bin 3; ADD p.243; maps to: P1)

- Description: "The capability to manipulate and transport large assets (>6 metric tons) on the lunar surface can enable a wider range of exploration and science. Relocated assets can be reused by subsequent missions to visit diverse sites. Payload and cargo manipulation systems currently in development do not address the need for a system capable of repeatedly moving large, human-rated assets across short to long distances on the lunar surface."
- If not closed: "Without gap closure, challenges relocating assets may limit the science and exploration value of repeated visits to the same location or require new assets to be launched and landed. With gap closure, benefits include increased exploration range reusing previously landed assets."
- State of the art: "Cargo and payload manipulation and transportation options that may not scale or be capable of transporting a high-mass asset over a long distance."
- Target: "Moon: Capability to manipulate and transport >6-metric ton asset over TBR distance."
- Traces to: UC-M-401 L -- FN-M-403 L ; UC-M-601 L -- FN-M-601 L

**1101 Lunar Precision Landing and Hazard Avoidance for Human Exploration** (rank 27 of 57, bin 3; ADD p.252; maps to: P4, P2)

- Description: "Advancement in precision landing and hazard avoidance (PL&HA) is needed to safely and reliably aggregate surface elements at lunar South Pole region explorations sites. PL&HA technologies should enable safe and accurate landings in all visibility conditions (induced plume surface interaction effects, darkness, etc.) for safe delivery of crew and cargo to lunar exploration sites."
- If not closed: "Without gap closure, the ability to land crew and cargo in close proximity to other surface elements and in low-visibility conditions is reduced."
- State of the art: "Systems capable of soft-touchdowns on illuminated landing sites at the lunar South Pole region."
- Target: "Moon: Enable crew and cargo to be landed at lunar South Pole region exploration sites in various illumination conditions with 50m landing accuracy for FE segment with <10 minute initialization time to confirm position within 25m."
- Traces to: UC-T-401 L -- All FN ; UC-T-402 L -- All FN
- Definition tasks: Moon: (done) LD-03-L Lunar Landing Region Selection

**1005 Safe Human-Robot Interaction and Teaming** (rank 28 of 57, bin 3; ADD p.251; maps to: P2)

- Description: "Integrated human and robotic systems are desired to enable maximum science and exploration during future missions. Technology advancements are needed in robust, reliable, safe, and efficient methods of human-robot interaction, communication, and task coordination. Human-robot interaction could describe crew operating in the same area as one or many autonomous/semi-autonomous robotic systems, ground-based operators supervising semi-autonomous robots in space, crew inside a surface habitat controlling remote robots external to the habitat, or other permutations. Human-robot teaming could describe joint crew-robot teams operating in parallel or collaboratively."
- If not closed: "Without gap closure, robotic operations would be limited for exploration and science operations. Planned and future missions may not be viable or may have reduced value due to actual or perceived lack of safety in human-robot interactions."
- State of the art: "Increasing commercial use of human-scale robots working alongside humans to move cargo in warehouses."
- Target: "Moon/Mars: Safe human-robot interactions at level of efficiency that supports human exploration; safe command and control across high-latency and bandwidth-limited networks; built-in or automated safing sequences. Mars: In addition, increased autonomy, reliability, and communication delays compared to the lunar performance target."
- Traces to: UC-A-101 L -- FN-A-102 L ; UC-A-104 L -- FN-A-101 L ; UC-A-301 L -- FN-A-302 L ; UC-A-301 M -- FN-A-301 M
- Definition tasks: Mars: ; Priorities for Crew vs. Robotic Tasks Strategy

**0505 In-Situ Additive/Subtractive Construction on the Lunar Surface** (rank 29 of 57, bin 3; ADD p.228; maps to: P4 (pads, berms))

- Description: "In situ additive and subtractive construction has been identified as a key capability target to enable the development of scalable technologies. Additive and subtractive construction is common in terrestrial industry but new technology is needed to adapt to the lunar surface environment and use feedstock derived from in-situ materials (regolith). Significant challenges include material deposition in low gravity, in-situ inspection, in-situ structure outfitting, material characterization, and scaling up to structural applications. Potential scalable applications include, but are not limited to, the construction of pathways, launch/landing pads, walls, and shelters."
- If not closed: "With gap closure, this infrastructure can provide a variety of services to surface assets such as easily traversable pathways, dust and blast ejecta mitigation, and protection from the harsh thermal and radiation environments."
- State of the art: "Subscale technology testing in thermal vacuum chambers using regolith simulant."
- Target: "Moon: Enable in-situ additive/subtractive construction technologies on the lunar surface."
- Traces to: UC-I-202 L -- FN-I-205 L

**0504 Autonomous Lunar Surface Structure Assembly and Construction** (rank 30 of 57, bin 3; ADD p.227; maps to: P4 (walls))

- Description: "Autonomous assembly and construction has been identified as a potential target to support sustained presence on the lunar surface. This new technology needs to be demonstrated in situ before it can be relied upon to construct infrastructure that can be used by surface exploration assets. Systems for robotic assembly, inspection, outfitting, repair, and site preparation will be needed to enable autonomous assembly and construction on the lunar surface. Potential scalable applications include, but are not limited to, the assembly and construction of tall towers, walls/barriers (e.g., PSI ejecta mitigation and FSP radiation attenuation), and shelters."
- If not closed: "With gap closure, this infrastructure can provide a variety of services to surface assets such as communications, power, dust and PSI ejecta mitigation, and protection from the harsh thermal and radiation environments."
- State of the art: "In-space assembly and construction is at subscale and low TRL. Examples include the Automated Reconfigurable Mission Adaptive Digital Assembly Systems (ARMADAS) modular structural assembly system and the Tall Lunar Tower (TLT) autonomous robotic tower assembly system, both at TRL 4."
- Target: "Moon: Enable the assembly and construction of structures on the lunar surface using autonomous/semi-autonomous robotic technologies."
- Traces to: UC-I-201 L -- FN-I-205 L

**1004 Trustworthy Autonomy for Planning and Decision-making** (rank 33 of 57, bin 4; ADD p.250; maps to: P1, P3)

- Description: "Moon and Mars missions would benefit from capabilities (hardware, software, firmware, “cloud,” etc.) to enable autonomous crew planning, forecasting, and decision-making with simple-to-use, low-cost, and replicable solutions at a level of accuracy that supports human exploration. Robust systems would be capable of combining multiple data sources and dynamic decision-making as information updates. Autonomous decision-making with existing technology cannot be done in a way that is trusted to meet performance objectives."
- If not closed: "Without gap closure, planned and future missions may not be viable or may have reduced value due to lack of trust in autonomous systems."
- State of the art: "ISS crew largely relies on ground support for planning and nominal decision-making. There are insufficient ontologies and languages to facilitate implementation of autonomous capabilities."
- Target: "Moon/Mars: Software platforms to enable analysis and decision-making without humans in the loop and can explain their decision-making (or have it inspected) to build trust. Mars: In addition, increased autonomy, reliability, and communication delays compared to the lunar performance target."
- Traces to: UC-A-301 L -- FN-A-302 L ; UC-A-403 M -- FN-A-401 M ; UC-A-404 M -- FN-A-402 M
- Definition tasks: Mars: ; MD-12 Maximum Allowable Crewed Communications Disruption ; Priorities for Crew vs. Robotic Tasks Strategy

**1002 Autonomous Monitoring for Exploration Missions** (rank 34 of 57, bin 4; ADD p.248; maps to: P3)

- Description: "Improvement is needed in software capability for remote and autonomous monitoring to provide situational awareness and inform follow-on decision-making in increasingly Earth-independent operations. Applications include monitoring crew health, crew system health, and vehicle system health, and enabling safe, effective autonomous operations."
- If not closed: "Without gap closure, health and performance assessment will be limited or poorly informed, and the probability of loss of an entire system would increase, which would represent a risk to crew and mission."
- State of the art: "ISS crew largely relies on ground support for remote monitoring with max ~8-second time delay. Autonomous monitoring requires large and heavy processors and extensively pre-programmed decision algorithms."
- Target: "Moon/Mars: Enable autonomous monitoring of systems and crew that support human exploration, progressing toward Mars-distance communication delays and blackouts. Mars: In addition, increased autonomy, reliability, and communication delays compared to the lunar performance target."
- Traces to: UC-A-201 L -- FN-A-301 L ; UC-A-301 L -- FN-A-302 L ; UC-A-403 M -- FN-G-401 M  ; UC-A-404 M -- All FN
- Definition tasks: Mars: ; MD-12 Maximum Allowable Crewed Communications Disruption ; Priorities for Crew vs. Robotic Tasks Strategy

**0501 Robotic Inspection, Maintenance, and Repair** (rank 36 of 57, bin 4; ADD p.224; maps to: not addressed)

- Description: "As in-space and surface systems and infrastructure are deployed, there is a need to develop technologies and capabilities that enable inspection, maintenance, and repair (IM&R) activities without undue reliance on crew time or the built-in assumption of crew presence and availability. Robotic systems are needed that can perform IM&R activities in the absence of crew to maximize available time for crew science and exploration priorities. This includes the maturation of robotic systems with the necessary manipulation capabilities and the design and integration of interfaces suited for robotic IM&R. Aspects of task performance include procedures; the equipment, tools, and materials needed to restore functional integrity; troubleshooting; gaining access; replacement; reservicing/retesting; and system closeout."
- If not closed: "Closing this gap helps assure in-space and surface assets remain available to achieve mission objectives."
- State of the art: "IM&R tasks performed manually by crew on Shuttle and ISS. Four Mars science rovers (Spirit, Opportunity, Curiosity, and Perseverance) have performed autonomous robotic inspection utilizing cameras and perception software. Ingenuity helicopter performed autonomous aerial photography inspection of Perseverance rover, as well as terrain and landing spot inspection."
- Target: "Moon/Mars: Improved system availability (reliability, maintainability, supportability) as well as safety. Mars: In addition, increased autonomy and reliability compared to the lunar performance target."
- Traces to: UC-A-105 L -- FN-A-201 L ; UC-G-401 M -- All FN ; UC-G-402 M -- All FN ; UC-A-104 M -- FN-A-106 M ; UC-A-107 M -- All FN
- Definition tasks: Mars: ; Priorities for Crew vs. Robotic Tasks Strategy

**0605 Lunar Regolith Excavation, Manipulation, and Transportation** (rank 53 of 57, bin 6; ADD p.232; maps to: P2 roads, P4 pads)

- Description: "Robust and scalable technologies are needed to collect and deliver different types of regolith to support the variety of resources targeted for in-situ resource utilization (ISRU) activities such as oxygen, water ice, metals, and feedstock. Developing systems to provide the forces required for digging, extraction, and relocation of material in lunar gravity is a challenging obstacle to closing this gap. Site preparation requires manipulation of regolith, rocks, and other surface obstacles. Novel implements are needed to provide these capabilities and to enable routine operations at landing zones, habitation zones, and pathways."
- If not closed: "Without gap closure, the impact is an inability to acquire, manipulate, and deliver enough regolith to support lunar surface ISRU activities, surface site needs, and industry. Surface operations on unprepared lunar terrain will contend with dusty, unlit, and uneven conditions that may increase operational time and risk."
- State of the art: "Regolith manipulation has been demonstrated in situ with scientific instruments and scoops at small <10 kg scale. Current ongoing efforts, including the development of the ISRU Pilot Excavator (IPEx) (TRL 5), are being designed with the goal of reliability and efficiency to excavate 10 metric tons of lunar regolith over 14 days."
- Target: "Moon: Demand for regolith excavation, manipulation, and transportation will depend on the scale of ISRU operations and site preparation. The scale of regolith manipulation to also minimize lofted dust will depend on the scale of site preparation and surface infrastructure support."
- Traces to: UC-I-202 L -- All FN

**0802 Mars Dust-Tolerant Systems and Dust Mitigation** (rank 35 of 57, bin 4; ADD p.237; maps to: P2 Mars rules)

- Description: "Mars dust has the potential to serve as a challenge for Mars extravehicular activities (EVAs) and surface assets. There is a potential health risk to the crew if excessive Martian dust is inhaled over extended timeframes. Additionally, Mars has dust storms that last for days or months, which can be highly destructive to seals and bearings. Systems that will be exposed to the Martian dust should have solutions to ensure they are operable in and tolerant to the hazardous Martian environments. Examples include EVA, rovers, mechanisms, seals, connectors, and surface habitats. Additionally, dust mitigation technologies that can be leveraged to reduce the impact of dust on systems/subsystems are needed."
- If not closed: "Without gap closure, systems may be damaged by dust particles and unable to perform at expected reliabilities or for expected durations. Additionally, there is a potential health risk to the crew if excessive Martian dust is inhaled over extended timeframes."
- State of the art: "Dust-tolerant systems and mechanisms on the Mars Perseverance rover."
- Target: "Mars: Systems should be capable of operating efficiently for expected durations or longer, as well as prevent extreme wear and tear to systems or mechanisms from Martian dust. Prevention and/or removal of dust accumulation/adhesion is desired for external systems and for internal habitable spaces to allow for operational capability."
- Traces to: UC-H-103 M -- FN-H-110 M
- Definition tasks: Mars: ; Surface Ingress/Egress Strategy

**1102 Mars Precision Landing and Hazard Avoidance for Human Exploration** (rank 37 of 57, bin 5; ADD p.253; maps to: P2 Mars rules)

- Description: "Lunar landing systems will be insufficient to achieve precision landing on Mars. Technologies developed for the Moon may be applicable but insufficient due to differences in entry, descent, and landing (EDL) on Mars, primarily due to the presence of the Martian atmosphere. Precision landing and hazard avoidance systems used for robotic Mars landers will not scale to human-class vehicles."
- If not closed: "Without gap closure, the ability to land in close proximity to science targets and surface assets is reduced. With gap closure, the ability to land in low-visibility conditions (e.g., dust storms) could significantly lower loss of mission risk."
- State of the art: "Perseverance had a landing ellipse of 7.7 km x 6.6 km. This EDL architecture does not scale to human-class vehicles. The Perseverance Terrain Relative Navigation system enabled landing accuracy to within 5 m of the final designated landing target."
- Target: "Mars: Landing accuracy on order of 100 m. Detect and avoid obstacles on order of 1 m in diameter/depth."
- Traces to: UC-C-204 M -- FN-C-207 M
- Definition tasks: Mars: ; Crew Mars Descent Availability ; Cargo Mars EDL Technology ; Crew Mars EDL Technology ; EDLA Systems Reuse Strategy

**0104 Earth-Independent Surface Positioning, Navigation, and Timing for Deep Space Missions** (rank 48 of 57, bin 5; ADD p.207; maps to: P3 on Mars)

- Description: "Crewed missions and complex robotic missions are not operationally efficient or safe without constant and accurate positioning, navigation, and timing of crew, mobility, and transportation systems. Similar to lunar surface operations, long traverses across the Mars surface will require absolute localization to facilitate path planning and execution. There are challenges that prevent reliable surface positioning, navigation, and timing such as communication delays, disruptions, and blackout periods. To mitigate, there should be Earth-independent solutions available that can provide high-availability surface positioning, navigation, and timing for deep space surface missions."
- If not closed: "Without gap closure, the impacts are increased risk of not being able to accurately and reliably track crew, autonomous and robotic systems, and mobility assets, as well as continued reliance on Earth-based positioning, navigation, and timing support for deep space surface missions."
- State of the art: "There have been several robotic missions to Mars (e.g., Curiosity and Perseverance rovers). The current robotic EDL and surface navigation capabilities represent a starting point from which equivalent human-rated systems will evolve. For timing systems, the current state of the art is the Deep Space Atomic Clock (DSAC-1), which conducted its first mission in 2019."
- Target: "Mars: Enable high availability position, navigation, and timing (PNT) services to support spacecraft operations with disruptions and blackout considerations."
- Traces to: UC-C-202 M -- FN-C-201 M ; UC-C-203 M -- FN-C-202 M
- Definition tasks: Mars: ; MD-12 Maximum Allowable Crewed Communications Disruption ; Surface PNT Strategy

**0102 High-bandwidth, High-reliability Deep Space Communications** (rank 51 of 57, bin 6; ADD p.205; maps to: P3 on Mars)

- Description: "Communication from another planetary body back to Earth is a complex challenge. Deep space communication is currently accomplished via ground-based methods using the Deep Space Network or, for Mars, a limited relay system of orbiters (with secondary objectives to relay data). To achieve constant, reliable communications for deep space missions, communication systems should be disruption-tolerant and capable of transmitting voice and data at a high bandwidth with little to no interruption. Communication systems also need to be able to operate within the spectrum allocated for use. Additionally, there are timing challenges that require highly stable timing systems capable of achieving low drift rates. Reliable communication and timing strategies for deep space missions are needed to prevent interrupted communications and/or loss of mission-critical data."
- If not closed: "Without gap closure, there would be increased difficulty in supporting consistent crew communications in deep space, as well as potential increased risk for loss of mission-critical data. For timing systems, there may be impacts reducing size, weight and power."
- State of the art: "Ground-based methods through the Deep Space Network or Mars orbiters."
- Target: "Mars: Enable reliable uplink and downlink solutions that prevent or mitigate data disruptions (e.g., terrain blockages, momentary loss of surface or relay coverage). Additionally, human landers will need high definition (HD) or better quality streaming and still imagery."
- Traces to: UC-C-101 M -- FN-C-102 M ; UC-C-103 M -- FN-C-103 M ; UC-C-104 M -- FN-C-104 M ; UC-C-105 M -- FN-C-107 M ; UC-C-108 M -- FN-D-102 M
- Definition tasks: Mars: ; MD-12 Maximum Allowable Crewed Communications Disruption ; Crew Communications Architecture ; Minimum Crew Communications Capability ; Minimum Sustained Communications Capability

### 4.4 Data gaps: how to read the list

- Source: the CY26 spreadsheet [DGX26] (file modified 2026-10-06; the Definition page calls it "Updated and re-prioritized architecture-driven data gaps reflecting NASA focus on phased implementation of the Moon Base"). It is the only architecture product on the site that uses the Moon Base phases.
- Count (my count from the sheet "Data Gaps"): 59 gaps, numbered DN-001 to DN-060 with no DN-042. 34 are lunar (suffix L), one is both (DN-038 LM), 24 are Mars (suffix M).
- Tier: "A categorization of relative impact and urgency to inform users, with tier 1 being the most impactful. Should not be confused with priority" ([DGX26], sheet "Definitions"). Tier 1: 4 gaps, all lunar, all Phase 1: DN-004, DN-008, DN-017, DN-018. Tier 2: 15. Tier 3: 13. Tier 4: 10. Tier 5: 17.
- Phase: "The Moon Base phase during which the lack or presence of data would have impacts and benefits" (same sheet). Phase 1: 6 gaps (DN-004, DN-008, DN-017, DN-018, DN-030, DN-031). Phase 2: 24. Phase 3: 5. Humans to Mars: 24.
- Change from Rev C: the December 2025 list had 25 gaps, 19 lunar (DN-001 L to DN-019 L) and 6 Mars numbered DN-001 M to DN-006 M ([ADD-C] pp.263-264, catalog pp.265-289). In the CY26 list the six Mars gaps became DN-020 M to DN-025 M and 34 gaps are new (DN-026 to DN-060). Rev C said of its list: "The current list is a representative sample — it is neither comprehensive nor complete. While the current data gaps are not listed in priority order, they all represent near-term, high-priority needs." (p.263). Tiers and phases exist only in the CY26 list.
- Three of the four Tier 1 gaps are about landings and the ground under them (DN-008 regolith strength, DN-017 plume particle velocity, DN-018 landing site alteration). The fourth, DN-004, asks for repeat imaging to watch what landers and traverses do to the surface.
- New wording in CY26 that matters to us: DN-017 now says "During final descent, landing, and takeoff" (Rev C: "During final descent and landing", [ADD-C] p.281) and asks for ejection "as a function of rocket plume altitude". DN-018 and DN-019 gained sentences on "repeated landings at an established pad" and on "cumulative deposition on operational fixed surfaces ... under repeated activity".

### 4.5 All 59 data gaps

| ID | Tier | Phase | Segment | Location | Title | In our area |
|---|---|---|---|---|---|---|
| DN-001 L | 2 | Phase 2 | HLR | Lunar South Pole | Sustained, site-specific sub-meter scale imaging of lunar South Pole exploration zones and sites | maps (P3, P4) |
| DN-002 L | 2 | Phase 2 | HLR | Lunar South Pole | Comprehensive, high-fidelity digital elevation map (DEM) coverage of lunar South Pole exploration zones and sites | terrain model (P4, P2) |
| DN-003 L | 2 | Phase 2 | HLR | Lunar South Pole | High-resolution, time-resolved thermal mapping of lunar South Pole exploration regions and sites | thermal map (P1 dispatch in shadow) |
| DN-004 L | 1 | Phase 1 | HLR | Moon | Collection of repeat imagery over lunar surface exploration sites to monitor impacts of human exploration | monitoring of traverses and landers (P2) |
| DN-005 L | 2 | Phase 2 | HLR | Lunar South Pole | Optical images from the lunar surface at the lunar South Pole | lighting for traverses (P2) |
| DN-006 L | 2 | Phase 2 | FE | Lunar South Pole | Orbital observations of water H2O and/or OH deposits in the south polar region |  |
| DN-007 L | 2 | Phase 2 | FE | Lunar South Pole | In-situ measurements of the horizontal and vertical distribution, abundance, and physical structure of shallow bulk water ice |  |
| DN-008 L | 1 | Phase 1 | HLR | Lunar South Pole | Geotechnical properties of highland regolith at the lunar South Pole | trafficability, plume erosion (P2, P4) |
| DN-009 L | 2 | Phase 2 | HLR | Lunar South Pole | Electrostatic properties of highland regolith at the lunar South Pole | dust |
| DN-010 L | 3 | Phase 2 | HLR | Lunar South Pole | Lunar South Pole regolith elemental and mineral composition |  |
| DN-011 L | 3 | Phase 2 | HLR | Lunar Surface | In-situ lunar surface plasma environment characterization |  |
| DN-012 L | 3 | Phase 2 | HLR | Lunar Surface | In-situ lunar surface radiation environment measurements and space weather monitoring |  |
| DN-013 L | 2 | Phase 2 | HLR | Lunar South Pole | In-situ measurements of the horizontal and vertical composition, distribution, and abundance, and composition of non-water volatiles and non-volatile organics in the near-surface lunar South Pole |  |
| DN-014 L | 2 | Phase 2 | HLR | Lunar South Pole | High resolution lunar rock size distribution and morphology at the lunar South Pole | rock hazards on routes and pads (P2, P4) |
| DN-015 L | 3 | Phase 2 | HLR | Moon | Flux and size measurements of lunar meteoroid ejecta | natural ejecta (background to P4) |
| DN-016 L | 2 | Phase 2 | HLR | Lunar Surface | Lunar surface seismic activity characterization and monitoring |  |
| DN-017 L | 1 | Phase 1 | HLR | Lunar Surface | In-situ measurement of particle velocity during lunar plume-surface interaction (PSI) phenomena | plume ejecta (P4) |
| DN-018 L | 1 | Phase 1 | HLR | Lunar Surface | In-situ measurement of landing site alteration imaging at small scale on the lunar surface | pad erosion, damage to fixed assets (P4) |
| DN-019 L | 2 | Phase 2 | HLR | Lunar Surface | In-situ measurement of lunar regolith (dust) particle flux and charge | dust flux, incl. during landings (P2, P4) |
| DN-020 M | 4 | H2M | H2M | Mars Surface | Geotechnical properties of Mars regolith, rocks, and bedrock at diverse geographic locations | Mars trafficability |
| DN-021 M | 4 | H2M | H2M | Mars Surface | Surface and near-surface water content at surface exploration sites |  |
| DN-022 M | 5 | H2M | H2M | Mars Surface | Localized and predictive Mars surface weather characterization | Mars weather (traffic rules) |
| DN-023 M | 5 | H2M | H2M | Mars Atmosphere | Human-scale EDL and ascent atmospheric entry environment characterization |  |
| DN-024 M | 5 | H2M | H2M | Mars Surface | In situ measurement of particle velocity during Martian plume surface interaction (PSI) phenomena | Mars plume ejecta |
| DN-025 M | 5 | H2M | H2M | Mars Surface | In situ measurement of landing site alteration imaging at small scale on Mars | Mars pad erosion |
| DN-026 L | 2 | Phase 2 | HLR | Lunar South Pole | In-situ measurements of lunar South Pole subsurface temperature and interior heat flux |  |
| DN-027 L | 2 | Phase 2 | HLR | Lunar Surface | System performance in natural lunar surface environment | asset reliability |
| DN-028 L | 3 | Phase 2 | HLR | Lunar Surface | Thermal system performance in natural lunar surface environment |  |
| DN-029 L | 3 | Phase 3 | FE | Lunar South Pole | Lunar subsurface electrical properties |  |
| DN-030 L | 2 | Phase 1 | HLR | Lunar South Pole | Lunar South Pole trajectory path visualization and contextual data | shared geospatial formats (P3) |
| DN-031 L | 3 | Phase 1 | HLR | Lunar South Pole | Local-scale illumination modeling at candidate exploration zones | illumination maps (P1, P2) |
| DN-032 L | 3 | Phase 2 | HLR | Lunar South Pole | Lunar subsurface structure and composition at candidate exploration zones |  |
| DN-033 L | 3 | Phase 2 | HLR | Lunar Surface | Material degradation in the lunar surface environment | wear |
| DN-034 L | 2 | Phase 2 | HLR | Lunar South Pole | Lunar surface effects on communication signals | radio propagation (P3) |
| DN-035 L | 3 | Phase 2 | HLR | Lunar South Pole | Regolith thermal properties at the lunar South Pole |  |
| DN-036 L | 5 | Phase 3 | FE | Lunar Surface | Lunar regolith radiation shielding properties |  |
| DN-037 L | 5 | Phase 3 | FE | Lunar Surface | Lunar regolith micrometeoroid and ejecta shielding properties | regolith as an ejecta shield (P4) |
| DN-038 LM | 4 | Phase 3 | FE | Moon and Mars | Individual variability in responses to spaceflight/Precision medicine |  |
| DN-039 L | 3 | Phase 3 | FE | Lunar South Pole | Regolith tribology on common space materials | wheel and mechanism wear (P2) |
| DN-040 L | 3 | Phase 2 | HLR | Lunar Surface | Optical properties of lunar regolith and dust | dust optics (sensors) |
| DN-041 L | 3 | Phase 2 | HLR | Lunar Surface | Spacecraft vulnerability to micrometeoroid and debris impacts at lunar velocities |  |
| DN-043 M | 4 | H2M | H2M | Mars | Terrain maps for positioning, landing, and navigation on Mars | Mars maps |
| DN-044 M | 5 | H2M | H2M | Mars Surface | In situ measurements of the electrical properties of Martian rocks and regolith |  |
| DN-045 M | 5 | H2M | H2M | Mars Surface | In situ measurements of electrostatic charging effects by Martian atmospheric dust (natural tribocharging) |  |
| DN-046 M | 5 | H2M | H2M | Mars Atmosphere | Characterization of airborne dust particle shape and size distribution in the Martian atmosphere |  |
| DN-047 M | 4 | H2M | H2M | Mars Surface | In situ measurements of Mars subsurface temperature and interior heat flux |  |
| DN-048 M | 5 | H2M | H2M | Mars Surface | Global assessment of Martian seismic activity |  |
| DN-049 M | 4 | H2M | H2M | Mars Surface | Mars exploration site regolith elemental and mineral composition |  |
| DN-050 M | 5 | H2M | H2M | Mars Surface | Martian dust adhesion and cohesion properties on spacecraft materials |  |
| DN-051 M | 5 | H2M | H2M | Mars Surface | Martian dust abrasive properties and mechanical wear on spacecraft materials |  |
| DN-052 M | 4 | H2M | H2M | Mars Surface | Martian dust optical and thermal properties |  |
| DN-053 M | 5 | H2M | H2M | Mars Surface | Martian airborne dust settling and deposition rates | Mars dust settling |
| DN-054 M | 5 | H2M | H2M | Mars | Surface radiation environment characterization across diverse Martian locations including Mars Orbit |  |
| DN-055 M | 4 | H2M | H2M | Mars | Impact of the Martian environment on plant, animal, and microbial growth, physiology, and reproduction. |  |
| DN-056 M | 4 | H2M | H2M | Mars | Integration of crops into the physical-chemical architecture of life support systems. |  |
| DN-057 M | 4 | H2M | H2M | Mars | Impact of the Martian environment on biological processes. |  |
| DN-058 M | 5 | H2M | H2M | Mars Surface | Characterization of airborne dust particle composition |  |
| DN-059 M | 5 | H2M | H2M | Mars Atmosphere | Transport pathways for contaminants |  |
| DN-060 M | 5 | H2M | H2M | Mars Surface | Characterization of surface biocidal effects for terrestrial life |  |

### 4.6 Full text of the data gaps in our area (20 gaps)

Text copied from [DGX26]. For the eight most relevant gaps the current state of data, the impact and the benefit are given as well.

**DN-017 L In-situ measurement of particle velocity during lunar plume-surface interaction (PSI) phenomena** (Tier 1, Phase 1; plume ejecta (P4))

- Description: "Characterize the lunar regolith ejected by rocket exhaust plumes interacting with the lunar surface at different sites and under different plume conditions (i.e. lander types). During final descent, landing, and takeoff, material may be lofted toward the landing vehicle and/or ejected away. As material leaves the influence of the exhaust plume, and given the lack of a substantial lunar atmosphere, it will travel on a trajectory dictated by those initial conditions."
- Target measurement: "Regolith particle sizes, speeds, and angles of ejection caused by rocket exhaust interacting with the lunar regolith as a function of rocket plume altitude."
- Current state of data: "Modeling reports for preliminary site comparisons have been generated using regolith data gathered during Apollo coupled with engine performance data. Plume surface interaction is a complex phenomenon, and current estimates are insufficient to accurately predict the behavior of regolith and its effects on vehicle performance. SCALPSS instrument suite successfully captured stereo imagery during Blue Ghost's final descent and soft landing. Similar imaging suites could be used to provide comparative data for different lander configurations and lunar terrain types."
- Impact if missing: "Increased uncertainty in risk to landing vehicle and surrounding assets caused by debris strike or the "sandblasting", abrasive effects of ejected material. Increased uncertainty to scientific operations near the landing site, as the probability of surface alteration caused by ejected material may not be well constrained. Inability to determine PSI effects during landing and ascent events, including vehicle and hardware lunar dust loading. Inability to predict visibility expectations for spacecraft during ascent and landing. Inability to determine effectiveness of radar and range finding hardware, particularly those used during landing and ascent events."
- Benefit: "Understanding and characterization of this will translate to vehicle hardware which is better designed to withstand the effects of PSI during ascent and landing events and mitigate the risk of damage to this hardware. Increased confidence in ejecta hazard analyses that affect the landing vehicle and nearby assets. Tighter design constraints for protection from hazards/operating conditions. Better understanding of induce landing environment to inform lunar surface science goals."

**DN-018 L In-situ measurement of landing site alteration imaging at small scale on the lunar surface** (Tier 1, Phase 1; pad erosion, damage to fixed assets (P4))

- Description: "Characterize the landing site alteration caused by rocket exhaust plumes interacting with the lunar surface at different sites and under different plume conditions (i.e. lander types). During final descent and landing, rocket exhaust may erode material which changes surface topography or alters surface properties. This has the potential to create a hazardous landing environment or affect scientific outcomes. For sustained operations, characterize the cumulative landing site alteration from repeated landings at an established pad over time including progressive erosion of prepared surfaces and ejecta damage to nearby fixed assets."
- Target measurement: "Measurement of landing site topography before, during, and after vehicle plume-surface interactions at the cm-m scale. Couple with measurements of regolith geotechnical properties and chemical contamination in the affected area. For sustained operations, measure the landing site topography and adjacent-asset condition across successive plume-surface interaction events at the cm-m scale."
- Current state of data: "Modeling reports for preliminary site comparisons have been generated using regolith data gathered during Apollo coupled with engine performance data. Plume surface interaction is a complex phenomenon, and current estimates are insufficient to accurately predict the behavior of regolith and its effects on vehicle performance. Currently available topographic data comes predominantly from LRO's LOLA instrument. Localized mosaic DEMs are available at as low as 5 m/pixel ins resolution. Higher resolution DEMs can be made using shape-from-shading (SfS, or photoclinometry) image processing, where several high-resolution NAC images taken at various times lighting conditions) are used to create higher resolution DEMs over smaller areas. The resolution of these DEMs is dependent on the resolution of the available NAC images.  Alternative solutions include cameras on landing and return vehicles, which can monitor landing site alterations induced by PSI during descent/ascent.  Orbital imagery may be able to achieve desired resolution with high performance instrumentation and appropriate orbital configuration on a new mission."
- Impact if missing: "Increased uncertainty in risk to landing vehicle caused by surface alteration. Increased uncertainty to scientific operations near the landing site if regolith alteration or contamination is not well understood. Inability to level the spacecraft properly due to lack of understanding of the terrain could lead to loss of crew, loss of vehicle and loss of mission (or combinations thereof). Inability to properly account for terrain topography in ascent and descent scenarios can potentially complicate abort response, potentially leading to loss of crew, loss of mission and loss of vehicle."
- Benefit: "Increased confidence in analyses of surface alteration during final descent and landing informs site selection, vehicle design, and operational mitigations. Informs scientific community regarding experiment placement and operations. Enhancement of vehicle preparedness for ascent and landing, increased ability of lunar rovers to traverse varied lunar terrain, determination of abort scenarios during ascent and landing. Understanding of the terrain also contributes to better response to terrain conditions through modifications to leveling hardware for lunar landers and planning for scientific and exploration campaigns."

**DN-037 L Lunar regolith micrometeoroid and ejecta shielding properties** (Tier 5, Phase 3; regolith as an ejecta shield (P4))

- Description: "Characterize how bulk lunar regolith can be used to shield elements and crew from micrometeoroids and other types of ejecta on the lunar surface. Understand the effectiveness of bulk regolith in various forms (loose, compacted, sintered, etc.) in mitigating impact of the lunar ejecta environment to surface assets."
- Target measurement: "Measure the effect of high speed particles impacting  various types of prepared regolith surfaces. Measure the size and velocity of the incoming particles and how the energy was dissipated during the impact with the prepared surface."
- Current state of data: "A variety of studies have been performed to evaluate protective measures against MMOD strikes and different materials' protective properties. However, there are limited studies that evaluate the regolith's shielding abilities. Limited laboratory experiments have been performed using lunar regolith simulant as a shield to protect against MMOD strikes. One study (Rakib, Smith and Tafsirojjaman, 2026) placed lunar regolith into protective panels (Whipple shields, multi-shock shields, FRP plates, etc.) to study the protective performance of regolith against MMOD strikes. Test panels were designed to withstand impact energy of a 2 mm diameter micrometeoroid with a density of 0.2 g/cm3 travelling at 72 km/s. This study evaluated both regolith-resin composite material (regolith used to produce a hardened polymer surface) and unconsolidated regolith. Results indicate both the regolith-hardened resin and regolith-packed panels resisted impacts from a 12 mm diameter steel projectile at velocities up to 630 m/s without perforating the rear wall. Additionally, results suggest that the inclusion of regolith infill materials within and between panels offered better penetration resistance and energy absorption capabilities. Regolith-filled panels also performed better than polyurethane foam-filled panels. However, further studies on the role of regolith compaction are needed."
- Benefit: "This data will help determine the most effective methods to protect against debris, ejecta, and micrometeoroids on the lunar surface enabling longer duration surface missions and landing in close proximity of other surface assets."

**DN-008 L Geotechnical properties of highland regolith at the lunar South Pole** (Tier 1, Phase 1; trafficability, plume erosion (P2, P4))

- Description: "Characterize the physical and mechanical properties of lunar regolith as a function of depth (min depth extent: 1 meter) to understand its properties at the South Pole. Considerations should be taken to assess variability over large- and small-scale areas, and across terrain features such as sloping crater rims and flat floors. These measurements should be taken over multiple locations at the lunar South Pole at locations representative of landing and exploration sites."
- Target measurement: "Particle size distribution (>10 μm), particle morphology and density, other geotechnical properties including but not limited to porosity, permeability, bulk density, shear strength, bearing capacity, cohesion, and friction angle, uplift and pull-out capacity of embedded anchors and footings, and stiffness and strength degradation under cyclic loading. "Fine fraction"  of the regolith with particle size distribution (particles < ~50 μm). Measure variation with depth up to ~3 m with vertical resolution of 10 cm. Small-scale horizontal resolution (within a site) of 50 cm. Large-scale resolution (across sites) of 50 m."
- Current state of data: "Geotechnical property values in M2M Design Specification for Natural Environments (DSNE) rely on historical archive of  equatorially-based Apollo results and estimates from analyses of orbital imagery or modelling. Variance in these values spatially, with terrain type, and with depth is not well constrained."
- Impact if missing: "Limitations in in-situ regolith sampling and characterization increase uncertainty regarding interactions with the lunar surface, such as with analyses for interactions between footpads and regolith, rocket engine blast effects (erosion and ejection of material), rover wheel slip ratio and sinkage, etc. Limited datasets of lunar samples result in uncertainty about the stability and behavior of the lunar surface. This is particularly true for the South Pole, as no samples from this region have been returned and properties may differ from previous equatorial mission sites (i.e., particle size, porosity). Insufficient characterization of regolith geotechnical properties can potentially lead to instability of spacecraft on the lunar surface and lack of soil integrity. Large telescopes need stability over wide temperature swings and seismic activity."
- Benefit: "Increased confidence/decreased uncertainty in landing, plume-surface interaction, and trafficability analyses, which may increase flexibility/allow more areas and terrain to be considered for mission operations. For example, better constraints on slope stability could arise from regolith strength measurements. Data can be used to predict structural behavior of lunar vehicles and structures as the architecture evolves, such as weathering effects on materials from long duration operations. The geotechnical stability of landing vehicles can be better estimated/calculated, which will inform assessments regarding the structural integrity and capacity of lunar regolith when vehicles have landed on the lunar surface. Stable telescopes are needed to observe the Earth."

**DN-019 L In-situ measurement of lunar regolith (dust) particle flux and charge** (Tier 2, Phase 2; dust flux, incl. during landings (P2, P4))

- Description: "Measure the electric charge and flux of regolith (dust) particles impacting spacecraft surfaces in the lunar South Pole region. Measurements over long durations and during dynamic events, such as PSI, are needed to characterize the variability of lunar dust accumulation and electrostatic charging on vehicles and assets, including EVA suits. For sustained assets, measure the electric charge and flux of impacting dust particles and the cumulative deposition on operational fixed surfaces such as arrays, radiators and seals under repeated activity."
- Target measurement: "Measure electric charge of individual regolith particles upon impact and the flux of dust particles over time with a temporal resolution sufficient to capture transient events such as PSI. Measure dust accumulation rate as mass per area over time on operational surfaces over multi-year durations."
- Current state of data: "Current estimates are from modeling, ground testing, and limited in-situ surface measurements with temporal and spatial limitations."
- Impact if missing: "The absence of in-situ measurements introduces uncertainty in predicting dust accumulation and its effects on spacecraft systems, including its contribution to spacecraft charging and electrostatic discharge. This uncertainty limits the effectiveness of dust mitigation strategies and increases the risk to crewed and robotic assets operating in dusty environments."
- Benefit: "Measurements enable the development and validation of models for dust charging, transport, and surface accumulation. These models will inform the design of spacecraft materials and systems that are more resilient to dust-related effects. Additionally, the data will support the refinement of operational procedures and risk assessments for surface missions, enhancing mission safety and longevity."

**DN-004 L Collection of repeat imagery over lunar surface exploration sites to monitor impacts of human exploration** (Tier 1, Phase 1; monitoring of traverses and landers (P2))

- Description: "Capture optical imagery of Artemis missions in progress on the surface of the lunar South Pole. This imagery should be capable of monitoring surface elements and mission activities. Image resolution should be sufficient to determine the status of landed elements and observe how human activities alter the natural lunar surface environment."
- Target measurement: "Capability to quickly capture, produce, and provide optical images of specific locations on the lunar surface with a resolution of <1 m/pixel (<0.5 m/pixel preferred) sufficient to determine the status of surface elements and characterize the disruption to the natural environment caused by landers and surface traverses."
- Current state of data: "No existing available data as the missions are not in operation yet. However, LRO may be able to capture optical imagery of the Artemis missions with sufficient resolution to monitor large scale surface elements and mission activities at a regular cadence. While NASA has past orbital assets that have collected imagery of the lunar surface (e.g., Clementine, Lunar Orbiters 1-5), the resolution of those images is far less than that of LRO (~30 m/pixel for Clementine and ~60 m/pixel for Lunar Orbiter). Currently, NASA has the ShadowCam instrument on the Korean Pathfinder Lunar Orbiter (KPLO) which can take high resolution images of the poles, as high as 1.7 m/pixel; however, this is only in low light location and thus would not provide optimal imagery of a lander or surface operations in illuminated lunar regions."
- Impact if missing: "Imagery is required to demonstrate a successful landing. Without timely imagery of <1 m/pixel resolution, there may be difficulty locating a lost asset or determining a cause of failure. Potential inability to image the active landing site in a contingency scenario. Lack of timely orbital imagery of Artemis missions may have national posture implications."
- Benefit: "Increased understanding and situational awareness of in-mission risk and status of elements for subsequent operations. Increased understanding of anthropogenic impacts/disruptions on lunar environments, allowing for informed considerations on site preservation. Orbital imagery during the mission provides additional situational awareness and enables contingency capability in off-nominal scenarios. Timely and repeated orbital imagery enables contingency analysis, locating lost or non-communicating assets and determination of position and orientation, evidence of soft landing, and the capability to evaluate how exploration activities alter the lunar surface."

**DN-002 L Comprehensive, high-fidelity digital elevation map (DEM) coverage of lunar South Pole exploration zones and sites** (Tier 2, Phase 2; terrain model (P4, P2))

- Description: "Provide complete, higher resolution ( <1 m/pixel, <0.1 vertical error) DEM coverage of lunar South Pole regions (84°S-90°S), with sufficient spatial and temporal resolution to support hazard avoidance, illumination modeling, landing ellipse definition, traverse planning, and location selection for line-of-sight (LOS) systems such as antennas."
- Target measurement: "The topographic products should be gridded at < 1 m/pixel with less than 0.1 m relative height error for accurate slope calculation."

**DN-001 L Sustained, site-specific sub-meter scale imaging of lunar South Pole exploration zones and sites** (Tier 2, Phase 2; maps (P3, P4))

- Description: "Produce optical maps or a set of optical images of the lunar South Pole region that can be used to identify surface features, obstacles, and hazards across all Artemis landing regions and Moon Base destinations. These maps and images should be capable of supporting landing site/ellipse design, element placement, and surface traverse planning. Multiple images of the same site should be captured at varying lighting conditions and be higher resolution than currently available."
- Target measurement: "Ensure sustained availability of high spatial resolution ( <0.5 m/pixel preferred) optical imaging with a nadir view angle of lunar South Pole exploration regions. Additionally, the system should have sufficiently high temporal resolution to collect imagery under varying lighting conditions enabling hazard avoidance, precision landing, and traverse planning. Images should be taken in at least 1-week intervals (every 48 hours preferred) over the course of an entire year."

**DN-014 L High resolution lunar rock size distribution and morphology at the lunar South Pole** (Tier 2, Phase 2; rock hazards on routes and pads (P2, P4))

- Description: "Constrain the size-frequency distribution and shape of lunar rocks/regolith that exist below the resolution of existing imagery (sub-meter scale) at the South Pole to better understand the lunar surface environment as it pertains to lunar surface activities. Activities could include survey instruments/cameras of surrounding terrain to capture areal rock distributions as well as sampling instruments of the regolith. Deep drilling on the Moon as a testbed for future Mars activities also requires this data."
- Target measurement: "Measurements of particle sizes and frequencies from length scales > 10 μm to 1 m not via discrete bins or sieve sizes, but measurements capable of detecting all unique sizes, shapes, and aspect ratios in this range. Understand how these distributions change with depth/spatially."

**DN-005 L Optical images from the lunar surface at the lunar South Pole** (Tier 2, Phase 2; lighting for traverses (P2))

- Description: "Take a series of panoramic images from the surface of the lunar South Pole at potential Artemis landing regions to determine real lighting conditions. Images should be coupled with accurate positional data in order to compare with expected illumination conditions based on orbital data and enable in-situ surface feature information for traverse planning, hazard identification and illumination impact predictions."
- Target measurement: "Take a number of images sufficient to ascertain surface lighting conditions/levels at different locations and times at the lunar South Pole. High-resolution images should cover 360 degrees and overlap to enable 3D object information to be obtained.  Need at all relevant locations, possibly many for mobility assets."

**DN-031 L Local-scale illumination modeling at candidate exploration zones** (Tier 3, Phase 1; illumination maps (P1, P2))

- Description: "Produce illumination products  at local and regional scales of the lunar South Pole region that shows areas of full sunlight, full shadow, and passing shadow due to known terrain features across all Artemis landing regions."
- Target measurement: "Illumination products should be generated at both local (≤5 m/pixel) and regional (≤50–100 m/pixel) spatial scales and span mission relevant temporal windows.  Products should classify illumination conditions, including continuous sunlight and full shadow.  Derived metrics should include percent illumination over mission surface durations, maximum continuous darkness intervals, and solar visibility constraints. Final outputs must be delivered in standard geospatial formats in alignment with Artemis Geospatial Data Team standards and be directly usable within site selection, site availability and other mission planning frameworks."

**DN-030 L Lunar South Pole trajectory path visualization and contextual data** (Tier 2, Phase 1; shared geospatial formats (P3))

- Description: "Develop capabilities to visualize and analyze spacecraft trajectory paths over the lunar South Pole using integrated lunar mosaics, landmark reference locations, and standardize coordinate frameworks. Tools should be able to ingest common geospatial data formats."
- Target measurement: "Developed capabilities should enable direct ingestion and visualization of trajectory data in standard geospatial formats without requiring extensive pre-processing.  The system should support interactive analysis, including time sensitive trajectory playback and overlay with terrain, slope, illumination, and hazard layers. Additionally, tools should enable computation and export of derived metrics such as ground track intersections with regions of interest,  altitude or look angle relative to terrain. Outputs should be compatible with mission analysis workflows and support interoperability with standard trajectory and ephemeris data products as requested by stakeholders."

**DN-034 L Lunar surface effects on communication signals** (Tier 2, Phase 2; radio propagation (P3))

- Description: "Characterize how radio-frequencies and other communication signals reflect off of and are absorbed by lunar surface features when aimed near the horizon. This includes measuring signal interference caused by the charged particle environment, shadowing, signals from other surface elements, etc."
- Target measurement: "Measure the energy reflected and absorbed by the lunar surface from communication signals, including radio-frequency. Measure signals interference between surface elements, including signal attenuation, phase, reflection, refraction, etc."
- Current state of data: "Lunar terrain has a significant effect on the propagation of communications signals. Terrain geometry, antenna location, and lunar surface material are important factors in determining the propagation characteristics of the lunar wireless communication systems (Hwu et al., 2008, NASA white paper). The cratered terrain of the lunar surface can cause signal drop due to shadowing as well as signal delay, limiting the maximum data rate that can be achieved in the lunar environment. The lunar surface can cause antenna pattern distortion, higher propagation loss, and lower signal strength compared to free space. Raising antenna heights can help mitigate the impacts of the lunar surface on communications transmission. It is difficult to simulate these environmental conditions on Earth due to the presence of vegetation and foliage."
- Impact if missing: "Without characterization of how the lunar surface interferes with and propagates communication signals, there will be uncertainty regarding potential loss of communication between surface assets and/or navigation capability loss."
- Benefit: "Increased understanding of how the lunar surface environment affects communication signals will inform site planning and development of surface assets, including communications beacons/towers."

**DN-015 L Flux and size measurements of lunar meteoroid ejecta** (Tier 3, Phase 2; natural ejecta (background to P4))

- Description: "Measure the mass and velocity range of particles ejected via impact processes from primary meteoroids and the primary micrometeoroid flux and size distribution at the surface over a long period of time on the lunar surface. Continuous measurements should be taken at the lunar South Pole to evaluate the risk these particles pose to human exploration activities."
- Target measurement: "Measure ejecta particle speed (from 0.1-4.8 km/s), mass (10-6 - 102 g), direction, and frequency over multi-year baselines."

**DN-039 L Regolith tribology on common space materials** (Tier 3, Phase 3; wheel and mechanism wear (P2))

- Description: "Characterize tribological properties of lunar regolith and measure abrasive wear on engineering materials from repeated operational interactions. Includes wear from wheeled/tracked mobility systems, excavation tools, and ISRU processing equipment. Quantify how regolith properties (particle size, angularity, mineral composition, compaction) correlate with wear rates under realistic operational conditions. Distinguish between pristine and disturbed regolith effects."
- Target measurement: "Measure angle of repose, friction angle, and abrasiveness as a function of regolith type, compaction, and location. Measure wear rates on engineering materials (metals, composites, elastomers, coatings) through rolling contact (wheels/treads), sliding contact (excavation blades), and grinding/processing contact (ISRU equipment). Correlate wear with regolith particle size distribution, angularity, morphology, mineral composition, hardness, bulk density, and compaction state. Test at operational speeds and contact pressures. Compare pristine vs. disturbed regolith. Measure regolith property changes with repeated disturbance. Vertical resolution to 50 cm depth, horizontal spacing 10-50 m."

**DN-024 M In situ measurement of particle velocity during Martian plume surface interaction (PSI) phenomena** (Tier 5, H2M; Mars plume ejecta)

- Description: "Characterize Martian regolith ejected by rocket exhaust plumes interacting with the surface. During final descent and landing, material may be lofted toward the landing vehicle and/or ejected away. As material leaves the influence of the exhaust plume, it will travel on a trajectory dictated by those initial conditions and interactions with the Martian atmosphere."
- Target measurement: "Regolith particle sizes, speeds, and angles of ejection caused by rocket exhaust interacting with the Martian regolith. Local atmospheric density during plume surface interaction."
- Current state of data: "Exhaust plume captured by engineering cameras aboard MSL and Mars2020 Sky Crane. Potentially able to estimate particle velocity from videos of descent but would not be able to characterize full descent profile of a human class lander."
- Impact if missing: "Increased uncertainty in risk to landing vehicle and surrounding assets caused by debris strike or the "sandblasting", abrasive effects of ejected material. Increased uncertainty to scientific operations near the landing site, as the probability of surface alteration caused by ejected material may not be well constrained."
- Benefit: "Increased confidence in ejecta hazard analyses that affect the landing vehicle and nearby assets. Tighter design constraints for protection from hazards/operating conditions. Better understanding of induced landing environment to inform Mars surface science goals."

**DN-025 M In situ measurement of landing site alteration imaging at small scale on Mars** (Tier 5, H2M; Mars pad erosion)

- Description: "Measure landing site alteration caused by rocket exhaust plumes interacting with the Martian surface. During final descent and landing, rocket exhaust may erode material which changes surface topography or alters surface properties. This has the potential to create a hazardous landing environment or affect scientific outcomes."
- Target measurement: "Measurement of landing site topography before, during, and after vehicle plume-surface interactions at cm scale or better. Measurement of regolith geotechnical properties in the affected area. Measurement of chemical contamination of the area affected by the exhaust plume."

**DN-043 M Terrain maps for positioning, landing, and navigation on Mars** (Tier 4, H2M; Mars maps)

- Description: "Produce high resolution terrain maps at local scale for sites of interest for human exploration that can be integrated into positioning, landing, and navigation tools to be used during flight. Show how terrain features change the illumination conditions on the surface (shadows) at different times of day and how terrain features may change over time due to natural processes, such as weathering."
- Target measurement: "Products should predict how the surface will appear during a mission, including shadowing patterns at different times of day and how terrain features may have changed due to weathering effects, from various angles such as descent and from the surface."

**DN-020 M Geotechnical properties of Mars regolith, rocks, and bedrock at diverse geographic locations** (Tier 4, H2M; Mars trafficability)

- Description: "Characterize physical and mechanical properties of Martian regolith as a function of depth to understand regolith properties and their variability across distinct regions. Considerations should be taken to assess variability over large- and small-scale areas, and across terrain features such as sloping crater rims and flat floors. Characterize the rock and bedrock physical and mechanical properties, stratification, fracturing, seismic response, and suitability for landing across distinct regions. Needed for deep drilling on Mars."
- Target measurement: "Particle and rock size distribution, particle morphology and density, bulk rock density, bedrock spatial fracture frequency, size, and depth, other geotechnical properties including but not limited to porosity, permeability, bulk and layer density, shear strength, shear modulus, shear wave velocity, bearing capacity, cohesion, and friction angle. "Fine fraction" of the regolith with particle size distribution (particles < ~50 μm). Measure variation with depth up to ~3 m, with vertical resolution of 10 cm. Small-scale horizontal resolution (within a site) of 50 cm. Large-scale resolution (across sites) of 50 m. These properties may differ from location to location."

**DN-022 M Localized and predictive Mars surface weather characterization** (Tier 5, H2M; Mars weather (traffic rules))

- Description: "Refine site-specific understanding and models of atmospheric pressure, density, winds, and dust/aerosol loading at the Martian surface, including diurnal and seasonal variability, to reduce uncertainty, plume-surface interaction, and operations planning. Understand how dust storms change as a function of distance traveled and transport lofted particles across the surface."
- Target measurement: "Measurement of atmospheric pressure, wind velocity, temperature, and atmospheric composition at low altitudes (<~15 km) above diverse surface sites on Mars. Measure dust storm properties from multiple surface sites including: dust particle concentration (particles/m³) as a function of height above surface, particle size distribution of suspended dust, horizontal and vertical transport velocities of dust particles, frequency and spatial extent of dust lofting events, and density and height of suspended dust layers during storms and dust devil events."

---

## 5. Mars: what bears on surface traffic rules, delay, autonomy and plume

Sources: the nine Mars white papers of section 2.1, [MCD23] (read in note 02), the Humans to Mars segment of the ADD (Rev C pp.37-39), the Mars function list (pp.135-148), the Mars technology gaps (0102, 0104, 0802, 0803, 1102 and the shared ones) and the Mars data gaps (DN-020 to DN-025 and DN-043 to DN-060 in the CY26 list).

### 5.1 State of the Mars architecture

- Nothing is allocated. "Mapping of elements to use cases and functions for the Humans to Mars segment is forward work." ([ADD-C] p.38). "The functional mapping for this segment remains forward work." (p.39). Reference missions are also "future work" (p.38). There are 148 Mars use cases and 263 Mars functions (my count from the lists on pp.127-148), none mapped to an element.
- Decisions made so far ([ADD-C] pp.192-193): fission as the primary surface power (MD-07; [MSP24]). Crew: "The Moon to Mars Architecture's initial Humans to Mars segment will target no fewer than four (4) crew to the surface, with consideration for no fewer than six (6) crew to enhance mission capability and/or provide risk reduction." (MD-05, p.193). Target state (MD-02): single-mission scenarios were removed, leaving "multiple short-duration missions that return to the same site, multiple long-duration missions that return to the same site, and multiple short-duration missions to different sites" (p.193). A loss-of-crew risk method (MD-04, p.193). The 2026 workshop adds that crews of "2 or 3 crew are technically feasible but not recommended due higher risk, especially for extravehicular activity operations" and that "Every crew will need adequate Earth-independent systems, robotic capabilities, and concepts of operations to account for communications delays preventing real time support from Earth." ([WS26] p.34).
- Open: MD-12 "Maximum Allowable Crewed Communications Disruption", "Surface PNT Strategy", "Crew Communications Architecture", "Minimum Sustained Communications Capability", "Priorities for Crew vs. Robotic Tasks Strategy" (named in the traceability column of technology gaps 0102, 0104, 1002 and 1003, [TGX25]; the task list is on [ADD-C] pp.194-198).

### 5.2 Delay and loss of contact

| Fact | Quote | Source |
|---|---|---|
| One-way delay | "a one-way communication delay of up to 22 minutes" | [HHP23] p.2 |
| One-way delay, blackout | 21 to 23 minutes; blackouts of about 13 to 21 days | [MCD23], note 02 section 1 |
| Station monitoring delay today | "ISS crew largely relies on ground support for remote monitoring with max ~8-second time delay." | [TGX25] gap 1002; [ADD-C] p.248 |
| Earth-independent navigation is a gap | "There are challenges that prevent reliable surface positioning, navigation, and timing such as communication delays, disruptions, and blackout periods. To mitigate, there should be Earth-independent solutions available that can provide high-availability surface positioning, navigation, and timing for deep space surface missions." | gap 0104 (rank 48), [ADD-C] p.207 |
| Timing state of the art | "the current state of the art is the Deep Space Atomic Clock (DSAC-1), which conducted its first mission in 2019" | gap 0104, p.207 |
| Links that survive terrain | "Enable reliable uplink and downlink solutions that prevent or mitigate data disruptions (e.g., terrain blockages, momentary loss of surface or relay coverage)." | gap 0102 (rank 51), [ADD-C] p.205 |
| Safing without Earth | "Safe, reliable, autonomous control of systems; autonomous detection and diagnosis of off-nominal conditions and events; automated control and safing sequences." For Mars "increased autonomy, reliability, and communication delays compared to the lunar performance target." | gap 1003 (rank 18), [ADD-C] p.249 |
| Monitoring through blackouts | "Enable autonomous monitoring of systems and crew that support human exploration, progressing toward Mars-distance communication delays and blackouts." | gap 1002 (rank 34), [ADD-C] p.248 |

What this means for rules: on Mars a rule that needs an answer from Earth inside a manoeuvre cannot exist. Every right-of-way, closure and lost-link rule has to be decidable by the vehicles on the spot, with Earth told afterwards. NASA has not written such rules; it has only written the gaps.

### 5.3 Autonomy: Mars has a function the Moon list lacks

The Mars function list contains functions with no lunar counterpart ([ADD-C], my comparison of the two lists):

- FN-A-401 M: "Execute higher-level commands and make in-situ decisions autonomously for assets on the Martian surface (demonstration)" (p.144). The lunar list has "Command and control asset(s) from Earth on the lunar surface during uncrewed periods" (FN-A-401 L) and no function for on-board decision making.
- FN-C-303 M: "Command and control assets on the Martian surface from a remote location (e.g., Earth- based facilities, other Mars surface locations)" (p.141). Control from another place on the same surface is named for Mars only.
- FN-C-201 M: "Provide coordinated position, navigation, and timing services on the Martian surface" (p.141).
- FN-A-201 M and FN-A-202 M: control of robotic assets from a remote location and "by crew on the Martian surface (demonstration)" (p.144).
- FN-A-128 M to FN-A-130 M: "Use robotic systems to move logistics and/or cargo into habitable elements on the Martian surface", "organize logistics and waste/trash", "manage waste/trash and housekeeping" (p.143). The same tasks on the Moon are still unallocated transfer functions (FN-L-203 L, FN-L-205 L, FN-L-301 L).
- FN-A-301 M: "Provide safety features on robotic and/or autonomous asset(s) operating near crew" (p.144), the twin of FN-A-302 L.
- Use cases: UC-A-403 M "Demonstration of autonomous operation of assets on Mars surface with reduced commands from crew or Earth-based systems" (p.132); UC-H-205 M "Operation of exploration asset(s) when uncrewed on Mars surface" (p.130).

The white papers agree: systems must "operate themselves with little Earth intervention ... in the total absence of crew" ([MF22] p.2); power systems "must be deployed, checked out, activated, and maintained without human intervention or assistance" ([MSPG23] p.3); propellant must be moved and loaded autonomously ([MAP24] pp.2-3).

### 5.4 Surface logistics on Mars

- Cargo goes first and waits. "surface mission cargo—most importantly a Mars Ascent Vehicle—will be pre-deployed prior to crew arrival" ([MT22] p.4). Windows are 26 months apart ([MAP24] p.3; [MSPG23] p.3), so anything forgotten waits two years.
- The dominant haul is propellant between landers: "transferring Earth-origin propellant that was delivered on a separate lander or manufacturing propellant from Mars resources" ([MSPG23] p.3); "Additional power will be needed to transport propellants between landers." (p.3).
- Landing error sets the haul. "the crew could land farther away from the pre-deployed power source than planned" ([MSPG23] p.3). State of the art: "Perseverance had a landing ellipse of 7.7 km x 6.6 km"; target "Landing accuracy on order of 100 m. Detect and avoid obstacles on order of 1 m in diameter/depth." (gap 1102, rank 37, [ADD-C] p.253).
- Functions that carry the logistics: FN-M-403 M "Unload asset(s) on the Martian surface", FN-M-401 M "Deploy robotic assets into operational configuration on the Martian surface", FN-M-502 M to FN-M-505 M reposition samples (p.140).
- No Mars mass-per-year figure for surface cargo is printed in any paper read. The surface reference used for transport sizing is "two crew to the surface for 30 days" ([MT22] p.4).

### 5.5 Plume and dust on Mars

- Distance: "sufficient separation distance (currently estimated at about 1 kilometer)" ([MSPG23] p.3).
- Shield or separate: "Power systems must be shielded or separated from debris ejected by arriving or departing vehicles." ([MSP24] p.2).
- Worse than the Moon near the ground, different far away: plume-surface interaction is "a known challenge for lunar landings that is exacerbated by the Martian atmosphere" ([MSP24] p.2); "plume-surface interactions can loft dust that can cover solar panels a significant distance from a landing site" (p.2); "Martian wind can spread plume materials outside expected range and potentially contaminating science sites and impacting nearby exploration assets." ([ADD-C] p.286, the Mars weather data gap, DN-003 M in Rev C and DN-022 M in the CY26 list).
- Data gaps: DN-024 M particle velocity during Martian plume-surface interaction, target "Regolith particle sizes, speeds, and angles of ejection ... Local atmospheric density during plume surface interaction."; DN-025 M landing site alteration, state of data "Flight reconstructions of erosion caused by InSight and Mars Phoenix." Both Tier 5 ([DGX26]). In Rev C they were numbered DN-005 M and DN-006 M ([ADD-C] pp.288-289).
- Technology: child gap "1102-02: Characterization and mitigation of plume surface interaction on Mars surface" ([TGX25]; [ADD-C] p.253).
- Dust as a standing hazard: gap 0802 "Mars Dust-Tolerant Systems and Dust Mitigation" (rank 35, [ADD-C] p.237), with child gap "0802-02: Mitigation of Mars dust transfer between surface vehicles/elements"; seven of the Mars data gaps in the CY26 list concern dust (DN-045, DN-046, DN-050, DN-051, DN-052, DN-053, DN-058).
- Keep-out for other reasons: planetary-protection zones closed to crew and open to clean robots ([PP25] p.4); possible "regions with special planetary restrictions" around drilling or a reactor (p.4).

### 5.6 What transfers to a Mars rule set, and what does not

Transfers from the Moon: one kilometre as the printed default separation; landing-day closures; pre-positioning by robots before any crew; lost-link behaviour decided on board; vehicle-class zone permissions; a rescue traverse as the top priority class ([MMA23] p.1: a crew that aborts to the surface may be "stranded, far away from assets").

Does not transfer: the vacuum ballistic ejecta model of P4 (air drag and wind act on Mars; NASA says Mars needs "Marsspecific modeling and ground testing", [EDL24] p.4); the landing position error (kilometres today against 50 to 100 m on the Moon); the Earth-in-the-loop fallback (14 s on the Moon, up to 22 minutes one way on Mars); solar-driven schedules (a 25-hour day with months-long storms, not a polar lighting map).

---

## 6. What this adds for LunarHaul beyond note 02

### 6.1 New numbers to adopt

Every value is quoted with document and page. None of these is in note 02.

| Parameter | Value | Quote | Source |
|---|---|---|---|
| LTV uncrewed cargo, two modes | 800 kg at full performance, 1,600 kg at reduced performance | "Lunar Terrain Vehicle (uncrewed capability) 800 kg (full performance) 1600 kg (reduced performance)" | [WS25-LM] p.5 |
| Minimum move to leave a lander's shadow | more than 50 m | "Min relocation distance to avoid lander shadows >50m" | [WS25-LM] p.7 |
| Minimum move to leave the blast range | more than 1,000 m | "Min relocation distance to avoid lander blast ejecta >1,000m" | [WS25-LM] p.7 |
| Move to the aggregation site | up to 5,000 m | "Relocation from potential lander sites to optimal/aggregate surface locations up to 5,000m" | [WS25-LM] p.7 |
| Road length NASA draws for the LTV | about 4 km | "LTV Standard Road Traversal map (~4km)" (caption of a map I did not render) | [WS25-LM] p.7 |
| Multi-region travel | hundreds to thousands of km | "Attempting multi-region mobility would require a capability of hundreds to thousands of kilometers" | [WS25-LM] p.7 |
| Mobility ceiling today | 1,600 kg | "capabilities are not available for cargo or assets greater than 1,600 kg; No mobility assets exist that can relocate large elements (e.g., initial surface habitat)" | [WS25-LM] p.5 |
| Landing accuracy target, lunar | 50 m; position confirmed within 25 m in under 10 minutes | "50m landing accuracy for FE segment with <10 minute initialization time to confirm position within 25m" | gap 1101, [ADD-C] p.252 |
| Shadow survival target | 350 hours, several times a year, for 10 years | "Survive continuous shadow for 350 hours or more several times a year for 10 years." | gap 0301 (rank 3), [ADD-C] p.210 |
| Coldest operating place for robots | about 20 to 30 K | "Enable robotic operations in PSRs with minimum temperatures of ~20–30 K for a maximum duration of [TBR] hours." | gap 0804, [ADD-C] p.239 |
| Short-range surface radio | hundreds of metres (Wi-Fi) | "the range limitations of Wi-Fi (100's of meters) and the UHF communications system" | [ICSIS-B] PDF p.110 (printed 3-83) |
| Long-range surface radio | about 10 km (3GPP), with positioning between towers | "the architecture can now support surface communication with a range of roughly 10 km, and 3GPP-based PNT when triangulation among 3GPP towers is available" | [ICSIS-B] PDF p.111 (3-84) |
| Distress beacon range on the surface | 2.5 km, 406.0 to 406.1 MHz | "Localized (within 2.5 km) surface receivers will detect and decode distress messages" | [ICSIS-B] PDF p.113 (3-86) |
| Wi-Fi security floor | WPA2 | "WPA2 is the minimum security level that is acceptable for the Wi-Fi links." | [ICSIS-B] PDF p.83 |
| Crew landing rhythm | 6.5 days | "roughly 6.5 day orbit period" | [NRHO22] p.2 |
| Relay coverage via the orbital station | over 85 percent | "with over 85% coverage from assets on the surface back to earth" | [GW22] p.3 |
| Terrain model NASA wants | under 1 m per pixel, under 0.1 m height error, 84°S to 90°S | "gridded at < 1 m/pixel with less than 0.1 m relative height error" | DN-002 L, [DGX26] |
| Illumination maps NASA wants | 5 m per pixel or better locally | "local (≤5 m/pixel) and regional (≤50–100 m/pixel) spatial scales" | DN-031 L, [DGX26] |
| Ground strength sampling | 50 cm within a site, 50 m across sites, to about 3 m depth | "Small-scale horizontal resolution (within a site) of 50 cm. Large-scale resolution (across sites) of 50 m." | DN-008 L, [DGX26] |
| Monitoring images of traverses | under 1 m per pixel | "<1 m/pixel (<0.5 m/pixel preferred) sufficient to determine the status of surface elements and characterize the disruption to the natural environment caused by landers and surface traverses" | DN-004 L, [DGX26] |
| Natural ejecta speeds (meteoroid impacts) | 0.1 to 4.8 km/s | "Measure ejecta particle speed (from 0.1-4.8 km/s)" | DN-015 L, [DGX26] |
| Relocatable power unit as a haul job | 2 to 4 t, 10 kW | "Power generation and/or storage of 10kW"; "Estimate 2-4 ton relocatable systems" | [WS25-FE] p.3 |
| Regolith moving, state of the art | 10 t in 14 days | "to excavate 10 metric tons of lunar regolith over 14 days" | gap 0605, [ADD-C] p.232 |
| Monitoring delay on the space station today | about 8 s | "remote monitoring with max ~8-second time delay" | gap 1002, [ADD-C] p.248 |
| Mars separation, lander to other hardware | about 1 km | "sufficient separation distance (currently estimated at about 1 kilometer)" | [MSPG23] p.3 |
| Mars landing accuracy | ellipse 7.7 km by 6.6 km today; about 100 m wanted; obstacles of about 1 m | "Perseverance had a landing ellipse of 7.7 km x 6.6 km"; "Landing accuracy on order of 100 m." | gap 1102, [ADD-C] p.253 |
| Mars one-way delay | up to 22 minutes | "a one-way communication delay of up to 22 minutes" | [HHP23] p.2 |
| Mars launch windows | 26 months | "roughly 26 months" | [MAP24] p.3 |
| Mars surface crew | no fewer than 4 | "no fewer than four (4) crew to the surface" | [ADD-C] p.193 |
| Mars landed mass per lander | over 20 t | "over 20 metric tons" | [EDL24] p.4 |

### 6.2 Gaps NASA ranks that our four papers answer

| NASA item | Rank or tier | What NASA asks | Our paper |
|---|---|---|---|
| 0806 Payload Offloading, Handling, and Manipulation | 7 of 57 | robots, not crew, move payloads off landers | P1 (who does the job and when); hardware is not ours |
| 0701 Packing, Transport, and Use of Conditioned Supplies; child 0701-03 "Uncrewed robotic logistics management" | 23 | automated tracking and handling of supplies | P1 |
| 0808 Relocation of Large Assets | 25 | moving assets over 6 t | P1 job class; P2 route closure for an oversize load |
| 0807 Docking and Berthing between Surface Elements | 15 | mating in dust | P1 hand-off step (timing only) |
| FE high-priority gaps "High-Capacity Mobility at Lunar South Pole" and "Logistics Delivery and Mgmt Systems" ([WS25-FE] p.4) | "High Priority Gaps" | "2-3 Major Elements"; "1 major/1 minor both with repeat production" | P1 (how many haulers, H21) |
| FN-M-402 L unload 1000s of kg; FN-L-203 L, FN-L-205 L water and gas transfer | unallocated | no element | P1 treats these as jobs any provider could take |
| RT-9 text: NASA "might operate and then provide additional available capacity to commercial partners" ([ADD-C] p.103) | tenet | sharing spare capacity | P1 is a mechanism for exactly that |
| 0805 Autonomous Surface Mobility and Navigation | 8 | driving without Earth in the loop | P2 (rules that need no Earth answer), P3 (shared position and hazards) |
| 1005 Safe Human-Robot Interaction and Teaming; child 1005-03 "In-situ command and control of multiple robotic assets" | 28 | safe robots near crew, several robots at once | P2 (speed and distance rules near crew) |
| 0801 Lunar Dust; child 0801-02 "Mitigation of lunar dust transfer between surface vehicles/elements" | 1 | dust | P2 only at the level of where vehicles drive and park |
| UC-U-803 L, UC-U-804 L (path erosion, dust lofting, spread of dust) | no function | nothing decomposed | P2 road rules; a dust or road-wear cost is listed in our plan as open |
| Artemis Accords "deconfliction of activities" ([RE24] p.3); "influence the rules of the road" ([SOD23] PDF p.41) | principle | norms for operations | P2 |
| 0103 High-bandwidth Surface-to-Surface Communications; child 0103-03 | 5 | 25 to 50 Mbps within 10 km, propagation | P3 runs on top of this; DN-034 is the propagation gap |
| 0101 Positioning, Navigation, and Timing; child 0101-02 timing | 20 | 10 m, 3 sigma; stable time | P3 (position and time messages, error budgets) |
| FN-C-205 L lunar time scale | unallocated (HLR) | no element | P3 time message |
| FN-A-301 L monitor robot health | unallocated | no element | P3 status message |
| 1003 Fault Diagnosis and Response; 1002 Autonomous Monitoring | 18, 34 | "automated control and safing sequences" | P3 lost-link behaviour, P2 |
| DN-030 L trajectory and context data in "standard geospatial formats" | Tier 2, Phase 1 | shared formats | P3 map message |
| 1101 Lunar Precision Landing; child 1101-02 "Characterization and mitigation of plume surface interaction on lunar surface" | 27 | land "in close proximity to other surface elements" | P4 |
| DN-017 L, DN-018 L | Tier 1, Phase 1 | ejecta sizes, speeds, angles; pad erosion; "ejecta damage to nearby fixed assets" | P4 takes these as swept inputs and says so |
| DN-037 L regolith as an ejecta shield | Tier 5, Phase 3 | "landing in close proximity of other surface assets" | P4 (natural shield now, built shield later) |
| 0504, 0505 construction (walls, pads) | 30, 29 | "walls/barriers (e.g., PSI ejecta mitigation ..." | P4 gives the siting that a wall or pad would start from |
| UC-U-802 L reduction of blast ejecta | no function | nothing decomposed | P4 |

### 6.3 Gaps we do not address but could

1. **Distress relay by rovers.** NASA's communications standard defines a surface distress service: "an element in distress (such as an individual EVA crew member or damaged human surface mobility platform) will transmit dedicated distress messages on the 406.0-406.1 MHz frequency band"; "Example lunar surface rescue elements include lunar surface rovers with compatible 406 MHz receiver equipment" ([ICSIS-B] PDF p.113). P3 has no distress-relay message and P2 has no rescue priority class. Both are small additions and tie our work to an adopted NASA standard.
2. **Landing dispersion in pad siting.** NASA's target is 50 m landing accuracy (gap 1101). P4's exposure map is computed from a pad point. It should be computed over a 50 m landing circle (and 100 m as today's figure, note 02), or a "shadowed" site may be exposed when the lander lands off-centre. This is a missing parameter in PLAN section 3 part 1.
3. **Cumulative damage and dust from repeated landings.** DN-018 and DN-019 now ask about "repeated landings at an established pad" and "cumulative deposition on operational fixed surfaces such as arrays, radiators and seals under repeated activity". An exposure index summed over NASA's 21 to 28 landings per phase is a direct output of P4's map and is not in the plan.
4. **Energy sharing between vehicles.** FN-P-305 L "Provide bi-directional power exchange capability" is mapped to the LTV and the Pressurized Rover; gap 0903 covers power between elements. A vehicle that can give charge to another changes dispatch (P1) and stranding (H22). Not modelled.
5. **Shadow survival as a dispatch limit.** Target 350 hours (gap 0301). H22 uses a shadow limit per vehicle; 350 h is NASA's stated goal and should be one of the swept values beside the LTV's 150 h.
6. **Temperature classes of cargo.** Seven sample functions (FN-M-504 L to FN-M-510 L) and gap 0701 distinguish unconditioned, refrigerated, frozen and cryogenic loads. Our jobs have mass and urgency but no conditioning class with a time limit.
7. **Return cargo and waste.** FN-T-207 L, FN-T-208 L (cargo from the surface to Earth) and FN-L-301 L (waste) are unallocated. Hauls toward the ascent vehicle, with the ascent as a hard deadline, are not in our scenarios.
8. **Regolith hauling for site preparation.** Gap 0605 and the state of the art (10 t in 14 days) describe a steady bulk stream on the same roads as cargo. Not modelled.
9. **Vehicle-class zones.** Mars planetary protection implies zones open to clean robots and closed to crewed vehicles ([PP25] p.4). Our zone model is open or closed for everyone.
10. **Monitoring from orbit as the audit trail.** DN-004 (Tier 1) asks for imagery that shows "the disruption to the natural environment caused by landers and surface traverses". A shared incident and traverse record (listed in PLAN 2.2 as unpublished) would be the surface-side counterpart.

### 6.4 Where the new reading contradicts or narrows our plan (.team/PLAN-phase7.md sections 2 to 4)

1. **PLAN 2.2, "A rover message standard that works with no Earth link: nothing; LunaNet does not cover surface mobility."** Too broad as written. NASA adopted [ICSIS-B] in 2024. It covers surface links (UHF for crew-critical voice, Wi-Fi, 3GPP), link security, and a surface-to-surface distress message service with rovers as receivers. It also lists "mobility commanding information including positioning data" among the data that flow over surface links (PDF p.108). And the 2026 workshop names a second set: "Lunar Surface Specifications (not yet publicly available)" for "Communication", "C&DH", "E3", "Lighting", "Navigation", "Power", "Software" ([WS26] p.25). What is still absent from everything public is the content P3 defines: messages by which vehicles of different owners tell each other position, intent, hazards, closures and time, and rules for what to do when the link is lost. The claim should be narrowed to that, and the unpublished NASA specifications named as a risk: they may overlap P3 when they appear.
2. **PLAN section 3, "NASA's only printed rule is distance (">1,000 m")".** The only printed number is a distance (and a second one, "about 1 kilometer" for Mars). But NASA does name shielding as an alternative, without numbers: "Power systems must be shielded or separated from debris" ([MSP24] p.2); "additional debris protection" ([MSPG23] p.3); "walls/barriers (e.g., PSI ejecta mitigation ..." (gap 0504, note 02); regolith as a shield so as to enable "landing in close proximity of other surface assets" (DN-037 L); "landing/launch site berms" ([MAP24] p.1). What no document mentions is natural terrain as the shield: I searched the 119 text files collected in both passes for crater, terrain, topography, ridge, hill, berm or natural barrier within 160 characters of ejecta, plume or blast, and found only sentences about measuring landing-site topography and about terrain as a landing hazard. The plan's sentence should read "the only printed number is a distance; shielding is named but not quantified; terrain as a shield is not mentioned".
3. **PLAN 2.1, "800 kg of uncrewed cargo" for the LTV.** NASA's own briefing gives two figures: 800 kg at full performance and 1,600 kg at reduced performance ([WS25-LM] p.5). The Phase 1 scenario (two LTVs) should carry both.
4. **PLAN 2.3, "the README's "15 t habitats" (NASA's 15,000 kg is the pressurized rover)".** The white papers do put habitation at this mass: "larger crew elements — such as habitation systems — that could deploy in the 12,000-to-15,000 kg range" ([MOB24] p.3; note 02 section 2.3), and the 2025 briefing says no mobility asset can "relocate large elements (e.g., initial surface habitat)" ([WS25-LM] p.5). Both statements are NASA's. The README is not wrong on the white papers' evidence; the plan's parenthesis rests on the 2026 slides read in note 01.
5. **PLAN 2.1, "The lunar time-scale function is unallocated."** Correct for the PDF (unallocated in the Human Lunar Return segment, p.167, and mapped to no element). To be exact: NASA's spreadsheet marks it under a placeholder "Communication/PNT Asset" for the later segment, and the communications standard lists a "Lunar Master Clock" among "potential surface elements" ([ICSIS-B] PDF p.108). "No named element owns it" is the safe wording.
6. **H17 and H18 (pads inside 1,000 m).** Nothing read here forbids it, and NASA's own gap 1101 wants landings "in close proximity to other surface elements". But two NASA statements raise the bar for the claim: the landing accuracy of 50 m (item 2 of section 6.3), and the Tier 1 status of DN-017 and DN-018, whose "Current State of Data" says "current estimates are insufficient to accurately predict the behavior of regolith". H17 must be reported as a geometric result under stated launch conditions, as the plan already says.
7. **Cadence and phases.** Unchanged, with one caution: among the architecture products only the CY26 data gap list uses Moon Base phases. The ADD Rev C, all 35 white papers and all workshop decks still speak of segments and of an "annual cadence" of crewed missions ([ADD-C] p.190: "a yearly launch cadence, with the potential for surges of up to two missions each year"). When we cite a white-paper number beside a phase number we mix two framings and must say so.
8. Nothing read contradicts H19 to H22.

### 6.5 The "lunar surface strategy" paper

It does not exist as a white paper. What NASA has published in its place: the "High Priority Gaps" and "Secondary Gaps" slides of the 2025 workshop ([WS25-FE] pp.4-5), the function "Key"/"Potential" table for cargo delivery and the mobility capacity table ([WS25-LM] pp.3-7), and the April 2026 User's Guide (note 02). The eleven high-priority gaps on the slide are, in NASA's words: "Power Sharing at Lunar South Pole", "High-Capacity Mobility at Lunar South Pole", "Logistics Delivery and Mgmt Systems", "Water and Gas Transfer on Lunar Surface", "Large Cargo Delivery to the Lunar Surface", "Large Cargo Return from NRHO to Earth or from Lunar Surface to Earth", "Extended Crew Habitation at Lunar South Pole", "Extended Crew Habitation in NRHO", "Resource Identification on Lunar Surface", "Deep Subsurface Sampling on Lunar Surface", "Storage of Cryogenic Samples" ([WS25-FE] p.4). Four of the first five are logistics and mobility.

### 6.6 Other things learned

- NASA's own ranking exercise with outside parties: "Documented 187 shortfalls within 20 capability areas"; "stakeholder feedback (1,231 responses)"; "Survive and operate through the lunar night ranked #1" ([WS25-FE] p.9). In the top 30: rank 4 "Position, Navigation, and Timing (PNT) for In-Orbit and Surface Applications", rank 9 "Robust, High-Progress-Rate, and Long-Distance Autonomous Surface Mobility", rank 19 "High-Rate Communications Across The Lunar Surface" (p.11).
- Standards: "As part of the 2025 Architecture Concept Review, NASA elevated three deep space standards to the architecture level, joining the communications standard elevated in 2024." ([WS26] p.16). The Standards page marks only Communications as adopted through the review; which three were elevated in 2025 is not stated on the slide. The robotics standard is the 2019 baseline and covers "crewed orbital platforms"; "Future revisions of the document will incorporate additional deep space missions" (robotics standard, PDF p.9).
- Wi-Fi certification does not make access points of different vendors work together: "These Wi-Fi alliance certified devices do not guarantee interoperability on the Wi-Fi infrastructure as most vendors have their own proprietary method of communicating from one access point to another." ([ICSIS-B] PDF p.110). A multi-owner mesh is therefore an open problem at the radio level too.
- Link security on the orbit-to-surface link is specified (CCSDS 355.0-B-1 with authentication), but "key management techniques as defined in <TBD 3-1>" ([ICSIS-B] PDF p.107). How keys are shared between owners is not decided.
- **NASA already has zone, corridor and time rules for vehicles of different owners, in orbit only.** The rendezvous standard defines: "Approach Sphere (AS) – The AS is a 1 km <TBC 3-2> radius sphere centered at the target vehicle center of mass."; "Keep-out Sphere (KOS) – The KOS is 200 meter (m) <TBC 3-3> radius sphere centered at the target vehicle center of mass."; "Approach/Departure Corridors – The Approach and Departure corridors are ±10° <TBC 3-4> centered to the docking port axis within the KOS." ([RDV19] PDF p.14, printed 3-4). And a time rule: "RDV-002: Prior to the visiting vehicle's AI maneuver, all visiting vehicle coast trajectories shall not intercept the AS for a minimum of 24 hours <TBC 3-5>." (PDF p.23, printed 3-13). The surface has nothing of this kind. P2's landing closure (a radius or an exposure map, a corridor, a time window) is the surface counterpart of a rule NASA and its partners already accept in orbit. The values are still marked "TBC" seven years after the baseline.
- NASA sees itself as setting norms: "Norms “Be the example; influence the rules of the road” History is replete with examples of leading nations having the opportunity to set the practices for those that follow: air traffic management, maritime rules, frequency management in the geosynchronous Earth orbit belt, etc." ([SOD23] PDF p.41, printed 40). Air traffic management is NASA's own analogy.
- Partner posters at the 2026 workshop show small national rovers arriving with their own rules: the Australian rover "shall demonstrate safe operations during deployment and proximity operations to the lander" (Australian Space Agency poster); the French poster shows a "Rover Assistant" with "Autonomous navigation", an "Astronaut's mule". More owners, more vehicle types, no shared rule set.
- The search for traffic words, extended. Note 02 searched 23 documents. In this pass the same words (traffic, deconflict, right of way, keep-out, marketplace, collision, congestion, reservation, auction, dispatch, spoof, jamming, lost link, loss of communication) were searched in the 15 newly downloaded white papers and in 60 workshop decks, three executive overviews, nine standards and two strategy documents (75 files). In the white papers the only hits are: "deconfliction of activities" and "space traffic coordination" (orbital) in [RE24] pp.2-3; "radiation keep-out" in [MSP24] p.3 and [MSPG23] p.3; "marketplace" about low Earth orbit in [GW22] p.3. In the 61 workshop files: none. In the standards: "keep out" zones and spheres for docking, robotic arms and rendezvous (orbital, quoted above), "traffic" once for data packets. In [SOD23]: "air traffic management" in the norms sentence above. Nothing in any of them concerns vehicles sharing the lunar surface.

---

## 7. Sources

All opened or fetched on 2026-12-04. The complete list of 179 resources, including the 102 that were listed and not read, is in `register/C_white_papers_add.csv`. The table below gives every resource that was read in full or in part, or that failed. "Document date" is the date printed in the document where one exists; "(file date)" is the PDF or spreadsheet modification date; "(page updated)" is the date printed at the foot of the web page.

| Key | Resource | URL | Document date | Status | Pages or size |
|---|---|---|---|---|---|
| [WMM25] | Why Moon and Mars: Building an Evolutionary Architecture | https://www.nasa.gov/wp-content/uploads/2025/12/acr25-wp-why-moon-and-mars-v2.pdf | 2025-12-10 (file date) | read_full | 9 pages |
| [AD25] | Architecture Definition (white paper) | https://www.nasa.gov/wp-content/uploads/2025/12/acr25-wp-architecture-definition-v3.pdf | 2025-12-11 (file date) | read_full | 6 pages |
| [PP25] | Architecture-Driven Planetary Protection Considerations | https://ntrs.nasa.gov/api/citations/20250010949/downloads/ACR25%20-%20WP%20-%20Planetary%20Protection.pdf | 2025-12-02 (file date) | read_full | 6 pages |
| [DG25] | Architecture-Driven Data Gaps (white paper) | https://www.nasa.gov/wp-content/uploads/2025/12/acr25-wp-data-gaps-v3.pdf | 2025-12-11 (file date) | read_full | 4 pages |
| [PWR25] | Integrated Lunar Power Strategy Considerations | https://ntrs.nasa.gov/api/citations/20250010948/downloads/ACR25%20-%20WP%20-%20Lunar%20Power%20Strategy.pdf | 2025-12-01 (file date) | read_full | 6 pages |
| [CPNT25] | Communications and Navigation Needs for the Foundational Exploration Segment | https://ntrs.nasa.gov/api/citations/20250010953/downloads/ACR25%20-%20WP%20-%20FE%20CPNT%20v2.pdf | 2025-12-03 (file date) | read_full | 8 pages |
| [CARGO24] | Lunar Surface Cargo | https://www.nasa.gov/wp-content/uploads/2024/06/acr24-lunar-surface-cargo.pdf | 2024-08-23 (file date) | read_full | 6 pages |
| [MOB24] | Lunar Mobility Drivers and Needs | https://www.nasa.gov/wp-content/uploads/2024/06/acr24-lunar-mobility-drivers-and-needs.pdf | 2024-06-24 (file date) | read_full | 5 pages |
| [PS24] | Priority Science Objectives Enabled through NASA's Moon to Mars Architecture | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-artemis-enables-priority-science.pdf | 2024-11-06 (file date) | read_full | 3 pages |
| [RF24] | Lunar Reference Frames | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-lunar-reference-frames.pdf | 2024-12-10 (file date) | read_full | 5 pages |
| [MCC24] | Mars Crew Complement Considerations | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-mars-crew-complement.pdf | 2024-11-06 (file date) | read_full | 4 pages |
| [MSP24] | Mars Surface Power Technology Decision | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-mars-surface-power-decision.pdf | 2024-11-22 (file date) | read_full | 5 pages |
| [EDL24] | Mars Entry, Descent, and Landing Challenges for Human Missions | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-mars-edl-challenges.pdf | 2025-01-21 (file date) | read_full | 6 pages |
| [MAP24] | Mars Ascent Propellant Considerations | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-mars-ascent-propellant-considerations.pdf | 2024-12-03 (file date) | read_full | 5 pages |
| [TG24] | Architecture-Driven Technology Gaps (white paper) | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-architecture-technology-gaps.pdf | 2025-06-25 (file date) | read_full | 4 pages |
| [HIS24] | Humans in Space to Accomplish Science Objectives | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-humans-in-space-accomplish-objectives.pdf | 2024-11-22 (file date) | read_full | 4 pages |
| [IP24] | International Partnerships and NASA's Moon to Mars Architecture | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-international-partnerships.pdf | 2024-11-22 (file date) | read_full | 4 pages |
| [RE24] | Responsible Exploration | https://www.nasa.gov/wp-content/uploads/2024/12/acr24-responsible-exploration.pdf | 2024-11-22 (file date) | read_full | 4 pages |
| [CN23] | NASA's Lunar Communications and Navigation Architecture | https://www.nasa.gov/wp-content/uploads/2024/01/lunar-communications-and-navigation-architecture.pdf | 2024-01-17 (file date) | read_full | 5 pages |
| [SITE23] | Lunar Site Selection | https://www.nasa.gov/wp-content/uploads/2024/01/lunar-site-selection.pdf | 2024-07-23 (file date) | read_full | 5 pages |
| [AC23] | Analytical Capabilities In Situ Versus Mass of Returned Lunar Samples | https://www.nasa.gov/wp-content/uploads/2024/01/analytical-capabilities-in-situ-versus-mass-of-returned-lunar-samples.pdf | 2024-01-17 (file date) | read_full | 6 pages |
| [LAND23] | Safe and Precise Landing at Lunar Sites | https://www.nasa.gov/wp-content/uploads/2024/01/safe-and-precise-landing-at-lunar-sites.pdf | 2024-01-19 (file date) | read_full | 5 pages |
| [EVA23] | Surface Extravehicular Activity Architectural Drivers | https://www.nasa.gov/wp-content/uploads/2024/01/surface-eva-architectural-drivers.pdf | 2024-01-16 (file date) | read_full | 5 pages |
| [LOG23] | Lunar Logistics Drivers and Needs | https://www.nasa.gov/wp-content/uploads/2024/01/lunar-logistics-drivers-and-needs.pdf | 2024-01-24 (file date) | read_full | 3 pages |
| [MCD23] | Mars Communications Disruption and Delay | https://www.nasa.gov/wp-content/uploads/2024/01/mars-communications-disruption-and-delay.pdf | 2024-01-17 (file date) | read_full | 3 pages |
| [MMA23] | Mars Mission Abort Considerations | https://www.nasa.gov/wp-content/uploads/2024/01/mars-mission-abort-considerations.pdf | 2024-01-26 (file date) | read_full | 3 pages |
| [MSPG23] | Mars Surface Power Generation Challenges and Considerations | https://www.nasa.gov/wp-content/uploads/2024/01/mars-surface-power-generation-challenges-and-considerations.pdf | 2024-12-10 (file date) | read_full | 5 pages |
| [RTM23] | Round-Trip Mars Mission Mass Challenges | https://www.nasa.gov/wp-content/uploads/2024/01/round-trip-mars-mission-mass-challenges.pdf | 2024-01-26 (file date) | read_full | 5 pages |
| [HHP23] | Human Health and Performance: Keeping Astronauts Safe & Productive On a Mission to Mars | https://www.nasa.gov/wp-content/uploads/2024/01/human-health-and-performance.pdf | 2024-04-03 (file date) | read_full | 4 pages |
| [ISS23] | Exploration Lessons from the International Space Station | https://www.nasa.gov/wp-content/uploads/2024/01/exploration-lessons-from-the-international-space-station.pdf | 2024-01-26 (file date) | read_full | 4 pages |
| [NRHO22] | Why NRHO: The Artemis Orbit | https://www.nasa.gov/wp-content/uploads/2023/10/acr22-wp-why-nrho-the-artemis-orbit.pdf | 2023-04-17 (file date) | read_full | 5 pages |
| [SP22] | Why Artemis will Focus on the Lunar South Pole Region | https://www.nasa.gov/wp-content/uploads/2023/10/acr22-wp-why-lunar-south-polar-region.pdf | 2023-04-17 (file date) | read_full | 5 pages |
| [GW22] | Gateway: The Cislunar Springboard for International and Sustainable Human Deep Space Exploration | https://www.nasa.gov/wp-content/uploads/2023/10/acr22-wp-gateway-the-cislunar-springboard.pdf | 2023-04-17 (file date) | read_full | 4 pages |
| [MF22] | Mars-Forward Capabilities to be Tested at the Moon | https://www.nasa.gov/wp-content/uploads/2023/10/acr22-wp-mars-forward-capabilities-at-the-moon-0.pdf | 2023-04-18 (file date) | read_full | 6 pages |
| [MT22] | Mars Transportation | https://www.nasa.gov/wp-content/uploads/2023/10/acr22-wp-mars-transportation.pdf | 2023-04-17 (file date) | read_full | 6 pages |
| [ADD-C] | Moon to Mars Architecture Definition Document, ESDMD-001 Revision C | https://www.nasa.gov/wp-content/uploads/2025/12/add-revision-c-20251211.pdf | 2025-12-12 | read_part | 304 pages |
| [UG26] | Moon Base User's Guide, NP-2026-04-6806-HQ | https://www.nasa.gov/wp-content/uploads/2026/04/moon-base-architecture-users-guide.pdf | 2026-04 | read_full | 16 pages |
| [DGX26] | Architecture-Driven Data Gaps, CY26 (spreadsheet) | https://www.nasa.gov/wp-content/uploads/2026/10/cy26-data-gaps.xlsx | 2026-10-06 (file date) | read_part | 59 rows |
| [AU25] | Architecture Update, 2025 Architecture Concept Review, NP-2025-12-6698-HQ | https://www.nasa.gov/wp-content/uploads/2025/12/2025-architecture-update-for-publication.pdf | 2025-12 | read_full | 20 pages |
| [LOX25] | Lunar Objective Mapping Tables 2025 (spreadsheet, 18 sheets) | https://www.nasa.gov/wp-content/uploads/2025/12/2025-lunar-objective-decomposition.xlsx | 2025-12 | read_part | 18 sheets, 446 kB |
| [TGX25] | Architecture-Driven Technology Gaps in ADD Rev C (spreadsheet) | https://www.nasa.gov/wp-content/uploads/2025/12/2025-architecture-driven-technology-gaps.xlsx | 2025-12-09 (file date) | read_part | 57 rows |
| - | Architecture-Driven Data Gaps in ADD Rev C (spreadsheet) | https://www.nasa.gov/wp-content/uploads/2025/12/2025-architecture-driven-data-gaps.xlsx | 2025-12-10 (file date) | read_part | 25 rows |
| - | Executive Overview, 2024 Architecture Concept Review | https://www.nasa.gov/wp-content/uploads/2024/12/2024-architecture-executive-overview.pdf | 2024-12 | read_part | 28 pages |
| - | Executive Overview, 2023 Architecture Concept Review | https://www.nasa.gov/wp-content/uploads/2024/01/2023-moon-to-mars-architecture-executive-overview.pdf | 2024-01 | read_part | 12 pages |
| - | Executive Overview, 2022 Architecture Concept Review | https://www.nasa.gov/wp-content/uploads/2023/10/acr22-publication-083123.pdf | 2023-08 | read_part | 20 pages |
| - | Ignition (page with the March 2026 fact sheets and presentations) | https://www.nasa.gov/ignition/ | 2026-03-26 (page updated) | read_part | - |
| - | Human Exploration Architecture (landing page; redirects to /architecture/) | https://www.nasa.gov/moontomarsarchitecture/ | 2026-10-26 (page updated) | read_full | - |
| - | Architecture Definition (page) | https://www.nasa.gov/architecture-definition | 2026-11-04 (page updated) | read_full | - |
| - | Architecture White Papers (page) | https://www.nasa.gov/architecture-white-papers/ | 2026-11-04 (page updated) | read_full | - |
| - | International Deep Space Standards (page) | https://www.nasa.gov/architecture-standards | 2026-11-04 (page updated) | read_full | - |
| - | Historic Studies (page) | https://www.nasa.gov/architecture-historic-studies | 2026-11-04 (page updated) | read_full | - |
| - | Architecture Workshops (page) | https://www.nasa.gov/architecture-workshops | 2026-11-16 (page updated) | read_full | - |
| - | Architecture Multimedia (page) | https://www.nasa.gov/architecture-multimedia | 2026-11-04 (page updated) | read_full | - |
| - | Moon Base (page) | https://www.nasa.gov/moonbase/ | 2026-12-04 (page updated) | read_full | - |
| - | Humans to Mars (page) | https://www.nasa.gov/humans-in-space/humans-to-mars/ | 2026-03-27 (page updated) | read_full | - |
| - | Strategy and Objectives (old address) | https://www.nasa.gov/moontomarsarchitecture-strategyandobjectives/ | not stated | failed | - |
| - | Architecture Concept Review (old address) | https://www.nasa.gov/moontomarsarchitecture-architectureconceptreview/ | not stated | failed | - |
| [OBJ22] | Moon to Mars Objectives (September 2022) | https://www.nasa.gov/wp-content/uploads/2022/09/m2m-objectives-exec-summary.pdf | 2022-09-25 (file date) | read_part | 13 pages |
| [SOD23] | NASA's Moon to Mars Strategy and Objectives Development (2023) | https://www.nasa.gov/wp-content/uploads/2023/04/m2m_strategy_and_objectives_development.pdf | 2023-04-06 (file date) | read_part | 78 pages |
| [ICSIS-B] | International Communication System Interoperability Standards (ICSIS), Revision B, NASA/TP-20240016079 | https://internationaldeepspacestandards.com/wp-content/uploads/2025/03/M2M-30202-ICSIS_RevB_Final.pdf | 2024-04 | read_part | 145 pages |
| [RDV19] | International Rendezvous System Interoperability Standards, Baseline | https://internationaldeepspacestandards.com/wp-content/uploads/2024/02/rendezvous_baseline_final_3-2019.pdf | 2019-03 | read_part | 53 pages |
| - | International External Robotic Interoperability Standards, Baseline | https://internationaldeepspacestandards.com/wp-content/uploads/2024/02/robotic_baseline_final_3-2019.pdf | 2019-03 | read_part | 56 pages |
| [WS26] | Industry and Academia (workshop slides) | https://www.nasa.gov/wp-content/uploads/2026/01/industry-and-academia-for-export-control-v3.pdf | 2026-01-29 (file date) | read_full | 50 pages |
| [WS26-IP] | International Partners (workshop slides) | https://www.nasa.gov/wp-content/uploads/2026/03/workshop-presentations-international-for-website.pdf | 2026-03-02 (file date) | read_part | 48 pages |
| - | Australian Space Agency (workshop slides) | https://www.nasa.gov/wp-content/uploads/2026/03/ip-asa.pdf | 2026-03-06 (file date) | read_part | 1 pages |
| - | CNES (France) (workshop slides) | https://www.nasa.gov/wp-content/uploads/2026/03/ip-cnes.pdf | 2026-02-05 (file date) | read_full | 1 pages |
| - | European Space Agency (workshop slides) | https://www.nasa.gov/wp-content/uploads/2026/03/ip-esa.pdf | 2026-02-10 (file date) | title_only | 1 pages |
| - | GISTDA (Thailand) (workshop slides) | https://www.nasa.gov/wp-content/uploads/2026/03/ip-gista.pdf | 2026-02-11 (file date) | title_only | 1 pages |
| - | Italian Space Agency (workshop slides) | https://www.nasa.gov/wp-content/uploads/2026/03/ip-asi.pdf | 2026-02-10 (file date) | read_part | 1 pages |
| - | Korea AeroSpace Administration (workshop slides) | https://www.nasa.gov/wp-content/uploads/2026/03/ip-kasa.pdf | 2026-03-05 (file date) | read_part | 1 pages |
| - | Luxembourg Space Agency (workshop slides) | https://www.nasa.gov/wp-content/uploads/2026/03/ip-lsa.pdf | 2026-02-10 (file date) | read_part | 1 pages |
| - | United Kingdom Space Agency (workshop slides) | https://www.nasa.gov/wp-content/uploads/2026/03/ip-uksa.pdf | 2026-02-10 (file date) | read_part | 1 pages |
| - | White Paper Briefing: Logistics, Mobility, and Cargo (workshop slides) | https://www.nasa.gov/wp-content/uploads/2025/02/iparch10-wp-logistics-mobility-cargo.pdf | 2025-02-26 (file date) | read_part | 8 pages |
| [WS25-FE] | Foundational Exploration Gaps (workshop slides) | https://www.nasa.gov/wp-content/uploads/2025/02/2025-ia-workshop-foundational-exploration-gaps.pdf | 2025-02-14 (file date) | read_full | 15 pages |
| [WS25-LM] | White Paper Briefing: Lunar Mobility and Logistics (workshop slides) | https://www.nasa.gov/wp-content/uploads/2025/02/2025-ia-workshop-wp-lunar-logistics-and-mobility.pdf | 2025-02-14 (file date) | read_full | 8 pages |
| - | Breakout Session: Foundational Exploration (workshop slides) | https://www.nasa.gov/wp-content/uploads/2024/02/05-2024-architecture-workshop-breakout-session-foundational-exploration.pdf | 2024-02-23 (file date) | read_full | 7 pages |
| - | Breakout Session: Technology and Infrastructure (workshop slides) | https://www.nasa.gov/wp-content/uploads/2024/02/06-2024-architecture-workshop-breakout-session-technology-and-infrastructure.pdf | 2024-02-23 (file date) | read_full | 9 pages |

Read-part details (which pages) are in the register's `one_line` column.

### What failed or was not done

- No download failed. All 104 files fetched in this pass returned valid content. Two old web addresses (strategy and objectives; architecture concept review) return HTTP 404; their documents were fetched by file address.
- ADD Revision C is still not read cover to cover. Fifty-seven pages were not read (pp.1-2, 12-20, 46-55, 68-73, 83-89, 94, 105-109, 186-188, 199, 291-303): methodology, the element pages for CLPS, EVA, ground systems, Gateway and SLS, tenets RT-1 to RT-3, Appendix A, the roadmapping method, the acronym list and glossary. The Mars use-case and function lists (pp.127-148) were searched, not read. In the technology gap catalog 33 of 57 gaps were read only as title, rank, bin and child gaps. In the data gap lists 39 of 59 CY26 gaps were read only as title, tier and phase.
- The function table rests on a script that reads the PDF text layer. It was checked against NASA's allocation spreadsheet (18 differences out of 416 function-segment pairs, listed in the table where they matter). I did not check each of the 208 rows by eye against the PDF page.
- Whether a function is a "surface" function is my judgement from its wording.
- Forty-six of the 61 workshop slide files, six of the nine standards, and ADD Revisions A and B were only searched by script for a fixed list of words. Slides are mostly pictures: a text search cannot see what is drawn. No slide was rendered as an image in this pass, so charts and maps on the slides (for example the "LTV Standard Road Traversal map") were not read.
- Two partner posters (European Space Agency, Thailand) are images with no text layer and were not read. Five other posters were read only in their first 1,500 characters.
- Not opened: the 16 videos and animations; the seven historic Mars studies; the 2025 Mars objective spreadsheet and the 2022-2024 mapping spreadsheets; the Ignition documents and the Moon Base sub-pages (they are note 01's source); the Artemis page.
- Outside this source and not opened, though NASA cites them and they matter to us: "Lunar Landing and Operations Policy Analysis" (NASA, 2022); "Understanding and Mitigating Plume Effects During Powered Descents on the Moon and Mars"; the LunaNet Interoperability Specification; CCSDS 883.0-B-1; the lunar surface specifications that NASA says are "not yet publicly available".
- No 2026 white papers and no ADD revision after C existed on 2026-12-04. NASA has published each year's set in December, after its review; the next workshop is on 27-28 January 2027. This note should be re-checked when the 2026 review products appear.
