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
