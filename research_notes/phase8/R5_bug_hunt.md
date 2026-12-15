# R5: bug hunt in the simulation models

Repo: `C:\Lunar Project`. I only read code; nothing was modified and no tests were run. Line numbers are from the
working tree as of 2026-12-13 at about 16:50. Severity: **H** = changes a published number in default runs;
**M** = changes numbers in opt-in modes or edge cases; **L** = cosmetic, dead code, or a comment that does not match
the code. "Confirmed" means I read the code path end to end. "Suspected" means it depends on data or calls I did not
trace.

The comms interface spec I wrote earlier (`R5_comms_spec.md`, same folder) is kept for reference. The coordinator has
since said `lunarsim/comms.py` exists (1,461 lines, restored at about 16:46 today), so that spec documents the module
rather than a reconstruction.

---

## A. engine.py

### A1 [H, confirmed] A battery charged before a job ends up fuller than it was charged
`lunarsim/engine.py:1119-1124`
```python
need = e_wh / len(job.vehicles)
if need > v.battery_wh:
    dur += (need - v.battery_wh) / (v.cls.charge_kw * 1000.0)   # charges only the deficit
    v.battery_wh = v.cls.battery_wh                              # ...but credits a full pack
v.battery_wh = max(0.0, v.battery_wh - need)
```
**Evidence.** The job waits only for the deficit `need - battery` to be charged, yet the pack is set to full before the
job's energy is taken off. The vehicle therefore leaves the job with `cap - need` Wh it never charged for. If `need`
is larger than the whole pack, the trip should be impossible without charging mid-route, but the code just adds the
charge time.

The same pattern appears in `_abort_job` at `engine.py:1246-1251`.

**Effect.** Battery-limited classes are under-penalised. The size depends on `energy_wh_per_km`. With LTV at
350 Wh/km and a 40 kWh pack (`entities.py:35`), most jobs never trigger the branch, so default runs are probably only
slightly affected. HAUL at 900 Wh/km and long legs are where it matters.

**Fix.** After charging the deficit, set `v.battery_wh = need` and then subtract, so the pack ends at 0. Better:
charge to `min(cap, need + reserve)`. If `need > cap`, either refuse the job or add a mid-route charge stop.

### A2 [M, confirmed] Operator hours and job price include night hibernation, fault repair and charging time
`engine.py:1186` sets `v.hours_operator += dur * operator_demand(v)`. `engine.py:1226` sets
`metrics.operator_hours += dur * demand` when comms is off.

`dur` here already includes the charging time (`:1122`), the fault MTTR (`:1131`) and the whole night of
hibernation (`:1150`, about 106 h). A teleop vehicle caught by the night is therefore charged about 106 operator-hours
for sitting dormant.

`job_cost_usd(job, dur)` at `:1190` prices the job on the same inflated `dur`. Operator capacity (`op_jobs.append((t_end, demand))`
at `:1195`) is also booked through the hibernation, which blocks other teleop jobs.

**Fix.** Track `active_h = driving_h` (before faults and night) and use it for operator-hours, operator booking and
pricing. Keep `dur` for vehicle busy time.

### A3 [M, confirmed] "Driving" hours include charging and road waits
`engine.py:1125`: `driving_h = dur` is taken after the charge time has been added (`:1122`) and after `roads.apply`
waits (`:1113`).

`driving_h` feeds the fault clock (`:1130`, `v.hours_driving + driving_h > v.next_fault_h`) and `v.hours_driving`
(`:1184`). As a result, faults happen during charging, and the MTBF is effectively counted in busy-hours rather than
driving-hours.

**Fix.** Capture `driving_h` from `job_plan` before the battery and roads additions.

### A4 [M, confirmed] Repositioning uses no energy and no operator
`engine.py:978-1016` (`_reposition`):
- It never decrements `v.battery_wh` and never adds to `metrics.energy_kwh`.
- It never books operator demand (`op_jobs` / `comms.commit`), although a teleop empty drive needs a full operator.
- It never checks faults.

Anticipatory staging (`dispatch._anticipate`) is therefore free in energy and operator time, which flatters the
marketplace against the baselines (the baselines do not anticipate). The comms path books the Earth-link waits
(`:997`) but not the demand.

**Fix.** Apply the same battery, operator and fault steps as `_start_job` (`engine.py:1119-1134`), or factor them into a
helper.

### A5 [M, confirmed] Delivery times are interpolated from job duration, not taken from the segments
`engine.py:1201-1205`: `c.t_delivered = self.t + dur * (idx+1)/(len(route) + backhaul)`. The comment calls this
approximate.

`dur` includes charging at the start, the plume hold, fault MTTR and night hibernation, and the job's actual stop
times are already in `self._last_segments`. For multi-stop bundles, early stops get delivery times that are late by a
share of every delay, and a stop reached before nightfall is stamped after the night. This biases `delay_mean_h` and
the priority-1 p90 upward for bundled jobs. That partly penalises the marketplace's bundling, so the bias works
against its result.

**Fix.** Use the end time of the unload segment `[stop, stop, t0, t1]` for each stop from `_last_segments`, shifted by
any delay inserted before it.

### A6 [M, confirmed] The v2 night rule adds exactly one whole night
`engine.py:1145-1152`: if `t_end > next_night_start(t)`, it adds `night_fraction * LUNAR_CYCLE_H` once.

A job (or one stretched by comms waits, which can reach hundreds of hours) that spans two night starts is charged one
night only. The night is added in full even when the job would have finished inside the next lit period anyway; that
is the correct "dormant" semantics for a single night.

`_abort_job` at `:1270-1276` has the same rule.

**Fix.** Loop: while `t_end > ns`, add the night, then recompute `ns = next_night_start(ns + night)`.

### A7 [L, confirmed] `needs_night` is always False
`_job_plan` and `_job_plan_p3` return `False` as the fifth element (`engine.py:591, 688`). The docstring at `:615`
promises `needs_night`. Every caller discards the value with `_`.

**Fix.** Compute it (does any segment fall in the dark?) or drop it from the tuple and the docstring.

### A8 [L, confirmed] Load-dependent energy uses the initial load on every leg
`engine.py:659` (v2) and `:558` (p3) multiply each loaded leg by `(1 + 0.6 * load_kg / cap)`, where `load_kg` is the
starting mass. `onboard` is tracked and decremented (`:663, :563`) but never used for energy. The backhaul leg uses a
flat `* 1.3` (`:676, :578`) regardless of the backhaul mass.

**Fix.** Use `onboard` on each leg and `1 + 0.6 * bh_kg / cap` for the backhaul.

### A9 [L, confirmed] Night speed is decided at departure for the whole leg
`travel_h` (`engine.py:473`) and `_v2_travel_h` (`:599`) apply `night_speed_mult` when the vehicle is dark at the
departure time `t`. A leg that crosses dusk or dawn is driven entirely at one speed. This is acceptable as a modelling
simplification, but it is undocumented.

### A10 [L] Constants
- `LUNAR_CYCLE_H = 29.53*24` (`scenario.py:15`) is correct and uses the synodic month.
- `one_way_latency_s = 1.3` (`scenario.py:82`) against the mean 1.282 s gives an RTT of 2.6 s instead of 2.56 s. That
  is within the orbital range of 1.21-1.35 s, but it should be documented as a rounding or as a high-distance value.
  `parameters.csv:17` repeats it.
- With the default `rtt_s = 5.0`, `DrivingModel.rtt_bin` (`phase3.py:135-137`) is equidistant between the 4 s and 6 s
  bins. The tie-break `(abs, r)` picks **4 s**, so default Phase-3 runs use the faster teleop tables. That is
  optimistic and undocumented.
- `phase3.py:128-129` sets `table_wh_per_km = crr*mass*1.62/3.6/0.95` with a default `crr = 0.1764`. Both imply a
  flat-ground slip of 0.05, but `rover/physics.py:144,181` now uses `FLAT_SLIP_REF = 0.04` and `C_RR_EFF ≈ 0.178`.
  When the table does not carry `c_rr_eff`, the energy ratio `we` (`engine.py:496`) is off by about 1 %.
  **Fix:** import `C_RR_EFF` and `FLAT_SLIP_REF` from `rover.physics`.

---

## B. dispatch.py

### B1 [M, confirmed] The comment "try to shrink the bundle to finish before dark" has no code behind it
`dispatch.py:395-398`:
```python
if night_aware and not _night_ok(sim, v, job):
    # try to shrink the bundle to finish before dark; else leave the vehicle idle
    used.add(v.id)
    continue
```
No shrinking happens. Worse, `used.add(v.id)` removes the vehicle from every later round of this dispatch call. A
vehicle that cannot finish a 10-item bundle before dark is never offered the single item, or a shorter bundle, that
would fit. The bundle's items stay in the pool, so another vehicle may take them, but only that same round's
best-bid vehicle is tried.

**Fix.** On a night failure, retry with prefixes of the bundle (drop the last-inserted items, re-plan with
`_best_route`). Mark the vehicle used only if even `[seed item]` fails. Alternatively, do the night check inside
`_try_bundle` so that night-infeasible insertions are never accepted.

### B2 [H for night-limited fleets, confirmed] Backhaul is added after the night check
`dispatch.py:395` checks `_night_ok(sim, v, job)` on the outbound job. Backhaul is then appended at `:400-414`
(`job.backhaul = bh`) without re-checking.

The engine's `_job_plan` includes backhaul load, drive and unload (`engine.py:666-681`), so the committed job can run
into the dark. `_start_job` then charges a full night of hibernation (`engine.py:1145-1152`) and counts
`night_strandings`. `marketplace_no_backhaul` will show fewer strandings for this reason alone.

The comms and p5 feasibility checks were also done without the backhaul leg (the bid used `Job([v], bundle, route)`).

**Fix.** After building `bh`, re-run `_night_ok` (and the comms and p5 finiteness check via `sim.job_plan`) on the
full job, and drop the backhaul if it fails.

### B3 [L, confirmed] Backhaul selection is first-fit by age, then filtered to one pad
`dispatch.py:405-413`: items are packed by age up to capacity regardless of their destination pad, and then every
item not bound for `bh[0].dest` is discarded. Capacity reserved for discarded items is wasted. An item for the first
pad that would have fitted after them is never considered.

**Fix.** Filter by `dest == pad` before packing, choosing the pad with the most mass.

### B4 [L, confirmed] Dead variable
`dispatch.py:282`: `oldest_wait = sim.t - min(...)` is never used.

### B5 [L, confirmed] The consolidation wake storm is still the default
`dispatch.py:299-301`: with `wake_pending` None (the default), every dispatch call pushes one WAKE per held lane. The
opt-in B-77 dedupe exists, but default runs keep the storm. Results are unaffected; run time is not. This is
documented (B-77).

### B6 [L, confirmed] `central_assign` and `_greedy` do no night check and `central_assign` does no p5 check
`dispatch.py:76-130`: the baselines take jobs that will hibernate. That is probably intended ("status quo"), but the
asymmetry with the marketplace's night-awareness should be stated in the paper as part of the comparison.
`central_assign` also skips the `p5.limited` filter that `_greedy` has at `:90-92`. It relies on `job_plan`
returning inf, which it does (`engine.py:610-611`), so the behaviour is consistent.

### B7 [L] `_try_bundle` compares against a single trip that includes the approach drive
`dispatch.py:200-201`: `separate = _single_job_hours(v, c)` includes the vehicle's empty approach to the pad, while
`new_hours - base_hours` does not. The 0.8 threshold is therefore lenient, and bundles are accepted more readily than
the comment ("cheaper than a separate trip") suggests. This is a design choice, but it should be noted.

---

## C. comms.py (Earth-link model)

### C1 [M, confirmed] `validate()` accepts adjacent windows; the test only passes because of the summary mismatch
`comms.py:115` checks `np.any(w[1:, 0] < w[:-1, 1])`, a strict `<`, so the zero-gap windows `[10,40)` and `[40,45)`
are accepted. `tests/test_comms_data.py:131` labels the code `[10, 30, 0, 5]` "zero gap -> overlapping/adjacent". The
expected error does fire, but only through the summary-fraction branch (`:118-119`), because the hand-edited code no
longer matches its summary.

`illumination.py:68` uses `<=` and does reject adjacency, so the two validators are inconsistent.

**Fix.** Use `<=` in `comms.validate` and `validate_samples` (`:157`), which also means `g >= 1` for every gap after
the first. Add a test where the summary is consistent.

### C2 [M, suspected] `_And` can stall at a zero step and report "never linked"
`comms.py:574-583`: when one series is down with `dt == 0`, which happens when both series change at the same
instant, `step = max(0, 0) = 0`. The loop spins for 100,000 iterations and returns `(False, inf)`.

`_Intervals` built from operator bookings (`_op_series`, `:1198-1216`) can produce exactly abutting intervals, and
`_apply` wraps `_And(series, self._op)` (`:1121`). A teleop job could then be refused as never linkable
(`jobs_refused`).

**Fix.** `e += max(step, _EPS)`, as `_apply` already does with `dt = max(dt, _EPS)` at `:1143`. Also merge adjacent
intervals in `_Intervals.__init__`.

### C3 [M, confirmed] The default relay coverage and gap come from different sources
- `comms.py:698`: the default `coverage` is 0.8.
- `comms.py:454`: `DEFAULT_RELAY_GAP_H = 460/60` comes from one DRM-0 relay that sees the pole 324 of every
  784 min, which is a coverage of 0.41.

With p = 0.8 and g = 7.67 h, the implied mean up-time is 30.7 h. That matches neither one DRM-0 relay (5.4 h up) nor
the comment's "RC 3.1 T ~ 30 h" with the right gap. `regimes.py:228` reuses `DEFAULT_RELAY_GAP_H` with the
regime's own coverage.

**Fix.** Document the parametric relay as "coverage p with DRM-0 gap length", or derive `g` from `(1-p)*T` for a
chosen period T, as the periodic model does at `:704`.

### C4 [L, confirmed] The Poisson draw computes the same value on both branches
`comms.py:1160-1161`: `self.iv_scale * HAZARD * km if self.iv_scale != 1.0 else HAZARD * km`. This is dead code.

### C5 [L] Stale docstring
`_point_wait` (`comms.py:769`) says "2028-2031", but the function also serves the 2032-2050 v3 files.

### C6 [L, confirmed] `plan()` sets wake-ups during non-committing (bid) evaluations
`comms.py:1055-1061`: the look-ahead deferral adds to `self.wakes` even when `realize=False`. Every bid the
marketplace evaluates for an avoided route schedules a WAKE event. The results are correct (the extra wakes are
no-ops), but this is a source of wasted dispatch calls. The B-57 hour-rounding already mitigates it for
strategic+bound only.

---

## D. illumination.py

### D1 [M, confirmed] Illumination with a comms start year after 2031 crashes
`engine.py:260` passes `comms_start_year = sc.comms["start_year"]`. `illumination.py:116` then calls
`year_start_h(start_year)`, which raises for anything outside 2028-2031 (`comms.py:479-480`).

Comms supports 2032-2046 with the v3 link file (B-63). A scenario that sets both `illumination` and a comms
`start_year` of 2032 or later therefore fails with "comms start_year must be one of (2028, ...)". The sun-link file
only covers 2028-2031 (`sun-link-v1.schema.json`: "hourly 2028-2031").

**Fix.** Either validate the combination with a clear message, or build a v3 sun-link file and use
`file_year_start_h` as comms does.

### D2 [L, confirmed] False dark at the seam of the repeated series
`illumination.py:149`: windows are tiled as `[w, w + n]`, but a window ending at `n` and the next one starting at `n`
(a site lit across 1 January 2032) are not merged.

`next_dark(t)` inside that window therefore returns `n - t0`, a spurious nightfall, while `lit(n - t0)` is True. A
non-night vehicle refuses a job that crosses the seam (`dispatch._night_ok` / `engine._reposition`). This matters only
if `t0 + horizon > n`, that is, a start year of 2031 and a horizon longer than 1 year, or `start_h` near the end.

**Fix.** Merge touching intervals after tiling.

### D3 [L] A missing leg falls back to the reverse direction, then to the endpoint intersection
`illumination.py:138-142`. This is reasonable, but the intersection of the two endpoints' lit windows says nothing
about a shadowed valley along the route. `missing_legs` records it; it should be reported in the run summary.

---

## E. lander / rover / atc physics

### E1 [L, confirmed] `sphere_range` returns inf for bound orbits faster than circular speed
`atc/ejecta.py:212-219`: `den <= 0` happens whenever `v² >= V_circ²(1+u²)`, that is, at speeds of about 1,677 m/s and
above at shallow angles. The function then returns `inf` ("never lands"). Below escape speed (about 2,373 m/s), the
path is a bound ellipse that lands on the far side, and the correct distance is `2R(π + atan(u/den))`.

`v_max = 2380` (`:166, 309, 378, 937`) is just above escape speed (`sqrt(2 g R) = 2,372.6` m/s with g = 1.62), so
the top speed band is unbound anyway. Local keep-out results are unaffected because both answers are "far away".
Only diagnostics that use `sphere_range` are affected.

**Fix.** Return `2R(π + atan2(u, den))` for `den < 0` and the speed is below escape; return inf only above escape.

### E2 [L] Gravity is defined five times
`lander/classes.py:15`, `rover/physics.py:18`, `atc/safety.py:44`, plus literal 1.62 at `phase3.py:129` and
`vv5.py:520`. All are consistent (1.62; GM/R² = 1.624). NTRS 20260001760 uses 1.63.

**Fix.** Use one constant module.

### E3 [L, confirmed] Lander and rover physics checks pass
- `lander/physics.py`: thrust direction, mass flow `T/(Isp g0)` with g0 = 9.80665, partial last-propellant step, and
  touchdown interpolation are all correct. The constant-acceleration step holds the mass at the start-of-step value
  (`ax = thrust/s[M]`), which is a first-order error of `mdot dt / m`. That is negligible at dt = 0.1-0.2 s.
- `rover/physics.py`: the `C_RR_EFF` calibration checks out: `58.5*3.6*0.96/(700*1.62) = 0.1783`. The bicycle model
  is consistent, with heading 0 = +y and `x += v sin psi`. The grade work does not regenerate downhill, which is
  documented.

### E4 [M, documented elsewhere] Parameter mismatches flagged by the research-notes review
- `data/parameters.csv:23` (written by `experiments/export_datasets.py:53`) cites "Apollo LRV-derived ~95 Wh/km",
  but the notes and the code use 58.5 Wh/km (`rover/physics.py:180`).
- LTV at 350 Wh/km with a 40 kWh pack (`entities.py:35`) gives about 114 km per charge. NASA gives 10 km per charge
  and 6 km/day uncrewed (`research_notes/Lunar ATC/vehicles_comms_internals.md:810`).
- The MICRO class runs at 3 km/h (`entities.py:44`), but the HL-MAPP source says 3 m/s, so this is a possible unit
  slip.
- The radio default is a 5 km reach with zero clearance (`atc/radio.py`), but the smooth-Moon horizon for 1 m
  antennas is 3.73 km.

---

## E+. More findings from the model and physics review agent
Items marked "confirmed" I checked again myself; the rest are the agent's reading.

- **E5 [M] Idle vehicles recharge in the dark and anywhere** (`engine.py:816-819`). Any idle vehicle gains
  `charge_kw` per hour even during the lunar night and with no charger at its site. This is wrong for solar-charged
  classes that cannot work at night.
  **Fix:** charge only when the site is lit, or only at the sites that have chargers (BASE, POWER).
- **E6 [M] Vehicle energy figures disagree by large factors.**
  - The LTV runs at 350 Wh/km with a 40 kWh pack (`entities.py:35`).
  - The traction model gives about 134 Wh/km at 1.6 t (`rover/physics.py:181-193`).
  - `atc/vehicles-p5.json:23,48` sets LTV packs of 758 Wh and 585 Wh ("10 km range × flat traction"), roughly 50
    times smaller than `entities.py`.
  - Phase 3 rescales the table energy by 350/133.7 ≈ 2.6 (`engine.py:496`).

  One consistent energy basis is needed.
- **E7 [L, latent] Teleop moving speed goes negative.** `teleop_move_kmh = 3.80 − 0.0625·rtt`
  (`rover/physics.py:57-58`, and JS `site/src/rover/physics.js:17`) is not clamped. It reaches 0 at an RTT of 60.8 s
  and is negative beyond that.
  **Fix:** `max(v_min, …)`, or the move-and-wait law that `engine.py:45` uses.
- **E8 [L] The handling multiplier `1 + 0.25·RTT` is extrapolated far past its data** (`engine.py:48,448`). It is
  fitted on RTT 1.5-3 s, but the web slider reaches 60 s, which gives 16 times the load time.
- **E9 [L] `split_rtt` can store an unphysical one-way latency** (`config.py:130-149`). An RTT of 3.0 s gives a
  one-way time of 0.3 s. Only the sum is used by the engine, so only stored values are affected.
- **E10 [M] The sun is fixed at 1.5° elevation for every azimuth** (`terrain.py:43`, docstring `:26-27`). This
  elevation drives the shadows, the A* lighting cost, the driving tables and the routes. It is close to the annual
  maximum (about 1.54° at the pole, about 2.1° at 89.44°S), so cast shadows and the share of driving in shadow are
  underestimated.
- **E11 [L, suspected] The synthetic sun azimuth may increase with time when it should decrease**
  (`phase3.py:143`, `scene.py:86`). It is also not synchronised with the real-sun `illumination` when that is on
  (`engine.py:486`), and `scene.py:25-27` pairs it with the real Earth track. I did not check this against the
  ephemeris.
- **E12 [M] The v2 night model has several mismatches.**
  - The comment at `scenario.py:80` cites a site 90-94 % lit and a 120 h design target, but the value 0.15 means
    85 % lit and a 106 h night.
  - All sites go dark at once.
  - **Confirmed:** `world.py:29,148` defines `night_dark` (the PSR site), but nothing ever reads it, so solar-only
    vehicles serve the shadowed PSR site in "daylight".
  - The docstring of `next_dark` (`engine.py:433`) says "t if dark now", but in v2 it returns the next night start.
- **E13 [L] The same LTV has two autonomous speeds:** 6 km/h in v2 (`entities.py:35`) and a 9 km/h cap in the Phase-3
  tables (`rover/physics.py:40`), with `ref_speed/speed_kmh` = 1 (`engine.py:491`).
- **E14 [L, confirmed] Doc and code disagree on the learned-bid input size.** `atc/learned.py:4` says the MLP is
  "12-32-32-1" and `:101` says "(12,)", but `FEATURES` has 13 entries (`:37-39`).
- **E15 [L] `lander/env.py:295`:** the observed thrust-to-weight uses the nominal `t_max_n` and ignores the
  per-episode `thrust_scale`.
- **E16 [L] `world.py:33-37`:** the slope penalties are symmetric, so downhill costs as much as uphill.

## F. Open items from the code review that I confirmed still present (see `R5_internal_digest.md` §3)
- `lrip/codec.py:266`: `seq & 0xFFFFFFFF` with no wrap rule.
- `atc/smap.py:175`: `Contribution.hazard` is never read by `submit()` (`:187-206`).
- `nn/baselines.py:227-253`: `detect()` still counts alarms already on at event onset. `onset_context` reports the
  corrected figure alongside.
- `nn/train.py:44`: literal `torch.set_num_threads(2)`. `train.py:147`: only `UnpicklingError` is mapped to the
  friendly message.
- `lrip/codec.py:68-70`: the zero-key warning covers only the MAC key and repeats on every call.

## G. Priority order for fixes
1. A1 (battery), B2 (backhaul after the night check), A2 (operator-hours and price inflated by hibernation): these can
   move headline E-numbers.
2. B1 (no bundle shrink, vehicle dropped), A4 (repositioning free), A5 (delivery interpolation): these bias the
   mechanism comparison.
3. D1 (crash for 2032+ with illumination), C2 (`_And` stall), C1 (validator adjacency), A6 (multi-night).
4. The rest.
