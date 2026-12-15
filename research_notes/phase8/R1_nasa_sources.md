# R1 — Authoritative engineering inputs for LunarHaul (NASA and other primary sources)

Compiled 13 December 2026. Scope: parameter values a lunar south-pole logistics/traffic/landing simulator should use, with source, URL and date. The repo already has large notes on this (`research_notes/Moon Base/01–13`, `.../plume_ejecta_base_layout.md`, `.../earth_visibility_prior_art.md`). Items already in those notes are marked **[in repo]** and kept short. The focus here is on **new 2026 items, corrections and conflicts**.

Confidence tags: **P** = primary source read (NASA/agency page or peer-reviewed paper fetched or quoted in search snippet from the primary page); **S** = secondary (press, Wikipedia, trackers), use with care; **I** = inferred / my arithmetic.

---

## 0. Top corrections and flags for the simulator (read first)

| # | Issue | What to do | Source |
|---|---|---|---|
| 1 | **"13 candidate regions" is out of date.** NASA cut the 2022 list of 13 to **9** on 28 Oct 2024: Peak near Cabeus B, Haworth, Malapert Massif, Mons Mouton Plateau, Mons Mouton, Nobile Rim 1, Nobile Rim 2, de Gerlache Rim 2, Slater Plain. The repo already uses 9 (README). | Keep 9; cite 13 only as history. | NASA, "NASA Provides Update on Artemis III Moon Landing Regions", 28 Oct 2024, https://www.nasa.gov/news-release/nasa-provides-update-on-artemis-iii-moon-landing-regions/ (P) |
| 2 | **No CLPS landing happened in 2026.** Moon Base I (Blue Moon MK1 "Endurance", Shackleton Connecting Ridge), Moon Base II (Griffin-1 + FLIP) and Moon Base III (IM-3) all slipped to 2027. Scenario years built on NASA's March 2026 year-by-year slides (2026: 2 launches, 2 landers) are already off. | Add a schedule-slip distribution; shift 2026 deliveries to 2027. | Space Review Dec 2026 https://www.thespacereview.com/article/5344/1 (S); Wikipedia Griffin Mission One (citing NASA, Sep 2026) https://en.wikipedia.org/wiki/Griffin_Mission_One (S) |
| 3 | **Launch-vehicle grounding is a real failure mode.** New Glenn NG-3 failed 19 Apr 2026 (payload lost). A New Glenn blew up in a static fire at LC-36 on 28 May 2026; LC-36 is the only New Glenn pad. Return to flight is now targeted for late Jan 2027 (single source). Every Blue Moon MK1 delivery (Moon Base I, VIPER, two LTVs, PROMISE) depends on it. | Model correlated delays: one launcher or pad failure delays every manifest on that vehicle, by about 6–9 months. | Wikipedia "2026 New Glenn rocket explosion" https://en.wikipedia.org/wiki/2026_New_Glenn_rocket_explosion (S); cosmicherald Dec 2026 https://cosmicherald.com/article/blue-origin-new-glenn-launch-pad-rebuild-return-to-flight-december-2026 (S) |
| 4 | **The CLPS landing record is about 1 fully successful landing in 4 (US commercial), or 1 in 6 counting ispace.** IM-1 tipped over (Feb 2024), Blue Ghost 1 fully succeeded (Mar 2025), IM-2 tipped over (Mar 2025), ispace M1 (Apr 2023) and M2 Resilience (Jun 2025) crashed, Peregrine (Jan 2024) never reached the Moon. | Give a per-landing loss/partial-loss probability (see §6); do not assume every landing delivers its cargo. | §6 |
| 5 | **LTV top speed conflict.** NASA's requirement is "max speed 10 km/hr", but NASA's own May 2026 release says Pegasus drives at "more than 9 mph" (>14.5 km/h) and CLV-1 at ">6 mph" (>9.7 km/h) on level ground. | Use 10 km/h as the cap in operations; 5–8 km/h as the planned mean; sensitivity case up to 14.5 km/h. | §1.3 |
| 6 | **LTV mass/payload conflict.** "500 kg maximum rover mass" (Ignition slide 11) vs CLV-1 "about 2,000 pounds" (~907 kg) vs "one-ton lunar rovers by 2028". Crewed payload is 80 kg of samples and tools. Astrolab says FLEX can carry 1,500–2,000 kg. The repo's 0.8–1.6 t "rovers under contract" is not a NASA number. | Treat 0.8–1.6 t as an assumption and label it so; NASA's only stated LTV payload is 80 kg (crewed sortie). | §1.3 |
| 7 | **CLPS 2 awarded (7 Nov 2026)**: 8 providers, 10-year IDIQ, ceiling $10 B; CLPS 1 ceiling raised $2.6 B to $4.2 B. Adds SpaceX, Lockheed Martin, Northrop Grumman and ispace-U.S. as potential lander owners. | More owners for the multi-owner model. | §1.4 |
| 8 | **MoonFall count conflict:** 4 drones (NASA, 26 May 2026) vs 3 (SatNews, Nov 2026) vs "three or four" (Wikipedia). | Use 4 as nominal, 3 as the low case. | §1.5 |
| 9 | **Moon–Earth clock rate: 56.02 µs/day** (full calculation; Ashby & Patla 2024). 58.7 µs/day is the simplified intermediate value; do not use it. The NASA LTC strategy is due 31 Dec 2026; I found no sign it has been delivered. | Use 56.02 µs/day for the secular drift. | §4.4 |
| 10 | **Coverage numbers:** direct-to-Earth (DTE) availability at south-pole sites is 17–43 % a year (LCRNS), not the "50 %" rule of thumb. **[in repo]** | Keep the site-specific DTE computed from terrain; the 50 % figure is a smooth-horizon approximation. | §4.2 |

---

## 1. Programme: Artemis, Moon Base, vehicles

### 1.1 Artemis timeline (as of Dec 2026)

| Item | Value | Source, date |
|---|---|---|
| Artemis II | Launched 1 Apr 2026; splashdown 10 Apr 2026, 8:07 p.m. EDT, off San Diego; crew safe; heat-shield char loss "significantly reduced" vs Artemis I; direct (not skip) entry | NASA blog 10 Apr 2026 https://www.nasa.gov/blogs/missions/2026/04/10/artemis-ii-flight-day-10-re-entry-live-updates/ ; NASA "Initial Artemis II assessments" https://www.nasa.gov/missions/nasa-on-track-for-future-missions-with-initial-artemis-ii-assessments/ (P) |
| Artemis III | Restructured Feb–Mar 2026 into a **crewed Earth-orbit rendezvous and docking test with the commercial landers**, mid-to-late 2027. Not a landing. | NASA "Charts More Reliable Course…" Mar 2026 https://www.nasa.gov/wp-content/uploads/2026/03/going-back-to-the-moon.pdf (P; the PDF also carries a contradictory "Artemis III: first lunar landing 2028" label, flagged by several readers) |
| Artemis IV | **First crewed landing, "early 2028"**; Gateway dropped from this mission (Gateway "paused in its current form", Mar 2026); HLS provider (Starship or Blue Moon MK2) not fixed | Same NASA PDF (P); Wikipedia Artemis IV https://en.wikipedia.org/wiki/Artemis_IV (S) |
| Artemis V | "Late 2028"; about yearly landings after that | NASA Mar 2026 PDF (P) |
| Schedule risk | NASA OIG (Mar 2026): Starship HLS would not have met the former June 2027 date; too early to judge whether either lander can make 2028 | via Wikipedia Artemis program (S) |

**Sim input:** crewed landings at a 2028 start with a heavy right tail (P(slip ≥ 6 months) high). NASA's own stated cadence after that is about 2 a year in Phase 2 ("semi-annual crewed missions") **[in repo]**.

### 1.2 Moon Base plan (24 Mar 2026) — **[in repo, `01_nasa_moon_base_programme.md`]**

Repo numbers confirmed. Phase 1 has ~25 launches, 21 landings and ~4,000 kg of payload. Phase 2 has 27 launches, 24 landings, ~60,000 kg and 7 rovers. Phase 3 has 29 launches, 28 landings, ~150,000 kg and 4 rovers. The CLPS payload class rises to 5 t (Phase 2) and 8 t (Phase 3). Source: Ignition slides, https://www.nasa.gov/wp-content/uploads/2026/03/2-building-the-moon-base.pdf (P). **New since then:**

| Item | Value | Source, date |
|---|---|---|
| Moon Base I | Blue Moon MK1 "Endurance", NET fall 2026 → **early 2027**; payloads SCALPSS + Laser Retroreflective Array; **site: Shackleton Connecting Ridge** | NASA RELEASE 26-046, 26 May 2026 https://www.nasa.gov/news-release/nasa-provides-update-on-moon-base-rovers-landers-missions/ (P); slip: Wikipedia CLPS (S) |
| Moon Base II | Astrobotic Griffin-1 on Falcon Heavy; >1,100 lb (>500 kg) cargo incl. Astrolab FLIP rover (500 kg); NET **Jan 2027**; site Mons Mouton (Aerospace America) vs Nobile (Wikipedia), a **conflict** | NASA 26 May 2026 (P); https://aerospaceamerica.aiaa.org/voyagers-griffin-1-set-to-mark-largest-commercial-lunar-payload-first-u-s-lunar-rover-in-decades/ (S) |
| Moon Base III | Intuitive Machines Nova-C "Trinity" (IM-3), Reiner Gamma (Lunar Vertex); also carries first LCRNS relay sat (Altus-1, per press); slipped to 2027 | NASA 26 May 2026 (P); Space Review Dec 2026 (S) |
| Late-2028 CLPS awards (30 Jun 2026) | Astrobotic $297.9 M for 2 deliveries; Firefly $144.2 M for 1; IM $148.3 M for 1; each carries plume cameras + retroreflector + radiation monitor | Via Satellite 30 Jun 2026 https://www.satellitetoday.com/space-economy/2026/06/30/astrobotic-firefly-aerospace-and-intuitive-machines-win-nasa-lunar-delivery-missions/ (S, reporting NASA) |
| VIPER | CLPS CS-7 to Blue Origin, **$190 M** potential; second Blue Moon MK1; landing needed **by late 2027** for 100-day science window; option exercised only after MK1 flight 1 | NASA 19 Sep 2025 https://www.nasa.gov/news-release/nasa-selects-blue-origin-to-deliver-viper-rover-to-moons-south-pole/ (P) |
| PROMISE rover (JPL, from Curiosity/Perseverance spares) | Blue Origin $94 M base + $140 M option to deliver on Blue Moon MK1; late 2028; cost cap $400 M | Via Satellite 9 Nov 2026 https://www.satellitetoday.com/government-military/2026/11/09/nasa-makes-major-contract-awards-for-moon-base-development/ ; SatNews 9 Nov 2026 (S) |
| Launch/transfer | 6 VADR task orders ≈ **$1.3 B** (Arrow/Quantum Space OTV $185 M; Impulse Space ×2 incl. Terran R + Helios + lander; Blue Origin); SpaceX Starship to launch cislunar comm sats in 2028 | Same, 9 Nov 2026 (S) |

### 1.3 Lunar Terrain Vehicle (LTV) and other rovers

| Parameter | Value | Source, date |
|---|---|---|
| Phase 1 LTV awards | Astrolab **$219 M** (CLV-1, ~2,000 lb ≈ 907 kg, ">6 mph" ≈ 9.7 km/h level); Lunar Outpost **$220 M** (Pegasus, ">9 mph" ≈ 14.5 km/h, up to 1 yr ops, manual/autonomous/teleop); Intuitive Machines (Moon RACER) not selected | NASA 26–27 May 2026 https://www.nasa.gov/news-release/nasa-provides-update-on-moon-base-rovers-landers-missions/ (P) |
| Delivery | Blue Origin **$188 M + $280.4 M option**, two task orders to deliver the rovers to the south pole; LTVs on the surface "by 2028"; 18 months to finalise design and qualify | Same (P) |
| Programme requirements | 2 m × 1.7 m × 1.9 m; **500 kg max rover mass**; slopes **±20°**; **150 h shadow survival**; **10 km/h max**; uncrewed ≥1 yr and **≥800 km**; crewed ≥900 km incl. 100 km crewed | Ignition slide 11 and nasa.gov/ignition **[in repo]** (P) |
| Ops figures | Uncrewed teleop **up to 6 km/day**; **10 km per battery charge**; **80 kg** samples/tools with crew; up to 3 EVAs per mission | NASA "progress update on Moon Base rovers" **[in repo]** (P) |
| PDR | Pegasus passed PDR (Oct 2026); Astrolab PDR by end Dec 2026 | NASA (P) **[in repo]**; autoevolution (S) |
| Pegasus battery | GM production-EV-derived packs | GM 26 May 2026 https://news.gm.com/home.detail.html/Pages/news/us/en/2026/may/0526-gm-technology-pegasus-nasa-artemis.html (P, company) |
| FLEX payload (Astrolab) | 1,500 kg (SpaceNews 2022) vs **2,000 kg** (current Astrolab site); 3 m³ underslung | https://astrolab.space/flex (P, company); conflict flagged |
| Pressurized Rover (JAXA/Toyota "Lunar Cruiser") | Target life **>10 yr / 10,000 km**; 2 crew; ~13 m² (Toyota reports 7 m² pressurised cabin); ~1 t supplies per 2-week sortie; launch ~2031 (Moon Base slides show it in 2031) | Toyota Jul 2023 deck https://global.toyota/pages/news/images/2023/07/21/1330/20230721_01_01_en_2.pdf (P, company); nippon.com (S) |
| VIPER (mobility reference) | Top **0.20 m/s** (0.72 km/h); prospecting **0.10 m/s**; obstacles **15 cm**; slopes **15° nominal, 25–30° possible with more slip**; **"speed made good" 0.8 cm/s** (≈0.03 km/h, including stops); low-power survival **50 h**; total drive up to **20 km**; 100-day mission | NASA VIPER Technical briefing 13 Feb 2025 https://assets.science.nasa.gov/content/dam/science/psd/lunar-science/documents/2025-02-13_VIPER_Updated_Technical_Briefing_Presentation-Shared.pdf ; NTRS VIPER decks (P) |

**Recommendation:** the simulator should separate **top speed** (10 km/h), **cruise speed on graded road** (5–8 km/h, from Apollo LRV averages below) and **speed made good off-road under autonomy/teleop** (the 6 km/day NASA figure implies ≈0.25 km/h averaged over 24 h; VIPER's 0.03 km/h is the science-rover floor).

### 1.4 CLPS landers: masses and cargo

| Lander | Payload to surface | Notes | Source |
|---|---|---|---|
| Firefly Blue Ghost M1 | ~155 kg class; carried 10 NASA payloads | Landed 2 Mar 2025, Mare Crisium; **346 h** of daylight ops (>14 days) + ~5 h into night; **119 GB** returned (51 GB science) | NASA https://www.nasa.gov/news-release/nasa-science-continues-after-fireflys-first-moon-mission-concludes/ (P); capacity figure is company/secondary (S) |
| IM Nova-C (IM-1/2/3) | ~100–130 kg (secondary figures disagree) | IM-2 landed 6 Mar 2025 ~11:30, on side in crater, ended ~13 h later; 250 MB to NASA | NASA 7 Mar 2025 https://www.nasa.gov/news-release/nasa-receives-some-data-before-intuitive-machines-ends-lunar-mission/ (P) |
| Astrobotic Griffin | **625 kg** | NET Jan 2027 on Falcon Heavy | https://www.astrobotic.com/lunar-delivery/landers/griffin-lander/ (P, company) |
| Blue Moon MK1 | **~3,000 kg** (New Glenn 7×2), "significantly greater" on 9×4; height ~8 m; precision landing target **<100 m** | Grounded with New Glenn; first flight early 2027 | https://www.blueorigin.com/blue-moon/mark-1 (P, company) |
| CLPS growth | 5 t class (Phase 2) → 8 t (Phase 3) | Ignition slides **[in repo]** | (P) |
| CLPS 2 | 8 providers (Blue Origin, Firefly, IM, ispace-U.S., Lockheed Martin, Northrop Grumman, SpaceX, Voyager); 10-yr IDIQ, $10 B ceiling; CLPS 1 ceiling $2.6 B → $4.2 B | Announced 7 Nov 2026 | GovConWire https://www.govconwire.com/articles/nasa-10b-clps-2-lunar-delivery-idiq-contract-award (S); Voyager PR https://investors.voyagertechnologies.com/news/news-details/2026/Voyager-Awarded-NASA-CLPS-2-Contract/default.aspx (P, company) |

### 1.5 MoonFall
4 drones (JPL), carried by a Firefly vehicle (Elytra), launch 2028, short hops, image over one lunar day, payloads last "several months" — NASA 26 May 2026 (P). SatNews (9 Nov 2026) says **3** — **conflict**.

---

## 2. Rover mobility numbers

### 2.1 Apollo LRV (the only crewed-rover flight data)

| Quantity | Value | Source |
|---|---|---|
| Distance / drive time | A15: 27.8 km / 3 h 02 m; A16: 26.7 km / 3 h 26 m; A17: 35.9 km / 4 h 26 m | NSSDC "The Apollo Lunar Roving Vehicle" https://nssdc.gsfc.nasa.gov/planetary/lunar/apollo_lrv.html (P) |
| Mean driving speed | **9.2, 7.8, 8.1 km/h** | I (from the row above) |
| Energy | A15 used **52 Ah of 242 Ah** available = **1.87 Ah/km**; prediction was worst-case and pessimistic | Apollo 15 Mission Report §8 https://www.nasa.gov/wp-content/uploads/static/history/alsj/a15/a15mr-8.htm (P) |
| Energy per km | **≈ 67 Wh/km** at the 36 V nominal bus (≈ 0.1 Wh/(kg·km) for a ~700 kg loaded LRV) | I |
| Wheel slip | Wheel power demand "rose rapidly at slips beyond 15–25 %"; **20 % slip** used as the limiting-performance comparison point | Boeing/WES LRV wheel report https://www.nasa.gov/wp-content/uploads/static/history/alsj/PerfBoeingLRVWheelsRpt1.pdf (P) |
| Analysis report | Costes, Farmer & George, *Mobility Performance of the LRV: Terrestrial Studies – Apollo 15 Results*, NASA TR R-401, Dec 1972 (measured vs predicted energy, sinkage vs slip) | https://ntrs.nasa.gov/citations/19730008090 (P; body not read here) |

**Energy model to adopt (I):** E/km ≈ m·g_moon·(C_rr + sin θ)/η, with C_rr ≈ 0.05–0.15 on regolith, η ≈ 0.6 and g = 1.62 m/s². For a 1,000 kg LTV on flat ground this gives ≈ 40–110 Wh/km, consistent with the LRV's 67 Wh/km at ~700 kg. Add hotel loads (avionics, heaters, comms) per hour, not per km. These dominate at low speed and in shadow (VIPER-style rovers).

### 2.2 Regolith trafficability (Bekker / Mohr-Coulomb)

| Parameter | Value | Source |
|---|---|---|
| Bekker set (Lunar Sourcebook Table 9.14) | n = 1; k_c = 1.4 kN/m^(n+1); k_φ = 820 kN/m^(n+2); c = 0.17 kPa; φ ≈ 35° | Heiken, Vaniman & French (eds.), *Lunar Sourcebook*, CUP 1991, ch. 9 (Carrier, Olhoeft & Mendell); quoted via arXiv 2610.30080 (S, which notes known SI-conversion errata in that table) |
| "Apollo best model" strength | c ≈ **0.1–1 kPa**, φ ≈ **30–50°**, strongly dependent on compaction | NASA/Metzger "Lunar Polar Regolith Thermal/Geotech Properties" https://lunarvolatiles.nasa.gov/wp-content/uploads/sites/46/2018/12/Lunar-Polar-Regolith-ThermalGeotech-Properties_Metzger.pdf (P) |
| Bulk density | Top ~15 cm ≈ 1.50 g/cm³, rising to an asymptote ≈ **1.92 g/cm³** with depth | Sourcebook p. 494, via Connolly & Carrier https://ntrs.nasa.gov/api/citations/19910017790/downloads/19910017790.pdf (P/S) |
| New lab data | NASA KSC pressure-sinkage tests (SRR 2025) | https://ntrs.nasa.gov/api/citations/20250003024/downloads/SRR%202025%20Pressure%20Sinkage%20Testing%20FINAL%20Mueller.pdf (P, not read in full) |
| Polar caveat | PSR regolith may be fluffier or icy-cemented; Sourcebook values come from equatorial Apollo sites | Metzger deck above (P) |

### 2.3 Slope limits and night survival

| Item | Value | Source |
|---|---|---|
| LTV slope | ±20° | Ignition slide 11 (P) **[in repo]** |
| VIPER slope | 15° nominal, 25–30° degraded | NASA VIPER (P) |
| VIPER early wheel tests | >50 % slip on 15° slopes (RP-15 wheels); 12 × 1-inch grousers best at 25° | LSIC 2024 VIPER mobility https://ntrs.nasa.gov/api/citations/20240013903/downloads/LSIC_2024-Tech%20Infusion_Panel-VIPER_Mob-HW.pdf (P) |
| Shadow survival | LTV 150 h; VIPER 50 h low-power | above (P) |
| Lunar night at pole | Connecting Ridge longest dark periods **3–5 days** at 2–10 m height; a whole 14.75-day night happens only at lower-illumination sites | Gläser et al. 2014 (§5) |

**Implication:** with 150 h (6.25 d) of shadow survival, an LTV parked on the Connecting Ridge survives its typical darkness (3–5 d) without a heater/RHU recharge. If parked in a crater floor or at a low-illumination site, it does not. The repo's night model should use the terrain illumination of the **parking spot**, not a lunar-day cycle.

---

## 3. Landing plume ejecta — **[mostly in repo, `plume_ejecta_base_layout.md`]**

Summary of values that should be in the simulator, with new 2026 items:

| Quantity | Value | Source |
|---|---|---|
| Ejection angle | **1–3°** above horizontal (Apollo descent-video photogrammetry) | Immer, Lane, Metzger & Clements 2008, NTRS 20130012063 https://ntrs.nasa.gov/citations/20130012063 (P) |
| Surveyor III (Apollo 12 landed ~**155–183 m** away; sources give 160 m and 180 m) | Sandblasting velocity estimates: >100 m/s (SP-284 shadow edges), 300–2,000 m/s (pitting), **400–2,500 m/s** (Immer et al.) — conflict | NTRS 20130012063; ALSJ "Sandblasting Surveyor III" https://nasa.gov/wp-content/uploads/static/history/alsj/UL12Sandblast.html (P) |
| Finest dust max velocity | ≈ exhaust exit velocity: ~3,100 m/s (Apollo hypergolic), ~4,500 m/s (H2/O2) | Metzger & Mantovani 2023 arXiv 2305.12234 (P) |
| Near-escape dust | >2 km/s; ~10 % of the 1.7–2.3 km/s dust falls back, much of it near the site | Wittal et al. AAS 20-511, NTRS 20205003590 (P) |
| Standoff guidance | NASA Apollo-heritage guidance: **2 km** standoff reduces but does not remove damage; exclusion zones of 2 km or 0.5 km depending on asset; NASA KSC (2026): "**No safe scientific or operational standoff distances have been defined**" | NASA 2011 heritage recommendations (via UCF CLASS https://sciences.ucf.edu/class/?p=2216); NTRS 20260002816 (P) |
| Berm / pad | KSC reusable pad: 20 m compacted foundation, 15 m durable surface, berms designed for **6°** ejecta angle; ~20 m spacing acceptable behind a 2.5 m berm for ~625 kg landers | NTRS 20260002816 (P) **[in repo]** |
| **New: Blue Ghost / SCALPSS 1.1** | Plume–surface interaction onset ≈ **15 m** altitude (NASA) vs dust streaks at ~**18 m** (AIAA 2026-1311), a small conflict; ~9,000 descent images; post-landing DEM shows 6 craters, **mean max depth ≈ 15 cm** (single source); erosion volume still being analysed | NASA https://www.nasa.gov/general/nasa-cameras-to-capture-interaction-between-blue-ghost-moons-surface/ ; AIAA 2026-1312 https://arc.aiaa.org/doi/10.2514/6.2026-1312 ; PDS bundle `clps_to_19d_scalpss` https://pds.nasa.gov/ds-view/pds/viewBundle.jsp?identifier=urn%3Anasa%3Apds%3Aclps_to_19d_scalpss&version=1.1 (P) |
| New: PSI testing | NASA vacuum-sphere PSI campaign for human-scale landers (Korzun, Broslawski, Chambers, IPPW-2026); no numbers in abstract | NTRS 20260004959 https://ntrs.nasa.gov/citations/20260004959 (P) |
| New: crater scaling | Data-derived crater-formation scaling (Stubbs & Mehta, SciTech 2026) | https://ntrs.nasa.gov/api/citations/20250011216/downloads/Stubbs_Mehta_Scaling_SciTech_2026.pdf (P, not read in full) |

**Sim input:** keep the 1–3° cone (6° for berm design margin), particle speeds of 100 m/s up to ~2–4.5 km/s by size, and a keep-out radius as a policy parameter (0.5 / 1 / 2 km). Do not present any value as "safe", since NASA itself says none is defined. Moon Base I's SCALPSS on the Connecting Ridge will be the first south-pole PSI dataset (2027).

---

## 4. Communications, PNT and time

### 4.1 Architecture and contracts

| Item | Value | Source |
|---|---|---|
| LCRNS commercial relay | Intuitive Machines, Near Space Network, **10-yr IDIQ, up to $4.82 B** (Sep 2024); planned **5-satellite** constellation; first sat (Altus-1) to ride IM-3 (now 2027), two more on IM-4 | SpaceNews https://spacenews.com/nasa-selects-intuitive-machines-for-lunar-communications-and-navigation-services/ (S); IM FY2025 annual report https://www.sec.gov/Archives/edgar/data/0001844452/000162828026027026/lunr-20251231annualreportf.pdf (P, company) |
| Navigation IOC | South-pole lunar navigation service, incremental; **IOC 2029 with one navigation satellite** | NASA ICG/IOAG LunaNet presentation, Feb 2025 https://ioag.org/Cislunar%20PNT%20Workshop/1a.%20Overview%20of%20Lunar%20PNT%20Frameworks%20&%20Systems%20(Part%20I)/01%20LunaNet%20for%20ICG-IOAG%20CisLun%20PNT%2011-13Feb2025v4.pdf (P) |
| LunaNet Interoperability Spec | **LNIS v5**, NASA–ESA–JAXA, dated **29 Jan 2025**, online 7 Feb 2025; covers LANS (Augmented Forward Signal), frequencies/modulation, signal-in-space error, lunar reference frame and time; v6 in work (ICSIS Rev C to align) | Draft v5 https://www.nasa.gov/wp-content/uploads/2023/09/lunanet-interoperability-specification-v5-draft.pdf ; Gramling/NASA UNOOSA 2024 https://www.unoosa.org/documents/pdf/icg/2024/WG-B_Lunar_PNT_Jun24/LunarPNT_Jun24_01_01.pdf (P) |
| DTN | Bundle Protocol v7 = IETF **RFC 9171** (Jan 2022); LTP = RFC 5326; LunaNet's network layer is DTN-based **[in repo, `03_comms_protocol_security.md`]** | https://www.rfc-editor.org/rfc/rfc9171 (P) |
| 2028 relays | SpaceX to launch cislunar comm sats on Starship in 2028 (Cislunar Communications Deployment Demonstration) | Via Satellite 9 Nov 2026 (S) |
| Moon Base Phase 1 | "2 lunar orbital comm satellite constellations" | Ignition slides **[in repo]** (P) |
| ESA Moonlight / Lunar Pathfinder | Pathfinder NET Nov 2026 per ESA, but its ride (Blue Ghost M2) slipped to 2027 | ESA BSGN https://bsgn.esa.int/service/lunar-pathfinder/ (P); Wikipedia Blue Ghost Mission 2 (S) |
| Surface network | NASA Glenn Lunar Surface Relay: 10 m mast, 3GPP/LTE coverage "out to 10 km depending on terrain", Wi-Fi ~300 m | Scardelletti et al. ICSSC 2023, NTRS 20230013361 (P) **[in repo]** |

### 4.2 Earth visibility — **[in repo]**
DTE coverage 17–43 % a year by site, 80–86 % with one relay and 100 % with DTE plus two relays (Esper et al. 2025, LCRNS, https://ntrs.nasa.gov/api/citations/20250003321/downloads/LCRNS_Esper_257.pdf (P)). The "Earth below horizon ~14 days per month" rule (Scardelletti 2023; JPL Jun et al. 2025) is a smooth-limb approximation. NASA HLS site screening drops areas with <25 % Earth visibility (Dwyer Cianciolo 2024, NTRS 20240009596 (P)).

### 4.3 Latency
One-way light time = 1.19 s (perigee 356,400 km) to 1.36 s (apogee 406,700 km); mean ≈ 1.28 s (I; from NASA Moon fact sheet distances https://nssdc.gsfc.nasa.gov/planetary/factsheet/moonfact.html (P)). A relay hop adds ≤0.03 s of light time (I). Realistic teleop round-trips are **2.5–3 s + ground/processing**, and DTN store-and-forward adds minutes to hours when no contact exists. The repo's existing latency table (Litaker) remains appropriate.

### 4.4 Lunar time

| Item | Value | Source |
|---|---|---|
| White House directive | OSTP memo **2 Apr 2024**: NASA (with Commerce, DoD, State, DOT) to deliver an LTC implementation strategy **by 31 Dec 2026**; traceable to UTC, scalable, resilient | SpacePolicyOnline https://spacepolicyonline.com/news/what-time-is-it-on-the-moon-ostp-wants-to-know/ (S, quoting memo) |
| Status | No public evidence (as of 13 Dec 2026) that the strategy has been delivered | searches, this brief |
| Clock rate | Lunar-surface clocks run **≈56.02 µs/day fast** relative to Earth's geoid (averaged over a lunar orbit), with periodic terms of order ±0.5 µs (Ashby & Patla); intermediate "satellite" estimate 58.7 µs/day; Kopeikin & Kaplan agree on ~56 | Ashby & Patla, *AJ* 168, 2024, doi:10.3847/1538-3881/ad643a; NIST 12 Aug 2024 https://www.nist.gov/news-events/news/2024/08/what-time-it-moon ; CGSIC slides https://gps.gov/cgsic/meetings/2024/patla.pdf (P) |
| IAU | IAU 2024 Resolution II defines Lunar Coordinate Time (TCL); CGPM consideration Oct 2026 (outcome reported inconsistently) | AIP FYI https://www.aip.org/fyi/lunar-time-standard-taking-shape (S) |
| Reference frame | Separate OSTP memo (18 Dec 2024) on lunar reference systems, also with a 2026 deadline | lunartime.org (S) |

**Sim input:** a rover clock model with secular drift of 56.02 µs/day plus oscillator noise. For logistics timing it is negligible (≈20 ms/yr). For PNT and two-way ranging it matters (1 µs ≈ 300 m). **[in repo, `01_positioning_and_time.md`]**

---

## 5. Illumination and thermal

| Quantity | Value | Source |
|---|---|---|
| Connecting Ridge (Shackleton–de Gerlache) | Sunlit **92.27 %** at 2 m and **95.65 %** at 10 m above ground, over a 19-year precession cycle; longest darkness typically **3–5 days** | Gläser et al. 2014, *Icarus* 243:78 (20 m/px LOLA DTM) https://ui.adsabs.harvard.edu/abs/2014Icar..243...78G (P) |
| Shackleton rim (Kaguya) | Best point **86 %** of the year; two points <10 km apart are collectively lit **94 %** | Bussey et al. 2010, *Icarus* 208:558 https://ui.adsabs.harvard.edu/abs/2010Icar..208..558B (P) |
| LROC WAC | Portions lit "up to 90 %"; **nowhere permanently illuminated** ("no peak of eternal light" at the south pole) | LROC "Islands in the Dark" https://www.lroc.asu.edu/images/1105 (P) |
| LOLA south pole (Mazarico 2011) | Best south-pole value ~90 % (LOLA) vs 86 % (Kaguya low-res) vs 78 % (Kaguya high-res) — **resolution conflict** | Mazarico et al. 2011, *Icarus* 211:1066; AGU 2010 abstract https://ui.adsabs.harvard.edu/abs/2010AGUFM.P51C1447Q (P) |
| Gridded data | NASA GSFC PGDA "Lunar Polar Illumination" product (LOLA-based, average illumination and Earth visibility maps) | https://pgda.gsfc.nasa.gov/products/69 (P) |
| PSR temperatures | Cryogenic regions extend beyond PSR outlines; LCROSS impact site ~**38 K** subsurface; PSR minima **~25 K**; Faustini isolated minima ~**23 K** (−250 °C) | Paige et al. 2010, *Science* 330:479, doi:10.1126/science.1187726; Diviner team https://www.diviner.ucla.edu/science (P) |
| Cold-trap area | ~**13,000 km²** poleward of 80°S at <110 K (5,300 km² north) | Williams et al. 2019 (via secondary) (S) |
| Pole/tower power | Towers ≤20 m: up to ~55 MW at >70 % illumination (whole south pole) | Ross et al. 2023 *Acta Astronautica* 211:616 **[in repo]** (P) |

**Sim input:** illumination is height-dependent (+3.4 points from 2 m to 10 m at the ridge), so solar-array mast height should be a parameter. Darkness at the best sites comes in 3–5-day blocks, not 14-day nights. The README's E67–E69 site atlas already uses a terrain-based method; check that the "survive the night" rule is per-site.

---

## 6. 2024–2026 mission results → failure modes to simulate

| Mission (date) | Outcome | Failure mode | Source |
|---|---|---|---|
| ispace M1 HAKUTO-R (Apr 2023) | Crashed | Altitude estimate error over crater rim (software rejected valid sensor data) | ispace (S, well known) |
| Astrobotic Peregrine (Jan 2024) | Propellant leak, never attempted landing | Propulsion valve failure in transit | NASA (S) |
| IM-1 Odysseus (22 Feb 2024) | Landed ~30° tilt, leg broke; ~7 days ops | Laser rangefinder unusable (safety switch not enabled), NASA NDL lidar used ad hoc; lateral velocity at touchdown | IEEE Spectrum https://spectrum.ieee.org/lunar-landing-intuitive-machines (S) |
| Blue Ghost M1 (2 Mar 2025) | **Full success**; 346 h ops; 10/10 payloads; 119 GB | Ended at sunset (no night survival) | NASA (P) |
| IM-2 Athena (6 Mar 2025) | On its side in a crater **~250 m (820 ft) or >400 m (1,300 ft)** from the Mons Mouton target (NASA gives both); batteries flat ~13 h after landing; PRIME-1 drill not used; LRA did not power on | **Altimeter (laser) signal noise/distortion + low-Sun lighting at ~160 km from the pole** → bad altitude → lateral motion, tip-over; shadowed resting place → no power | NASA 7 Mar 2025 https://www.nasa.gov/news-release/nasa-receives-some-data-before-intuitive-machines-ends-lunar-mission/ (P); IM post-mortem via The Register 14 May 2025 https://www.theregister.com/2025/05/14/intuitive_machines_postmortem/ (S) |
| ispace M2 Resilience (5 Jun 2025, Mare Frigoris) | Hard landing; last data at ~**192 m (630 ft)** altitude with high descent rate | **Laser rangefinder delayed valid measurements** (beam incidence/reflectivity among 4 candidate causes) | Space.com https://www.space.com/space-exploration/launches-spacecraft/private-japanese-moon-lander-crashed-due-to-laser-errors-ispace-says (S, reporting ispace) |
| New Glenn NG-3 (19 Apr 2026) and static-fire explosion (28 May 2026) | Payload lost; pad LC-36 badly damaged | Launch-vehicle failure and **single-pad** dependency → all MK1 missions slip | §0 #3 (S) |
| 2026 CLPS manifest | **0 landings** in 2026 (3 planned) | Schedule slip | §0 #2 (S) |

**Recommended stochastic inputs (I, from the table):**
- P(landing fully nominal) ≈ 0.3–0.5 for a first or second flight of a lander type, rising with heritage. P(tip-over / partial loss) ≈ 0.25. P(total loss) ≈ 0.25.
- Sensor-driven failures (rangefinder/altimeter) dominate. Low-Sun south-pole lighting raises the risk (IM-2), so south-pole landings should carry higher risk than equatorial ones (Blue Ghost, Mare Crisium).
- **Landing dispersion:** IM-2 missed by 250–400 m, IM-1 by ~1.5 km. Blue Moon MK1 targets <100 m. Use 100 m (precision class) and 400 m+ (CLPS heritage) cases. This matters for pad keep-out and road closures.
- A tipped or shadow-trapped lander = cargo stranded or partly recoverable. The simulator should allow "cargo on surface but not offloaded/accessible".
- Schedule slip per mission: median ~6–12 months against the plan a year out (all three 2026 Moon Base missions slipped ≥3–6 months; Artemis landing went from Sep 2026 → 2028).

---

## 7. Conflicts register

| Topic | Values | Sources |
|---|---|---|
| Candidate regions | 13 (Aug 2022) vs **9** (Oct 2024) | NASA |
| Artemis III | "first landing 2028" label vs LEO docking test 2027 | NASA Mar 2026 PDF (internal inconsistency) |
| Moon Base I date | NET fall 2026 (NASA May) vs early 2027 (Sep 2026 trackers) | NASA vs Wikipedia/NSF |
| Griffin-1 site | Mons Mouton vs Nobile | Aerospace America vs Wikipedia |
| LTV top speed | 10 km/h (req.) vs >14.5 km/h (Pegasus) | NASA vs NASA |
| LTV mass | 500 kg max vs ~907 kg (CLV-1) vs "one-ton" | NASA vs NASA vs press |
| LTV payload | 80 kg (crewed, NASA) vs ~800 kg (Nat Geo "requirement") vs 1.5–2 t (FLEX) | NASA / secondary / Astrolab |
| MoonFall | 4 vs 3 drones | NASA May vs SatNews Nov |
| IM-2 miss distance | ~250 m (820 ft) vs >400 m (1,300 ft) | both NASA (caption vs text) |
| Surveyor III particle speed | ~40 m/s (early shadow) / >100 m/s / 300–2,000 / 400–2,500 m/s | SP-284; Immer et al. |
| Apollo 12–Surveyor distance | 155 / 160 / 180 m | various NASA/KSC papers |
| PSI onset altitude (Blue Ghost) | 15 m vs ~18 m | NASA vs AIAA 2026-1311 |
| Lunar clock rate | 56.02 vs 58.7 µs/day | Ashby & Patla full vs simplified |
| Best south-pole illumination | 86 % / 90 % / 92.27 % / 95.65 % | depends on DTM resolution and height above ground |
| DTE fraction | ~50 % (smooth limb) vs 17–43 % (terrain, yearly) | Scardelletti/JPL vs Esper (LCRNS) |
| Nova-C payload | ~100 kg vs ~130 kg | secondary |
| FLEX payload | 1,500 kg vs 2,000 kg | SpaceNews 2022 vs Astrolab site |

---

## 8. Gaps (not resolved here)
- TR R-401 measured LRV energy/slip tables not read (only Apollo 15 Ah totals).
- Lunar Sourcebook Table 9.14 not read directly (only via a secondary paper that notes unit errata).
- Official Blue Ghost and Nova-C payload capacities were not found on primary pages.
- NASA LTC strategy (due 31 Dec 2026): no public release found.
- CLPS 2 lander mass classes (small/medium/heavy) not published in the coverage found.
- SCALPSS 1.1 erosion volume still in progress (AIAA 2026-1312 says so).
