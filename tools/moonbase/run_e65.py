"""B-131: E65, the safe-return rule (H22). Registered in paper/atc/PREREG7.md section 21 before any run.

    python tools/moonbase/run_e65.py pins                 the two pins of item 5 (no rule is run)
    python tools/moonbase/run_e65.py run --part test      pins, then the registered pair (seeds 1 to 30)
    python tools/moonbase/run_e65.py run --part desc      the descriptions on seeds 1 to 30
    python tools/moonbase/run_e65.py run --part seeds     the baseline and the rule on seeds 31 to 1,030
    python tools/moonbase/run_e65.py table                results/E65_safe_return.json from results/E65_runs.csv
                                                          (runs the two pins again if they were not run with this code)

The rule, the safe estimate and what a stranding is: tools/moonbase/safe_return.py. Rows go to results/E65_runs.csv,
keyed by pack, arm and seed; a part can stop at its time limit and the next call goes on. One process.

Arms (all on MB-1, MB-2 and MB-3 as E63 ran them; `sr` = with the safe-return check):
  base, sr              the registered pair: E63's marketplace, and the same with the check
  sr_repair             description: the safe estimate with one repair time for every vehicle of the job
  inhouse, inhouse_sr   description: in-house fleets as the base rule (E63's rule, own-owner pairs)
  nonight, nonight_sr   description: the marketplace with its own night check off (E63b's `marketplace_no_night`),
                        and the E65 rule on top of that
  n300_base, n300_sr    description: the registered pair with the night set to 300 h in every 708.72 h (NASA's
                        printed darkness). This changes the scenario and its baseline.
The baseline already carries a weaker night rule: the marketplace does not award a job whose plan at the mean times
ends after the next night begins (lunarsim/dispatch.py `night_aware`; PREREG7 section 21, LEAD's dated note).

Pins (PREREG7 section 21 item 5), both before any number of E65 is read:
  1  the baseline arm run through this runner (class SafeSim) equals E63's stored marketplace rows, value for value;
  2  the wrapper with the check switched off gives the same rows as the base rule.

Columns beside those of E63: refused_jobs, refused_dark, refused_charge (jobs the rule refused, by reason; a job
refused at two decision times counts twice), refused_items, refused_kg, refused_urgent_items (distinct items refused
at least once), daylight_h_not_on_a_job (vehicles x daylight hours of the year, less the daylight hours of started
jobs x their vehicles), stranded_with_repair (strandings whose job had a repair), stranding_detail (one entry a
stranding: start, classes, whether the job had a repair, hours by which the job overran its safe estimate before the
night was added, hours to the dark at the start, and whether the E65 rule would have refused the job at its start).
"""
from __future__ import annotations

import argparse
import faulthandler
import json
import math
import os
import sys
import time
import warnings
from typing import Any, Dict, List, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
for p in (ROOT, HERE, os.path.join(ROOT, "tools", "atc")):
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import run_e63 as M  # noqa: E402
import safe_return as S  # noqa: E402
from lunarsim.engine import LUNAR_CYCLE_H  # noqa: E402

RESULTS = os.path.join(ROOT, "results")
CSV = os.path.join(RESULTS, "E65_runs.csv")
OUT = os.path.join(RESULTS, "E65_safe_return.json")
PACKS = tuple(M.PACKS)
SEEDS = tuple(range(1, 31))
MORE = tuple(range(31, 1031))
NIGHT_300 = 300.0 / LUNAR_CYCLE_H
PAIRS = (("sr", "base", "the registered pair"), ("sr_repair", "base", "with one repair time a vehicle"),
         ("inhouse_sr", "inhouse", "in-house fleets"), ("nonight_sr", "nonight", "the marketplace's own night check off"),
         ("n300_sr", "n300_base", "night of 300 h"))
PARTS = {"test": (("base", "sr"), SEEDS),
         "desc": (("sr_repair", "inhouse", "inhouse_sr", "nonight", "nonight_sr", "n300_base", "n300_sr"), SEEDS),
         "seeds": (("base", "sr"), MORE)}
ARMS = ("base", "sr", "sr_repair", "inhouse", "inhouse_sr", "nonight", "nonight_sr", "n300_base", "n300_sr")
SAME = ("exp", "rule", "cell", "run_s")          # columns of E63's file that name the run, not its outcome
COST_LIMIT = 0.05
LANDING_OUTCOME = ("failed_landings", "offpad_landings", "cargo_lost_kg")


def mechanism(arm: str):
    from lunarsim import dispatch as D
    if arm in ("base", "n300_base"):
        return M.R.RULES["marketplace"]
    if arm in ("sr", "n300_sr"):
        return S.safe_return(M.R.RULES["marketplace"])
    if arm == "sr_repair":
        return S.safe_return(M.R.RULES["marketplace"], repair=True)
    if arm == "sr_off":
        return S.safe_return(M.R.RULES["marketplace"], check=False)
    if arm == "inhouse":
        return M.R.RULES["inhouse"]
    if arm == "inhouse_sr":
        return S.safe_return(M.R.RULES["inhouse"])
    if arm == "nonight":
        return D.MECHANISMS["marketplace_no_night"]
    if arm == "nonight_sr":
        return S.safe_return(D.MECHANISMS["marketplace_no_night"])
    raise SystemExit(f"unknown arm {arm}")


def scenario(pack: str, arm: str):
    sc = M.scenario({"exp": "E63", "pack": pack, "rule": "marketplace"})
    return sc.with_(night_fraction=NIGHT_300) if arm.startswith("n300") else sc


def run_one(pack: str, arm: str, seed: int) -> Dict[str, Any]:
    sc = scenario(pack, arm)
    t0 = time.time()
    sim = S.SafeSim(sc, mechanism(arm), seed=seed)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        s = sim.run()
    row: Dict[str, Any] = {"exp": "E65", "pack": pack, "arm": arm, "seed": seed, "vehicles": len(sim.vehicles),
                           "landings": len(sim.landing_schedule)}
    row.update({k: s[k] for k in M.KEEP if k in s and np.isscalar(s[k])})
    row.update(M.outcomes(sim, s))
    ref = getattr(sim, "refusals", [])
    items = {i[0]: i for r in ref for i in r["items"]}
    H = float(sim.sc.horizon_h)
    night = S.night_hours(sim)
    det = []
    for j in sim.job_log:
        if j["stranded"]:
            lim = [S.SHADOW_LIMIT_H.get(c) for c in j["classes"]]
            det.append({"t0": round(j["t0"], 3), "classes": j["classes"], "repair": bool(j["faults"]),
                        "overrun_h": None if j["safe_h"] is None else round(j["t1"] - night - j["t0"] - j["safe_h"], 3),
                        "to_dark_h": None if j["to_dark_h"] is None else round(j["to_dark_h"], 3),
                        "would_refuse": j["would_refuse"], "dark_h": round(night, 1),
                        "above_limit": [None if x is None else bool(night > x) for x in lim]})
    row.update({
        "night_h": night,
        "refused_jobs": len(ref), "refused_dark": sum(r["why"] == "dark" for r in ref),
        "refused_charge": sum(r["why"] == "charge" for r in ref),
        "refused_items": len(items), "refused_kg": float(sum(i[1] for i in items.values())),
        "refused_urgent_items": int(sum(i[2] == 1 for i in items.values())),
        "jobs_started": len(sim.job_log),
        "daylight_h_not_on_a_job": float(len(sim.vehicles) * S.daylight_overlap(sim, 0.0, H)
                                         - sum(S.daylight_overlap(sim, j["t0"], j["t1"]) * len(j["vehicles"])
                                               for j in sim.job_log)),
        "stranded_with_repair": int(sum(d["repair"] for d in det)),
        "stranding_detail": json.dumps(det, separators=(",", ":")),
        "run_s": round(time.time() - t0, 2)})
    return row


def load() -> pd.DataFrame:
    return pd.read_csv(CSV, float_precision="round_trip") if os.path.isfile(CSV) else pd.DataFrame()


def save(d: pd.DataFrame) -> None:
    d.sort_values(["pack", "arm", "seed"], kind="stable").to_csv(CSV, index=False, lineterminator="\n")


def _equal(x, y) -> bool:
    if isinstance(x, float) and isinstance(y, float) and math.isnan(x) and math.isnan(y):
        return True
    return x == y


def cmd_pins(log=print) -> Dict[str, Any]:
    """Both pins on the three packs and seeds 1 to 30. Neither runs the rule."""
    e63 = M.load_runs("E63")
    e63 = e63[e63["rule"] == "marketplace"]
    out: Dict[str, Any] = {"pin1": {"what": "the baseline arm through this runner against E63's stored marketplace rows",
                                    "runs": 0, "values": 0, "differences": []},
                           "pin2": {"what": "the wrapper with the check off against the base rule, the rows of this runner",
                                    "runs": 0, "values": 0, "differences": []}}
    for pack in PACKS:
        for seed in SEEDS:
            base = run_one(pack, "base", seed)
            st = e63[(e63["pack"] == pack) & (e63["seed"] == seed)]
            if len(st) != 1:
                out["pin1"]["differences"].append([pack, seed, "no stored row"])
                continue
            st = st.iloc[0]
            cols = [c for c in st.index if c not in SAME and c in base]
            for c in cols:
                a, b = base[c], st[c]
                a = float(a) if isinstance(a, (int, float, np.integer, np.floating)) and not isinstance(a, bool) else a
                b = float(b) if isinstance(b, (int, float, np.integer, np.floating)) and not isinstance(b, bool) else b
                out["pin1"]["values"] += 1
                if not _equal(a, b):
                    out["pin1"]["differences"].append([pack, seed, c, a, b])
            out["pin1"]["runs"] += 1
            off = run_one(pack, "sr_off", seed)
            for c in base:
                if c in ("arm", "run_s"):
                    continue
                out["pin2"]["values"] += 1
                if not _equal(base[c], off[c]):
                    out["pin2"]["differences"].append([pack, seed, c, base[c], off[c]])
            out["pin2"]["runs"] += 1
    for k in ("pin1", "pin2"):
        out[k]["pass"] = not out[k]["differences"] and out[k]["runs"] == len(PACKS) * len(SEEDS)
        log(f"{k}: {'PASS' if out[k]['pass'] else 'FAIL'}, {out[k]['runs']} runs, {out[k]['values']} values, "
            f"{len(out[k]['differences'])} differences")
        for d in out[k]["differences"][:10]:
            log("   ", d)
    os.makedirs(os.path.join(ROOT, ".cache", "moonbase"), exist_ok=True)
    with open(os.path.join(ROOT, ".cache", "moonbase", "e65_pins.json"), "w", encoding="utf-8") as f:
        json.dump(dict(out, code=_code(), date=time.strftime("%Y-%m-%d %H:%M")), f, indent=1)
    return out


def cmd_run(part: str, max_s: float) -> bool:
    t0 = time.time()
    if part == "test":
        pins = cmd_pins()
        if not (pins["pin1"]["pass"] and pins["pin2"]["pass"]):
            print("a pin fails: nothing of E65 is run")
            return False
    arms, seeds = PARTS[part]
    d = load()
    have = set(zip(d["pack"], d["arm"], d["seed"])) if len(d) else set()
    rows, done = [], True
    for pack in PACKS:
        for arm in arms:
            for seed in seeds:
                if (pack, arm, int(seed)) in have:
                    continue
                if time.time() - t0 > max_s:
                    done = False
                    break
                rows.append(run_one(pack, arm, int(seed)))
    if rows:
        save(pd.concat([d, pd.DataFrame(rows)], ignore_index=True) if len(d) else pd.DataFrame(rows))
    from b123_ll_engine import peak_mb
    print(f"part {part}: {len(rows)} runs in {time.time() - t0:.0f} s, peak {peak_mb():.0f} MB; "
          f"{'complete' if done else 'NOT complete: run again'}")
    return done


# ---------------------------------------------------------------------------------------------------------- table
def _code() -> Dict[str, str]:
    import hashlib
    out = {}
    for name in ("run_e65.py", "safe_return.py", "run_e63.py", "rules.py", "build_pack.py"):
        with open(os.path.join(HERE, name), "rb") as f:
            out[name] = hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()[:12]
    import restamp_pr6 as RS
    out["lunarsim"] = RS.new_base()["e50"]
    return out


def _finite(o):
    """NaN and infinities become null (JSON has neither)."""
    if isinstance(o, dict):
        return {k: _finite(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_finite(v) for v in o]
    if isinstance(o, (float, np.floating)):
        return float(o) if math.isfinite(o) else None
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.bool_):
        return bool(o)
    return o


def _rng() -> np.random.Generator:
    return np.random.default_rng(M.BOOT_SEED)        # one generator a statistic: no interval depends on the order


def _cell(x: pd.DataFrame) -> Dict[str, Any]:
    out: Dict[str, Any] = {"n": int(len(x)), "seeds_with_a_stranding": [int(s) for s in x.loc[x["night_strandings"] > 0, "seed"]],
                           "strandings": int(x["night_strandings"].sum()),
                           "strandings_with_a_repair": int(x["stranded_with_repair"].sum()),
                           "seeds_in_which_a_job_was_refused": int((x["refused_jobs"] > 0).sum())}
    for k in ("urgent_delay_cens_h", "urgent_delay_h", "urgent_within24", "urgent_undelivered", "delay_mean_h",
              "delivered_kg", "delivered_share", "km_total", "jobs", "faults", "night_strandings", "refused_jobs",
              "refused_dark", "refused_charge", "refused_items", "refused_kg", "refused_urgent_items",
              "daylight_h_not_on_a_job"):
        out[k] = M.boot_mean(x[k].to_numpy(float), _rng())
    return out


def _strandings(x: pd.DataFrame) -> List[Dict[str, Any]]:
    out = []
    for _, r in x[x["night_strandings"] > 0].iterrows():
        for d in json.loads(r["stranding_detail"]):
            out.append(dict({"pack": r["pack"], "arm": r["arm"], "seed": int(r["seed"])}, **d))
    return out


def _pair(a: pd.DataFrame, b: pd.DataFrame) -> Dict[str, Any]:
    """a = with the rule, b = its baseline, the same seeds."""
    m = a[["seed", "night_strandings"]].merge(b[["seed", "night_strandings"]], on="seed", suffixes=("_rule", "_base"))
    S_ = m[m["night_strandings_base"] > 0]
    other = m[(m["night_strandings_base"] == 0) & (m["night_strandings_rule"] > 0)]
    out: Dict[str, Any] = {
        "n": int(len(m)),
        "seeds_where_the_baseline_strands": [int(s) for s in S_["seed"]],
        "rule_strandings_in_those_seeds": {str(int(s)): int(v) for s, v in zip(S_["seed"], S_["night_strandings_rule"])},
        "rule_strandings_in_other_seeds": {str(int(s)): int(v) for s, v in zip(other["seed"], other["night_strandings_rule"])},
        "baseline_strandings": int(m["night_strandings_base"].sum()), "rule_strandings": int(m["night_strandings_rule"].sum()),
        "seeds_in_which_the_rule_refused_a_job": int((a["refused_jobs"] > 0).sum()),
        "seeds_in_which_the_two_runs_differ": int(sum(
            a.set_index("seed").loc[s_, "urgent_delay_cens_h"] != b.set_index("seed").loc[s_, "urgent_delay_cens_h"]
            or a.set_index("seed").loc[s_, "km_total"] != b.set_index("seed").loc[s_, "km_total"] for s_ in m["seed"]))}
    for k in ("urgent_delay_cens_h", "delay_mean_h", "delivered_kg", "delivered_share", "urgent_within24",
              "urgent_undelivered", "km_total", "daylight_h_not_on_a_job"):
        out[k] = M.paired(a, b, k, _rng())
    # A description beside the registered reading (PREREG7 section 22, B-141): whether a landing fails is drawn from
    # the operations stream, which moves when the dispatch differs, so in some seeds the two arms have other cargo.
    ai, bi = a.set_index("seed"), b.set_index("seed")
    other_cargo = [int(s_) for s_ in m["seed"] if any(ai.loc[s_, c] != bi.loc[s_, c] for c in LANDING_OUTCOME)]
    out["seeds_where_the_landing_outcomes_differ"] = other_cargo
    keep = ~a["seed"].isin(other_cargo)
    out["same_landing_outcomes_only"] = {
        "status": "description, not the registered reading (the registered reading uses every seed)",
        "seeds": int(keep.sum()),
        "urgent_delay_cens_h": M.paired(a[keep], b[~b["seed"].isin(other_cargo)], "urgent_delay_cens_h", _rng()),
        "delivered_kg": M.paired(a[keep], b[~b["seed"].isin(other_cargo)], "delivered_kg", _rng())}
    return out


def _read(pairs: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """H22 as PREREG7 section 21 item 7 reads it, per pack and overall."""
    per = {}
    for pack, p in pairs.items():
        S_ = p["seeds_where_the_baseline_strands"]
        acted = p["seeds_in_which_the_rule_refused_a_job"] > 0
        c = p["urgent_delay_cens_h"]
        r: Dict[str, Any] = {"seeds_where_the_baseline_strands": S_, "the_rule_refused_a_job": acted,
                             "testable": bool(S_) and acted,
                             "cost_relative": c["ratio"], "cost_upper_95": c["ratio_hi"], "cost_upper_90": c["ratio_hi90"],
                             "cost_lower_95": c["ratio_lo"],
                             "clause_cost_below_5_percent": bool(c["ratio_hi"] < COST_LIMIT)}
        if r["testable"]:
            r["clause_no_stranding_where_the_baseline_has_one"] = all(v == 0 for v in p["rule_strandings_in_those_seeds"].values())
            r["verdict"] = "supported" if (r["clause_no_stranding_where_the_baseline_has_one"]
                                           and r["clause_cost_below_5_percent"]) else "not supported"
        else:
            r["clause_no_stranding_where_the_baseline_has_one"] = None
            r["verdict"] = "not testable"
            r["why_not_testable"] = ("the baseline has no stranding in any of the 30 seeds" if not S_
                                     else "the rule refused no job in any seed")
        r["rule_strandings_in_other_seeds"] = p["rule_strandings_in_other_seeds"]
        c2 = p["same_landing_outcomes_only"]["urgent_delay_cens_h"]
        r["description_same_landing_outcomes_only"] = {
            "seeds_left_out": p["seeds_where_the_landing_outcomes_differ"], "cost_relative": c2["ratio"],
            "cost_lower_95": c2["ratio_lo"], "cost_upper_95": c2["ratio_hi"]}
        per[pack] = r
    t = [r for r in per.values() if r["testable"]]
    overall = ("not testable" if not t else "supported" if all(r["verdict"] == "supported" for r in t)
               else "not supported")
    return {"per_pack": per, "overall": overall,
            "rule": "PREREG7 section 21 item 7: supported in a pack if the rule has 0 strandings in every seed where the "
                    "baseline has at least one AND the upper end of the two-sided 95 % interval of the relative "
                    "difference in mean delay of urgent cargo is below +5 %; not testable if the baseline strands in "
                    "no seed or the rule refused no job; overall supported if supported in every testable pack and "
                    "testable in at least one"}


def cmd_table() -> Dict[str, Any]:
    d = load()
    if not len(d):
        raise SystemExit("no runs")
    d30 = d[d["seed"].isin(SEEDS)]
    missing = [f"{p};{a}" for p in PACKS for a in ARMS
               if len(d30[(d30["pack"] == p) & (d30["arm"] == a)]) < len(SEEDS)]
    cells, pairs, test = {}, {}, {}
    for p in PACKS:
        for a in ARMS:
            x = d30[(d30["pack"] == p) & (d30["arm"] == a)]
            if len(x):
                cells[f"{p};{a}"] = dict({"pack": p, "arm": a}, **_cell(x))
    for rule, base, label in PAIRS:
        pairs[label] = {}
        for p in PACKS:
            a, b = d30[(d30["pack"] == p) & (d30["arm"] == rule)], d30[(d30["pack"] == p) & (d30["arm"] == base)]
            if len(a) == len(SEEDS) and len(b) == len(SEEDS):
                pairs[label][p] = dict({"rule_arm": rule, "baseline_arm": base}, **_pair(a, b))
    if len(pairs["the registered pair"]) == len(PACKS):
        test = _read(pairs["the registered pair"])
    more = {}
    dm = d[d["seed"].isin(MORE)]
    for p in PACKS:
        for a in ("base", "sr"):
            x = dm[(dm["pack"] == p) & (dm["arm"] == a)]
            if len(x):
                n1 = int((x["night_strandings"] > 0).sum())
                more[f"{p};{a}"] = {"pack": p, "arm": a, "seeds": int(len(x)), "seeds_with_a_stranding": n1,
                                    "share_of_seeds": n1 / len(x), "strandings": int(x["night_strandings"].sum()),
                                    "strandings_with_a_repair": int(x["stranded_with_repair"].sum()),
                                    "strandings_per_seed": M.boot_mean(x["night_strandings"].to_numpy(float), _rng()),
                                    "urgent_delay_cens_h": M.boot_mean(x["urgent_delay_cens_h"].to_numpy(float), _rng()),
                                    "refused_jobs_per_seed": M.boot_mean(x["refused_jobs"].to_numpy(float), _rng())}
        a, b = dm[(dm["pack"] == p) & (dm["arm"] == "sr")], dm[(dm["pack"] == p) & (dm["arm"] == "base")]
        if len(a) == len(MORE) and len(b) == len(MORE):
            more[f"{p};pair"] = _pair(a, b)
    pins = None
    pp = os.path.join(ROOT, ".cache", "moonbase", "e65_pins.json")
    if os.path.isfile(pp):
        with open(pp, encoding="utf-8") as f:
            pins = json.load(f)
    if pins is None or pins.get("code") != _code():      # the cache is not in the repository: the pins are run here
        cmd_pins(log=lambda *x: None)
        with open(pp, encoding="utf-8") as f:
            pins = json.load(f)
    if pins is not None:
        pins = {k: ({kk: vv for kk, vv in v.items() if kk != "differences"} | {"differences": len(v["differences"])}
                    if isinstance(v, dict) and "differences" in v else v) for k, v in pins.items()}
    out = {
        "experiment": "E65", "task": "B-131", "title": "The safe-return rule on the Moon Base packs (H22)",
        "complete": not missing, "missing_cells": missing,
        "registered": "paper/atc/PREREG7.md section 21 (definitions fixed on 6 December 2026 before any run of E65)",
        "code": _code(),
        "the_baseline_already_carries_a_weaker_night_rule":
            "E63's marketplace does not award a job whose plan at the mean times ends after the next night begins "
            "(lunarsim/dispatch.py, night_aware; checked before a backhaul is added, no charging time, no daily limit, "
            "no percentile). The rule tested here adds the 99.9th-percentile estimate, the charging time, the daily "
            "limit, the backhaul and the one-charge clause on top of it. The pair 'the marketplace's own night check "
            "off' shows the E65 rule against a dispatch with no night rule.",
        "definitions": {
            "stranding": S.__doc__.split("Stranding", 1)[1].split("The rule", 1)[0].strip(),
            "rule": S.__doc__.split("The rule", 1)[1].split("Safe estimate", 1)[0].strip(),
            "safe_estimate": S.__doc__.split("Safe estimate", 1)[1].split("The baseline already", 1)[0].strip(),
            "percentile": S.Q, "night_h": {"packs as they are": 0.15 * LUNAR_CYCLE_H, "night of 300 h": 300.0},
            "shadow_limit_h": dict(S.SHADOW_LIMIT_H, MB_LOGI=None),
            "cost": "censored mean delay of urgent cargo (PREREG7 section 14 item 3; column urgent_delay_cens_h); "
                    "relative difference = mean of the paired differences (rule minus baseline) over the baseline's "
                    "mean",
            "statistics": f"seeds 1 to 30, paired by seed; percentile bootstrap over seeds, {M.N_BOOT} resamples, "
                          f"generator seed {M.BOOT_SEED} started anew for every statistic; upper bound = upper end of "
                          "the two-sided 95 % interval, the 90 % interval beside it",
            "columns": __doc__.split("Columns beside those of E63:", 1)[1].strip(),
            "two_readings": "PREREG7 section 22. (1) Paired by seed: landing times, manifests and masses are the same "
                            "in both arms, but whether a landing fails comes from the operations stream. The "
                            "registered reading uses every seed; `same_landing_outcomes_only` in each pair is the "
                            "same statistic over the seeds where failed landings, off-pad landings and lost cargo "
                            "are equal in both arms: a description. (2) The percentile is taken for every draw "
                            "apart (the stricter reading); the percentile of a job's total was not run."},
        "pins": pins,
        "cells": cells, "pairs": pairs, "H22": test,
        "strandings": _strandings(d30),
        "seeds_31_to_1030": more,
        "strandings_seeds_31_to_1030": _strandings(dm),
        "made": time.strftime("%Y-%m-%d %H:%M"),
    }
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(_finite(out), f, indent=1, allow_nan=False)
        f.write("\n")
    print(os.path.relpath(OUT, ROOT), "complete" if not missing else f"missing {missing}")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["pins", "run", "table"])
    ap.add_argument("--part", choices=list(PARTS))
    ap.add_argument("--max-seconds", type=float, default=480.0)
    ap.add_argument("--floor-gb", type=float, default=0.8)
    a = ap.parse_args(argv)
    faulthandler.dump_traceback_later(a.max_seconds + 120.0, exit=True)
    if a.cmd in ("pins", "run") and M.free_gb() < a.floor_gb:
        print(f"not started: {M.free_gb():.2f} GB free, the floor is {a.floor_gb} GB")
        return 2
    if a.cmd == "pins":
        r = cmd_pins()
        return 0 if r["pin1"]["pass"] and r["pin2"]["pass"] else 3
    if a.cmd == "run":
        if not a.part:
            raise SystemExit("run needs --part")
        return 0 if cmd_run(a.part, a.max_seconds) else 3
    cmd_table()
    return 0


if __name__ == "__main__":
    sys.exit(main())
