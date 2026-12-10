// F-92: Home is the page everything leads to and from. The root address is Home; the logo and the footer's "Home" go
// there from every page, the tool pages and the site finder included; the phone menu lists Home first; the 404 page
// offers Home first; no old address is left without a target; Home's browser title leads with the site's name.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync, readdirSync, statSync } from 'node:fs';
import { join, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import { header, footer } from '../lib/pages.mjs';
import { PAGES, UNLISTED, REDIRECTS } from '../lib/site-map.mjs';

const SITE = fileURLToPath(new URL('..', import.meta.url)), DIST = join(SITE, 'dist');
const skip = !existsSync(join(DIST, 'index.html')) && 'site not built';
const src = f => readFileSync(join(SITE, f), 'utf8');

test('the header: the logo goes Home, and Home is the first item of the phone menu', () => {
  for (const [base, path] of [['/', '/fleet/index.html'], ['/Lunar-Haul/', '/site-finder/index.html'], ['/', '/index.html']]) {
    const h = header(base, path);
    assert.match(h, new RegExp(`<a class="brand" href="${base}"`), 'the logo');
    const first = /<ul class="nav" id="site-nav"><li class="nav-home"><a href="([^"]*)"[^>]*>([^<]*)<\/a>/.exec(h);
    assert.ok(first, 'Home is not the first item of the menu'); assert.equal(first[1], base); assert.equal(first[2], 'Home');
    assert.equal(/class="nav-home"><a [^>]*aria-current="page"/.test(h), path === '/index.html');
    assert.match(footer(base), new RegExp(`<li><a href="${base}">Home</a></li>`), 'the footer');
  }
  const css = src('src/styles/components.css');
  assert.match(css, /\.nav-home \{ display: none; \}/); assert.match(css, /@media \(max-width: 900px\) \{[\s\S]*?\.nav-home \{ display: block; \}/, 'shown in the phone menu');
});

test('the 404 page offers Home first; Home\'s title leads with the site\'s name', () => {
  const main = /<main[\s\S]*<\/main>/.exec(src('404.html'))[0], links = [...main.matchAll(/<a [^>]*href="([^"]*)"[^>]*>([^<]*)</g)];
  assert.equal(links[0][1], '<!--@base-->'); assert.match(links[0][2], /Home/);
  const known = new Set([...PAGES, ...UNLISTED].map(p => p.path));
  for (const [, href] of links) assert.ok(known.has(href.replace('<!--@base-->', '')), `404 links to ${href}, which is not a page`);
  const title = /<title>([^<]*)<\/title>/.exec(src('index.html'))[1];
  assert.match(title, /^LunarHaul\b/); assert.doesNotMatch(title, /· LunarHaul$/);
  for (const p of PAGES.filter(x => x.path)) assert.match(/<title>([^<]*)<\/title>/.exec(src(p.path + 'index.html'))[1], / · LunarHaul$/, p.path);
});

test('no old address is left without a target, and none points at a page that is gone', () => {
  const known = new Set([...PAGES, ...UNLISTED].map(p => p.path));
  for (const r of REDIRECTS) {
    assert.ok(known.has(r.to.replace(/[#?].*$/, '')), `${r.from} -> ${r.to}`);
    for (const to of Object.values(r.hash || {})) assert.ok(known.has(to.replace(/[#?].*$/, '')), `${r.from} -> ${to}`);
  }
  assert.ok(known.has(''), 'Home is a page');
});

const pages = dir => readdirSync(dir).flatMap(f => { const p = join(dir, f); return statSync(p).isDirectory() ? pages(p) : f.endsWith('.html') ? [p] : []; });
test('the build: the root is Home, and every page has the logo and the footer link to it', { skip }, () => {
  const home = readFileSync(join(DIST, 'index.html'), 'utf8'), base = /<link rel="icon" href="([^"]*)favicon\.svg"/.exec(home)[1];
  assert.doesNotMatch(home, /http-equiv="refresh"/, 'the root address redirects'); assert.match(home, /id="hero-title"/);
  let n = 0;
  for (const f of pages(DIST)) {
    const rel = relative(DIST, f).split('\\').join('/'), h = readFileSync(f, 'utf8');
    if (/http-equiv="refresh"/.test(h)) continue;                  // an old address: it goes to its new page at once
    if (/^protocol\/anatomy\//.test(rel)) continue;                // figure frames shown inside a page, not pages
    if (rel === 'simulator/v2/index.html') { assert.match(h, /<a href="\.\.\/\.\.\/" id="homelink"/, 'the old simulator page has no way home'); continue; }
    assert.ok(h.includes(`<a class="brand" href="${base}"`), `${rel}: the logo does not go Home`);
    assert.ok(h.includes(`<li><a href="${base}">Home</a></li>`), `${rel}: no Home in the footer`);
    assert.ok(h.includes(`<li class="nav-home"><a href="${base}"`), `${rel}: no Home in the phone menu`);
    n++;
  }
  assert.ok(n >= PAGES.length, `${n} pages checked`);
});
