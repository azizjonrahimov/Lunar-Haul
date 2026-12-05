// Landing Simulator (F-7; rebuilt for F-82e): the terminal-descent environment in the browser with the trained policy or
// the classical law. Episodes run on the JS port (env.js / physics.js, parity-checked against Python), are computed up
// front and then played back; the score counter, reward re-scoring and Monte Carlo panel all read logged quantities only.
// F-82e changed the page around the engine, not the engine: the first screen is the side view with a short strip of
// flight numbers and two rows of buttons (lander, pilot); what the page says at Simple depth is in plain words; the start
// number, the full list of pilots, the reward rules, the landing tables, the pilots' cards and the constants are under
// "Go deeper", the technical ones at Details depth.
import './lab.css';
import * as Plot from '@observablehq/plot';
import * as P from './physics.js';
import { CLASSES, TOUCHDOWN, TIPOVER_DEG, TIPOVER_SOURCE } from './classes.js';
import { DescentEnv, REWARDS_BY_VERSION, ENV_VERSION, DT_S, MAX_STEPS, obsVersionOf } from './env.js';
const RV = v => REWARDS_BY_VERSION[v] || REWARDS_BY_VERSION[ENV_VERSION];   // reward table for an env version
import { classicalAction } from './classical.js';
import { MlpPolicy, checkPolicy } from '../policy.js';
import { loadTerrain } from '../terrain.js';
import { num, esc, fmt } from '../components/num.js';
import { mountFigures } from '../components/figure.js';
import { afterFirstPaint } from '../ui/after-paint.js';
import { createTimescale } from '../ui/timescale.js';

const $ = id => document.getElementById(id);
const BASE = import.meta.env.BASE_URL, POL = BASE + 'lab/policies/';
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
// F-50: the shared time scale for the replay (real time to start); the 3D view above has the keys and the URL
const speed = createTimescale({ speeds: [1, 2, 5, 0], value: 1, label: 'Playback', id: 'l-speed', keys: false, url: false });
document.getElementById('l-speed-host').replaceWith(speed.el);
const TOL = { policy: '#4477AA', classical: '#EE6677' };
const TOL_TAG = { bc_v3: '#AA3377', bcv3: '#AA3377', bcml: '#4477AA', bc: 'var(--tol-cyan)', baseline: '#228833', hover_bonus: 'var(--tol-yellow)', no_eta: 'var(--tol-grey)', hover_bonus_v1: 'var(--tol-grey)' };   // Tol bright per policy tag; yellow, cyan and grey as theme tokens (3:1 on the light page)
const st = { index: null, policies: {}, checks: {}, terrain: null, pad: null, ep: null, ghost: null, frame: 0, playing: false, last: 0, raf: 0, outcomes: {}, who: '', end: '' };
const ui = { cls: 'CLPS' };   // the lander in play (the first row of buttons)
const SIZE = { CLPS: 'small', MK1: 'medium', LARGE: 'large' };
const tonnes = k => `${Math.round(CLASSES[k].m_gate_kg / 1000)} t`;
const FAIL = { velocity: 'it hit the ground too fast', tilt: 'it was tilted or turning too much', sensor: 'its height reading failed near the ground', offpad: 'it came down too far from the target',
  timeout: 'it was still in the air when time ran out', lost: 'it flew away' };
const PILOT = { policy: 'learned pilot', classical: 'classic autopilot' };

async function getJson(url) { const r = await fetch(url); if (!r.ok) throw new Error(`${url}: HTTP ${r.status}`); return r.json(); }
const status = m => { const el = $('l-status'); if (el.textContent !== m) el.textContent = m; };   // the line over the stage

// ---------- boot ----------
async function boot() {
  try { st.index = await getJson(POL + 'index.json'); } catch (e) { status(`Could not load the pilots (${e.message}).`); return; }
  for (const id of st.index.policies) {
    try {
      const [doc, chk] = await Promise.all([getJson(POL + id + '.json'), getJson(POL + id + '.check.json').catch(() => null)]);
      st.policies[id] = new MlpPolicy(doc); st.checks[id] = chk ? checkPolicy(st.policies[id], chk) : null;
    } catch (e) { status(`The pilot ${id} could not be read: ${e.message}`); }
  }
  try {   // terrain profile under the side view (context only; the env uses a flat ground plane with a sampled slope)
    st.terrain = await loadTerrain(BASE + 'terrain/hero/');
    const sites = await getJson(BASE + 'terrain/hero/sites.json').catch(() => null);
    st.pad = sites && sites.pads && sites.pads['1'] ? sites.pads['1'].PAD_A : [st.terrain.sizeM[0] / 2, st.terrain.sizeM[1] / 2];
  } catch (e) { st.terrain = null; }
  wire(); renderPolicyCards(); renderClassOptions(); renderConstants(); renderRewardPanel(); await renderMonteCarlo();
  run();
}

// ---------- controllers ----------
// Policy ids are lander_<CLASS>_<tag>_s<seed>. PPO cards carry a training block; the imitation-learned cards (bc, bcml)
// do not, so class, reward variant and method fall back to the id. Order = how the lab offers them: the best learned
// lander first (imitation + DAgger from the memoryless classical law), then the comparisons, then the failure demos.
const TAG_ORDER = ['bc_v3', 'bcv3', 'bcml', 'bc', 'baseline', 'hover_bonus', 'no_eta', 'hover_bonus_v1'];   // an observation-v3 clone, once published, is the default
const TAG_LABEL = { bc_v3: 'copies the autopilot, remembers its height readings', bcv3: 'copies the autopilot, remembers its height readings', bcml: 'copies the autopilot that has no memory', bc: 'copies the autopilot', baseline: 'trial and error', hover_bonus: 'trial and error, paid to hover (second rules)', hover_bonus_v1: 'trial and error, paid to hover (first rules)', no_eta: 'trial and error, no pay for staying up' };
function meta(p) {
  const t = p.doc.training || {}, m = String(p.id).match(/^lander_([A-Za-z0-9]+)_(.+)_s(\d+)$/) || [], tag = m[2] || '';
  return { cls: t.cls || m[1], tag, seed: t.seed ?? (m[3] !== undefined ? +m[3] : undefined),
    variant: t.reward_variant || (tag.startsWith('bc') ? 'baseline' : tag.replace(/_v\d+$/, '')),
    method: t.algo || (tag.startsWith('bc') ? 'imitation + DAgger' : '?'), label: TAG_LABEL[tag] || tag };
}
const rank = p => { const k = TAG_ORDER.indexOf(meta(p).tag); return k < 0 ? TAG_ORDER.length : k; };
function policiesFor(cls) { return Object.values(st.policies).filter(p => meta(p).cls === cls).sort((a, b) => rank(a) - rank(b) || (a.id < b.id ? -1 : 1)); }
function policyFor(cls) { return policiesFor(cls).find(p => !meta(p).tag.startsWith('hover_bonus')) || null; }
function hoverPolicy() {   // the reward-hacking demo: the env-v1 hover-bonus policy hovers out the clock; v2 is in the list
  const hs = Object.values(st.policies).filter(p => meta(p).variant === 'hover_bonus');
  return hs.find(p => (p.doc.env_version || 1) === 1) || hs[0] || null;
}
function renderClassOptions() {
  const cls = ui.cls, pols = policiesFor(cls), pol = policyFor(cls), sel = $('l-ctrl');
  sel.innerHTML = pols.map(p => `<option value="${esc(p.id)}"${p === pol ? ' selected' : ''}>Neural network: ${esc(meta(p).label)} (${esc(p.id)})</option>`).join('') + '<option value="classical">Classical guidance law (ZEM/ZEV, no learning)</option>';
  $('l-ctrl-note').textContent = pol ? '' : `No pilot has learned to fly the ${SIZE[cls]} lander yet, so the classic autopilot flies it.`;
  const hp = hoverPolicy(); $('l-hover').disabled = !hp;
  $('l-hover-note').textContent = hp ? `Loads ${hp.id}, trained with η = ${RV(hp.doc.env_version || 1).hover_bonus.eta} per step alive (env v${hp.doc.env_version || 1} rewards).` : 'The hover-bonus policy is not published yet; the button works once its file is.';
  syncPicks();
}
// the two rows of buttons on the first screen: which lander, and the learned pilot or the classic autopilot
function syncPicks() {
  const learned = $('l-ctrl').value !== 'classical';
  for (const b of $('l-landers').querySelectorAll('button')) b.setAttribute('aria-pressed', String(b.dataset.cls === ui.cls));
  for (const b of $('l-pilots').querySelectorAll('button')) {
    b.setAttribute('aria-pressed', String((b.dataset.pilot === 'learned') === learned));
    if (b.dataset.pilot === 'learned') b.disabled = !policyFor(ui.cls);
  }
}

/* runEpisode -> {frames:[{state, thrust, tf, reward, cum, obs}], recs, outcome, env, seed, ctrl} */
function runEpisode(cls, ctrl, seed, opts, policy, variant = 'baseline', envVersion = ENV_VERSION) {
  const obsVersion = ctrl === 'policy' && policy && policy.obsNames ? obsVersionOf(policy.obsNames) : 2;   // a policy sees the observation its card was trained on
  const env = new DescentEnv({ cls, variant, envVersion, randomize: opts.randomize, sensor: opts.sensor, obsVersion });
  let obs = env.reset(seed), cum = 0;
  const frames = [{ state: Float64Array.from(env.state), thrust: env.thrustN, tf: env.thrustN / (env.cls.t_max_n * env.thrustScale), reward: 0, cum: 0, action: [0, 0, 0] }], recs = [];
  for (let k = 0; k < MAX_STEPS + 1; k++) {
    const a = ctrl === 'classical' ? Array.from(classicalAction(env)) : policy.act(obs);
    const r = env.step(a); obs = r.obs; cum += r.reward; recs.push(r.rec);
    frames.push({ state: Float64Array.from(env.state), thrust: r.thrust, tf: r.rec.tf, reward: r.reward, cum, action: a });
    if (r.terminated || r.truncated) return { frames, recs, outcome: r.outcome, env, seed, ctrl, cls, policyId: policy ? policy.id : null, envVersion };
  }
  throw new Error('episode did not terminate');
}

function run(policyOverride) {
  const cls = ui.cls, choice = $('l-ctrl').value, seed = Math.max(0, Math.floor(+$('l-seed').value) || 0);
  const ctrl = policyOverride || choice !== 'classical' ? 'policy' : 'classical';
  const opts = { randomize: $('l-rand').checked, sensor: $('l-sensor').checked };
  const pol = policyOverride || st.policies[choice] || policyFor(cls);
  const ver = pol ? (pol.doc.env_version || 1) : ENV_VERSION;   // score a policy (and its classical comparison) with the rewards it was trained on
  const variant = pol && ctrl === 'policy' && RV(ver)[meta(pol).variant] ? meta(pol).variant : 'baseline';
  try {
    st.ep = runEpisode(cls, ctrl, seed, opts, pol, variant, ctrl === 'policy' ? ver : ENV_VERSION);
    const other = ctrl === 'policy' ? 'classical' : (pol ? 'policy' : null);
    st.ghost = other ? runEpisode(cls, other, seed, opts, pol, other === 'policy' ? variant : 'baseline', ctrl === 'policy' ? ver : ENV_VERSION) : null;
  } catch (e) { status(`This landing could not be flown: ${e.message}`); return; }
  st.ep.variant = variant;
  const rwKey = `${st.ep.envVersion}|${st.ep.variant}`;   // reward version or variant changed: show its weights (else keep the user's sliders)
  if (rwKey !== st.rwKey) { st.rwKey = rwKey; fillPresets(); $('rw-preset').value = st.ep.variant; $('rw-preset').dispatchEvent(new Event('change')); }
  const o = st.ep.outcome;
  // what the line over the stage says: who flies while the landing plays, how it ended once it is down (telemetry())
  st.who = policyOverride ? 'pilot that was paid to hover' : PILOT[ctrl];
  st.end = (o.ok ? `Landed ${fmt(Math.hypot(...o.miss_m), 1)} m from the target, at ${fmt(Math.abs(o.v_td[2]), 1)} m/s.` : `No safe landing: ${FAIL[o.failure_kind] || o.failure_kind}.`) +
    (st.ghost ? ` From the same start the ${PILOT[st.ghost.ctrl]} ${st.ghost.outcome.ok ? 'landed' : 'did not land safely'}.` : '');
  // the same in the study's terms (Details depth)
  $('l-detail').textContent = `${cls} · ${ctrl === 'policy' ? st.ep.policyId : 'classical law'} · start number ${seed}${opts.randomize ? '' : ' (no dispersion)'}${opts.sensor ? '' : ' (perfect sensors)'}: ${o.ok ? 'landed inside every touchdown limit' : 'failed: ' + o.failure_kind}, miss ${fmt(Math.hypot(...o.miss_m), 1)} m, ${st.ep.frames.length - 1} steps, scored with the env v${st.ep.envVersion} reward.` +
    (st.ghost ? ` Same start with the ${st.ghost.ctrl === 'policy' ? 'policy' : 'classical law'}: ${st.ghost.outcome.ok ? 'inside the limits' : st.ghost.outcome.failure_kind}, miss ${fmt(Math.hypot(...st.ghost.outcome.miss_m), 1)} m.` : '');
  st.frame = reduced.matches || speed.x === 0 ? st.ep.frames.length - 1 : 0;
  setPlaying(st.frame < st.ep.frames.length - 1); rescore(); draw();
}

// ---------- playback ----------
function setPlaying(p) { st.playing = p; $('l-play').textContent = p ? 'Pause' : 'Replay'; $('l-play').setAttribute('aria-pressed', String(p)); if (p) { st.last = 0; if (!st.raf) st.raf = requestAnimationFrame(tick); } }
function tick(now) {
  st.raf = 0; if (!st.playing || !st.ep) return;
  const dt = st.last ? Math.min(0.1, (now - st.last) / 1000) : 0; st.last = now;
  st.frame = Math.min(st.ep.frames.length - 1, st.frame + dt * (speed.x || 1) / DT_S);
  if (st.frame >= st.ep.frames.length - 1) { setPlaying(false); draw(); return; } draw();
  st.raf = requestAnimationFrame(tick);
}

// ---------- drawing: side view + telemetry + score ----------
function sideView(ep, k, ghost) {
  const cv = $('l-side'), dpr = Math.min(2, devicePixelRatio || 1), r = cv.getBoundingClientRect(), W = r.width, H = r.height;
  if (cv.width !== Math.round(W * dpr)) { cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); }
  const ctx = cv.getContext('2d'); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  const css = n => getComputedStyle(cv).getPropertyValue(n).trim();
  const psi = ep.env.approach, e = [Math.cos(psi), Math.sin(psi)];
  const along = s => s[P.X] * e[0] + s[P.Y] * e[1];
  const all = ep.frames.concat(ghost ? ghost.frames : []), ds = all.map(f => along(f.state));   // fit both paths
  const maxD = Math.max(50, ...ds.map(d => -d)), overD = Math.max(60, ...ds), maxZ = Math.max(80, ...all.map(f => f.state[P.Z]));
  const x0 = -maxD * 1.08, x1 = Math.max(maxD * 0.25, overD * 1.1), zTop = maxZ * 1.15, zBot = -maxZ * 0.12;
  // room for what lies over the stage: the line at its top, and on a wide screen the buttons over its foot
  const padT = 78, padB = W > 640 ? 84 : 64;   // a phone has the strip of numbers over the foot
  const sx = W / (x1 - x0), sz = (H - padT - padB) / (zTop - zBot);
  const X = d => 10 + (d - x0) * sx, Z = z => H - padB - (z - zBot) * sz;
  ctx.fillStyle = '#060608'; ctx.fillRect(0, 0, W, H);
  // terrain profile along the approach azimuth through the pad, heights relative to the pad (context only)
  if (st.terrain) {
    const [px, py] = st.pad, h0 = st.terrain.height(px, py); ctx.beginPath(); ctx.moveTo(X(x0), H);
    for (let i = 0; i <= 200; i++) { const d = x0 + (x1 - x0) * i / 200, hh = st.terrain.height(px + d * e[0], py + d * e[1]) - h0; ctx.lineTo(X(d), Z(hh)); }
    ctx.lineTo(X(x1), H); ctx.closePath(); ctx.fillStyle = '#2a2b2f'; ctx.fill();
  }
  ctx.strokeStyle = 'rgba(255,255,255,.35)'; ctx.beginPath(); ctx.moveTo(X(x0), Z(0)); ctx.lineTo(X(x1), Z(0)); ctx.stroke();
  // SPLICE delivery radius on the ground
  ctx.fillStyle = 'rgba(34,136,51,.85)'; ctx.fillRect(X(-TOUCHDOWN.delivery_radius_m), Z(0) - 3, (2 * TOUCHDOWN.delivery_radius_m) * sx, 6);
  ctx.fillStyle = css('--ink-2') || '#aaa'; ctx.font = '11px ' + (css('--font-sans') || 'sans-serif');
  ctx.fillText(`target ±${TOUCHDOWN.delivery_radius_m} m`, X(-TOUCHDOWN.delivery_radius_m), Z(0) + 16);
  const path = (frames, upto, col, dash) => { ctx.strokeStyle = col; ctx.setLineDash(dash); ctx.lineWidth = 2; ctx.beginPath(); frames.slice(0, upto + 1).forEach((f, i) => { const xx = X(along(f.state)), zz = Z(f.state[P.Z]); i ? ctx.lineTo(xx, zz) : ctx.moveTo(xx, zz); }); ctx.stroke(); ctx.setLineDash([]); };
  if (ghost) path(ghost.frames, ghost.frames.length - 1, TOL[ghost.ctrl] + '99', [5, 5]);
  const kk = Math.floor(k), f = ep.frames[kk];
  path(ep.frames, kk, TOL[ep.ctrl], []);
  // lander glyph: body tilted with the in-plane thrust angle, flame length ~ throttle
  const lx = X(along(f.state)), lz = Z(f.state[P.Z]), [ux, uy, uz] = P.thrustDirection(f.state[P.TX], f.state[P.TY]), uin = ux * e[0] + uy * e[1], ang = Math.atan2(uin, uz);
  ctx.save(); ctx.translate(lx, lz); ctx.rotate(ang);
  const fl = 6 + 22 * Math.max(0, f.tf); ctx.fillStyle = 'rgba(255,190,90,.9)'; ctx.beginPath(); ctx.moveTo(-3, 6); ctx.lineTo(3, 6); ctx.lineTo(0, 6 + fl); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#e8e4da'; ctx.fillRect(-6, -8, 12, 14); ctx.strokeStyle = '#e8e4da'; ctx.beginPath(); ctx.moveTo(-6, 6); ctx.lineTo(-10, 12); ctx.moveTo(6, 6); ctx.lineTo(10, 12); ctx.stroke(); ctx.restore();
  // the start of the approach is where the path begins, top left; the line over the stage and the strip say the rest
}

function telemetry(ep, k) {
  const f = ep.frames[Math.floor(k)], s = f.state, t = Math.floor(k) * DT_S, src = `This ${ep.cls} landing, flown in the page (JS port of lunar/Descent-v0, start number ${ep.seed})`;
  const prop = Math.max(0, s[P.M] - ep.env.mDry), done = Math.floor(k) >= ep.frames.length - 1, ok = done && ep.outcome.ok, score = f.cum;
  const signed = (score >= 0 ? '+' : '−') + Math.abs(score).toFixed(1);
  // the strip in the corner of the stage: five plain numbers; four more at Details depth. They are this landing's own
  // values, worked out in the page as it plays.
  const rows = [['Time', `${t.toFixed(1)} s`], ['Height', `${fmt(Math.max(0, s[P.Z]), 0)} m`], ['Speed down', `${fmt(-s[P.VZ], 1)} m/s`], ['Speed across', `${fmt(Math.hypot(s[P.VX], s[P.VY]), 1)} m/s`], ['Fuel left', `${fmt(prop, 0)} kg`],
    ['Throttle', `${fmt(100 * f.tf, 0)} %`, 1], ['To the target', `${fmt(Math.hypot(s[P.X], s[P.Y]), 1)} m`, 1], ['Tilt', `${fmt(P.tiltDeg(s[P.TX], s[P.TY]), 1)}°`, 1], ['Score', signed, 1]];
  $('l-tele').innerHTML = rows.map(([a, b, deep]) => `<div${deep ? ' class="details-only"' : ''}><dt>${a}</dt><dd>${b}</dd></div>`).join('');
  status(done ? st.end : `The ${st.who} flies the ${SIZE[ep.cls]} lander.`);
  const el = $('l-score'); el.textContent = signed;
  el.classList.toggle('neg', score < 0 && !ok); el.classList.toggle('ok', ok);
  $('l-score-note').innerHTML = (done ? (ok ? 'The final score of this landing.' : 'The final score. This landing was not a safe one.') : 'The score so far, as the landing plays above.') +
    ` <span class="details-only">The sum of the ${esc(ep.variant)} reward of env v${ep.envVersion}${ep.variant === 'hover_bonus' ? ', which pays η = 0.3 for every step in the air' : ''}.</span>`;
}
let lastTele = 0;
function draw() {   // canvas every frame; the DOM telemetry at most 10 times a second (and always when playback stops)
  if (!st.ep) return; sideView(st.ep, st.frame, st.ghost);
  const now = performance.now(); if (!st.playing || now - lastTele > 100) { telemetry(st.ep, st.frame); lastTele = now; }
}

// ---------- reward rules: re-score the last episode with different weights ----------
const TERMS = [
  ['alpha', 'α · velocity-field error', -0.2, 0, 0.005, 'per step: |v − v_target| (m/s)'], ['near_gain', 'near-ground tracking gain (v2)', 0, 6, 0.1, 'α is multiplied by 1 + gain · max(0, 1 − z / 30 m)'], ['beta', 'β · thrust', -1, 0, 0.01, 'per step: thrust / max thrust'],
  ['eta', 'η · staying alive', 0, 0.5, 0.005, 'per step: 1'], ['delta', 'δ · tilt below 30 m', -0.2, 0, 0.005, 'per step below 30 m: max(0, tilt − 6°) / 6'],
  ['zeta', 'ζ · attitude rate below 30 m', -0.05, 0, 0.001, 'per step below 30 m: rate (°/s)'], ['low_time', 'time below 30 m', -0.1, 0, 0.005, 'per step below 30 m: 1'],
  ['low_thrust', 'thrust² below 10 m (plume)', -0.5, 0, 0.01, 'per step below 10 m: (thrust / max)²'], ['kappa', 'κ · landing bonus', 0, 50, 0.5, 'once: 0.5 + 0.5·e^(−miss/10 m) if in the box'],
  ['crash', 'crash penalty', -5, 0, 0.05, 'once: m/s outside the velocity box'], ['lost', 'lost penalty', -50, 0, 0.5, 'once: left the 3 km box'],
];
function termSums(ep) {   // Σ of each term's multiplier over the episode; total reward = Σ_k weight_k · S_k
  const S = Object.fromEntries(TERMS.map(t => [t[0], 0]));
  for (const r of ep.recs) {
    S.alpha += r.vErr; S.near_gain += Math.max(0, 1 - r.z / 30) * r.vErr; S.beta += r.tf; S.eta += 1;
    if (r.z < 30) { S.delta += Math.max(0, r.tiltDeg - TOUCHDOWN.tilt_max_deg) / 6; S.zeta += r.rateDps; S.low_time += 1; if (r.z < 10) S.low_thrust += r.tf * r.tf; }
    if (r.terminal === 'touchdown') {
      if (r.out.touchdown_ok) S.kappa += 0.5 + 0.5 * Math.exp(-Math.hypot(...r.out.miss_m) / 10);
      else S.crash += Math.max(0, Math.abs(r.out.v_td[2]) - TOUCHDOWN.vz_max_mps) + Math.max(0, Math.hypot(r.out.v_td[0], r.out.v_td[1]) - TOUCHDOWN.vh_max_mps);
    } else if (r.terminal === 'lost') S.lost += 1;
  }
  return S;
}
function weights() { return Object.fromEntries(TERMS.map(t => [t[0], +$('rw-' + t[0]).value])); }
function fillPresets() { const ver = st.ep ? st.ep.envVersion : ENV_VERSION, cur = $('rw-preset').value; $('rw-preset').innerHTML = Object.keys(RV(ver)).map(v => `<option value="${v}">${v} (env v${ver})</option>`).join(''); if (cur) $('rw-preset').value = cur; }
function renderRewardPanel() {
  $('l-rw').innerHTML = TERMS.map(([k, lab, lo, hi, step, what]) => `<div class="rw-row"><label for="rw-${k}">${lab} <span class="muted small">${esc(what)}</span></label>
    <input id="rw-${k}" type="range" min="${lo}" max="${hi}" step="${step}" value="${RV(ENV_VERSION).baseline[k]}"><output id="rw-${k}-v" class="mono"></output></div>`).join('');
  for (const [k] of TERMS) $('rw-' + k).addEventListener('input', rescore);
  fillPresets();
  $('rw-preset').addEventListener('change', e => { const v = RV(st.ep ? st.ep.envVersion : ENV_VERSION)[e.target.value]; for (const [k] of TERMS) $('rw-' + k).value = v[k]; rescore(); });
}
function rescore() {
  if (!st.ep) return; const w = weights(), S = termSums(st.ep), base = RV(st.ep.envVersion)[st.ep.variant];
  const score = W => TERMS.reduce((acc, [k]) => acc + (k === 'near_gain' ? W.alpha * W.near_gain * S.near_gain : W[k] * S[k]), 0);   // alpha·(1 + g·f) splits into two linear parts
  for (const [k] of TERMS) $(`rw-${k}-v`).textContent = (+w[k]).toString();
  const total = score(w), orig = score(base), logged = st.ep.frames[st.ep.frames.length - 1].cum;
  $('rw-out').innerHTML = `<table class="w-table"><tr><th>Term</th><th class="n">Σ multiplier</th><th class="n">× weight</th><th class="n">= contribution</th></tr>` +
    TERMS.map(([k, lab]) => `<tr><td>${lab}</td><td class="n">${fmt(S[k], 2)}</td><td class="n">${k === 'near_gain' ? `${w[k]} × α` : w[k]}</td><td class="n">${fmt(k === 'near_gain' ? w.alpha * w.near_gain * S[k] : w[k] * S[k], 2)}</td></tr>`).join('') +
    `<tr><th>Episode score with these weights</th><td></td><td></td><td class="n"><b>${fmt(total, 2)}</b></td></tr></table>` +
    `<p class="small muted">The ${esc(st.ep.variant)} reward of env v${st.ep.envVersion} (the one this run was scored with) gives ${fmt(orig, 2)}; logged during the run: ${fmt(logged, 2)}. They agree because the score is a sum of these terms.</p>`;
  const hoverPay = w.eta * MAX_STEPS, landMax = w.kappa;
  $('rw-hover').textContent = `Under these rules, staying in the air until time runs out earns ${fmt(hoverPay, 1)} points. The best landing earns ${fmt(landMax, 1)}. ` +
    (hoverPay > landMax ? 'Hovering pays more than landing, so a pilot that learns under these rules learns to hover.' : 'Landing pays more than hovering.');
}

// ---------- Monte Carlo panel (outcome tables written by lunarsim.lander.evaluate) ----------
function wilson(k, n, z = 1.96) { if (!n) return [NaN, NaN]; const p = k / n, d = 1 + z * z / n, c = p + z * z / (2 * n), h = z * Math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)); return [(c - h) / d, (c + h) / d]; }
async function renderMonteCarlo() {
  const cls = ui.cls, ids = st.index.outcomes.filter(id => id === `classical_${cls}` || id.startsWith(`lander_${cls}_`));
  const tables = [];
  for (const id of ids) { try { st.outcomes[id] = st.outcomes[id] || await getJson(POL + `outcomes_${id}.json`); tables.push(st.outcomes[id]); } catch (e) { /* listed but missing */ } }
  const host = $('l-mc');
  if (!tables.length) { host.innerHTML = `<p class="muted">No landing tables for the ${SIZE[cls]} lander yet.</p>`; return; }
  const tagOf = t => (String(t.policy).match(/^lander_[A-Za-z0-9]+_(.+)_s\d+$/) || [])[1] || '';
  const label = t => t.policy.startsWith('classical') ? 'Classic autopilot' : `${TAG_LABEL[tagOf(t)] || t.policy}`, colour = t => t.policy.startsWith('classical') ? TOL.classical : (TOL_TAG[tagOf(t)] || TOL.policy);
  // scatter: the classical law and the three learned landers the lab compares; the rest (failure demos) are in the pass-rate chart
  const shown = t => t.policy.startsWith('classical') || ['bc_v3', 'bcv3', 'bcml', 'bc', 'baseline'].includes(tagOf(t));
  tables.sort((a, b) => (a.policy.startsWith('classical') ? -1 : TAG_ORDER.indexOf(tagOf(a))) - (b.policy.startsWith('classical') ? -1 : TAG_ORDER.indexOf(tagOf(b))));
  const rows = tables.flatMap(t => t.episodes.map(e => ({ shown: shown(t), controller: label(t), seed: e.seed, miss_x_m: e.miss_m[0], miss_y_m: e.miss_m[1], miss_r_m: Math.hypot(...e.miss_m), ok: e.ok, failure_kind: e.failure_kind || 'none', vz_td: e.v_td[2] })));
  const R = 60, inside = rows.filter(r => r.shown && Math.abs(r.miss_x_m) <= R && Math.abs(r.miss_y_m) <= R), outN = rows.filter(r => r.shown).length - inside.length;
  const circle = Array.from({ length: 73 }, (_, i) => ({ x: 50 * Math.cos(i * Math.PI / 36), y: 50 * Math.sin(i * Math.PI / 36) }));
  const scatter = Plot.plot({ width: 420, height: 420, aspectRatio: 1, x: { domain: [-R, R], label: 'miss east (m) →' }, y: { domain: [-R, R], label: '↑ miss north (m)' },
    color: { domain: tables.map(label), range: tables.map(colour), legend: false }, style: { background: 'transparent' },
    marks: [Plot.line(circle, { x: 'x', y: 'y', stroke: 'currentColor', strokeOpacity: 0.4, strokeDasharray: '4,3' }), Plot.ruleX([0], { strokeOpacity: 0.15 }), Plot.ruleY([0], { strokeOpacity: 0.15 }),
      Plot.dot(inside, { x: 'miss_x_m', y: 'miss_y_m', stroke: 'controller', symbol: d => d.ok ? 'circle' : 'times', r: 2.6, strokeOpacity: 0.75 })] });
  const rates = tables.map(t => { const n = t.episodes.length, k = t.episodes.filter(e => e.ok).length, [lo, hi] = wilson(k, n); return { controller: label(t), n, passed: k, pass_rate: k / n, ci_lo: lo, ci_hi: hi }; });
  const passPlot = Plot.plot({ width: 460, height: 60 + 46 * rates.length, marginLeft: 190, marginRight: 120, x: { domain: [0, 1], label: 'share of safe landings →', tickFormat: '%' },
    y: { label: null }, style: { background: 'transparent' },
    marks: [Plot.ruleY(rates, { y: 'controller', x1: 'ci_lo', x2: 'ci_hi', stroke: d => d.controller.startsWith('Classic') ? TOL.classical : TOL.policy, strokeWidth: 3 }),
      Plot.dot(rates, { y: 'controller', x: 'pass_rate', fill: d => d.controller.startsWith('Classic') ? TOL.classical : TOL.policy, r: 5 }),
      Plot.text(rates, { y: 'controller', x: 'ci_hi', text: d => `${(100 * d.pass_rate).toFixed(1)} % (${d.passed}/${d.n})`, dx: 8, textAnchor: 'start' })] });
  const failures = tables.map(t => `<tr><td>${esc(label(t))}</td>${['none', 'velocity', 'tilt', 'sensor', 'offpad', 'timeout', 'lost'].map(k => `<td class="n">${t.summary.failure_counts[k === 'none' ? 'none' : k] || 0}</td>`).join('')}</tr>`).join('');
  host.innerHTML = '';
  const fig = (name, svgEl, data, caption, summary) => {
    svgEl.querySelectorAll('g[aria-label]').forEach(g => g.removeAttribute('aria-label'));   // Plot labels plain <g>s, which ARIA forbids
    svgEl.setAttribute('role', 'img'); svgEl.setAttribute('aria-label', summary);
    const f = document.createElement('figure'); f.className = 'fig'; f.dataset.figure = name;
    const body = document.createElement('div'); body.className = 'fig-body'; body.appendChild(svgEl); f.appendChild(body);
    const cap = document.createElement('figcaption'); cap.innerHTML = caption; f.appendChild(cap);
    const sc = document.createElement('script'); sc.type = 'application/json'; sc.dataset.rows = ''; sc.textContent = JSON.stringify(data); f.appendChild(sc); host.appendChild(f); };
  const svgOf = el => el.tagName.toLowerCase() === 'svg' ? el : el.querySelector('svg');
  const src = tables.map(t => `outcomes_${t.policy}.json (n = ${t.n}, start numbers ${t.seed0}…, sensor model ${t.sensor ? 'on' : 'off'})`).join('; ');
  fig(`landing-dispersion-${cls}`, svgOf(scatter), rows, `Where every landing of the ${SIZE[cls]} lander came down, seen from above (${tables.filter(shown).map(t => `<span aria-hidden="true" style="color:${colour(t)}">●</span> ${esc(label(t))}`).join(", ")}). A ring is a safe landing, a cross is not. The dashed circle lies 50 m from the target. ${outN ? `${outN} landings beyond ${R} m are not drawn; the CSV has them.` : ''} <span class="details-only">Source: ${esc(src)}.</span>`, `Where the landings of the ${SIZE[cls]} lander came down: ${tables.map(t => `${label(t)}, half within ${t.summary.components.miss_r_m.p50.toFixed(1)} m of the target`).join("; ")}. The CSV download has every landing.`);
  fig(`landing-pass-rate-${cls}`, svgOf(passPlot), rates, `The share of landings that were safe: slow, upright and within 50 m of the target. Every pilot flew the same starts. <span class="details-only">The limits: |v_z| ≤ 2 m/s, v_h ≤ 1 m/s, tilt ≤ 6°, rate ≤ 2°/s, landed tilt ≤ ${TIPOVER_DEG}°, miss ≤ 50 m. The bars are 95 % Wilson intervals.</span>`, `Safe landings: ${rates.map(r => `${r.controller} ${(100 * r.pass_rate).toFixed(1)} % (${r.passed} of ${r.n})`).join("; ")}.`);
  host.insertAdjacentHTML('beforeend', `<div class="l-fail details-only"><table class="w-table small"><caption class="small muted">Failure counts by kind</caption><tr><th>Controller</th><th class="n">ok</th><th class="n">velocity</th><th class="n">tilt</th><th class="n">sensor</th><th class="n">off-pad</th><th class="n">timeout</th><th class="n">lost</th></tr>${failures}</table></div>`);
  mountFigures(host);
}

// ---------- policy cards and constants ----------
function renderPolicyCards() {
  const ids = Object.values(st.policies).sort((a, b) => rank(a) - rank(b) || (a.id < b.id ? -1 : 1)).map(p => p.id);
  $('l-cards').innerHTML = ids.length ? ids.map(id => {
    const p = st.policies[id], t = p.doc.training || {}, M = meta(p), fe = t.final_eval || {}, chk = st.checks[id], mc = st.index.outcomes.includes(id);
    return `<div class="card-lite"><h3>${esc(id)}</h3><p class="small">${esc(M.label)}${t.steps ? ` · ${t.steps.toLocaleString('en-GB')} steps` : ''} · reward <b>${esc(M.variant)}</b> (env v${p.doc.env_version || 1}) · class ${esc(M.cls || '?')} · network ${p.layers.map(l => l.w.length).join('–')} (${p.obsDim} inputs, observation v${p.obsNames ? obsVersionOf(p.obsNames) : 2}) · training seed ${M.seed ?? '?'}</p>
      <p class="small">End-of-training check: ${fe.pass_rate !== undefined ? num({ value: 100 * fe.pass_rate, unit: `% in the box (${fe.episodes} episodes)`, flag: 'Modelled', digits: 0, source: `${id}.json training.final_eval` }) : '–'}${mc ? ' · Monte Carlo below' : ''}</p>
      <p class="small ${chk && chk.ok ? 'pass' : 'fail'}">Browser runtime check: ${chk ? `${chk.n} vectors against the ${chk.against}: max |Δaction| ${chk.maxErr.toExponential(1)} (tolerance ${chk.tolerance})${chk.sb3 ? `; against Stable-Baselines3 (float32): ${chk.sb3.maxErr.toExponential(1)} (tolerance ${chk.sb3.tolerance})` : ''} — ${chk.ok ? 'matches Python' : 'DOES NOT MATCH'}` : 'no check file'}</p></div>`;
  }).join('') : '<p class="muted">No trained policies published yet.</p>';
}
function renderConstants() {
  const cls = CLASSES[ui.cls], keys = [['m_gate_kg', 'Mass at the gate', 'kg', 0], ['prop_gate_kg', 'Propellant at the gate', 'kg', 0], ['t_max_n', 'Maximum thrust', 'N', 0], ['t_min_n', 'Throttle floor', 'N', 0], ['isp_s', 'Specific impulse', 's', 0], ['tilt_max_deg', 'Maximum tilt', '°', 0], ['tilt_rate_max_dps', 'Slew-rate limit', '°/s', 0]];
  const flag = f => String(f).split(' ')[0];
  $('l-consts').innerHTML = keys.map(([k, lab, u, d]) => `<tr><th scope="row">${lab}</th><td>${num({ value: cls[k], unit: u, flag: flag(cls.flags[k]), digits: d, source: cls.sources[k] })}${/conflicting/.test(cls.flags[k]) ? ' <span class="small muted">(sources conflict)</span>' : ''}</td></tr>`).join('') +
    `<tr><th scope="row">Touchdown box</th><td>${num({ value: TOUCHDOWN.vz_max_mps, unit: 'm/s down', flag: 'Spec', digits: 1, source: TOUCHDOWN.source })}, ${num({ value: TOUCHDOWN.vh_max_mps, unit: 'm/s across', flag: 'Spec', digits: 1, source: TOUCHDOWN.source })}, ${num({ value: TOUCHDOWN.delivery_radius_m, unit: 'm radius', flag: 'Spec', digits: 0, source: TOUCHDOWN.source })}</td></tr>` +
    `<tr><th scope="row">Tip-over limit</th><td>${num({ value: TIPOVER_DEG, unit: '°', flag: 'Spec', digits: 0, source: TIPOVER_SOURCE })}</td></tr>`;
}

function wire() {
  // the two rows of buttons: built once, kept in step by syncPicks()
  $('l-landers').innerHTML = Object.keys(SIZE).map(k => `<button class="btn" type="button" data-cls="${k}" aria-pressed="false">${SIZE[k][0].toUpperCase() + SIZE[k].slice(1)} · ${tonnes(k)}</button>`).join('');
  $('l-pilots').innerHTML = '<button class="btn" type="button" data-pilot="learned" aria-pressed="false">Learned pilot</button><button class="btn" type="button" data-pilot="classical" aria-pressed="false">Classic autopilot</button>';
  const setLander = k => { ui.cls = k; renderClassOptions(); renderConstants(); renderMonteCarlo(); };
  $('l-landers').addEventListener('click', e => { const b = e.target.closest('button'); if (!b || b.dataset.cls === ui.cls) return; setLander(b.dataset.cls); run(); });
  $('l-pilots').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b || b.disabled) return;
    const pol = policyFor(ui.cls); $('l-ctrl').value = b.dataset.pilot === 'learned' && pol ? pol.id : 'classical'; syncPicks(); run();
  });
  $('l-ctrl').addEventListener('change', () => { syncPicks(); run(); });
  for (const id of ['l-rand', 'l-sensor']) $(id).addEventListener('change', () => run());
  $('l-run').addEventListener('click', () => run());
  $('l-play').addEventListener('click', () => { if (!st.ep) return; if (!st.playing && st.frame >= st.ep.frames.length - 1) st.frame = 0; setPlaying(!st.playing); });
  // the pilot that was paid to hover flies the lander it was trained on; its button is far down the page, so the stage comes into view
  $('l-hover').addEventListener('click', () => {
    const hp = hoverPolicy(); if (!hp) return;
    if (meta(hp).cls && CLASSES[meta(hp).cls] && meta(hp).cls !== ui.cls) setLander(meta(hp).cls);
    run(hp); $('lander').scrollIntoView({ block: 'center', behavior: reduced.matches ? 'auto' : 'smooth' });
  });
  $('l-random').addEventListener('click', () => { $('l-seed').value = String(Math.floor(Math.random() * 100000)); run(); });
  new ResizeObserver(() => draw()).observe($('l-side'));
  document.addEventListener('visibilitychange', () => { if (document.hidden) setPlaying(false); });
}

if (import.meta.env.DEV) window.__lab = { st, runEpisode, termSums, draw };  // dev-only probe for checks
afterFirstPaint(boot);   // F-40: policies and terrain after the text (mobile LCP)
