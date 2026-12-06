"""B-123 (PR #6, step 1): the held-out agreement figures of the learned-bid evaluation on the fixed-point engine, rerun.

Why: results/ATC_learned_eval_fixpoint.json (train_bid.py --fixpoint) took each cell's outcome from a plain run and its
held-out agreement from a second, COLLECTING run, because collecting changed the run (B-122). The cause was the
teacher's call recording wake deadlines whose WAKE events it had silenced (lunarsim/atc/learned.py oracle_assignment),
fixed in B-123. So the stored agreement figures came from runs with the defect, and are rerun here: hand, mlp and
linear, seeds 1-30, 30 % load, collecting runs only (90 runs). Each rerun must now give exactly the urgent wait of the
stored outcome run of its cell: that is the check on the real cells that collecting no longer changes the run.

    python tools/atc/b123_agreement.py run --max-seconds 500       # resumable; .cache/atc/b123_agreement/runs.json
    python tools/atc/b123_agreement.py report                      # old against new, every value that moves
    python tools/atc/b123_agreement.py apply                       # writes the new figures into the evaluation cache
                                                                   # (.cache/atc/bid_fixpoint/eval_runs.json), the old
                                                                   # ones kept beside them; then run
                                                                   # train_bid.py --fixpoint table

Single process, torch not needed; a chunk stops itself at --max-seconds and waits idle for --min-free-gb.
"""
from __future__ import annotations

import argparse
import faulthandler
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [ROOT, HERE, os.path.join(ROOT, "experiments", "phase5")]

import train_bid as TB  # noqa: E402
from b123_ll_engine import free_gb, peak_mb  # noqa: E402

CACHE = os.path.join(ROOT, ".cache", "atc", "b123_agreement")
RUNS = os.path.join(CACHE, "runs.json")
EVAL = os.path.join(TB.FIX_CACHE, "eval_runs.json")
OLD_KEY = "before_2026-12-04_b123"
LABS = ("hand", "mlp", "linear")
WATCHDOG_GB = 0.2


def _code():
    import run_e50 as E5
    return E5.code_fingerprint() + "+fixpoint"


def _load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _dump(path, obj):
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(obj, f)
    os.replace(path + ".tmp", path)


def cmd_run(max_s, min_free, wait_s, max_runs=0):
    TB.FIXPOINT = True
    os.makedirs(CACHE, exist_ok=True)
    done = _load(RUNS) if os.path.isfile(RUNS) else {}
    code = _code()
    done = {k: v for k, v in done.items() if v.get("code") == code}
    ev = _load(EVAL)
    cells = {lab: (reg, kw) for lab, reg, kw in TB.EVAL_CELLS}
    t, per = time.time(), 20.0
    sc = TB._scenario("3eq", "30")
    bad = [k for k, v in done.items() if not v["collecting_equals_outcome_run"]]
    if bad:                                     # LEAD, 6 Dec 2026: stop at the first run that is not its outcome run
        print(f"NOT EQUAL to the stored outcome run: {bad}; nothing more is run, nothing is applied")
        return
    from restamp_pr6 import watchdog            # ends the process when available memory falls under 0.2 GB
    wd = watchdog("b123_agreement", WATCHDOG_GB)
    new = 0

    def mem():
        return f"peak {peak_mb()} MB; lowest available memory {wd.low[0]:.2f} GB"
    for seed in TB.EVAL_SEEDS:
        for lab in LABS:
            key = f"{lab}|30|{seed}"
            if key in done:
                continue
            if time.time() - t + 1.5 * per > max_s:
                print(f"time limit: {len(done)}/90 done; rerun; {mem()}")
                return
            if max_runs and new >= max_runs:
                print(f"{new} run(s) as asked: {len(done)}/90 done; {mem()}")
                return
            g = free_gb()
            while g < min_free and time.time() - t < min(wait_s, max_s - 1.5 * per):
                time.sleep(5.0)
                g = free_gb()
            if g < min_free:
                print(f"stopping before {key}: {g:.2f} GB free, under {min_free} GB; {len(done)}/90 done; {mem()}")
                return
            reg, kw = cells[lab]
            t1 = time.time()
            sim, s = TB._run(reg, sc, seed, dict(kw, collect=True))
            old = ev[key]
            r = {"agreement": TB._agreement(sim, lab), "agreement_run_urgent_h": float(s["atc_urgent_wait_mean_cens_h"]),
                 "outcome_run_urgent_h": float(old["atc_urgent_wait_mean_cens_h"]),
                 "collecting_equals_outcome_run": all(
                     old.get(k) is None or float(s[k]) == float(old[k]) for k in TB.KEEP if k in s),
                 "old_agreement": old.get("agreement"), "old_agreement_run_urgent_h": old.get("agreement_run_urgent_h"),
                 "code": code, "wall_s": round(time.time() - t1, 1)}
            del sim
            per = max(per, r["wall_s"])
            done[key] = r
            _dump(RUNS, done)
            new += 1
            print(f"  {key}: agreement {r['agreement'][0]:.4f} (n {r['agreement'][1]}; before {r['old_agreement'][0]:.4f}, "
                  f"n {r['old_agreement'][1]}); urgent {r['agreement_run_urgent_h']:.4f} h, outcome run "
                  f"{r['outcome_run_urgent_h']:.4f} h, equal {r['collecting_equals_outcome_run']} ({r['wall_s']} s)", flush=True)
            if not r["collecting_equals_outcome_run"]:
                print(f"NOT EQUAL to the stored outcome run: {key}; stopped, nothing is applied; {len(done)}/90 done")
                return
    wd.set()
    print(f"done: {len(done)}/90; {mem()}")


def _pooled(rows):
    hits = sum(x[0] * x[1] for x in rows)
    n = sum(x[1] for x in rows)
    return round(hits / n, 4), int(n)


def summary():
    done = _load(RUNS)
    code = _code()
    out = {"code": code, "labs": {}}
    for lab in LABS:
        rows = [done[f"{lab}|30|{s}"] for s in TB.EVAL_SEEDS]
        if any(r["code"] != code for r in rows):
            raise SystemExit("runs made with other code: rerun")
        new, n_new = _pooled([r["agreement"] for r in rows])
        old, n_old = _pooled([r["old_agreement"] for r in rows])
        out["labs"][lab] = {
            "heldout_agreement": new, "heldout_groups": n_new, "before": old, "before_groups": n_old,
            "seeds_where_the_collecting_run_now_equals_the_outcome_run": sum(r["collecting_equals_outcome_run"] for r in rows),
            "seeds_where_it_did_before": sum(r["old_agreement_run_urgent_h"] == r["outcome_run_urgent_h"] for r in rows),
            "seeds_whose_agreement_moved": sum(r["agreement"] != r["old_agreement"] for r in rows)}
    return out, done


def cmd_report():
    out, _ = summary()
    print(json.dumps(out, indent=1))


def cmd_apply():
    out, done = summary()
    for lab, v in out["labs"].items():
        if v["seeds_where_the_collecting_run_now_equals_the_outcome_run"] != len(TB.EVAL_SEEDS):
            raise SystemExit(f"{lab}: a collecting run still differs from its outcome run; nothing written")
    ev = _load(EVAL)
    for key, r in done.items():
        e = ev[key]
        if OLD_KEY not in e:
            e[OLD_KEY] = {"agreement": e["agreement"], "agreement_run_urgent_h": e["agreement_run_urgent_h"],
                          "why": "from a collecting run with the wake-dedupe defect of learned.oracle_assignment (B-123)"}
        e["agreement"], e["agreement_run_urgent_h"] = r["agreement"], r["agreement_run_urgent_h"]
    _dump(EVAL, ev)
    print("written:", os.path.relpath(EVAL, ROOT))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "report", "apply"])
    ap.add_argument("--max-seconds", type=float, default=500.0)
    ap.add_argument("--min-free-gb", type=float, default=0.8)
    ap.add_argument("--wait-seconds", type=float, default=500.0)
    ap.add_argument("--max-runs", type=int, default=0, help="stop after this many new runs (0: no limit)")
    a = ap.parse_args()
    if a.cmd == "run":
        faulthandler.dump_traceback_later(a.max_seconds + 30.0, exit=True)
        cmd_run(a.max_seconds, a.min_free_gb, a.wait_seconds, a.max_runs)
    elif a.cmd == "report":
        cmd_report()
    else:
        cmd_apply()
