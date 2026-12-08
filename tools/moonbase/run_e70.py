"""B-143: E70, the load at which dispatch starts to matter (PREREG7 section 25; plan section 17).

    python tools/moonbase/run_e70.py probe [--m 16,64,256] [--each-seconds 300]   blind: seconds, peak MB, jobs only
    python tools/moonbase/run_e70.py run   --m 1,2 [--rules ...] [--arms base,nofail] [--seeds 1-30] [--max-seconds 500]
    python tools/moonbase/run_e70.py pin                                         rung 1 against the stored E63 rows
    python tools/moonbase/run_e70.py status                                      rows per cell and the saturation marks
    python tools/moonbase/run_e70.py table                                       results/E70_load_ladder.json

E70 is a description with a forecast, no hypothesis and no verdict. The third-phase pack of the Moon Base scenario
(MB-3, tools/moonbase/build_pack.py build(3), as E63 ran it) with the landings a year of every lander class
multiplied by m; the cargo of one landing, the cargo classes, the fleet, the operators, the sites, the night, the
faults and the other duties are unchanged. No number of E70 above m = 1 is NASA's plan: the scenario change is the
experiment. Rungs 1, 2, 4, ... 256 in rising order; no rung above the first at which both the marketplace's and
random allocation's cells are marked "cannot keep up", and none whose runs do not fit the time cap of section 25
item 3 by the probe.

Rules (arm "base", the pack as it is): marketplace, random, inhouse (tools/moonbase/rules.py RULES, as E63), and as
descriptions marketplace_no_night (lunarsim/dispatch.py, E63b's rule) and pooled_greedy. Arm "nofail", a description:
the marketplace and random allocation with every lander class exempt from failure (the switch of PREREG7 section 13
item 9, set in the scenario data), so that the cargo on the surface is the same under both rules on every seed.

"Cannot keep up" (section 25 item 6): the 95 % interval of the cell's mean backlog slope lies wholly above zero AND
the mean slope is at least 1 % of the mass that reaches the surface a day. A pair is read only at rungs where neither
of its two cells is marked.

The reading (item 7): the crossover multiplier is the smallest m at which the marketplace minus random allocation
(mean delay of urgent cargo, censored, paired by seed) is below zero with its 95 % interval excluding zero and stays
so at every larger rung that is read.

Rows go to results/E70_runs.csv at once, keyed by cell and seed (the conventions of run_e63.py, whose outcomes and
bootstrap this file uses unchanged). run_e63.py, rules.py and build_pack.py are not edited: no stamp of E61 to E64
moves. One process, in the foreground; --max-seconds stops it (faulthandler) if a run hangs.
"""
from __future__ import annotations

import argparse
import copy
import faulthandler
import hashlib
import json
import math
import os
import sys
import time
import warnings
from typing import Any, Dict, List, Optional

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (ROOT, HERE, os.path.join(ROOT, "tools", "atc")):
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import build_pack as B  # noqa: E402
import rules as R  # noqa: E402
import run_e63 as M  # noqa: E402

EXP = "E70"
PACK, PHASE = "MB-3", 3
RUNGS = (1, 2, 4, 8, 16, 32, 64, 128, 256)
SEEDS = tuple(range(1, 31))
READ_RULES = ("marketplace", "random")                         # the two rules of the reading
RULES = ("marketplace", "random", "inhouse", "marketplace_no_night", "pooled_greedy")
ARMS = {"base": RULES, "nofail": READ_RULES}
BOOT_SEED = 20261207
SLOPE_SHARE = 0.01                                             # item 6, the second clause
MIN_EQUAL_SEEDS = 10                                           # item 9: the equal-outcome pairing needs ten seeds
CAP_S = 6 * 9 * 60                                             # item 3: six chunks of nine minutes for the two rules
LANDING_OUTCOME = ("failed_landings", "offpad_landings", "cargo_lost_kg")      # as tools/moonbase/run_e65.py
PIN_COLS = ("urgent_delay_cens_h", "delivered_kg", "km_total", "utilisation")
PIN_SOURCE = {"marketplace": ("E63", "marketplace"), "random": ("E63", "random"), "inhouse": ("E63", "inhouse"),
              "pooled_greedy": ("E63", "pooled_greedy"), "marketplace_no_night": ("E63b", "marketplace_no_night")}
PROBE = os.path.join(M.RESULTS, "E70_probe.json")
OUT = os.path.join(M.RESULTS, "E70_load_ladder.json")
METRICS = ("urgent_delay_cens_h", "urgent_delay_h", "urgent_within24", "utilisation", "urgent_items",
           "urgent_undelivered", "delivered_share", "backlog_kg_days", "backlog_slope_kg_day", "backlog_end_kg",
           "surface_kg_day", "set_aside_share", "night_strandings", "jobs", "km_total", "failed_landings",
           "cargo_lost_kg", "landings")
PAIR_METRICS = ("urgent_delay_cens_h", "urgent_delay_h", "urgent_within24", "utilisation", "delivered_share",
                "night_strandings")


# ------------------------------------------------------------------------------------------------ scenario and runs
def key(m: int, rule: str, arm: str = "base") -> str:
    return f"{PACK};m={m};rule={rule};arm={arm}"


def scenario(m: int, arm: str = "base"):
    """MB-3 with the landings a year of every lander class times m; arm "nofail": no lander class can fail."""
    if int(m) != m or m < 1:
        raise ValueError("the multiplier is a whole number from 1")
    sc, _ = B.build(PHASE)
    mb = copy.deepcopy(sc.mb)
    for c in mb["landers"].values():
        c["count"] = int(c["count"]) * int(m)
        if arm == "nofail":
            c["failure_exempt"] = True
    if arm not in ARMS:
        raise ValueError("arm is base or nofail")
    return sc.with_(mb=mb)


def mechanism(rule: str):
    if rule == "marketplace_no_night":
        from lunarsim import dispatch as D
        return D.MECHANISMS[rule]
    return R.RULES[rule]


def surface_kg(sim) -> float:
    """Cargo that reached the surface and was not lost (the `landed` of run_e63.outcomes)."""
    pads = set(sim.world.pads)
    heavy = list(getattr(getattr(sim, "p5", None), "heavy", None) or [])
    return float(sum(c.mass_kg for c in sim.all_cargo if c.origin in pads and not getattr(c, "lost", False)
                     and getattr(c, "cls", "") != "return") + sum(c.mass_kg for c in heavy))


def simulate(m: int, rule: str, arm: str, seed: int):
    from lunarsim import Simulation
    sim = Simulation(scenario(m, arm), mechanism(rule), seed=seed)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        s = sim.run()
    return sim, s


def run_one(m: int, rule: str, arm: str, seed: int) -> Dict[str, Any]:
    t0 = time.time()
    sim, s = simulate(m, rule, arm, seed)
    row: Dict[str, Any] = {"exp": EXP, "pack": PACK, "m": int(m), "rule": rule, "arm": arm, "cell": key(m, rule, arm),
                           "seed": int(seed), "vehicles": len(sim.vehicles), "landings": len(sim.landing_schedule)}
    row.update({k: s[k] for k in M.KEEP if k in s and np.isscalar(s[k])})
    row.update(M.outcomes(sim, s))
    row["surface_kg_day"] = surface_kg(sim) / (float(sim.sc.horizon_h) / 24.0)
    row["run_s"] = round(time.time() - t0, 2)
    row["peak_mb"] = peak_mb()
    return row


def peak_mb() -> float:
    try:
        from b123_ll_engine import peak_mb as f
        return round(float(f()), 1)
    except Exception:
        return float("nan")


def room_gb() -> float:
    """Available memory plus what this process holds at its peak: the figure a floor is compared with."""
    g, p = M.free_gb(), peak_mb()
    return g + (p / 1024.0 if p == p else 0.0)


def load() -> pd.DataFrame:
    return M.load_runs(EXP)


def parse_list(spec: Optional[str], default) -> List[Any]:
    return [x.strip() for x in spec.split(",")] if spec else list(default)


# ------------------------------------------------------------------------------------------------ commands: runs
def cmd_probe(ms: List[int], each_s: float) -> None:
    """Blind: prints and stores seconds, peak memory and the number of jobs of seed 1; no outcome is shown or kept."""
    out = {"note": "E70 timing probe, seed 1; no outcome of a run is stored (PREREG7 section 25 item 10)", "runs": []}
    if os.path.isfile(PROBE):
        with open(PROBE, encoding="utf-8") as f:
            out = json.load(f)
    for m in ms:
        for rule in READ_RULES:
            faulthandler.dump_traceback_later(each_s, exit=True)
            t0 = time.time()
            sim, s = simulate(m, rule, "base", 1)
            dt = time.time() - t0
            faulthandler.cancel_dump_traceback_later()
            rec = {"m": int(m), "rule": rule, "seconds": round(dt, 2), "peak_mb": peak_mb(), "jobs": int(s["jobs"]),
                   "landings": len(sim.landing_schedule)}
            del sim, s
            out["runs"] = [r for r in out["runs"] if not (r["m"] == m and r["rule"] == rule)] + [rec]
            with open(PROBE, "w", encoding="utf-8", newline="\n") as f:
                json.dump(out, f, indent=1)
                f.write("\n")
            print(f"  m={m} {rule}: {rec['seconds']} s, peak {rec['peak_mb']} MB, {rec['jobs']} jobs, "
                  f"{rec['landings']} landings", flush=True)


def cmd_run(ms: List[int], rules_: List[str], arms: List[str], seeds: List[int], max_s: float, floor_gb: float) -> bool:
    t0 = time.time()
    d = load()
    done = set(zip(d["cell"], d["seed"])) if len(d) else set()
    last: Dict[str, float] = {}
    if len(d):
        last = d.groupby("cell")["run_s"].max().to_dict()
    n_new = 0
    for m in ms:
        below = [k for k in RUNGS if k < m]
        if any(k not in rungs_done(d) for k in below):
            print(f"E70: m = {m} not started: a lower rung lacks the 30 seeds of the two rules of the reading "
                  "(the ladder is run in rising order)", flush=True)
            return False
        sat = [k for k in below if all(mark(_sub(d, k, r))["cannot_keep_up"] for r in READ_RULES)]
        if sat:
            print(f"E70: m = {m} not started: both rules of the reading cannot keep up at m = {min(sat)} "
                  "(PREREG7 section 25 item 3)", flush=True)
            return False
        for arm in arms:
            for rule in rules_:
                if rule not in ARMS[arm]:
                    continue
                k = key(m, rule, arm)
                for seed in seeds:
                    if (k, seed) in done:
                        continue
                    est = last.get(k)
                    if est is None:                    # a cell not yet timed: the same rule one rung below, times 4
                        est = 4.0 * last.get(key(m // 2, rule, arm), 0.5) if m > 1 else 0.5
                    if time.time() - t0 + 1.5 * est + 5.0 > max_s:
                        print(f"E70: time limit after {n_new} new runs (next {k} seed {seed}, about {est:.0f} s); "
                              f"run again", flush=True)
                        return False
                    g = room_gb()
                    if g == g and g < floor_gb:
                        print(f"E70: stopping before {k} seed {seed}: {M.free_gb():.2f} GB available, with this "
                              f"process {g:.2f} GB, under {floor_gb} GB", flush=True)
                        return False
                    row = run_one(m, rule, arm, seed)
                    last[k] = max(last.get(k, 0.0), row["run_s"])
                    M._append(EXP, row)
                    done.add((k, seed))
                    n_new += 1
                print(f"  {k}: done ({time.time() - t0:.0f} s)", flush=True)
        d = load()
    print(f"E70: m {ms}, arms {arms}: done ({n_new} new runs, {time.time() - t0:.0f} s, peak {peak_mb()} MB)", flush=True)
    return True


def _same(a: pd.Series, b: pd.Series) -> bool:
    try:
        x, y = a.to_numpy(float), b.to_numpy(float)
    except (TypeError, ValueError):
        return bool((a.astype(str).to_numpy() == b.astype(str).to_numpy()).all())
    return bool(np.all((x == y) | (np.isnan(x) & np.isnan(y))))


def pins(d: Optional[pd.DataFrame] = None) -> Dict[str, Any]:
    """Rung 1 of E70 against the stored rows of E63 (and E63b for the marketplace without its night check)."""
    d = load() if d is None else d
    out: Dict[str, Any] = {"columns": list(PIN_COLS), "rules": {}}
    ok = True
    for rule, (exp, name) in PIN_SOURCE.items():
        a = d[(d["m"] == 1) & (d["rule"] == rule) & (d["arm"] == "base")].sort_values("seed") if len(d) else d
        s = M.load_runs(exp)
        b = s[(s["pack"] == PACK) & (s["rule"] == name)].sort_values("seed")
        common = [c for c in a.columns if c in b.columns and c not in ("exp", "rule", "cell", "run_s", "peak_mb")]
        rec: Dict[str, Any] = {"stored": f"results/{exp}_runs.csv, {PACK}, {name}", "seeds": int(len(a))}
        if len(a) != len(SEEDS) or list(a["seed"]) != list(b["seed"]):
            rec["equal"] = False
            rec["why"] = "the 30 seeds are not all there"
        else:
            diff = [c for c in common if not _same(a[c].reset_index(drop=True), b[c].reset_index(drop=True))]
            rec["equal"] = not any(c in diff for c in PIN_COLS)
            rec["columns_compared"] = len(common)
            rec["columns_that_differ"] = diff
        ok = ok and rec["equal"]
        out["rules"][rule] = rec
    out["all_equal"] = bool(ok)
    return out


# ------------------------------------------------------------------------------------------------ the table
def _rng() -> np.random.Generator:
    return np.random.default_rng(BOOT_SEED)


def _sub(d: pd.DataFrame, m: int, rule: str, arm: str = "base") -> pd.DataFrame:
    return d[d["cell"] == key(m, rule, arm)]


def complete(d: pd.DataFrame, m: int, rule: str, arm: str = "base") -> bool:
    return len(d) > 0 and int(_sub(d, m, rule, arm)["seed"].nunique()) == len(SEEDS)


def mark(x: pd.DataFrame) -> Dict[str, Any]:
    """Section 25 item 6 for one cell."""
    sl = M.boot_mean(x["backlog_slope_kg_day"].to_numpy(float), _rng())
    rate = float(x["surface_kg_day"].mean())
    share = sl["mean"] / rate if rate > 0 else float("nan")
    h21_fails = bool(sl["lo"] > 0)
    return {"backlog_slope_kg_day": sl, "surface_kg_day": rate, "slope_share_of_surface_rate": share,
            "h21_rule_fails": h21_fails, "slope_at_least_1_percent": bool(share >= SLOPE_SHARE),
            "cannot_keep_up": bool(h21_fails and share >= SLOPE_SHARE)}


def cell_table(d: pd.DataFrame, m: int, rule: str, arm: str) -> Dict[str, Any]:
    x = _sub(d, m, rule, arm)
    out: Dict[str, Any] = {"m": m, "rule": rule, "arm": arm, "n": int(len(x))}
    for k in METRICS:
        if k in x.columns:
            out[k] = M.boot_mean(x[k].to_numpy(float), _rng())
    out["mark"] = mark(x)
    out["run_s_mean"] = float(x["run_s"].mean())
    return out


def pair_table(a: pd.DataFrame, b: pd.DataFrame) -> Dict[str, Any]:
    out = {k: M.paired(a, b, k, _rng()) for k in PAIR_METRICS}
    ai, bi = a.set_index("seed"), b.set_index("seed")
    other = [int(s) for s in ai.index if s in bi.index and any(ai.loc[s, c] != bi.loc[s, c] for c in LANDING_OUTCOME)]
    keep_a, keep_b = a[~a["seed"].isin(other)], b[~b["seed"].isin(other)]
    eq: Dict[str, Any] = {"status": "description (seeds chosen after the fact); given where at least "
                                    f"{MIN_EQUAL_SEEDS} seeds remain", "seeds": int(len(keep_a)),
                          "seeds_where_the_landing_outcomes_differ": other}
    if len(keep_a) >= MIN_EQUAL_SEEDS:
        eq["urgent_delay_cens_h"] = M.paired(keep_a, keep_b, "urgent_delay_cens_h", _rng())
    out["equal_landing_outcomes_only"] = eq
    return out


def rungs_done(d: pd.DataFrame, rules_=READ_RULES, arm: str = "base") -> List[int]:
    return [m for m in RUNGS if all(complete(d, m, r, arm) for r in rules_)]


def reading(pairs: Dict[int, Dict[str, Any]], cells: Dict[str, Dict[str, Any]], end: Dict[str, Any]) -> Dict[str, Any]:
    """Section 25 item 7, from the pairs marketplace minus random of the arm 'base'."""
    ms = sorted(pairs)
    read = [m for m in ms if pairs[m]["read"]]
    below = {m: bool(pairs[m]["urgent_delay_cens_h"]["hi"] < 0) for m in read}
    above = {m: bool(pairs[m]["urgent_delay_cens_h"]["lo"] > 0) for m in read}
    cross = next((m for m in read if all(below[k] for k in read if k >= m)), None)
    first_marked = {r: next((m for m in ms if cells[key(m, r)]["mark"]["cannot_keep_up"]), None) for r in READ_RULES}
    out: Dict[str, Any] = {
        "rungs_run": ms, "rungs_read": read, "rungs_not_read": [m for m in ms if m not in read],
        "difference_h_by_rung": {str(m): {k: pairs[m]["urgent_delay_cens_h"][k] for k in ("diff", "lo", "hi")}
                                 for m in ms},
        "rungs_read_with_the_marketplace_ahead": [m for m in read if below[m]],
        "rungs_read_with_random_allocation_ahead": [m for m in read if above[m]],
        "first_rung_marked": first_marked, "crossover_m": cross, "ladder_end": end}
    if cross is not None:
        up = [m for m in read if m >= cross]
        diffs = [pairs[m]["urgent_delay_cens_h"]["diff"] for m in up]
        out["utilisation_at_the_crossover"] = {r: cells[key(cross, r)]["utilisation"] for r in READ_RULES}
        out["advantage_keeps_growing"] = bool(all(b < a for a, b in zip(diffs, diffs[1:]))) if len(up) > 1 else None
        u = 100 * out["utilisation_at_the_crossover"]["marketplace"]["mean"]
        if len(up) > 1:
            tail = "and at every larger load that was read."
        else:
            tail = ("the highest load that was read: above it both rules could not keep up, so whether the advantage "
                    "keeps growing cannot be read.")
        out["crossover_is_the_highest_rung_read"] = bool(len(up) == 1)
        out["located_between"] = [max([m for m in read if m < cross], default=None), cross]
        out["sentence"] = (f"The marketplace is ahead of random allocation from {cross} times NASA's landings a year, "
                           f"where its vehicles are busy {u:.1f} % of the year; this is {tail}")
    elif end.get("reason") == "time" and not all(v is not None for v in first_marked.values()):
        out["sentence"] = (f"No crossover up to m = {max(ms)}, the fleet not yet saturated; not settled.")
    else:
        out["sentence"] = ("The marketplace never beat random allocation on this base at any load it could carry.")
    if first_marked["marketplace"] != first_marked["random"]:
        out["load_each_rule_carries"] = ("a result of its own, not a difference in delay: the first rung marked is "
                                         f"{first_marked['random']} for random allocation and "
                                         f"{first_marked['marketplace']} for the marketplace (None = never marked)")
    return out


def forecast(read: Dict[str, Any], pairs: Dict[str, Dict[int, Dict[str, Any]]], cells: Dict[str, Dict[str, Any]],
             ms: List[int]) -> Dict[str, Any]:
    """Section 25 item 8, held against the result. Each clause: what was forecast, what was found, held or not."""
    mr = pairs["random"]
    cross = read["crossover_m"]
    small = [m for m in (2, 4, 8) if m in mr and mr[m]["read"]]
    a = {"forecast": "at multipliers 2 to 8 random allocation stays ahead or equal",
         "found": {str(m): [mr[m]["urgent_delay_cens_h"][k] for k in ("diff", "lo", "hi")] for m in small},
         "held": bool(small and all(mr[m]["urgent_delay_cens_h"]["hi"] >= 0 for m in small)) if small else None}
    b = {"forecast": "a crossover exists below saturation", "found": cross, "held": cross is not None}
    c: Dict[str, Any] = {"forecast": "it lies between m = 16 and m = 128, and more likely at a utilisation above 10 % "
                                     "than below", "found": cross}
    if cross is None:
        c["held"] = False
    else:
        u = read["utilisation_at_the_crossover"]["marketplace"]["mean"]
        c["utilisation_marketplace"] = u
        c["between_16_and_128"] = bool(16 <= cross <= 128)
        c["utilisation_above_10_percent"] = bool(u > 0.10)
        c["held"] = bool(16 <= cross <= 128 and u > 0.10)
    nn = pairs["marketplace_no_night"]          # stored as marketplace minus the rule: turn the sign
    rr = [m for m in sorted(nn) if nn[m]["read"]]
    dd = {m: -nn[m]["urgent_delay_cens_h"]["diff"] for m in rr}
    st = {m: -nn[m]["night_strandings"]["diff"] for m in rr}
    d_ = {"forecast": "the marketplace without its night check differs from the full marketplace by less than half an "
                      "hour at every rung read, with more strandings",
          "found_h_no_check_minus_full": {str(m): dd[m] for m in rr},
          "found_strandings_no_check_minus_full": {str(m): st[m] for m in rr},
          "less_than_half_an_hour": bool(rr and all(abs(v) < 0.5 for v in dd.values())) if rr else None,
          "more_strandings": bool(rr and all(v > 0 for v in st.values())) if rr else None}
    d_["held"] = bool(d_["less_than_half_an_hour"] and d_["more_strandings"]) if rr else None
    ih = [m for m in ms if key(m, "inhouse") in cells]
    e = {"forecast": "in-house fleets are marked at every rung",
         "found": {str(m): cells[key(m, "inhouse")]["mark"]["cannot_keep_up"] for m in ih},
         "held": bool(ih and all(cells[key(m, "inhouse")]["mark"]["cannot_keep_up"] for m in ih)) if ih else None}
    return {"a": a, "b": b, "c": c, "d": d_, "e": e,
            "note": "the forecast was written before any run (PREREG7 section 25 item 8); 'held' is computed here by "
                    "the rule each clause states, None where no rung could be read for it"}


def ladder_end(d: pd.DataFrame, ms: List[int]) -> Dict[str, Any]:
    probe = None
    if os.path.isfile(PROBE):
        with open(PROBE, encoding="utf-8") as f:
            probe = json.load(f)["runs"]
    top = max(ms)
    both = [m for m in ms if all(mark(_sub(d, m, r))["cannot_keep_up"] for r in READ_RULES)]
    if both and min(both) == top:
        return {"reason": "saturation", "top": top, "probe": probe,
                "text": f"both rules of the reading cannot keep up at m = {top}; no higher rung is run (item 3)"}
    if top == RUNGS[-1]:
        return {"reason": "ceiling", "top": top, "probe": probe, "text": "m = 256 is the ceiling (item 3)"}
    return {"reason": "time", "top": top, "probe": probe,
            "text": f"the rungs above m = {top} do not fit the time cap of item 3 ({CAP_S} s for the 30 seeds of the "
                    "two rules of the reading); the ladder ended on time and not on saturation"}


def _doc(start: str, end: str) -> str:
    """The part of this file's docstring from the line that starts with `start` up to the one that starts with `end`."""
    nl = chr(10)
    t = (nl + __doc__).split(nl + start, 1)[1]
    return (start + t.split(nl + end, 1)[0]).strip()


def code() -> Dict[str, str]:
    out = M._code()
    with open(os.path.join(HERE, "run_e70.py"), "rb") as f:
        out["run_e70.py"] = hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()[:12]
    return out


def build(d: Optional[pd.DataFrame] = None) -> Dict[str, Any]:
    d = load() if d is None else d
    ms = rungs_done(d)
    if not ms:
        raise SystemExit("E70: no rung has the 30 seeds of the marketplace and of random allocation")
    if ms != list(RUNGS[:len(ms)]):
        raise SystemExit(f"E70: the rungs run are not the ladder in rising order: {ms}")
    cells: Dict[str, Dict[str, Any]] = {}
    for m in ms:
        for arm, rs in ARMS.items():
            for r in rs:
                if complete(d, m, r, arm):
                    cells[key(m, r, arm)] = cell_table(d, m, r, arm)
    pairs: Dict[str, Dict[int, Dict[str, Any]]] = {}
    for other in RULES[1:]:
        pairs[other] = {}
        for m in ms:
            if key(m, other) not in cells:
                continue
            p = pair_table(_sub(d, m, "marketplace"), _sub(d, m, other))
            p["marked"] = {"marketplace": cells[key(m, "marketplace")]["mark"]["cannot_keep_up"],
                           other: cells[key(m, other)]["mark"]["cannot_keep_up"]}
            p["read"] = not any(p["marked"].values())
            pairs[other][m] = p
    nofail = {}
    for m in ms:
        if all(key(m, r, "nofail") in cells for r in READ_RULES):
            p = pair_table(_sub(d, m, "marketplace", "nofail"), _sub(d, m, "random", "nofail"))
            p["marked"] = {r: cells[key(m, r, "nofail")]["mark"]["cannot_keep_up"] for r in READ_RULES}
            p["read"] = not any(p["marked"].values())
            nofail[m] = p
    end = ladder_end(d, ms)
    read = reading(pairs["random"], cells, end)
    return {
        "experiment": EXP, "task": "B-143",
        "title": "The load at which dispatch starts to matter: MB-3 with its landings a year multiplied",
        "registered": "paper/atc/PREREG7.md section 25 (7 December 2026, before any run of E70)",
        "status": "a description with a forecast; no hypothesis and no verdict",
        "not_nasas_plan": "the scenario change is the experiment: no number above m = 1 is NASA's plan",
        "code": code(),
        "definitions": {
            "scenario": _doc("E70 is a description", "Rules (arm"),
            "rules": _doc("Rules (arm", "\"Cannot keep up\""),
            "cannot_keep_up": _doc("\"Cannot keep up\"", "The reading"),
            "reading": _doc("The reading", "Rows go to"),
            "outcomes": ("Outcomes (computed here" + M.__doc__.split("Outcomes (computed here", 1)[1]).strip(),
            "utilisation": "the engine's: busy vehicle-hours over all vehicle-hours of the year, nights and other "
                           "duties in the denominator",
            "surface_kg_day": "cargo that reached the surface and was not lost, over the days of the year",
            "statistics": f"seeds 1 to 30 a cell, paired by seed within a rung (nothing is paired across rungs); "
                          f"percentile bootstrap over seeds, {M.N_BOOT} resamples, seed {BOOT_SEED}; 95 % intervals, "
                          "90 % beside them in the pairs; no correction for the number of rungs",
            "pairs": "each pair is the marketplace minus the named rule; 'read' = neither cell is marked"},
        "pins": pins(d),
        "rungs": ms, "cells": list(cells.values()),
        "pairs_marketplace_minus": {r: {str(m): v for m, v in p.items()} for r, p in pairs.items()},
        "no_failure_arm_marketplace_minus_random": {str(m): v for m, v in nofail.items()},
        "reading": read,
        "forecast_item8": forecast(read, pairs, cells, ms),
        "compute": {"runs": int(len(d)), "run_s_total": float(d["run_s"].sum()),
                    "peak_mb": float(d["peak_mb"].max()) if "peak_mb" in d.columns else float("nan")},
        "made": time.strftime("%Y-%m-%d"),
    }


def cmd_status() -> None:
    d = load()
    if not len(d):
        print("E70: no rows")
        return
    for m in RUNGS:
        line = []
        for arm, rs in ARMS.items():
            for r in rs:
                x = _sub(d, m, r, arm)
                if not len(x):
                    continue
                tag = f"{r}/{arm} {x['seed'].nunique()}"
                if x["seed"].nunique() == len(SEEDS):
                    k = mark(x)
                    tag += (" MARKED" if k["cannot_keep_up"] else "") + f" ({x['run_s'].mean():.1f} s)"
                line.append(tag)
        if line:
            print(f"m={m}: " + "; ".join(line))


def cmd_table() -> None:
    out = build()
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1, ensure_ascii=False, allow_nan=True)
        f.write("\n")
    r = out["reading"]
    print(f"wrote {os.path.relpath(OUT, ROOT)}: rungs {out['rungs']}, read {r['rungs_read']}, crossover "
          f"{r['crossover_m']}, ladder end: {r['ladder_end']['reason']}")
    print("  " + r["sentence"])
    print("  forecast held: " + ", ".join(f"({k}) {v['held']}" for k, v in out["forecast_item8"].items()
                                           if isinstance(v, dict)))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=("probe", "run", "pin", "status", "table"))
    ap.add_argument("--m", default=None)
    ap.add_argument("--rules", default=None)
    ap.add_argument("--arms", default=None)
    ap.add_argument("--seeds", default=None)
    ap.add_argument("--max-seconds", type=float, default=500.0)
    ap.add_argument("--each-seconds", type=float, default=300.0)
    ap.add_argument("--min-free-gb", type=float, default=0.8)
    a = ap.parse_args(argv)
    if a.cmd == "probe":
        import restamp_pr6 as RS
        stop = RS.watchdog("E70 probe", 0.2)
        try:
            cmd_probe([int(x) for x in parse_list(a.m, (16, 64, 256))], a.each_seconds)
        finally:
            stop.set()
        return 0
    if a.cmd == "run":
        ms = [int(x) for x in parse_list(a.m, RUNGS)]
        if any(m not in RUNGS for m in ms):
            raise SystemExit(f"--m takes rungs of {RUNGS}")
        faulthandler.dump_traceback_later(a.max_seconds + 20.0, exit=True)
        import restamp_pr6 as RS
        stop = RS.watchdog("E70", 0.2)
        try:
            ok = cmd_run(ms, parse_list(a.rules, RULES), parse_list(a.arms, ("base", "nofail")),
                         M.parse_span(a.seeds, list(SEEDS)), a.max_seconds, a.min_free_gb)
        finally:
            stop.set()
            faulthandler.cancel_dump_traceback_later()
        return 0 if ok else 2
    if a.cmd == "pin":
        p = pins()
        for r, v in p["rules"].items():
            print(f"  {r}: {'equal' if v['equal'] else 'NOT EQUAL'} to {v['stored']}"
                  + (f" ({v.get('columns_compared')} columns; others that differ: {v.get('columns_that_differ')})"
                     if "columns_compared" in v else f" ({v.get('why')})"))
        print("E70 pin: " + ("all equal" if p["all_equal"] else "NOT all equal: stop and report"))
        return 0 if p["all_equal"] else 1
    if a.cmd == "status":
        cmd_status()
        return 0
    cmd_table()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
