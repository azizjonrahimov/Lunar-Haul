// Fault Detection (F-82d): the arithmetic behind the page's scene. Pure functions, used by the page (main.js), the 3D
// film (scene3d.js) and a node test. The scene is the simplest check of the fault-detection study (E56,
// lunarsim/nn/baselines.py chi2_step, lunarsim/nn/faults.py pair_stream and inject):
//   rover A hears rover B's reported place once a second and measures the distance to B by radio;
//   misfit = measured distance - distance from A's own place to B's reported place;
//   z = misfit / spread, where spread^2 = (ranging noise)^2 + (A's claimed error)^2 + (B's claimed error)^2 + (report noise)^2;
//   a flag when z^2 is over the limit that gave one false alarm a day for each pair of rovers.
// A slow drift is the study's fault "drift": an offset that grows by `speed` metres each second in one direction.
// What this file leaves out, on purpose: the random noise itself. The page shows the expected course (no noise), so the
// flag time it prints is the time at which the drift alone crosses the limit. The study's numbers on the page (the
// cards) are from runs with the noise in.
// Every constant below is in a file of the study; tests/fault.test.mjs reads those files and compares.

// results/E56_integrity.json: params
export const P = { nearNoiseM: 0.3, nearMaxM: 100, farNoiseM: 3, fixSigmaM: 1.7, reportNoiseM: 0.5 };
// results/E56_integrity.json: thresholds_from_validation.chi2_step.day[0] (z squared; one false alarm per pair-day)
export const LIMIT_Z2 = 19.1057;
// lunarsim/nn/faults.py: FAULTS["drift"].lo and .hi, metres a second (the range the study drew its drifts from)
export const DRIFT = { lo: 0.01, hi: 0.5 };
// lunarsim/nn/faults.py: EVENT_S[1], the longest fault of the study, seconds: how long the scene watches
export const WATCH_S = 600;

const dist = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);
// the spread of the misfit when both rovers have just fixed their place (the scene's setup): metres
export const spread = range => Math.sqrt((range > P.nearMaxM ? P.farNoiseM : P.nearNoiseM) ** 2 + P.fixSigmaM ** 2 + (P.fixSigmaM ** 2 + P.reportNoiseM ** 2));
// how far the measured distance may differ from the reported one before the flag goes up: metres
export const limitM = range => Math.sqrt(LIMIT_Z2) * spread(range);
// measured distance minus reported distance, when B's report is `off` metres from B's true place in direction u
export const misfit = (A, B, u, off) => dist(A, B) - dist(A, [B[0] + u[0] * off, B[1] + u[1] * off]);

// A at A, B at B (metres), both standing; B's report drifts along the unit vector u at `speed` m/s for up to WATCH_S.
// flagOffM: how far off the report is when the misfit reaches the limit (null if it never does within 1 km: a drift
// straight to the side changes the distance too little). flagS: the first whole second (reports come once a second)
// at which the flag is up, or null if not within WATCH_S.
export function watch({ A, B, u, speed }) {
  const range = dist(A, B), lim = limitM(range);
  let flagOffM = null;
  for (let off = 0; off <= 1000; off += 0.05) if (Math.abs(misfit(A, B, u, off)) > lim) { flagOffM = off; break; }
  let flagS = null;
  for (let n = 1; n <= WATCH_S; n++) if (Math.abs(misfit(A, B, u, speed * n)) > lim) { flagS = n; break; }
  return { range, spreadM: spread(range), limitM: lim, flagOffM, flagS, endS: flagS ? Math.min(WATCH_S, Math.ceil(flagS * 1.2 + 3)) : WATCH_S,
    offAt: t => speed * t, misfitAt: t => misfit(A, B, u, speed * t), flagged: t => flagS !== null && t >= flagS };
}

// the slider: 0..100 to a drift speed on a log scale between DRIFT.lo and DRIFT.hi, and back
export const speedAt = x => DRIFT.lo * (DRIFT.hi / DRIFT.lo) ** (Math.max(0, Math.min(100, x)) / 100);
export const sliderAt = v => 100 * Math.log(v / DRIFT.lo) / Math.log(DRIFT.hi / DRIFT.lo);

// "42 s", "1 min 25 s", "10 min"
export function clock(seconds) {
  const s = Math.round(seconds);
  if (s < 60) return `${s} s`;
  return s % 60 ? `${Math.floor(s / 60)} min ${s % 60} s` : `${s / 60} min`;
}
// "2 cm", "20 cm", "1.5 m": a length a second, in plain units
export const cm = v => { const c = v * 100; return c < 10 ? `${+c.toFixed(1)} cm` : `${Math.round(c)} cm`; };
