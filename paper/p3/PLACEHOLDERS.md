# P3 placeholders (draft 3 after referee round 2, 30 Oct 2026; E48 link and traffic correction of 11 Nov 2026; internal referee round of 11-12 Nov 2026)

Since the referee round no `[[PENDING` marker may reach `paper.html`: the build passes without `--allow-pending`, awaited results print as
one plain sentence each (section "Keys of the referee round" at the end of this file), and the build stops if a marker would print.

`build_p3.py` fills every `{{P3-...}}` in `part1`-`part5` and fails on any unfilled placeholder and on any nan/inf.
Keys whose experiment has not run (E46, E48, the B-79 checks) are filled with a visible `[[PENDING ...]]` marker only
with `--allow-pending`. There are no key families in P3: every key is listed below by name.

**What is typed and what is a placeholder.** Results of this study are always placeholders. Model inputs that a file
holds are placeholders read from that file: the vehicle catalogue (`lunarsim/atc/vehicles-p5.json`, Table 2 and the
capacity plateau), the scenario's fleet and load factor (`data/scenarios/p5/p5-3eq-L30-T10.json`), the mesh summary
(`results/ATC_mesh.json`), the Assumed defaults of the code (`lunarsim/atc/regimes.py` DEFAULTS, `messages.py`,
`radio.py`, `auction.py`), the learned policies' sizes (`data/policies/*.json`) and the dated changes of
`paper/atc/PREREG.md`. Numbers quoted from the literature (Sections 1, 2, 3.2 for the landers, 3.3 for the link
physics) are typed with the citation and, where the research note grades them, its confidence. Facts the notes do
not hold are `[[CHECK: ...]]` in the text, counted by the build and listed in NOTES.md.

**Proposed experiment files (not yet promised by BACKEND).** B-81 names `results/E48_sizing.json`. B-76 REVISED names
no file; the build reads `results/E46_cells.csv` (one row per cell: `label`, `rule` in none / second / posted (and
`first` if a first-price cell is added), `split` in 3eq / 3uneq, `k`, `q`, `n`, and the metrics below),
`results/E46_pairs.csv` (`comparison`, `metric`, `n`, `mean`, `lo`, `hi`, `b_mean`, `share_of_b`) and
`results/E46_fit.json` (`n_rows`, `n_cells`, `run_s_mean`, `cpu_h`, `design` {`owners`, `splits`, `rules`, `k_levels`,
`q_levels`, `seeds`}, `H5` {per split: `clause1` {`tested`, `supported`, `gain`, `lo`, `hi`}, `clause2` {`tested`, `supported`, `diff_mean`, `diff_lo`, `diff_hi`}, `clause3` {`tested`, `supported`, `min_upper`, `min_lower`}; the build recomputes `supported` from the intervals by the rules of change 7},
`max_gain` {rule: {`owner`, `k`, `gain`, `lo`, `hi`, `system_cost_h`, `lo_cost`, `hi_cost`}}, `audits` {rule: {"0", "5",
"20": {`recovered_share`, `net_gain`}}}, `short_cells` [{`label`, `have`, `n`}]). The E48 schema the build expects:
`laptop` {`processor`, `benchmark`, `benchmark_name`}; `flight` {`processor`, `benchmark`, `factor`, `factor_range`,
`memory_mb`, `source`}; `targets` {`robots`: 20, `safety_hz`: 10, `link_kbps_20_robots`: 16, `bytes_per_s_per_robot`: 100,
`market_mb_per_day`: 1}; `classes` {LTV1, CARGO, SMALL, HOPPER, BASE: {`cpu_safety_check_us` {`median`, `p99`, `n`},
`cpu_auction_round_ms` {`median`, `p99`, `n`}, `peak_memory_mb`, `power_w` {`value`, `flag`}, `link` {`antenna_m`,
`freq_ghz`, `tx_power_w`, `worst_hop_kbps`, `latency_budget_ms`, `reachable_share`}}}; `messages` {`bytes_per_type`
{type: bytes}, `per_robot_hour` {"1", "4", "8"}, `bytes_per_robot_hour` {"1", "4", "8"}}; `ledger_mb_per_year` {"1",
"4", "8"}; `failover` {`mtbf_levels_h` [...], `by_mtbf` {level: {`down_share`, `no_leader_share`, `reelect_s`, `merges`,
`jobs_assigned_twice`}}}; `runs` {`n`, `multiples`, `run_s_mean`, `cpu_h`}. A file that exists but lacks a field makes
that key pending with the field named.

**E48 schema additions of 11 Nov 2026 (B-89, PREREG change 11).** The build now also reads, per class, `link` {`peer_antenna_m`, `law`,
`worst_hop_m`, `loss_db_worst_hop`, `mutual_horizon_m`, `beyond_horizon_at_worst_hop`, `worst_hop_kbps_if_visible`, `longest_hop_m`,
`longest_hop_kbps`, `latency_hops`, `reachable_share_free_space`, `reachable_note`; BASE: `uplink_from_small_kbps_at_worst_hop`} and
`link_free_space_upper_bound` {`worst_hop_kbps`, `law`}; `messages.secured` {`bytes_per_type` {`mac8`, `mac16`, `map`, `header`},
`per_robot_hour`, `bytes_per_robot_hour` {multiple: {`mac8`, `mac16`}}}; `airtime` {`robots`, `channel_kbps`, `rows` [{`sizes`, `hops`,
`access`, `eta`, `channel_kbps_needed`, `fits_16_kbps`}], `mean_hops_to_base`}; `h10` {`link_kbps_needed_20_robots`,
`link_kbps_needed_20_robots_secured_mac8`, `_mac16`, `carries_20_robots_1hz_on_16_kbps` {`scheduled`, `slotted_aloha`, `hops`}};
`revision` {`date`, `two_ray_in_the_mesh.e40_month` {`epochs`, `scenario`, `variants.default` {`hop_histogram`,
`robot_epochs_cut_off_share`, `robot_epochs_with_base_up`}}}; and from
`data/scenarios/E48-design.json` `radio` {`antenna_gain_dbi`, `bandwidth_mhz`, `noise_figure_db`, `implementation_margin_db`, `worst_hop_m`}.
The link is no longer one yes or no in the build: the processor and the memory keep "fits" / "does not fit", and the link's wording is
chosen from three airtime rows (scheduled at the measured hops, slotted random access at the measured hops, scheduled at two hops).
Checks added with these keys: "beyond the horizon" = worst hop > mutual horizon = sqrt(2 R h1) + sqrt(2 R h2), and a zero rate only
there; the loss at the worst hop equals 40 log d - 20 log(h1 h2) beyond 4 pi h1 h2 / lambda; free space is an upper bound on every
class's rate; the mast-reach share is equal under both laws and its note names line of sight, 5 km, 16 kbit/s and a 10 dB margin; the
secured load = bytes per robot-hour x robots x 8 / 3600 and equals the h10 block; every airtime row = load x hops / eta and its fits
flag agrees with the target; the mean hop count equals the month's hop histogram and is below 1.1 (the "one hop" wording), with the
same verdict at exactly one hop; the small classes' free-space rate is more than 100 times their flat-ground rate (Section 7). The
mesh-link survival shares of `revision.two_ray_in_the_mesh.mesh_pairs` are not quoted anywhere in P3; one check reads them (for a class
beyond its horizon, `by_class.*.16k_m10_smooth_horizon.survive_share` < `16k_m10.survive_share`) to cover the note of Table 6 that on the
terrain a pair can be in line of sight beyond the smooth-Moon horizon.

**Abbreviations.** CAT = the catalogue; SCN = the scenario; M = `results/ATC_mesh.json`; REG = `regimes.DEFAULTS`;
E46 = the three E46 files; E48 = `results/E48_sizing.json`; PR = `paper/atc/PREREG.md`.

| Key | Source | Format |
|---|---|---|
| P3-N-CLASSES, P3-N-CLASSES-FLEET, P3-N-FLEET, P3-N-OWNERS | CAT `classes` count; SCN `fleet` (distinct classes, vehicles, owners) | words |
| P3-K30 | SCN `p5.k` | 3 decimals |
| P3-CLV1-PAYLOAD-KG, P3-CLV1-RANGE-KM | CAT `LTV1_CLV1.params.capacity_kg`, `range_km_per_charge` (checked equal to Pegasus's payload) | kg; km |
| P3-CAP-MAX-SINGLE-KG, P3-CAP-MAX-PAIR-KG, P3-CAP-FLEET-SUM-KG | CAT `capacity_kg` over the fleet's classes: the largest, the two largest with `can_team_lift`, the sum over the fleet's vehicles | kg |
| P3-N-COALITION-RUNS | removed from the text in draft 2 (the coalition sentence of 3.5 now states the seven coalitions and five runs per seed in words); the lead removes it from the build | &ndash; |
| P3-MESH-N-POINTS | M `n_points` | count |
| P3-MESH-LOS-25-0TO05, P3-MESH-LOS-25-2TO5, P3-MESH-LOS-10-2TO5 | M `los_by_distance_band` `2.5-2.5` `0-0.5 km`, `2-5 km`, `1.0-1.0` `2-5 km`, `los_0m` (checked: falls with distance and height) | % |
| P3-MESH-MAST-DIRECT-SHARE, P3-MESH-MAST-DIRECT-MAX-KM | M `mast_direct.rover_2.5m`: (n_points &minus; `n_no_direct_los`) / n_points; the last distance band whose `within_km.n` grows (checked against the band share; checked 10-30 %) | %; km |
| P3-MESH-COMPONENTS-2KM, P3-MESH-REACH-1HOP, P3-MESH-REACH-2HOPS, P3-MESH-MAX-HOPS-5KM, P3-MESH-MEDIAN-HOPS-5KM | M `connectivity.rover_2.5m` at 2 km and at the radio range (`reach_base_share`, `max_hops`, `median_hops`; checked: one component, nobody never reaches) | word; %; words |
| P3-MESH-SMALL-ISOLATED, P3-MESH-SMALL-MAX-HOPS | M `isolated.small_1.0m.n`; `connectivity.small_1.0m` at the range, `max_hops` | words |
| P3-RADIO-RANGE-KM | `radio.DEFAULT_D_MAX_M` (checked: one of M's ranges) | km |
| P3-HOP-LATENCY-MS, P3-MEAN-BURST | `messages.HOP_LATENCY_S`, `MEAN_BURST` | ms; count |
| P3-BASE-MTBF-H, P3-BASE-REPAIR-H | REG `base_mtbf_h`, `base_repair_h` | h; h |
| P3-REELECT-MIN | no longer in the text since draft 3 (referee round 2, finding 24: the re-election delay is 0.5 h everywhere else, so 3.4 and Table 3 type 0.5&nbsp;h, Assumed, the value of REG `reelect_h` and of `E48-design.json` `failover.reelect_h`); the lead removes the key from the build or keeps it unused | &ndash; |
| P3-TIMEOUT-H | `auction.TIMEOUT_H` | h |
| P3-LIN-N-WEIGHTS, P3-MLP-N-PARAMS | as build_p1.py: the linear policy's `layers[0].w` length (checked: one weight per observation name) and the sum of `w` and `b` sizes over the network's `layers` (`data/policies/atc_bid_linear_v1.json`, `atc_bid_v1.json`) | count |
| P3-CHANGES-SENTENCE | PR: `### Change N` headings after change 1 that name E46, E48, H5, H10 or first-price; since draft 2 the "none" case must be empty, because 4.6 types the closing sentence "No other choice was made after looking at data." | composed |
| P3-CHECKS-SENTENCE, P3-FAILED-CHECKS-SENTENCE | `results/vv_phase5.json` rows whose `papers` holds P3: counts by `kind` and `technique`, `commit`; outcomes from `passed`, `skipped`, `bias_flag`, `error`/`rel_error` against `tolerance`; the summary is recounted from the rows and every passed flag recomputed | composed; pending until a B-79 batch tags P3 |
| P3-E48-DESIGN-SENTENCE, P3-E48-COMPUTE-SENTENCE | E48 `runs` | composed; pending |
| P3-E48-RESULTS-CPU, P3-E48-RESULTS-MESSAGES, P3-E48-RESULTS-LINK, P3-E48-RESULTS-FAILOVER | E48 `classes`, `messages`, `ledger_mb_per_year`, `failover`, `flight`, `laptop`; since 11 Nov P3-E48-RESULTS-LINK reads `classes.*.link` (`worst_hop_kbps`, or for a class with `beyond_horizon_at_worst_hop` the words "beyond the ... horizon" with `mutual_horizon_m` and `longest_hop_kbps`; `latency_budget_ms`, `latency_hops`, `reachable_share`) and `classes.*.link_free_space_upper_bound.worst_hop_kbps`, and P3-E48-RESULTS-MESSAGES states the unsecured load "at the sources" without a verdict against the link target | composed paragraphs; checked: no job assigned twice; a zero rate is never printed |
| P3-H10-VERDICT-SENTENCE | E48: scaled p99 safety-check time x factor x `safety_hz` as a share of one core at the worst class; scaled peak memory against `flight.memory_mb`; `h10.market_mb_per_day` against `targets.market_mb_per_day`; since 11 Nov the link is `messages.secured.bytes_per_robot_hour."1".mac8` x `robots` x 8 / 3600 (the load at the sources) and the three `airtime.rows` for it (scheduled and slotted at the measured hops, scheduled at two hops; `channel_kbps_needed` against `targets.link_kbps_20_robots`), with `h10.carries_20_robots_1hz_on_16_kbps.hops` | composed: "holds on every count" / "holds for the processor, the memory and the market's messages, and for the link only when the base schedules the channel and the reports travel one hop" / "does not hold on every count (...)", and "within" / "above" per case, from the data |
| P3-E48-ABSTRACT-CLAUSE, P3-E48-INTRO-CLAUSE, P3-E48-DISCUSSION-CLAUSE, P3-E48-COMPARISON-CLAUSE, P3-E48-CONCLUSION-CLAUSE, P3-E48-LIMITATION-SENTENCE | the same scaled values; "fits" / "does not fit" from the data for the processor and the memory; since 11 Nov the link claim is the qualified one of P3-H10-VERDICT-SENTENCE (the same three `airtime.rows`; the abstract and the long form print the three rates, the conclusion the condition only); the comparison with the 13.8 kB/s convoy controller of [25], at `messages.bytes_per_robot_hour."1"` and at `messages.secured.bytes_per_robot_hour."1".mac8` | composed |
| P3-E48-STATUS-SENTENCE | E48: the fields of Section 4.2 that are missing from the file | composed |
| P3-E46-N-RUNS, P3-E46-DESIGN-SENTENCE, P3-E46-COMPUTE-SENTENCE | E46 fit `n_rows`, `n_cells`, `design`, `run_s_mean`, `cpu_h` | count; composed; pending |
| P3-E46-RESULTS-RULES | E46 cells per rule and split (k = 1, q = 0): `efficiency_loss_pct`, `operator_budget_musd` (surplus / deficit from the sign), `settled_earth_musd`, `open_end_musd`; checked: one allocation (efficiency loss equal across rules; the rule-minus-rule pairs on `delay_h` and `delivered` exactly zero; budget zero under none and posted) | composed |
| P3-E46-RESULTS-IR | E46 cells `ir_violations` (honest cells and all cells); pairs `coalition {S} - alone, owner {o} ({split})` on `profit_usd` (`b_mean` = alone profit); fit `H5.{split}.clause3.rows` | composed |
| P3-E46-RESULTS-MANIP, P3-E46-RESULTS-AUDITS | E46 fit `max_gain.{rule}.{split}` (owner, k, gain with CI, `system_cost_h` with CI, `system_cost_usd`); `audits.{rule}.{split}.{q}` (`recovered_share`, `net_gain`) | composed |
| P3-H5-VERDICT-SENTENCE, P3-H5-ABSTRACT-CLAUSE, P3-H5-INTRO-CLAUSE | E46 fit `H5.clause1..3` (`tested`, `supported`, and the intervals `lo`, `diff_mean`/`diff_hi`, `min_upper`/`min_lower`) against the rules of Section 4.1, with `supported` checked against the intervals | composed: supported / not supported / not tested, from the data |
| P3-E46-ABSTRACT-CLAUSE, P3-E46-INTRO-CLAUSE, P3-E46-DISCUSSION-CLAUSE, P3-E46-COMPARISON-CLAUSE, P3-E46-IMPLICATION-CLAUSE, P3-E46-CONCLUSION-CLAUSE | the rules with zero IR violations in both splits; the budget's sign per rule; the largest gain; the audits' net gain at 20 %; the smallest owner (C, 3uneq, posted) against Kondor [39] | composed; pending |
| P3-E46-STATUS-SENTENCE | E46 fit `short_cells` | composed |
| P3-E46-POSTHOC-SENTENCE | E46 fit `exploratory.allocation_fixed_gain.{rule}.{split}` (`gain`, `lo`, `hi`) and `exploratory.reallocation_term.{split}` (`mean`, `sd`); made after the runs, labelled so in the text | composed; pending until BACKEND adds the block |
| P3-E46-TARIFF-SENTENCE | E46 fit `tariff_usd_per_tkm.{split}`, `audit_penalty_multiple` (copies of the design file) | composed |
| P3-E46-RESERVE-SENTENCE (5.5, right after P3-E46-RESULTS-RULES; moved out of 3.5 in draft 3, referee round 2 finding 5, so that 3.5 keeps only the rule's definition) | E46 run parts (`results/E46_parts/`, each job's `alts`): the share of jobs with at least one competing free vehicle at the dispatch instant and the share priced by the tariff reserve, per split | composed |
| P3-E46-SURPLUS-SENTENCE (6.1, right after P3-E46-TRANSFERS-CLAUSE and before the typed mirror-image sentence) | E46 cells: the none-rule profits per owner and split; the pairs' alone means (`b_mean` of the coalition-minus-alone rows); fit `H5.{split}.clause3.rows` for ABC (each owner's Shapley payoff) and the transfers: the pooling gain over alone per split, each owner's share of it under no payments and under the Shapley sharing, and the transfer as the difference between the two shares; direction from the data (draft 3: owner C's share is the largest under the Shapley sharing and larger still under no payments) | composed; direction from the data |
| P3-E46-LOSS-SENTENCE (4.2, E46 paragraph; since draft 3 the only full statement of the perfect radio, 3.3 keeping one short mention) | `data/scenarios/E46-design.json` `message_loss.value` and `.flag` | composed; design input |
| P3-E46-BUDGET-SENTENCE (5.5, after P3-E46-RESULTS-RULES) | E46 cells `operator_budget_musd` per rule and split with a bootstrap interval over seeds; the first-price budget stated as tariff receipts less true carrier cost | composed |
| P3-E46-TRANSFERS-SENTENCE (5.5, after P3-E46-BUDGET-SENTENCE) | E46 fit `H5.{split}.clause3.rows` and the posted-price cells: each owner's Shapley payoff less its posted-price cash, per split, and the settlement on Earth including the transfers | composed |
| P3-E46-VS-NONE-SENTENCE (5.6, after P3-E46-RESULTS-IR) | E46 cells: each owner's profit under first, second and posted price minus its profit under none, paired by seed, with intervals (needs per-seed profits from the run parts or a new pairs row `rule - none, owner {o} ({split})`) | composed |
| P3-H5-POWER-CLAUSE (5.7, after P3-H5-VERDICT-SENTENCE) | E46 fit `exploratory.allocation_fixed_gain.first.{split}` (`gain`, `lo`, `hi`), labelled post hoc; states that the registered measure includes the deviator's own delay | composed |
| P3-E46-TRANSFERS-CLAUSE (6.1) | as P3-E46-TRANSFERS-SENTENCE: the transfer amounts per split, one clause | composed |
| P3-E46-VS-NONE-CLAUSE (6.1) | as P3-E46-VS-NONE-SENTENCE: whether any owner is worse off under a paid rule than under none, one clause | composed; direction from the data |
| P3-H5-POWER-ABSTRACT-CLAUSE (abstract, after P3-H5-ABSTRACT-CLAUSE), P3-H5-POWER-CONCLUSION-CLAUSE (conclusion, after P3-E46-CONCLUSION-CLAUSE) | as P3-H5-POWER-CLAUSE, one short clause each (about 20 words; the abstract's typed part is 171 words and the conclusion's 126) | composed |
| P3-E48-REFERENCE-SENTENCE (4.2, E48 paragraph) | `data/scenarios/E48-design.json` `flight.processor`, `flight.benchmark`, `flight.source`, `laptop.processor`, `laptop.benchmark`, `laptop.benchmark_note`, `flight.factor`, `flight.factor_range` | composed; design input, Assumed |
| P3-E48-MTBF-SENTENCE (4.2, E48 paragraph; since draft 3 the only statement of the repair time and the re-election delay in that paragraph, the typed duplicates having been removed) | `data/scenarios/E48-design.json` `failover.mtbf_levels_h`, `failover.repair_h`, `failover.reelect_h`, `failover.seeds`, `failover.regime` | composed; design input, Assumed |
| P3-E48-HORIZONS-SENTENCE (4.2, E48 paragraph; since draft 3 the only statement of the horizons and the extrapolation, the typed duplicate having been removed) | `data/scenarios/E48-design.json` `runs.horizon_days` per multiple and `runs.seeds` | composed; design input |
| P3-E48-TRAFFIC-NOTE (5.2, after the bytes-per-robot-hour sentence) | E48 `messages.per_robot_hour` and `bytes_per_robot_hour` per multiple against the status rate (`status_hz` x 3600) and the status bytes: the share of messages and of bytes that is the heartbeat | composed |
| P3-E48-ROUND-SENTENCE (5.1, after P3-H10-VERDICT-SENTENCE) | E48 `classes.BASE.cpu_auction_round_ms` (`median`, `p99`) x `flight.factor` against a one-second decision; what the scaled round does to H10 | composed; direction from the data |
| P3-OWN-CHECKS-SENTENCE (3.6) | `results/vv_phase5.json` rows of the seven market and sizing checks (none rule equals the pooled regime; one owner has no payments and a zero budget; Shapley payoffs sum to the grand coalition's value; k = 1 reproduces honest payments; the audit at q = 0 charges nothing and at q = 1 charges m times every misreport; the E48 timers leave the event trace bit-identical; the ledger after a merge holds no job twice), once B-79 batch 3 lands | composed; pending |
| P3-REFERENCES | `NOTES.md` | numbered list |
| TABLE:vehicles | CAT and SCN (built: value and flag per cell) | built HTML |
| TABLE:E48_sizing, TABLE:E48_link | E48 `classes`, `flight`, `laptop`; since 11 Nov Table 6 reads `classes.*.link` (`antenna_m`, `freq_ghz`, `tx_power_w`, `mutual_horizon_m`, `worst_hop_kbps` or the words "beyond the horizon" from `beyond_horizon_at_worst_hop`, `longest_hop_kbps` at `longest_hop_m`, `latency_budget_ms`, `reachable_share`; BASE `uplink_from_small_kbps_at_worst_hop` in the table note) and `classes.*.link_free_space_upper_bound.worst_hop_kbps` (the upper-bound column) | built HTML |
| TABLE:E46_rules, TABLE:E46_owners | E46 cells (`profit_{A,B,C}_musd`, `operator_budget_musd`, `efficiency_loss_pct`, `settled_earth_musd`, `open_end_musd`, `ir_violations`); E46 pairs (coalition minus alone rows) | built HTML |
| P3-ID-FIX-SENTENCE | `results/id_fix_evidence.json` (`runs`, `identical`, `ids_reused_pre/post`, rows' `items`, `exp`) | composed |
| P3-E48-SECURED-LAYOUT-SENTENCE (3.4, the radio unit) | E48 `messages.secured.bytes_per_type.header` (`space_packet`, `lrip`, `security_header`, `mac` [narrow, wide], `signature`) and `.map` (checked: position at 1 Hz with status and intent at 0.1 Hz replace the 1 Hz status message; the landing announcement is sent once plus three repeats; grant and award are the signed types; the ledger entry is not on the air; the wider code adds its bytes to every type but the two signed ones) | composed; design input, Design |
| P3-E48-AIRTIME-METHOD-SENTENCE (4.2, E48 paragraph) | E48 `airtime.robots`, the `eta` of the scheduled and the slotted `airtime.rows` (checked: the access strings name a 20 % guard and 1/e), `revision.two_ray_in_the_mesh.e40_month.epochs` and `.scenario` (checked: C_AUCTION, 30 % load, loss 0.10, seed 1, the month with the least direct-to-Earth visibility at BASE) | composed; design input, Assumed |
| P3-E48-LINK-LAW-SENTENCE (4.2, E48 paragraph) | E48 `classes.*.link` (`worst_hop_m`, `peer_antenna_m`, `law`, `loss_db_worst_hop`, `mutual_horizon_m`) and `data/scenarios/E48-design.json` `radio` (`bandwidth_mhz`, `antenna_gain_dbi`, `noise_figure_db`, `implementation_margin_db`, `worst_hop_m`); the law's source is [21] as note 03 of the LRIP research notes cites it (Q2, E1) and the horizon rule [63] | composed; checked: the loss at the worst hop equals the two-ray formula, the horizon equals sqrt(2 R h1) + sqrt(2 R h2) |
| P3-E48-RESULTS-AIRTIME (5.2, second paragraph) | E48 `messages.secured.bytes_per_type.mac8` and `.mac16`, `messages.secured.per_robot_hour."1"`, `messages.secured.bytes_per_robot_hour."1"` (`mac8`, `mac16`), `targets.robots`, `targets.bytes_per_s_per_robot`, `targets.link_kbps_20_robots`, `h10.carries_20_robots_1hz_on_16_kbps.hops`, `revision.two_ray_in_the_mesh.e40_month.variants.default` (`hop_histogram`, `robot_epochs_cut_off_share`, `robot_epochs_with_base_up`), M `connectivity.rover_2.5m` `median_hops` at the radio range (checked: above the month's mean), and four `airtime.rows` (secured MAC 8 B: scheduled at the measured hops, slotted at the measured hops, scheduled at one hop, scheduled at two hops; `channel_kbps_needed`, `fits_16_kbps`) | composed; "within" / "above" the target per row from the data |
| P3-E48-REVISION-DATE (4.1, 4.6, 5.8, 7) | E48 `revision.date` | day month year |
| P3-E48-CORRECTION-SENTENCE (7, "The link budget was corrected once") | E48 `classes.*.link_free_space_upper_bound.worst_hop_kbps` (the first version's rates) against `classes.*.link` (`worst_hop_kbps`, `worst_hop_kbps_if_visible`, `mutual_horizon_m`, `beyond_horizon_at_worst_hop`, `antenna_m`, `worst_hop_m`) | composed; checked: the classes beyond the horizon are the two with the lowest antennas and their free-space rate is more than 100 times the flat-ground rate (the typed "more than two orders of magnitude"); the other classes' rates fell |

## Phase 6 keys (revision of 11 Nov 2026: position, time, the shared map, the stack and its security, market and reality)

Section and table numbers in the rows above this heading are those of draft 3. In the revision the marketplace moved from 3.5 to 3.9, the checks
from 3.6 to 3.10, "What did not work" from 5.8 to 5.14, Future work from 6.5 to 6.6, the Conclusion from Section 8 to Section 9, and Tables 5, 6, 7
and 8 became Tables 6, 7, 8 and 9 (the keys and their sources did not change). P3-H5-POWER-ABSTRACT-CLAUSE and P3-H5-POWER-CONCLUSION-CLAUSE are
still built and are no longer in the text (the abstract and the conclusion needed the room for the Phase 6 clause); P3-E55-SENTENCE and
P3-B97-SENTENCE were pending markers and are superseded by the composed keys below. The abstract and conclusion limits (300 and 250 words) are now
enforced even when a key elsewhere is pending; only a pending marker inside the abstract or the conclusion itself relaxes them. `references()`
keeps the punctuation after a URL outside the link and requires the entries of NOTES.md to be numbered 1..N in order.


Sources: P = `lunarsim/atc/pnt.py` `DEFAULTS` (the inputs of E50); E50 = `results/E50_summary.json`; E51 = `results/E51_clocks.json`;
E51b = `results/E51b_clocks.json`; E53 = `results/E53_bitrate.json`; E54 = `results/E54_dtn.json`; PR6 = `paper/atc/PREREG6.md`.
Files that do not exist yet and whose names are proposed here, not promised by BACKEND: `results/E50b_summary.json` (B-90b),
`results/E52_sync.json` (B-92), `results/E54b_ledger.json` (B-94's two ledger lifetimes), `results/E55_integrity.json` (B-95),
`results/B97_realdata.json` (B-97); E50's 8x cells are the keys `errors."8"` and `seeds."8"` of the E50 file. Each prints as
`[[PENDING ...]]` until its file (or field) exists; when it lands, the composing function for that key has to be written against the
file's real schema (today those functions only raise the pending).

| Key | Source | Format |
|---|---|---|
| P3-NAV-LAYERS-SENTENCE (3.5) | P: `dr_firm`, `dr_loose`, `slope_loose_deg`, `dr_shadow`, `heading_sigma_deg`, `uwb_sigma_m`, `uwb_range_m`, `radio_sigma_m`, `radio_range_m`, `beacons`, `beacon_sigma_m`, `max_peers`, `fix_sigma_lit_m`, `fix_sigma_dark_m`, `fix_fail_dark`, `fix_spacing_lit_m`, `fix_spacing_dark_m`, `fix_stop_s`, `fix_trigger_m`, `lans_95_m`, `lans_availability`, `budget_m` (checked equal to `safety.D0_M`; availability checked zero to 2028 and rising) | composed; model inputs |
| TABLE:nav (Table 4, 3.5) | P, the same keys plus `gyro_drift_deg_h`; flags and sources typed in the build from research note 01 section D | built HTML |
| P3-E50-DESIGN-SENTENCE (4.2) | E50 `design` (`regime`, `regime_kw`, `roads`, `dt_s`, `budget_m`, `shift_h`, `region_rule`, `lans_variant_year`), `seeds` (checked: auction regime, roads, loss 0.10, 2028; the fourth layer set equals the third in 2028; seed counts equal the cells' n) | composed |
| P3-E50-RESULTS-ERRORS (5.8) | E50 `errors.{mult}.{set}.{all,near,away}.p95_m` (mean, ci), `errors.{mult}.{set}.all.share_b95_over_budget`, `errors.{mult}.dr.shift_p95_m_mean_over_seeds`, `h9.{mult}.dr_first_driving_hour_p95_over_budget` (checked against the hourly list) | composed |
| P3-H9-VERDICT-SENTENCE (5.8) | E50 `h9.{mult}` (`dr_first_driving_hour_p95_over_budget`, `ranging_near_p95_m`, `fixes_away_p95_m`, the three `_supported` flags, recomputed from the numbers by the file's rule and compared), `errors.{mult}.lans@2030.away.p95_m` | composed: "supported" / "not supported" per clause, "inside" / "still outside" from the data |
| P3-E50-FIXSTOP-SENTENCE (5.8) | E50 `errors.{mult}.dr+ranging+fixes.fix_stop_h_per_month`, P `fix_stop_s`, the scenario's fleet size (checked: no stops without the fixes layer; the file's note says the stops are not in the delay) | composed |
| P3-E50-8X-SENTENCE (5.8) | E50 `errors."8"` | composed; pending until the 8x cells land |
| P3-E50B-SENTENCE (5.8) | `results/E50b_summary.json` (proposed) | pending |
| TABLE:E50_errors (Table 10, 5.8) | E50 `errors.{mult}.{set}`: `all.median_m`, `all.p95_m`, `near.p95_m`, `away.p95_m`, `all.share_b95_over_budget`, `fix_stop_h_per_month` | built HTML |
| P3-TIME-SCALE-SENTENCE (3.6) | computed in the build from the constants of [23] (Table I) and the IAU's L_G, as Proposition 3 states them; checked against E51 `constants.rate_moon_minus_earth` (within 5e-14), against 56.02 and 58.7 microseconds a day, and against the three published values (within 0.01) | composed |
| P3-TIME-MODEL-SENTENCE (3.6) | E51 `constants`: `classes.crystal` (`y_lo`, `y_hi`, `ageing_per_month`), `classes.csac` (`y_sigma`, `ageing_per_month`), `tt_sigma_s`, `guard_s` | composed; model inputs |
| P3-E51-DESIGN-SENTENCE (4.2) | E51 `design` (`scenario`, `classes`, `intervals_s`, `scales`, `guards_s`, `seeds`, `v_stamp_ms`), `contact_share_mean`, the `conflict_pairs_checked` of the crystal's first row, `constants.t_reply_s`; E51b `design` (`thermal_amp`, `thermal_period_s`; checked: half the crystal's measured swing, the atomic clock's temperature term, 24 h) | composed |
| P3-E51-RESULTS-SENTENCE (5.9) | E51 `rows` (lunar scale; crystal and csac at 10 s, 1 h, 1 day, never): `one_way_m_p95`, `one_way_m_median`, `max_abs_clock_s`, `stamp_m_at_1ms_p95`, `two_way_single_sided_m_p95`; the `perfect` row (checked zero); checked: the ranging error grows with the interval, two-way ranging does not depend on it | composed |
| P3-E51-GUARD-SENTENCE (5.9) | E51 `rows` `conflicts_guard_0.01`, `_0.1`, `_1`, `_0` per class and interval; the longest conflict-free interval per guard is computed (checked: the conflict-free intervals are the shortest ones) | composed |
| P3-H11-VERDICT-SENTENCE (5.9) | E51 `h11` (`supported`, `intervals_meeting_both`), recomputed from the crystal's rows (`conflicts_guard_0.1`, `seeds_with_conflict_guard_0.1`, `one_way_m_p95` against `design.uwb_sigma_m`) and compared | composed: "supported" / "not supported" from the data |
| P3-E51B-STEERING-SENTENCE (5.9) | E51b `rows` with `part` = steering: `one_way_m_p95` for `variant` offset and steer per class and interval, `conflicts_guard_0.1`; `estimator`; E51 `constants.tt_sigma_s` (checked: where steering is worse, sqrt(2) x 100 ns / interval exceeds the oscillator's frequency error) | composed: "cut" / "made it worse" from the ratio |
| P3-E51B-MIXED-SENTENCE (5.9) | E51b `rows` with `part` = mixed: `cross_scale_one_way_m_p95`, `cross_scale_conflicts_guard_0.01`, `_0.1` for the two variants per class and interval (checked: the conversion changes no conflict count; the atomic clock has none) | composed |
| TABLE:E51_clocks (Table 11, 5.9) | E51 `rows`, lunar scale, both classes, seven intervals | built HTML |
| TABLE:E51_holdover (Table 12, 5.9) | E51 `holdover.{crystal,csac}.{use}` (`budget_s`, `p5_over_vehicles_s`, `analytic_y95_s`); checked: `analytic_y95_s` equals Proposition 4's formula at y = 0.95 x 8e-7 (crystal) and 1.96 x 3e-10 with the ageing term (atomic clock), and the simulated value is within 6 % of it | built HTML |
| P3-MAP-FRAME-SENTENCE (3.7) | computed in the build from the NAIF frame kernel's three angles (67.8526, 78.6944, 0.2785 arcseconds about axes 3, 2, 1), as Proposition 5 states; checked against `lunarsim/atc/geo.py` `frame_mixup_shift` at the pole, the tile centre and (0, 0) to 0.05 m, against R x the rotation angle, and against `.cache/comms/kernels/moon_de440_250416.tf` when that download is on disk | composed |
| P3-MAP-SYNC-SENTENCE (3.7) | E52 = `results/E52_map.json`: `layers.{hazard,traversability,elevation1}.bytes`, `parameters.tiles_per_day`; `lunarsim/atc/smap.py` `tiles_per_side`, `quadtree_depth`; Proposition 6's bound h (1 + 4 n D) and the flat list N (v + h) with h = 8 B, v = 2 B (checked: every E52 row's `tree_overhead_bytes` is within the bound and its `flat_manifest_bytes` is 10 B a tile) | composed; model inputs |
| P3-E52-DESIGN-SENTENCE (4.2) | E52 `parameters` (`tiles_per_day`, `hazards_per_day`, `keepouts_per_day`, `road_edges_per_day`, `speed_ms`, `hidden_share`, `loss`), `layers`, `route_tiles`, `seeds`, `full_resend_bytes`, the `out_h` and `rate_kbps` values of `rows` | composed |
| P3-E52-RESULTS-SENTENCE (5.10) | E52 `rows` (hazards_first and oldest_first at 16 kbit/s): `tiles_changed_mean`, `bytes_mean`, `share_of_full_resend`, `tree_overhead_bytes`, `flat_manifest_bytes`, `t_hazards_current_s`, `t_all_s`, `hits_during_outage_mean`; the largest `hits_after_contact_mean` per order over every outage and rate (checked: the order changes neither bytes nor the time to finish; the bytes level off after three days; most hits happen during the outage) | composed |
| P3-H12-VERDICT-SENTENCE (5.10) | E52 `h12` (`share_of_full_resend_24h`, `paired_24h.{rate}` with `mean_s`, `seeds_hazards_first_sooner`, `n`; `sooner_at_every_rate`, `supported`), both clauses recomputed and compared | composed: "supported" / "not supported" per clause |
| P3-E52-LIMIT-CLAUSE (6.1) | E52 `rows` `hits_during_outage_mean` at 24 h and 336 h, the largest `hits_after_contact_mean` | composed |
| TABLE:E52_map (Table 13, 5.10) | E52 `rows` per outage at 16 and 100 kbit/s, both orders | built HTML |
| P3-SEC-LAYOUT-SENTENCE (3.8) | E53 = `results/E53_bitrate.json`: `sizes.{message}` (`payload`, `unsecured`, `mac8`, `mac16`, `signed`, `default`), `manifest_bytes.small_rover` (`json`, `compact_cbor`), `conformance_vectors` (checked: every message has the same 14 B of headers; authentication adds 14 B with the 8-byte code, 22 B with the 16-byte code, 70 B with a signature; the messages signed by default are the award, the grant and the manifest) | composed |
| P3-DTN-MODEL-SENTENCE (3.8) | E54 = `results/E54_dtn.json` `parameters` (`custody_timer_s`, `queue_bytes`, `t_hold_s`, `t_rdv_s`, `return_speed_factor`, `grace_s`, `lease_s`) | composed; model inputs |
| P3-E53-DESIGN-SENTENCE (4.2) | E53 `draws`, `eta`, `channels_kbps`, the `rovers`, `position_hz` and `geometry` values of `rows` | composed |
| P3-E53-RESULTS-SENTENCE (5.11) | E53 `rows` (fleet geometry, 20 rovers, auth on and off, 1 and 10 Hz): `per_rover_kbps`, `busiest_link_kbps_p95`, `one_hop_sum_kbps`, `fits_nb_scheduled_p95` per fleet size; `per_rover_at_1hz` (checked: the per-rover rate is the sum of rate x size); `h13.airtime_1hz_scheduled_kbps`, `airtime_1hz_slotted_aloha_kbps` | composed: "within" / "above" from the data |
| P3-H13-VERDICT-SENTENCE (5.11) | E53 `h13` (`at_1hz_kbps_p95`, `at_10hz_kbps_p95`, `supported`), recomputed against 16 kbit/s and compared | composed |
| P3-E53-SPREAD-SENTENCE (5.11), P3-E53-SPREAD-CLAUSE (3.3) | E53 `rows` with `geometry` = spread against fleet, auth on, 1 Hz: `busiest_link_kbps_p95`, `mean_hops_to_base`, `reachable_share` per fleet size (checked: spread carries less on the busiest link, needs more hops, reaches the base less often) | composed |
| TABLE:E53_bitrate (Table 14, 5.11) | E53 `rows` | built HTML |
| P3-E54-DESIGN-SENTENCE (4.2) | E54 `parameters` (`lease_s`, `status_period_s`, `retry_s`, `max_tries`, `grace_s`), `ledger_bytes`, `blackout_days`, `seeds`, `jobs_per_seed`, `reservations_per_seed`, the `loss` and `protocol` values of `rows` | composed |
| P3-E54-RESULTS-SENTENCE (5.12) | E54 `rows` at loss 0.25 (and the award losses at 0.10 and 0.40): `award_lost`, `award_n`, `award_delay_mean_s`, `grant_lost`, `grant_lost_share`, `task_state_n`, `task_state_lost`, `task_state_delay_mean_s`, `aoi_mean_s`, `aoi_worst_vehicle_s`, `stuck_reservations`, `stuck_hours` (checked: custody removes nearly all lost grants; the age of information does not change with custody alone and falls with the lost-link rule; reservations stay stuck only without the rule) | composed |
| P3-H14-VERDICT-SENTENCE (5.12) | E54 `h14` (`lost_jobs_drop_retry_per_seed`, `lost_jobs_sf_ll_per_seed`, `difference_sf_ll_minus_drop_retry`, `stuck_reservations_sf_ll`, `supported`), recomputed and compared | composed |
| P3-E54-LEDGER-SENTENCE (5.12), P3-E54-LEDGER-CLAUSE (6.3) | E54L = `results/E54_ledger.json`: `longest_earth_down_d`, `rows` at loss 0.25 per `lifetime_d` and `protocol` (`bundles`, `lost`, `lost_share`, `delay_mean_d`, `delay_max_d`) (checked: the three lifetimes are 14 days, the longest outage plus one day and 30 days; custody loses bundles only when the lifetime is shorter than the outage) | composed |
| TABLE:E54_dtn (Table 15, 5.12) | E54 `rows` | built HTML |
| P3-E55-SENTENCE (5.13) | `results/E55_integrity.json` (proposed) | pending |
| P3-B97-SENTENCE (5.13) | `results/B97_realdata.json` (proposed) | pending |
| P3-E55-AUTH-SENTENCE (5.11) | E55 = `results/E55_integrity.json` `auth.forgery.{8,16}` (`attempts`, `accepted`, `expected`), `auth.forgery.64` (`per_attempt`, `year_at_10_per_s_union_bound`), `auth.replay.{loss}` (`replays`, `replays_accepted`, `accepted_missed_original`) (checked: accepted forgeries within two standard deviations of attempts x 2^-t; 2^-64 and its union bound over a year; no replay accepted). Supersedes P3-E55-SENTENCE, which is no longer in the text | composed |
| P3-E55-CONSENSUS-SENTENCE (5.11) | E55 `consensus.cells` with F = 1 and f at most 1: the range of `degree_condition_share` per `geometry`; `h16.supported` | composed |
| P3-E55-BASE-NODE-SENTENCE (5.11) | `results/E55_base_node.json` (proposed) | pending |
| P3-HORIZON-SENTENCE (3.3; item 1 of the 11 Nov list) | computed: sqrt(2 R h) with R = 1,737.4 km for the antenna heights of E48 `classes.{LTV1,SMALL,BASE}.link.antenna_m`, and their sums (checked against `classes.*.link.mutual_horizon_m` to 1 m) | composed |
| P3-MESH-HORIZON-SENTENCE (3.3; item 5) | E48 `revision.two_ray_in_the_mesh.mesh_pairs.by_class.{SMALL,HOPPER,LTV1}` (`antenna_m`, `default_max_d_m`, `16k_m3`, `16k_m10`, `16k_m15`, `16k_m10_smooth_horizon` `.survive_share`), `.flag`; `e40_month.variants.*` (`lost_link_epochs_horizon`, `lost_link_epochs_budget`, checked zero); `classes.SMALL.link.mutual_horizon_m` | composed |
| P3-MESH-HOPS-SENTENCE (3.3; item 4) | M `connectivity.rover_2.5m` `median_hops` at the radio range, `n_points`; E48 `h10.carries_20_robots_1hz_on_16_kbps.hops` and `revision.two_ray_in_the_mesh.e40_month.variants.default.robot_epochs_cut_off_share` (checked: mean below 1.1, median two) | composed |
| P3-PROP1-EXAMPLE (Appendix A) | computed: wavelength, free-space loss, breakpoint 4 h1 h2 / lambda, meeting point 4 pi h1 h2 / lambda, two-ray loss and horizon for E48 `classes.{LTV1,SMALL}.link` (`freq_ghz`, `worst_hop_m`, `antenna_m`, `peer_antenna_m`); checked against `breakpoint_m`, `loss_db_worst_hop`, `mutual_horizon_m` (0.06) and that the two laws meet at the stated point; the 0.36 dB of the derivation is checked as 10 log10(sin^2(1/2) / (1/4)) | composed |
| P3-PROP2-EXAMPLE (Appendix A) | computed from `data/scenarios/E48-design.json` `radio` and E48 `classes.{LTV1,SMALL}.link` (`tx_power_w`); checked against `snr_db_worst_hop` (0.06 dB) and `worst_hop_kbps_if_visible` (0.5 %) | composed |
| P3-PROP3-EXAMPLE (Appendix A) | computed from the constants of [23]; the checks of P3-TIME-SCALE-SENTENCE | composed |
| P3-PROP4-EXAMPLE (Appendix A) | E51 `holdover.{crystal,csac}` for the reservation and the 1 m one-way range (`analytic_y95_s`, `budget_s`), `constants` (`t_reply_s`, `classes`), the crystal's `two_way_single_sided_m_p95` (checked: within c x T_reply x y_hi / 2; every analytic holdover equals the formula) | composed |
| P3-PROP5-EXAMPLE (Appendix A) | as P3-MAP-FRAME-SENTENCE | composed |
| P3-PROP6-EXAMPLE (Appendix A) | as P3-MAP-SYNC-SENTENCE; the largest `tree_overhead_bytes` of E52 `rows` with its `tiles_changed_mean` | composed |
| P3-PROP7-EXAMPLE (Appendix A) | computed 2^-64, 2^-32 and their union bounds over a year of ten attempts a second; E55 `auth.forgery.{8,16}`; the checks of P3-E55-AUTH-SENTENCE | composed |
| P3-PROP8-EXAMPLE (Appendix A) | the route samples of `lunarsim.atc.regimes._samples()` (the coordinates E50 uses) for the beacons of P `beacons` (the pad at the scenario's `pad_standoff_km`) and the sites ISRU, SCI_1 and PSR; P `radio_sigma_m`; E50 `errors."1".dr+ranging.away.p95_m` (checked: the closed form equals the trace of the inverse normal matrix; the beacons lie nearly on one line) | composed |
| TABLE:pta (Table 18, Section 8) | built from: E50 `h9`, `seeds`; E51 `h11.supported`, `seeds`; E51b `seeds`; E52 `h12.supported`, `seeds`; E53 `h13.supported`, `draws`; E54 `h14.supported`, `seeds`; E55 `auth.forgery`; E48 `runs.n`, `failover.by_mtbf.*` (`jobs_assigned_twice`, `seeds`); the composed keys P3-E48-CONCLUSION-CLAUSE, P3-H5-ABSTRACT-CLAUSE, P3-E46-N-RUNS, P3-MESH-MAST-DIRECT-SHARE; the numbers of Propositions 3, 5 and 6; the presence of E50's 8x cells and of the files of E50b, the E55 base-node variant and B-97 decides "tested" or "not yet tested" for those rows | built HTML; "supported" / "not supported" and the pending rows from the data |
| P3-B97-DESIGN-SENTENCE (4.2), P3-B97-RESULTS-SENTENCE (5.13) | B97 = `results/B97_realdata.json`: `artemis2.images[]` (`utc`, `fit`, `target`, `range_err_rel`, `range_err_km`, `range_km_spice`, `limb_px.r`, `r_px_predicted`, `off_boresight_err_deg`, `direction_err_deg_best_signs`), `artemis2.camera.focal_px`, `artemis2.scope`, `artemis2.pixel_axis_signs_consistent`; `geometry` (`epochs`, `max_abs_az_diff_deg`, `max_abs_el_diff_deg`, `moon_me_vs_iau_moon_shift_at_base_m`); P `fix_sigma_lit_m` (checked: every frame fitted or named unusable; every range high and every disc small; every off-axis angle low with one sign choice; the scope string says limb navigation, not surface navigation; the geometry agrees to 1e-12 degree; the frame-kernel shift is below 155 m). Supersedes P3-B97-SENTENCE | composed |
| P3-NAV-BUDGET-M (4.1, 4.6) | P `budget_m` (checked equal to `safety.D0_M`) | m |
| P3-TIME-GUARD-S (3.6, 4.6, 7) | E51 `constants.guard_s` | s |
| P3-P6-ABSTRACT-CLAUSE, P3-P6-INTRO-CLAUSE, P3-P6-DISCUSSION-CLAUSE, P3-P6-CONCLUSION-CLAUSE | E50 `h9."1"` (`ranging_near_p95_m`, `fixes_away_p95_m`, `dr_first_driving_hour_p95_over_budget`, flags) and `errors."1".lans@2030.away.p95_m`; E51 `h11.supported`, `constants.guard_s`, the crystal's `one_way_m_p95` at 10 s; E52 `h12.supported`, the 24 h hazards-first row (`share_of_full_resend`, `bytes_mean`); E53 the fleet rows at 20 rovers and 1 Hz with authentication on and off (`per_rover_kbps`, `busiest_link_kbps_p95`), `h13` (`supported`, `airtime_1hz_scheduled_kbps`), the spread row's `reachable_share`; E54 `h14`; the ledger clause of P3-E54-LEDGER-CLAUSE | composed: "within" / "outside", "keep" / "do not keep", "suffices" / "does not suffice", "supported" / "not supported" from the data |
| P3-P6-COMPUTE-SENTENCE (4.7) | E52 `run_s`, E53 `run_s` | composed |
| P3-FAMILY-SENTENCE (4.1), P3-FAMILY-H9-SENTENCE (5.8), P3-FAMILY-H13-SENTENCE (5.11), P3-FAMILY-H14-SENTENCE (5.12), P3-FAMILY-LIMIT-SENTENCE (7) | FAM = `results/phase6_family.json`: `alpha`, `hypotheses.{H10,H14,H15a}.holm` (`p_adjusted`, `rejected_at_0.05`), `hypotheses.H10.p_intersection_union`, `hypotheses.H14` (`p`, `seeds_fewer`, `seeds_more`, `seeds_tied`, `mean_diff_jobs`), `hypotheses.H15a` (`p`, `p_note`), `hypotheses.H9.clauses.*` (`seeds_on_predicted_side`, `value_m`, `supported`), `hypotheses.H13.clauses.*` (`draws_on_predicted_side`, `busiest_kbps_p95`) (checked: the family is the five hypotheses and Holm covers the three with a `holm` block; Holm's adjusted values and decisions are recomputed from the three p-values; H14's p is the exact one-sided sign test of its counts, its seeds sum to E54's and its mean difference is E54's; the sign test and the registered interval agree on H14; H9's clauses equal E50's at today's fleet and H13's values equal E53's). Table 18's H9, H13 and H14 rows use the same file | composed: "supported" / "not supported", "every seed" / "no seed", "below" / "above" from the data |
| P3-CHECKS6-SENTENCE (3.10), P3-CHECKS6-OUTCOME-SENTENCE (5.14) | VV6 = `results/vv_phase6.json`: the rows whose `papers` holds P3 (`id`, `kind`, `technique`, `passed`, `skipped`, `error` / `rel_error`, `tolerance`), `summary`, `commit`; the row `G1` (`basis`: the count before "summary values compared"; `simulated`: the count that differ; `unit`) (checked: the summary recounted from the rows, every passed flag recomputed, the ids are the positioning, time, map, link and degenerate-case rows, all of kind V) | composed |
| P3-E55-BASE-NODE-SENTENCE (5.11), no longer pending | E55 `consensus_with_base_mast.cells` against `consensus.cells`, fleet geometry, the cells with f at most F: the range of `connected_share` with and without the mast and of `agreement_share` with it (checked: the same cells; connected more often with the mast in every cell; agreement under half the runs). Table 18's row on agreement by averaging uses the same cells | composed |


## Keys of the referee round (11 Nov 2026, after reports/referee_phase6_p3.md and reports/referee_phase6_decisions.md)

Sources added: E50C = `results/E50_errors.csv` (per seed and region); REF = `reports/referee_phase6_p3.md` (the referee's own rerun, read
from the report and attributed to it in the text, never presented as a result of this paper); SCH = `lunarsim/schemas/lrip-v0.1.json`;
E46P = `results/E46_parts/*_alone.json.gz` and `*_pooled.json.gz`; D46 = `data/scenarios/E46-design.json`; E50b = `results/E50b_summary.json`.

### Awaited keys (decision A4: no pending marker prints)

`fill_await(key, fn, plain, task)` in `build_p3.py`: while the file or field is absent the key is one plain sentence that says what is not in
and where it will go, and the build lists the key under "awaited". When the block is in its file and the composing function is not yet
written, the build stops (`--allow-pending` builds a draft with the plain sentence). The build also stops if a `[[PENDING` or `[[CHECK`
string would reach `paper.html`, in the text or in a comment.

| Key | Awaits | File and block it will read |
|---|---|---|
| P3-E50-8X-SENTENCE (5.8) | E50 at eight times the fleet | `results/E50_summary.json`, `errors."8"` (its composer exists and fills itself) |

### Composed keys added in the referee round

| Key | Source | Format |
|---|---|---|
| P3-E46-MONEY-SENTENCE (3.9) | the scenario file `vot_usd_per_h`, `operator_cost_per_h`; D46 `shipper_value.what`, `.flag`, `private_costs.true_cost` (checked: 5,000 / 1,000 / 100 USD an hour by priority, undelivered items censored at the horizon, wear half the unit cost per life hour, operator time at 1,000 USD an hour) | composed; design inputs, Assumed |
| P3-E46-CENSOR-SENTENCE (5.6) | E46P: per owner, split and seed `owners.<o>.items`, `.delivered`, `.delay_usd` of the alone and the pooled runs; E46 pairs `b_mean` (the alone profit) (checked: one run per seed; alone, owner C delivers under a tenth of its items and A and B most of theirs; the alone delay cost is within the alone loss) | composed |
| P3-E46-SHAPLEY-NOTE (5.7) | E46 fit `transfers.3eq.C.mean`; E46 cells `settled_earth_musd` of the posted price with equal shares (checked: the transfer is more than five times the cash) | composed |
| P3-LIMIT-LINK-SENTENCE (7) | E48 `airtime`, `messages.secured.bytes_per_type.mac8`; E50C seed 1 (parked and driving steps); E54 `link_shares` | composed; "above" / "within" from the data |
| P3-LIMIT-LRIP-SENTENCE (7) | SCH (the checks of P3-SEC-LAYOUT-SENTENCE); E53 `sizes.POSITION.mac8`, the fleet rows at 20 rovers and 1 Hz, `per_rover_at_1hz.on` | composed |
| P3-LIMIT-NEAR-SENTENCE (7) | E50C (the share of driving steps with two or more beacons in view; the share of those steps over the budget); REF finding M5 (the reading within 1 km and the three sensitivity values, attributed to the referee) | composed |
| P3-MESH-FRESNEL-SENTENCE (3.3), P3-MESH-FRESNEL-CLAUSE (6.3) | M `los_by_distance_band` `2.5-2.5` `2-5 km`: `fresnel_0.6_2.4GHz`, `fresnel_0.6_400MHz`, `los_0m` (checked: 400 MHz below 2.4 GHz below bare line of sight; the file's note names the 0.6 threshold) | composed |
| P3-E50B-SENTENCE (5.8), no longer pending | E50b `design` (`stop_s`, `base`), `seeds`, `e50_reproduced_all_seeds`, `metrics.delay_mean_h`, `.road_wait_h`, `.violations` (`without_stop_time`, `with_stop_time`, `diff_mean`, `diff_ci95_bootstrap`, `paired_t_p`, `seeds_higher`, `seeds_lower`, `n_seeds`), `stops` (`engine_fix_stop_h_mean`, `perfect_run_fix_stop_h_mean`, `fixes_inside_single_lane_share`) (checked: E50's seeds and stop time; the arm without stop time reproduces E50; the difference is with minus without; the navigation replay's fix time equals E50's; less fix time is inserted than the replay has, hence "a lower bound"; no violation with stop time) | composed: "rose" / "fell", "excludes" / "includes" zero, "did not change" from the data; labelled exploratory |

### Keys whose composition changed in the referee round (same key, new sources or wording)

| Key | What changed | Added source and checks |
|---|---|---|
| P3-E50-DESIGN-SENTENCE, P3-E50-RESULTS-ERRORS | the region rule stated as chosen with the experiment, with its share of driving steps; the matched filter; the share of steps over the budget, the largest errors and the own-bound share inside the region | E50C (near plus away is every driving step; the per-seed table gives the summary's percentile) |
| P3-H9-VERDICT-SENTENCE, P3-FAMILY-SENTENCE and its siblings, the P3-P6 clauses, TABLE:pta | H9 and H10 of the second registration written with a prime; clause 2 "depends on the reading"; Holm with all five hypotheses counted and H14's sign test two-sided, recomputed | REF finding M5: the four readings of seeds 1 to 6 and three sensitivity values, parsed from the report (checked: its first row reproduces E50's seeds 1 to 6; the three other readings are above the budget in every seed) |
| P3-H11-VERDICT-SENTENCE, P3-H12-VERDICT-SENTENCE, P3-H13-VERDICT-SENTENCE | the ranging half of H11, H12 and H13 reported as design calculations | E51 `constants.tt_sigma_s` x c against `design.uwb_sigma_m`; E52: changed tiles over all tiles equals the share, and the paired means times the link rate are constant; E53: 20 x the per-rover rate equals the busiest link |
| P3-DTN-MODEL-SENTENCE, P3-E54-DESIGN-SENTENCE, P3-E54-RESULTS-SENTENCE, P3-H14-VERDICT-SENTENCE, TABLE:E54_dtn | the lost-link rule of decision B1 (a silent holder's segment is marked unconfirmed, not released); H14's second clause "not testable as written"; the retry budget; the returns a seed | E54 `stuck_definition` (checked: an unconfirmed release, not a vehicle in the segment), `lost_link_returns_per_seed`, `reservations_per_seed` |
| P3-E54-LEDGER-SENTENCE, P3-E54-LEDGER-CLAUSE | the count as a calendar calculation: 11 of 31 bundles, the same in every seed | E54 `earth_up_share`, `blackout_days`; E48 `revision.two_ray_in_the_mesh.e40_month.base_dte_share` (checked: bundles and losses are whole multiples of the seeds) |
| P3-SEC-LAYOUT-SENTENCE, P3-E53-DESIGN-SENTENCE | what version 0.1 serialises; 11 of 15 types in the traffic model; 12 B of Proximity-1 framing; the parked share of the positions | SCH `messages[POSITION].fields`, `framing.lrip_header`, `framing.proximity1_frame_bytes` (checked: 104 bits; no field named frame, datum, scale or covariance); E53 `per_rover_at_1hz.on` against `sizes` |
| P3-E48-RESULTS-CPU, P3-E48-ROUND-SENTENCE, P3-H10-VERDICT-SENTENCE, the P3-E48 clauses, TABLE:E48_sizing | the four class timings as one measurement; the memory as a sum of estimates; the round as the simulator's whole-fleet dispatch call | E48 `classes.*.peak_memory_note` (checked: names the four summands), `classes.*.cpu_auction_round_ms` equal in every class, `runs.multiples` |
| P3-E48-RESULTS-AIRTIME, P3-MESH-HOPS-SENTENCE, the link wording everywhere | the link claim conditional on one hop, with its basis; the load with all three reports at 1 Hz (41 + 43 + 38 B/s) | E50C seed 1 (parked and driving steps); E54 `link_shares` (`linked_share_driving_time`, `linked_share_driving_time_min_max`, `linked_share_all_time`) |
| P3-PROP1-EXAMPLE, TABLE:E48_link, P3-PROP2-EXAMPLE, P3-PROP4-EXAMPLE, P3-PROP6-EXAMPLE, P3-PROP8-EXAMPLE | the gaps the referee named; the referee's spherical-ground loss and rates, attributed; the construction site in Proposition 8 | REF finding M14, parsed (checked: its flat-ground side equals Table 7's longest-hop loss and rates; its ratios lie in its stated range); the route sample `CONSTR`; E50 `errors.1.dr+ranging.near.median_m` |
| TABLE:nav | flags corrected to the research notes (the navigation service's target against its simulated 17.2 m; the dark-fix failure share Assumed; the 6.6 % dropped; "typically under 2 %" as a design assumption; the beacon survey as an assumption on the site model) | typed flags, from note 01 section D and note 02 |
| TABLE:pta | a fourth status, "calculated from assumed inputs" (six rows, checked), "not testable as written", and one row per awaited task | as the keys above |

Typed in the referee round with no file behind them: the commit times and hashes of the second registration and of its first result (Section 4.1;
from `git log`), and the three numbers 10 m, 1 m and 50 m that name the referee's sensitivity cases.

### Second pass, part 1 (12 Nov 2026): three awaited results landed and have composers

Still awaited (plain sentences): P3-E48-MEMORY-SENTENCE and P3-E48-ROBOT-ROUND-SENTENCE (B-105), P3-LRIP-V02-SENTENCE (B-100). B-102 (overlap
durations) is the companion paper's and is named in one typed sentence of Section 7. P3-E50-READINGS-SENTENCE no longer exists: the readings are
inside P3-H9-VERDICT-SENTENCE. The referee report is no longer read by the build; every number the first pass took from it now comes from a results file.

| Key | Source | Format |
|---|---|---|
| P3-H9-VERDICT-SENTENCE (5.8), P3-LIMIT-NEAR-SENTENCE (7), the P3-P6 clauses, TABLE:pta | E50N = `results/E50_near_base.json` (B-101): `readings`, `budget_m`, `multiples.{1,4}` (`seeds`, `e50_reproduced_all`, `share_of_driving.{a,b,c,e}.mean`, `sets.{dr+ranging, dr+ranging+fixes}.{a,b,c,d,e}`: `in_p95_m_mean`, `in_p95_m_ci95_seeds`, `seeds_inside_budget`, `seeds_with_steps`), `sweep` (`seeds`, `layer_set`, `rows` by `param` radio_sigma_m and uwb_sigma_m) (checked: E50's seeds, reproduced; d equals e and covers every driving step, so its value is E50's overall percentile; reading a is E50's near-base percentile; the clause holds in every seed under a and in none under b, c, e at both fleet sizes; the long-range ranging error decides it under a; the ultra-wideband error moves it by under 5 %) | composed; "every seed inside" / "no seed inside" from the data; the verdict "depends on the reading", with the registered wording stated as failing in every seed; eight times the fleet stated as not computed |
| P3-E53-DRIVING-HOPS-SENTENCE (5.2), P3-LIMIT-LINK-SENTENCE (7), TABLE:pta | E53 `driving_split` (B-103): `pool_driving_share`, `e40_month` (`driving`, `all`: `robot_epochs`; `check_against_E48`), `e53_auth_20_rovers.{fleet_driving, fleet_parked}."1 Hz"` (`mean_hops_to_base`, `reachable_share`, `busiest_link_kbps_p95`, `scheduled_airtime_p95_kbps`, `slotted_aloha_airtime_p95_kbps`), `status_intent_at_1hz` (`bytes_position_status_intent_auth`, `three_beacons_20_rovers_kbps`, `sources_20_rovers_kbps`, `scheduled_airtime_p95_kbps`), `e54_link_shares_30_seeds` (checked: reproduces E48's month; driving positions need more hops, reach the base less often and load the busiest link less; the 1 Hz load is the sum of the three sizes times the fleet; E54's share is the one quoted in 5.2) | composed; "within" / "above" from the data |
| P3-E48-SPHERICAL-SENTENCE (5.3), P3-PROP1-EXAMPLE, TABLE:E48_link (new column), TABLE:pta | E48 `revision_b104` (B-104): `method`, `source_note`, `airtime_needed_kbps`, `verdicts_moved`, `per_class.*` (`longest_hop.d_m`, `.loss_db`, `.kbps`, `range_m_for_kbps_spherical`, `range_m_for_kbps_flat`, `reachable_share_spherical`, `verdicts_flat_vs_spherical`) (checked: its flat-ground side is Table 7's longest hop and rate; spherical loss above flat above free space; the one verdict that moves is 1 Mbit/s at the rovers' longest hop; airtime, 16 kbit/s and the mast-reach shares do not move; the source note says checked against P.526-16) | composed; a calculation |

### Second pass, part 2 (12 Nov 2026): B-105 landed

Still awaited (one plain sentence): P3-LRIP-V02-SENTENCE (B-100).

| Key | Source | Format |
|---|---|---|
| P3-E48-ROBOT-ROUND-SENTENCE (5.1), the round wording of P3-E48-ABSTRACT-CLAUSE, -INTRO-, -DISCUSSION-, -CONCLUSION-CLAUSE, P3-H10-VERDICT-SENTENCE, TABLE:pta | E48 `per_robot_round` (B-105): `revision`, `laptop_ms_by_multiple.{1,4,8}` (`n`, `median_ms`, `p99_ms`, `robots_per_round_mean`, `days`, `flight_median_ms`, `flight_p99_ms`, `flight_p99_ms_range`), `whole_fleet_dispatch_call_ms_pooled.p99` (checked: flight values = laptop values x `flight.factor` and its range; a 30-day month, seed 1; fits one second at 1x and not at 4x and 8x at the 99th percentile; the pooled whole-fleet call is within 0.25 s of one robot's largest 99th percentile) | composed; "within" / "above" the one-second decision per fleet size from the data |
| P3-E48-MEMORY-SENTENCE (5.1), the memory wording of P3-H10-VERDICT-SENTENCE and P3-E48-INTRO-CLAUSE, TABLE:pta | E48 `measured_memory` (B-105): `revision`, `mb_by_multiple.{1,4,8}` (`all_at_once_peak`, `all_at_once_plus_planner_p99`, `bid_policy.peak`, `safety_check_peak`, `reservation_window_24h.peak`, `ledger_month.peak`, `planner_working_peak_p99`, `process_peak_working_set_mb`), `estimate_mb_for_comparison` (checked: tracemalloc, the interpreter, code and numpy buffers not counted; the estimate equals `classes.*.peak_memory_mb`; the measured peak is below it; the bid policy is over 80 % of the peak) | composed |

### Second pass, part 3 (12 Nov 2026): B-100 landed; nothing is awaited

The `fill_await` mechanism stays in `build_p3.py` and has no key at present; the build still stops if a `[[PENDING` or `[[CHECK` string would print.

| Key | Source | Format |
|---|---|---|
| P3-LRIP-V02-SENTENCE (5.11), P3-SEC-LAYOUT-SENTENCE (3.8), P3-LIMIT-LRIP-SENTENCE (7), the last sentence of the P3-P6 abstract, introduction and conclusion clauses, TABLE:E53_bitrate (two new rows), TABLE:pta | SCH2 = `lunarsim/schemas/lrip-v0.2.json` (`messages[POSITION].fields` with `u95_code`, `messages[HELLO].fields` with `frame_id`, `datum_id`, `time_scale` and `declaration_interval_s`, `declaration_rule`, `framing.proximity1_frame_bytes`); E53 `lrip_v02` (`sizes_v0.2`, `sizes_moved`, `manifest_bytes_v0.2`, `per_rover_at_1hz`, `h13_check_v02`, `framing_row`, `traffic_model_coverage`, `conformance_vectors_v0.2`); `results/E53_table_v02.csv` (fleet geometry, authentication on, 1 Hz, framing `lrip` and `proximity1`, five fleet sizes) (checked: POSITION keeps 104 bits, the bound is in the six bits that were spare, no field named covariance, frame, datum or scale in it; the bound's formula and its two special codes are in the schema's note; HELLO declares in 6, 6 and 4 bits; a position without a declaration under the current key epoch is refused; only HELLO and the manifest change size; the busiest link is 20 times the per-rover rate; H13's comparisons come out as with v0.1; in Proximity-1 frames the traffic fits scheduled and not slotted; 11 of 15 types; the table and the block agree at 20 rovers) | composed; "within" / "above" from the data; labelled a calculation on a traffic model |

Typed in P3-SEC-LAYOUT-SENTENCE and checked against the schema's note string, not computed: the bound's formula (0.05 m times 2 to the power of a
quarter of the code) and its top value (1.95 km).

### Second pass, part 4 (12 Nov 2026): the driving split at version 0.2 sizes

| Key | Source | Format |
|---|---|---|
| P3-E53-DRIVING-HOPS-SENTENCE (5.2), P3-LIMIT-LINK-SENTENCE (7), the last sentence of P3-LRIP-V02-SENTENCE (5.11) | E53 `lrip_v02.driving_split` (task B-110): `note`, `pool_driving_share`, `e53_auth_20_rovers.{lrip, proximity1}.{fleet_driving, fleet_parked}."1 Hz"` (`busiest_link_kbps_p95`, `scheduled_airtime_p95_kbps`, `slotted_aloha_airtime_p95_kbps`, `mean_hops_to_base`, `reachable_share`), `status_intent_at_1hz.{lrip, proximity1}` (`three_beacons_20_rovers_kbps`, `sources_20_rovers_kbps`, `busiest_link_20_rovers.{fleet, fleet_driving}.scheduled_airtime_p95_kbps`); the month's robot-epochs and E54's link share still from `driving_split` (B-103) (checked: hops and reach equal those of the v0.1 split; the busiest link carries more with v0.2's heartbeat; the same pool of driving steps; the three reports weigh the same in both versions and v0.2 adds the heartbeat) | composed; "within" / "above" per channel from the larger or the smaller of the plain and the framed value; "above the target in every case" from the four airtimes |

### Part 5 (13 Nov 2026): the E54 replay at version 0.2 sizes

| Key | Source | Format |
|---|---|---|
| P3-E54-V02-SENTENCE (5.12), P3-E54-V02-LIMIT (7), the last clause of P3-LRIP-V02-SENTENCE (5.11), TABLE:pta (H14's row) | E54 `lrip_v02` (task B-111): `values_moved_vs_v01`, `rows.{v0.1, v0.2, v0.2_proximity1}`, `reproduction_of_published_v01`, `h14`, `verdicts`, `sizes_bytes`, `max_queue_bytes_bound`, `seeds`; E54 `rows`, `h14`, `parameters.queue_bytes` (checked, and the build stops otherwise: `values_moved_vs_v01` is empty and every row of v0.2 and of v0.2 in Proximity-1 frames equals the v0.1 row on every key but the byte totals; the v0.1 rows reproduce the published rows; H14's block is the same in the three sets and equal to the published difference; every verdict flag is true; the three message types have the same size in v0.1 and v0.2 and 12 B more framed; the largest store bound is under 1 % of `queue_bytes`) | composed; called a property of the replay's message set, not a test of version 0.2 |

### Part 6 (13 Nov 2026): corrections after the code review (reports/review_phase6_code.md)

Each corrected value prints with one sentence that names the review and the earlier value; the earlier values are read from the dated
`superseded_...` key of the same results file, never typed. No new key; these keys changed their sources and checks:

| Key | New source and checks |
|---|---|
| P3-E52-RESULTS-SENTENCE, P3-E52-LIMIT-CLAUSE, TABLE:E52_map | E52 `superseded_2026-11-13_b118_n1` (`rows`, `h12`): the earlier largest after-contact hits and the one-day count (checked: only the `hits_*` columns differ between the superseded and the current rows; H12 is identical) |
| P3-E54-DESIGN-SENTENCE, P3-E54-RESULTS-SENTENCE, P3-H14-VERDICT-SENTENCE, P3-E54-V02-SENTENCE, TABLE:E54_dtn | E54 `awards_and_jobs` (awards = jobs + two-vehicle team jobs, checked against `award_n`), `lost_link_rule`, `parameters.return_rule` ("papers"), `outcome_definitions`, `h14.clause_2_basis` (checked to say "holds BY RULE, not by measurement"), `h14_variants` (the same difference with censored messages counted and under the earlier return rule), rows of protocol `sf_ll_pre_review`, `superseded_2026-11-13_b118` (the earlier age of information, task-state delay and losses, grant losses and returns; checked: no award loss and not H14's first clause changed), `lrip_v02.reproduction_of_main_table_v01` |
| P3-E55-AUTH-SENTENCE, P3-E55-CONSENSUS-SENTENCE, TABLE:pta | E55 `replay_trial_description` (checked: drawn from the whole log, about 1 % inside the window), `replay_recent` (`added`, `setup`, `loss.*`: `replays`, `replays_accepted`, `accepted_missed_original_inside_window`, `accepted_other`; checked: every accepted copy is the case Proposition 7(b) allows), `h16.robust_evidence_by_basis` |
| P3-E48-ROBOT-ROUND-SENTENCE, the round wording of the P3-E48 clauses and of P3-H10-VERDICT-SENTENCE, TABLE:pta | E48 `per_robot_round.timing_passes.by_multiple.*` (`flight_p99_ms_by_pass`, `laptop_p99_ms_by_pass`, `flight_p99_ms_over_passes_and_factor_range`, `against_1s_at_central_factor`, `against_1s_over_passes_and_factor_range`), `laptop_ms_by_multiple.*.timed_without_tracemalloc`, `superseded_2026-11-13_b118_n12.per_robot_round` (checked: three passes; the first is the block's value; the range is the passes times the factor range; the file's "inside" / "straddling" verdicts are recomputed; under one second at the central factor at every fleet size, over it only at the top of the range at four and eight times the fleet) |
| P3-CHECKS6-SENTENCE, P3-CHECKS6-OUTCOME-SENTENCE | VV6 rows `G1` with `sub` "options off" and "option on changes the run": days, seed, count of summary values and commit parsed from `basis`; the reference file `results/vv6_g1_reference_<commit>.json` must exist; the count of values an option changes |
| P3-FAMILY-SENTENCE | FAM `hypotheses.H15a.p_note` no longer says "upper bound", so the adjusted p prints as a value, not as "at most" |

Removed from the build as computed and never checked (review, P2): `core_ok` in `e48_clause`, `h12` and `s_map` in `p6_clause`, and `bid_sign` in `e46_clause`.

### Part 7 (14 Nov 2026): E50 regenerated after the positioning fix

No new key. P3-E50-RESULTS-ERRORS and P3-E50B-SENTENCE now also read `superseded_2026-11-13_b118_n15` of `results/E50_summary.json` and
`results/E50b_summary.json` for the one sentence each that names the earlier values. P3-E50B-SENTENCE no longer requires zero violations with
stop time: it prints the count of runs with a violation in each arm from `metrics.violations` (checked to be whole counts over the seeds) and
words the difference from its interval. P3-H9-VERDICT-SENTENCE and P3-LIMIT-NEAR-SENTENCE print "not computed at eight times the fleet" only
when `results/E50_near_base.json` lacks that multiple (it now has it).

## Control runs B-117 (e1) and (j2) (14 Nov, commit 84babe1)

| Placeholder | Source | Checks |
|---|---|---|
| P3-E54-RETRY-SWEEP-SENTENCE (5.12), P3-E54-RETRY-LIMIT (7) | E54R = `results/E54_retry_budget.json`: `seeds`, `published_budget`, `rows` (`loss`, `published_budget`, `award_n`, `award_lost`, `grant_lost`, `task_state_lost`, `ledger_earth_lost`), `h14_by_budget_loss_0.25.{budget}` (`lost_jobs_drop_retry_per_seed`, `lost_jobs_sf_ll_per_seed`, `difference_sf_ll_minus_drop_retry.ci`, `clause_1_ci_below_0`) | the seeds are E54's; the published budget equals E54's `parameters.max_tries` and `retry_s` and its three rows equal E54's drop-and-retry rows field by field; each flag is recomputed from the interval's upper end; the lost-link rule loses no award at any budget; the failing budgets share one number of tries and one count of lost awards and their interval ends at zero (else the build stops). The counts "10 of 12", "two" and the budgets named are composed, not typed. The same clause is also printed in the abstract-level intro clause (P3-P6-INTRO-CLAUSE, kind "short") and in Table 18's H14 row. Labelled as run after the results were known, not pre-registered. |
| P3-E52-SWEEP-SENTENCE (5.10), P3-E52-SWEEP-LIMIT (7) | E52S = `results/E52_sweep.json`: `defaults`, `seeds`, `default_reproduces_E52_map_h12`, `h12_supported_in_every_setting`, `sweeps.{rate}.{value}` (`share_of_full_resend_24h`, `h12_supported`, `tiles_changed_24h`, `hits_during_outage."24 h"`) | the default setting of each of the four sweeps equals E52's `h12.share_of_full_resend_24h` on E52's seeds; H12 holds in every setting; the share rises with the tile rate; the other three rates move it by under 1 % of its value; the hits during a one-day outage rise with the hazard rate; "levels off" is printed only when the changed tiles at the top rate equal three times E52's `route_tiles`. Also printed in Table 18's H12 row. Labelled as run after the fact. |

Control (d) of the same file (three tries every 20 s) is not printed: P3 never printed the arithmetic figure it corrects (searched).
P3-E52-DESIGN-SENTENCE, P3-E54-DESIGN-SENTENCE, P3-H12-VERDICT-SENTENCE and P3-H14-VERDICT-SENTENCE gained a pointer to the sweeps (no new number).

## Control runs B-117 (f), (j1) and (j3) (15 Nov, branch b117-rest)

All three are control runs made after the results, not pre-registered, simulation; every sentence says so.

| Placeholder | Source | Checks |
|---|---|---|
| P3-E46-VOT-SENTENCE (5.6), P3-E46-VOT-LIMIT (7), P3-E46-VOT-DISC (6), P3-E46-VOT-SHORT (Table 18, H5 row); also a clause of P3-E46-MONEY-SENTENCE (3.9) | E46V = `results/E46_vot_sweep.json`: `levels`, `vot_usd_per_h_x1`, `check.x1_pooled_seed1_equals_stored_part`, `check.x1_clause3_reproduces_E46_fit`, `clause3.x{level}.{split}` (`min_lower`, `min_upper`, `supported`, `all_lower_bounds_above_0`, `efficiency_loss_vs_oracle_pct_mean`, `rows` with `coalition`, `owner`, `lo`, `hi`, `n`), `supported_at_every_level` | the x1 value of time is the scenario's; the file's own two checks are true; at x1 the clause-3 bounds equal `E46_fit.json` `H5.{split}.clause3` and the efficiency loss equals `E46_cells.csv` (rule none); every level has E46's coalitions and seed count; the smallest bounds are those of the rows and the flags follow from them; every lower bound above zero; the smallest lower bound is A and B in AB at every level; it rises with the level; the efficiency loss is largest at x5. "below zero" factors are composed from the signs. |
| P3-E51-M4-SENTENCE (5.9) | E51M4 = `results/E51_clocks_m4.json`: `mult`, `seeds`, `note_b117j3`, `constants`, `h11` (`rule`, `intervals_meeting_both`, `supported`), `reservations_per_seed_mean`, crystal lunar `rows` (`conflicts_guard_0.1`, `seeds_with_conflict_guard_0.1`, `one_way_m_p95`, `conflict_pairs_checked`) | mult 4; seeds inside E51's and E50's four-times seeds; the note states the perfect runs reproduce E50's 4x cells; constants and H11's rule equal E51's; H11's intervals recomputed by the rule equal the file's and equal today's fleet's. Also used in Table 18's E51 row (seed count). `E51b_clocks_m4.json` is not printed. |
| (no new key) P3-H9-VERDICT-SENTENCE (5.8), P3-LIMIT-NEAR-SENTENCE (7) | E50C = `results/E50_coverage_sweep.json`: `seeds`, `code`, `e50_cells_reproduced`, `sweep.{point}.by_beacons.{0,1,2+}` (`p95_m_mean`, `seeds_p95_within_5m`), `near_p95_m_mean` | as P2's `cov()`: E50's seeds, code of `E50_near_base.json`, the default point named by the model's defaults equals reading (a) and holds in every seed; four inputs; no point holds with one beacon or none; the budget is 5 m; the long-range error holds in every seed at 1 m and none at 10 m; the ultra-wideband error moves the percentile under 5 %. The six-seed sweep of `E50_near_base.json` is now printed only for the registered-wording values, which the new sweep does not report, and is labelled "an earlier sweep on six seeds". |

## Section 5.15, On NASA's numbers (B-138, 5 December 2026)

Filled by `values_mb` in `build_p3.py`, from the files the article of this paper reads for its section on NASA's
numbers (`paper/p3/article/build_article.py`, the P3A-MB values), with the same checks. E63 = `results/E63_moon_base.json`,
RUNS = `results/E63_runs.csv`, E64 = `results/E64_fleet_sizing.json`, E63B = `results/E63b_marketplace_ablations.json`.
The row of Table 18 on NASA's numbers is returned by the same function. The build stops if a check fails.

| Placeholder | Source | Checks |
|---|---|---|
| P3-MB-SEEDS | E63 `cells` (MB-1, marketplace) `n` | every cell of E63 and E64 has that number of seeds; both files are complete |
| P3-MB1-MR, P3-MB2-MR, P3-MB3-MR | E63 `pairs.{pack}.marketplace_minus_random` (`diff`, `lo`, `hi`), hours, paired by seed | the intervals of MB-1 and MB-3 lie above zero and that of MB-2 includes zero; in-house fleets have the longest urgent delay of the five rules on every pack; the two other pooled rules are within 0.15 h of the marketplace or ahead of it |
| P3-MB-JOBS, P3-MB-VEHICLES, P3-MB-URGENT | RUNS: `jobs` (random and marketplace), `vehicles`, `urgent_items`, means by pack, smallest to largest | `utilisation` is under 1 % under every rule on every pack |
| P3-MB1-SLOWER, P3-MB1-FASTER, P3-MB1-EXCESS-MAX, P3-MB1-JOBS-FEWER, P3-MB-OTHER-WAY | RUNS: `urgent_delay_cens_h` and `jobs` of the marketplace less random allocation, by seed (MB-1; the last key the larger of MB-1 and MB-3) | the rows reproduce E63's paired difference; the largest excess is more than five times the largest difference the other way; the marketplace runs fewer jobs (MB-1 and MB-3) |
| P3-MB-ABL-N, P3-MB-ABL-ANT-SHARE, P3-MB-ABL-OTHERS-MAX | E63B `cells` (`minus_full_marketplace`, `minus_random`, `urgent_delay_cens_h`) | a description made after the results; the file is complete and starts from E63's marketplace run; without anticipation the interval is below zero and 20 to 33 % of the gap closes; no other part moves the delay by 0.1 h; with any part off the mean stays above random allocation in MB-1 and MB-3 |
| P3-MB2-MI, P3-MB3-MI, P3-MB1-RATIO, P3-MB1-RATIO-CI, P3-MB3-INHOUSE-DELIVERED, P3-MB3-MARKET-DELIVERED | E63 `pairs.{pack}.marketplace_minus_inhouse`; `hypotheses.H20` (`verdict`, `by_pack`); `cells` (MB-3) `urgent_delay_h` | H20 is "partly": supported in MB-2 and MB-3, not the equality clause of MB-1, where the 90 % interval of the ratio lies below 10 % under; in MB-3 in-house fleets leave urgent items undelivered and the marketplace none; the described auction is below owners alone on all three packs |
| P3-MB-H21-SLOPE, P3-MB-H21-1500-SETASIDE, P3-MB-H21-1500-GROW | E64 `hypotheses.H21` (`cells.2000`, `cells.1500`, `second_reading`) | H21 supported under both readings; four haulers of 2,000 kg set nothing aside and their slope interval includes zero; four of 1,500 kg pass the rule as written, fail with the set-aside cargo counted and leave 30 to 36 % of the cargo |
| P3-MB-NMAX, P3-MB3-NEED, P3-MB2-800-SETASIDE, P3-MB3-800-SETASIDE, P3-MB3-1500-SETASIDE, P3-MB3-DELAY-2, P3-MB3-DELAY-4, P3-MB3-DELAY-8 | E64 `smallest_fleet_that_keeps_up_and_lifts_everything`, `smallest_fleet_that_keeps_up`, `cells` (`set_aside_share`, `urgent_delay_cens_h`) | the table of smallest fleets is exactly the one the sentence of Section 5.15 names (the sentence is fixed text); by the backlog alone one hauler passes everywhere; the delay falls from two to four to eight haulers |
| P3-MB-PALLETS-HEAVY, P3-MB-PALLET-MAX | E63B `item_masses.MB-3.last_item_of_a_landing` | one vehicle lifts 2,000 kg and some pallets are above it |
| (fixed text) 1.33, 15 and 37.5 t a year; 2028, 2031, 2035 | `data/scenarios/MB-1.json` to `MB-3.json`, `mb` (`pack`, `year`, `values.cargo_kg_per_year.value`) | the files' years are the printed ones and their cargo a year is within 0.5 % of the printed tonnes |

## Section 5.15, the safe-return rule (E65, H22; B-141, 6 December 2026)

One paragraph of Section 5.15, computed by `values_e65` in `build_p3.py`. H22 is the only test in it; the rest is labelled a description in the text. The same change corrects three places that said the Moon Base runs have "no darkness rule": the night is on in them, as one night for the whole base, and of the six rules only the marketplace (and the bound, which uses it) checks it before awarding a job.

| key | file and key | check |
|---|---|---|
| P3-E65-COST2, P3-E65-COST3 | `results/E65_safe_return.json` `pairs.the registered pair.{pack}.urgent_delay_cens_h` (`ratio`, `ratio_lo`, `ratio_hi`) | pins pass; `H22.overall` is "not supported"; MB-1 "not testable" (the rule refused no job, the two runs are the same in every seed); MB-2 and MB-3 testable and not supported, one seed each where the marketplace strands and the rule leaves it; the interval of MB-2 reaches past 5 %, that of MB-3 does not |
| P3-E65-COST3-B, P3-E65-SAME-SEEDS | `pairs.the registered pair.MB-3.same_landing_outcomes_only` (a description, PREREG7 section 22) | only MB-3 has seeds in which the two runs had other landing outcomes |
| P3-E65-LEFT30, P3-E65-LEFT1000, P3-E65-MORE-SEEDS, P3-E65-BASE1000, P3-E65-BASE1000-NOREP | `cells.{pack};sr`, `seeds_31_to_1030.{pack};base|sr` (`strandings`, `strandings_with_a_repair`, `seeds`) | every stranding left under the rule has a repair; the marketplace has strandings without one; fewer strandings under the rule |
| P3-E65-REPAIR-H | `data/scenarios/MB-1.json` to `MB-3.json`, every `mttr_h` | one repair time in all classes |
| P3-E65-OWN-OFF, P3-E65-OWN-ON, P3-E65-OWN-DH | `cells.{pack};nonight` and `;base` `seeds_with_a_stranding`; `results/E63b_marketplace_ablations.json` cell `marketplace_no_night` `minus_full_marketplace.urgent_delay_cens_h` | E65's arm is E63b's stored cell; the check removes most strandings and at least one in every phase; every interval of the delay includes zero and no difference exceeds 0.1 h |
| P3-E65-REPAIR-COST | `pairs.with one repair time a vehicle.{pack}.urgent_delay_cens_h.ratio` | no stranding left in any phase with the allowance; the lower end of every interval is above 5 % |

## The lost-link return driven in the engine (B-123's control run; B-142, 6 December 2026)

| Placeholder | Source | Checks |
|---|---|---|
| P3-E54-ENGINE-LIMIT (7); the sentences after "(Table 15)" in P3-E54-RESULTS-SENTENCE (5.12); one clause in P3-E54-DESIGN-SENTENCE; TABLE:pta (a new row, "Tested") | `results/E54_lost_link_engine.json`: `seeds`, `parameters.t_hold_s`, `parameters.return_speed_factor`, `plain_arm_equals_e50_cache_all_seeds`, `arms.unplanned` (`window.returns`, `returns_per_seed_window`, `window.delay_mean_h.diff`), `arms.replay_retry` (`window.returns`, `window.delay_mean_h`, `window.return_h`, `where.top`), `e54_replay.returns_per_seed`, `note` | the plain arm equals the stored runs; E54's seeds, hold time and half speed; no return in any seed under the rule as stated and a delay interval that includes zero; a delay interval above zero under the replay's reading; fewer returns than the replay counted; most cut jobs on the leg from the construction site to the oxygen plant; the file's own note carries the two limits the text states |

The control run was made after the results (4 December 2026, rerun at the stamped code on 6 December with every value equal). Before this patch the report said in four places that the return is not driven and listed it under "not yet tested"; the article of this paper and the companion paper already reported the run.

## Section 5.12, custody messages replayed (E66; B-132, 6 December 2026)

| Placeholder | Source | Checks |
|---|---|---|
| P3-E66-SENTENCES | `results/E66_custody.json`: `status`, `seeds`, `losses`, `pins`, `messages`, `counts` (`messages`, `messages_pod`), `load` (`bytes_item_messages`, `e54_task_message_bytes`, `item_over_e54_task`), `forecast_item7` (`a_nothing_sooner_at_the_site`, `b_share_of_handoffs_between_different_owners`, `b_holds`, `c_nothing_sooner_on_earth`, `d_by_cell`), and the cells at a loss of 0.25 (`site.pod.delay_mean_s`, `e54_same_cell.task_state`, `proof_of_delivery_against_e54_task_state`, `earth.own_14d.share_arrived`, `earth_pairs.14d.ledger_minus_own_median_s`) | a description on 30 seeds; both pins on every seed; the two sizes; with the lost-link rule the forecast holds at every loss; in no cell is a proof of delivery sooner than the task-state report; without the rule it is later at every loss; most hand-offs are between different owners; under drop-and-retry the own bundle is more than an hour ahead where both arrive; the ledger and the own bundle within one step at the median; the byte ratio |

E66 is a description (PREREG7 section 23): no hypothesis, no verdict. The paragraph says where the registered forecast (section 23, item 7) held, where it did not, and how the one number left open came out.

## Section 5.15, the load at which dispatch starts to matter (E70; B-143, 7 December 2026)

| Placeholder | Source | Checks |
|---|---|---|
| P3-E70-SENTENCES | `results/E70_load_ladder.json`: `status`, `pins`, `compute.runs`, `rungs`, `cells[].n`, `reading` (`rungs_read`, `difference_h_by_rung`, `first_rung_marked`, `ladder_end`, `crossover_m`, `located_between`, `crossover_is_the_highest_rung_read`, `utilisation_at_the_crossover`), `forecast_item8` (`held` of clauses a to e; clause d's `found_h_no_check_minus_full` and `found_strandings_no_check_minus_full`), `pairs_marketplace_minus.marketplace_no_night` | a description with pins equal and 1,890 runs; nine loads on 30 seeds; both read rules marked first at 256; random ahead at 1, intervals including zero from 2 to 64, marketplace ahead at 128; crossover 128, between 64 and 128, the highest load read; utilisation at the crossover between 30 and 50 %, lower under the marketplace; clauses a, b, c, e held and d did not; without the night check the marketplace is more than half an hour slower only at 64 and 128, with more strandings and an interval wholly on that side |

E70 is a description (PREREG7 section 25): no hypothesis, no verdict. No load above one times is NASA's plan, and the paragraph says so. It gives where the marketplace starts to beat random allocation, how busy the vehicles are there, that the crossover rests on the highest load read, and which forecast clause did not hold.
