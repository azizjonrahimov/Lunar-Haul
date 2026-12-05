# ephemeris_12mo.json: where the Sun and the Earth are, hour by hour (B-137)

One file for the Site Finder: the directions of the Sun and of the Earth for every hour of the 12 lunar months from
2026-11-14 00:00 UTC (8505 hours, the window of E67's `when` series), so a full year of hours can be shown at any picked
point with that point's skyline. Written by `tools/site_atlas/ephemeris.py write`; checked by `... check`.

## Keys
- `start_utc`, `step_h` (1), `hours` (8505), `months` (12), `synodic_month_h`: the time axis. Hour i is
  start_utc + i hours; lunar month m holds the hours with floor(i / synodic_month_h) = m, as in `when/<id>.json`.
- `frame`, `origin`: the vectors are in the Moon's mean-Earth frame, from the Moon's centre, apparent (light time
  and stellar aberration included).
- `arrays`: eight arrays, each `{offset, scale, data}`: value = offset + scale * q, with q the unsigned 16-bit
  little-endian integers of the base64 `data`, one per hour. `sun_x`, `sun_y`, `sun_z`, `earth_x`, `earth_y`,
  `earth_z`: the components of the unit vectors (normalise after decoding). `sun_km`, `earth_km`: the distance from
  the Moon's centre in km (the Earth's is needed for the parallax at a surface point, up to 0.26 deg).
- `radii_km`: Moon (the reference sphere), Sun and Earth, for the parallax and the angular radii.
- `observer_height_m`: 2.5, the height above the ground E67 used.
- `at_a_surface_point`: the arithmetic in one line. `rule`: E67's rule for "up" (centre above the skyline).
- `kernels`: the SPICE kernels with their addresses and SHA-256. `checked_against_spice`: the decoded file against
  SPICE asked at surface points directly.

## The reference function
`direction_at(lat, lon, hour, body="sun" | "earth", height_m=0.0) -> (azimuth, elevation)` and `radius_at(...)` in
`tools/site_atlas/ephemeris.py`, about 30 lines with `decode` and `_vector_km`. Azimuth from north through east,
elevation above the plane tangent to the sphere, degrees. A fraction of an hour reads linearly between two hours.
`height_m` is the observer's height above the 1,737.4 km sphere; leaving it at 0 moves the Earth by less than
0.001 deg for each 5 km of height and the Sun by nothing visible.

## Test vectors
`ephemeris_12mo_test_vectors.json`: 20 vectors at the six named places inside the first month, each with the
reference's azimuth, elevation and angular radius (6 decimals) and the two values E67's series prints for that hour,
and four more that E67 does not print (a fraction of an hour, the last hour, a point at 75 S, a point below the
sphere). A port passes when it equals the reference within `port_tolerance_deg` (0.00001 deg).

## How close it is
- Against SPICE asked at the surface points themselves (720 samples over the year): elevation within 0.00013 deg, azimuth within 0.00116 deg of arc.
- Against E67's first-month series at the six places (every hour, both bodies; E67 prints elevation to 0.01 and azimuth to 0.1 deg): elevation within 0.0051 deg, azimuth within 0.050 deg.
- Against E67's up/down hours over the 12 months, through the published skyline (rounded to 0.01 deg): 23 of 102,060 place-hours differ, 0 of them where the body is more than 0.02 deg from the skyline.

## Precision
The 16-bit step of a component is its range / 65,535: about 0.0017 deg in the Sun's and Earth's east-west position
and far less in the north-south one, which is what sets the elevation near the pole.
