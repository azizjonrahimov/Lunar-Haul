# R5: internal digest of the LunarHaul repo (`C:\Lunar Project`)

I only read the repo; nothing was modified and the test suite was not run. This is compiled from my own reading plus
four read-only sub-reviews: research notes, results and CHANGELOG, reports, and models and physics.

Companion files in this folder:
- `R5_bug_hunt.md`: suspected logic and physics bugs, each with file:line, evidence and a proposed fix.
- `R5_comms_spec.md`: the interface spec of `lunarsim/comms.py`.

**Note on `lunarsim/comms.py`.** The file is present: 1,461 lines, last written 2026-12-10, created on disk
2026-12-13 at 16:46. The whole `lunarsim/` folder was re-copied at about 16:46. `lunarsim.egg-info/SOURCES.txt`,
written at 16:45, does not list `comms.py`, `vv5.py` or `vv7.py`. So the earlier "missing" observation was true a
minute before the restore.

---

## 1. Research notes: sources by phase and where the adopted values live

### Phase map
Source: `README.md:82-89`.

| Phase | Dates | What it added |
|---|---|---|
| 1-2 | Oct 2026 | The engine. Its notes are in `notes/02_*.md` and `notes/04`, not in `research_notes/`. |
| 3 | Oct 2026 | Terrain, learned lander, rover, standoff, plume |
| 4 | from 22 Oct | 3D site, `service/`, Earth-link comms (R-1), illumination |
| 5 | from 27 Oct | Lunar ATC, papers P1-P3 |
| 6 | Nov | LRIP protocol |
| 7 | 4-7 Dec | Moon Base, paper P4, a register of 4,429 sources |

### Main sources and adopted values per folder
All folders are under `research_notes/`.

**Lunar landing and rover autonomy logistics (Phase 3)**
- `lander_descent_numbers.md`
  - Sources:
    - SPLICE PL&HA, NTRS 20200002415
    - Restrepo, NTRS 20190034132
    - IM-1 navigation and landing post-flight, NTRS 20250007036
    - Creech HLS, NTRS 20250008728
    - Mueller LSIC pads, NTRS 20205009125
    - Apollo 11 LM touchdown analysis, NTRS 20260001760 (uses g = 1.63)
    - NASA TM X-58040
    - Pad diameter, NTRS 20220000334
  - Values:
    - Apollo descent engine: 47 kN, throttle 10-60 %, Isp 311 s.
    - SPLICE touchdown limits: 2.0 m/s vertical, 1 m/s horizontal, 6°, 2°/s.
    - Tip-over limit 12°.
    - Landing precision 50-100 m.
    - Blue Moon MK1: 21.35 t; BE-7 engine 44.5 kN, floor 8.9 kN (see `verification_round_1.md`).
- `plume_ejecta_base_layout.md`
  - Sources:
    - KSC Lunar Innovation Park, NTRS 20260002816
    - NTRS 20140017853
    - Purdue pads, NTRS 20250011152
    - SCALPSS, NTRS 20250010922
    - Metzger & Autry 2022; Metzger & Mantovani 2023
  - Values:
    - Ejecta sheet at 1-3°.
    - Dust 1-3 km/s; 1 cm gravel about 30 m/s; 10 cm rock about 10 m/s.
    - Standoffs: 2 km heritage zone, 2.2 km (Constellation).
- `rover_autonomy_driving.md`
  - Sources: Litaker NTRS 20240011392 and 20240011393; VIPER NTRS 20240013903; LRV energy NTRS 19730034688;
    teleoperation TM-20240001217.
  - Values: LRV 8-9 km/h and 57-60 Wh/km at 700 kg; teleop 3.24/2.56/2.03/1.76 km/h at 0/4/6/8 s RTT.
- `rl_landing_guidance.md`: Gaudet, Linares and Furfaro; NTRS 20230005904, 20240009596 and 20210024223; PPO settings.
- `terrain_data_3d_assets.md`: PGDA LOLA 5 m (product 78), `LDEM_80S_20MPP_ADJ`.
- `verification_round_1.md`: corrections. The MK1 landed mass is 5.5-11.5 t (the code says 5.1). Slip reaches 20 % at
  7-8°. The ejecta mass scaling thrust^2.5 is not in Lane & Metzger.
- `novelty_prior_art.md`, `ml_tooling_rl_bc.md`, `backend_database_hosting.md`, `web_visualisation_design.md`: no
  physical parameters.

**Lunar communications and visibility (Phase 4, R-1)**
- `earth_visibility_prior_art.md`
  - Sources: LCRNS Esper NTRS 20250003321; Scardelletti NTRS 20230013361; TM-20210011743; NTRS 20250011660,
    20250009664 and 20120010094; the PDS Earth-visibility map; NAIF kernels de440s, moon_pa_de440_200625 and
    pck00011.
  - Values:
    - Direct-to-Earth link 17-43 % of the year; one relay gives 80-86 %.
    - Share of time each site sees Earth: BASE 0.50, POWER 0.57, DEPOT 0.37, PSR 0.11, ISRU 0, SCI_1 0.
    - The LCRNS relay DRM-0 sees the pole 324 of every 784 min (`comms.py:452-454`).

**LunarHaul 3D interactive design (Phase 4)**
- `design_research.md`: three.js; reuses NASA model sizes.

**Lunar ATC (Phase 5)**
- `vehicles_comms_internals.md`
  - Sources: LSMS NTRS 20240001448 and 20100033143; permittivity NTRS 20230013296; LNIS v5.
  - Table A (lines 805-844) compares the repo's vehicle values with these sources, for example the CLV-1 and FLEX
    capacities and the LTV 10 km per charge.
- `traffic_and_safety.md`
  - Sources: OTPS NTRS 20220015973; UTM ConOps; NTRS 20190000370, 20160006553, 20200000531 and 20240012265.
  - Its rules R1-R10 feed the constants in `atc/safety.py:44-57`:
    - response time 1 s; braking 0.5 / 0.8 m/s²; margin 5 m; friction μ 0.45
    - landing closure R5: 1 km, from 30 min before to 15 min after
    - conformance broadcast at 1 Hz
- `multi_owner_allocation.md`, `verification_plan.md` (NASA-STD-7009A), `paper_writing_guide.md`.

**Lunar Rover Interaction Protocol (Phase 6)**
- `01_positioning_and_time.md`
  - Sources: LuGRE NTRS 20240013292; LANS/AFS; Moonlight.
  - Values:
    - Dead-reckoning drift 2 % (10 % in loose soil); terrain fix 1.7 m.
    - LANS availability by year: 0 / 0.4 / 0.6 / 0.8.
    - Clocks: TCXO 4e-7; Moon clock rate +56.02 µs/day.
- `02_shared_map_and_coordinates.md`: reference sphere 1,737,400 m. Mixing the PA and ME frames moves positions by
  660 m.
- `03_comms_protocol_security.md`
  - Sources: CCSDS 883.0-B-2, 734.x, 732.1-B-3, 133.0-B-2; RFC 9171/9173.
  - Values:
    - Carriers 2.4 / 0.4 GHz; narrow-band link 16 kbit/s; message loss 0.10.
    - Earth round trip 2.6 + 2.4 s.
    - This note says the 5 km radio default is optimistic.
- `04_coordination_and_market.md`: TM-20240001217 teleop speeds; CADRE.

**Moon Base (Phase 7)**
- The register (`register/*.csv`) holds 4,429 rows.
- Main sources:
  - Moon Base Architecture User's Guide (Apr 2026)
  - Ignition slides
  - SCaN demand signal
  - Architecture Definition Document Rev C
  - IAC-26 NTRS 20260008640
  - NTRS 20260000972, 20260006979, 20250002845, 20260007769, 20260004351, 20260005089, 20260000624, 20120000657
  - TechPort 158486, 116324, 147001 and others
- Values:
  - Payload by phase: 4,000 / 60,000 / 150,000 kg in 21 / 24 / 28 landings.
  - Lander classes: <100 kg, 500 kg, 2 t, 5 t, 8 t.
  - Logistics 2,500-10,000 kg per year.
  - Ejecta launch angles 1.4-8.1°; ejecta mass M = 0.762·M_lander^1.77.
  - Peak sun elevation at the pole at most 7.5°.
  - Connecting Ridge site at −89.4632°, −137.49°.

### Where the adopted values live
- **`data/parameters.csv`**, generated by `experiments/export_datasets.py:32-60`. Rows:
  - phase payloads
  - logistics 2.5-10 t per year
  - standoff over 1 km
  - slopes up to 20°
  - tortuosity 1.3
  - LTV 800 / 1,600 kg, using 1,500
  - speed 6 km/h
  - LTV cost $450M
  - HAUL 10 t at 4 km/h
  - MICRO 300 kg at 3 km/h
  - offload delays
  - dark share 0.15
  - night speed × 0.6
  - round trip 2.6 + 2.4 s
  - teleop speed table
  - handling 1 + 0.25·RTT
  - fan-out 4 / 20
  - MTBF / MTTR
  - energy 350 / 900 / 120 Wh/km
  - value of time
  - bulk flows
  - cost per kg landed
- **`data/moonbase/`** holds only `closure_places-v1.json` (B-127). It gives every place's critical ejecta height
  from each pad: 127 touchdown points, a 50 m circle, speeds 10-2,380 m/s. The Moon Base scenarios are in
  `data/scenarios/MB-1..3.json` (the `mb` block).
- **`lunarsim/config.py`** has no physical constants; it only (de)serialises scenarios. Its only physical function is
  `split_rtt` (`:130`). The physical constants are in:
  - `scenario.py:15`: `LUNAR_CYCLE_H` = 29.53 d (synodic).
  - `scenario.py:80-85`: night 0.15, one-way 1.3 s, ground delay 2.4 s.
  - `entities.py:35-45`: vehicle classes.
  - `lander/classes.py:15,17`: g 1.62, g0 9.80665.
  - `rover/physics.py:18,180-182`: LRV 58.5 Wh/km, C_RR_EFF 0.178.
  - `atc/safety.py:44-57`.
  - `terrain.py:42-43`: R 1,737,400 m, sun at 1.5°.
  - `atc/radio.py:51-52`, `atc/geo.py:22`, `atc/clocks.py:40`.
  - `atc/ejecta.py:150-166`: v_max 2,380 m/s.
  - `comms.py:442-459`.
- **Disagreements with the notes:**
  - The `parameters.csv:23` energy row cites "~95 Wh/km", but the notes and the code use 58.5.
  - LTV 350 Wh/km × 40 kWh gives about 114 km of range, against NASA's 10 km.
  - MICRO cites 3 m/s but uses 3 km/h.
  - FLEX is 1,500 kg against 2,000 kg now.
  - The large lander carries 12-30 t, against ACR24's 12-15 t.
  - MK1 5.1 against 5.5 t.
  - The User's Guide is cited at p.3; the page is p.4.
  - NTRS 20250000703 is graded "high", but it was only seen as a search summary.
  - The 0.15 dark share is justified with Shackleton data, but the base is on Connecting Ridge.
  - The one-way light time is 1.3 s against a mean of 1.282 s, which is within the orbital range.
- **Physical constants checked:** g 1.62, R 1737.4 km, c exact, g0, synodic month 29.53 d (the sidereal month is
  never used), free-space path loss, and the ballistic and conic formulas.

---

## 2. Results and CHANGELOG: E1-E70

E-numbers that do not exist: E22-E39, E49 and E57-E59. There are variant runs E50b and E63b.

E1-E21 are descriptive, with no pre-registered hypotheses. From Phase 5 on, the hypotheses H1-H26 are in
`paper/atc/PREREG*.md`.

| ID | Headline |
|---|---|
| E1 | Urgent-item p90 delay, in-house 42/49/23 h vs marketplace 27/15/8.5 h (P1/P2/P3); paired −15.3, −33.7, −14.1 h |
| E2 | Every pooled rule reaches 90 % same-day service with 4 vehicles (marketplace 0.940); in-house peaks at 0.87 with 8; pooling worth at least $195M/yr |
| E3 | With 1 owner the gain is 0.7 h; with 6 owners 23/44/52 h at 0/30/60 % other duty |
| E4 | Immovable mass 54 % (P2) and 69 % (P3) with 4 LTVs; team lift → 29 % and 42 %; a hauler → 2.8 % and 7.5 % |
| E5 | Teleop with 2 operators: p90 29/38/48/104 h at RTT 2.6/5/8/16 s; supervised and autonomous about 12 h |
| E6 | At 50 % common standard: in-house 54 → 46 h; marketplace 16.9 → 16.0 h |
| E7 | At 30 % dark: greedy 47 h vs marketplace 30 h; at 50 % dark no difference can be told |
| E8 | Without bundling: +4.6 h and +131 trips; without night awareness: +1.0 / +5.8 strandings per year |
| E9 | Tuned weights improve p90 by 3.1 h (P2) and 7.4 h (P3) |
| E10 | $306 per kg moved, $5,100 per kg landed |
| E11 | Anticipation −0.7 to +1.3 h: **the expected gain was not found** |
| E12 | Movable mass at 800 kg / 1.6 t / 3 t / 10 t capacity: 23 / 40 / 55 / 88 %; 15 t needed for 100 % |
| E13 | Delay = 25.1 + 20.5/e h, R² 0.84 |
| E14 | At 4,000 replications the 99 % half-width is 2.8-3.5 % (mean) and 3.2-4.8 % (p90) |
| E15 | Lander touchdown-box rate: PPO 63.2 %, DAgger 89.0 %, classical 93.8 % (n = 500, not the planned 5,000) |
| E16 | Driving tables checked against the JSC teleop speeds (from the scripted expert; the learned driver was not built) |
| E17 | Pads at 5 km vs 1 km: +4.10 to +18.39 h; +8.2 % per e-fold of mean miss distance |
| E18 | Keep-out 1 km / 2 h: −0.10 h (null); up to +1.9 h at 2-3 km |
| E19 | 2 autonomous rovers match 6 teleop rovers at 8 s (−1.25 h, CI spans 0) |
| E20 | Pad siting +35.0 % per km |
| E21 | Direct-to-Earth only: 307 vs 532 t/yr (−42 %); a relay at coverage 0.1 restores 99 %; an extra rover is worth 0.12 of coverage (not significant) |
| E40 | H1 supported; H2 supported on the revised yardstick (+89.9 h); **H3a not supported**; **H4 not supported (MLP)**, linear model −16.5 % |
| E41 | H3b supported; H3c partly |
| E42 | Cross-owner pairs deliver 93 % vs 12 %; H6 part 1 supported, part 2 not tested |
| E43 | Rules cost +0.1 % at 1×, 3.7 / 7.9 / 41.7 % at 2 / 4 / 8×; H8 supported |
| E44 | 274,580 encounters; type 9: 58 per 10⁴; 390 deadlocks; **H7 not supported** |
| E45 | Following-gap rule R1 breached 0 times in 16 cells; 0.14 m shortfall on Mars uphill, cause unknown |
| E46 | Shading gain +7.73 M USD [−1.46, 18.53]; **H5 clause 1 not supported** |
| E47 | Mars: 11/12 types clean; **H9 clause 3 reversed** (11.1 h vs 63.5 h) |
| E48 | Safety check 41.8 % of one core; link 10.06 of 16 kbit/s; H10 holds only when scheduled |
| E50 | Dead-reckoning p95 610/883/988 m; ranging 4.28 m; terrain fixes 15.2 m; **H9′ clause 3 not supported**; **H10′ not supported** (Holm p = 0.87) |
| E50b | Terrain-fix stops about 37 h/month |
| E51 | Clocks: 0 conflicts with a 0.1 s guard; H11 demoted to an observation |
| E52 | Map sync 1.97 MB = 1.06 %; hazards current after 57.6 s; design calculation |
| E53 | LRIP 0.393 kbit/s per rover; design calculation |
| E54 | Store-and-forward better (Holm p = 0.004, 10/12 budgets); **H14 clause 2 not testable, withdrawn** |
| E55 | **H16 not supported** |
| E56 | 9,529-parameter detector; H15a p = 0.003; **H15b failed**; H15d: every detector fails out of distribution |
| E60 | Within 1 km, no direct path for 1.0 % / 15.1 % at 0-3° and 0.3 % / 0.2 % at 0-6°; spray closure shuts 59.0 vs 36.7 km of road; **H23 not supported**, H17 partly |
| E61 | One pad at 929 m by route (0-3° band only; 2,299 m at 0-6°); berm 17.25 / 11.5 m; **H18 not testable** |
| E62 | Closures +0.6 % [−0.9, 2.6] (MB-1), about 6 % (MB-2); **H19 not supported** |
| E63 | Marketplace 23 % faster than in-house in 2028; random allocation ≈ marketplace; fleet idle over 99 %; H20 partly |
| E63b | Ablations explain about ¼ of the gap |
| E64 | 4 × 2 t haulers keep up in 2035; H21 supported |
| E65 | MB-2 +1.8 % [−0.1, 6.6] vs a 5 % bound; **H22 not supported**; MB-1 not testable |
| E66 | Proof of delivery 3.3 s vs 3.4 s; 67.9 kB/month; 66.9 % of hand-offs cross owners; partly as forecast |
| E67 | Site atlas passes 8/12 checks (check 7 AUC 0.596); Mons Mouton first in 85.5 % of weightings |
| E68 | Whole-Moon atlas passes 8/11 checks |
| E69 | Skyline error −36.6 %; H24-H26 supported |
| E70 | Random ahead by 1.5 h at 1×; marketplace ahead by 1.7 h at 128×; neither keeps up at 256× |

**Not supported, failed, reversed or withdrawn:** H3a, H4 (MLP), the secondary H2 equivalence test, H5.1, H6.2 (not
tested), H7, H9.3 (reversed), H10 (random access), H9′.2 and H9′.3, H10′, H11-H13 (demoted), H14.2, H15b, H15d,
H16, H17 (partly), H18 (not testable), H19, H20 (partly), H22, H23. Also: E11's expected gain, E70's night-check
clause, E66's forecasts, and the withdrawn interim claim "auction beats marketplace by 8.7 %" (pseudo-replication).

**Open issues and limitations the team listed:**
- CHANGELOG.md:58-63: the P4 referee was internal; the source audit leaves 10 rows open; 3 site positions are
  unconfirmed; there are two road sets.
- CHANGELOG.md:33: vv7 wall check fails 68/69 (5.49 m against 5 m).
- CHANGELOG.md:46: ¾ of the 2028 gap is unexplained.
- CHANGELOG.md:49: evacuation runs inside the closed radius.
- CHANGELOG.md:41: ridge-top sunlight depends on height.
- CHANGELOG.md:70-73: payment rules not run at other values of time; daily resync conflicts at 4×.
- CHANGELOG.md:83: learned bids not retrained.
- CHANGELOG.md:88: Mars conflict rate untraced.
- CHANGELOG.md:102: E45 0.14 m.
- CHANGELOG.md:116: the line "B-117 still not run" is stale.
- CHANGELOG.md:146-148: Lighthouse not measured; repo rename incomplete.
- README.md:140: Phase 5 verification 161/187 pass, 10 fail.
- README.md:159-170: caveats.
- Paper limitations §5.5 for P1-P4: one base, one year, one ridge, geometry-only ejecta.
- `paper/v3/NOTES.md:93-100`: E15 n = 500, E16 from the scripted expert.
- `.team/reports.md:7647-7695`: the Phase 5 verification failures.

---

## 3. Reports: unresolved criticisms and bugs

**Cross-paper decisions (`reports/referee_phase6_decisions.md`).** Two decisions withdraw a result rather than fix
it:
- B1: the caution-speed cost is never priced, and H14's second clause is withdrawn.
- B6: no fault detector is called fit for the safety path.

**P1** (`referee_phase6_p1.md` → `_response.md`): 30 fixed, 6 partly fixed, 1 not done.
- M3: the share of urgent items undelivered is missing from Table 5.
- M9: no uncapped-retry control run; the response is stale against `tools/atc/b123_ll_engine.py`.
- S10: references incomplete (Fisher-Nemhauser-Wolsey, Gilbert-Elliott, contract net, and others uncited; Grogan &
  de Weck 2012 missing).
- S13: 10.06 kbit/s at 1.024 hops not reconciled.
- S14: no other ownership split and no second site.
- S16: no new figures.
- O2: a percentile bootstrap on 7-10 runs is kept.
- `experiments/phase5/compare_rerun.py:8,74` still treats `delay_mean_h` as the primary outcome.

**P2** (`referee_phase6_p2.md` → `_response.md`): 29 fixed, 6 partly, 2 not done; M5 and M8 rejected with
evidence.
- M12: references.
- S5: the 0.098 alarm-minute figure has no results file.
- S8: hand-resolution time not swept; Mars conflict rate untraced.
- S11: LeBlanc 2013 not read.
- S12: the novelty search was limited.
- S16: controls not run.
- O2: no map figure.
- O8: no record of who checked the references.
- M6: caution speed not priced.
- The 0.14 m uphill shortfall is "not explained".

**P3** (`referee_phase6_p3.md` → `_response.md`): 35 fixed, 6 partly, 3 not done.
- M7: the value-of-time sweep is incomplete.
- S9: the response says lost-link e2 was not done; CHANGELOG says it was run later. The response is stale.
- S14: references.
- S17: many controls not run (E51 at 8×, E46 with five owners, compiled safety check, 1.0 m antennas).
- S18: the paper was not split.
- O6: CoreMark not run.
- O11: not done.

**P4** (`referee_phase7_p4.md`, `_p4_report.md`): all 52 findings accepted.
- #16: the NASA berm-layout baseline was not run; lead factor 1.25 assumed.
- #23: E60 flag handed to BACKEND.

**`reports/Lunar landing and rover autonomy logistics.md:173-203`.** About 25 open items:
- Blue Moon numbers conflict.
- IM-1 touchdown speed 7.8 vs 2.7 m/s.
- No measured ejecta reduction factor.
- No measured Wh/km.
- The "LunarSim" name may collide with another project.
- Licences.

**`reports/review_phase6_code.md`.** Most N and C findings are fixed in the code: `dtn.py`, `codec.py`, `vv6.py`,
`encounter.py`, `pnt.py`, `smap.py`. Still open per section O (lines 147-196), several confirmed in the code:
1. `lunarsim/atc/lrip/codec.py:266`: the 32-bit sequence number has no wrap rule. A holder of the site key can block
   another sender.
2. `codec.py:566-570`: a MAC-only HELLO can revoke a signed manifest.
3. The scope of the sequence counter is undefined.
4. `lunarsim/atc/smap.py:175`: `Contribution.hazard` is never read by `submit()` (`:187-206`).
5. E45 0.14 m: cause unknown.
6. Code stamps are read from disk mid-run.
7. Data files and library versions are missing from the fingerprints.
8. The 140 E45 uphill cells have no code stamp.
9. DTN: expired vs censored is undecided.
10. The vv6 G1 exact-equality check may fail on another numpy build.
11. `codec.py:68-70`: the zero-key warning covers only the MAC key and repeats on every call.
12. `lunarsim/nn/train.py:147`: only `UnpicklingError` is mapped to the friendly message.
13. The site keeps null fallbacks for E51-E55 and B-99.
14. `run_e54 build()` omits `lrip_v02`.

Also:
- N9: the replay trial is kept and documented.
- N10: `nn/baselines.py:227-253` `detect()` still counts alarms already on at onset; `onset_context` reports the
  corrected figure alongside.
- N11: the false-alarm interval is kept at 200 resamples.
- C13: `nn/train.py:44` still sets a literal `set_num_threads(2)`.

---

## 4. Grep for TODO, FIXME, XXX, HACK, "known bug", "workaround" and "not implemented"

Searched: `lunarsim/`, `tools/`, `service/`, `site/src/`. **There are no TODO, FIXME, XXX, HACK, "known bug" or
"workaround" markers.** Every case-insensitive "todo" hit is a variable name (`todo` work-lists):
- `lunarsim/atc/ejecta.py:911,913`
- `lunarsim/nn/evaluate.py:463-616`
- `lunarsim/rover/tables.py:206-250`
- `site/src/world/layout.js:42-45`
- `tools/atc/backfill_owner.py:33,60,87`
- `tools/ci/budgets.py:101-109`
- `tools/comms/parking.py:134-137,436-437`

`site/src/lander/trajectories.js:14` "Hover hack" is a UI label for a reward-hacking pilot.

`NotImplementedError` occurrences:
- `lunarsim/comms.py:489`: abstract `_Series.next_change`.
- `lunarsim/comms.py:547`: abstract `_Memo._next_change`. Both are intentional abstract methods.
- `service/auth.py:49`: abstract.
- `tools/moonbase/safe_return.py:93,95`: rule not defined for other cases (by design).

Related markers ("placeholder", "not yet"):
- `site/src/stage/sky.js:58-61`: a "simple libration model (placeholder)" Earth position in the 3D sky.
- `site/src/atc/sizing.js:11`: placeholders until E48 loads.
- `tools/site_atlas/checks.py:162`: E67 status "results not yet assembled". This may be stale; E67 is reported done.
- `tools/moonbase/run_e70.py:357`: "not settled".
- `lunarsim/vv5.py:2198`: a "not yet possible" verification row (trace replay).
- `lunarsim/engine.py:1201`: delivery time "approximate" (see bug A5).
- `lunarsim/atc/roads.py:57`: "ASSUMED / approximations" in the lost-link return.

---

## 5. Simulation models: what each does and its main assumptions

- **`engine.py`.** A discrete-event simulator in hours with an event heap: LANDING, READY, FREE, WAKE, NIGHT_END,
  DUTY, BULK, PLUME, REPOS, RELEASE.
  - Jobs are priced as approach + load + loaded legs + unload + optional backhaul.
  - Speed = class speed × empty factor × autonomy factor (teleop uses the Litaker table, then a move-and-wait law
    beyond 8 s RTT; supervised 0.9) × team 0.5 × night 0.6.
  - Energy = Wh/km × slope-equivalent km × (1 + 0.6 load/capacity).
  - Battery top-off, MTBF faults, and a v2 night that is a fixed 15 % of a 29.53-day cycle, global and synchronous.
  - Opt-in layers:
    - Phase 3: driving tables, plume, landing scatter.
    - Phase 4: comms and illumination.
    - Phase 5: classes and roads.
    - Phase 7: Moon Base manifests.
  - RTT = 2 × 1.3 + 2.4 = 5.0 s.
  - Suspected bugs (see `R5_bug_hunt.md` A1-A9):
    - The battery is credited a free full charge (`:1119-1124`).
    - Operator-hours and price include hibernation (`:1186, 1190, 1226`).
    - Repositioning is free of energy and operators (`:978-1016`).
    - Delivery times are interpolated (`:1201-1205`).
    - Only one night is added per job (`:1145-1152`).
    - Idle vehicles charge in the dark (`:816-819`).
- **`dispatch.py`.** Allocation rules:
  - `inhouse` (contracted carrier), `pooled_greedy`, `central_assign` (Hungarian).
  - `marketplace`: a sequential single-item auction. Bid = wear + operator cost + shipper value of time − urgency
    credit. Adds insertion bundling, team lifts, backhaul, night-aware acceptance, bulk consolidation and anticipatory
    staging.
  - Assumes perfect knowledge of the landing schedule.
  - Bugs:
    - The "shrink the bundle" comment has no code, and the vehicle is dropped (`:395-398`).
    - Backhaul is added after the night check (`:400-414`).
- **`comms.py`.** The Earth-link reader and the opt-in `CommsModel`. Rules:
  - teleop and strict supervised: park when the link is down
  - strategic supervised: interventions wait for their sample's link
  - look-ahead and bounded variants
  - relay as an exponential or periodic process
  - operator capacity limits; rescue and helper vehicles

  Assumptions:
  - The relay sees every point.
  - Waits are known from the ephemeris.

  Issues:
  - `validate` accepts adjacent windows (C1).
  - `_And` can stall at a zero step (C2).
  - The default relay coverage and gap do not fit together (C3).
- **`illumination.py`.** Hourly SPICE sunlit windows for 2028-2031; disc criteria; "most" and "worst" leg rules;
  wraps past the series end.
  - Bugs:
    - It crashes when combined with comms start years of 2032 or later (D1).
    - It reports a false nightfall at the wrap seam (D2).
- **`terrain.py`.** LOLA 5 m packs: slope, hillshade, cast shadows with a curvature drop, line-of-sight clearance.
  The sun is fixed at 1.5° for every azimuth, which is near the maximum, so shadows are underestimated.
- **`atc/*`:**
  - `safety.py`: RSS-style rules R1-R10, g 1.62, μ 0.45.
  - `encounter.py` / `encounter_types.py`: 10 Hz two-dimensional Monte Carlo of 12 encounter types.
  - `modelcheck.py`: explicit-state BFS model checker.
  - `ejecta.py`: exact conic trajectories over a sphere on 5 m profiles; geometry only. `sphere_range` returns inf for
    bound orbits faster than circular speed.
  - `radio.py`: LOS mesh with a 5 km cap (optimistic); free-space, two-ray or P.526 propagation; kTB/Shannon.
  - `clocks.py`: quadratic clock error; 56.02 µs/day is correct.
  - `pnt.py`: dead reckoning, ranging, terrain fixes, LANS.
  - `dtn.py`: custody and the lost-link ladder.
  - `auction.py`: auctions over mesh components.
  - `learned.py`: bid correction. Its docstring says 12 inputs; the code has 13 features.
  - `integrity.py`: CMAC, χ², W-MSR.
  - `regimes.py`: decision-locus regimes.
  - `roads.py`: single-lane reservations, Mars contact model.
  - `geo.py`: polar stereographic projection.
  - `smap.py`: map sync; `hazard` is never read.
  - `p5.py` / `vehicles.py`: sourced classes. The LTV pack is 0.6-0.8 kWh here against 40 kWh in `entities.py`.
  - `lrip/`: codec and manifest; no sequence-wrap rule.
- **`lander/`.** A 3-DoF point mass (`physics.py`): a rate-limited thrust axis, ṁ = T/(Isp·g0), flat ground,
  g = 1.62.
  - Classes: CLPS 2 t / 5 kN / 311 s; MK1 9 t / 44 kN / 440 s; LARGE 60 t at T/W 1.5.
  - PPO, behaviour cloning, a Gym environment with dispersion and domain randomisation, a tip-over proxy.
  - The physics checks pass. One minor issue: the env's thrust-to-weight observation ignores `thrust_scale`.
- **`rover/`.** A kinematic bicycle model with slip curves (Hu 2024) by friction angle φ.
  - Energy uses an LRV-calibrated C_RR (0.178), a grade term at 70 % efficiency, no regeneration.
  - Speed caps 9 / 3 km/h; teleop from Litaker with a stop-to-confirm cadence.
  - A* expert, PilotNet behaviour cloning, lognormal driving tables, Poisson interventions.
  - Latent bug: the teleop moving speed goes negative above 60.8 s RTT.
- **`nn/`.** Position-fault detection: a causal dilated TCN plus χ², CUSUM and logistic baselines.
  - Recall and precision at a fixed false-alarm rate, with bootstrap intervals.
  - Splits are by seed and by vehicle pair.
  - `detect()` counts alarms already on at the event onset (open N10).

**Constant consistency.**
- Correct: g 1.62 everywhere (defined 5 times, plus JS); g0 9.80665; R 1737.4 km; c exact; synodic month 29.53 d
  (the sidereal month is never used).
- Light time 1.3 s, against a mean of 1.282 s.
- The ejecta speed ceiling of 2,380 m/s is just above escape speed (2,373 m/s); the code handles it.
- No solar constant or temperature model appears anywhere.

---

## 6. comms.py

Present. The full interface, with the values the tests assert, is in `R5_comms_spec.md`.
