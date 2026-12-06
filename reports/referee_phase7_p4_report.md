# Internal referee report on the P4 extended technical report (5 December 2026)

Read: `paper/p4/paper.html` in full (the assembled text), with its sources `part1_front.html` to `part5_back.html`,
`build_p4.py`, `report_p4.py`, `article/build_article.py`, the four results files, `paper/atc/PREREG7.md` sections
1 to 19, `lunarsim/atc/ejecta.py` (docstring and the envelope routine) and `reports/referee_phase7_p4.md`.
Nothing was edited; no build, test suite or simulation was run. "Verified" means checked against a file key or by
my own calculation; "by reading" means my judgement from the text.

## Verdict

The report is sound in its verdicts and its numbers. Every hypothesis verdict and every headline number that I
checked agrees with the results files, the failed check is reported as failed, no place is called safe, shielded or
protected, and novelty is claimed only as "we found no". Propositions 1 and 3 are correct as mathematics, and the
statement of Proposition 2 is correct. It is not ready as it stands: three statements are wrong as written
(the speed-band corrections (a) and (c) are stated without the range condition they need; two sentences of the
plain-language summary hold in the 0-6 degree band only and do not say so; one verification row contradicts
Table 8), the proof of Proposition 2 has a gap, and some choices made after a result was known are not labelled.
No finding changes a verdict or a number of the map.

Findings: 3 must-fix, 6 should-fix, 14 minor.

## What I checked

- Section 3.1 line by line: equations (1) to (13), the three propositions, their proofs, the one-speed form, the
  three corrections, the bound between stations, Table 3. Scripts of my own (numpy, in the scratchpad):
  - Proposition 1 and Table 3: brute force on a plane over 4,000 launch slopes and 44,000 speeds for the wall
    10 m at 200 m in the four bands.
  - Proposition 2: 3,373 paths of equation (2) on the sphere (10 to 2,380 m/s, 0 to 20 degrees, launch at 0 and
    500 m) followed to their return to the sphere; and whole conics, ground ignored, for 1,500 to 2,380 m/s.
  - Proposition 3 with (a), (b), (c): 240 cases against a search over a grid of slopes and speeds that follows each
    path station by station; then 16,400 cases (300 random profiles of 5 to 120 stations; speed bands 10-2,380,
    100-2,380, 0.5-2,380, 10-800 and 40-300 m/s; four bands) against a search over 40,001 slopes.
  - Corrections (a) and (c) at a launch point above a drop of 4,000 m, with and without their range condition.
  - The bound between stations: the exact conic at 1,400 to 2,380 m/s and 0 to 20 degrees.
  - The module's `envelope` (imported, read only) against my own reading of the text on 9,600 station cases.
- The docstring of `lunarsim/atc/ejecta.py` against the text of Sections 3.1 and 3.2.
- Headline statements (key points, abstract, plain-language summary, Tables 41 and 42, conclusion) against the
  report's own tables and against the files. Values checked directly in the JSON files (all agree unless a finding
  says otherwise):
  1. H17 "partly" under every reading (`E61.hypotheses.H17.registered_rule_gives`, `E60.hypotheses.H17`).
  2. H18 "not testable" (`E61.hypotheses.H18.registered_rule_gives`).
  3. H19 "not supported", one clause of three (`E62.hypotheses.H19.registered_rule_gives`, `clauses_supported` = ["a"]).
  4. H23 "not supported" under both sight-line readings (`E60.hypotheses.H23`).
  5. `E60.checks.wall.map.pass` = false; three rows 1.01, 1.31, 1.46 cells short; `rays_largest_difference_m` 5.49.
  6. Road closed 1,093.53 against 527.99 km h, difference 565.5 [550.8, 580.8] (`H19.b`); ratio 2.07.
  7. Registered count 7.77 against 172.97, difference -165.2 [-189.8, -140.6] (`H19.c`).
  8. Second count 17.43 against 172.97, difference -155.5 [-179.0, -132.2]; added 9.67, at the shelter 9.53, sent
     there 9.07; 9.92 and 22.27 times fewer (`E62.direct_path_steps_sites_by_E60`).
  9. Delay, first phase: +0.091 h [-0.207, 0.456], ratio +0.56 % with 90 % interval [-0.94 %, +2.63 %] (`H19.a`).
  10. Delay, second phase: +0.877 h [0.176, 1.900], ratio +6.16 %, 95 % [1.51 %, 11.11 %], 90 % [2.01 %, 10.27 %]
      (`E62.pairs`, MB-2, x1, 1,000 m).
  11. Delay, third phase: -0.628 h [-2.730, 0.660], ratio -4.17 %, 95 % [-17.87 %, +4.91 %], 90 % [-15.34 %, +3.99 %].
  12. Same landings, first phase: 27 seeds, -0.075 h [-0.298, 0.086].
  13. Shares within 1,000 m, 2 m asset: 0.0102 and 0.15105 (0-3), 0.00319 and 0.00242 (0-6); within 3,000 m 0.07066,
      0.01292, 0.28426, 0.2192 (`E60.baseline.<pad>.area_share_no_direct_path.registered`).
  14. One touchdown point 0.22498 and 0.28489; no terrain error 0.01249 and 0.18929; no stand-off 0.15182.
  15. Watch points: 7,824 cells; 80 and 25 (pad A), 1,185 and 19 (pad B); 130 (541.5 m, 130 above the cone, 81 with
      link) and 503 (297.3 m, 501, 258); 1,344 cells above the cone at pad B.
  16. Fixed sites: 2.038 m (science site, pad A, 0-3); 5.267, 12.006, 23.949 m (pad B, 0-6).
  17. Candidates: 152 / 65 / 9 / 0 of 296; 1 within 1,000 m; 1,156 of 2,072 pairs; medians 0.25921 and 0.03748;
      16 candidates below pad A; five candidates 806 to 985 m failing only at ISRU and PSR (recomputed from
      `E60.candidates.critical_height_m`).
  18. C+03-08: route 929.0 m (924.3 to 936.0), straight 854.4 m, slope 3.879 degrees; C-20-07 at 2,299.3 m.
  19. Route factor median 1.0995, largest 1.416; 71 candidates within 1,000 m by route (recomputed).
  20. Pads used up: 2,495.6 and 2,727.1 m at k = 14; landings 10, 7, 7 and stays 6, 4, 4.
  21. Engine: 2 km against 1 km +3.465 h [2.023, 5.395], +25.0 % [13.2 %, 47.0 %]; 25 seeds +18.0 % [10.1 %, 31.4 %].
  22. Berms: flat rule 11.85 m; scans, Table 33 against Table 34 (largest per band agrees).
  23. Verification rows: 44, of which 30 belong to P4 and 30 pass (`vv_phase7.json`).
  24. E60 run time 11,188 s and peak 679.6 MB; 70,688 cells on the sphere; 592 road samples, 590 and 548 in range.
  25. Closure places: 583 road samples, 58.3 km; 58.2 and 45.1 km closed at 0-6; shelters PSR (3,110.8 m) and BASE.
  26. Kilometres +64.35 (+60.7 %), sheltering 33.13 against 12.12, +21.0 [18.0, 24.1].
- The registration: the sentences quoted in Sections 3, 4 and 6.4 against PREREG7 (they match), and Table 6
  against sections 9, 10, 16, 17, 18, 19. The commit order agrees with the report for section 17 (7fd62f4, before
  the E62 results in 2f98fb8) and section 19 (4a68631, before the second count in bd72ecd).
- Framing: every use of safe, protect, shield and shelter; every "we found no"; the statements of shares.
- Internal consistency: all references to sections, tables, figures and equations; arithmetic inside the tables
  where a row can be recomputed from another (Tables 3, 8, 9, 18 against 19, 26 against 30, 31 against 32, 33
  against 34, 37 against 38 and 40); the count of sources (59, of which 5 own and 12 abstract or title only).

## What I did not check

The figures as images; the cited sources and the quotations from them; Tables 1 and 2; the article edition; the
engine, the closure class and the run tables (`E61_runs.csv`, `E62_runs.csv`); the bootstrap intervals (read from
the files, not recomputed); most cells of the long tables beyond the spot checks above; the tests (not run);
`PLACEHOLDERS.md`; the terrain data; whether the order of work inside one commit was as the report says (tool and
results of E60, and of E62, are in one commit each).

## The three propositions

**Proposition 1 (the wall): correct.** Every step of the proof holds: the condition c <= (u d - H) / d^2, the bound
y >= H x^2 / d^2 - u x (x - d) / d, the step to tan(theta), the roots, equations (5), (6), (7), and the case
d tan(theta) <= H. The remark that the proof does not use the sign of c is right, and so is "otherwise they
understate the region". Brute force gives 4,153.4, 181.6, 61.6 and 31.9 m for the ground and 4,114.9, 161.5, 51.8
and 26.3 m for a 2 m asset, against 4,153, 181, 62, 32 and 4,115, 161, 52, 26 in Table 3; the lowest path is found
at the upper angle and at 259.7, 54.5, 32.3 and 24.2 m/s. Equation (9), the least speed over the wall (18.5 m/s
here) and the numbers of the first paragraphs (645 m, 10.3 km, 0.29 m, 2.6 m, 1.68 km/s, 53, 105, 213, 364 m)
are right.

**Proposition 2 (the launch cone): the statement is correct, the proof has a gap** (finding S1). Numerically the
path never rises above its launch tangent: the largest value of path radius minus line radius over 3,373 paths is
-4e-9 m, and over whole conics the distance w stays negative.

**Proposition 3 (the lowest path): correct.** The half-plane form (11), the fall of beta with distance and the
proof are right. With the corrections as the text states them, my formula and the search agree in all 16,400 cases
in the three branches (lowest path at the upper angle: 7,457; slowest speed at the lowest clearing slope: 5,425;
slowest speed at the upper angle: 150): the search never finds a path lower or higher than the formula gives, and
the formula is lower than the search by at most 4.4 mm, which is one step of the slope grid times the distance.
- **(a)** is right for the registered band and for every sweep, and needs a condition (finding M1).
- **(b)** is right, including the claim about the two candidate paths: with G(u) the slowest-speed line and F(u)
  the terrain bound, the set where the slowest path clears every station is one interval that contains the upper
  slope, F is rising below it, and G is convex on it, so the highest 1/r at the target is at one of its two ends.
  The wording of the lower end is off (finding N1).
- **(c)** is true only under a condition (finding M1).
- **The bound between stations** is right for the registered band: the largest dip of the exact conic below its
  chord over 5 m is 1.27e-6 m (2,380 m/s, 20 degrees), under the stated 1.8e-6 m. The speed at which the height
  turns convex is stated loosely (finding N3).
- **The docstring** says what the text says, with three differences: it states the range condition that the text
  leaves out (M1), it gives the lower slope as max(u_1, 0) (N1), and it gives places "inside the circle plus the
  eroded radius" a direct path by definition where Section 3.2 says "inside the circle" (N14). The module's
  `envelope` gives the same critical heights as my reading of the text in all 9,600 cases (7,523 with a finite
  value, 3,630 above zero; no difference), with speeds from 10 and from 60 m/s, no terrain error and no stand-off.

## Must fix

**M1. Corrections (c) and (a) are stated without the range condition they need.** Verified.
Where: Section 3.1, "(c) The highest path at the target is the fastest one at the upper angle", and "each exact"
(`part3_methods.html` line 89); Table 42, "with three exact corrections" (`part5_back.html` line 70).
What is wrong: at a fixed speed v the height at ground distance s is highest at the slope v^2 / (g s), not at the
upper slope, once s > v^2 / (g tan(theta)). Beyond that distance the fastest path at the upper angle is not the
highest path of the band, and a path at a lower angle can clear a station that the path at the upper angle does
not, so the "only if" of (a) fails as well.
Evidence: launch above a drop of 4,000 m, v_max = 30 m/s, 0-20 degrees, s = 2,000 m (limit 1,526 m): the fastest
path at the upper angle is at -3,341.4 m and the highest path of the band at -3,314.7 m, launched at 15.5 degrees;
at s = 1,000 m the two agree. With one station at 2,000 m raised to -3,330 m, the test of (a) says that no path
passes and a search finds one, at a lower angle. On a plane the condition is s < v_max^2 / (g tan(theta)); on the
sphere it is tan(psi / 2) <= r0 v_max^2 / (2 g R^2 tan(theta)), which is 4,252 km for 2,380 m/s at 20 degrees and
1,052 km for the 10-800 m/s sweep, so no number of the report is affected. The docstring states the condition
("while s < v_max^2 / (g U); the functions below refuse a longer range") and `Params.check_range` enforces it;
the report does not.
Correction: add to (a) and (c) "for a target nearer than v_max^2 / (g tan(theta)) on a plane, which on the sphere
is about 4,250 km for the registered band and over 1,000 km in every sweep; the code refuses a longer range", and
write "exact within that range" in the sentence before (a) and in Table 42.

**M2. Two sentences of the plain-language summary are true in the 0-6 degree band only and do not say so.** Verified.
Where: plain-language summary, "A pad from which the whole base cannot be reached exists, but it is more than two
kilometres away" and "We found no place from which a rover could film a landing without standing in the direct
spray" (`part1_front.html` line 45).
What is wrong: in the 0-3 degree band the report itself gives a pad 929 m away by route under which every fixed
site has no direct path (Table 27, `E61` C+03-08), and 130 cells at pad B that see the touchdown point and have no
direct path, 503 by the other reading (Table 22, `E60.baseline.PAD_B.watch_points["0-3"]`). The summary names no
band. "Cannot be reached" also drops the word "directly", two sentences after the summary has explained why that
word matters.
Correction: "If stones leave up to 6 degrees above the ground, a pad from which no stone can fly straight to any
part of the base exists only more than two kilometres away ..., and we found no place from which a rover could
film a landing without standing in the direct spray. If nothing leaves above 3 degrees, one such pad lies within a
kilometre and one of the two pads has such places."

**M3. A verification row in Table 15 contradicts Table 8.** Verified.
Where: Table 15, row J2 "wall, worst case": "Three walls (...), every band the wall does not fill, assets of 0, 2
and 4 m: the largest gap to the closed form | 0 | 4.89 | 5 m | passed" (`report_p4.py` line 705 prints the row's
`name` and not its `basis`).
What is wrong: Table 8 gives 5.49 m for the 10 m wall at 200 m in the 0-3 degree band with a 4 m asset, a band
that this wall does not fill, and 5.49 m is above the row's tolerance of 5 m. The row passes because it leaves
out the three cases whose region ends beyond 2,000 m.
Evidence: `vv_phase7.json`, J2 "wall, worst case", `basis`: "30 cases with a shadow that ends within 2,000 m";
`E60.checks.wall.rays`: 10 m at 200 m, 0-3, 4 m: `difference_m` 5.49, `within_one_station` false;
`rays_pass_one_station` false. The text of Section 5.1 reports the 5.49 m correctly.
Correction: print the basis in the row ("the 30 cases whose region ends within 2,000 m") and add in the caption or
the paragraph below that the three longer cases are in Table 8 and one of them is 5.49 m, beyond one station.

## Should fix

**S1. The proof of Proposition 2 does not cover the whole flight, and Table 42 states its assumption too weakly.**
Verified (the statement holds; the step does not follow).
Where: Section 3.1, "which is negative for as long as the grain has not crossed the parallel line through the
Moon's centre. So w decreases from zero and stays negative for the whole flight" (`part3_methods.html` line 69);
Table 42, "Assumes only that gravity points to the Moon's centre" (`part5_back.html` line 69).
What is wrong: the argument shows w < 0 only until the grain crosses the line through the Moon's centre parallel to
the launch tangent. A grain near or above the circular speed, which the registered band contains (1,678 to
2,380 m/s), crosses that line after about a quarter of the way round the Moon without meeting the sphere; beyond it
the second derivative of w is positive and the argument says nothing. For a central force that is not inverse
square the claim is false over a whole flight (a precessing orbit crosses its earlier tangent lines), so "only that
gravity points to the centre" is not enough.
Evidence: my calculation; whole conics of equation (2) at 1,500 to 2,380 m/s keep w < 0, so the proposition stands.
Correction: add one sentence: "After that the grain is on a conic with the Moon's centre at a focus, which is a
convex curve and lies on one side of each of its tangent lines; inside a terrain tile the grain never reaches that
line." In Table 42: "Assumes the path of equation (2): inverse-square gravity towards the Moon's centre and nothing
else."

**S2. Equation (13) and Table 35 use three different distances, and the first row of the table contradicts its
last rows.** Verified.
Where: Section 3.6, "must have the height Hb = (2 rho + f) tan(theta) + epsilon" (`part3_methods.html` line 161);
Table 35 and its caption (`report_p4.py` lines 441 to 446); Section 5.6 and Section 6.3, "a berm of 6.1 m serves
a landing circle of 22.6 m radius ... and one of 2.5 m a circle of 5.5 m".
What is wrong: (i) by the report's own launch geometry a path starts on the eroded rim, 5 m from the touchdown
point, so the inner face of the wall is 2 rho + f - 5 m from the farthest launch point, not 2 rho + f; equation
(13) is high by 5 tan(theta), which is 0.26, 0.53, 1.06 and 1.82 m in the four bands. (ii) The row "Wall needed,
landing at the pad centre" (0.76, 1.03, 1.56, 2.32 m) is not equation (13), which gives 0.92, 1.34, 2.20 and 3.41 m
for rho = 0; it is 5 m x tan(theta) + epsilon. (iii) In the 0-20 degree band the first row says that 2.32 m
suffices for a landing at the centre and the fourth row says that a wall of 2.5 m serves a circle of 0.0 m.
Evidence: `E61.berm.flat_ground_rule.what`: "with a landing at the pad centre the wall is met at the first 5 m
station (5 m from the eroded rim), so the rule there is 5 m x tan(band) + terrain error"; `E61.berm.geometry.stations`:
"the wall acts at the station that falls on it: up to 5 m beyond its inner face"; the centre scans at pad B (1.00,
1.25, 1.75, 2.50 m) are the 5 m rule rounded up to the 0.25 m step, and the scan at pad B in the 0-6 degree band
(11.50 m) is below the 11.85 m of equation (13).
Correction: state one rule. Either write equation (13) as (2 rho + f - e) tan(theta) + epsilon with e the eroded
radius, plus "up to one 5 m station more in the routine", or keep it and call it an upper value; compute all rows
of Table 35 with the same rule, or say in the caption which row uses which; recompute the 22.6 m and 5.5 m with
it (with e = 5 m they become about 25 m and 8 m).

**S3. "Road samples" are counted in two ways, side by side.** Verified.
Where: Section 5.7, "a direct path reaches 590 of the 590 road samples within the range limit of pad A ... In road
length, the terrain rule closes 58.2 km of 58.3 km" (`part4_results.html` line 182); Table 36, "58.3 km of road in
583 samples"; Table 23, Table 7 and Section 6.3 use 590 and 548.
What is wrong: 590 samples in range of one pad cannot be part of 583 samples in all. The 592 "road samples" of E60
include the nine end points of the legs, which are the seven sites and the two pads; E62 lists those nine as sites
and counts 583 road samples.
Evidence: `E60.design.road_samples.count` 592 and `tools/atc/run_e60.py` `road_samples()` (every sample of the legs,
end points included); `E62.places`: `places` 592, `road_samples` 583; `tools/moonbase/run_e62.py` line 109.
Correction: say once, in Section 3.5 or at Table 23, that E60's 592 samples include the nine site and pad points
at the ends of the legs, and that the closure experiment counts those as sites and 583 samples (58.3 km) as road.

**S4. The delay differences of Section 5.7 carry 95 % and 90 % intervals in one paragraph, and only one is
labelled.** Verified.
Where: Section 5.7, "+6.2 % [+1.5 %, +11.1 %]" and "-4.2 % [-17.9 %, +4.9 %]" (`part4_results.html` line 199).
What is wrong: these two are 95 % intervals; the same paragraph gives the first-phase values with 90 % intervals
and says so, and Table 38, to which the paragraph points, prints the 90 % interval for all three (+6.2 %
[+2.0 %, +10.3 %]; -4.2 % [-15.3 %, +4.0 %]). A reader who compares finds different numbers for one quantity.
(The earlier referee asked for the 95 % interval to be printed; it is, but without its level.)
Evidence: `E62.pairs`, MB-2 and MB-3, x1, 1,000 m: `ratio_lo`, `ratio_hi` against `ratio_lo90`, `ratio_hi90`.
Correction: write "(95 % interval; Table 38 gives the 90 % interval that the equivalence test reads)" at the first
of the two, or give Table 38 a column with the 95 % interval of the relative difference.

**S5. Choices made after a result was known, or outside the registration, that Table 6 does not list.** Verified
against the files for (a) and (b); by reading for (c) and (d).
Where: Table 6 (`part3_methods.html` line 249), Table 4 caption, Sections 3.2, 4.5 and 5.7.
(a) Table 6 says the numerical choices of the map (touchdown points, directions, cell) were made "in the code,
before the tables of E60 were computed", and the caption of Table 4 says the same. The file says more:
`E60.definitions.dated`: "The numerical choices (touchdown points, azimuths) were set after a convergence run on
the two baseline pads, which is reported in checks.convergence." That run gives the headline shares at 1 to 127
touchdown points (Table 13), so the number of touchdown points was chosen with those shares in view; at the 61
chosen the share at pad B is 15.10 %, at 127 it is 14.82 %.
(b) The ends of the speed sweep (0.5, 100, 800, 1,000, 2,500 m/s) are in no section of the registration.
PREREG7 section 2 said the swept bands would be "fixed in the Definitions block before the first map is computed";
section 10 does not hold them, and `E60.parameters` gives them the status "assumed". The key point "the result
rests on the slowest grains of the speed band" is read from the 100 m/s row of this sweep.
(c) The sorting of vehicle-steps by what the vehicle was doing (Table 40, Figure 14c, "What the steps are says
more than their number", "That is a limit of the engine, not of either rule") is not in PREREG7 section 17.6,
which defines the count, the vehicle-hours and the count at the instant only. `E62.definitions.counters` holds it,
under `registered_in` "PREREG7 section 17".
(d) The second pairing on the seeds with the same landings is stated in Section 4.5 as part of the design. For E61
it is in `E61.definitions.engine`; for E62 it is not in section 17, and `E62.definitions.pairing` calls it
"(a description)".
Correction: add four rows to Table 6 with what is true of each (when it was fixed, "not in the registration"), as
was done for the launch-cone share; in the row on numerical choices write "set after a convergence run on the two
baseline pads (Table 13)"; label Table 40 and the same-landings values as descriptions.

**S6. The step from "sees the launch point" to "must stand above the cone" is credited to Proposition 2, which
proves the converse.** By reading.
Where: Section 5.4, "This is what Proposition 2 predicts: a place that sees the launch point and has no direct
path from it must stand above the cone" (`part4_results.html` line 101).
What is wrong: Proposition 2 says that a place above the cone has no direct path. That a place below the cone
which sees the launch point has one is the argument of Section 3.5 ("is reached by the fastest grains along a
nearly straight path"), which is not proved, and the report's own count has two exceptions (501 of 503 in the
lander-body reading).
Correction: "This agrees with Proposition 2 and with the argument of Section 3.5: ... all 130 stand above the cone,
and 501 of the 503."

## Minor

**N1. Correction (b): the lower end of the interval is described the wrong way round, and two edge cases of
Proposition 3 are silent.** Verified. Section 3.1, "the lowest slope at which a path of that speed still grazes no
terrain" (`part3_methods.html` line 89). At that slope the path does graze a station; and the slope is not below
zero. The docstring has it right: "u_L = max(u_1, 0), where u_1 is the largest lower root". Write "the lowest
slope, not below zero, at which a path of that speed still clears every station (it grazes one)". Proposition 3
also does not say what holds when A*(U) is not positive (a station above the launch cone: no path of the band
passes, at any speed) or when no station lies before the target; one clause each.

**N2. The one-speed form is said to follow "by the same argument"; it needs one more condition.** Verified. Section
3.1, after equation (8) (`part3_methods.html` line 61). At one speed the paths over the wall have slopes between
the two roots of the grazing equation, and the grazing path of the higher root is the lower one behind the wall.
The stated form is right because u_c tan(theta) < 1 for every registered band, so the higher root lies outside the
band and the range rises with the slope inside it. Add "for bands below 45 degrees".

**N3. "Above the circular speed that height is convex" is not the exact threshold.** Verified. Section 3.1
(`part3_methods.html` line 91). The second derivative of the height above the sphere is (1 + 2 u^2) / R -
g (1 + u^2) / v^2 to first order, so the path turns convex at sqrt(g R (1 + u^2) / (1 + 2 u^2)): 1,588 m/s at 20
degrees, 1,675 m/s at 3 degrees, against 1,678 m/s. The bound is unaffected: the second derivative is at most
0.70 / R in the registered band (0.7022 / R at 2,380 m/s and 20 degrees). Write "from a little below the circular
speed (1,588 m/s at 20 degrees)".

**N4. Two reasons for one choice.** By reading. Section 3.1, "which is why the registered band starts at 10 m/s"
(`part3_methods.html` line 65). Section 3.2 and Table 4 say the band is the range of [8], and PREREG7 section 9
gives no reason. Write "which is why the slow end of the registered band, 10 m/s as in [8], matters".

**N5. 2,380 m/s is above the escape speed of the report's own constants.** Verified. Section 3.2, "whose upper end
is the lunar escape speed" (`part3_methods.html` line 99). With g = 1.62 m/s^2 and R = 1,737.4 km the escape speed
at the sphere is sqrt(2 g R) = 2,372.6 m/s, so the top 7 m/s of the band are on hyperbolic paths. No effect within
a tile. Write "about the lunar escape speed".

**N6. One pair is in the file with two bootstrap draws, and the text and the table round them apart.** Verified.
Section 5.7, Table 41 and Table 42 give "+0.09 h [-0.21, 0.46 h]" and "+0.6 % [-0.9 %, +2.6 %]" (from
`E62.hypotheses.H19.a`: 0.4558 and 0.02633); Table 38 gives "[-0.21, +0.45]" and "[-0.9 %, +2.7 %]" (from
`E62.pairs`: 0.454 and 0.0266). Take both from one key, or say in the caption of Table 38 that its intervals are a
second draw.

**N7. "About 6 % more ... at all three window lengths".** Verified. Section 7, "Equal delay holds in the
first-phase scenario only" (`part5_back.html` line 51). Table 38 gives +8.9 %, +6.2 % and +6.3 %; Section 5.7
says "by 6 % to 9 %". Use the same words.

**N8. "Closes the same road as the circle, 525 km h".** Verified. Section 5.7 (`part4_results.html` line 197). The
circle closes 528 km h, and Table 39 gives the difference as -3 [-3, -2]. Write "almost the same road, 525 against
528 km h".

**N9. Three numbers for nearly one group of vehicles.** Verified. Section 5.7 gives 9.5 (standing at the site), 9.1
(sent there by the rule) and "9.2 steps by the second count"; the last is in no table. It is the steps of vehicles
standing free under the terrain rule by the second count (`E62.direct_path_steps_sites_by_E60.cells`, MB-1,
terrain, x1: `stood_free` 9.17). Say so, or use 9.5.

**N10. "The same list of eight items" over nine paragraphs.** Verified. Section 3.3 (`part3_methods.html` line 120)
has nine headed items; `E60.not_modelled` has eight, with the pit and the changing launch angle in one. Write "the
same list, in eight items".

**N11. Secondary ejecta are missing from the list in the abstract and the conclusion.** By reading. Abstract,
"Lofted grains and returning fast dust are not modelled" (`part1_front.html` line 39); conclusion, "with lofted
grains and returning fast dust not modelled" (`part5_back.html` line 98); the same short form in Sections 5.1 to
5.3. The key points, the captions and Section 6.1 name all three. Add "secondary ejecta" where a share is given.

**N12. Table 42 paraphrases H19 more loosely than it was registered.** By reading. "The terrain rule delays urgent
cargo no more than the radius rule" (`part5_back.html` line 79); the registered clause is equality within 5 %,
and clause (c) is about both rules. Write "equal delay within 5 %, less road closed, and no vehicle-step with a
direct path under either rule".

**N13. Table 14 does not sum to 100 % at pad A.** Verified. 34.6 % and 65.3 %; the file has 0.3465 and 0.6535
(`E60.baseline.PAD_A.named_case_1km_s_3deg`). Round one of them up, or print two decimals.

**N14. Two small differences of wording between text, table and code.** By reading. (i) Section 3.2 labels the
bands, the asset heights and the range limit "(Assumed ...)" and Table 4 gives the same quantities the status
"pre-registered"; both are true, but the reader is not told that the two labels answer different questions
(where a value comes from; when it was fixed). One sentence at Table 4. (ii) Section 3.2 says "places inside the
circle have a direct path by definition"; the docstring says "inside the circle plus the eroded radius".

## What I found sound

- No verdict differs from the files, and the four verdicts are stated plainly wherever they appear: "partly",
  "not testable", "not supported", "not supported". The failed wall check is in the abstract, Table 7, Table 9,
  Table 42 and the conclusion, with the file's own flag.
- No sentence of the authors calls a place safe, shielded or protected; every such word is in a quotation or
  a negation ("is not a shield", "not a statement of safety"). The name "shelter point" is avoided and said to be.
- Terrain shielding is said not to be new in the key points, the abstract, Section 1 and Section 2.6; what is
  missing in print is stated as "we found no ... in the indexes named", with the indexes that were closed.
- Every table and paragraph that gives a share of ground says that it counts direct paths only (N11 is about one
  of the three items in the short form).
- The berm heights, the pad distance in the engine, the rule cut at 1,000 m and the second count are labelled as
  descriptions with their section of the registration wherever they appear, including the abstract.
- The quoted sentences of the registration match the file.
- The limits that the earlier referee asked for are all present and are not contradicted elsewhere: equal delay
  in the first-phase scenario only, the registered count as a lower bound, the slope of the one pad, the mast at
  the base, the two outlying sites.
- The report says of itself that the propositions "have not been checked line by line by an independent reader".
  After M1, S1 and N1 to N3 are applied that sentence can be changed to say that an internal referee has checked
  them line by line and by brute force; an internal referee is still not an independent one.

## LEAD's decisions (5 December 2026, night)
All 23 findings are accepted. M1, M2, S1, S2, S4, S6 and the minor findings are corrections of the report's text and
tables; where the same sentence is in the article edition it is corrected there too. S5 is recorded in
`paper/atc/PREREG7.md` section 20 and the report's table of what was fixed when gains the four rows. M3 and S3 are
partly in results files that BACKEND owns: the report prints the basis of the verification row and names the
5.49 m case beside it at once, and BACKEND is asked (B-139) to make the row say what it leaves out, so that no row
passes by an exclusion its name does not state.
