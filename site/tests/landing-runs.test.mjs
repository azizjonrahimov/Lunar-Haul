// F-99: what the pad-siting and closure runs found (E61, E62), from BACKEND's data/site/landing_safety_runs.json, on
// Landing Safety. In the manner of F-96: every number is the file's; the Simple text says plainly that two of our three
// ideas about hills did not hold; every sentence has a guard that stops the build when the file no longer fits it.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { landingRuns, lsRuns } from '../lib/pages.mjs';
import { simpleText, banned } from './lib/site-text.mjs';

const SITE = fileURLToPath(new URL('..', import.meta.url)), ROOT = join(SITE, '..'), DIST = join(SITE, 'dist');
const D = JSON.parse(readFileSync(join(ROOT, 'data', 'site', 'landing_safety_runs.json'), 'utf8'));
const text = h => h.replace(/<span class="details-only[^"]*">[^<]*<\/span>/g, '').replace(/<span class="u">/g, ' ').replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim();
const cells = h => [...h.matchAll(/<td[^>]*>([\s\S]*?)<\/td>/g)].map(m => text(m[1]));
const clone = () => JSON.parse(JSON.stringify(D));
const scan = (d, pad, c) => d.siting.berm.scans.find(s => s.pad === pad && s.pad_set_km === '1' && s.landing_circle_m === c);
const row = (d, pack, rule) => d.closures.rows.find(r => r.pack === pack && r.rule === rule);
const hon = (d, pack, rule) => d.closures.vehicle_steps_sites_by_e60.rows.find(r => r.pack === pack && r.rule === rule);   // F-103: the honest count

test('the Simple text says the three findings and the limit in plain words, numbers from the file', () => {
  const t = simpleText(`<main>${lsRuns('landing')}</main>`), plain = t.plain;
  const shown = t.shown.replace(/\s+/g, ' ').replace(/(\d)(?=(km|m|h)\b)/g, '$1 ');   // a unit sits in its own span, spaced by CSS
  const S = D.siting, w = ['PAD_A', 'PAD_B'].map(p => Math.round(scan(D, p, 50).wall_m_every_site_own_height['0-6']));
  assert.match(shown, /We had three ideas about hills\. Two did not hold, and one held only for the flattest spray\./);
  assert.match(shown, /One pad within a kilometre by road does, for the flattest spray\./);
  assert.ok(shown.includes(`the nearest is ${(S.no_direct_path_at_any_site.by_band['0-6'].nearest[0].route_m / 1000).toFixed(1)} km away`), shown);
  assert.match(shown, /Nor a rover watching\. No spot near a pad sees the landing and stays out of the spray\./);
  assert.ok(shown.includes(`It would need ${w[0]} m and ${w[1]} m at our two pads, as landers come down anywhere within 50 m`), `${w}: ${shown}`);
  assert.deepEqual(w, [17, 12], 'LEAD\'s brief: 17 m and 12 m');
  assert.match(shown, /NASA's tallest wall is 6\.1 m\. If every lander hit the centre, under 2 m would do\./);
  assert.match(shown, /Closing roads by the map showed no difference in the Phase 1 wait, but closed twice the road./);
  assert.ok(shown.includes(`${Math.round(hon(D, 'MB-1', 'terrain').vehicle_steps.mean)} times a year against ${Math.round(hon(D, 'MB-1', 'radius_1000').vehicle_steps.mean)}`), shown);
  // LEAD (F-103): the honest count leads; 17 against 173 on the published engine, 17 against 176 on the corrected one (E78)
  assert.ok(shown.includes(`17 times a year against ${Math.round(hon(D, 'MB-1', 'radius_1000').vehicle_steps.mean)}`), 'LEAD (F-103): the honest count, 17 against the 1 km ring');
  assert.doesNotMatch(shown, /\b8 times a year\b/, 'the registered 8 is under Go deeper only');
  assert.match(shown, /Most of that gap comes from leaving before the landing, not from the hills\./);
  assert.match(shown, /No straight throw does not mean safe; bouncing stones and returning dust are left out\./);
  assert.doesNotMatch(shown, /\bsafe(ly|ty)?\b(?! *[.;])/i, '"safe" only in "does not mean safe"');
  assert.deepEqual(banned(plain), []);
});

test('under Go deeper: the wall table and the closures table are the file\'s, cell by cell; the limits at Details depth', () => {
  const h = lsRuns('landing'), [wt, ct] = [...h.matchAll(/<table class="ls-t[^"]*">[\s\S]*?<\/table>/g)].map(m => m[0]);
  const f = v => (Number.isInteger(v) ? String(v) : v.toFixed(Number.isInteger(2 * v) ? 1 : 2));
  assert.deepEqual(cells(wt), ['PAD_A', 'PAD_B'].flatMap(p => [0, 50, 100].map(c => `${f(scan(D, p, c).wall_m_every_site_own_height['0-6'])} m`)));
  const want = [['urgent_delay_h', 1, ' h'], ['road_km_h_closed', 0, ''], ['vehicle_steps', 1, '']].flatMap(([k, dg, u]) => ['terrain', 'radius_1000'].flatMap(r => ['MB-1', 'MB-2', 'MB-3'].map(p => {
    const v = (k === 'vehicle_steps' ? hon(D, p, r) : row(D, p, r))[k].mean; return `${v.toLocaleString('en-US', { minimumFractionDigits: dg, maximumFractionDigits: dg })}${u}`; })));
  assert.deepEqual(cells(ct), want);
  assert.ok(h.includes(`${Math.round(60 * D.closures.values.closing_h_before_and_after)} minutes before and after`));
  assert.ok(text(h).includes(`The count we registered gave ${Math.round(row(D, 'MB-1', 'terrain').vehicle_steps.mean)} against ${Math.round(row(D, 'MB-1', 'radius_1000').vehicle_steps.mean)}. It left out rovers the map rule parks just past the map's edge, where a straight throw does reach.`), 'the registered count, under Go deeper');
  for (const s of [...D.closures.limits, ...D.not_modelled, D.siting.h17.plain, D.closures.h19.plain]) assert.ok(h.includes(s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;')) || h.includes(s), s.slice(0, 60));
  assert.equal((h.match(/data-src="/g) || []).length >= 25, true, 'every number opens its source');
});

test('every sentence has a guard: a file that no longer fits it stops the build', () => {
  const cases = [
    ['two pads within 1 km hide the base', d => { d.siting.no_direct_path_at_any_site.by_band['0-3'].within_1000m_by_route.push('X'); }, /not one/],
    ['a near pad hides the base in the design band', d => { d.siting.no_direct_path_at_any_site.by_band['0-6'].within_1000m_by_route = ['X']; }, /flattest spray/],
    ['H17 supported', d => { d.siting.h17.verdict = 'supported'; }, /flattest spray/],
    ['H17 not supported at all', d => { d.siting.h17.verdict = 'not supported'; }, /flattest spray/],
    ['a watch point near a pad', d => { d._watch = { registered_band: '0-6', count_0_6: 3, sentence: '' }; }, /Nor a rover watching/],
    ['no pad at all in the design band', d => { d.siting.no_direct_path_at_any_site.by_band['0-6'].nearest = []; }, /nearest/],
    ['a low wall would do', d => { scan(d, 'PAD_B', 50).wall_m_every_site_own_height['0-6'] = 5; }, /taller than NASA/],
    ['the centre needs 2 m', d => { scan(d, 'PAD_A', 0).wall_m_every_site_own_height['0-6'] = 2.25; }, /under 2 m/],
    ['H19 supported', d => { d.closures.h19.verdict = 'supported'; }, /two did not hold/],
    // E78: H19 (a) no longer holds on the corrected engine; the card says only that the pair shows no difference
    ['H19 (a) holds again', d => { d.closures.h19.clauses.find(c => c.clause === 'a').supported = true; }, /holds again/],
    ['Phase 1 waits differ', d => { d.closures.pairs.find(p => p.pack === 'MB-1' && p.b === 'radius_1000').urgent_delay_h.reading = 'higher'; }, /no difference in the wait in Phase 1/],
    ['not twice the road', d => { row(d, 'MB-2', 'terrain').road_km_h_closed.mean = 500; }, /not about twice/],
    ['every rover kept out', d => { d.closures.h19.clauses.find(c => c.clause === 'c').supported = true; }, /Neither rule|Both left rovers/],
    ['leaving early explains little', d => { d.closures.procedure_not_terrain.rows[0].vehicle_steps.a_mean = 150; }, /Most of that gap/],
    ['no phase waits longer', d => { for (const p of d.closures.pairs) if (p.b === 'radius_1000') p.urgent_delay_h.reading = 'no difference shown'; }, /Go deeper sentence/],
    ['a phase waits less', d => { d.closures.pairs.find(p => p.pack === 'MB-2' && p.b === 'radius_1000').urgent_delay_h.reading = 'lower'; }, /Go deeper sentence/],
    ['the throw reaches little road', d => { d.closures.roads.per_pad.PAD_A.road_km_with_a_direct_path_2m['0-6'] = 30; }, /almost every road/],
    ['the limits change', d => { d.not_modelled = d.not_modelled.filter(s => !/from any direction/.test(s)); }, /not_modelled/],
    ['no second count', d => { delete d.closures.vehicle_steps_sites_by_e60; }, /second count/],
    ['the second count adds nothing', d => { const r = hon(d, 'MB-1', 'terrain'); r.vehicle_steps.mean = r.registered_count; }, /count we registered/],
    ['the added rovers are not at the shelter', d => { hon(d, 'MB-1', 'terrain').added_standing_at_the_shelter = 1; }, /edge/],
    ['the counts disagree', d => { hon(d, 'MB-2', 'radius_1000').registered_count = 1; }, /registered_count/],
    ['the map rule leaves more rovers', d => { hon(d, 'MB-3', 'terrain').vehicle_steps.mean = 500; }, /fewer rovers/],
    ['the closing time is printed', d => { d.closures.values.closing_time_is = 'from NASA'; }, /our guess/],
  ];
  assert.doesNotThrow(() => landingRuns(clone()));
  for (const [what, edit, msg] of cases) { const d = clone(); edit(d); assert.throws(() => landingRuns(d), msg, what); }
});

test('the built page carries the section where the marker was, and no marker is left', { skip: !existsSync(join(DIST, 'landing-safety', 'index.html')) && 'no build' }, () => {
  const html = readFileSync(join(DIST, 'landing-safety', 'index.html'), 'utf8');
  assert.match(html, /<section class="sec stack ls-runs" aria-labelledby="h-runs">/);
  assert.doesNotMatch(html, /<!--@lsruns/);
  assert.ok(html.indexOf('id="h-runs"') < html.indexOf('id="h-not"'), 'the findings come before what the map leaves out');
});
