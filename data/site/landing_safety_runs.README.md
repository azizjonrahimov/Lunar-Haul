# data/site/landing_safety_runs.json

Written by `python tools/moonbase/site_data.py write --only safety` from `results/E61_pad_siting.json` (pad siting)
and `results/E62_closures.json` (the two closure rules). Nothing in it is typed: every number is read from those two
files, every sentence is formatted from their unrounded values. Do not edit it by hand; rerun the tool
(`... check` compares the file with what the tool writes). It sits beside `landing_safety.json` (the maps, from E60)
and uses the same pad and site ids.

The state of a place is "direct path" or "no direct path" (`state_wording`); show `not_modelled` wherever a result
is shown.

## Top level

| Key | Meaning |
|---|---|
| `format`, `version` | `lunarhaul-landing-safety-runs`, 1 |
| `sources` | the two results files, when they were made, their code stamps |
| `note`, `state_wording`, `not_modelled` | how to read the numbers; what the state means; what the map leaves out |
| `siting` | E61, see below |
| `closures` | E62, see below |

## `siting` (E61)

| Key | Meaning |
|---|---|
| `bands`, `fixed_sites` | launch bands (0-3, 0-6, 0-12, 0-20 degrees; 0-6 is the registered one) and the seven fixed sites |
| `candidates` | `columns` and `rows` (296 candidate pads): id, x, y, straight line and route distance to the base (mean, shortest, longest over the five lighting cases), the largest exposure index among the fixed sites per band (it ranks; the state is not read from it), and two flag strings with one character per band: `'1'` = no direct path at any fixed site (6 m asset; each site's own height) |
| `pareto_front.by_band` | the candidates nothing beats on both route distance and index, sorted by route distance: `{id, route_m, index}` |
| `no_direct_path_at_any_site.by_band` | how many candidates leave every site with no direct path, by route distance band, which lie within 1,000 m by road, and the five nearest |
| `pads_used_up` | a lander left in place uses its pad up: route distance of the k-th nearest candidate with no direct path at any site, per band (`k`, `route_m_by_band`; null = fewer than k exist), and how many landers stay per phase |
| `page_pads.rows` | route distance for the twelve pads of `landing_safety.json` (which gives the straight line) |
| `berm` | `scans[]`: per pad and landing circle the lowest wall at the pad edge that leaves every fixed site with no direct path, per band (`wall_m_every_site_own_height`, `wall_m_every_site_6m`; null = the highest wall tried is not enough), the wall per site in the 0-6 band, and the sites that still have a direct path behind NASA's published berm heights; `geometry` (ours, assumed); `nasa_berm_heights_m`; `flat_ground_rule` (for comparison); `plain` (one sentence) |
| `engine_description.rows` | a description, not a test: Phase 2 with pads at 0.5, 1, 2, 3 and 5 km: urgent delay, kilometres a year, and the difference from the 1 km pads (all seeds; seeds without a failed landing) |
| `h17`, `h18` | `verdict`, the registered `rule`, and `plain` (one or two sentences) |

## `closures` (E62)

| Key | Meaning |
|---|---|
| `rules[]` | `id` (`terrain`, `radius_200`, `radius_1000`, `radius_2000`), `label`, `plain` |
| `values` | closing time before and after a touchdown or lift-off (assumed), the crew's stay before lift-off, band, vehicle height, seeds |
| `units` | what `road_km_h_closed`, `vehicle_steps` and `urgent_delay_h` are |
| `rows[]` | per `pack` (MB-1, MB-2, MB-3 = Phases 1 to 3) and `rule`, at the baseline closing time: `road_km_h_closed`, `urgent_delay_h`, `vehicle_steps` (each `{mean, lo, hi}`), `vehicle_steps_by_kind` (driving on road; standing free to move; held in place by the simulation), `of_them_at_the_pad_itself`, `seeds_with_a_step`, `sheltering_vehicle_h`, `windows`, `liftoffs` |
| `pairs[]` | the terrain rule minus each radius rule, per pack: `urgent_delay_h` (`diff, lo, hi, ratio, ratio_lo90, ratio_hi90, reading`), `road_km_h_closed` and `vehicle_steps` (`diff, lo, hi`), and on how many seeds the two runs had the same landings |
| `closing_time_sweep[]` | per pack, rule and closing time (half, baseline, double): the three means |
| `roads` | km of road in the network; per pad the km with a direct path per band, the km within 200, 1,000 and 2,000 m, the sites with a direct path, and the terrain rule's shelter site with its distance |
| `h19` | `verdict`, the registered `rule`, `clauses[]` (`clause`, `supported`, `plain`) and `plain` (all of it in one paragraph) |
| `vehicle_steps_sites_by_e60` | a description added after the results (PREREG7 section 19): the vehicle-steps counted again with every fixed site judged by the landing map's own state whatever the range limit, so that the vehicles parked at the terrain rule's shelter count: `rows[]` per pack and rule (`vehicle_steps {mean, lo, hi}`, `registered_count`, `added`, `added_standing_at_the_shelter`, `added_sent_there_by_the_rule`) and `plain`. Print it wherever the registered count ("8 against 173") is printed |
| `procedure_not_terrain` | a description: the terrain rule cut at 1,000 m against the 1,000 m radius rule (same road, far fewer vehicle-steps), with `plain` |
| `liftoffs` | a description: what the lift-off windows add under the radius rule |
| `limits[]` | five sentences to print with any of the above |
