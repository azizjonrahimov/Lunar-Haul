# R2 — Faults that can be foreseen: a wear-based fault model and its sources (15 December 2026)

Why: the engine draws each rover's next fault from an exponential in driving hours (`lunarsim/engine.py:323`,
`:1226-1234`; MTBF 500 h, "Assumed"), so no predictor can foresee one (R1 item 3), and the safe-return rule's
remaining strandings are all fault repairs (R1 item 2). The owner chose (15 December 2026) to add a wear-based model
behind a new switch, with parameters from cited sources. Items marked "(not fetched)" were not checked against the
source text; items marked Assumed have no source.

## Evidence

**Wear-out shape (Weibull beta > 1).**
- MIL-HDBK-217F Notice 2 (1995) section 12.1, motors: lambda = [t^2 / alpha_B^3 + 1 / alpha_W] x 10^6; the bearing term
  grows as t^2, a Weibull shape of 3; the winding term is constant and its life falls with temperature (Arrhenius).
  (not fetched)
- Rolling bearings (Lundberg-Palmgren, ISO 281): Weibull slope about 10/9 (ball) and 9/8 (roller). (not fetched)
- Practical range for mechanical wear-out: beta about 1.1 to 3 (Scholz, "Weibull plotting", U. Washington).

**Load and life.**
- ISO 281:2007: bearing L10 life = (C/P)^p, p = 3 for ball and 10/3 for roller bearings. (not fetched)
- Townsend, Coy and Zaretsky, NASA (NTRS 19750021361, 19770025559): spur gear life ~ load^-3.38 in automotive
  transmissions; AGMA uses about 8.5-9.5; "large variance" between investigators.
- Motor insulation: life halves per ~10 C (Montsinger; IEEE Std 1, IEC 60216).
- Mining tyres (Maxam, vendor table): 110 / 120 / 140 % of rated load give 90 / 80 / 50 % of tyre life (an exponent
  of about 1.2-2.1). Haul-truck payload over target shortens component life (USPTO 8311844; University of Alberta
  theses, Vaghar Anzabi 2015, Kerr 2017).
- Military ground vehicles: severity is handled by the test course mix (MIL-C-62310A; TOP 1-1-011; DTIC ADA179084),
  not by a published numeric factor.

**Rovers in the field.**
- Curiosity: wheel punctures grew steadily to 12.9 km odometry, from sharp rock and rocker-bogie loads (Arvidson et
  al. 2017, J. Terramechanics 73:73-93); traction control cut wheel loads by 11-19 % and current by 18.7 %; first
  grouser breaks at 16 km (Toupet et al. 2020, J. Field Robotics, DOI 10.1002/rob.21903).
- Spirit: right-front drive actuator drew high current from about sol 126 and failed on sol 779 (JPL): wear-out with
  a precursor.
- Opportunity: steering actuators jammed in 2005 and 2017, cause not found (JPL; Planetary Society).
- Lunokhod 2: dust on the radiator, overheating, end of mission after 37-42 km. Apollo 17's LRV: 35.9 km, reliable.
- NASA's LTV: 10-year life, survive an 85 h night, uncrewed operation (NTRS 20230002802). No public MTBF for LTV or
  VIPER was found.

## The model (to be fixed in PREREG10 section C before its runs)

An accelerated-failure-time "wear age" rather than a hazard multiplier (with a multiplier S on a Weibull hazard,
life scales as S^(-1/beta), easy to get wrong):

1. At each repair a rover draws a wear life W ~ Weibull(beta, eta) in wear-hours, and its wear age is reset to 0.
2. Driving adds wear age at a rate a per driving hour: a = w_b (N/N0)^3 + w_d (T/T0)^3.38, capped at 10, with
   N = (vehicle + payload) g cos(theta) (wheel bearings, ISO 281) and T = (vehicle + payload) g (C_rr cos(theta) +
   sin(theta)) (drive gears, Townsend et al.); N0, T0 the same at the class's rated payload on level ground, so a = 1
   there. w_b = 0.4, w_d = 0.6, C_rr = 0.1 on regolith and the cap: Assumed.
3. A fault when the wear age reaches W; a competing constant-rate share f_r = 0.3 of faults stays random
   (electronics, unexplained causes such as Opportunity's actuators): Assumed.
4. beta = 2 (sensitivity 1.5 and 3); eta calibrated so that faults per 1,000 driving hours on the published scenario
   mix match today's model within 2 %, recorded as "Calibrated".
5. Night and dust factors: 1 (no lunar data).

With beta = 1, a = 1 and f_r = 0 the model is today's exponential: a regression check.

What a predictor could then see: driving hours since the last repair (and wear age), payload and slope of recent and
planned driving. The random share caps the skill any predictor can have.

## Caveats

No lunar fleet reliability data exist; every exponent comes from terrestrial bearings, gears or mining vehicles; the
gear exponent ranges from 3.38 to 9.5 by source; Curiosity's wheel damage came from rock roughness, not slope, and no
roughness factor is citable as a number; dust and thermal cycling are unquantified.

## Sources

Arvidson et al. 2017 (DOI 10.1016/j.jterra.2017.03.001); Toupet et al. 2020 (DOI 10.1002/rob.21903); JPL news on
Spirit's right-front wheel and Opportunity's steering; Planetary Society 2017; Townsend, Coy and Zaretsky (NTRS
19750021361, 19770025559); ISO 281:2007; MIL-HDBK-217F Notice 2 section 12.1; harmonic reducer life tests (DOI
10.1007/s12206-022-0520-0); Scholz, Weibull plotting (U. Washington); Maxam mining-tyre table; USPTO 8311844; Vaghar
Anzabi 2015 and Kerr 2017 (U. Alberta); MIL-C-62310A; DTIC ADA179084; SAE 2024-01-3725; NASA NTRS 20230002802;
Smithsonian on Lunokhod 2; NSSDC Apollo LRV; LRV Systems Handbook.
