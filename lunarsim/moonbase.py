"""The Moon Base scenario block (Phase 7, B-124): NASA's 2026 plan as an opt-in demand and fleet description.

Scenario.mb (None = every earlier behaviour, byte-identical) is an object written by tools/moonbase/build_pack.py:

    "mb": {
      "pack": "MB-2", "phase": 2, "year": 2031, "note": "...",
      "landers": {<class id>: {"count": 3,               landings of this class in one year (exact, not a rate)
                               "capacity_kg": 5000,       the class's payload capacity as NASA words it
                               "payload_kg": [lo, hi],    cargo that needs surface transport, one landing
                               "offload_h": [lo, hi], "max_item_kg": ..., "landing_class": "CLPS" | "MK1" | "LARGE",
                               "failure_exempt": true,    optional: this class's landings never fail (crew landers)
                               "sources": [...]}},
      "cargo": [{"label", "mass_kg": [lo, hi], "dest": {site: weight}, "priority": 1 | 2 | 3, "share", "sources"}],
      "filler": {"label", "priority", "dest": {site: weight}},
      "vehicles": {"rules": {...}, "classes": {<class id>: {"name", "params": {<name>: quantity}}}},
      "values": {<key>: {"value", "unit", "flag", "sources", "used_by", "old_default", ...}},
      "sources": {<id>: {"doc", "where", "url", "quote", "read"}}
    }

What the engine does with it (four places, each behind `sc.mb is not None`):
- landings(): each lander class lands exactly `count` times in a year of horizon (rounded for other horizons), at
  times uniform over the horizon. A Poisson process conditioned on its count has exactly this law, so the only
  change from sample_landings is that the count is NASA's and not a draw. Classes are drawn in sorted id order, so
  the key order of the file never matters.
  A class with "failure_exempt" draws its landing outcome from the outcomes that are not failures (the engine draws
  again while the outcome is a failure): the loss of a crew lander is not a logistics event this model describes.
- manifest_kwargs(): the cargo classes and the filler handed to scenario.sample_cargo_manifest in place of the
  built-in CARGO_CLASSES (same drawing code).
- vehicle_class(): fleet class ids found in mb.vehicles are built from that table (the format of
  lunarsim/atc/vehicles-p5.json, every parameter a quantity with flag, confidence and source); Scenario.p5
  class_overrides still apply by name. Ids not in the table fall through to the earlier lookups.
"values" and "sources" are documentation carried in the file (the table the report and the site show); the engine
does not read them. validate() checks that every source id used anywhere in the block exists.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from .scenario import HOURS_PER_DAY, LanderType

LANDING_CLASSES = ("CLPS", "MK1", "LARGE")      # the landing-outcome model's classes (lunarsim/lander/classes.py)
FLAGS = ("Spec", "Inferred", "Assumed", "Modelled", "Measured")
KEYS = {"pack", "phase", "year", "note", "landers", "cargo", "filler", "vehicles", "values", "sources"}
REQUIRED = ("pack", "phase", "year", "landers", "cargo", "filler", "sources")


def lander_types(mb: Dict[str, Any]) -> Dict[str, LanderType]:
    """LanderType per class id, in sorted id order. `model` names the landing-outcome class it lands as."""
    out = {}
    for name in sorted(mb["landers"]):
        c = mb["landers"][name]
        lt = LanderType(name, (float(c["payload_kg"][0]), float(c["payload_kg"][1])),
                        (float(c["offload_h"][0]), float(c["offload_h"][1])), True, float(c["max_item_kg"]))
        lt.model = c.get("landing_class", "CLPS")
        lt.no_failure = bool(c.get("failure_exempt", False))
        out[name] = lt
    return out


def landings(rng: np.random.Generator, sc, pads: List[str]) -> List[Tuple[float, LanderType, str]]:
    """(time, lander type, pad): `count` landings per class and year, uniform times, pads drawn as sample_landings."""
    years = sc.horizon_h / (365 * HOURS_PER_DAY)
    types = lander_types(sc.mb)
    out = []
    for name, lt in types.items():
        n = int(round(float(sc.mb["landers"][name]["count"]) * years))
        times = np.sort(rng.uniform(0, sc.horizon_h, n))
        for t in times:
            out.append((float(t), lt, str(rng.choice(pads))))
    out.sort(key=lambda x: x[0])
    return out


def cargo_classes(mb: Dict[str, Any]) -> List[tuple]:
    """The block's cargo classes in the tuple shape of scenario.CARGO_CLASSES."""
    return [(c["label"], (float(c["mass_kg"][0]), float(c["mass_kg"][1])), dict(c["dest"]), int(c["priority"]),
             float(c["share"])) for c in mb["cargo"]]


def manifest_kwargs(mb: Dict[str, Any]) -> Dict[str, Any]:
    f = mb["filler"]
    return {"classes": cargo_classes(mb), "filler": (f["label"], int(f["priority"]), dict(f["dest"]))}


def vehicle_class(name: str, sc):
    """The class `name` from mb.vehicles (None if the block has no such class)."""
    doc = (sc.mb or {}).get("vehicles")
    if not doc or name not in doc.get("classes", {}):
        return None
    from .atc import vehicles as V
    ov = ((sc.p5 or {}).get("class_overrides") or {}).get(name)
    return V.build(name, ov, doc=doc)


def class_ids(mb: Optional[Dict[str, Any]]) -> Tuple[str, ...]:
    return tuple(((mb or {}).get("vehicles") or {}).get("classes", {}))


def expected_cargo_kg(mb: Dict[str, Any]) -> float:
    """Mean cargo mass a year implied by the lander classes (count x mid payload)."""
    return float(sum(c["count"] * 0.5 * (c["payload_kg"][0] + c["payload_kg"][1]) for c in mb["landers"].values()))


def _num(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _pair(x) -> bool:
    return isinstance(x, list) and len(x) == 2 and all(_num(v) for v in x) and x[0] <= x[1]


def validate(mb: Any, sites: Optional[List[str]] = None) -> List[str]:
    """Structural check of an `mb` block. `sites`: the destination names the world knows (default: the nine-site
    layout's non-pad sites)."""
    if not isinstance(mb, dict):
        return ["expected an object"]
    errs: List[str] = []
    extra = set(mb) - KEYS
    if extra:
        errs.append(f"unknown keys {sorted(extra)}")
    for k in REQUIRED:
        if k not in mb:
            errs.append(f"missing {k}")
    if errs:
        return errs
    if sites is None:
        from .world import build_default_world
        sites = build_default_world().destinations
    src = mb["sources"]
    if not isinstance(src, dict) or not src:
        return ["sources: expected a non-empty object"]
    for sid, s in src.items():
        for f in ("doc", "where", "quote"):
            if not (isinstance(s, dict) and str(s.get(f, "")).strip()):
                errs.append(f"sources.{sid}: missing {f}")

    def refs(where: str, ids) -> None:
        if not isinstance(ids, list) or not ids:
            errs.append(f"{where}: needs a non-empty list of source ids")
            return
        for i in ids:
            if i not in src:
                errs.append(f"{where}: unknown source id {i!r}")

    def dests(where: str, d) -> None:
        if not (isinstance(d, dict) and d and all(_num(w) and w > 0 for w in d.values())):
            errs.append(f"{where}: expected {{site: positive weight}}")
            return
        for s in d:
            if s not in sites:
                errs.append(f"{where}: unknown site {s!r} (known: {sorted(sites)})")

    if not (isinstance(mb["landers"], dict) and mb["landers"]):
        errs.append("landers: expected a non-empty object")
    else:
        for name, c in mb["landers"].items():
            w = f"landers.{name}"
            if not isinstance(c, dict):
                errs.append(f"{w}: expected an object")
                continue
            if not (_num(c.get("count")) and c["count"] >= 0 and float(c["count"]).is_integer()):
                errs.append(f"{w}.count: expected a whole number of landings a year")
            for k in ("payload_kg", "offload_h"):
                if not _pair(c.get(k)):
                    errs.append(f"{w}.{k}: expected [low, high]")
            for k in ("capacity_kg", "max_item_kg"):
                if not (_num(c.get(k)) and c[k] > 0):
                    errs.append(f"{w}.{k}: expected a positive number")
            if _pair(c.get("payload_kg")) and _num(c.get("capacity_kg")) and c["payload_kg"][1] > c["capacity_kg"] + 1e-9:
                errs.append(f"{w}: payload above the class capacity")
            if not isinstance(c.get("failure_exempt", False), bool):
                errs.append(f"{w}.failure_exempt: expected true or false")
            if c.get("landing_class", "CLPS") not in LANDING_CLASSES:
                errs.append(f"{w}.landing_class: expected one of {LANDING_CLASSES}")
            refs(f"{w}.sources", c.get("sources"))
    if not (isinstance(mb["cargo"], list) and mb["cargo"]):
        errs.append("cargo: expected a non-empty list")
    else:
        for i, c in enumerate(mb["cargo"]):
            w = f"cargo[{i}]"
            if not isinstance(c, dict) or not isinstance(c.get("label"), str):
                errs.append(f"{w}: expected an object with a label")
                continue
            if not _pair(c.get("mass_kg")):
                errs.append(f"{w}.mass_kg: expected [low, high]")
            if c.get("priority") not in (1, 2, 3):
                errs.append(f"{w}.priority: expected 1, 2 or 3")
            if not (_num(c.get("share")) and c["share"] > 0):
                errs.append(f"{w}.share: expected a positive number")
            dests(f"{w}.dest", c.get("dest"))
            refs(f"{w}.sources", c.get("sources"))
        if not errs:
            lo = min(c["mass_kg"][0] for c in mb["cargo"])
            for name, c in mb["landers"].items():
                if c["max_item_kg"] <= lo:
                    errs.append(f"landers.{name}: no cargo class fits under max_item_kg {c['max_item_kg']}")
    f = mb["filler"]
    if not (isinstance(f, dict) and isinstance(f.get("label"), str) and f.get("priority") in (1, 2, 3)):
        errs.append("filler: expected {label, priority, dest}")
    else:
        dests("filler.dest", f.get("dest"))
    if mb.get("vehicles") is not None:
        v = mb["vehicles"]
        if not (isinstance(v, dict) and isinstance(v.get("classes"), dict) and isinstance(v.get("rules"), dict)):
            errs.append("vehicles: expected {rules, classes}")
        else:
            from .atc import vehicles as V
            for cid in v["classes"]:
                if not (cid.startswith("MB_") and cid[3:].replace("_", "").isalnum() and cid == cid.upper()):
                    errs.append(f"vehicles.classes: id {cid!r} must be MB_ followed by capitals, digits or _")
            try:
                errs += [f"vehicles: {e}" for e in V.validate(v)]
            except (KeyError, TypeError) as e:
                errs.append(f"vehicles: malformed table ({type(e).__name__}: {e})")
    for k, q in (mb.get("values") or {}).items():
        w = f"values.{k}"
        if not isinstance(q, dict) or "value" not in q:
            errs.append(f"{w}: expected a quantity with a value")
            continue
        if q.get("flag") not in FLAGS:
            errs.append(f"{w}.flag: expected one of {FLAGS}")
        if not str(q.get("used_by", "")).strip():
            errs.append(f"{w}: missing used_by")
        refs(f"{w}.sources", q.get("sources"))
        if q.get("flag") == "Assumed" and "sweep" not in q:
            errs.append(f"{w}: an assumed value needs a sweep")
    return errs
