# The Game Making Agent: Art

[![test](https://github.com/Magistairs/The-Game-Making-Agent-Art/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/Magistairs/The-Game-Making-Agent-Art/actions/workflows/test.yml)

[Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md)

A Claude Code plugin of processes to make game assets that work together in play: coherent kits
of characters, buildings and tiles, 2D animation, top-down and three-quarter views, pixel art
first.

<a href="examples/kit/README.md"><img src="examples/kit/scene.png" alt="A pixel-art scene: a cottage with an orange roof and a fishing shop with a blue roof on grass, a sand path between them, a sailor in a straw hat and a shopkeeper on the path"></a>

The example kit, as one scene ([commands and files](examples/kit/README.md)). Characters,
buildings and grounds come from agy images, converted to the kit's pixel grid and palette by a
script of the example; scripts lay agy's grass tufts and sand ripples out as seamless tiles and
build the shore between them. A script checks everything against one style contract.

Each process ships a declaration, `process.json`, so that you can pick the one that fits your
constraints. It states:

- its mode: it runs unattended, or needs a step from you;
- its backend: the outside generator it calls, if any;
- its cost, and the API keys it needs;
- the licence of its output;
- the styles it covers;
- how its output is verified.

**Pixel art** characters and buildings can be made in two ways, both on your pixel grid and with
your palette colours. `agy-sprite` gives a richer look: it uses your agy quota, and a script reads
the committed image, each drawn block becoming exactly one pixel, never scaled or blurred.
`code-drawn` is exact and free, and replays the asset from a script.

## Two ways to animate a character

The same need, a walk cycle, made by two different processes of this plugin:

| `agy-sprite`: a generated sprite sheet | `code-drawn`: a script that draws each frame |
|---|---|
| <img src="examples/sailor/walk.gif" alt="An animated young sailor with a wide straw hat and a red jacket, walking toward the viewer" height="256"> | <img src="examples/courier/courier-walk.gif" alt="An animated pixel-art courier with a red cap and a blue tunic, walking in four directions: down, left, right and up" height="384"> |
| [reference drawing](examples/sailor/frame1.jpg) and its [prompt](examples/sailor/frame1.prompt.md), [sheet from agy](examples/sailor/walk-sheet.jpg) and its [prompt](examples/sailor/walk-sheet.prompt.md) | [script](examples/courier/courier-walk.py), [palette](examples/courier/palette.json), [sprite sheet](examples/courier/courier-walk.png), [frame data](examples/courier/courier-walk.json) |

**Generated sprite sheet (the sailor).** An image generator draws, a script cuts and checks.

1. agy draws the character once, standing. That drawing is the reference.
2. agy gets the reference and a prompt that describes every frame (which leg steps, how the arms
   swing, when the body rises), and returns the four frames in one image, so the character stays
   the same from one frame to the next.
3. [`sheet.py`](processes/agy-sprite/scripts/sheet.py) removes the magenta background, cuts the
   frames, aligns them on their feet, scales them to the game's size and checks them.

It gives a detailed, rounded character. It uses your agy quota, each direction needs its own
sheet, and a new run gives the same style, not the same image. This preview is scaled, so its pixels
follow no exact grid or palette. For true pixel art,
[`pixel_grid.py`](processes/agy-sprite/scripts/pixel_grid.py) reads the same sheet at its own grid,
as in the [example kit](examples/kit/README.md).

**Drawn by code (the courier).** No generator: Claude writes a Python script.

1. The script holds the character as small grids of letters, one letter per pixel and one
   palette colour per letter: one head and body per view (front, back, side) and a few leg poses.
2. Each frame is assembled from them: the legs change, the body drops by one pixel on each step,
   and the left side is the right one mirrored.
3. [`draw.py`](processes/code-drawn/scripts/draw.py) runs the script, checks the frames and writes
   the sprite sheet, its frame data and the GIF.

It gives true pixel art, 16x24 here, with exact palette colours. It is free, and the same script
gives the same pixels on every run, so a colour or a pose is a one-line edit. At this size the
shapes stay simpler and blockier.

Re-run either from the repository root (agy is not needed to cut the sheet again):

```
python processes/agy-sprite/scripts/sheet.py examples/sailor/walk-sheet.jpg sailor-walk --frames 4 --height 96 --ground "#8fc15c" --walk
python processes/code-drawn/scripts/draw.py examples/courier/courier-walk.py examples/courier/palette.json courier-walk.png --palette-only --preview courier-walk.gif --scale 8 --ground "#8fc15c"
```

## Prerequisites

- [Claude Code](https://claude.com/claude-code).
- Python 3.11 or newer, with `venv`.
- Pillow, the Python imaging library.
- PowerShell 7 (`pwsh`) is optional: only contributors need it, to run this repository's
  tests.

Install Python and Pillow in a virtual environment in your game project's folder.

Linux (Debian or Ubuntu; use your own package manager elsewhere):

```sh
sudo apt install python3 python3-venv
python3 -m venv .venv
. .venv/bin/activate
pip install pillow
```

Windows (PowerShell), after installing Python from [python.org](https://www.python.org/downloads/):

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install pillow
```

If PowerShell refuses to run the activation script, use `.venv\Scripts\activate.bat` in
`cmd` instead.

Start `claude` from the terminal where the environment is active, so that the processes find
Pillow. Do not commit `.venv/`. To get identical pixels when you re-run a code-drawn asset,
keep the same Pillow version (pin it in your project's requirements).

## Install

The same commands on Linux and Windows:

```sh
claude plugin marketplace add Magistairs/The-Game-Making-Agent-Art
claude plugin install tgma-art@the-game-making-agent-art
```

## Set up your project

In a new project, or when a process fails on a missing style document, palette or tool, call
`/tgma-art:setup`. It asks about your style, writes your own style document, palette file and
[style contract](docs/style-contract.md), on which every check depends, at paths you confirm,
and says which processes can run and what is missing. It then plans your asset kit from your game design (or from your own list) in a file you can
edit, and makes the first asset with its planned process. It installs nothing.

## Choose a process

| Process | Makes | `mode` | `backend` | `cost` |
|---|---|---|---|---|
| [`code-drawn`](processes/code-drawn/process.json) | sprites, icons, UI, effects, backgrounds, drawn by a Pillow script | `unattended` | `none` | `free` |
| [`agy-sprite`](processes/agy-sprite/process.json) | sprites, pixel art included, generated by [agy](https://antigravity.google), the Antigravity CLI (installed and signed in by you) | `unattended` | `agy` | `subscription-quota` |
| [`agy-tiles`](processes/agy-tiles/process.json) | seamless ground tile textures, cut from one agy image of materials (not pixel art, not transition tiles) | `unattended` | `agy` | `subscription-quota` |
| [`transition-tiles`](processes/transition-tiles/process.json) | the 16 transition tiles between two ground tiles you already have, built by script | `unattended` | `none` | `free` |
| [`rig`](processes/rig/process.json) | the animation strip of one drawn character, posed from rigid parts, for a character seen from one side | `unattended` | `none` | `free` |

The table is a summary. Each `process.json` is the full declaration, and
[docs/declaration.md](docs/declaration.md) defines its fields. Compare them with your
project's constraints.

For example, if you want **no external tool**, keep the processes with `"backend": "none"`:
`code-drawn`, `rig` and `transition-tiles` remain, and only `code-drawn` draws an asset from nothing.
The mode would not decide, since all these processes are `unattended`.
(`setup` makes no asset of its own: its `assetKinds` is empty, so it is not one of the
choices.)

Then ask Claude to use the chosen process, or call its skill:
`/tgma-art:code-drawn`, `/tgma-art:agy-sprite`,
`/tgma-art:agy-tiles`, `/tgma-art:transition-tiles` or `/tgma-art:rig`. All that draw or generate need your
project's own style document and palette file, which `setup` helps you write: the plugin has no
default style.

## What each process needs

**`code-drawn`**: Python 3.11+ and Pillow (see [Prerequisites](#prerequisites)). Nothing else: it
is free and uses no external tool.

**`transition-tiles`**: the same, plus two seamless square ground tiles of one size.

**`rig`**: the same as `code-drawn`, plus a drawing of the character's parts. It is one way to
animate, not the default: see [when to choose it](processes/rig/SKILL.md#rig-or-frame-by-frame).

**`agy-sprite`** and **`agy-tiles`** (optional): `agy`, the Antigravity CLI, on your PATH, and
Python 3.11+ (for their scripts). They use agy's own quota. Pillow is also needed for `agy-tiles`,
for an `agy-sprite` sprite sheet, to cut and check its frames, for its pixel art, and for a still
sprite of a project with a style contract, to scale and check it. To add agy:

1. Install agy and sign in, as [antigravity.google](https://antigravity.google) explains.
2. In a new terminal, check that it is found: `command -v agy` on Linux, `Get-Command agy` on
   Windows.

Without agy, use `code-drawn`.

## Verify your assets

To judge whether your assets look alike, `python <plugin>/processes/setup/scripts/contact_sheet.py <asset folder> <output.png> --ground "#rrggbb"` (`<plugin>` is this plugin's folder) puts them side by side on your game's ground colour (`--scale N` enlarges them, `--palette <palette.json>` also counts the pixels off your palette). This contact sheet is a review aid: do not commit it with the assets unless your project wants it.

To check that the assets of a project with a style contract agree on scale and palette and pass the checks of `check_asset.py`, `python <plugin>/processes/setup/scripts/kit_check.py <contract.json> <kit.json>` measures every asset of a [kit list](docs/style-contract.md#check-the-kit); `setup` keeps that list and runs the check as it makes your assets.

To judge them as the player sees them, `python <plugin>/processes/setup/scripts/scene.py <contract.json> <scene.json> <output.png>` places your tiles and objects on a grid at their real size, from a [scene file](docs/style-contract.md#mock-up-of-a-game-screen); `setup` proposes that file once your kit has a ground tile and an object, then adds each new asset to it.

To let your game load where an asset's feet are and which tiles it blocks, instead of hard-coding them, `python <plugin>/processes/setup/scripts/asset_data.py <contract.json> <asset.png> --kind <name> [--footprint <columns>x<rows>]` writes `<asset>.json` next to the PNG, in the [asset data format](docs/style-contract.md#asset-data-for-a-game). `setup` runs it for each asset of a kind with `heightUnits`; run it again, with the same `--footprint`, when you redraw the image.

## Examples

Drawn by the code-drawn process: with the same Pillow version (13.0.0 here), a Python script
and a palette file give the same PNG on every run, with no generator, account or key.

| Potion icon (128x128) | Explosion, 8 frames (preview 4x) | Pixel-art potion, 16x16 (preview 8x) |
|---|---|---|
| <img src="examples/potion/potion.png" alt="A red health potion in a round glass flask" width="128"> | <img src="examples/explosion/explosion.gif" alt="An animated explosion: flash, fireball, smoke and sparks" width="256"> | <img src="examples/pixel-potion/pixel-potion-preview.png" alt="A red health potion in pixel art" width="128"> |
| [script](examples/potion/potion.py), [palette](examples/potion/palette.json) | [script](examples/explosion/explosion.py), [palette](examples/explosion/palette.json), [sprite strip](examples/explosion/explosion.png), [frame data](examples/explosion/explosion.json) | [script](examples/pixel-potion/pixel-potion.py), [palette](examples/pixel-potion/palette.json), [sprite](examples/pixel-potion/pixel-potion.png) |

Re-draw the potion from `examples/potion/`:

```
python ../../processes/code-drawn/scripts/draw.py potion.py palette.json potion.png
```

Re-draw the explosion strip, its frame data and its GIF from `examples/explosion/`:

```
python ../../processes/code-drawn/scripts/draw.py explosion.py palette.json explosion.png --preview explosion.gif --scale 4 --ground "#282c3c"
```

Re-draw the pixel potion and its preview from `examples/pixel-potion/`:

```
python ../../processes/code-drawn/scripts/draw.py pixel-potion.py palette.json pixel-potion.png --preview pixel-potion-preview.png
```

A richer pixel-art example, a 32x32 character and ground tile built from shapes with shades of
each material, is in `examples/pixel-meadow/`: [style document](examples/pixel-meadow/style.md),
[script](examples/pixel-meadow/meadow.py), [palette](examples/pixel-meadow/palette.json). Run
`python meadow.py` there to draw its PNG files, one of them a mock-up of the character on a
repeated ground (`meadow-scene.png`).

Made with agy (the agy-sprite process), on 2026-12-13, for a game. An agy run is not
replayable to the pixel: a new run of the same prompt gives the same style, not the same image.

| Mercenary, illustrated (transparent PNG from agy) |
|---|
| <img src="examples/agy/realistic.png" alt="A burly mercenary with a headband, tattoo and shoulder plate, holding a rifle with cyan lights" height="240"> |
| [prompt](examples/agy/realistic.prompt.md) (its style and palette come from the game's own design docs) |

The same mercenary asked for chunkier, then a 4-frame walk cycle drawn in one image with that
sprite as reference:

| Walk cycle, 4 frames (preview) | Reference sprite |
|---|---|
| <img src="examples/agy/walk.gif" alt="An animated burly mercenary with a headband walking to the right, holding a rifle" height="200"> | <img src="examples/agy/reference.png" alt="The same mercenary standing, side view" height="200"> |
| [prompt](examples/agy/walk-sheet.prompt.md), [sheet from agy](examples/agy/walk-sheet.jpg) | [prompt](examples/agy/reference.prompt.md) (its style and palette come from the game's own design docs) |

agy returned the sheet as a JPEG on a flat magenta background. This preview was made by a
one-off Pillow step; the agy-sprite process now does it with
[`sheet.py`](processes/agy-sprite/scripts/sheet.py), which keys out the magenta, cuts the
frames, aligns them on their feet and checks them.

## Licence

The plugin is under [Apache 2.0 with the Commons Clause](LICENSE): you may use, modify and share it, not sell it or a modified version, as a product or as a hosted or paid service. It is not open source. The assets you make with it are yours, and you may sell them.

Made with [The Game Making Agent](https://github.com/Magistairs/The-Game-Making-Agent)
