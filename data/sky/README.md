# Star sky data

Written by `python tools/sky/stars.py build` (checked by `... check`, `tests/test_sky_stars.py`,
`site/tests/sky.test.mjs`).

| File | What |
|---|---|
| `site/public/sky/stars-bsc5.bin` | 9,096 stars: J2000 unit vector (3 x int16 / 32767), V magnitude (int16 / 100), colour (3 x uint8, linear RGB, largest channel 255), one pad byte; header `LHST`, version (uint16), count (uint32); little-endian |
| `site/public/sky/moon-rotation.bin` | rotation J2000 -> scene at BASE as quaternions (x, y, z, w; float32), every 6 h from 2028-01-01 00:00 UTC for 1,461 days; header `LHRT`, version, step in hours (uint16 each), count (uint32) |
| `data/sky/test_vectors.json` | Earth's apparent J2000 direction from BASE at 24 hours, with the Earth track's bearing and elevation there; the rotation must turn one into the other within 0.02 deg (worst found: 0.005 deg, the track's rounding) |

Scene frame: x grid east, y up, z grid south, the terrain pack's grid at BASE; grid bearing = local azimuth + east
longitude (as `tools/comms/earth_link.py` and the Earth track).

## Sources

- **Stars:** Yale Bright Star Catalogue, 5th revised edition, Hoffleit, D. & Warren, W. H. Jr. (1991), CDS catalogue
  V/50. Copy used: `http://tdc-www.harvard.edu/catalogs/bsc5.dat.gz` (the V/50 file as distributed by D. Mink, SAO;
  sha256 in `test_vectors.json`). Freely available for research and education.
- **Colour:** B-V to temperature, Ballesteros, F. J. (2012), EPL 97, 34008; blackbody sampled at 610, 550, 465 nm.
- **The Moon's orientation:** NASA/JPL NAIF SPICE, `moon_pa_de440_200625.bpc`, `moon_de440_250416.tf`, `de440s.bsp`,
  `naif0012.tls`, `pck00011.tpc` (the kernels of `tools/comms/earth_link.py`), frame `MOON_ME`.

## Left out

Proper motion since J2000 (under 10 arcsec for almost every star in 30 years), stellar aberration (about 20 arcsec),
the 14 withdrawn catalogue entries, and the Earth's parallax for stars (none). All are far below a screen pixel.
