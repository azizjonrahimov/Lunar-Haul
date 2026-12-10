# Phase 7 plan: LunarHaul for NASA's Moon Base (4 Dec 2026, LEAD)

## 0. In one paragraph
NASA renamed and re-planned its lunar surface programme on 24 March 2026: the **Moon Base**, three phases, 73
landings, about 214 t of cargo, many makers' vehicles on one site. We read NASA's own documents and the literature
(four notes in `research_notes/Moon Base/`). They state the demand, ask in writing for "a marketplace for lunar
logistics" and "shared standards that support autonomy", and stop there: no rule for who hauls what, how vehicles
share a route, how a landing zone is closed and reopened, what a rover does on a lost link, or what vehicles say to
each other. Those are our three papers. Phase 7 does four things: (1) finishes the Phase 6 leftovers; (2) rebuilds
the site so a 12-year-old can follow it; (3) re-runs our headline results on NASA's 2026 numbers; (4) adds one new
method, **terrain-aware landing closures and pad siting ("hide behind the hill")**, and carries all of it into the
papers (P1, P2, P3 revised; P4 new).

## 1. What the owner asked for (4 Dec 2026, verbatim in `.team/inbox-frontend.md`)
1. Continue where we stopped and finish every open item.
2. The website: professional design; the words tested, modelled, verified and the like removed; more interactive and
   illustrative; 3D visuals and illustrations; every page renamed for what it does; pages shortened; clear to a
   12-year-old who knows nothing about the Moon.
3. Continue the research by learning from: the Moon Base Challenge research guide, nasa.gov/moonbase, its
   solicitations and learning resources, the architecture white papers, NTRS, TechPort, Google Scholar. Go deeper on
   both the technical and the concept side; try to invent something new and useful for the Moon Base.
4. Update the research papers with the new results.
5. Use the frontend and backend terminals; write this plan in detail after the reading. All terminals on Fable 5.2.

## 2. What the reading found (sources and page references are in the notes; nothing here is from memory)
Notes: `01_nasa_moon_base_programme.md` (NASA pages, the April 2026 User's Guide, the Ignition slides, the SCaN
paper), `02_architecture_white_papers.md` (35 white papers listed, 16 read in full, ADD Rev C), `03_ntrs_and_techport.md`
(NTRS and TechPort; arriving), `04_literature_and_challenge.md` (the research method, the challenge rules, literature
by topic, a novelty check).

### 2.1 NASA's plan in numbers (note 01 sections 2 to 5; note 02 section 8a)
| | Phase 1 (2026-2028) | Phase 2 (2029-2032) | Phase 3 (2033-2036) |
|---|---|---|---|
| Landings | 21 (2, 9, 10 a year) | 24 (5, 6, 7, 6) | 28 (6, 7, 7, 8) |
| Cargo to the surface | about 4,000 kg | about 60,000 kg | about 150,000 kg (up to 38 t a year) |
| Lander classes | under 100 kg, 500 kg, 2 t; crew landers | CLPS to 5 t; crew landers | CLPS to 8 t; heavy cargo; 500 kg return |
| Crew | two landings in 2028 | twice a year | continuous |
| Sites | 1 | 3 | 3 to 5 or more |
| Vehicles NASA names | VIPER, 2 LTVs, 4 MoonFall drones, PROMISE | "7 rovers" incl. the 15 t pressurized rover | "4 rovers", habitats |
| Relay coverage | 50 % | over 90 % | 99 % |
| Position knowledge (3 sigma) | 50 m | 25 m | 10 m |
| Surface network | direct to Earth first | Wi-Fi / 3GPP, about 10 km | same, wider |
Vehicle limits: LTV 10 km/h, slopes of 20 degrees, 150 h in shadow, 10 km per charge, 6 km a day when driven from
Earth, 800 kg of uncrewed cargo. Pressurized rover 3.5 km/h, 15 degrees, 3,000 kg cargo. Haul distance from landing
point to point of use: 50 to 5,000 m, with "Lander blast ejecta constraints (>1,000 m)". Earth is in view from the
pole about half of each month; teleoperation latency up to 14 s. The lunar time-scale function is unallocated.
Phase years differ between NASA documents (the web pages say 2029 and 2032 as boundaries); we use the year-by-year
slides and say so.

### 2.2 What nobody has published (note 02 section 8c, note 04 sections 5 and 6)
- Who hauls which cargo when several owners share the surface (NASA: "Fostering a marketplace for lunar logistics").
  Prior work to cite: Baima et al. 2024 and Chovet et al. 2024 ran a two-robot, two-owner auction for mapping cells.
- How vehicles share a route: nothing for the Moon beyond a three-page policy paper (Kim, Li, Wang 2025; not yet read).
- A landing keep-out expressed in time and tied to traffic: nothing. Distances in print run from 200 m to 2-3 km and
  ">1,000 m"; none is a time window; NASA says its plume predictions are "largely qualitative and uncertain".
- Terrain as a shield: Anderson, Saxena and Metzger (2026) show that landing in a small crater leaves shielded
  "umbrella zones". They ask where to land. Nobody asks what the vehicles on the ground should do, or sites pads at a
  real base against haul cost.
- A rover message standard that works with no Earth link: nothing; LunaNet does not cover surface mobility.
- Dust and road wear as a shared cost; fleet charging on the moving shadow map; a shared incident record: nothing
  (and no measured dust rate exists, so any model would be parametric).

### 2.3 Where our own defaults differ from NASA's 2026 plan (note 01 section 8.1)
Landings a year (ours 5 / 8 / 11; NASA 2-10, 5-7, 6-8, shifting from small to heavy landers); nine sites (NASA 1, 3,
3-5+); fleets of 3 / 6 / 9 (NASA: named vehicles by year, one-year life in Phase 1); night as a speed multiplier
(NASA: survival limits in hours per vehicle); the README's "15 t habitats" (NASA's 15,000 kg is the pressurized
rover); links (relay outage and no navigation signal are the normal case in Phase 1, not a fault).

## 3. The new method: terrain-aware landing closures and pad siting ("hide behind the hill")
**The idea in one sentence a child can check.** When a lander comes down, its engine sprays sand and stones outward
almost flat along the ground; a hill in the way stops them, so the far side of the hill is safe, and a pad placed
behind a rise can sit much closer to the base than a flat-ground rule allows.

**Why it matters.** NASA's only printed rule is distance (">1,000 m"), and distance is what costs: our own result
is +35 % delay of urgent cargo per kilometre between pad and base (E20). A rule that uses the ground itself can keep
the base safe at a shorter haul, and it tells vehicles where to wait on landing day instead of sending them a
kilometre away. With 21 to 28 landings a phase plus crew ascents, this is used about once a fortnight.

**The four parts.**
1. *Ejecta shadow map* (`lunarsim/atc/ejecta.py`, opt-in). From a pad on the real 5 m terrain, follow ballistic
   paths (vacuum, lunar gravity, the Moon's curvature) over a band of launch angles and speeds taken from the
   published work, in every direction, until each path meets the ground. A place is *exposed* if any path passes
   through the height of an asset standing there; its *exposure index* is the share of paths that do. Parameters,
   each with its source, each swept: launch angle band, speed band, range limit, asset height, lander class.
   It follows the ballistic approach of Anderson et al. (2026) so the two can be compared.
2. *Landing-day closure rule* (R5-T, a variant of the existing rule R5). Sites and road segments close from
   T1 before touchdown to T2 after only if they are exposed (within the range limit); shadowed ones stay open. A
   vehicle inside an exposed stretch drives to the nearest shadowed point on its route, not to the radius. Ascents
   close the same way. The radius rule (R, T) stays as the baseline.
3. *Pad siting.* For every place a pad could stand (slope and roughness limits as in `place_pads`), the haul
   distance to the base and the exposure of every fixed asset; the best trade-offs (the Pareto front); the nearest
   pad that leaves every fixed asset in shadow.
4. *The cost to traffic*, in the engine, at NASA's cadence: delay of urgent cargo, kilometres and energy, road-hours
   closed, vehicle-hours spent sheltering, and the count of vehicle-steps inside an exposed place during a window
   (which must be zero under both rules).

**What it is not.** It is geometry on terrain with published launch conditions. It does not predict erosion mass or
damage; it has no measured lunar plume data behind it (NASA has none either); particle collisions and gas flow near
the nozzle are ignored. Every paper and the site say so.

## 4. Pre-registered hypotheses (the exact tests go to `paper/atc/PREREG7.md` before any run)
H17 terrain shields: at least one candidate pad within 1,000 m haul of the base leaves every fixed base asset with
    exposure index 0, at the default parameters and at every swept parameter set.
H18 closer pads pay: moving the pads from the radius-rule distance (1,000 m) to the nearest zero-exposure site cuts
    the mean delay of urgent cargo in the Phase 2 Moon Base scenario by at least 15 % (paired by seed, 95 % interval
    excludes 0).
H19 closures cost little either way: at the Phase 1 cadence the delay of urgent cargo under the terrain rule equals
    that under the radius rule within 5 % (equivalence test), with fewer road-hours closed under the terrain rule
    and zero exposed vehicle-steps under both.
H20 the marketplace under NASA's numbers: in the Phase 2 and Phase 3 Moon Base scenarios the marketplace delivers
    urgent cargo sooner than each owner using its own vehicles (paired interval excludes 0); in Phase 1 (two LTVs,
    6 km a day) the two are equal within 10 %.
H21 NASA's rover count: with the Phase 3 cadence (38 t a year) and haulers of 1,500 kg, four haulers keep the
    backlog at the landers bounded over a simulated year.
H22 (stretch) no rover left in the dark: a dispatch rule that refuses any job from which the vehicle cannot reach
    light or a charge point inside its shadow limit removes every stranding at a delay cost under 5 %.
Failed hypotheses are reported as failed. Baseline first: every new rule is run beside the rule it replaces.

## 5. Experiments
| # | What | Runs | Output |
|---|---|---|---|
| E60 | Ejecta shadow maps for the two baseline pads and a grid of candidate pads on the Connecting Ridge; checks against a flat plane, a wall (closed form) and one crater case from Anderson et al. | geometry only; parameter sweep | `results/E60_ejecta_shadow.json`, map arrays for the site |
| E61 | Pad siting: haul distance against exposure for every candidate; the engine at the radius-rule pads and at the nearest zero-exposure pads | 30 seeds, paired | `results/E61_pad_siting.json` (H17, H18) |
| E62 | Landing-day closures: terrain rule against radius rule (R 200 m, 1 km, 2 km; T sweep) at NASA's cadence, landings and ascents | 30 seeds x 3 phases, paired | `results/E62_closures.json` (H19) |
| E63 | The Moon Base scenario pack MB-1, MB-2, MB-3 and the headline comparison of dispatch rules on it, with a random-allocation rule added (the baseline of Baima et al.) | 30 seeds x 3 phases x 6 rules | `results/E63_moon_base.json` (H20) |
| E64 | How many haulers: fleet size 1 to 8 x payload class 800 / 1,500 / 3,000 kg x phase; backlog at the landers | 30 seeds | `results/E64_fleet_sizing.json` (H21) |
| E65 | (stretch) The safe-return rule with NASA's shadow limits (150 h, 10 km per charge) | 30 seeds | `results/E65_safe_return.json` (H22) |
| E66 | (stretch) Cargo custody messages in LRIP (hand-off receipt, proof of delivery) replayed on E54's contact plans | replay | `results/E66_custody.json` |

## 6. The Moon Base scenario pack (B-124)
`data/scenarios/MB-1.json`, `MB-2.json`, `MB-3.json`, built by a small generator with every value traced to a note
section in a `sources` block. One representative year per phase: 2028 (10 landings: 3 small, 3 medium, 4 crew-class),
2031 (7: 3 medium, 1 heavy, 3 crew-class), 2035 (7: 2 medium, 2 heavy, 3 crew-class); cargo per year scaled to the
phase totals (about 1.3 t, 15 t, 38 t); lander payload classes 100 kg, 500 kg, 2 t, 5 t, 8 t; sites 1, 3, 5; fleets
from NASA's named vehicles (Phase 1: 2 LTVs at 800 kg; Phase 2 adds utility haulers at 1,500 kg and one pressurized
rover at 3,000 kg; Phase 3 keeps four haulers); speeds 10 km/h and 3.5 km/h; slopes 20 and 15 degrees; link
coverage 50 / 90 / 99 %; position error 50 / 25 / 10 m; teleoperation 6 km a day in Phase 1. Where NASA gives no
number (job sizes inside a lander, owners' shares) the value is ours, marked assumed, and swept. The existing
P1/P2/P3-default scenarios do not change: old results stay reproducible.

## 7. Work packages
### BACKEND (order; each is opt-in, default paths byte-identical, new results files only)
- B-123 the Phase 6 leftovers (PR #6): the lost wake-up fix, the lost-link return in the engine (both readings),
  one re-stamp. [in progress]
- B-124 the Moon Base scenario pack and its generator; schema and `lunarsim validate` pass; one seed of each runs.
- B-125 `lunarsim/atc/ejecta.py`: the shadow map, its three checks (plane, wall, crater), parameter table with
  sources (read Anderson et al. 2026 in full; Metzger 2024 part 2), tests. E60.
- B-126 pad siting on the terrain and the engine comparison. E61.
- B-127 the terrain closure rule R5-T in the plume model and road layer (opt-in `plume.mode = "terrain"`). E62.
- B-128 the headline comparison on MB-1..3 with the random-allocation rule. E63. Then fleet sizing. E64.
- B-129 site data: `site/data` exports for the Landing Safety scene (exposure texture per pad, the pad candidates,
  the Pareto points), the Moon Base numbers table (every value with its source URL), E63/E64 cards.
- B-130 verification rows for Phase 7 (`lunarsim/vv7.py`, `results/vv_phase7.json`).
- B-131 (stretch) the safe-return rule, E65. B-132 (stretch) custody messages, E66.
### FRONTEND (order)
- F-82 the site rebuilt (a to g): names, words, length, design system, 3D scenes. [in progress]
- F-83 "The Moon Base" page (`/moon-base/`, first in Systems or its own nav item): NASA's plan in plain words, the
  three phases as one scene the visitor scrubs through (landings, cargo, vehicles and links grow), each number with
  its NASA source in the popover. Data from B-129.
- F-84 "Landing Safety" page (`/landing-safety/`, in Systems): the pad as a lamp: where its "light" falls the
  spray reaches, the shadows are safe. The visitor drags the pad over the real terrain and watches the safe places
  and the haul distance change; a second view plays a landing day with vehicles moving into shadow.
- F-85 Findings: the six cards (section 9). F-86 Publications with P4; About gains "How we do research" from the
  eight-step method. F-87 quality pass and the deploy check.
### LEAD
- The four research notes checked and committed; PREREG7; this plan.
- Papers: P4 new; P1, P2, P3 revised (section 8); an internal referee round on P4; PDFs.
- A source audit of P1-P3 against the eight-step research method (note 04 section 1): every number has a primary
  source with its document ID; "Artemis Base Camp" becomes "Moon Base" with the date of the change; NTRS IDs added.
- Commits, the changelog, the pull request. The owner merges.

## 8. Papers
- **P4 (new)**: *Hide Behind the Hill: Terrain-Aware Landing Closures and Pad Siting for a Moon Base with Many
  Landers.* Problem (NASA's distance rule and what it costs), the method (section 3), E60-E62, limits, the
  proved / tested / assumed table, a plain-language summary. Built like P1-P3 (`paper/p4/build_p4.py`, values from
  results files only).
- **P1** (job sharing): the Moon Base framing and NASA's sentence on a logistics marketplace; related work gains
  Baima 2024, Chovet 2024, CADRE (Rabideau 2025, de la Croix 2024), Ho 2024, Bienhoff 2026; the random-allocation
  baseline; E63 on NASA's numbers (H20); E64 as "how many haulers".
- **P2** (rules of the road): related work gains Dresner and Stone 2008, Khayatian 2020, Weiszer 2020, Kim et al.
  2025 (named as not read unless obtained), Metzger 2024, Anderson 2026; rule R5-T in brief with a pointer to P4;
  the lost-link return in the engine (e2) replaces the sentence that says it was not run.
- **P3** (vehicles, network, market): NASA's 2026 link, position and time targets beside what LRIP assumes; the
  sizing of the fleet at NASA's cadence; e2; the value-of-time sweep is already in.
- Every paper keeps its "Use of AI tools" section and its honest opening line (simulation, replay or calculation on
  assumed inputs; nothing measured on the Moon).

## 9. The six findings the site will show (wording for a 12-year-old; numbers fill in from files)
1. Sharing rovers gets urgent cargo there sooner than every owner using only its own.
2. Distance is what costs: each extra kilometre between the landing pad and the base slows urgent cargo by about a third.
3. A hill can do the work of a kilometre: pads behind a rise can sit closer and still keep the base out of the spray. (new)
4. A few simple road rules stop rovers from blocking each other, at a small cost in time.
5. Rovers can keep working when Earth is out of sight, if they pass messages hand to hand and agree on what to do when a link drops.
6. How many cargo rovers the Moon Base needs, year by year. (new)
A finding that fails its test is shown as it came out, in the same plain words.

## 10. Rules for this phase (in addition to PLAN-phase5 section 2 and PLAN-phase6 section 2)
- The research method of note 04 section 1 is the checklist: a focused question; primary sources first; each source
  judged for date, relevance, authority, accuracy, purpose; zero uncited numbers; one citation style; document IDs.
- NASA documents from before 24 March 2026 are read as the earlier plan and labelled so.
- The site drops the tag words; it does not drop the truth. One plain sentence stays on every page: the numbers come
  from computer simulations; nothing here has flown. Papers keep their full proved / tested / assumed tables.
- Web pages are opened with the gstack browser. No pirate sources; paywalled work is cited from the abstract and marked.
- The Moon Base Challenge (student competition, paper due 22 Feb 2027) is used as a research guide. Its rules require
  U.S.-based student teams with a coach, the students' own work and a statement of AI use. Nothing in this phase is
  written as an entry. If the owner wants one, that is a separate decision with those rules in view.
- Machine: 8 GB shared by three sessions. Heavy jobs single-process in the foreground, chunks under 9 min, 0.8 GB
  free before each chunk; one dev server; one browser tab.

## 11. Milestones
M13 notes 01-04, this plan and PREREG7 committed; F-82b (design system, names, words) on screen.
M14 B-123 landed (PR #6 content); the Moon Base scenario pack (B-124); F-82c-d (Home, Explorer, Systems pages).
M15 the ejecta shadow map and its checks (B-125, E60); pad siting (E61); F-83 The Moon Base page.
M16 the closure rule (E62); the headline comparison and fleet sizing on NASA's numbers (E63, E64); F-84 Landing Safety.
M17 P4 written; P1-P3 revised; referee round; PDFs; F-85/F-86.
M18 verification rows, the quality pass, the changelog, the pull request for the owner to merge.

## 12. Risks and what we do about them
- The terrain may not shield (H17 fails): then the finding is that this site needs distance or a built berm, with
  the map showing why; the berm height that would create a shadow is computed instead.
- Closures may cost nothing either way (E20 already found the fleets absorb them): then the value of the method is
  pad siting, and the paper says so.
- The launch-angle and speed bands are uncertain: every result is shown across the swept band, and the conclusion is
  stated only where it holds across it.
- Compute: E62 and E63 are the heavy ones (about 540 and 540 engine runs); at about 7 to 20 s a run they fit, in
  chunks. An estimate above 2 h is reported before the run.
- The site rebuild is large: it lands page by page behind redirects, so the old addresses never break.

## 13. Addendum, 4 Dec (evening): two more instructions from the owner
**13.1 Read everything first.** "Look into and learn from each and every one" of the links, find every resource
inside them, study each, "then continue our research based on that; first do this". A second, exhaustive reading
pass is running; every resource is logged in `research_notes/Moon Base/register/` (read in full, read in part,
failed with the reason). Notes 05 (LuCCI, LunaNet and LRIP), 06 (every resource linked from the challenge pages),
07 (the whole NASA Moon Base site: all news, Ignition decks, podcast, solicitations, learning resources), 08 (the
remaining white papers, the full ADD, all gaps), then 09 (NTRS in full), 10 (TechPort in full), 11 (literature,
with Google Scholar if its block lifts), 12 (LOLA, the ephemeris and site selection). BACKEND's research tasks
B-124 to B-130 are on HOLD until the reading is done and this plan is revised from it (sections 2 to 6 may change).

**13.2 The site finder.** The owner sent a poster and a 20-second clip of a "Lunar Navigator" app (frames in
`.team/drafts/reference_site_explorer/`, not for publication) and asked that its sources be studied and the same
be applied to this project "as it shows in the video". What it shows: the south pole as a 3D cap coloured by flat
ground (green) against steep ground (orange), with switchable layers (landing score, flat ground, long-term
sunlight, long-term Earth view, the same for a mission window); named sites (Mons Mouton, Haworth, Connecting
Ridge, Nobile Rim 1 and 2, Malapert Massif, de Gerlache Rim, earlier and planned landings); three weight sliders
(terrain safety, power, direct-to-Earth) and a score S = (4 flat + 3 sun + 3 earth) / 10; a ranked site table; a
site dossier (slope map and histogram within 2 km, share of flat ground, sunlight and Earth-view shares, longest
night and longest Earth blackout, "when to land" hour by hour over 12 lunar months); a robustness figure (rank 1
in 82.6 % of 40,000 weightings and slope limits); six checks against real data; sources NASA LOLA and JPL DE421.
We build our own version on the methods this repository already has (LOLA 80 m polar DEM and 5 m site DEMs, SPICE
with DE440 and the Moon's mean-Earth frame, the terrain-horizon method of `tools/illumination` and `tools/comms`):
- **E67 (BACKEND B-133)**: the south-pole site atlas: layers, NASA's candidate regions and landed or planned
  missions (coordinates from NASA or PGDA sources only), per-site metrics, the score with adjustable weights,
  rank robustness over 40,000 weightings and slope limits, and at least six checks against published data. It is
  descriptive (no hypothesis); its definitions are added to PREREG7 before the first run. It then gains what no
  such tool has: logistics terms from our own work (haul terrain between pad and base, and whether a shielded pad
  exists nearby, from E60/E61) for the sites that have 5 m terrain.
- **F-88 (FRONTEND)**: the "Base Site Finder" page: the 3D cap, layers, pins, three sliders in plain words (flat
  ground, sunlight, can see Earth), a ranking that reorders as the sliders move, a dossier per site, a "how sure"
  view, sources. Our design system, our words; nothing of the reference's branding.
- It joins the research as the regional half of P4's question: the site finder says where a base could stand; the
  ejecta shadow map says where its pads go once it stands there.

## 14. Plan, second version: what the full reading changed (4 Dec 2026, late night; written before any Phase 7 hypothesis test)
The owner asked that every source be read before the research continues. Thirteen notes now sit in
`research_notes/Moon Base/` and seven registers in `register/` list 4,429 resources with their status. Where this
section and sections 2 to 6 disagree, this section rules.

### 14.1 What was read, and what was not
| Register | Source | Found | Read in full | Read in part |
|---|---|---|---|---|
| A | every resource linked from the Moon Base Challenge pages | 181 | 91 | 28 |
| B | NASA's Moon Base site: all pages, 61 news items, Ignition decks, the podcast, solicitations | 1,335 (204 on the subject) | 79 | 70 |
| C | architecture white papers (35 of 35), ADD Rev C, technology and data gaps | 179 | 52 | 21 |
| D | NTRS: the title search paged to the end (4,764 records), 99 documents opened | 1,440 | 22 | 45 |
| E | TechPort: 21,230 records filtered, 100 project records read | 1,044 | 76 | 24 |
| F | scholarly literature | 130 | 6 | 31 |
| G | the site navigator's sources (products, papers, landings) | 120 | 54 | 38 |
Not done, said plainly: Google Scholar refused this network on all four attempts (HTTP 429); the literature rests on
Crossref, OpenAlex, arXiv, NTRS and Semantic Scholar's citation lists, and most papers there were read from the
abstract. 33 of 61 NASA news items were read through a fact filter. 57 pages of the ADD are unread. NASA's LuCCI
requirements (M2M-43025), the HDL requirements, the EHP ground rules and the LTV concept of operations are not
public. Several key papers are paywalled (Fontes 2022, Immer 2011, Mazarico 2011, Koebel 2012, ICES-2024-211).

### 14.2 The correction that matters: terrain shielding is not new
Section 2.2 said nobody had asked what vehicles on the ground should do or sited pads against haul cost. Wrong.
- Batcheldor and Mantovani (2023, presented 2022) matched ejecta paths to LOLA 5 m terrain at south-pole landing
  sites and found topography "can both prevent ejecta leaving landing site locations and vary impact locations by
  over 100%".
- Anderson, Saxena and Metzger (2026) did it in two dimensions for 238 real craters and say a rover should "retreat
  to an umbrella zone and shelter in place".
- NASA Kennedy has an internal ballistic tool, LUNEXT (TechPort 146625), run for a landing on the Connecting Ridge
  ("ejecta velocity of 1 km/s and angle of 3°"), and a base layout built on shielding, the Lunar Innovation Park
  (NTRS 20260000624, 20260000627): pads about 20 m apart behind 2.5 m berms in pits 0.8 m deep, with a stand-off of
  at least 8 m behind a berm for secondary ejecta.
- NASA's 2022 policy analysis (NTRS 20220015973) says a blanket safety distance has "no technical basis", proposes
  energy flux as the measure, says the landing target radius is added to the safety distance, and says natural
  features and berms "might also be useful in decreasing this safety distance" but "will not provide absolute
  protection".
- The Moon Base programme manager (podcast, August 2026): the base must be "at least a mile away" from the landing
  site, and berms are wanted "so they don't have to be so far".
So ">1,000 m" is one printed figure among several (155 to 180 m observed damage; 200 m; 1 km "a common
assumption"; 2 km around Apollo sites; 3.5 km; 5 km; about 20 m with berms).

### 14.3 What P4 can still contribute (each stated as "we found none", with the search named)
1. An **open, reproducible** exposure map for a base's own terrain in three dimensions, with asset heights, the
   landing circle and the terrain's own error, checked against what is in print: the LUNEXT Connecting Ridge case,
   Anderson's crater thresholds (depth to diameter 0.164 always shields a 1 m object, 0.077 never), a wall.
2. A **closure rule in time** for roads and sites, and what it costs traffic at NASA's cadence. No source gives a
   closing time or a tolerable flux; ours are labelled assumed and swept.
3. **Pad siting traded against haul**, with two baselines: distance (1 km) and NASA's berm layout (tens of metres).
   Natural terrain matters most early: the excavator that builds berms flies "No earlier than 2029".
4. **Watch points**: places in view of the pad yet out of the direct spray. NASA's concept of operations sends
   rovers "outside of the plume impingement and landing accuracy zones to video descent and landing" and flags that
   being out of the plume yet in view "may be difficult" (FWD-EHP-10033-011).
5. **Shelter that still has a radio link**: a shelter point behind a rise may also be radio-dark.
6. **Pads are used up**: a lander left in place makes its site "unavailable for future use"; siting must count it.

### 14.4 Words and parameters that change
- "Exposure index 0" means **no direct path reaches the place**. It does not mean safe. Not modelled, and said so
  wherever a result is shown: secondary ejecta thrown off the shield, grain collisions that loft particles over an
  edge, fast dust that returns from any direction (Wittal 2020: 1.7 to 2.3 km/s), plume gas, relief that channels
  the plume, the lander's flyover path. NASA's 8 m stand-off behind a shield is adopted as a minimum.
- Launch angle bands, each reported on its own: **0 to 3 degrees** (the measured core: Apollo 11, 14, 15, 16, 17 at
  2.6, 2.4, 8.1, 1.4, 2.0), **0 to 6** (NASA's design angle), **0 to 12** (the limit a 2.5 m berm covers in NASA's
  layout), **0 to 20** (Anderson's range); one blow-out above 22 degrees is noted, not modelled.
- Speeds 10 to 2,380 m/s (Anderson's range), with NASA's published case (1 km/s at 3 degrees) as a named run.
- Asset heights fixed in advance: 2 m (rover), 4 m (habitat and lander body), 6 m (extended solar array), 20 m
  (solar mast), 30 m (radio tower). A hill that hides a rover will not hide a tower.
- Landing circle 50 m (NASA's target, technology gap 1101) and 100 m; terrain height error 0.5 m (Barker et al.
  2021 give 0.30 to 0.50 m RMS for the 5 m maps; 0.5 m moves a 3 degree shadow edge by about 9.5 m).
- "No measured lunar plume data" becomes "no measured ejecta speed or angle from the Moon": flight imagery exists
  (SCALPSS on Blue Ghost, March 2025; visible grains at 0.5 to 3 m/s), and ground tests began in 2026.

### 14.5 The scenario pack (B-124), corrected
- Haulers: about 2,000 kg cargo and carrier on pallets in Phase 2; about 4,000 kg modules in Phase 3 (NTRS
  20260006979). The LTV carries 800 kg at full and 1,600 kg at reduced performance (2025 logistics briefing).
- Lander classes in NASA's words: 500 kg; three tonnes; five to eight tonnes; 15 to 100 tonnes.
- Driving from Earth: about 1 km a day before autonomy is checked out, 6 km a day after; 10 km per charge.
- Links: direct to Earth 17 to 43 % of the time at polar sites; one relay 80 to 86 %; the relay build-up 75, 85,
  95, 98 % (all "to be reviewed"); no relay satellite launched by November 2026.
- Darkness: 300 to 350 hours or more. First crew: two people, six or seven days. Cargo hauling on pallets is hoped
  for "at the beginning of phase two"; landers offload their own cargo; rovers do not self-load.
- NASA's own numbers disagree in places (21 landings in Phase 1 against "up to 30 robotic landings starting in
  2027"); the pack names both and uses the slides.

### 14.6 The other papers
- **P1**: NASA asked industry the question itself (CLPS 2.0): "mobility-as-a-service (e.g., fixed-price per
  distance/mass) or is another model recommended?". Three NASA-funded university projects on robot teams for lunar
  cargo began in September 2026 (single owner, TRL 2): concurrent work to name. The swarm state-of-the-art report is
  a spacecraft survey and is not cited for markets.
- **P2**: the 2022 policy analysis ("transit corridors" 20 to 40 m wide, safety zones that "are not exclusion
  zones"); Kim, Li and Wang (2025) is policy only (priority of passage, bypass direction, signals); the orbital
  rendezvous standard's keep-out sphere as a precedent; NASA's phrase "rules of the road". Lost link is a NASA
  requirement with no procedure: the LTV must "execute all critical functions without communication with Earth".
- **P3**: done for LuCCI (note 05). Add RAPID and PLUMMRS (NASA's operator-to-robot messages and plan ledger),
  shortfall 1543, 5G sidelink, the frame clash (relay broadcast in the principal-axis frame, surface exchange in
  Mean Earth, up to 875 m apart), LunaNet 1.0 removing the surface sections.
- **Site finder**: "what no such tool has" becomes "none found"; nearest are Menges and Cannon (2026), O'Hara and
  Matty (2023), Raya-Armenta (2023).

### 14.7 Order of work from here
BACKEND: B-134 (road set), B-133 cut 2 (the checks), the rest of B-123 (the stamp; memory is free now), then
B-124 to B-130 with the changes above (GO given in the inbox). FRONTEND: F-82d to g, F-88b, F-83, F-84 with the
new wording, F-85 to F-87. LEAD: the papers follow each result; P4 is written around section 14.3; a referee round.

### 14.8 Who would know better than we do
The reading names the teams whose work ours sits beside: NASA Kennedy Swamp Works (the ejecta tool and the berm
layout), NASA Ames (rover autonomy and the one "lunar operations coordination" project), the USC and Oregon State
groups with JPL (robot teams for cargo), NASA Langley's plume instrument team, NASA Goddard's terrain team. Any
contact with them is the owner's decision.

## 15. Addendum, 5 Dec: the whole Moon, Publications, Home, and the network
The owner (5 Dec, 00:20): the Base Site Finder for the entire Moon's surface with the same instruments; Home as the
default leading page; the Publications page updated (it still showed the previous version); then on with the
simulation, the network training and the research.
- **E68, the whole-Moon site atlas** (B-136, LEAD's agent; PREREG7 section 11; page F-90). Global flat ground from the
  LOLA gridded elevation model, sunlight and Earth view from the published polar maps and from the ephemeris on a
  smooth Moon elsewhere, an optional "ice nearby" criterion at weight 0, every landing as a pin, both polar caps.
  The page says in plain words that with the three default needs flat near-side plains score highest, and why the
  poles matter anyway.
- **Publications** (F-91): four cards, PDFs served by the site itself (P1-P3 PDFs rebuilt 5 Dec from the current
  HTML). **Home** (F-92): the page everything leads to and from.
- **The network** (B-135, LEAD's agent, after B-125 frees the memory): our own small skyline network, so the When
  step can answer for any point on the map, not only the named places. Exact skylines from the 80 m elevation model
  at random points as training data; split by terrain blocks so no test terrain is near training terrain; compared
  with the simple methods it replaces (coarse terrain alone, no terrain, a linear model); reported with where it
  helps and where it does not; exported for the browser (ONNX, as the Phase 6 network was). Registered in PREREG7
  before training. Its code lives outside `lunarsim/` (`tools/site_atlas/`, `experiments/phase7/nn/`), so the
  results stamp of the E50 / E54 families does not move for it.
- **Simulation and research**: unchanged order. BACKEND: B-134, B-133 cut 2, the rest of B-123, B-124, B-126 to
  B-130. LEAD's agents: B-125 (E60, running), B-136 (E68, running), then B-135.

## 16. Addendum, 5 Dec (midday): the papers as articles
The owner: the papers have too few graphs and illustrations, should be formatted like other research papers, with
the usual number of pages, not overcomplicated or too long. Measured: 61, 70 and 81 pages; 1, 3 and 0 figures; 14 to
18 tables each. Decision (`paper/ARTICLE_FORMAT.md`): every paper gets an **article** of at most 12 two-column pages
with 6 to 8 figures made from the results files, at most 4 tables and 25 to 40 references, in the usual sections;
the existing long text stays, unchanged in content, as the **extended technical report** the article cites. P1 is
written first as the pattern (with the shared build and figure style), then P2 and P3; P4 when E61 and E62 are in.
The Publications page then links the article first and the extended report second.
**Changed the same day by the owner: 25 to 30 pages each.** The article is now one column, 25 to 30 pages, 10 to 14
figures, at most 8 tables, 40 to 60 references (`paper/ARTICLE_FORMAT.md`). The rest of the decision stands.

## 17. Addendum, 7 Dec: after the plan's experiments, one question the results left open
Every experiment of section 5 has run (E60 to E69; E65 and E66 as stretch). The two largest findings on dispatch do
not meet: in the earlier scenario, at a middle load where vehicles are busy 7 % of the year, the marketplace beats
simpler rules; on NASA's numbers, where they are idle more than 99 % of the year, random allocation is as fast or
faster. A planner of a base needs the point between: **how busy must a base be before the choice of dispatch rule
starts to matter?** That is E70.
- **E70, the load at which dispatch starts to matter.** The third-phase scenario of the Moon Base pack with its
  cargo multiplied (the landings a year, not the size of an item), from NASA's cadence upward until the fleet
  saturates; the marketplace against random allocation and against in-house fleets, 30 seeds a cell, paired. Read:
  the smallest multiplier at which the marketplace's delay of urgent cargo is below random allocation's with an
  interval that excludes zero, the utilisation there, and whether the advantage keeps growing. Also read at each
  multiplier: the backlog (the fleet must not be judged where it cannot keep up at all). The scenario change is the
  experiment and is said so: no number of it is NASA's plan.
- **Rules.** Definitions and what the stored runs already show go into PREREG7 before any run (BACKEND proposes, LEAD
  registers), with a hypothesis only if a bar can be fixed fairly now. Code in `tools/moonbase/`; nothing inside the
  code stamps changes. One finding for The Moon Base page if the result is plain enough for a reader of twelve.
- **Papers.** P1 and P3 (reports; the articles only if a sentence fits their limits).
