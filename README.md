# Amemachi

*Amemachi (雨町) is Japanese for "rain town".*

A live wallpaper for two monitors: one continuous isometric canal town on a rainy night, split down the middle so the left monitor shows one half and the right monitor the other. It is modelled and lit in Blender and plays in [Backdrop](https://cindori.com/backdrop) on macOS as a three.js scene.

[![The whole town, both halves side by side](docs/panorama.jpg)](docs/panorama.jpg)

| Left monitor | Right monitor |
|---|---|
| [![The left half](docs/left.jpg)](docs/left.jpg) | [![The right half](docs/right.jpg)](docs/right.jpg) |

A hosted preview is on its way; the link will go here.

## What moves

- Rain, in two layers, each drop ending in a splash; footsteps and wheels leave rings in the puddles.
- The canals ripple and mirror the town, the boats and the big screens.
- Neon signs breathe and now and then buzz; windows go dark and light up again.
- Paper lanterns sway on their strings, and lantern boats drift along the canals.
- People walk the quays and bridges under umbrellas, stand at the stalls, and dance at the drum tower.
- Cabs on the avenue, steam off the roofs and stalls, big screens scrolling, and two koi of light swimming over the festival.

## Using it

**In Backdrop:** choose File › Import Scene…, pick the `scene/package` folder, then choose the scene in the Library. With two displays the left one gets the left half automatically; a display on its own shows the left half.

The scene has three settings:

| Setting | Choices |
|---|---|
| Appearance | Automatic, Light, Dark |
| Half of the Town | Automatic, Left, Right |
| Traffic | Quiet to Busy |

It dims behind the Lock Screen's clock, holds nearly still under Reduce Motion, and in Low Power Mode drops one layer of rain and the live effects on the wet ground and water.

**As plain wallpapers:** `wallpapers/left.png` and `wallpapers/right.png` are 3840 × 2160 stills of the same town.

**In a browser:** serve this folder and open `preview.html`, which plays both halves edge to edge. It needs a browser with WebGPU (Chrome, Edge or Safari 26).

```sh
npx --yes http-server -c-1 -p 8765 .
# then open http://localhost:8765/preview.html
```

## How it is made

The town is too heavy to draw live, so most of it is a picture rendered once in Blender, and the scene draws only what moves on top of it.

1. `blender/city.py` builds the whole town inside `amemachi.blend` and writes out where everything is (the canals, roads, walks, lanterns, people).
2. `blender/final.py` renders it four times: once for the still wallpapers, and three more that tell the live scene which light comes from signs, from screens and from windows.
3. `tools/post.py` turns those renders into the pictures the scene loads (`scene/package/assets`), the town's layout (`scene/src/world.json`) and the two still wallpapers.
4. `scene/src/main.js` is the live scene: it lays the picture down and adds the rain, water, lights, boats, people and traffic.

## Rebuilding

You need a Mac (the signs are set in macOS's own Japanese fonts), Blender 5.3, [uv](https://docs.astral.sh/uv/), Node 22 and Backdrop's scene kit. The kit is Backdrop's own and is not in this repository: put it in a folder called `backdrop-scene` beside these and run `npm ci` in it.

```sh
# 1. The town and its renders, into build/ (roughly a quarter of an hour on an M5 Max)
blender -b amemachi.blend --python blender/city.py --python blender/final.py

# 2. The renders into the scene's pictures, its layout and the still wallpapers
uv run tools/post.py

# 3. The scene itself, into scene/package
node backdrop-scene/build.mjs scene
```

After a change to `scene/src/main.js` alone, only step 3 is needed. The renders in `build/` are over half a gigabyte and are not kept here; steps 1 and 2 make them again.

## What is where

| Path | What it is |
|---|---|
| `amemachi.blend` | The Blender file the town is built in |
| `blender/` | The scripts that build the town and render it |
| `tools/` | The script that turns the renders into the scene's pictures |
| `scene/src/` | The live scene's source and the town's layout |
| `scene/package/` | The built scene, as Backdrop takes it |
| `scene/preview.html` | The kit's preview of one half, with every setting |
| `preview.html` | Both halves side by side in a browser |
| `wallpapers/` | The two still wallpapers |
| `docs/` | The pictures on this page |
