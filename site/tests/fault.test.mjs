// Fault Detection (F-82d): the scene's constants against the study's files, its arithmetic, and the built page.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { P, LIMIT_Z2, DRIFT, WATCH_S, spread, limitM, misfit, watch, speedAt, sliderAt, clock, cm } from '../src/fault/model.js';

const root = f => new URL(`../../${f}`, import.meta.url);
const E = JSON.parse(readFileSync(root('results/E56_integrity.json'), 'utf8').replace(/\bNaN\b/g, 'null'));

test('every constant of the scene is the study\'s own', () => {
  const p = E.params;
  assert.deepEqual(P, { nearNoiseM: p.uwb_range_noise_m, nearMaxM: p.uwb_range_max_m, farNoiseM: p.long_range_noise_m, fixSigmaM: p.fix_sigma_m, reportNoiseM: p.report_noise_m });
  assert.ok(Math.abs(LIMIT_Z2 - E.thresholds_from_validation.chi2_step.day[0]) < 1e-3);
  const py = readFileSync(root('lunarsim/nn/faults.py'), 'utf8');
  const d = /"drift": FaultDef\("drift", "slow drift", "m\/s", ([\d.]+), ([\d.]+),/.exec(py), ev = /^EVENT_S = \((\d+), (\d+)\)/m.exec(py);
  assert.deepEqual([+d[1], +d[2]], [DRIFT.lo, DRIFT.hi]); assert.equal(+ev[2], WATCH_S);
  // the check itself: the study's formula (pair_stream) and its simplest detector (chi2_step)
  assert.match(py, /z = \(rho - pred\) \/ np\.sqrt\(S\)/);
  assert.match(py, /sig_b = np\.sqrt\(sb\.astype\(np\.float64\) \*\* 2 \+ p\["report_noise_m"\] \*\* 2\)/);
  assert.match(py, /rep\[onset:end\] \+= \(mag \* \(t \+ 1\.0\)\)\[:, None\] \* u/);
});

test('the spread and the limit, near and far', () => {
  assert.ok(Math.abs(spread(50) - Math.sqrt(0.09 + 2.89 + 2.89 + 0.25)) < 1e-12);
  assert.ok(Math.abs(spread(200) - Math.sqrt(9 + 2.89 + 2.89 + 0.25)) < 1e-12);
  assert.ok(limitM(200) > 16.9 && limitM(200) < 17.0, `${limitM(200)}`);
});

test('a drift straight away from the checking rover: flag when the report is off by the limit; slower means later; too slow means never', () => {
  const A = [0, 0], B = [200, 0], u = [1, 0];
  assert.ok(Math.abs(misfit(A, B, u, 10) + 10) < 1e-9);
  const w = watch({ A, B, u, speed: 0.2 });
  assert.ok(Math.abs(w.flagOffM - w.limitM) < 0.06);
  assert.equal(w.flagS, Math.floor(w.limitM / 0.2) + 1); assert.ok(w.flagged(w.flagS) && !w.flagged(w.flagS - 1));
  assert.ok(w.endS > w.flagS && w.endS <= WATCH_S);
  const slow = watch({ A, B, u, speed: 0.05 }), never = watch({ A, B, u, speed: 0.02 });
  assert.ok(slow.flagS > w.flagS);
  assert.equal(never.flagS, null); assert.equal(never.endS, WATCH_S); assert.ok(never.offAt(WATCH_S) < never.limitM);
  // a drift to the side changes the distance far less: the same speed is flagged much later, if at all
  const side = watch({ A, B, u: [0, 1], speed: 0.2 });
  assert.ok(side.flagOffM > 4 * w.flagOffM); assert.ok(side.flagS === null || side.flagS > 4 * w.flagS);
});

test('the slider and the words', () => {
  assert.ok(Math.abs(speedAt(0) - DRIFT.lo) < 1e-12 && Math.abs(speedAt(100) - DRIFT.hi) < 1e-12);
  assert.ok(Math.abs(sliderAt(speedAt(37)) - 37) < 1e-9);
  assert.equal(clock(42), '42 s'); assert.equal(clock(85), '1 min 25 s'); assert.equal(clock(600), '10 min');
  assert.equal(cm(0.2), '20 cm'); assert.equal(cm(0.015), '1.5 cm'); assert.equal(cm(0.5), '50 cm');
});

test('the built page: three cards from the study; the old page\'s figures under "Go deeper"', () => {
  const html = readFileSync(new URL('../dist/fault-detection/index.html', import.meta.url), 'utf8');
  const D = JSON.parse(readFileSync(new URL('../public/network/e56.json', import.meta.url), 'utf8')).sets;
  const cards = /<ul class="facts[^"]*"[^>]*>([\s\S]*?)<\/ul>/.exec(html)[1], vals = [...cards.matchAll(/<span class="v">([^<]*)<\/span>/g)].map(m => +m[1].replace(/[^\d.]/g, ''));
  const best = Math.max(...Object.values(D.test).map(d => d.drift.recall));
  assert.deepEqual(vals, [Math.round(100 * D.test.net.all.recall), Math.round(100 * best), Math.round(D.ood.net.all.fa_per_pair_day)]);
  for (const id of ['nw-landscape', 'nw-inside', 'nw-bars']) assert.match(html, new RegExp(`id="${id}"`));
  assert.match(html, /<details class="deeper" id="landscape">/);
});
