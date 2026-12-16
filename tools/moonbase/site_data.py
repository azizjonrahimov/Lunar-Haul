"""B-129 part 1: data/site/moon_base_plan.json, NASA's Moon Base plan by phase for the site's Moon Base page.

    python tools/moonbase/site_data.py write        writes data/site/moon_base_plan.json
    python tools/moonbase/site_data.py check        rebuilds in memory and compares with the file on disk
    (--only plan | runs | safety; `runs` is data/site/moon_base_runs.json from E63, E63b, E64, E65 and E70 (the
    blocks `safe_return` and `load_ladder`; their keys are in data/site/moon_base_runs.README.md); `safety` is
    data/site/landing_safety_runs.json from E61 and E62: pad siting by route distance, wall heights, the two closure
    rules; its keys are in data/site/landing_safety_runs.README.md)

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


OUT_RUNS = os.path.join(ROOT, "data", "site", "moon_base_runs.json")
RESULT_FILES = {"E63": "E63_moon_base.json", "E63b": "E63b_marketplace_ablations.json", "E64": "E64_fleet_sizing.json",
                "E65": "E65_safe_return.json"}
E70_FILE = "E70_load_ladder.json"
RULES = [("inhouse", "In-house fleets", "each owner moves only its own cargo with its own vehicles"),
         ("random", "Random allocation", "a free vehicle takes any waiting item it can carry, chosen at random"),
         ("pooled_greedy", "Pooled, nearest first", "all vehicles serve all owners; each takes the best next item"),
         ("batched", "Batched assignment", "all vehicles serve all owners; items and vehicles are matched together"),
         ("marketplace", "Marketplace", "vehicles bid for jobs; loads are bundled and heavy items get a pair"),
         ("bound", "Bound: twelve haulers, no faults", "the marketplace on a fleet no cargo of the pack can saturate")]
ABLATION_LABELS = {"no_bundling": "no bundling", "no_backhaul": "no return loads", "no_night": "no night rule",
                   "no_priority": "no priority weights", "no_consolidate": "no consolidation",
                   "no_anticipate": "no anticipation"}


def _mlh(x, nd):
    return {"mean": round(x["mean"], nd), "lo": round(x["lo"], nd), "hi": round(x["hi"], nd)}


def _pair(r, nd=2):
    side = "lower" if r["hi"] < 0 else "higher" if r["lo"] > 0 else "no difference shown"
    return {"diff": round(r["diff"], nd), "lo": round(r["lo"], nd), "hi": round(r["hi"], nd),
            "ratio": round(r["ratio"], 3), "ratio_lo90": round(r["ratio_lo90"], 3), "ratio_hi90": round(r["ratio_hi90"], 3),
            "seeds": r["n"], "reading": side}


def _pct(r, key="ratio", lo="ratio_lo", hi="ratio_hi"):
    return {"mean": round(100 * r[key], 1) + 0.0, "lo": round(100 * r[lo], 1) + 0.0, "hi": round(100 * r[hi], 1) + 0.0}


def _sg(v: float) -> str:
    """A signed number with one decimal; zero without a sign."""
    return "0.0" if round(v, 1) == 0 else f"{v:+.1f}"


def _split(c) -> dict:
    """Strandings of one arm: how many, in how many seeds, and how many were in a job that had a repair."""
    n, rep_ = c["strandings"], c["strandings_with_a_repair"]
    seeds = c["seeds_with_a_stranding"]
    return {"seeds_with_a_stranding": len(seeds) if isinstance(seeds, list) else seeds, "strandings": n,
            "with_a_repair": rep_, "without_a_repair": n - rep_}


def _safe_return(e65: dict, e63b: dict, ph: dict) -> dict:
    """E65 (H22) for the Moon Base page. Every number is read from results/E65_safe_return.json; the cost of the
    marketplace's own night check is E63b's. The sentences are written from the values and say something else
    when the values change; where a sentence would no longer be true the build stops."""
    h, cells, pairs, more = e65["H22"], e65["cells"], e65["pairs"], e65["seeds_31_to_1030"]
    packs = list(h["per_pack"])
    if h["overall"] not in ("supported", "not supported", "not testable"):
        raise SystemExit(f"E65: unknown verdict {h['overall']!r}")
    by_pack, said = [], []
    for p in packs:
        r, q = h["per_pack"][p], pairs["the registered pair"][p]
        c, alt = q["urgent_delay_cens_h"], r["description_same_landing_outcomes_only"]
        left = sum(q["rule_strandings_in_those_seeds"].values())
        if r["testable"] and (left == 0) != r["clause_no_stranding_where_the_baseline_has_one"]:
            raise SystemExit(f"E65 {p}: the first clause does not fit the strandings left")
        row = {"pack": p, "verdict": r["verdict"], "testable": r["testable"],
               "why_not_testable": r.get("why_not_testable"),
               "seeds_where_the_baseline_strands": r["seeds_where_the_baseline_strands"],
               "the_rule_refused_a_job_in_seeds": q["seeds_in_which_the_rule_refused_a_job"],
               "clause_no_stranding_left": r["clause_no_stranding_where_the_baseline_has_one"],
               "strandings_left_in_those_seeds": left,
               "clause_cost_below_5_percent": r["clause_cost_below_5_percent"],
               "urgent_delay_h": {"baseline": round(c["b_mean"], 2), "with_the_rule": round(c["a_mean"], 2)},
               "cost_pct": {**_pct(c), "hi90": round(100 * c["ratio_hi90"], 1) + 0.0, "limit": 5.0, "seeds": c["n"]},
               "cost_pct_same_landing_outcomes_only": {
                   "status": "description", "seeds_left_out": alt["seeds_left_out"],
                   "mean": round(100 * alt["cost_relative"], 1) + 0.0, "lo": round(100 * alt["cost_lower_95"], 1) + 0.0,
                   "hi": round(100 * alt["cost_upper_95"], 1) + 0.0}}
        by_pack.append(row)
        cost = (f"urgent cargo waits {abs(row['cost_pct']['mean']):.1f} % "
                f"{'longer' if row['cost_pct']['mean'] > 0 else 'less' if row['cost_pct']['mean'] < 0 else 'longer or less'} "
                f"(95 % interval {_sg(row['cost_pct']['lo'])} to {_sg(row['cost_pct']['hi'])} %; the limit was +5 %)")
        if not r["testable"]:
            said.append(f"{ph[p]}: not testable, {r['why_not_testable']}.")
        else:
            said.append(f"{ph[p]}: {r['verdict']}. The rule left {left} stranding{'s' if left != 1 else ''} in the "
                        f"seed{'s' if len(r['seeds_where_the_baseline_strands']) != 1 else ''} where the baseline has "
                        f"one, and {cost}.")
    # strandings in both arms, split by a repair in the job
    s30 = [{"pack": p, "baseline": _split(cells[f"{p};base"]), "with_the_rule": _split(cells[f"{p};sr"]),
            "under_the_rule_only_in_seeds": sorted(int(k) for k in pairs["the registered pair"][p]["rule_strandings_in_other_seeds"])}
           for p in packs]
    s1000 = [{"pack": p, "seeds": more[f"{p};base"]["seeds"], "baseline": _split(more[f"{p};base"]),
              "with_the_rule": _split(more[f"{p};sr"]),
              "under_the_rule_only_in_seeds": sorted(int(k) for k in more[f"{p};pair"]["rule_strandings_in_other_seeds"]),
              "cost_pct": _pct(more[f"{p};pair"]["urgent_delay_cens_h"])} for p in packs]
    tot = lambda rows, arm, k: sum(r[arm][k] for r in rows)  # noqa: E731
    left_plain = []
    for label, rows in (("seeds 1 to 30", s30), ("seeds 31 to 1,030", s1000)):
        b, w = tot(rows, "baseline", "strandings"), tot(rows, "with_the_rule", "strandings")
        b0, w0 = tot(rows, "baseline", "without_a_repair"), tot(rows, "with_the_rule", "without_a_repair")
        tail = ("every one in a job that had a repair" if w0 == 0 and w else
                f"{w0} of them in a job without a repair" if w else "none")
        left_plain.append(f"On {label}: {b} strandings in the baseline ({b - b0} in a job that had a repair, {b0} "
                          f"without); {w} with the rule, {tail}.")
    all_repair = all(tot(rows, "with_the_rule", "without_a_repair") == 0 for rows in (s30, s1000))
    # the marketplace's own night check (E63b's rule "marketplace_no_night", run again in E65 with its strandings)
    off = {c["pack"]: c for c in e63b["cells"] if c["rule"] == "marketplace_no_night"}
    own = []
    for p in packs:
        a, b = cells[f"{p};nonight"], cells[f"{p};base"]
        d = off[p]["minus_full_marketplace"]["urgent_delay_cens_h"]
        if abs(a["urgent_delay_cens_h"]["mean"] - off[p]["urgent_delay_cens_h"]["mean"]) > 1e-9:
            raise SystemExit(f"E65 {p}: the arm without the night check is not E63b's stored cell")
        own.append({"pack": p, "without_the_check": _split(a), "with_the_check": _split(b),
                    "without_minus_with_h": _pair(d),
                    "e65_rule_on_top_of_no_check": {**_split(cells[f"{p};nonight_sr"]),
                                                    "cost_pct": _pct(pairs["the marketplace's own night check off"][p]["urgent_delay_cens_h"])}})
    shown = [r["without_minus_with_h"]["reading"] for r in own]
    own_plain = ("The marketplace already had a night check: it does not award a job whose planned time ends after "
                 "dark. Without it the marketplace strands in " + " / ".join(str(r["without_the_check"]["seeds_with_a_stranding"]) for r in own)
                 + " seeds of 30 (Phase 1 / 2 / 3), with it in " + " / ".join(str(r["with_the_check"]["seeds_with_a_stranding"]) for r in own)
                 + ("; the delay of urgent cargo shows no difference in any phase." if all(x == "no difference shown" for x in shown)
                    else "; the delay of urgent cargo differs in: " + ", ".join(ph[r["pack"]] for r in own if r["without_minus_with_h"]["reading"] != "no difference shown") + "."))
    rep_rows = []
    for p in packs:
        q, c = pairs["with one repair time a vehicle"][p], cells[f"{p};sr_repair"]
        rep_rows.append({"pack": p, "baseline": _split(cells[f"{p};base"]), "with_the_allowance": _split(c),
                         "jobs_refused_per_seed": round(c["refused_jobs"]["mean"], 1),
                         "cost_pct": _pct(q["urgent_delay_cens_h"])})
    costs = [r["cost_pct"]["mean"] for r in rep_rows]
    none_left = all(r["with_the_allowance"]["strandings"] == 0 for r in rep_rows)
    rep_plain = (f"With one repair time (24 h) for every vehicle in the estimate "
                 + ("no stranding is left in any phase" if none_left else
                    "strandings left: " + " / ".join(str(r["with_the_allowance"]["strandings"]) for r in rep_rows))
                 + f", and urgent cargo waits {min(costs):.0f} to {max(costs):.0f} % longer.")
    if min(costs) <= 0:
        raise SystemExit("E65: the repair allowance no longer costs delay in every phase; rewrite its sentence")
    return {
        "experiment": "E65", "hypothesis": "H22", "registered": e65["registered"],
        "seeds": "1 to 30 for the test; 31 to 1,030 for counts",
        "the_rule": e65["definitions"]["rule"], "safe_estimate": e65["definitions"]["safe_estimate"],
        "stranding": e65["definitions"]["stranding"],
        "baseline_note": e65["the_baseline_already_carries_a_weaker_night_rule"],
        "h22": {"verdict": h["overall"], "rule": h["rule"], "by_pack": by_pack,
                "plain": h["overall"].capitalize() + ". " + " ".join(said)},
        "strandings": {"what": "a stranding: a job still running when the night begins; the vehicle stands the "
                               "whole night (106.3 h), nothing is lost. with_a_repair: the job had a repair of 24 h",
                       "seeds_1_to_30": s30, "seeds_31_to_1030": {"status": "description (counts)", "rows": s1000},
                       "every_stranding_left_had_a_repair": all_repair, "plain": " ".join(left_plain)},
        "marketplace_night_check": {"status": "description (E63b and E65)", "rows": own, "plain": own_plain},
        "repair_allowance": {"status": "description, not the registered rule", "rows": rep_rows, "plain": rep_plain},
        "two_readings": e65["definitions"]["two_readings"],
    }


def _neg(r) -> dict:
    """A pair stored as a minus b, turned to b minus a (no ratio: its baseline would change)."""
    side = "lower" if -r["lo"] < 0 else "higher" if -r["hi"] > 0 else "no difference shown"
    return {"diff": round(-r["diff"], 2), "lo": round(-r["hi"], 2), "hi": round(-r["lo"], 2), "seeds": r["n"],
            "reading": side}


def _e70_source() -> dict:
    with open(os.path.join(ROOT, "results", E70_FILE), encoding="utf-8") as f:
        e = json.load(f)
    return {"file": f"results/{E70_FILE}", "made": e["made"], "code": e["code"]}


def _load_ladder() -> dict:
    """E70 (PREREG7 section 25) for the Moon Base page: every number is read from results/E70_load_ladder.json."""
    with open(os.path.join(ROOT, "results", E70_FILE), encoding="utf-8") as f:
        e = json.load(f)
    if not e["pins"]["all_equal"] or e["compute"]["runs"] != 9 * 7 * 30:
        raise SystemExit("E70: the table is not complete or its pin failed")
    C = {(c["m"], c["rule"], c["arm"]): c for c in e["cells"]}
    P = e["pairs_marketplace_minus"]
    rd = e["reading"]
    rows = []
    for m in e["rungs"]:
        mk, ra, ih = C[(m, "marketplace", "base")], C[(m, "random", "base")], C[(m, "inhouse", "base")]
        pr = P["random"][str(m)]
        rows.append({
            "m": m, "landings_a_year": 7 * m, "cargo_t_a_year": round(37.5 * m, 1),
            "urgent_items_a_year": round(mk["urgent_items"]["mean"]),
            "marketplace": {"busy_pct": _mlh({k: 100 * mk["utilisation"][k] for k in ("mean", "lo", "hi")}, 1),
                            "urgent_delay_h": _mlh(mk["urgent_delay_cens_h"], 1),
                            "delivered_share": round(mk["delivered_share"]["mean"], 3),
                            "cannot_keep_up": mk["mark"]["cannot_keep_up"]},
            "random": {"busy_pct": _mlh({k: 100 * ra["utilisation"][k] for k in ("mean", "lo", "hi")}, 1),
                       "urgent_delay_h": _mlh(ra["urgent_delay_cens_h"], 1),
                       "delivered_share": round(ra["delivered_share"]["mean"], 3),
                       "cannot_keep_up": ra["mark"]["cannot_keep_up"]},
            "inhouse": {"urgent_delay_h": _mlh(ih["urgent_delay_cens_h"], 1),
                        "delivered_share": round(ih["delivered_share"]["mean"], 3),
                        "cannot_keep_up": ih["mark"]["cannot_keep_up"]},
            "marketplace_minus_random_h": _pair(pr["urgent_delay_cens_h"]), "read": pr["read"]})
    cross = rd["crossover_m"]
    u = rd.get("utilisation_at_the_crossover") or {}
    if cross is None:
        plain = rd["sentence"]
    else:
        d = P["random"][str(cross)]["urgent_delay_cens_h"]
        top = [m for m in e["rungs"] if m > cross]
        lo_m = (rd.get("located_between") or [None])[0]
        plain = (f"At NASA's pace the four rovers are idle more than 99 % of the year, and choosing a rover at random "
                 f"gets urgent cargo there as fast as the marketplace or faster. The marketplace only pulls ahead when "
                 f"the base gets {'between ' + str(lo_m) + ' and ' if lo_m else ''}{cross} times as many landings: at "
                 f"{cross} times the rovers are busy about {100 * u['marketplace']['mean']:.0f} % of the year and the "
                 f"marketplace is {abs(d['diff']):.1f} hours faster. "
                 + (f"At {top[0]} times the four rovers cannot keep up under any rule. " if top else "")
                 + "No number above one times is NASA's plan.")
    f8 = e["forecast_item8"]
    nf = e["no_failure_arm_marketplace_minus_random"]
    return {
        "experiment": "E70", "registered": e["registered"], "status": e["status"],
        "not_nasas_plan": e["not_nasas_plan"],
        "what": "the third phase (four logistics rovers) with its landings a year multiplied by m; the cargo of a "
                "landing is unchanged. A rung is read only where neither the marketplace nor random allocation "
                "'cannot keep up' (the waiting cargo grows by at least 1 % of a day's landed cargo a day, interval "
                "above zero)",
        "rows": rows,
        "crossover": {"m": cross, "located_between": rd.get("located_between"),
                      "busy_pct": {r: _mlh({k: 100 * v[k] for k in ("mean", "lo", "hi")}, 1) for r, v in u.items()},
                      "is_the_highest_rung_read": rd.get("crossover_is_the_highest_rung_read"),
                      "first_rung_that_cannot_keep_up": rd["first_rung_marked"], "sentence": rd["sentence"]},
        "forecast": {"status": "written before any run (PREREG7 section 25 item 8)",
                     "clauses": [{"id": k, "forecast": f8[k]["forecast"], "held": f8[k]["held"]} for k in "abcde"]},
        "plain": plain,
        "descriptions_not_tests": {
            "no_landing_fails": {"what": "the same pair with every landing successful, so both rules have the same "
                                         "cargo on every seed",
                                 "rows": [{"m": int(m), "marketplace_minus_random_h": _pair(v["urgent_delay_cens_h"]),
                                           "read": v["read"]} for m, v in nf.items()]},
            "marketplace_without_its_night_check": {
                "rows": [{"m": int(m), "without_minus_with_h": _neg(v["urgent_delay_cens_h"]),
                          "more_strandings_a_year": round(-v["night_strandings"]["diff"], 1), "read": v["read"]}
                         for m, v in P["marketplace_no_night"].items()]},
            "pooled_greedy": {"rows": [{"m": int(m), "marketplace_minus_pooled_h": _pair(v["urgent_delay_cens_h"]),
                                        "read": v["read"]} for m, v in P["pooled_greedy"].items()]}},
    }


RUNS_README = """# data/site/moon_base_runs.json

Written by `python tools/moonbase/site_data.py write --only runs` from results/E63_moon_base.json,
results/E63b_marketplace_ablations.json, results/E64_fleet_sizing.json, results/E65_safe_return.json and
results/E70_load_ladder.json; `site_data.py check --only runs` compares the file (and this README) with what the generator writes. Format
"lunarhaul-moon-base-runs", version 1. The blocks `packs`, `rules`, `dispatch`, `fleet`, `limits` and
`descriptions_not_tests` are as before (E63, E63b, E64). Intervals are 95 % unless a key says 90.

## safe_return (E65, hypothesis H22; added by B-141)

A dispatch rule that refuses a job if, on a cautious estimate, a vehicle would not be back before the night begins
or would need more than one charge. Tested on top of the marketplace of E63, which already has a weaker night check.

| key | what |
|---|---|
| `the_rule`, `safe_estimate`, `stranding`, `baseline_note` | the definitions, in the words of the results file |
| `h22.verdict` | "supported", "not supported" or "not testable", overall |
| `h22.by_pack[]` | one row a pack: `verdict`, `testable`, `why_not_testable`, `seeds_where_the_baseline_strands`, `the_rule_refused_a_job_in_seeds`, `clause_no_stranding_left` (true, false, or null when not testable), `strandings_left_in_those_seeds`, `clause_cost_below_5_percent`, `urgent_delay_h.baseline` and `.with_the_rule`, `cost_pct` (`mean`, `lo`, `hi` in per cent of the baseline's urgent delay; `hi90`; `limit` 5) |
| `h22.by_pack[].cost_pct_same_landing_outcomes_only` | a description beside `cost_pct`: the same over the seeds in which both arms had the same landing outcomes (`seeds_left_out`) |
| `h22.plain` | the verdict in one line a pack |
| `strandings.seeds_1_to_30[]` | a pack: `baseline` and `with_the_rule`, each with `seeds_with_a_stranding`, `strandings`, `with_a_repair`, `without_a_repair`; `under_the_rule_only_in_seeds` |
| `strandings.seeds_31_to_1030.rows[]` | the same over 1,000 more seeds (a description), with `seeds` and `cost_pct` |
| `strandings.every_stranding_left_had_a_repair` | true when no stranding under the rule is in a job without a repair |
| `marketplace_night_check.rows[]` | a pack: the marketplace `without_the_check` and `with_the_check` (strandings as above), `without_minus_with_h` (urgent delay, E63b; `reading`), and `e65_rule_on_top_of_no_check` |
| `repair_allowance.rows[]` | a pack: the variant whose estimate adds one repair time for every vehicle: strandings, `jobs_refused_per_seed`, `cost_pct` |
| `two_readings` | the two places where a definition can be read two ways (PREREG7 section 22) |

Everything but `h22` is a description and decides nothing; each block says so in `status`.

## load_ladder (E70, a description with a forecast; added by B-143)

The third phase with its landings a year multiplied by m = 1, 2, 4, ... 256 (the cargo of a landing unchanged), to
find how busy the base must be before the marketplace beats random allocation. No number above m = 1 is NASA's plan.

| key | what |
|---|---|
| `rows[]` | one rung: `m`, `landings_a_year`, `cargo_t_a_year`, `urgent_items_a_year`; for `marketplace` and `random`: `busy_pct` (share of the year the vehicles work, %), `urgent_delay_h`, `delivered_share`, `cannot_keep_up`; `inhouse` the same without `busy_pct`; `marketplace_minus_random_h` (as the other pairs, with `reading`); `read` (false where either rule cannot keep up) |
| `crossover` | `m` (the smallest rung read from which every rung read has the marketplace ahead; null if none), `located_between` (the rung below and the rung), `busy_pct` of both rules there, `is_the_highest_rung_read`, `first_rung_that_cannot_keep_up` by rule, `sentence` |
| `forecast.clauses[]` | the five clauses written before any run, each with `held` (true, false or null) |
| `plain` | the finding in a few sentences for the page |
| `descriptions_not_tests` | `no_landing_fails` (the pair with no failed landing), `marketplace_without_its_night_check` (`without_minus_with_h`, `more_strandings_a_year`), `pooled_greedy`; each a row a rung with `read` |
"""


def build_runs() -> dict:
    """The small file of E63, E63b, E64 and E65 for the Moon Base page: every number is read from the results files."""
    R = {}
    for k, name in RESULT_FILES.items():
        with open(os.path.join(ROOT, "results", name), encoding="utf-8") as f:
            R[k] = json.load(f)
        if not R[k]["complete"]:
            raise SystemExit(f"results/{name} is not complete")
    e63, e63b, e64, e65 = R["E63"], R["E63b"], R["E64"], R["E65"]
    plan = build()
    packs = [{"id": p["scenario"]["pack"], "phase": p["phase"], "year": p["scenario"]["year"],
              "landings": p["scenario"]["landings_in_year"], "cargo_kg": p["scenario"]["cargo_kg_in_year"],
              "vehicles": len(p["scenario"]["fleet"])} for p in plan["phases"]]
    ph = {p["id"]: f"Phase {p['phase']}" for p in packs}
    cells = [{"pack": c["pack"], "rule": c["rule"], "urgent_delay_h": _mlh(c["urgent_delay_cens_h"], 1),
              "within_24h": _mlh(c["urgent_within24"], 3), "cost_per_kg_usd": _mlh(c["cost_per_kg_usd"], 0),
              "urgent_never_delivered_per_year": round(c["urgent_undelivered"]["mean"], 2)} for c in e63["cells"]]
    pairs = []
    for pack, v in e63["pairs"].items():
        for key, other in (("marketplace_minus_inhouse", "inhouse"), ("marketplace_minus_random", "random"),
                           ("marketplace_minus_bound", "bound")):
            pairs.append({"pack": pack, "a": "marketplace", "b": other, "unit": "h", **_pair(v[key])})
    # the sentences are written from the unrounded values of the results file (rounded once, where printed)
    by = {(q["pack"], q["b"]): {**e63["pairs"][q["pack"]][f"marketplace_minus_{q['b']}"], "pack": q["pack"],
                                "reading": q["reading"]} for q in pairs}
    h20 = e63["hypotheses"]["H20"]
    clauses = []
    for pack in ("MB-2", "MB-3"):
        q = by[(pack, "inhouse")]
        clauses.append({"pack": pack, "clause": "a", "supported": h20["by_pack"][pack]["supported"],
                        "plain": f"{ph[pack]}: with the marketplace urgent cargo waits {abs(q['diff']):.1f} h "
                                 f"{'less' if q['diff'] < 0 else 'more'} than with in-house fleets "
                                 f"(95 % interval {q['lo']:+.1f} to {q['hi']:+.1f} h)."})
    q = by[("MB-1", "inhouse")]
    clauses.append({"pack": "MB-1", "clause": "b", "supported": h20["by_pack"]["MB-1"]["supported"],
                    "plain": f"{ph['MB-1']}: we expected the two to be equal within 10 %. The marketplace is "
                             f"{abs(100 * q['ratio']):.0f} % {'faster' if q['ratio'] < 0 else 'slower'} (90 % interval "
                             f"{100 * q['ratio_lo90']:+.0f} % to {100 * q['ratio_hi90']:+.0f} %), so they are "
                             f"{'equal within 10 %' if h20['by_pack']['MB-1']['supported'] else 'not equal'}."})
    rand = [by[(p["id"], "random")] for p in packs]
    words = {"lower": "the marketplace is faster", "higher": "random allocation is faster",
             "no difference shown": "no difference shown"}
    n_mk, n_rd = (sum(q["reading"] == r for q in rand) for r in ("lower", "higher"))
    lead = ("a vehicle that takes a random item it can carry is as fast or faster" if not n_mk else
            f"the marketplace is faster in {n_mk} phase{'s' if n_mk > 1 else ''} of {len(rand)}, random allocation "
            f"in {n_rd}")                  # written from the readings (engine revision 8 changed Phase 2; E78)
    against = (f"Against our own marketplace: {lead}. "
               + " ".join(f"{ph[q['pack']]}: {words[q['reading']]} ({q['diff']:+.1f} h, {q['lo']:+.1f} to {q['hi']:+.1f})."
                          for q in rand))
    # the stricter table: backlog bounded and nothing set aside
    need, never = e64["smallest_fleet_that_keeps_up_and_lifts_everything"], e64["set_aside_share_where_never"]["by_pack"]
    payloads = sorted({c["payload_kg"] for c in e64["cells"]})
    table = [{"pack": p["id"], "payload_kg": kg, "haulers": need[p["id"]][str(kg)],
              "set_aside_share": None if never[p["id"]][str(kg)] is None else round(never[p["id"]][str(kg)], 3)}
             for p in packs for kg in payloads]
    h21 = e64["hypotheses"]["H21"]

    def slope(c, key):
        return _mlh(c[key], 2)
    h21_cells = [{"payload_kg": int(k), "haulers": c["n"], "backlog_slope_kg_per_day": slope(c, "backlog_slope_kg_day"),
                  "with_set_aside_cargo_kg_per_day": slope(c, "backlog_all_slope_kg_day"),
                  "set_aside_share": round(c["set_aside_share"]["mean"], 3),
                  "keeps_up": c["backlog_slope_kg_day"]["lo"] <= 0.0,
                  "keeps_up_with_set_aside_counted": h21["second_reading"]["by_payload"][k]}
                 for k, c in h21["cells"].items()]
    main = next(c for c in h21_cells if c["payload_kg"] == 2000)
    light = next(c for c in h21_cells if c["payload_kg"] == 1500)
    s_main = h21["cells"]["2000"]["backlog_slope_kg_day"]
    s_light = h21["cells"]["1500"]["backlog_all_slope_kg_day"]
    share_light = h21["cells"]["1500"]["set_aside_share"]["mean"]
    h21_plain = (f"{h21['verdict'].capitalize()}, read both ways. Four haulers of 2,000 kg keep up with Phase 3's cargo: "
                 f"the cargo waiting at the landers changes by {s_main['mean']:+.2f} kg a day over the last nine months "
                 f"(95 % interval {s_main['lo']:+.2f} to {s_main['hi']:+.2f}) and nothing is too heavy for them. "
                 f"Four haulers of 1,500 kg {'keep up' if light['keeps_up_with_set_aside_counted'] else 'fail'} when "
                 f"the cargo they cannot lift is counted: {100 * share_light:.0f} % of the year's cargo "
                 f"is too heavy for a pair of them, and with it the waiting cargo grows by {s_light['mean']:.1f} kg a "
                 f"day ({s_light['lo']:.1f} to {s_light['hi']:.1f}).")
    # B-141 item 4: what the marketplace's night check changes in the delay of urgent cargo (E63b), said from the
    # file: the marketplace with the check off less the full marketplace, in each pack
    if "night is on" not in e63["notes"][2] or "only the marketplace" not in e63["notes"][2]:
        raise SystemExit("results/E63_moon_base.json: the note on the layers no longer says that the night is on and "
                         "that only the marketplace checks it; rebuild it (run_e63.py table --exp E63)")
    nn = {c["pack"]: _pair(c["minus_full_marketplace"]["urgent_delay_cens_h"]) for c in e63b["cells"]
          if c["rule"] == "marketplace_no_night"}
    if sorted(nn) != [p["id"] for p in packs]:
        raise SystemExit("E63b: the marketplace without its night check is not there for every pack")
    moved = [ph[k] for k in sorted(nn) if nn[k]["reading"] != "no difference shown"]
    night_check = ("Without that check the delay of urgent cargo shows no difference in any phase ("
                   + ", ".join(f"{nn[k]['diff']:+.2f} h" for k in sorted(nn)) + ")." if not moved else
                   "Without that check the delay of urgent cargo differs in " + ", ".join(moved) + ".")
    layers, idle = e63["notes"][2].rsplit(" The vehicles are idle", 1)      # the check's sentence goes beside the rule
    m3 = e63b["item_masses"]["MB-3"]
    last = m3["last_item_of_a_landing"]
    limits = [
        e63["notes"][1],
        f"The last item of a landing takes what is left of the lander's load. In Phase 3 that item was as heavy as "
        f"{last['max_kg']:,.0f} kg ({last['above_one_vehicle']} of {last['items']} such items in {m3['seeds']} seeds "
        f"were above the {m3['one_vehicle_lifts_kg']:,.0f} kg one rover lifts); with the cargo modules this is why "
        f"Phase 3 needs two rovers of 2,000 kg and not one.",
        layers + " " + night_check + " The vehicles are idle" + idle + " " + e63["notes"][0],
    ]
    abl = []
    for c in e63b["cells"]:
        if c["rule"] == "marketplace":
            continue
        key = c["rule"].replace("marketplace_", "")
        abl.append({"pack": c["pack"], "switched_off": key, "label": ABLATION_LABELS[key],
                    "seeds_identical_to_the_full_marketplace": c["seeds_identical_to_the_full_marketplace"],
                    "minus_full_marketplace_h": _pair(c["minus_full_marketplace"]["urgent_delay_cens_h"]),
                    "minus_random_h": _pair(c["minus_random"]["urgent_delay_cens_h"])})
    radio = [{"pack": pack, "owners_alone_h": _mlh(v["owners_alone_on_the_moon"]["urgent_delay_cens_h"], 1),
              "robots_auction_h": _mlh(v["robots_auction"]["urgent_delay_cens_h"], 1),
              "auction_minus_owners_alone_h": _pair(v["auction_minus_owners_alone"])}
             for pack, v in e63["radio_layer_description"]["by_pack"].items()]
    return {
        "format": "lunarhaul-moon-base-runs", "version": 1, "made_by": "tools/moonbase/site_data.py",
        "sources": dict({k: {"file": f"results/{RESULT_FILES[k]}", "made": R[k]["made"], "code": R[k]["code"]}
                         for k in R}, E70=_e70_source()),
        "note": "Every number here is read from the results files. One simulated year of each phase, 30 seeds, "
                "the same seeds under every rule; intervals are 95 % (percentile bootstrap over seeds) unless a line "
                "says 90 %. Urgent delay is the mean wait of urgent cargo from ready at the lander to delivered; an "
                "urgent item never delivered counts as waiting to the end of the year.",
        "packs": packs,
        "rules": [{"id": i, "label": lab, "plain": plain} for i, lab, plain in RULES],
        "dispatch": {"experiment": "E63", "cells": cells, "pairs": pairs,
                     "finding_against_our_marketplace": against,
                     "h20": {"verdict": h20["verdict"], "rule": h20["rule"], "clauses": clauses,
                             "plain": {"supported": "Supported.", "partly": "Partly supported: ",
                                       "not supported": "Not supported: "}[h20["verdict"]]
                             + " ".join(c["plain"] for c in clauses)}},
        "fleet": {"experiment": "E64", "rule": "marketplace", "payloads_kg": payloads,
                  "how_many_haulers": {"what": "the smallest fleet whose waiting cargo does not grow over the year AND "
                                       "that can lift every item (a pair lifts twice the payload). haulers null = no "
                                       "fleet of up to eight: set_aside_share is then the share of the year's cargo "
                                       "too heavy for a pair", "rows": table},
                  "h21": {"verdict": h21["verdict"], "verdict_with_set_aside_counted": h21["second_reading"]["verdict"],
                          "rule": h21["rule"], "cells": h21_cells, "plain": h21_plain},
                  "notes": e64["notes"]},
        "limits": limits,
        "safe_return": _safe_return(e65, e63b, ph),
        "load_ladder": _load_ladder(),
        "descriptions_not_tests": {
            "radio_layer": {"what": e63["radio_layer_description"]["what"], "rows": radio},
            "marketplace_parts": {"what": e63b["status"], "rows": abl}},
    }

OUT_SAFETY = os.path.join(ROOT, "data", "site", "landing_safety_runs.json")
SAFETY_FILES = {"E61": "E61_pad_siting.json", "E62": "E62_closures.json"}
CLOSURE_RULES = [("terrain", "Hide behind the hill", "a place is closed during a landing or lift-off if a stone thrown from "
                  "the landing circle can fly straight to a 2 m vehicle there (0 to 6 degree launch band); vehicles "
                  "leave for the shelter before the window opens and no job drives through a closed place"),
                 ("radius_200", "Keep 200 m away", "the pad is closed; idle vehicles within 200 m drive to the shelter "
                  "when the window opens"),
                 ("radius_1000", "Keep a kilometre away", "the pad is closed; idle vehicles within 1,000 m drive to the "
                  "shelter when the window opens (the rule of our earlier phases)"),
                 ("radius_2000", "Keep 2 km away", "the same with 2,000 m")]


def _load_safety():
    R = {}
    for k, name in SAFETY_FILES.items():
        with open(os.path.join(ROOT, "results", name), encoding="utf-8") as f:
            R[k] = json.load(f)
        if not R[k]["complete"]:
            raise SystemExit(f"results/{name} is not complete")
    return R


def _siting(e61: dict) -> dict:
    cand = e61["candidates"]
    bands = cand["bands"]
    rows = {r["id"]: r for r in cand["rows"]}
    flag = lambda r, key: "".join("1" if r["state"][b][key] else "0" for b in bands)  # noqa: E731
    table = [[r["id"], r["xy_m"][0], r["xy_m"][1], r["straight_m"], r["route_m"], r["route_min_m"], r["route_max_m"]]
             + [r["exposure_index_max_6m"][b] for b in bands]
             + [flag(r, "every_site_6m"), flag(r, "every_site_own_height")] for r in cand["rows"]]
    counts = e61["counts"]["6 m at every site"]
    with open(os.path.join(ROOT, "data", "site", "landing_safety.json"), encoding="utf-8") as f:
        page = json.load(f)
    sets = e61["engine_pad_sets"]["sets"]
    page_pads = []
    for pd_ in page["pads"]:
        i = pd_["id"]
        if i in rows:
            r = rows[i]
            page_pads.append({"id": i, "straight_m": r["straight_m"], "route_m": r["route_m"],
                              "route_min_m": r["route_min_m"], "route_max_m": r["route_max_m"]})
        elif i in sets["1"]:
            r = sets["1"][i]
            page_pads.append({"id": i, "straight_m": r["straight_m"], "route_m": r["route"]["mean_m"],
                              "route_min_m": r["route"]["min_m"], "route_max_m": r["route"]["max_m"]})
        else:
            page_pads.append({"id": i, "straight_m": None, "route_m": None, "route_min_m": None, "route_max_m": None})
    berm = e61["berm"]
    scans = []
    for key, sc in berm["scans"].items():
        left, circle = key.split(";circle=")
        pad_set, _, pad = left.rpartition(":")
        scans.append({"key": key, "pad": pad, "pad_set_km": pad_set or None, "landing_circle_m": float(circle),
                      "wall_m_every_site_own_height": {b: sc["need"][b]["every_site_own_height_berm_m"] for b in bands},
                      "wall_m_every_site_6m": {b: sc["need"][b]["every_site_6m_berm_m"] for b in bands},
                      "wall_m_by_site_own_height_0_6": {k: v["berm_m_own_height"] for k, v in sc["need"]["0-6"].items()
                                                        if isinstance(v, dict)},
                      "sites_still_with_a_direct_path_behind_nasa_berms_0_6": {
                          h: v["0-6"]["sites_with_a_direct_path_own_height"] for h, v in sc["with_nasa_berms"].items()},
                      "highest_tried_m": sc["highest_tried_m"]})
    need = {x["key"]: x["wall_m_every_site_own_height"]["0-6"] for x in scans}
    n3, n6 = counts["0-3"], counts["0-6"]
    near3, near6 = n3["nearest"][0], n6["nearest"][0]
    within3 = n3["within_1000m_route_mean"]
    h17 = e61["hypotheses"]["H17"]
    verdicts = sorted(set(h17["registered_rule_gives"].values()))
    if within3 and not n6["within_1000m_route_mean"]:
        h17_plain = (f"Partly supported. One candidate pad within 1,000 m of the base by road leaves every base site with "
                     f"no direct path, and only in the 0 to 3 degree band: {near3['id']}, {near3['route_m']:,.0f} m by road "
                     f"({near3['straight_m']:,.0f} m in a straight line). In the registered 0 to 6 degree band the nearest "
                     f"such pad is {near6['route_m']:,.0f} m away by road ({near6['id']}).")
    else:
        h17_plain = (f"{verdicts[0].capitalize()}. Candidate pads within 1,000 m by road with no direct path at any base "
                     f"site: {len(within3)} in the 0 to 3 degree band, {len(n6['within_1000m_route_mean'])} in the 0 to 6 "
                     f"degree band.")
    a50, b50 = need["1:PAD_A;circle=50"], need["1:PAD_B;circle=50"]
    a0, b0 = need["1:PAD_A;circle=0"], need["1:PAD_B;circle=0"]
    tallest = max(float(h) for h in berm["nasa_berm_heights"])
    berm_plain = (f"A wall at the edge of the baseline pads would have to be {a50:g} m (PAD_A) and {b50:g} m (PAD_B) high to "
                  f"leave every base site with no direct path in the 0 to 6 degree band, with landings anywhere in a 50 m "
                  f"circle. NASA's tallest published berm is {tallest:g} m. With every landing on the pad centre "
                  f"{a0:g} m and {b0:g} m are enough.")
    used = e61["pads_used_up"]
    eng = []
    for c in e61["engine_description"]["cells"]:
        row = {"pads_km": c["pads_km"], "route_to_base_m": c["route_to_base_m"],
               "urgent_delay_h": _mlh(c["urgent_delay_cens_h"], 1), "km_per_year": _mlh(c["km_total"], 1)}
        if c.get("minus_1km_pads"):
            row["minus_1km_pads_h"] = _pair(c["minus_1km_pads"]["urgent_delay_cens_h"])
            row["minus_1km_pads_km_ratio"] = round(c["minus_1km_pads"]["km_total"]["ratio"], 3)
            clean = c.get("minus_1km_pads_seeds_without_a_failed_landing_in_either")
            if clean:
                row["minus_1km_pads_h_seeds_without_a_failed_landing"] = _pair(clean["urgent_delay_cens_h"])
        eng.append(row)
    return {
        "experiment": "E61", "bands": bands, "fixed_sites": cand["sites"],
        "candidates": {
            "what": "E60's candidate pads (posts of a 100 m grid within 3,000 m of the base that pass the pad slope "
                    "test). route_m is the mean of the planner's route to the base over the five lighting cases; "
                    "index_<band> is the largest exposure index among the fixed sites for a 6 m asset (a count over a "
                    "grid of paths: it ranks, the state is never read from it); the two flag strings have one "
                    "character per band in the order of `bands`: '1' = no direct path at any fixed site",
            "columns": ["id", "x_m", "y_m", "straight_m", "route_m", "route_min_m", "route_max_m"]
                       + [f"index_{b}" for b in bands] + ["no_direct_path_at_any_site_6m", "no_direct_path_at_any_site_own_height"],
            "rows": table},
        "pareto_front": {"what": "candidates no other candidate beats on both route distance and the largest exposure "
                                 "index (6 m asset), per band; sorted by route distance",
                         "by_band": {b: [{"id": q["id"], "route_m": q["route_m"], "index": q["exposure_index"]}
                                         for q in v] for b, v in e61["pareto_front_route_against_exposure_index_6m"].items()}},
        "no_direct_path_at_any_site": {
            "what": "candidates under which no fixed site has a direct path (6 m asset), per band: how many, by route "
                    "distance, and the five nearest",
            "by_band": {b: {"candidates": v["candidates"], "by_route_band": v["by_route_band"],
                            "within_1000m_by_route": v["within_1000m_route_mean"], "nearest": v["nearest"]}
                        for b, v in counts.items()}},
        "pads_used_up": {"what": used["what"], "landers_that_stay": {k: v["stay"] for k, v in used["landers"].items()},
                         "k": used["k"], "route_m_by_band": used["by_band"]},
        "page_pads": {"what": "route distance to the base for the pads of data/site/landing_safety.json (that file "
                              "gives the straight line)", "rows": page_pads},
        "berm": {"geometry": berm["geometry"], "nasa_berm_heights_m": berm["nasa_berm_heights"],
                 "what": "the lowest wall at the pad edge that leaves every fixed site with no direct path, on the real "
                         "terrain; null = the highest wall tried is not enough", "scans": scans,
                 "flat_ground_rule": berm["flat_ground_rule"], "plain": berm_plain},
        "engine_description": {"what": "a description, not a test: Phase 2 with the pads at other distances from the "
                                       "base, marketplace rule, 30 seeds, paired with the 1 km pads",
                               "rows": eng},
        "h17": {"verdict": verdicts[0] if len(verdicts) == 1 else verdicts, "rule": h17["registered"], "plain": h17_plain},
        "h18": {"verdict": e61["hypotheses"]["H18"]["registered_rule_gives"], "rule": e61["hypotheses"]["H18"]["registered"],
                "plain": "Not testable: the registered rule reads H18 only if H17 holds in the 0 to 6 degree band, and "
                         "it does not. In its place the file gives the wall heights and a description of the "
                         "simulation with nearer and farther pads."},
    }


def _closures(e62: dict) -> dict:
    cells = {c["key"]: c for c in e62["cells"]}
    packs = sorted({c["pack"] for c in e62["cells"]})
    ph = {p: f"Phase {p[-1]}" for p in packs}
    mults = e62["definitions"]["values"]["window_multipliers"]

    def key(pack, rule, mult=1.0):
        return f"{pack};rule=terrain;band=0-6;T=x{mult:g}" if rule == "terrain" else f"{pack};rule=radius;R={rule.split('_')[1]};T=x{mult:g}"

    def row(c, pack, rule):
        g = lambda m: c[m]["mean"]  # noqa: E731
        return {"pack": pack, "rule": rule, "road_km_h_closed": _mlh(c["road_km_h_closed"], 0),
                "urgent_delay_h": _mlh(c["urgent_delay_cens_h"], 1), "vehicle_steps": _mlh(c["direct_path_steps"], 1),
                "vehicle_steps_by_kind": {"driving_on_road": round(g("direct_path_steps_driving"), 1),
                                          "standing_free_to_move": round(g("direct_path_steps_stood_free"), 1),
                                          "held_in_place_by_the_simulation": round(
                                              g("direct_path_steps_stood_held") + g("direct_path_steps_stood_in_the_dark")
                                              + g("direct_path_steps_stood_at_work"), 1)},
                "of_them_at_the_pad_itself": round(g("direct_path_steps_at_the_pad_itself"), 1),
                "seeds_with_a_step": c["seeds_with_a_direct_path_step"], "seeds": c["n"],
                "sheltering_vehicle_h": _mlh(c["sheltering_vehicle_h"], 1), "windows": round(g("windows"), 1),
                "liftoffs": round(g("liftoffs"), 1)}
    rules = [r for r, _, _ in CLOSURE_RULES]
    rows = [row(cells[key(p, r)], p, r) for p in packs for r in rules]
    sweep = [{"pack": p, "rule": r, "closing_h": cells[key(p, r, m)]["closing_h"],
              "road_km_h_closed": round(cells[key(p, r, m)]["road_km_h_closed"]["mean"]),
              "urgent_delay_h": round(cells[key(p, r, m)]["urgent_delay_cens_h"]["mean"], 1),
              "vehicle_steps": round(cells[key(p, r, m)]["direct_path_steps"]["mean"], 1)}
             for p in packs for r in rules for m in mults]
    pairs = []
    for q in e62["pairs"]:
        if q["window_mult"] == 1.0:
            d3 = lambda m, nd: {k: round(q[m][k], nd) for k in ("diff", "lo", "hi")}  # noqa: E731
            pairs.append({"pack": q["pack"], "a": "terrain", "b": f"radius_{q['radius_m']}",
                          "urgent_delay_h": _pair(q["urgent_delay_cens_h"]), "road_km_h_closed": d3("road_km_h_closed", 0),
                          "vehicle_steps": d3("direct_path_steps", 1),
                          "seeds_with_the_same_landings": q["seeds_with_the_same_landings"]})
    h = e62["hypotheses"]["H19"]
    a, b, c = h["a"], h["b"], h["c"]
    pa = e62["places"]["per_pad"]["PAD_A"]
    why_t = c["mean_steps_by_what_the_vehicle_was_doing"]["terrain"]
    clauses = [
        {"clause": "a", "supported": a["supported"],
         "plain": f"{ph['MB-1']}: urgent cargo waits {'the same' if a['supported'] else 'not the same within 5 %'} under "
                  f"both rules, {a['terrain_h']:.1f} h against {a['radius_h']:.1f} h ({100 * a['ratio']:+.1f} %, 90 % "
                  f"interval {100 * a['ratio_ci90'][0]:+.1f} % to {100 * a['ratio_ci90'][1]:+.1f} %; the bar was 5 %)."},
        {"clause": "b", "supported": b["supported"],
         "plain": f"The terrain rule closes {'less' if b['diff_km_h'] < 0 else 'more'} road, not less: "
                  f"{b['terrain_km_h']:,.0f} kilometre-hours a year against {b['radius_km_h']:,.0f} (95 % interval of "
                  f"the difference {b['ci95'][0]:+,.0f} to {b['ci95'][1]:+,.0f}). From PAD_A a direct path reaches "
                  f"{pa['road_km_closed_terrain']['0-6']:.1f} of the {e62['places']['road_km']:.1f} km of road; a "
                  f"1,000 m circle holds {pa['road_km_closed_radius']['1000']:.1f} km."
                  if not b["supported"] else
                  f"The terrain rule closes less road: {b['terrain_km_h']:,.0f} kilometre-hours a year against "
                  f"{b['radius_km_h']:,.0f} (95 % interval of the difference {b['ci95'][0]:+,.0f} to {b['ci95'][1]:+,.0f})."},
        {"clause": "c", "supported": c["supported"],
         "plain": (f"Neither rule keeps every vehicle out of every direct path: {c['mean_steps_terrain']:.1f} "
                   f"vehicle-steps a year under the terrain rule against {c['mean_steps_radius']:.1f} under the radius "
                   f"rule, in {c['seeds_with_steps_terrain']} and {c['seeds_with_steps_radius']} of "
                   f"{e62['definitions']['values']['seeds']} seeds."
                   + (" Under the terrain rule none of them is a vehicle driving: they are vehicles the simulation "
                      "holds in place (other duties, the dark) or that became free too late to leave."
                      if why_t["driving"] == 0 else ""))
                  if not c["supported"] else "Under both rules no vehicle is at a place with a direct path during a window."}]
    verdict = h["registered_rule_gives"]
    cut = {q["pack"]: q for q in e62["descriptions_not_tests"] if q["what"].startswith("terrain rule (0-6) cut at 1,000 m")}
    lift = {q["pack"]: q for q in e62["descriptions_not_tests"] if "with lift-off windows minus" in q["what"]}
    q1 = cut["MB-1"]
    procedure = {
        "what": "a description, not a test: the terrain rule cut at 1,000 m from the pad (closed iff a direct path and "
                "within 1,000 m) minus the 1,000 m radius rule",
        "rows": [{"pack": p, "road_km_h_closed": {k: round(q["road_km_h_closed"][k], 0) for k in ("a_mean", "b_mean", "diff")},
                  "vehicle_steps": {k: round(q["direct_path_steps"][k], 1) for k in ("a_mean", "b_mean", "diff", "lo", "hi")},
                  "urgent_delay_h": _pair(q["urgent_delay_cens_h"])} for p, q in cut.items()],
        "plain": f"Cut at 1,000 m the terrain rule closes the same road as the radius rule "
                 f"({q1['road_km_h_closed']['a_mean']:,.0f} against {q1['road_km_h_closed']['b_mean']:,.0f} "
                 f"kilometre-hours in {ph['MB-1']}) and still has {q1['direct_path_steps']['a_mean']:.1f} vehicle-steps "
                 f"against {q1['direct_path_steps']['b_mean']:.1f}. Most of the difference between the rules is "
                 f"therefore when vehicles move (they leave before the window opens and no job drives through it), not "
                 f"what the terrain hides."}
    liftoffs = {"what": "a description: the radius rule at 1,000 m with lift-off windows minus the same without them "
                        "(the simulation of our earlier phases closes for landings only)",
                "rows": [{"pack": p, "road_km_h_closed": {k: round(q["road_km_h_closed"][k], 0) for k in ("a_mean", "b_mean", "diff")},
                          "vehicle_steps": {k: round(q["direct_path_steps"][k], 1) for k in ("a_mean", "b_mean", "diff")},
                          "urgent_delay_h": _pair(q["urgent_delay_cens_h"])} for p, q in lift.items()]}
    v = e62["definitions"]["values"]
    # B-139 (PREREG7 section 19): the second count of vehicle-steps, a description beside the registered count
    sc = e62.get("direct_path_steps_sites_by_E60") or {}
    sc_cells = {x["key"]: x for x in sc.get("cells", [])}
    second = None
    if sc_cells:
        m = sc["MB-1_terrain_against_radius_1000m"]
        second = {
            "what": "a description added after the results (PREREG7 section 19): the same vehicle-steps with every fixed "
                    "site judged by the landing map's own state for that site and pad, whatever the 3 km range limit. "
                    "The registered count leaves out the vehicles the terrain rule parks at its shelter for PAD_A "
                    f"({pa['shelter_0_6']}, {pa['shelter_straight_m']:,.0f} m away), which the map gives a direct path; "
                    "the registered count is a lower bound and the verdict on H19 does not depend on either",
            "rows": [{"pack": p_, "rule": r, "vehicle_steps": _mlh(sc_cells[key(p_, r)]["steps"], 1),
                      "registered_count": round(sc_cells[key(p_, r)]["registered_count_mean"], 1),
                      "added": round(sc_cells[key(p_, r)]["added"]["mean"], 1),
                      "added_standing_at_the_shelter": round(sc_cells[key(p_, r)]["added_at_the_shelter"]["mean"], 1),
                      "added_sent_there_by_the_rule": round(sc_cells[key(p_, r)]["added_sent_there_by_the_rule_mean"], 1)}
                     for p_ in packs for r in rules],
            "plain": f"Counting the vehicles parked at the shelter as well, the terrain rule has {m['terrain']:.1f} "
                     f"vehicle-steps a year in {ph['MB-1']} against {m['radius']:.1f} under the 1,000 m radius rule "
                     f"(95 % interval of the difference {m['ci95'][0]:+.1f} to {m['ci95'][1]:+.1f}), about "
                     f"{m['times_fewer']:.0f} times fewer; the registered count, which leaves them out, gives "
                     f"{m['registered_count']['terrain']:.1f} against {m['registered_count']['radius']:.1f}. Of the "
                     f"{m['terrain_added']:.1f} steps added, {m['terrain_added_at_the_shelter']:.1f} are vehicles "
                     "standing at the rule's own shelter."}
    return {
        "experiment": "E62",
        "rules": [{"id": i, "label": lab, "plain": plain} for i, lab, plain in CLOSURE_RULES],
        "values": {"closing_h_before_and_after": v["closing_h"], "closing_time_is": "assumed (no source prints one); swept at half and double",
                   "crew_stay_h": v["stay_h"], "band": v["band"], "vehicle_height_m": v["vehicle_height_m"], "seeds": v["seeds"]},
        "units": {"road_km_h_closed": "kilometres of road closed x hours closed, summed over the year's windows",
                  "vehicle_steps": "one vehicle at one place with a direct path from the pad during one of its windows "
                                   "(0 to 6 degree band, 2 m vehicle), whatever rule is running; per simulated year",
                  "urgent_delay_h": "mean wait of urgent cargo, as in data/site/moon_base_runs.json"},
        "rows": rows, "pairs": pairs, "closing_time_sweep": sweep,
        "roads": {"road_km": e62["places"]["road_km"], "per_pad": {
            pad: {"road_km_with_a_direct_path_2m": x["road_km_closed_terrain"], "road_km_within_radius_m": x["road_km_closed_radius"],
                  "sites_with_a_direct_path_2m": x["sites_with_a_direct_path_2m"], "shelter_site": x["shelter_0_6"],
                  "shelter_straight_m": x["shelter_straight_m"]} for pad, x in e62["places"]["per_pad"].items()}},
        "h19": {"verdict": verdict, "rule": h["registered"], "clauses": clauses,
                "plain": {"supported": "Supported. ", "not supported": "Not supported: all three parts had to hold and "
                          + {0: "none does. ", 1: "one does. ", 2: "two do. ", 3: "all do. "}[
                              len(h.get("clauses_supported", []))]}.get(verdict, verdict + ". ")
                         + " ".join(x["plain"] for x in clauses)},
        "vehicle_steps_sites_by_e60": second,
        "procedure_not_terrain": procedure, "liftoffs": liftoffs,
        "limits": [
            "The terrain rule exists only in a research tool built on the simulation; the simulation itself and the "
            "scenarios on this site use the radius rule.",
            f"The closing time ({v['closing_h']:g} h before and after a touchdown or lift-off) is assumed; no source prints one.",
            "Under the terrain rule the shelter for landings at PAD_A is the site beyond the 3 km range limit "
            f"({pa['shelter_0_6']}): the rule counts it as open because places beyond the limit are not assessed, but "
            "the landing map evaluated that site and gives it a direct path. The vehicle-steps of the registered count "
            "leave out the vehicles parked there; the second count includes them.",
            "A vehicle the simulation holds in place (a block of other duty, the dark, a repair) is moved by neither "
            "rule; such a vehicle can stand on a pad during a landing.",
            "A direct path is geometry: it says a thrown stone can fly straight there, not what arrives or what it does."],
    }


SAFETY_README = """# data/site/landing_safety_runs.json

Written by `python tools/moonbase/site_data.py write --only safety` from `results/E61_pad_siting.json` (pad siting)
and `results/E62_closures.json` (the two closure rules). Nothing in it is typed: every number is read from those two
files, every sentence is formatted from their unrounded values. Do not edit it by hand; rerun the tool
(`... check` compares the file with what the tool writes). It sits beside `landing_safety.json` (the maps, from E60)
and uses the same pad and site ids.

The state of a place is "direct path" or "no direct path" (`state_wording`); show `not_modelled` wherever a result
is shown.

## Top level

| Key | Meaning |
|---|---|
| `format`, `version` | `lunarhaul-landing-safety-runs`, 1 |
| `sources` | the two results files, when they were made, their code stamps |
| `note`, `state_wording`, `not_modelled` | how to read the numbers; what the state means; what the map leaves out |
| `siting` | E61, see below |
| `closures` | E62, see below |

## `siting` (E61)

| Key | Meaning |
|---|---|
| `bands`, `fixed_sites` | launch bands (0-3, 0-6, 0-12, 0-20 degrees; 0-6 is the registered one) and the seven fixed sites |
| `candidates` | `columns` and `rows` (296 candidate pads): id, x, y, straight line and route distance to the base (mean, shortest, longest over the five lighting cases), the largest exposure index among the fixed sites per band (it ranks; the state is not read from it), and two flag strings with one character per band: `'1'` = no direct path at any fixed site (6 m asset; each site's own height) |
| `pareto_front.by_band` | the candidates nothing beats on both route distance and index, sorted by route distance: `{id, route_m, index}` |
| `no_direct_path_at_any_site.by_band` | how many candidates leave every site with no direct path, by route distance band, which lie within 1,000 m by road, and the five nearest |
| `pads_used_up` | a lander left in place uses its pad up: route distance of the k-th nearest candidate with no direct path at any site, per band (`k`, `route_m_by_band`; null = fewer than k exist), and how many landers stay per phase |
| `page_pads.rows` | route distance for the twelve pads of `landing_safety.json` (which gives the straight line) |
| `berm` | `scans[]`: per pad and landing circle the lowest wall at the pad edge that leaves every fixed site with no direct path, per band (`wall_m_every_site_own_height`, `wall_m_every_site_6m`; null = the highest wall tried is not enough), the wall per site in the 0-6 band, and the sites that still have a direct path behind NASA's published berm heights; `geometry` (ours, assumed); `nasa_berm_heights_m`; `flat_ground_rule` (for comparison); `plain` (one sentence) |
| `engine_description.rows` | a description, not a test: Phase 2 with pads at 0.5, 1, 2, 3 and 5 km: urgent delay, kilometres a year, and the difference from the 1 km pads (all seeds; seeds without a failed landing) |
| `h17`, `h18` | `verdict`, the registered `rule`, and `plain` (one or two sentences) |

## `closures` (E62)

| Key | Meaning |
|---|---|
| `rules[]` | `id` (`terrain`, `radius_200`, `radius_1000`, `radius_2000`), `label`, `plain` |
| `values` | closing time before and after a touchdown or lift-off (assumed), the crew's stay before lift-off, band, vehicle height, seeds |
| `units` | what `road_km_h_closed`, `vehicle_steps` and `urgent_delay_h` are |
| `rows[]` | per `pack` (MB-1, MB-2, MB-3 = Phases 1 to 3) and `rule`, at the baseline closing time: `road_km_h_closed`, `urgent_delay_h`, `vehicle_steps` (each `{mean, lo, hi}`), `vehicle_steps_by_kind` (driving on road; standing free to move; held in place by the simulation), `of_them_at_the_pad_itself`, `seeds_with_a_step`, `sheltering_vehicle_h`, `windows`, `liftoffs` |
| `pairs[]` | the terrain rule minus each radius rule, per pack: `urgent_delay_h` (`diff, lo, hi, ratio, ratio_lo90, ratio_hi90, reading`), `road_km_h_closed` and `vehicle_steps` (`diff, lo, hi`), and on how many seeds the two runs had the same landings |
| `closing_time_sweep[]` | per pack, rule and closing time (half, baseline, double): the three means |
| `roads` | km of road in the network; per pad the km with a direct path per band, the km within 200, 1,000 and 2,000 m, the sites with a direct path, and the terrain rule's shelter site with its distance |
| `h19` | `verdict`, the registered `rule`, `clauses[]` (`clause`, `supported`, `plain`) and `plain` (all of it in one paragraph) |
| `vehicle_steps_sites_by_e60` | a description added after the results (PREREG7 section 19): the vehicle-steps counted again with every fixed site judged by the landing map's own state whatever the range limit, so that the vehicles parked at the terrain rule's shelter count: `rows[]` per pack and rule (`vehicle_steps {mean, lo, hi}`, `registered_count`, `added`, `added_standing_at_the_shelter`, `added_sent_there_by_the_rule`) and `plain`. Print it wherever the registered count ("8 against 173") is printed |
| `procedure_not_terrain` | a description: the terrain rule cut at 1,000 m against the 1,000 m radius rule (same road, far fewer vehicle-steps), with `plain` |
| `liftoffs` | a description: what the lift-off windows add under the radius rule |
| `limits[]` | five sentences to print with any of the above |
"""


def build_safety() -> dict:
    """The small file of E61 (pad siting) and E62 (closures) for the Landing Safety page; every number is read."""
    R = _load_safety()
    e61, e62 = R["E61"], R["E62"]
    return {
        "format": "lunarhaul-landing-safety-runs", "version": 1, "made_by": "tools/moonbase/site_data.py",
        "sources": {k: {"file": f"results/{SAFETY_FILES[k]}", "made": R[k]["made"], "code": R[k]["code"]} for k in R},
        "note": "Every number here is read from the two results files. Distances are route distances as the simulation "
                "drives them unless a key says straight. Simulated runs: one year of each phase, 30 seeds, the same "
                "seeds under every rule; intervals are 95 % (percentile bootstrap over seeds) unless a line says 90 %.",
        "state_wording": e61["state_wording"], "not_modelled": e61["not_modelled"],
        "siting": _siting(e61), "closures": _closures(e62),
    }


def _dump_rows(d) -> str:
    """As _dump, with every innermost list of plain values on one line (the candidate table has 296 rows)."""
    import re
    text = json.dumps(d, indent=1, ensure_ascii=False)
    return re.sub(r"\[\s+((?:[^\[\]{}]|\n)*?)\s+\]", lambda m: "[" + re.sub(r"\s*\n\s*", " ", m.group(1)) + "]", text) + "\n"


def _dump(d) -> str:
    return json.dumps(d, indent=1, ensure_ascii=False) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["write", "check"])
    ap.add_argument("--only", choices=["plan", "runs", "safety"])
    a = ap.parse_args()
    bad = 0
    READMES = {"runs": RUNS_README, "safety": SAFETY_README}
    for name, out, fn in (("plan", OUT, build), ("runs", OUT_RUNS, build_runs), ("safety", OUT_SAFETY, build_safety)):
        if a.only and a.only != name:
            continue
        text = (_dump_rows if name == "safety" else _dump)(fn())
        if a.cmd == "write":
            os.makedirs(os.path.dirname(out), exist_ok=True)
            with open(out, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            print(f"{os.path.relpath(out, ROOT)}: {len(text.encode('utf-8')) / 1024:.1f} kB")
            if name in READMES:
                with open(out.replace(".json", ".README.md"), "w", encoding="utf-8", newline="\n") as f:
                    f.write(READMES[name])
        else:
            with open(out, encoding="utf-8") as f:
                same = f.read() == text
            if name in READMES and same:
                rd = out.replace(".json", ".README.md")
                same = os.path.isfile(rd) and open(rd, encoding="utf-8").read() == READMES[name]
            print(f"{os.path.relpath(out, ROOT)}: " + ("the file on disk is what the generator writes" if same
                                                        else "the file on disk DIFFERS from the generator"))
            bad += not same
    sys.exit(1 if bad else 0)
