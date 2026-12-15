// The site's map (F-82, Phase 7): every page with the name of what it does, the navigation, and the old addresses that
// now redirect. One list, read by the Vite config (page inputs, redirect pages), the header and footer (lib/pages.mjs)
// and the tests (site/tests/site-*.test.mjs). GitHub Pages has no server redirects, so each old address is a small page.

// rebuilt: true once the page meets the Phase 7 rules (length, reading level, plain words); the length and reading
// tests are enforced on rebuilt pages and list the others as still to do.
export const PAGES = [
  { path: '', name: 'Home', job: 'What LunarHaul is, in one sentence, one 3D scene, three numbers, four steps', rebuilt: true },
  { path: 'explore/', name: 'Moon Base Explorer', job: 'Fly around the base in 3D; guided tours', rebuilt: true },
  { path: 'site-finder/', name: 'Base Site Finder', job: 'Compare places for a base near the south pole: where, when, how sure', rebuilt: true },
  { path: 'moon-base/', name: 'The Moon Base', job: "NASA's plan in three phases, and what it has not decided yet", rebuilt: true },
  { path: 'dispatch/', name: 'Cargo Dispatch', job: 'How a delivery job finds a rover', rebuilt: true },
  { path: 'traffic/', name: 'Traffic Control', job: 'How rovers and landers share roads and pads without crashing', rebuilt: true },
  { path: 'landing-safety/', name: 'Landing Safety', job: 'Where a landing throws sand and stones, where rovers wait, and whether a hill can do the job of a kilometre', rebuilt: true },
  { path: 'communication/', name: 'Rover Communication', job: 'How rovers of different makers talk and stay in step', rebuilt: true },
  { path: 'fault-detection/', name: 'Fault Detection', job: 'How the base spots a rover that reports the wrong position', rebuilt: true },
  { path: 'intelligence/', name: 'Network Intelligence', job: 'HaulNet: a small network beside the marketplace that looks a week ahead, says how sure it is, and hands back', rebuilt: true },   // Phase 8
  { path: 'fleet/', name: 'Fleet', job: 'The vehicles, each on a 3D turntable with three facts', rebuilt: true },
  { path: 'simulators/landing/', name: 'Landing Simulator', job: 'Watch a pilot land a cargo lander', rebuilt: true },
  { path: 'simulators/driving/', name: 'Driving Simulator', job: 'Drive a rover yourself', rebuilt: true },
  { path: 'simulators/mission/', name: 'Mission Planner', job: 'Set up a base and run a year', rebuilt: true },
  { path: 'findings/', name: 'Findings', job: 'Six things we learned, one card each', rebuilt: true },
  { path: 'publications/', name: 'Publications', job: 'The four papers, newest first: what each asks, found and could not show; PDF and citation', rebuilt: true },
  { path: 'approach/', name: 'Our Approach', job: 'How the research is done, in five steps; data downloads', rebuilt: true },
  { path: 'about/', name: 'About', job: 'Who, why, credits, what changed', rebuilt: true },
];

// unlisted pages: built, not in the navigation. `until` names the step that folds the page into a listed one.
export const UNLISTED = [
  { path: 'account/', name: 'Account' },                        // linked from the footer only
  { path: 'explore/replay/', name: 'Replay a run' },            // opened by Mission Planner's "Watch this year in 3D"
  { path: 'design/', name: 'Design system' }, { path: 'design/stage/', name: '3D stage' },   // development pages (noindex)
];

// Top navigation: six items, four of them menus (F-88: Explore became a menu; The Moon Base joins it in F-83). A fourth "Systems" entry has room (LEAD: one more page may come).
export const NAV = [
  { label: 'Explore', id: 'nav-explore', items: [['explore/', 'Moon Base Explorer'], ['site-finder/', 'Base Site Finder']] },
  { label: 'Systems', id: 'nav-systems', items: [['moon-base/', 'The Moon Base'], ['dispatch/', 'Cargo Dispatch'], ['traffic/', 'Traffic Control'], ['landing-safety/', 'Landing Safety'], ['communication/', 'Rover Communication'], ['fault-detection/', 'Fault Detection'], ['intelligence/', 'Network Intelligence']] },   // Phase 8: the "one more page" the Systems menu had room for
  ['fleet/', 'Fleet'],
  { label: 'Simulators', id: 'nav-simulators', items: [['simulators/landing/', 'Landing Simulator'], ['simulators/driving/', 'Driving Simulator'], ['simulators/mission/', 'Mission Planner']] },
  ['findings/', 'Findings'],
  { label: 'About', id: 'nav-about', items: [['approach/', 'Our Approach'], ['publications/', 'Publications'], ['about/', 'About']] },
];
export const FOOT = [['account/', 'Account']];

// Old address -> new address. `hash`: an old anchor that now lives on another page. `query`: a renamed query key.
// `pending`: the old page is still served until the named step folds it in; the redirect is then switched on by
// deleting the old page and this key (site/tests/site-redirects.test.mjs lists what is still pending).
export const REDIRECTS = [
  { from: 'world/', to: 'explore/' },
  { from: 'world/trace/', to: 'explore/replay/' },
  { from: 'stories/', to: 'explore/', query: { s: 'tour' } },   // the stories became the Explorer's guided tours (src/world/tours.js)
  { from: 'atc/', to: 'traffic/', hash: { '#market': 'dispatch/', '#inside': 'fleet/', '#earth': 'communication/' } },
  { from: 'protocol/', to: 'communication/', hash: { '#p7': 'fault-detection/', '#p6': 'dispatch/' } },
  { from: 'network/', to: 'fault-detection/' },
  { from: 'vehicles/', to: 'fleet/' },
  { from: 'lab/', to: 'simulators/landing/' },
  { from: 'lab/lander/', to: 'simulators/landing/' },
  { from: 'lab/rover/', to: 'simulators/driving/' },
  { from: 'simulator/', to: 'simulators/mission/' },   // simulator/v2/ and simulator/engine/ stay: the built v2 page and the engine files
  { from: 'results/', to: 'findings/' },
  { from: 'paper/', to: 'publications/' },
  { from: 'method/', to: 'approach/' },
  { from: 'data/', to: 'approach/#data' },
  { from: 'verification/', to: 'approach/#checks' },
  { from: 'verify/', to: 'approach/#checks' },
  { from: 'changelog/', to: 'about/#changes' },
  { from: 'research/earth-sky/', to: 'communication/#earth-sky' },
];

const escAttr = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const nameOf = to => { const p = to.replace(/[#?].*$/, ''); const e = [...PAGES, ...UNLISTED].find(x => x.path === p); if (!e) throw new Error(`redirect target ${to} is not a page`); return e.name; };

// The page served at an old address: it goes to the new one at once and keeps ?query and #anchor (a meta refresh and a
// plain link cover browsers without JavaScript).
export function redirectHtml(base, r) {
  const url = base + r.to, name = nameOf(r.to);
  const js = `(function(){var b=${JSON.stringify(base)},t=${JSON.stringify(r.to)},H=${JSON.stringify(r.hash || {})},Q=${JSON.stringify(r.query || {})},h=location.hash,q=location.search;` +
    `if(H[h]){t=H[h];h=''}if(q){var p=new URLSearchParams(q),o=new URLSearchParams();p.forEach(function(v,k){o.append(Q[k]||k,v)});q='?'+o}` +
    `var i=t.indexOf('#'),th=i<0?'':t.slice(i);if(i>=0)t=t.slice(0,i);location.replace(b+t+q+(h||th))})()`;
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Moved: ${escAttr(name)} · LunarHaul</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="${escAttr(url)}">
<script>${js}</script>
<meta http-equiv="refresh" content="0; url=${escAttr(url)}">
</head>
<body>
<p>This page has moved: <a href="${escAttr(url)}">${escAttr(name)}</a>.</p>
</body>
</html>
`;
}
