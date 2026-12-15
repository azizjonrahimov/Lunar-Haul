import { defineConfig } from 'vite';
import { join, extname } from 'node:path';
import { existsSync, readFileSync, statSync } from 'node:fs';
import { header, footer, boot, facts, findings, findingsFigure, approachText, REPO, moonBaseData, mbRuns, lsRuns, landingData, landingNotModelled, HONEST, markdown, headline, figure, icon, resultText, heroCounters, SITE, ROOT } from './lib/pages.mjs';
import { results } from './lib/results.mjs';
import { pipeline } from './lib/pipeline.mjs';
import { tex } from './lib/tex.mjs';
import { paperField, paperValue } from './lib/papers.mjs';
import { P as PROTOCOL } from './src/protocol/params.js';
import { nw } from './lib/network.mjs';
import { hn } from './lib/intelligence.mjs';
import { fix } from './lib/correction.mjs';
import { atcResults, e44fresh, e45up, p1learned } from './lib/results-atc.mjs';
import { ringSentence } from './lib/ring.mjs';
import { b104, e50b, e50ov, e51, e52, e53, e53v1, e53air, e53d, e54, e55, lrip, lrip2 } from './lib/protocol-data.mjs';
import { b97 } from './lib/realdata.mjs';
import { nb, vv6 } from './lib/phase6.mjs';
import { num } from './src/components/num.js';
import { PAGES as MAP_PAGES, UNLISTED, REDIRECTS, redirectHtml } from './lib/site-map.mjs';
import { glossarize, glossaryList } from './lib/glossary.mjs';
import { picture } from './lib/pictures.mjs';

// Public base: '/' locally; CI sets SITE_BASE from actions/configure-pages (/Lunar-Haul/ on GitHub Pages).
const base = process.env.SITE_BASE || '/';
// every page comes from the site map (lib/site-map.mjs): the listed pages, the unlisted ones, and the old addresses
// that are still served until their step folds them in; the other old addresses are emitted as redirect pages
const PAGES = [...MAP_PAGES, ...UNLISTED].map(p => p.path);
const LIVE_REDIRECTS = REDIRECTS.filter(r => !r.pending);

// <!--@header-->, <!--@footer-->, <!--@md:name-->, <!--@paper:id:field--> and <!--@v:id:KEY--> (lib/papers.mjs), <!--@headline-->, <!--@results-->, <!--@pipeline--> and <!--@r:key--> (also inside markdown), <!--@icon:name-->, <!--@tex:name--> (KaTeX at build time), <!--@base--> in page HTML
function lunarsimPages() {
  return {
    name: 'lunarsim-pages',
    transformIndexHtml: {
      order: 'pre',
      handler(html, ctx) {
        return html
          .replace('<html lang="en">', '<html lang="en" data-theme="light" data-depth="simple">')   // the defaults (F-89: the light paper theme); the boot script applies a stored choice
          .replace('<!--@boot-->', () => boot())
          .replace('<!--@honest-->', () => `<p class="means honest-line">${HONEST}</p>`)
          .replace(/<!--@facts:([\w-]+)-->/g, (_, n) => facts(n))
          .replace('<!--@findings-->', () => findings(base))   // F-82f: the six finding cards
          .replace('<!--@findings-figure-->', () => findingsFigure())
          .replace(/<!--@approach:(\w+)-->/g, (_, k) => approachText(k))
          .replace(/<!--@repo-->/g, REPO)
          .replace('<!--@moonbase-data-->', () => moonBaseData())   // F-83: NASA's plan by phase, with sources
          .replace(/<!--@mbruns:([\w-]+)-->/g, (_, k) => mbRuns(k, base))   // F-96: what the Moon Base runs found (data/site/moon_base_runs.json)
          .replace(/<!--@lsruns:([\w-]+)-->/g, (_, k) => lsRuns(k, base))   // F-99: what the pad-siting and closure runs found (data/site/landing_safety_runs.json)
          .replace('<!--@landing-data-->', () => landingData())
          .replace('<!--@landing-notmodelled-->', () => landingNotModelled())   // F-84: where a landing's low throw reaches, per pad   // F-82f: the checks that did not pass
          .replace(/<!--@counts:([\w-]+)-->/g, (_, n) => facts(n, 'counts'))
          .replace('<!--@header-->', () => header(base, ctx.path))
          .replace('<!--@footer-->', () => footer(base))
          .replace('<!--@headline-->', () => headline())
          .replace('<!--@hero-counters-->', () => heroCounters())
          .replace('<!--@hero-css-->', () => `<style>${readFileSync(join(SITE, 'src', 'home-hero.css'), 'utf8')}</style>`)   // inlined: one render-blocking request fewer on the home page
          .replace('<!--@e44f:lead-->', () => e44fresh('lead'))
          .replace(/<!--@ring:(E44|E47)-->/g, (_, b) => ringSentence(b))   // F-75: the ring by exit rule (results/<body>_parts), /atc/ type-5 finding
          .replace(/<!--@e45u:(\w+)-->/g, (_, k) => e45up(k))   // F-72: R1 with the slope term and the uphill runs (results/E45_uphill.json), /atc/ section 5   // F-71: encounter types on fresh seeds (results/E44_fresh_seeds.json), /atc/ section 5
          .replace('<!--@results-atc-->', () => atcResults(base))   // F-56: the Lunar ATC papers' headline numbers (lib/results-atc.mjs)
          .replace('<!--@results-->', () => results(base))
          .replace(/<!--@md:([\w-]+)-->/g, (_, n) => markdown(n))
          .replace(/<!--@paper:(\w+):(\w+)-->/g, (_, id, f) => paperField(id, f))   // F-56: the Phase 5 papers, from paper/<id>/
          .replace(/<!--@v:(\w+):([\w-]+)-->/g, (_, id, k) => paperValue(id, k))
          .replace('<!--@pipeline-->', () => pipeline())
          .replace(/<!--@r:(\w+)-->/g, (_, k) => resultText(k))
          .replace(/<!--@p1l:(\w+)-->/g, (_, k) => p1learned(k))   // F-74: P1's learned-bid rerun and guard runs (results/ATC_learned_eval_rerun.json), /paper/
          .replace(/<!--@nw:(\w+)-->/g, (_, k) => nw(k))   // F-61: /network/ numbers (lib/network.mjs)
          .replace(/<!--@fix:([\w-]+)-->/g, (_, k) => fix(k, base))   // Phase 8: the correction of 13 December 2026 (lib/correction.mjs)
          .replace(/<!--@hn:(\w+)-->/g, (_, k) => hn(k))   // Phase 8: /intelligence/ numbers, charts and tables (lib/intelligence.mjs)
          .replace(/<!--@e50b:(\w+)-->/g, (_, k) => e50b(k))   // F-70: the terrain-fix stop cost in /protocol/ problem 1
          .replace(/<!--@e51:(\w+)-->/g, (_, k) => e51(k))   // F-70: the clock-guard observation in /protocol/ problem 3
          .replace(/<!--@lrip:(\w+)-->/g, (_, k) => lrip(k))   // F-70: LRIP sizes in /protocol/ problem 5
          .replace(/<!--@e53d:(\w+)-->/g, (_, k) => e53d(k))   // F-70b: E53's driving split in /protocol/ problem 5
          .replace(/<!--@b104:(\w+)-->/g, (_, k) => b104(k))   // F-70b: the radio over a curved Moon in /protocol/ problem 4
          .replace(/<!--@e52:(\w+)-->/g, (_, k) => e52(k))   // F-56: E52 in /protocol/ problem 2 (lib/protocol-data.mjs)
          .replace(/<!--@e54:([\w:@.]+)-->/g, (_, k) => e54(k))   // F-79: E54 in /protocol/ problems 4 and 6, now and as published before the code review
          .replace(/<!--@nb:(\w+)-->/g, (_, k) => nb(k))
          .replace(/<!--@e50ov:(lead|was)-->/g, (_, k) => e50ov(k))   // F-80: was = problem 1's E50 values before the positioning fix   // F-72: what a reservation overlap is (results/E50_overlaps.json), /protocol/ problem 1   // F-71: H9' clause 2 under every reading (results/E50_near_base.json), /protocol/ problem 1
          .replace(/<!--@vv6:(\w+)-->/g, (_, k) => vv6(k))   // F-69: the Phase 6 checks' lead on /verification/ (lib/phase6.mjs)
          .replace(/<!--@b97:(\w+)-->/g, (_, k) => b97(k))   // F-56: B-97's real-data boxes (lib/realdata.mjs)
          .replace(/<!--@e55:([\w@.]+)-->/g, (_, k) => e55(k))   // F-56: E55 in /protocol/ problem 7 (lib/protocol-data.mjs)
          .replace(/<!--@e53(v1|pf)?:(\w+):(\w+):([\d.]+):(\d+):(\w+)(?::(\d))?-->/g, (_, v, g, au, hz, n, col, d) => (v === 'v1' ? e53v1(g, au, hz, n, col, d) : e53(g, au, hz, n, col, d, v === 'pf' ? 'proximity1' : 'lrip')))   // F-56, F-73: E53 in /protocol/ problem 5 at LRIP v0.2 (pf: Proximity-1 frames; v1: v0.1)
          .replace('<!--@lrip2:note-->', () => lrip2('note'))   // F-73: the v0.2 radio load beside E48's v0.1 figures (/atc/ section 3)
          .replace(/<!--@e53air:(\w+)-->/g, (_, k) => e53air(k))   // F-73: scheduled airtime, twenty rovers at 1 Hz (v1, v2, pf)
          .replace(/<!--@pn:(\w+)-->/g, (_, k) => { if (!PROTOCOL[k]) throw new Error(`protocol: no parameter ${k}`); return num(PROTOCOL[k]); })   // F-60: /protocol/ numbers, src/protocol/params.js
          .replace(/<!--@figure:([\w-]+)-->/g, (_, n) => figure(n))
          .replace(/<!--@pic:([\w-]+)-->/g, (_, n) => picture(n))
          .replace('<!--@home-lights-->', () => { const f = join(SITE, 'public', 'hero', 'lights.json'); return existsSync(f) ? `<script type="application/json" id="home-lights-data">${readFileSync(f, 'utf8').trim().replace(/</g, '\u003c')}</script>` : ''; })   // F-93: the moving lights on Home's still
          .replace(/<!--@icon:([\w-]+)-->/g, (_, n) => icon(n))
          .replace(/<!--@tex:([\w-]+)-->/g, (_, n) => tex(n))
          .replace('<!--@glossary-->', () => glossaryList())
          .replace(/<!--@base-->/g, base)
          .replace(/^[\s\S]*$/, h => glossarize(h));
      },
    },
    // F-82: one small page per old address (GitHub Pages has no server redirects)
    generateBundle() {
      for (const r of LIVE_REDIRECTS) this.emitFile({ type: 'asset', fileName: `${r.from}index.html`, source: redirectHtml(base, r) });
    },
    // dev only: serve the built v2 simulator (web/dist, made by web/build_web.py) under /simulator/v2/, and its engine files
    // (sim.js, worker.js, formats.js, api.js, ref.js, samples/) under /simulator/engine/ for the v3 page at /simulator/ (F-37)
    configureServer(server) {
      const dist = join(ROOT, 'web', 'dist');
      server.middlewares.use((req, res, next) => {   // the redirect pages, as the build emits them
        const path = req.url ? req.url.split('?')[0].replace(/^\//, '').replace(/index\.html$/, '') : '';
        const r = LIVE_REDIRECTS.find(x => x.from === path || x.from === path + '/');
        if (!r) return next();
        res.setHeader('Content-Type', 'text/html; charset=utf-8'); res.end(redirectHtml(base, r));
      });
      server.middlewares.use((req, res, next) => {
        const m = req.url && req.url.split('?')[0].match(/^\/simulator\/(v2|engine)(\/.*)?$/);
        if (!m) return next();
        if (!m[2]) { res.statusCode = 301; res.setHeader('Location', `/simulator/${m[1]}/`); return res.end(); }
        let f = join(dist, decodeURIComponent(m[2]));
        if (!f.startsWith(dist)) { res.statusCode = 403; return res.end(); }
        if (existsSync(f) && statSync(f).isDirectory()) f = join(f, 'index.html');
        if (!existsSync(f)) { res.statusCode = 404; return res.end('Simulator not built: run python web/build_web.py'); }
        const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.json': 'application/json', '.css': 'text/css' };
        res.setHeader('Content-Type', types[extname(f)] || 'application/octet-stream');
        res.end(readFileSync(f));
      });
    },
  };
}

// F-40: preload the body face's Latin subset on every built page (its hashed name is only known once the bundle exists)
function preloadBodyFont() {
  return {
    name: 'lunarsim-preload-font',
    transformIndexHtml: {
      order: 'post',
      handler(html, ctx) {
        const f = ctx.bundle && Object.keys(ctx.bundle).find(n => /source-sans-3-latin-wght-normal-[^/]*\.woff2$/.test(n));
        return f ? html.replace('</head>', `<link rel="preload" href="${base}${f}" as="font" type="font/woff2" crossorigin>\n</head>`) : html;
      },
    },
  };
}

export default defineConfig({
  base,
  root: SITE,
  resolve: { alias: { '@fonts': join(SITE, 'node_modules', 'source-sans') } },
  plugins: [lunarsimPages(), preloadBodyFont()],
  build: {
    outDir: 'dist', emptyOutDir: true, target: 'es2022', assetsInlineLimit: 0, sourcemap: true,
    chunkSizeWarningLimit: 600,  // the hero chunk is three.js (~530 kB min, ~133 kB gz), loaded only where a 3D view is
    rollupOptions: {
      input: { ...Object.fromEntries(PAGES.map(p => [p.replace(/\/$/, '').replace(/\//g, '-') || 'index', join(SITE, p, 'index.html')])),
        '404': join(SITE, '404.html') },   // GitHub Pages serves 404.html for unknown paths
      // F-40: a chunk made from one module under src/<dir>/ is named <dir>-<name> (rover-lab3d-scene, stories-stage), so
      // the budgets' lazy globs (tools/ci/budgets.json) match one chunk each; shared and vendor chunks keep their names
      output: { chunkFileNames: c => { const d = c.facadeModuleId && /[\\/]src[\\/]([^\\/]+)[\\/][^\\/]+$/.exec(c.facadeModuleId); return `assets/${d ? d[1] + '-' : ''}[name]-[hash].js`; },
        // F-78: the shared stylesheet holding src/ui/ui.css keeps the name ui-*.css whichever module its chunk is named
        // after (with ui.css imported by /network/ too, it shares a chunk with tooltip.js); the budgets' lazy_css globs read it
        assetFileNames: a => ((a.originalFileNames || []).some(f => /src[\\/]ui[\\/]ui\.css$/.test(f)) || (a.names || []).includes('tooltip.css') ? 'assets/ui-[hash][extname]' : 'assets/[name]-[hash][extname]') },
    },
  },
  server: { port: 5173 },
});
