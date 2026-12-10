"""B-123 (PR #6): rewrite the code stamps after the learned.py fix and the lost-link opt-in, which move
run_e50.code_fingerprint (E50 family, E50-stamped B-117 caches) and so run_e54.code_fingerprint (E54 family).
Values are never touched.

    python tools/atc/restamp_pr6.py plan                         # checks present, files and fields; writes nothing
    python tools/atc/restamp_pr6.py check e50_m1 [e50b ...]      # reproduction checks (one or more names, or "all")
    python tools/atc/restamp_pr6.py stamp [--dry-run]            # stamps what its checks allow; safe to run again

A reproduction check reruns one seed of a family with the CURRENT code through the family's own runner, into a scratch
cache (.cache/atc/pr6_checks/scratch/<name>, the runner's CACHE pointed there), and compares what it wrote with the
stored cell leaf by leaf; only the keys in IGNORE (code stamps, commits, timings, peak memory) are left out. The
verdict goes to .cache/atc/pr6_checks/<name>.json as {"old_code", "new_code", "equal", "what", ...}. A check that is
not equal stops there: the family is not stamped and the differences are in that file (a stored value that moves is
reported, not stamped). A cell longer than one chunk (e50_m4, e50_m8) is run as
`check e50_m8 --resume --start-limit 60 --max-seconds 540` until it prints its verdict: the stages a chunk finished stay
in the scratch cache, and are used again only if the marker there carries the current code stamps. 8x runs only with >= 1.5 GB free, the others with >= 0.8 GB (the tool waits idle, then gives
up). A cache file is stamped only when every check of its family passed with the current code; a results file only
when every family behind it is stamped. After a results file is written, a comparison of every JSON leaf before and
after proves that only the allowed code fields changed (the old text is restored otherwise).

results/ATC_learned_eval_fixpoint.json is not stamped here: its agreement figures are rerun (b123_agreement.py) and
the file is rebuilt by train_bid.py --fixpoint table once the bid_fixpoint cache is stamped.
"""
from __future__ import annotations

import argparse
import faulthandler
import glob
import gzip
import json
import math
import os
import pickle
import re
import shutil
import sys
import time
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [ROOT, HERE, os.path.join(ROOT, "experiments", "phase5")]
CHK = os.path.join(ROOT, ".cache", "atc", "pr6_checks")
SCRATCH = os.path.join(CHK, "scratch")
CA = os.path.join(ROOT, ".cache", "atc")

OLD_E50 = "5bf22fa6d5ccfe47"             # run_e50.code_fingerprint() before PR #6 (commit a42f405)
OLD_E54 = "c3c3b2880e33888c"             # run_e54.code_fingerprint() before PR #6

# keys left out of a comparison: stamps, commits, wall-clock and memory readings (nothing a result is made of)
IGNORE = {"code", "_code", "rerun_commit", "run_commit", "run_tree_dirty", "e50_cell_code", "wall_s", "run_s", "cell_s",
          "stage_s", "peak_mb", "timing", "nav_s", "rec_s", "t_s", "seconds", "seed_s",
          "code_stamped"}                 # code_stamped: the note the 14 Nov re-stamp (B-120 D) left on some cells
STORED_DIR = {"e50_m1": "e50", "e50_m4": "e50", "e50_m8": "e50", "e50_near": "e50_near", "e50_ovl": "e50_ovl",
              "e50b": "e50b", "e54_retry": "e54_retry", "b117gj1": "b117gj1", "e51_m4": "e51_m4", "e46_vot": "e46_vot"}

CHECKS = {
    "e50_m1": "run_e50 cmd_run, 1x seed 1 (rec, nav, both margin sets): the whole cell equals the cache",
    "e50_m4": "the same at 4x, seed 1",
    "e50_m8": "the same at 8x, seed 1 (needs >= 0.9 GB available; a watchdog ends the stage under 0.2 GB)",
    "e50_near": "run_e50_near cmd_run, 1x seed 1: the cell equals the cache",
    "e50_ovl": "run_e50_overlaps cmd_run, 1x seed 1: the cell equals the cache",
    "e50b": "run_e50b cmd_run, seed 1: the cell equals the cache",
    "e54": "run_e54 cmd_runall seed 1 (main cells and the size sets) and cmd_linkshare seed 1: equal",
    "e54_retry": "b117de_retry cmd_run, seed 1: equal",
    "b117a": "b117a_oracle_rally cmd_run, the first runs of its plan that fit in the time: equal",
    "b117b": "b117b_depth_loss0 cmd_run, the first runs of its plan that fit in the time: equal",
    "b117c": "b117c_bid_ablation: hand|30|1 and linear|30|1 on both engines (without and with the fixed point): equal",
    "bid_fixpoint": "train_bid --fixpoint: hand|30|1 and linear|60|1 outcome runs: equal",
    "b117h": "b117h_conflict_trace cmd_run, the first runs of its plan that fit in the time (conflict logs): equal",
    "b117gj1": "b117gj1_e50_cov cmd_run, seed 1: equal",
    "e51_m4": "b117j3_e51_4x cmd_run, seed 1 (4x): equal",
    "e46_vot": "b117f_e46_vot cmd_run: the x1 checks and the first runs of the sweep that fit in the time: equal",
}
MIN_FREE = {"e50_m8": 0.9}      # LEAD, 6 Dec 2026, B-141 (was 1.5, then 1.0): the 8x stages peaked at 434 to 519 MB on 14 Nov 2026
WATCHDOG_GB = {"e50_m8": 0.2}   # LEAD, 6 Dec 2026: the stage is ended when available memory falls under this

# families: (checks required, cache globs, base stamp)
FAMILIES = {
    "e50_m1": (["e50_m1"], ["e50/m1_s*.pkl.gz"], "e50"),
    "e50_m4": (["e50_m4"], ["e50/m4_s*.pkl.gz"], "e50"),
    "e50_m8": (["e50_m8"], ["e50/m8_s*.pkl.gz"], "e50"),
    "e50_near_m1": (["e50_near"], ["e50_near/m1_s*.json"], "e50"),
    "e50_near_m4": (["e50_near", "e50_m4"], ["e50_near/m4_s*.json"], "e50"),
    "e50_near_m8": (["e50_near", "e50_m8"], ["e50_near/m8_s*.json"], "e50"),
    "e50_ovl_m1": (["e50_ovl"], ["e50_ovl/m1_s*.json"], "e50"),
    "e50_ovl_m4": (["e50_ovl", "e50_m4"], ["e50_ovl/m4_s*.json"], "e50"),
    "e50_ovl_m8": (["e50_ovl", "e50_m8"], ["e50_ovl/m8_s*.json"], "e50"),
    "e50b": (["e50b"], ["e50b/*.json"], "e50"),
    "e54": (["e54"], ["e54/s*.json", "e54_v02/s*.json", "e54/link_s*.json"], "e54"),
    "e54_retry": (["e54_retry"], ["e54_retry/s*.json"], "e54"),
    "b117gj1": (["b117gj1"], ["b117gj1/s*.json"], "e50"),
    "e51_m4": (["e51_m4", "e50_m4"], ["e51_m4/s*.json"], "e50"),
    "e46_vot": (["e46_vot"], ["e46_vot/x*/*.json.gz", "e46_vot/check_x1_*.json"], "e50"),
    "b117a": (["b117a"], ["b117a.json"], "e50"),
    "b117b": (["b117b"], ["b117b.json"], "e50"),
    "b117c": (["b117c"], ["b117c/runs.json", "b117c_fixpoint/runs.json"], "e50"),
    "bid_fixpoint": (["bid_fixpoint"], ["bid_fixpoint/*_runs.json"], "e50"),
    "b117h": (["b117h"], ["b117h.json"], "e50"),
}

# results files: (families that must be stamped first, the only fields allowed to change)
RESULTS = {
    "results/E50_near_base.json": (["e50_near_m1", "e50_near_m4", "e50_near_m8"], ["code"]),
    "results/E50_overlaps.json": (["e50_ovl_m1", "e50_ovl_m4", "e50_ovl_m8"], ["code"]),
    "results/E50b_summary.json": (["e50b"], ["code"]),
    "results/phase6_family.json": (["e50_m1", "e50_m4", "e50_m8", "e54"], ["e50_code", "e54_code"]),
    "results/E54_dtn.json": (["e54"], ["code"]),
    "results/E54_ledger.json": (["e54"], ["code"]),
    "results/E54_retry_budget.json": (["e54", "e54_retry"], ["code", "e54_code"]),
    "results/B117a_oracle_rally.json": (["b117a"], ["code"]),
    "results/B117b_depth_loss0.json": (["b117b"], ["code"]),
    "results/B117c_bid_ablation.json": (["b117c"], ["code", "no_fixpoint_2026-11-15.code"]),
    "results/B117h_conflict_trace.json": (["b117h"], ["code"]),
    "results/E50_coverage_sweep.json": (["b117gj1"], ["code"]),
    "results/E51_clocks_m4.json": (["e51_m4"], ["code"]),
    "results/E46_vot_sweep.json": (["e46_vot"], ["code"]),
}


# ------------------------------------------------------------------------------------------------ helpers
def free_gb():
    from b123_ll_engine import free_gb as f
    return f()


def peak_mb():
    from b123_ll_engine import peak_mb as f
    return f()


def watchdog(name, floor_gb, every_s=2.0):
    """Ends this process when available memory falls under floor_gb while a check runs (one stage a call: the stages
    already written stay, a stage is written whole or not at all). Returns the function that stops the watch; the
    lowest reading is in its .low[0]."""
    import threading
    stop, low = threading.Event(), [float("inf")]

    def watch():
        while not stop.wait(every_s):
            g = free_gb()
            if g == g:
                low[0] = min(low[0], g)
                if g < floor_gb:
                    print(f"{name}: WATCHDOG, {g:.2f} GB available, under {floor_gb} GB: the stage is ended, nothing "
                          f"of it is kept; run again with --resume", flush=True)
                    os._exit(3)

    threading.Thread(target=watch, daemon=True).start()
    stop.low = low
    return stop


def new_base():
    import run_e50 as E5
    import run_e54 as E4
    return {"e50": E5.code_fingerprint(), "e54": E4.code_fingerprint()}


def restamped(old: str, nb) -> str:
    """The stamp a stored stamp becomes: its base replaced, its suffix (+fixpoint, a runner's own digest) kept."""
    if old.startswith(OLD_E50):
        return nb["e50"] + old[len(OLD_E50):]
    if old.startswith(OLD_E54):
        return nb["e54"] + old[len(OLD_E54):]
    raise ValueError(f"stamp {old!r} is neither the E50 nor the E54 stamp from before PR #6")


def leaves(d, p=""):
    if isinstance(d, dict):
        out = {}
        for k, v in d.items():
            out.update(leaves(v, f"{p}.{k}" if p else str(k)))
        return out
    if isinstance(d, (list, tuple)):
        out = {}
        for i, v in enumerate(d):
            out.update(leaves(v, f"{p}[{i}]"))
        return out
    return {p: d}


def only_code_changed(before, after, allowed):
    a, b = leaves(before), leaves(after)
    if set(a) != set(b):
        return False, sorted(set(a) ^ set(b))[:5]
    bad = [k for k in a if a[k] != b[k] and not (a[k] != a[k] and b[k] != b[k]) and k not in allowed]
    return not bad, bad[:5]


def compare(a, b, path="", out=None, n=None):
    """Differences between a fresh object and a stored one; keys in IGNORE are left out. Returns (differences, leaves)."""
    import numpy as np
    out = [] if out is None else out
    n = [0] if n is None else n
    if isinstance(a, dict) and isinstance(b, dict):
        ka, kb = set(a) - IGNORE, set(b) - IGNORE
        for k in sorted(ka ^ kb, key=str):
            out.append(f"{path}.{k}: only in the {'fresh run' if k in ka else 'stored cell'}")
        for k in sorted(ka & kb, key=str):
            compare(a[k], b[k], f"{path}.{k}" if path else str(k), out, n)
    elif isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        if len(a) != len(b):
            out.append(f"{path}: length {len(a)} (fresh) against {len(b)} (stored)")
        else:
            for i, (x, y) in enumerate(zip(a, b)):
                if len(out) > 40:
                    break
                compare(x, y, f"{path}[{i}]", out, n)
    elif isinstance(a, np.ndarray) or isinstance(b, np.ndarray):
        n[0] += int(np.size(a))
        try:
            same = np.shape(a) == np.shape(b) and bool(np.array_equal(a, b, equal_nan=True))
        except TypeError:
            same = np.shape(a) == np.shape(b) and bool(np.array_equal(a, b))
        if not same:
            out.append(f"{path}: arrays differ")
    else:
        n[0] += 1
        same = a == b or (isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b))
        try:
            same = bool(same)
        except Exception:
            same = False
        if not same:
            out.append(f"{path}: {a!r} (fresh) against {b!r} (stored)")
    return out, n[0]


def load_any(p):
    if p.endswith(".pkl.gz"):
        with gzip.open(p, "rb") as f:
            return pickle.load(f)
    if p.endswith(".gz"):
        with gzip.open(p, "rt", encoding="utf-8") as f:
            return json.load(f)
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def stamp_of(obj):
    if isinstance(obj, dict):
        if "code" in obj or "_code" in obj:
            return obj.get("code", obj.get("_code"))
        vals = {v.get("code") for v in obj.values() if isinstance(v, dict) and "code" in v}
        if len(vals) == 1:
            return vals.pop()
    return None


RESUME = False          # --resume: keep the stages a check's runner already wrote with this same code
START_LIMIT = None      # --start-limit: seconds after which a staged runner starts no new stage (default: max_s)
LONG = {"e50_m4": "m4_s1.pkl.gz", "e50_m8": "m8_s1.pkl.gz", "e51_m4": "s1.json"}   # cells that can take more than
#                                          one chunk, and the file whose presence in scratch says the cell is finished


def _scratch(name):
    """The check's scratch cache. Emptied first, unless --resume is given AND the marker in it carries the current
    code stamps: then the stages already there were written by the same code and the runner goes on from them
    (the 8x cell is six stages of up to eight minutes each). The marker also sums the run time over the chunks."""
    d = os.path.join(SCRATCH, name)
    mark = os.path.join(d, "_scratch.code")
    nb = new_base()
    if RESUME and os.path.isfile(mark):
        with open(mark, encoding="utf-8") as f:
            m = json.load(f)
        if m.get("new_base") == nb:
            return d
        print(f"{name}: the scratch cache was written by other code ({m.get('new_base')}); starting again", flush=True)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d, exist_ok=True)
    with open(mark, "w", encoding="utf-8") as f:
        json.dump({"new_base": nb, "run_s": 0.0, "chunks": 0}, f)
    return d


def _scratch_time(name, add_s=None):
    """Adds this chunk's seconds to the marker and returns (total seconds, chunks)."""
    mark = os.path.join(SCRATCH, name, "_scratch.code")
    if not os.path.isfile(mark):
        return (add_s or 0.0), 1
    with open(mark, encoding="utf-8") as f:
        m = json.load(f)
    if add_s is not None:
        m["run_s"] = round(m.get("run_s", 0.0) + add_s, 1)
        m["chunks"] = m.get("chunks", 0) + 1
        with open(mark, "w", encoding="utf-8") as f:
            json.dump(m, f)
    return m["run_s"], m["chunks"]


def _pairs_dir(scratch, stored, skip=()):
    """(label, fresh, stored) for every file the runner wrote in scratch that the stored cache also has."""
    out = []
    for dp, _, fs in os.walk(scratch):
        for f in sorted(fs):
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, scratch)
            q = os.path.join(stored, rel)
            if f.endswith((".tmp", ".code")) or any(s in rel for s in skip):
                continue
            if not os.path.isfile(q):
                out.append((rel, {"file": "fresh only"}, {"file": "missing in the stored cache"}))
                continue
            out.append((rel.replace(os.sep, "/"), load_any(p), load_any(q)))
    return out


def _pairs_keys(fresh, stored):
    return [(k, fresh[k], stored.get(k, {"key": "missing in the stored cache"})) for k in fresh if k not in IGNORE]


# ------------------------------------------------------------------------------------------------ the checks
def _run_check(name, max_s):
    """Runs the family's runner for one seed into a scratch cache; returns [(label, fresh, stored)]."""
    if name in ("e50_m1", "e50_m4", "e50_m8"):
        import run_e50 as E5
        m = int(name[5:])
        stored, E5.CACHE = E5.CACHE, _scratch(name)
        try:
            E5.cmd_run(m, [1], max_s, start_limit=max_s if START_LIMIT is None else START_LIMIT)
        finally:
            scratch, E5.CACHE = E5.CACHE, stored
        return _pairs_dir(scratch, stored, skip=("trace_",))
    if name in ("e50_near", "e50_ovl"):
        if name == "e50_near":
            import run_e50_near as M
        else:
            import run_e50_overlaps as M
        stored, M.CACHE = M.CACHE, _scratch(name)
        try:
            M.cmd_run(1, [1], max_s)
        finally:
            scratch, M.CACHE = M.CACHE, stored
        return _pairs_dir(scratch, stored)
    if name in ("e50b", "e54_retry", "b117gj1", "e51_m4"):
        M = __import__({"e50b": "run_e50b", "e54_retry": "b117de_retry", "b117gj1": "b117gj1_e50_cov",
                        "e51_m4": "b117j3_e51_4x"}[name])
        stored, M.CACHE = M.CACHE, _scratch(name)
        try:
            M.cmd_run([1], max_s)
        finally:
            scratch, M.CACHE = M.CACHE, stored
        return _pairs_dir(scratch, stored)
    if name == "e54":
        import run_e54 as E4
        s1, s2 = E4.CACHE, E4.CACHE_V02
        E4.CACHE, E4.CACHE_V02 = _scratch("e54"), _scratch("e54_v02")
        try:
            E4.cmd_runall([1], max_s)
            E4.cmd_linkshare([1], max_s)
        finally:
            c1, c2 = E4.CACHE, E4.CACHE_V02
            E4.CACHE, E4.CACHE_V02 = s1, s2
        return _pairs_dir(c1, s1) + [("v02/" + a, b, c) for a, b, c in _pairs_dir(c2, s2)]
    if name in ("b117a", "b117b", "b117h"):
        M = __import__({"b117a": "b117a_oracle_rally", "b117b": "b117b_depth_loss0", "b117h": "b117h_conflict_trace"}[name])
        stored = M.CACHE
        M.CACHE = os.path.join(_scratch(name), os.path.basename(stored))
        try:
            M.cmd_run(max_s)
        finally:
            scratch, M.CACHE = M.CACHE, stored
        return _pairs_keys(load_any(scratch), load_any(stored))
    if name == "b117c":
        import b117c_bid_ablation as C
        TB = C.TB
        out = []
        plan = [("hand", "C_AUCTION", {"loss": TB.LOSS}),
                ("linear", "C_LEARNED", {"loss": TB.LOSS, "policy": C._ablated_policy(None)})]
        for fix in (False, True):
            if fix:
                C._set_fixpoint()
            stored = C.RUNS
            C.RUNS = os.path.join(_scratch("b117c_fixpoint" if fix else "b117c"), "runs.json")
            try:
                R = C.Runner(max_s)
                for lab, reg, kw in plan:
                    R.get(f"{lab}|30|1", reg, "30", 1, kw)
            finally:
                scratch, C.RUNS = C.RUNS, stored
            out += [(("fixpoint: " if fix else "no fixpoint: ") + a, b, c)
                    for a, b, c in _pairs_keys(load_any(scratch), load_any(stored))]
        C.FIXPOINT = TB.FIXPOINT = False
        return out
    if name == "bid_fixpoint":
        import train_bid as TB
        TB.FIXPOINT = True
        stored = load_any(os.path.join(TB.FIX_CACHE, "eval_runs.json"))
        cells = {lab: (reg, kw) for lab, reg, kw in TB.EVAL_CELLS}
        out = []
        try:
            for lab, load in (("hand", "30"), ("linear", "60")):
                reg, kw = cells[lab]
                _, s = TB._run(reg, TB._scenario("3eq", load), 1, dict(kw))
                key = f"{lab}|{load}|1"
                out.append((key, TB._summ(s), {k: stored[key][k] for k in TB.KEEP if k in stored[key]}))
        finally:
            TB.FIXPOINT = False
        return out
    if name == "e46_vot":
        import b117f_e46_vot as F
        stored, F.CACHE = F.CACHE, _scratch(name)
        try:
            F.cmd_run(max_s)
        finally:
            scratch, F.CACHE = F.CACHE, stored
        return _pairs_dir(scratch, stored)
    raise SystemExit(f"unknown check {name}")


def cmd_check(names, max_s, wait_s, reuse=False):
    os.makedirs(CHK, exist_ok=True)
    nb = new_base()
    for name in names:
        need = MIN_FREE.get(name, 0.8)
        prev = os.path.join(CHK, name + ".json")
        if reuse:           # compare again what the last run of this check wrote (same code), without rerunning
            if name not in STORED_DIR or not os.path.isfile(prev) or load_any(prev).get("new_base") != nb:
                print(f"{name}: nothing to reuse (no run with the current code, or not a per-file cache)")
                continue
            pairs = _pairs_dir(os.path.join(SCRATCH, name), os.path.join(CA, STORED_DIR[name]), skip=("trace_",))
            _verdict(name, pairs, nb, load_any(prev)["run_s"], load_any(prev)["peak_mb"])
            continue
        t = time.time()
        g = free_gb()
        while g < need and time.time() - t < wait_s:
            time.sleep(5.0)
            g = free_gb()
        if g < need:
            print(f"{name}: not run, {g:.2f} GB free, needs {need} GB", flush=True)
            continue
        t = time.time()
        wd = watchdog(name, WATCHDOG_GB[name]) if name in WATCHDOG_GB else None
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            pairs = _run_check(name, max_s)
        if wd is not None:
            wd.set()
            print(f"{name}: lowest available memory while it ran {wd.low[0]:.2f} GB (started at {g:.2f} GB)", flush=True)
        total_s, chunks = _scratch_time(name, round(time.time() - t, 1))
        if name in LONG and not os.path.isfile(os.path.join(SCRATCH, name, LONG[name])):
            # the cell is not assembled yet: no verdict (an earlier one is removed), the stages stay in scratch
            if os.path.isfile(os.path.join(CHK, name + ".json")):
                os.remove(os.path.join(CHK, name + ".json"))
            print(f"{name}: not finished after {chunks} chunk(s), {total_s} s; run again with --resume", flush=True)
            continue
        _verdict(name, pairs, nb, total_s, peak_mb(), chunks)


def _verdict(name, pairs, nb, run_s, peak, chunks=1):
    diffs, n, olds = [], 0, set()
    for label, fresh, stored in pairs:
        d, k = compare(fresh, stored)
        diffs += [f"{label}: {x}" for x in d]
        n += k
        olds.add(stamp_of(stored))
    base = "e54" if name in ("e54", "e54_retry") else "e50"
    rec = {"name": name, "what": CHECKS[name], "old_code": sorted(str(x) for x in olds if x), "new_code": nb[base],
           "new_base": nb, "equal": bool(pairs) and not diffs, "compared": [p[0] for p in pairs],
           "leaves_compared": n, "differences": diffs[:40], "ignored_keys": sorted(IGNORE),
           "run_s": run_s, "chunks": chunks, "peak_mb": peak, "date": time.strftime("%Y-%m-%d %H:%M")}
    with open(os.path.join(CHK, name + ".json"), "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=1)
    print(f"{name}: equal {rec['equal']}, {len(pairs)} objects, {n} leaves, {run_s} s, peak {peak} MB"
          + (f"; differences: {diffs[:5]}" if diffs else ""), flush=True)


# ------------------------------------------------------------------------------------------------ plan and stamp
def check_ok(name, nb):
    p = os.path.join(CHK, name + ".json")
    if not os.path.isfile(p):
        return False
    r = load_any(p)
    return bool(r.get("equal")) and r.get("new_base") == nb


def family_files(fam):
    return sorted(p for g in FAMILIES[fam][1] for p in glob.glob(os.path.join(CA, g)))


def family_state(fam, nb):
    """(files still carrying the old stamp, files already at the new stamp, others)."""
    old, new, other = [], [], []
    for p in family_files(fam):
        text = _text(p) if not p.endswith(".pkl.gz") else None
        st = stamp_of(load_any(p)) if text is None else None
        if text is not None:
            has_old = bool(re.search(r'"_?code"\s*:\s*"(' + OLD_E50 + "|" + OLD_E54 + ")", text))
            has_new = bool(re.search(r'"_?code"\s*:\s*"(' + nb["e50"] + "|" + nb["e54"] + ")", text))
        else:
            has_old, has_new = str(st).startswith((OLD_E50, OLD_E54)), str(st).startswith((nb["e50"], nb["e54"]))
        (old if has_old else new if has_new else other).append(p)
    return old, new, other


def _text(p):
    if p.endswith(".gz"):
        with gzip.open(p, "rt", encoding="utf-8") as f:
            return f.read()
    with open(p, encoding="utf-8", newline="") as f:
        return f.read()


def _write_text(p, text):
    if p.endswith(".gz"):
        with gzip.open(p + ".tmp", "wt", encoding="utf-8") as f:
            f.write(text)
    else:
        with open(p + ".tmp", "w", encoding="utf-8", newline="") as f:
            f.write(text)
    os.replace(p + ".tmp", p)


CODE_RE = re.compile(r'("_?code"\s*:\s*")((?:' + OLD_E50 + "|" + OLD_E54 + r')[^"]*)(")')


def stamp_cache_file(p, nb, dry):
    """Rewrites the code stamp(s) of one cache file; everything else stays byte for byte (JSON) or equal (pickle)."""
    if p.endswith(".pkl.gz"):
        obj = load_any(p)
        new = restamped(obj["code"], nb)
        if not dry:
            before = pickle.dumps(obj)
            obj["code"] = new
            tmp = p + ".tmp"
            with gzip.open(tmp, "wb") as f:
                pickle.dump(obj, f)
            with gzip.open(tmp, "rb") as f:            # not load_any: the temporary name does not end in .pkl.gz
                back = pickle.load(f)
            if back.get("code") != new:
                os.remove(tmp)
                raise SystemExit(f"{p}: the rewritten cell does not carry the new stamp; not written")
            back["code"] = pickle.loads(before)["code"]
            if pickle.dumps(back) != before:
                os.remove(tmp)
                raise SystemExit(f"{p}: the rewritten cell differs from the stored one beyond its code; not written")
            os.replace(tmp, p)
        return 1
    text = _text(p)
    new_text, k = CODE_RE.subn(lambda m: m.group(1) + restamped(m.group(2), nb) + m.group(3), text)
    if k == 0:
        raise SystemExit(f"{p}: no code stamp from before PR #6 found")
    a, b = json.loads(text), json.loads(new_text)
    la, lb = leaves(a), leaves(b)
    bad = [x for x in la if la[x] != lb.get(x) and not (la[x] != la[x]) and not re.search(r"(^|\.)_?code$", x)]
    if set(la) != set(lb) or bad:
        raise SystemExit(f"{p}: more than code fields would change ({bad[:3]}); not written")
    if not dry:
        _write_text(p, new_text)
    return k


def cmd_plan():
    nb = new_base()
    print(f"stamps: E50 {OLD_E50} -> {nb['e50']}, E54 {OLD_E54} -> {nb['e54']}")
    for name in CHECKS:
        p = os.path.join(CHK, name + ".json")
        st = "not run"
        if os.path.isfile(p):
            r = load_any(p)
            st = ("equal" if r["equal"] else "DIFFERS") + ("" if r.get("new_base") == nb else " (made with other code: rerun)")
        print(f"check {name:13s} {st}")
    for fam, (checks, _, _) in FAMILIES.items():
        old, new, other = family_state(fam, nb)
        ok = all(check_ok(c, nb) for c in checks)
        print(f"family {fam:13s} {len(old):5d} old, {len(new):5d} new, {len(other):3d} other; checks {checks} "
              f"{'passed' if ok else 'NOT passed'}")
    for f, (fams, fields) in RESULTS.items():
        d = load_any(os.path.join(ROOT, f))
        print(f"{f}: {[(k, _get(d, k)) for k in fields]} after {fams}")


def _get(d, dotted):
    for k in dotted.split("."):
        d = d[k]
    return d


def cmd_stamp(dry):
    nb = new_base()
    import b117de_retry as D
    import b117h_conflict_trace as H
    done, held = [], []
    for fam, (checks, _, _) in FAMILIES.items():
        old, new, other = family_state(fam, nb)
        if other:
            raise SystemExit(f"{fam}: files with a stamp that is neither old nor new: {other[:3]}")
        if not all(check_ok(c, nb) for c in checks):
            if old:
                held.append(fam)
                print(f"{fam}: held, checks {[c for c in checks if not check_ok(c, nb)]} not passed ({len(old)} files keep "
                      "the old stamp)")
            continue
        k = sum(stamp_cache_file(p, nb, dry) for p in old)
        done.append(fam)
        print(f"{fam}: {len(old)} files, {k} stamps {'would be ' if dry else ''}rewritten ({len(new)} already new)")
    # the runners' own stamp functions must give what the stamped files now carry (their own digests unchanged)
    for fam, fn in (("e54_retry", D.code), ("b117h", H.code_fingerprint)):
        if fam in done and not dry:
            st = {stamp_of(load_any(p)) for p in family_files(fam)}
            if st != {fn()}:
                raise SystemExit(f"{fam}: stamped {st}, the runner now gives {fn()}: its own code changed; report")
    for f, (fams, fields) in RESULTS.items():
        p = os.path.join(ROOT, f)
        if not all(x in done or not family_state(x, nb)[0] for x in fams) or any(x in held for x in fams):
            print(f"{f}: held (families {[x for x in fams if x in held]})")
            continue
        text = _text(p)
        before = json.loads(text)
        new_text, changed = text, []
        for fld in fields:
            v = _get(before, fld)
            if v.startswith((nb["e50"], nb["e54"])):
                continue
            nv = restamped(v, nb)
            key = fld.split(".")[-1]
            pat = re.compile(r'("' + re.escape(key) + r'"\s*:\s*")' + re.escape(v) + r'(")')
            want = sum(1 for g in fields if g.split(".")[-1] == key and _get(before, g) == v)
            if len(pat.findall(new_text)) != want:
                raise SystemExit(f"{f}: \"{key}\": \"{v}\" occurs {len(pat.findall(new_text))} times, {want} allowed; "
                                 "not written")
            new_text = pat.sub(lambda m: m.group(1) + nv + m.group(2), new_text)
            changed.append(fld)
        if not changed:
            print(f"{f}: already stamped")
            continue
        ok, bad = only_code_changed(before, json.loads(new_text), set(fields))
        if not ok:
            raise SystemExit(f"{f}: more than the code fields would change ({bad}); not written")
        if not dry:
            _write_text(p, new_text)
            ok, bad = only_code_changed(before, load_any(p), set(fields))
            if not ok:
                _write_text(p, text)
                raise SystemExit(f"{f}: check after writing failed ({bad}); restored")
        print(f"{f}: {changed} {'would be ' if dry else ''}rewritten; every other leaf equal")
    print("held families:", held or "none")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["plan", "check", "stamp"])
    ap.add_argument("names", nargs="*")
    ap.add_argument("--max-seconds", type=float, default=500.0)
    ap.add_argument("--wait-seconds", type=float, default=240.0)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--reuse", action="store_true", help="check: compare again the last run's files, no rerun")
    ap.add_argument("--resume", action="store_true",
                    help="check: keep the stages already written by this same code (long cells: e50_m4, e50_m8)")
    ap.add_argument("--start-limit", type=float, default=None,
                    help="check: a staged runner starts no new stage after this many seconds (default: --max-seconds)")
    a = ap.parse_args()
    RESUME, START_LIMIT = a.resume, a.start_limit
    if a.cmd == "plan":
        cmd_plan()
    elif a.cmd == "check":
        faulthandler.dump_traceback_later(a.max_seconds + a.wait_seconds + 60.0, exit=True)
        cmd_check(list(CHECKS) if a.names in ([], ["all"]) else a.names, a.max_seconds, a.wait_seconds, a.reuse)
    else:
        cmd_stamp(a.dry_run)
