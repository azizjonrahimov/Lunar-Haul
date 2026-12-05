# data/site_atlas/global: the site atlas for the entire Moon (B-136, E68)

Made by `tools/site_atlas/global_atlas.py`. It extends the south-pole atlas of E67 (`data/site_atlas/`, one folder up)
to the whole surface, with the same three criteria and the same score, and one more criterion that is off by default
("ice nearby"). Definitions were fixed in `paper/atc/PREREG7.md` section 11 and in the `registered` block of
`results/E68_global_atlas.json` before any number existed.

STATUS: complete: flat ground, Sun, Earth, ice, relief, the north cap, the places, the 40,000-scenario tables and the checks (results/E68_global_atlas.json).

## Files
- `layers_global.json` + four PNGs on an equirectangular grid of 1440 x 720 pixels (0.25 deg; left edge = longitude 0,
  the middle of the near side; top = north pole). Pixel (col, row) centre: lon = (col + 0.5) * pixel_deg east,
  lat = 90 - (row + 0.5) * pixel_deg. 8-bit channels: 0 = no data, else value = (v - 1) / 254 * full_scale.
  - `flat_5_8_10.png` (R, G, B = flat_5, flat_8, flat_10) and `flat15_sun_earth.png` (flat_15, sun, earth): the same
    channel packing as E67's files of the same names.
  - `ice_relief_smooth.png` (ice, hillshade, smooth_moon). `smooth_moon` = 255 where Sun and Earth are worked out on
    a smooth Moon (no hills), 1 where they come from NASA's published polar maps (at and poleward of 65 deg).
  - `height_u16.png` (720 x 360): 16-bit height, `height_m = -10000 + value`.
  `layers_global.json` keys: `computing_grid` (the 0.125 deg grid every layer is worked out on; a web pixel is the
  mean of the computing pixels inside it), `grid` (size, pixel_deg, projection, pixel_km_at_equator, frame), `elevation_model`
  (`print_on_page`: the sentence about the pixel size the page must show), `encoding`, `files` (channels, full_scale,
  unit), `sun_earth_source` (which rows are published maps and which are "smooth Moon"; no blending),
  `south_cap`, `north_cap`, `bytes`, `bytes_total`, `bytes_map` (without the optional height file), `limits_deg`, `default_limit_deg`, `default_weights`
  (flat, sun, earth, ice = 4, 3, 3, 0), `weights_order`, `score`, `caution`, `page_note`, `sources`.
- `north/layers.json` + four PNGs: the north polar cap, 760 x 760 pixels of 800 m, north polar stereographic, in the
  same shape and with the same keys as E67's south cap (`data/site_atlas/layers.json`). Longitude 0 is at the bottom.
  Extra keys: `differs_from_south_cap`, `slope_rule_vs_pgda_south`, `summary_north_of_80`.
- `sites_global.json`: `definitions`, `limits_deg`, `default_limit_deg`, `default_weights`, `weights_order`,
  `points[]`, `regions[]`, `landings[]`, `landings_left_out[]`, `ranking_default` (ids of the named list by default
  score at 8 deg), `top_default[]` (every place by default score), `robustness`, `score_map`, `page_note`,
  `sources`, `papers`, `source_note`. Per place (the same keys in `points`, `regions`, `landings`):
  `id, name, kind, what` (one plain sentence), `what_detail` (the technical wording), `lat, lon` (lon east, 0 to 360),
  `source` (`cited, url, confirmed`, and for a landing the note letter and text of the NSSDCA table, and `lroc` where
  an LROC page was opened), `height_m`, `slope_at_point_deg`, `flat` ("5", "8", "10", "15": % within 1 km),
  `flat_5km`, `mean_slope_deg`, `median_slope_deg`, `max_slope_1km_deg`, `slope_pixels_1km`, `sun`, `earth` (%),
  `sun_earth_kind` ("smooth Moon" or "published map (terrain) ..."), `smooth_moon` (the smooth-Moon pair at the same
  point, for comparison), `ice` (0 to 100), `psr_km` (distance to the nearest counted permanently shadowed region,
  null beyond 100 km), `score` (per limit, default weights), `named` (true for the 15 ranked places),
  `rank_probability[]` and `rank_probability_with_ice[]` (index 0 = rank 1; named places only), `e67` (E67's finer
  values where it has them). Landings add `type` (the table's word: Impact, Soft Landing, Crewed Landing, Lander,
  Rover), `outcome`, `date`, `year`, `imaged_by_lro`.
  The page recomputes the score when a slider moves:
  S = (w1 flat + w2 sun + w3 earth + w4 ice) / (w1 + w2 + w3 + w4).

## What the page must say
- With the default weights (flat ground 4, sunlight 3, Earth in view 3) the highest scores on the whole Moon are flat plains on the near side, not the poles. That is what these three criteria reward: a near-side plain is flat, sees the Earth all the time, and has the Sun up half the time like everywhere else away from the poles. The three criteria do not contain the reasons NASA goes to the south pole: ice that may lie in craters the Sun never reaches, and rims that are lit most of the year. Turn on 'ice nearby', or look at the sunlight layer near the poles, to see why the poles matter anyway. Nothing was tuned to make the poles win.
- Slopes come from a global map with 474 m pixels (slope across about 950 m), about six times coarser than the
  80 m south-pole map: ground looks smoother here than it is. Near the equator a 1 km circle holds only about a
  dozen pixels.
- Away from the poles, sunlight and Earth view are for a smooth Moon: hills and crater walls are not in them.
  Where the smooth Moon meets NASA's maps (65 deg north and south) the maps read about 6 points lower in sunlight: real
  hills block the low Sun. The picture has a step there; it is not smoothed away.
- "Ice nearby" says a crater floor that never sees the Sun is close. It does not say ice is there.
- South of 80 S the finer picture is E67's cap; the two are compared in the results file, not blended.
- This is not NASA's site selection.
