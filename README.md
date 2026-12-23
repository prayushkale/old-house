# The Old House

A first-person walk through the old house, rebuilt in 3D from the three walkthrough videos. It runs in a normal web browser, with nothing to install for visitors.

## Run it

You need [Node.js](https://nodejs.org) 22.12 or newer.

```sh
npm install
npm run build
npm run preview
```

Open the address it prints. To try it on a phone in the same Wi-Fi, run `npm run preview -- --host` and open the network address on the phone.

While changing code, use `npm run dev` instead.

To put it online, upload the `dist` folder to any static web host. All paths are relative, so it also works from a subfolder.

For Cloudflare, `npm run deploy` builds the app and puts it on the address in `wrangler.jsonc` (`house.prayush.dev`). Sign in once with `npx wrangler login`. `public/_headers` sets how long browsers keep the files.

## Walk around

| | Keyboard and mouse | Phone or tablet |
|---|---|---|
| Walk | W A S D or arrow keys | left thumb |
| Look | mouse | right thumb |
| Doors, lights, fans, a look into the loft | E or click | tap |
| Run | Shift | push the stick to its edge |
| Jump, crouch, torch | Space, C, F | buttons |
| Map | M | Map button |
| Guided walk | G | menu |
| Day or night | N | menu |
| Menu | Esc | Menu button |

On the guided walk the mouse stays free: drag to look around, Space pauses, and W, A, S or D takes over.

A game controller works too: the sticks walk and look, X opens doors and switches lights, A jumps, B crouches, Y is the torch, LB or RT runs, Back opens the map, Start the menu.

Add a room to the address to start there, for example `#kitchen`, `#hall` or `#roof`.

## What is where

- `src/` is the app: drawing, walking, doors and lamps, sound, map and menus. Two helpers run beside the picture so that it never has to wait: `files.worker.ts` downloads and unpacks, `bank.worker.ts` makes the sounds.
- `public/assets/` is the finished house: geometry, textures and baked light. The app needs nothing else.
- `tools/build/` builds the house, see below.
- `tools/survey/` turned the video frames into camera positions and measurements.
- `tests/` checks walking, collisions, the guided walk, sound levels and the automatic picture quality. Run them with `npm test`.

## Change the house

You need Linux, Blender 5.2, Python with numpy, Pillow and OpenCV in `~/.cache/old-house/venv`, and the working files in `~/.cache/old-house` (photos of the materials, small models, the last bake). Without that folder you can change the app, but not the house itself.

```sh
tools/make.sh              # rebuild the geometry, a few seconds
tools/bake.sh 256 1024     # rebake the light: draft quality, about 5 minutes on an RTX 3060
tools/bake.sh 1024 2048    # final quality, about 30 minutes
node tools/probe.mjs http://localhost:5173/ ~/.cache/old-house/build both    # reflections, and what can be seen from where (needs npm run dev)
node tools/finish.mjs ~/.cache/old-house/build public/assets                 # puts the two together
```

After `make.sh` alone, anything you moved shows wrong light until the next bake. The bake uses the graphics card and keeps the machine hot for its whole length. `CPU=1 tools/bake.sh` works without one and takes about 25 times as long.

| Part of the house | File in `tools/build/` |
|---|---|
| Front, kitchen, bedroom, garage, porch, roofs | `front.py` |
| Corridor, hall, loft, store, cream, turquoise and purple rooms | `back.py` |
| The three rooms behind the lane | `annex.py` |
| Ground, trees, road, fence | `garden.py` |
| Furniture and belongings | `props_in.py`, `props_out.py`, `props_store.py`, `props_purple.py`, `props_tq.py`; the scooter in `scooter.py` |
| Stains, cracks, peeling paint | `decals.py`, with the painted marks from `stains.py` |
| Room names, places on the map, the guided walk, the look into the loft | `layout.py` |
| How bright and how warm each room is | `tone.py` |
| Surfaces | `materials.py`, made from photos by `textures.py`, `hero.py` and `foliage.py`, packed by `ktx.py` |
| Sacks, cloths and other soft things | `soft.py` (cloth simulation in Blender), small models in `models.py`, both packed by `modpack.py` |

`mb.py`, `parts.py`, `common.py` and `props.py` hold the building blocks the others use. `build.py` runs the parts at the same time; `SERIAL=1` runs them one after another, which is easier to debug. `holes.py` looks for gaps in walls and roofs, `coplanar.py` for surfaces lying in each other, `facing.py` (part of the bake) for loose cloths whose lit side faces a wall.

## What it is made from

- The shape of the house, the colours and what stands where come from the three videos. Camera positions were computed from the frames. Nothing in the house was measured: the scale is estimated from the height the phone was held at, so lengths can be off by about 5 %.
- Surfaces and some small objects (tyre, tins, bricks, plants) start from free scans by Poly Haven (CC0). Prints, fabrics and labels are painted by `hero.py` after the video, without brand names.
- Typefaces: Yatra One and Mukta, both under the SIL Open Font License.
- Sound is generated in the browser. There are no recordings.

## Check it in a browser

These drive a real Chrome without a window. They need Chrome installed and the house running, here on `npm run preview`.

```sh
node tools/tryout.mjs http://localhost:4173/ doors     # opens and shuts every door; also: things, panels, phone, net (a bad connection)
node tools/perf.mjs http://localhost:4173/ 1920x1080   # time per picture, draw calls and triangles in every room
node tools/seen.mjs http://localhost:4173/ 24          # is anything missing because the app thought it was out of sight?
node tools/shots.mjs http://localhost:4173/ view.jpg 1 1280x720 kitchen=0,0.3,1.6,-14,-8,64    # a picture from any spot: x, y, height, direction, up or down, angle of view
```

With `SOFT=1` in front they draw without the graphics card.

To look for gaps in the building, list every spot a visitor can stand on and send rays out from each of them. The worst gaps come first:

```sh
~/.cache/old-house/venv/bin/python tools/walk.py public/assets/house.json /tmp/spots.json --reach
blender -b --factory-startup -P tools/build/holes.py -- ~/.cache/old-house/build /tmp/spots.json 1000
```

The app draws only what can be seen from the square metre the visitor stands in. `probe.mjs` measures that once, `seen.mjs` checks it from random places. Run both after moving walls, doors or furniture.
