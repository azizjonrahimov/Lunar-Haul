# data/site/moon_base_runs.json

Written by `python tools/moonbase/site_data.py write --only runs` from results/E63_moon_base.json,
results/E63b_marketplace_ablations.json, results/E64_fleet_sizing.json and results/E65_safe_return.json;
`site_data.py check --only runs` compares the file (and this README) with what the generator writes. Format
"lunarhaul-moon-base-runs", version 1. The blocks `packs`, `rules`, `dispatch`, `fleet`, `limits` and
`descriptions_not_tests` are as before (E63, E63b, E64). Intervals are 95 % unless a key says 90.

## safe_return (E65, hypothesis H22; added by B-141)

A dispatch rule that refuses a job if, on a cautious estimate, a vehicle would not be back before the night begins
or would need more than one charge. Tested on top of the marketplace of E63, which already has a weaker night check.

| key | what |
|---|---|
| `the_rule`, `safe_estimate`, `stranding`, `baseline_note` | the definitions, in the words of the results file |
| `h22.verdict` | "supported", "not supported" or "not testable", overall |
| `h22.by_pack[]` | one row a pack: `verdict`, `testable`, `why_not_testable`, `seeds_where_the_baseline_strands`, `the_rule_refused_a_job_in_seeds`, `clause_no_stranding_left` (true, false, or null when not testable), `strandings_left_in_those_seeds`, `clause_cost_below_5_percent`, `urgent_delay_h.baseline` and `.with_the_rule`, `cost_pct` (`mean`, `lo`, `hi` in per cent of the baseline's urgent delay; `hi90`; `limit` 5) |
| `h22.by_pack[].cost_pct_same_landing_outcomes_only` | a description beside `cost_pct`: the same over the seeds in which both arms had the same landing outcomes (`seeds_left_out`) |
| `h22.plain` | the verdict in one line a pack |
| `strandings.seeds_1_to_30[]` | a pack: `baseline` and `with_the_rule`, each with `seeds_with_a_stranding`, `strandings`, `with_a_repair`, `without_a_repair`; `under_the_rule_only_in_seeds` |
| `strandings.seeds_31_to_1030.rows[]` | the same over 1,000 more seeds (a description), with `seeds` and `cost_pct` |
| `strandings.every_stranding_left_had_a_repair` | true when no stranding under the rule is in a job without a repair |
| `marketplace_night_check.rows[]` | a pack: the marketplace `without_the_check` and `with_the_check` (strandings as above), `without_minus_with_h` (urgent delay, E63b; `reading`), and `e65_rule_on_top_of_no_check` |
| `repair_allowance.rows[]` | a pack: the variant whose estimate adds one repair time for every vehicle: strandings, `jobs_refused_per_seed`, `cost_pct` |
| `two_readings` | the two places where a definition can be read two ways (PREREG7 section 22) |

Everything but `h22` is a description and decides nothing; each block says so in `status`.
