# data/site/landing_safety.json

Written by `tools/atc/e60_site_data.py` on 2026-12-05 from `results/E60_ejecta_shadow.json` (experiment E60, model `lunarsim/atc/ejecta.py`, code stamp `872628b974a7+e8a47b47+9481a2de`). 399 kB. Nothing in it is typed: every number is read from E60's results or cache, or computed by E60's model with E60's settings. Do not edit it by hand; rerun the tool.

The state of a place is "direct path" or "no direct path". "No direct path" says that no stone thrown from the landing circle inside the stated launch band can fly straight to an asset standing there. It says nothing about harm; the `words.not_modelled` list must be shown with it.

## Top level

| Key | Meaning |
|---|---|
| `format`, `version` | `lunarhaul-landing-safety`, 1 (FRONTEND's guard) |
| `made_by`, `as_of`, `source` | the tool, the date, and where the numbers come from (results file, code stamp, registered conditions) |
| `window` | `{x0, y0, size, n}`: FRONTEND's window in local metres (south-west corner, side), and the number of cells per side (50) |
| `cell_m` | size of a grid cell: 60 m (3 x 3 cells of E60's 20 m map) |
| `grid_meaning` | row 0 is north; `'1'`: a direct path reaches an asset somewhere in the cell; `'0'`: no direct path anywhere in the cell |
| `grid_default` | which band and asset height `pads[].grid` shows: 0-6 degrees, 2 m |
| `bands`, `bands_deg` | the launch bands in the file: 0-3, 0-6, 0-12 degrees |
| `grid_heights_m` | the asset heights the grids are given for: 2, 6, 20 m |
| `asset_heights_m` | own height of each fixed site inside the window (the sites the page marks) |
| `asset_heights_all_m`, `asset_heights_note` | the same for all seven fixed sites; the mapping of heights to sites is assumed (E60) |
| `sites` | `{id: [x, y]}` for the fixed sites inside the window and the two baseline pads |
| `sites_outside_window` | fixed sites the window does not hold |
| `roads`, `roads_note` | polylines `[[x, y], ...]` of E60's route network that touch the window (points about 100 m apart) |
| `road_samples` | `{xy_m, radio_link, note}`: E60's road samples once, and per sample whether it keeps a radio link to the base mast (a string of `'0'`/`'1'`) |
| `pads` | one entry per pad, see below |
| `checks` | per pad: the largest difference between the area shares of the map used here and those in the results file |
| `words` | the plain facts for the page, see below |

## `pads[]`

| Key | Meaning |
|---|---|
| `id`, `xy_m`, `z_m` | pad id (`PAD_A`, `PAD_B`, or E60's candidate id), position, height of the ground |
| `kind`, `why` | `baseline` or `candidate`, and why the pad is in the file |
| `in_window` | false if the pad itself lies outside the window (its grids still cover the window) |
| `pad_to_base_m`, `pad_to_base_kind` | straight line to the base; route distances come later (E61) |
| `touchdown_points` | touchdown points the pad's map used: 61 for the baseline pads, 19 for candidates |
| `range_limit_m`, `map_source` | range limit of the pad's map (3,000 m, longer where the window reaches farther) and where the map came from |
| `grid` | `n` strings of `n` characters for `grid_default` (FRONTEND's key) |
| `grid_by_band_height` | `{band: {height: grid}}` for every band and height in the file |
| `share_no_direct_path_within_1000m` | `{band: {height: share}}` of E60's 20 m cells within 1,000 m of the pad |
| `assets_in_throw` | `{site: bool}`: a direct path reaches the site at its own height, for `grid_default.band` (all seven sites) |
| `assets_in_throw_by_band` | the same per band |
| `roads_closed_km` | `{hill, km}` for `grid_default.band`: road with a direct path for a 2 m rover, and road within 1,000 m of the pad |
| `roads_closed_km_by_band` | the same per band |
| `rovers` | up to three `{at, hill, km}` for `grid_default.band`: a rover on a road sample a direct path reaches, its way to the nearest sample with no direct path (`hill`) and to 1,000 m from the pad (`km`); `null` where there is none |
| `rovers_by_band` | the same for the 0-3 and 0-6 bands |
| `watch_xy_m` | nearest watch point at least 300 m out for `grid_default.band`, or `null` |
| `watch_points_by_band` | `{band: {to_touchdown_point, to_lander_body_4m}}`: up to 8 nearest watch points `[x, y, distance, radio link 0/1]` (a 20 m cell within 1,000 m, outside the landing circle, no direct path for a 2 m observer, straight sight line to the pad centre or to 4 m above it) |
| `watch_point_counts_by_band` | how many there are in all |
| `road_state_by_band` | `{band: string}`, one character per entry of `road_samples.xy_m`: `'1'` a direct path reaches a 2 m rover there, `'0'` no direct path (a shelter point), `'x'` beyond the 3,000 m range limit |
| `shelter_point_counts_by_band` | `{band: {shelter_points, with_radio_link}}`: road samples with no direct path, and how many of them keep the radio link |

## `words`

| Key | Meaning |
|---|---|
| `state` | what the state means |
| `share_no_direct_path_within_1000m_2m`, `share_sentence` | per band and baseline pad, the share of ground within 1,000 m with no direct path (2 m rover) |
| `landing_circle` | the same share with the lander on the pad centre only, with the 50 m circle and with a 100 m circle, and a sentence |
| `watch_points` | the count in the registered band (0-6), the counts at 0-3 per pad, and a sentence |
| `pad_siting` | E60's table for H17: candidate pads within 1,000 m under which every fixed site has no direct path, per band |
| `radio` | shelter points and how many keep a link to the base mast, per baseline pad and band |
| `not_modelled` | what the map leaves out (show it wherever a result is shown) |
| `prior_work` | who came first |

## Pads in the file

| Pad | To base (straight line) | Touchdown points | Why |
|---|---|---|---|
| `PAD_A` | 976 m | 61 | baseline pad of the scenario |
| `PAD_B` | 1,032 m | 61 | baseline pad of the scenario |
| `C+03-08` | 854 m | 19 | the one candidate within 1,000 m of the base under which every fixed site has no direct path in the 0-3 band |
| `C+04-07` | 806 m | 19 | the candidate within 1,000 m that leaves the fewest fixed sites with a direct path in the 0-6 band |
| `C-20-07` | 2,119 m | 19 | the nearest candidate under which every fixed site has no direct path in the 0-6 band (outside the page's window) |
| `C+02-08` | 825 m | 19 | the candidate inside the window with the largest share of ground with no direct path (0-6 band, 2 m, within 1,000 m of the pad) |
| `C-04+00` | 400 m | 19 | spread by distance: of the candidates 200 to 518 m from the base inside the window, the one farthest from the pads already chosen |
| `C+02+05` | 539 m | 19 | spread by distance: of the candidates 518 to 836 m from the base inside the window, the one farthest from the pads already chosen |
| `C+09+06` | 1,082 m | 19 | spread by distance: of the candidates 836 to 1,155 m from the base inside the window, the one farthest from the pads already chosen |
| `C-03-14` | 1,432 m | 19 | spread by distance: of the candidates 1,155 to 1,473 m from the base inside the window, the one farthest from the pads already chosen |
| `C+16-04` | 1,649 m | 19 | spread by distance: of the candidates 1,473 to 1,791 m from the base inside the window, the one farthest from the pads already chosen |
| `C+17-12` | 2,081 m | 19 | spread by distance: of the candidates 1,791 to 2,110 m from the base inside the window, the one farthest from the pads already chosen |

Example keys of one pad: `id`, `xy_m`, `z_m`, `why`, `kind`, `in_window`, `pad_to_base_m`, `pad_to_base_kind`, `touchdown_points`, `range_limit_m`, `map_source`, `grid`, `grid_by_band_height`, `share_no_direct_path_within_1000m`, `assets_in_throw`, `assets_in_throw_by_band`, `roads_closed_km`, `roads_closed_km_by_band`, `rovers`, `rovers_by_band`, `watch_xy_m`, `watch_points_by_band`, `watch_point_counts_by_band`, `road_state_by_band`, `shelter_point_counts_by_band`.
