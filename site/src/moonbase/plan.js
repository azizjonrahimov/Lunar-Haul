// The Moon Base (F-83): what stands on the ground in each of NASA's three phases. Shared by the flat map and the 3D
// scene. NASA names the vehicles and the number of places, not where they go: the places here are our base's
// (scene/places.js), chosen to match each phase's list (look around and land first; power, radios and cargo next; homes
// last). VIPER is drawn with the kit's VIPER-sized MICRO rover (its own Fleet model is a separate kit). The pressurized rover and the MoonFall drones are counted in the words, not drawn: the Fleet has no model of them.
export const SITES = [['PAD_A', 'SCI_1', 'PSR'], ['PAD_A', 'SCI_1', 'PSR', 'PAD_B', 'POWER', 'DEPOT'], ['PAD_A', 'SCI_1', 'PSR', 'PAD_B', 'POWER', 'DEPOT', 'BASE', 'CONSTR']];
// The flat map is a plan, not a map: each place where it reads clearly (MAP.wide at 1366 px, MAP.phone at 390 px, in
// the stage's own pixels), the roads drawn straight, phase by phase. The 3D scene puts them where they are on the ground.
export const MAP = {
  wide: { W: 1150, H: 432, at: { DEPOT: [300, 215], BASE: [405, 245], CONSTR: [480, 195], PAD_B: [575, 320], POWER: [560, 135], PAD_A: [670, 180], SCI_1: [770, 250], PSR: [860, 320] }, legend: [500, 412] },
  phone: { W: 390, H: 250, at: { DEPOT: [60, 120], BASE: [130, 145], CONSTR: [178, 98], PAD_B: [215, 180], POWER: [150, 42], PAD_A: [245, 66], SCI_1: [300, 120], PSR: [345, 178] }, legend: [20, 238] },
};
export const ROADS = [
  [['PAD_A', 'SCI_1'], ['SCI_1', 'PSR']],
  [['PAD_A', 'SCI_1'], ['SCI_1', 'PSR'], ['PAD_A', 'POWER'], ['POWER', 'DEPOT'], ['DEPOT', 'PAD_B']],
  [['PAD_A', 'SCI_1'], ['SCI_1', 'PSR'], ['PAD_A', 'POWER'], ['POWER', 'CONSTR'], ['CONSTR', 'BASE'], ['BASE', 'DEPOT'], ['BASE', 'PAD_B']],
];
// icon: its size on screen in the 3D scene when far off (pixels; the landers keep their order of size), else 22;
// kind: how the flat map draws it; from/until: the phases it stands in (1-3); off: metres east and north of its place
// in the 3D scene; px: pixels right and down of its place on the flat map
export const ITEMS = [
  { id: 'l1', icon: 30, cls: 'CLPS', kind: 'lander', at: 'PAD_A', off: [0, 0], px: [0, 0], from: 1, name: 'Small lander' },
  { id: 'viper', cls: 'MICRO', kind: 'rover', at: 'PSR', off: [-110, 40], px: [26, -12], from: 1, until: 1, name: 'VIPER, the ice rover' },
  { id: 'ltv1', cls: 'LTV', kind: 'rover', at: 'PAD_A', off: [-90, -70], px: [-28, 14], from: 1, name: 'Rover' },
  { id: 'ltv2', cls: 'LTV', kind: 'rover', at: 'SCI_1', off: [-80, -50], px: [26, -10], from: 1, name: 'Rover', label: false },
  { id: 'l2', icon: 42, cls: 'MK1', kind: 'lander', at: 'PAD_B', off: [0, 0], px: [0, 0], from: 2, until: 2, name: 'Bigger lander' },
  { id: 'mast', icon: 30, cls: 'comms_mast', kind: 'mast', at: 'DEPOT', off: [70, 80], px: [-30, -8], from: 2, name: 'Radio mast' },
  { id: 'ltv3', cls: 'LTV', kind: 'rover', at: 'DEPOT', off: [-70, -60], px: [24, 14], from: 2, name: 'Rover', label: false },
  { id: 'ltv4', cls: 'LTV', kind: 'rover', at: 'POWER', off: [-80, 40], px: [-30, 6], from: 2, name: 'Rover', label: false },
  { id: 'micro', cls: 'MICRO', kind: 'rover', at: 'PAD_B', off: [90, 70], px: [28, -6], from: 2, name: 'Small rover' },
  { id: 'c1', cls: 'cargo_pallet', kind: 'cargo', at: 'DEPOT', off: [40, -40], px: [-20, 14], from: 2, name: 'Cargo' },
  { id: 'c2', cls: 'cargo_pallet', kind: 'cargo', at: 'DEPOT', off: [58, -28], px: [-30, 14], from: 2, name: 'Cargo', label: false },
  { id: 'l3', icon: 58, cls: 'LARGE', kind: 'lander', at: 'PAD_B', off: [0, 0], px: [0, 0], from: 3, name: 'Heavy cargo lander' },
  { id: 'haul1', cls: 'HAUL', kind: 'rover', at: 'BASE', off: [90, -70], px: [-30, -10], from: 3, name: 'Hauler' },
  { id: 'haul2', cls: 'HAUL', kind: 'rover', at: 'PAD_B', off: [-100, 60], px: [-32, -4], from: 3, name: 'Hauler', label: false },
  { id: 'c3', cls: 'cargo_pallet', kind: 'cargo', at: 'BASE', off: [70, 50], px: [22, -12], from: 3, name: 'Cargo', label: false },
  { id: 'c4', cls: 'cargo_pallet', kind: 'cargo', at: 'CONSTR', off: [50, -50], px: [22, -8], from: 3, name: 'Cargo', label: false },
];
export const inPhase = (it, n) => n >= it.from && n <= (it.until ?? 3);
