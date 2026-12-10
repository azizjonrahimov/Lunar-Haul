// F-82: page length, measured the way a visitor sees it: each rebuilt page is opened in headless Chrome at 1366 px,
// Simple depth, and must be at most 2,800 px tall (Home 2,400), with at most 350 visible words in <main> (the text a
// page writes with JavaScript included), none of the banned words, no console error, and one redirect followed for real.
// The first screen holds the whole interaction (LEAD's review of F-82b): the controls of the main figure (every button,
// link and input inside an element marked data-controls) end within the first 850 px at 1366 px wide and within the
// first 780 px at 390 px wide, and the page does not scroll sideways at either width.
// Needs site/dist and a Chrome or Edge binary (CHROME_PATH or CHROME_BIN, or a standard install). Without one the test
// is skipped with a note, except in CI, where a missing browser is a failure.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync, statSync, mkdtempSync, rmSync } from 'node:fs';
import { join, extname } from 'node:path';
import { tmpdir } from 'node:os';
import { createServer } from 'node:http';
import { spawn } from 'node:child_process';
import { PAGES, REDIRECTS } from '../lib/site-map.mjs';
import { words, banned } from './lib/site-text.mjs';

const DIST = join(import.meta.dirname, '..', 'dist');
const built = existsSync(join(DIST, 'dispatch', 'index.html'));
const chrome = [process.env.CHROME_PATH, process.env.CHROME_BIN, 'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', '/usr/bin/google-chrome', '/usr/bin/chromium-browser', '/usr/bin/chromium',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'].find(p => p && existsSync(p));
const skip = !built ? 'site/dist is not built: run `npm run build` in site/' : !chrome && !process.env.CI ? 'no Chrome or Edge found (set CHROME_PATH)' : false;
const MAX_H = p => (p.path === '' ? 2400 : 2800), MAX_WORDS = 350, WIDTH = 1366, FIRST = { 1366: 850, 390: 780 }, SCREEN = { 1366: 850, 390: 844 };

const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml',
  '.woff2': 'font/woff2', '.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg', '.wasm': 'application/wasm', '.gz': 'application/gzip' };
// the built site under its own base path (read from the home page's icon link), as GitHub Pages serves it
function serve() {
  const base = (/<link rel="icon" href="([^"]*)favicon\.svg"/.exec(readFileSync(join(DIST, 'index.html'), 'utf8')) || [, '/'])[1];
  const server = createServer((req, res) => {
    let p = decodeURIComponent(req.url.split('?')[0]);
    if (!p.startsWith(base)) { res.statusCode = 404; return res.end(); }
    let f = join(DIST, p.slice(base.length));
    if (!f.startsWith(DIST)) { res.statusCode = 403; return res.end(); }
    if (existsSync(f) && statSync(f).isDirectory()) f = join(f, 'index.html');
    if (!existsSync(f)) { res.statusCode = 404; return res.end(); }
    res.setHeader('Content-Type', TYPES[extname(f)] || 'application/octet-stream');
    res.end(readFileSync(f));
  });
  return new Promise(ok => server.listen(0, '127.0.0.1', () => ok({ server, origin: `http://127.0.0.1:${server.address().port}`, base })));
}

// a minimal DevTools-protocol client over Node's own WebSocket (no dependency)
async function browser() {
  const dir = mkdtempSync(join(tmpdir(), 'lh-chrome-'));
  const proc = spawn(chrome, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${dir}`, '--no-first-run', '--no-default-browser-check', '--disable-extensions',
    '--disable-gpu', '--hide-scrollbars', '--mute-audio', `--window-size=${WIDTH},${SCREEN[WIDTH]}`, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
  const wsUrl = await new Promise((ok, fail) => {
    let buf = ''; const t = setTimeout(() => fail(new Error('Chrome did not start within 30 s')), 30000);
    proc.stderr.on('data', d => { buf += d; const m = /DevTools listening on (ws:\/\/\S+)/.exec(buf); if (m) { clearTimeout(t); ok(m[1]); } });
    proc.on('exit', c => { clearTimeout(t); fail(new Error(`Chrome exited (${c})`)); });
  });
  const ws = new WebSocket(wsUrl);
  await new Promise((ok, fail) => { ws.onopen = ok; ws.onerror = () => fail(new Error('no DevTools connection')); });
  let id = 0; const waiting = new Map(), events = [];
  ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && waiting.has(m.id)) { const w = waiting.get(m.id); waiting.delete(m.id); m.error ? w.fail(new Error(m.error.message)) : w.ok(m.result); } else if (m.method) events.push(m); };
  const send = (method, params = {}, sessionId) => new Promise((ok, fail) => { const i = ++id; waiting.set(i, { ok, fail }); ws.send(JSON.stringify({ id: i, method, params, sessionId })); });
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
  const s = (m, p) => send(m, p, sessionId);
  await s('Page.enable'); await s('Runtime.enable'); await s('Log.enable');
  const size = w => s('Emulation.setDeviceMetricsOverride', { width: w, height: SCREEN[w], deviceScaleFactor: 1, mobile: w < 600 });
  await size(WIDTH);
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  return {
    size,
    async open(url, settle = 1500) {
      events.length = 0;
      await s('Page.navigate', { url });
      for (let i = 0; i < 200 && !events.some(e => e.method === 'Page.loadEventFired'); i++) await sleep(100);
      await sleep(settle);   // the page's own scripts draw after load
      // F-101: and some draw only after their data (the driving page's 3D section waits for 2.9 MB of ground in a
      // worker): wait until the number of words in <main> stops changing (three equal reads 0.5 s apart, at most 8 s
      // more), so the count is the page a visitor ends up reading, on a fast runner and a busy machine alike. Counting
      // words, not characters, lets a live readout tick without holding the wait open.
      const count = async () => { const r = await s('Runtime.evaluate', { expression: `(document.querySelector('main')?.innerText.match(/[A-Za-z0-9][A-Za-z0-9'’.,%-]*/g) || []).length`, returnByValue: true }); return r.result.value; };
      for (let last = await count(), same = 0, t = 0; same < 2 && t < 8000; t += 500) { await sleep(500); const n = await count(); same = n === last ? same + 1 : 0; last = n; }
      const errors = events.filter(e => (e.method === 'Runtime.exceptionThrown') || (e.method === 'Runtime.consoleAPICalled' && e.params.type === 'error') || (e.method === 'Log.entryAdded' && e.params.entry.level === 'error'))
        .map(e => e.method === 'Runtime.exceptionThrown' ? e.params.exceptionDetails.exception?.description || e.params.exceptionDetails.text : e.method === 'Log.entryAdded' ? `${e.params.entry.text} ${e.params.entry.url || ''}` : e.params.args.map(a => a.value ?? a.description).join(' '));
      return errors;
    },
    async eval(expression) { const r = await s('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.text); return r.result.value; },
    async close() { try { await send('Browser.close'); } catch (e) { /* already gone */ } ws.close(); proc.kill(); await sleep(300); try { rmSync(dir, { recursive: true, force: true }); } catch (e) { /* Windows may still hold the profile */ } },
  };
}

test('rebuilt pages: height at 1366 px, visible words, plain words, no console error, the first screen; one old address redirects', { skip, timeout: 480000 }, async () => {   // F-101: each page waits until its text settles
  assert.ok(chrome, 'CI has no Chrome: the length test cannot run');
  const { server, origin, base } = await serve(), b = await browser();
  try {
    for (const p of PAGES.filter(x => x.rebuilt)) {
      const where = p.path || '/', errors = await b.open(origin + base + p.path);
      const m = JSON.parse(await b.eval(`JSON.stringify({ h: document.documentElement.scrollHeight, w: innerWidth, depth: document.documentElement.dataset.depth, text: document.querySelector('main').innerText, overflow: document.documentElement.scrollWidth - innerWidth })`));
      const n = words(m.text).length;
      console.log(`  ${where}: ${m.h} px tall at ${m.w} px, ${n} visible words`);
      assert.equal(m.w, WIDTH); assert.equal(m.depth, 'simple');
      assert.deepEqual(errors, [], `${where}: console errors`);
      assert.ok(m.h <= MAX_H(p), `${where}: ${m.h} px tall (at most ${MAX_H(p)})`);
      assert.ok(n <= MAX_WORDS, `${where}: ${n} visible words (at most ${MAX_WORDS}). The text counted:\n${m.text}`);   // F-101: a CI log then shows which words
      assert.deepEqual(banned(m.text), [], `${where}: words a visitor must not meet`);
      assert.ok(m.overflow <= 0, `${where}: the page is ${m.overflow} px wider than the window`);
      // the first screen: the main figure's controls, at both widths
      for (const w of [1366, 390]) {
        if (w !== WIDTH) { await b.size(w); await b.open(origin + base + p.path); }
        const c = JSON.parse(await b.eval(`(() => { scrollTo(0, 0); const els = [...document.querySelectorAll('[data-controls] button, [data-controls] a[href], [data-controls] input, [data-controls] select')].filter(e => e.getClientRects().length);
          return JSON.stringify({ n: els.length, bottom: Math.round(Math.max(0, ...els.map(e => e.getBoundingClientRect().bottom))), w: innerWidth, overflow: document.documentElement.scrollWidth - innerWidth }); })()`));
        console.log(`  ${where} at ${c.w} px: ${c.n} controls, the lowest ends at ${c.bottom} px (limit ${FIRST[w]})`);
        assert.equal(c.w, w);
        assert.ok(c.n > 0, `${where}: no controls marked data-controls (the main figure needs something to press)`);
        assert.ok(c.bottom <= FIRST[w], `${where} at ${w} px: the figure's controls end at ${c.bottom} px (first screen: ${FIRST[w]} px)`);
        assert.ok(c.overflow <= 0, `${where} at ${w} px: the page is ${c.overflow} px wider than the window`);
      }
      await b.size(WIDTH);
    }
    const r = REDIRECTS.find(x => x.from === 'vehicles/');
    await b.open(`${origin}${base}${r.from}?v=MK1`, 800);
    assert.equal(await b.eval('location.pathname + location.search'), `${base}${r.to}?v=MK1`, 'the old /vehicles/ address lands on /fleet/ with its query');
  } finally { await b.close(); server.close(); }
});
