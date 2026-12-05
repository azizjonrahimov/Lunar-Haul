# Note 11: the literature in depth (second pass, 4 Dec 2026)

Reader: research agent "F". Sources opened on 4 December 2026 local time (5 December 02:00 to 06:40 UTC).
Register: `register/F_literature.csv` (130 rows). This note builds on note 04 (sections 4 to 8) and does not repeat it.

How to read the citations. "p." is the page of the PDF named in section 12. For arXiv and NTRS author versions the
page numbers are those of that version, not of the journal. Text between double quotes is copied from the source.
Where I worked something out myself it is marked "our arithmetic". Reading status is given for every source:
most were read in part by pulling every sentence that carries a number, an equation or a key term from every page,
not line by line. Only two documents were read from first to last line in this pass.

---

## 1. Coverage

| | Count |
|---|---|
| Papers, reports and slide sets in the register | 125 |
| Read in full | 6 (2 in this pass: Anderson et al. 2026; the Batcheldor and Mantovani slides. 4 carried over from note 04 and not reopened: Baima 2024, Chovet 2024, Bienhoff 2026, Krawciw 2026) |
| Read in part (pages named in the register) | 31 (26 full texts opened in this pass, 5 carried over from note 04) |
| Abstract only | 45 |
| Title only | 39 |
| Downloaded or listed, not read | 3 |
| Not identified | 1 (ICES-2024-211) |
| Access routes that failed | 5 |

Google Scholar. One attempt with the gstack browser on the owner's link
https://scholar.google.com/scholar?as_sdt=2007&q=Moon+Base&hl=en . Result: HTTP 429 and the page "Our systems have
detected unusual traffic from your computer network", stamped by the page 2026-12-05T05:20:25Z. Not retried, no other
route into Scholar tried. No result page was recorded. The OpenAlex list in note 04 section 4.0 still stands in for it.

Other blocks, stated plainly.
- OpenAlex: after six single-record lookups every list request (search, title filter, cited-by) returned HTTP 429. The
  response headers showed a daily budget of 1,000 credits at 0 remaining, to reset about 18.6 hours later. Lookups of
  one record by DOI cost nothing and kept working; I used them for abstracts and open-access links. The citation
  chasing the brief asked to do in OpenAlex was therefore done with the Semantic Scholar citations endpoint.
- Semantic Scholar: the paper and citations endpoints answered. The search endpoint returned 429; four requests left
  in one loop before I saw the first result, which is three more than the "one attempt" rule allows. Not used again.
- arXiv API: answered about a dozen title and author queries, then returned 503 and 429. The four novelty queries
  got no answer. PDF downloads worked.
- NASA ADS (now SciX): abstract pages load in the browser; the search page returned "Search error ... Unknown error".
- Publishers that refused both curl and the browser (HTTP 403): ScienceDirect (accepted manuscripts of Fontes 2022,
  Barker 2021, Lamarre 2023, Metzger 2024 and the open-access Menges and Cannon 2026), Wiley (Qiao 2023), ACM
  (Khayatian 2020), MDPI and preprints.org (Melman 2022), the Texas Tech ICES repository (Akin 2023, O'Hara and Matty
  2023). Where an arXiv or NTRS copy existed I used that instead.
- Not found: any paper by "Chinnappan" on Chandrayaan-3 ejecta (Crossref gives Singh et al. 2023 instead); a paper by
  "Mantovani and Vangen" (the NASA policy analysis is by Swiney and Hernandez, and its plume numbers come from Wittal
  et al. 2020 and Fontes et al. 2022); the paper numbered ICES-2024-211.

Indexes that worked: Crossref (bibliographic search), NTRS (search and files), Semantic Scholar (citations by DOI),
OpenAlex (single records), Europe PMC (one search, one full text), the IAF digital library (search and one abstract).

---

## 2. Ejecta and plume

### 2.1 The parameter table

Angles are above the local horizontal. "LM" is the Apollo Lunar Module.

| Source | Launch elevation angle | Speed | Particle size | Mass moved | Lander | How obtained |
|---|---|---|---|---|---|---|
| Immer, Lane, Metzger, Clements 2011 (p. 6, Table 1; p. 9) | "1-3 degrees" in general; by mission 2.6 (Apollo 11), 2.4 (14), 8.1 (15), 1.4 (16), 2.0 (17), "avg 3.3"; Apollo 15 "landed on an inclined surface of about 11 degrees"; a "blow out ... likely greater than 22 degrees" | cites Surveyor III pitting: "300 to 2000 m/s" (p. 2) | dust; "large 10-15 cm sized objects" also moved (p. 1) | not given | LM | Measured: elongation of the lander's shadow on the dust sheet in the descent films |
| Metzger 2024 part 2 (p. 3, 5, 7, 14, 17) | "a flat ejecta cone with ~3° elevation ... and fills the space below that cone"; model uses 3° as "the upper bounding angle" | not given | fines below 10 µm set to 6 % by weight, swept 3 to 12 % | "between 11 and 26 t" per Apollo landing, "4 to 10 times higher than the previous estimate of M = 2.6 t"; "a factor of 2.6 uncertainty" | LM, "mass 7.5 t" at touchdown | Erosion equation calibrated on the brightness of the dust cloud in the Apollo 16 film, altitudes 32 to 15 m; dust first seen "at 31.5 m altitude" |
| Lane and Metzger 2015 (p. 9 to 14) | "approximately 3 degrees" | maximum speed function u(h, D) of engine height h and grain diameter D (their eq. 7) | all sizes through the soil size distribution | "2594 kg" (about 2,600 kg) for Apollo 12; older estimate by Scott 1975 "4500 to 6400" kg | LM; "engine shutoff at 1.5 m altitude" | Optical extinction in the Apollo 12 film plus CFD particle speeds |
| Lane and Metzger 2012 (p. 3, 5) | set by a fitted shape factor, not a single number | fitted horizontal speed for 1 µm grains: 1997 m/s when starting 0.888 m from the nozzle axis, falling to 346 m/s at 6.72 m; for 1000 µm grains: 133.6 m/s at 0.888 m, falling to 1.9 m/s at 6.72 m | 1 µm and 1000 µm shown | not given | LM engine (CFD) | One grain at a time driven by a CFD gas field; closed-form path fitted to it |
| Anderson, Saxena, Metzger 2026, Table 1 (p. 2): earlier work as they list it | Morris 2011: 2.8°; Rahimi 2020: 3.86°; Bo 2021: 3.91°; Fontes 2022: 19°; Lane 2008: 3°; Lane 2010: 15°; Metzger 2008 (observed): 11.8°; Immer 2011 (observed): 3.3°, ">22" | maxima 1700, 2500, 1629.2, 800, 1500, 2380 m/s in the same order; Brownlee 1972 (observed): 2000 m/s | not given | not given | various | Compilation; six models, three observations |
| Anderson, Saxena, Metzger 2026, own runs (p. 6) | 0° to 20° in steps of 0.1° | 10 to 2380 m/s in steps of 10 m/s | not modelled ("the size frequency distribution ... were not included") | not modelled | none (pure geometry) | Ballistic, 2-D, lunar gravity 1.62 m/s², time step 10 ms, start point 0.9 m above the crater's lowest point |
| Fontes, Mantovani, Metzger 2022 (abstract) | "particle angle is nearly constant for small (dp < 100 μm) particles", depends on start radius and altitude | power law in diameter, Gaussian in start radius; maximum 800 m/s per Anderson's table | nine sizes "from 1 μm to 1 cm" | not given | "two lander masses", five hover altitudes | DSMC plume, grains released at rest 0.3 m above ground at 19 radii from 1 m to 10 m |
| Wittal et al. 2020 (p. 3, 6, 8) | all directions (orbital study) | only the band "1.7 km s−1 to 2.3 km s−1" | 10 µm to 10 mm | total ejected mass M = 0.762 M_lander^1.77, both in tonnes; in the band: "594 kg" for a 10 t lander, "6,917 kg" for a 40 t lander | 10 t, 40 t, 100 t | Trajectory integration for 7 days with solar and electric forces |
| Metzger, Li, Immer, Lane 2009 (arXiv 2021; p. 5) | "approximately 1 to 3 degree"; Apollo 15 "between 7 and 11 degrees"; one blast "higher than 22 degrees" | "on the order of 1 km/s"; Surveyor III impacts "between 300 m/s and 2 km/s" | pits "on the order of 100 microns" on Surveyor III | not given | LM | Review of the Apollo film analysis and simulations |
| Watkins et al. 2021 (p. 2) | not given | "reaching up to 3 km/s" | "dust to sand-sized" | not given | LM | White paper; cites Lane 2008 |
| NASA policy analysis 2022 (p. 23) | not given | "up to 2km/s"; studies disagree "by as much as 900m/s" | not given | not given | not given | Policy report citing Wittal 2020 and Fontes 2022 |
| Weisberger et al. 2026, Blue Ghost SCALPSS (p. 12) | not given | "from approximately 0.5 m/s to 3 m/s" for the grains bright enough to image, most "near the surface", two at "roughly 225 mm above the surface" | large enough to be seen by the camera (size not given) | not given | Firefly Blue Ghost (small commercial lander, thruster pairs) | Measured on the Moon, March 2025: stereo streaks, exposure 10 ms, one frame |
| Batcheldor and Mantovani 2022 slides (slides 6, 11) | grid 0° to about 80°; worked example 3° | grid 0 to about 2400 m/s; worked example 400 m/s | not modelled | not modelled | none | Orbital mechanics per particle, matched to terrain profiles |

What the table says in one paragraph. The bulk of the dust leaves in a thin sheet at 1° to 3° (measured on five Apollo
landings). Angles rise when the ground slopes (8.1° on an 11° slope), when thrust changes, and when the nozzle is
very close to loose soil (above 22°, once). Models give maxima from 2.8° to 19°. Speeds run from about 1 m/s for
millimetre grains that start several metres from the nozzle to about 2 km/s for micron dust near it; the only speeds
measured on the Moon during a landing (0.5 to 3 m/s) are for the slow, visible end of the range under a small lander.
The mass moved by one Apollo-size landing is now put at 11 to 26 t with a stated uncertainty factor of 2.6.

### 2.2 Paper by paper

**Anderson, Saxena, Metzger (2026), npj Space Exploration 2:28. Read in full (8 pages).**
- Question: can landing inside a small crater protect things outside it? (p. 1 to 2)
- Craters: 238 profiles drawn by hand from LROC Narrow Angle Camera terrain models of 2 to 5 m per pixel. Table 2
  (p. 6) lists six models (A12LMAS 21 craters, AESTUUM1 63, AITKEN01 55, GRUITHUISE1 64, SCHRODNGR01 26, SPARIM1 9;
  sum 238) although the text says "five". Radii "from 65 m to 630 m". One 2-D slice per crater "along each crater's
  longest axis", origin at the lowest point. Craters steeper than 20° on both sides were left out; those steeper on
  one side only were kept (p. 6).
- Particles: see the table above. No size distribution, no gas, no collisions, no charge, no rotation of the Moon.
  "any ejected regolith burrows into the surface without any rebound and without creating any secondary ejecta" is
  named "a major limitation" (p. 6). Higher angles from a plume-dug pit were left out because "this behavior was not
  observed during the Apollo landings" (p. 6).
- Umbrella zone: "areas where ejecta does not travel or impact, such that there is a gap between the lunar surface and
  the lowest traveling ejecta at that location" (p. 2). Its width is reported at four heights: 1 m ("a small rover"),
  5 m ("the diameter of an ISS module"), 8 m and 16 m (Blue Moon Mk. 1 and Mk. 2) (p. 2).
- Results. Case study, a 1035 m crater: a zone "102 m wide that could completely protect a Mk. 2 Blue moon lander";
  the flat floor (slope under 6°) is "76 m across"; outside the zones "the average impact velocity is reduced by a
  factor of approximately 2" against flat ground (p. 2). Population: every crater with depth to diameter ratio above
  0.164 has a zone at least 1 m tall; below 0.077 none has; 0.181 equals a 20° slope from centre to rim; best
  candidates lie between 0.14 and 0.17 (p. 3). At ratio 0.15 the median zone is "approximately 200 m" for a 1 m rover
  (interquartile 150 to 300 m) and "approximately 100 m" for an 8 m lander (p. 4). The deepest craters (0.20 to 0.25)
  give zones "exceeding 500 m" for rovers and "only 400 m" for a 16 m lander (p. 4). Four craters could hide a 53 m
  Starship HLS but their flat floors are "50 m or less" (p. 3). If no grain leaves above 5°, any crater deeper than
  0.044 would "contain all of the PSI-ejected regolith" (p. 4).
- Use on the ground, in their words: a rover "would then retreat to an umbrella zone and shelter in place while the
  ascent module of the spacecraft launches" (p. 3); landing in craters "could serve as a responsible 'rule of the
  road' for peacefully competing exploration groups" (p. 4).
- Limits they state: 2-D only ("practically no crater in our selected size range is perfectly symmetric in 3-D");
  landings off centre within the 100 m precision not studied; high-resolution terrain of the surroundings needed;
  "much work remains" (p. 4 to 6). Code: github.com/seamusLanderson/lunar_crater_landing_pads; data:
  doi:10.5281/zenodo.19204924 (neither opened).

**Batcheldor and Mantovani (2023), Earth and Space 2022, p. 17 to 26. Abstract; slides read in full (NTRS 20220005413).**
- The paper is behind the ASCE paywall. The abstract: "we couple orbital-based trajectory modeling with the lunar
  digital elevation models from LRO/LOLA to determine fallout locations around potential landing sites in the region
  of the lunar south pole. Limited particle trajectories have been matched to the lunar topography at a spatial
  resolution of 5-m. We demonstrate lunar topography can both prevent ejecta leaving landing site locations and vary
  impact locations by over 100%."
- Slides: each particle is a Kepler orbit (energy and momentum give eccentricity; range, flight time, maximum height);
  Coriolis "largely negligible" for short flights and a polar origin (slide 5). Terrain step: choose latitude and
  longitude, extract terrain profiles at azimuth steps, match trajectories to the profiles, update range and flight
  time, map the azimuths back onto the map (slides 8 to 11). Slide 11 shows the ring where "400 m/s ejecta at 3
  degrees" from "Lat: -89.45, Long: 222.69" first meet the ground, tens of kilometres away. Slide 12: "Ejecta Rings
  Around any Given Landing Site" with CLS01, CLS20 (VIPER) and the pole marked. Slide 7 lists mitigation: lander
  design, pads, berms, "Natural: Topography. Sun angle". Summary slide: "Terrain plays a major role in trajectory
  mitigation and should be considered at candidate landing sites."
- What it does not do, as far as slides and abstract show: no asset heights, no near-field shielding map of a base, no
  pad placement, no traffic. It was presented in April 2022, four years before Anderson et al.

**Metzger (2024) part 1, Icarus 417, 116136 (arXiv:2403.18583). Read in part.**
- Local erosion rate (eq. 16, p. 13; eq. 1 of part 2): rate (kg/m²/s) = soil bulk density × efficiency × (E − E
  threshold) ÷ (soil bulk density × g × ⟨D⟩ + α), and zero below the threshold. E is the kinetic energy flux that
  crosses a plane at height ⟨D⟩ by molecular diffusion, E = ρ v² × (mean thermal speed of the gas molecules) ÷ 12,
  with ρ and v the gas density and speed just above that plane (p. 13). ⟨D⟩ is about 1.5 coarse grain diameters
  (p. 11 to 12). α is the cohesive energy per volume of soil; the experiments gave "0.11 to 0.43 J/m3" for the
  simulant JSC-Mars-1A (p. 11). Cohesion comes "primarily from particles in the 0.3 to 3 μm size range" (p. 1).
- Why it matters to us: no saltation. "eroded particles lifted higher in the boundary layer do not impact the surface
  for kilometers (if at all; some leave the Moon entirely)" (p. 1). Erosion happens in a small radius; the damage
  happens far away.
- Limit: this is an erosion-rate law. It gives no launch angle and no speed. Speeds must come from Lane and Metzger
  (2012, 2015), Fontes et al. (2022) or Morris et al. (2015, 2016).

**Metzger (2024) part 2, Icarus 417, 116135 (arXiv:2403.18584). Read in part.**
- Calibration case: lander "mass 7.5 t representing the J-missions (Apollo 15-17) at touchdown", thrust equal to lunar
  weight (p. 7). Gas field from Roberts' equations ("but not his soil erosion equation, which is incorrect", p. 7).
- Numbers: onset of blowing at 31.5 m altitude; fit over 32 to 15 m (p. 7 to 8). Efficiency "consistently about 0.003
  to 0.004" (p. 14). Soil models: surface density 1100 to 1600 kg/m³ (p. 13 to 14). One model gave a 5.15 m deep
  crater and was rejected (p. 13). Eroded mass 10.7 to 25.7 t across the accepted cases (table, p. 14). Example
  cohesive energy 0.289 J/m³ at 1000 kg/m³ (p. 12).
- Limits (p. 16): "This theory describes surface erosion, not the bulk cratering mechanisms that occur during Mars
  landings, which might occur on the Moon with larger landers thrusting close to the surface." The fines content of
  real lunar soil below 10 µm is poorly known.

**Immer, Lane, Metzger, Clements (2011), Icarus 214, 46 to 52 (NTRS 20130012063). Read in part.**
- Method: camera angle from the ellipse of a crater rim; altitude from the crew's voice call-outs; dust angle from how
  far the lander's shadow stretches on the dust sheet, solved by iteration (p. 3 to 6).
- Numbers: the table above. Apollo 12 could not be measured (Sun "about 5 degrees") (p. 6). Rocks: a "3x4x2 inch
  rock" left under the Apollo 12 engine; two rocks dug out on a rim at Apollo 14 (p. 7). Dust density "a few orders of
  magnitude larger than that predicted by Roberts' model" (p. 7).
- A finding the plan should know: "there are several cases where ejection angle changes with engine thrust" within
  about 30 ms (p. 8 to 9). The angle is not a constant of the site.

**Lane and Metzger (2012). Read in part (preprint with poor character recognition; equations not checked).**
- Gives the path of one grain as height against horizontal distance, for use where time does not matter. For speeds
  "from 100 to 2400 (escape velocity) m/s" gravity "has minimal effect within a radius of 20 to 30 m for smaller
  particles less than 100 µm" (p. 3). Says the surface could be shaped with "shallow circular craters or vertical
  berms to stop the high velocity spray" (p. 2).

**Lane and Metzger (2015). Read in part.** Speed function and mass as in the table. States that "the downward flux of
scattered particles is significant (Immer et al. 2011a)" and that mid-flight scattering matters (p. 9), and that "the
velocity function is likely the source of greatest error" (p. 16).

**Wittal et al. (2020), AAS 20-511 (NTRS 20205003590). Read in part.** Only the fastest dust (1.7 to 2.3 km/s) is
followed, for 7 days. "about ∼10 % of the dust between 1.7 km s−1 and 2.3 km s−1 reimpacts the surface, much of it
near the landing site" (p. 1); such particles "tend to reimpact within ∼100 km" (p. 6). For "an exposed lunar base
occupying 1 km2" and a 10 t lander the number of impacts per landing at distance r (km) is L = 8 r^−1.9: "at 1 km ...
as many as 8 impacts per landing, each with a kinetic energy of ∼23.5 J. At 5 km ... a 37 % chance of impact, at 10
km ... a 10 % chance" (p. 7 to 8). For a 40 t lander the coefficient is 18: "1,800 %, 84 %, and 22 %" at 1, 5 and 10
km. General fit: L = (−0.00085 M² + 0.39 M + 3.9) r^−1.9, M in tonnes (p. 8). These grains come back after long arcs
or orbits, from any direction. Terrain between pad and base does not stop them.

**NASA Office of Technology, Policy, and Strategy (2022), Lunar Landing and Operations Policy Analysis. Read in part.**
- "it is difficult to entirely eliminate the danger posed by plume-ejected debris"; "there is no distance that can
  entirely avoid the possibility of any impacts. Secondary impacts, and thus secondary ejecta, mean that even
  geographic features such as mountains, craters, and berms will not provide absolute protection." (p. 25)
- The measure to use is "energy flux: the total energy transmitted by ejected particles at various distances"; NASA
  should identify "standoff distances from landing sites that will reduce the flux to tolerable levels"; "The landing
  target radius should be combined with the safety distance" (p. 26). Some experts want one simple rule: "all CLPS
  missions should land x meters from currently-operating hardware" (p. 26). No value of x is given.
- "Safety berms and similar naturally occurring features might also be useful in decreasing this safety distance."
  (p. 27) Safety zones could "take into account the geographical and other features of the target site (e.g., the
  presence or absence of ridges, boulders, etc. that could provide physical protection)", with "protective berms,
  landing pads, and siting such objects inside craters" (p. 32).
- On a fixed radius: a rule such as "safety zones should be 2km wide" would be simple "but there is no technical basis
  for such blanket determination" (p. 31).

**Blue Ghost SCALPSS papers (AIAA SciTech 2026; NTRS). Read in part.** First cameras to film a lunar landing plume in
stereo. Images from 30 m altitude; "no clear evidence of onset" at 29 m by eye; streaks at 14 m; descent "roughly 1
m/s", then "about 1.1 seconds to descend the last 0.5 meters" and "roughly at 0.5 m for 2.2 seconds until engine
shutdown"; streaks "still occurring 200-300 ms after engine cut off" (Danehy et al., p. 3 to 7). Speeds as in the
table (Weisberger et al., p. 12). No ejection angle, no onset altitude and no eroded volume are published yet:
"More quantitative analysis of the onset ... is underway" (Danehy et al., p. 4); "Analysis of the SCALPSS 1.1 imagery
is ongoing" (Maddock et al., p. 6). The same cameras fly next on the "Blue Origin MK1 Pathfinder" (p. 6).

**Kemmerer et al. (2026), extended abstract (NTRS 20260004351). Read in part.** A 94 GHz radar measured ejecta in
NASA's Human-Class Lunar Lander Ground Test in the Langley 60-ft vacuum sphere; plate tests on 10 and 11 February
2026 are shown; no speeds are reported. PSI redistributes material "over tens to thousands of meters" (p. 1). The
stated uses of the data include "determining minimum safe distances for surface systems" (p. 1).

**Shielding by fences, berms and terrain: what else exists.**
- Sarwar et al. (2025), abstract: a 1:100 model of a "40-ton lander"; for 50 µm grains the fence first traps the
  stream, then "the trapped grains soon collide with an incoming stream ... and trigger a surge of particle flow in
  the vertical direction"; for 150 µm grains with lossy collisions the "majority of the soil elements are lofted
  above the fence". A wall is not a clean shadow once grains collide.
- Metzger et al. (2009/2021), p. 5 to 6: "Because the ejecta blows at such low angles, it may be economical to build a
  berm around the landing site to block the majority of this spray"; but "If a scour hole forms, then it will ramp
  the ejecta to higher angles and then the larger, slower ejecta will rain down upon the outpost, rendering berms or
  screens ineffective."
- Watkins et al. (2021), p. 4, on the one real case: Surveyor III "was positioned in a crater slightly below the main
  spray of dust from the Apollo 12 exhaust plume. Had Surveyor III been exposed to the direct spray, the damage would
  have been orders of magnitude greater (Immer et al., 2011a)." This is field evidence that terrain shields, and also
  that the shielded object was still damaged.
- Shipley, Lane, Metzger (2014/2023), p. 1: for exhaust gas and cold traps they consider "topographically shielding
  the crater from the direct flux of a lander's ground jet".
- Menges and Cannon (2026), abstract: "Natural Landing Pads", surfaces whose slope, roughness, rock abundance and
  competency limit plume effects, mapped with a weighted index.
- Morris et al. (2012), Zhao et al. (2024), Sarwar and Hasnain (2024): titles only.

### 2.3 What a ballistic model on terrain must assume, and how far the sources disagree

1. Launch angle band. The measured band is 1° to 3° on level ground (five landings). The sources reach 8.1° on a
   slope, 11.8°, 15°, 19° and above 22°. A model must sweep at least 3°, 5°, 11° and 20°, and say that the result for
   20° is the one comparable with Anderson et al.
2. The angle is not fixed by the site: it moves with thrust and with the local slope under the nozzle (Immer et al.
   2011, p. 6 to 9). A pad on sloping or cratered ground raises it.
3. Speed band. 10 to 2380 m/s if size is ignored (Anderson et al.). With size: about 2 km/s for 1 µm, about 100 m/s or
   less for 1 mm, a few m/s for the grains a camera can see. Sources disagree "by as much as 900m/s" on the maximum
   (NASA 2022, p. 23). Speed sets range, not shadow shape, so the choice of maximum range matters more than the
   upper speed. Our arithmetic on flat ground (range = v² sin 2θ ÷ g, g = 1.62 m/s²): at 3°, 100 m/s reaches about
   0.65 km, 300 m/s about 5.8 km, and anything above about 400 m/s leaves a 10 km site.
4. Start point and landing error. Anderson et al. start every path at the crater centre, 0.9 m up. Landing precision
   is 100 m (Artemis requirement) or 50 m (NASA's stated target) (Anderson et al., p. 1, 6). The touchdown point must
   be moved inside that circle and the shadow recomputed. The erosion area itself is several metres across (start
   radii of 1 to 10 m in Fontes et al.).
5. Terrain error. The 5 m LOLA maps carry height errors of "~0.30–0.50 m" RMS and slope errors of "~1.5–2.5°" RMS,
   and hold measured data in "only ~10% of pixels" (Barker et al. 2021, p. 1 to 2). Our arithmetic: at a 3° launch
   angle a 0.5 m height error moves a shadow edge by about 9.5 m; at 1° by about 29 m. Shadows cast by rises of a
   metre or two are inside the noise.
6. What pure geometry leaves out, each with a source that says it matters: collisions between grains in flight
   (Morris et al. 2015 abstract; Lane and Metzger 2015, p. 9; Sarwar et al. 2025); rebound and secondary ejecta
   (Anderson et al., p. 6; NASA 2022, p. 25); a plume-dug pit under a large lander that throws material high
   (Metzger et al. 2009/2021, p. 6; Metzger 2024 part 2, p. 16); the fast dust that returns after long arcs
   (Wittal et al. 2020). The first three add flux inside a geometric shadow; the fourth ignores the shadow.
7. Duration. Dust starts at 31.5 m altitude for an Apollo lander (Metzger 2024 part 2, p. 7); the Chang'e-5 plume
   acted for "∼50 s" (Qiao et al. 2023, abstract); Blue Ghost streaks ended within 200 to 300 ms of cutoff. Direct
   paths inside a few kilometres last seconds to tens of seconds. The fast returning dust arrives over hours to days
   (Wittal et al. followed it for 7 days).

### 2.4 Separation distances in print

| Distance | What it is | Source |
|---|---|---|
| 155 m, "about 160 meters", 180 m | Apollo 12 to Surveyor III (three sources, three values); sandblasting and pitting found | Watkins 2021 p. 4; Metzger et al. 2009/2021 p. 5; Anderson 2026 p. 1 |
| 200 m | "previously proposed base-landing zone separation" | Mueller and King 2008, as cited by Anderson 2026 p. 6 |
| "up to a kilometer" | haul from landing site to base | Akin 2023 (abstract; note 04) |
| ">1,000 m" | "Lander blast ejecta constraints" | NASA Lunar Mobility Drivers and Needs 2024 (note 04) |
| 1 km, 5 km, 10 km | 8 impacts, 37 % and 10 % chance per landing on a 1 km² base, 10 t lander, fast dust only; 1,800 %, 84 %, 22 % for 40 t | Wittal et al. 2020 p. 8 |
| "2 or 3 km" | landing zones from sensitive equipment | Phillips, Simonds, Stump 1992, as cited by Anderson 2026 p. 6 |
| "2km wide" | example of a blanket safety zone, rejected: "no technical basis" | NASA 2022 p. 31 |
| "x meters" | the simple rule experts ask for; x not given | NASA 2022 p. 26 |
| 5 km | lander to habitat, "currently estimated" | Krawciw et al. 2026 (note 04) |
| 65 to 630 m | crater radii that can hide a base; zones of 100 to 500 m | Anderson 2026 p. 4, 6 |
| "square kilometers" | disturbed area expected from Starship-class landers | Qiao et al. 2023 (abstract) |
| "tens to thousands of meters" | reach of redistributed material | Kemmerer et al. 2026 p. 1 |
| 5 m and 20 m (+7 m) | inner and outer pad radii for a 40 t lander | Metzger and Autry 2023 (note 04) |

No source gives a closing time or a duration. No source states a tolerable flux.

---

## 3. Traffic rules and reservations

**Kim, Li, Wang (2025), GLEX 2025. Abstract read on the IAF library page; the three pages are behind sign-in.**
First author's company: ispace, inc. It is a policy paper. It considers "geographic conditions, crew safety, expected
traffic demands, and environmental impacts". On traffic: "how to develop the 'rules of the road' for the Moon,
especially when mobility infrastructures such as highways and railways are constructed. Priority of passage,
direction of mutual bypass, and signals are factors that need to be considered when two or more vehicles are
operating in close proximity. It is suggested that long-standing rules for maritime navigation may be useful". It
also raises liability for crewed and uncrewed craft, and waste and obsolete vehicles. No algorithm, no numbers.

**NASA policy analysis (2022), p. 3 and 21.** NASA's own policy tool for movement: "Ensure our understanding of
navigable pathways between sites of interest is robust; if there continues to be a need to protect these pathways,
identify them as 'transit corridors' and ensure their protection; if fixed facilities must be placed on these
corridors, make their locations known and ensure they do not block mobile assets". Safety zones are "not exclusion
zones" (p. 30): others "are to notify the creator of the zone before entering and consult" (p. 29).

**Dresner and Stone (2008), JAIR 31. Read in part (pages 1 to 20 of 66).** The intersection is "an n × n grid of
reservation tiles"; a car asks for the tiles and times its path needs; the manager simulates the crossing and
accepts or rejects; first come, first served (p. 12). Later fixes: a timeout after a rejected request, current time +
min(0.5, (arrival − now)/2) seconds, which "significantly improve[s] the performance"; a static buffer around the
vehicle; time buffers on tiles, larger on edge tiles (p. 17 to 20). The protocol is built so that "If a message gets
dropped, it can make someone arrive 10 seconds later at their destination, but it should not cause a collision"
(p. 6). A second policy "gives priority to emergency vehicles without significant cost" to others (p. 1).

**Weiszer, Burke, Chen (2020). Read in part (pages 1 to 3 of 23).** Airport taxi routing as a graph with several
parallel edges between two nodes, one per speed profile, each with its own time, fuel and emissions. Two families:
sequential (route aircraft one by one, respecting earlier ones; the QPPTW algorithm is "a modified Dijkstra's
algorithm taking into account reservations of edges") and global (all at once). Considering the interdependence of
aircraft improved taxi time over sequential QPPTW by 0.88 % in earlier work they cite (p. 3).

**Khayatian et al. (2020).** Abstract only (publisher refused). Eleven headings as in note 04.

**Law and policy on safety zones, titles only:** Gilbert (2023), McKeown, Dempster and Saydam (2022), Mrad (2026,
preprint), Harrington and Mishra (2025, "Range safety in a lunar context").

Open: still no published traffic method for lunar surface vehicles. The two documents that touch it (Kim et al.; NASA
2022) are policy. Nothing links a landing to road closures.

---

## 4. Auctions and task allocation

**Dias, Zlot, Kalra, Stentz (2006). Read in part (pages 5 to 9 of the 25-page report version).** Defines a market-based
approach by requirements (a team objective that decomposes; a utility or cost function per robot; a mapping from
team objective to those functions; redistribution by an auction-like mechanism) and places it between fully central
and fully distributed control. Stated weakness: "Perhaps the biggest drawbacks of market-based approaches currently
are the lack of performance guarantees and the lack of formalization in designing appropriate cost and revenue
functions" (p. 9). Team conditions it names: "inconsistent information, unreliable and limited communication,
interaction with humans, and system failures" (p. 9).

**Choi, Brunet, How (2009), abstract.** CBAA and CBBA: "a market-based decision strategy as the mechanism for
decentralized task selection and ... a consensus routine based on local communication as the conflict resolution
mechanism"; "proven to guarantee convergence to a conflict-free assignment" with "provable worst-case performance".

**Gerkey and Matarić (2004), abstract.** The taxonomy of allocation problems and their link to known optimisation
problems.

**CADRE.** Rabideau et al. (2025) as in note 04. de la Croix et al. (2024) is paywalled and on neither NTRS nor arXiv.
New: Cauligi et al. (2026), CRESCENT, the rovers' on-board trajectory optimiser (abstract); Nayak et al. (2025),
the exploration planner (title).

**New reviews that bear on P1.** Neubert and Watson (2026), abstract: 38 papers, 79 systems; "construction and material
transport" systems "remain largely conceptual or limited to simulation-based evaluation"; most work at TRL 1 to 3.
E et al. (2026), "A scenario-driven review of multi-agent cooperation for lunar surface missions", Acta Astronautica:
title only, paywalled, no abstract in the indexes. It is the review most likely to list competing work and it has
not been read.

**Chovet et al. (2025). Read in part (pages 1 to 4 of 32).** Says in terms that "it is expected to have multiple robots
from multiple owners" and that these robots "must keep their independence" (p. 4).

Open: unchanged from note 04. Nine papers cite Baima et al. (2024) and none is a cargo auction. I found no lunar
study that applies CBBA or tests incentives.

---

## 5. Lunar surface logistics

**Gollins and Ho (2024). Read in part.** The word "surface" appears 27 times in 47 pages and never as a transport leg:
payloads have a demand time at the lunar surface node. Its Artemis tables carry an "Unpressurised Crew Rover" of 300
kg and a "Small Pressurised Rover" of 4,000 kg as payloads (p. 24 to 25). This confirms note 04: campaign models stop
at the lander.

**Akin (2023).** Still abstract only; the ICES repository refused.

No queueing or throughput model of surface cargo was found (Crossref: "queueing model lunar surface cargo throughput
lander offloading" returned offloading hardware papers of 2009 to 2010 and lander design papers only).

---

## 6. Site selection

Not obtained in full: Mazarico et al. (2011), Gläser et al. (2014, 2018), Speyerer and Robinson (2013), Koebel et al.
(2012). All are paywalled and have no abstract in the indexes I could reach. They stay title only.

**Barker et al. (2021), Planetary and Space Science 203 (NTRS 20205009660). Read in part.** New 5 m maps for four 16 ×
16 km sites ranked by Mazarico et al. (2011): Site 1 "the connecting ridge between Shackleton crater and de Gerlache
crater", Site 4 on Shackleton's rim, Site 7 a peak near Shackleton, Site 11 on de Gerlache's rim (p. 3). Errors as in
2.3 item 5. "Between Jan. 1, 2024 and Jan. 1, 2026, Site 1 has the most area with average illumination >70% at 1 m
above the surface" (p. 15). The paper shows how height error becomes horizon error and then illumination error.

**Methods, weights and robustness practice in recent work (abstracts).**

| Study | Criteria | How weights are set | Robustness shown |
|---|---|---|---|
| Peña-Asensio, Neira-Acosta, Sánchez-Lozano (2025; online 31 Oct 2024) | surface visibility, lander to astronaut line of sight, shadowed regions, sunlight, direct Earth link, geology, mafic minerals; 1,247 locations in 13 regions | TOPSIS | "Sensitivity analysis confirms the robustness ... despite the MCDM method employed and variations in criteria weightings"; best point in Nobile Rim 2 (84.20156° S, 60.69989° E) |
| Li et al. (2025) | several engineering and science factors, 75° S to 90° S | TOPSIS, "balances subjective and objective considerations" | compared with sites from earlier studies; best small area on the rim of Cabeus B |
| Menges and Cannon (2026) | slope, roughness, rock abundance, surface competency | weighted index | "Monte Carlo sensitivity analysis was applied to vary the weighting", giving "consensus maps" |
| Liu et al. (2025) | Sun and Earth visibility, slope, roughness, hydrogen, iron oxide, gravity, distance to ice | self-organizing map, then random-forest importance | suitable area 9.05 %, 5.95 %, 5.08 % (engineering, science, both); four factors above 10 % weight |
| Feng et al. (2024) | visibility, volatiles, topography, geology | 1-D neural network, SHAP values | candidates "less than 1% of the total study area" |
| Huang et al. (2023) | illumination, Earth communication, slope; 5 m, hourly, 2024 to 2026 | hard limits, area that passes | none stated; Connecting Ridge best light, Malapert Massif and Leibnitz Beta best Earth view, Peak Near Shackleton and Nobile Rim 2 best combined |
| Speyerer, Robinson, Bussey (2025) | landing windows, lighting, Earth line of sight, slope, hazards, thermal, resources | successive constraints | none stated |
| Raya-Armenta et al. (2023) | longest night and "total distance between the sites", 1 to 6 sites, towers 10, 100, 500 m | optimisation | none stated |
| Leone et al. (2023) | water ice, slope, energy, communications, room to expand | expert judgement | none stated |
| O'Hara and Matty (2023) | "view of the sun" to "proximity to spacecraft landing sites"; temperature, radiation, dust | not stated in the abstract | not stated |

Reading of the table. Weighted scores with TOPSIS are the common method. Robustness is shown by perturbing weights
(Peña-Asensio et al.), by Monte Carlo over weights (Menges and Cannon), or not at all. No abstract reports the share
of weightings in which a site keeps rank 1, and none propagates terrain error into the score, although Barker et al.
supply the error model. None has landing ejecta as a criterion except Menges and Cannon (through surface properties)
and O'Hara and Matty (through distance to landing sites and dust).

Open: a score that carries its own uncertainty from the terrain; haul and pad shielding as terms.

---

## 7. Communications, navigation, time

**Edwards et al. (2023), NTRS author version, 12 pages. Read in part (page numbers were not recorded for the
quotes below).** Why 3GPP: "walking EVAs have a range limit of 2 km from
HLS, and LTV-assisted EVAs have a range limit of 10 km", and neither Wi-Fi nor UHF covers 10 km. "3GPP Release 16 ...
is the current baseline for LunaNet". Direct links between users (sidelink, "ProSe") are "not well developed by
industry to date" and should not drive band choice. Spectrum: a LunaNet navigation band at 2.484 to 2.5 GHz and a
radio astronomy band at 2.655 to 2.7 GHz squeeze the candidate band to "30 MHz of usable channels". Range: "Links
capable of supporting two or more video channels for a single user out to 10 km of range are very reasonable given
good terrain", from a model on a smooth sphere. A ray-trace of "a 27.5 km square area of the Shackleton Crater
connecting ridge" used terrain at 55 m. The Nokia demonstration: Band 3, 20 MHz, a "4m-tall base station".

**Zhang et al. (2025), abstract.** With terrain masking at the south pole, eight satellites in elliptical frozen orbits
give a "69% probability of 4 + visible satellites"; a repeat-ground-track set gives 64 %; adding one NRHO satellite
gives 96 %. So a navigation fix is absent about a third of the time with eight satellites.

**Pöhlmann et al. (2024), abstract.** "An analysis of the combination of satellite and cooperative navigation for Lunar
PNT has not been done yet"; they give the first bound. Follow-up at IEEE Aerospace 2025 (title only). This is the
nearest published work to rover-to-rover position sharing in LRIP.

**Ashby and Patla (2024). Read in part.** "56.02 microseconds per day" (p. 1). A clock at the Moon's distance would run
fast by "58.721 µs per day, not including any effect from the gravitational potential of the Moon" (p. 3); the
orbit's eccentricity adds a term of 0.1097 (cos f + e) µs/day (p. 3).

**Kopeikin and Kaplan (2024). Read in part.** Precision "of several nanoseconds"; a monthly term with "an amplitude of
127 µs" between Earth and Moon clocks as seen from the solar-system barycentre, expected to be much smaller in the
Earth-Moon frame (p. 2).

**Melman et al. (2022).** Abstract only again (publisher and preprint server refused).

Open: unchanged. No measured surface-to-surface propagation; no message set between vehicles; sidelink is the weak
part of the 3GPP plan by NASA's own account.

---

## 8. Energy on the shadow map

**Lamarre, Malhotra, Kelly (2023). Read in part (pages 1 to 3 of 20).** A recovery policy: from any state, the action
that maximises the probability of reaching a safe region under random faults; "there is always a non-zero, albeit
small, probability of experiencing a series of faults that violate any deterministic safety threshold" (p. 2).
Tested on Cabeus terrain and light maps. This is the published form of the plan's H22 idea (refuse a job from which
light cannot be reached), for one rover.

**Tanaka and Malki (2024). Read in part (Europe PMC full text).** Reinforcement learning on a "5 m resolution" LOLA map
with limits in the reward: slope 15°, operating temperature 0 to 45 °C, minimum battery 60 %. The test maps are at
"45° latitude and 0° longitude", not at the pole.

**Miao and Wei (2026), Saha (2026).** Abstract only, as in note 04.

**New titles since note 04 (not read):** Li, Luo, Qi (2027); Chen, Wei, Zhang, Lu (2026 and 2025); Chen, Jackson,
Allard, Beltrame (2025). All single-rover planners on the moving shadow map. The field is filling quickly; the fleet
case is still not in any title found.

---

## 9. Citation chasing

Tool: Semantic Scholar citations endpoint (OpenAlex cited-by was out of budget). "Since 2023" means publication year
2023 or later. Abstracts were read through OpenAlex single-record lookups where they exist.

| Central paper | Citing papers, all / since 2023 | Those that touch a lunar base, operations, traffic, ejecta or siting |
|---|---|---|
| Anderson et al. 2026 | 3 / 2 dated | none (an adhesive paper and a materials review) |
| Metzger 2024, parts 1 and 2 | 26 and 20 / 24 and 19 | Kim, Kim, Lee 2024 (survey); Sarwar et al. 2025 (fence); Menges and Cannon 2026; Anderson 2026; Siddiqi et al. 2026; Harrington and Mishra 2025; Ximenes et al. 2024; Jehn and Dreyer 2025 |
| Fontes et al. 2022 | 35 / 32 | Zhao et al. 2024 (crater under the plume); Sarwar and Hasnain 2024 (collisions); Gao et al. 2024 (four engines); Siddiqi et al. 2026 |
| Immer et al. 2011 (Surveyor III) | 124 / 62 | Pan 2023 (dust deposition from landings, walking, rovers); Qiao et al. 2023; Batcheldor and Mantovani 2023; Harrington and Mishra 2025; radar and tomography instrument papers |
| Batcheldor and Mantovani 2023 | 2 / 2 | Anderson et al. 2026 only |
| Baima et al. 2024 | 9 / 9 | Chovet et al. 2024 and 2025; Neubert and Watson 2026; Santos and de Carvalho 2026 |
| de la Croix et al. 2024 (CADRE) | 40 / 40 | E et al. 2026 (review); Nayak et al. 2025; Cauligi et al. 2026 |
| Mazarico et al. 2011 | 379 / 190 (78 matched site, base, path or power terms) | the site-selection set of section 6; Zhang et al. 2025; Pöhlmann et al. 2024, 2025; the planners of section 8; LunarRF |
| Gläser et al. 2014 | 104 / 49 (10 matched) | subset of the above |
| Dresner and Stone 2008 | 1,410 / 391 (13 matched lunar, planetary, rover or mining terms) | none lunar; four on autonomous mine haul trucks at intersections (2024 to 2026) |

What changes our picture.
1. Terrain-matched ejecta mapping existed in 2022 (Batcheldor and Mantovani). Only one later paper cites it.
2. Pan (2023) models dust deposition from repeated rover movements. Note 04 said no such model was found.
3. Siddiqi et al. (2026) compute blast-zone area and regolith trajectories as sustainability metrics: "2–5 times
   larger" than Apollo for modern crew landers.
4. Two 2026 reviews of lunar multi-agent work now exist (E et al.; Neubert and Watson). One has not been read.
5. Reservation methods have not reached the Moon: of 391 papers citing Dresner and Stone since 2023, none matched
   lunar, planetary or rover terms. The live analogue is open-pit mining.

---

## 10. The two novelty questions

Searches run for both questions (4 Dec 2026). Crossref bibliographic search, six phrasings: "lunar landing plume
ejecta topography shielding landing pad siting"; "ejecta shielding terrain landing zone placement lunar base digital
elevation model ballistic"; "landing pad location optimization lunar base ejecta haul distance"; "lunar base site
selection plume ejecta landing pad separation criteria multi-criteria"; "road closure landing ejecta lunar surface
traffic keep-out schedule"; "berm height ejecta blocking lunar landing pad ballistic". NTRS: "ejecta topography
landing site shielding lunar plume"; "landing pad siting lunar base ejecta terrain"; "lunar surface traffic
management"; "berm ejecta lunar landing"; "plume ejecta berm shielding lunar landing pad". IAF digital library:
"plume ejecta terrain shielding lunar"; "landing pad location lunar base ejecta"; "lunar surface traffic rovers right
of way"; "lunar base site selection multi-criteria"; "plume ejecta topography"; "landing pad siting" (all: no
results). Europe PMC: "lunar AND ejecta AND plume AND (topography OR terrain) AND landing" (18 hits; one relevant,
Anderson 2026). Citation chasing of Anderson 2026, Batcheldor and Mantovani 2023, Fontes 2022, Metzger 2024 and
Mazarico 2011. Not available: Google Scholar, OpenAlex search, Semantic Scholar search, ADS search; arXiv search
failed on four of the queries.

**(a) Has anyone computed, on real lunar terrain, where ejecta from a pad can and cannot reach, and used it to place
pads or to decide which roads and sites close during a landing?**

- Computed on real terrain: yes, twice. Batcheldor and Mantovani (2023) matched trajectories to LOLA terrain at 5 m
  around south-pole landing sites and concluded that topography "can both prevent ejecta leaving landing site
  locations and vary impact locations by over 100%". Anderson, Saxena and Metzger (2026) did it in 2-D for 238 real
  craters and mapped the protected zones by asset height.
- Used to choose where to land: yes, in part. Anderson et al. choose craters as landing sites so that a zone beside
  the crater is protected, and state the rover's action during ascent ("retreat to an umbrella zone and shelter in
  place"). NASA's 2022 policy analysis says ridges, berms and craters may shorten the safety distance.
- Used to place a pad for a given base against the haul it causes, in 3-D, with landing error: not found.
- Used to decide which roads and sites close, and for how long: not found. No source gives a time window.
- Verdict: the ejecta shadow map is prior art and must be credited to Batcheldor and Mantovani (2023) and Anderson et
  al. (2026). What appears new is (i) the 3-D map on a base's own terrain with asset heights, landing error and
  terrain error, (ii) pad placement traded against haul, (iii) the closure rule for traffic and its measured cost.
- Confidence: medium for (ii) and (iii) being new; high that (i) has close prior art. Reasons it is not higher: three
  search engines were unavailable; the Batcheldor and Mantovani paper itself and the ASCE, AIAA and IAC proceedings
  are paywalled and thinly indexed; Anderson's code and data were not opened; the corrigendum to Fontes et al. and
  the 2026 review by E et al. were not read.

**(b) Has anyone combined a site-selection score (flat ground, light, Earth view) with landing-ejecta shielding or
with the haul between pad and base?**

- Not found as one method. The nearest pieces: Menges and Cannon (2026) score sites for plume mitigation by surface
  properties with Monte Carlo weights, without light, Earth view, shielding geometry or haul. O'Hara and Matty (2023)
  list "proximity to spacecraft landing sites" and dust among habitat siting criteria (abstract only; method not
  seen). Raya-Armenta et al. (2023) trade the longest night against "total distance between the sites".
  Peña-Asensio et al. (2025) score light, Earth link and visibility with TOPSIS and, separately (2024), compute
  traverses. Anderson et al. (2026) pair crater shielding with flat floor size and rover slope limits and note that
  illumination must be "sufficient". Huang et al. (2023) combine light, Earth view and slope at 5 m.
- Verdict: appears new, with close neighbours that must be cited.
- Confidence: low to medium. Wang et al. (2025), "Where shall we live on the Moon?", Li et al. (2025) beyond its
  abstract, O'Hara and Matty (2023) in full, and the 190 recent papers citing Mazarico et al. (of which I screened
  titles by keyword only) could hold a counter-example.

---

## 11. What this adds for LunarHaul beyond note 04

### 11.1 Parameters to adopt

| Parameter | Value to adopt | Source and page |
|---|---|---|
| Lunar gravity | 1.62 m/s² | Anderson 2026 p. 6 |
| Escape speed (upper speed limit) | 2.38 km/s | Anderson 2026 p. 1 (2373 m/s in Immer 2011 p. 2; 2.375 km/s in Shipley 2023 p. 4) |
| Launch angle, base case | 0° to 3° | Immer 2011 p. 6, 9; Metzger 2024 part 2 p. 3, 5 |
| Launch angle, sweep | 5°, 11°, 20°; report above 22° as not covered | Anderson 2026 p. 4, 6; Immer 2011 p. 6 |
| Speed band | 10 to 2380 m/s, step 10 m/s, for comparison with Anderson | Anderson 2026 p. 6 |
| Speed by grain size (for a damage-weighted variant) | 1 µm: 346 to 1997 m/s; 1 mm: 1.9 to 134 m/s | Lane and Metzger 2012 p. 5 |
| Start height | 0.9 m | Anderson 2026 p. 6 |
| Asset heights | 1 m, 5 m, 8 m, 16 m (and 53 m) | Anderson 2026 p. 2, 3 |
| Landing error to dither the pad point | 100 m, and 50 m | Anderson 2026 p. 1, 6 |
| Landing slope limits | under 6° ideal, up to 15° acceptable | Anderson 2026 p. 6 |
| Terrain error to propagate | height 0.30 to 0.50 m RMS, slope 1.5° to 2.5° RMS | Barker 2021 p. 1 |
| Plume duration for the closure window | about 50 s of plume (Chang'e-5); dust from 31.5 m altitude (Apollo) | Qiao 2023 abstract; Metzger 2024 part 2 p. 7 |
| Mass per landing (for any flux estimate) | 11 to 26 t at 7.5 t lander mass; scaling M = 0.762 M_lander^1.77 | Metzger 2024 part 2 p. 14; Wittal 2020 p. 3 |
| Returning fast dust (not shielded) | impacts per landing on 1 km²: (−0.00085 M² + 0.39 M + 3.9) r^−1.9 | Wittal 2020 p. 8 |
| Check case | crater 1035 m across: 102 m zone at 16 m height, 76 m flat floor | Anderson 2026 p. 2 |
| Reservation timeout and buffers | timeout now + min(0.5, (arrival − now)/2) s; larger time buffer on edge tiles | Dresner and Stone 2008 p. 17 to 20 |
| Radio range planning figure | 10 km for two video channels on good terrain; EVA limits 2 km and 10 km | Edwards 2023 |
| Navigation outage | 4 or more satellites in view 69 % of the time with 8 satellites; 96 % with 9 | Zhang 2025 abstract |

Our arithmetic, for orientation only: Wittal's scaling gives about 27 t for 7.5 t, which sits at the top of Metzger's
11 to 26 t; it gives about 45 t for 10 t and about 520 t for 40 t. These two sources were not built to agree and the
scaling should be swept, not trusted.

### 11.2 Prior work each paper must cite (additions to note 04 section 6.1)

- P4 and the Landing Safety page: Batcheldor and Mantovani (2023) as the first terrain-matched ejecta map; Anderson et
  al. (2026); Immer et al. (2011, both papers); Lane and Metzger (2012, 2015); Metzger (2024, both parts); Fontes et
  al. (2022) and its 2026 corrigendum; Wittal et al. (2020); NASA policy analysis (2022); Sarwar et al. (2025);
  Metzger et al. (2009/2021) on berms; Watkins et al. (2021) for Surveyor III in its crater; the Blue Ghost SCALPSS
  papers (2026); Menges and Cannon (2026); Barker et al. (2021) for terrain error.
- P2: Kim, Li, Wang (2025), now read in abstract; NASA policy analysis (2022) for "transit corridors" and for what a
  safety zone is; Dresner and Stone (2008) with the specific mechanisms we reuse; Weiszer et al. (2020) for
  time-window reservations on edges; Pan (2023) for dust deposition from rover traffic.
- P1: Dias et al. (2006); Choi, Brunet and How (2009); Gerkey and Matarić (2004); Neubert and Watson (2026); E et al.
  (2026) once read; Gollins and Ho (2024) as evidence that campaign models stop at the surface node.
- P3: Edwards et al. (2023) on the weakness of sidelink; Pöhlmann et al. (2024, 2025); Zhang et al. (2025); Ashby and
  Patla (2024); Kopeikin and Kaplan (2024).
- Site finder: Barker et al. (2021); Mazarico et al. (2011); Peña-Asensio et al. (2025); Li et al. (2025); Liu et al.
  (2025); Huang et al. (2023); Menges and Cannon (2026); Raya-Armenta et al. (2023); O'Hara and Matty (2023);
  Speyerer et al. (2025).

### 11.3 Claims we must weaken

1. "A hill in the way stops them, so the far side of the hill is safe" (plan section 3). The sources support "out of
   the direct spray", not "safe". Surveyor III sat below the main spray and was still pitted. Collisions, rebound,
   a plume-dug pit and returning fast dust all put material where straight paths do not go. NASA's own text:
   features "will not provide absolute protection". Wording to use: "no direct path reaches it".
2. "Exposure index 0 ... at every swept parameter set" (H17). At 20° only terrain steeper than 20° as seen from the
   pad casts any shadow (Anderson's 0.181 ratio); at 5° a 0.044 ratio is enough. H17 will pass or fail mainly on the
   angle band. State the result per band, and put the 0° to 3° band first because it is the measured one.
3. "Nobody asks what the vehicles on the ground should do" (plan section 2.2). Anderson et al. do, in one sentence
   (shelter in an umbrella zone during ascent) and as a "rule of the road" for landing sites.
4. "NASA's only printed rule is distance" (plan section 3). NASA's 2022 policy analysis prints more: no blanket
   distance has a technical basis; standoff should follow energy flux; natural features and berms may shorten it.
   The ">1,000 m" figure is a constraint in a white paper, not a rule.
5. "It follows the ballistic approach of Anderson et al. (2026)" (plan section 3). Add Batcheldor and Mantovani
   (2023), who did the terrain matching first and in 3-D by azimuth.
6. Note 04, section 4.3: "no model of dust deposition on base equipment from routine rover traffic". Pan (2023) is
   one. No measured rate exists still.
7. Note 04, section 5 (ii): the content of Kim et al. is now known; it is policy and proposes maritime rules.
8. Site finder, "what no such tool has" (plan section 13.2): say "none found that scores the haul between pad and
   base or pad shielding", and cite the neighbours in section 10 (b).
9. Finding 3 for the site, "A hill can do the work of a kilometre": true for direct paths only, and only if the shadow
   survives the terrain error (a 0.5 m error moves a 3° shadow edge by about 9.5 m, our arithmetic).

### 11.4 Where the reading contradicts or strains PLAN-phase7 sections 2 to 4

- Section 2.2, bullet "Terrain as a shield": incomplete (Batcheldor and Mantovani 2023 missing) and one sentence wrong
  (item 3 above).
- Section 3, part 1: "until each path meets the ground" assumes no rebound and no collisions. Anderson et al. call the
  first "a major limitation". The plan's "What it is not" paragraph names collisions and gas but not rebound,
  secondary ejecta, the pit regime for heavy landers, or returning dust. Add all four.
- Section 3, part 1: the launch point. The plan follows paths "from a pad". The sources need the touchdown point
  dithered by 50 to 100 m and the launch angle raised where the pad ground slopes.
- Section 3, part 2: T1 and T2 have no published values. The only durations in print are about 50 s of plume and a
  dust onset altitude of 31.5 m. T1 and T2 are ours and must be labelled assumed.
- Section 4, H17 and H18: no contradiction, but both depend on a shadow at low angles on a 5 m map with 0.3 to 0.5 m
  height error. A terrain-error sweep belongs in the pre-registration.
- Section 2.1 and the rest of sections 2 to 4: nothing read here contradicts NASA's numbers as the plan states them.

---

## 12. Source list

All opened 2026-12-04 (local). Status words as in the register. "Carried" means read in the first pass and not
reopened.

| Short reference | Identifier | Document date | Status |
|---|---|---|---|
| Akin 2023, ICES | doi:10.32865/2346/94800 | 2023-07 | abstract only |
| Anderson, Saxena, Metzger 2026, npj Space Exploration | doi:10.1038/s44453-026-00045-w | 2026-06-12 | read in full |
| Ashby, Patla 2024, Astronomical Journal | arXiv:2402.11150; doi:10.3847/1538-3881/ad643a | 2024-08 | read in part |
| Baima et al. 2024, ACM SAC | arXiv:2402.06014 | 2024-04 | read in full (carried) |
| Ballouz et al. 2026, preprint | arXiv:2611.16040 | 2026-11-11 | title only |
| Barker et al. 2021, Planetary and Space Science | NTRS 20205009660; doi:10.1016/j.pss.2020.105119 | 2020-10 | read in part |
| Batcheldor, Mantovani 2023, Earth and Space 2022 | doi:10.1061/9780784484470.002 | 2023-01-05 | abstract only |
| Batcheldor, Mantovani 2022, slides | NTRS 20220005413 | 2022-04-26 | read in full |
| Beyer et al. 2025; Barker et al. 2023, Planetary Science Journal | doi:10.3847/PSJ/ae061a; doi:10.3847/PSJ/acf3e1 | 2025; 2023 | title only |
| Bienhoff et al. 2026; Krawciw et al. 2026 | doi:10.1007/s44461-026-00025-8; arXiv:2601.03371 | 2026 | read in full (carried) |
| Cauligi et al. 2026, IEEE TFR (CRESCENT) | doi:10.1109/TFR.2025.3639455 | 2025-12 | abstract only |
| Choi, Brunet, How 2009, IEEE TRO | doi:10.1109/TRO.2009.2022423 | 2009-06 | abstract only |
| Chovet et al. 2024, IEEE CASE | doi:10.1109/CASE59546.2024.10711434 | 2024-08 | read in full (carried) |
| Chovet et al. 2025, J. Intelligent and Robotic Systems | arXiv:2407.03091 | 2025-01 | read in part |
| Danehy et al.; Weisberger et al.; Tyrrell et al.; Maddock et al. 2026, AIAA SciTech (SCALPSS) | NTRS 20250010912; 20250010935; 20250010922; 20250010973 | 2026-01 | read in part |
| de la Croix et al. 2024, IEEE Aerospace | doi:10.1109/AERO58975.2024.10521425 | 2024-03 | abstract only |
| Dias, Zlot, Kalra, Stentz 2006, Proc. IEEE | doi:10.1109/JPROC.2006.876939 (report version on Figshare) | 2006-07 | read in part |
| Dresner, Stone 2008, JAIR | doi:10.1613/jair.2502 | 2008-03 | read in part |
| E et al. 2026, Acta Astronautica | doi:10.1016/j.actaastro.2026.05.046 | 2026-06 | title only |
| Edwards et al. 2023, IEEE Aerospace | NTRS 20220015268 | 2023-03 | read in part |
| Feng et al. 2024; Speyerer et al. 2025; Huang et al. 2023; Zhao et al. 2025; Leone et al. 2023 | doi:10.1109/JSTARS.2024.3407070; 10.1109/LGRS.2024.3487312; 10.1117/12.3010268; 10.3390/rs17071121; 10.1016/j.isci.2023.107853 | 2023 to 2025 | abstract only |
| Fontes, Mantovani, Metzger 2022, Acta Astronautica; corrigendum 2026 | doi:10.1016/j.actaastro.2022.02.016; doi:10.1016/j.actaastro.2025.09.093 | 2022-06; 2026-02 | abstract only; title only |
| Gerkey, Matarić 2004, IJRR | doi:10.1177/0278364904045564 | 2004-09 | abstract only |
| Gilbert 2023; McKeown et al. 2022; Mrad 2026; Harrington, Mishra 2025 | doi:10.1016/j.jsse.2022.12.007; 10.1016/j.spacepol.2022.101504; 10.2139/ssrn.7227278; 10.1016/j.jsse.2025.12.002 | 2022 to 2026 | title only |
| Gläser et al. 2014; Gläser et al. 2018; Speyerer, Robinson 2013; Koebel et al. 2012 | doi:10.1016/j.icarus.2014.08.013; 10.1016/j.pss.2017.07.006; 10.1016/j.icarus.2012.10.010; 10.1016/j.actaastro.2012.03.007 | 2012 to 2018 | title only |
| Gollins, Ho 2024, J. Spacecraft and Rockets | arXiv:2308.00632 | 2024-04 | read in part |
| Immer, Lane, Metzger, Clements 2011, Icarus 214 | NTRS 20130012063; doi:10.1016/j.icarus.2011.04.018 | 2011-07 | read in part |
| Immer, Metzger, Hintze, Nick, Horan 2011, Icarus 211 | doi:10.1016/j.icarus.2010.11.013 | 2011-02 | title only |
| Kemmerer et al. 2026, extended abstract | NTRS 20260004351 | 2026-05-22 | read in part |
| Khayatian et al. 2020, ACM TCPS | doi:10.1145/3407903 | 2020-08 | abstract only |
| Kim, Kim, Lee 2024, Acta Astronautica | doi:10.1016/j.actaastro.2024.11.021 | 2024-11 | abstract only |
| Kim, Li, Wang 2025, IAF GLEX | doi:10.52202/080562-0026; dl.iafastro.directory/event/GLEX-2025/paper/93808/ | 2025-05 | abstract only |
| Kopeikin, Kaplan 2024, Physical Review D | arXiv:2407.04862 | 2024-10 | read in part |
| Lamarre, Malhotra, Kelly 2023, Acta Astronautica | arXiv:2307.16786 | 2023-09 | read in part |
| Lane, Metzger 2012, Particulate Science and Technology | NTRS 20100031187; doi:10.1080/02726351.2011.554968 | 2012-03 | read in part |
| Lane, Metzger 2015, Acta Geophysica | arXiv:1503.00154; doi:10.1515/acgeo-2015-0005 | 2015-04 | read in part |
| Li et al. 2025, Geo-spatial Information Science | doi:10.1080/10095020.2025.2495682 | 2025-05 | abstract only |
| Liu et al. 2025, Remote Sensing | doi:10.3390/rs17091579 | 2025-04 | abstract only |
| Mazarico et al. 2011, Icarus | doi:10.1016/j.icarus.2010.10.030 | 2011-02 | title only |
| Melman et al. 2022, Remote Sensing | doi:10.3390/rs14163942 | 2022-08 | abstract only |
| Menges, Cannon 2026, Acta Astronautica | doi:10.1016/j.actaastro.2026.01.045 | 2026-01 | abstract only |
| Metzger 2024 part 1; part 2, Icarus | arXiv:2403.18583; arXiv:2403.18584 | 2024-03 | read in part |
| Metzger, Li, Immer, Lane 2009 (posted 2021) | arXiv:2104.06248 | 2021-04 | read in part |
| Metzger, Smith, Lane 2011, JGR | doi:10.1029/2010JE003745 | 2011-06 | abstract only |
| Morris et al. 2011; 2012; 2015; 2016 | doi:10.1063/1.3562805; 10.1061/9780784412190.022; 10.2514/1.A33058; 10.2514/1.J054532 | 2011 to 2016 | title only (first two); abstract only |
| Mueller, King 2008; Phillips, Simonds, Stump 1992 | doi:10.1063/1.2844973; NASA conference volume | 2008; 1992 | title only (through Anderson 2026) |
| NASA OTPS (Swiney, Hernandez) 2022 | NTRS 20220015973 | 2022-09-30 | read in part |
| Neubert, Watson 2026, AIAA SciTech | doi:10.2514/6.2026-1920 | 2026-01 | abstract only |
| O'Hara, Matty 2023, ICES | doi:10.32865/2346/94724 | 2023-07 | abstract only |
| Okonkwo et al. 2026, Acta Astronautica | doi:10.1016/j.actaastro.2025.12.032 | 2025-12 | title only |
| Pan 2023, Chinese Journal of Aeronautics | doi:10.1016/j.cja.2023.11.003 | 2023-11 | abstract only |
| Peña-Asensio et al. 2025 (MCDM); 2024 (traverses), Acta Astronautica | doi:10.1016/j.actaastro.2024.10.049; doi:10.1016/j.actaastro.2023.10.010 | 2024-10; 2023-10 | abstract only |
| Pöhlmann et al. 2024, ICASSP; 2025, IEEE Aerospace | doi:10.1109/ICASSP48485.2024.10448057; doi:10.1109/AERO63441.2025.11068411 | 2024; 2025 | abstract only; title only |
| Qiao et al. 2023, JGR Planets | doi:10.1029/2022JE007730 | 2023-06 | abstract only |
| Raya-Armenta et al. 2023; Saha et al. 2023 | doi:10.1016/j.asr.2022.12.048; doi:10.1109/ACCESS.2023.3239303 | 2023 | abstract only |
| Sarwar et al. 2025, AIAA SciTech | doi:10.2514/6.2025-2043 | 2025-01 | abstract only |
| Shipley, Lane, Metzger 2014 (posted 2023) | arXiv:2306.04727 | 2023-06 | read in part |
| Siddiqi et al. 2026, Planetary Science Journal | doi:10.3847/PSJ/ae314f | 2026-02 | abstract only |
| Singh et al. 2023, J. Indian Soc. Remote Sensing | doi:10.1007/s12524-023-01774-1 | 2023-10 | title only |
| Tanaka, Malki 2024, Sensors | doi:10.3390/s24030844 (Europe PMC PMC10857624) | 2024-01 | read in part |
| Wang et al. 2025, Acta Astronautica | doi:10.1016/j.actaastro.2025.09.066 | 2025-09 | title only |
| Watkins et al. 2021, BAAS | arXiv:2102.12312 | 2021-03 | read in part |
| Weiszer, Burke, Chen 2020, Transportation Research C | doi:10.1016/j.trc.2020.102734 (Figshare author copy) | 2020-08 | read in part |
| Wittal et al. 2020, AAS 20-511 | NTRS 20205003590 | 2020-08 | read in part |
| Zhang et al. 2025, Scientific Reports | doi:10.1038/s41598-025-19786-x | 2025-10 | abstract only |

The register lists the remaining items (instrument papers, title-only citing papers, planners, and the sources
carried from note 04). Files of this pass are in the session scratchpad under `dr_f/pdf`, `dr_f/txt` and `dr_f/api`; they are
temporary.

Things to do next, in order of value: obtain the Batcheldor and Mantovani paper and the Fontes et al. paper with its
corrigendum (library access); open Anderson's code and Zenodo data and reproduce the 1035 m crater case; read E et
al. (2026) and Wang et al. (2025); retry Google Scholar and the OpenAlex cited-by lists on another day.
