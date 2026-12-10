"""B-136 / E68: the site atlas for the entire Moon (the south-pole atlas of B-133 / E67, extended to the whole surface).

    python tools/site_atlas/global_atlas.py register   # definitions, the named list, every tolerance -> results file
    python tools/site_atlas/global_atlas.py slope      # LDEM_64 -> slope on the sphere (cache, memory map)
    python tools/site_atlas/global_atlas.py flat       # share of pixels within 1 km and 5 km below each limit, web grid
    python tools/site_atlas/global_atlas.py sky        # smooth-Moon Sun and Earth shares over one 18.6-year cycle
    python tools/site_atlas/global_atlas.py polar      # the published polar maps onto the web grid; the jump at 65 deg
    python tools/site_atlas/global_atlas.py ice        # distance to the mapped permanently shadowed regions
    python tools/site_atlas/global_atlas.py web        # PNG layers (1440 x 720) + layers_global.json -> data/site_atlas/global/
    python tools/site_atlas/global_atlas.py northcap   # the north polar cap set, same shape as the south cap of E67
    python tools/site_atlas/global_atlas.py places     # landings, regions, points: values and score
    python tools/site_atlas/global_atlas.py robust     # 40,000 scenarios for the named list, with and without ice
    python tools/site_atlas/global_atlas.py checks     # the registered checks
    python tools/site_atlas/global_atlas.py pack       # sites_global.json, README.md, results/E68_global_atlas.json

Every step takes --max-seconds (faulthandler stops the process), waits for 0.8 GB of free memory, reads the large
files by memory map in latitude bands and caches its result under .cache/site_atlas/global/ so the next step resumes.

Data (public NASA archives, downloaded once into .cache/site_atlas/global/dl; sizes and sha256 in the results file):
  LDEM_64      LOLA gridded elevation, 64 pixels per degree (473.802 m per pixel at the equator), simple cylindrical,
               23040 x 11520, int16, height = DN * 0.5 m above the 1737.4 km sphere, first sample at 0 E, first line
               at 90 N, MEAN EARTH/POLAR AXIS OF DE421 (its label, product version V3.1, 2019-03-15; data set
               LRO-L-LOLA-4-GDR-V1.0; Smith et al.). LDEM_128 (2.1 GB) is beyond this machine's download budget.
  AVGVISIB_65[N|S]_240M_201608[_EARTH]   share of hourly time steps over 18.6 years in which any part of the solar
               (Earth) disc is visible, 240 m, polar stereographic, 65 to 90 deg (Mazarico et al. 2011; PGDA 69).
  LPSR_65[N|S]_240M_201608               the map of permanently shadowed regions of the same product.
  LDEM_80N_80M the PDS polar elevation model, 80 m, 80 to 90 N (for the north cap set).
  SPICE        naif0012.tls, pck00011.tpc, de440s.bsp, moon_pa_de440_200625.bpc, moon_de440_250416.tf (already in
               .cache/comms/kernels), frame MOON_ME, as tools/comms/earth_link.py.

Definitions (PREREG7 section 11; E67's are in section 8):
  slope    on the sphere from LDEM_64 by central differences: north-south over two rows (947.6 m); east-west over
           2k columns with k = round(1 / cos(lat)) (so the east-west baseline stays between 0.67 and 1.33 times
           947.6 m; chord length 2 R cos(lat) sin(k dlon)); across the pole the neighbour is the first row 180 deg
           away. Slopes at this baseline are understated against the 80 m polar map.
  flat     share (%) of LDEM_64 pixels whose centre lies within 1,000 m (great circle) of the point with slope
           below the limit (5, 8, 10, 15 deg). Near the equator that disc holds 12 to 17 pixels. Also within 5 km.
  sun, earth   poleward of 65 deg: the published maps, mean of 16 bilinear samples per web pixel (bilinear at the
           exact coordinate for a place). Elsewhere "smooth Moon": the share of hourly steps of one 18.6-year cycle
           (CYCLE_START + 18.6 Julian years) in which any part of the disc is above the horizon of a smooth sphere
           of 1737.4 km at surface level, from SPICE (DE440, MOON_ME, LT+S): visible when n . B > R_moon - R_body,
           n the outward unit normal and B the body's centre from the Moon's centre. On a 1 deg grid, interpolated.
  ice      100 where a mapped permanently shadowed region of at least ICE_MIN_KM2 lies within 10 km, falling
           linearly to 0 at 100 km (assumed shape; weight 0 by default).
  score    S = (w1 flat + w2 sun + w3 earth [+ w4 ice]) / (w1 + w2 + w3 [+ w4]); default 4 : 3 : 3 : 0.
"""
from __future__ import annotations

import argparse
import ctypes
import faulthandler
import hashlib
import json
import math
import os
import re
import sys
import time
from html.parser import HTMLParser
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CACHE = os.path.join(ROOT, ".cache", "site_atlas", "global")
DL = os.path.join(CACHE, "dl")
OUT = os.path.join(ROOT, "data", "site_atlas", "global")
RESULTS = os.path.join(ROOT, "results", "E68_global_atlas.json")
E67_DIR = os.path.join(ROOT, "data", "site_atlas")
E67_CACHE = os.path.join(ROOT, ".cache", "site_atlas")
KDIR = os.path.join(ROOT, ".cache", "comms", "kernels")
KERNELS = ["naif0012.tls", "pck00011.tpc", "de440s.bsp", "moon_pa_de440_200625.bpc", "moon_de440_250416.tf"]

R_M = 1_737_400.0                    # LOLA reference sphere, m (every label read)
NROW, NCOL, PPD = 11520, 23040, 64   # LDEM_64 (label)
LDEM = os.path.join(DL, "ldem_64.img")
DEM_SCALE = 0.5                      # label: HEIGHT = DN * 0.5 m
SLOPE_U16 = os.path.join(CACHE, "slope_cdeg.u16")
LIMITS = (5.0, 8.0, 10.0, 15.0)
DEFAULT_LIMIT = 8.0
WEIGHTS = (4.0, 3.0, 3.0)
WEB_F = 8                            # 8 x 8 LDEM_64 pixels per web pixel: 0.125 deg, 2880 x 1440
WEB_W, WEB_H = NCOL // WEB_F, NROW // WEB_F
R_FLAT = (1000.0, 5000.0)
POLAR_LAT = 65.0                     # the published maps are used at and poleward of this latitude
AVG = {"lines": 6420, "samples": 6420, "scale": 0.00004, "px_m": 240.0, "offset_px": 3209.5}   # the six .LBL files
CYCLE_START = "2026-01-01 00:00:00"
CYCLE_YEARS = 18.6                   # Julian years of 365.25 d: 6793.65 d
STEP_H = 1.0
SKY_DEG = 1.0                        # the smooth-Moon grid
ICE_NEAR_KM, ICE_FAR_KM, ICE_MIN_KM2 = 10.0, 100.0, 1.0
SEED = 68
N_WEIGHTS = 10_000
BANNED = ("measured", "modelled", "modeled", "tested", "verified", "validated", "calculated")

SOURCES = {
    "ldem_64": {"file": "ldem_64.img", "label": "ldem_64.lbl",
                "url": "https://pds-geosciences.wustl.edu/lro/lro-l-lola-3-rdr-v1/lrolol_1xxx/data/lola_gdr/cylindrical/img/ldem_64.img",
                "what": "LOLA gridded elevation model LDEM_64, product version V3.1 (2019-03-15), data set "
                        "LRO-L-LOLA-4-GDR-V1.0: simple cylindrical, 64 pixels per degree (473.802 m per pixel), "
                        "23040 x 11520, int16, height = DN * 0.5 m above the 1737.4 km sphere, MEAN EARTH/POLAR AXIS "
                        "OF DE421 (label)",
                "citation": "Smith, D.E., et al., LRO-L-LOLA-4-GDR-V1.0, NASA Planetary Data System (PDS Geosciences "
                            "Node); producer LRO LOLA team, D.E. Smith, Goddard Space Flight Center (label)"},
    "sun_s": {"file": "AVGVISIB_65S_240M_201608.IMG"}, "earth_s": {"file": "AVGVISIB_65S_240M_201608_EARTH.IMG"},
    "sun_n": {"file": "AVGVISIB_65N_240M_201608.IMG"}, "earth_n": {"file": "AVGVISIB_65N_240M_201608_EARTH.IMG"},
    "psr_s": {"file": "LPSR_65S_240M_201608.IMG"}, "psr_n": {"file": "LPSR_65N_240M_201608.IMG"},
    "ldem_80n": {"file": "ldem_80n_80m.img", "label": "ldem_80n_80m.lbl",
                 "url": "https://pds-geosciences.wustl.edu/lro/lro-l-lola-3-rdr-v1/lrolol_1xxx/data/lola_gdr/polar/img/ldem_80n_80m.img",
                 "what": "LOLA polar elevation model LDEM_80N_80M, product version V2.1 (2016-09-15): north polar "
                         "stereographic, 80 m, 7600 x 7600, int16, height = DN * 0.5 m, 80 to 90 N (label)",
                 "citation": "Smith, D.E., et al., LRO-L-LOLA-4-GDR-V1.0, NASA Planetary Data System"},
}
for _k, _v in SOURCES.items():
    if _k[:3] in ("sun", "ear", "psr"):
        _v["label"] = _v["file"][:-4] + ".LBL"
        _v["url"] = "http://imbrium.mit.edu/EXTRAS/ILLUMINATION/IMG/" + _v["file"]
        _v["citation"] = ("Mazarico, E., et al. (2011), Illumination conditions of the lunar polar regions using LOLA "
                          "topography, Icarus 211, 1066-1081, doi:10.1016/j.icarus.2010.10.030; product version V1.05 "
                          "of 15 Sep 2016; PGDA product 69, https://pgda.gsfc.nasa.gov/products/69")
        _v["what"] = {"sun": "share of hourly time steps over 18.6 years with any part of the solar disc visible",
                      "ear": "the same for the Earth disc",
                      "psr": "permanently shadowed regions: DN +20000 in permanent shadow, -20000 not (label)"}[_k[:3]] \
            + "; 240 m, polar stereographic true at the pole, 6420 x 6420, 65 to 90 deg on the axes (label: to 55.2 " \
              "deg at the corners), MEAN EARTH/POLAR AXIS OF DE421"

PAPERS = {
    "glaser2018": {"cited": "Glaeser, P., Oberst, J., Neumann, G.A., Mazarico, E., Speyerer, E.J., Robinson, M.S. (2018), "
                            "Illumination conditions at the lunar poles: Implications for future exploration, Planetary "
                            "and Space Science 162, 170-178, doi:10.1016/j.pss.2017.07.006, Table 1",
                   "url": "https://ntrs.nasa.gov/citations/20170007365",
                   "how": "NASA NTRS record 20170007365, PDF opened on 5 Dec 2026; Table 1 on page 10 of the PDF"},
    "sourcebook": {"cited": "Heiken, G.H., Vaniman, D.T., French, B.M. (eds.) (1991), Lunar Sourcebook: A User's Guide "
                            "to the Moon, Cambridge University Press, chapter 3, appendix A3.1, page 59",
                   "url": "https://www.lpi.usra.edu/publications/books/lunar_sourcebook/pdf/Chapter03.pdf",
                   "quote": "Because of these combined librations, we can see about 60% of the lunar surface from the Earth.",
                   "how": "PDF opened on 5 Dec 2026"},
    "apollo15": {"cited": "Apollo 15 Mission Report, MSC-05161, NASA Manned Spacecraft Center, December 1971, section 7 "
                          "(lunar module performance), page 7-2",
                 "url": "https://ntrs.nasa.gov/citations/19720021182",
                 "quote": "The vehicle contact velocity and attitude data at touchdown show that the landing was very "
                          "stable in spite of the relatively high lunar surface slope at the landing point. [...] The "
                          "vehicle at-rest attitude, as determined from the gimbal angles, was 6.9 degrees pitch up and "
                          "8.6 degrees roll to the left, resulting in a vehicle tilt angle on the lunar surface of "
                          "approximately 11 degrees from the horizontal",
                 "how": "NASA NTRS record 19720021182, PDF opened on 5 Dec 2026 (page 83 of the PDF)"},
    "nssdca": {"cited": "Williams, D.R., Table of Anthropogenic Impacts and Spacecraft on the Moon, NASA Space Science "
                        "Data Coordinated Archive, last updated 13 August 2025",
               "url": "https://nssdc.gsfc.nasa.gov/planetary/lunar/lunar_artifact_impacts.html",
               "how": "HTML fetched on 5 Dec 2026 and read by this script (nothing typed by hand)"},
    "wagner2017": {"cited": "Wagner, R.V., et al. (2017), Coordinates of anthropogenic features on the Moon, Icarus 283, "
                            "92-103 (the table's reference for the rows it marks as imaged by LRO)",
                   "how": "abstract only (NTRS 20160009148, research note 13); its positions enter through the NSSDCA table"},
}
# LROC featured-image pages opened with the browser on 5 Dec 2026 (1360 and 1408: by BACKEND on 4 Dec, sites.json)
LROC = {
    "Chandrayaan 3": {"url": "https://lroc.im-ldi.com/images/1314", "lat": -69.3741, "lon": 32.32, "elevation_m": 532.0,
                      "quote": "The Chandrayaan-3 landing site is located about 600 kilometers from the south pole "
                               "(69.3741 S, 32.32 E, 532 m elevation)", "opened_by": "B-136, 5 Dec 2026"},
    "SLIM": {"url": "https://lroc.im-ldi.com/images/1358", "lat": -13.3160, "lon": 25.2510, "elevation_m": -912.0,
             "quote": "The SLIM lander on the lunar surface (13.3160 S, 25.2510 E, -912 m elevation)",
             "opened_by": "B-136, 5 Dec 2026"},
    "Blue Ghost 1": {"url": "https://lroc.im-ldi.com/images/1407", "lat": 18.5623, "lon": 61.8103, "elevation_m": -3650.0,
                     "quote": "The Blue Ghost lander (18.5623 N, 61.8103 E, -3650 meters elevation) [...] The vehicle is "
                              "right on the rim of that crater.", "opened_by": "B-136, 5 Dec 2026"},
    "Chang'e 6": {"url": "https://lroc.im-ldi.com/images/1374", "lat": -41.6385, "lon": 206.0148, "elevation_m": -5256.0,
                  "quote": "The LROC team computed the landing site coordinates as 41.6385 S, 206.0148 E, at -5256 meters "
                           "elevation relative to the average lunar surface, with an estimated horizontal accuracy of "
                           "plus-or-minus 30 meters.", "opened_by": "B-136, 5 Dec 2026"},
    "Odysseus (IM-1)": {"url": "https://lroc.im-ldi.com/images/1360", "lat": -80.13, "lon": 1.44, "elevation_m": 2579.0,
                        "quote": "Odysseus came to rest at 80.13 S, 1.44 E, 2579 m elevation, within a degraded "
                                 "one-kilometer diameter crater where the local terrain is sloped at a sporty 12 deg",
                        "opened_by": "BACKEND (B-133), 4 Dec 2026, data/site_atlas/sites.json"},
    "Intuitive Machines 2": {"url": "https://lroc.im-ldi.com/images/1408", "lat": -84.7906, "lon": 29.1957,
                             "quote": "ended up on its side within a 20-meter diameter crater (84.7906 S, 29.1957 E)",
                             "opened_by": "BACKEND (B-133), 4 Dec 2026, data/site_atlas/sites.json"},
}
# Glaeser et al. 2018, Table 1 (read from the PDF text by B-136; "This study" rows are surface level, 20 m model,
# 2017-2037; the Mazarico et al. (2011) rows are the positions and values that table quotes from the 240 m maps)
GLASER_T1 = {
    "whipple": {"name": "Whipple rim", "this_study": (89.3766, 126.48, 82.9), "mazarico2011": (89.37, 126.80, 84.6)},
    "hinshelwood": {"name": "Hinshelwood rim", "this_study": (89.6564, 326.44, 72.6), "mazarico2011": (89.65, 326.13, 80.6)},
    "peary": {"name": "Peary rim", "this_study": (89.7260, 123.11, 69.5), "mazarico2011": (89.85, 110.38, 78.1)},
}
# the list ranked in the 40,000 scenarios: fixed here, before any value exists (kind, key)
NAMED = [("nssdca", "Apollo 11 LM descent stage"), ("nssdca", "Apollo 15 LM descent stage"),
         ("nssdca", "Apollo 17 LM descent stage"), ("nssdca", "Chang'e 3"), ("nssdca", "Chang'e 4"),
         ("nssdca", "Chang'e 6"), ("nssdca", "Chandrayaan 3"), ("nssdca", "SLIM"), ("nssdca", "Odysseus (IM-1)"),
         ("nssdca", "Blue Ghost 1"), ("nssdca", "Intuitive Machines 2"), ("e67", "connecting_ridge"), ("e67", "haworth"),
         ("glaser", "whipple"), ("glaser", "hinshelwood")]
HALFSTEP_POINTS = [(la, lo) for la in (0.0, 30.0, -30.0, 60.0, -60.0, 64.5, -64.5) for lo in (0.0, 90.0, 180.0, 270.0)] \
    + [(0.0, lo) for lo in (82.0, 86.0, 94.0, 98.0, 262.0, 266.0, 274.0, 278.0)]

CHECKS = {   # every tolerance is written to the results file by `register`, before any comparison is made
    "earth_ever_visible": {
        "what": "share of the lunar surface from which any part of the Earth's disc is above a smooth horizon at some "
                "hourly step of the cycle, against the published share of the surface that can be seen from the Earth",
        "published": 60.0, "source": "sourcebook", "tolerance": "|ours - 60.0| <= 2.0 points",
        "note": "the task named 'about 59 percent'; the source we could open says 'about 60%'. No citable source for "
                "59 % was opened (four NASA pages and one search were tried on 5 Dec 2026; the search engine refused "
                "the automated browser and was not retried)."},
    "sun_half": {"what": "smooth-Moon long-term sunlight on the 1 deg grid between 60 S and 60 N",
                 "tolerance": "every cell: |sun - 50| <= 1.0 point"},
    "half_step": {"what": "smooth-Moon Sun and Earth shares at the HALFSTEP_POINTS with the time step halved (0.5 h)",
                  "tolerance": "largest |difference| <= 0.05 point"},
    "boundary_65": {"what": "published map minus smooth-Moon value on the web pixels between 65.0 and 65.5 deg, each "
                            "pole, Sun and Earth: the jump at the boundary",
                    "tolerance": "|mean difference| <= 3.0 points for each of the four"},
    "seam_80s": {"what": "flat ground at the 8 deg limit: this global layer minus E67's 80 m layer, means in bins of "
                         "0.5 deg x 15 deg; 'seam' = the 24 bins 80.0 to 80.5 S, 'inside' = all 480 bins 80 to 90 S",
                 "tolerance": "seam: 0 <= mean difference <= 35 points (the coarse model must not look rougher); "
                              "inside: Pearson r of the bin means >= 0.5",
                 "note": "the direction is expected: a 948 m baseline understates slope"},
    "pins": {"what": "six landings: (a) the position on the LROC page against the NSSDCA table; (b) the web pixel "
                     "that holds the pin; (c) the global model's height at the pin against the elevation on the LROC "
                     "page (five have one)",
             "tolerance": "(a) <= 0.001 deg in latitude and in longitude (the table's stated precision); (b) the pixel "
                          "centre within 0.0625 deg of the pin in latitude and longitude; (c) |difference| <= 100 m"},
    "skyline_five": {"what": "the 240 m polar maps at E67's five south-pole points against BACKEND's own skyline counts "
                             "there (any part of the disc, 2.5 m above the ground, 12 lunar months from 14 Nov 2026)",
                     "tolerance": "|map - count| <= 10 points, Sun and Earth, at each point",
                     "note": "set after reading BACKEND's cut-1 report, which set the same counts beside the 120 m "
                             "maps and saw up to 14 points on a crest; a failure on crest points is expected"},
    "north_points": {"what": "the north Sun map near the three positions Glaeser et al. (2018, Table 1) quote from "
                             "Mazarico et al. (2011): the largest map value within 1 km against the quoted value",
                     "tolerance": "|map maximum - quoted| <= 5.0 points at each of the three",
                     "note": "also tests the orientation of the north map"},
    "apollo15": {"what": "the global model's slope at the Apollo 15 pin against the lunar module's published tilt "
                         "(about 11 deg)", "source": "apollo15",
                 "tolerance": "ours <= 11 deg (the 948 m baseline cannot show the small crater the pad stood in); the "
                              "value is reported, not tuned"},
    "registration": {"what": "heights: the global model against the 80 m polar models on the two cap grids (800 m "
                             "block means)", "tolerance": "Pearson r >= 0.99 for each cap"},
    "raster_vs_place": {"what": "flat ground on the web layer against the per-place routine at 40 random web pixels",
                        "tolerance": "largest |difference| <= 1e-6 point"},
}

DEFS = {
    "grid": "equirectangular, 0.125 deg (2880 x 1440): web pixel (col, row) centre at lon = (col + 0.5) * 0.125 deg "
            "east, lat = 90 - (row + 0.5) * 0.125 deg; 8 x 8 pixels of LDEM_64 (64 pixels per degree, 473.802 m per "
            "pixel at the equator)",
    "slope": "from LDEM_64 on the sphere by central differences: north-south over two rows (947.6 m), east-west over "
             "2k columns with k = round(1 / cos(lat)) capped at a quarter turn (baseline between 0.67 and 1.33 times "
             "947.6 m), chord length 2 R cos(lat) sin(k dlon); across the pole the neighbour is the first row 180 deg "
             "away; stored to 0.01 deg. Understated against the 80 m polar map.",
    "flat": "share (%) of LDEM_64 pixels whose centre lies within 1,000 m (great circle) of the point with slope below "
            "the limit (5, 8, 10 or 15 deg; default 8). Near the equator the disc holds about 14 pixels, so the share "
            "moves in steps of about 7 points; flat_5km is the same within 5,000 m (about 350 pixels).",
    "sun": "at and poleward of 65 deg: AVGVISIB_65[N|S]_240M_201608 (Mazarico et al. 2011), % of hourly steps over "
           "18.6 years with any part of the solar disc visible, terrain included; elsewhere 'smooth Moon': % of hourly "
           "steps from 2026-01-01 00:00 UTC over 18.6 Julian years (6793.65 d) with any part of the disc above the "
           "horizon of a smooth 1737.4 km sphere at surface level (SPICE, DE440, MOON_ME, LT+S; Sun radius from "
           "pck00011.tpc), on a 1 deg grid, bilinear in between; no terrain",
    "earth": "the same for the Earth's disc (equatorial radius from pck00011.tpc), seen from the surface point",
    "ice": "100 where a mapped permanently shadowed region of at least 1.0 km2 (4-connected pixels of "
           "LPSR_65[N|S]_240M_201608; pixel area corrected for the map scale) lies within 10 km (great circle to its "
           "nearest pixel centre), falling linearly to 0 at 100 km. Assumed shape and assumed minimum area. Weight 0 "
           "by default. It says a cold trap is near, not that ice is there.",
    "score": "S = (w1 flat + w2 sun + w3 earth + w4 ice) / (w1 + w2 + w3 + w4); default weights 4 : 3 : 3 : 0; 0 to 100",
    "robustness": "10,000 weightings drawn uniformly on the simplex (Dirichlet(1, 1, 1), numpy default_rng(68)) x "
                  "slope limits 5, 8, 10, 15 deg = 40,000 scenarios for the named list; rank_probability[k] = share "
                  "of scenarios with rank k + 1 (ties: the earlier name in the list keeps the better rank). Second "
                  "table: four weights, Dirichlet(1, 1, 1, 1), the fourth on ice, same seed.",
    "places_flat": "every place, polar or not, takes flat ground from the global model so that places are compared "
                   "on one baseline; where E67 has the 80 m value it is given beside it (e67)",
}

PAGE_NOTE = ("With the default weights (flat ground 4, sunlight 3, Earth in view 3) the highest scores on the whole Moon "
             "are flat plains on the near side, not the poles. That is what these three criteria reward: a near-side "
             "plain is flat, sees the Earth all the time, and has the Sun up half the time like everywhere else away "
             "from the poles. The three criteria do not contain the reasons NASA goes to the south pole: ice that may "
             "lie in craters the Sun never reaches, and rims that are lit most of the year. Turn on 'ice nearby', or "
             "look at the sunlight layer near the poles, to see why the poles matter anyway. Nothing was tuned to make "
             "the poles win.")


# ------------------------------------------------------------------------------------------------ machine
class _MEMSTAT(ctypes.Structure):
    _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong), ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong), ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong), ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong), ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]


class _PMC(ctypes.Structure):
    _fields_ = [("cb", ctypes.c_ulong), ("PageFaultCount", ctypes.c_ulong), ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t), ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t), ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t), ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t)]


def free_gb() -> float:
    try:
        m = _MEMSTAT()
        m.dwLength = ctypes.sizeof(_MEMSTAT)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        return m.ullAvailPhys / 2 ** 30
    except Exception:
        return float("nan")


def peak_mb() -> float:
    try:
        k32, psapi = ctypes.windll.kernel32, ctypes.windll.psapi
        k32.GetCurrentProcess.restype = ctypes.c_void_p
        psapi.GetProcessMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.POINTER(_PMC), ctypes.c_ulong]
        c = _PMC()
        c.cb = ctypes.sizeof(_PMC)
        psapi.GetProcessMemoryInfo(k32.GetCurrentProcess(), ctypes.byref(c), c.cb)
        return round(c.PeakWorkingSetSize / 2 ** 20, 1)
    except Exception:
        try:
            import resource
            return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)
        except Exception:
            return float("nan")


def need_memory(gb: float = 0.8, wait_s: float = 240.0):
    t = time.time()
    g = free_gb()
    while g < gb and time.time() - t < wait_s:
        time.sleep(5.0)
        g = free_gb()
    if g < gb:
        raise SystemExit(f"{g:.2f} GB free, under {gb} GB: not started")


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _dump(path: str, obj, indent=1):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=indent, ensure_ascii=False)


def _load(path: str):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _stage(name: str, t0: float, **extra):
    p = os.path.join(CACHE, "stages.json")
    d = _load(p) if os.path.isfile(p) else {}
    d[name] = {"seconds": round(time.time() - t0, 1), "peak_mb": peak_mb(), "at": time.strftime("%Y-%m-%d %H:%M:%S"),
               "script_sha256": sha256(os.path.abspath(__file__))[:16], **extra}
    _dump(p, d)
    return d[name]


# ------------------------------------------------------------------------------------------------ geometry
def unit(lat_deg, lon_deg) -> np.ndarray:
    la, lo = np.radians(np.asarray(lat_deg, float)), np.radians(np.asarray(lon_deg, float))
    return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], axis=-1)


def gc_dist_m(lat1, lon1, lat2, lon2, R: float = R_M):
    """Great-circle distance (haversine)."""
    p1, p2 = np.radians(lat1), np.radians(lat2)
    a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(np.radians(np.asarray(lon2) - lon1) / 2) ** 2
    return 2.0 * R * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))


def row_lat(r, nrow: int = NROW):
    """Latitude (deg) of the centre of row r of a pixel-registered global grid whose first row is at the north."""
    return 90.0 - (np.asarray(r, float) + 0.5) * 180.0 / nrow


def kstep(lat_deg, ncol: int) -> np.ndarray:
    """East-west step (columns) that keeps the east-west baseline near the north-south one."""
    c = np.cos(np.radians(np.asarray(lat_deg, float)))
    return np.clip(np.rint(1.0 / np.maximum(c, 1e-12)), 1, ncol // 4).astype(np.int64)


def slope_rows(z: np.ndarray, zn: np.ndarray, zs: np.ndarray, lat_deg: np.ndarray, R: float = R_M,
               dlat_deg: Optional[float] = None) -> np.ndarray:
    """Slope (deg) of rows z (n, ncol; columns span 360 deg, wrap) on a sphere. zn / zs: the rows one step north /
    south of each row (same shape; across a pole pass the first row rolled by half a turn). lat_deg: (n,)."""
    n, ncol = z.shape
    dlon = 2.0 * math.pi / ncol
    dlat = dlon if dlat_deg is None else math.radians(dlat_deg)
    gy = (zn.astype(np.float32) - zs.astype(np.float32)) / np.float32(2.0 * R * dlat)
    gx = np.empty((n, ncol), dtype=np.float32)
    ks = kstep(lat_deg, ncol)
    coslat = np.cos(np.radians(np.asarray(lat_deg, float)))
    for k in np.unique(ks):
        rows = np.nonzero(ks == k)[0]
        zz = z[rows].astype(np.float32)
        chord = 2.0 * R * coslat[rows] * math.sin(k * dlon)
        gx[rows] = (np.roll(zz, -int(k), axis=1) - np.roll(zz, int(k), axis=1)) / chord[:, None].astype(np.float32)
    return np.degrees(np.arctan(np.hypot(gx, gy)))


def halfwidth_px(lat0_deg: float, lat_rows_deg, radius_m: float, ncol: int, R: float = R_M) -> np.ndarray:
    """Half-width, in pixels of longitude, of the disc of radius_m about a point at lat0 on each row:
    np.inf = the whole row lies inside, -1 = none of it."""
    p0, p = math.radians(lat0_deg), np.radians(np.asarray(lat_rows_deg, float))
    den = math.cos(p0) * np.cos(p)
    T = (math.cos(radius_m / R) - math.sin(p0) * np.sin(p)) / np.maximum(den, 1e-300)
    w = np.arccos(np.clip(T, -1.0, 1.0)) / (2.0 * math.pi / ncol)
    return np.where(T >= 1.0, -1.0, np.where(T <= -1.0, np.inf, w))


def disc_spans(lat0: float, lon0: float, radius_m: float, nrow: int = NROW, ncol: int = NCOL, R: float = R_M):
    """Pixels of a pixel-registered global grid whose centres lie within radius_m of (lat0, lon0 east):
    [(row, first column (may be negative or beyond ncol: wrap), count)]."""
    px_deg = 180.0 / nrow
    fr = (90.0 - lat0) / px_deg - 0.5
    m = radius_m / (R * math.radians(px_deg))
    r_lo, r_hi = max(int(math.floor(fr - m)) - 1, 0), min(int(math.ceil(fr + m)) + 1, nrow - 1)
    rows = np.arange(r_lo, r_hi + 1)
    w = halfwidth_px(lat0, row_lat(rows, nrow), radius_m, ncol, R)
    c0 = (lon0 % 360.0) / (360.0 / ncol)
    out = []
    for r, wi in zip(rows, w):
        if wi < 0:
            continue
        if not np.isfinite(wi):
            out.append((int(r), 0, ncol))
            continue
        lo, hi = int(math.ceil(c0 - wi - 0.5)), int(math.floor(c0 + wi - 0.5))
        if hi >= lo:
            out.append((int(r), lo, min(hi - lo + 1, ncol)))
    return out


def disc_values(arr, lat0: float, lon0: float, radius_m: float, R: float = R_M) -> np.ndarray:
    nrow, ncol = arr.shape
    parts = [np.asarray(arr[r, np.arange(lo, lo + n) % ncol]) for r, lo, n in disc_spans(lat0, lon0, radius_m, nrow, ncol, R)]
    return np.concatenate(parts) if parts else np.zeros(0, dtype=arr.dtype)


def flat_share(values_deg: np.ndarray, limits: Sequence[float] = LIMITS) -> Dict[str, float]:
    """Share (%) of slope values strictly below each limit."""
    v = np.asarray(values_deg, float)
    return {f"{L:g}": (float(100.0 * (v < L).mean()) if v.size else float("nan")) for L in limits}


def stereo_xy(lat, lon, pole: int, R: float = R_M):
    """Polar stereographic map metres, true at the pole. pole = -1: south (x = rho sin lon, y = rho cos lon);
    pole = +1: north (x = rho sin lon, y = -rho cos lon). lon east."""
    rho = 2.0 * R * np.tan(np.radians(90.0 - pole * np.asarray(lat, float)) / 2.0)
    lo = np.radians(np.asarray(lon, float))
    return rho * np.sin(lo), -pole * rho * np.cos(lo)


def stereo_latlon(x, y, pole: int, R: float = R_M):
    rho = np.hypot(x, y)
    lat = pole * (90.0 - np.degrees(2.0 * np.arctan(rho / (2.0 * R))))
    return lat, np.degrees(np.arctan2(x, -pole * np.asarray(y, float))) % 360.0


def map_bilinear(m, x, y, px_m: float, offset_px: float) -> np.ndarray:
    """A polar map (rows down, pixel (i, j) centre at x = (i - offset) * px, y = (offset - j) * px), bilinear."""
    u = np.asarray(x, float) / px_m + offset_px
    v = offset_px - np.asarray(y, float) / px_m
    ny, nx = m.shape
    i0 = np.clip(np.floor(u).astype(np.int64), 0, nx - 2)
    j0 = np.clip(np.floor(v).astype(np.int64), 0, ny - 2)
    fu, fv = np.clip(u - i0, 0.0, 1.0), np.clip(v - j0, 0.0, 1.0)
    a = (m[j0, i0] * (1 - fu) + m[j0, i0 + 1] * fu) * (1 - fv) + (m[j0 + 1, i0] * (1 - fu) + m[j0 + 1, i0 + 1] * fu) * fv
    return a


def grid_bilinear(g: np.ndarray, lat, lon) -> np.ndarray:
    """A pixel-registered global grid (first row north, first column at 0 E), bilinear; wraps in longitude and is
    held constant beyond the last row centres."""
    nrow, ncol = g.shape
    v = np.clip((90.0 - np.asarray(lat, float)) * nrow / 180.0 - 0.5, 0.0, nrow - 1.0)
    u = (np.asarray(lon, float) % 360.0) * ncol / 360.0 - 0.5
    j0 = np.clip(np.floor(v).astype(np.int64), 0, nrow - 2)
    i0 = np.floor(u).astype(np.int64)
    fv, fu = v - j0, u - i0
    a, b = i0 % ncol, (i0 + 1) % ncol
    return (g[j0, a] * (1 - fu) + g[j0, b] * fu) * (1 - fv) + (g[j0 + 1, a] * (1 - fu) + g[j0 + 1, b] * fu) * fv


# ------------------------------------------------------------------------------------------------ criteria
def visible_any_part(n_unit: np.ndarray, body_km: np.ndarray, r_moon_km: float, r_body_km: float) -> np.ndarray:
    """(points, epochs) bool: some part of a spherical body's disc is above the horizon of a smooth sphere at
    surface level. n_unit: (P, 3) outward normals; body_km: (E, 3) body centres from the Moon's centre, same frame.
    The body (radius r_body) reaches above the tangent plane when n . B - r_moon > -r_body."""
    return (np.asarray(n_unit, np.float64) @ np.asarray(body_km, np.float64).T) > (r_moon_km - r_body_km)


def smooth_counts(n_unit: np.ndarray, body_km: np.ndarray, r_moon_km: float, r_body_km: float, chunk: int = 256):
    """Counts of visible epochs per point, and the largest and smallest n . B (km), in chunks of epochs."""
    N = np.ascontiguousarray(n_unit, dtype=np.float32)
    P = N.shape[0]
    cnt = np.zeros(P, dtype=np.int64)
    hi = np.full(P, -np.inf, dtype=np.float32)
    lo = np.full(P, np.inf, dtype=np.float32)
    thr = np.float32(r_moon_km - r_body_km)
    for a in range(0, body_km.shape[0], chunk):
        d = N @ np.ascontiguousarray(body_km[a:a + chunk].T, dtype=np.float32)
        cnt += (d > thr).sum(axis=1)
        np.maximum(hi, d.max(axis=1), out=hi)
        np.minimum(lo, d.min(axis=1), out=lo)
    return cnt, hi, lo


def ice_value(d_km):
    """100 within ICE_NEAR_KM of a counted permanently shadowed region, linear to 0 at ICE_FAR_KM."""
    d = np.asarray(d_km, float)
    return 100.0 * np.clip((ICE_FAR_KM - d) / (ICE_FAR_KM - ICE_NEAR_KM), 0.0, 1.0)


def score(c1, c2, c3, w: Sequence[float] = WEIGHTS, c4=0.0):
    w = list(w) + [0.0] * (4 - len(w))
    return (w[0] * c1 + w[1] * c2 + w[2] * c3 + w[3] * c4) / (w[0] + w[1] + w[2] + w[3])


def rank_table(names: List[str], c1_by_limit: Dict[str, List[float]], c2: List[float], c3: List[float],
               c4: Optional[List[float]] = None, seed: int = SEED, n_weights: int = N_WEIGHTS) -> Dict:
    """n_weights weightings uniform on the simplex x the slope limits; per name the probability of each rank.
    Three weights (Dirichlet(1, 1, 1)) or, with c4, four (Dirichlet(1, 1, 1, 1))."""
    rng = np.random.default_rng(seed)
    W = rng.dirichlet([1.0] * (4 if c4 is not None else 3), n_weights)
    n = len(names)
    counts = np.zeros((n, n), dtype=np.int64)
    by_limit = {}
    for L in c1_by_limit:
        C = np.array([c1_by_limit[L], c2, c3] + ([c4] if c4 is not None else []), float)
        S = W @ C
        order = np.argsort(-S, axis=1, kind="stable")
        ranks = np.empty_like(order)
        ranks[np.arange(n_weights)[:, None], order] = np.arange(n)[None, :]
        cl = np.stack([np.bincount(ranks[:, i], minlength=n) for i in range(n)])
        counts += cl
        by_limit[L] = {names[i]: round(float(cl[i, 0]) / n_weights, 4) for i in range(n)}
    tot = n_weights * len(c1_by_limit)
    cum = np.cumsum(counts, axis=1)
    return {"scenarios": int(tot), "weightings": n_weights, "limits_deg": [float(k) for k in c1_by_limit], "seed": seed,
            "weights": "Dirichlet(1, 1, 1, 1): flat, sun, earth, ice" if c4 is not None else "Dirichlet(1, 1, 1): flat, sun, earth",
            "rank_probability": {names[i]: [round(float(counts[i, k]) / tot, 4) for k in range(n)] for i in range(n)},
            "first_by_limit": by_limit,
            "median_rank": {names[i]: int(np.searchsorted(cum[i], tot / 2.0) + 1) for i in range(n)},
            "best_rank": {names[i]: int(np.min(np.nonzero(counts[i])[0])) + 1 for i in range(n)},
            "worst_rank": {names[i]: int(np.max(np.nonzero(counts[i])[0])) + 1 for i in range(n)}}


# ------------------------------------------------------------------------------------------------ the NSSDCA table
class _Table(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows, self.row, self.cell, self.attrs = [], None, None, {}

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.row, self.attrs = [], dict(attrs)
        elif tag in ("td", "th") and self.row is not None:
            self.cell = []

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None and self.row is not None:
            self.row.append(" ".join("".join(self.cell).split()))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.rows.append((self.attrs.get("bgcolor"), self.row))
            self.row = None

    def handle_data(self, d):
        if self.cell is not None:
            self.cell.append(d)


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def parse_nssdca(html_text: str) -> Dict:
    """Rows of the NSSDCA table that carry coordinates: name, type, date, lat, lon east, note letter, imaged by LRO."""
    p = _Table()
    p.feed(html_text)
    notes = {}
    plain = re.sub(r"<[^>]*>", " ", html_text)
    for m in re.finditer(r"(?m)^\s*([a-z]{1,2}\d?)\s+-\s+(.+?)\s*$", plain):
        notes.setdefault(m.group(1), " ".join(m.group(2).split()))
    upd = re.search(r"Last Updated:\s*([0-9]+ [A-Za-z]+ [0-9]{4})", plain)
    rows, left_out = [], []
    for bg, r in p.rows:
        if len(r) < 6 or r[0] == "Spacecraft":
            continue
        name = r[0].replace("booster3rd", "booster 3rd")
        m = re.fullmatch(r"\s*(-?[0-9.]+),\s*(-?[0-9.]+)\s*", r[4])
        if not m:
            left_out.append({"name": name, "type": r[1], "date": r[2], "position": r[4]})
            continue
        y = re.search(r"(19|20)\d\d", r[2])
        rows.append({"name": name, "type": r[1], "date": r[2], "year": int(y.group(0)) if y else None,
                     "lat": float(m.group(1)), "lon": float(m.group(2)) % 360.0, "position_as_printed": r[3],
                     "note": r[5], "note_text": notes.get(r[5]), "imaged_by_lro": (bg or "").upper() == "#5EFE31"})
    return {"rows": rows, "left_out": left_out, "last_updated": upd.group(1) if upd else None, "notes": notes}


def plain_what(name: str, typ: str, date: str) -> str:
    """One plain sentence from the table's own fields."""
    t = typ.lower()
    if t.startswith("crewed"):
        return f"{name}: astronauts landed here on {date}."
    if t.startswith("soft"):
        return f"{name}: a robot spacecraft that landed gently here on {date}."
    if t.startswith("lander"):
        return f"{name}: a robot lander that came down here on {date}."
    if t.startswith("rover"):
        return f"{name}: a rover that arrived on the Moon on {date}."
    return f"{name}: a spacecraft that hit the Moon here on {date}."


# ------------------------------------------------------------------------------------------------ register
def code_stamp() -> Dict:
    import subprocess
    try:
        head = subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True, text=True, timeout=20).stdout.strip()
    except Exception:
        head = None
    return {"file": "tools/site_atlas/global_atlas.py", "sha256": sha256(os.path.abspath(__file__)), "git_head": head}


def step_register(log=print) -> Dict:
    """Write the definitions, the named list and every tolerance to the results file. Refuses to run twice."""
    if os.path.isfile(RESULTS):
        raise SystemExit("results/E68_global_atlas.json exists: the registration is not rewritten")
    reg = {"task": "B-136 / E68: the site atlas for the entire Moon", "prereg": "paper/atc/PREREG7.md section 11",
           "registered_at": time.strftime("%Y-%m-%d %H:%M:%S"),
           "registered_before": "any whole-Moon number: no step of this script other than `register` had been run",
           "code_at_registration": code_stamp(), "definitions": DEFS,
           "constants": {"limits_deg": list(LIMITS), "default_limit_deg": DEFAULT_LIMIT, "default_weights": [4, 3, 3, 0],
                         "cycle_start_utc": CYCLE_START, "cycle_years": CYCLE_YEARS, "step_h": STEP_H,
                         "smooth_grid_deg": SKY_DEG, "published_maps_from_deg": POLAR_LAT,
                         "ice_km": [ICE_NEAR_KM, ICE_FAR_KM], "ice_min_region_km2": ICE_MIN_KM2,
                         "seed": SEED, "weightings": N_WEIGHTS},
           "named_list": [{"kind": k, "key": v} for k, v in NAMED],
           "named_list_note": "nssdca: the row of that name in the NSSDCA table; e67: the point of that id in "
                              "data/site_atlas/sites.json; glaser: the 'This study' position of Glaeser et al. 2018, "
                              "Table 1",
           "half_step_points": HALFSTEP_POINTS, "checks": CHECKS, "page_note": PAGE_NOTE, "papers": PAPERS}
    _dump(RESULTS, {"registered": reg, "status": "registered; no result yet"})
    _dump(os.path.join(CACHE, "registered.json"), reg)
    log(f"registered {len(NAMED)} named places and {len(CHECKS)} checks at {reg['registered_at']}")
    return reg


# ------------------------------------------------------------------------------------------------ slope
class Rows:
    """Blocks of rows of a raw global grid, read from the file on demand (a whole-file memory map would leave every
    page it touched in the working set; this keeps one latitude band in memory at a time)."""

    def __init__(self, path: str, dtype, nrow: int = NROW, ncol: int = NCOL):
        self.f, self.dt, self.shape = open(path, "rb"), np.dtype(dtype), (nrow, ncol)

    def __getitem__(self, key):
        if not isinstance(key, slice):
            raise TypeError("Rows is read by row slices")
        a, b, _ = key.indices(self.shape[0])
        self.f.seek(a * self.shape[1] * self.dt.itemsize)
        return np.fromfile(self.f, dtype=self.dt, count=(b - a) * self.shape[1]).reshape(b - a, self.shape[1])


def step_slope(log=print) -> Dict:
    need_memory()
    t0 = time.time()
    z = Rows(LDEM, "<i2")
    out = open(SLOPE_U16 + ".part", "wb")
    zmin, zmax = np.inf, -np.inf
    hmean = np.zeros((WEB_H, WEB_W), dtype=np.float32)
    smean = np.zeros((WEB_H, WEB_W), dtype=np.float32)
    band = 256
    hist = np.zeros(9001, dtype=np.int64)
    area = np.zeros(9001, dtype=np.float64)
    for r0 in range(0, NROW, band):
        r1 = min(r0 + band, NROW)
        zc = z[r0:r1].astype(np.float32) * DEM_SCALE
        zn = np.empty_like(zc)
        zs = np.empty_like(zc)
        zn[1:], zs[:-1] = zc[:-1], zc[1:]
        zn[0] = np.roll(zc[0], NCOL // 2) if r0 == 0 else z[r0 - 1:r0][0].astype(np.float32) * DEM_SCALE
        zs[-1] = np.roll(zc[-1], NCOL // 2) if r1 == NROW else z[r1:r1 + 1][0].astype(np.float32) * DEM_SCALE
        zmin, zmax = min(zmin, float(zc.min())), max(zmax, float(zc.max()))
        lat = row_lat(np.arange(r0, r1))
        s = slope_rows(zc, zn, zs, lat)
        c = np.clip(np.rint(s * 100.0), 0, 9000).astype(np.uint16)
        out.write(c.tobytes())
        for i in range(r1 - r0):
            b = np.bincount(c[i], minlength=9001)
            hist += b
            area += b * math.cos(math.radians(lat[i]))
        hmean[r0 // WEB_F:r1 // WEB_F] = zc.reshape((r1 - r0) // WEB_F, WEB_F, WEB_W, WEB_F).mean(axis=(1, 3))
        smean[r0 // WEB_F:r1 // WEB_F] = (c.astype(np.float32) / 100.0).reshape((r1 - r0) // WEB_F, WEB_F, WEB_W, WEB_F).mean(axis=(1, 3))
        del zc, zn, zs, s, c
    out.close()
    os.replace(SLOPE_U16 + ".part", SLOPE_U16)
    cum = np.cumsum(area) / area.sum()
    q = {f"p{int(p * 100)}": round(float(np.searchsorted(cum, p)) / 100.0, 2) for p in (0.1, 0.25, 0.5, 0.75, 0.9, 0.99)}
    below = {f"{L:g}": round(float(100.0 * area[:int(L * 100)].sum() / area.sum()), 2) for L in LIMITS}
    np.savez_compressed(os.path.join(CACHE, "web_base.npz"), height=hmean, slope_mean=smean)
    meta = {"slope_area_weighted_deg": q, "surface_share_below_limit_pct": below,
            "height_min_max_m": [zmin, zmax], **_stage("slope", t0)}
    _dump(os.path.join(CACHE, "slope.json"), meta)
    log(f"slope: {NCOL} x {NROW}; area-weighted quantiles {q}; surface below limits {below} %; "
        f"{meta['seconds']} s, peak {meta['peak_mb']} MB")
    return meta


# ------------------------------------------------------------------------------------------------ flat on the web grid
def web_lat(i=None):
    return 90.0 - (np.arange(WEB_H) if i is None else np.asarray(i, float)) * 180.0 / WEB_H - 90.0 / WEB_H


def web_lon(j=None):
    return ((np.arange(WEB_W) if j is None else np.asarray(j, float)) + 0.5) * 360.0 / WEB_W


def flat_web_row(slope_c, i: int, radii=R_FLAT, limits=LIMITS):
    """Flat shares at every web pixel centre of web row i: {radius: (counts below each limit (L, W), pixels (W,))}."""
    lat0 = float(web_lat(i))
    m = int(math.ceil(max(radii) / (R_M * math.radians(180.0 / NROW)))) + 1
    r_lo, r_hi = max(WEB_F * i + WEB_F // 2 - m, 0), min(WEB_F * i + WEB_F // 2 - 1 + m, NROW - 1)
    rows = np.arange(r_lo, r_hi + 1)
    S = np.asarray(slope_c[r_lo:r_hi + 1])
    c0 = np.arange(WEB_W, dtype=np.int64) * WEB_F + WEB_F // 2          # centre longitude in pixel-edge units
    C = []
    for L in limits:
        cs = np.zeros((rows.size, 3 * NCOL + 1), dtype=np.int32)
        np.cumsum(np.tile(S < int(round(L * 100)), (1, 3)), axis=1, out=cs[:, 1:])
        C.append(cs)
    out = {}
    for rad in radii:
        w = halfwidth_px(lat0, row_lat(rows), rad, NCOL)
        cnt = np.zeros((len(limits), WEB_W), dtype=np.int64)
        npx = np.zeros(WEB_W, dtype=np.int64)
        for k in range(rows.size):
            if w[k] < 0:
                continue
            n = NCOL // 2 if not np.isfinite(w[k]) else min(int(math.floor(w[k] + 0.5)), NCOL // 2)
            if n == 0:
                continue
            a, b = c0 - n + NCOL, c0 + n + NCOL
            npx += 2 * n
            for li in range(len(limits)):
                cnt[li] += C[li][k, b] - C[li][k, a]
        out[rad] = (cnt, npx)
    return out


def step_flat(log=print) -> Dict:
    need_memory()
    t0 = time.time()
    slope_c = Rows(SLOPE_U16, np.uint16)
    lay = {f"flat{int(r / 1000)}km_{L:g}": np.zeros((WEB_H, WEB_W), dtype=np.float32) for r in R_FLAT for L in LIMITS}
    npx = {r: np.zeros((WEB_H, WEB_W), dtype=np.int32) for r in R_FLAT}
    for i in range(WEB_H):
        res = flat_web_row(slope_c, i)
        for r in R_FLAT:
            cnt, n = res[r]
            npx[r][i] = n
            for li, L in enumerate(LIMITS):
                lay[f"flat{int(r / 1000)}km_{L:g}"][i] = 100.0 * cnt[li] / np.maximum(n, 1)
    np.savez_compressed(os.path.join(CACHE, "flat_web.npz"), npx1=npx[R_FLAT[0]], npx5=npx[R_FLAT[1]], **lay)
    w = np.cos(np.radians(web_lat()))[:, None] * np.ones((1, WEB_W))
    mean = {k: round(float((v * w).sum() / w.sum()), 2) for k, v in lay.items()}
    eq = int(npx[R_FLAT[0]][WEB_H // 2, 0])
    meta = {"area_weighted_mean_pct": mean, "pixels_in_1km_disc": {"equator": eq, "lat_60": int(npx[R_FLAT[0]][WEB_H // 6, 0]),
            "lat_85": int(npx[R_FLAT[0]][WEB_H // 36, 0])}, "pixels_in_5km_disc_equator": int(npx[R_FLAT[1]][WEB_H // 2, 0]),
            **_stage("flat", t0)}
    _dump(os.path.join(CACHE, "flat.json"), meta)
    log(f"flat: means {mean}; {eq} pixels in the 1 km disc at the equator; {meta['seconds']} s, peak {meta['peak_mb']} MB")
    return meta


# ------------------------------------------------------------------------------------------------ sky (smooth Moon)
def furnsh():
    import spiceypy as sp
    sp.kclear()
    for k in KERNELS:
        sp.furnsh(os.path.join(KDIR, k))
    return sp


def ephemeris(step_h: float = STEP_H, log=print) -> Dict:
    """Sun and Earth centres from the Moon's centre, MOON_ME, LT+S, km, every step_h over the cycle."""
    p = os.path.join(CACHE, f"ephem_{step_h:g}h.npz")
    if os.path.isfile(p):
        d = np.load(p)
        return {k: d[k] for k in d.files}
    sp = furnsh()
    n = int(math.floor(CYCLE_YEARS * 365.25 * 24.0 / step_h)) + 1
    et0 = sp.str2et(CYCLE_START + " UTC")
    ets = et0 + 3600.0 * step_h * np.arange(n)
    S = np.empty((n, 3))
    E = np.empty((n, 3))
    for i, et in enumerate(ets):
        S[i] = sp.spkpos("SUN", float(et), "MOON_ME", "LT+S", "MOON")[0]
        E[i] = sp.spkpos("EARTH", float(et), "MOON_ME", "LT+S", "MOON")[0]
    radii = np.array([sp.bodvrd("MOON", "RADII", 3)[1][0], sp.bodvrd("SUN", "RADII", 3)[1][0], sp.bodvrd("EARTH", "RADII", 3)[1][0]])
    end = sp.et2utc(float(ets[-1]), "ISOC", 0)
    sp.kclear()
    np.savez(p, et=ets, sun=S, earth=E, radii_km=radii, end_utc=np.array(end))
    log(f"ephemeris: {n} epochs of {step_h:g} h from {CYCLE_START} to {end} UTC")
    d = np.load(p)
    return {k: d[k] for k in d.files}


def step_sky(log=print) -> Dict:
    need_memory()
    t0 = time.time()
    ep = ephemeris(STEP_H, log)
    r_moon, r_sun, r_earth = (float(x) for x in ep["radii_km"])
    assert abs(r_moon - R_M / 1000.0) < 1e-6, r_moon
    nla, nlo = int(round(180 / SKY_DEG)), int(round(360 / SKY_DEG))
    la = 90.0 - (np.arange(nla) + 0.5) * SKY_DEG
    lo = (np.arange(nlo) + 0.5) * SKY_DEG
    LA, LO = np.meshgrid(la, lo, indexing="ij")
    N = unit(LA.ravel(), LO.ravel())
    n = ep["sun"].shape[0]
    cs, _, _ = smooth_counts(N, ep["sun"], r_moon, r_sun)
    ce, hi, lo_ = smooth_counts(N, ep["earth"], r_moon, r_earth)
    sun = (100.0 * cs / n).reshape(nla, nlo)
    earth = (100.0 * ce / n).reshape(nla, nlo)
    emax = hi.reshape(nla, nlo).astype(np.float64)
    emin = lo_.reshape(nla, nlo).astype(np.float64)
    # the share of the surface from which the Earth is ever / always / never in view: the largest and smallest
    # n . E over the cycle are smooth fields; refine to 0.1 deg and weigh by area
    fla = 90.0 - (np.arange(1800) + 0.5) * 0.1
    flo = (np.arange(3600) + 0.5) * 0.1
    acc = np.zeros(5)
    for a in range(0, 1800, 100):                               # latitude blocks keep the working set small
        FLA, FLO = np.meshgrid(fla[a:a + 100], flo, indexing="ij")
        w = np.cos(np.radians(FLA))
        fmax, fmin = grid_bilinear(emax, FLA, FLO), grid_bilinear(emin, FLA, FLO)
        acc += [w.sum(), (w * (fmax > r_moon - r_earth)).sum(), (w * (fmin > r_moon - r_earth)).sum(),
                (w * (fmax > r_moon)).sum(), (w * (fmin > r_moon)).sum()]
    shares = {"ever_any_part_pct": float(100.0 * acc[1] / acc[0]), "always_any_part_pct": float(100.0 * acc[2] / acc[0]),
              "ever_centre_pct": float(100.0 * acc[3] / acc[0]), "always_centre_pct": float(100.0 * acc[4] / acc[0]),
              "ever_any_part_on_1deg_cells_pct": float(100.0 * (np.cos(np.radians(LA)) * (emax > r_moon - r_earth)).sum()
                                                       / np.cos(np.radians(LA)).sum())}
    shares["never_pct"] = 100.0 - shares["ever_any_part_pct"]
    # the time step halved, at the registered sample of points
    ep2 = ephemeris(STEP_H / 2.0, log)
    hp = np.array(HALFSTEP_POINTS, float)
    Nh = unit(hp[:, 0], hp[:, 1])
    rows = []
    for (b, rb) in (("sun", r_sun), ("earth", r_earth)):
        a1 = 100.0 * smooth_counts(Nh, ep[b], r_moon, rb)[0] / ep[b].shape[0]
        a2 = 100.0 * smooth_counts(Nh, ep2[b], r_moon, rb)[0] / ep2[b].shape[0]
        rows.append((b, a1, a2))
    half = {"points": HALFSTEP_POINTS, "step_h": [STEP_H, STEP_H / 2.0],
            "sun_pct": [[round(float(x), 4) for x in rows[0][1]], [round(float(x), 4) for x in rows[0][2]]],
            "earth_pct": [[round(float(x), 4) for x in rows[1][1]], [round(float(x), 4) for x in rows[1][2]]],
            "max_abs_diff_sun": float(np.abs(rows[0][1] - rows[0][2]).max()),
            "max_abs_diff_earth": float(np.abs(rows[1][1] - rows[1][2]).max())}
    band = np.abs(la) < 60.0
    sub = np.linalg.norm(ep["earth"], axis=1)
    e_lat = np.degrees(np.arcsin(ep["earth"][:, 2] / sub))
    e_lon = np.degrees(np.arctan2(ep["earth"][:, 1], ep["earth"][:, 0]))
    s_lat = np.degrees(np.arcsin(ep["sun"][:, 2] / np.linalg.norm(ep["sun"], axis=1)))
    meta = {"cycle": {"start_utc": CYCLE_START, "end_utc": str(ep["end_utc"]), "epochs": int(n), "step_h": STEP_H,
                      "years": CYCLE_YEARS},
            "radii_km": {"moon": r_moon, "sun": r_sun, "earth": r_earth, "source": "pck00011.tpc (bodvrd RADII, first axis)"},
            "kernels": KERNELS, "frame": "MOON_ME", "correction": "LT+S",
            "sub_earth_range_deg": {"lat": [float(e_lat.min()), float(e_lat.max())], "lon": [float(e_lon.min()), float(e_lon.max())]},
            "sub_solar_lat_range_deg": [float(s_lat.min()), float(s_lat.max())],
            "earth_distance_km": [float(sub.min()), float(sub.max())],
            "sun_60S_60N_pct": {"min": float(sun[band].min()), "max": float(sun[band].max()), "mean": float(sun[band].mean())},
            "sun_at_pole_rows_pct": [float(sun[0].mean()), float(sun[-1].mean())],
            "earth_shares": shares, "half_step": half, **_stage("sky", t0)}
    np.savez_compressed(os.path.join(CACHE, "sky.npz"), sun=sun.astype(np.float32), earth=earth.astype(np.float32),
                        earth_dot_max_km=emax, earth_dot_min_km=emin)
    _dump(os.path.join(CACHE, "sky.json"), meta)
    log(f"sky: {n} hourly epochs to {meta['cycle']['end_utc']}; Sun between 60 S and 60 N {meta['sun_60S_60N_pct']}; "
        f"Earth ever in view from {shares['ever_any_part_pct']:.2f} % of the surface (centre: {shares['ever_centre_pct']:.2f} %), "
        f"always from {shares['always_any_part_pct']:.2f} %; half step: Sun {half['max_abs_diff_sun']:.4f}, Earth "
        f"{half['max_abs_diff_earth']:.4f} points; {meta['seconds']} s, peak {meta['peak_mb']} MB")
    return meta


def smooth_at(lat, lon, log=print) -> Tuple[np.ndarray, np.ndarray]:
    """Smooth-Moon Sun and Earth shares (%) at exact points (not interpolated)."""
    ep = ephemeris(STEP_H, log)
    r_moon, r_sun, r_earth = (float(x) for x in ep["radii_km"])
    N = unit(np.atleast_1d(lat), np.atleast_1d(lon))
    n = ep["sun"].shape[0]
    return (100.0 * smooth_counts(N, ep["sun"], r_moon, r_sun)[0] / n,
            100.0 * smooth_counts(N, ep["earth"], r_moon, r_earth)[0] / n)


# ------------------------------------------------------------------------------------------------ polar maps
def polar_map(key: str) -> np.memmap:
    return np.memmap(os.path.join(DL, SOURCES[key]["file"]), dtype="<i2", mode="r", shape=(AVG["lines"], AVG["samples"]))


def avg_at(key: str, lat, lon) -> np.ndarray:
    """A published average-visibility map (%), bilinear at exact coordinates."""
    pole = 1 if key.endswith("_n") else -1
    x, y = stereo_xy(lat, lon, pole)
    return 100.0 * AVG["scale"] * map_bilinear(polar_map(key), x, y, AVG["px_m"], AVG["offset_px"])


def step_polar(log=print) -> Dict:
    need_memory()
    t0 = time.time()
    sky = np.load(os.path.join(CACHE, "sky.npz"))
    lat, lon = web_lat(), web_lon()
    LON = np.broadcast_to(lon[None, :], (WEB_H, WEB_W))
    LAT = np.broadcast_to(lat[:, None], (WEB_H, WEB_W))
    out = {"sun": grid_bilinear(sky["sun"].astype(np.float64), LAT, LON).astype(np.float32),
           "earth": grid_bilinear(sky["earth"].astype(np.float64), LAT, LON).astype(np.float32)}
    smooth = {k: v.copy() for k, v in out.items()}
    published = np.abs(LAT) >= POLAR_LAT
    sub = (np.arange(4) + 0.5) / 4.0 - 0.5
    d = 180.0 / WEB_H
    jump = {}
    for pole, tag in ((1, "n"), (-1, "s")):
        rows = np.nonzero(pole * lat >= POLAR_LAT)[0]
        for body in ("sun", "earth"):
            m = polar_map(f"{body}_{tag}")
            acc = np.zeros((rows.size, WEB_W))
            for dy in sub:
                for dx in sub:
                    x, y = stereo_xy(lat[rows, None] + dy * d, lon[None, :] + dx * d, pole)
                    acc += map_bilinear(m, x, y, AVG["px_m"], AVG["offset_px"])
            out[body][rows] = (100.0 * AVG["scale"] * acc / 16.0).astype(np.float32)
            ring = rows[(pole * lat[rows] < POLAR_LAT + 0.5)]
            dif = out[body][ring].astype(np.float64) - smooth[body][ring]
            jump[f"{body}_{tag}"] = {"rows": int(ring.size), "pixels": int(dif.size), "mean": float(dif.mean()),
                                     "mean_abs": float(np.abs(dif).mean()), "std": float(dif.std()),
                                     "p05": float(np.quantile(dif, 0.05)), "p50": float(np.median(dif)),
                                     "p95": float(np.quantile(dif, 0.95)), "published_mean": float(out[body][ring].mean()),
                                     "smooth_mean": float(smooth[body][ring].mean())}
            del m
    np.savez_compressed(os.path.join(CACHE, "sunearth_web.npz"), sun=out["sun"], earth=out["earth"],
                        sun_smooth=smooth["sun"], earth_smooth=smooth["earth"], published=published)
    meta = {"jump_at_65": jump, "published_rows": [int((lat >= POLAR_LAT).sum()), int((lat <= -POLAR_LAT).sum())],
            "sun_max_pct": {"north": float(out["sun"][lat >= POLAR_LAT].max()), "south": float(out["sun"][lat <= -POLAR_LAT].max())},
            **_stage("polar", t0)}
    _dump(os.path.join(CACHE, "polar.json"), meta)
    log("polar: jump at 65 deg (published - smooth): " + ", ".join(f"{k} {v['mean']:+.2f} (|.| {v['mean_abs']:.2f})" for k, v in jump.items())
        + f"; {meta['seconds']} s, peak {meta['peak_mb']} MB")
    return meta


# ------------------------------------------------------------------------------------------------ ice
def psr_points(tag: str) -> Dict:
    """Pixels of the permanently shadowed regions of at least ICE_MIN_KM2 in one polar map: unit vectors, lat, lon."""
    from scipy import ndimage
    pole = 1 if tag == "n" else -1
    m = polar_map(f"psr_{tag}")
    psr = np.asarray(m) > 0
    # only where the product is whole: at and poleward of 65 deg (the square map's corners reach 55 deg at four
    # longitudes only, which would give the layer four lobes)
    jj = (AVG["offset_px"] - np.arange(AVG["lines"])) * AVG["px_m"]
    ii = (np.arange(AVG["samples"]) - AVG["offset_px"]) * AVG["px_m"]
    rho_max = 2.0 * R_M * math.tan(math.radians(90.0 - POLAR_LAT) / 2.0)
    psr &= (ii[None, :] ** 2 + jj[:, None] ** 2) <= rho_max ** 2
    lab, n = ndimage.label(psr)                                   # 4-connected
    idx = np.flatnonzero(psr)
    del psr
    j, i = np.divmod(idx, AVG["samples"])
    x = (i - AVG["offset_px"]) * AVG["px_m"]
    y = (AVG["offset_px"] - j) * AVG["px_m"]
    lat, lon = stereo_latlon(x, y, pole)
    k = 2.0 / (1.0 + np.sin(np.radians(np.abs(lat))))             # map scale of the stereographic projection
    a_km2 = (AVG["px_m"] / 1000.0) ** 2 / k ** 2
    ids = lab.ravel()[idx]
    del lab
    area = np.bincount(ids, weights=a_km2, minlength=n + 1)
    keep = area[ids] >= ICE_MIN_KM2
    big = np.nonzero(area >= ICE_MIN_KM2)[0]
    return {"lat": lat[keep], "lon": lon[keep], "unit": unit(lat[keep], lon[keep]),
            "stats": {"regions_all": int(n), "regions_counted": int(big.size), "area_all_km2": float(area.sum()),
                      "area_counted_km2": float(area[big].sum()), "largest_km2": float(area.max()),
                      "pixels_counted": int(keep.sum()), "lowest_latitude_counted_deg": float(np.abs(lat[keep]).min()),
                      "lowest_latitude_any_deg": float(np.abs(lat).min())}}


def ice_distance_km(trees, lat, lon) -> np.ndarray:
    """Great-circle distance (km) to the nearest counted permanently shadowed pixel; inf beyond ICE_FAR_KM."""
    P = unit(np.atleast_1d(lat), np.atleast_1d(lon))
    cmax = 2.0 * math.sin(ICE_FAR_KM * 1000.0 / R_M / 2.0) * 1.0001
    best = np.full(P.shape[0], np.inf)
    for tr in trees:
        c, _ = tr.query(P, k=1, distance_upper_bound=cmax)
        d = 2.0 * (R_M / 1000.0) * np.arcsin(np.clip(c / 2.0, 0.0, 1.0))
        best = np.minimum(best, np.where(np.isfinite(c), d, np.inf))
    return best


def load_trees():
    from scipy.spatial import cKDTree
    d = np.load(os.path.join(CACHE, "psr_points.npz"))
    return [cKDTree(d["unit_n"]), cKDTree(d["unit_s"])]


def step_ice(log=print) -> Dict:
    need_memory()
    t0 = time.time()
    pts = {t: psr_points(t) for t in ("n", "s")}
    np.savez_compressed(os.path.join(CACHE, "psr_points.npz"), unit_n=pts["n"]["unit"], unit_s=pts["s"]["unit"])
    trees = load_trees()
    lat, lon = web_lat(), web_lon()
    ice = np.zeros((WEB_H, WEB_W), dtype=np.float32)
    dist = np.full((WEB_H, WEB_W), np.inf, dtype=np.float32)
    lim = min(pts["n"]["stats"]["lowest_latitude_counted_deg"], pts["s"]["stats"]["lowest_latitude_counted_deg"]) \
        - math.degrees(ICE_FAR_KM * 1000.0 / R_M) - 0.5
    rows = np.nonzero(np.abs(lat) >= lim)[0]
    for r in rows:
        d = ice_distance_km(trees, np.full(WEB_W, lat[r]), lon)
        dist[r] = d
        ice[r] = ice_value(d)
    np.savez_compressed(os.path.join(CACHE, "ice_web.npz"), ice=ice, dist_km=dist)
    w = np.cos(np.radians(lat))[:, None] * np.ones((1, WEB_W))
    meta = {"regions": {"north": pts["n"]["stats"], "south": pts["s"]["stats"]}, "min_region_km2": ICE_MIN_KM2,
            "rows_searched_from_deg": float(lim),
            "surface_share_pct": {"ice_100": float(100.0 * (w * (ice >= 100.0)).sum() / w.sum()),
                                  "ice_above_0": float(100.0 * (w * (ice > 0.0)).sum() / w.sum())},
            **_stage("ice", t0)}
    _dump(os.path.join(CACHE, "ice.json"), meta)
    log(f"ice: north {pts['n']['stats']}, south {pts['s']['stats']}; surface with ice value 100: "
        f"{meta['surface_share_pct']['ice_100']:.2f} %, above 0: {meta['surface_share_pct']['ice_above_0']:.2f} %; "
        f"{meta['seconds']} s, peak {meta['peak_mb']} MB")
    return meta


# ------------------------------------------------------------------------------------------------ web files
def u8(a, hi):
    """0..hi -> 1..255; 0 = no data (the encoding of E67's layers)."""
    q = np.clip(np.rint(np.asarray(a, float) / hi * 254.0), 0, 254) + 1
    return np.where(np.isfinite(a), q, 0).astype(np.uint8)


def hillshade_latlon(H: np.ndarray, zfac: float, az_deg: float = 315.0, alt_deg: float = 45.0) -> np.ndarray:
    """Shaded relief (0..1) of a pixel-registered global height grid; light from az (clockwise from north)."""
    nrow, ncol = H.shape
    lat = row_lat(np.arange(nrow), nrow)
    Hn = np.vstack([np.roll(H[:1], ncol // 2, axis=1), H[:-1]])
    Hs = np.vstack([H[1:], np.roll(H[-1:], ncol // 2, axis=1)])
    dlat = math.radians(180.0 / nrow)
    gy = (Hn - Hs) / (2.0 * R_M * dlat)
    gx = np.empty_like(H, dtype=np.float32)
    ks = kstep(lat, ncol)
    cl = np.cos(np.radians(lat))
    for k in np.unique(ks):
        rows = np.nonzero(ks == k)[0]
        chord = 2.0 * R_M * cl[rows] * math.sin(k * 2.0 * math.pi / ncol)
        gx[rows] = (np.roll(H[rows], -int(k), axis=1) - np.roll(H[rows], int(k), axis=1)) / chord[:, None]
    az, alt = math.radians(az_deg), math.radians(alt_deg)
    le, ln, lu = math.sin(az) * math.cos(alt), math.cos(az) * math.cos(alt), math.sin(alt)
    nx, ny = -zfac * gx, -zfac * gy
    return np.clip((nx * le + ny * ln + lu) / np.sqrt(nx * nx + ny * ny + 1.0), 0.0, 1.0)


def _save_png(path: str, arr: np.ndarray, mode: Optional[str] = None) -> Dict:
    from PIL import Image
    (Image.fromarray(arr, mode) if mode else Image.fromarray(arr)).save(path, optimize=True)
    return {"bytes": os.path.getsize(path), "sha256": sha256(path)[:16]}


def _down(a: np.ndarray, f: int) -> np.ndarray:
    return a if f == 1 else a.reshape(a.shape[0] // f, f, a.shape[1] // f, f).mean(axis=(1, 3))


def step_web(factor: int = 2, zfac: float = 6.0, log=print) -> Dict:
    need_memory()
    t0 = time.time()
    os.makedirs(OUT, exist_ok=True)
    fl = np.load(os.path.join(CACHE, "flat_web.npz"))
    se = np.load(os.path.join(CACHE, "sunearth_web.npz"))
    base = np.load(os.path.join(CACHE, "web_base.npz"))
    icep = os.path.join(CACHE, "ice_web.npz")
    ice = np.load(icep)["ice"] if os.path.isfile(icep) else None
    f = factor
    w, h = WEB_W // f, WEB_H // f
    files = {}
    flat = {L: _down(fl[f"flat1km_{L:g}"], f) for L in LIMITS}
    sun, earth = _down(se["sun"], f), _down(se["earth"], f)
    files["flat_5_8_10.png"] = _save_png(os.path.join(OUT, "flat_5_8_10.png"),
                                         np.dstack([u8(flat[5.0], 100), u8(flat[8.0], 100), u8(flat[10.0], 100)]), "RGB")
    files["flat15_sun_earth.png"] = _save_png(os.path.join(OUT, "flat15_sun_earth.png"),
                                              np.dstack([u8(flat[15.0], 100), u8(sun, 100), u8(earth, 100)]), "RGB")
    H = _down(base["height"], f).astype(np.float32)
    shade = hillshade_latlon(H, zfac)
    smooth_mask = np.where(_down(se["published"].astype(np.float32), f) >= 0.5, 1, 255).astype(np.uint8)
    icel = u8(_down(ice, f), 100) if ice is not None else np.zeros((h, w), dtype=np.uint8)
    files["ice_relief_smooth.png"] = _save_png(os.path.join(OUT, "ice_relief_smooth.png"),
                                               np.dstack([icel, (np.rint(shade * 63) * 4 + 1).astype(np.uint8), smooth_mask]), "RGB")
    z_lo, z_step, hf = -10000.0, 1.0, 2 * f
    H16 = _down(base["height"], hf)
    files["height_u16.png"] = _save_png(os.path.join(OUT, "height_u16.png"),
                                        np.clip(np.rint((H16 - z_lo) / z_step), 1, 65535).astype(np.uint16))
    total = sum(v["bytes"] for v in files.values())
    total_map = sum(v["bytes"] for k, v in files.items() if k != "height_u16.png")
    deg = 180.0 / h
    lat_pub = POLAR_LAT
    meta = {
        "task": "B-136 / E68: the site atlas for the entire Moon", "made": time.strftime("%Y-%m-%d"),
        "computing_grid": {"size": [WEB_W, WEB_H], "pixel_deg": 180.0 / WEB_H,
                           "note": "every layer is worked out on this grid (8 x 8 pixels of LDEM_64) and kept in the cache; "
                                   f"a web pixel is the mean of the {f} x {f} computing pixels inside it. For flat ground "
                                   "that is the mean of the shares within 1 km of each of their centres. The full grid is "
                                   "13.5 MB as PNG, over the page budget: `web --web-factor 1` writes it."},
        "grid": {"size": [w, h], "pixel_deg": deg, "projection": "equirectangular (plate carree) on the 1737.4 km sphere; "
                 "pixel (col, row) centre at lon = (col + 0.5) * pixel_deg east of the prime meridian (0 to 360), "
                 "lat = 90 - (row + 0.5) * pixel_deg; the left edge of the picture is longitude 0 (the middle of the "
                 "near side), the far side is in the middle", "extent_deg": [0.0, -90.0, 360.0, 90.0],
                 "pixel_km_at_equator": round(R_M * math.radians(deg) / 1000.0, 3),
                 "frame": "MEAN EARTH/POLAR AXIS OF DE421 (the frame of every source)",
                 "covers": "the whole Moon"},
        "elevation_model": {"name": "LDEM_64", "pixels_per_degree": PPD, "pixel_m_at_equator": 473.802,
                            "slope_baseline_m": 947.6, "print_on_page": "Slopes come from a global map with 474 m "
                            "pixels (slope across about 950 m). That is about six times coarser than the 80 m south-pole map, "
                            "so ground looks smoother here than it is."},
        "encoding": "8-bit channels: 0 = no data, else value = (v - 1) / 254 * full_scale",
        "files": {
            "flat_5_8_10.png": {"channels": ["flat_5", "flat_8", "flat_10"], "full_scale": 100,
                                "unit": "% of LDEM_64 pixels within 1 km of the web pixel's centre with slope below "
                                        "5 / 8 / 10 deg (about 14 pixels near the equator: steps of about 7 points)"},
            "flat15_sun_earth.png": {"channels": ["flat_15", "sun", "earth"], "full_scale": 100,
                                     "unit": "%; sun and earth: long-term share of time with any part of the disc in "
                                             "view; published maps (terrain) at and poleward of 65 deg, smooth Moon "
                                             "elsewhere (see sun_earth_source)"},
            "ice_relief_smooth.png": {"channels": ["ice", "hillshade", "smooth_moon"], "full_scale": [100, 1, 1],
                                      "unit": "ice: 100 where a mapped permanently shadowed region (>= 1 km2) is "
                                              "within 10 km, linear to 0 at 100 km; hillshade of the block-mean "
                                              f"heights (light from the north-west, 45 deg high, heights x{zfac:g}; 64 grey levels); "
                                              "smooth_moon: 255 where sun and earth are smooth-Moon values, 1 where "
                                              "they come from the published polar maps"},
            "height_u16.png": {"optional": "not needed to draw the map; not counted in bytes_map", "size": [WEB_W // hf, WEB_H // hf], "encoding": f"16-bit grey: 0 = no data, else height_m = {z_lo:g} + {z_step:g} * value",
                               "unit": "m above the 1737.4 km sphere, block mean of LDEM_64; same projection, "
                                       f"{180.0 / (WEB_H // hf):g} deg pixels"}},
        "sun_earth_source": {"published": f"|lat| >= {lat_pub:g} deg: AVGVISIB_65[N|S]_240M_201608[_EARTH], mean of 16 "
                             "bilinear samples per web pixel; terrain included; surface level",
                             "smooth_moon": f"|lat| < {lat_pub:g} deg: computed on a smooth sphere, no terrain; label "
                             "these pixels 'smooth Moon'", "rows_published": [[0, int(round((90 - lat_pub) / deg)) - 1],
                                                                             [h - int(round((90 - lat_pub) / deg)), h - 1]],
                             "no_blending": "the two meet at 65 deg with a visible step; see results file, check boundary_65"},
        "ice_present": ice is not None,
        "south_cap": "south of 80 S the finer file stays E67's: data/site_atlas/layers.json (800 m pixels from the 80 m "
                     "model). This global file keeps the global model everywhere; the two are compared in the results "
                     "file (check seam_80s), not blended.",
        "north_cap": "north/layers.json (same shape as E67's south cap), when present",
        "bytes": files, "bytes_total": total, "bytes_map": total_map,
        "limits_deg": list(LIMITS), "default_limit_deg": DEFAULT_LIMIT, "default_weights": [4.0, 3.0, 3.0, 0.0],
        "weights_order": ["flat", "sun", "earth", "ice"],
        "score": "S = (w1 flat + w2 sun + w3 earth + w4 ice) / (w1 + w2 + w3 + w4), each in %",
        "caution": "474 m pixels: slopes are understated; one pixel cannot show a boulder field or a small crater",
        "page_note": PAGE_NOTE,
        "sources": {k: {kk: v[kk] for kk in ("file", "url", "what", "citation")} for k, v in SOURCES.items() if k != "ldem_80n"},
        "seconds": round(time.time() - t0, 1), "peak_mb": peak_mb()}
    _dump(os.path.join(OUT, "layers_global.json"), meta)
    _stage("web", t0, bytes_total=total, size=[w, h])
    log(f"web: {w} x {h}; " + ", ".join(f"{k} {v['bytes'] / 1024:.0f} kB" for k, v in files.items()) + f"; total {total / 2 ** 20:.2f} MB")
    return meta


# ------------------------------------------------------------------------------------------------ north cap
N80, PX80, HALF80, CAP_F = 7600, 80.0, 304000.0, 10


def cap_slope(z: np.ndarray, scale: float = 1.0) -> np.ndarray:
    """Slope (deg) of a polar stereographic height grid (height = z * scale, m) by central differences over two
    pixels (160 m on the map), corrected for the map scale k = 2 / (1 + sin |lat|) (ground distance = map distance / k)."""
    n = z.shape[0]
    out = np.empty(z.shape, dtype=np.float32)
    xs = -HALF80 + (np.arange(n) + 0.5) * PX80
    for r0 in range(0, n, 400):
        r1 = min(r0 + 400, n)
        a, b = max(r0 - 1, 0), min(r1 + 1, n)
        blk = z[a:b].astype(np.float32) * np.float32(scale)
        gy = np.gradient(blk, PX80, axis=0)[r0 - a:r0 - a + (r1 - r0)]
        gx = np.gradient(blk[r0 - a:r0 - a + (r1 - r0)], PX80, axis=1)
        ys = HALF80 - (np.arange(r0, r1) + 0.5) * PX80
        rho2 = xs[None, :] ** 2 + ys[:, None] ** 2
        k = 1.0 + rho2 / (4.0 * R_M * R_M)                     # 2 / (1 + sin lat) = 1 + (rho / 2R)^2
        out[r0:r1] = np.degrees(np.arctan(np.hypot(gx, gy) * k))
    return out


def step_northcap(log=print) -> Dict:
    sys.path.insert(0, HERE)
    from atlas import disc_offsets                              # E67's own disc rule (read-only)
    need_memory()
    t0 = time.time()
    out_dir = os.path.join(OUT, "north")
    os.makedirs(out_dir, exist_ok=True)
    zi = np.memmap(os.path.join(DL, SOURCES["ldem_80n"]["file"]), dtype="<i2", mode="r", shape=(N80, N80))
    n = N80 // CAP_F
    nodata = 0
    zf = np.empty((n, n), dtype=np.float64)
    for r0 in range(0, N80, 400):
        blk = np.asarray(zi[r0:r0 + 400])
        nodata += int((blk == -32768).sum())
        zf[r0 // CAP_F:(r0 + 400) // CAP_F] = (blk.astype(np.float32) * DEM_SCALE).reshape(400 // CAP_F, CAP_F, n, CAP_F).mean(axis=(1, 3))
    s = cap_slope(zi, DEM_SCALE)
    offs = disc_offsets(1000.0, True)
    base = np.arange(n, dtype=np.int64) * CAP_F + (CAP_F // 2 - 1)
    full = sum(b - a + 1 for _, a, b in offs)
    layers = {}
    for L in LIMITS:
        C = np.zeros((N80, N80 + 1), dtype=np.uint16)
        np.cumsum(s < L, axis=1, out=C[:, 1:], dtype=np.uint16)
        cnt = np.zeros((n, n), dtype=np.int32)
        val = np.zeros((n, n), dtype=np.int32)
        for j, a, b in offs:
            rows = base + j
            okr = (rows >= 0) & (rows < N80)
            ca, cb = np.clip(base + a, 0, N80), np.clip(base + b + 1, 0, N80)
            rr = np.clip(rows, 0, N80 - 1)
            cnt += (C[rr][:, cb].astype(np.int32) - C[rr][:, ca].astype(np.int32)) * okr[:, None]
            val += (cb - ca)[None, :] * okr[:, None]
        layers[f"flat_{L:g}"] = np.where(val >= full // 2, 100.0 * cnt / np.maximum(val, 1), np.nan)
        del C
    slope_mean = s.reshape(n, CAP_F, n, CAP_F).mean(axis=(1, 3))
    del s
    wpx = PX80 * CAP_F
    xc = -HALF80 + (np.arange(n) + 0.5) * wpx
    yc = HALF80 - (np.arange(n) + 0.5) * wpx
    sub = (np.arange(4) + 0.5) / 4.0 - 0.5
    for name in ("sun", "earth"):
        m = polar_map(f"{name}_n")
        acc = np.zeros((n, n))
        for dy in sub:
            for dx in sub:
                X, Y = np.meshgrid(xc + dx * wpx, yc - dy * wpx)
                acc += map_bilinear(m, X, Y, AVG["px_m"], AVG["offset_px"])
        layers[name] = 100.0 * AVG["scale"] * acc / 16.0
    X, Y = np.meshgrid(xc, yc)
    lat_c, lon_c = stereo_latlon(X, Y, 1)
    gy, gx = np.gradient(zf, wpx)
    zfac, az, alt = 3.0, math.radians(315.0), math.radians(45.0)        # as E67's south cap
    sr = np.arctan(zfac * np.hypot(gx, gy))
    aspect = np.arctan2(gy, -gx)
    shade = np.clip(np.sin(alt) * np.cos(sr) + np.cos(alt) * np.sin(sr) * np.cos((math.pi / 2 - az) - aspect), 0, 1)
    files = {}
    files["flat_5_8_10.png"] = _save_png(os.path.join(out_dir, "flat_5_8_10.png"), np.dstack(
        [u8(layers["flat_5"], 100), u8(layers["flat_8"], 100), u8(layers["flat_10"], 100)]), "RGB")
    files["flat15_sun_earth.png"] = _save_png(os.path.join(out_dir, "flat15_sun_earth.png"), np.dstack(
        [u8(layers["flat_15"], 100), u8(layers["sun"], 100), u8(layers["earth"], 100)]), "RGB")
    files["slope_relief.png"] = _save_png(os.path.join(out_dir, "slope_relief.png"), np.dstack(
        [u8(slope_mean, 50.8), (np.rint(shade * 254) + 1).astype(np.uint8), np.full((n, n), 255, dtype=np.uint8)]), "RGB")
    z_lo, z_step = -8000.0, 0.25
    files["height_u16.png"] = _save_png(os.path.join(out_dir, "height_u16.png"),
                                        np.clip(np.rint((zf - z_lo) / z_step), 1, 65535).astype(np.uint16))
    np.savez_compressed(os.path.join(CACHE, "north_layers.npz"), slope=slope_mean.astype(np.float32), height=zf.astype(np.float32),
                        lat=lat_c.astype(np.float32), lon=lon_c.astype(np.float32),
                        **{k: np.asarray(v, dtype=np.float32) for k, v in layers.items()})
    # how this slope rule compares with the published 80 m slope map, on the south cap where both exist
    try:
        import rasterio
        from rasterio.windows import Window
        with rasterio.open(os.path.join(ROOT, ".cache", "comms", "LDEM_80S_80MPP_ADJ.TIF")) as ds:
            zs = ds.read(1, window=Window(2800, 2800, 2000, 2000)).astype(np.float32)
        with rasterio.open(os.path.join(E67_CACHE, "LDSM_80S_80MPP_ADJ.TIF")) as ds:
            ps = ds.read(1, window=Window(2800, 2800, 2000, 2000)).astype(np.float32)
        g0, g1 = np.gradient(zs, PX80)
        mine = np.degrees(np.arctan(np.hypot(g0, g1)))[1:-1, 1:-1]
        ps = ps[1:-1, 1:-1]
        ok = np.isfinite(mine) & np.isfinite(ps)
        cmp_ = {"window": "2000 x 2000 pixels about the south pole (160 km across), the adjusted 80 m model of E67",
                "mean_deg": {"this_rule": float(mine[ok].mean()), "pgda_slope_map": float(ps[ok].mean())},
                "median_deg": {"this_rule": float(np.median(mine[ok])), "pgda_slope_map": float(np.median(ps[ok]))},
                "mean_abs_diff_deg": float(np.abs(mine[ok] - ps[ok]).mean()),
                "below_limit_pct": {f"{L:g}": {"this_rule": float(100 * (mine[ok] < L).mean()),
                                               "pgda_slope_map": float(100 * (ps[ok] < L).mean())} for L in LIMITS}}
    except Exception as e:                                       # the south files are BACKEND's; absent is not fatal
        cmp_ = {"skipped": repr(e)}
    cap = lat_c >= 80.0
    meta = {
        "grid": {"size": [n, n], "pixel_m": wpx, "projection": "north polar stereographic on the 1737.4 km sphere, true "
                 "at the pole; x = 2R tan((90 - lat)/2) sin(lon), y = -2R tan((90 - lat)/2) cos(lon), lon east; pixel "
                 "(col, row) centre at x = -304000 + (col + 0.5) * pixel_m, y = 304000 - (row + 0.5) * pixel_m "
                 "(longitude 0, the near side, is at the bottom of the picture)",
                 "extent_m": [-HALF80, -HALF80, HALF80, HALF80],
                 "covers": "the square the LOLA 80 m north model covers: to 80 N at the edge midpoints (304 km from the "
                           "pole), to 75.9 N at the corners"},
        "encoding": "8-bit channels: 0 = no data, else value = (v - 1) / 254 * full_scale",
        "files": {
            "flat_5_8_10.png": {"channels": ["flat_5", "flat_8", "flat_10"], "full_scale": 100, "unit": "% of 80 m "
                                "pixels within 1 km of the web pixel's centre with slope below 5 / 8 / 10 deg"},
            "flat15_sun_earth.png": {"channels": ["flat_15", "sun", "earth"], "full_scale": 100,
                                     "unit": "%; sun and earth: long-term average visibility (Mazarico et al. 2011), "
                                             "mean of 16 bilinear samples of the 240 m map inside the web pixel"},
            "slope_relief.png": {"channels": ["slope_mean_deg", "hillshade", "has_data"], "full_scale": [50.8, 1, 1],
                                 "unit": "block-mean 80 m slope, deg (0.2 deg steps); hillshade of the block-mean "
                                         "heights (light from the upper left of the map, 45 deg high, heights x3); "
                                         "255 where the pixel has data"},
            "height_u16.png": {"encoding": "16-bit grey: 0 = no data, else height_m = -8000 + 0.25 * value",
                               "unit": "m above the 1737.4 km sphere, block mean of the 80 m model"}},
        "bytes": files, "bytes_total": sum(v["bytes"] for v in files.values()),
        "limits_deg": list(LIMITS), "default_limit_deg": DEFAULT_LIMIT, "default_weights": list(WEIGHTS),
        "score": "S = (w1 flat + w2 sun + w3 earth) / (w1 + w2 + w3), each in %",
        "differs_from_south_cap": [
            "the elevation model is the PDS LDEM_80N_80M of 2016 (version V2.1), not the adjusted model of Barker et "
            "al. 2023 that the south cap uses",
            "slope is worked out here from that model by central differences over two pixels (160 m); the south cap "
            "reads PGDA's own slope map; slope_rule_vs_pgda_south says how the two rules differ where both exist",
            "sun and earth come from the 240 m maps (65 to 90 N); the south cap uses the 120 m maps"],
        "slope_rule_vs_pgda_south": cmp_, "no_data_pixels_80m": nodata,
        "summary_north_of_80": {"flat_pct": {f"{L:g}": float(np.nanmean(layers[f"flat_{L:g}"][cap])) for L in LIMITS},
                                "sun_mean_pct": float(layers["sun"][cap].mean()), "sun_max_pct": float(layers["sun"].max()),
                                "earth_mean_pct": float(layers["earth"][cap].mean()),
                                "mean_slope_deg": float(slope_mean[cap].mean())},
        "caution": "80 m slopes understate roughness at lander scale; the map is a reduced copy (800 m pixels)",
        "sources": {"dem": {k: SOURCES["ldem_80n"][k] for k in ("file", "url", "what", "citation")},
                    "sun": {k: SOURCES["sun_n"][k] for k in ("file", "url", "what", "citation")},
                    "earth": {k: SOURCES["earth_n"][k] for k in ("file", "url", "what", "citation")}},
        "seconds": round(time.time() - t0, 1), "peak_mb": peak_mb()}
    _dump(os.path.join(out_dir, "layers.json"), meta)
    _stage("northcap", t0, bytes_total=meta["bytes_total"])
    log(f"north cap: {n} x {n} at {wpx:g} m; " + ", ".join(f"{k} {v['bytes'] / 1024:.0f} kB" for k, v in files.items())
        + f"; north of 80: {meta['summary_north_of_80']}; slope rule against PGDA (south): {cmp_}; {meta['seconds']} s, "
          f"peak {meta['peak_mb']} MB")
    return meta


# ------------------------------------------------------------------------------------------------ places
def place_values(lat: float, lon: float, z, slope_c, trees, smooth=None) -> Dict:
    lon = lon % 360.0
    r = min(max(int(math.floor((90.0 - lat) * PPD)), 0), NROW - 1)
    c = int(math.floor(lon * PPD)) % NCOL
    c1 = disc_values(slope_c, lat, lon, R_FLAT[0]).astype(np.int64)      # centi-degrees, as the web layer counts them
    c5 = disc_values(slope_c, lat, lon, R_FLAT[1]).astype(np.int64)
    f1 = {f"{L:g}": round(float(100.0 * (c1 < int(round(L * 100))).mean()), 1) for L in LIMITS}
    f5 = {f"{L:g}": round(float(100.0 * (c5 < int(round(L * 100))).mean()), 1) for L in LIMITS}
    out = {"height_m": round(float(grid_bilinear(z, lat, lon)) * DEM_SCALE, 1),
           "slope_at_point_deg": round(float(slope_c[r, c]) / 100.0, 2),
           "flat": f1, "flat_5km": f5, "mean_slope_deg": round(float(c1.mean()) / 100.0, 2),
           "median_slope_deg": round(float(np.median(c1)) / 100.0, 2), "max_slope_1km_deg": round(float(c1.max()) / 100.0, 2),
           "slope_pixels_1km": int(c1.size), "slope_pixels_5km": int(c5.size)}
    if abs(lat) >= POLAR_LAT:
        tag = "n" if lat > 0 else "s"
        out["sun"] = round(float(avg_at(f"sun_{tag}", lat, lon)), 1)
        out["earth"] = round(float(avg_at(f"earth_{tag}", lat, lon)), 1)
        out["sun_earth_kind"] = "published map (terrain), 240 m, bilinear at the point"
    else:
        out["sun"], out["earth"] = round(float(smooth[0]), 1), round(float(smooth[1]), 1)
        out["sun_earth_kind"] = "smooth Moon"
    d = float(ice_distance_km(trees, lat, lon)[0])
    out["ice"] = round(float(ice_value(d)), 1)
    out["psr_km"] = round(d, 1) if np.isfinite(d) else None
    out["score"] = {k: round(score(f1[k], out["sun"], out["earth"]), 1) for k in f1}
    return out


def step_places(log=print) -> Dict:
    need_memory(0.5)
    t0 = time.time()
    if not os.path.isfile(os.path.join(CACHE, "registered.json")):
        raise SystemExit("run `register` first")
    z = np.memmap(LDEM, dtype="<i2", mode="r", shape=(NROW, NCOL))
    slope_c = np.memmap(SLOPE_U16, dtype=np.uint16, mode="r", shape=(NROW, NCOL))
    trees = load_trees()
    with open(os.path.join(DL, "nssdca_artifacts.html"), encoding="utf-8", errors="replace") as f:
        tab = parse_nssdca(f.read())
    e67 = _load(os.path.join(E67_DIR, "sites.json"))
    places = []
    for row in tab["rows"]:
        lroc = LROC.get(row["name"])
        det = (f"{row['type']} on {row['date']} at {row['position_as_printed']} (NSSDCA table, last updated "
               f"{tab['last_updated']}; DE421 mean Earth/polar axis frame)")
        if lroc:
            det += f"; LROC: \"{lroc['quote']}\""
        places.append({"id": slug(row["name"]), "name": row["name"], "kind": "landing", "type": row["type"],
                       "outcome": row["type"], "date": row["date"], "year": row["year"], "lat": row["lat"], "lon": row["lon"],
                       "what": plain_what(row["name"], row["type"], row["date"]), "what_detail": det,
                       "imaged_by_lro": row["imaged_by_lro"],
                       "source": {"cited": PAPERS["nssdca"]["cited"], "url": PAPERS["nssdca"]["url"],
                                  "table_note": row["note"], "table_note_text": row["note_text"], "confirmed": True,
                                  "confirmed_on": "2026-12-05", "how": PAPERS["nssdca"]["how"],
                                  **({"lroc": lroc} if lroc else {})}})
    plain = {"mons_mouton": "Mons Mouton: the spot where the lander IM-2 Athena came down on 6 March 2025, near the south pole.",
             "haworth": "Haworth: a possible landing spot next to Haworth crater, near the south pole.",
             "connecting_ridge": "Connecting Ridge: a ridge between two craters close to the south pole, a possible place for a base.",
             "nobile_rim_1": "Nobile Rim 1: a possible landing spot on the rim of Nobile crater, near the south pole.",
             "nobile_rim_2": "Nobile Rim 2: a possible landing spot on the rim of Nobile crater, near the south pole."}
    for p in e67["points"]:
        if p["id"] not in plain:
            continue
        places.append({"id": "pt_" + p["id"], "name": p["name"], "kind": "south-pole point", "lat": p["lat"], "lon": p["lon"],
                       "what": plain[p["id"]], "what_detail": f"{p['what']}; one of the five published south-pole points of E67 "
                       "(data/site_atlas/sites.json)", "source": p["source"],
                       "e67": {"flat": p["flat"], "sun": p["sun"], "earth": p["earth"], "score": p["score"],
                               "note": "E67: flat ground from the 80 m slope map within 1 km; sun and earth from the 120 m maps"}})
    for key, g in GLASER_T1.items():
        la, lo, ill = g["this_study"]
        places.append({"id": "pt_" + key + "_rim", "name": g["name"], "kind": "north-pole point", "lat": la, "lon": lo,
                       "what": f"{g['name']}: a crater rim next to the north pole where the Sun shines most of the time.",
                       "what_detail": f"the place of highest average illumination at surface level on this rim in Glaeser et "
                                      f"al. 2018, Table 1 ('This study': 20 m model, hourly, 2017 to 2037): {ill} %",
                       "published": {"max_average_illumination_pct": ill},
                       "source": {**PAPERS["glaser2018"], "confirmed": True, "confirmed_on": "2026-12-05"}})
    for rg in e67.get("regions", []):
        places.append({"id": "rg_" + rg["id"], "name": rg["name"], "kind": "region centre", "lat": rg["centre"]["lat"],
                       "lon": rg["centre"]["lon"],
                       "what": f"{rg['name']}: one of the regions near the south pole that NASA is looking at for landing astronauts.",
                       "what_detail": "centre of the extent of the USGS 1 km navigation grid made for this candidate "
                                      "landing region (not NASA's own outline); values here are at the centre point only",
                       "size_km": rg.get("size_km"), "source": rg["source"],
                       "e67": {"flat": rg["flat"], "sun": rg["sun"], "earth": rg["earth"], "score": rg["score"],
                               "note": "E67: means over the region's whole extent (80 m slope map, 120 m maps)"}})
    # a landing that E67 also holds (same position to 0.001 deg) carries E67's finer values beside ours
    for p in places:
        if p["kind"] != "landing":
            continue
        for q in list(e67.get("landings", [])) + list(e67["points"]):
            if abs(q["lat"] - p["lat"]) <= 0.001 and abs((q["lon"] - p["lon"] + 180.0) % 360.0 - 180.0) <= 0.001 and "flat" in q:
                p["e67"] = {"id": q["id"], "flat": q["flat"], "sun": q["sun"], "earth": q["earth"],
                            "slope_at_point_deg": q.get("slope_at_point_deg"), "height_m": q.get("height_m"),
                            "note": "E67: flat ground from the 80 m slope map within 1 km; sun and earth from the 120 m maps"}
                break
    lat = np.array([p["lat"] for p in places])
    lon = np.array([p["lon"] for p in places])
    ssun, searth = smooth_at(lat, lon, log)
    for i, p in enumerate(places):
        p.update(place_values(p["lat"], p["lon"], z, slope_c, trees, (ssun[i], searth[i])))
        p["smooth_moon"] = {"sun": round(float(ssun[i]), 2), "earth": round(float(searth[i]), 2)}
    named = []
    for kind, key in NAMED:
        pid = {"nssdca": slug(key), "e67": "pt_" + key, "glaser": "pt_" + key + "_rim"}[kind]
        if kind == "nssdca":
            assert any(p["id"] == pid and p["name"] == key for p in places), key
        assert sum(p["id"] == pid for p in places) == 1, pid
        named.append(pid)
    ids = [p["id"] for p in places]
    assert len(set(ids)) == len(ids), "duplicate ids"
    for p in places:
        p["named"] = p["id"] in named
        assert not any(b in p["what"].lower() for b in BANNED), p["what"]
    out = {"places": places, "named": named, "nssdca": {"rows_with_position": len(tab["rows"]), "left_out": tab["left_out"],
                                                        "last_updated": tab["last_updated"]},
           "regions_missing": e67.get("regions_missing", []), **_stage("places", t0)}
    _dump(os.path.join(CACHE, "places.json"), out)
    top = sorted(places, key=lambda p: -p["score"]["8"])[:12]
    log(f"places: {len(places)} ({len(tab['rows'])} from the NSSDCA table, {len(tab['left_out'])} rows without a position "
        f"left out); top by default score at 8 deg: " + "; ".join(f"{p['name']} {p['score']['8']}" for p in top))
    return out


def step_robust(log=print) -> Dict:
    P = _load(os.path.join(CACHE, "places.json"))
    by = {p["id"]: p for p in P["places"]}
    ids = P["named"]
    c1 = {f"{L:g}": [by[i]["flat"][f"{L:g}"] for i in ids] for L in LIMITS}
    c2, c3, c4 = [by[i]["sun"] for i in ids], [by[i]["earth"] for i in ids], [by[i]["ice"] for i in ids]
    out = {"names": {i: by[i]["name"] for i in ids}, "three_weights": rank_table(ids, c1, c2, c3),
           "four_weights": rank_table(ids, c1, c2, c3, c4),
           "default_order": {f"{L:g}": sorted(ids, key=lambda i: (-by[i]["score"][f"{L:g}"], ids.index(i))) for L in LIMITS},
           "inputs": {i: {"flat": by[i]["flat"], "sun": by[i]["sun"], "earth": by[i]["earth"], "ice": by[i]["ice"]} for i in ids}}
    key = lambda i: (tuple(by[i]["flat"][f"{L:g}"] for L in LIMITS), by[i]["earth"], by[i]["ice"])   # noqa: E731
    groups = {}
    for i in ids:
        groups.setdefault(key(i), []).append(i)
    tied = [g for g in groups.values() if len(g) > 1 and max(by[i]["sun"] for i in g) - min(by[i]["sun"] for i in g) <= 0.1 + 1e-9]
    out["tied_groups"] = [{"ids": g, "names": [by[i]["name"] for i in g],
                           "values": {"flat": by[g[0]]["flat"], "earth": by[g[0]]["earth"], "ice": by[g[0]]["ice"],
                                      "sun_range": [min(by[i]["sun"] for i in g), max(by[i]["sun"] for i in g)]},
                           "first_as_a_group": {k: round(sum(out[k]["rank_probability"][i][0] for i in g), 4)
                                                for k in ("three_weights", "four_weights")},
                           "note": "these places have the same flat ground, Earth view and ice value, and sunlight within "
                                   "a tenth of a point (smooth Moon): the order inside the group carries no information; "
                                   "read the group's share of first places instead"} for g in tied]
    _dump(os.path.join(CACHE, "robust.json"), out)
    for k in ("three_weights", "four_weights"):
        t = out[k]["rank_probability"]
        log(k + ": first in " + ", ".join(f"{by[i]['name']} {100 * t[i][0]:.1f} %" for i in sorted(ids, key=lambda i: -t[i][0]) if t[i][0] > 0))
    return out


# ------------------------------------------------------------------------------------------------ checks
def _pearson(a, b) -> float:
    return float(np.corrcoef(np.asarray(a, float).ravel(), np.asarray(b, float).ravel())[0, 1])


def step_checks(log=print) -> Dict:
    need_memory(0.5)
    t0 = time.time()
    reg = _load(os.path.join(CACHE, "registered.json"))
    sky, polar = _load(os.path.join(CACHE, "sky.json")), _load(os.path.join(CACHE, "polar.json"))
    P = _load(os.path.join(CACHE, "places.json"))
    by = {p["id"]: p for p in P["places"]}
    z = np.memmap(LDEM, dtype="<i2", mode="r", shape=(NROW, NCOL))
    slope_c = np.memmap(SLOPE_U16, dtype=np.uint16, mode="r", shape=(NROW, NCOL))
    fl = np.load(os.path.join(CACHE, "flat_web.npz"))
    base = np.load(os.path.join(CACHE, "web_base.npz"))
    C = {}
    # 1 the share of the surface that ever sees the Earth
    ours = sky["earth_shares"]["ever_any_part_pct"]
    C["earth_ever_visible"] = {"ours_pct": round(ours, 2), "published_pct": 60.0, "difference": round(ours - 60.0, 2),
                               "passed": abs(ours - 60.0) <= 2.0, "also": {k: round(v, 2) for k, v in sky["earth_shares"].items()},
                               "against_59": round(ours - 59.0, 2)}
    # 2 sunlight near one half
    s = sky["sun_60S_60N_pct"]
    dep = max(abs(s["min"] - 50.0), abs(s["max"] - 50.0))
    C["sun_half"] = {**{k: round(v, 3) for k, v in s.items()}, "largest_abs_departure": round(dep, 3), "passed": dep <= 1.0}
    # 3 the time step halved
    h = sky["half_step"]
    C["half_step"] = {"max_abs_diff_sun": round(h["max_abs_diff_sun"], 5), "max_abs_diff_earth": round(h["max_abs_diff_earth"], 5),
                      "points": len(h["points"]), "passed": max(h["max_abs_diff_sun"], h["max_abs_diff_earth"]) <= 0.05}
    # 4 the jump at 65 deg
    j = polar["jump_at_65"]
    C["boundary_65"] = {"published_minus_smooth": {k: {kk: round(vv, 2) for kk, vv in v.items() if kk not in ("rows", "pixels")}
                                                   for k, v in j.items()},
                        "passed": all(abs(v["mean"]) <= 3.0 for v in j.values()),
                        "passed_each": {k: abs(v["mean"]) <= 3.0 for k, v in j.items()}}
    # 5 the seam at 80 S
    e = np.load(os.path.join(E67_CACHE, "web_layers.npz"))
    n67 = e["flat_8"].shape[0]
    px67 = 2 * HALF80 / n67
    xc = -HALF80 + (np.arange(n67) + 0.5) * px67
    yc = HALF80 - (np.arange(n67) + 0.5) * px67
    X, Y = np.meshgrid(xc, yc)
    la67, lo67 = stereo_latlon(X, Y, -1)
    bins_lat, bins_lon = 20, 24
    bi67 = np.floor((-la67 - 80.0) / 0.5).astype(int)
    bi67 = np.where(bi67 >= bins_lat, bins_lat - 1, bi67)
    bj67 = np.floor(lo67 / 15.0).astype(int) % bins_lon
    lat_w, lon_w = web_lat(), web_lon()
    rows = np.nonzero(lat_w < -80.0)[0]
    biw = np.clip(np.floor((-lat_w[rows] - 80.0) / 0.5).astype(int), 0, bins_lat - 1)
    bjw = np.floor(lon_w / 15.0).astype(int) % bins_lon
    wgt = np.cos(np.radians(lat_w[rows]))

    def bin67(a):
        ok = np.isfinite(a) & (bi67 >= 0)
        sm = np.zeros((bins_lat, bins_lon))
        ct = np.zeros((bins_lat, bins_lon))
        np.add.at(sm, (bi67[ok], bj67[ok]), a[ok])
        np.add.at(ct, (bi67[ok], bj67[ok]), 1.0)
        return sm / np.maximum(ct, 1), ct

    def binweb(a):
        sm = np.zeros((bins_lat, bins_lon))
        ct = np.zeros((bins_lat, bins_lon))
        for k, r in enumerate(rows):
            np.add.at(sm[biw[k]], bjw, a[r] * wgt[k])
            np.add.at(ct[biw[k]], bjw, wgt[k])
        return sm / np.maximum(ct, 1e-30)
    seam = {}
    for L in LIMITS:
        a67, ct = bin67(e[f"flat_{L:g}"].astype(np.float64))
        aw = binweb(fl[f"flat1km_{L:g}"].astype(np.float64))
        aw5 = binweb(fl[f"flat5km_{L:g}"].astype(np.float64))
        ok = ct > 0
        seam[f"{L:g}"] = {"seam_80_to_80.5S": {"e67_80m": round(float(a67[0][ok[0]].mean()), 2), "global": round(float(aw[0][ok[0]].mean()), 2),
                                                "difference": round(float((aw[0] - a67[0])[ok[0]].mean()), 2),
                                                "bins": int(ok[0].sum()), "r": round(_pearson(aw[0][ok[0]], a67[0][ok[0]]), 3)},
                          "inside_80_to_90S": {"e67_80m": round(float(a67[ok].mean()), 2), "global": round(float(aw[ok].mean()), 2),
                                               "difference": round(float((aw - a67)[ok].mean()), 2),
                                               "largest_bin_difference": round(float(np.abs(aw - a67)[ok].max()), 2),
                                               "bins": int(ok.sum()), "r": round(_pearson(aw[ok], a67[ok]), 3),
                                               "global_within_5km": round(float(aw5[ok].mean()), 2)}}
    s67, ct = bin67(e["slope"].astype(np.float64))
    sw = binweb(base["slope_mean"].astype(np.float64))
    ok = ct > 0
    d8 = seam["8"]["seam_80_to_80.5S"]["difference"]
    r8 = seam["8"]["inside_80_to_90S"]["r"]
    C["seam_80s"] = {"flat_pct_by_limit": seam,
                     "mean_slope_deg": {"seam": {"e67_80m": round(float(s67[0][ok[0]].mean()), 2), "global": round(float(sw[0][ok[0]].mean()), 2)},
                                        "inside": {"e67_80m": round(float(s67[ok].mean()), 2), "global": round(float(sw[ok].mean()), 2),
                                                   "r": round(_pearson(sw[ok], s67[ok]), 3)}},
                     "bins": "0.5 deg of latitude x 15 deg of longitude; the E67 mean over its 800 m pixels in the bin, the "
                             "global mean over its 0.125 deg pixels in the bin (weighted by cos latitude)",
                     "passed": (0.0 <= d8 <= 35.0) and r8 >= 0.5,
                     "passed_each": {"seam_difference_0_to_35": 0.0 <= d8 <= 35.0, "inside_r_at_least_0.5": r8 >= 0.5}}
    # 6 pins
    pins = []
    for name, l in LROC.items():
        p = by[slug(name)]
        col, row = int(math.floor(p["lon"] / (360.0 / WEB_W))) % WEB_W, int(math.floor((90.0 - p["lat"]) / (180.0 / WEB_H)))
        dlat, dlon = abs(p["lat"] - l["lat"]), abs((p["lon"] - l["lon"] + 180.0) % 360.0 - 180.0)
        clat, clon = float(web_lat(row)), float(web_lon(col))
        it = {"name": name, "table": [p["lat"], p["lon"]], "lroc_page": [l["lat"], l["lon"]], "d_lat_deg": round(dlat, 5),
              "d_lon_deg": round(dlon, 5), "web_pixel": [col, row], "pixel_centre": [round(clat, 4), round(clon, 4)],
              "pixel_in_the_published_0.25deg_picture": [col // 2, row // 2],
              "position_ok": bool(dlat <= 0.001 + 1e-9 and dlon <= 0.001 + 1e-9),
              "pixel_ok": bool(abs(clat - p["lat"]) <= 0.0625 + 1e-9 and abs((clon - p["lon"] + 180.0) % 360.0 - 180.0) <= 0.0625 + 1e-9)}
        if "elevation_m" in l:
            it.update({"lroc_elevation_m": l["elevation_m"], "model_height_m": p["height_m"],
                       "d_height_m": round(p["height_m"] - l["elevation_m"], 1),
                       "height_ok": bool(abs(p["height_m"] - l["elevation_m"]) <= 100.0)})
        pins.append(it)
    C["pins"] = {"landings": pins, "passed": all(i["position_ok"] and i["pixel_ok"] and i.get("height_ok", True) for i in pins),
                 "largest_height_difference_m": max(abs(i["d_height_m"]) for i in pins if "d_height_m" in i)}
    # 7 the polar maps against BACKEND's skyline counts
    when = _load(os.path.join(E67_CACHE, "when.json"))
    rowsk = []
    for pid in ("mons_mouton", "haworth", "connecting_ridge", "nobile_rim_1", "nobile_rim_2"):
        w_, p = when["points"][pid], by["pt_" + pid]
        it = {"id": pid, "map_240m": {"sun": p["sun"], "earth": p["earth"]},
              "skyline_count_any_part_2.5m": {"sun": w_["share_pct"]["sun_any_part_2.5m"], "earth": w_["share_pct"]["earth_any_part_2.5m"]},
              "map_120m_e67": {"sun": p["e67"]["sun"], "earth": p["e67"]["earth"]}}
        it["d_sun"] = round(p["sun"] - w_["share_pct"]["sun_any_part_2.5m"], 2)
        it["d_earth"] = round(p["earth"] - w_["share_pct"]["earth_any_part_2.5m"], 2)
        it["ok"] = bool(abs(it["d_sun"]) <= 10.0 and abs(it["d_earth"]) <= 10.0)
        rowsk.append(it)
    C["skyline_five"] = {"points": rowsk, "passed": all(i["ok"] for i in rowsk), "points_within_tolerance": sum(i["ok"] for i in rowsk),
                         "note": "the counts are 12 lunar months at 2.5 m above the ground; the maps are 18.6 years at "
                                 "ground level: a crest gains most from the 2.5 m"}
    # 8 the north map near the published points
    m = polar_map("sun_n")
    rown = []
    for key, g in GLASER_T1.items():
        la, lo, val = g["mazarico2011"]
        x, y = stereo_xy(la, lo, 1)
        u, v = float(x) / AVG["px_m"] + AVG["offset_px"], AVG["offset_px"] - float(y) / AVG["px_m"]
        i0, j0 = int(round(u)), int(round(v))
        jj, ii = np.mgrid[j0 - 6:j0 + 7, i0 - 6:i0 + 7]
        dd = np.hypot((ii - u) * AVG["px_m"], (jj - v) * AVG["px_m"])
        win = np.asarray(m[j0 - 6:j0 + 7, i0 - 6:i0 + 7]) * (100.0 * AVG["scale"])
        mx = float(win[dd <= 1000.0].max())
        la2, lo2, val2 = g["this_study"]
        rown.append({"name": g["name"], "position": [la, lo], "quoted_pct": val, "map_max_within_1km_pct": round(mx, 1),
                     "map_at_point_pct": round(float(avg_at("sun_n", la, lo)), 1), "difference": round(mx - val, 1),
                     "ok": bool(abs(mx - val) <= 5.0),
                     "glaeser_this_study": {"position": [la2, lo2], "quoted_pct": val2,
                                            "map_at_point_pct": round(float(avg_at("sun_n", la2, lo2)), 1)}})
    C["north_points"] = {"points": rown, "passed": all(i["ok"] for i in rown)}
    # 9 Apollo 15
    a15 = by[slug("Apollo 15 LM descent stage")]
    C["apollo15"] = {"published_tilt_deg": 11.0, "pitch_up_deg": 6.9, "roll_left_deg": 8.6,
                     "model_slope_at_pin_deg": a15["slope_at_point_deg"], "model_mean_slope_1km_deg": a15["mean_slope_deg"],
                     "model_max_slope_1km_deg": a15["max_slope_1km_deg"], "passed": bool(a15["slope_at_point_deg"] <= 11.0),
                     "note": "the published value is the lander's tilt at rest, not a regional slope: the report speaks of "
                             "'the relatively high lunar surface slope at the landing point'; a 474 m pixel cannot show it"}
    # 10 registration of the caps
    regi = {}
    npz = os.path.join(CACHE, "north_layers.npz")
    if os.path.isfile(npz):
        nl = np.load(npz)
        nlat, nlon = nl["lat"].astype(np.float64), nl["lon"].astype(np.float64)
        g = grid_bilinear(z, nlat, nlon) * DEM_SCALE
        d = g - nl["height"]
        gw = grid_bilinear(z, nlat, (360.0 - nlon) % 360.0) * DEM_SCALE
        regi["north"] = {"r": round(_pearson(g, nl["height"]), 5), "mean_diff_m": round(float(d.mean()), 1),
                         "rms_diff_m": round(float(np.sqrt((d ** 2).mean())), 1), "pixels": int(d.size),
                         "r_if_east_and_west_were_swapped": round(_pearson(gw, nl["height"]), 5)}
    from PIL import Image
    h16 = np.asarray(Image.open(os.path.join(E67_DIR, "height_u16.png"))).astype(np.float64)
    ok = h16 > 0
    hs = -8000.0 + 0.25 * h16
    g = grid_bilinear(z, la67, lo67) * DEM_SCALE
    d = (g - hs)[ok]
    regi["south"] = {"r": round(_pearson(g[ok], hs[ok]), 5), "mean_diff_m": round(float(d.mean()), 1),
                     "rms_diff_m": round(float(np.sqrt((d ** 2).mean())), 1), "pixels": int(ok.sum())}
    C["registration"] = {**regi, "passed": bool(all(v["r"] >= 0.99 for v in regi.values()) and len(regi) == 2)}
    # 11 the web layer against the per-place routine
    rng = np.random.default_rng(SEED)
    worst, same = 0.0, True
    for _ in range(40):
        i, jx = int(rng.integers(0, WEB_H)), int(rng.integers(0, WEB_W))
        v = disc_values(slope_c, float(web_lat(i)), float(web_lon(jx)), R_FLAT[0]).astype(np.int64)
        cnt, npx = flat_web_row(slope_c, i, radii=(R_FLAT[0],))[R_FLAT[0]]
        same = same and int(npx[jx]) == int(v.size)
        for li, L in enumerate(LIMITS):
            worst = max(worst, abs(float(100.0 * (v < int(round(L * 100))).mean()) - float(fl[f"flat1km_{L:g}"][i, jx])))
            same = same and int(cnt[li, jx]) == int((v < int(round(L * 100))).sum())
    C["raster_vs_place"] = {"pixels": 40, "largest_abs_difference": worst, "passed": bool(worst <= 1e-6),
                            "pixel_counts_identical": bool(same),
                            "note": "the two routines count exactly the same pixels (pixel_counts_identical); the layer is "
                                    "kept as 32-bit floats, whose rounding of a percentage is up to about 4e-6 of a point, "
                                    "so the registered 1e-6 was set too tight for the storage; it is reported as it stands"}
    for k, v in C.items():
        v["passed"] = bool(v["passed"])
        v["tolerance"] = reg["checks"][k]["tolerance"]
        v["what"] = reg["checks"][k]["what"]
    out = {"checks": C, "passed": sum(v["passed"] for v in C.values()), "of": len(C), **_stage("checks", t0)}
    _dump(os.path.join(CACHE, "checks.json"), out)
    for k, v in C.items():
        log(f"  {'pass' if v['passed'] else 'FAIL'}  {k}")
    return out


# ------------------------------------------------------------------------------------------------ pack
def score_rasters() -> Dict:
    fl = np.load(os.path.join(CACHE, "flat_web.npz"))
    se = np.load(os.path.join(CACHE, "sunearth_web.npz"))
    ice = np.load(os.path.join(CACHE, "ice_web.npz"))["ice"]
    sun, earth = se["sun"], se["earth"]
    lat, lon = web_lat(), web_lon()
    w = np.cos(np.radians(lat))[:, None] * np.ones((1, WEB_W))
    near = (np.cos(np.radians(lon)) > 0)[None, :] & np.ones((WEB_H, 1), bool)
    alat = np.abs(lat)[:, None] * np.ones((1, WEB_W))
    rasters, stats = {}, {}

    def sh(mask, of):
        return round(float(100.0 * (w * mask).sum() / max(float((w * of).sum()), 1e-30)), 5)
    zones = (("north_of_80", lat >= 80.0), ("south_of_80", lat <= -80.0), ("north_65_to_80", (lat >= 65) & (lat < 80)),
             ("south_65_to_80", (lat <= -65) & (lat > -80)), ("between_60S_and_60N", np.abs(lat) < 60.0))
    for L in LIMITS:
        F = fl[f"flat1km_{L:g}"]
        S = score(F, sun, earth).astype(np.float32)
        rasters[f"score_{L:g}"] = S
        order = np.argsort(S, axis=None)
        cw = np.cumsum(w.ravel()[order]) / w.sum()
        q = {f"p{int(p * 100)}": round(float(S.ravel()[order[np.searchsorted(cw, p)]]), 1) for p in (0.05, 0.25, 0.5, 0.75, 0.95, 0.99)}
        mx = float(S.max())
        rm, cm = divmod(int(np.argmax(S)), WEB_W)
        plateau = S >= mx - 0.5
        top1 = S >= S.ravel()[order[np.searchsorted(cw, 0.99)]]
        best = {}
        for tag, mrow in zones:
            rws = np.nonzero(mrow)[0]
            sub = S[rws]
            k = int(np.argmax(sub))
            r, c = rws[k // WEB_W], k % WEB_W
            ww = w[rws]
            best[tag] = {"best_score": round(float(sub.max()), 1), "lat": round(float(lat[r]), 4), "lon": round(float(lon[c]), 4),
                         "flat": round(float(F[r, c]), 1), "sun": round(float(sun[r, c]), 1), "earth": round(float(earth[r, c]), 1),
                         "ice": round(float(ice[r, c]), 1), "mean_score": round(float((sub * ww).sum() / ww.sum()), 1)}
        stats[f"{L:g}"] = {
            "area_weighted_quantiles": q, "max": round(mx, 2),
            "max_at": {"lat": round(float(lat[rm]), 4), "lon": round(float(lon[cm]), 4), "flat": round(float(F[rm, cm]), 1),
                       "sun": round(float(sun[rm, cm]), 1), "earth": round(float(earth[rm, cm]), 1),
                       "sun_earth": "published map" if abs(lat[rm]) >= POLAR_LAT else "smooth Moon"},
            "mean": round(float((S * w).sum() / w.sum()), 2),
            "surface_within_half_point_of_max_pct": sh(plateau, np.ones_like(plateau)),
            "plateau": {"near_side_share_pct": sh(plateau & near, plateau),
                        "lat_range_deg": [round(float(lat[plateau.any(axis=1)].min()), 2), round(float(lat[plateau.any(axis=1)].max()), 2)],
                        "share_between_60S_and_60N_pct": sh(plateau & (alat < 60), plateau),
                        "share_poleward_of_65_pct": sh(plateau & (alat >= 65), plateau),
                        "share_poleward_of_80_pct": sh(plateau & (alat >= 80), plateau)},
            "top_1_percent_of_surface": {"lowest_score_in_it": round(float(S.ravel()[order[np.searchsorted(cw, 0.99)]]), 2),
                                         "near_side_share_pct": sh(top1 & near, top1),
                                         "share_poleward_of_65_pct": sh(top1 & (alat >= 65), top1),
                                         "share_poleward_of_80_pct": sh(top1 & (alat >= 80), top1)},
            "best_by_zone": best,
            "mean_by_side": {"near": round(float((S * w * near).sum() / (w * near).sum()), 1),
                             "far": round(float((S * w * ~near).sum() / (w * ~near).sum()), 1)}}
    Si = score(fl["flat1km_8"], sun, earth, (1, 1, 1, 1), ice)
    r, c = divmod(int(np.argmax(Si)), WEB_W)
    stats["equal_four_weights_at_8deg"] = {
        "max": round(float(Si.max()), 1), "lat": round(float(lat[r]), 4), "lon": round(float(lon[c]), 4),
        "flat": round(float(fl["flat1km_8"][r, c]), 1), "sun": round(float(sun[r, c]), 1), "earth": round(float(earth[r, c]), 1),
        "ice": round(float(ice[r, c]), 1),
        "note": "for scale only: flat, sun, earth and ice at equal weight; the best web pixel and where it lies"}
    np.savez_compressed(os.path.join(CACHE, "score_web.npz"), **rasters)
    return stats


README = """# data/site_atlas/global: the site atlas for the entire Moon (B-136, E68)

Made by `tools/site_atlas/global_atlas.py`. It extends the south-pole atlas of E67 (`data/site_atlas/`, one folder up)
to the whole surface, with the same three criteria and the same score, and one more criterion that is off by default
("ice nearby"). Definitions were fixed in `paper/atc/PREREG7.md` section 11 and in the `registered` block of
`results/E68_global_atlas.json` before any number existed.

STATUS: {status}

## Files
- `layers_global.json` + four PNGs on an equirectangular grid of {w} x {h} pixels ({deg} deg; left edge = longitude 0,
  the middle of the near side; top = north pole). Pixel (col, row) centre: lon = (col + 0.5) * pixel_deg east,
  lat = 90 - (row + 0.5) * pixel_deg. 8-bit channels: 0 = no data, else value = (v - 1) / 254 * full_scale.
  - `flat_5_8_10.png` (R, G, B = flat_5, flat_8, flat_10) and `flat15_sun_earth.png` (flat_15, sun, earth): the same
    channel packing as E67's files of the same names.
  - `ice_relief_smooth.png` (ice, hillshade, smooth_moon). `smooth_moon` = 255 where Sun and Earth are worked out on
    a smooth Moon (no hills), 1 where they come from NASA's published polar maps (at and poleward of 65 deg).
  - `height_u16.png` ({hw} x {hh}): 16-bit height, `height_m = -10000 + value`.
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
- {page_note}
- Slopes come from a global map with 474 m pixels (slope across about 950 m), about six times coarser than the
  80 m south-pole map: ground looks smoother here than it is. Near the equator a 1 km circle holds only about a
  dozen pixels.
- Away from the poles, sunlight and Earth view are for a smooth Moon: hills and crater walls are not in them.
  Where the smooth Moon meets NASA's maps (65 deg north and south) the maps read {jump} lower in sunlight: real
  hills block the low Sun. The picture has a step there; it is not smoothed away.
- "Ice nearby" says a crater floor that never sees the Sun is close. It does not say ice is there.
- South of 80 S the finer picture is E67's cap; the two are compared in the results file, not blended.
- This is not NASA's site selection.
"""


def write_readme(status: str):
    L = _load(os.path.join(OUT, "layers_global.json"))
    w, h = L["grid"]["size"]
    hw, hh = L["files"]["height_u16.png"]["size"]
    with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8", newline="\n") as f:
        j = _load(os.path.join(CACHE, "polar.json"))["jump_at_65"]
        jump = f"about {round(-0.5 * (j['sun_n']['mean'] + j['sun_s']['mean'])):d} points"
        f.write(README.format(status=status, w=w, h=h, deg=L["grid"]["pixel_deg"], hw=hw, hh=hh, page_note=PAGE_NOTE, jump=jump))


def step_pack(log=print) -> Dict:
    need_memory(0.5)
    t0 = time.time()
    res = _load(RESULTS)
    reg = res["registered"]
    P = _load(os.path.join(CACHE, "places.json"))
    R = _load(os.path.join(CACHE, "robust.json"))
    CH = _load(os.path.join(CACHE, "checks.json"))
    stats = score_rasters()
    places = P["places"]
    for p in places:
        if p["named"]:
            p["rank_probability"] = R["three_weights"]["rank_probability"][p["id"]]
            p["rank_probability_with_ice"] = R["four_weights"]["rank_probability"][p["id"]]
            p["worst_rank"] = R["three_weights"]["worst_rank"][p["id"]]
        assert not any(b in p["what"].lower() for b in BANNED)
    top = [{"id": p["id"], "name": p["name"], "kind": p["kind"], "lat": p["lat"], "lon": p["lon"], "flat": p["flat"]["8"],
            "sun": p["sun"], "earth": p["earth"], "ice": p["ice"], "score": p["score"]["8"], "sun_earth_kind": p["sun_earth_kind"]}
           for p in sorted(places, key=lambda p: (-p["score"]["8"], p["name"]))]
    srcs = {k: {**v, "bytes": os.path.getsize(os.path.join(DL, v["file"])), "sha256": sha256(os.path.join(DL, v["file"])),
                "downloaded": "2026-12-05"} for k, v in SOURCES.items()}
    sites = {"task": "B-136 / E68: the site atlas for the entire Moon", "made": time.strftime("%Y-%m-%d"),
             "definitions": reg["definitions"], "default_limit_deg": DEFAULT_LIMIT, "limits_deg": list(LIMITS),
             "default_weights": {"flat": 4.0, "sun": 3.0, "earth": 3.0, "ice": 0.0}, "weights_order": ["flat", "sun", "earth", "ice"],
             "ranking_default": R["default_order"]["8"],
             "points": [p for p in places if p["kind"] in ("south-pole point", "north-pole point")],
             "regions": [p for p in places if p["kind"] == "region centre"], "regions_missing": P["regions_missing"],
             "landings": [p for p in places if p["kind"] == "landing"],
             "landings_left_out": P["nssdca"]["left_out"],
             "landings_note": f"every row of the NSSDCA table that carries a position ({P['nssdca']['rows_with_position']} rows; "
                              f"last updated {P['nssdca']['last_updated']}); rows whose position the table gives as unknown are "
                              "in landings_left_out. The table has no planned mission; none is listed here.",
             "top_default": top, "robustness": R, "score_map": stats, "page_note": PAGE_NOTE,
             "sources": {k: {kk: v[kk] for kk in ("file", "url", "what", "citation", "sha256")} for k, v in srcs.items()},
             "papers": PAPERS,
             "source_note": "Every place names the document its position comes from. Landings: the NSSDCA table, read by "
                            "the script from the fetched page; six also carry the LROC page that gives the same position. "
                            "The five south-pole points and the regions are E67's, with E67's own 'confirmed' flags. The "
                            "north-pole points are from Glaeser et al. 2018, Table 1."}
    _dump(os.path.join(OUT, "sites_global.json"), sites)
    L = _load(os.path.join(OUT, "layers_global.json"))
    north = os.path.join(OUT, "north", "layers.json")
    write_readme("complete: flat ground, Sun, Earth, ice, relief, the north cap, the places, the 40,000-scenario tables and "
                 "the checks (results/E68_global_atlas.json).")
    stages = _load(os.path.join(CACHE, "stages.json"))
    named = [p for p in places if p["named"]]
    by = {p["id"]: p for p in places}
    out_files = {}
    for root, _, fs in os.walk(OUT):
        for fn in sorted(fs):
            pth = os.path.join(root, fn)
            out_files[os.path.relpath(pth, ROOT).replace("\\", "/")] = os.path.getsize(pth)
    d8 = stats["8"]
    result = {
        "registered": reg, "status": "complete", "made": time.strftime("%Y-%m-%d %H:%M:%S"),
        "code": code_stamp(), "command": "python tools/site_atlas/global_atlas.py register | slope | flat | sky | polar | ice | "
                                         "web | northcap | places | robust | checks | pack",
        "grid": L["grid"], "elevation_model": L["elevation_model"],
        "sources": srcs, "papers": PAPERS,
        "downloads": {"files": {v["file"]: v["bytes"] for v in srcs.values()},
                      "total_bytes": sum(v["bytes"] for v in srcs.values()),
                      "also": "labels (.LBL, about 4 kB each), the NSSDCA page (77,567 bytes), three PDFs for the checks "
                              "(Glaeser et al. 2018 from NTRS, 4.5 MB; Lunar Sourcebook chapter 3 from LPI, 2.9 MB; Apollo 15 "
                              "Mission Report from NTRS, 17.4 MB)",
                      "left_out": ["LDEM_128 (2,123,366,400 bytes): beyond the download budget of this machine",
                                   "AVGVISIB_75[N|S]_120M and AVGVISIB_85[N|S]_060M (finer polar maps): the coarsest that "
                                   "covers each polar region was asked for; E67 already holds the 75S 120 m pair",
                                   "the JP2, TIF and COG copies on PGDA product 69: the IMG files of the LOLA PDS node were used",
                                   "SKYV_65[N|S]_240M (sky visibility): not a criterion"]},
        "kernels": {k: sha256(os.path.join(KDIR, k)) for k in KERNELS},
        "layers": {"slope": _load(os.path.join(CACHE, "slope.json")), "flat": _load(os.path.join(CACHE, "flat.json")),
                   "sky": _load(os.path.join(CACHE, "sky.json")), "polar": _load(os.path.join(CACHE, "polar.json")),
                   "ice": _load(os.path.join(CACHE, "ice.json")),
                   "north_cap": _load(north) if os.path.isfile(north) else None},
        "score_map": stats,
        "places": {"count": len(places), "landings": len(sites["landings"]), "points": len(sites["points"]),
                   "regions": len(sites["regions"]), "left_out": P["nssdca"]["left_out"], "file": "data/site_atlas/global/sites_global.json",
                   "top_default_at_8deg": top[:20],
                   "named": [{"id": p["id"], "name": p["name"], "lat": p["lat"], "lon": p["lon"], "flat": p["flat"], "flat_5km": p["flat_5km"],
                              "sun": p["sun"], "earth": p["earth"], "sun_earth_kind": p["sun_earth_kind"], "ice": p["ice"],
                              "psr_km": p["psr_km"], "score": p["score"], "e67": p.get("e67")} for p in named]},
        "robustness": R,
        "checks": CH["checks"], "checks_passed": f"{CH['passed']} of {CH['of']}",
        "page_note": PAGE_NOTE,
        "what_came_out": {
            "default_weights_top": f"highest score at the 8 deg limit {d8['max']}; {d8['surface_within_half_point_of_max_pct']} % of the "
                                   f"surface lies within half a point of it, {d8['plateau']['near_side_share_pct']} % of that on the near "
                                   f"side and {d8['plateau']['share_poleward_of_80_pct']} % of it poleward of 80 deg",
            "best_polar": {k: d8["best_by_zone"][k] for k in ("north_of_80", "south_of_80")},
            "best_named": [f"{t['name']} {t['score']}" for t in top if by[t["id"]]["named"]][:5],
            "places_at_the_top_score": {"score": top[0]["score"], "count": sum(t["score"] == top[0]["score"] for t in top),
                                        "names": [t["name"] for t in top if t["score"] == top[0]["score"]]},
            "named_first_place_shares": {
                k: {R["names"][i]: R[k]["rank_probability"][i][0] for i in sorted(R["names"], key=lambda i: -R[k]["rank_probability"][i][0])
                    if R[k]["rank_probability"][i][0] > 0} for k in ("three_weights", "four_weights")},
            "tied_groups": R["tied_groups"],
            "single_best_pixel_by_limit": {k: {"score": stats[k]["max"], **stats[k]["max_at"]} for k in ("5", "8", "10", "15")},
            "reading": "About a quarter of the Moon scores within half a point of the top with the default weights: flat "
                       "ground on the near side, where the Earth is always in view and the Sun is up half the time. All of "
                       "that ground is on the near side and nearly all of it lies between 60 S and 60 N. The single best "
                       "pixel is a tie-break among thousands (tenths of a point of sunlight). Poleward of 80 deg lies "
                       f"{d8['plateau']['share_poleward_of_80_pct']} % of that ground at the 8 deg limit: a few flat near-side "
                       "pixels between 80 and 82 deg that score like the plains for the same reason. The lit rims and the "
                       "cold traps, the reasons for the south pole, do not enter the default score."},
        "departures_from_the_registration": [
            "web pictures are 1440 x 720 (0.25 deg), each pixel the mean of the 2 x 2 computing pixels (0.125 deg) inside it: "
            "the full grid is 13.5 MB as PNG against a page budget of about 4 MB. Every number in this file is from the "
            "0.125 deg computing grid or from the exact per-place routine.",
            "ice: only permanently shadowed pixels at and poleward of 65 deg are counted (the square maps reach 55 deg at "
            "their corners, at four longitudes only). Decided after the first ice picture showed four lobes, before any place "
            "value or ranking existed.",
            "check raster_vs_place: the registered 1e-6 is tighter than 32-bit storage allows; it fails at 2.6e-6 while the "
            "pixel counts are identical. The tolerance was not changed.",
            "check earth_ever_visible: the task named 'about 59 percent'; the source opened says 'about 60%'. Both differences "
            "are given.",
            "the 1 km disc at a web pixel centre near the equator holds 12 pixels (the registered text says 'about 14', the "
            "area ratio; a place off the pixel corners gets 12 to 17)."],
        "run": {"stages": stages, "seconds_total": round(sum(v["seconds"] for v in stages.values()), 1),
                "peak_mb": max(v["peak_mb"] for v in stages.values()), "machine": "8 GB RAM, single process, one step at a time"},
        "files_written": out_files}
    _dump(RESULTS, result)
    _stage("pack", t0)
    log(f"pack: {len(places)} places; top named {result['what_came_out']['best_named']}; checks {result['checks_passed']}; "
        f"results -> {os.path.relpath(RESULTS, ROOT)}")
    return result


# ------------------------------------------------------------------------------------------------ main
def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("step", choices=["register", "slope", "flat", "sky", "polar", "ice", "web", "northcap", "places",
                                     "robust", "checks", "pack"])
    ap.add_argument("--max-seconds", type=float, default=540.0)
    ap.add_argument("--web-factor", type=int, default=2, help="1: 2880 x 1440 (13.5 MB); 2: 1440 x 720 (the page budget)")
    ap.add_argument("--zfac", type=float, default=6.0)
    a = ap.parse_args(argv)
    faulthandler.enable()
    faulthandler.dump_traceback_later(a.max_seconds, exit=True)
    os.makedirs(CACHE, exist_ok=True)
    if a.step == "web":
        step_web(a.web_factor, a.zfac)
        write_readme("usable: flat ground, Sun, Earth, relief" + (", ice" if os.path.isfile(os.path.join(CACHE, "ice_web.npz")) else "")
                     + ". The places file, the north cap and the checks follow (see `sites_global.json`, `north/`).")
    else:
        {"register": step_register, "slope": step_slope, "flat": step_flat, "sky": step_sky, "polar": step_polar,
         "ice": step_ice, "northcap": step_northcap, "places": step_places, "robust": step_robust, "checks": step_checks,
         "pack": step_pack}[a.step]()
    faulthandler.cancel_dump_traceback_later()
    return 0


if __name__ == "__main__":
    sys.exit(main())
