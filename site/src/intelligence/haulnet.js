// HaulNet's forward pass in the browser: the same arithmetic as lunarsim/haulnet/infer.py, from the same model file
// (format "lunarsim-haulnet" v1). Plain arrays, no library: the network has about 120,000 numbers in all.
// site/tests/intelligence.test.mjs holds this file to the model file's check vectors (computed by the Python code).

const JOB_SKIP = 2;   // the job tower does not see the first two offer features (bid_gap, bid_rank)

// y = x W^T + b for one row x; W as rows
function lin(p, name, x) {
  const W = p[name + '.w'], b = p[name + '.b'], out = new Array(W.length);
  for (let i = 0; i < W.length; i++) { const w = W[i]; let s = b[i]; for (let j = 0; j < w.length; j++) s += w[j] * x[j]; out[i] = s; }
  return out;
}
const relu = v => v.map(x => (x > 0 ? x : 0));
function layerNorm(p, name, x) {
  const n = x.length; let mu = 0; for (const v of x) mu += v; mu /= n;
  let va = 0; for (const v of x) va += (v - mu) * (v - mu); va /= n;
  const g = p[name + '.g'], b = p[name + '.b'], s = Math.sqrt(va + 1e-5);
  return x.map((v, i) => (v - mu) / s * g[i] + b[i]);
}
const add = (a, b) => a.map((v, i) => v + b[i]);

// one member on one decision: ctx (C), X (K rows of F) -> {adv (K), eta (K x 3), riskLogit (K x 2), attn (T x T)}
export function memberForward(p, heads, ctx, X) {
  const K = X.length;
  let tok = [lin(p, 'ctx1', ctx), ...X.map(x => lin(p, 'offer2', relu(lin(p, 'offer1', x))))];
  const T = K + 1, d = tok[0].length, dh = d / heads;
  const q = tok.map(t => lin(p, 'attn_q', t)), k = tok.map(t => lin(p, 'attn_k', t)), v = tok.map(t => lin(p, 'attn_v', t));
  const attn = Array.from({ length: T }, () => new Array(T).fill(0));
  const o = Array.from({ length: T }, () => new Array(d).fill(0));
  for (let h = 0; h < heads; h++) {
    const lo = h * dh;
    for (let i = 0; i < T; i++) {
      const s = new Array(T); let mx = -Infinity;
      for (let j = 0; j < T; j++) { let dot = 0; for (let c = 0; c < dh; c++) dot += q[i][lo + c] * k[j][lo + c]; s[j] = dot / Math.sqrt(dh); if (s[j] > mx) mx = s[j]; }
      let z = 0; for (let j = 0; j < T; j++) { s[j] = Math.exp(s[j] - mx); z += s[j]; }
      for (let j = 0; j < T; j++) { const a = s[j] / z; attn[i][j] += a / heads; for (let c = 0; c < dh; c++) o[i][lo + c] += a * v[j][lo + c]; }
    }
  }
  tok = tok.map((t, i) => layerNorm(p, 'ln1', add(t, lin(p, 'attn_o', o[i]))));
  tok = tok.map(t => layerNorm(p, 'ln2', add(t, lin(p, 'ff2', relu(lin(p, 'ff1', t))))));
  const adv = tok.slice(1).map(t => lin(p, 'adv', t)[0]);
  const job = X.map(x => relu(lin(p, 'job2', relu(lin(p, 'job1', [...x.slice(JOB_SKIP), ...ctx])))));
  return { adv, eta: job.map(j => lin(p, 'eta', j)), riskLogit: job.map(j => lin(p, 'risk', j)), attn };
}

const sigmoid = x => 1 / (1 + Math.exp(-x));
const mean = a => a.reduce((s, v) => s + v, 0) / a.length;
const std = a => { const m = mean(a); return Math.sqrt(mean(a.map(v => (v - m) * (v - m)))); };

export class HaulNet {
  constructor(doc) {
    if (doc.format !== 'lunarsim-haulnet' || doc.version !== 1) throw new Error('not a lunarsim-haulnet v1 model file');
    this.doc = doc; this.heads = doc.arch.heads; this.members = doc.members;
    this.offerFeatures = doc.features.offer; this.contextFeatures = doc.features.context;
    const cal = doc.calibration || {};
    this.riskA = cal.risk_a || [1, 1]; this.riskB = cal.risk_b || [0, 0]; this.etaWiden = cal.eta_widen || 0;
    const g = doc.gate || {};
    this.gateZ = g.z ?? 1; this.gateMargin = g.margin ?? 0; this.gateAgree = g.agree ?? true;
  }

  get nParams() { let n = 0; const count = a => (Array.isArray(a[0]) ? a.reduce((s, r) => s + r.length, 0) : a.length); for (const m of this.members) for (const k of Object.keys(m)) n += count(m[k]); return n; }

  // ensemble outputs for one decision
  forward(ctx, X) {
    const outs = this.members.map(p => memberForward(p, this.heads, ctx, X)), K = X.length, M = outs.length;
    const advMembers = outs.map(o => o.adv);
    const col = k => advMembers.map(a => a[k]);
    const eta = [], risk = [];
    for (let k = 0; k < K; k++) {
      const e = [0, 1, 2].map(i => mean(outs.map(o => o.eta[k][i]))).sort((a, b) => a - b);
      e[0] -= this.etaWiden; e[2] += this.etaWiden;
      eta.push(e.map(Math.exp));
      risk.push([0, 1].map(i => sigmoid(this.riskA[i] * mean(outs.map(o => o.riskLogit[k][i])) + this.riskB[i])));
    }
    const T = K + 1, attn = Array.from({ length: T }, (_, i) => Array.from({ length: T }, (_, j) => mean(outs.map(o => o.attn[i][j]))));
    return { advMean: Array.from({ length: K }, (_, k) => mean(col(k))), advStd: Array.from({ length: K }, (_, k) => std(col(k))), advMembers, eta, risk, attn, members: M };
  }

  // {pick, wanted, handedBack, out, rel: {mean, std}}; index 0 is the marketplace's pick
  decide(ctx, X, gated = true) {
    const out = this.forward(ctx, X), K = X.length;
    if (K < 2) return { pick: 0, wanted: 0, handedBack: false, out, rel: { mean: [0], std: [0] } };
    const rel = out.advMembers.map(a => a.map(v => v - a[0]));
    const m = Array.from({ length: K }, (_, k) => mean(rel.map(r => r[k]))), s = Array.from({ length: K }, (_, k) => std(rel.map(r => r[k])));
    let k = 0; for (let i = 1; i < K; i++) if (m[i] < m[k]) k = i;
    if (k === 0) return { pick: 0, wanted: 0, handedBack: false, out, rel: { mean: m, std: s } };
    if (!gated) return { pick: k, wanted: k, handedBack: false, out, rel: { mean: m, std: s } };
    let sure = m[k] + this.gateZ * s[k] < -this.gateMargin;
    if (this.gateAgree) sure = sure && rel.every(r => r[k] < 0);
    return { pick: sure ? k : 0, wanted: k, handedBack: !sure, out, rel: { mean: m, std: s } };
  }
}
