"""B-123 (PR #6, step 3): the lost-link ladder driven in the engine, on E54's scenario.

E54 applied the lost-link return (research note 03 C7) to the contact plan of recorded runs: its 82 to 87 returns a
seed cost the fleet no time. Here the engine pays for them. Scenario: E50 at 1x (run_e50._scenario(1, t1): the three
equal operators at k = 2.806, roads "atc", C_AUCTION, loss 0.10, start year 2028), run to the end of the July 2028
window; three arms per seed, all with the same seed:
    plain          the opt-in absent. Must equal E50's cached perfect run of that seed (the default-unchanged check;
                   a difference stops the seed).
    unplanned      Scenario.p5["roads"]["lost_link"] = {"mode": "unplanned"}: the policy (LEAD, 4 Dec 2026).
    replay_retry   {"mode": "replay_retry"}: the sensitivity run that follows E54's rule, one authorised retry.
The rule, its assumptions and the counters are in lunarsim/atc/roads.py (module docstring, B-123).

    python tools/atc/b123_ll_engine.py run --seeds 1-30 --max-seconds 500     # resumable, one cache file per seed
    python tools/atc/b123_ll_engine.py table                                 # results/E54_lost_link_engine.json

Single process; a chunk stops itself at --max-seconds (faulthandler) and starts no seed it cannot finish; it refuses to
start with less than --min-free-gb of free memory. No existing results file is written.
"""
from __future__ import annotations

import argparse
import ctypes
import faulthandler
import glob
import hashlib
import json
import os
import re
import sys
import time
import warnings
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [ROOT, HERE, os.path.join(ROOT, "experiments", "phase5")]

import run_e50 as E5  # noqa: E402

CACHE = os.path.join(ROOT, ".cache", "atc", "b123_ll")
OUT_JSON = os.path.join(ROOT, "results", "E54_lost_link_engine.json")
E54_JSON = os.path.join(ROOT, "results", "E54_dtn.json")
ARMS = {"plain": None, "unplanned": {"mode": "unplanned"}, "replay_retry": {"mode": "replay_retry"}}
B = 20000                                # bootstrap resamples, as E54 (run_e54.B)


def free_gb() -> float:
    class MS(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong)] + \
                   [(n, ctypes.c_ulonglong) for n in ("ullTotalPhys", "ullAvailPhys", "ullTotalPageFile",
                                                      "ullAvailPageFile", "ullTotalVirtual", "ullAvailVirtual",
                                                      "ullAvailExtendedVirtual")]
    try:
        m = MS()
        m.dwLength = ctypes.sizeof(m)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        return m.ullAvailPhys / 2 ** 30
    except Exception:
        return float("nan")


def peak_mb() -> float:
    try:
        from ctypes import wintypes

        class PMC(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD)] + \
                       [(n, ctypes.c_size_t) for n in ("PeakWorkingSetSize", "WorkingSetSize", "QuotaPeakPagedPoolUsage",
                                                       "QuotaPagedPoolUsage", "QuotaPeakNonPagedPoolUsage",
                                                       "QuotaNonPagedPoolUsage", "PagefileUsage", "PeakPagefileUsage")]
        c = PMC()
        c.cb = ctypes.sizeof(c)
        h = ctypes.windll.kernel32.GetCurrentProcess
        h.restype = wintypes.HANDLE
        f = ctypes.windll.psapi.GetProcessMemoryInfo
        f.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD]
        f(h(), ctypes.byref(c), c.cb)
        return round(c.PeakWorkingSetSize / 1e6, 1)
    except Exception:
        return float("nan")


def code_stamp() -> str:
    """E50's code fingerprint (the engine, the road layer and E50's scenario builder) + what a cell comes from in
    this runner (run_arm and the arms)."""
    import inspect
    own = hashlib.sha256((inspect.getsource(run_arm) + repr(sorted(ARMS.items(), key=str))).encode()).hexdigest()[:12]
    return E5.code_fingerprint() + "+" + own


def run_arm(seed: int, ll, t0: float, t1: float) -> dict:
    """One engine run of E54's scenario; the window figures as run_e50.record defines them (deliveries with
    t0 <= t_delivered < t1), the whole-run figures and, with the opt-in, the returns."""
    from lunarsim import Simulation
    from lunarsim.atc import regimes as G
    sc = E5._scenario(1, t1)
    if ll is not None:
        sc = sc.with_(p5=dict(sc.p5, roads=dict(sc.p5["roads"], lost_link=dict(ll))))
    sim = Simulation(sc, G.mechanism(E5.DESIGN["regime"]), seed=seed, mech_kwargs=dict(E5.DESIGN["regime_kw"]))
    t = time.time()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        out = sim.run()
    ac = sim.all_cargo
    done = [c for c in ac if c.t_delivered is not None]
    dl = [c for c in done if t0 <= c.t_delivered < t1]
    d = np.array([c.t_delivered - c.t_ready for c in dl], float)
    u = np.array([c.t_delivered - c.t_ready for c in dl if c.priority == 1], float)
    da = np.array([c.t_delivered - c.t_ready for c in done], float)
    ua = np.array([c.t_delivered - c.t_ready for c in done if c.priority == 1], float)
    rl = sim.roads
    r = {"window": {"delay_mean_h": float(d.mean()) if len(d) else None, "delivered": int(len(d)),
                    "urgent_delay_mean_h": float(u.mean()) if len(u) else None, "urgent_delivered": int(len(u))},
         "run": {"urgent_wait_cens_h": float(out["atc_urgent_wait_mean_cens_h"]),
                 "delay_mean_h": float(da.mean()), "delivered": int(len(da)),
                 "urgent_delay_mean_h": float(ua.mean()) if len(ua) else None, "urgent_delivered": int(len(ua)),
                 "delivered_kg": float(out["delivered_kg"]), "jobs": int(out["jobs"]), "km_total": float(out["km_total"]),
                 "items": int(len(ac)), "not_delivered": int(len(ac) - len(done)),
                 "road_wait_h": float(out.get("road_wait_h", 0.0)), "rallies": float(out.get("atc_rallies", 0.0))},
         "run_s": round(time.time() - t, 1)}
    if ll is not None:
        lg = rl.ll_log
        inw = [e for e in lg if t0 <= e["t_decide"] < t1]
        ret = [c for c in ac if getattr(c, "ll_returns", 0) > 0]
        extra = [c.t_delivered - c.t_ready for c in ret if c.t_delivered is not None]
        r["window"].update({"returns": int(sum(e["returns"] for e in inw)), "aborted_jobs": len(inw),
                            "return_h": float(sum(e["return_h"] for e in inw)),
                            "aborted_job_h": float(sum(e["job_h"] for e in inw)),
                            "reauctioned_items": int(sum(e["items_returned"] for e in inw)),
                            "authorised_jobs": int(sum(1 for x in rl.ll_authorised_t if t0 <= x < t1))})
        r["run"].update({"returns": int(out["road_ll_returns"]), "aborted_jobs": int(out["road_ll_aborted_jobs"]),
                         "return_h": float(out["road_ll_return_h"]), "aborted_job_h": float(out["road_ll_aborted_job_h"]),
                         "reauctioned_items": int(out["road_ll_reauctioned_items"]),
                         "authorised_jobs": int(out["road_ll_authorised_jobs"]),
                         "delivered_before_abort": int(out["road_ll_delivered_before_abort"]),
                         "items_not_at_origin": int(out["road_ll_items_not_at_origin"]),
                         "unmatched_jobs": int(out["road_ll_unmatched_jobs"]),
                         "returned_items_not_delivered": int(sum(1 for c in ret if c.t_delivered is None)),
                         "returned_items_delay_mean_h": float(np.mean(extra)) if extra else None,
                         "max_returns_of_one_item": int(max((getattr(c, "ll_returns", 0) for c in ac), default=0)),
                         "held_at_end": len(sim._ll_held)})
        r["where"] = dict(Counter(f"{e['pad']}>{'+'.join(e['route'])}|{'+'.join(e['sites'])}" for e in lg))
        r["filed_h"] = [round(e["filed_h"], 4) for e in lg][:400]
    return r


def cell_path(seed: int) -> str:
    return os.path.join(CACHE, f"s{seed}.json")


def run_seed(seed: int) -> dict:
    month, t0, t1, _ = E5._window()
    code = code_stamp()
    cell = {"seed": seed, "code": code, "window": [t0, t1], "month": month, "arms": {}}
    for name, ll in ARMS.items():
        cell["arms"][name] = run_arm(seed, ll, t0, t1)
        if name == "plain":                                   # the default-unchanged check against E50's stored cell
            pe = os.path.join(ROOT, ".cache", "atc", "e50", f"m1_s{seed}.pkl.gz")
            ref = E5._load(pe)["perfect"] if os.path.isfile(pe) else None
            w = cell["arms"]["plain"]["window"]
            if ref is not None:
                same = (w["delay_mean_h"] == ref["delay_mean_h"] and w["delivered"] == ref["delivered"]
                        and w["urgent_delivered"] == ref["urgent_delivered"]
                        and (w["urgent_delay_mean_h"] == ref["urgent_delay_mean_h"] or
                             (w["urgent_delay_mean_h"] is None and ref["urgent_delay_mean_h"] != ref["urgent_delay_mean_h"])))
                if not same:
                    raise SystemExit(f"seed {seed}: the plain run differs from E50's cached perfect run: {w} vs {ref}")
            cell["plain_equals_e50_cache"] = None if ref is None else True
    cell["peak_mb"] = peak_mb()
    os.makedirs(CACHE, exist_ok=True)
    with open(cell_path(seed) + ".tmp", "w", encoding="utf-8") as f:
        json.dump(cell, f, allow_nan=False)
    os.replace(cell_path(seed) + ".tmp", cell_path(seed))
    return cell


def cmd_run(seeds, max_s: float, min_free: float, wait_s: float = 0.0):
    t = time.time()
    code = code_stamp()
    per = 60.0
    from restamp_pr6 import watchdog            # B-123, 6 Dec 2026: ends the process under 0.2 GB of available memory
    wd = watchdog("b123_ll_engine", 0.2)
    for s in seeds:
        if os.path.isfile(cell_path(s)):
            with open(cell_path(s), encoding="utf-8") as f:
                if json.load(f).get("code") == code:
                    continue
        if time.time() - t + 1.5 * per > max_s:
            print(f"stopping before seed {s}: {time.time() - t:.0f} s used of {max_s:.0f}")
            break
        g = free_gb()
        while g < min_free and time.time() - t < min(wait_s, max_s - 1.5 * per):     # wait for memory, idle
            time.sleep(5.0)
            g = free_gb()
        if g < min_free:
            print(f"stopping before seed {s}: {g:.2f} GB free, under {min_free} GB")
            break
        t1 = time.time()
        c = run_seed(s)
        per = max(per, time.time() - t1)
        a = c["arms"]
        print(f"seed {s}: {time.time() - t1:.0f} s, peak {c['peak_mb']} MB, E50 check {c['plain_equals_e50_cache']}; "
              f"delay plain {a['plain']['window']['delay_mean_h']:.2f} unplanned {a['unplanned']['window']['delay_mean_h']:.2f} "
              f"replay_retry {a['replay_retry']['window']['delay_mean_h']:.2f} h; returns in the window "
              f"{a['unplanned']['window']['returns']} / {a['replay_retry']['window']['returns']}", flush=True)
    wd.set()
    done = [s for s in seeds if os.path.isfile(cell_path(s))]
    cur = 0
    for s in done:
        with open(cell_path(s), encoding="utf-8") as f:
            cur += json.load(f).get("code") == code
    print(f"cells present: {len(done)} of {len(seeds)}, {cur} with the current code; peak {peak_mb()} MB; "
          f"lowest available memory {wd.low[0]:.2f} GB")


# ------------------------------------------------------------------------------------------------ table
def _boot(x, seed=0):
    x = np.asarray(x, float)
    rng = np.random.default_rng(seed)
    m = x[rng.integers(0, len(x), (B, len(x)))].mean(axis=1)
    return {"n": int(len(x)), "mean": float(x.mean()), "ci": [float(np.quantile(m, 0.025)), float(np.quantile(m, 0.975))]}


def _paired(S, arm, scope, key):
    """Mean of the arm, mean of the plain arm, and the paired difference (arm - plain, same seed) with its 95 %
    bootstrap interval, over the seeds where both values exist."""
    pairs = [(s["arms"][arm][scope].get(key), s["arms"]["plain"][scope].get(key)) for s in S]
    pairs = [(a, b) for a, b in pairs if a is not None and b is not None]
    if not pairs:
        return None
    a, b = np.array([p[0] for p in pairs], float), np.array([p[1] for p in pairs], float)
    return {"n_seeds": len(pairs), "mean": float(a.mean()), "plain_mean": float(b.mean()), "diff": _boot(a - b)}


def _own(S, arm, scope, key):
    """A count or a time that is zero by construction without the option: mean a seed and its 95 % interval."""
    return _boot([s["arms"][arm][scope][key] for s in S])


DEFS = {
    "scope window": "July 2028 (the E50 / E54 window, hours 4368 to 5112 of the run): deliveries with t0 <= "
                    "t_delivered < t1, returns whose decision falls in it. Directly beside E54's returns a seed.",
    "scope run": "the whole run, hour 0 to 5112 (213 days): seven times the window's data, same simulation.",
    "delay_mean_h": "mean of t_delivered - t_ready over the delivered items of the scope, h (run_e50.record). A "
                    "returned item keeps its first t_ready, so its delay includes the return and the second attempt.",
    "urgent_delay_mean_h": "the same over priority-1 items; the window holds 3 to 5 of them a seed, so its interval "
                           "is wide; seeds without an urgent delivery in either arm are left out (n_seeds).",
    "urgent_wait_cens_h": "the engine's urgent wait (atc_urgent_wait_mean_cens_h, lunarsim/atc/regimes.py summary): "
                          "mean wait of priority-1 items over the whole run, undelivered ones counted to the horizon.",
    "delivered": "delivered items in the scope.",
    "returns": "vehicles turned back by the ladder (a team counts each vehicle); road_ll_returns.",
    "return_h": "vehicle-hours from the decision to turn back until the vehicle is free at its return site "
                "(road_ll_return_h): the hours lost to returns, narrow reading.",
    "aborted_job_h": "vehicle-hours of the cut jobs from commit to free (road_ll_aborted_job_h): the hours lost to "
                     "returns, wide reading (the outbound drive of a cut job delivered nothing either).",
    "reauctioned_items": "items of cut jobs put back in the pool at the lease (road_ll_reauctioned_items).",
    "authorised_jobs": "replay_retry only: jobs that crossed a gap longer than T_hold on their one authorised retry.",
    "diff": "arm minus plain, same seed; mean over seeds and the 2.5 % and 97.5 % quantiles of the mean of 20000 "
            "bootstrap resamples of the seeds (numpy default_rng(0)), as E54.",
}

NOTE = (
    "B-123 (PR #6). E54 applied the lost-link return to the contact plan of recorded runs, so its returns cost the "
    "fleet nothing. Here the engine pays: the vehicle holds T_hold = 600 s, retraces at half speed, the job is cut, "
    "its undelivered items go back to the pool at the 1 h lease and the vehicle is free at its return site "
    "(lunarsim/atc/roads.py RoadLayer.lost_link, lunarsim/engine.py Simulation._abort_job; opt-in "
    "Scenario.p5['roads']['lost_link'], off by default: every other run is unchanged, and the plain arm here equals "
    "E50's cached run seed by seed). Two readings of the rule (LEAD, 4 Dec 2026). 'unplanned' is the policy: only a "
    "loss the vehicle did not file triggers the return (it is still unheard T_hold after its filed exit from the "
    "gap). 'replay_retry' is the sensitivity run that follows E54's rule (every isolation longer than T_hold), with "
    "one authorised retry: an item returned once is not interrupted again, or a route whose gap is longer than T_hold "
    "could never be served. The third reading (every isolation, no retry) is not built: it does not terminate. "
    "Link state in the engine: direct view of the BASE mast from the vehicle's route sample at its antenna height, "
    "planned at commit; relays through other vehicles are not counted, because their later positions are not known "
    "at commit. E54's contact plan did count them, so per job the engine sees at least as much isolation as E54; the "
    "cost of 'replay_retry' is therefore an upper bound on the cost of E54's rule, not an equal match. Its count of "
    "returns is nevertheless lower than E54's, because a cut job does not go on to its later gaps and the retry is "
    "not counted as a return (authorised_jobs). ASSUMED / approximations, all stated in roads.py: a returning vehicle "
    "drives on from its last linked route sample to the origin site of that leg (time and km added) and is free "
    "there; an item on board is then waiting at its origin again (exact when the return site is its origin; counted "
    "in items_not_at_origin otherwise); an isolation under way at commit counts from the commit; hoppers are exempt; "
    "the return makes no reservation and the cut job's reservations stay until they run out; empty repositioning "
    "drives are outside the road layer and the ladder. LIMIT of the 'unplanned' arm: in this engine the only holds "
    "that are placed on a route are the road layer's waits (reservation conflicts, apron slots, crew zones, fix "
    "stops), and they are taken at the origin site of a leg; breakdowns (MTTR), charging, the daily km budget and the "
    "night are added to a job's duration without a place. So an unplanned loss can arise only from a road wait at a "
    "site out of the mast's view, which is rare; the near-zero count is a property of this model as much as of the "
    "policy, and a located breakdown model would raise it.")


def cmd_table():
    files = sorted(glob.glob(os.path.join(CACHE, "s*.json")), key=lambda p: int(re.search(r"s(\d+)\.json$", p).group(1)))
    S = [json.load(open(p, encoding="utf-8")) for p in files]
    code = code_stamp()
    bad = sorted({s["code"] for s in S} - {code})
    if bad:
        raise SystemExit(f"cells made with other code ({bad}; current {code}): rerun the seeds")
    seeds = [s["seed"] for s in S]
    if seeds != list(range(1, 31)):
        raise SystemExit(f"need seeds 1-30, have {seeds}")
    if not all(s.get("plain_equals_e50_cache") is True for s in S):
        raise SystemExit("a seed was not checked against E50's cached run")
    out = {"experiment": "E54 lost-link return, driven in the engine (B-123, PR #6)", "note": NOTE,
           "definitions": DEFS, "seeds": seeds, "window_h": S[0]["window"], "month": S[0]["month"],
           "scenario": "run_e50._scenario(1, t1): three equal operators, k = 2.806, roads atc (single_share 0.15, "
                       "bay 1 km), dispatch fixed point; C_AUCTION, loss 0.10, start year 2028; E54's scenario",
           "parameters": {"t_hold_s": 600.0, "return_speed_factor": 0.5, "lease_h": 1.0,
                          "source": "lunarsim/atc/dtn.py DEFAULTS (research note 03 C7), as E54"},
           "plain_arm_equals_e50_cache_all_seeds": True, "arms": {}}
    for arm in ("unplanned", "replay_retry"):
        a = {"lost_link": ARMS[arm]}
        for scope, keys in (("window", ("delay_mean_h", "urgent_delay_mean_h", "delivered", "urgent_delivered")),
                            ("run", ("delay_mean_h", "urgent_wait_cens_h", "urgent_delay_mean_h", "delivered",
                                     "delivered_kg", "not_delivered", "jobs", "km_total", "road_wait_h", "rallies"))):
            a[scope] = {k: _paired(S, arm, scope, k) for k in keys}
            for k in ("returns", "aborted_jobs", "return_h", "aborted_job_h", "reauctioned_items", "authorised_jobs"):
                a[scope][k] = _own(S, arm, scope, k)
        for k in ("delivered_before_abort", "items_not_at_origin", "unmatched_jobs", "returned_items_not_delivered",
                  "held_at_end"):
            a["run"][k] = _own(S, arm, "run", k)
        a["run"]["max_returns_of_one_item"] = int(max(s["arms"][arm]["run"]["max_returns_of_one_item"] for s in S))
        rd = [s["arms"][arm]["run"]["returned_items_delay_mean_h"] for s in S]
        rd = [x for x in rd if x is not None]
        a["run"]["returned_items_delay_mean_h"] = _boot(rd) if len(rd) > 1 else (
            {"n": len(rd), "mean": rd[0] if rd else None, "ci": None})
        w = Counter()
        for s in S:
            w.update(s["arms"][arm]["where"])
        tot = sum(w.values())
        a["where"] = {"definition": "cut jobs over the whole run, all seeds: origin pad > route | return site(s)",
                      "total": tot, "top": [{"job": k, "n": n, "share": round(n / tot, 4)} for k, n in w.most_common(8)]}
        a["returns_per_seed_window"] = [s["arms"][arm]["window"]["returns"] for s in S]
        out["arms"][arm] = a
    if os.path.isfile(E54_JSON):
        e = json.load(open(E54_JSON, encoding="utf-8"))
        out["e54_replay"] = {"returns_per_seed": e["lost_link_returns_per_seed"],
                             "returns_per_seed_pre_review": e["lost_link_pre_review"]["returns_per_seed"],
                             "source": "results/E54_dtn.json (the rule applied to the contact plan, window only; no "
                                       "engine time)", "e54_code": e.get("code")}
    out["compute"] = {"run_s_total": round(sum(a["run_s"] for s in S for a in s["arms"].values()), 1),
                      "peak_mb": max(s["peak_mb"] for s in S)}
    out["code"] = code
    out["made"] = time.strftime("%Y-%m-%d")
    text = json.dumps(out, indent=1, allow_nan=False) + "\n"
    with open(OUT_JSON + ".tmp", "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(OUT_JSON + ".tmp", OUT_JSON)
    for arm in ("unplanned", "replay_retry"):
        a = out["arms"][arm]
        f = lambda x: "n/a" if x is None else f"{x['diff']['mean']:+.3f} [{x['diff']['ci'][0]:+.3f}, {x['diff']['ci'][1]:+.3f}]"
        g = lambda x: f"{x['mean']:.2f} [{x['ci'][0]:.2f}, {x['ci'][1]:.2f}]"
        print(f"{arm}: window delay {f(a['window']['delay_mean_h'])} h, urgent {f(a['window']['urgent_delay_mean_h'])} h, "
              f"delivered {f(a['window']['delivered'])}; returns {g(a['window']['returns'])}, return h "
              f"{g(a['window']['return_h'])}, cut-job h {g(a['window']['aborted_job_h'])} | run: urgent wait "
              f"{f(a['run']['urgent_wait_cens_h'])} h, delay {f(a['run']['delay_mean_h'])} h, returns {g(a['run']['returns'])}")
    print("wrote", os.path.relpath(OUT_JSON, ROOT))


def _seeds(s: str):
    out = []
    for part in s.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b or a) + 1))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "table"])
    ap.add_argument("--seeds", default="1-30")
    ap.add_argument("--max-seconds", type=float, default=500.0)
    ap.add_argument("--min-free-gb", type=float, default=0.8)
    ap.add_argument("--wait-seconds", type=float, default=0.0, help="wait this long (idle) for the free memory")
    a = ap.parse_args()
    if a.cmd == "run":
        faulthandler.dump_traceback_later(a.max_seconds + 30.0, exit=True)
        cmd_run(_seeds(a.seeds), a.max_seconds, a.min_free_gb, a.wait_seconds)
    else:
        cmd_table()
