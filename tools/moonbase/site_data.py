"""B-129 part 1: data/site/moon_base_plan.json, NASA's Moon Base plan by phase for the site's Moon Base page.

    python tools/moonbase/site_data.py write        writes data/site/moon_base_plan.json
    python tools/moonbase/site_data.py check        rebuilds in memory and compares with the file on disk

The file keeps the keys of FRONTEND's stand-in (site/data/mock/moon_base_plan.json: format "lunarhaul-moon-base-plan",
version 1, documents, phases, dates_differ), so the page's reader (site/lib/pages.mjs moonBasePlan) accepts it as it
is, and adds four blocks: per phase `position_knowledge_m`, `lander_classes` and `scenario`; `year_table` (the icons
of the three picture slides, counted by eye); `values` (the table of the scenario pack MB-1, MB-2, MB-3: every value
with its flag, what uses it, our old default and its sources written out); `plan_notes` (PLAN-phase7 section 14.5).

Every number comes from research notes 01 and 06 to 09 (research_notes/Moon Base/), which record the NASA document,
the page and NASA's words; nothing here was read from the NASA documents again. The year-by-year landings were read
by eye from picture slides without a legend, and the file says so where they appear.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import build_pack as B  # noqa: E402

OUT = os.path.join(ROOT, "data", "site", "moon_base_plan.json")
N01 = "research_notes/Moon Base/01_nasa_moon_base_programme.md"
N07 = "research_notes/Moon Base/07_nasa_moon_base_site_complete.md"

DOCUMENTS = {
    "users_guide": {"title": "Moon Base User's Guide", "id": "NP-2026-04-6806-HQ", "date": "April 2026",
                    "url": "https://www.nasa.gov/wp-content/uploads/2026/04/moon-base-architecture-users-guide.pdf"},
    "ignition_slides": {"title": "Building the Moon Base (Ignition slides)", "date": "24 March 2026",
                        "url": "https://www.nasa.gov/wp-content/uploads/2026/03/2-building-the-moon-base.pdf"},
    "fact_sheet": {"title": "Building the Moon Base (fact sheet)", "date": "24 March 2026",
                   "url": "https://www.nasa.gov/wp-content/uploads/2026/03/building-the-moon-base-1.pdf"},
    "scan_paper": {"title": "NASA Mission Needs at the Moon: Communications, PNT, and Observability",
                   "date": "28 August 2026",
                   "url": "https://www.nasa.gov/wp-content/uploads/2026/08/scan-cislunar-industry-demand-signal.pdf"},
    "artemis_sheet": {"title": "Going back to the Moon (fact sheet)", "date": "March 2026",
                      "url": "https://www.nasa.gov/wp-content/uploads/2026/03/going-back-to-the-moon.pdf"},
    "about_page": {"title": "Moon Base: About (web page)", "date": "updated December 2026",
                   "url": "https://www.nasa.gov/reference/moonbase-about/"},
    "podcast": {"title": "Houston We Have a Podcast: The Moon Base", "date": "14 August 2026",
                "url": B.SOURCES["POD_landers"]["url"]},
    "release_26_025": {"title": "NASA Unveils Initiatives to Achieve America's National Space Policy (release 26-025)",
                       "date": "24 March 2026",
                       "url": "https://www.nasa.gov/news-release/nasa-unveils-initiatives-to-achieve-americas-national-"
                              "space-policy/"},
}

BY_EYE = "read by eye from a picture slide (lander icons per year)"
# research note 01 section 2.3: year, launches, small-lander icon, two-box icon, three-box icon, lander-with-crew icon
YEARS = [(2026, 2, 1, 1, 0, 0), (2027, 10, 8, 1, 0, 0), (2028, 12, 3, 3, 0, 4),
         (2029, 6, 1, 3, 0, 1), (2030, 7, 2, 2, 0, 2), (2031, 7, 0, 3, 1, 3), (2032, 7, 0, 2, 2, 2),
         (2033, 7, 0, 1, 3, 2), (2034, 7, 0, 2, 2, 3), (2035, 7, 0, 2, 2, 3), (2036, 8, 0, 2, 2, 4)]


def _c(doc, page, quote, **kw):
    d = dict(kw)
    d.update(doc=doc, page=page, quote=quote)
    return d


PHASES = [
    dict(phase=1, years=[2026, 2028], name="Gain Reliable Access, Experiment, and Learn",
         landings=_c("users_guide", "p. 4", "21 LANDINGS", value=21),
         cargo_kg=_c("users_guide", "p. 4", "~4,000 KG payload to surface", value=4000, approx=True),
         relay_coverage_pct=_c("scan_paper", "p. 2, Table 2", "Relay coverage and availability (per Earth day): 50%",
                               value=50, op=""),
         sites=_c("scan_paper", "Table 1", "Number of Centralized Lunar Surface Sites: 1", min=1, max=1, plus=False),
         crew=_c("artemis_sheet", "p. 1", "Artemis IV \"early 2028\", Artemis V \"targeting late 2028\"",
                 text="two crewed landings, in 2028"),
         vehicles=_c("ignition_slides", "slide 10", "VIPER, MoonFall drone, uncrewed LTV, crewed LTV",
                     text="VIPER, two Lunar Terrain Vehicles, four MoonFall drones, PROMISE",
                     more=[{"what": "two Lunar Terrain Vehicles", "quote": "two lunar terrain vehicles",
                            "url": "https://www.nasa.gov/news-release/nasa-awards-moon-base-transportation-technology-"
                                   "science-projects/", "read": N01 + " section 3.1"},
                           {"what": "four MoonFall drones", "quote": "drone icon x4 in 2028 (counted by eye, slide 17)",
                            "url": DOCUMENTS["ignition_slides"]["url"], "read": N01 + " section 2.3"},
                           {"what": "PROMISE", "quote": "launch \"late 2028\"",
                            "url": "https://www.nasa.gov/mission/promise/", "read": N01 + " section 3.4"}]),
         lander_classes=_c("podcast", B.SOURCES["POD_landers"]["where"],
                           "the robotic landers that. We're operating mostly are in the 500 kilogram payload capacity. "
                           "There's some that have scaled up to like three metric tons",
                           text="500 kg landers and a few of about 3 t; crew landers"),
         position_knowledge_m=_c("scan_paper", "p. 3, Table 3", "Position knowledge, surface: 50 m", value=50,
                                 note="absolute, 3D, RSS, 3 sigma")),
    dict(phase=2, years=[2029, 2032], name="Build and Expand",
         landings=_c("users_guide", "p. 4", "24 LANDINGS", value=24),
         cargo_kg=_c("users_guide", "p. 4", "~60,000 KG payload to surface", value=60000, approx=True),
         relay_coverage_pct=_c("scan_paper", "p. 2, Table 2", "Relay coverage and availability (per Earth day): > 90%",
                               value=90, op=">"),
         sites=_c("scan_paper", "Table 1", "Number of Centralized Lunar Surface Sites: 3", min=3, max=3, plus=False),
         crew=_c("users_guide", "p. 4", "Semi-annual Crewed Missions", text="crew twice a year"),
         vehicles=_c("ignition_slides", "slides 20 and 22", "7 rovers",
                     text="seven rovers, among them a pressurized rover for two people"),
         lander_classes=_c("users_guide", "p. 4", "Increase CLPS payload mass capability to 5MT",
                           text="robotic landers growing to 5 t; crew landers"),
         position_knowledge_m=_c("scan_paper", "p. 3, Table 3", "Position knowledge, surface: 25 m", value=25,
                                 note="absolute, 3D, RSS, 3 sigma")),
    dict(phase=3, years=[2033, 2036], name="Live and Work on the Moon",
         landings=_c("users_guide", "p. 4", "28 LANDINGS", value=28),
         cargo_kg=_c("users_guide", "p. 4", "~150,000 KG payload to surface", value=150000, approx=True),
         relay_coverage_pct=_c("scan_paper", "p. 2, Table 2", "Relay coverage and availability (per Earth day): 99%",
                               value=99, op=""),
         sites=_c("scan_paper", "Table 1", "Number of Centralized Lunar Surface Sites: 3-5+", min=3, max=5, plus=True),
         crew=_c("users_guide", "p. 4", "Continuous Crew Presence", text="crew on the Moon all the time"),
         vehicles=_c("ignition_slides", "slide 30",
                     "Rovers, habitats, logistics, fission surface power, science; 4 rovers",
                     text="four more rovers, and homes for the crew"),
         lander_classes=_c("users_guide", "p. 4", "Increase CLPS payload mass capability to 8MT",
                           text="robotic landers growing to 8 t; crew landers"),
         position_knowledge_m=_c("scan_paper", "p. 3, Table 3", "Position knowledge, surface: 10 m", value=10,
                                 note="absolute, 3D, RSS, 3 sigma")),
]

# PLAN-phase7 section 14.5, each line with the source entries of the scenario pack that carry NASA's words.
PLAN_NOTES = [
    ("haulers", "Cargo rovers: about 2,000 kg of cargo and carrier on pallets in Phase 2; modules of about 4,000 kg in "
     "Phase 3. The Lunar Terrain Vehicle carries 800 kg without crew at full performance and 1,600 kg at reduced "
     "performance.", ["NTRS_6979", "WS25_LM"]),
    ("lander_classes", "Lander classes in NASA's words: 500 kg; three tonnes; five to eight tonnes; 15 to 100 tonnes.",
     ["POD_landers"]),
    ("driving_from_earth", "Driven from Earth, a rover covers about 1 km a day before its autonomous driving is checked "
     "out and up to 6 km a day after; one battery charge lasts 10 km.", ["NTRS_0972", "LTV_PROGRESS"]),
    ("links", "A polar site sees Earth directly 17 to 43 % of the time; one relay satellite raises that to 80 to 86 %.",
     ["ESPER25"]),
    ("darkness", "Darkness and cold last 300 hours or more.", ["DC1"]),
    ("first_crew", "The first crew on the surface: two people, six or seven days.", ["IGN1_s18"]),
    ("pallets", "Hauling cargo on pallets is hoped for at the beginning of Phase 2. Landers unload their own cargo; "
     "rovers are not required to load themselves.", ["POD_pallets", "NTRS_0972"]),
    ("pads", "A landing site with a lander left on it cannot be used again unless the lander is moved.", ["NTRS_8640"]),
]


def _cites(ids, sources):
    return [dict(id=i, **sources[i]) for i in ids]


def build() -> dict:
    packs = {ph: B.build(ph)[1] for ph in (1, 2, 3)}
    sources = {}
    for ph in (1, 2, 3):
        sources.update(packs[ph]["mb"]["sources"])
    by_year = {y: s + t + h + c for y, _, s, t, h, c in YEARS}
    phases = []
    for p in PHASES:
        q = dict(p)
        a, b = p["years"]
        q["landings_by_year"] = _c("ignition_slides", {1: "slide 17", 2: "slide 27", 3: "slide 36"}[p["phase"]], BY_EYE,
                                   values={str(y): by_year[y] for y in range(a, b + 1)})
        if sum(q["landings_by_year"]["values"].values()) != p["landings"]["value"]:
            raise SystemExit(f"phase {p['phase']}: the yearly landings do not add to the phase total")
        mb = packs[p["phase"]]["mb"]
        q["scenario"] = {"pack": mb["pack"], "year": mb["year"], "file": f"data/scenarios/{mb['pack']}.json",
                         "landings_in_year": sum(v["count"] for v in mb["landers"].values()),
                         "cargo_kg_in_year": mb["values"]["cargo_kg_per_year"]["value"],
                         "fleet": mb["values"]["fleet"]["value"],
                         "note": "one year of the phase as our simulator runs it; the values table below gives every "
                                 "number with its source and its flag"}
        phases.append(q)
    keys = list(packs[2]["mb"]["values"])
    for ph in (1, 3):
        keys += [k for k in packs[ph]["mb"]["values"] if k not in keys]
    values = []
    for k in keys:
        rows = {packs[ph]["mb"]["pack"]: packs[ph]["mb"]["values"].get(k) for ph in (1, 2, 3)}
        have = [r for r in rows.values() if r]
        ids = list(dict.fromkeys(i for r in have for i in r["sources"]))
        row = {"key": k, "unit": have[0]["unit"],
               "by_pack": {n: (None if r is None else {x: r[x] for x in ("value", "flag", "sweep") if x in r})
                           for n, r in rows.items()},
               "used_by": have[0]["used_by"],
               "old_default": list(dict.fromkeys(json.dumps(r.get("old_default"), ensure_ascii=False) for r in have)),
               "notes": list(dict.fromkeys(r["note"] for r in have if r.get("note"))),
               "cites": _cites(ids, sources)}
        row["old_default"] = [json.loads(x) for x in row["old_default"] if x != "null"]
        values.append(row)
    return {
        "format": "lunarhaul-moon-base-plan", "version": 1, "as_of": "2026-12-05",
        "made_by": "tools/moonbase/site_data.py (B-129 part 1)",
        "note": "NASA's Moon Base plan by phase, and beside it the numbers our Moon Base scenarios (MB-1, MB-2, MB-3) "
                "use. Every number is NASA's unless its flag says Inferred or Assumed. NASA's words were recorded in "
                "research notes 01 and 06 to 09 (research_notes/Moon Base/); this file copies them from the notes. "
                "The landings of each year were counted by eye from picture slides that have no legend; which icon "
                "is which lander is inferred.",
        "flags": {"Spec": "NASA prints this number", "Inferred": "worked out by us from NASA's numbers",
                  "Assumed": "NASA prints no number; ours, with the range we sweep",
                  "Modelled": "the result of a modelling rule of ours"},
        "documents": DOCUMENTS,
        "phases": phases,
        "dates_differ": {"text": "NASA's web pages put the phase boundaries at 2029 and 2032; the year-by-year slides "
                                 "and the SCaN paper use 2026-2028, 2029-2032 and 2033 onward. We use the slides.",
                         "sources": ["about_page", "ignition_slides", "scan_paper"]},
        "counts_differ": _c("release_26_025", "web page",
                            "an accelerated CLPS cadence, targeting up to 30 robotic landings starting in 2027",
                            text="NASA's own numbers disagree in places: the User's Guide prints 21 landings for "
                                 "Phase 1, a news release speaks of up to 30 robotic landings starting in 2027. We "
                                 "use the slides and the User's Guide.", read=N07 + " section 2 (the release of 24 March 2026)"),
        "year_table": {"doc": "ignition_slides", "page": "slides 17, 27 and 36",
                       "quote": "picture slides; the counts were read by eye, the icons have no legend",
                       "read": N01 + " section 2.3",
                       "columns": ["year", "launches", "small_lander", "two_box_lander", "three_box_lander",
                                   "lander_with_crew"],
                       "rows": [list(r) for r in YEARS],
                       "icon_meaning_inferred": {"small_lander": "500 kg class", "two_box_lander": "3 t, later 5 t and "
                                                 "8 t class", "three_box_lander": "heavy class, 15 t or more",
                                                 "lander_with_crew": "crew lander"},
                       "check": "the icons of each phase add to the printed 21, 24 and 28 landings; the launches of "
                                "Phase 1 add to 24 where the headline says 25, which NASA does not explain"},
        "plan_notes": [{"key": k, "text": t, "cites": _cites(ids, sources)} for k, t, ids in PLAN_NOTES],
        "values": values,
    }


def _dump(d) -> str:
    return json.dumps(d, indent=1, ensure_ascii=False) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["write", "check"])
    a = ap.parse_args()
    text = _dump(build())
    if a.cmd == "write":
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print(f"{os.path.relpath(OUT, ROOT)}: {len(text.encode('utf-8')) / 1024:.1f} kB")
    else:
        with open(OUT, encoding="utf-8") as f:
            same = f.read() == text
        print("the file on disk is what the generator writes" if same else "the file on disk DIFFERS from the generator")
        sys.exit(0 if same else 1)
