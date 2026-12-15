# Phase 9: frontend plan — rovers that drive through the base

14 December 2026. Written the same day as the work, from what the investigation found; it records what was decided
and why. Checks are at the end. Results: `RESULTS.md`.

## 1. What was reported

"When simulating, the rover goes through inside the base", on Cargo Dispatch and on the other pages that show the
same scene.

## 2. What we found (headless Chrome, the dev build, film strips of each scene)

All seven Systems pages, Home and the Explorer draw one scene (`site/src/world/v2-scene.js`). Four faults, one cause
behind the first three: **a place of the base is one point of the road list, every road ends on that point, and the
scene put the place's building, the place's marker and any waiting rover on that same point.**

| # | Fault | Where | Measured |
|---|---|---|---|
| S1 | The habitat stood on the road point of the home base. Every rover that drove to or past the base drove through it. In the dioramas it is drawn larger than life: 26 times its size on Cargo Dispatch, about 410 m long, while the building site is 256 m away and the depot 400 m. The winner's lit route ran through the habitat, and the rover finished half inside it. | `v2-scene.js` `setPackage` | scale 26.3 at BASE, 17.7 at POWER (three solar towers, across the pad road) |
| S2 | A waiting rover stood on its road point. The way from the landing pad to the depot passes the building site 10 m from its point, so the winner drove through the heavy hauler; the small rover waited on the spot where a rover from elsewhere stops to load. | `dispatch/scene3d.js` | |
| S3 | A place without a building is a marker disc. Scaled like a building it became a slab 11 m thick with the rover at the place inside it. Laid flat instead, it was cut by every slope. | `v2-scene.js` | |
| S4 | Rovers and their rings were drawn level on sloping ground: the uphill half lay under the ground, the downhill half floated. | `v2-scene.js` `addActor`, `setTime` | |
| S5 | On Rover Communication two relays stand nearer each other than a rover is drawn long: the hauler stood inside the mid-size rover. | `comm/scene3d.js` | |

## 3. What we do

One fix in the shared scene, so every page gets it; pure geometry in its own module with a node test.

- **`site/src/world/standing.js`** (new, no three.js):
  - `chooseSide`: for a building, the side of its road point with the most room, judged against every road of the
    scene package (points every 10 m) and every other place.
  - `fit`: the largest size, up to the diorama's, at which the building keeps half a drawn rover clear of every road;
    its near edge is moved out past a road that bends into its way, and if that takes more than two rover half-lengths
    it is drawn smaller.
  - `park`: the nearest spot beside a road point that keeps a given distance from the ways a scene drives, from
    buildings, landers and rovers already waiting.
- **`v2-scene.js`**:
  - a building stands beside its road point; the habitat is turned so its airlock faces the road; it sits on the
    ground where it is drawn; it is never drawn wider than half the way to the nearest other place. Fitted again when
    the camera moves, because sizes on screen depend on the camera.
  - a marker is a disc laid over the terrain, re-laid when its size changes.
  - `settle`: a rover is tilted to the slope under it, measured over the size it is drawn at (held at 30 degrees).
  - new for scenes: `buildingAt`, `drawnLength`, `parkSpot`.
- **`dispatch/scene3d.js`**: each rover waits beside the road, 1.3 drawn rover lengths from every way a rover of the
  scene can drive; its way begins with the few metres onto the road. The camera is framed before rovers are placed.
- **`comm/scene3d.js`**: rover size on screen is held to 0.4 of the least gap between two relays.

What does not change: every time on a page (they come from route lengths, not from the picture), the roads drawn,
the flat maps, the page text (the 350-word limits leave no room and nothing said there is wrong).

## 4. Left open

- A parked rover's ring is as wide as two rovers. Where two places are 256 m apart, a passing rover's ring still
  crosses a parked rover's ring; the bodies are clear. Smaller rings would change the scenes' look, which is the
  owner's call.
- On Rover Communication the message starts at the home base's road point, 150 m from where the habitat is now drawn.
  The radio geometry (where the hill blocks) is computed from the road point and is unchanged.
- Phase 8's open items stay open: heightmap decode in a Worker, AgX tone mapping, cascaded shadows, terrain LOD, a
  star catalogue, status by shape.

## 5. Checks

- `site/tests/standing.test.mjs` on the real roads: the old placement is shown to lie across the roads; at every
  size and rover margin tried, no road passes nearer a building than the margin; a parked rover is clear of the way.
- `node --test site/tests/*.test.mjs`, the page budgets, and film strips of each page before and after.
