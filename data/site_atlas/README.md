# data/site_atlas: the south-pole site atlas (B-133, E67)

Made by `tools/site_atlas/atlas.py` (layers, values, robust, when, pack). Cut 1 of B-133: the layers, the points, the
score, the 40,000-scenario table and the hour-by-hour series. Not yet here (cut 2): the nine checks, the 5 m values,
`results/E67_site_atlas.json`. FRONTEND: stage this folder with one line in `site/scripts/prepare-data.mjs`.

## Files
- `layers.json` + four PNGs: the map layers, 760 x 760 pixels of 800 m, south polar stereographic, the whole cap the
  LOLA 80 m model covers (to 80 S). `layers.json` has the grid (how a pixel maps to metres and to lat / lon), the
  channel list and scale of every PNG, the sources and the caution. 8-bit channels: 0 = no data, else
  value = (v - 1) / 254 * full_scale. `height_u16.png`: 0 = no data, else height_m = -8000 + 0.25 * value.
- `sites.json`: `points[]` (the five published points and our own base), `regions[]`, `landings[]`, `score`,
  `robustness`, `sources`, `definitions`. Per point:
  `id, name, what, lat, lon` (lon east), `xy_m` (map metres), `source {cited, url, via, confirmed}`,
  `height_m`, `flat {"5","8","10","15"}` (% within 1 km), `flat_2km {...}`, `mean_slope_deg`, `median_slope_deg`,
  `sun`, `earth` (%, long-term, Mazarico et al. 2011), `score {"5","8","10","15"}` at the default weights,
  `rank_probability[]` (index 0 = rank 1) and `worst_rank` over the 40,000 scenarios,
  `when` (summary: shares, longest night / blackout / both-up window in hours, the first window's shares).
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
- `when/<id>.json`: the hour-by-hour series of one point, hourly from `start_utc` for 12 lunar months (`hours`):
  `bits.sun`, `bits.earth`: base64 of packed bits, most significant bit first, one bit an hour (1 = the centre of
  the body is above our skyline); `months[]`: hours with Sun, Earth, both, per lunar month of `synodic_month_h`;
  `window`: the first lunar month hour by hour: `sun_el`, `sun_az`, `sun_skyline`, `earth_el`, `earth_az`,
  `earth_skyline` (degrees; the body is up when el > skyline); `skyline_deg[]`: our skyline every 0.5 deg of azimuth
  from north, eastward; `share_pct`: the same shares under other rules (any part of the disc, half the disc, the
  2 m height, a smooth Moon), for the "how sure" view.

## Where and when are kept apart
The score uses long-term averages only. The hourly series never rank a point.

## What to say on the page
- 80 m slopes understate roughness at lander scale: one pixel cannot show a boulder or a small crater.
- This is not NASA's site selection. NASA has not named the Moon Base site in the documents we read.
- A point whose `source.confirmed` is false carries a position transcribed by a third party and not yet checked by
  us at its primary source; label it so, or wait for the next build.
