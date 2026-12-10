# 13. Site atlas data sources: the reference's remaining documents and every primary product it names

Read on 4 December 2026 by the data-sources reader, following note 12 (section 7 listed what was still unread).
Every number below stands next to the document it was read from. Nothing is from memory. Where a figure was
worked out here from a file header or by arithmetic, the line says "computed here". Where a source could not be
opened, the line says so. The register of every resource found is `register/G_site_atlas_sources.csv`.

The reference repository (AhmetDuyar/Lunar-Landing-Site-Navigator-NEURON., pushed 15 Nov 2026) has no licence
(GitHub API: `license: null`). Its code and derived data were read in a scratch folder and are not copied here.
Methods are described in our own words.

Three corrections to the brief, found at the archive itself:
1. **PGDA product 90 is Barker et al. 2023** (Planetary Science Journal 4, 183), "A New View of the Lunar South
   Pole from LOLA": the large-area maps at 80, 40, 20 and 10 m. It is not Barker et al. 2021 and it has no 5 m
   site tiles (PGDA product 90 page).
2. **The 5 m site tiles are PGDA product 78**, "High-Resolution LOLA Topography for Lunar South Pole Sites"
   (Barker et al. 2021, Planetary and Space Science 203, 105119) (PGDA product 78 page).
3. **PGDA product 81 is not horizon masks.** It is the "South Pole LOLA DEM Mosaic", one 5 m mosaic of 87 to 90 S
   built from 97 fields of 20 x 20 km (PGDA product 81 page). No product of horizon masks is in PGDA's Moon
   category (25 products, list read on 4 Dec 2026) or on its front product list.

## 1. Coverage

| Group | Found | Read in full | Read in part | Abstract or title only | Listed, not read | Failed |
|---|---|---|---|---|---|---|
| The reference's own documents, scripts and live app | 43 | 30 | 6 | 0 | 7 | 0 |
| NASA GSFC PGDA and the LOLA archive (pages, labels, file headers) | 24 | 13 | 8 | 0 | 2 | 1 |
| Papers and reports | 17 | 2 | 5 | 5 | 2 | 3 |
| NASA releases, USGS data release | 7 | 3 | 1 | 0 | 2 | 1 |
| Ephemeris and frame kernels | 5 | 1 | 3 | 0 | 1 | 0 |
| Landings (NSSDCA, LROC, others) | 14 | 2 | 12 | 0 | 0 | 0 |
| Space Apps Challenge 2026 | 10 | 3 | 3 | 0 | 4 | 0 |
| **Total** | **120** | **54** | **38** | **5** | **18** | **5** |

These counts are the rows of `register/G_site_atlas_sources.csv` by status. A file header read by range request
counts as "read in part". The five failures are two paywalled papers (Koebel; Speyerer and Robinson), the
ICES-2024-211 paper, the USGS outline file and one PGDA link.

What failed, plainly:
- **ICES-2024-211** (the source of the Haworth and Nobile Rim 1 points): the Texas Tech repository refused both
  curl and the browser ("403 ERROR ... Request blocked", CloudFront). Only the abstract was read, through
  Crossref. The two coordinates could not be checked in the paper.
- **Koebel et al. 2012** (the source of the Connecting Ridge point and the 85.7 % figure): paywalled; the
  publisher's page refused the browser; NASA ADS answered "Error code: 429" twice. Title and bibliographic data
  only. The coordinate 89 deg 28 min S, 136 deg 40 min W could not be checked in the paper.
- **Speyerer and Robinson 2013**: same two refusals; title and bibliographic data only.
- **USGS `A3_9regions-lonlat-simplified.zip`** (the region outlines in longitude and latitude, 637,136 bytes):
  the download link returned the ScienceBase File Manager web page (4,255 bytes of HTML), and the catalogue's
  by-name form returned 404. The catalogue record marks this file `published: false`.
- **PGDA `AVGVISIB_75S_120M_201608_COG.TIF`**: the link on the product 69 page returned a "PGDA - Not Found"
  page (3,789 bytes). The plain TIF beside it works.
- **Mazarico et al. 2011, Gläser et al. 2014, Wagner et al. 2017, Archinal et al. 2018**: paywalled; abstracts
  read from NTRS and the DLR repository (Archinal: title only). Marked as such wherever used.
- **OpenAlex**: the free daily budget for this network ran out part-way ("Rate limit exceeded"); Crossref and
  NTRS were used instead.
- **pgda.gsfc.nasa.gov** refused a burst of range requests: four GeoTIFF headers were served, then 23 requests
  returned 403. After a one-minute pause, one small request every five seconds worked for all files. See 8.1.

## 2. The reference's method, file by file

All grids are south polar stereographic on a sphere of 1,737.4 km, true scale at the pole, in the Moon's Mean
Earth frame of DE421: map x = rho sin(lon), y = rho cos(lon), rho = 2R tan((90 deg + lat)/2), with latitude
negative in the south (`horizon_lib.py`, function `ll_to_xy`; the same convention as the product labels in 3.1).

### 2.1 `data-raw/build_ephemeris.py` writes `ephemeris_moon_me_1h.csv.gz` and `ephemeris_validation.json`
- Reads: JPL DE421 from the Python package `de421` 2008.1 with `jplephem` 2.24 (script header). No SPICE.
- Time grid: hourly UTC from 2026-01-01 00:00 to 2030-12-31 23:00, 43,824 epochs (`ephemeris_validation.json`).
  TDB is taken as UTC + 69.184 s, a constant (37 leap seconds + 32.184 s) (script constant `TDB_MINUS_UTC`).
- Positions: barycentric Sun, Earth and Moon; the Earth from the Earth-Moon barycentre and the geocentric Moon
  with the ephemeris mass ratio. Light-time correction by iteration from the Moon's centre. Stellar aberration is
  not applied; the script states the effect is below 0.006 deg (script docstring).
- Orientation: the three DE421 libration angles give the principal-axis frame (rotations about axes 3, 1, 3);
  a fixed rotation then gives the Mean Earth frame, with the angles 67.92, 78.56 and 0.30 arcseconds about axes
  3, 2, 1 from NAIF's `moon_080317.tf`. The sign convention was chosen by test: the chosen sign agrees with the
  IAU 2015 series to under 0.004 deg, the opposite sign is off by about 0.06 deg (script comment).
- Output per hour: the Sun's unit vector (six decimals) and the Earth's position in km (one decimal), both from
  the Moon's centre in the Mean Earth frame.
- Checks written to `ephemeris_validation.json`: largest angle between DE421 and the IAU 2015 series, Sun
  0.00403 deg, Earth 0.00391 deg (tolerance 0.01 deg); sub-solar latitude -1.588 to +1.586 deg (limit 1.6);
  sub-Earth latitude -6.859 to +6.857 deg (limit 7.0) and longitude -8.043 to +8.051 deg (limit 8.2);
  Earth-Moon distance 356,653 to 406,677 km (limits 356,000 to 407,000); on 3 March 2026 the smallest Sun-Earth
  separation seen from the Moon is 0.423 deg at the 12:00 UTC sample, inside the Earth's apparent radius of
  0.955 deg less 0.26 deg. The build stops if any check fails.

### 2.2 `data/interfaces.R` (geometry and score, lines 140 to 275 read)
- Local frame at a point on the 1,737.4 km sphere: up, east, north. Elevation = asin(direction . up);
  azimuth = atan2(direction . east, direction . north), clockwise from north.
- The Sun's direction is taken from the Moon's centre (the code comment gives the parallax as under 0.001 deg).
  The Earth's direction is taken from the surface point: Earth vector minus 1,737.4 km times up. The site's
  own height is not added.
- With terrain: the skyline elevation at the body's azimuth (linear interpolation in a table of 360 values) is
  subtracted from the elevation. A body is "up" when its **centre** is above the skyline.
- Window metrics: share of hours with Sun, with Earth, with both; longest run of hours without Sun and without
  Earth; maxima; Earth range.
- Score: S = (w1 c1 + w2 c2 + w3 c3)/(w1 + w2 + w3). For the five curated points and the south-polar landings,
  c1 is the share of 80 m pixels within 1 km below the slope limit, and c2, c3 are the two long-term maps read
  at the exact coordinate (from `build_dossiers.R`). For any other point all three come from the 1.5 km grid cell.

### 2.3 `data-raw/horizon_lib.py`, `build_horizons.py`, `sky_lib.py` write `horizons_sites.json`, `horizon_check7.csv`
- Reads: `LDEM_80S_80MPP_ADJ.TIF` (PGDA product 90) converted to raw 32-bit floats, 7,600 x 7,600 pixels of 80 m,
  left edge at x = -304,000 m; the two long-term maps `AVGVISIB_75S_120M_201608.IMG` and `..._EARTH.IMG` as
  little-endian 16-bit integers, 7,624 x 7,624; and the hourly ephemeris of 2.1.
- Two coarser copies of the terrain are made by block **mean**: 4 x 4 (320 m) and 16 x 16 (1,280 m).
- Skyline at a point: observer 2 m above the interpolated ground. For each azimuth the script steps along the
  great circle: every 80 m from 80 m to 5 km on the 80 m grid; every 320 m from 5.32 km to 30 km on the 320 m
  grid; every 1,280 m from 31.28 km to 150 km on the 1,280 m grid. At each step the terrain's elevation angle is
  atan2(r_t cos g - r_o, r_t sin g) with g = distance / R, r_o = R + ground height + 2 m, r_t = R + terrain
  height. Heights are read by bilinear interpolation. Steps that fall outside the grid are ignored. The
  skyline is the largest angle along the line. Azimuth step: 1 deg for the curated points (360 values), 10 deg
  for the training sample.
- Points: the five sites plus every landing at or south of 80 S in `landings.csv` (IM-1, IM-2 and the planned
  Chang'e 7).
- Visibility over 2026 to 2030 is counted five ways per point: Sun centre above the skyline; Sun's upper limb
  above it (centre + 0.2666 deg); Earth centre; Earth's upper limb (centre + 0.95 deg); Sun above a smooth sphere.
- The long-term maps are read at a point by bilinear interpolation of four pixels, with column = x/120 + 3,811.5
  and row = 3,811.5 - y/120, and scaled by 0.00004 x 100 to percent.
- Training and check sample: 20,000 points drawn uniformly by area within 6.5 deg of the pole (83.5 to 90 S),
  random seed 20261115; the first 1,500 keep their full 360-value skylines and feed check 7.

### 2.4 `data-raw/build_terrain.R` writes `terrain_grid.csv.gz`, `site_terrain.csv`, `illum_grid.csv.gz`, `site_illum.csv`
- Reads `LDSM_80S_80MPP_ADJ.TIF` (slope, degrees) and `LDEM_80S_80MPP_ADJ_HILL.TIF` (hillshade) through the
  files' own projection, and the two long-term maps through their PDS labels with GDAL's PDS driver, which
  applies the label's scaling factor.
- Display grid: 400 x 400 cells on an azimuthal-equidistant plane covering 80 to 90 S, cell about 1.52 km. Per
  cell 64 nearest-pixel samples (8 x 8, stratified): median slope and the share below 5, 8, 10 and 15 deg. A
  cell with fewer than 16 valid samples is left empty. Long-term Sun and Earth: mean of the 64 samples; permanent
  shadow share: share of samples whose Sun value is exactly 0.
- Sites: slope by bilinear interpolation at the point; on a 40 m lattice within 1,000 m (1,961 samples) the mean,
  the 90th percentile and the share below 8 deg. Long-term Sun and Earth by bilinear interpolation at the point;
  the largest Sun value on the same lattice within 1 km; distance to the nearest zero-valued Sun pixel within
  10 km on a 120 m lattice.
- Results (`site_terrain.csv`, `site_illum.csv`): see the table in 4.1.

### 2.5 `data-raw/build_dossiers.R` writes `dossiers.json.gz` (the values the score uses)
- For each site and each landing south of 80 S: a window of 12.8 x 12.8 km (160 x 160 pixels of 80 m) aligned to
  the LOLA pixel grid. Slope and hillshade by nearest pixel; Sun and Earth resampled bilinearly onto the 80 m
  grid for the map; shadow by nearest pixel.
- Point values: slope of the nearest pixel; steepest pixel within 100 m; mean slope and the shares below 5, 8,
  10 and 15 deg over **every 80 m pixel whose centre is within 1,000 m** (about 491 pixels, pi x 1000^2 / 80^2);
  Sun and Earth by bilinear interpolation in the original 120 m maps at the exact coordinate.
- Within 2 km: slope histogram in 1 deg bins, shares, shadow share. Within 3 km: the "best flat spot", the pixel
  whose neighbours within 100 m are all under 5 deg and whose mean of Sun and Earth is largest.

### 2.6 `data-raw/analysis_regions.R` writes `region_stats.csv`, `nr2_published_points.csv`, `deep_dive_nr2.json`
- Region outline: the USGS 1 km grid cells of a region (files `*_PolarLGRS_ACC_1km_S_Grid.shp`) dissolved into
  one polygon, in the files' own Lunar Polar Stereographic projection. Area = polygon area / 0.994^2 (the script
  divides by the square of 0.994; the script does not say where 0.994 comes from. It is presumably the scale
  factor of the USGS projection, which was not read here).
- Statistics on every original pixel inside the outline: 80 m slope (median, shares below 5, 8, 10, 15 deg);
  120 m Sun (mean, 90th percentile, share of zeros) and Earth (mean). The same from the 1.5 km grid for comparison.
- The 12 Nobile Rim 2 points of Peña-Asensio et al., Table 3: Earth and Sun by bilinear interpolation in the
  120 m maps; slope by bilinear interpolation, and the steepest value on a 20 m lattice within 100 m; share of
  zero-valued Sun pixels on a 60 m lattice within 2 km. The published Earth value is converted from the paper's
  digital number: percent = DN x 0.00004 x 100. Their third criterion is rebuilt as Sun DN x shadow percent.

### 2.7 `data-raw/analysis_robustness.R` writes `robustness.json`
- Random seed 42. 10,000 weight triples, each three independent exponential draws divided by their sum (uniform
  on the simplex). Four slope limits: 5, 8, 10, 15 deg. 40,000 scenarios.
- Regions: criteria = share of the region's 80 m pixels below the limit, mean Sun, mean Earth. Sites: the three
  criteria of 2.5. Score = weighted sum. Rank with ties given the smaller rank.
- Reported: probability of rank 1 and of the top three (regions) or top two (sites), median rank, 5 % and 95 %
  rank; rank at equal weights for each slope limit; a one-at-a-time sweep of each weight from 0 to 1 in steps
  of 0.1 at 8 deg; and, over 2,000 sampled scenarios, the share of a region's 1.5 km cells that score 50 or more.

### 2.8 `data-raw/build_validation.R` writes `validation_checks.json`
- Score on the 1.5 km grid at equal weights and 8 deg: (flat + Sun + Earth)/3. "Inside" = cell centre within any
  of the nine dissolved outlines. Comparison band = the latitude range of the inside cells, 82.86 to 88.66 S.
- AUC = (mean rank of the inside cells - (n_inside + 1)/2) / n_outside; Wilcoxon rank-sum test; histograms in
  bins of 5 points; medians of each criterion inside and outside.
- Second part: the mean slope and flat share within 1 km from 2.4 (1,961 lattice samples) against 2.5 (491 pixels).

### 2.9 Smaller scripts
- `validate_illumination.py`: literature value against the map at the point and the 1 km maximum; "agrees" means
  within 10 points of the 1 km maximum.
- `summarise_horizons.py`: correlation, mean absolute difference and mean difference for each of the five
  counting rules of 2.3 against the maps, over the 1,500 points.
- `evaluate_horizon_sites.py`: the network against the exact skyline at the seven curated places.
- Not read: `build_ml.R`, `train_horizon_ml.py`, `build_analysis_report.py`, `build_provenance_doc.py`,
  `build_textures.py`, `build_hero.py`, and the app's other R and JavaScript files.

### 2.10 The network, from `horizon_ml_card.json` (read in full) and the paper's pages 9, 10 and 13
- Target: the exact skyline (80 m terrain, 2 m observer, 150 km, curvature). 20,000 points x 36 azimuths =
  720,000 rows; 164 spatial blocks of 30 km; five-fold validation by block.
- Mean absolute error on unseen blocks: network 0.942 deg, gradient boosting 0.955 deg, coarse terrain alone
  1.469 deg, no terrain 5.533 deg. 95th percentile of the error: network 2.932 deg.
- On 300 held-out points the resulting sunlight share is off by 3.18 points with the network, 7.15 with coarse
  terrain alone, 27.42 with no terrain; the hour-by-hour Sun state agrees in 95.34 %, 92.68 % and 69.57 %.
- Inputs per azimuth (paper, appendix): elevation angles of the 1.28 km terrain at 1, 2, 4, 8, 16, 32, 64 and
  128 km; their maximum; local elevation; standard deviation of the 3 x 3 neighbouring cells; colatitude;
  sine and cosine of the azimuth. Two hidden layers of 48 units; it predicts the skyline minus the coarse
  maximum. The R version matches the Python one within 0.04 deg (paper, appendix).
- Importance (permutation, in degrees of error): the 1 km angle 2.06, the 2 km angle 1.39, the 4 km angle 0.27,
  local relief 0.25; every angle from 8 km outwards is under 0.04.
- At the seven curated places the network is no better than coarse terrain (mean 1.54 against 1.40 deg): it is
  worse at Nobile Rim 1 (3.38 against 1.01) and better at IM-1 (1.41 against 3.31) and Nobile Rim 2 (0.54
  against 1.64).

## 3. Data sheets

### 3.1 Average illumination and Earth visibility (PGDA product 69, "Lunar Polar Illumination")
- **Identifier.** PDS3 product IDs `AVGVISIB_75S_120M_201608` and `AVGVISIB_75S_120M_201608_EARTH`; data set
  `LRO-L-LOLA-4-GDR-V1.0`; product version V1.05; created 2016-09-15 (PDS label).
- **Archive.** http://imbrium.mit.edu/EXTRAS/ILLUMINATION/ (folders IMG and JP2, and a README);
  mirror at the PDS Geosciences Node; GeoTIFF copies added on 2025/03/20 at
  https://pgda.gsfc.nasa.gov/data/MoonIllumination/ (PGDA product 69 page).
- **What exists** (directory listing of the IMG folder, both poles):

| Band | Pixel | Lines x samples | IMG bytes each | Sun file, Earth file |
|---|---|---|---|---|
| 65 to 90 S | 240 m | 6,420 x 6,420 | 82,432,800 | `AVGVISIB_65S_240M_201608`, `..._EARTH` |
| 75 to 90 S | 120 m | 7,624 x 7,624 | 116,250,752 | `AVGVISIB_75S_120M_201608`, `..._EARTH` |
| 85 to 90 S | 60 m | 5,058 x 5,058 | 51,166,728 | `AVGVISIB_85S_060M_201608`, `..._EARTH` |

  The same three exist for the north (65N, 75N, 85N). Also `LPSR_*` (permanent shadow) at the same three
  resolutions, and `SKYV_65S_240M` (sky visibility). Label files are about 4.1 kB each.
- **Format.** IMG: raw 16-bit signed integers, least significant byte first, no header, one record per line
  (label: `SAMPLE_TYPE = LSB_INTEGER`, `SAMPLE_BITS = 16`, `RECORD_BYTES = 15248` for the 120 m file).
  GeoTIFF: int16, deflate, 256 x 256 blocks, no-data -32768, scale 0.00004 stored in the file (headers read here).
- **Projection.** Polar stereographic, spherical, radius 1,737.4 km, centre latitude -90, centre longitude 0,
  east positive, planetocentric; frame "MEAN EARTH/POLAR AXIS OF DE421" (label).
- **Grid, 120 m file.** `LINE_PROJECTION_OFFSET = 3811.5`, `SAMPLE_PROJECTION_OFFSET = 3811.5`, first pixel
  numbered 1, map scale 120 m per pixel, 252.695 pixels per degree (label). With rows and columns counted from
  0: x = (column - 3811.5) x 120 m, y = (3811.5 - row) x 120 m. GeoTIFF bounds: +/-457,440 m (header). On the
  axes the map reaches 75.0 S (computed here from the half-width).
- **Grid, 60 m file.** Offsets 2528.5; 505.389 pixels per degree; `MAXIMUM_LATITUDE = -82.9` (label); bounds
  +/-151,740 m (header). On the axes it reaches 85.0 S; only the corners reach 82.9 S (computed here).
- **Units.** value = DN x 0.00004 + 0.0; DN 0 = permanent shadow, DN 25,000 = always visible (label). The Sun
  file's largest DN is 22,397 (89.6 %) at 120 m and 22,111 at 60 m; the Earth file's is 25,000 (labels).
- **What "visible" means.** The label says the value is "the percentage of timesteps where each pixel was
  sunlit (by any fraction of the solar disc)"; the Earth label has the same sentence with "Earth disc". The
  PGDA page says "the Earth is considered visible if any part of its disc is not obscured, so it may be very
  slightly optimistic for radio link studies". **So both maps count any part of the disc.** It is a yes-or-no
  count per time step, not the visible fraction of the disc.
- **Height.** Surface level: the PGDA page names "height above the surface (for potential rovers or habitats)"
  as further analysis the maps do not include.
- **Period and step.** The PGDA page: "averaged over hourly timesteps spanning 18.6 years". Neither the label
  nor the README gives the start date; the label's START_TIME and STOP_TIME (2009-07-13 to 2013-07-18) are the
  span of the LOLA data, not of the simulation. The 2011 paper's abstract describes its original runs as
  "several 18.6-years lunar precession cycles ... with a high temporal resolution (6 h)" on 240 m maps (NTRS
  20120010094). The archived files are a later release (file names end 201608). **The exact 18.6 years are not
  stated in anything read here.**
- **Terrain used.** The label: "based on the LOLA elevation map LDEM_75S_120M" (for the 60 m file,
  LDEM_85S_060M). These are the older LOLA maps, not the adjusted product 90 maps.
- **Permanent shadow file.** `LPSR_*`: DN +20,000 = in permanent shadow, -20,000 = not; value = DN x 0.000025
  + 0.5 (label). The reference instead takes Sun DN = 0 as shadow, which the Sun label also allows.
- **Terms.** The README: "As with all EXTRAs products, these files are not supported by the PDS or the LOLA
  Science Team." No licence text; NASA archive. The README also warns: "Some maps show linear artifacts that
  arise from the topographic DEMS".
- **Citation.** The PGDA page: "Please cite the Mazarico et al. (2011) reference": Mazarico, E., et al. (2011),
  Illumination conditions of the lunar polar regions using LOLA topography, Icarus 211, 1066-1081,
  doi:10.1016/j.icarus.2010.10.030.
- **Pitfalls.** (1) Any part of the disc, surface level: a tool that counts disc centre, or stands 2 m up, will
  not match exactly. (2) Half-pixel registration: the pole sits between pixels. (3) The label calls each sample
  "a binary value"; it is a scaled average. (4) The README's text describes only the 240 m and 60 m maps'
  extents; the 120 m files are listed without an extent. (5) The 60 m map does not cover Nobile Rim 2 or
  Peak near Cabeus B (4.3).

### 3.2 Large-area terrain (PGDA product 90, "A New View of the Lunar South Pole from LOLA", dated 06-12-2023)
- **Archive.** https://pgda.gsfc.nasa.gov/data/LOLA_20mpp/ ; file names `PREFIX_LAT_PIX_STEMS.TIF`.
- **What exists** (product page): 60 to 90 S at 240, 120 and 60 m; 75 to 90 S at 30 m; **80 to 90 S at 80, 40
  and 20 m; 83 to 90 S at 10 m**. For each: `LDEM` (height, m), `LDEC` (LOLA spots per pixel), `LDEM_..._EFFRES`
  (effective resolution, m), `LDEM_..._ERR` (height error, m), `LDEM_..._HILL` (hillshade, sun at 45 deg altitude
  and 45 deg azimuth), `LDSM` (slope, degrees), `LDSM_..._ERR` (slope error, degrees). Also roughness maps
  (`LDRM_80S_*`, 50 m and 1,000 m pixels, baselines 100 to 1,600 m), a 20 m permanent-shadow map with shapefiles
  (`LPSR_80S_20MPP_ADJ.*`, 506,349 shadowed regions, 1,531 larger than 1 km2), and the point clouds.
  **There is no 5 m file in this product.**
- **Headers read here** (first 64 kB of each file):

| File | Bytes | Pixels | Bounds (m) | Type | No-data |
|---|---|---|---|---|---|
| `LDEM_80S_80MPP_ADJ.TIF` | 189,158,392 | 7,600 x 7,600 | +/-304,000 | float32, metres, range -7,295.5 to 7,026.3 | NaN |
| `LDSM_80S_80MPP_ADJ.TIF` | 241,594,035 | 7,600 x 7,600 | +/-304,000 | float32, degrees, range 0.0006 to 88.63 | NaN |
| `LDEM_80S_80MPP_ADJ_HILL.TIF` | 88,474,342 | 7,600 x 7,600 | +/-304,000 | float32 | 0 |
| `LDSM_80S_80MPP_ADJ_ERR.TIF` | 250,069,801 | 7,600 x 7,600 | +/-304,000 | float32, degrees, range 0.018 to 1.578 | NaN |
| `LDEM_83S_10MPP_ADJ.TIF` | 5,116,709,568 | 43,280 x 43,280 | +/-216,400 | float32, metres | NaN |

  All: deflate, 512 x 512 blocks, internal overviews (cloud-optimised), projection
  `+proj=stere +lat_0=-90 +lat_ts=-90 +lon_0=0 +R=1737400`, "Area" pixel registration. The height file's
  history tag shows it was multiplied by 1,000 from a grid in km, so heights are in metres above the 1,737.4 km
  sphere.
- **Reach.** The 80 m grid is a square of +/-304 km. On the axes it ends at 80.0 S; its corners reach 75.9 S
  (computed here). The 10 m grid ends at 82.87 S on the axes (computed here).
- **Frame.** "south polar stereographic X/Y coordinates in meters and in the MOON_ME reference frame of the JPL
  DE421 ephemeris" (product page).
- **Accuracy** (Barker et al. 2023, pages 2, 3 and 8): tracks were adjusted in batches until rms residuals were
  "typically ~1-2 m" with a median absolute deviation of about 0.35 to 0.50 m; the fields were aligned to the
  original map with translations of mean 0.76 +/- 0.29 m horizontally and 0.32 +/- 0.08 m radially; the authors
  take 1.00 / 1.00 / 0.15 m (along track, cross track, radial) as "a conservative estimate of the final track
  geolocation errors"; "Much of the Artemis zone (i.e., poleward of 84 deg S) has an effective resolution of
  ~20 m pixel-1".
- **Slope definition.** How the 80 m slope is computed (baseline, neighbourhood) was searched for in the paper
  and not found in the passages read. Not stated here.
- **Terms and citation.** "Please cite this paper when using these products: Barker et al., 2023 Planet. Sci.
  J., 4, 183. https://doi.org/10.3847/PSJ/acf3e1"; data DOI 10.60903/gsfcpgda-lola-spole (product page). The
  paper is open access under CC BY (OpenAlex record). No licence text for the data; NASA archive.
- **Checksums.** None published. The reference recorded MD5 `587f2312781306c22e41320379d9a8c7` for a slope file
  of 241,594,035 bytes and `a019d01134f0c38ae23f0595c1603494` for a hillshade of 88,474,342 bytes
  (`terrain_provenance.json`); the sizes equal today's (headers read here).
- **Pitfalls.** (1) The reference and its paper name this product correctly as Barker et al. 2023; the 5 m tiles
  are a different product (3.3). (2) The square grid ends 4.1 km north of the IM-1 site (4.2). (3) Interpolated
  pixels look smooth; use `EFFRES` and `ERR` before trusting a flat patch.

### 3.3 The 5 m site tiles (PGDA product 78) and the 87 to 90 S mosaic (PGDA product 81)
- **Archive.** https://pgda.gsfc.nasa.gov/data/LOLA_5mpp/<site>/ ; README at .../LOLA_5mpp/README.
- **Per site.** `<site>_final_adj_5mpp_surf.tif` (height, m, gaps filled by interpolation), `_ldec.tif`
  (returns per pixel), `_slp.tif` (slope, degrees), `_toterr.tif` (height uncertainty, m), `_slperr.tif` (slope
  uncertainty, degrees), `<site>_final_adj.xyzi` (points), 100 "clones", and for some sites `_ROIs.tgz`.
- **Format** (headers read here): float32, uncompressed strips, no-data NaN, 5 m pixels, the same projection
  as 3.2. The README: "X/Y coords follow the Generic Mapping Tools 'pixel-registered' convention (i.e., they
  are the centers of the pixels)"; point-cloud X, Y, Z are in km.
- **Sites: 27 tiles** (product page; the README lists only ten). Extents are in 4.4.
- **Accuracy** (product page and Barker et al. 2021 abstract): track geolocation "~10-20 cm horizontally and
  ~2-4 cm vertically"; "the fraction of interpolated 5-m pixels ... is necessarily large (~90%)"; height and
  slope uncertainties "typical RMS values of ~0.30-0.50 m and ~1.5-2.5 deg".
- **Illumination method in that paper** (page 12): skyline from every pixel along "720 sight lines spaced 0.5
  deg apart in azimuth"; nested grids: the 5 m map "for distances <5 km, the 80 m/pix original LDEM for
  distances 5-100 km, and the 240 m/pix original LDEM for larger distances"; the Sun's visible fraction found
  "by horizontally dividing the disk at the horizon's elevation measured at the disk center's azimuth", with
  limb darkening; hourly, 1 Jan 2024 to 1 Jan 2026, at 1 m and 5 m above the surface. "Conceptually ... a
  near-field component roughly 100 m away ... and a far-field component roughly 50-200 km away".
- **Product 81.** `ldem_87s_5mpp.tif` (3.3 GB), `ldsm_87s_5mpp.tif` (4.9 GB), `ldem_87s_5mpp_hillshade.tif`
  (820 MB), `ldec_87s_5mpp.tif` (140 MB), at https://pgda.gsfc.nasa.gov/data/LOLA_5mpp/87S/ ; "typical RMS
  residual of 30-55 cm with the individual fields" (product page). Headers not read.
- **Citation.** "Barker et al., 2021, 'Improved LOLA Elevation Maps for South Pole Landing Sites: Error
  Estimates and Their Impact on Illumination Conditions', Planetary & Space Science, Volume 203, 1 September
  2021, 105119, https://doi.org/10.1016/j.pss.2020.105119" (README). Open copy: NTRS 20205009660.

### 3.4 Newer polar products at PGDA, 2022 to 2026 (product list read on 4 Dec 2026)
| Product | Date on the list | What | Use to us |
|---|---|---|---|
| 92, Large-scale Lunar Elevation Models to Support Optical Navigation (Bertone) | 12-08-2023 | about 30 m shape-from-shading terrain along an approach strip | background |
| 95, LOLA MOON_PA gridded dataset (Neumann) | 05-22-2024 | the LOLA maps moved to the principal-axis frame for gravity work | background; confirms the 875 m offset between the two frames |
| 98, Large-Scale Roughness Properties of the Lunar Poles (Barker) | 02-28-2025 | the north-pole twin of product 90 | none for the south |
| 100, laser ranging to surface retroreflectors (Cascioli) | 08-21-2025 | orbit determination | not read |
| 104, Enhanced Topography Models for Selected Lunar South Pole Regions with Shape-from-Shading (Bertone) | 04-02-2026 | **5 m terrain from LROC images for the 13 regions of 2022**, "more than 4,500 km2"; data at Zenodo doi:10.5281/zenodo.17954508, 13 ZIP files of 1.05 to 4.35 GB (26.6 GB in all) with MD5, licence CC BY 4.0 (Zenodo record) | the best 5 m terrain where LOLA tiles are mostly interpolated; too large for this phase |
| 106, Improving Lunar Topography with Deep Learning Schrödinger Bridges (Mazarico) | 05-08-2026 | a learned 16-fold sharpening from 320 m to 20 m | background for our "stretch" network |

### 3.5 Papers behind the products
- **Mazarico et al. 2011** (abstract only, NTRS 20120010094): horizon elevation "in a number of directions"
  from 240 m polar maps reaching to 75 deg latitude; illumination to 80 deg; permanently shadowed area 12,866
  km2 (north) and 16,055 km2 (south); near Shackleton's rim a place "sunlit continuously for 240 days" each year
  whose "longest continuous period in total darkness is about 1.5 days"; "small height gains (~10 m) can
  dramatically improve" illumination. Stated accuracy: not in the abstract.
- **Barker et al. 2021**: see 3.3. Table 2 gives seven regions of interest on Connecting Ridge (Site 1) with
  map coordinates X = -11.5825 to -10.2275 km, Y = -12.5575 to -11.5525 km and areas 3,825 to 13,300 m2; at 1 m
  the first-percentile average illumination is 68.03 % and 70.32 % for the first two (case A), and at 5 m the
  seven values are 89.26, 88.51, 84.53, 88.12, 85.71, 87.35 and 82.79 %.
- **Barker et al. 2023**: see 3.2.
- **Gläser et al. 2014** (abstract only, DLR repository): a 20 m LOLA terrain model; a 19-year study at
  "Connecting Ridge" at surface level, 2 m and 10 m; "locations receiving sunlight for 92.27% of the time at
  2 m above ground and 95.65% of the time at 10 m above ground"; "longest continuous periods in darkness are
  typically only 3-5 days".
- **Speyerer and Robinson 2013**: not read (see 1). Cited by PGDA as the image-based study of the same question.

### 3.6 NASA's candidate regions and the USGS grids
- **28 October 2024 release**, "NASA Provides Update on Artemis III Moon Landing Regions". The nine, "in no
  priority order": Peak near Cabeus B; Haworth; Malapert Massif; Mons Mouton Plateau; Mons Mouton; Nobile Rim 1;
  Nobile Rim 2; de Gerlache Rim 2; Slater Plain. How chosen: "NASA's Cross Agency Site Selection Analysis team
  ... added, and excluded potential landing regions, which were assessed for their science value and mission
  availability"; "Factors in the selection process included science potential, launch window availability,
  terrain suitability, communication capabilities with Earth, and lighting conditions", plus the combined
  trajectory capabilities of SLS, Orion and Starship HLS.
- **19 August 2022 release** (RELEASE 22-089), thirteen regions: Faustini Rim A; Peak Near Shackleton;
  Connecting Ridge; Connecting Ridge Extension; de Gerlache Rim 1; de Gerlache Rim 2; de Gerlache-Kocher Massif;
  Haworth; Malapert Massif; Leibnitz Beta Plateau; Nobile Rim 1; Nobile Rim 2; Amundsen Rim. "Each region is
  approximately 9.3 by 9.3 miles (15 by 15 kilometers). A landing site is a location within those regions with
  an approximate 328-foot (100-meter) radius." "Each of these regions is located within six degrees of latitude
  of the lunar South Pole." "All 13 regions contain sites that provide continuous access to sunlight throughout
  a 6.5-day period."
- **Five names are in both lists**: Haworth, Malapert Massif, Nobile Rim 1, Nobile Rim 2 and de Gerlache Rim 2
  (compared here). **Connecting Ridge, our site, is in the 2022 list and not in the 2024 list.**
- **George, Rubio, Lawrence and Curell, LPSC 2026** (NTRS 20250011660, extended abstract, text read in full
  from the NTRS record; conference 16 to 20 March 2026). The nine were announced "In October 2024 at the Lunar
  Exploration Analysis Group (LEAG) meeting". Constraints "evaluated simultaneously on a calendar basis":
  launch opportunities, transit and rendezvous geometry, communication, landing performance, illumination,
  terrain safety. "Surface stay duration varies approximately 5.75 to 6.25 days". Terrain: "minimizing the
  degree of slope variability within a landing ellipse", and hazards from "impact craters, block populations,
  and rough or highly variable terrain". "If Artemis III employs a Direct-to-Earth (DTE) communication
  architecture, regions with greater Earth visibility are preferred." South-polar illumination shifts
  "approximately 2-3 weeks per year". The removal of four regions "does not imply that removed regions are
  unsuitable for future exploration". The abstract gives no numbers for slope or visibility limits.
- **USGS data release**, McClernan, M.T., 2024, "Down Selected Artemis III Candidate Landing Site Navigational
  Grids", doi:10.5066/P1MEQ6UK; published 2024-12-05 (ScienceBase record).
  - What it is: navigation grids "finer than 25km (1km, 100m, and 10m)" in the Lunar Grid Reference System,
    Artemis Condensed Coordinates format, for the nine regions; the region outlines "were sourced from LROC
    QuickMap". The 1 km grid is a lattice of 1 km squares laid inside the 25 km grid.
  - Format: ESRI shapefiles in a custom Lunar Polar Stereographic projection; "must utilize these projections
    to be dimensioned correctly"; datum "JPL ... DE 421 in the Mean Earth (ME) Principal Axis Orientation"
    (FGDC metadata).
  - Licence: "This work is marked with Creative Commons Zero v1.0 Universal" (ScienceBase record). **CC0: yes.**
  - Files: see 8.2.
  - Pitfalls: the nine ZIPs are large because of the 10 m grids; only the 1 km shapefile of each is needed.
    The small longitude-latitude outline file could not be downloaded (see 1); the owner downloaded it by hand on
    10 Dec 2026, and Mons Mouton Plateau entered the atlas from it (PREREG7 section 27).

### 3.7 Ephemerides and lunar frames
- **DE421** (Folkner, Williams and Boggs 2009, IPN Progress Report 42-178, page 1): "The lunar orbit is known to
  submeter accuracy through fitting lunar laser ranging data"; integrated over 1900 to 2050.
- **DE440** (Park, Folkner, Williams and Boggs 2021, Astronomical Journal 161, 105; abstract and page 4): seven
  more years of data than DE430; for the Moon, "viscous damping between the liquid core and the solid mantle"
  is modelled; DE440 covers 1550 to 2650. "Most of lunar cartographic products are defined relative to the
  DE421 mean-Earth/mean-rotation (MER) frame", so the paper gives the rotation from the DE440 principal-axis
  frame to the DE421 Mean Earth frame: 0.2785, 78.6944 and 67.8526 arcseconds.
- **NAIF kernels** (comments in the kernels themselves):
  - `moon_080317.tf` (DE421): Mean Earth relative to principal axis = 67.92, 78.56, 0.30 arcseconds about axes
    3, 2, 1; the rotation is "approximately 0.0288473 degrees ... approximately 875 m" on the surface. Use with
    `moon_pa_de421_1900-2050.bpc`.
  - `moon_de440_250416.tf` (DE440): the generic name `MOON_ME` points to `MOON_ME_DE440_ME421`, "a variant that
    has been closely aligned with the DE421 ME frame"; angles 67.8526, 78.6944, 0.2785 arcseconds. Use with
    `moon_pa_de440_200625.bpc`. NAIF measured the difference between the two Mean Earth frames: at most
    5.82 x 10^-7 radians over 1900 to 2051, "slightly over 1 m", and 3.07 x 10^-7 radians over 2000 to 2040,
    "approximately 53.4 cm".
  - Mean Earth against principal axis: 875 m. A tool that forgets the fixed rotation is wrong by that much.
  - `IAU_MOON` (the truncated series of the IAU report) against the DE-based Mean Earth frame: "amplitude of
    approximately 0.0051 degrees ... approximately 155 m", average 0.00239 deg or 72 m for DE440 over 2000 to
    2040 (0.00249 deg, 76 m, for DE421 over about 2000 to 2020). "The difference is due to truncation of the
    libration series used in the report's formula".
- **IAU report** (Archinal et al. 2018, Celestial Mechanics and Dynamical Astronomy 130, 22): not read; the
  reference types its lunar series into `build_ephemeris.py`.
- **What to expect, our SPICE DE440 and MOON_ME against the reference's DE421:** the frames agree to about
  3 x 10^-7 radians, which is 0.00002 deg (NAIF figure above, converted here). That is far below anything a
  skyline can resolve. The reference's own shortcuts are larger: no stellar aberration (under 0.006 deg by its
  own statement), the Sun seen from the Moon's centre (under 0.001 deg by its own statement), hourly samples.
  The reference's check 1 (0.00403 deg against the IAU series) is consistent with NAIF's 0.0051 deg amplitude:
  that check measures the IAU series' truncation, not an error in DE421.

### 3.8 The landing table and LROC coordinates
- **NSSDCA**, "Table of Anthropogenic Impacts and Spacecraft on the Moon" (Dr David R. Williams),
  https://nssdc.gsfc.nasa.gov/planetary/lunar/lunar_artifact_impacts.html , "Last Updated: 13 August 2025".
  One HTML table, 78 rows with coordinates (46 impacts, 18 soft landings, 6 crewed landings, 6 "Lander",
  2 rovers; counted here). "Coordinates based on DE 421 mean Earth/polar rotation axis reference frame
  (Williams et al., 2008)." "Precision of knowledge of location is reflected in the precision of the
  coordinates". Its latest row is Hakuto-R Mission 2, 5 June 2025. NASA site; no licence text.
- **Wagner et al. 2017** (abstract only, NTRS 20160009148): LROC narrow-angle images of each site from 2009 to
  2015 with an improved orbit and a temperature-dependent camera model gave "accurate coordinates (less than
  12 meters)" for each landed spacecraft, rover, payload and impact crater. LROC's own 2016 post gives the
  uncertainty as "about +/-15 meters".
- **The reference's `landings.csv`**: 34 of its 35 rows match the NSSDCA table to better than 0.001 deg
  (checked here); the 35th is the planned Chang'e 7 point from Wikipedia.

### 3.9 The challenge the reference answers
- **NASA Space Apps Challenge 2026, "Lunar Landing Site Navigator"**
  (https://www.spaceappschallenge.org/2026/challenges/lunar-landing-site-navigator/), difficulty Advanced and
  Intermediate; subjects Human Exploration, Moon, Software, Space Exploration. Event 14 to 15 November 2026;
  challenge statements available from 28 October (participant FAQ).
- **The task:** "create an intuitive tool or application that lets mission planners, educators, and the public
  compare landing sites and dates quickly, visualizing Sun and Earth positions relative to the horizon to
  assess power generation potential and direct-to-Earth communication windows."
- **Objectives** ("Your solution may include"): interactive site selection and comparison (a curated list and
  custom coordinates, side by side); date and time flexibility; Sun and Earth position relative to the horizon,
  and "how much time remains before sunset or Earthset"; power and communication assessment (solar elevation
  angle, duration of sunlight, Earth visibility windows); multiple visualisation approaches; temporal dynamics;
  accessibility across skill levels. That is seven. The reference's slide 7 says "8 / 8 Challenge objectives
  covered"; its live app lists nine rows, eight marked "Done" and one, "Real topography and librations",
  marked "Partly".
- **Datasets and tools it lists** (Resources tab): Quickmap (Arizona State University); Moon Trek; the JPL
  Horizons System; and, as a partner resource, the Canadian Space Agency's Moon Exploration page. The
  considerations also name LOLA topography. **It does not list the PGDA maps**; the reference found those itself.
- **Team size rule** (participant FAQ): "Local Event teams must have at least one (1) person and Universal
  Event teams must have at least two (2) people to be eligible for global judging. Teams may have no more than
  six (6) members". So a one-person entry in the virtual Universal Event cannot go to global judging.
- **Two other 2026 challenges touch our subject** (titles from the challenge list; pages not read): "Identify
  Earth Locations that Analog the Permanent Moon Base Locations and Mars", and "Abandoned but not Forgotten:
  Storytelling about NASA's Discarded Equipment on the Moon and ...".

## 4. Sites

### 4.1 The five published points
| Point | Coordinates as printed in the source | Decimal used by the reference | Source, and whether checked here | Region (2024) it falls in | 5 m LOLA tile |
|---|---|---|---|---|---|
| Connecting Ridge | 89 deg 28 min S, 136 deg 40 min W (as transcribed in the reference's `sites.csv`) | -89.466667, 223.333333 E | Koebel et al. 2012; **paper not opened** | none; a 2022 region | **Site01**, 7.8 km inside the tile |
| Haworth | -86.80555, 338.23425 (`sites.csv`) | same | ICES-2024-211 (Chen, Zhong, Weeresinghe, Balchanos, Mavris); **paper not opened** | Haworth | **Haworth**, 12.8 km inside |
| Nobile Rim 1 | -85.54419, 37.62660 (`sites.csv`) | same | ICES-2024-211; **paper not opened** | Nobile Rim 1 | **Site06**, 7.1 km inside; also Site20v2, 2.1 km inside |
| Nobile Rim 2 | "latitude 84 deg 12'5.61" S (-84.20156 deg) and longitude 60 deg 41'59.61" E (60.69989 deg)" | same | Peña-Asensio et al. 2025, abstract, Table 3 and conclusions; **checked** (arXiv:2406.19863) | Nobile Rim 2 | **DM2**, 1.1 km inside |
| Mons Mouton (IM-2 Athena) | "84.7906 deg S, 29.1957 deg E" | same | LROC featured image 1408, 10 March 2025; **checked**; the same in the NSSDCA table | **Mons Mouton Plateau** | **none** |

Region membership was tested here against the four-corner outlines in the reference's `artemis_regions.json`;
tile membership against the tile extents of 4.4.

Two things a reader of the reference would not expect:
- **The IM-2 point is not inside the region NASA calls "Mons Mouton".** That region spans 85.03 to 85.81 S; the
  point is at 84.79 S and falls in "Mons Mouton Plateau" (82.83 to 85.78 S) (outline latitudes from
  `artemis_regions.json`). The reference's `sources.json` maps the region "Mons Mouton" to this point.
- **No 5 m LOLA site tile covers the IM-2 point.** The nearest, Site20v2, ends at y = 131 km; the point is at
  y = 138.0 km (computed here). It is covered by the 10 m map of product 90 and by the 80 m map.

The reference's values at the five points, to compare with ours (`site_terrain.csv`, `site_illum.csv`,
`validation_checks.json`, `horizons_sites.json`):

| Point | Slope at point | Mean slope within 1 km, lattice / all pixels | Flat below 8 deg, lattice / all pixels | Sun map at point | Earth map at point | Largest Sun within 1 km | Nearest shadow | Ground height |
|---|---|---|---|---|---|---|---|---|
| Connecting Ridge | 2.94 deg | 9.33 / 9.11 deg | 44.2 / 45.2 % | 70.9 % | 58.1 % | 83.4 % | 0.86 km | 1,944.4 m |
| Haworth | 2.42 deg | 5.09 / 4.81 deg | 75.3 / 78.9 % | 41.4 % | 60.4 % | 50.0 % | 0.33 km | 1,810.7 m |
| Nobile Rim 1 | 3.68 deg | 9.65 / 9.78 deg | 35.5 / 35.0 % | 66.5 % | 57.9 % | 80.3 % | 3.48 km | 6,119.0 m |
| Nobile Rim 2 | 2.79 deg | 8.38 / 8.34 deg | 42.7 / 43.5 % | 34.6 % | 32.9 % | 43.7 % | 0.61 km | 1,122.0 m |
| Mons Mouton | 2.21 deg | 3.24 / 3.31 deg | 100 / 100 % | 46.5 % | 91.8 % | 51.8 % | 2.22 km | 5,321.5 m |

Its exact-skyline counts for 2026 to 2030 at the same points (`horizon_validation.json`), in percent of hours:

| Point | Sun, centre | Sun, any part | Sun map | Earth, centre | Earth, any part | Earth map | Sun on a smooth Moon | Skyline lowest / highest |
|---|---|---|---|---|---|---|---|---|
| Connecting Ridge | 69.61 | 74.44 | 70.85 | 54.22 | 58.79 | 58.12 | 50.76 | -3.23 / 1.18 deg |
| Haworth | 41.51 | 44.61 | 41.40 | 58.86 | 63.64 | 60.44 | 50.13 | -2.33 / 4.21 deg |
| Nobile Rim 1 | 77.27 | 80.58 | 66.55 | 60.83 | 65.71 | 57.89 | 49.99 | -5.57 / 4.67 deg |
| Nobile Rim 2 | 32.89 | 34.20 | 34.61 | 27.59 | 33.29 | 32.89 | 49.97 | -1.81 / 7.10 deg |
| Mons Mouton | 45.19 | 46.90 | 46.49 | 81.75 | 94.23 | 91.79 | 49.97 | -1.48 / 4.02 deg |
| IM-1 | 39.27 | 39.90 | 37.05 | 100.00 | 100.00 | 100.00 | 49.99 | -0.99 / 11.05 deg |
| Chang'e 7, planned | 55.55 | 57.59 | 52.07 | 56.78 | 61.47 | 56.97 | 50.52 | -3.06 / 4.30 deg |

Nobile Rim 1 stands out: the reference's own skyline gives 77 to 81 % Sun over five years where the long-term
map gives 66.5 %, a gap of 11 to 14 points. The five-year figures are not in its paper (searched), and none of
its seven checks covers this point.

### 4.2 Other points with published coordinates
| Point | As printed | Source | 5 m tile | Note |
|---|---|---|---|---|
| IM-1 Odysseus | "80.13 deg S, 1.44 deg E, 2579 m elevation" | LROC featured image 1360, 26 Feb 2024 | none | 4.1 km inside the north edge of the 80 m grid (computed here) |
| Chang'e 7, planned | 88.8 S, 123.4 E | Wikipedia, citing a Weibo post of 2023-04-25; secondary | Site07, 7.6 km inside | "Peak near the southeast ridge of Shackleton crater" |
| Barker 2021, Site 1 region 4 | X = -11.2875 km, Y = -12.1675 km (89.453 S, 222.85 E, converted here) | Barker et al. 2021, Table 2 | Site01, 7.7 km inside | 13,300 m2; a published illumination value to check against |

### 4.3 The twelve Nobile Rim 2 points, and eight more from the same table
Peña-Asensio et al. 2025, Table 3, "Ranking of the 20 best locations according to the TOPSIS methodology",
as printed in arXiv:2406.19863 (page 8). C4 is the paper's Earth criterion as a digital number of the 240 m
map; percent = C4 x 0.004 (label scaling, 3.1). C1 is visible area, C2 line of sight, C3 illumination times
shadow, C5 geological unit, C6 mafic abundance.

| ID | Region | Ri | Latitude | Longitude | C3 | C4 | Earth % | 5 m tile (km inside) |
|---|---|---|---|---|---|---|---|---|
| 358 | DM2 | 0.6916 | 84 deg 12'5.61" S | 60 deg 41'59.61" E | 140592.7 | 8315 | 33.26 | DM2 (1.1) |
| 356 | DM2 | 0.6869 | 84 deg 12'2.71" S | 60 deg 41'8.51" E | 138178.2 | 7746 | 30.98 | DM2 (1.2) |
| 357 | DM2 | 0.6711 | 84 deg 11'57.55" S | 60 deg 41'37.19" E | 129545.1 | 7746 | 30.98 | DM2 (1.2) |
| 354 | DM2 | 0.6684 | 84 deg 11'59.82" S | 60 deg 40'17.42" E | 128637.8 | 7746 | 30.98 | DM2 (1.2) |
| 350 | DM2 | 0.6610 | 84 deg 11'56.91" S | 60 deg 39'26.35" E | 126065.2 | 7016 | 28.06 | DM2 (1.3) |
| 355 | DM2 | 0.6487 | 84 deg 11'54.65" S | 60 deg 40'46.11" E | 120518.5 | 7746 | 30.98 | DM2 (1.2) |
| 352 | DM2 | 0.6455 | 84 deg 11'46.59" S | 60 deg 40'23.74" E | 119584.2 | 6935 | 27.74 | DM2 (1.3) |
| 351 | DM2 | 0.6408 | 84 deg 11'51.75" S | 60 deg 39'55.05" E | 118202.8 | 7016 | 28.06 | DM2 (1.3) |
| 353 | DM2 | 0.6220 | 84 deg 11'41.43" S | 60 deg 40'52.41" E | 111646.1 | 6935 | 27.74 | DM2 (1.3) |
| 995 | DM2 | 0.5353 | 84 deg 5'2.79" S | 55 deg 33'15.48" E | 104013.3 | 0 | 0.00 | DM2 (1.1) |
| 998 | DM2 | 0.4916 | 84 deg 2'16.50" S | 56 deg 50'50.63" E | 88687.8 | 13587 | 54.35 | DM2 (4.5) |
| 1043 | DM2 | 0.4373 | 83 deg 46'3.73" S | 56 deg 39'32.63" E | 73931.0 | 12981 | 51.92 | DM2 (1.0) |
| 1121 | DM1 | 0.5653 | 84 deg 11'30.63" S | 67 deg 13'44.55" E | 108843.5 | 13506 | 54.02 | DM1 (3.3) |
| 1122 | DM1 | 0.5649 | 84 deg 11'30.78" S | 67 deg 13'10.37" E | 110778.4 | 13506 | 54.02 | DM1 (3.2) |
| 661 | Site04 | 0.5294 | 89 deg 57'33.08" S | 135 deg 49'6.44" E | 115220.9 | 0 | 0.00 | Site04 (1.9) |
| 1223 | Site07 | 0.4689 | 89 deg 0'18.22" S | 125 deg 18'33.49" E | 81886.9 | 12997 | 51.99 | Site07 (2.6) |
| 744 | LM7 | 0.4567 | 88 deg 5'13.01" S | 98 deg 21'19.76" E | 88951.3 | 9121 | 36.48 | LM7 (1.6) |
| 657 | Site04 | 0.4179 | 89 deg 55'18.86" S | 78 deg 44'15.06" E | 82422.2 | 0 | 0.00 | Site04 (0.5), LM1 (0.3) |
| 726 | SL2 | 0.3907 | 88 deg 30'56.38" S | 61 deg 10'2.35" O (west) | 67061.3 | 14271 | 57.08 | SL2 (0.9), Site11 (1.3) |
| 1005 | Site07 | 0.3714 | 89 deg 0'42.35" S | 131 deg 16'44.46" E | 61877.1 | 10233 | 40.93 | Site07 (0.5) |

The paper's data, from its text: "the 5 m/pixel Digital Elevation Models (DEMs) derived from LOLA data"
(PGDA product 78) and "solar illumination, PSRs, and Earth sunlight reflection maps ... with a resolution of
240 m/pixel" (the archive of 3.1). Its slope rule: pixels under 5 deg with "a safety margin of at least 100 m
up to a pixel with a slope greater than 5 deg"; the resulting 732 polygons have areas "between 25 m2 and 25,000
m2"; points were taken "imposing a resolution of 50 m/pixel". It warns that "around 90% of the 5 m/pixel data
is interpolated". The journal version (Acta Astronautica 226, 469-478) was not compared with the arXiv text.

### 4.4 Every 5 m tile of PGDA product 78 (27 tiles)
Names from the product page; extents computed here from the GeoTIFF tags of each `_surf.tif` (pixel scale and
tie point; one 8 kB and one 72-byte request per file). Map x and y in km as defined in section 2. Bytes are the
size of the height file.

| Tile | Name on the product page | x (km) | y (km) | Size (km) | Centre | Bytes |
|---|---|---|---|---|---|---|
| Site01 | Connecting ridge | -19.0 to -3.0 | -20.0 to -4.0 | 16 x 16 | 89.46 S, 222.51 E | 40,980,810 |
| Site04 | Shackleton rim | -9.0 to 7.0 | -15.0 to 1.0 | 16 x 16 | 89.77 S, 188.13 E | 40,980,806 |
| Site06 | Nobile rim 1 | 74.0 to 94.0 | 100.0 to 120.0 | 20 x 20 | 85.44 S, 37.37 E | 64,025,603 |
| Site07 | Peak near Shackleton | 22.0 to 38.0 | -28.0 to -12.0 | 16 x 16 | 88.81 S, 123.69 E | 40,980,808 |
| Site11 | de Gerlache rim | -45.0 to -29.0 | 7.0 to 23.0 | 16 x 16 | 88.68 S, 292.07 E | 40,980,806 |
| Site20 | Leibnitz beta plateau | 65.0 to 81.0 | 110.0 to 126.0 | 16 x 16 | 85.43 S, 31.74 E | 40,980,802 |
| Site20v2 | Leibnitz beta plateau, extended boundaries | 60.0 to 86.0 | 105.0 to 131.0 | 26 x 26 | 85.43 S, 31.74 E | 108,192,905 |
| Site23 | Malapert massif | -11.0 to 10.0 | 111.0 to 132.0 | 21 x 21 | 86.00 S, 359.76 E | 70,586,804 |
| Site42 | de Gerlache-Kocher massif | -123.4 to -103.4 | -66.1 to -46.1 | 20 x 20 | 85.83 S, 243.68 E | 64,025,611 |
| Haworth | Haworth | -52.9 to -23.1 | 75.6 to 105.4 | 29.8 x 29.8 | 86.76 S, 337.22 E | 142,123,767 |
| Shoemaker | Shoemaker | 66.0 to 86.0 | 29.0 to 49.0 | 20 x 20 | 87.18 S, 62.84 E | 64,025,605 |
| DM1 | Amundsen rim | 154.0 to 174.0 | 51.5 to 71.5 | 20 x 20 | 84.23 S, 69.44 E | 64,033,681 |
| DM2 | Nobile rim 2 | 147.0 to 167.0 | 85.0 to 105.0 | 20 x 20 | 83.95 S, 58.82 E | 64,025,607 |
| SL2 | de Gerlache rim | -58.5 to -38.5 | 13.0 to 33.0 | 20 x 20 | 88.23 S, 295.37 E | 64,025,605 |
| SL3 | Connecting ridge extension | -38.7 to -18.7 | -16.1 to 3.9 | 20 x 20 | 89.03 S, 258.00 E | 64,025,611 |
| NPA | Cabeus exterior wall 1 | -98.5 to -78.5 | 19.5 to 39.5 | 20 x 20 | 86.92 S, 288.43 E | 64,033,687 |
| NPB | Amundsen 1 | 175.0 to 195.0 | -8.5 to 11.5 | 20 x 20 | 83.91 S, 89.54 E | 64,033,687 |
| NPC | Idel'son L crater 1 | 122.5 to 142.5 | -109.5 to -89.5 | 20 x 20 | 84.54 S, 126.90 E | 64,033,691 |
| NPD | Malapert crater 1 | 13.0 to 33.0 | 146.0 to 166.0 | 20 x 20 | 84.80 S, 8.39 E | 64,033,687 |
| LM1 | Shackleton Rim B | 2.0 to 22.0 | -2.0 to 18.0 | 20 x 20 | 89.52 S, 56.31 E | 64,033,673 |
| LM2 | Shoemaker Rim A | 2.0 to 22.0 | 47.0 to 67.0 | 20 x 20 | 88.08 S, 11.89 E | 64,033,675 |
| LM3 | Shoemaker Rim B | 4.0 to 24.0 | 37.0 to 57.0 | 20 x 20 | 88.38 S, 16.59 E | 64,033,679 |
| LM4 | Shoemaker Rim C | 9.0 to 29.0 | 15.0 to 35.0 | 20 x 20 | 88.97 S, 37.23 E | 64,033,675 |
| LM5 | Shoemaker Rim D | 30.0 to 50.0 | 1.0 to 21.0 | 20 x 20 | 88.63 S, 74.62 E | 64,033,679 |
| LM6 | Shoemaker Rim E | 49.0 to 69.0 | 10.0 to 30.0 | 20 x 20 | 87.95 S, 71.27 E | 64,033,677 |
| LM7 | Faustini Rim A | 54.0 to 74.0 | -10.0 to 10.0 | 20 x 20 | 87.89 S, 90.00 E | 64,033,675 |
| LM8 | Shoemaker Rim F | 60.0 to 80.0 | 30.0 to 50.0 | 20 x 20 | 87.34 S, 60.26 E | 64,033,679 |

### 4.5 The nine regions of 2024 and what terrain covers them
Outline corners, centroids, areas and 1 km cell counts are the reference's (`artemis_regions.json`, dissolved
from the USGS 1 km grids and reduced to four corners). Coverage was computed here by sampling each four-corner
outline every 250 m. The 87 S mosaic is taken to cover everything south of 87 S (its header was not read). To
be redone from the USGS files themselves once BACKEND has them.

| Region | Centroid (reference) | Area, 1 km cells (reference) | Share inside a 5 m tile | Which tiles | Share inside the 87 S mosaic | Share inside the 60 m Sun and Earth maps |
|---|---|---|---|---|---|---|
| Peak near Cabeus B | 83.65 S, 68.73 W | 446 km2, 441 | **0 %** | none | 0 % | **0 %** |
| Haworth | 86.77 S, 22.62 W | 941 km2, 930 | 95 % | Haworth 95 % | 22 % | 100 % |
| Malapert Massif | 85.99 S, 0.24 W | 468 km2, 462 | 95 % | Site23 95 % | 0 % | 100 % |
| Mons Mouton Plateau | 84.34 S, 30.62 E | 4,579 km2, 4,524 | **7 %** | Site20v2 7 % | 0 % | 57 % |
| Mons Mouton | 85.42 S, 31.68 E | 292 km2, 289 | 100 % | Site20v2 100 %, Site20 89 %, Site06 27 % | 0 % | 100 % |
| Nobile Rim 1 | 85.43 S, 37.33 E | 446 km2, 441 | 95 % | Site06 91 %, Site20v2 45 % | 0 % | 100 % |
| Nobile Rim 2 | 83.95 S, 58.79 E | 425 km2, 420 | 95 % | DM2 95 % | 0 % | 24 % |
| de Gerlache Rim 2 | 88.23 S, 65.11 W | 446 km2, 441 | 92 % | SL2 91 %, Site11 16 % | 100 % | 100 % |
| Slater Plain | 87.17 S, 125.46 E | 446 km2, 441 | **0 %** | none | 77 % | 100 % |

All nine lie inside the 10 m and 80 m maps of product 90 and inside the 120 m Sun and Earth maps.

## 5. Landings

Coordinates and dates from the NSSDCA table (3.8); terrain values from the LROC page named in each row.
Outcome words are the reference's (`landings.csv`), checked against the LROC text where quoted.

| Mission | Date (UTC) | Latitude, longitude | Outcome | Published terrain value | Source of the value |
|---|---|---|---|---|---|
| IM-1 Odysseus | 22 Feb 2024 | 80.13 S, 1.44 E | tipped | "2579 m elevation, within a degraded one-kilometer diameter crater where the local terrain is sloped at a sporty 12 deg"; "a ~12 deg slope east of ... Malapert A"; came to rest "at an unplanned angle of ~30 deg" | LROC image 1360; Thomson et al. 2025 (EGU25-20315, CC BY 4.0) |
| IM-2 Athena | 6 Mar 2025 | 84.7906 S, 29.1957 E | tipped | "hit the surface faster than intended and ended up on its side within a 20-meter diameter crater" | LROC image 1408 |
| Chandrayaan-3 | 23 Aug 2023 | 69.3741 S, 32.32 E | landed | "532 m elevation"; "about 600 kilometers from the south pole" | LROC image 1314 |
| Vikram (Chandrayaan-2) | 6 Sep 2019 | 70.8810 S, 22.7840 E | crashed | none read | NSSDCA |
| Luna 25 | 19 Aug 2023 | 57.865 S, 61.360 E | crashed | none read | NSSDCA |
| SLIM | 19 Jan 2024 | 13.3160 S, 25.2510 E | tipped | "-912 m elevation"; nearby crater Shioli, "diameter 270 meters" | LROC image 1358 |
| Blue Ghost Mission 1 | 2 Mar 2025 | 18.562 N, 61.810 E (table); "18.5623 deg N, 61.8103 deg E, -3650 meters elevation" (LROC) | landed | "right on the rim of" a "12-m diameter crater" | LROC image 1407 |
| Chang'e 6 | 1 Jun 2024 | 41.6385 S, 153.9852 W | landed | "-5256 meters elevation ... estimated horizontal accuracy of plus-or-minus 30 meters"; "on the rim of an eroded ~50 meter diameter crater" | LROC image 1374 |
| Hakuto-R Mission 2 | 5 Jun 2025 | 60.4445 N, 4.588 W | crashed | none read | LROC image 1456 |
| LCROSS Centaur, LCROSS | 9 Oct 2009 | 84.6796 S, 48.7093 W; 84.719 S, 49.61 W | impacts in Cabeus | none | NSSDCA |
| Lunar Prospector | 31 Jul 1999 | 87.7 S, 42.0 E | impact | none | NSSDCA |
| Chandrayaan-1 Moon Impact Probe | 14 Nov 2008 | 89 S, 30 W | impact | none | NSSDCA |

- **At or south of 80 S the table has six entries**: the four impacts above and the two Intuitive Machines
  landers (counted here).
- **A 2026 south-polar landing: none found.** The NSSDCA table was last updated on 13 August 2025. LROC's
  featured images run to 16 September 2026 and show no new lander. Chang'e 7 was rolled out on 19 August 2026;
  its launch "has been indefinitely delayed" and "As of August 23, 2026, an updated launch date has not been
  announced" (Wikipedia, revision of 29 October 2026; a secondary source). Wikipedia's list of Moon missions
  (revision of 1 December 2026) shows the next landers in 2027 (Griffin Mission 1, 6 January 2027; Blue Moon
  Pathfinder Mission 1, not earlier than the first quarter of 2027).
- **Values we can check against with our own terrain:** (1) IM-1: slope 12 deg and height 2,579 m. The
  reference reads 11.0 deg and 2,591.9 m from the 80 m maps (`ANALYSIS.md`, `horizons_sites.json`). The site is
  4.1 km from the grid's edge, so slope works but any skyline there is cut off to the north. (2) IM-2: an 80 m
  slope of 2.7 deg and 4.0 deg within 100 m (`ANALYSIS.md`) against a 20 m crater that no 80 m pixel shows; the
  10 m map of product 90 covers it, the 5 m tiles do not. (3) The other landings are outside the 80 S grid;
  their heights can only be checked with a global model, which this project does not hold.

## 6. The reference's seven checks

| # | What was compared | On what data | Tolerance or result | Can we repeat it? |
|---|---|---|---|---|
| 1 | Sun and Earth directions from DE421 against the same vectors turned with the IAU 2015 series | 43,824 hourly epochs, 2026 to 2030 | pass if under 0.01 deg; got 0.00403 and 0.00391 deg. Plus range checks and the eclipse of 3 March 2026 | **Yes.** SPICE: `MOON_ME` against `IAU_MOON`. NAIF predicts up to 0.0051 deg (3.7). A stronger test is ours against theirs: up to about 0.006 deg expected, the aberration it leaves out |
| 2 | Earth visibility at 12 published points: the 120 m map by bilinear interpolation against the paper's 240 m digital numbers | Peña-Asensio Table 3; `AVGVISIB_75S_120M_201608_EARTH` | r = 0.998, mean difference 0.9 points, largest 1.93; shadow criterion rank correlation 0.958 | **Yes, and exactly:** read the 240 m Earth map at the 20 points of 4.3; the nearest pixel should return the printed digital number |
| 3 | Mean slope and flat share within 1 km by two of its own code paths | 80 m slope; 1,961 lattice samples against 491 pixels | at most 0.28 deg and 3.6 points apart | **Yes**, as our values against both of theirs (table in 4.1). This is LEAD's "eighth check" |
| 4 | The long-term Sun map against two literature values | Koebel: 85.7 %; ICES: 70.32 % | "agrees" if the 1 km maximum is within 10 points: Connecting Ridge 83.4 % (2.3 points under), Haworth 50.0 % (20.3 under, "discrepancy") | **In part.** Neither paper could be opened here, so the definitions are unverified. Better anchors exist: Gläser (92.27 % at 2 m, 95.65 % at 10 m) and Barker 2021 Table 2 (3.5) |
| 5 | The equal-weight score of 1.5 km cells inside the nine regions against cells outside, same latitudes | 3,609 against 58,175 cells, 82.86 to 88.66 S | medians 41.7 against 34.4; 28.5 % against 15.2 % above 50; AUC 0.60; p = 1.53 x 10^-90 | **Yes**, once the USGS outlines are in hand |
| 6 | The 80 m slope at two measured landing positions against what was reported | IM-1: 11.0 deg (11.2 within 100 m) against about 12; IM-2: 2.7 deg (4.0 within 100 m), tipped in a small crater | no tolerance; a reading | **Yes.** Add the height (2,579 m) and, for IM-2, the 10 m map |
| 7 | Hours with Sun or Earth above its own skyline, 2026 to 2030, against the long-term maps | 1,500 random points, 83.5 to 90 S | any part of the disc: Sun r = 0.9965, mean difference 0.80, bias +0.72; Earth r = 0.9965, 1.20, +0.99. Disc centre: Sun r = 0.9964, 1.12, -0.77; Earth r = 0.9895, 3.66, -3.47. Smooth Moon: r = -0.1335, 27.89 | **Yes**, with our skylines at our own random points; count "any part of the disc" to match the maps |

Notes on the checks:
- Check 7's headline figures (r = 0.997, 0.8 and 1.2 points) are for "any part of the disc". The reference's
  window values in the app use the disc centre, for which the Earth agreement is weaker (3.66 points).
- Check 7 compares five years with an 18.6-year average; some of the scatter is the period, not the method.
- The live app opened on 4 December 2026 shows **six** checks ("Validation: six independent checks") and labels
  its window values "DE421 - no terrain". The repository and paper have seven and terrain skylines. The
  deployed app is older than the repository.

Extra checks its published data makes possible (read and compare; do not copy the files):
1. Skyline against skyline at its eight points: `horizons_sites.json` holds 360 values per point from the same
   80 m terrain. Differences will show the effect of its coarse far field and 150 km reach against ours.
2. Its 2026 to 2030 counts at those points (second table of 4.1), by both rules.
3. Ground heights at the eight points (4.1, last column), a test of pixel registration.
4. The largest Sun value within 1 km (83.4 % at Connecting Ridge) against our best pixel.
5. Barker 2021's seven regions on Connecting Ridge at 1 m and 5 m (3.5): the same site as all our other work.
6. The region statistics of `region_stats.csv` (for example Mons Mouton Plateau: 715,149 slope pixels, median
   10.91 deg, 33.52 % below 8 deg, mean Sun 33.75 %, mean Earth 71.17 %, shadow 2.18 %).
7. The network's three reference skylines in `horizon_ml_card.json`, if we train our own.

## 7. Differences a second implementation must expect

1. **DE421 against DE440.** Negligible. The two Mean Earth frames differ by at most 3.07 x 10^-7 radians in
   2000 to 2040, about 53 cm on the surface (NAIF, `moon_de440_250416.tf`). Use `MOON_ME`, never `MOON_PA`
   (875 m apart) and not `IAU_MOON` (up to 155 m, 0.0051 deg). The reference leaves out stellar aberration,
   which it puts at under 0.006 deg; we apply it (LT+S). Expect our directions and theirs to differ by a few
   thousandths of a degree, a hundred times less than the Sun's radius of 0.2666 deg (the radius used in
   `sky_lib.py`).
2. **Disc centre against any part of the disc.** This is the largest systematic difference. The maps count any
   part (label, 3.1). Over 1,500 points the two rules differ by about 1.5 points for the Sun (bias -0.77
   against +0.72) and about 4.5 points for the Earth (-3.47 against +0.99) (`horizon_validation.json`). At a
   single site it can be far more: Earth at Mons Mouton is 81.75 % by centre, 94.23 % by any part, 91.79 % on
   the map. Ours reports the visible **fraction** of the Sun's disc, a third quantity: compare like with like.
3. **150 km against 250 km reach, and the far field.** The reference stops at 150 km and uses block-mean
   terrain beyond 5 km (320 m) and 30 km (1,280 m), which lowers ridges. Barker et al. 2021 use 80 m to 100 km
   and 240 m beyond, and place the far-field skyline "roughly 50-200 km away". Our 80 m terrain to 250 km can
   only give an equal or higher skyline, so equal or lower visibility, all else the same. How much is not
   known from anything read here. The reference's network gives only a weak hint: its inputs from 8 km
   outwards each have an importance under 0.04 deg (2.10), but they sit beside the coarse maximum, which already
   carries the far field, so that figure understates it. Compare skyline against skyline (section 6, extra
   check 1) to measure it.
4. **2 m against 2.5 m, and 0 m.** The maps are at surface level; the reference stands at 2 m; ours at 2.5 m
   (and 0, 2 and 10 m for checks). Height matters most on a ridge: 92.27 % at 2 m against 95.65 % at 10 m
   (Gläser); from 67 to 71 % at 1 m to 83 to 89 % at 5 m on Connecting Ridge (Barker 2021, Table 2 and page
   14). Half a metre is a small step on that scale, but it is not zero, and it always acts in the same
   direction: higher sees more.
5. **Nearest cell against interpolation, and where exactly the point is.** On a ridge the long-term Sun map
   changes by more than ten points within a kilometre: 70.9 % at the Connecting Ridge point against 83.4 %
   for the best 120 m pixel within 1 km (`site_illum.csv`). Reading the 240 m map instead of the 120 m map moved
   the Earth value by up to 1.93 points (check 2). The 1.5 km display grid moved region means by up to 0.9 (Sun)
   and 1.6 (Earth) points, the flat share by 2.0 points and the median slope by 0.84 deg (`ANALYSIS.md`). So:
   state the rule (bilinear at the coordinate, as the reference does for its score), and get the half-pixel
   offset right (3.1).
6. **Flat ground: which pixels.** The reference's score uses every 80 m pixel whose centre is within 1,000 m
   (about 491). Its lattice variant differs by up to 3.6 points. A different radius rule, or the 5 m slope,
   will differ more: the 5 m map shows slopes the 80 m map averages away (point 995: flat at 5 m, 17.2 deg at
   80 m, `ANALYSIS.md`).
7. **The 80 S edge.** The 80 m grid is a square of +/-304 km: 80.0 S on the axes, 75.9 S at the corners
   (computed here). Distance from each point to the nearest edge (computed here): Connecting Ridge 292 km,
   Haworth 214 km, Nobile Rim 1 197 km, Mons Mouton 166 km, Nobile Rim 2 150.5 km, IM-1 4.1 km. So the
   reference's 150 km march stays inside the grid at all five sites, while **our 250 km march runs off the grid
   at every one of them except Connecting Ridge**. Beyond the edge the terrain must come from a wider map
   (product 90 has `LDEM_60S_240MPP_ADJ.TIF`, 210 MB on the product page) or the line must be marked as cut.
   At IM-1 any skyline to the north is meaningless.
8. **The period.** The reference's hourly values are for 2026 to 2030; the maps average 18.6 years whose start
   is not stated (3.1); Barker used 2024 to 2026; ours uses 2028 to 2031. Polar lighting "shift[s]
   approximately 2-3 weeks per year" (George et al.).
9. **The reference frame of positions.** Everything read here (LOLA maps, illumination maps, NSSDCA table, USGS
   grids) is in the DE421 Mean Earth frame on a 1,737.4 km sphere. No conversion is needed between them.

## 8. For BACKEND and FRONTEND

### 8.1 Download list (BACKEND)
**Be gentle with pgda.gsfc.nasa.gov.** A burst of range requests (GDAL reading 27 headers in a row) was refused
with 403 after the fourth file. Whole-file downloads one at a time, or one request every five seconds, worked.
Do not open these files remotely with `/vsicurl/`.

| What | URL | Bytes | Checksum | Notes |
|---|---|---|---|---|
| 80 m height | https://pgda.gsfc.nasa.gov/data/LOLA_20mpp/LDEM_80S_80MPP_ADJ.TIF | 189,158,392 | none published | float32 metres, NaN no-data; last modified 7 Jul 2023 |
| 80 m slope | https://pgda.gsfc.nasa.gov/data/LOLA_20mpp/LDSM_80S_80MPP_ADJ.TIF | 241,594,035 | none published; the reference recorded MD5 587f2312781306c22e41320379d9a8c7 for a file of this size | float32 degrees; last modified 7 Jun 2023 |
| 80 m slope error | https://pgda.gsfc.nasa.gov/data/LOLA_20mpp/LDSM_80S_80MPP_ADJ_ERR.TIF | 250,069,801 | none | optional; the reference did not use it |
| 80 m hillshade | https://pgda.gsfc.nasa.gov/data/LOLA_20mpp/LDEM_80S_80MPP_ADJ_HILL.TIF | 88,474,342 | reference's MD5 a019d01134f0c38ae23f0595c1603494 | display only |
| 10 m height, 83 to 90 S | https://pgda.gsfc.nasa.gov/data/LOLA_20mpp/LDEM_83S_10MPP_ADJ.TIF | 5,116,709,568 | none | cloud-optimised; read windows, do not download whole. Covers the IM-2 point |
| Far field beyond 80 S | https://pgda.gsfc.nasa.gov/data/LOLA_20mpp/LDEM_60S_240MPP_ADJ.TIF | "210M" on the page; header not read | none | only if the 250 km reach is kept |
| Sun, 120 m, 75 to 90 S | http://imbrium.mit.edu/EXTRAS/ILLUMINATION/IMG/AVGVISIB_75S_120M_201608.IMG and .LBL | 116,250,752 and 4,092 | none published; reference's MD5 00d07bfbb3fd5bee3fb36a4deeaae26c | or the GeoTIFF: https://pgda.gsfc.nasa.gov/data/MoonIllumination/AVGVISIB_75S_120M_201608.TIF , 83,052,039 bytes |
| Earth, 120 m, 75 to 90 S | .../IMG/AVGVISIB_75S_120M_201608_EARTH.IMG and .LBL | 116,250,752 and 4,112 | reference's MD5 6a044319dd2e209a3089cd2543b9b2bf | GeoTIFF: .../MoonIllumination/AVGVISIB_75S_120M_201608_EARTH.TIF , 43,148,153 bytes |
| Sun and Earth, 60 m, 85 to 90 S | .../IMG/AVGVISIB_85S_060M_201608.IMG , ..._EARTH.IMG | 51,166,728 each | none | already read by our tools; does not cover Nobile Rim 2 or Peak near Cabeus B. GeoTIFFs: 33,994,464 and 24,862,958 bytes |
| Sun and Earth, 240 m, 65 to 90 S | .../IMG/AVGVISIB_65S_240M_201608.IMG , ..._EARTH.IMG | 82,432,800 each | none | for the exact repeat of check 2. GeoTIFFs: 60,394,652 and 22,963,503 bytes |
| Permanent shadow, 120 m | https://pgda.gsfc.nasa.gov/data/MoonIllumination/LPSR_75S_120M_201608.TIF | 1,046,706 | none | DN +20,000 / -20,000 |
| 5 m tiles | https://pgda.gsfc.nasa.gov/data/LOLA_5mpp/<tile>/<tile>_final_adj_5mpp_surf.tif (and `_slp.tif`) | table in 4.4 | none | needed beyond Site01: Haworth, Site06, DM2 for the published points; Site20v2, Site23, SL2 for regions |
| Landing table | https://nssdc.gsfc.nasa.gov/planetary/lunar/lunar_artifact_impacts.html | 77,567 as fetched | none | HTML table; last updated 13 Aug 2025; transcribe, keep the page date |

### 8.2 USGS region grids (doi:10.5066/P1MEQ6UK, CC0)
Sizes and MD5 from the ScienceBase record. Download links are on
https://www.sciencebase.gov/catalog/item/671a6fa8d34efed5620f89f8 . From each ZIP only the files
`<Region>_PolarLGRS_ACC_1km_S_Grid.*` are needed (the file name pattern is the reference's).

| File | Bytes | MD5 |
|---|---|---|
| `Mons_Mouton.zip` | 67,768,699 | faa1fff4c33019520532525dada674e3 |
| `Slater_Plain.zip` | 105,733,298 | 88e06a6e87efdd641af8a849bdca1048 |
| `Nobile_Rim_1.zip` | 105,869,520 | 8792c98ac44b1944d85f72e12d9b18f5 |
| `Nobile_Rim_2.zip` | 105,884,592 | 61d0cd73dc87d1f80c66580d831399e7 |
| `Peak_Near_Cabeus_B.zip` | 106,486,798 | bb5b854f15e8f1431e57eea6841d88a5 |
| `de_Gerlache_Rim_2.zip` | 106,659,620 | aafa05978b40d5c223d67abd3cf68ef5 |
| `Malapert_Massif.zip` | 117,379,779 | 628ab3d9e78add51a7c4b909d5c4d029 |
| `Haworth.zip` | 236,716,311 | 087bfc8a8b2900b70ac9a33745c52bed |
| `Mons_Mouton_Plateau.zip` | 1,186,892,986 | none published |
| `Publication_Data_Release_LGRS3.xml` (metadata) | 18,072 | 20a4066c3ea959da03f5ea714f30a954 |
| `A3_9regions-lonlat-simplified.zip` | 637,136 | could not be downloaded by our client (see 1); **downloaded by hand by the owner on 10 Dec 2026** (SHA-256 a0ca63ac...1b42); read in full: the nine outlines; the ninth region's grid is rebuilt from it (PREREG7 section 27) |

Total for the nine ZIPs: 2.14 GB (summed here). If only outlines are wanted, try the small longitude-latitude
file in a signed-in browser first; it would replace all nine.

### 8.3 What the reference's two screens show (FRONTEND)
Read as text from the live app on 4 December 2026 (all tabs are in one page; no screenshots were taken).

**"3 How sure"** is one long scrolling story with a side list of seven chapters: Question, Data, Method,
Validation, Robustness, Result, Limits.
- Opening: the question as a headline ("Where can we land near the lunar south pole, and how sure are we?"),
  one sentence of intent, then four counting numbers with a caption each: 0.004 deg (ephemeris error, tolerance
  0.01 deg); r = 0.998 (a published site analysis, 12 points); 11.0 deg (its slope where IM-1 tipped over,
  about 12 reported); 83 % (of 40,000 scenarios Mons Mouton stays first).
- "The question": two short paragraphs and three numbered tiles (flat ground, sunlight, Earth in view), each
  with its definition in eight to ten words.
- "The data, and where it comes from": "22 registered sources", then one tile per input file with size, pixel
  and the first eight characters of its MD5.
- "The method: where and when, kept apart": the score formula written out, a paragraph on the mission window,
  and a greyed note on what was changed after review (a relative ranking was dropped).
- "Validation": one card per check. Each card has a verdict word in a coloured chip (Passed; Agrees;
  Consistent; Explained difference; Plausible; Confirmed and limited), a numbered title in plain words ("3 - Two
  code paths, one answer"), one paragraph with the numbers, and a small chart.
- "Robustness": one sentence of why ("Weights express preferences, not facts"), then two grids, nine regions
  and five sites, where "Darker cells mean a region or site lands at that rank more often".
- "What we can say": three result tiles with a large number each (85 %, 83 %, 6 / 9) and one sentence.
- "Limits, stated plainly": four short lines (80 m pixels; long-term averages; five published points; no new
  science), then the commands to reproduce.

**"Sources"** (headed "Data sources and methods") is the reference desk:
- Two columns, "Our contribution" and "Not our claim", three bullets each.
- "Evidence 1", robustness: three sentences, then three tables (nine regions with rank 1, top 3, median, 5 to
  95 % range and suitable area; five points; region rank by slope limit).
- "Evidence 2", the Nobile Rim 2 deep dive: four headline numbers, a 12-row table (their rank, coordinates,
  Earth published and ours, difference, slope at point and within 100 m, their criterion and ours), then "Why
  the numbers differ" in four labelled paragraphs and "Best spot is not best region".
- "Evidence 3", real landings: a three-row table (mission, date, outcome, slope at point, steepest within
  100 m, long-term Sun and Earth, what was reported) and one paragraph per lander.
- "Provenance classes": Computed, Measured, Literature, NASA, Not ingested, each with one sentence. Every value
  elsewhere in the app carries one of these words and a bracketed source number.
- "Processing pipeline": seven named steps, one or two sentences each.
- "Ephemeris validation": a table of check, result, expected, status (Pass), with the epoch count and build time.
- "Terrain inputs": a table of file, bytes, MD5, pixel and projection string, then the sampling rules.
- "Illumination check against literature": site, literature value, definition, map at point, map maximum
  within 1 km, status (Consistent or Discrepancy).
- "Source registry": a numbered table of 22 sources with columns source, type, used for, licence or terms,
  status (In use, Context, Planned); each row opens to show files taken, processing, code path and date accessed.
- "Limitations": eight labelled lines, including "Centre-of-disc criterion" and "Not modelled".

What is worth taking, in our own design: a verdict word on every check; the number, its tolerance and the
thing it was compared with in one sentence; the failed or weak checks shown at the same size as the good ones;
a provenance word beside every value; and a registry row per source that says what was taken and what was
done to it.

## 9. Source list
All opened on 2026-12-04. Status words as in the register.

| Source | URL or DOI | Document date | Status |
|---|---|---|---|
| NEURON repository: ANALYSIS.md, DATA_PROVENANCE.md, data/sources.json, data/sites.csv, data/landings.csv | github.com/AhmetDuyar/Lunar-Landing-Site-Navigator-NEURON. | 14-15 Nov 2026 | read in full |
| same: validation_checks.json, ephemeris_validation.json, illum_validation.json, horizon_ml_card.json, region_stats.csv, artemis_regions.json, terrain_provenance.json, deep_dive_nr2.json, nr2_published_points.csv, site_illum.csv, site_terrain.csv | same, data/processed/ | 13-15 Nov 2026 | read in full |
| same: horizon_validation.json, robustness.json, horizons_sites.json | same | 14-15 Nov 2026 | read in part (summaries and tables; not the 400-point sample, the 297-row sweep or the 360-value arrays) |
| same: build_ephemeris.py, horizon_lib.py, build_horizons.py, sky_lib.py, build_terrain.R, build_dossiers.R, analysis_regions.R, analysis_robustness.R, build_validation.R, validate_illumination.py, summarise_horizons.py, evaluate_horizon_sites.py | same, data-raw/ | Nov 2026 | read in full, for method |
| same: data/interfaces.R, R/story.R | same | Nov 2026 | read in part |
| same: docs/NEURON_technical_paper.pdf | same | Nov 2026 | pages 9 to 14 read in full (pages 1 to 8 by LEAD, note 12) |
| same: docs/NEURON_presentation.pdf | same | Nov 2026 | read in full (7 slides; the line on global judging quoted in note 12 is not in this file's text) |
| NEURON live app | kw1fpt-ahmet-duyar.shinyapps.io/neuron-lunar-navigator/ | deployed build older than the repository | text of all tabs read |
| PGDA product list | pgda.gsfc.nasa.gov/products | live | read in full |
| PGDA product 69, Lunar Polar Illumination | pgda.gsfc.nasa.gov/products/69 | 03-10-2018; TIF links added 2025/03/20 | read in full |
| LOLA illumination archive: directory, README_ILLUMINATION_2016.TXT, four labels | imbrium.mit.edu/EXTRAS/ILLUMINATION/ | labels 2016 and 13 Oct 2023 | read in full |
| PGDA product 90 | pgda.gsfc.nasa.gov/products/90 | 06-12-2023 | read in full |
| PGDA product 78 and its README | pgda.gsfc.nasa.gov/products/78 | updates to 2022/08/15 | read in full |
| PGDA product 81 | pgda.gsfc.nasa.gov/products/81 | not dated on the page | read in full |
| PGDA products 92, 95, 98, 106 | pgda.gsfc.nasa.gov/products/<n> | 2023 to 2026 | read in part |
| PGDA product 104 and its Zenodo record | pgda.gsfc.nasa.gov/products/104 ; doi:10.5281/zenodo.17954508 | 04-02-2026; record 2025-12-16 | read in full; data not downloaded |
| GeoTIFF headers: 27 tiles of product 78; five files of product 90; seven of product 69 | pgda.gsfc.nasa.gov/data/... | file dates 2020 to 2025 | headers only |
| Mazarico et al. 2011, Icarus 211, 1066-1081 | doi:10.1016/j.icarus.2010.10.030 ; NTRS 20120010094 | 2011 | abstract only (paywalled) |
| Barker et al. 2021, Planetary and Space Science 203, 105119 | doi:10.1016/j.pss.2020.105119 ; NTRS 20205009660 | 2021 | read in part (pages 1 and 2 in full; the rest searched) |
| Barker et al. 2023, Planetary Science Journal 4, 183 | doi:10.3847/PSJ/acf3e1 | Sep 2023 | read in part (abstract; method passages searched) |
| Gläser et al. 2014, Icarus 243, 78-90 | doi:10.1016/j.icarus.2014.08.013 ; elib.dlr.de/94240 | 2014 | abstract only (paywalled) |
| Speyerer and Robinson 2013, Icarus 222, 122-136 | doi:10.1016/j.icarus.2012.10.010 | 2013 | failed: title only |
| Koebel et al. 2012, Acta Astronautica 80, 197-215 | doi:10.1016/j.actaastro.2012.03.007 | Nov 2012 | failed: title only |
| Peña-Asensio, Neira-Acosta and Sánchez-Lozano 2025, Acta Astronautica 226, 469-478 | doi:10.1016/j.actaastro.2024.10.049 ; arXiv:2406.19863 | 2024-2025 | read in part (arXiv: page 8 in full; the rest searched) |
| Chen, Zhong, Weeresinghe, Balchanos and Mavris 2024, ICES-2024-211 | doi:10.32865/2346/98895 | 21 Jul 2024 | abstract only; the paper failed (403) |
| Wagner et al. 2017, Icarus 283, 92-103 | doi:10.1016/j.icarus.2016.05.011 ; NTRS 20160009148 | 2017 | abstract only |
| Thomson et al. 2025, EGU25-20315 | doi:10.5194/egusphere-egu25-20315 | 2025 | abstract read in full (CC BY 4.0) |
| George, Rubio, Lawrence and Curell, LPSC 2026 | ntrs.nasa.gov/citations/20250011660 | 16 Mar 2026 | read in full (record text) |
| Park et al. 2021, Astronomical Journal 161, 105 | doi:10.3847/1538-3881/abd414 | Feb 2021 | read in part (abstract, page 4) |
| Folkner, Williams and Boggs 2009, IPN Progress Report 42-178 | ipnpr.jpl.nasa.gov/progress_report/42-178/178C.pdf | 2009 | read in part (page 1) |
| Archinal et al. 2018, Celestial Mechanics and Dynamical Astronomy 130, 22 | doi:10.1007/s10569-017-9805-5 | 2018 | title only |
| NASA release, nine regions | nasa.gov/news-release/nasa-provides-update-on-artemis-iii-moon-landing-regions/ | 28 Oct 2024 | read in full |
| NASA release 22-089, thirteen regions | nasa.gov/news-release/nasa-identifies-candidate-regions-for-landing-next-americans-on-moon/ | 19 Aug 2022 | read in full |
| USGS data release (McClernan 2024) and its metadata | doi:10.5066/P1MEQ6UK | 5 Dec 2024 | record read in full; metadata in part; one file failed |
| NAIF lunar frame kernels and their readme | naif.jpl.nasa.gov/pub/naif/generic_kernels/fk/satellites/ | 2008; 16 Apr 2025 | readme in full; kernels' comments in part |
| NSSDCA landing and impact table | nssdc.gsfc.nasa.gov/planetary/lunar/lunar_artifact_impacts.html | 13 Aug 2025 | all rows read |
| LROC featured images 1408, 1360, 1314, 1358, 1407, 1406, 1374, 1456, 1321, 938 and the image index | lroc.im-ldi.com/images/<n> (redirect from lroc.asu.edu) | 2016 to 2025; index to 16 Sep 2026 | 1408 in full; others in part |
| Wikipedia: Chang'e 7; List of missions to the Moon | en.wikipedia.org | revisions of 29 Oct and 1 Dec 2026 | read in part; secondary |
| Space Apps 2026: challenge list, "Lunar Landing Site Navigator" (details and resources), participant FAQ, awards, legal | spaceappschallenge.org/2026/ | 2026 | challenge pages in full; others in part |
