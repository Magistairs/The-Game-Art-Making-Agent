# Kit: two characters, two buildings and two grounds from agy

One small kit that looks like one game: agy, an image generator, drew the characters, the
buildings and the details of the grounds, which scripts lay out as tiles. Rebuilding it is free: the scripts read the committed
agy images and never call agy. [style.md](style.md) is its style document,
[palette.json](palette.json) its palette and [contract.json](contract.json) its style contract.

| Asset | Script | Output |
|---|---|---|
| The sailor, walking down, left, right and up, 4 frames each (48x64) | [sailor.py](sailor.py), from the sheets [down](../sailor/walk-sheet.jpg), [right](../sailor/walk-side.jpg) and [up](../sailor/walk-up.jpg) | `sailor.png`, `sailor.json`, `sailor.gif` |
| The shopkeeper, walking down, 4 frames (48x64) | [keeper.py](keeper.py), from [keeper.jpg](keeper.jpg) | `keeper.png`, `keeper.json`, `keeper.gif` |
| A cottage (208x160) | [cottage.py](cottage.py), from [cottage.jpg](cottage.jpg) | `cottage.png` |
| A fishing shop (208x160) | [shop.py](shop.py), from [shop.jpg](shop.jpg) | `shop.png` |
| Grass and sand, seamless ground tiles (32x32) | [grass.py](grass.py), [sand.py](sand.py), from [grounds.jpg](grounds.jpg) | `grass.png`, `sand.png` |
| The 16 transition tiles from sand to grass | `transitions.py` | `shore-transitions.png`, `.json`, `-preview.png` |
| The scene | [scene.json](scene.json), `scene.py` | `scene.png` |

Each agy image has its prompt next to it (`<name>.prompt.md`). In such an image one drawn pixel
covers a block of image pixels, about 9 for the characters and 4.5 for the buildings and the grounds.
[pixel_grid.py](../../processes/agy-sprite/scripts/pixel_grid.py) of `agy-sprite` turns each block into
exactly one pixel, so nothing is blurred or scaled and every asset has the same pixel size; the colours
are then brought to the palette. [agy.py](agy.py) holds what is specific to this kit: grids, sizes, the
shadow of the buildings and the layout of the grounds. The sailor walking left is the mirror of
the one walking right.

A prompt alone does not fix the pixel size. [shop.guide.png](shop.guide.png), a reference image made
by a script, holds the real sailor and a plain block for the building on one exact grid: agy then
drew the shop on that same grid. It did not keep the size of the block (140 pixels wide, the shop has
178), probably because it copied the cottage that the prompt gives as the style.

The same grid is not enough either: in a first cottage, [cottage-front.jpg](cottage-front.jpg), agy drew
the roof in blocks of 2x2 equal pixels, so it looked half as fine as the shop. In
[cottage.guide.png](cottage.guide.png) that roof is a flat colour, and agy drew its tiles again with the
shop as the reference. The first cottage stays here only because the shop's prompt refers to it. The sailor in the
images of the buildings is there for scale only, and the scripts leave him out.

Both grounds come from one agy image, half grass and half sand, with the shop as the style reference.
No 32x32 part of it repeats well: its tufts and ripples are far apart, and the eye counts them. So
`grass.py` and `sand.py` list which tufts and ripples to take and where they go in the tile, close
together and wrapping around its edges; their pixels are agy's, in the palette's colours.

Look at `scene.png` at its real scale, and at
`sailor.gif` (the four walks at once) and `keeper.gif`.

## Draw everything

From the repository root, with Pillow installed (`pwsh -File tools/install.ps1` makes the
`.venv`):

```
./tools/render-examples.ps1
```

It runs the commands of [render.json](render.json), from this folder, and rebuilds every
image of the kit. The same commands by hand, from `examples/kit/` (`python` on Windows):

```
python3 ../../processes/code-drawn/scripts/draw.py sailor.py palette.json sailor.png --palette-only --preview sailor.gif --scale 6 --ground "#27552d"
python3 ../../processes/code-drawn/scripts/draw.py keeper.py palette.json keeper.png --palette-only --preview keeper.gif --scale 6 --ground "#27552d"
python3 ../../processes/code-drawn/scripts/draw.py cottage.py palette.json cottage.png --palette-only
python3 ../../processes/code-drawn/scripts/draw.py shop.py palette.json shop.png --palette-only
python3 ../../processes/code-drawn/scripts/draw.py grass.py palette.json grass.png --palette-only
python3 ../../processes/code-drawn/scripts/draw.py sand.py palette.json sand.png --palette-only
python3 ../../processes/transition-tiles/scripts/transitions.py sand.png grass.png . --name shore --pixel-art
python3 ../../processes/setup/scripts/scene.py contract.json scene.json scene.png --scale 2
```

## Check everything

From `examples/kit/`; each command exits 0:

```
python3 ../../processes/setup/scripts/contract.py contract.json
python3 ../../processes/setup/scripts/check_asset.py contract.json sailor.png --kind character
python3 ../../processes/setup/scripts/check_asset.py contract.json keeper.png --kind character
python3 ../../processes/setup/scripts/check_asset.py contract.json cottage.png --kind building
python3 ../../processes/setup/scripts/check_asset.py contract.json shop.png --kind building
python3 ../../processes/setup/scripts/check_asset.py contract.json grass.png --kind ground
python3 ../../processes/setup/scripts/check_asset.py contract.json sand.png --kind ground
python3 ../../processes/setup/scripts/kit_check.py contract.json kit.json
python3 ../../processes/agy-tiles/scripts/tiles.py check grass.png sand.png
```

`check_asset.py` measures every frame of the characters' sheets, `kit_check.py` compares the scale
and the palette of the six assets, and `tiles.py check` measures the seams of the two
ground tiles. `./tools/test.ps1` runs `kit_check.py` (which covers the asset checks) and `tiles.py check`, and compares a redraw of the kit with the
committed images.
