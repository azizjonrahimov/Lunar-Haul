"""Phase 8: engine revision 8, the corrected accounting. The default since Phase 10 (E78, docs/phase10/RESULTS.md).

Scenario.p8 = None (not set) is revision 8: every correction on. Scenario.p8 = {"fixes": []} (or "none"), or the
environment variable LUNARSIM_ENGINE_REV=7 for scenarios that do not set p8, is the published engine of Phases 1-7
("revision 7"), value for value. {"fixes": ["battery", ...]} switches on the named ones only, so the bug-impact
study (E71, tools/phase8/run_e71.py) can attribute a change in a headline number to one fix.

Each fix, the file and line of the fault, and the evidence are in docs/phase8/BACKEND_PLAN.md section 2.2 and
research_notes/phase8/R5_bug_hunt.md. In short:

battery           A job charged only its shortfall, then the pack was credited as full: energy from nowhere. Now the
                  pack ends at (charge before + energy charged - energy used); a team charges in parallel, not in turn.
driving_hours     The fault clock and "hours driving" counted charging and road waits. Now the planned job hours only.
operator_hours    Operator hours, the operator booking and the job price ran through charging, fault repair and the
                  whole night of hibernation (about 106 h for a dormant rover). Now the planned job hours; the
                  operator is booked until the vehicle goes dormant, not until it wakes.
reposition_costs  An empty repositioning drive used no energy, no operator and could not fault. Now it does.
delivery_times    An item's delivery time was the job's whole duration (delays included) split evenly over the stops.
                  Now it is the end of the item's own unloading in the plan, moved by the delays that came before it.
multi_night       A job that ran into the night waited one night, however long it was. Now one night per night start.
load_energy       Every loaded leg was charged for the starting load, and a backhaul leg a flat +30 %. Now the mass
                  on board on each leg.
night_backhaul    The marketplace added backhaul after its night check, so the committed job could run into the dark.
                  Now the full job is checked and the backhaul dropped if it fails.
bundle_shrink     A bundle that could not finish before dark cost its vehicle the whole dispatch call (the comment
                  promised to shrink the bundle). Now shorter bundles are tried, and only that vehicle-item pair is
                  ruled out for the call.
backhaul_pack     Backhaul was packed across pads and then cut to one pad, wasting the reserved capacity. Now the pad
                  with the most return mass is chosen first.
idle_charge       An idle vehicle recharged in the dark, anywhere. Now only while its site is lit, or at a site with
                  power (base, depot, power plant).
teleop_rtt_bin    A round trip halfway between two driving-table columns (the default 5 s sits between 4 s and 6 s)
                  used the faster column. Now the two columns are interpolated.

Not a fix (looked at and left): World.Site.night_dark is True for every site and read by nothing; the PSR site is a
crater rim, so barring solar vehicles from it would be a new assumption, not a correction.
"""
from __future__ import annotations

from typing import FrozenSet

FIXES = ("battery", "driving_hours", "operator_hours", "reposition_costs", "delivery_times", "multi_night",
         "load_energy", "night_backhaul", "bundle_shrink", "backhaul_pack", "idle_charge", "teleop_rtt_bin")
P8_KEYS = {"fixes", "note"}
CHARGER_KINDS = ("base", "depot", "power")      # site kinds with power for an idle vehicle to charge from in the dark
ENGINE_REV = 8
NONE: FrozenSet[str] = frozenset()


ENV = "LUNARSIM_ENGINE_REV"     # "7": the published engine for scenarios that do not set p8 (reproducing Phases 1-7)
REV7 = {"fixes": []}            # Scenario.p8 for the published engine


def default_rev() -> int:
    """The engine revision of a scenario that does not set p8: 8, or 7 when LUNARSIM_ENGINE_REV is "7"."""
    import os
    v = os.environ.get(ENV, "").strip()
    if v not in ("", "7", "8"):
        raise ValueError(f"{ENV} must be 7 or 8, not {v!r}")
    return 7 if v == "7" else 8


def fixes(sc) -> FrozenSet[str]:
    """The set of corrections a scenario switches on: all of them for Scenario.p8 = None (revision 8, the default
    since Phase 10), none when LUNARSIM_ENGINE_REV is "7" and the scenario does not set p8."""
    cfg = getattr(sc, "p8", None)
    if cfg is None:
        return frozenset(FIXES) if default_rev() == 8 else NONE
    if not isinstance(cfg, dict):
        raise ValueError("Scenario.p8 must be a dict, e.g. {'fixes': 'all'}")
    unknown = set(cfg) - P8_KEYS
    if unknown:
        raise ValueError(f"unknown p8 keys {sorted(unknown)}; known: {sorted(P8_KEYS)}")
    f = cfg.get("fixes", "all")
    if f == "all":
        return frozenset(FIXES)
    if f == "none":
        return NONE
    if isinstance(f, str):
        f = [f]
    bad = sorted(set(f) - set(FIXES))
    if bad:
        raise ValueError(f"unknown p8 fixes {bad}; known: {list(FIXES)}")
    return frozenset(f)


def all_on(sc):
    """The scenario with every correction on (the default of every Phase 8 run, and of every run since Phase 10)."""
    return sc.with_(p8={"fixes": "all"})


def rev7(sc):
    """The scenario on the published engine (revision 7)."""
    return sc.with_(p8=dict(REV7))


def engine_rev(sc) -> str:
    """'7', '8', or '8-partial' (some fixes): the label written beside a run's outputs."""
    f = fixes(sc)
    return "7" if not f else ("8" if f == frozenset(FIXES) else "8-partial")
