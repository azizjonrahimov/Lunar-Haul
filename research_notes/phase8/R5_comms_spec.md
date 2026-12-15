# R5 - `lunarsim.comms` interface spec (reconstruction reference)

Repo: `C:\Lunar Project`. Written 2026-12-13 (read-only investigation).

## 0. Status: the module is present again

The brief said `lunarsim/comms.py` was missing. **As of 16:48 on 2026-12-13 it exists**:
`C:\Lunar Project\lunarsim\comms.py`, 81,006 bytes, 1,461 lines. File times: CreationTime 2026-12-13 16:46:46,
LastWriteTime 2026-12-10 15:53:10. Every other file in `lunarsim/` has the same LastWriteTime and a
CreationTime of 16:46:47, so the whole package folder was re-copied at about 16:46, and its timestamps match the rest
of the original batch. That points to a restore of the original file, not a fresh rewrite.
`lunarsim.egg-info/SOURCES.txt` (written 16:45) does **not** list `comms.py`, `vv5.py` or `vv7.py`. So these
files were absent when the editable install ran at about 16:45, and they reappeared a minute later. There is no git
on PATH, so this could not be checked against version control.

**Implication:** treat the present file as the reference implementation. The spec below is written from that file and
checked against every call site and test. If the file disappears again, this spec is enough to rebuild a compatible
module. Line numbers refer to the current `lunarsim/comms.py`.

---

## 1. Who imports what (all call sites)

| Caller | Names used |
|---|---|
| `lunarsim/engine.py:248` | `CommsModel` (built when `Scenario.comms` is set; ctor `(sc.comms, standoff, seed, sc.horizon_h, world.pads, find=_find)`), then methods listed in section 6 |
| `lunarsim/atc/regimes.py:141` | `EarthLink` (`EarthLink.load(path)`, cached per path) |
| `lunarsim/atc/regimes.py:219` | `_Windows, _Or, _Intervals, CommsModel, DEFAULT_RELAY_GAP_H, file_year_start_h`. **It calls `CommsModel._relay_intervals(_H(), p, DEFAULT_RELAY_GAP_H, rng)` as an unbound function, with a stub `self` that has only `horizon_h`**, so `_relay_intervals` must read nothing from `self` except `horizon_h`. It also uses `_Windows(el, "BASE", "any_part", "dte", t0)`, `_Or(a, b)`, `_Intervals(iv)` and `.next_change(t)` |
| `lunarsim/atc/roads.py:243` | `_Windows, file_year_start_h` |
| `lunarsim/illumination.py:31` | `decode_windows, year_start_h` |
| `lunarsim/vv.py:348` | `SUMMARY_PREFIXES` |
| `experiments/phase4/analyse_e21.py:1036,1863` | `comms as C`: `C.EarthLink.load(path, samples=True)`; `decode_windows, windows_to_mask`. It monkeypatches the instance attributes `cm._sample_wait`, `cm._helper_wait` and `cm._commit_helpers`, and reads `cm._hp_pend[-1]` and `cm.start_h` |
| `experiments/phase4/strategic_years.py:40` | `C.decode_windows, C.EarthLink, C.windows_to_mask`; `cm._sample_wait` (monkeypatched), `cm.el.leg_samples`, `cm.name`, `cm.waits` |
| `experiments/phase4/run_phase4.py:107,333` | mirrors the constants `DEFER_DEFAULT_H = 24.0` (= `DEFAULT_DEFER_WAIT_H`) and `E21H_SERVICE_H = 1.0` (= `DEFAULT_HELPER_SERVICE_H`) |
| `tools/comms/earth_link.py:65` | `CRITERIA, decode_windows, EARTH_LINK_FORMAT, EARTH_LINK_SAMPLES_FORMAT, EARTH_LINK_VERSION, encode_windows, runs, summarize, windows_to_mask` |
| `tools/comms/later_years.py:36` | `CRITERIA, decode_windows, EARTH_LINK_SAMPLES_FORMAT, encode_windows, runs, summarize, validate, validate_samples, windows_to_mask` |
| `tools/comms/parking.py:54` | `decode_windows, encode_windows, runs, windows_to_mask`. It monkeypatches `cm._sample_wait`, `cm._apply` and `cm.commit`, and reads `cm.el.leg_samples`, `cm.name`, `cm.start_h` and `cm.el.horizon_h` |
| `tools/illumination/sun_link.py:47` | `encode_windows, runs, summarize` |
| `tools/atc/export_trace.py:92` | `_Windows, file_year_start_h` |
| `tools/ci/budgets.py:364,367` | `validate`, `validate_samples` |
| `paper/p1/article/figures.py:222` | `decode_windows` |
| `paper/r1/make_figures_r1.py:41` | `EarthLink` |
| Tests | `tests/test_comms_data.py`, `test_comms_engine.py`, `test_comms_round2.py`, `test_later_years.py`, `test_operators_strict.py`, `test_e21_helper.py`, `test_parking.py`, `test_illumination.py`, `test_gallery.py` (indirect) |

**Monkeypatch contract:** internal calls must go through instance attribute lookup: `self._sample_wait(...)`,
`self._helper_wait(...)`, `self._commit_helpers()` and `self._apply(...)`. The engine must call `self.comms.commit(...)`.
If the module binds these early (for example as local aliases), the E21 analysis and parking tools stop working.

---

## 2. Module constants (exact values)

```python
EARTH_LINK_FORMAT = "lunarsim-earth-link"
EARTH_LINK_VERSION = 1
EARTH_LINK_SAMPLES_FORMAT = "lunarsim-earth-link-samples"
CRITERIA = ("any_part", "centre+0.5deg", "centre+2deg")      # order matters: samples' "w" index = CRITERIA.index(c)
MODES = ("dte", "dte+mast")
COMMS_MODES = ("always", "dte", "dte+relay")
SUPERVISED_POLICIES = ("strict", "strategic", "strategic+avoid", "strategic+bound")
COMMS_KEYS = {"mode","criterion","link_series","relay","mast","supervised_policy","start_year","start_h",
              "defer_wait_h","operators_strict","intervention_scale","bound_h","bound_never","never_linked",
              "rescue_h","rescue_scope","helpers"}
RESCUE_SCOPES = ("never_linked", "any")
BOUND_NEVER = ("refuse", "strategic")
NEVER_LINKED = ("redraw", "strand", "rescue")
HELPER_KEYS = {"n", "home", "service_h", "parking", "from_fleet", "class"}
HELPER_HOMES = ("BASE",)
DEFAULT_HELPER_SERVICE_H = 1.0          # Assumed: one intervention session (12x INTERVENTION_RECOVERY_S = 300 s)
SUMMARY_PREFIXES = ("blackout", "operator_peak", "operator_wait", "operator_waits", "linked_share",
                    "delivered_kg_in_horizon", "prio1_completion", "delay_prio1_p90_censored",
                    "delay_prio1_mean_censored", "completion_share", "delivered_bulk_kg_in_horizon",
                    "delivered_landed_kg_in_horizon")      # used with str.startswith(tuple) in tests and vv.py
_BIG_H = 1e12
DEFAULT_LINK_SERIES = os.path.join("data", "comms", "connecting_ridge", "earth_link-v1.json")
DEFAULT_PARKING     = os.path.join("data", "comms", "connecting_ridge", "parking-v1.json")
SERIES_YEARS = (2028, 2029, 2030, 2031)
DEFAULT_RELAY_GAP_H = 460.0 / 60.0      # 7.6667 h; LCRNS DRM-0: relay sees the pole 324 of every 784 min (NTRS 20250003321)
HAZARD_SUPERVISED_PER_KM = 0.10         # Assumed interventions/km when there is no driving table
DEFAULT_DEFER_WAIT_H = 24.0             # Assumed
_EPS = 1e-9
```
Values that tests or other modules depend on: `DEFAULT_DEFER_WAIT_H == 24.0` (run_phase4 mirror; the test
`b24._look_limit() == look.defer_wait_h` with bound 24), `DEFAULT_HELPER_SERVICE_H == 1.0` (run_phase4 mirror;
test_e21_helper drive 1 h + S 1 h = 2.0), and `DEFAULT_RELAY_GAP_H == 460/60` (regimes.py relay; the
test_comms_engine relay test passes 7.67 explicitly).

---

## 3. Window codec (pure functions)

Windows are half-open epoch-index intervals `[start, end)`, stored as a numpy `(k, 2)` int64 array. The file
encoding is delta-coded: `[s0, l0, g1, l1, g2, l2, ...]`, where start0 = s0, end0 = s0 + l0, start1 = end0 + g1, and
so on. Equivalently, the cumulative sum of the code gives the flat sequence of boundaries.

| Function | Signature | Semantics / tested behaviour |
|---|---|---|
| `runs` | `runs(mask) -> np.ndarray (k,2) int64` | Returns the `[start, end)` pairs of the True runs. Empty mask -> shape `(0, 2)`. `runs(ones(4)) == [[0, 4]]`. `runs(zeros(5)).shape == (0, 2)`. Implemented with diff over `[0] + mask + [0]` |
| `encode_windows` | `encode_windows(w) -> List[int]` | Delta code (Python ints). `encode_windows(runs(zeros(5))) == []` |
| `decode_windows` | `decode_windows(code) -> np.ndarray (k,2) int64` | `cumsum(code).reshape(-1, 2)`; an empty code gives `(0, 2)`. Round trip: `windows_to_mask(decode_windows(encode_windows(runs(m))), n) == m` (20 random masks of length 500) |
| `windows_to_mask` | `windows_to_mask(w, n) -> bool[n]` | `m[s:e] = True` for each pair |
| `summarize` | `summarize(w, n, step_h) -> dict` | Keys: `fraction` (on/n rounded to 5 dp), `n_windows`, `mean_window_h`, `mean_gap_h` and `max_gap_h` (gaps include the leading gap from 0 and the trailing gap to n; zero-length gaps are dropped; each rounded to 2 dp; 0.0 when there are none). Test: windows [10,40) and [100,130) in n = 144, step 1/6 -> fraction 60/144, n_windows 2, max_gap_h 10.0 |
| `validate` | `validate(doc) -> List[str]` (`[]` = valid) | Format/version must be `lunarsim-earth-link` v1 (otherwise it returns a single error). `time.n` and `time.step_min` are required. For every `points[*]` and `legs[*]` (legs with `"route": null` are skipped), for each mode in MODES and criterion in CRITERIA: `windows[mode][c]` must be an even-length list of non-negative ints that decodes to sorted, non-empty, non-overlapping windows inside `[0, n]`, and `abs(summarize(...).fraction - summary[mode][c].fraction) <= 1e-5`. A missing key gives `"{kind}.{key}: missing windows or summary for {mode} / {c}"`. The mast (when non-null): `mast.windows[c]` and `mast.summary[c]` per criterion. Error strings must contain `"{kind}.{key}.{mode}.{c}"`, for example `"legs.BASE->DEPOT.dte.any_part"` (the test checks `[10,30,0,5]`, a zero gap, so adjacent windows are rejected) and `"points.BASE.dte.centre+2deg"` (the test checks `[100,50]`, which runs past n = 144) |
| `validate_samples` | `validate_samples(doc) -> List[str]` | Format `lunarsim-earth-link-samples`, version 1 or 2. `time.n`, `criteria`, `samples` and `series` are required. `criteria` must be a prefix of CRITERIA. Each `series[k]` must be a valid code inside n (error contains `"series[{k}]"`). Each `samples[i].w` must hold one valid series index per criterion (error contains `"samples[{i}].w"`). `legs[leg]` ids must be in range and run from the sample whose `id == a` to the one whose `id == b` (error contains `"from sample {a}"`). For v2, `routes` must list the same legs, and `routes[leg]` must have exactly one list per `lighting` (error contains `"one list per lighting"`), checked the same way |

---

## 4. `EarthLink` (reader)

```python
class EarthLink:
    def __init__(self, doc: dict)            # ValueError unless format/version match
    @classmethod
    def load(cls, path: str, samples: bool = False) -> "EarthLink"
    def load_samples(self, path: str) -> None
    def leg_samples(self, leg: str) -> List[int]
    def _series(self, sid: int) -> np.ndarray     # decoded sample series (cached); used by CommsModel._load_parking
    def sample_wait_h(self, sample: int, t_h: float, criterion="any_part", mode="dte", wrap=False) -> float
    def points(self) -> List[str]
    def legs(self) -> List[str]
    def _entry(self, key) -> dict                 # legs first, then points, then "mast"; KeyError otherwise
    def windows(self, key, criterion="any_part", mode="dte") -> np.ndarray
    def _index(self, t_h, wrap) -> int
    def linked(self, key, t_h, criterion="any_part", mode="dte", wrap=False) -> bool
    def next_change(self, key, t_h, criterion="any_part", mode="dte", wrap=False) -> Tuple[bool, float]
    def summary(self, key, criterion="any_part", mode="dte") -> dict
```
Attributes: `doc`, `n = time.n`, `step_h = time.step_min / 60`, `horizon_h = n * step_h`. After
`load_samples`: `samples` (the samples document) and `_s_step_h`.

Semantics:
- Time `t_h` is hours since `time.start_utc`. The epoch index is `floor(t_h / step_h + 1e-9)`. With `wrap=False`, a
  time outside `[0, horizon_h)` raises `ValueError`. With `wrap=True`, the index is taken mod n.
- `windows()` raises `ValueError` for an unknown criterion or mode, and `KeyError` for an unknown key (the test
  checks `el.windows("NOPE")`). For `"mast"`, the windows are keyed by criterion only, and mode is ignored.
- `load(path, samples=True)` reads `doc["samples_file"]["file"]` from the same folder. Gzip is detected by the magic
  bytes `\x1f\x8b`. `load_samples` raises `ValueError` if the samples' `start_utc` differs from the link file's (the
  default when absent is `"2028-01-01 00:00"`).
- `next_change` returns `(linked_now, hours_until_state_changes)`. When not linked and no later window exists, it
  returns `math.inf`, unless `wrap=True` and some window exists, in which case it returns
  `(n - x + starts[0]) * step_h`. It uses fractional `x = t/step_h` for the remaining time, so the result is exact
  within an epoch.
- `sample_wait_h` returns hours until the hourly sample series is linked: 0 if linked now, `inf` if never again (or
  never). In mode `dte+mast`, when the sample has `mast_los`, it also uses the mast's own 10-min series
  (`next_change("mast", ..., "dte", wrap)`): it returns 0 if the mast is up, otherwise `min(best, dt)`.

Values asserted by tests (`tests/test_comms_data.py`):
- Hand-made doc, n = 144, step 10 min, windows [10,40) and [100,130):
  `linked("BASE->DEPOT", 1.0) is False`; `linked(…, 10/6) is True`; `linked(…, 40/6) is False` (the end is exclusive);
  `next_change(…, 2.0) == (True, (40-12)/6)`; `next_change(…, 7.0) == (False, (100-42)/6)`;
  `next_change(…, 22.0) == (False, inf)`; `linked("BASE", 26.0, wrap=True) is True`; `linked("BASE", 30.0)` raises
  ValueError.
- Committed `data/comms/connecting_ridge/earth_link-v1.json`: `validate(doc) == []`; `n == 1461*144` (= 210384);
  `step_h == 1/6`; `summary("ISRU")["fraction"] == 0.0`; `0.45 <= summary("BASE")["fraction"] <= 0.65` (the data has
  0.59267: 54 windows, mean window 384.8 h, mean gap 264.5 h, max gap 296 h); the points include BASE, DEPOT, POWER,
  CONSTR, ISRU, SCI_1, PSR, PAD_A@1 and PAD_B@1 (the file also has PAD_*@0.5/2/3/5); exactly 182 legs; the file is
  under 1 MiB; the `.sha256` sidecar matches.
- Samples: `len(leg_samples(leg)) == doc["legs"][leg]["n_samples"]`. If every sample of a leg has wait 0 at hour h,
  then `linked(leg, h + 0.5)`. `sample_wait_h(leg_samples("BASE->ISRU")[-1], 10.0) == inf`.
- v3 file (`test_later_years.py`): `time.start_utc == "2032-01-01 00:00"`; `n == 6 * (19*8760 + 5*24)` = 999360
  (2032-2050).

---

## 5. Year helpers

```python
def file_year_start_h(start_utc: str, horizon_h: float, year: int) -> float
def year_start_h(year: int) -> float
```
- `file_year_start_h`: parses `"%Y-%m-%d %H:%M"`. It raises ValueError if the start is not 1 January 00:00, and
  ValueError if `days < 0` or `24*days >= horizon_h` (the message names the span). It returns `24.0 * days` from the
  series start to 1 January of `year`.
  Tests: `("2032-01-01 00:00", 15*8760+4*24, 2032) == 0.0`; `(…, 2033) == 366*24.0`; 2031 and 2047 raise. For y in
  2028..2031: `file_year_start_h("2028-01-01 00:00", 35064.0, y) == year_start_h(y)`.
- `year_start_h`: raises ValueError (message contains "start_year") unless the year is in SERIES_YEARS; returns
  `24 * {2028: 0, 2029: 366, 2030: 731, 2031: 1096}[year]`. Test: `year_start_h(2031) == 24*1096`.

---

## 6. Link-series combinators (engine hours)

```python
class _Series:
    def next_change(self, t) -> Tuple[bool, float]        # abstract (NotImplementedError)
    def wait(self, t) -> float                            # 0 if up else dt
    def up_until(self, t) -> float                        # t + dt if up else t

class _Windows(_Series):
    def __init__(self, el: EarthLink, key: str, criterion: str, mode: str, start_h: float)
    # next_change(t) = el.next_change(key, (start_h + t) % el.horizon_h, criterion, mode, wrap=True); memoised by t (cleared above 50,000 entries)

class _Intervals(_Series):
    def __init__(self, iv: np.ndarray)        # sorted disjoint [start, end) in engine hours; attribute .iv kept
    # up inside an interval -> (True, end - t); else (False, next_start - t or inf). Uses bisect on Python lists.

class _Memo(_Series):                          # bounded memo; subclasses implement _next_change
    def __init__(self, a: _Series, b: _Series)
class _Or(_Memo)    # up when a or b is up; the run ends when both are down (iterates change points; at most 100,000 steps)
class _And(_Memo)   # up when both are up; when down, steps forward to the first common up time; inf if never
```
Tests: `_Intervals(np.array([[0.0, 1e9]]))` and `[[3.0, 1e9]]` are used as stubs for `m.series`. In
`test_operators_strict`, `_op_series` must return an `_Intervals`.
Relay test: with DTE never linked, `cm.series("DEPOT","BASE").next_change(iv[0,0] + 0.01)[0] is True`.

---

## 7. `CommsModel` (the engine's view)

### Constructor
```python
CommsModel(cfg: dict, standoff: str, seed: int, horizon_h: float, pads: Sequence[str], find=None)
```
`find` maps a repo-relative path to an absolute one (engine `_find`, `lunarsim.phase3._find`).

Validation order and messages (tests match on `pytest.raises(ValueError, match=...)`):
1. Keys not in COMMS_KEYS -> `"unknown comms keys [...]"` (test match: "unknown comms keys").
2. `mode` (default `"dte"`) must be in COMMS_MODES (message contains "mode").
3. `criterion` (default `"any_part"`) must be in CRITERIA.
4. `supervised_policy` (default `"strict"`) must be in SUPERVISED_POLICIES.
5. `bound_h` / `bound_never` are allowed only with `strategic+bound`. `bound_h=None` means inf; it must be >= 0.
   `bound_never` defaults to "refuse" and must be in BOUND_NEVER.
6. `never_linked` defaults to "redraw" and must be in NEVER_LINKED. Setting it explicitly requires a policy that
   starts with "strategic".
7. `rescue_h` is required iff `never_linked == "rescue"`, and must be finite and >= 0.
8. `rescue_scope` is allowed only with "rescue"; it defaults to "never_linked" and must be in RESCUE_SCOPES.
9. `helpers` (`_parse_helpers`): must be a dict; its keys must be in HELPER_KEYS; it needs
   `never_linked == "rescue"` and `rescue_scope == "any"`; it needs `mode == "dte"`, `criterion == "any_part"` and no
   mast; `n` must be an int >= 1 (not bool); `home` must be in HELPER_HOMES; `class` must be in
   `entities.VEHICLE_CLASSES` (default "LTV"); `service_h` (default 1.0) must be finite and >= 0. It returns
   `{"n","home","service_h","class","speed_kmh","from_fleet","parking"}`.
10. Start: `start_h` from the config if given. Otherwise, if `start_year` is None or in SERIES_YEARS:
    `year_start_h(start_year or 2028)`. Otherwise None (resolved later against the file).
11. `defer_wait_h` defaults to 24.0; `None` means inf.
12. `active = mode != "always"`. If not active: raise if `start_h` is None (a later year with no file, message
    contains "start_year"), then return. **No file is read in mode "always".**
13. Active: load `EarthLink.load(find(link_series or DEFAULT_LINK_SERIES), samples=True)`. If `start_year` was given
    and `start_h` was not: `start_h = file_year_start_h(...)` against the file (so 2035 with the v1 file raises, which
    is the test "start_year"). Load parking if helpers are set. Mast check: the configured
    `(site, height_m, range_km)` (defaults BASE, 10, 10) must equal the file's mast tuple, otherwise ValueError with
    "mast". `intervention_scale` (default 1.0) must be >= 0.
14. Relay (`dte+relay`): `relay.gap_model` must be "parametric" (default) or "periodic"; `coverage` defaults to 0.8
    and must be in [0, 1]. The RNG is `default_rng([seed, 41, 2])`. Parametric uses `mean_gap_h` (default
    DEFAULT_RELAY_GAP_H, > 0). Periodic uses `period_h` (default 784/60, > 0).

Random streams: `rng_iv = default_rng([seed, 41, 1])` (intervention positions) and relay `[seed, 41, 2]`. The test
`test_strategic_interventions_wait_at_their_sample` recomputes `np.sort(default_rng([7,41,1]).random(2))`, so the
seed tuple and draw order are part of the contract.

### Public and semi-public attributes read by others
`mode, criterion, policy, link_mode ("dte+mast" if mast else "dte"), start_h, active, el, relay (an _Intervals with
.iv), helpers, horizon_h, defer_wait_h, bound_h, never_strandings, rescues, rescue_h_booked, wait_h (dict per
autonomy), jobs_refused (engine increments it), jobs_deferred, jobs_avoided, jobs_delayed, waits (list of [veh, t0,
t1, where, kind]), hour_demand (np array, length ceil(H)+2), op_segs, missing_legs, hstat, _helper_segs, _hp_pend,
_last, _last_sid, standoff, pads`.

### Methods (signature -> semantics)
- `name(site) -> str`: returns `"{site}@{standoff}"` for pads, otherwise the site.
- `series(a, b=None) -> _Series`: the link of a leg (`_Windows` on `"A->B"`) or of a site (`b` None or equal to `a`).
  A leg that is missing from the file or has `route: null` becomes `_And(series(a), series(b))` and is recorded in
  `missing_legs`. With a relay, the result is wrapped as `_Or(s, relay)`. Cached.
- `needs_link(autonomy)`: True for teleop, and for supervised under the "strict" policy.
- `avoids(autonomy)`: True for supervised under strategic+avoid, or under strategic+bound with a finite bound.
- `restricted(autonomy) = needs_link or avoids`.
- `_look_limit()`: `bound_h` under strategic+bound, otherwise `defer_wait_h`. `_skips_never()`: True for
  strategic+bound with bound_never "strategic".
- `_expected_residual_wait(w, n, step_h)` (staticmethod): `sum(g²)/(2·sum g)` over the cyclic gaps; inf with no
  windows.
- `sample_expected_wait(sid)`, `leg_worst_expected_wait(a, b)`: diagnostic static expected waits (relay-capped,
  mast-aware).
- `route_worst_wait(segs)`: the maximum over drive segments of `_leg_worst_pass(a, b, t0, t1, finite_only)`. Each
  route sample is checked at time `t0 + j/(n-1)·(t1-t0)`, with a relay cap. Tests: DEPOT->BASE segment [10, 14],
  samples linked from hour 100 -> **90.0**; at [120, 124] -> **0.0**; DEPOT->ISRU never linked -> **inf**; with
  bound_never "strategic" -> **0.0** for ISRU and still 90.0 for BASE.
- `could_serve(autonomy, a, b)`: a static check of whether the vehicle can ever drive the leg.
- `plan(sim, job, t_start, realize) -> (dur, km, km_empty, e_wh, night)`: wraps `sim._job_plan`. It applies the
  look-ahead (deferring sets a wake-up; strategic+bound rounds the wake-up up to the hour), then `_apply` per vehicle.
  A planned non-intervention wait above `defer_wait_h` defers the job with a wake at the first link-up. An infeasible
  plan returns `dur = inf`. It reads `sim._last_segk` and `sim._last_segments`, and writes `sim._last_segments[v.id]`.
- `pop_wakes(now) -> List[float]`: future wake times (> now, < H) not yet returned before.
- `_apply(v, segs, ks, realize) -> (new_segs | None, waits)`: segments are `[a, b, t0, t1, load]`.
  * teleop and strict: before each segment, park at `a` until the link is up (`"start"` wait). If the link drops
    mid-drive, park and resume (`"midway"`). Never linked gives `None`.
  * strategic (only when `realize`): k interventions per segment (from `ks[idx]`, Poisson-scaled when
    `intervention_scale != 1`, or Poisson(HAZARD·km) with no table) at sorted uniform `u`. Each waits
    `_sample_wait(a, b, u, ti)`. Never-linked handling is redraw -> None, strand -> `H - ti + 1`, rescue -> `rescue_h`
    (or `_helper_wait`). rescue_scope "any" caps any wait above rescue_h. The wait kind is `"intervention"`.
  * autonomous: unchanged, no waits.
  Tests (`test_comms_engine.py`): leg windows [10,12) and [30,100), segments DEPOT->BASE 5->9 and BASE stop 9->10 ->
  `out[0] == ["DEPOT","DEPOT",5.0,10.0,0.0]`, `out[1][:4] == ["DEPOT","BASE",10.0,32.0]`, `out[2][2:4] == [32,33]`,
  waits `[("start",5,10),("midway",12,30)]`. Supervised-strict gives the same result; autonomous is unchanged. Rescue
  0 gives no wait, `out[0][3] == 14`, `rescues == 1`. Rescue 48 gives a single wait of 48 and
  `summary()["blackout_rescue_vehicle_h"] == 48`. Strand gives a wait ending at `H + 1`, `never_strandings == 1`.
  rescue_scope "any" with rescue_h 0 gives no waits, `out[-1][3] == 22`, `rescues == 3`.
- `_sample_wait(a, b, u, t)`: the sample at index `ids[min(len-1, int(u·len))]`. Sets `self._last_sid`. Applies a
  relay cap. A leg without samples falls back to `series(a, b).wait(t)`.
- `reposition(v, a, b, t0, h)`: `_apply` on an empty single drive.
- Strict operators (B-45): `_op_series(n_ops, dem, extra, t_from) -> _Intervals` (up while the booked demand plus
  `dem` is at most n_ops), `_split_op_waits(waits)` (relabels the parts of a link wait where the link was up as
  "operator"), and `_linked_parts(segs, waits, dem) -> [(t0, t1, dem)]`.
  Tests: bookings (10-20, 1), (15-30, 1), (40-50, 0.5) plus extra (25-35, 1), n = 2, dem = 1: up at 5, down at 16 with
  dt 4.0, down at 27, up at 22 with dt 3.0, up at 32 and 45; `_op_series(2,0.5,[],0)` is down at 16;
  `_op_series(3,1,[],0)` is up at 16. `_linked_parts` on [A stop 0-2, A->B 2-10] with waits start 0-2 and operator 4-5
  gives `[(2,4,1),(5,10,1)]`. `_split_op_waits` with a link up from 3 h: midway 1-6 becomes midway 1-3 + operator 3-6.
- `book_waits(v, waits)`: adds the hours inside the horizon to `wait_h[autonomy]` (or `op_wait_h`), and appends the
  waits, rounded to 4 dp, to `self.waits`.
- `filter_candidates(sim, candidates)`: when every live vehicle is restricted, drops cargo whose origin->dest leg no
  autonomy class could ever serve.
- `note_deliveries(items)`, `set_leg_km(km_of)`, `demand_at(t)`, `next_demand_drop(t)`, `_log_demand(t0, t1, d)`,
  `log_job_passive(t0, t1, demand)`.
- `commit(sim, job, t0, t_end) -> float`: books the waits and the linked operator demand (only the linked,
  non-waiting parts), counts leg uses, and returns the linked demand-hours. Test: with windows [10,12) and [30,100),
  drive 5->9 -> `dh == 4.0`; `demand_at(7) == 0`, `demand_at(11) == 1`, `demand_at(20) == 0`, `demand_at(31) == 1`;
  `wait_h["teleop"] == 23.0`; `hour_demand.max() == 1.0`.
- `finalise()`: the linked share over the horizon for each used leg.
- `outcome_metrics(cargo) -> dict`: keys `prio1_completion_share`, `delay_prio1_p90_censored_h`,
  `delay_prio1_mean_censored_h`, `delay_prio1_p90_censored_is_bound`, `completion_share_bulk`,
  `completion_share_landed`, `delivered_bulk_kg_in_horizon` and `delivered_landed_kg_in_horizon`. The p90 uses
  `np.percentile(waits, 90)` over the priority-1 items ready before H, with censored waits `H - t_ready`. The bound
  flag is set when any censored item lies in the order statistics up to the interpolation's upper index, with ties
  broken censored-first. Tests are in `test_comms_round2.py` (all delivered -> equals the plain percentile and mean;
  a late, short censored wait -> bound 1; completion < 0.9 -> bound 1; delivered after H counts as censored at
  `H - ready`; bulk/landed split, with "return" excluded from landed).
- `summary(cargo=None) -> dict`: the always-present keys are `blackout_wait_vehicle_h`, `blackout_wait_teleop_h`,
  `blackout_wait_supervised_h`, `blackout_wait_autonomous_h`, `blackout_jobs_delayed`, `blackout_jobs_refused`,
  `blackout_jobs_deferred`, `blackout_jobs_avoided`, `operator_peak_demand`, `delivered_kg_in_horizon` and
  `linked_share_by_leg_mean` (1.0 when inactive and unused, NaN when active and unused). Conditional keys:
  `operator_wait_vehicle_h` and `operator_waits` (operators_strict); `blackout_strandings_never_linked` (strand only);
  `blackout_rescues_never_linked` and `blackout_rescue_vehicle_h` (rescue); `helper_*` (helpers); the outcome metrics
  when cargo is given.
- Helpers (B-62): `_load_parking(find)` requires `lunarsim-parking` v1 whose `samples_file` (file, sha256) equals the
  link file's. `_point_wait(w, t)`. `_helper_wait(sid, ti, w_nat)` does first-fit booking over the per-helper
  interval lists and returns the held rover's wait. `_commit_helpers()` and `_helper_summary()`.
  Tests (`test_e21_helper.py`, a parking point 6 km away with LTV at 6 km/h, so 1 h each way, and S = 1):
  `_helper_wait(5,10,100) == 2.0`, then `== 5.0` (queued behind [10,13)), `_helper_wait(5,10,1.5) == 1.5` (natural
  first), `_helper_wait(7,10,inf) == 8760-10+1` (no parking point gives a strand). After commit:
  `(calls,helps,natural_first,unserved,strandings) == (4,2,1,1,1)`, `drive_h == 4`, `park_h == 0`, `service_h == 2`,
  `_helper_segs[0] == [(10,13),(13,16)]`, `delays == [2,5]`. A parking point linked from hour 100 gives
  `_helper_wait(5,10,500) == 91.0` and `park_h == 90`.
- Relay generators: `_relay_intervals(self, p, g, rng)` (uses `self.horizon_h` only). p >= 1 gives `[[0, inf]]`;
  p <= 0 gives empty. Otherwise an alternating exponential process with up-mean `g·p/(1-p)` and gap-mean `g`, first
  state `rng.random() < p`, generated up to `H + 10(up_mean + g)`. Test: coverage 0.8, g 7.67, H 20000 -> up fraction
  0.8 ± 0.03 and mean gap 7.67 ± 15 %. `_periodic_intervals(p, T, rng)`: phase `rng.random()·T`, up for `p·T` every T.
  Test: p 0.25, T 30 -> every interval is 7.5 long, spacing 30, up fraction 0.25 ± 0.005. An unknown gap_model raises.

### Engine integration (must stay compatible)
`engine.py:246-253` (construction, `set_leg_km(world.distance_km)`, `metrics.comms`); `:309-315` (`helpers["from_fleet"]`,
`["class"]`, `["n"]`); `:606-607` plan; `:724-725` demand_at; `:985-997` reposition and book_waits; `:1033-1034`
filter_candidates; `:1046-1047` pop_wakes; `:1055-1056` next_demand_drop; `:1098-1110` `jobs_refused += 1`;
`:1157-1160` commit / log_job_passive; `:1215-1216` note_deliveries; `:1283-1284`; `:1374-1375` finalise;
`:195-196` summary(cargo); `:1456-1461` trace export (`mode, criterion, link_mode, policy, start_h, missing_legs,
waits`). Identity requirement (test): `comms={"mode":"always"}`, and `dte+relay` with coverage 1.0, give results
identical to comms=None after dropping the SUMMARY_PREFIXES columns, and the canonical baseline MD5 is reproduced.

### CLI
`python -m lunarsim.comms [path] [--mode dte|dte+mast] [--legs]` prints the fraction, mean window (days), mean gap
and max gap per criterion.

---

## 8. Data files the module reads
- `data/comms/connecting_ridge/earth_link-v1.json` (2028-2031, 10-min, n = 210384, 182 legs, 17 points, mast present;
  `samples_file` = `earth_link-v1-samples.json.gz`, 2421 samples, 4962 series).
- `earth_link-v3.json` (2032-2050, n = 999360; samples v3: 2421 samples, 5187 series).
- `earth_link-v2-samples(-lite).json.gz` (B-52 lighting routes; read by tools, not by CommsModel).
- `parking-v1.json` / `parking-v3.json` (format `lunarsim-parking` v1; `points[*]` has `kind` "route"|"grid",
  `sample`, `windows`, `base_drive_km`; `samples[sid].top[0].point`).
- Schemas: `lunarsim/schemas/earth-link-v1.schema.json`, `earth-link-samples-v2.schema.json`,
  `parking-v1.schema.json`, `scenario-v1.schema.json` (`comms` object, `start_year` 2028-2046).

## 9. Suspect points in comms.py worth a second look (not test failures)
1. **The default relay coverage and gap do not come from the same source.** `CommsModel` defaults to
   `coverage = 0.8` (`comms.py:698`) but takes its gap from DRM-0 single-relay geometry, 460 min (`:454`). That
   geometry implies coverage 324/784 = 0.41. With p = 0.8 and g = 7.67 h, the implied mean up-time is 30.7 h, which is
   not a single DRM-0 relay. The default periodic `period_h` of 784/60 has the same mix.
2. **`_And` can stall at a zero step.** If both series report a zero-length step (`da == 0` while down), the loop runs
   100,000 iterations and returns `(False, inf)`. That would wrongly mark a leg as never linked (`comms.py:574-583`).
   This is a possible edge case for adjacent windows, which `validate` forbids in files but `_Intervals` built from
   operator bookings do not.
3. `_apply` Poisson draw (`:1160-1161`): both branches of the conditional compute the same value. The code is
   redundant but not wrong.
4. `_point_wait`'s docstring says "2028-2031" but the function also serves v3 (2032-2050). Only the comment is stale.
5. The memo caches in `_Windows`/`_Memo` are keyed by float `t` and cleared wholesale at 50k entries. Correct, but
   the memory use and hit rate depend on the timing.
6. Assumptions the code itself flags as optimistic: the relay sees every route point (no relay terrain mask); the
   helper's own driving needs no link and ignores the dark; rescue_h help does not model the helper's own time.
