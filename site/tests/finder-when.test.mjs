// F-98: the When step of the Site Finder takes a picked spot. The spot's year (src/finder/ephemeris.js) goes into the
// step in the shape of a when/<id>.json file (st, months[].hours, start_utc), so the step's months, bars and counts
// work on it unchanged; under each month of the one-place view, how long until the Sun and Earth are next up
// (core.js nextUp, nextText), checked against E67's own "hours to change" at the six named places; and the step carries
// the same best-guess and ridge-top sentences as the spot's card wherever the spot is shown.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { decodeEphemeris, yearStates, yearSummary, YEAR_LIMIT } from '../src/finder/ephemeris.js';
import { states, monthSpan, nextUp, nextText, count } from '../src/finder/core.js';

const SITE = join(import.meta.dirname, '..'), A = join(SITE, '..', 'data', 'site_atlas'), read = f => JSON.parse(readFileSync(join(A, f), 'utf8'));
const E = decodeEphemeris(read('ephemeris_12mo.json'));

test('next up: 0 when up at the hour, the hours until it rises otherwise, null when it never rises again', () => {
  const st = Uint8Array.from([0, 0, 1, 3, 2, 0]);
  assert.equal(nextUp(st, 0, 2), 3); assert.equal(nextUp(st, 0, 1), 2); assert.equal(nextUp(st, 3, 2), 0); assert.equal(nextUp(st, 5, 1), null);
  assert.equal(nextText(0, 'Sun'), 'Sun up at the start'); assert.equal(nextText(84, 'Earth'), 'Earth up after 3½ days'); assert.equal(nextText(null, 'Sun'), 'Sun not up again in these months'); assert.equal(nextText(1, 'Earth'), 'Earth up after 1 hour'); assert.equal(nextText(12, 'Sun'), 'Sun up after 12 hours');
});

test('at the six named places, the next sunrise and Earth from the first hour equal E67\'s hours to change', () => {
  for (const p of read('sites.json').points.filter(x => x.when)) {
    const w = read(join('when', `${p.id}.json`)), st = states(w);
    for (const [body, bit] of [['sun', 2], ['earth', 1]]) {
      const s = w.at_start[body], want = s.up_at_start ? 0 : s.hours_to_change;
      assert.equal(nextUp(st, 0, bit), want, `${p.id} ${body}: ${nextUp(st, 0, bit)} against E67's ${want}`);
    }
  }
});

test('a picked spot\'s year has the shape of a when file: its months tile the hours as E67 counts them', () => {
  const sky = new Float64Array(360).fill(1.5), lat = -89.2, lon = 40;   // a flat skyline 1.5 degrees up
  const st = yearStates(E, lat, lon, 2.5, (az, el) => el > sky[Math.floor(az) % 360]), Y = yearSummary(E, st);
  const spot = { st, months: Y.months, start_utc: E.startUtc }, base = read(join('when', 'lunarhaul_base.json'));
  let end = 0;
  for (let m = 0; m < E.months; m++) {
    const [a, b] = monthSpan(spot, m);
    assert.equal(a, end); assert.equal(b - a, base.months[m].hours, `month ${m + 1}`); end = b;
    assert.equal(count(st, a, b, 3), Y.months[m].both_h);
  }
  assert.equal(end, E.n);
});

test('the step says the same two sentences as the card wherever the spot is shown', () => {
  const page = readFileSync(join(SITE, 'site-finder', 'index.html'), 'utf8'), js = readFileSync(join(SITE, 'src', 'finder', 'main.js'), 'utf8');
  assert.match(page, /<p class="small sf-when-spot" id="sf-when-spot" hidden><\/p>/, 'hidden until a spot is shown');
  assert.match(js, /const NET_SAY = "Your spot's skyline is a small network's best guess from a coarse map\. On average it is off by about a third of a degree\.";/);
  assert.match(js, /\$\('sf-when-spot'\)\.textContent = withSpot \? `\$\{NET_SAY\} \$\{SPOT\.limit\}` : ''/);
  assert.match(js, /limit: eph\.YEAR_LIMIT \}/, 'the spot carries the card\'s ridge-top sentence');
  assert.ok(YEAR_LIMIT.startsWith('On a sharp ridge top this guess can be far off.'));
});
