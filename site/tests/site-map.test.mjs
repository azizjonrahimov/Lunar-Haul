// F-82: the site map, the redirects from every old address, the navigation, the honest sentence, numbers with a source,
// the glossary, the bids behind the Cargo Dispatch figure and the Explorer's guided tours. Reads source files only (no build needed).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { PAGES, UNLISTED, NAV, REDIRECTS, redirectHtml } from '../lib/site-map.mjs';
import { header, footer, HONEST } from '../lib/pages.mjs';
import { num, srcAttrs } from '../src/components/num.js';
import { terms, glossarize, glossaryList } from '../lib/glossary.mjs';
import { roads, bids, duration } from '../src/dispatch/bids.js';
import { TOURS, ALIAS, tourById, tourText, keysOf } from '../src/world/tours.js';
import { PLACE } from '../src/scene/places.js';
import { words, sentences, reading, banned } from './lib/site-text.mjs';

const SITE = join(import.meta.dirname, '..'), ROOT = join(SITE, '..');
const page = p => join(SITE, p, 'index.html');

test('every page of the site map has its source file, and the eighteen named pages are all there (F-88 added the Base Site Finder, F-83 The Moon Base, F-84 Landing Safety, Phase 8 Network Intelligence)', () => {
  assert.equal(PAGES.length, 18);
  for (const p of [...PAGES, ...UNLISTED]) assert.ok(existsSync(page(p.path)), `${p.path || '/'} (${p.name}) has no index.html`);
  const paths = [...PAGES, ...UNLISTED].map(p => p.path);
  assert.equal(new Set(paths).size, paths.length, 'a path is listed twice');
});

test('the navigation has six items and reaches every listed page but Home', () => {
  assert.equal(NAV.length, 6);
  const linked = NAV.flatMap(n => Array.isArray(n) ? [n[0]] : n.items.map(i => i[0]));
  assert.deepEqual([...linked].sort(), PAGES.map(p => p.path).filter(Boolean).sort());
  const h = header('/x/', '/traffic/index.html');
  assert.match(h, /href="\/x\/traffic\/" aria-current="page"/);
  assert.match(h, /data-depth-set="simple"[\s\S]*data-depth-set="details"/);
});

test('every old address redirects to a page that exists, and keeps the query and the anchor', () => {
  const targets = new Set([...PAGES, ...UNLISTED].map(p => p.path));
  const pending = [];
  for (const r of REDIRECTS) {
    const to = r.to.replace(/[#?].*$/, '');
    assert.ok(targets.has(to), `${r.from} redirects to ${r.to}, which is not a page`);
    for (const h of Object.values(r.hash || {})) assert.ok(targets.has(h.replace(/[#?].*$/, '')), `${r.from}: anchor target ${h} is not a page`);
    if (r.pending) { pending.push(`${r.from} (until ${r.pending})`); assert.ok(existsSync(page(r.from)), `${r.from} is marked pending but its page is gone`); continue; }
    assert.ok(!existsSync(page(r.from)), `${r.from} still has a page: delete it or mark the redirect pending`);
    const html = redirectHtml('/Lunar-Haul/', r);
    assert.ok(html.includes(`url=/Lunar-Haul/${r.to}`), `${r.from}: no meta refresh to ${r.to}`);
    assert.ok(html.includes(`href="/Lunar-Haul/${r.to}"`), `${r.from}: no plain link`);
    assert.match(html, /location\.replace\(/);
  }
  if (pending.length) console.log(`  redirects still pending: ${pending.join(', ')}`);
  // the old top-level addresses of the Phase 6 site are all covered
  for (const old of ['world/', 'world/trace/', 'stories/', 'atc/', 'protocol/', 'network/', 'vehicles/', 'lab/', 'lab/lander/', 'lab/rover/', 'simulator/', 'results/', 'paper/', 'method/', 'data/', 'verification/', 'changelog/', 'research/earth-sky/'])
    assert.ok(REDIRECTS.some(r => r.from === old), `no redirect for /${old}`);
});

test('the redirect script moves the query and anchor across (run against a fake location)', () => {
  const run = (r, search, hash) => {
    const js = /<script>([\s\S]*?)<\/script>/.exec(redirectHtml('/b/', r))[1];
    let to = null;
    new Function('location', 'URLSearchParams', js)({ search, hash, replace: u => { to = u; } }, URLSearchParams);
    return to;
  };
  const r = from => REDIRECTS.find(x => x.from === from);
  assert.equal(run(r('vehicles/'), '?v=MK1&view=inside', ''), '/b/fleet/?v=MK1&view=inside');
  assert.equal(run(r('stories/'), '?s=earth-horizon', ''), '/b/explore/?tour=earth-horizon');
  assert.equal(run(r('atc/'), '', '#market'), '/b/dispatch/');
  assert.equal(run(r('atc/'), '', '#sandbox'), '/b/traffic/#sandbox');
  assert.equal(run(r('data/'), '', ''), '/b/approach/#data');
  assert.equal(run(r('changelog/'), '', ''), '/b/about/#changes');
});

test('the honest sentence is in the footer, word for word', () => {
  assert.equal(HONEST, 'LunarHaul is a research project. Its numbers come from computer simulations of a future Moon base, built on NASA terrain data. Nothing here has flown on the Moon yet.');
  assert.ok(footer('/').includes(HONEST));
  assert.ok(readFileSync(page('about/'), 'utf8').includes('<!--@honest-->'), 'About carries the sentence too');
});

test('a number has no flag chip, carries its source, and is refused without one', () => {
  const h = num({ value: 5.95, unit: 'h', flag: 'Modelled', source: 'results/table_main.csv, P2', digits: 1, pm: 1.7 });
  assert.ok(!/class="flag"/.test(h) && !/>Modelled</.test(h), 'no chip');
  assert.match(h, /data-kind="Modelled" data-src="results\/table_main\.csv, P2" tabindex="0"/);
  assert.match(h, /details-only[^>]*> ± 1\.7</, 'the half-width shows at Details depth only');
  assert.throws(() => num({ value: 1, flag: 'Modelled' }), /needs its source/);
  assert.throws(() => num({ value: 1, flag: 'Sure', source: 'x' }), /flag must be one of/);
  assert.throws(() => srcAttrs('Spec', '  '), /needs its source/);
});

test('the glossary has about 25 one-sentence terms and marks only the first use, never inside a link or a heading', () => {
  const t = terms();
  assert.ok(t.length >= 22 && t.length <= 30, `${t.length} terms`);
  for (const x of t) { assert.ok(x.def.split(/[.!?]\s/).length === 1 && /\.$/.test(x.def), `${x.term}: one sentence`); assert.ok(!/\d/.test(x.def), `${x.term}: no number`); }
  const html = '<body><main id="main" data-glossary><h1>The rover</h1><p>A rover meets a <a href="#">lander</a>. The rover and the lander wait at the landing pad.</p></main></body>';
  const out = glossarize(html);
  assert.equal((out.match(/<dfn /g) || []).length, 3, out);
  assert.match(out, /<h1>The rover<\/h1><p>A <dfn class="term" tabindex="0" data-term="rover"/);
  assert.match(out, /<a href="#">lander<\/a>\. The rover and the <dfn [^>]*data-term="lander"/);
  assert.match(out, /data-term="landing pad"[^>]*>landing pad<\/dfn>/);
  assert.equal(glossarize(html.replace(' data-glossary', '')), html.replace(' data-glossary', ''), 'a page that has not opted in is untouched');
  assert.equal((glossaryList().match(/<dt>/g) || []).length, t.length);
});

test('Cargo Dispatch: the bids follow the road distances and the catalogue, and the winner changes with the load', () => {
  const graph = JSON.parse(readFileSync(join(ROOT, 'data', 'site_graph.json'), 'utf8'));
  const cat = JSON.parse(readFileSync(join(ROOT, 'lunarsim', 'catalog-v1.json'), 'utf8'));
  const e = id => cat.entries.find(x => x.id === id), road = roads(graph);
  // a direct edge is its own shortest road when no detour is shorter; the road is the same both ways
  for (const ed of graph.edges) { assert.ok(road.km(ed.a, ed.b) <= ed.dist + 1e-12); assert.equal(road.km(ed.a, ed.b), road.km(ed.b, ed.a)); }
  const p = road.path('ISRU', 'PAD_A');
  assert.equal(p[0], 'ISRU'); assert.equal(p.at(-1), 'PAD_A');
  let sum = 0; for (let i = 1; i < p.length; i++) sum += graph.edges.find(x => (x.a === p[i - 1] && x.b === p[i]) || (x.b === p[i - 1] && x.a === p[i])).dist;
  assert.ok(Math.abs(sum - road.km('ISRU', 'PAD_A')) < 1e-12);
  const rv = [['MICRO', 'PAD_A'], ['LTV', 'ISRU'], ['HAUL', 'CONSTR']].map(([id, at]) => ({ id, at, speedKmh: e(id).speed_kmh.value, capacityKg: e(id).capacity_kg.value }));
  const win = kg => (bids(rv, { from: 'PAD_A', to: 'BASE', kg }, road).find(b => b.wins) || {}).id;
  assert.equal(win(e('MICRO').capacity_kg.value), 'MICRO');
  assert.equal(win(e('LTV').capacity_kg.value), 'LTV');
  assert.equal(win(e('HAUL').capacity_kg.value), 'HAUL');
  const b = bids(rv, { from: 'PAD_A', to: 'BASE', kg: 1 }, road)[1];
  assert.ok(Math.abs(b.hours - (road.km('ISRU', 'PAD_A') + road.km('PAD_A', 'BASE')) / e('LTV').speed_kmh.value) < 1e-12);
  rv[2].away = true;
  assert.equal(win(e('HAUL').capacity_kg.value), undefined, 'nobody can take the heavy load once the hauler is away');
  assert.equal(duration(0.75), '45 min'); assert.equal(duration(1.84), '1 h 50 min');
});

test('the Explorer tours: every old story opens a tour, every step is short and plain, and every number has its source', () => {
  const stories = JSON.parse(readFileSync(join(ROOT, 'data', 'stories', 'resolved', 'index.json'), 'utf8'));
  const ids = (stories.stories || stories).map(x => x.id || x);
  assert.ok(ids.length >= 5, `${ids.length} stories`);
  for (const id of ids) assert.ok(tourById(id), `the old story ${id} opens no tour (/stories/?s=${id} lands on /explore/?tour=${id})`);
  for (const [from, to] of Object.entries(ALIAS)) assert.ok(TOURS.some(t => t.id === to), `${from} points to ${to}, which is not a tour`);
  assert.equal(new Set(TOURS.map(t => t.id)).size, TOURS.length);
  const gallery = JSON.parse(readFileSync(join(ROOT, 'data', 'scenes', 'gallery.json'), 'utf8')), scenes = new Set(gallery.scenes.map(x => x.id));
  let all = '';
  for (const t of TOURS) {
    assert.ok(t.steps.length >= 3 && t.steps.length <= 5, `${t.id}: ${t.steps.length} steps`);
    assert.ok(words(t.label).length <= 4, `${t.id}: the button label is long`);
    const numbers = t.numbers ? JSON.parse(readFileSync(join(ROOT, 'data', 'stories', 'resolved', `${t.numbers}.json`), 'utf8')).numbers : {};
    for (const s of t.steps) {
      assert.ok(scenes.has(s.scene || t.scene), `${t.id}: no year ${s.scene || t.scene} in the gallery`);
      if (s.shot) assert.ok(['overview', 'pads', 'legs', 'base', 'night'].includes(s.shot), `${t.id}: shot ${s.shot}`);
      if (s.site && s.site !== 'landing') assert.ok(PLACE[s.site], `${t.id}: place ${s.site}`);
      for (const k of keysOf(s.say)) { assert.ok(numbers[k], `${t.id}: no number ${k} in the story file`); assert.ok(numbers[k].source && numbers[k].flag, `${t.id}: ${k} has no source`); }
      const text = tourText(s.say, numbers), sents = sentences(text);
      assert.ok(!text.includes('–') && !/[{}|]/.test(text), `${t.id}: "${text}"`);
      assert.ok(sents.length <= 2, `${t.id}: a step says more than two sentences: "${text}"`);
      for (const x of sents) assert.ok(words(x).length <= 20, `${t.id}: a sentence of ${words(x).length} words: "${x}"`);
      assert.deepEqual(banned(text), [], `${t.id}: words a visitor must not meet`);
      all += `${text} \n`;
    }
  }
  const r = reading(all);
  console.log(`  ${TOURS.length} tours, ${TOURS.reduce((a, t) => a + t.steps.length, 0)} steps, reading grade ${r.grade.toFixed(1)}`);
  assert.ok(r.grade <= 8, `reading grade ${r.grade.toFixed(1)}`);
});
