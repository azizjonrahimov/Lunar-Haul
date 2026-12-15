// Phase 8, /intelligence/: the browser's copy of HaulNet (src/intelligence/haulnet.js) against the model file's check
// vectors (computed by lunarsim/haulnet/infer.py), the replay file against what the Python run decided, and the page's
// fragments (lib/intelligence.mjs): every number carries its source, and a missing results file gives no number.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { HaulNet, memberForward } from '../src/intelligence/haulnet.js';
import { hn, hnFiles, ladderChart } from '../lib/intelligence.mjs';

const SITE = join(import.meta.dirname, '..'), ROOT = join(SITE, '..');
const MODEL = join(ROOT, 'results', 'haulnet', 'haulnet-v1.json'), REPLAY = join(SITE, 'public', 'intelligence', 'replay.json'), PUB = join(SITE, 'public', 'intelligence', 'haulnet-v1.json');
const noModel = !existsSync(MODEL) && 'no trained model (tools/phase8/haulnet_train.py)';
const close = (a, b, tol, what) => { assert.equal(a.length, b.length, what); a.forEach((v, i) => (Array.isArray(v) ? close(v, b[i], tol, what) : assert.ok(Math.abs(v - b[i]) <= tol, `${what}: ${v} against ${b[i]}`))); };

test('the JavaScript forward pass reproduces the Python check vectors', { skip: noModel }, () => {
  const doc = JSON.parse(readFileSync(MODEL, 'utf8')), net = new HaulNet(doc);
  assert.equal(net.nParams, doc.params, 'the parameter count');
  assert.ok(doc.params < 200000, 'under 200,000 numbers');
  assert.ok(doc.check.length >= 3);
  for (const c of doc.check) {
    const out = net.forward(c.ctx, c.X);
    close(out.advMean, c.adv_mean, 1e-6, 'adv_mean'); close(out.advStd, c.adv_std, 1e-6, 'adv_std');
    close(out.eta, c.eta, 1e-6, 'eta'); close(out.risk, c.risk, 1e-6, 'risk');
    const d = net.decide(c.ctx, c.X);
    assert.deepEqual([d.pick, d.wanted, d.handedBack], [c.pick, c.wanted, c.handed_back]);
    for (const row of out.attn) assert.ok(Math.abs(row.reduce((s, v) => s + v, 0) - 1) < 1e-9, 'each attention row sums to one');
  }
});

test('one member alone is a plain function of its inputs (no hidden state)', { skip: noModel }, () => {
  const doc = JSON.parse(readFileSync(MODEL, 'utf8')), c = doc.check[0];
  const a = memberForward(doc.members[0], doc.arch.heads, c.ctx, c.X), b = memberForward(doc.members[0], doc.arch.heads, c.ctx, c.X);
  assert.deepEqual(a.adv, b.adv);
  // the job tower sees one offer at a time: an offer's time band does not change when the other offers are taken away
  const solo = memberForward(doc.members[0], doc.arch.heads, c.ctx, [c.X[0]]);
  close(solo.eta[0], a.eta[0], 1e-12, 'eta of offer 0 alone');
});

test('the page\'s model is the trained model, and the replayed choices come out as the Python run decided', { skip: (!existsSync(REPLAY) || !existsSync(PUB)) && 'site data not staged (tools/phase8/site_data.py)' }, () => {
  assert.equal(readFileSync(PUB, 'utf8'), readFileSync(MODEL, 'utf8'), 'site/public/intelligence/haulnet-v1.json is a copy of the results file');
  const rep = JSON.parse(readFileSync(REPLAY, 'utf8')), net = new HaulNet(JSON.parse(readFileSync(PUB, 'utf8')));
  assert.deepEqual(rep.features.offer, net.offerFeatures);
  assert.ok(rep.decisions.length >= 20, `${rep.decisions.length} choices`);
  let changed = 0, back = 0;
  for (const d of rep.decisions) {
    const X = d.offers.map(o => o.x), r = net.decide(d.ctx, X, true);
    // the replay stores features to four places, so a pick on a knife's edge may differ: none should, in practice
    assert.equal(r.pick, d.pick, `choice at ${d.t_h} h: the page picks offer ${r.pick}, the run picked ${d.pick}`);
    assert.equal(r.handedBack, d.handed_back);
    close(r.out.risk, d.py.risk, 2e-3, 'risk'); close(r.out.eta, d.py.eta, 5e-3, 'eta');
    changed += r.pick !== 0; back += r.handedBack;
    for (const o of d.offers) assert.ok(o.at && o.from && o.route.length, 'every offer has a place, a pickup and a route');
  }
  assert.ok(changed > 0 && back > 0, `the replay shows the network stepping in (${changed}) and handing back (${back})`);
});

test('the fragments: a number carries its source; a missing file gives no number', () => {
  const F = hnFiles();
  for (const key of ['facts', 'learned', 'did', 'risks', 'matrix', 'different', 'ahead', 'fixes']) {
    const html = hn(key);
    assert.equal(typeof html, 'string');
    for (const m of html.matchAll(/<span class="num"([^>]*)>/g)) assert.match(m[1], /data-kind="Modelled"[^>]*data-src="[^"]{20,}"/, `${key}: a number without its source`);
  }
  if (!F.e72) assert.match(hn('did'), /has not been run yet/);
  if (!F.train) assert.match(hn('learned'), /has not been run yet/);
  assert.throws(() => hn('nope'), /no such key/);
});

test('the ladder chart draws one line a rule and every rung', { skip: !existsSync(join(ROOT, 'results', 'E72_haulnet.json')) && 'E72 not run' }, () => {
  const e72 = hnFiles().e72, svg = ladderChart(e72);
  assert.equal((svg.match(/<polyline/g) || []).length, 5);
  for (const id of e72.ladder) assert.ok(svg.includes(e72.cells[id].m === 1 ? '1 (NASA)' : `×${e72.cells[id].m}`), `rung ${id}`);
  assert.match(svg, /role="img" aria-label="[^"]{40,}"/);
});

test('the competitor table: every row marks every player, and each player has a source', () => {
  const c = hnFiles().comp;
  assert.ok(c.players.length >= 6 && c.rows.length >= 10);
  for (const p of c.players) assert.match(p.url, /^https:\/\//, p.name);
  for (const r of c.rows) for (const p of c.players) assert.ok(['yes', 'part', 'no', 'flight'].includes(r.marks[p.id]), `${r.id} / ${p.id}`);
  assert.equal(c.rows.find(r => r.id === 'flight').marks.lunarhaul, 'no', 'the page must say LunarHaul has no flight hardware');
  assert.equal(c.rows.find(r => r.id === 'review').marks.lunarhaul, 'no', 'and no outside review');
});
