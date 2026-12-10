# data/site_atlas: the south-pole site atlas (B-133, E67)

Made by `tools/site_atlas/atlas.py` (layers, regions, values, robust, when, pack) and `tools/site_atlas/checks.py`
(the checks, the 5 m values, the disc sweep). The full record, with every definition, source and check, is
`results/E67_site_atlas.json`. FRONTEND: stage this folder with one line in `site/scripts/prepare-data.mjs`.

## Files
- `layers.json` + four PNGs: the map layers, 760 x 760 pixels of 800 m, south polar stereographic, the whole cap the
  LOLA 80 m model covers (to 80 S). `layers.json` has the grid (how a pixel maps to metres and to lat / lon), the
  channel list and scale of every PNG, the sources and the caution. 8-bit channels: 0 = no data, else
  value = (v - 1) / 254 * full_scale. `height_u16.png`: 0 = no data, else height_m = -8000 + 0.25 * value.
  `layers.json` `light.files`: the three pictures the page draws: `light_flat8_sun_earth.png` (RGB: flat below 8 deg,
  Sun, Earth), `light_relief_mask.png` (grey + alpha: hillshade, has-data) and `light_flat_5_10_15.png` (RGB: the
  other three slope limits). Load the first two, and the third only when the reader changes the slope limit.
  The three full-size pictures of cut 1 (`flat_5_8_10.png`, `flat15_sun_earth.png`, `slope_relief.png`) are no longer
  written here: `atlas.py layers` keeps them in `.cache/site_atlas/cut1`, the light pictures are cut from them with
  the same pixels, and `layers.json` `not_shipped` describes them. The folders under `global/` keep their own.
- `sites.json`: `points[]` (the five published points and our own base), `regions[]`, `landings[]`, `score`,
  `robustness`, `sources`, `definitions`, and since cut 2 `tables`, `regions_table`, `checks`. Per point:
  `id, name, short_name, reference_name, what, what_detail, lat, lon` (lon east), `xy_m` (map metres),
  `source {cited, url, via, confirmed}`, `confirmed` (true / false), `in_regions[]` (the USGS grids that hold it),
  `flat_5m` (the 5 m slope inside the same 1 km disc: `tile`, `"5","8","10","15"`, mean and median slope; or
  `tile: null` and a note where no 5 m tile exists), `flat_by_radius_km {"1".."5": {...}}`,
  `height_m`, `flat {"5","8","10","15"}` (% within 1 km), `flat_2km {...}`, `mean_slope_deg`, `median_slope_deg`,
  `sun`, `earth` (%, long-term, Mazarico et al. 2011), `score {"5","8","10","15"}` at the default weights,
  `rank_probability[]` (index 0 = rank 1) and `worst_rank` over the 40,000 scenarios,
  `when` (summary: shares, longest night / blackout / both-up window in hours, the first window's shares,
  `at_start {sun, earth: {up_at_start, hours_to_change}}`: hours from the start until the body sets, or rises).
  `what` is one plain sentence for the page; `what_detail` keeps the exact wording. The point with id `mons_mouton`
  is now named "IM-2 landing position (Mons Mouton Plateau region)" (`short_name` "IM-2 landing position");
  `reference_name` keeps the reference tool's name for the comparison table. The id did not change.
  `tables {all_five, confirmed_only}`: each `points[]`, `ranking_default[]`, `score_default {}`, `robustness`
  (`rank_probability {id: [..]}`, `first_by_limit`, `worst_rank`); `not_confirmed[]`. Show both tables, or the
  first with the unconfirmed points marked. Our own base is in neither.
  `regions_table[]`: the regions in order of default score: `id, name, score, flat, sun, earth, best_cell_score,
  first_pct, top3_pct, median_rank, worst_rank` (the last four from the 40,000 scenarios among the regions).
  `checks[]`: `id, title, plain` (one plain sentence), `tolerance`, `set` (when the tolerance was written), `run`,
  `pass` (true / false). Checks that fail are part of the result: show them.
  The page recomputes the score from `flat`, `sun`, `earth` when a slider moves:
  S = (w1 flat + w2 sun + w3 earth) / (w1 + w2 + w3).
  Per region (`regions[]`): `id, name, centre {lat, lon}, size_km, outline_latlon[]` (closed ring, 33 points, lat and
  east lon), `outline_xy_m[]`, `outline_kind`, `cells`, `flat {..}`, `sun`, `earth`, `score {..}` (means over the whole
  extent), `cell_scores {min, median, max}`, `best_cell {lat, lon, flat, sun, earth, score}`, `rank_probability[]`
  among the regions present, `source`. `regions_missing[]` names a region we could not load and why.
  The outline is the extent of the USGS 1 km grid made for the region (a rectangle), not NASA's own outline: say so.
  Per landing (`landings[]`): `id, name, what, date, lat, lon, xy_m, published {..}` (what the source states),
  `source {cited, url, quote, confirmed}`, and our ground values there (`height_m`, `slope_at_point_deg`,
  `mean_slope_deg`, `flat`, `sun`, `earth`). Both landers listed ended tipped over on ground the 80 m map calls
  gentle: the plain example of what an 80 m slope cannot see.
- `regions_cells.json`: for each region, the 1 km cells: `xy_m[]` (centres), `flat[]`, `sun[]`, `earth[]`; for
  colouring a region cell by cell at the current weights (flat here is at the 8 degree limit only).
- `points_detail.json`: per point `discs {"1000".."5000"}` (flat shares, mean, median, 90th percentile slope, pixel
  count), `score_by_radius`, `histogram {"1000","2000"}` (41 counts of 80 m pixels: bin k = slope in [k, k + 1) deg,
  the last = 40 deg or more), `fine_5m` (`m5` and `m80` for the 1 km and 2 km discs, the tile, how far inside it).
- `when/<id>.json`: the hour-by-hour series of one point, hourly from `start_utc` for 12 lunar months (`hours`):
  `bits.sun`, `bits.earth`: base64 of packed bits, most significant bit first, one bit an hour (1 = the centre of
  the body is above our skyline); `months[]`: hours with Sun, Earth, both, per lunar month of `synodic_month_h`;
  `window`: the first lunar month hour by hour: `sun_el`, `sun_az`, `sun_skyline`, `earth_el`, `earth_az`,
  `earth_skyline` (degrees; the body is up when el > skyline); `skyline_deg[]`: our skyline every 0.5 deg of azimuth
  from north, eastward; `share_pct`: the same shares under other rules (any part of the disc, half the disc, the
  2 m height, ground level, a smooth Moon), for the "how sure" view; `at_start`; `far_field` (what the 240 m model
  beyond the 80 m grid changed: nothing at any of the six points).

## Where and when are kept apart
The score uses long-term averages only. The hourly series never rank a point.

## What to say on the page
- 80 m slopes understate roughness at lander scale: one pixel cannot show a boulder or a small crater.
- This is not NASA's site selection. NASA has not named the Moon Base site in the documents we read.
- A point whose `confirmed` is false carries a position transcribed by a third party and not yet checked by us at
  its primary source; label it so.
- The long-term maps are for ground level. On a crest, a mast of 2 m changes the hours of sunlight by tens of
  points (our base: 65 % at ground level, 91 % at 2 m, any part of the disc). Say which height a number is for.
- The 5 m slope is the slope of a surface that is about 90 % interpolated between laser tracks (Barker et al.
  2021); it shows more roughness than the 80 m slope, not all of it.
