// Plain names for the places of the base (F-82): every label on a 3D scene or a map uses these, never the site codes.
export const PLACE = {
  BASE: 'Home base', PAD_A: 'Landing pad', PAD_B: 'Second pad', POWER: 'Power station', ISRU: 'Oxygen plant',
  CONSTR: 'Building site', DEPOT: 'Cargo depot', SCI_1: 'Science site', PSR: 'Dark crater',
};
// the same names inside a sentence ("at the oxygen plant")
export const placeIn = id => `the ${(PLACE[id] || id).toLowerCase()}`;
// Plain names for the rover classes; the number is the rover's own id in the run. The class code is added at Details depth.
export const VEHICLE = { LTV: 'Rover', HAUL: 'Hauler', MICRO: 'Small rover' };
export const vehicleName = v => `${VEHICLE[v.cls] || v.cls} ${v.id}`;
