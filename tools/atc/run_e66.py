"""E66 (B-132, Phase 7): custody messages in LRIP, a replay. A description: no hypothesis and no verdict.
Definitions: paper/atc/PREREG7.md section 23, fixed on 6 December 2026 before any run.

    python tools/atc/run_e66.py run --seeds 1-30 [--max-seconds 500] [--min-free-gb 0.8] [--max-runs 1]
    python tools/atc/run_e66.py table                    # -> results/E66_custody.json

One engine run a seed, E54's (`run_e54.prepare(seed)`, unchanged and not edited): the E50 scenario at today's fleet,
July 2028. Nothing under lunarsim/ is changed and nothing inside E54's code stamp is edited. `NoteSim` is a subclass of
the engine's `Simulation` that only notes, for every job the engine starts, its vehicles, its items, its return load
and each vehicle's segments; it is put in place of `lunarsim.Simulation` while `prepare` runs and taken out again.

Two pins a seed, before any custody message of that seed is replayed; a failed pin stops the run:
  pin 1  the jobs, reservations and contact plans made with NoteSim, replayed with E54's own messages and E54's own
         random streams (`run_e54.run_seed`), give the cells stored in .cache/atc/e54/s<seed>.json, value for value;
  pin 2  every item delivered in the window has exactly one pick-up, before its delivery, at its origin, by the
         vehicle (or the two vehicles) that delivers it.

Hand-offs. Pick-up: the time the carrying vehicle has the item on board at the item's origin, read from the job's
segments (the start of the first segment that carries the load: the arrival at the origin plus the engine's loading
time, after any wait for an apron slot). Delivery: the engine's `t_delivered`. One message for each item at each
hand-off from each vehicle that carries it (two in a team lift). Hand-offs in the window are replayed.

Messages (sizes ours, section 23 item 2): CUSTODY_RECEIPT at a pick-up, 19 B payload + 84 B = 103 B; PROOF_OF_DELIVERY
at a delivery, 19 + 84 + 64 = 167 B. Lifetime 14 days; one hour as a labelled variant.

Replay: `lunarsim.atc.dtn.simulate`, unchanged, on E54's three transports and three losses. Site leg: vehicle to base.
Earth leg, two ways, over 61 days with lifetimes 14 and 30 days: an own bundle created when the message reaches the
base, or the next daily ledger bundle. Random streams of E66's own: site leg [seed, 132, loss %, transport]; the
one-hour variant restarts the same stream, so that only the lifetime differs; Earth leg [seed, 132, loss %,
transport, 10 + 2 x way + lifetime].
"""
from __future__ import annotations

import argparse
import ctypes
import glob
import hashlib
import inspect
import json
import math
import os
import re
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
for _p in (ROOT, os.path.join(ROOT, "experiments", "phase5"), HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import run_e54 as E4  # noqa: E402
from lunarsim import Simulation  # noqa: E402

CACHE = os.path.join(ROOT, ".cache", "atc", "e66")
OUT_JSON = os.path.join(ROOT, "results", "E66_custody.json")
E54_CACHE = os.path.join(ROOT, ".cache", "atc", "e54")

OVERHEAD_SIGNED_B = 84          # 6 B packet header + 8 B LRIP header + 6 B security header + 64 B signature (checked)
SIGNATURE_B = 64
PAYLOAD_BITS = 152              # section 23 item 2: 16 + 24 + 16 + 16 + 3 + 4 + 4 + 12 + 16 + 32 + 4 + 5
STOP_COMMON_BITS = 76           # a message a stop: task_id, from_id, place, kind, co_id, seq, spare, once
STOP_ITEM_BITS = 76             # and for each item: cargo_id, result, condition, mass, prev
BUNDLE_OVERHEAD_B = 48          # research note 03, section D
SIZE = {"receipt": PAYLOAD_BITS // 8 + OVERHEAD_SIGNED_B, "pod": PAYLOAD_BITS // 8 + OVERHEAD_SIGNED_B + SIGNATURE_B}
LIFE_S = 14 * 86400.0
LIFE_VARIANT_S = 3600.0
EARTH_LIVES = (("14d", 14 * 86400.0), ("30d", 30 * 86400.0))
EARTH_DAYS = 61
TRANSPORTS = (("drop_retry", "drop_retry", "A", 0), ("sf", "sf", "A", 1), ("sf_ll", "sf", "A_ll", 2))
LOSSES = tuple(E4.LOSSES)
NIGHT_REGISTERED_H = (4854.7, 4961.0)
B_BOOT = 20000
BOOT_SEED = 20261206
WATCHDOG_GB = 0.2


# ------------------------------------------------------------------------------------------------ machine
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


def peak_mb(field: str = "PeakWorkingSetSize") -> float:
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
        return round(getattr(c, field) / 1e6, 1)
    except Exception:
        return float("nan")


def room_gb() -> float:
    """Available memory plus what this process already holds: the figure the floor of a chunk is about. The floor is
    'the peak of a run + 250 MB, available before the chunk'; once the process has loaded its modules, or has run a
    seed and kept its memory, that part of the peak is no longer missing from the machine."""
    held = peak_mb("WorkingSetSize")
    return free_gb() + (held / 1e3 * 1e9 / 2 ** 30 if held == held else 0.0)


# ------------------------------------------------------------------------------------------------ the noting run
class NoteSim(Simulation):
    """`Simulation` that notes every started job. It changes nothing in the run: the road layer's `apply` is wrapped
    only to copy the segments it leaves (as run_e54.record does), and `_start_job` only reads after the engine's own."""

    made: list = []

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.e66_jobs: list = []
        self._e66_segs = None
        NoteSim.made.append(self)
        rl = self.roads
        if rl is not None:
            oa = rl.apply

            def apply(sim_, job, t_start, _oa=oa):
                w = _oa(sim_, job, t_start)
                self._e66_segs = {v.id: [list(s) for s in (sim_._last_segments.get(v.id) or [])] for v in job.vehicles}
                return w
            rl.apply = apply

    def _start_job(self, job):
        before = self.metrics.jobs
        t0 = self.t
        self._e66_segs = None
        super()._start_job(job)
        if self.metrics.jobs == before:
            return                                          # not started (no operator, refused by the engine)
        segs = self._e66_segs
        if segs is None:                                    # no road layer: the engine's plan
            segs = {v.id: [list(s) for s in (self._last_segments.get(v.id) or [])] for v in job.vehicles}

        def row(c):
            return {"id": int(c.id), "owner": c.owner, "kg": float(c.mass_kg), "origin": c.origin, "dest": c.dest,
                    "prio": int(c.priority), "t_del": None if c.t_delivered is None else float(c.t_delivered)}
        self.e66_jobs.append({"t": float(t0), "vehicles": [int(v.id) for v in job.vehicles],
                              "owners": [v.owner for v in job.vehicles], "route": list(job.route),
                              "items": [row(c) for c in job.items], "backhaul": [row(c) for c in job.backhaul],
                              "segs": {int(k): v for k, v in segs.items()}})


def prepare_noted(seed: int):
    """run_e54.prepare(seed) with NoteSim in place of lunarsim.Simulation; (E54's context, the noted run)."""
    import lunarsim
    keep = lunarsim.Simulation
    NoteSim.made = []
    lunarsim.Simulation = NoteSim
    try:
        ctx = E4.prepare(seed)
    finally:
        lunarsim.Simulation = keep
    if len(NoteSim.made) != 1:
        raise SystemExit(f"seed {seed}: {len(NoteSim.made)} engine runs were made inside prepare, expected 1")
    sim = NoteSim.made[0]
    NoteSim.made = []
    from lunarsim.engine import LUNAR_CYCLE_H
    nf = float(sim.sc.night_fraction)
    nights = []
    c = math.floor(ctx["t0h"] / LUNAR_CYCLE_H) - 1
    while nf > 0 and (c + 1.0 - nf) * LUNAR_CYCLE_H < ctx["t1h"]:
        a, b = (c + 1.0 - nf) * LUNAR_CYCLE_H, (c + 1.0) * LUNAR_CYCLE_H
        if b > ctx["t0h"]:
            nights.append([a, b])
        c += 1
    note = {"jobs": sim.e66_jobs, "nights": nights, "pads": list(ctx["rec"]["pads"]),
            "vehicle_owner": {int(v.id): v.owner for v in sim.vehicles}}
    return ctx, note


def _pick_times(segs):
    """(time the outbound load is on board, time the return load is on board or None) from one vehicle's segments:
    the start of the first segment that carries a load, and the start of the first one after the last unloaded
    segment that follows it."""
    first = next((i for i, s in enumerate(segs) if s[4] > 0), None)
    if first is None:
        return None, None, None, None
    last_zero = max((i for i, s in enumerate(segs) if not s[4] > 0), default=-1)
    back = None
    if last_zero > first:
        back = next((i for i in range(last_zero + 1, len(segs)) if segs[i][4] > 0), None)
    return (segs[first][2], segs[first][0],
            None if back is None else segs[back][2], None if back is None else segs[back][0])


def handoffs(note, t0h: float, t1h: float):
    """Every hand-off of the noted run: one row an item and a hand-off (pick-up or delivery), with the vehicles that
    carry it. Raises on what pin 2 forbids for items delivered in the window."""
    pads = set(note["pads"])
    rows, seen = [], {}
    for ji, j in enumerate(note["jobs"]):
        team = len(j["vehicles"]) > 1
        times = {vid: _pick_times(j["segs"].get(vid) or []) for vid in j["vehicles"]}
        for part, items in (("out", j["items"]), ("back", j["backhaul"])):
            for c in items:
                if c["id"] in seen:
                    raise SystemExit(f"pin 2: item {c['id']} is in two started jobs ({seen[c['id']]} and {ji})")
                seen[c["id"]] = ji
                tps, places = [], []
                for vid in j["vehicles"]:
                    t_out, p_out, t_back, p_back = times[vid]
                    tps.append(t_out if part == "out" else t_back)
                    places.append(p_out if part == "out" else p_back)
                in_win = c["t_del"] is not None and t0h <= c["t_del"] < t1h
                bad = (any(t is None for t in tps) or any(p != c["origin"] for p in places)
                       or c["t_del"] is None or any(t > c["t_del"] + 1e-9 for t in tps if t is not None))
                if bad and in_win:
                    raise SystemExit(f"pin 2: item {c['id']} (job {ji} at {j['t']:.3f} h, {part}): pick-up times {tps} "
                                     f"at {places}, origin {c['origin']}, delivered {c['t_del']}")
                differ = any(o != c["owner"] for o in j["owners"]) or len(set(j["owners"])) > 1
                base = {"job": ji, "item": c["id"], "owner": c["owner"], "kg": c["kg"], "prio": c["prio"],
                        "vehicles": list(j["vehicles"]), "team": team, "differ": bool(differ),
                        "team_differ": bool(team and len(set(j["owners"])) > 1), "bad": bool(bad)}
                if not any(t is None for t in tps):
                    rows.append(dict(base, kind="receipt", place=c["origin"],
                                     frm="lander" if c["origin"] in pads else "site", t=[float(t) for t in tps]))
                if c["t_del"] is not None:
                    rows.append(dict(base, kind="pod", place=c["dest"], frm="vehicle", t=[c["t_del"]] * len(j["vehicles"])))
    return rows


def pin1(seed: int, ctx) -> dict:
    """E54's own replay on the context made with NoteSim against E54's stored cells of the seed."""
    p = os.path.join(E54_CACHE, f"s{seed}.json")
    with open(p, encoding="utf-8") as f:
        ref = json.load(f)
    got = json.loads(json.dumps(E4.run_seed(seed, ctx)))
    skip = {"run_s", "rerun_commit"}

    def flat(d, pfx=""):
        out = {}
        if isinstance(d, dict):
            for k, v in d.items():
                if not (pfx == "" and k in skip):
                    out.update(flat(v, f"{pfx}/{k}"))
        elif isinstance(d, list):
            for i, v in enumerate(d):
                out.update(flat(v, f"{pfx}[{i}]"))
        else:
            out[pfx] = d
        return out
    a, b = flat(ref), flat(got)
    diff = [k for k in sorted(set(a) | set(b)) if a.get(k, "<absent>") != b.get(k, "<absent>")]
    if diff:
        raise SystemExit(f"pin 1: seed {seed}: {len(diff)} of {len(a)} stored values differ, first "
                         f"{[(k, a.get(k), b.get(k)) for k in diff[:5]]}")
    return {"values_compared": len(a), "equal": True, "e54_code": ref["code"]}


# ------------------------------------------------------------------------------------------------ the replay
def _q(x, q):
    return float(np.quantile(x, q)) if len(x) else None


def site_stats(t0, td, cens, t_end):
    """t0, td (nan = not at the base), cens: arrays over messages, seconds from the window's start."""
    n = len(t0)
    if n == 0:
        return {"n": 0}
    ok = ~np.isnan(td)
    d = td[ok] - t0[ok]
    full = np.where(ok, td - t0, t_end - t0)
    out = {"n": int(n), "delivered": int(ok.sum()), "lost": int((~ok & ~cens).sum()), "censored": int(cens.sum()),
           "share_60s": float((d <= 60.0).sum() / n), "share_600s": float((d <= 600.0).sum() / n),
           "share_1h": float((d <= 3600.0).sum() / n), "share_delivered": float(ok.sum() / n),
           "share_lost": float((~ok & ~cens).sum() / n), "share_censored": float(cens.sum() / n),
           "delay_mean_s": float(d.mean()) if len(d) else None, "delay_median_s": _q(d, 0.5),
           "delay_p95_s": _q(d, 0.95), "delay_max_s": float(d.max()) if len(d) else None,
           "delay_cens_mean_s": float(full.mean())}
    return out


def earth_stats(t0, te):
    n = len(t0)
    if n == 0:
        return {"n": 0}
    ok = ~np.isnan(te)
    d = te[ok] - t0[ok]
    return {"n": int(n), "arrived": int(ok.sum()), "share_arrived": float(ok.sum() / n),
            "share_1h": float((d <= 3600.0).sum() / n), "share_24h": float((d <= 86400.0).sum() / n),
            "share_14d": float((d <= 14 * 86400.0).sum() / n),
            "time_mean_s": float(d.mean()) if len(d) else None, "time_median_s": _q(d, 0.5), "time_p95_s": _q(d, 0.95)}


def pair_stats(own, led):
    """ledger minus own bundle, hand-off to Earth, for the messages that reach Earth both ways."""
    if len(own) == 0:
        return {"n": 0}
    both = ~np.isnan(own) & ~np.isnan(led)
    d = led[both] - own[both]
    return {"n": int(len(own)), "both": int(both.sum()), "own_only": int((~np.isnan(own) & np.isnan(led)).sum()),
            "ledger_only": int((np.isnan(own) & ~np.isnan(led)).sum()),
            "neither": int((np.isnan(own) & np.isnan(led)).sum()),
            "ledger_minus_own_mean_s": float(d.mean()) if len(d) else None,
            "ledger_minus_own_median_s": _q(d, 0.5),
            "share_own_sooner_by_1h": float((d >= 3600.0).sum() / len(d)) if len(d) else None}


def site_leg(ctx, M, seed, loss, tr, life_s):
    """One dtn.simulate of the custody messages from their vehicles to the base. M: the message rows."""
    from lunarsim.atc import dtn as DT
    _, proto, plan, ri = tr
    msgs = [DT.Msg(i, m["kind"], m["node"], DT.BASE, m["t0"], SIZE[m["kind"]], life_s) for i, m in enumerate(M)]
    rng = np.random.default_rng([seed, 132, int(loss * 100), ri])
    res = DT.simulate(ctx["plans"][plan], msgs, proto, loss, rng, ctx["tr"].dt_s)
    td = np.full(len(M), np.nan)
    cens = np.zeros(len(M), bool)
    for m in res:
        if m.t_done is not None:
            td[m.mid] = m.t_done
        cens[m.mid] = bool(m.censored)
    return td, cens


def earth_leg(eu61, M, td, seed, loss, tr, dt_s):
    """The Earth leg both ways and at both lifetimes: {(way, life): time at Earth (s from the window start, nan)}."""
    from lunarsim.atc import dtn as DT
    _, proto, plan, ri = tr
    A = np.zeros((len(eu61), 1, 1), bool)
    up = lambda k: bool(eu61[min(k, len(eu61) - 1)])
    at_base = np.nonzero(~np.isnan(td))[0]
    out = {}
    for li, (lname, life) in enumerate(EARTH_LIVES):
        msgs = [DT.Msg(int(i), "own", DT.BASE, -2, float(td[i]), SIZE[M[i]["kind"]], life) for i in at_base]
        res = DT.simulate(A, msgs, proto, loss, np.random.default_rng([seed, 132, int(loss * 100), ri, 10 + li]), dt_s,
                          earth_up=up)
        te = np.full(len(M), np.nan)
        for m in res:
            if m.t_done is not None:
                te[m.mid] = m.t_done
        out[("own", lname)] = te
        days = sorted({int(math.ceil(td[i] / 86400.0)) for i in at_base})
        msgs = [DT.Msg(d, "ledger", DT.BASE, -2, d * 86400.0, E4.LEDGER_BYTES, life) for d in days]
        res = DT.simulate(A, msgs, proto, loss, np.random.default_rng([seed, 132, int(loss * 100), ri, 12 + li]), dt_s,
                          earth_up=up)
        when = {m.mid: m.t_done for m in res}
        te = np.full(len(M), np.nan)
        for i in at_base:
            t = when.get(int(math.ceil(td[i] / 86400.0)))
            if t is not None:
                te[i] = t
        out[("ledger", lname)] = te
    return out


def unsettled(M, td, t_end):
    """Hours in the window during which someone holds an item and the base does not hold the message that says so:
    for each item the union of [hand-off, the base holds its message] over its hand-offs in the window (the first of
    a team's two messages counts; a message that never arrives counts to the window's end)."""
    per = {}
    for i, m in enumerate(M):
        key = (m["item"], m["kind"])
        end = t_end if np.isnan(td[i]) else float(td[i])
        a = per.get(key)
        per[key] = (m["t0"], end) if a is None else (min(a[0], m["t0"]), min(a[1], end))
    items = {}
    for (item, _), iv in per.items():
        items.setdefault(item, []).append(iv)
    tot = []
    for ivs in items.values():
        ivs.sort()
        s, (a, b) = 0.0, ivs[0]
        for c, d in ivs[1:]:
            if c > b:
                s += b - a
                a, b = c, d
            else:
                b = max(b, d)
        tot.append((s + b - a) / 3600.0)
    return {"items": len(tot), "sum_h": float(sum(tot)), "max_item_h": float(max(tot)) if tot else 0.0}


def stop_bytes(k: int, kind: str) -> int:
    """A message a stop with a list of k items (ours; only the bytes differ, the timing is the item message's)."""
    return int(math.ceil((STOP_COMMON_BITS + STOP_ITEM_BITS * k) / 8.0)) + OVERHEAD_SIGNED_B + \
        (SIGNATURE_B if kind == "pod" else 0)


def run_seed(seed: int) -> dict:
    t_wall = time.time()
    from lunarsim.atc.lrip import codec as C
    st = C.size_table()
    ov = {v["signed"] - v["payload"] for v in st.values() if "signed" in v and "payload" in v}
    if ov != {OVERHEAD_SIGNED_B}:
        raise SystemExit(f"the codec's overhead of a signed message is {sorted(ov)}, not {OVERHEAD_SIGNED_B} B")
    ctx, note = prepare_noted(seed)
    t0h, t1h, dt = ctx["t0h"], ctx["t1h"], ctx["tr"].dt_s
    t_end = (t1h - t0h) * 3600.0
    p1 = pin1(seed, ctx)                                                # pin 1, before any custody message
    H = handoffs(note, t0h, t1h)                                        # pin 2 raises inside
    inw = [h for h in H if t0h <= h["t"][0] < t1h and all(t0h <= t < t1h for t in h["t"])]
    items_in = {h["item"] for h in inw}
    kept = {id(h) for h in inw}
    left_out = sum(1 for h in H if h["item"] in items_in and id(h) not in kept)
    night = note["nights"]
    bo = (t0h + E4.BLACKOUT_DAYS[0] * 24.0, t0h + E4.BLACKOUT_DAYS[1] * 24.0)

    M = []
    for h in inw:
        for vid, t in zip(h["vehicles"], h["t"]):
            M.append({"kind": h["kind"], "item": h["item"], "job": h["job"], "vid": vid, "node": ctx["vid_col"][vid],
                      "t0": (t - t0h) * 3600.0, "place": h["place"], "frm": h["frm"],
                      "blackout": bool(bo[0] <= t < bo[1]), "night": bool(any(a <= t < b for a, b in night))})
    t0 = np.array([m["t0"] for m in M])
    is_pod = np.array([m["kind"] == "pod" for m in M], bool)
    in_bo = np.array([m["blackout"] for m in M], bool)
    in_night = np.array([m["night"] for m in M], bool)
    sets = {"all": np.ones(len(M), bool), "receipt": ~is_pod, "pod": is_pod}
    splits = {"blackout_in": in_bo, "blackout_out": ~in_bo, "night_in": in_night, "night_out": ~in_night}

    # counts
    jobs_w = sorted({h["job"] for h in inw})
    per_job = [len(note["jobs"][j]["items"]) + len(note["jobs"][j]["backhaul"]) for j in jobs_w]
    stops = {}
    for m in M:
        stops.setdefault((m["job"], m["vid"], m["kind"], m["place"]), 0)
        stops[(m["job"], m["vid"], m["kind"], m["place"])] += 1
    n_r, n_p = int((~is_pod).sum()), int(is_pod.sum())
    by_item = n_r * SIZE["receipt"] + n_p * SIZE["pod"]
    by_stop = sum(stop_bytes(k, key[2]) for key, k in stops.items())
    with open(os.path.join(E54_CACHE, f"s{seed}.json"), encoding="utf-8") as f:
        e54 = json.load(f)
    k0 = e54["cells"][0]["kinds"]
    task_b = k0["award"]["bytes"] + k0["grant"]["bytes"] + k0["task_state"]["bytes"]
    counts = {
        "handoffs": len(inw), "pickup_from_lander": sum(1 for h in inw if h["frm"] == "lander"),
        "pickup_at_site": sum(1 for h in inw if h["frm"] == "site"),
        "delivery": sum(1 for h in inw if h["kind"] == "pod"),
        "handoffs_outside_window_left_out": left_out, "items": len(items_in),
        "jobs": len(jobs_w), "items_per_job": float(np.mean(per_job)) if per_job else None,
        "team_lift_handoffs": sum(1 for h in inw if h["team"]),
        "team_jobs": sum(1 for j in jobs_w if len(note["jobs"][j]["vehicles"]) > 1),
        "share_parties_differ": float(np.mean([h["differ"] for h in inw])) if inw else None,
        "share_team_vehicles_differ": (float(np.mean([h["team_differ"] for h in inw if h["team"]]))
                                       if any(h["team"] for h in inw) else None),
        "messages": len(M), "messages_receipt": n_r, "messages_pod": n_p, "stop_messages": len(stops),
        "handoffs_in_blackout": sum(1 for h in inw if bo[0] <= h["t"][0] < bo[1]),
        "handoffs_at_night": sum(1 for h in inw if any(a <= h["t"][0] < b for a, b in night)),
        "pin2_flagged_outside_window": sum(1 for h in H if h["bad"] and h["kind"] == "pod")}
    load = {"bytes_item_messages": by_item, "bytes_item_messages_with_bundle_overhead": by_item + BUNDLE_OVERHEAD_B * len(M),
            "bytes_stop_messages": by_stop, "bytes_stop_messages_with_bundle_overhead": by_stop + BUNDLE_OVERHEAD_B * len(stops),
            "e54_task_message_bytes": task_b, "e54_ledger_bytes": k0["ledger_earth"]["bytes"],
            "item_over_e54_task": by_item / task_b, "item_over_e54_ledger": by_item / k0["ledger_earth"]["bytes"],
            "stop_over_e54_task": by_stop / task_b, "stop_over_e54_ledger": by_stop / k0["ledger_earth"]["bytes"],
            "item_kbps": by_item * 8.0 / t_end / 1000.0, "stop_kbps": by_stop * 8.0 / t_end / 1000.0}

    eu61 = E4.earth_up_fn(t0h, t0h + EARTH_DAYS * 24.0, dt)
    cells = []
    for loss in LOSSES:
        for tr in TRANSPORTS:
            td, cens = site_leg(ctx, M, seed, loss, tr, LIFE_S)
            td1, cens1 = site_leg(ctx, M, seed, loss, tr, LIFE_VARIANT_S)
            E = earth_leg(eu61, M, td, seed, loss, tr, dt)
            ref = next(c for c in e54["cells"] if c["protocol"] == tr[0] and c["loss"] == loss)["kinds"]
            cell = {"transport": tr[0], "loss": loss,
                    "site": {k: site_stats(t0[m], td[m], cens[m], t_end) for k, m in sets.items()},
                    "site_life_1h": {k: site_stats(t0[m], td1[m], cens1[m], t_end) for k, m in sets.items()},
                    "unsettled": unsettled(M, td, t_end),
                    "earth": {f"{way}_{ln}": earth_stats(t0, E[(way, ln)]) for way in ("own", "ledger")
                              for ln, _ in EARTH_LIVES},
                    "earth_pairs": {ln: pair_stats(E[("own", ln)] - t0, E[("ledger", ln)] - t0) for ln, _ in EARTH_LIVES},
                    "split": {}, "e54_same_cell": {
                        "task_state": {k: ref["task_state"][k] for k in ("n", "lost", "censored", "delay_mean_s", "delay_p95_s")},
                        "ledger_earth": {k: ref["ledger_earth"][k] for k in ("n", "lost", "censored", "delay_mean_s")}}}
            for sname, m in splits.items():
                cell["split"][sname] = {
                    "site": site_stats(t0[m], td[m], cens[m], t_end),
                    "site_pod": site_stats(t0[m & is_pod], td[m & is_pod], cens[m & is_pod], t_end),
                    "earth": {f"{way}_{ln}": earth_stats(t0[m], E[(way, ln)][m]) for way in ("own", "ledger")
                              for ln, _ in EARTH_LIVES},
                    "earth_pairs": {ln: pair_stats(E[("own", ln)][m] - t0[m], E[("ledger", ln)][m] - t0[m])
                                    for ln, _ in EARTH_LIVES}}
            cells.append(cell)
    return {"seed": seed, "code": code_stamp(), "window_h": [t0h, t1h], "nights_h": night, "blackout_h": list(bo),
            "pin1": p1, "pin2": {"items_delivered_in_window_checked": sum(1 for h in inw if h["kind"] == "pod"),
                                 "passed": True},
            "signed_overheads_in_codec": sorted(ov), "counts": counts, "load": load, "cells": cells,
            "earth_up_share_61d": float(eu61.mean()), "peak_mb": peak_mb(), "run_s": round(time.time() - t_wall, 1)}


PRODUCING = (NoteSim, prepare_noted, _pick_times, handoffs, pin1, site_stats, earth_stats, pair_stats, site_leg,
             earth_leg, unsettled, stop_bytes, run_seed)


def code_stamp() -> str:
    """E54's code fingerprint (the engine, the DTN model, the sizes, E54's producing functions) + this runner's
    producing code and constants, without docstrings or comments."""
    h = hashlib.sha256()
    for fn in PRODUCING:
        h.update(fn.__name__.encode() + E4._ast_digest(inspect.getsource(fn)).encode())
    h.update(repr((SIZE, LIFE_S, LIFE_VARIANT_S, EARTH_LIVES, EARTH_DAYS, TRANSPORTS, LOSSES, STOP_COMMON_BITS,
                   STOP_ITEM_BITS, BUNDLE_OVERHEAD_B)).encode())
    return E4.code_fingerprint() + "+" + h.hexdigest()[:12]


def cell_path(seed: int) -> str:
    return os.path.join(CACHE, f"s{seed}.json")


def cmd_run(seeds, max_s: float, min_free: float, wait_s: float = 0.0, max_runs: int = 0):
    t = time.time()
    code = code_stamp()
    sys.path.insert(0, HERE)
    from restamp_pr6 import watchdog
    wd = watchdog("run_e66", WATCHDOG_GB)
    per, ran = 90.0, 0
    for s in seeds:
        if os.path.isfile(cell_path(s)):
            with open(cell_path(s), encoding="utf-8") as f:
                if json.load(f).get("code") == code:
                    continue
        if max_runs and ran >= max_runs:
            break
        if time.time() - t + 1.3 * per > max_s:
            print(f"stopping before seed {s}: {time.time() - t:.0f} s used of {max_s:.0f}", flush=True)
            break
        g = room_gb()
        while g < min_free and time.time() - t < min(wait_s, max_s - 1.3 * per):
            time.sleep(5.0)
            g = room_gb()
        if g < min_free:
            print(f"stopping before seed {s}: {free_gb():.2f} GB available and {g - free_gb():.2f} GB held by this "
                  f"process, together under {min_free} GB", flush=True)
            break
        t1 = time.time()
        c = run_seed(s)
        os.makedirs(CACHE, exist_ok=True)
        with open(cell_path(s) + ".tmp", "w", encoding="utf-8") as f:
            json.dump(c, f, allow_nan=False)
        os.replace(cell_path(s) + ".tmp", cell_path(s))
        ran += 1
        per = max(per if ran > 1 else 0.0, time.time() - t1)
        sf = next(x for x in c["cells"] if x["transport"] == "sf" and x["loss"] == 0.25)
        print(f"seed {s}: {time.time() - t1:.0f} s, peak {c['peak_mb']} MB; pins passed ({c['pin1']['values_compared']} "
              f"values; {c['pin2']['items_delivered_in_window_checked']} deliveries); {c['counts']['handoffs']} hand-offs, "
              f"{c['counts']['messages']} messages; sf 0.25: proof of delivery at the base in "
              f"{sf['site']['pod'].get('delay_mean_s')} s (mean), E54 task state {sf['e54_same_cell']['task_state']['delay_mean_s']} s",
              flush=True)
    wd.set()
    done = 0
    for s in seeds:
        if os.path.isfile(cell_path(s)):
            with open(cell_path(s), encoding="utf-8") as f:
                done += json.load(f).get("code") == code
    print(f"cells with the current code: {done} of {len(seeds)}; peak {peak_mb()} MB; lowest available memory "
          f"{wd.low[0]:.2f} GB", flush=True)


# ------------------------------------------------------------------------------------------------ table
_IDX = {}


def _boot(x):
    """Mean over seeds with a 95 % percentile bootstrap interval over seeds (20,000 resamples, seed 20261206; the
    same resampled seeds for every number with the same count of seeds)."""
    x = np.asarray(x, float)
    n = len(x)
    if n == 0:
        return None
    if n not in _IDX:
        _IDX[n] = np.random.default_rng(BOOT_SEED).integers(0, n, (B_BOOT, n))
    m = x[_IDX[n]].mean(axis=1)
    return {"n": int(n), "mean": float(x.mean()), "ci": [float(np.quantile(m, 0.025)), float(np.quantile(m, 0.975))]}


def _agg(dicts):
    """The same nested dict from every seed -> for each numeric leaf the mean over the seeds that have it."""
    keys = []
    for d in dicts:
        for k in d:
            if k not in keys:
                keys.append(k)
    out = {}
    for k in keys:
        vals = [d[k] for d in dicts if k in d and d[k] is not None]
        if not vals:
            out[k] = None
        elif all(isinstance(v, dict) for v in vals):
            out[k] = _agg(vals)
        elif all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in vals):
            out[k] = _boot(vals)
        else:
            out[k] = vals[0] if all(v == vals[0] for v in vals) else None
    return out


def _get(d, path):
    for k in path:
        if not isinstance(d, dict) or d.get(k) is None:
            return None
        d = d[k]
    return d


def _paired(S, i, pa, pb):
    """Per seed, cell i: value at path pa minus value at path pb, over the seeds that have both."""
    x = []
    for s in S:
        a, b = _get(s["cells"][i], pa), _get(s["cells"][i], pb)
        if a is not None and b is not None:
            x.append(a - b)
    return _boot(x)


NOTE = (
    "E66, a description (PREREG7 section 23): no hypothesis, no verdict. Two custody messages, defined for this "
    "replay only and not added to the LRIP schema or codec: CUSTODY_RECEIPT at a pick-up (103 B, signed by the "
    "taking vehicle) and PROOF_OF_DELIVERY at a delivery (167 B, two signatures), one for each item from each "
    "vehicle that carries it, lifetime 14 days. They are replayed with lunarsim.atc.dtn.simulate on E54's recorded "
    "month (July 2028, the E50 scenario at today's fleet, 30 seeds), on E54's three transports and three losses: to "
    "the base (settled at the site) and on to Earth (settled for the owners), the Earth leg as an own bundle or with "
    "the next daily ledger. Every number is a mean over seeds with a 95 % bootstrap interval over seeds.")
LIMITS = [
    "A replay of messages over recorded runs: no vehicle and no payment waits for a message, so nothing here says "
    "what a late receipt would cost.",
    "Every chain has two links: the engine has no hand-off from one hauler to another on the way.",
    "The exchange between the two parties of a hand-off is taken as made on the spot and is not measured.",
    "The store-and-forward model has no priorities, so the class of the messages has no effect.",
    "No acknowledgement from the base to the vehicle is replayed: under drop and retry the vehicle does not know "
    "whether its message arrived.",
    "The delivery time is the engine's t_delivered, which for a job with several stops or a return load is a share "
    "of the job's duration, not the end of the unloading segment.",
    "A message that reaches the base starts a new bundle to Earth with its own lifetime (14 or 30 days from the "
    "base); the daily ledger marks run past the window's end so that a message of the last day has a ledger.",
    "The size of a message a stop (a list of items) is ours and is used for bytes only; its timing is the item "
    "message's.",
    "One month, one scenario, today's fleet: the limits of E54.",
]


def build():
    files = sorted(glob.glob(os.path.join(CACHE, "s*.json")), key=lambda p: int(re.search(r"s(\d+)\.json$", p).group(1)))
    S = [json.load(open(p, encoding="utf-8")) for p in files]
    code = code_stamp()
    bad = sorted({s["code"] for s in S} - {code})
    if bad or not S:
        raise SystemExit(f"cells made with other code ({bad}; current {code}) or no cells: run the seeds")
    with open(os.path.join(ROOT, "results", "E53_bitrate.json"), encoding="utf-8") as f:
        rover_kbps = json.load(f)["spread_auth_1hz_20"]["per_rover_kbps"]
    cells = []
    for i, c0 in enumerate(S[0]["cells"]):
        a = _agg([{k: v for k, v in s["cells"][i].items() if k not in ("transport", "loss")} for s in S])
        pod, ts = ("site", "pod", "delay_mean_s"), ("e54_same_cell", "task_state", "delay_mean_s")
        a["proof_of_delivery_against_e54_task_state"] = {
            "delay_mean_s_difference": _paired(S, i, pod, ts),
            "delay_mean_s_difference_life_1h": _paired(S, i, ("site_life_1h", "pod", "delay_mean_s"), ts),
            "note": "per seed: mean time of a proof of delivery to the base minus the mean delay of E54's TASK_STATE "
                    "in the same cell (stored); the second with the proof's lifetime at one hour, as TASK_STATE's"}
        cells.append(dict({"transport": c0["transport"], "loss": c0["loss"]}, **a))
    counts = _agg([s["counts"] for s in S])
    load = _agg([s["load"] for s in S])

    def cell(tr, loss):
        return next(c for c in cells if c["transport"] == tr and c["loss"] == loss)

    def ci_has_zero(b):
        return b is not None and b["ci"][0] <= 0.0 <= b["ci"][1]
    fa, fc = {}, {}
    for c in cells:
        key = f"{c['transport']}@{c['loss']}"
        d = c["proof_of_delivery_against_e54_task_state"]
        fa[key] = {"difference_s": d["delay_mean_s_difference"], "difference_life_1h_s": d["delay_mean_s_difference_life_1h"],
                   "same_within_interval": ci_has_zero(d["delay_mean_s_difference"]),
                   "same_within_interval_life_1h": ci_has_zero(d["delay_mean_s_difference_life_1h"])}
        out_ = _get(c, ("split", "blackout_out", "earth_pairs", "14d", "ledger_minus_own_median_s"))
        in_ = _get(c, ("split", "blackout_in", "earth_pairs", "14d", "ledger_minus_own_median_s"))
        fc[key] = {"ledger_minus_own_median_s_outside_blackout": out_, "ledger_minus_own_median_s_inside_blackout": in_,
                   "own_under_1h_sooner_outside": None if out_ is None else bool(out_["mean"] < 3600.0),
                   "neither_sooner_inside": None if in_ is None else bool(abs(in_["mean"]) < 60.0)}
    fd = {}
    for key in fa:
        c_holds = bool(fc[key]["own_under_1h_sooner_outside"] or fc[key]["neither_sooner_inside"])
        d1 = fa[key]["difference_s"]
        fd[key] = {"a_holds": bool(fa[key]["same_within_interval"]), "c_holds": c_holds,
                   "d_holds": bool(fa[key]["same_within_interval"] and c_holds),
                   "proof_of_delivery_sooner_than_task_state": bool(d1 is not None and d1["ci"][1] < 0.0)}
    forecast = {
        "a_nothing_sooner_at_the_site": fa,
        "b_share_of_handoffs_between_different_owners": counts["share_parties_differ"],
        "b_holds": bool(counts["share_parties_differ"]["ci"][1] < 0.5),
        "c_nothing_sooner_on_earth": fc,
        "d_by_cell": fd,
        "d_by_cell_note": "a_holds, c_holds and d_holds apply the registered reading below to each cell and add "
                          "nothing to it; b_holds says whether the two parties have the same owner in most "
                          "hand-offs (the interval of the share with different owners lies under one half). "
                          "proof_of_delivery_sooner_than_task_state was added after the runs were read: where (a) "
                          "does not hold it says in which direction (true only if the whole interval of the "
                          "difference lies under zero).",
        "reading": "(a) holds in a cell when the interval of the difference includes zero; (c) holds in a cell when "
                   "the own bundle is under one hour sooner than the ledger at the median outside the blackout, or "
                   "when inside the blackout neither is sooner (median difference under one 60 s step); (d) is (a) "
                   "and (c). Section 23 item 7; written before any run."}
    month_s = (S[0]["window_h"][1] - S[0]["window_h"][0]) * 3600.0
    doc = {
        "experiment": "E66 (B-132), Phase 7: custody messages in LRIP, a replay",
        "status": "a description; no hypothesis and no verdict (paper/atc/PREREG7.md section 23, fixed before any run)",
        "note": NOTE, "limits": LIMITS,
        "seeds": [s["seed"] for s in S], "window_h": S[0]["window_h"], "month_s": month_s,
        "blackout_h": S[0]["blackout_h"], "nights_h": S[0]["nights_h"], "night_registered_h": list(NIGHT_REGISTERED_H),
        "messages": {"CUSTODY_RECEIPT_bytes": SIZE["receipt"], "PROOF_OF_DELIVERY_bytes": SIZE["pod"],
                     "payload_bytes": PAYLOAD_BITS // 8, "signed_overhead_bytes": OVERHEAD_SIGNED_B,
                     "second_signature_bytes": SIGNATURE_B, "bundle_overhead_bytes": BUNDLE_OVERHEAD_B,
                     "with_bundle_overhead_bytes": [SIZE["receipt"] + BUNDLE_OVERHEAD_B, SIZE["pod"] + BUNDLE_OVERHEAD_B],
                     "stop_message_bits": {"common": STOP_COMMON_BITS, "per_item": STOP_ITEM_BITS},
                     "lifetime_s": LIFE_S, "lifetime_variant_s": LIFE_VARIANT_S,
                     "earth_lifetimes_s": {k: v for k, v in EARTH_LIVES}, "earth_leg_days": EARTH_DAYS},
        "pins": {"pin1_seeds_equal_to_e54_stored_cells": sum(1 for s in S if s["pin1"]["equal"]),
                 "pin1_values_compared_per_seed": sorted({s["pin1"]["values_compared"] for s in S}),
                 "pin2_seeds_passed": sum(1 for s in S if s["pin2"]["passed"]),
                 "pin2_deliveries_checked": sum(s["pin2"]["items_delivered_in_window_checked"] for s in S),
                 "note": "pin 1: E54's own messages and streams on the context made with the noting subclass equal "
                         "E54's stored cells, value for value; pin 2: every item delivered in the window has one "
                         "pick-up before its delivery, at its origin, by its delivering vehicle"},
        "counts": counts, "load": dict(load, rover_beacons_kbps_e53=rover_kbps,
                                       item_share_of_one_rover_beacons=None if load["item_kbps"] is None else
                                       load["item_kbps"]["mean"] / rover_kbps),
        "cells": cells, "forecast_item7": forecast,
        "earth_up_share_61d": float(np.mean([s["earth_up_share_61d"] for s in S])),
        "transports": [t[0] for t in TRANSPORTS], "losses": list(LOSSES),
        "bootstrap": {"resamples": B_BOOT, "seed": BOOT_SEED},
        "compute": {"seconds": float(sum(s["run_s"] for s in S)), "peak_mb": float(max(s["peak_mb"] for s in S))},
        "code": code, "e54_code": sorted({s["pin1"]["e54_code"] for s in S}), "made": time.strftime("%Y-%m-%d")}
    E4._write_json(OUT_JSON, doc)
    c = cell("sf", 0.25)
    print(f"written {OUT_JSON}: {len(S)} seeds; hand-offs a seed {counts['handoffs']['mean']:.1f}, different owners "
          f"{counts['share_parties_differ']['mean']:.3f}; sf 0.25: proof of delivery at the base "
          f"{c['site']['pod']['delay_mean_s']['mean']:.1f} s; bytes a month {load['bytes_item_messages']['mean']:.0f}")


def _seeds(s: str):
    out = []
    for part in s.split(","):
        lo, hi = (part.split("-") + [part])[:2]
        out += list(range(int(lo), int(hi) + 1))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "table"])
    ap.add_argument("--seeds", default="1-30")
    ap.add_argument("--max-seconds", type=float, default=500.0)
    ap.add_argument("--min-free-gb", type=float, default=0.8)
    ap.add_argument("--wait-seconds", type=float, default=0.0, help="wait this long (idle) for the free memory")
    ap.add_argument("--max-runs", type=int, default=0, help="stop after this many seeds (0 = no limit)")
    a = ap.parse_args(argv)
    import faulthandler
    faulthandler.dump_traceback_later(a.max_seconds + 60, exit=True)
    if a.cmd == "run":
        cmd_run(_seeds(a.seeds), a.max_seconds, a.min_free_gb, a.wait_seconds, a.max_runs)
    else:
        build()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
