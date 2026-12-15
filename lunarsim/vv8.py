"""Phase 8 verification: the corrected engine (Scenario.p8) and HaulNet.

    python -m lunarsim.vv8          # -> results/vv_phase8.json

Each row: an id, what is checked, a reference value, the value found, a tolerance, passed, and where the reference
comes from. Checks that need a file that is not there (the trained model, E72) are reported as skipped with the
reason, never as passed.

A  the switch       Scenario.p8 = None and p8 with no fix on give the published engine, value for value
B  conservation     cargo ready = delivered + waiting + set aside, under every fix and under all of them
C  batteries        never below empty, never above full, at every dispatch call of a corrected year
D  hours            a vehicle's operator hours never exceed its busy hours (they did, before, for a dormant rover)
E  deliveries       every delivered item: ready <= picked <= delivered
F  E71 = E70        the published-engine arm of E71 gives E70's stored reading at 128 times the landings
G  selector         the marketplace run through HaulNet's selector with "always offer 0" is the marketplace
H  clone            a fast copy of a running simulation replays like a deep copy
I  forward pass     the numpy network reproduces the model file's check vectors
J  shut gate        HaulNet with a gate that never opens is the marketplace, value for value
K  E72 = E71        E72's marketplace arm equals E71's corrected-engine marketplace on the same seeds
L  parameters       the model has fewer than 200,000 parameters, as pre-registered
M  E73              the correction run: its as-published arm is the stored E70 at all nine loads (differences, loads
                    read, crossover), and its corrected arm is E71's where the two overlap
"""
from __future__ import annotations

import copy
import json
import math
import os
import sys
import time
import warnings
from typing import Any, Dict, List

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results", "vv_phase8.json")
MODEL = os.path.join(ROOT, "results", "haulnet", "haulnet-v1.json")


def row(cid: str, sub: str, name: str, ref, sim, tol, source: str, mode: str = "abs", skipped: str = "") -> Dict[str, Any]:
    if skipped:
        return {"id": cid, "sub": sub, "name": name, "reference": None, "simulated": None, "tolerance": tol, "mode": mode,
                "passed": False, "skipped": skipped, "source": source}
    err = abs(float(sim) - float(ref)) / (abs(float(ref)) if (mode == "rel" and ref) else 1.0)
    return {"id": cid, "sub": sub, "name": name, "reference": float(ref), "simulated": float(sim), "tolerance": tol,
            "mode": mode, "error": err, "passed": bool(err <= tol), "skipped": "", "source": source}


def _same(a: Dict, b: Dict) -> int:
    """Number of keys of two summaries that differ (NaN equals NaN)."""
    return sum(1 for k in set(a) | set(b) if not (a.get(k) == b.get(k) or (a.get(k) != a.get(k) and b.get(k) != b.get(k))))


def _busy(m: int = 4):
    from . import p8 as P8
    from .config import library
    sc = library()["P3-default"]
    return P8.all_on(sc.with_(landings_per_year={k: v * m for k, v in sc.landings_per_year.items()}))


def check_engine() -> List[Dict]:
    from . import dispatch as D, p8 as P8
    from .config import library
    from .engine import Simulation
    lib = library()
    rows = []
    diff = 0
    for name in ("P1-default", "P2-default", "P3-default"):
        for mech in ("marketplace", "pooled_greedy"):
            a = Simulation(lib[name], D.MECHANISMS[mech], seed=11).run()
            b = Simulation(lib[name].with_(p8={"fixes": []}), D.MECHANISMS[mech], seed=11).run()
            diff += _same(a, b)
    rows.append(row("A", "switch", "p8 with no fix on is the published engine (values that differ, 6 runs)", 0, diff, 0,
                    "lunarsim/p8.py: an empty set of fixes changes no branch; exact"))
    worst, lo, hi, op_over, bad_times, n_calls = 0.0, 1.0, 0.0, 0.0, 0, 0
    for fix in list(P8.FIXES) + ["all"]:
        sc = lib["P2-default"].with_(p8={"fixes": "all" if fix == "all" else [fix]})
        for mech in ("marketplace", "central_assign"):
            probe = {"lo": 1.0, "hi": 0.0, "n": 0}
            inner = D.MECHANISMS[mech]

            def watch(sim, waiting, free, _inner=inner, _p=probe, **kw):
                for v in sim.vehicles:
                    f = v.battery_wh / v.cls.battery_wh
                    _p["lo"], _p["hi"] = min(_p["lo"], f), max(_p["hi"], f)
                _p["n"] += 1
                return _inner(sim, waiting, free, **kw)
            for a in ("supports_team", "anticipates"):
                if hasattr(inner, a):
                    setattr(watch, a, getattr(inner, a))
            sim = Simulation(sc, watch, seed=3)
            sim.run()
            m = sim.metrics
            worst = max(worst, abs(m.delivered_kg + m.backlog_kg + m.stranded_kg - m.ready_kg))
            lo, hi, n_calls = min(lo, probe["lo"]), max(hi, probe["hi"]), n_calls + probe["n"]
            if fix == "all":
                op_over = max(op_over, max(v.hours_operator - v.hours_busy for v in sim.vehicles))
            bad_times += sum(1 for c in sim.all_cargo if c.t_delivered is not None
                             and not (c.t_ready - 1e-9 <= c.t_picked <= c.t_delivered + 1e-9))
    src = "P2-default, seed 3, marketplace and batched assignment, each of the 12 fixes alone and all together (26 runs)"
    rows.append(row("B", "conservation", "largest |delivered + waiting + set aside - ready| (kg)", 0, worst, 1e-6, src))
    rows.append(row("C", "battery low", f"lowest battery share seen at {n_calls} dispatch calls", 0, min(lo, 0.0), 1e-9, src))
    rows.append(row("C", "battery high", "highest battery share seen", 1, max(hi, 1.0), 1e-9, src))
    rows.append(row("D", "operator hours", "largest (operator hours - busy hours) of a vehicle, all fixes on (h)", 0, max(op_over, 0.0), 1e-6,
                    "P2-default, all fixes: an operator is never at the console of a rover that is not busy"))
    rows.append(row("E", "delivery order", "delivered items with ready > picked or picked > delivered", 0, bad_times, 0, src))
    return rows


def check_e71() -> List[Dict]:
    p71, p70 = os.path.join(ROOT, "results", "E71_bug_impact.json"), os.path.join(ROOT, "results", "E70_load_ladder.json")
    name = "E71 published-engine arm against E70's stored reading, marketplace minus random at x 128 (h)"
    if not (os.path.isfile(p71) and os.path.isfile(p70)):
        return [row("F", "E71 = E70", name, 0, 0, 1e-9, "results/E71_bug_impact.json, results/E70_load_ladder.json", skipped="a results file is missing")]
    e71, e70 = json.load(open(p71)), json.load(open(p70))
    ref = e70["pairs_marketplace_minus"]["random"]["128"]["urgent_delay_cens_h"]["diff"]
    sim = e71["pairs_marketplace_minus_random"]["MB-3x128"]["rev7"]["mean"]
    return [row("F", "E71 = E70", name, ref, sim, 1e-9, "results/E70_load_ladder.json pairs_marketplace_minus.random.128 (seeds 1-30, the same runs made again)")]


def check_haulnet() -> List[Dict]:
    from . import dispatch as D
    from .engine import Simulation
    from .haulnet import expert as X, infer as I
    rows = []
    sc = _busy(3)
    a = Simulation(sc, D.marketplace, seed=5)
    b = Simulation(sc, X.with_selector(lambda sim, cands, st: 0), seed=5)
    ra, rb = a.run(), b.run()
    d = _same(ra, rb) + (0 if [(c.id, c.t_delivered) for c in a.all_cargo] == [(c.id, c.t_delivered) for c in b.all_cargo] else 1)
    rows.append(row("G", "selector", "values that differ: marketplace against the selector that always takes offer 0", 0, d, 0,
                    "lunarsim/haulnet/expert.py with_selector; P3-default x 3, seed 5; exact"))
    sim = Simulation(_busy(), D.marketplace, seed=3)
    sim.run_until(1500.0)
    c1, c2 = X.clone(sim), copy.deepcopy(sim)
    c1.run_until(3000.0)
    c2.run_until(3000.0)
    d = sum(1 for x, y in zip(c1.all_cargo, c2.all_cargo) if (x.id, x.t_delivered) != (y.id, y.t_delivered)) + abs(len(c1.all_cargo) - len(c2.all_cargo))
    rows.append(row("H", "clone", "items whose delivery differs: fast copy against deep copy, 1,500 h rolled forward", 0, d, 0,
                    "lunarsim/haulnet/expert.py clone; P3-default x 4, seed 3; exact"))
    if not os.path.isfile(MODEL):
        why = "no trained model (tools/phase8/haulnet_train.py)"
        return rows + [row(k, s, n, 0, 0, 0, "results/haulnet/haulnet-v1.json", skipped=why) for k, s, n in
                       (("I", "forward pass", "check vectors"), ("J", "shut gate", "gate that never opens"), ("L", "parameters", "parameter count"))]
    doc = json.load(open(MODEL, encoding="utf-8"))
    net = I.HaulNet(doc)
    worst = 0.0
    for c in doc["check"]:
        out = net.forward(np.array(c["ctx"]), np.array(c["X"]))
        for k, ref in (("adv_mean", c["adv_mean"]), ("adv_std", c["adv_std"]), ("eta", c["eta"]), ("risk", c["risk"])):
            worst = max(worst, float(np.max(np.abs(np.asarray(out[k]) - np.asarray(ref)))))
    rows.append(row("I", "forward pass", f"largest difference from the model file's {len(doc['check'])} check vectors", 0, worst, 1e-6,
                    "results/haulnet/haulnet-v1.json check (written by tools/phase8/haulnet_train.py with the same code)"))
    from .haulnet.mechanism import haulnet
    shut = copy.deepcopy(doc)
    shut["gate"]["margin"] = 1e9
    st: Dict[str, int] = {}
    rc = Simulation(sc, haulnet(I.HaulNet(shut), stats=st), seed=5).run()
    rows.append(row("J", "shut gate", f"values that differ from the marketplace ({st.get('with_choice', 0)} choices, {st.get('changed', 0)} changed)", 0,
                    _same(ra, rc) + st.get("changed", 0), 0, "lunarsim/haulnet/mechanism.py: a gate margin no prediction can reach; exact"))
    rows.append(row("L", "parameters", "parameters of the whole ensemble, under the pre-registered 200,000", 0, max(0, net.n_params - 199_999), 0,
                    "paper/atc/PREREG8.md section 3"))
    return rows


def check_e72() -> List[Dict]:
    p72, p71 = os.path.join(ROOT, "results", "E72_haulnet.json"), os.path.join(ROOT, "results", "E71_bug_impact.json")
    name = "E72 marketplace arm against E71 corrected-engine marketplace, urgent delay, largest difference over 3 rungs (h)"
    if not (os.path.isfile(p72) and os.path.isfile(p71)):
        return [row("K", "E72 = E71", name, 0, 0, 1e-9, "results/E72_haulnet.json, results/E71_bug_impact.json", skipped="a results file is missing")]
    e72, e71 = json.load(open(p72)), json.load(open(p71))
    worst = 0.0
    for m in (16, 64, 128):
        a = e72["cells"][f"MB-3x{m}"]["arms"]["marketplace"]["urgent_delay_cens_h"]["mean"]
        b = e71["cells"][f"MB-3x{m};marketplace"]["rev8"]["urgent_delay_cens_h"]["mean"]
        worst = max(worst, abs(a - b))
    return [row("K", "E72 = E71", name, 0, worst, 1e-9, "two experiments, the same engine, rule and seeds 1-30: the means must be the same numbers")]


def check_e73() -> List[Dict]:
    """M: the correction run. Its as-published arm must be the stored E70 at every load; its corrected arm must be
    E71's corrected arm where the two overlap (two tools, the same runs)."""
    p73 = os.path.join(ROOT, "results", "E73_corrected_readings.json")
    p70, p71 = os.path.join(ROOT, "results", "E70_load_ladder.json"), os.path.join(ROOT, "results", "E71_bug_impact.json")
    if not all(os.path.isfile(p) for p in (p73, p70, p71)):
        return [row("M", "E73", "the correction run against E70 and E71", 0, 0, 1e-9, "results/E73_corrected_readings.json", skipped="a results file is missing")]
    e73, e70, e71 = json.load(open(p73)), json.load(open(p70)), json.load(open(p71))
    st = e70["reading"]["difference_h_by_rung"]
    a = max(abs(e73["ladder"]["rev7"]["rows"][m]["marketplace_minus_random_h"]["diff"] - st[m]["diff"]) for m in st)
    b = max(abs(e73["ladder"]["rev8"]["rows"][str(m)]["marketplace_minus_random_h"]["diff"]
                - e71["pairs_marketplace_minus_random"][f"MB-3x{m}"]["rev8"]["mean"]) for m in (16, 64, 128))
    c = int(e73["ladder"]["rev7"]["crossover_m"] != e70["reading"]["crossover_m"]) + int(e73["ladder"]["rev7"]["rungs_read"] != e70["reading"]["rungs_read"])
    return [row("M", "E73 = E70", f"as-published arm against the stored E70 differences, largest over {len(st)} loads (h)", 0, a, 1e-9,
                "results/E70_load_ladder.json reading.difference_h_by_rung (seeds 1-30, the same runs made again)"),
            row("M", "E73 reading", "as-published arm: crossover and loads read that differ from the stored E70", 0, c, 0,
                "results/E70_load_ladder.json reading (E70's own rule, imported by tools/phase8/run_e73.py)"),
            row("M", "E73 = E71", "corrected arm against E71's corrected arm at x 16, 64, 128, largest difference (h)", 0, b, 1e-9,
                "results/E71_bug_impact.json pairs_marketplace_minus_random (two tools, the same engine, rules and seeds)")]


def run_phase8_checks() -> List[Dict]:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for p in (os.path.join(ROOT, "tools", "moonbase"), os.path.join(ROOT, "tools", "atc")):
            if p not in sys.path:
                sys.path.insert(0, p)
        return check_engine() + check_e71() + check_haulnet() + check_e72() + check_e73()


if __name__ == "__main__":
    t = time.time()
    rows = run_phase8_checks()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump({"written": time.strftime("%Y-%m-%d"), "passed": sum(r["passed"] for r in rows),
                   "skipped": sum(1 for r in rows if r["skipped"]), "rows": rows}, fh, indent=1)
    for r in rows:
        tag = "SKIP" if r["skipped"] else "PASS" if r["passed"] else "FAIL"
        val = f"({r['skipped']})" if r["skipped"] else f"ref={r['reference']:.6g} found={r['simulated']:.6g} tol={r['tolerance']:g}"
        print(f"{tag}  {r['id']} {r['sub']:15s} {r['name']}  {val}")
    n_fail = sum(1 for r in rows if not r["passed"] and not r["skipped"])
    print(os.path.relpath(OUT, ROOT), f"{len(rows)} rows, {n_fail} failed, {time.time() - t:.0f} s")
    raise SystemExit(1 if n_fail else 0)
