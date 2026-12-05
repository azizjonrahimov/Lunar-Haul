# data/site_atlas/skyline: the skyline network (B-135, E69)

Made by `tools/site_atlas/skyline_nn.py` (steps prep ... export, results). The full record is
`results/E69_skyline_nn.json`; the registration is PREREG7 section 12. Every number is computed from NASA's LOLA 80 m
elevation model; nothing is measured. On blocks it never trained on the network's mean absolute skyline error is
0.36 deg (800 m terrain alone 0.56, no terrain 5.55).
H24 supported, H25 supported, H26 supported.

## Files
- `coarse_terrain_800m.bin` (781,160 bytes): the coarse terrain, 760 x 760 cells of 800 m, block
  means of the 80 m model in whole metres. One gzip stream (if your server already decoded it, the first two bytes are
  not 1f 8b); inside, int16 little-endian, row 0 = north (+y); each row is its first value followed by the differences
  to the previous column. Decode: gunzip, read as Int16Array, then per row a running sum with 16-bit wrap
  (`v[j*760+i] = (v[j*760+i] + v[j*760+i-1]) << 16 >> 16` for i = 1..759). `decoded_sha256` in the card is of the
  decoded little-endian bytes. Cell (row j, column i) has its centre at x = -304000 + (i + 0.5) * 800,
  y = 304000 - (j + 0.5) * 800 (metres, south polar stereographic on the 1,737,400 m sphere, true at the pole:
  r = 2 R tan((90 + lat) / 2), x = r sin(lon), y = r cos(lon), lon east).
- `skyline_net.onnx` (5,863 bytes): input `features` [n, 18] float32, output `skyline_deg`
  [n, 2] float32 (column 0: observer 2 m above the ground, column 1: 2.5 m). Standardisation is inside the graph.
- `skyline_net_weights.json` (16,614 bytes): the same network for plain JavaScript:
  `inputs[]` (the 18 names), `outputs[]`, `mean[18]`, `std[18]`, `layers[3]` each with `weight[out][in]`, `bias[out]`,
  `activation` ("tanh", "tanh", "linear"), `rule`. Forward pass: x = (features - mean) / std; x = tanh(W1 x + b1);
  x = tanh(W2 x + b2); y = W3 x + b3; skyline = features[0] + y. Use float32 or float64: both agree to 1e-4 deg.
- `skyline_test_vectors.json`: `vectors[20]`, each `lat, lon, x_m, y_m, grid_bearing_deg, azimuth_from_north_deg, coarse_ground_m,
  features[18], expected_skyline_deg {"2m", "2.5m"}, for_information {coarse_skyline_deg, exact_skyline_deg,
  ground_m_80m_model}`; `full_skyline` (one point, 360 bearings: `network_deg_2.5m[]`, `network_deg_2m[]`,
  `coarse_deg_2.5m[]`, `exact_deg_2.5m[]`); `feature_names[]`; `agreement_here`. A port must reproduce `features` to
  1e-9 and `expected_skyline_deg` to 1e-4 deg.
- `skyline_card.json`: `what, status, model, inputs (coarse_terrain, definitions), training_data, split,
  errors_per_fold_deg_2.5m[] and errors_per_fold_deg_2m[]` (per fold and the mean: `network, none, coarse, linear,
  boosting`, each `mean, p95`), `held_out (random_500_deg, named_places[])`, `hours_of_light (random_500, named, pooled,
  named_places[])`, `where_it_helps_and_where_not`, `where_it_does_not_help`, `baselines`, `hypotheses {H24, H25, H26}`, `hypotheses_detail`,
  `limits[]`, `when_not_to_use[]`, `timing`, `reference_tool_figures_beside_ours`, `files {name: bytes, sha256}`.
- `skyline_histories.json`: `final {width, best_epoch, epochs[] {epoch, train_loss, val_loss, val_mae_2.5m}}`, `folds[5]` (the same per
  fold), `search` (the three widths: validation error by fold, the mean, parameters). Losses are smooth-L1 in degrees;
  `val_mae_2.5m` is the mean absolute error in degrees on validation blocks.

## How the page computes a skyline
1. Decode the coarse file once. Bilinear heights between cell centres: u = (x + 304000) / 800 - 0.5,
   v = (304000 - y) / 800 - 0.5; outside 0..759 there is no terrain.
2. For the picked point (lat, lon) get x, y; z0 = coarse height there. For each grid bearing b = 0..359 deg (0 = +y,
   towards longitude 0; 90 = +x) compute the 18 features exactly as `ref_features` in
   `tools/site_atlas/skyline_nn.py` does (about 60 lines of arithmetic: a march along the ray in steps of 400 m to
   150 km keeping the largest elevation angle overall and per distance band, the distance of the largest, eight ring
   samples 800 m around the point, four samples around the maker). The elevation angle of a sample at map distance d,
   height zt, seen from h = 2.5 m above z0: c2 = 16 R^2 d^2 / ((4 R^2 + x^2 + y^2)(4 R^2 + xs^2 + ys^2)), rt = R + zt,
   ro = R + z0 + h, sin(el) = ((rt - ro) - rt c2 / 2) / sqrt((rt - ro)^2 + rt ro c2).
3. Run the network on the 360 rows: the skyline in degrees at 2 m and at 2.5 m. E67's series use 2.5 m.
4. A body at azimuth A (from north, eastward) and elevation el is up when el > skyline at grid bearing (A + lon) mod 360,
   linear between bearings (the rule of `when/<id>.json`).
5. Check the port against `skyline_test_vectors.json` before showing anything.

## What to say on the page
- Label the skyline at a picked place as **predicted** (network on 800 m terrain); at the named places show the exact
  skyline and E67's series instead (card: `when_not_to_use`).
- The share of hours with both Sun and Earth up from the predicted skyline is within 5 points of the exact one at
  98 % of the held-out points (mean error
  0.6 points; the 800 m terrain alone: 0.9).
- Times: one skyline took 53.59 ms (features, NumPy) + 0.142 ms (network,
  ONNX Runtime) in Python on the build machine, and 442.759 ms + 59.733 ms in
  plain interpreted Python. No browser time was measured: measure on the page before showing one.
