"""B-133: the site atlas's own arithmetic (no data files needed)."""
import base64
import math
import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools", "site_atlas"))
import atlas as A  # noqa: E402


def test_map_coordinates_match_the_link_tools():
    sys.path.insert(0, os.path.join(ROOT, "tools", "comms"))
    import earth_link as E
    for lat, lon in ((-89.466667, 223.333333), (-84.7906, 29.1957), (-86.80555, 338.23425), (-80.0, 90.0)):
        x, y = A.xy_of(lat, lon)
        la, lo = E.latlon_deg(x, y)
        assert abs(float(la) - lat) < 1e-9 and abs((float(lo) - lon + 180.0) % 360.0 - 180.0) < 1e-9
    x, y = A.xy_of(-80.0, 90.0)                       # lon 90 E is +x; 80 S is 303.99 km from the pole
    assert abs(y) < 1e-6 and abs(x - 2 * 1_737_400.0 * math.tan(math.radians(5.0))) < 1e-6
    assert A.px80(-A.HALF + 40.0, A.HALF - 40.0) == (0.0, 0.0)


@pytest.mark.parametrize("half", [False, True])
def test_disc_offsets_equal_a_direct_count(half):
    c = 100.5 if half else 100.0
    want = {(r, q) for r in range(60, 141) for q in range(60, 141)
            if (r - c) ** 2 + (q - c) ** 2 <= (1000.0 / A.PX) ** 2}
    m = 100
    got = {(m + j, q) for j, a, b in A.disc_offsets(1000.0, half) for q in range(m + a, m + b + 1)}
    assert got == want


def test_flat_share_counts_pixel_centres_inside_the_radius():
    s = np.full((80, 80), 20.0, dtype=np.float32)
    s[:, :40] = 2.0                                   # the west half is flat
    s[0, 0] = np.nan
    f = A.flat_share_at(s, 39.5, 40.0, 1000.0)        # the point sits on the boundary between the halves
    assert abs(f["flat_8"] - 50.0) < 1e-9 and f["flat_5"] == f["flat_8"] == f["flat_15"]
    g = A.flat_share_at(s, 20.0, 40.0, 1000.0)
    assert g["flat_8"] == 100.0 and g["pixels"] == 489
    h = A.flat_share_at(np.full((80, 80), 8.0, dtype=np.float32), 40.0, 40.0, 1000.0)
    assert h["flat_8"] == 0.0 and h["flat_10"] == 100.0  # below the limit, not at it


def test_score_and_rank_table():
    assert A.score(100.0, 46.5, 91.8) == pytest.approx(81.49)
    t = A.rank_table(["a", "b", "c"], {f"{L:g}": [90.0, 50.0, 10.0] for L in A.LIMITS}, [90.0, 50.0, 10.0], [90.0, 50.0, 10.0])
    assert t["scenarios"] == 40_000
    assert t["rank_probability"] == {"a": [1.0, 0.0, 0.0], "b": [0.0, 1.0, 0.0], "c": [0.0, 0.0, 1.0]}
    # a site best on one criterion only wins about the share of weightings in which that criterion dominates
    u = A.rank_table(["flat", "sun", "earth"], {f"{L:g}": [100.0, 0.0, 0.0] for L in A.LIMITS}, [0.0, 100.0, 0.0], [0.0, 0.0, 100.0])
    for k in ("flat", "sun", "earth"):
        assert abs(u["rank_probability"][k][0] - 1 / 3) < 0.02 and abs(sum(u["rank_probability"][k]) - 1.0) < 1e-3
    assert A.rank_table(["a", "b"], {f"{L:g}": [1.0, 2.0] for L in A.LIMITS}, [3.0, 1.0], [2.0, 2.0]) == \
        A.rank_table(["a", "b"], {f"{L:g}": [1.0, 2.0] for L in A.LIMITS}, [3.0, 1.0], [2.0, 2.0])


def test_longest_run_and_bits():
    m = np.array([1, 1, 0, 1, 1, 1, 0, 0, 1], bool)
    assert A.longest_run(m) == {"hours": 3, "start_hour": 3, "cut_by_series_end": False}
    assert A.longest_run(~m) == {"hours": 2, "start_hour": 6, "cut_by_series_end": False}
    assert A.longest_run(np.array([1, 1, 1, 0, 1], bool))["cut_by_series_end"] is True
    assert A.longest_run(np.zeros(4, bool)) == {"hours": 0, "start_hour": 0, "cut_by_series_end": False}
    back = np.unpackbits(np.frombuffer(base64.b64decode(A.bits_b64(m)), np.uint8))[:len(m)].astype(bool)
    assert (back == m).all()


def test_ray_steps_reach_250_km():
    d = A.ray_steps()
    assert d[0] == 40.0 and d[-1] <= A.FAR_MAX_M and d[-1] > 0.99 * A.FAR_MAX_M and (np.diff(d) > 0).all()
    assert np.diff(d).max() / d[-1] < 0.006


# ------------------------------------------------------------------------------------------------ cut 2: the checks
import json  # noqa: E402

import checks as C  # noqa: E402

BANNED = ("measured", "modelled", "tested", "verified", "validated", "calculated")


def test_disc_values_take_pixel_centres_within_the_radius():
    rasterio = pytest.importorskip("rasterio")
    from rasterio.transform import from_origin
    rng = np.random.default_rng(5)
    z = rng.uniform(0.0, 20.0, (120, 120)).astype(np.float32)
    z[10, 10] = np.nan
    with rasterio.MemoryFile() as mf:
        with mf.open(driver="GTiff", height=120, width=120, count=1, dtype="float32", transform=from_origin(1000.0, 5000.0, 5.0, 5.0)) as ds:
            ds.write(z, 1)
        with mf.open() as ds:
            x, y, R = 1301.0, 4698.5, 100.0
            got = C.disc_values(ds, x, y, R)
            xc = 1000.0 + (np.arange(120) + 0.5) * 5.0
            yc = 5000.0 - (np.arange(120) + 0.5) * 5.0
            X, Y = np.meshgrid(xc, yc)
            want = z[(X - x) ** 2 + (Y - y) ** 2 <= R * R]
            assert got.size == want.size and abs(float(np.nansum(got)) - float(np.nansum(want))) < 1e-3
            # near the corner part of the disc lies off the raster: those pixels are counted as without data
            edge = C.disc_values(ds, 1010.0, 4990.0, 100.0)
            st = C.slope_stats(edge)
            assert st["pixels_in_disc"] > st["pixels"] > 0
    st = C.slope_stats(np.array([1.0, 4.0, 7.0, 9.0, 12.0, 20.0, np.nan]))
    assert st["pixels"] == 6 and st["pixels_in_disc"] == 7
    assert st["flat_5"] == pytest.approx(100 * 2 / 6, abs=0.01) and st["flat_8"] == pytest.approx(50.0) and st["flat_15"] == pytest.approx(100 * 5 / 6, abs=0.01)


def test_published_table_converts_to_the_decimals_the_paper_prints():
    T = json.load(open(C.PUBLISHED, encoding="utf-8"))["pena_asensio_table3"]
    assert len(T["rows"]) == 20 and len({r[0] for r in T["rows"]}) == 20
    pid, region, la, lo, dn = T["rows"][0]
    lat = -(la[0] + la[1] / 60 + la[2] / 3600)
    lon = lo[0] + lo[1] / 60 + lo[2] / 3600
    assert (pid, region, dn) == (358, "DM2", 8315)
    assert round(lat, 5) == -84.20156 and round(lon, 5) == 60.69989        # the paper's own decimals for its best point
    assert [r[0] for r in T["rows"] if r[3][3] == "W"] == [726]
    assert all(r[1] in T["tile_of_region"] for r in T["rows"])


def test_corr_reports_bias_and_spread():
    a, b = np.array([10.0, 20.0, 30.0, 40.0]), np.array([12.0, 21.0, 33.0, 40.0])
    st = C.corr(a, b)
    assert st["n"] == 4 and st["bias"] == pytest.approx(-1.5) and st["mean_abs_diff"] == pytest.approx(1.5)
    assert st["largest_abs_diff"] == 3.0 and st["share_within_5"] == 1.0 and st["r"] > 0.99


def test_every_check_states_its_tolerance_and_when_it_was_written():
    assert set(C.TOL) == set(C.CHECK_TITLES) and len(C.TOL) == 12
    for k, t in C.TOL.items():
        assert t["what"] and t["tolerance"] and t["set"], k
    blind = [k for k, t in C.TOL.items() if t["set"].startswith(C.BLIND)]
    assert set(blind) == {"1b_sun_sample", "2b_earth_sample", "3_horizons", "4_published_slope", "6_pin", "7_inside_outside",
                          "10_earth_map_published"}


def test_results_file_keeps_the_tolerances_fixed_before_the_run():
    if not os.path.isfile(C.RESULT):
        pytest.skip("results/E67_site_atlas.json not built here")
    r = json.load(open(C.RESULT, encoding="utf-8"))
    assert r["checks_fixed_before_run"]["tolerances"] == json.loads(json.dumps(C.TOL))
    if "checks" not in r:
        pytest.skip("only the tolerances are in the file yet")
    assert [c["id"] for c in r["checks"]] == list(C.TOL)
    assert all(c["run"] and isinstance(c["pass"], bool) for c in r["checks"])
    assert sorted(r["checks_passed"] + r["checks_failed"]) == sorted(C.TOL)
    assert r["checks_failed"], "a failed check is part of the record; it is not dropped"
    for c in r["checks"]:
        assert c["tolerance"] == C.TOL[c["id"]]["tolerance"]


def test_packed_site_file_has_both_tables_and_plain_words():
    p = os.path.join(A.OUT, "sites.json")
    if not os.path.isfile(p):
        pytest.skip("data/site_atlas not built here")
    d = json.load(open(p, encoding="utf-8"))
    if "tables" not in d:
        pytest.skip("a cut 1 build")
    for item in d["points"] + d["landings"]:
        assert item["what"] and not any(b in item["what"].lower() for b in BANNED), item["what"]
        assert item.get("what_detail")
    t = d["tables"]
    assert len(t["all_five"]["points"]) == 5 and set(t["confirmed_only"]["points"]) <= set(t["all_five"]["points"])
    assert set(t["not_confirmed"]) == set(t["all_five"]["points"]) - set(t["confirmed_only"]["points"])
    conf = {x["id"] for x in d["points"] if x["confirmed"] and x["ranked"]}
    assert conf == set(t["confirmed_only"]["points"])
    assert "lunarhaul_base" not in t["all_five"]["points"]
    for tab in (t["all_five"], t["confirmed_only"]):
        rp = tab["robustness"]["rank_probability"]
        assert all(abs(sum(v) - 1.0) < 2e-3 for v in rp.values())
        assert tab["ranking_default"] == sorted(tab["points"], key=lambda i: -tab["score_default"][i])
    scores = [r["score"] for r in d["regions_table"]]
    assert scores == sorted(scores, reverse=True) and all(0 <= r["first_pct"] <= 100 for r in d["regions_table"])
    mm = next(x for x in d["points"] if x["id"] == "mons_mouton")
    assert mm["reference_name"] == "Mons Mouton" and "IM-2" in mm["name"] and mm["flat_5m"]["tile"] is None
    assert all(x["flat_by_radius_km"].keys() == {"1", "2", "3", "4", "5"} for x in d["points"])
    assert {c["id"] for c in d["checks"]} == set(C.TOL) and all(c["plain"] for c in d["checks"])


def test_light_map_files_hold_the_same_pixels_as_the_first_set():
    Image = pytest.importorskip("PIL.Image")
    # the three cut-1 pictures are working files in the cache (B-133 follow-up); a checkout without the cache skips
    need = [A.cut1_path(n) for n in A.CUT1] + [os.path.join(A.OUT, n) for n in (
        "light_flat8_sun_earth.png", "light_relief_mask.png", "light_flat_5_10_15.png")]
    if not all(os.path.isfile(n) for n in need):
        pytest.skip("the cut-1 map pictures are not built here (.cache/site_atlas/cut1)")
    a, b, c, l1, l2, l3 = (np.asarray(Image.open(n)) for n in need)
    assert np.array_equal(l1[..., 0], a[..., 1]) and np.array_equal(l1[..., 1], b[..., 1]) and np.array_equal(l1[..., 2], b[..., 2])
    assert np.array_equal(l2[..., 0], c[..., 1]) and np.array_equal(l2[..., 1], c[..., 2])
    assert np.array_equal(l3[..., 0], a[..., 0]) and np.array_equal(l3[..., 1], a[..., 2]) and np.array_equal(l3[..., 2], b[..., 0])


def test_the_layers_file_lists_only_what_the_folder_ships():
    """B-133 follow-up: `layers` keeps the three cut-1 pictures in the cache; layers.json names them under not_shipped,
    and every picture it lists as shipped is in data/site_atlas with the size and hash it states."""
    import json
    assert os.path.dirname(A.cut1_path("x.png")) == A.OUT and A.CUT1_DIR.replace(os.sep, "/").endswith(".cache/site_atlas/cut1")
    path = os.path.join(A.OUT, "layers.json")
    if not os.path.isfile(path):
        pytest.skip("data/site_atlas not built here")
    d = json.load(open(path, encoding="utf-8"))
    assert set(d["files"]) == {"height_u16.png"} == set(d["bytes"])
    assert set(d["not_shipped"]["files"]) == set(A.CUT1) == set(d["not_shipped"]["bytes"])
    shipped = dict(d["bytes"], **{k: v for k, v in d["light"]["files"].items()})
    assert len(shipped) == 4
    for name, f in shipped.items():
        p = os.path.join(A.OUT, name)
        assert os.path.getsize(p) == f["bytes"] and A.sha256(p)[:16] == f["sha256"], name
    channels = [c for f in d["light"]["files"].values() for c in f["channels"]]
    assert sorted(channels) == sorted(["flat_5", "flat_8", "flat_10", "flat_15", "sun", "earth", "hillshade", "has_data"])


def test_the_ephemeris_file_decodes_to_the_reference_and_equals_the_published_series():
    """B-137: data/site_atlas/ephemeris_12mo.json through direction_at against its test vectors and E67's series."""
    import json
    import ephemeris as EP
    assert os.path.getsize(EP.OUT) < 250 * 1024
    eph = EP.load()
    head = eph["head"]
    n = head["hours"]
    assert n == math.ceil(12 * A.SYNODIC_H) and head["start_utc"] == A.START_UTC and len(head["arrays"]) == 8
    for b in EP.BODIES:
        assert eph[b].shape == (n, 3) and np.allclose(np.linalg.norm(eph[b], axis=1), 1.0)
    assert 356_000 < eph["earth_km"].min() < eph["earth_km"].max() < 407_000         # perigee and apogee
    assert 146.6e6 < eph["sun_km"].min() < eph["sun_km"].max() < 152.6e6             # the Earth's orbit -+ the Moon's
    x = np.linspace(-0.3, 0.7, 1001)                                                 # the 16-bit packing
    a = EP._pack(x)
    q = np.frombuffer(base64.b64decode(a["data"]), dtype="<u2")
    assert np.abs(a["offset"] + a["scale"] * q - x).max() <= 0.5 * a["scale"] + 1e-12
    with open(EP.VECTORS, encoding="utf-8") as f:
        tv = json.load(f)
    assert len(tv["vectors"]) == 20 and {v["place"] for v in tv["vectors"]} == set(tv["places"]["by_id"])
    assert {(v["place"], v["body"]) for v in tv["vectors"]} >= {(p, b) for p in tv["places"]["by_id"] for b in EP.BODIES}
    for v in tv["vectors"]:
        az, el = EP.direction_at(v["lat"], v["lon"], v["hour"], v["body"], v["height_m"])
        assert abs(el - v["elevation_deg"]) < 1e-5 and abs(az - v["azimuth_deg"]) < 1e-5
        assert abs(el - v["e67_elevation_deg"]) <= 0.01 and abs((az - v["e67_azimuth_deg"] + 180) % 360 - 180) <= 0.1
        assert EP.radius_at(v["lat"], v["lon"], v["hour"], v["body"], v["height_m"]) == pytest.approx(v["radius_deg"], abs=1e-5)
    # a fraction of an hour lies between its two hours; the Earth's parallax is what the height and the place change
    v = tv["vectors"][1]
    e0, e1 = (EP.direction_at(v["lat"], v["lon"], h, "earth", v["height_m"])[1] for h in (10.0, 11.0))
    mid = EP.direction_at(v["lat"], v["lon"], 10.5, "earth", v["height_m"])[1]
    assert min(e0, e1) - 1e-4 <= mid <= max(e0, e1) + 1e-4
    with pytest.raises(ValueError):
        EP.direction_at(-89.0, 0.0, float(n), "sun")
    assert EP.check(log=lambda *a: None)["ok"]


# PREREG7 section 27: the grid of a region rebuilt from NASA's outline (A3_9regions-lonlat-simplified.zip, by hand)
NOBILE_RIM_2 = [[54.461782, -84.0479716], [59.9616123, -84.4046507], [63.0242496, -83.8263807], [57.8402006, -83.501582],
                [54.461782, -84.0479716]]
HAWORTH = [[-26.6519617, -86.1123982], [-34.981846, -86.9578423], [-16.9908233, -87.3935336], [-12.3617819, -86.4427741],
           [-26.6519617, -86.1123982]]
MONS_MOUTON_PLATEAU = [[15.4941713, -83.9502041], [22.3928418, -85.7556443], [46.6120414, -84.2893429],
                       [35.4424594, -82.8467104], [15.4941713, -83.9502041]]


@pytest.mark.parametrize("ring, rect, cells", [
    (NOBILE_RIM_2, [646000.0, 584000.0, 666000.0, 605000.0], 420),     # USGS's own grids (their .dbf extents and counts)
    (HAWORTH, [447000.0, 575000.0, 478000.0, 605000.0], 930),
    (MONS_MOUTON_PLATEAU, [548000.0, 618000.0, 626000.0, 676000.0], 4524)])   # the ninth, as section 27 fixes it
def test_grid_from_outline_gives_the_usgs_grid(ring, rect, cells):
    g = A.grid_from_outline(np.asarray(ring, float))
    assert g["rect_lps_m"] == rect and g["cells"] == cells == len(g["cells_xy_m"])
    E0, N0, E1, N1 = rect                                               # every cell centre lies inside its rectangle
    E = g["cells_xy_m"][:, 0] * A.USGS["k0"] + A.USGS["false_m"]
    N = g["cells_xy_m"][:, 1] * A.USGS["k0"] + A.USGS["false_m"]
    assert E.min() == pytest.approx(E0 + 500.0) and E.max() == pytest.approx(E1 - 500.0)
    assert N.min() == pytest.approx(N0 + 500.0) and N.max() == pytest.approx(N1 - 500.0)


def test_the_atlas_holds_all_nine_regions():
    import json
    d = json.load(open(os.path.join(ROOT, "data", "site_atlas", "sites.json"), encoding="utf-8"))
    assert len(d["regions_table"]) == 9 and not d.get("regions_missing")
    r = json.load(open(os.path.join(ROOT, "results", "E67_site_atlas.json"), encoding="utf-8"))
    c7 = next(c for c in r["checks"] if c["id"] == "7_inside_outside")
    assert len(c7["regions_used"]) == 9 and c7["pass"] is True
    assert c7["eight_regions_without_mons_mouton_plateau"]["result"]["auc"] == 0.4622   # the 4 December result, kept
