"""B-128: E63 (six dispatch rules on the Moon Base pack; H20) and E64 (fleet size x payload class x phase; H21).

    python tools/moonbase/run_e63.py list  --exp E63|E64
    python tools/moonbase/run_e63.py time  [--exp E63|E64]          one seed of a spread of cells: seconds, peak MB
    python tools/moonbase/run_e63.py run   --exp E63|E64 [--cells 0-5] [--seeds 1-30] [--max-seconds 500]
    python tools/moonbase/run_e63.py table --exp E63|E64            results/E63_moon_base.json, E64_fleet_sizing.json
    python tools/moonbase/run_e63.py run|table --exp E63b           results/E63b_marketplace_ablations.json

Registered in paper/atc/PREREG7.md sections 3, 4, 10 and 13. Conventions of experiments/phase5/run_phase5.py: a cell
is replicated over seeds 1 to 30 with common random numbers (the same seed gives the same landings, manifests and
masses under every rule and fleet), rows go to results/<exp>_runs.csv at once, keyed by cell and seed, so a chunk can
stop anywhere and the next resumes; one process; --max-seconds stops the process (faulthandler) if a run hangs.

E63  pack {MB-1, MB-2, MB-3} x rule {inhouse, random, pooled_greedy, batched, marketplace, bound}.
     The rules are plain engine mechanisms with perfect information (no radio, no message loss): the question is
     the allocation rule under NASA's numbers. inhouse: each owner's vehicles carry that owner's cargo
     (dispatch.inhouse). random: a free vehicle takes a waiting item it can carry, uniformly at random (Baima et al.
     2024's baseline; tools/moonbase/rules.py). pooled_greedy, batched (dispatch.central_assign, one assignment
     problem per decision), marketplace: lunarsim/dispatch.py as they are. The four simple rules also get team
     lifts for items no single vehicle can carry (rules.with_teams; inhouse: pairs of the item's own owner), since
     the marketplace has them. bound: the marketplace on twelve vehicles of the pack's largest hauler, no other
     duties, no faults, one operator a vehicle (the "unconstrained fleet" of E1, experiments/run_all.py).
     Described beside them, not tested (PREREG7 section 14): the radio-layer pair of the earlier papers on the same
     packs, with the settings of E40 (experiments/phase5/run_phase5.py): A_MOON (each owner alone, decided on the
     Moon over its own mesh, own-owner pairs) and C_AUCTION (the robots' auction over the mesh, message loss 0.10);
     start year 2028 + seed mod 4. Rules "radio_A_MOON" and "radio_C_AUCTION".
E63b A description made after E63's results (PREREG7 section 15.2); it decides nothing. The marketplace with one
     of its parts switched off (lunarsim/dispatch.py: no bundling, no backhaul, no night rule, no priority weights,
     no consolidation, no anticipation) on the three packs and the same 30 seeds, paired against the full
     marketplace and against random allocation of E63. "No team lifts" is left out: without pairs the modules of
     MB-3 are set aside, which is another cargo, not another rule. Its rows also record the item masses of each
     run (the last item of a landing takes what is left of the lander's load).
E64  pack x payload {800, 1500, 2000, 3000, 4000 kg} x fleet size {1..8}: n vehicles of the pack's hauler (MB-1:
     the LTV as the pack has it, driven from Earth at 6 km a day; MB-2, MB-3: the logistics rover) with the
     payload set by Scenario.p5 class_overrides, owners in turn (A, B, C, A, ...), the marketplace rule.

Outcomes (computed here from the run's cargo records; H = the horizon, one year):
  urgent_delay_cens_h   mean over urgent items (priority 1, ready before H, not lost in a failed landing) of
                        delivered - ready, an item not delivered by H counted as H - ready (a lower bound for it).
                        This is "mean delay of urgent cargo" (the definition of the earlier family,
                        lunarsim/atc/regimes.py atc_urgent_wait_mean_cens_h). urgent_delay_h is the same over
                        delivered items only.
  urgent_within24       share of those urgent items delivered within 24 h of being ready.
  cost_per_kg_usd       the engine's cost per kilogram moved (fleet and operators over delivered kilograms).
  backlog_kg_days       integral over the year of the mass standing ready at the landers and not yet picked up
                        (items that start at a pad; items set aside as unliftable are counted apart), in kg days.
  backlog_slope_kg_day  least-squares slope of that mass, sampled once a day, over the last nine months.
  set_aside_kg          mass no vehicle or pair of the fleet can lift: the Phase 5 block's heavy-lift list (an item
                        heavier than the largest pair of the fleet is put on it at landing and is not cargo for the
                        run) plus the engine's stranded items. set_aside_share is that mass over all landed cargo
                        that was not lost. These items are in no delay and no backlog, so a fleet too light for
                        the cargo can look idle: read every delay and backlog beside set_aside_share.
  backlog_all_*         the same backlog with the set-aside items counted as mass that never clears, from the hour
                        each was ready to the end of the year (PREREG7 section 14 item 7: H21's second reading). A
                        set-aside item of a failed landing cannot be told from the others and is counted too.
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

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (ROOT, HERE, os.path.join(ROOT, "tools", "atc")):
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import build_pack as B  # noqa: E402
import rules as R  # noqa: E402

RESULTS = os.path.join(ROOT, "results")
SEEDS = tuple(range(1, 31))
PACKS = {"MB-1": 1, "MB-2": 2, "MB-3": 3}
RULE_ORDER = ("inhouse", "random", "pooled_greedy", "batched", "marketplace", "bound")
RADIO = {"radio_A_MOON": ("A_MOON", {"own_teams": True, "team_lift": True}),          # E40's settings
         "radio_C_AUCTION": ("C_AUCTION", {"loss": 0.10})}
ABLATIONS = ("no_bundling", "no_backhaul", "no_night", "no_priority", "no_consolidate", "no_anticipate")
PAYLOADS = (800, 1500, 2000, 3000, 4000)
SIZES = tuple(range(1, 9))
BOUND_N = 12
N_BOOT = 20000
BOOT_SEED = 20261205
OWNERS = ("A", "B", "C")
PRIOR = ("Batcheldor and Mantovani 2023; Anderson, Saxena and Metzger 2026; NASA's LUNEXT and the Lunar Innovation "
         "Park papers; the 2022 policy analysis (NTRS 20220015973). The random-allocation baseline is that of Baima "
         "et al. 2024.")


def hauler(phase: int) -> str:
    return "MB_LTV" if phase == 1 else "MB_LOGI"


def scenario(cell: Dict[str, Any]):
    sc, _ = B.build(PACKS[cell["pack"]])
    ph = PACKS[cell["pack"]]
    aut = sc.fleet[0][2]
    if cell["exp"] in ("E63", "E63b"):
        if cell["rule"] == "bound":
            n = BOUND_N
            sc = sc.with_(fleet=[[OWNERS[0], hauler(ph), aut, "A"]] * n, n_operators=n, other_duty_share=0.0,
                          failures=False)
        return sc
    n = int(cell["n"])
    own = [o for o in OWNERS if o in set(sc.cargo_owners)]
    fleet = [[own[i % len(own)], hauler(ph), aut, "A"] for i in range(n)]
    p5 = dict(sc.p5, class_overrides={hauler(ph): {"capacity_kg": float(cell["payload_kg"])}})
    return sc.with_(fleet=fleet, n_operators=max(sc.n_operators, n), p5=p5)


def cells(exp: str) -> List[Dict[str, Any]]:
    out = []
    if exp == "E63":
        for pack in PACKS:
            for rule in RULE_ORDER:
                out.append({"exp": exp, "pack": pack, "rule": rule, "key": f"{pack};rule={rule}"})
        for pack in PACKS:                              # the description cells come last: cells 0-17 are the test
            for rule in RADIO:
                out.append({"exp": exp, "pack": pack, "rule": rule, "key": f"{pack};rule={rule}"})
    elif exp == "E63b":
        for pack in PACKS:
            for ab in ABLATIONS:
                out.append({"exp": exp, "pack": pack, "rule": f"marketplace_{ab}", "key": f"{pack};rule=marketplace_{ab}"})
    elif exp == "E64":
        for pack in PACKS:
            for kg in PAYLOADS:
                for n in SIZES:
                    out.append({"exp": exp, "pack": pack, "rule": "marketplace", "payload_kg": kg, "n": n,
                                "key": f"{pack};payload={kg};n={n}"})
    else:
        raise SystemExit("--exp is E63, E63b or E64")
    return out


def _aside(sim) -> list:
    """Items no vehicle or pair of the fleet can lift: the p5 heavy-lift list and the engine's stranded items."""
    return [c for c in sim.all_cargo if c.stranded] + list(getattr(getattr(sim, "p5", None), "heavy", None) or [])


def backlog_series(sim, days: np.ndarray, with_aside: bool = False) -> np.ndarray:
    """Mass (kg) ready at a pad and not yet picked up at each time of `days` (in days); set-aside and lost items out,
    or, with_aside, the set-aside items in as mass that never clears."""
    pads = set(sim.world.pads)
    H = float(sim.sc.horizon_h)
    t = days * 24.0
    out = np.zeros(len(t))
    for c in sim.all_cargo:
        if c.origin not in pads or c.stranded or getattr(c, "lost", False) or c.t_ready >= H:
            continue
        end = H + 1.0 if c.t_picked is None else c.t_picked
        out += c.mass_kg * ((t >= c.t_ready) & (t < end))
    if with_aside:
        for c in _aside(sim):
            if c.t_ready < H:
                out += c.mass_kg * (t >= c.t_ready)
    return out


def outcomes(sim, s: Dict[str, Any]) -> Dict[str, Any]:
    H = float(sim.sc.horizon_h)
    urg = [c for c in sim.all_cargo if c.priority == 1 and c.t_ready < H and not getattr(c, "lost", False)
           and not c.stranded]
    waits = np.array([c.t_delivered - c.t_ready for c in urg if c.t_delivered is not None])
    cens = np.array([(c.t_delivered - c.t_ready) if c.t_delivered is not None else H - c.t_ready for c in urg])
    days = np.arange(0.0, H / 24.0 + 1e-9, 1.0)
    b = backlog_series(sim, days)
    late = days >= (H / 24.0) * 0.25
    slope = float(np.polyfit(days[late], b[late], 1)[0]) if late.sum() > 2 else float("nan")
    b2 = backlog_series(sim, days, with_aside=True)
    slope2 = float(np.polyfit(days[late], b2[late], 1)[0]) if late.sum() > 2 else float("nan")
    pads = set(sim.world.pads)
    kgd = 0.0
    for c in sim.all_cargo:
        if c.origin in pads and not c.stranded and not getattr(c, "lost", False) and c.t_ready < H:
            kgd += c.mass_kg * ((H if c.t_picked is None else min(c.t_picked, H)) - c.t_ready) / 24.0
    heavy = list(getattr(getattr(sim, "p5", None), "heavy", None) or [])
    aside = _aside(sim)
    kgd2 = kgd + sum(c.mass_kg * (H - c.t_ready) / 24.0 for c in aside if c.t_ready < H)
    landed = sum(c.mass_kg for c in sim.all_cargo if c.origin in pads and not getattr(c, "lost", False)
                 and getattr(c, "cls", "") != "return") + sum(c.mass_kg for c in heavy)
    return {
        "urgent_items": len(urg), "urgent_undelivered": int(sum(c.t_delivered is None for c in urg)),
        "urgent_delay_cens_h": float(cens.mean()) if len(cens) else float("nan"),
        "urgent_delay_h": float(waits.mean()) if len(waits) else float("nan"),
        "urgent_within24": float(np.mean([c.t_delivered is not None and c.t_delivered - c.t_ready <= 24.0
                                          for c in urg])) if urg else float("nan"),
        "backlog_kg_days": kgd, "backlog_slope_kg_day": slope, "backlog_end_kg": float(b[-1]),
        "backlog_all_kg_days": kgd2, "backlog_all_slope_kg_day": slope2, "backlog_all_end_kg": float(b2[-1]),
        "set_aside_kg": float(sum(c.mass_kg for c in aside)),
        "set_aside_share": float(sum(c.mass_kg for c in aside) / landed) if landed > 0 else float("nan"),
        "set_aside_urgent_items": int(sum(1 for c in aside if c.priority == 1)),
        "lost_kg": float(sum(c.mass_kg for c in sim.all_cargo if getattr(c, "lost", False))),
    }


def item_masses(sim) -> Dict[str, Any]:
    """The masses of the landed items of one run: the last item of a landing (the filler class of Scenario.mb) takes
    what is left of the lander's load, so it can lie outside the range its class is drawn from."""
    mb = getattr(sim.sc, "mb", None) or {}
    label = (mb.get("filler") or {}).get("label")
    single = max((v.cls.capacity_kg for v in sim.vehicles), default=0.0)
    items = [c for c in sim.all_cargo if getattr(c, "cls", "") != "return"]
    items += list(getattr(getattr(sim, "p5", None), "heavy", None) or [])
    fill = [c.mass_kg for c in items if c.cls == label]
    return {"items": len(items), "filler_items": len(fill), "filler_min_kg": float(min(fill)) if fill else float("nan"),
            "filler_max_kg": float(max(fill)) if fill else float("nan"),
            "filler_above_single_kg": int(sum(m > single for m in fill)),
            "items_above_single_kg": int(sum(c.mass_kg > single for c in items)), "single_max_kg": float(single)}


KEEP = ("landed_kg", "ready_kg", "delivered_kg", "delivered_share", "delay_mean_h", "delay_prio1_mean_h", "sl24_prio1",
        "km_total", "km_empty", "energy_kwh", "utilisation", "team_lifts", "bundled_jobs", "jobs", "faults",
        "fleet_cost_musd", "operator_cost_musd", "cost_per_kg_usd", "cost_per_landed_kg_usd", "failed_landings",
        "offpad_landings", "cargo_lost_kg", "operator_hours", "night_strandings")


def run_one(cell: Dict[str, Any], seed: int) -> Dict[str, Any]:
    from lunarsim import Simulation
    sc = scenario(cell)
    t0 = time.time()
    if cell["rule"] in RADIO:
        from lunarsim.atc import regimes as G
        regime, kw = RADIO[cell["rule"]]
        sim = Simulation(sc, G.mechanism(regime), seed=seed, mech_kwargs=dict(kw, start_year=2028 + seed % 4))
    elif cell["exp"] == "E63b":
        from lunarsim import dispatch as D
        sim = Simulation(sc, D.MECHANISMS[cell["rule"]], seed=seed)
    else:
        sim = Simulation(sc, R.RULES[cell["rule"]], seed=seed)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        s = sim.run()
    row = {k: cell[k] for k in ("exp", "pack", "rule", "payload_kg", "n") if k in cell}
    row.update({"cell": cell["key"], "seed": seed, "vehicles": len(sim.vehicles),
                "landings": len(sim.landing_schedule)})
    row.update({k: s[k] for k in KEEP if k in s and np.isscalar(s[k])})
    row.update(outcomes(sim, s))
    if cell["exp"] == "E63b":
        row.update(item_masses(sim))
    row["run_s"] = round(time.time() - t0, 2)
    return row


def _csv(exp: str) -> str:
    return os.path.join(RESULTS, f"{exp}_runs.csv")


def load_runs(exp: str) -> pd.DataFrame:
    p = _csv(exp)
    return pd.read_csv(p, float_precision="round_trip") if os.path.isfile(p) else pd.DataFrame()


def _append(exp: str, row: Dict[str, Any]) -> None:
    p = _csv(exp)
    new = pd.DataFrame([row])
    if os.path.isfile(p):
        cols = list(pd.read_csv(p, nrows=0).columns)
        if set(new.columns) - set(cols):
            old = pd.read_csv(p, float_precision="round_trip")
            pd.concat([old, new], ignore_index=True)[cols + [c for c in new.columns if c not in cols]].to_csv(
                p, index=False, lineterminator="\n")
            return
        new.reindex(columns=cols).to_csv(p, mode="a", header=False, index=False, lineterminator="\n")
    else:
        new.to_csv(p, index=False, lineterminator="\n")


def parse_span(spec: Optional[str], default: List[int]) -> List[int]:
    if not spec:
        return list(default)
    out: List[int] = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b or a) + 1))
    return out


def free_gb() -> float:
    from b123_ll_engine import free_gb as f
    return f()


def cmd_run(exp: str, cells_spec: Optional[str], seeds_spec: Optional[str], max_s: float, floor_gb: float) -> bool:
    t0 = time.time()
    cs = cells(exp)
    d = load_runs(exp)
    done = set(zip(d["cell"], d["seed"])) if len(d) else set()
    last: Dict[str, float] = {}
    n_new = 0
    for i in parse_span(cells_spec, list(range(len(cs)))):
        c = cs[i]
        for seed in parse_span(seeds_spec, list(SEEDS)):
            if (c["key"], seed) in done:
                continue
            est = last.get(c["key"], 10.0)
            if time.time() - t0 > max_s - max(30.0, 2.0 * est):
                print(f"{exp}: time limit after {n_new} new runs; run again")
                return False
            row = run_one(c, seed)
            last[c["key"]] = row["run_s"]
            _append(exp, row)
            done.add((c["key"], seed))
            n_new += 1
        print(f"  {exp} [{i}] {c['key']}: done", flush=True)
    print(f"{exp}: cells {cells_spec or 'all'} done ({n_new} new runs)")
    return True


def cmd_time(exp: Optional[str]) -> None:
    from b123_ll_engine import peak_mb
    for e in ([exp] if exp else ["E63", "E64"]):
        cs = cells(e)
        pick = cs if e == "E63" else [c for c in cs if c["n"] in (1, 4, 8) and c["payload_kg"] in (800, 2000, 4000)]
        tot = 0.0
        per: Dict[str, List[float]] = {}
        for c in pick:
            row = run_one(c, 1)
            tot += row["run_s"]
            per.setdefault(c["pack"], []).append(row["run_s"])
            print(f"  {c['key']}: {row['run_s']} s, set aside {row['set_aside_share']:.2f} of the cargo, "
                  f"team lifts {row.get('team_lifts')}", flush=True)
        est = sum(np.mean(v) * sum(1 for c in cs if c["pack"] == k) for k, v in per.items()) * len(SEEDS)
        print(f"{e}: {len(pick)} runs in {tot:.0f} s; {len(cs)} cells x {len(SEEDS)} seeds = {len(cs) * len(SEEDS)} "
              f"runs, about {est / 60:.0f} min; peak {peak_mb():.0f} MB", flush=True)


# ------------------------------------------------------------------------------------------------ tables
def boot_mean(x: np.ndarray, rng: np.random.Generator) -> Dict[str, float]:
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    if len(x) == 0:
        return {"n": 0, "mean": float("nan"), "lo": float("nan"), "hi": float("nan")}
    bm = x[rng.integers(0, len(x), size=(N_BOOT, len(x)))].mean(axis=1)
    return {"n": int(len(x)), "mean": float(x.mean()), "lo": float(np.percentile(bm, 2.5)),
            "hi": float(np.percentile(bm, 97.5))}


def paired(a: pd.DataFrame, b: pd.DataFrame, metric: str, rng: np.random.Generator) -> Dict[str, Any]:
    """a - b on the same seeds; b is the baseline (as experiments/phase5/analyse_e41_pairs.py)."""
    m = a[["seed", metric]].merge(b[["seed", metric]], on="seed", suffixes=("_a", "_b")).dropna()
    n = len(m)
    if n == 0:
        return {"n": 0}
    x, y = m[f"{metric}_a"].to_numpy(float), m[f"{metric}_b"].to_numpy(float)
    d = x - y
    idx = rng.integers(0, n, size=(N_BOOT, n))
    bd, by = d[idx].mean(axis=1), y[idx].mean(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        br = np.where(by != 0, bd / by, np.nan)
    q = lambda v, p: float(np.nanpercentile(v, p))  # noqa: E731
    return {"n": n, "a_mean": float(x.mean()), "b_mean": float(y.mean()), "diff": float(d.mean()),
            "lo": q(bd, 2.5), "hi": q(bd, 97.5), "lo90": q(bd, 5), "hi90": q(bd, 95),
            "ratio": float(d.mean() / y.mean()) if y.mean() != 0 else float("nan"),
            "ratio_lo": q(br, 2.5), "ratio_hi": q(br, 97.5), "ratio_lo90": q(br, 5), "ratio_hi90": q(br, 95)}


def _doc(start: str, end: Optional[str]) -> str:
    """The paragraph of this file's docstring that starts a line with `start`, up to the line that starts with `end`."""
    t = "\n" + __doc__
    t = t.split("\n" + start, 1)[1]
    return (start + (t if end is None else t.split("\n" + end, 1)[0])).strip()


def _code() -> Dict[str, str]:
    import hashlib
    out = {}
    for name in ("run_e63.py", "rules.py", "build_pack.py"):
        with open(os.path.join(HERE, name), "rb") as f:
            out[name] = hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()[:12]
    import restamp_pr6 as RS
    out["lunarsim"] = RS.new_base()["e50"]
    return out


def _complete(d: pd.DataFrame, exp: str) -> List[str]:
    have = d.groupby("cell")["seed"].nunique() if len(d) else {}
    return [c["key"] for c in cells(exp) if int(have.get(c["key"], 0)) < len(SEEDS)]


def table_e63() -> Dict[str, Any]:
    d = load_runs("E63")
    rng = np.random.default_rng(BOOT_SEED)
    metrics = ("urgent_delay_cens_h", "urgent_delay_h", "urgent_within24", "cost_per_kg_usd", "delivered_share",
               "set_aside_kg", "set_aside_share", "backlog_kg_days", "km_total", "team_lifts", "urgent_undelivered")
    rows = []
    for pack in PACKS:
        for rule in RULE_ORDER:
            g = d[(d["pack"] == pack) & (d["rule"] == rule)]
            rows.append({"pack": pack, "rule": rule, "n": int(len(g)),
                         **{m: boot_mean(g[m].to_numpy(float), rng) for m in metrics if m in g}})
    M = "urgent_delay_cens_h"
    cmp_ = {}
    for pack in PACKS:
        a = d[(d["pack"] == pack) & (d["rule"] == "marketplace")]
        cmp_[pack] = {"marketplace_minus_inhouse": paired(a, d[(d["pack"] == pack) & (d["rule"] == "inhouse")], M, rng),
                      "marketplace_minus_random": paired(a, d[(d["pack"] == pack) & (d["rule"] == "random")], M, rng),
                      "marketplace_minus_bound": paired(a, d[(d["pack"] == pack) & (d["rule"] == "bound")], M, rng)}
    h = {}
    for pack in ("MB-2", "MB-3"):
        r = cmp_[pack]["marketplace_minus_inhouse"]
        h[pack] = {"clause": "a", "diff_h": r.get("diff"), "ci95": [r.get("lo"), r.get("hi")],
                   "supported": bool(r.get("n") and r["hi"] < 0)}
    r = cmp_["MB-1"]["marketplace_minus_inhouse"]
    h["MB-1"] = {"clause": "b", "ratio": r.get("ratio"), "ci90_ratio": [r.get("ratio_lo90"), r.get("ratio_hi90")],
                 "supported": bool(r.get("n") and -0.10 < r["ratio_lo90"] and r["ratio_hi90"] < 0.10)}
    radio = {}
    for pack in PACKS:
        ga = d[(d["pack"] == pack) & (d["rule"] == "radio_A_MOON")]
        gc = d[(d["pack"] == pack) & (d["rule"] == "radio_C_AUCTION")]
        radio[pack] = {"owners_alone_on_the_moon": {m: boot_mean(ga[m].to_numpy(float), rng) for m in metrics if m in ga},
                       "robots_auction": {m: boot_mean(gc[m].to_numpy(float), rng) for m in metrics if m in gc},
                       "auction_minus_owners_alone": paired(gc, ga, M, rng)}
    missing = _complete(d, "E63")
    six = d[d["rule"].isin(RULE_ORDER)]
    ui = six.groupby(["pack", "rule"])["urgent_items"].mean()
    dk = six.groupby(["pack", "rule"])["delivered_kg"].mean()
    busy = float(six[six["rule"] != "bound"].groupby(["pack", "rule"])["utilisation"].mean().max())
    notes = [
        f"A Moon Base year has {ui.min():.0f} to {ui.max():.0f} urgent items on average (by pack and rule), so every "
        "interval on the urgent delay is wide.",
        "Landing outcomes and faults come from the operations random stream, which the rules use in a different "
        "order: the cargo lost in failed landings differs a little between rules in the same seed (delivered cargo "
        f"in MB-1: {dk['MB-1'].min():,.0f} to {dk['MB-1'].max():,.0f} kg by rule). Landings, manifests and masses "
        "are identical.",
        # B-141: this note read "no darkness rule", which is not what the runs have (night_fraction 0.15 in the packs,
        # no class works in the dark, lunarsim/dispatch.py marketplace night_aware)
        "The radio layer, the road rules, closures for landings and shadow by place are off in all six rules. The "
        "night is on, as one night for the whole base, and no vehicle of the packs works in the dark: a job still "
        "running when the night begins stands until the night ends. Of the six rules only the marketplace (and the "
        "bound, which is the marketplace on a larger fleet) checks, before it awards a job, that the job's planned "
        "time ends before the night; the other four do not (results/E63b_marketplace_ablations.json has the "
        "marketplace with that check switched off). The vehicles are idle "
        f"{math.floor(100 * (1 - busy)):.0f} % of the year or more.",
        "The last item of a landing takes what is left of the lander's load and can be heavier than the range its "
        "class is drawn from (results/E63b_marketplace_ablations.json, item_masses)."]
    return {"experiment": "E63", "task": "B-128", "title": "Six dispatch rules on NASA's Moon Base numbers",
            "complete": not missing, "missing_cells": missing, "prior_work": PRIOR, "code": _code(),
            "definitions": {"outcomes": _doc("Outcomes", None),
                            "rules": _doc("E63  ", "E63b "),
                            "statistics": f"30 seeds a cell, paired by seed; percentile bootstrap, {N_BOOT} resamples, "
                                          f"generator seed {BOOT_SEED}; 95 % intervals; the equivalence test (TOST) "
                                          "reads the 90 % interval of the relative difference against +-10 %"},
            "notes": notes, "cells": rows, "pairs": cmp_,
            "radio_layer_description": {"what": "described, not tested (PREREG7 section 14): the radio-layer pair of "
                                        "the earlier papers with E40's settings: owners alone, decided on the Moon "
                                        "over each owner's own mesh (A_MOON, own-owner pairs), against the robots' "
                                        "auction over the shared mesh with message loss 0.10 (C_AUCTION); start year "
                                        "2028 + seed mod 4; same packs, seeds and outcomes", "by_pack": radio},
            "hypotheses": {"H20": {"rule": "(a) in MB-2 and in MB-3 the marketplace's mean delay of urgent cargo is "
                                   "below that of in-house fleets (paired 95 % interval below 0); (b) in MB-1 the two "
                                   "are equal within +-10 % (TOST). Secondary, reported and not tested: the "
                                   "marketplace against random allocation.", "by_pack": h,
                                   "verdict": None if missing else (
                                       "supported" if all(v["supported"] for v in h.values()) else
                                       "partly" if any(v["supported"] for v in h.values()) else "not supported")}}}


def table_e64() -> Dict[str, Any]:
    d = load_runs("E64")
    rng = np.random.default_rng(BOOT_SEED)
    metrics = ("backlog_kg_days", "backlog_slope_kg_day", "backlog_end_kg", "backlog_all_kg_days",
               "backlog_all_slope_kg_day", "backlog_all_end_kg", "urgent_delay_cens_h", "urgent_within24",
               "delivered_share", "set_aside_kg", "set_aside_share", "set_aside_urgent_items", "utilisation",
               "km_total")
    rows = []
    for pack in PACKS:
        for kg in PAYLOADS:
            for n in SIZES:
                g = d[(d["pack"] == pack) & (d["payload_kg"] == kg) & (d["n"] == n)]
                rows.append({"pack": pack, "payload_kg": kg, "n": n, "runs": int(len(g)),
                             **{m: boot_mean(g[m].to_numpy(float), rng) for m in metrics if m in g}})

    def steady(r, key="backlog_slope_kg_day") -> Optional[bool]:
        s = r.get(key)
        return None if not s or not s["n"] else bool(s["lo"] <= 0.0)

    def lifts_all(r) -> bool:
        s = r.get("set_aside_kg")
        return bool(s and s["n"] and s["mean"] == 0.0)

    need, need_all = {}, {}
    for pack in PACKS:
        need[pack], need_all[pack] = {}, {}
        for kg in PAYLOADS:
            g = [r for r in rows if r["pack"] == pack and r["payload_kg"] == kg]
            ok = [r["n"] for r in g if steady(r)]
            ok2 = [r["n"] for r in g if steady(r, "backlog_all_slope_kg_day") and lifts_all(r)]
            need[pack][str(kg)] = min(ok) if ok else None
            need_all[pack][str(kg)] = min(ok2) if ok2 else None
    h21 = {str(kg): next((r for r in rows if r["pack"] == "MB-3" and r["payload_kg"] == kg and r["n"] == 4), None)
           for kg in (1500, 2000, 4000)}
    main = h21["2000"]
    missing = _complete(d, "E64")
    cell = lambda pack, kg, n: next(r for r in rows if r["pack"] == pack and r["payload_kg"] == kg and r["n"] == n)  # noqa: E731
    notes = []
    if not missing:
        one, by_n = cell("MB-3", 2000, 1), [cell("MB-3", 2000, n) for n in (2, 4, 8)]
        notes = [
            "What more haulers buy is delay, not backlog. MB-3 at 2,000 kg: urgent delay "
            + ", ".join(f"{r['urgent_delay_cens_h']['mean']:.0f} h with {r['n']}" for r in by_n)
            + f". The series starts at two rovers: one rover sets aside {100 * one['set_aside_share']['mean']:.0f} % "
            "of the cargo, and its delay is over the rest only.",
            "By the backlog rule alone every cell passes, because a fleet too light for the cargo keeps up with what "
            "it can lift: read smallest_fleet_that_keeps_up only beside set_aside_share. The table to show is "
            "smallest_fleet_that_keeps_up_and_lifts_everything.",
            "The yearly cargo of each pack is an upper bound of our reading of NASA's numbers (PREREG7 13.1)."]
    never = {pack: {str(kg): (None if need_all[pack][str(kg)] is not None else
                             min(r["set_aside_share"]["mean"] for r in rows
                                 if r["pack"] == pack and r["payload_kg"] == kg and r["n"] >= 2))
                    for kg in PAYLOADS} for pack in PACKS}
    return {"experiment": "E64", "task": "B-128", "title": "How many haulers each phase needs",
            "complete": not missing, "missing_cells": missing, "prior_work": PRIOR, "code": _code(),
            "definitions": {"outcomes": _doc("Outcomes", None),
                            "cells": _doc("E64  ", "Outcomes"),
                            "steady": "a cell keeps up when the 95 % interval of the mean backlog slope over the last "
                                      "nine months includes 0 or lies below it (H21's rule). It lifts everything when "
                                      "no cargo was set aside in any seed. The answer to 'how many haulers' is the "
                                      "second table: a fleet too light for the cargo keeps up only with what it can "
                                      "lift",
                            "statistics": f"30 seeds a cell; percentile bootstrap of the mean over seeds, {N_BOOT} "
                                          f"resamples, generator seed {BOOT_SEED}"},
            "cells": rows, "smallest_fleet_that_keeps_up": need,
            "smallest_fleet_that_keeps_up_and_lifts_everything": need_all,
            "set_aside_share_where_never": {"what": "for a payload class that never lifts everything: the smallest "
                                            "mean share of the cargo set aside among fleets of two or more (a pair "
                                            "lifts twice the payload)", "by_pack": never},
            "notes": notes,
            "hypotheses": {"H21": {"rule": "in MB-3 with four haulers of 2,000 kg the backlog at the landers does not "
                                   "grow over the year: the 95 % interval of the fitted slope over the last nine "
                                   "months includes 0 or lies below it; 1,500 kg and 4,000 kg are reported beside it",
                                   "cells": h21,
                                   "verdict": None if missing or main is None else (
                                       "supported" if steady(main) else "not supported"),
                                   "second_reading": {
                                       "what": "PREREG7 section 14 item 7: the same rule with set-aside cargo counted "
                                               "as backlog that never clears (backlog_all_slope_kg_day)",
                                       "by_payload": {k: (None if r is None else steady(r, "backlog_all_slope_kg_day"))
                                                      for k, r in h21.items()},
                                       "verdict": None if missing or main is None else (
                                           "supported" if steady(main, "backlog_all_slope_kg_day") else "not supported")}}}}


def table_e63b() -> Dict[str, Any]:
    d, base = load_runs("E63b"), load_runs("E63")
    rng = np.random.default_rng(BOOT_SEED)
    metrics = ("urgent_delay_cens_h", "urgent_delay_h", "urgent_within24", "delay_mean_h", "cost_per_kg_usd", "jobs",
               "bundled_jobs", "team_lifts", "km_total", "km_empty", "operator_hours")
    M = "urgent_delay_cens_h"
    rows, masses = [], {}
    for pack in PACKS:
        full = base[(base["pack"] == pack) & (base["rule"] == "marketplace")]
        rand = base[(base["pack"] == pack) & (base["rule"] == "random")]
        ref = {"pack": pack, "rule": "marketplace", "n": int(len(full)),
               **{m: boot_mean(full[m].to_numpy(float), rng) for m in metrics if m in full},
               "minus_random": {m: paired(full, rand, m, rng) for m in (M, "delay_mean_h", "jobs", "km_total")}}
        rows.append(ref)
        for ab in ABLATIONS:
            g = d[(d["pack"] == pack) & (d["rule"] == f"marketplace_{ab}")] if len(d) else d
            if not len(g):
                continue
            same = g[["seed", M, "km_total", "jobs"]].merge(full[["seed", M, "km_total", "jobs"]], on="seed")
            ident = int(((same[f"{M}_x"] == same[f"{M}_y"]) & (same["km_total_x"] == same["km_total_y"])
                         & (same["jobs_x"] == same["jobs_y"])).sum())
            rows.append({"pack": pack, "rule": f"marketplace_{ab}", "n": int(len(g)),
                         "seeds_identical_to_the_full_marketplace": ident,
                         **{m: boot_mean(g[m].to_numpy(float), rng) for m in metrics if m in g},
                         "minus_full_marketplace": {m: paired(g, full, m, rng) for m in (M, "delay_mean_h", "jobs", "km_total")},
                         "minus_random": {m: paired(g, rand, m, rng) for m in (M, "delay_mean_h", "jobs", "km_total")}})
        g = d[d["pack"] == pack].drop_duplicates("seed") if len(d) else d      # the manifest of a seed is the same under every rule
        if len(g):
            masses[pack] = {"seeds": int(len(g)), "items": int(g["items"].sum()),
                            "last_item_of_a_landing": {"items": int(g["filler_items"].sum()),
                                                       "min_kg": float(g["filler_min_kg"].min()),
                                                       "max_kg": float(g["filler_max_kg"].max()),
                                                       "above_one_vehicle": int(g["filler_above_single_kg"].sum())},
                            "one_vehicle_lifts_kg": float(g["single_max_kg"].max()),
                            "items_above_one_vehicle": int(g["items_above_single_kg"].sum())}
    missing = _complete(d, "E63b")
    return {"experiment": "E63b", "task": "B-128", "title": "The marketplace with one part switched off, on the Moon Base pack",
            "status": "A description made after the results of E63 (PREREG7 section 15.2). It decides nothing: no "
                      "hypothesis is tested here and no value of E63 or E64 changes.",
            "complete": not missing, "missing_cells": missing, "code": _code(),
            "definitions": {"cells": _doc("E63b ", "E64  "),
                            "outcomes": _doc("Outcomes", None),
                            "statistics": f"30 seeds a cell, paired by seed with E63's marketplace and random rows; "
                                          f"percentile bootstrap, {N_BOOT} resamples, generator seed {BOOT_SEED}; "
                                          "95 % intervals"},
            "cells": rows, "item_masses": masses}


def cmd_table(exp: str) -> None:
    out = {"E63": table_e63, "E63b": table_e63b, "E64": table_e64}[exp]()
    out["made"] = time.strftime("%Y-%m-%d %H:%M:%S")
    p = os.path.join(RESULTS, {"E63": "E63_moon_base.json", "E63b": "E63b_marketplace_ablations.json",
                               "E64": "E64_fleet_sizing.json"}[exp])
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(f"{os.path.relpath(p, ROOT)}: complete {out['complete']}, {len(out['cells'])} cells, "
          f"missing {len(out['missing_cells'])}")
    for k, v in out.get("hypotheses", {}).items():
        print(f"  {k}: {v['verdict']}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["list", "time", "run", "table"])
    ap.add_argument("--exp", choices=["E63", "E63b", "E64"])
    ap.add_argument("--cells")
    ap.add_argument("--seeds")
    ap.add_argument("--max-seconds", type=float, default=500.0)
    ap.add_argument("--floor-gb", type=float, default=0.8)
    a = ap.parse_args(argv)
    faulthandler.dump_traceback_later(a.max_seconds + 60.0, exit=True)
    if a.cmd in ("time", "run") and free_gb() < a.floor_gb:
        print(f"not started: {free_gb():.2f} GB free, the floor is {a.floor_gb} GB")
        return 2
    if a.cmd == "list":
        for i, c in enumerate(cells(a.exp or "E63")):
            print(i, c["key"])
    elif a.cmd == "time":
        cmd_time(a.exp)
    elif a.cmd == "run":
        if not a.exp:
            raise SystemExit("run needs --exp")
        return 0 if cmd_run(a.exp, a.cells, a.seeds, a.max_seconds, a.floor_gb) else 3
    else:
        if not a.exp:
            raise SystemExit("table needs --exp")
        cmd_table(a.exp)
    return 0


if __name__ == "__main__":
    sys.exit(main())
