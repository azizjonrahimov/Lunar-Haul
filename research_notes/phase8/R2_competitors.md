# R2: Landscape of competitors and prior art for LunarHaul

Compiled 13 December 2026. Web searches were run on 13-14 December 2026. LunarHaul's own description comes from
`C:\Lunar Project\README.md` and `CHANGELOG.md` (Phase 7, 4-10 December 2026).

**Reliability note.** The landscape changed a lot in 2026 (the Moon Base plan of 24 March, the awards of 26 May,
many schedule slips). Several launch dates below come from news outlets or Wikipedia and disagree with each other.
Those cases are marked "(conflicting)". Nothing here was checked against company filings. "Closed" means we found
no public code or specification; it does not mean that none exists.

---

## 0. What LunarHaul is, in brief (the baseline for comparison)

LunarHaul is an open discrete-event simulator in Python with a browser site. It models NASA's Moon Base cargo
(lander manifests, a fleet owned by several companies, lunar night, Earth-Moon latency, faults, roads on LOLA 5 m
terrain, ejecta, radio). On that model it adds:

- dispatch mechanisms compared against each other, including a marketplace between owners and random allocation as a
  baseline;
- traffic rules for robots of different owners, checked by a model checker and in simulated encounters;
- LRIP, a 15-message rover interaction protocol, with GPS-free positioning, clocks, a shared map, lost link and
  integrity checks;
- direct-path (shielding) maps of landing ejecta, pad siting and road closures;
- a site atlas for the south pole and the whole Moon.

The project pre-registers its hypotheses, publishes negative results, and builds its papers only from numbers in
results files. Its limits: everything is simulation, nothing has flown, and the referee rounds so far were internal.

---

## 1. Commercial players: surface mobility and logistics

### 1.1 Context: NASA's Moon Base programme and the 26 May 2026 awards

- **The plan.** NASA announced the Moon Base at its "Ignition" event on 24 March 2026. It is about $20B over seven
  years, in three phases:
  - Phase 1 runs to 2029: about 25 launches and 21 landings, about 4 t of cargo, small utility rovers and hoppers.
  - Phase 3 starts in 2032: up to 38 t of cargo per year.

  Sources: [NBC News](https://www.nbcnews.com/science/space/nasa-announces-moon-missions-prepare-build-base-rcna346349);
  [NASA Moon Base plan PDF](https://www.nasa.gov/wp-content/uploads/2026/03/building-the-moon-base-1.pdf);
  [Moon Base Architecture User's Guide, Apr 2026](https://www.nasa.gov/wp-content/uploads/2026/04/moon-base-architecture-users-guide.pdf).
  The User's Guide covers robotic offloading of payloads, robot-to-logistics-carrier interfaces and a 10 kg
  unloading demonstration.
- **The awards (26 May 2026).** Source: [SpacePolicyOnline, 26-27 May 2026](https://spacepolicyonline.com/news/nasa-awards-initial-moon-base-rover-and-lander-contracts/);
  see also [Payload Space](https://payloadspace.com/nasa-awards-ltv-lunar-transport-contracts/) and
  [The Register, 27 May 2026](https://www.theregister.com/science/2026/05/27/nasa-plans-moon-base-buildout-with-rovers-drones-cargo-landers/5246638).

  | Company | Award | Amount | Date |
  |---|---|---|---|
  | Astrolab | Lunar Terrain Vehicle (LTV) | $219M | 2028 |
  | Lunar Outpost | LTV ("Pegasus") | $220M | 2028 |
  | Blue Origin | delivery of the two LTVs | $188M base + $280.4M options | 2028 |
  | Firefly | carrier for JPL's MoonFall drones | $75M | 2028 |

  The LTVs are unpressurised and can drive autonomously or with crew. They reach about 10 km/h, climb up to 20
  degrees and have a range of up to 200 km. The MoonFall drones are to be parked at the corners of a NASA-designated
  "perimeter".
- **Relevance to LunarHaul.** Every vehicle in this programme is commanded through its own owner's ground system.
  None of the public documents we found specifies how vehicles of different owners share jobs or roads. The User's
  Guide gives interface requirements but no marketplace or traffic rules.

### 1.2 Intuitive Machines: Moon RACER

- **What it does.** Moon RACER is a crewed or robotic LTV with a LiDAR-based autonomous driving suite (waypoint
  driving) and a high-fidelity simulator for astronaut training. It was field-tested at Meteor Crater and later at
  Texas A&M's 400,000 sq ft analogue facility.
  Sources: [IM surface mobility page](https://www.intuitivemachines.com/operate/surface-mobility);
  [Aviation Week](https://aviationweek.com/space/space-exploration/intuitive-machines-demonstrates-autonomous-lunar-terrain-vehicle);
  [Space.com](https://www.space.com/intuitive-machines-racer-lunar-terrain-vehicle-reveal);
  [IM on X](https://x.com/Int_Machines/status/1989058508239646959).
- **Status in 2026.** Moon RACER was not selected in the 26 May 2026 LTV awards
  ([The Bull](https://thebull.com.au/us-news/roth-capital-lifts-intuitive-machines-price-target-to-75-despite-lunar-rover-setback/),
  a secondary source). IM-3 is still to carry JPL's CADRE.
- **Open or closed:** closed.
- **Multiple owners:** no; this is a single-operator service model of up to 10 years.
- **Verification evidence:** field tests and NASA design reviews; nothing formal has been published.

### 1.3 Lunar Outpost: Lunar Dawn team, Eagle and Pegasus

- **What it does.** The Lunar Dawn team is Lunar Outpost as prime, with GM, Goodyear, MDA Space and Leidos. Eagle
  is the LTV; Pegasus is a pared-down version and won an LTV award (about $220M, May 2026).
  Sources: [Lunar Outpost](https://www.lunaroutpost.com/post/nasa-selects-lunar-outpost-to-deliver-next-gen-crewed-lunar-terrain-vehicle-for-artemis-astronauts-a);
  [SpaceQ](https://spaceq.ca/nasa-outlines-iterative-moon-base-strategy-lunar-outpost-awarded-ltv-contract-with-consortium-partner-mda-space/).
- **Fleet software: the closest commercial analogue to LunarHaul's fleet layer.** Per the company's own pages
  ([missions/software](https://www.lunaroutpost.com/copy-of-missions)):
  - **Stargate** is its ground control platform. The company claims TRL 9 on its LV1 mission with 99.998 % uptime.
  - **SPARK** is an AI operations assistant.
  - **MARS (Mobile Autonomous Robotic Swarms)** is a "distributed software layer" for heterogeneous robots run as
    coordinated fleets, with "one operator oversee[ing] thousands of rovers".

  These claims have not been checked independently. See also the
  [Space Capital profile, 30 Jul 2026](https://www.spacecapital.com/blogs/lunar-outpost).
- **Open or closed:** closed and proprietary.
- **Multiple owners:** heterogeneous robots yes, but under one operator. We found nothing on dispatch between owners.
- **Verification evidence:** flight heritage of Stargate (company claim); no formal verification has been published.

### 1.4 Venturi Astrolab: FLEX, FLIP and CLV

- **What it does.** FLEX is a modular rover carrying up to 1,500 kg, sold as a cargo service: eight customers had
  signed for more than $160M in 2023. A crewed variant (CLV) won the LTV award in May 2026 ($219M).
  - FLIP, a small pathfinder, is to fly on Astrobotic's Griffin-1 with four NASA payloads. The press release is
    dated 18 May 2026, and the launch is Q4 2026 or January 2027 (conflicting).
  - FLEX is to fly on a Starship (as early as "Dec 2026" per Wikipedia; this has not happened).

  Sources: [Astrolab, 18 May 2026](https://astrolab.space/2026/05/18/astrolab-announces-nasa-payloads-for-upcoming-mission-to-the-moon/);
  [SpaceNews](https://spacenews.com/astrolab-announces-first-customers-for-commercial-lunar-rover-mission/);
  [Aviation Week](https://aviationweek.com/space/commercial-space/astrolabs-flip-rover-carry-4-nasa-payloads-lunar-south-pole).
- **Open or closed:** closed.
- **Multiple owners:** yes for payloads (one vehicle carries many customers' cargo), no for fleets.
- **Verification evidence:** none published.

### 1.5 Astrobotic: Griffin, CubeRover and LunaGrid

- **What it does.**
  - Griffin-1 (Moon Base II) carries Astrolab's FLIP and a CubeRover-based rover, BEACON, built with Mission Control
    Space Services. It was unveiled on 15 June 2026. The launch is "late 2026", with a January 2027 date also
    reported (conflicting).
  - LunaGrid is a planned south-pole power grid, with first elements possibly in 2026 and operations by 2028.
  - LunaGrid-Lite is to fly on Griffin-2 using a CubeRover.

  Sources: [Astrobotic](https://www.astrobotic.com/griffin-1-lunar-lander-unveiled-ahead-of-environmental-testing/);
  [Space.com](https://www.space.com/space-exploration/astrobotic-unveils-griffin-1-lunar-lander-for-nasa-moon-base-mission);
  [Wikipedia: Griffin Mission One](https://en.wikipedia.org/wiki/Griffin_Mission_One).
- **Open or closed:** closed.
- **Multiple owners:** yes at the infrastructure level. Griffin carries payloads from six nations, and LunaGrid is
  meant as a utility shared by many users. We found nothing on dispatch or traffic.
- **Verification evidence:** hardware testing.

### 1.6 ispace (Japan and US)

- **What it does.** ispace landed with Hakuto-R M1 (2023, crashed) and M2 (2025, crashed with its Tenacious micro
  rover). In its March 2026 reorganisation it announced the "ULTRA" lander, which merges APEX 1.0 and Series 3. The
  Team Draper mission (APEX 1.0) is now 2027 or later.
  Sources: [ispace, 27 Mar 2026](https://www.ispace-inc.com/2026/03/27/ispace-announces-new-ultra-lunar-lander-integrating-japanese-and-u-s-lander-models/);
  [ispace-US M3](https://ispace-us.com/mission-3/).
- **Open or closed:** closed.
- **Multiple owners:** payload delivery only.
- **Verification evidence:** flight attempts.

### 1.7 Blue Origin: Blue Moon MK1, VIPER and Oasis

- **What it does.**
  - Blue Moon MK1 "Endurance" (Moon Base I) completed thermal vacuum testing in May 2026. The launch slipped to Q1
    2027 or later after New Glenn problems (conflicting).
    Sources: [phys.org, May 2026](https://phys.org/news/2026-05-blue-moon-lander-nasa-vacuum.html);
    [Wikipedia](https://en.wikipedia.org/wiki/Blue_Moon_Pathfinder_Mission_1).
  - A second MK1 would deliver VIPER in late 2027 (CS-7, up to $190M), and Blue Origin also delivers the LTVs in
    2028. Source: [NASA](https://www.nasa.gov/news-release/nasa-selects-blue-origin-to-deliver-viper-rover-to-moons-south-pole/).
  - **Oasis** is a resource-prospecting campaign, not a surface logistics system. Oasis-1 is two small lunar
    orbiters that map water, He-3 and metals, with the maps to be licensed commercially. It was presented at LPSC
    2026, and GomSpace won an EUR 8M contract in November 2026.
    Sources: [LPSC 2026 abstract](https://www.hou.usra.edu/meetings/lpsc2026/pdf/1321.pdf);
    [GeekWire](https://www.geekwire.com/2025/blue-origin-luxembourg-project-oasis-map-moon-resources/);
    [European Spaceflight](https://europeanspaceflight.com/denmarks-gomspace-secures-e8m-contract-for-blue-origin-moon-mission/).
  - Blue Origin co-founded **Space ROS** with NASA (section 4).
- **Open or closed:** closed, except Space ROS.
- **Multiple owners:** delivery carrier only.
- **Verification evidence:** hardware tests.

### 1.8 Firefly

- **What it does.** Blue Ghost M1 landed successfully in March 2025. Blue Ghost M2 (far side, with the Elytra
  orbiter, UAE's Rashid-2 rover and ESA's Lunar Pathfinder) is now no earlier than 2027 (conflicting). Firefly is
  also the $75M carrier for JPL's MoonFall drones (2028).
  Sources: [Firefly BGM2](https://fireflyspace.com/missions/blue-ghost-mission-2/);
  [SpacePolicyOnline](https://spacepolicyonline.com/news/nasa-awards-initial-moon-base-rover-and-lander-contracts/).
  One secondary source lists Firefly among "LTV winners"; the primary coverage says the award is the MoonFall
  carrier.
- **Open or closed:** closed.
- **Multiple owners:** multinational payloads on one lander.
- **Verification evidence:** flight success (M1).

### 1.9 GITAI

- **What it does.** GITAI builds the Inchworm robotic arms (TRL 6 claimed after thermal vacuum testing) and a lunar
  rover. With KDDI it demonstrated a rover and three Inchworms autonomously assembling a 5 m tower. It was selected
  for DARPA LunA-10 and has a JAXA study for the arm on the pressurised rover. Its lunar flight is not scheduled.
  Sources: [Space Explored, 2 Nov 2026](https://spaceexplored.com/2026/11/02/meet-the-robots-being-built-to-work-on-the-moon/);
  [Space.com](https://www.space.com/darpa-luna-10-study-selects-gitai-inchworm-robot);
  [Military Aerospace](https://www.militaryaerospace.com/commercial-aerospace/article/55278633/gitai-secures-jaxa-contract-for-lunar-rover-robotic-arm-study).
- **Open or closed:** closed.
- **Multiple owners:** no.
- **Verification evidence:** ground demonstrations.

### 1.10 Interlune

- **What it does.** Interlune is developing a He-3 excavator with Vermeer, designed for 100 t of regolith per hour.
  It unveiled a full-scale prototype in May 2025 and showed it at ConExpo in March 2026. On 30 July 2026 the
  partnership was expanded to Moon Base infrastructure, targeting 2028.
  Sources: [Interlune](https://www.interlune.space/press-release/space-resources-company-interlune-unveils-full-scale-prototype-of-excavator-for-harvesting-helium-3-from-the-moon);
  [GeekWire, Feb 2026](https://www.geekwire.com/2026/interlune-excavator-helium-3-moon-construction/);
  [Electrek, 8 Aug 2026](https://electrek.co/2026/08/08/heavy-equipment-space-race-heats-up-with-new-vermeer-lunar-excavator/).
- **Relevance:** it is a future source of heavy surface traffic and cargo demand. It has no fleet software.
- **Open or closed:** closed.

### 1.11 Toyota, JAXA and MHI: Lunar Cruiser (pressurised rover)

- **What it does.** The design was updated in March 2025, and a 1/5 model was shown at Expo 2025. The target is
  about 2029 for launch (later Artemis missions); no 2026 update was found.
  Source: [Toyota](https://global.toyota/en/mobility/technology/lunarcruiser/20250331.html).
- **Open or closed:** closed.
- **Multiple owners:** no.
- **Autonomy:** Toyota has described autonomous driving, but we found no publications on it.

### 1.12 ESA Argonaut

- **What it does.** Argonaut is a European cargo lander, up to 1,500 kg per landing. Thales Alenia Space Italy won
  the EUR 862M Lunar Descent Element contract (January 2025), and the industrial team was finalised in November
  2025. The descent element is due in 2030 and the first operational mission, "ArgoNET", in 2031. A separate
  consortium will operate it.
  Sources: [ESA](https://www.esa.int/Newsroom/Press_Releases/ESA_s_first_lunar_lander_to_be_built_by_Thales_Alenia_Space-led_consortium);
  [European Spaceflight](https://europeanspaceflight.com/thales-alenia-space-finalises-industrial-team-for-esas-argonaut-lunar-lander/).
- **Relevance:** another owner whose cargo would arrive at a shared south-pole base. This is exactly the
  multi-owner case.
- **Open or closed:** closed.

### 1.13 China: Chang'e-7, Chang'e-8 and ILRS

- **Chang'e-7.** It has five elements: orbiter, lander, rover, hopper and relay. It was rolled out for a 24 August
  2026 launch, then postponed hours before (announced 23 August, typhoon). It now probably launches in 2027.
  Sources: [SpaceNews](https://spacenews.com/china-delays-change-7-lunar-south-pole-landing-mission-launch/);
  [Space.com](https://www.space.com/astronomy/moon/chinas-change-7-moon-probe-will-launch-this-weekend-on-the-most-ambitious-lunar-mission-in-history).
- **Chang'e-8** (about 2028-29) carries a lander, a rover, a "robot", a regolith-brick 3D-printing test and
  Pakistan's rover. Source: [Wikipedia](https://en.wikipedia.org/wiki/Chang%27e_8).
- **ILRS.** China and Russia lead it, with partners including the UAE, Pakistan, APSCO and Azerbaijan. A basic
  station is planned by 2035 within 100 km of the south pole, plus a proposed human-robot team concept with "robot
  dogs". Sources: [Wikipedia](https://en.wikipedia.com/wiki/International_Lunar_Research_Station);
  [eWeek](https://www.eweek.com/news/china-robot-dogs-2035-moon-base-apac/).
- **Relevance.** ILRS is explicitly multi-nation. Chang'e-7's coordinated five-element system is the nearest flown
  or planned "multi-asset" operation, but it is single-agency. We found nothing public on cross-owner dispatch or
  traffic rules.
- **Open or closed:** closed.

---

## 2. NASA and agency autonomy, logistics and interoperability projects

### 2.1 CADRE (JPL): the most important prior art for multi-robot autonomy on the Moon

- **What it does.** Three small rovers plus a base station, with a mesh radio. The autonomy software:
  - is "centralized-planning, distributed-execution";
  - has continuous leader election (a GHS minimum-spanning-tree algorithm that prefers agents with thermal and
    power margin);
  - uses a lightweight shared-state database (MoonDB) and a strategic planner;
  - gives each agent a controller that can delay or fail tasks when constraints are violated;
  - does task allocation and replanning.

  It flies on IM-3 to Reiner Gamma, late 2026 (as of August 2026 reporting; not flown as of December).
  Sources: [arXiv 2502.14803 (Feb 2025)](https://arxiv.org/abs/2502.14803v1);
  [JPL ASTRA 2025 abstract](https://ai.jpl.nasa.gov/public/documents/papers/CADRE-ASTRA-2025-Extended-Abstract.pdf);
  [JPL mission page](https://www.jpl.nasa.gov/missions/cadre/);
  [The Conversation / phys.org, Aug 2026](https://phys.org/news/2026-08-exploring-moon-require-rovers.html).
- **Open or closed:** papers are public; we found no flight code release.
- **Multiple owners:** no. It is a single-owner, homogeneous team that trusts its leader.
- **Verification evidence:** hardware-in-the-loop and field testing; flight is pending.
- **How LunarHaul differs:** LunarHaul studies owners that do not trust each other, a market instead of an elected
  leader, model-checked traffic rules and logistics at base scale. CADRE is ahead on flight-ready implementation.

### 2.2 MoonFall (JPL)

Hopping drones parked at the corners of a "perimeter", with Firefly as carrier (2028). They are a future surface
actor that LunarHaul's traffic and ejecta rules would need to include. Source:
[SpacePolicyOnline](https://spacepolicyonline.com/news/nasa-awards-initial-moon-base-rover-and-lander-contracts/).

### 2.3 VIPER

The mission was revived: Blue Origin delivers it in late 2027. NASA operates the rover with ground-in-the-loop
driving plus onboard hazard detection. NASA Ames' IRG RSim simulates VIPER on south-pole terrain, and the flight
software used ROS 2 and Gazebo for simulation (Open Robotics talk).
Sources: [NASA](https://www.nasa.gov/news-release/nasa-selects-blue-origin-to-deliver-viper-rover-to-moons-south-pole/);
[IRG overview 2025](https://ntrs.nasa.gov/api/citations/20250002236/downloads/irg-overview-2025%20-%20hires.pdf).

- **Open or closed:** partly open (IRG publishes some tools).
- **Multiple owners:** no.

### 2.4 Lunar Surface Innovation Initiative and Consortium (LSII/LSIC)

These are NASA STMD's surface technology roadmap and the community consortium run by APL. They publish focus-area
reports, and interoperability is listed as a consideration. They are not software.
Sources: [LSIC "Path to an Enduring Lunar Presence"](https://lsic.jhuapl.edu/Resources/files/The%20Path%20to%20an%20Enduring%20Lunar%20Presence.pdf);
[NASA LSII strategy](https://ntrs.nasa.gov/api/citations/20240008865/downloads/NASA%20LSII%20-%20%20Strategy%20for%20Technology%20Development.pdf).

### 2.5 Interoperability standards efforts: the closest prior art to LRIP and to multi-owner rules

- **LunaNet Interoperability Specification v5.** Published 7 February 2025 by NASA, ESA and JAXA. It covers
  communications and PNT services (LANS, Augmented Forward Signal), with a joint LANS demonstration planned for
  2028-29. It is a service and signal-level standard. It contains no rover-to-rover coordination or traffic
  semantics.
  Sources: [NASA LNIS v5 PDF](https://www.nasa.gov/wp-content/uploads/2025/02/lunanet-interoperability-specification-v5-baseline.pdf);
  [LANS demo paper](https://ntrs.nasa.gov/api/citations/20250009447/downloads/LANS_Demo_ION_Paper_v1_3.pdf).
- **ESA Moonlight.** Navigation and communications satellites; navigation PDR passed, CDR is under way in Q4 2026,
  and initial operations are targeted for Q4 2028.
  Source: [IOAG Cislunar 2026 slides](https://ioag.org/Cislunar2026/Tuesday/02%20Lunar/1110%20Moonlight%20Programme%20Development%20Status_ESA%20TPZ_final.pdf).
- **LuCCI (Lunar Command and Control Interoperability, NASA).** Formed to close the gap in "how Lunar Surface
  Systems would interoperate across multiple programs [and] commercial providers". It aims to "define, prototype,
  integrate, and evaluate" a command, control, data and software reference architecture supporting autonomy. It
  uses MBSE/SysML and digital twins (presentation of February 2025). **This is the most direct agency counterpart to
  LunarHaul's multi-owner goal.** No public specification was found.
  Sources: [NTRS 20240003016](https://ntrs.nasa.gov/citations/20240003016);
  [NTRS 20250002036](https://ntrs.nasa.gov/citations/20250002036).
- **Moon to Mars Interoperability Working Group (M2M IoWG).** It maintains the International Deep Space
  Interoperability Standards (IDSIS, including ICSIS) and is revising them for surface use. It covers hardware and
  avionics interfaces, not traffic.
  Sources: [Interoperability lecture, Aug 2024](https://ntrs.nasa.gov/api/citations/20240010829/downloads/Interoperability%20Lecture%208%2029%2024.pdf);
  [ICSIS](https://internationaldeepspacestandards.com/wp-content/uploads/2025/03/M2M-30202-ICSIS_RevB_Final.pdf).
- **NASA/SP-20260001900, "Robotic Interface Best Practices and Lessons Learned for Surface Operations"** (JSC, 1
  March 2026). Principles for interoperable robots, crew and cargo interfaces.
  Source: [NTRS](https://ntrs.nasa.gov/citations/20260001900).
- **DARPA LunA-10 and LOGIC (APL).** Consensus standards for power, communications, PNT, surveying and "cislunar
  space traffic control" among commercial players. The 2024 report ranks power and communications first.
  Sources: [DARPA](https://www.darpa.mil/news/2023/interoperability-lunar-infrastructure);
  [LOGIC 2024 report](https://logic.jhuapl.edu/Our-Work/LOGIC_2024_End_of_Year_Report_final.pdf).
- **LORS (Lunar Open-source Rover Standard, MoonDAO community).** A GitHub repository with command and software
  proposals. Its activity is minimal (the fork has 0 stars).
  Source: [GitHub](https://github.com/ocheforce/LORS).
- **Commentary in December 2026.** Eurasia Review ran "The Moon Needs Traffic Rules Before It Needs Roads" (12
  December 2026) and "The Next Space Traffic Rule Must Work In Software" (27 October 2026). They propose a small
  set of coordination messages: intended passage, current occupancy, inability to yield safely, and release of a
  restriction. They also call for NASA, ESA, JAXA and commercial operators to "pilot an open coordination profile".
  These are opinion pieces with no implementation. The pages returned 403, so we know them only from search
  snippets. **This is a signal that LunarHaul's topic is now in public debate; it is worth a citation and possibly
  a response.**

### 2.6 Logistics modelling tools

- **MIT SpaceNet.** A time-expanded network model of interplanetary supply chains (de Weck and Simchi-Levi, around
  2006-2011; MATLAB, later Java). It covers campaign-level logistics of flights, elements and consumables, including
  a 17-flight lunar outpost study. It does not cover surface vehicles, dispatch or traffic.
  Sources: [MIT News 2007](https://news.mit.edu/2007/spacenet);
  [DSpace](https://dspace.mit.edu/handle/1721.1/39711).
- **HabNet (MIT).** A MATLAB habitation and ECLSS resource simulator; Mars water-demand update 2023.
  Source: [DSpace](https://dspace.mit.edu/handle/1721.1/153823).
- **Purdue RETHi HabSim.** A simulator of lunar habitat resilience, a digital twin of the habitat rather than the
  fleet. Source: [HabSim preprint](https://purdue.edu/rethi/files/HabSim_preprint_for_Web.pdf).
- **NASA campaign and architecture tools** (Architecture Definition Documents, MBSE in Cameo/SysML, LuCCI
  digital-twin work). They are internal and closed. We found no public NASA tool simulating multi-owner surface
  cargo dispatch.

### 2.7 Site analysis

- **NASA GRC Lunar Site Analysis Software (LEW-20529-1).** Illumination and communications from LOLA terrain masks.
  Its distribution is limited to the US. Source: [NASA software catalog](https://software.nasa.gov/software/LEW-20529-1).
- **GSFC PGDA products.** Polar illumination (Mazarico 2011) and 5 m LOLA DEMs (Barker); the data are open.
  Sources: [PGDA 69](https://pgda.gsfc.nasa.gov/products/69); [PGDA 78](https://pgda.gsfc.nasa.gov/products/78).
- **NASA SVS south-pole illumination 2023-2030** ([SVS 4930](https://svs.gsfc.nasa.gov/4930/)) and the **Artemis
  geospatial team's** analyses of slope, illumination and visibility
  ([NTRS](https://ntrs.nasa.gov/api/citations/20230006633/downloads/Artemis%20Geospatial%20Data%20Team%20Capabilities%20-%20Strives%20(final).pdf)).
- **NASA Ames Celestial Mapping System.** Line-of-sight and visibility analysis at Artemis regions (LSIC 2025
  abstract). Source: [NTRS 20250009664](https://ntrs.nasa.gov/citations/20250009664).
- **JPL Moon Trek** (trek.nasa.gov/moon). A public web portal with elevation, slope and illumination layers.
- **The reference tool LunarHaul already compares against** is Duyar's tool (NASA Space Apps 2026), cited in
  `paper/atc/PREREG7.md` section 8, with AUC 0.60 inside against outside NASA's nine regions.

---

## 3. Academic prior art

### 3.1 Multi-robot task allocation (MRTA)

- **Classics.** Gerkey and Matarić (2004) give the MRTA taxonomy. Choi, Brunet and How, "Consensus-Based
  Decentralized Auctions for Robust Task Allocation", *IEEE T-RO* 25 (2009), introduced CBAA and CBBA. CBBA is
  within 50 % of optimal under diminishing returns, and there are asynchronous and coupled-constraint variants.
  Sources: [MIT ACL](https://acl.mit.edu/projects/consensus-based-bundle-algorithm);
  [DSpace](https://dspace.mit.edu/handle/1721.1/52330).
  These all assume cooperative agents with one objective. No owner boundaries, prices or payments appear.
- **Lunar-specific MRTA:**
  - Kashid and Kumat, "Hierarchically Decentralized Heterogeneous MRTA" (arXiv 2405.02484, May 2024): an auction for
    ISRU, in pyrobosim with ROS 2; no code link. [arXiv](https://arxiv.org/abs/2405.02484)
  - Jing (IAC 2024): an improved CBAA for lunar teams with load, terrain and priority, and lunar-night hibernation.
    [IAF](https://iafastro.directory/iac/paper/id/86984/abstract-pdf/IAC-24,A3,IP,160,x86984.brief.pdf)
  - Thomas, Williams and Moore-Alston (2005, Georgia Tech): MRTA for lunar construction.
    [Georgia Tech repository](https://repository.gatech.edu/entities/publication/12c617be-4aa0-4d2e-98db-75e260ac9bfd)
  - Martinez Rocamora et al., "Multi-robot cooperation for lunar ISRU", *Frontiers in Robotics and AI* (2023).
    [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10076576/)
- **Closest academic prior art on multiple owners.**
  - Chovet, Baima, Bera, Olivares-Mendez and Fridgen (University of Luxembourg), "Coopetitive Lunar Mapping: a
    distributed non-proprietary multi-robot coordination using blockchain-based cost optimisation" (28 August
    2024). It uses a single-item auction between robots of different companies on Algorand, with ROS 2 in a
    simulated lunar environment. It reports a **17.5 % gain over random allocation**.
    [ORBilu](https://orbilu.uni.lu/handle/10993/62339)
  - The companion paper, "Trustful Coopetitive Infrastructures for the New Space Exploration Era" (SAC '24,
    arXiv 2402.06014). [arXiv](https://arxiv.org/abs/2402.06014)

  **LunarHaul must cite this group.** Their result (an auction beats random by 17.5 %) contrasts with LunarHaul's E63
  and E64: random is as fast or faster at NASA's real cadence. LunarHaul's E70 shows the marketplace wins only at
  about 128 times the load. That contrast is a publishable point. The task (mapping against cargo), the utilisation
  regime and the baseline definitions explain the difference.
- **MARL.**
  - "Distributed Multi-Robot Lunar Cargo Transportation via Phase-Decomposed RL" (arXiv 2607.00160, 2026): about
    cooperative transport of a single load, not dispatch. [arXiv](https://arxiv.org/pdf/2607.00160)
  - Graph-attention MARL routing in lunar delay-tolerant networks (arXiv 2510.20436, Oct 2025): about communication,
    relevant to LunarHaul's DTN. [arXiv](https://arxiv.org/abs/2510.20436)
  - Terrestrial AGV and warehouse MARL dispatch (e.g. arXiv 2108.06886) is mature on Earth. We found no MARL
    dispatch between owners for the Moon. LunarHaul's "learned bidding" sits in this gap.

### 3.2 Multi-agent path finding and traffic rules

- **MAPF.** Sharon et al., "Conflict-Based Search", *Artificial Intelligence* 219 (2015), and ICBS (IJCAI 2015) are
  the optimal centralised baselines. Prioritised planning is used for planetary micro-rover teams: Swinton et al.,
  *Frontiers in Robotics and AI* (2025), with 4D RRT*.
  Sources: [CBS](https://people.engr.tamu.edu/guni/pistar/Papers/CBS-AIJ15.pdf);
  [Swinton 2025](https://www.frontiersin.org/articles/10.3389/frobt.2025.1565173/full).
  MAPF assumes one planner with full authority. Owner autonomy and the latency of rule-based right-of-way are not
  modelled.
- **Formal verification of traffic rules.**
  - The UPPAAL timed-automata "Digital Highway Code" (arXiv 2209.14036). [arXiv](https://arxiv.org/pdf/2209.14036)
  - Alves, Dennis and Fisher (2021): 30 properties for UK junction rules, in UPPAAL plus AJPF.
    [Manchester](https://research.manchester.ac.uk/en/publications/a-double-level-model-checking-approach-for-an-agent-based-autonom/)
  - Kamali et al.: verified platooning. [White Rose](https://eprints.whiterose.ac.uk/104872/8/1-s2.0-S0167642317301168-main.pdf)
  - Synthesised intersection protocols from LTL (IFAC 2022).

  This is mature on Earth. **We found no published model-checked traffic rules for lunar rovers of different
  owners.**
- **Space traffic analogues.**
  - Davis, McCarthy, Scheuerle, Zimovan-Spreen and Howell, "Cislunar traffic management: orbit maintenance and
    loitering in the Gateway NRHO", *Acta Astronautica* (June 2026, doi 10.1016/j.actaastro.2026.06.006): orbital
    "rules of the road". [EurekAlert](https://www.eurekalert.org/news-releases/1141298)
  - Nie and Zhao (2025): a lunar legal regime including traffic management.
    [HKU blog](https://researchblog.law.hku.hk/2025/10/yun-zhao-and-mingyan-nie-on-creating.html)
  - NASA OTPS, "Lunar Landing and Operations Policy Analysis" (2022): keep-out zones.
    [NASA PDF](https://www.nasa.gov/wp-content/uploads/2022/10/lunar_landing_and_operations_policy_analysis_final_report_24oct2022_tagged_0.pdf)

### 3.3 GPS-free positioning integrity

- **NLR/ESA:** Kalman-filter integrity with a sliding window for lunar users (ION PLANS 2025, NAVITEC 2024). A 2026
  Cislunar workshop deck covers a rover case with a DEM constraint and four LCNS satellites, and finds that GNSS
  mainly adds availability.
  Sources: [NLR](https://reports.nlr.nl/items/a8b22f29-d45e-4080-b433-5315a453aa64);
  [IOAG 2026](https://ioag.org/Cislunar2026/Thursday/06a%20Lunar%20PNT%20UserTest%20Equipment%20&%20Technology%20%E2%80%93%20Part%201/1625%20CLPNT_Integrity_monitoring_strategies_for_LCNS_users.pdf).
- **ESA lunar integrity study**: [ESA activity 3507](https://activities.esa.int/node/3507).
- **Weak-GNSS and LuGRE**: [arXiv 2508.10699](https://arxiv.org/html/2508.10699v1).
- **How LunarHaul differs:** the satellite-navigation community is ahead on signal-level integrity (protection
  levels). LunarHaul's angle is integrity inside a protocol between owners: detecting a wrong position reported by
  another owner's rover, plus a learned detector. We found no direct counterpart.

### 3.4 Landing ejecta and terrain shielding (LunarHaul paper 4)

- Metzger and Lane (2008): cratering and blowing soil; berms. [CORE](https://core.ac.uk/download/229074674.pdf)
- Metzger, Li, Immer and Lane (arXiv 2104.06248, 2021): ISRU pads and berms. [arXiv](https://arxiv.org/pdf/2104.06248)
- Batcheldor and Mantovani (NASA KSC), ASCE Earth and Space 2022: ejecta trajectories on LRO terrain; "terrain
  should be considered". [NTRS](https://ntrs.nasa.gov/api/citations/20220005413/downloads/Earth-and-Space-2022-LASSO-Batcheldor-no-lasso.pdf)
- Anderson, Saxena and Metzger: an "umbrella zone" and a rover "rule of the road" for landings (already cited in
  LunarHaul's P4 source audit).
- UCF CLASS plume pages: natural terrain barriers reduce but do not remove damage at 2 km.
  [UCF](https://sciences.ucf.edu/class/?p=2216)

LunarHaul's P4 already states that terrain shielding is not new. Its contribution is quantitative: direct-path
shares on 5 m LOLA at NASA's pads, berm height set by the 50 m landing circle, and closures priced in a logistics
simulation.

### 3.5 Lunar digital twins

- A student Isaac Sim digital twin of Shackleton (NASA OSTEM): illustrative only.
  [GitHub](https://github.com/hilenadaniel/Lunar-Shackleton-Crater-Digital-Twin-Simulation)
- LuCCI digital-twin and MBSE work (NASA, closed).
- RETHi HabSim (Purdue, habitat).
- NASA Lunar Autonomy Challenge (APL, 2025): a digital twin of the IPEx excavator for single-agent mapping and
  navigation. Stanford won, MIT was second and CMU third.
  [NASA](https://www.nasa.gov/directorates/stmd/top-prize-awarded-in-lunar-autonomy-challenge-to-virtually-map-moons-surface)

---

## 4. Simulation and visualisation tools

| Tool | Owner | What it does | Open? | Multi-robot? | Multiple owners or logistics? |
|---|---|---|---|---|---|
| **NASA Trick** (+ TrickHLA, JEOD) | NASA JSC | General simulation framework for space vehicles, used for flight simulators | Open (NOSA 1.3) [GitHub](https://github.com/nasa/trick) | via HLA | No |
| **NASA Eyes / Moon Trek** | JPL | Public visualisation and terrain portal | Free; code closed | n/a | No |
| **Space ROS** | NASA, Blue Origin, Open Robotics | ROS 2 flight-grade distribution; Jazzy 2025.10.0 bridges to cFS through JAXA RACS2; Gazebo lunar demos | Open (Apache) [docs](https://space-ros.github.io/docs/rolling/Introduction.html), [release](https://discourse.openrobotics.org/t/space-ros-jazzy-2025-10-0-release/50878) | Yes, via ROS | No |
| **Gazebo lunar testbeds** | Various; e.g. "Artemis Mission Simulator", 10 Jun 2026; Strathclyde COSPAR 2026 | South-pole DEMs exported to Gazebo; robotic assets planned | Open [GitHub](https://github.com/jasmeet0915/artemis_mission_simulator) | Planned | No |
| **OmniLRS** | Univ. Luxembourg and Tohoku (ICRA 2024) | Photorealistic Isaac Sim lunar simulator; procedural terrain, ROS 1/2, synthetic data | Open [arXiv](https://arxiv.org/abs/2309.08997) | Yes | No |
| **NVIDIA Isaac Sim / Omniverse** | NVIDIA | GPU physics and rendering, USD digital twins; used by OmniLRS and student lunar twins | Open (Isaac Sim since 2025) [GitHub](https://github.com/isaac-sim/IsaacSim) | Yes | No |
| **iMETRO Dynamic Simulation** | Rice and NASA (ICRA 2026, 6 Jul 2026) | Open digital twin of NASA's iMETRO robotics facility for remote operation | Open (stated) [Rice](https://news.rice.edu/news/2026/rice-and-nasa-launch-worlds-first-open-source-remote-space-robotics-simulator) | Facility has several robots | No |
| **NASA Ames IRG RSim / VIPER sims** | NASA Ames | Rover driving on south-pole terrain | Partly | No | No |
| **Lunar Autonomy Challenge sim** | APL, Caterpillar | IPEx digital twin (CARLA/Unreal-based) | Competition access | No | No |
| **ESA/DLR LUNA facility** | ESA, DLR (Cologne, opened Sep 2024) | Physical analogue: 700 m2 regolith, solar simulator, offloading of astronaut weight | Physical, open to users [ESA](https://www.esa.int/media/luna-europe-s-moon-on-earth) | Physical | No |
| **Texas A&M analogue** (used by IM) | TAMU | 400,000 sq ft analogue of terrain and light | Physical | Physical | No |
| **MIT SpaceNet / HabNet** | MIT | Campaign logistics and habitat ECLSS | Academic releases | n/a | Campaign level only |
| **LunarHaul** | this project | Discrete-event base logistics, dispatch between owners, model-checked traffic rules, LRIP, ejecta maps, site atlas; browser site | **Open (GitHub, CI-tested)** | Yes | **Yes** |

**"NASA DSH"** in the brief could not be matched to a public lunar tool. It may mean the Deep Space Habitat studies
(around 2012), which were habitat architecture, not simulation software. It is flagged as unresolved.

**Gap in this tool landscape.** Every open simulator above is a physics, perception or robotics simulator for one
team's robots, built for perception, SLAM or driving. LunarHaul is an operations simulator at the logistics and
governance layer. It is complementary, not a substitute: it lacks physics, rendering and sensor fidelity.

---

## 5. Capability × player matrix

Key:

| Mark | Meaning |
|---|---|
| ● | Yes, with public evidence |
| ◐ | Partial, or claimed without evidence |
| ○ | No, or nothing found |
| F | Flight or field heritage |

| Capability | LunarHaul | CADRE (JPL) | Lunar Outpost (Stargate/MARS) | Astrolab | IM Moon RACER | Astrobotic | NASA LuCCI / M2M IoWG | LunaNet / Moonlight | Chovet et al. (Lux.) | OmniLRS / Space ROS / Isaac | SpaceNet | China CE-7/ILRS |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Real lunar hardware or flight | ○ | ◐ (flight pending) | F | ◐ | ◐ (field) | F (Peregrine) | ○ | ◐ | ○ | ○ | ○ | F (CE-3 to CE-6) |
| Onboard autonomous driving | ○ (models only) | ● | ● | ◐ | ● | ◐ | ○ | ○ | ○ | ◐ (sim) | ○ | ● |
| Multi-robot coordination | ● (sim) | ● | ◐ (claimed) | ○ | ○ | ○ | ◐ (architecture) | ○ | ● (sim) | ◐ | ○ | ◐ |
| Dispatch or market between owners | ● | ○ | ○ | ◐ (multi-customer payloads) | ○ | ○ | ◐ (goal) | ○ | ● (mapping auction) | ○ | ○ | ○ |
| Comparison with random or greedy baselines | ● | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ● (vs random) | ○ | ◐ | ○ |
| Traffic rules for vehicles of different owners | ● | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| Formal verification (model checking) of rules or protocol | ● | ◐ (testing) | ○ | ○ | ○ | ○ | ○ | ◐ (spec reviews) | ○ | ○ | ○ | ○ |
| Message protocol between rovers | ● (LRIP, 15 messages) | ◐ (internal) | ◐ (proprietary) | ○ | ○ | ○ | ◐ (in work) | ● (link/PNT level) | ◐ (blockchain transactions) | ◐ (ROS topics) | ○ | ○ |
| GPS-free PNT integrity | ● (sim) | ◐ | ◐ | ○ | ◐ | ○ | ○ | ● (signal level) | ○ | ○ | ○ | ◐ |
| Lunar night, latency, faults in operations | ● | ● | ● | ◐ | ◐ | ◐ | ◐ | ● | ○ | ○ | ◐ | ● |
| Landing ejecta or shielding maps | ● | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| Site selection atlas | ● | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ◐ |
| Campaign logistics (cargo manifests) | ● | ○ | ○ | ◐ | ○ | ◐ | ◐ | ○ | ○ | ○ | ● | ◐ |
| Physics and sensor fidelity | ○ (kinematic) | ● | ● | ● | ● | ● | ○ | ○ | ◐ | ● | ○ | ● |
| Open source | ● | ◐ (papers) | ○ | ○ | ○ | ○ | ○ | ● (spec PDF) | ◐ | ● | ◐ | ○ |
| Pre-registration and published negative results | ● | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| Public explainer site for non-experts | ● | ◐ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| External peer review | ○ (internal only) | ● | ○ | ○ | ○ | ○ | ● (NASA) | ● | ● | ● (ICRA) | ● | ● |

Cells marked ◐ for companies are company claims, or are inferred from mission design.

---

## 6. Where LunarHaul genuinely differs (8 differentiators)

1. **Dispatch between owners on NASA's own Moon Base numbers.** LunarHaul is the only open model we found that sets
   lander manifests from the March 2026 plan against a fleet owned by several companies, and compares sole-owner,
   pooled greedy, batched, marketplace and random dispatch. CADRE assumes one owner and an elected leader. Lunar
   Outpost's MARS assumes one operator. Chovet et al. do multi-company mapping, not cargo.
2. **An honest null result on dispatch, located at a regime boundary.** At NASA's cadence, random allocation matches
   or beats the marketplace (E63, E64), because the fleet is idle more than 99 % of the time. The rule matters only
   at about 128 times the load (E70). This directly contrasts with the 17.5 % auction gain over random in the
   coopetitive literature, and explains when markets pay. No competitor publishes this kind of boundary.
3. **Model-checked traffic rules for rovers of different owners.** Model checking of traffic rules is mature for
   road vehicles (UPPAAL Highway Code work) and orbital rules exist (NRHO, Acta Astronautica 2026). We found no
   published, model-checked surface traffic rules for lunar vehicles of different owners, and none that are priced
   in a logistics simulation. Commentary in December 2026 is calling for exactly this.
4. **LRIP, an open message protocol at the application level between owners.** It sits above LunaNet, which covers
   link and PNT services, and alongside LuCCI's command-and-control reference architecture, which has no public
   specification. It has 15 messages plus lost link, clocks, a shared map and integrity checks. The closest public
   proposals are the four-message opinion pieces and the LORS repository.
5. **Integrity across owners, not only signal integrity.** It detects a wrong position reported by another owner's
   vehicle, with a learned detector and baselines. The satellite-navigation community (NLR, ESA, LunaNet) works on
   the user's own protection levels.
6. **Ejecta shielding turned into operations.** Direct-path maps on 5 m LOLA at NASA's pads, berm height bounded by
   the 50 m landing circle, and road closures priced inside the dispatch simulation. Earlier work (Metzger, Lane,
   Batcheldor, Mantovani) established that terrain matters but did not connect it to fleet operations.
7. **One open, integrated stack.** Siting, ejecta, roads, radio, dispatch, traffic and protocol are in one tested
   codebase (CI, verification suites vv5 to vv7) with a public browser site. Every other item in the landscape
   covers one layer.
8. **Research discipline as a product.** Pre-registered hypotheses, several reported "not supported", builders that
   refuse any number not in a results file, source audits, and an explainer for non-experts. We found no equivalent
   practice among the commercial or agency efforts. It is rare in the academic MRTA literature too.

## 7. Where competitors are ahead (honest gaps)

1. **Flight and hardware.** CADRE (flight pending on IM-3), Lunar Outpost (Stargate claimed at TRL 9), Firefly
   (landed 2025) and China (CE-3 to CE-6) have real operations. LunarHaul has none, and every result is simulation.
2. **Fidelity of physics, perception and autonomy.** OmniLRS, Isaac Sim, Space ROS with Gazebo, Moon RACER's LiDAR
   stack, VIPER's RSim and the Lunar Autonomy Challenge twin model wheels, sensors and lighting. LunarHaul's vehicles
   are kinematic and discrete-event.
3. **Authority and adoption.** LunaNet (NASA, ESA, JAXA), the M2M IoWG standards, LuCCI and LOGIC have institutional
   standing. LRIP has no adopters. Without a path into LuCCI, LOGIC or the IoWG, it stays academic.
4. **External peer review.** CADRE, OmniLRS, CBBA, CBS and the NRHO paper are peer-reviewed. LunarHaul's papers have
   had internal referees only.
5. **Decentralised algorithms with proven bounds.** CBBA (50 % bound, asynchronous variants), CBS optimality and
   CADRE's leader election (GHS) have formal guarantees under communication loss. LunarHaul's marketplace results
   are empirical.
6. **Campaign logistics breadth.** SpaceNet and HabNet model cargo flows across the whole campaign, ECLSS
   consumables and Earth-Moon transport. LunarHaul starts at the lander.
7. **Commercial fleet software in practice.** Lunar Outpost's MARS claims operation of heterogeneous fleets at
   scale, and companies hold real telemetry and operations knowledge that LunarHaul lacks.
8. **Site analysis authority.** NASA's Artemis geospatial team, GSFC PGDA, IllumNG and the GRC Lunar Site Analysis
   Software use higher-resolution illumination and operational constraints. LunarHaul's atlas is checked against a
   Space Apps tool, not against NASA's internal analyses.

## 8. Suggested citations and positioning actions

- **Cite and contrast** Chovet et al. 2024 (multi-company auction, +17.5 % over random) in P1 and P3. Explain the
  difference from LunarHaul's null result: the task type and fleet utilisation.
- **Cite CADRE** (arXiv 2502.14803) as the flown reference for multi-agent architecture, and position the
  marketplace between owners against its elected leader.
- **Cite LuCCI, M2M IoWG, LunaNet v5 and NASA/SP-20260001900** as the standards context for LRIP. Consider offering
  LRIP as input to LuCCI or LOGIC.
- **Cite Davis et al. 2026** (NRHO rules of the road) and the UPPAAL Highway Code work as the analogues for P2.
- **Respond to the December 2026 commentary** on lunar traffic rules: LunarHaul already has a checked rule set and
  protocol.
- **Open questions:** the exact content of the Moon Base User's Guide on surface logistics (the PDF was only partly
  indexed); Lunar Outpost MARS evidence; IM-3, CADRE and Griffin-1 launch status after 13 December 2026; full text
  of the Eurasia Review pieces (HTTP 403).
