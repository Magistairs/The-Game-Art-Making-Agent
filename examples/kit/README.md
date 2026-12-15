# Kit: a sailor, two buildings and two grounds, drawn by code

One small kit made only by code, free and replayable: its character, buildings and ground are
meant to look like one game. [style.md](style.md) is its style document,
[palette.json](palette.json) its palette and [contract.json](contract.json) its style contract.

| Asset | Script | Output |
|---|---|---|
| The sailor, walking down, left, right and up, 4 frames each (48x64) | [sailor.py](sailor.py) | `sailor.png`, `sailor.json`, `sailor.gif` |
| A cottage, the small building (128x112) | [cottage.py](cottage.py) | `cottage.png` |
| A hall, the large building (192x160) | [hall.py](hall.py) | `hall.png` |
| Grass and sand, seamless ground tiles (32x32) | [grass.py](grass.py), [sand.py](sand.py) | `grass.png`, `sand.png` |
| The 16 transition tiles from sand to grass | `transitions.py` | `shore-transitions.png`, `.json`, `-preview.png` |
| The scene | [scene.json](scene.json), `scene.py` | `scene.png` |

All the scripts use [shapes.py](shapes.py). Look at `scene.png` at its real scale, and at
`sailor.gif`, which shows the four walks at once.

## Draw everything

From the repository root, with Pillow installed (`pwsh -File tools/install.ps1` makes the
`.venv`):

```
./tools/render-examples.ps1
```

It runs the commands of [render.json](render.json), from this folder, and rebuilds every
image of the kit. The same commands by hand, from `examples/kit/` (`python` on Windows):

```
python3 ../../processes/code-drawn/scripts/draw.py sailor.py palette.json sailor.png --palette-only --preview sailor.gif --scale 6 --ground "#2b5c31"
python3 ../../processes/code-drawn/scripts/draw.py cottage.py palette.json cottage.png --palette-only
python3 ../../processes/code-drawn/scripts/draw.py hall.py palette.json hall.png --palette-only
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
python3 ../../processes/setup/scripts/check_asset.py contract.json cottage.png --kind small-building
python3 ../../processes/setup/scripts/check_asset.py contract.json hall.png --kind large-building
python3 ../../processes/setup/scripts/check_asset.py contract.json grass.png --kind ground
python3 ../../processes/setup/scripts/check_asset.py contract.json sand.png --kind ground
python3 ../../processes/setup/scripts/kit_check.py contract.json kit.json
python3 ../../processes/agy-tiles/scripts/tiles.py check grass.png sand.png
```

`check_asset.py` measures every frame of the sailor's sheet, `kit_check.py` compares the scale,
the outline and the palette of the five assets, and `tiles.py check` measures the seams of the two
ground tiles. `./tools/test.ps1` runs all of these, and compares a redraw of the kit with the
committed images.
