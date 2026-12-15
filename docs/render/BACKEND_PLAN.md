# Render leftovers — backend plan (15 December 2026)

Research: `research_notes/render/R1_shadows_lod_stars.md`. Frontend: `FRONTEND_PLAN.md`.

## Star data (`tools/sky/stars.py`)

`python tools/sky/stars.py build`:
1. The Yale Bright Star Catalogue (BSC5) from `.cache/sky/bsc5.dat.gz` (downloaded by `fetch`; sha256 recorded).
   Entries with a position and a V magnitude: J2000 unit vector, V, B-V.
2. Colour: B-V -> T (Ballesteros 2012) -> linear RGB of a blackbody, normalised to its largest channel.
3. `site/public/sky/stars-bsc5.bin`: little-endian; header "LHST", version, count; per star 3 x int16 direction
   (x 32767), int16 V x 100, 3 x uint8 colour, 1 pad. About 120 KB for 9,096 stars.
4. Rotation: SPICE `pxform('J2000', 'MOON_ME', et)` (the kernels of `tools/comms/earth_link.py`), times the fixed
   rotation MOON_ME -> scene at BASE (east, north, up at the Earth track's lat/lon, grid bearing = azimuth + lon; scene
   x east, y up, z = -north), every 6 hours from 2028-01-01 00:00 UTC for 1,461 days.
   `site/public/sky/moon-rotation.bin`: header "LHRT", version, step (h), count; quaternions as 4 x float32.
5. Test vectors `data/sky/test_vectors.json`: for 24 hours spread over the four years, Earth's J2000 direction from
   BASE (SPICE `spkcpo`, LT+S) and the bearing and elevation the Earth track gives. The build checks that its own
   rotation turns the one into the other within 0.02 deg; `site/tests/sky.test.mjs` checks the same in JS.
6. `data/sky/README.md`: sources, licence notes, format.

`python tools/sky/stars.py check`: reads the files back, the test vectors without SPICE.

Tests: `tests/test_sky_stars.py` (the files decode; counts; Vega, Sirius and Canopus at their catalogue directions;
the test vectors).
