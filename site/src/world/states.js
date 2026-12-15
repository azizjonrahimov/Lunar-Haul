// Rover states of the scene packages (B-31) and how /world/ draws them; shared by the 3D scene and the 2D plan
// (kept free of three.js so the tier-0 plan loads light).
// state -> [ring colour (Tol bright / the instrument accents), plain words, shape]
// Phase 8 P3: status by shape as well as colour, after the Astro UXDS status symbols (normal and standby: circle,
// caution: triangle, serious: diamond, critical: square; 'ring' is the hollow standby circle, 'off' a grey dot), so a
// state reads without colour vision and in greyscale. The shape goes on the pin head (3D), inside the rover's square
// (plan) and on the legend swatch.
export const STATE_STYLE = {
  idle: ['#d7dde6', 'idle', 'ring'], driving: ['#6fcde9', 'driving', 'circle'], loading: ['#228833', 'loading or unloading', 'circle'],
  team_lift: ['#66CCEE', 'carrying with a team', 'circle'], parked_night: ['#8a8f99', 'parked for the night', 'off'],
  standdown: ['#f0a54a', 'holding outside a landing keep-out', 'triangle'],
  waiting_for_earth: ['#AA3377', 'waiting for Earth (no link)', 'diamond'], failed: ['#EE6677', 'recovering from a fault', 'square'],
};
export const SHAPES = ['circle', 'ring', 'off', 'triangle', 'diamond', 'square'];
export const stateShape = state => (STATE_STYLE[state] || STATE_STYLE.idle)[2];

/* drawShape(ctx, shape, x, y, r): the status glyph on a 2D canvas, centred at (x, y), fitting a circle of radius r;
   fills with the current fillStyle (the hollow 'ring' strokes with it) */
export function drawShape(ctx, shape, x, y, r) {
  ctx.beginPath();
  if (shape === 'triangle') { ctx.moveTo(x, y - r); ctx.lineTo(x + r * 0.87, y + r * 0.5); ctx.lineTo(x - r * 0.87, y + r * 0.5); ctx.closePath(); }
  else if (shape === 'diamond') { ctx.moveTo(x, y - r); ctx.lineTo(x + r, y); ctx.lineTo(x, y + r); ctx.lineTo(x - r, y); ctx.closePath(); }
  else if (shape === 'square') { const s = r * 0.75; ctx.rect(x - s, y - s, 2 * s, 2 * s); }
  else ctx.arc(x, y, shape === 'off' ? r * 0.45 : r * 0.7, 0, 2 * Math.PI);
  if (shape === 'ring') { const lw = ctx.lineWidth; ctx.lineWidth = Math.max(1, r * 0.35); ctx.strokeStyle = ctx.fillStyle; ctx.stroke(); ctx.lineWidth = lw; }
  else ctx.fill();
}
