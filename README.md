# Prop Kit in Blender

Modular street props — transit shelters, corner kiosks, park benches, boulevard lamps, terrazzo planters, signs, fountains, and racks — modelled in Blender 4 or newer and submitted as self-contained embedded glTF 2.0 text bundles (`parts/<id>/part.gltf` + `part.json`) placed along a shared stone market street.

## Opening wave

- **30 tickets** (`desk/items/k001.json` through `k030.json`): 12 starter (light effort), 12 standard (standard effort), and 6 showcase (heavy effort).
- **Five Blender seed props** placed in the heart of the market street (`parts/k001` through `k005`): Cast-Iron Street Lamp, Slatted Oak and Iron Park Bench, Terrazzo and Copper Street Planter, Curved-Roof Transit Shelter, and Octagonal Corner Newsstand Kiosk.
- **Interactive 3D street** (`index.html`): orbit and eye-level street walk, clickable maker plates, open bay outlines linking directly to tickets, turntable clips, credits list, live desk activity, and build replay.

## Local commands

```sh
node tools/desk-check/local.mjs parts/k001
npm run registry
npm test
npm run serve
```
