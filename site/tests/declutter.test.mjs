// Rovers drawn apart (site/src/world/declutter.js; docs/fixes/OVERLAP_PLAN.md)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { separate, overlaps } from '../src/world/declutter.js';

const rover = (key, x, y, r, extra = {}) => ({ key, x, y, r, moving: false, heading: null, ox: 0, oy: 0, ...extra });
const at = it => [it.x + it.ox, it.y + it.oy];

test('two rovers on one point stand apart, the same way every time', () => {
  const a = rover('A', 0, 0, 50), b = rover('B', 0, 0, 50);
  separate([a, b]);
  assert.deepEqual(overlaps([a, b]), []);
  const a2 = rover('A', 0, 0, 50), b2 = rover('B', 0, 0, 50);
  separate([b2, a2]);   // the order they come in does not matter
  assert.deepEqual(at(a2), at(a)); assert.deepEqual(at(b2), at(b));
});

test('six rovers parked on one site: no drawn body overlaps another', () => {
  const rs = ['R1', 'R2', 'R3', 'R4', 'R5', 'R6'].map(k => rover(k, 100, 200, 40));
  for (let k = 0; k < 6; k++) separate(rs);   // a few frames
  assert.deepEqual(overlaps(rs), []);
});

test('a moving rover keeps its line; the one waiting beside its road steps aside', () => {
  // the winner drives north along x = 0 and is level with a rover waiting 10 m east of the road; both drawn 60 m long
  const win = rover('win', 0, 500, 30, { moving: true, heading: 0 }), wait = rover('wait', 10, 500, 30);
  for (let k = 0; k < 4; k++) separate([win, wait]);
  assert.deepEqual(overlaps([win, wait]), []);
  assert.ok(Math.abs(win.oy) < 1e-9, 'the mover is not pushed along its way');
  assert.ok(Math.abs(win.ox) < Math.abs(wait.ox) / 5, 'the mover yields little');
  assert.ok(wait.ox > 0, 'the waiting rover moves further off the road, to the east');
});

test('two rovers meeting head-on on one road pass side by side, each to its right', () => {
  const up = rover('up', 0, 0, 30, { moving: true, heading: 0 }), down = rover('down', 0, 2, 30, { moving: true, heading: 180 });
  for (let k = 0; k < 6; k++) separate([up, down]);
  assert.deepEqual(overlaps([up, down]), []);
  assert.ok(up.ox > 0, 'northbound keeps right (east)');
  assert.ok(down.ox < 0, 'southbound keeps right (west)');
});

test('two rovers on one road the same way, one on top of the other, take opposite sides', () => {
  const a = rover('a', 0, 0, 30, { moving: true, heading: 90 }), b = rover('b', 1, 0, 30, { moving: true, heading: 90 });
  for (let k = 0; k < 6; k++) separate([a, b]);
  assert.deepEqual(overlaps([a, b]), []);
  assert.ok(a.oy * b.oy < 0, 'one each side of the road');
});

test('a rover is kept out of a drawn building and never goes further than three half-lengths', () => {
  const r = rover('R', 0, 0, 20);
  separate([r], [{ x: 5, y: 0, r: 40 }]);
  const [x, y] = at(r);
  assert.ok(Math.hypot(x - 5, y) >= 60 - 1e-6 || Math.hypot(r.ox, r.oy) <= 60 + 1e-6);
  assert.ok(Math.hypot(r.ox, r.oy) <= 3 * 20 + 1e-9);
});

test('offsets fade back to the true place when there is room again', () => {
  const a = rover('A', 0, 0, 30), b = rover('B', 0, 0, 30);
  separate([a, b]);
  b.x = 5000;   // B drives away
  for (let k = 0; k < 60; k++) separate([a, b]);
  assert.ok(Math.hypot(a.ox, a.oy) < 0.01 && Math.hypot(b.ox, b.oy) < 0.01);
});

test('steady: rovers that stay put do not jitter from one call to the next', () => {
  const rs = ['A', 'B', 'C'].map(k => rover(k, 0, 0, 30));
  for (let k = 0; k < 30; k++) separate(rs);
  const before = rs.map(at);
  separate(rs);
  rs.forEach((r, i) => { const p = at(r); assert.ok(Math.hypot(p[0] - before[i][0], p[1] - before[i][1]) < 0.5, `moved ${p} from ${before[i]}`); });
});
