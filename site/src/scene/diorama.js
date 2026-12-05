// What Home and the Systems scenes share (F-82): the moment of the base's year they open on, and the sizes things are
// drawn at. The scenes are dioramas: buildings, rovers and landers are larger than life (a fixed size on screen), so a
// visitor can see them from across the base. The Explorer keeps its own sizes and has a "True size" switch.
export const DAY = { scene: 'P2', t: 5099.47 };   // daylight, low Sun from the side, a lander standing on the landing pad
export const DIORAMA = { vehicle: 56, landerDown: 92, landerFlying: 64, site: 100, pins: false };   // pixels on screen
// three colours that stay apart for colour-blind readers (Paul Tol's bright set), for things told apart by colour and shape
export const TRIO = ['#4477AA', '#CCBB44', '#EE6677'];
