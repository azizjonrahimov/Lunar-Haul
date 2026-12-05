// Num: one number with its unit and its source. Isomorphic (build time in Node, run time in the browser): returns an
// HTML string. Every number on the site goes through here, and a number with no kind or no source stops the build.
// F-82 (Phase 7): the flag chip is no longer drawn. The number itself opens a small "Where this comes from" popover on
// click, hover or keyboard focus (src/ui/popover.js): what kind of number it is in plain words, then the file.
export const FLAGS = {
  Measured: 'Measured: observed on flown hardware or in a published test',
  Spec: 'Spec: a published specification or requirement',
  Modelled: 'Modelled: produced by the LunarHaul simulation',
  Assumed: 'Assumed: a modelling assumption, varied in sensitivity runs',
};
export const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

export function fmt(value, digits = 1) {
  if (value === null || value === undefined || !Number.isFinite(+value)) return '–';
  if (Math.abs(+value) < 0.5 * 10 ** -digits) value = 0;   // no "-0.00"
  return (+value).toLocaleString('en-GB', { minimumFractionDigits: digits, maximumFractionDigits: digits });
}

/* The attributes that make any element a number with a source: data-kind (one of FLAGS), data-src (the file and what it
   is) and tabindex, so the popover opens from the keyboard too. Throws without a kind or a source. */
export function srcAttrs(flag, source, who = 'num') {
  if (!FLAGS[flag]) throw new Error(`${who}: flag must be one of ${Object.keys(FLAGS).join(', ')} (got ${flag})`);
  if (!source || !String(source).trim()) throw new Error(`${who}: a number needs its source (flag ${flag})`);
  return ` data-kind="${flag}" data-src="${esc(source)}" tabindex="0"`;
}

/* num({value, unit, flag, source, digits, pm}) -> HTML. pm: ± half-width, shown at Details depth only (same unit). */
export function num({ value, unit = '', flag, source = '', digits = 1, pm = null }) {
  const v = fmt(value, digits), u = unit ? `<span class="u">${esc(unit)}</span>` : '';
  const pmTxt = pm === null ? '' : `<span class="u details-only"> ± ${fmt(pm, digits)}</span>`;
  return `<span class="num"${srcAttrs(flag, source)}><span class="v">${v}</span>${pmTxt}${u}</span>`;
}

// Before F-82 the flag chip was upgraded to a tooltip button after each render. There is no chip now; pages that are not
// rebuilt yet still call this, and it does nothing (the popover works by delegation).
export const upgradeFlags = () => [];
