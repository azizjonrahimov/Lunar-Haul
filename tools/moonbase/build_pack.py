"""B-124: the Moon Base scenario pack MB-1 (2028), MB-2 (2031), MB-3 (2035).

    python tools/moonbase/build_pack.py write          # data/scenarios/MB-1.json, MB-2.json, MB-3.json
    python tools/moonbase/build_pack.py table          # the per-phase table (markdown) with our old defaults beside
    python tools/moonbase/build_pack.py run [--seed 1] # one seed of each with the marketplace (--max-seconds)

One representative year per phase of NASA's 2026 plan. Every number is in the file's `mb.values` or in a lander,
cargo or vehicle entry, with the ids of its sources (`mb.sources`: document, place, URL, the exact quote, and the
research note that read it). Flags: Spec = NASA (or the named maker) prints the number; Inferred = our reading or
arithmetic on printed numbers (said how); Assumed = NASA gives no number, the value is ours and has a sweep range.
The year-by-year lander counts were read BY EYE from picture slides with no legend (note 01 section 2.3): the counts
are Spec as far as the slide goes, the meaning of each icon is Inferred.

The P1 / P2 / P3 default scenarios are not touched. The engine reads the block only when Scenario.mb is set
(lunarsim/moonbase.py).
"""
from __future__ import annotations

import argparse
import faulthandler
import json
import os
import sys
import time
import warnings

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
OUT = os.path.join(ROOT, "data", "scenarios")
N01, N06, N07, N08, N09 = ("research_notes/Moon Base/01_nasa_moon_base_programme.md",
                           "research_notes/Moon Base/06_challenge_resources_in_depth.md",
                           "research_notes/Moon Base/07_nasa_moon_base_site_complete.md",
                           "research_notes/Moon Base/08_white_papers_and_add_complete.md",
                           "research_notes/Moon Base/09_ntrs_complete.md")
IGN = "https://www.nasa.gov/wp-content/uploads/2026/03/2-building-the-moon-base.pdf"
UG = "https://www.nasa.gov/wp-content/uploads/2026/04/moon-base-architecture-users-guide.pdf"
SCAN = "https://www.nasa.gov/wp-content/uploads/2026/08/scan-cislunar-industry-demand-signal.pdf"
POD = "https://www.nasa.gov/podcasts/houston-we-have-a-podcast/the-moon-base/"
LTVP = "https://www.nasa.gov/missions/moon-base/nasa-provides-progress-update-on-moon-base-rovers/"


def S(doc, where, quote, url="", read=""):
    return {"doc": doc, "where": where, "url": url, "quote": quote, "read": read}


SOURCES = {
    "UG_p4": S("NASA, Moon Base Architecture User's Guide (April 2026)", "p.4",
               "Phase 1: \"21 LANDINGS\", \"~4,000 KG payload to surface\"; Phase 2: \"24 LANDINGS\", \"~60,000 KG payload "
               "to surface\"; Phase 3: \"28 LANDINGS\", \"~150,000 KG payload to surface\"", UG, N01 + " section 2.2, 4.1"),
    "IGN_years": S("NASA, Ignition briefing, 'Building the Moon Base' (24 March 2026)", "slides 17, 27, 36",
                   "picture slides without a legend; lander icons counted by eye per year: 2028: 3 small-lander, 3 two-box, "
                   "4 lander-with-crew; 2031: 3 two-box, 1 three-box, 3 lander-with-crew; 2035: 2 two-box, 2 three-box, "
                   "3 lander-with-crew. The counts add to the printed 21, 24 and 28 landings.", IGN, N01 + " section 2.3"),
    "IGN_s11": S("NASA, Ignition briefing, 'Building the Moon Base'", "slide 11 (Lunar Terrain Vehicle)",
                 "\"500 kg maximum rover mass\"; \"Traverse slopes up to +/- 20 degrees\"; \"Survives up to 150 hours in "
                 "shadow\"; \"Max speed 10 km/hr\"", IGN, N01 + " section 3.1"),
    "IGN_s22": S("NASA, Ignition briefing, 'Building the Moon Base'", "slide 22 (pressurized rover)",
                 "\"15,000 kg rover mass\"; \"Cargo mass 3,000 kg\"; \"Max speed 3.5 km/hr\"; \"Traverse slopes up to +/- 15 "
                 "degrees\"; \"Survives up to 150 hours in shadow\"; \"10-year design life\"", IGN, N01 + " section 3.2"),
    "IGN_s20_30": S("NASA, Ignition briefing, 'Building the Moon Base'", "slides 20 and 30",
                    "Phase 2: \"7 rovers\"; \"Increase CLPS payload mass capability to 5MT\". Phase 3: \"4 rovers\"; "
                    "\"Increase CLPS payload mass capability to 8MT\"", IGN, N01 + " section 2.2"),
    "IGN_s62": S("NASA, Ignition briefing, 'Building the Moon Base'", "slides 32 and 62",
                 "Phase 2: \"Deploy initial logistics capabilities: 0.5 to 1.5 metric tons\". Phase 3: \"Up to eight metric "
                 "tons per 28-day mission\"; \"~8,000 kg of carriers, consumables, and other items to support a 4-crew, "
                 "28-day mission\"", IGN, N01 + " section 4.1"),
    "FACT": S("NASA, fact sheet 'Building the Moon Base' (24 March 2026)", "Phase 3",
              "\"up to 38 tons of cargo per year\"",
              "https://www.nasa.gov/wp-content/uploads/2026/03/building-the-moon-base-1.pdf", N01 + " section 4.1"),
    "POD_landers": S("NASA, Houston We Have a Podcast, 'The Moon Base' (Carlos Garcia-Galan, 14 Aug 2026)",
                     "about 66 % of the episode",
                     "\"the robotic landers that. We're operating mostly are in the 500 kilogram payload capacity. There's "
                     "some that have scaled up to like three metric tons, 3,000 ish kilograms ... We want to scale those up "
                     "to more like five to eight metric tons ... Even just for the robotic landers. Eventually, we also want "
                     "to have the heavy class ... a derivation of what is taking the crew there ... anywhere from 15 to 100 "
                     "metric tons\"", POD, N07 + " sections 3 and 9.1"),
    "POD_pallets": S("NASA, Houston We Have a Podcast, 'The Moon Base' (14 Aug 2026)", "about 70 % of the episode",
                     "\"We're gonna have to develop the transportation systems that will take the cargo and potentially "
                     "standardized pallets that will take that cargo from landing site to where it's needed, and we are "
                     "starting the development and the design of those things now, which we hope to deploy at the beginning "
                     "of phase two.\"", POD, N07 + " section 9"),
    "WS25_LM": S("NASA, White Paper Briefing: Lunar Mobility and Logistics (workshop slides, February 2025)", "p.5",
                 "\"Lunar Terrain Vehicle (uncrewed capability) 800 kg (full performance) 1600 kg (reduced performance)\"; "
                 "\"capabilities are not available for cargo or assets greater than 1,600 kg\"",
                 "https://www.nasa.gov/wp-content/uploads/2025/02/2025-ia-workshop-wp-lunar-logistics-and-mobility.pdf",
                 N08 + " section on [WS25-LM]"),
    "NTRS_6979": S("D. Gruntz, Moon Base Surface Robotics (NASA Moon Base Surface Mobility Office, 5 Aug 2026), "
                   "NTRS 20260006979", "slides 14 and 18",
                   "Phase 2: \"Initial logistics rover(s) to transport up to ~2,000kg (cargo+carrier) on surface\"; "
                   "\"rover handles/moves integrated pallet rather than individual cargo items\". Phase 3: \"Add capability "
                   "for pressurized cargo module(s) (~4,000 kg) to support habitat\"",
                   "https://ntrs.nasa.gov/citations/20260006979", N09 + " section 2.2"),
    "NTRS_0972": S("NASA, EHP Integrated Concept of Operations, EHP-10033 Rev D (24 Feb 2026), NTRS 20260000972",
                   "DRM 6, Prep for Crew Arrival and Logistics Transfer Operations",
                   "\"Until autonomous driving systems (e.g., collision avoidance), are fully checked out, remotely-operated "
                   "driving speeds may be slower (e.g., approximately 1 km/day) than full-capability remote driving "
                   "speeds.\"; \"Landers are expected to offload cargo.\"; \"Rovers are not required to perform "
                   "self-loading or offloading.\"; on one charge the pressurized rover drives 18 km of actual path",
                   "https://ntrs.nasa.gov/citations/20260000972", N09 + " sections 2.6, 5.1, 7.1"),
    "LTV_PROGRESS": S("NASA, 'NASA Provides Progress Update on Moon Base Rovers' (October 2026)", "web article",
                      "\"remotely operated from Earth, traversing up to 3.7 miles (6 kilometers) a day\"; \"travel up to "
                      "six miles (10 kilometers) on a single battery charge\"; \"transport up to 176 pounds (80 kilograms) "
                      "of lunar samples and tools\"", LTVP, N01 + " section 3.1"),
    "SCAN_T1": S("NASA SCaN, Cislunar industry demand signal (28 Aug 2026)", "Table 1",
                 "\"Number of Centralized Lunar Surface Sites\": 1 (Phase 1), 3 (Phase 2), \"3-5+\" (Phase 3)", SCAN,
                 N01 + " section 4.3"),
    "SCAN_T2": S("NASA SCaN, Cislunar industry demand signal (28 Aug 2026)", "Table 2, p.2",
                 "\"Relay coverage and availability (per Earth day)\": 50% (Phase 1), > 90% (Phase 2), 99% (Phase 3)", SCAN,
                 N01 + " section 5.2"),
    "SCAN_T3": S("NASA SCaN, Cislunar industry demand signal (28 Aug 2026)", "Table 3, p.3",
                 "\"Position knowledge, surface\": 50 m (Phase 1), 25 m (Phase 2), 10 m (Phase 3); values are \"absolute, "
                 "3D, RSS, 3 sigma\"", SCAN, N01 + " section 5.3"),
    "ESPER25": S("NASA's LCRNS, SpaceOps 2025, NTRS 20250003321", "section 3.4, Fig. 7",
                 "direct to Earth \"43% best case and 17% worse case\"; \"A single lunar relay ... 80-86%\"",
                 "https://ntrs.nasa.gov/citations/20250003321", N06 + " section 3"),
    "DC1": S("NASA NextSTEP-3 Appendix B, Directed Call 1 'Initial Surface Power' (Amendment 1, 14 Aug 2026)",
             "Attachment 1", "\"periods of extreme cold and darkness lasting 300+ hours or more\"",
             "https://sam.gov/opp/ed98f51edfb6450997c4297dce39928a/view", N07 + " section 9.1"),
    "IGN1_s18": S("NASA, Ignition briefing, 'Going back to the Moon' (24 March 2026)", "slide 18",
                  "\"LUNAR SURFACE CREW 2\"; \"LUNAR OPS (INCLUDES SURFACE STAY) 7 DAYS / 6 DAYS\"",
                  "https://www.nasa.gov/wp-content/uploads/2026/03/1-going-back-to-the-moon.pdf", N07 + " section 9.1"),
    "UG_p8": S("NASA, Moon Base Architecture User's Guide (April 2026)", "p.8",
               "\"Demonstration of capabilities to unload and manipulate cargo (10kg) on the surface\"; \"Unload a limited "
               "amount of cargo (100s of kg)\"", UG, N01 + " section 4.1"),
    "NTRS_8640": S("NASA, Moon Base architecture paper (IAC 2026), NTRS 20260008640", "section 4.3",
                   "\"If a lander is decommissioned in place, its landing site becomes unavailable for future use, unless "
                   "the decommissioned lander can be relocated.\"", "https://ntrs.nasa.gov/citations/20260008640",
                   N09 + " section 2.4"),
    "REPO": S("LunarHaul repository, earlier defaults", "lunarsim/phases.py, lunarsim/scenario.py, lunarsim/entities.py, "
              "lunarsim/atc/vehicles-p5.json", "our own earlier default or modelling rule; not a NASA number", "", ""),
    "NONE": S("no source", "-", "NASA prints no number for this in the documents read (notes 01 and 07 to 09); the value "
              "is ours, flagged Assumed, with a sweep range", "", ""),
}


def Q(value, unit, flag, sources, used_by, old_default=None, sweep=None, note=None):
    q = {"value": value, "unit": unit, "flag": flag, "sources": list(sources), "used_by": used_by}
    if old_default is not None:
        q["old_default"] = old_default
    if sweep is not None:
        q["sweep"] = sweep
    if note:
        q["note"] = note
    return q


def P(value, unit, flag, source, sweep=None):
    """A vehicle-table quantity (the format of lunarsim/atc/vehicles-p5.json)."""
    q = {"value": value, "unit": unit, "flag": flag, "confidence": "-" if flag == "Assumed" else "High"
         if flag == "Spec" else "Medium", "source": source}
    if sweep is not None:
        q["sweep"] = sweep
    return q


def vehicle_table(phase):
    from lunarsim.atc import vehicles as V
    rules = V.load_table()["rules"]
    e = rules["energy_wh_per_km"]["value"]
    f = rules["speed_from_top"]["value"]
    rep = "as the repo LTV (lunarsim/entities.py); NASA prints no figure"

    def common(mass, **kw):
        d = {"empty_speed_mult": P(1.2, "1", "Assumed", rep),
             "energy_wh_per_km": P(round(e * mass, 2), "Wh/km", "Modelled", f"traction model at {mass:,} kg "
                                   "(rules.energy_wh_per_km)"),
             "can_team_lift": P(True, "", "Assumed", "two-rover coupling as Krawciw et al. (arXiv 2510.18766); NASA "
                                "prints no figure"),
             "unit_cost_musd": P(450, "M$", "Assumed", rep), "life_hours": P(21900, "h", "Assumed", rep),
             "life_years": P(10, "yr", "Assumed", rep), "mtbf_h": P(500, "h", "Assumed", rep),
             "mttr_h": P(24, "h", "Assumed", rep), "load_h": P(0.5, "h", "Assumed", rep + "; landers offload "
                                                               "themselves (NTRS 20260000972), so this is the mate time"),
             "unload_h": P(0.5, "h", "Assumed", rep)}
        d.update(kw)
        return d

    ltv_e = round(e * 500, 2)
    ltv = common(
        500,
        mass_kg=P(500, "kg", "Spec", "Ignition slide 11: \"500 kg maximum rover mass\" (the May 2026 release gives "
                  "about 2,000 lb, 907 kg, for CLV-1: NASA's two figures disagree)", [500, 907]),
        capacity_kg=P(800, "kg", "Spec", "2025 logistics briefing p.5: uncrewed LTV \"800 kg (full performance) 1600 kg "
                      "(reduced performance)\"", [800, 1600]),
        top_speed_kmh=P(10, "km/h", "Spec", "Ignition slide 11: \"Max speed 10 km/hr\""),
        speed_kmh=P(round(f * 10, 2), "km/h", "Modelled", f"{f} x top speed (rules.speed_from_top)"),
        slope_limit_deg=P(20, "deg", "Spec", "Ignition slide 11: \"Traverse slopes up to +/- 20 degrees\""),
        shadow_survival_h=P(150, "h", "Spec", "Ignition slide 11: \"Survives up to 150 hours in shadow\""),
        range_km_per_charge=P(10, "km", "Spec", "NASA LTV progress update, October 2026: \"up to six miles (10 kilometers) "
                              "on a single battery charge\" (the concept of operations gives 26 km of actual path)",
                              [5, 26]),
        battery_wh=P(round(10 * ltv_e, 1), "Wh", "Assumed", "no published kWh; set so that the flat empty range is 10 km "
                     "(range x energy_wh_per_km); swept with the range", [round(5 * ltv_e, 1), round(26 * ltv_e, 1)]),
        charge_kw=P(1.0, "kW", "Assumed", "no published figure", [0.5, 5.0]),
        night_ops=P(False, "", "Assumed", "night driving not stated; the 150 h is survival in shadow, not driving"))
    if phase == 1:
        ltv["km_per_day"] = P(6, "km/day", "Spec", "NASA LTV progress update, October 2026: \"remotely operated from "
                              "Earth, traversing up to 3.7 miles (6 kilometers) a day\"; the concept of operations gives "
                              "\"approximately 1 km/day\" before autonomous driving is checked out", [1, 6])
    classes = {"MB_LTV": {"name": "Lunar Terrain Vehicle, uncrewed cargo use (NASA's programme figures)",
                          "status": "two contracted for delivery in 2028", "params": ltv}}
    if phase >= 2:
        classes["MB_LOGI"] = {
            "name": "Logistics rover carrying one pallet (NASA's Phase 2 figure)", "status": "in design (NASA, Aug 2026)",
            "params": common(
                1600,
                mass_kg=P(1600, "kg", "Assumed", "not published; the repo's cargo-rover mass", [1200, 2500]),
                capacity_kg=P(2000, "kg", "Spec", "NTRS 20260006979 slide 14: \"Initial logistics rover(s) to transport up "
                              "to ~2,000kg (cargo+carrier) on surface\"", [1500, 4000]),
                speed_kmh=P(6.0, "km/h", "Assumed", "no published speed; as the repo LTV"),
                battery_wh=P(40000, "Wh", "Assumed", "no published kWh; as the repo LTV", [10000, 40000]),
                charge_kw=P(5.0, "kW", "Assumed", rep),
                night_ops=P(False, "", "Assumed", "not stated"))}
    if phase == 2:
        pr_e = round(e * 15000, 2)
        classes["MB_PR"] = {
            "name": "Pressurized rover (JAXA), cargo use between crew missions", "status": "expected in Phase 2",
            "note": "A crew vehicle: its time for cargo is what the scenario's other_duty_share leaves.",
            "params": common(
                15000,
                mass_kg=P(15000, "kg", "Spec", "Ignition slide 22: \"15,000 kg rover mass\""),
                capacity_kg=P(3000, "kg", "Spec", "Ignition slide 22: \"Cargo mass 3,000 kg\""),
                top_speed_kmh=P(3.5, "km/h", "Spec", "Ignition slide 22: \"Max speed 3.5 km/hr\""),
                speed_kmh=P(round(f * 3.5, 2), "km/h", "Modelled", f"{f} x top speed (rules.speed_from_top)"),
                slope_limit_deg=P(15, "deg", "Spec", "Ignition slide 22: \"Traverse slopes up to +/- 15 degrees\""),
                shadow_survival_h=P(150, "h", "Spec", "Ignition slide 22: \"Survives up to 150 hours in shadow\""),
                range_km_per_charge=P(18, "km", "Spec", "NTRS 20260000972: 18 km of actual path on one charge", [9, 36]),
                battery_wh=P(round(18 * pr_e, 1), "Wh", "Assumed", "no published kWh; set so that the flat empty range is "
                             "18 km (range x energy_wh_per_km); swept with the range",
                             [round(9 * pr_e, 1), round(36 * pr_e, 1)]),
                charge_kw=P(5.0, "kW", "Assumed", "no published figure", [1.0, 20.0]),
                night_ops=P(False, "", "Assumed", "night driving not stated"),
                can_team_lift=P(False, "", "Assumed", "a crew cabin, not a pallet carrier"),
                life_years=P(10, "yr", "Spec", "Ignition slide 22: \"10-year design life\""))}
    return {"format": "lunarsim-vehicles", "version": 1,
            "description": "Vehicle classes of the Moon Base pack; the format of lunarsim/atc/vehicles-p5.json.",
            "rules": rules, "classes": classes}


CREW_NOTE = ("the lander-with-crew icon; NASA prints no cargo mass for it. Assumed: a small load of crew supplies and "
             "samples that needs surface transport")
OFF = "offload hours as the repo's lander types (lunarsim/scenario.py): no offload time is printed in any source read"

PHASES = {
    1: dict(
        pack="MB-1", year=2028, base="P1", cargo_year_kg=4000.0 / 3, years="2026 to 2028 (three years on the slides)",
        landers=[("SMALL", 3, 500, (6, 24), 500, "CLPS", ["IGN_years", "POD_landers"]),
                 ("MEDIUM", 3, 3000, (12, 36), 3000, "MK1", ["IGN_years", "POD_landers"]),
                 ("CREW", 4, 300, (24, 72), 300, "LARGE", ["IGN_years", "NONE"])],
        cargo=[("crew supplies and samples", (10, 80), {"BASE": 1.0}, 1, 0.30, ["LTV_PROGRESS", "NONE"]),
               ("science payload", (10, 150), {"BASE": 1.0}, 2, 0.40, ["UG_p8", "NONE"]),
               ("equipment", (100, 400), {"BASE": 1.0}, 2, 0.30, ["UG_p8", "NONE"])],
        filler=("crew supplies and samples", 1, {"BASE": 1.0}),
        fleet=[("A", "MB_LTV", "teleop"), ("B", "MB_LTV", "teleop")], shares={"A": 0.5, "B": 0.5}, owners="2eq",
        sites=["BASE"], relay=0.50, pos_m=50, n_operators=2),
    2: dict(
        pack="MB-2", year=2031, base="P2", cargo_year_kg=60000.0 / 4, years="2029 to 2032 (four years on the slides)",
        landers=[("MEDIUM", 3, 5000, (12, 36), 5000, "MK1", ["IGN_years", "IGN_s20_30"]),
                 ("HEAVY", 1, 15000, (24, 72), 15000, "LARGE", ["IGN_years", "POD_landers"]),
                 ("CREW", 3, 1000, (24, 72), 1000, "LARGE", ["IGN_years", "NONE"])],
        cargo=[("crew supply pallet", (600, 2000), {"BASE": 1.0}, 1, 0.45, ["IGN_s62", "NTRS_6979", "POD_pallets"]),
               ("power and communications pallet", (600, 2000), {"POWER": 0.7, "BASE": 0.3}, 2, 0.30,
                ["NTRS_6979", "NONE"]),
               ("science payload", (50, 400), {"SCI_1": 0.7, "BASE": 0.3}, 2, 0.25, ["UG_p8", "NONE"])],
        filler=("crew supply pallet", 1, {"BASE": 1.0}),
        fleet=[("A", "MB_LOGI", "supervised"), ("A", "MB_LOGI", "supervised"), ("A", "MB_LTV", "supervised"),
               ("B", "MB_LOGI", "supervised"), ("B", "MB_LTV", "supervised"), ("C", "MB_PR", "supervised")],
        shares={"A": 0.50, "B": 0.35, "C": 0.15}, owners="3uneq",
        sites=["BASE", "POWER", "SCI_1"], relay=0.90, pos_m=25, n_operators=3),
    3: dict(
        pack="MB-3", year=2035, base="P3", cargo_year_kg=150000.0 / 4, years="2033 to 2036 (four years on the slides)",
        landers=[("MEDIUM", 2, 8000, (12, 36), 8000, "MK1", ["IGN_years", "IGN_s20_30"]),
                 ("HEAVY", 2, 15000, (24, 72), 15000, "LARGE", ["IGN_years", "POD_landers"]),
                 ("CREW", 3, 1000, (24, 72), 1000, "LARGE", ["IGN_years", "NONE"])],
        cargo=[("crew supply pallet", (600, 2000), {"BASE": 1.0}, 1, 0.35, ["IGN_s62", "NTRS_6979"]),
               ("pressurized cargo module", (3500, 4000), {"BASE": 1.0}, 2, 0.15, ["NTRS_6979"]),
               ("power pallet", (600, 2000), {"POWER": 0.8, "CONSTR": 0.2}, 2, 0.20, ["NTRS_6979", "NONE"]),
               ("resource and construction pallet", (600, 2000), {"ISRU": 0.5, "CONSTR": 0.5}, 3, 0.15,
                ["NTRS_6979", "NONE"]),
               ("science payload", (50, 400), {"SCI_1": 0.7, "BASE": 0.3}, 2, 0.15, ["UG_p8", "NONE"])],
        filler=("crew supply pallet", 1, {"BASE": 1.0}),
        fleet=[("A", "MB_LOGI", "supervised"), ("A", "MB_LOGI", "supervised"), ("B", "MB_LOGI", "supervised"),
               ("C", "MB_LOGI", "supervised")],
        shares={"A": 0.50, "B": 0.35, "C": 0.15}, owners="3uneq",
        sites=["BASE", "POWER", "SCI_1", "ISRU", "CONSTR"], relay=0.99, pos_m=10, n_operators=3),
}
WANT = ("delivered", "n_delivered", "delay_mean_h", "delay_prio1_mean_h", "delivered_kg", "tonnes_delivered",
        "landed_items", "landed_kg", "undelivered", "backlog_kg", "km_total", "team_lifts", "failed_landings")
SPREAD = 0.2      # Assumed: one landing's cargo is the class mean +/- 20 %


def build(phase: int):
    """(Scenario, the full-form dict) of one pack."""
    from lunarsim.phases import PHASES as OLD
    from lunarsim.atc import p5 as P5
    from lunarsim.config import scenario_to_dict
    c = PHASES[phase]
    base = OLD[c["base"]]
    cap = sum(n * k for _, n, k, *_ in c["landers"])
    f = c["cargo_year_kg"] / cap                      # share of each lander's capacity that is cargo to haul
    if (1 + SPREAD) * f > 1:
        raise SystemExit(f"phase {phase}: the yearly cargo does not fit the landers")
    landers = {name: {"count": n, "capacity_kg": k, "payload_kg": [round((1 - SPREAD) * f * k, 1),
                                                                     round((1 + SPREAD) * f * k, 1)],
                      "offload_h": list(off), "max_item_kg": mx, "landing_class": lc, "sources": src,
                      "note": (CREW_NOTE + "; " if name == "CREW" else "") + OFF}
               for name, n, k, off, mx, lc, src in c["landers"]}
    landers["CREW"]["failure_exempt"] = True           # PREREG7 section 13 item 9 (LEAD, 5 Dec 2026)
    cargo = [{"label": lab, "mass_kg": list(m), "dest": d, "priority": pr, "share": sh, "sources": src}
             for lab, m, d, pr, sh, src in c["cargo"]]
    old_fleet = [f"{o}:{cl}" for o, cl, *_ in base.fleet]
    from lunarsim.scenario import LANDER_TYPES
    old_landed = sum(r * 0.5 * sum(LANDER_TYPES[k].payload_kg) for k, r in base.landings_per_year.items())
    old_bulk = sum(b.tonnes_per_year for b in base.bulk_flows)
    veh = vehicle_table(phase)
    n_land = sum(n for _, n, *_ in c["landers"])
    used = list(dict.fromkeys(cl for _, cl, _a in c["fleet"]))        # the classes this pack's fleet holds
    values = {
        "landings_per_year": Q(n_land, "landings", "Spec", ["IGN_years", "UG_p4"],
                               "engine (mb.landers: exact counts)", sum(base.landings_per_year.values()),
                               note="read by eye from picture slides; the meaning of each icon is inferred. NASA also "
                               "says 'up to 30 robotic landings starting in 2027' for Phase 1 against the slides' 21 "
                               "(note 07 section 2): the pack follows the slides"),
        "cargo_kg_per_year": Q(round(c["cargo_year_kg"], 1), "kg", "Inferred", ["UG_p4", "FACT"],
                               "engine (mb.landers payload_kg)", f"{old_landed:,.0f} kg of landed cargo (rates x mean "
                               f"payload) and {old_bulk:,.0f} t of regolith lots",
                               sweep=[round(0.25 * c["cargo_year_kg"], 1), round(c["cargo_year_kg"], 1)],
                               note=f"the phase's payload to the surface divided by its years ({c['years']}). NASA's "
                               "figure is payload to the surface, which includes the vehicles and instruments "
                               "themselves: as cargo to haul it is an upper bound, hence the sweep down to a quarter"),
        "cargo_share_of_lander_capacity": Q(round(f, 4), "1", "Inferred", ["UG_p4", "POD_landers"],
                                            "engine (mb.landers payload_kg = share x capacity, +/- 20 %)",
                                            note="yearly cargo over the summed capacity of the year's landers"),
        "lander_classes_kg": Q({n: k for n, _, k, *_ in c["landers"]}, "kg", "Spec", ["POD_landers", "IGN_s20_30"],
                               "engine (mb.landers capacity_kg, max_item_kg)", "CLPS 100-500, MK1 2,000-3,000, LARGE "
                               "12,000-30,000 (lunarsim/scenario.py)",
                               note="small = '500 kilogram payload capacity'; medium = 'three metric tons' in Phase 1, "
                               "the CLPS goal of 5 t in Phase 2 and 8 t in Phase 3; heavy = the low end of '15 to 100 "
                               "metric tons'. Which icon is which class is inferred. The crew lander's cargo is assumed"),
        "crew_lander_cargo_kg": Q(dict((n, k) for n, _, k, *_ in c["landers"])["CREW"], "kg", "Assumed", ["NONE"],
                                  "engine (mb.landers CREW capacity_kg)", sweep=[0, 2000]),
        "landing_cargo_spread": Q(SPREAD, "1", "Assumed", ["NONE"], "engine (mb.landers payload_kg)", sweep=[0.0, 0.5]),
        "job_sizes_kg": Q({x["label"]: x["mass_kg"] for x in cargo}, "kg", "Assumed",
                          sorted({s for x in cargo for s in x["sources"]}), "engine (mb.cargo)",
                          "consumables 60-400, science 10-150, equipment 300-2,000, infrastructure 2,000-6,000, "
                          "element 6,000-15,000 (lunarsim/scenario.py)",
                          sweep="each range scaled by 0.5 to 2",
                          note={1: "NASA prints '10kg' for the first unloading demonstration and '100s of kg' for the "
                                "Phase 1 gap; pallets come 'at the beginning of phase two'",
                                2: "pallets of up to about 2,000 kg (cargo and carrier); '0.5 to 1.5 metric tons' of "
                                "logistics. How a lander's load divides into pallets is ours. The last item of "
                                "a landing is a crew supply pallet that takes what is left of the lander's load: it "
                                "can be lighter than the range",
                                3: "pallets as in Phase 2 and pressurized cargo modules of about 4,000 kg, which take "
                                "two logistics rovers together. The last item of a landing is a crew supply pallet "
                                "that takes what is left of the lander's load: it can be lighter than the range or "
                                "heavier, up to about 2,700 kg in the 30 seeds of E63 (5 of 384 such pallets above "
                                "2,000 kg), and one above 2,000 kg takes two rovers"}[phase]),
        "cargo_class_shares": Q({x["label"]: x["share"] for x in cargo}, "1", "Assumed", ["NONE"], "engine (mb.cargo)",
                                sweep="each share +/- 0.15, renormalised"),
        "owners_cargo_shares": Q(c["shares"], "1", "Assumed", ["NONE"], "engine (cargo_owners)",
                                 "NASA 3 of 5, two companies 1 of 5 each (P1); eight owners (P2, P3)",
                                 sweep="2 equal, 3 equal, 3 unequal (50 / 35 / 15), 5 equal",
                                 note="NASA names no owners' shares. Owners are lettered: no real company is implied"),
        "fleet": Q([f"{o}:{cl}:{a}" for o, cl, a in c["fleet"]], "owner:class:autonomy", "Inferred",
                   {1: ["IGN_years", "LTV_PROGRESS"], 2: ["IGN_years", "IGN_s20_30", "NTRS_6979", "IGN_s22"],
                    3: ["IGN_s20_30", "NTRS_6979"]}[phase], "engine (fleet, mb.vehicles)", old_fleet,
                   sweep="fleet size 1 to 8 and payload class in E64",
                   note={1: "two LTVs delivered in 2028, driven from Earth",
                         2: "by 2031 the slides show three six-wheel rover icons (read as logistics rovers), two "
                         "open two-seat rovers of 2029 and 2030 (LTVs) and the enclosed rover of 2031; NASA prints "
                         "'7 rovers' for the phase. Which owner has which vehicle is assumed",
                         3: "NASA prints '4 rovers' for the phase; four logistics rovers is the pre-registered "
                         "reading (H21). Which owner has which vehicle is assumed"}[phase]),
        "vehicle_payload_kg": Q({k: veh["classes"][k]["params"]["capacity_kg"]["value"] for k in used}, "kg", "Spec",
                                ["WS25_LM", "NTRS_6979", "IGN_s22"], "engine (mb.vehicles capacity_kg)",
                                "LTV 1,500, HAUL 10,000, MICRO 300 (lunarsim/entities.py)"),
        "vehicle_speed_kmh": Q({k: {"top": v["params"].get("top_speed_kmh", {}).get("value"),
                                    "modelled_average": v["params"]["speed_kmh"]["value"]}
                                for k, v in veh["classes"].items() if k in used}, "km/h", "Spec",
                               ["IGN_s11", "IGN_s22", "REPO"],
                               "engine (mb.vehicles speed_kmh = 0.6 x top speed)", "LTV 6, HAUL 4, MICRO 3",
                               note="the logistics rover's speed is not printed: assumed 6 km/h"),
        "vehicle_slope_limit_deg": Q({k: veh["classes"][k]["params"].get("slope_limit_deg", {}).get("value", "not printed")
                                      for k in used}, "deg", "Spec",
                                     ["IGN_s11", "IGN_s22"], "carried in the file; the road list's slope classes are not "
                                     "filtered by it (a stated limit); pad siting (E61) reads it", "none"),
        "vehicle_shadow_survival_h": Q({k: veh["classes"][k]["params"].get("shadow_survival_h", {}).get("value", "not printed")
                                        for k in used}, "h", "Spec",
                                       ["IGN_s11", "IGN_s22"], "carried in the file for the safe-return rule (E65); the "
                                       "engine's night rule is the night_fraction speed rule", "night as a speed "
                                       "multiplier (night_fraction 0.15, night_speed_mult 0.6)"),
        "darkness_h": Q(300, "h", "Spec", ["DC1"], "carried in the file (E65)", "120+ h design target in a comment",
                        note="'300+ hours or more'; the User's Guide lists 120+, 150 and 354+ hours for other assets"),
        "km_per_charge": Q(10, "km", "Spec", ["LTV_PROGRESS"], "engine (mb.vehicles battery_wh = range x energy)",
                           "40 kWh battery (LTV)"),
        "km_per_day_from_earth": Q(6 if phase == 1 else None, "km/day", "Spec" if phase == 1 else "Assumed",
                                   ["LTV_PROGRESS", "NTRS_0972"] if phase == 1 else ["NONE"],
                                   "engine (mb.vehicles km_per_day)" if phase == 1 else "engine (no daily limit)", "none",
                                   sweep=[1, 6] if phase == 1 else [6, None],
                                   note="6 km a day when driven from Earth; about 1 km a day before autonomous driving "
                                   "is checked out" if phase == 1 else "assumed: no daily limit once autonomy is checked "
                                   "out; the sweep puts the 6 km a day back"),
        "sites": Q(c["sites"], "destinations", "Inferred", ["SCAN_T1"], "engine (mb.cargo dest)",
                   "nine sites: two pads and seven destinations",
                   note=f"NASA: {len(c['sites']) if phase < 3 else '3-5+'} centralized surface site(s) in this phase. We read "
                   "it as the number of places cargo goes to inside our one base; NASA's sites may be separate places "
                   "many kilometres apart, which this base does not model. Which places are active is assumed"),
        "relay_coverage": Q(c["relay"], "share of each Earth day", "Spec", ["SCAN_T2", "ESPER25"],
                            "carried in the file; set as comms.relay.coverage by the runs that switch the link rule on",
                            "no link rule (always linked)",
                            note="direct to Earth alone: 17 to 43 % of the time at polar sites; one relay 80 to 86 %"),
        "position_error_m": Q(c["pos_m"], "m (3D, 3 sigma)", "Spec", ["SCAN_T3"],
                              "carried in the file for the road-rule replays (position margin); the engine drives on "
                              "true positions", "none in the engine; 10 m to 1 km swept in E50"),
        "landers_offload_themselves": Q(True, "", "Spec", ["NTRS_0972"], "engine (cargo is ready offload_h after "
                                        "touchdown; a rover's load time is the mate time)", "the same"),
        "crewed_landings_exempt_from_failure": Q(
            True, "", "Assumed", ["NONE"], "engine (mb.landers CREW failure_exempt: the landing outcome of a crew "
            "lander is drawn from the outcomes that are not failures)", "every landing can fail (Phase 3 landing model)",
            sweep=[True, False], note="PREREG7 section 13 item 9: the loss of a crew lander is not a logistics event "
            "this model describes; the other classes keep the Phase 5 landing model, where a failed landing loses its cargo"),
        "pads_used_up": Q(True, "", "Spec", ["NTRS_8640"], "carried in the file; pad siting (E61) removes a pad whose "
                          "lander stays", "pads reused without limit"),
        "regolith_lots_t_per_year": Q(0, "t", "Assumed", ["NONE"], "engine (bulk_flows empty)",
                                      round(old_bulk, 1), sweep=[0, round(old_bulk, 1)],
                                      note="NASA prints no tonnage of regolith hauled by logistics rovers; the old "
                                      "defaults' bulk lots are left out"),
    }
    if phase == 1:
        values["first_crew"] = Q({"crew": 2, "days": [6, 7]}, "", "Spec", ["IGN1_s18"], "carried in the file",
                                 "other_duty_share 0.3")
    mb = {"pack": c["pack"], "phase": phase, "year": c["year"],
          "note": f"NASA's 2026 Moon Base plan, representative year {c['year']} (B-124, tools/moonbase/build_pack.py). "
                  "Spec = printed by NASA or the named maker; Inferred = our reading of or arithmetic on printed "
                  "numbers; Assumed = ours, with a sweep. The lander counts were read by eye from picture slides.",
          "landers": landers, "cargo": cargo,
          "filler": {"label": c["filler"][0], "priority": c["filler"][1], "dest": c["filler"][2]},
          "vehicles": veh, "values": values, "sources": SOURCES}
    sc = base.with_(
        name=c["pack"], landings_per_year={"CLPS": 0, "MK1": 0, "LARGE": 0},
        cargo_owners=P5.owner_pool(c["shares"]), bulk_flows=[],
        fleet=[(o, cl, a, "A") for o, cl, a in c["fleet"]], n_operators=c["n_operators"],
        terrain="connecting_ridge", pad_standoff_km="1", autonomy_model="driving-v1",
        landing_model={"policy": "classical", "sigma_scale": 1.0, "pad_radius_m": 50.0, "failure_policy": "lose"},
        p5=dict(P5.DEFAULTS, team_lift_share=0.0, owners=c["owners"], k=1.0), mb=mb)
    return sc, scenario_to_dict(sc)


def cmd_write():
    from lunarsim.formats import validate_scenario
    for ph in (1, 2, 3):
        sc, d = build(ph)
        errs = validate_scenario(d)
        if errs:
            raise SystemExit(f"{sc.name}: {errs}")
        p = os.path.join(OUT, f"{sc.name}.json")
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            json.dump(d, f, indent=1, ensure_ascii=False)
            f.write("\n")
        print(f"{p}: {os.path.getsize(p) / 1024:.1f} kB, valid")


def _cell(v):
    return json.dumps(v, ensure_ascii=False).replace("|", "/") if isinstance(v, (dict, list)) else str(v)


def cmd_table():
    packs = {ph: build(ph)[1]["mb"] for ph in (1, 2, 3)}
    keys = list(packs[2]["values"])
    print("| Value | MB-1 (2028) | MB-2 (2031) | MB-3 (2035) | Flag | Our old default (P1 / P2 / P3) |")
    print("|---|---|---|---|---|---|")
    for k in keys:
        v = [packs[ph]["values"].get(k) for ph in (1, 2, 3)]
        flags = "/".join(dict.fromkeys(x["flag"] for x in v if x))
        old = " / ".join(dict.fromkeys(_cell(x.get("old_default", "")) for x in v if x))
        print(f"| {k} | " + " | ".join(_cell(x["value"]) if x else "" for x in v) + f" | {flags} | {old} |")


def cmd_run(seed, max_s):
    from lunarsim import Simulation
    from lunarsim.atc import regimes as G
    sys.path.insert(0, os.path.join(ROOT, "tools", "atc"))
    from b123_ll_engine import peak_mb
    for ph in (1, 2, 3):
        sc, _ = build(ph)
        t = time.time()
        sim = Simulation(sc, G.mechanism("C_AUCTION"), seed=seed)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            s = sim.run()
        by = {}
        for _, lt, _pad in sim.landing_schedule:
            by[lt.name] = by.get(lt.name, 0) + 1
        keep = {k: (round(v, 3) if isinstance(v, float) else v) for k, v in s.items()
                if k in WANT or k.startswith("p5_heavy")}
        print(f"{sc.name} seed {seed}: {time.time() - t:.1f} s, peak {peak_mb():.0f} MB, "
              f"landings {by}, summary keys {len(s)}: {json.dumps(keep)}", flush=True)
        if time.time() - t > max_s:
            break


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["write", "table", "run"])
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--max-seconds", type=float, default=480.0)
    a = ap.parse_args()
    faulthandler.dump_traceback_later(a.max_seconds, exit=True)
    {"write": cmd_write, "table": cmd_table}.get(a.cmd, lambda: cmd_run(a.seed, a.max_seconds))()
