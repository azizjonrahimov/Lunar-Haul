// Guided tours of the Moon Base Explorer (F-82c). They replace the Stories page: a tour is four steps, each step says
// one thing in plain words and moves the year and the camera to show it (v2.js runs the steps). The old story
// addresses still work: /stories/?s=<id> lands on /explore/?tour=<id>.
// A step: say (one or two sentences of at most 20 words; {key|unit|digits} is a number of the tour's story file,
// story-data/<numbers>.json, shown with its source), scene (a year from the gallery, when it differs from the
// tour's), shot (overview | pads | legs | base | night), at ('landing': just before the year's first landing in
// daylight, which becomes the tour's landing; 'landed': just after it; 'earth-wait': the first time a rover stops for
// want of Earth), site (a place to frame; 'landing' is the pad of the tour's landing),
// dist (camera distance in metres), follow (cargo | rovers | landers).
export const TOURS = [
  { id: 'landing', label: 'A landing', scene: 'p2-marketplace', steps: [
    { say: 'A lander is coming down with cargo from space. Watch the landing pad.', shot: 'pads', at: 'landing', site: 'landing' },
    { say: 'The rovers keep away from the pad for now. The engine throws up dust and stones.', site: 'landing', dist: 1500 },
    { say: 'The lander is down. Its cargo sits on the pad and waits for a rover.', at: 'landed', site: 'landing' },
    { say: 'A rover comes for the cargo. It carries the load to where it is needed.', follow: 'cargo' },
  ] },
  { id: 'sharing-rovers', label: 'Sharing rovers', numbers: 'sharing-rovers', scene: 'p2-inhouse', steps: [
    { say: 'Several companies work at this base. Here each one uses only its own rovers.', shot: 'overview' },
    { say: 'So urgent cargo often waits for a busy rover. The wait is {inhouse_mean|hours|0} on average.', shot: 'pads' },
    { scene: 'p2-marketplace', say: 'Now every rover can take any job. The one that can do it soonest goes.', shot: 'overview' },
    { scene: 'p2-marketplace', say: 'The wait drops to {market_mean|hours|0}, with the very same rovers.', shot: 'pads' },
  ] },
  { id: 'pads-distance', label: 'Pad distance', numbers: 'pads-distance', scene: 'p2-pads-near', steps: [
    { say: 'Here the landing pad is close to the base. The rovers have a short drive.', shot: 'pads' },
    { say: 'But each landing sprays stones. About {impacts_near||0} of them hit the base.', shot: 'base' },
    { scene: 'p2-pads-far', say: 'Now the pad is much farther away. Far fewer stones reach the base.', shot: 'overview' },
    { scene: 'p2-pads-far', say: 'The price is time. Each extra kilometre makes urgent cargo wait {standoff_pct|%|0} longer.', shot: 'legs' },
  ] },
  { id: 'earth-horizon', label: 'Earth out of sight', numbers: 'earth-horizon', scene: 'p2-earth-direct', steps: [
    { say: 'At the south pole, Earth sits low in the sky. Hills often hide it.', shot: 'overview' },
    { say: 'These rovers are guided from Earth. When Earth is hidden they stop, marked by a purple ring.', shot: 'overview', at: 'earth-wait' },
    { say: 'Added up over one year, the rovers wait {dte_wait|hours|0} for Earth.', shot: 'overview' },
    { scene: 'p2-earth-autonomous', say: 'Rovers that drive themselves do not have to wait. They keep working.', shot: 'legs' },
  ] },
  { id: 'month-without-earth', label: 'A month alone', numbers: 'month-without-earth', scene: 'p2-marketplace', steps: [
    { say: 'In its worst month, the base sees Earth only {base_dte|%|0} of the time.', shot: 'overview' },
    { say: 'Two rovers meet on a narrow road. Without a network, people on Earth must sort it out.', shot: 'legs' },
    { say: 'That month, sorting such things out by hand took {without_hand|hours|1}.', shot: 'legs' },
    { say: 'With a radio network the rovers settle it themselves. Help needed from Earth: {with_hand|hours|0}.', shot: 'overview' },
  ] },
];
// old story ids that now open another tour (the landing-pilot story lives on in the Landing Simulator)
export const ALIAS = { 'learned-landing': 'landing' };
export const tourById = id => TOURS.find(t => t.id === (ALIAS[id] || id)) || null;

const KEY = /\{(\w+)\|?([^|}]*)\|?(\d*)\}/g;
// the number keys a step names
export const keysOf = say => [...say.matchAll(KEY)].map(m => m[1]);
// the step's sentence as HTML: each {key|unit|digits} becomes numFn({value, unit, digits, flag, source}) of the
// story's resolved number (components/num.js: the number then carries "Where this comes from"); a dash if it is missing
export function tourHtml(say, numbers, numFn) {
  const esc = s => s.replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' })[c]);
  let out = '', last = 0;
  for (const m of say.matchAll(KEY)) {
    const n = numbers?.[m[1]];
    out += esc(say.slice(last, m.index)) + (n ? numFn({ value: n.value, unit: m[2], digits: Number(m[3] || 0), flag: n.flag, source: n.source }) : '–');
    last = m.index + m[0].length;
  }
  return out + esc(say.slice(last));
}
// the same sentence as plain text (tests, screen-reader labels)
export const tourText = (say, numbers) => tourHtml(say, numbers, ({ value, unit, digits }) => `${Number(value).toFixed(digits)}${unit ? ' ' + unit : ''}`);
