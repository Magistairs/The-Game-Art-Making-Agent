---
name: code-drawn
description: Draw a 2D game asset (sprite, icon, UI element, effect, background) as a PNG with a committed Pillow drawing script, from the project's style document and palette, in flat shapes, simple illustration or pixel art. Free, unattended, replayable. Not for SVG.
---

# Code-drawn art

One asset = one drawing script + the project's palette file = one PNG. Running it again
gives the same file.

## Before drawing

1. Needs Python 3.11+ and Pillow: `python3 "${CLAUDE_PLUGIN_ROOT}/processes/code-drawn/scripts/draw.py" --version`
   (`python` on Windows) prints both, and fails when Pillow is missing. If one is missing,
   tell the user; do not install it.
2. Read the project's style document and its palette file. This process has no default
   style: if one of them is missing, ask the user, or stop and report it when unattended.
   When the project has a style contract ([format](../../docs/style-contract.md)), take the
   asset's size, the view and, for pixel art, its grid from its kind there; without one,
   take them from the style document as before.
3. Read the drawing scripts the project already has, and keep the same outline width,
   shading and proportions.

The palette file is a JSON object of colour names to `#rrggbb` or `#rrggbbaa` strings:

```json
{ "outline": "#3a2a1a", "gold": "#f2b632" }
```

## Write the drawing script

Commit it next to its output, in the same folder and with the same base name:
`<folder>/coin.py` makes `<folder>/coin.png`.

```python
"""A 64x64 coin icon. Drawn with Pillow <version>.

Re-run from the project root:
    python <plugin>/processes/code-drawn/scripts/draw.py art/coin.py art/palette.json art/coin.png

draw: palette=art/palette.json output=art/coin.png
"""
from PIL import Image, ImageDraw

SIZE = 64
SCALE = 4  # drawn bigger then reduced, since ImageDraw does not anti-alias


def draw(palette):
    image = Image.new("RGBA", (SIZE * SCALE, SIZE * SCALE))  # transparent
    pen = ImageDraw.Draw(image)
    pen.ellipse((16, 16, 239, 239), fill=palette["gold"], outline=palette["outline"], width=12)
    return image.reduce(SCALE)
```

Rules:
- Define `draw(palette)` and return the image. Do not save it: the runner does.
- Draw with `PIL.ImageDraw`. Take every colour from `palette` by name: no colour in the
  script. If a colour is missing, ask before adding it to the palette file, or stop and
  report the missing names when unattended.
- Same inputs, same pixels: no clock, network or environment value. For randomness, use
  `random.Random(<constant>)`, never the unseeded `random` functions.
- Import only the standard library and Pillow. Use `pathlib` for paths and no shell call,
  so that the script runs on Linux and Windows.
- In the docstring, keep the re-run command and the Pillow version (`draw.py --version`).
- Also in the docstring, one line that the batch command reads, with paths relative to the
  project root: `draw: palette=<path> output=<path> [preview=<path>] [scale=N] [palette-only]`.
  Quote a path that holds spaces, and use `/` in paths. `preview` is the enlarged copy (8x, or
  `scale`), only for a project that commits one to show it in its docs. `palette-only`, for
  pixel art, means what `draw.py --palette-only` means.

## Techniques

For an outlined, shaded sprite, one hand-placed shade and the same line width everywhere
look unfinished. Draw each part as a mask and compute its lines and shading from that mask:
it costs no more per part. The values below are for the 64x64 example, in drawing pixels (`SCALE` times the
output); adapt them to the asset and the style document, which wins over these techniques.

- **Parts as masks.** One `L` image per part (head, arm, boot), filled with 255 by
  `ImageDraw`. List the parts from back to front, then paint each through its mask.
- **Two line widths.** The silhouette outline is thicker than the inner lines. Compute it
  from the union of the masks (`ImageChops.lighter`), grown with `ImageFilter.MaxFilter`,
  and paint it first. The inner line of a part is its mask minus `MinFilter` of it. Leave a
  margin of at least the outline width around the drawing.
- **Cel shading.** The shade band is the mask minus its copy moved towards the light; the
  light band, narrower, is the mask minus its copy moved away from it. Keep one light
  direction for the whole project. Use a smaller depth for thin parts, or the shade covers
  them, and keep both depths above the inner line width, which hides them otherwise.
- **Translucent colours** (shadows, glow) go on their own layer, composited with
  `alpha_composite`: painting them straight on the image replaces its pixels instead of
  blending. Leave a glowing part out of the silhouette outline.
- **Flat details** (eyes, glints) get no line and no shading.

```python
from PIL import Image, ImageChops, ImageDraw, ImageFilter

def mask(shape, box, **options):  # mask("ellipse", (64, 32, 192, 146))
    image = Image.new("L", (SIZE * SCALE, SIZE * SCALE))
    getattr(ImageDraw.Draw(image), shape)(box, fill=255, **options)
    return image

def band(part, offset):
    moved = Image.new("L", part.size)
    moved.paste(part, (offset, offset))  # not ImageChops.offset, which wraps around
    return ImageChops.subtract(part, moved)

# Silhouette outline, before the parts. OUTLINE = 8
union = masks[0]
for part in masks[1:]:
    union = ImageChops.lighter(union, part)
image.paste(palette["outline"], mask=union.filter(ImageFilter.MaxFilter(2 * OUTLINE + 1)))

# Each part, light from the top left. INNER = 4; depth = 20, or 12 for a thin part
image.paste(palette["skin"], mask=part)
image.paste(palette["skin_shade"], mask=band(part, -depth))  # bottom right
image.paste(palette["skin_light"], mask=band(part, depth // 2))  # top left
inner = ImageChops.subtract(part, part.filter(ImageFilter.MinFilter(2 * INNER + 1)))
image.paste(palette["outline"], mask=inner)

# A translucent colour: a ground shadow goes before the silhouette, a glow after the parts
layer = Image.new("RGBA", image.size)
layer.paste(palette["shadow"], mask=mask("ellipse", (52, 218, 204, 250)))
image.alpha_composite(layer)
```

Shade and light colours are palette entries too (here `skin_shade` and `skin_light`): do not
compute them in the script. A complete character drawn this way is in
`${CLAUDE_PLUGIN_ROOT}/tests/fixtures/code-drawn/character.py`.

## Pixel art

When the style document asks for pixel art, these rules replace the `SCALE` drawing and the
Techniques above:

- **Final grid size.** Make the image at the grid size the style document gives for the
  asset (16x16, 32x32...): never draw bigger then downscale, and never `reduce` or `resize`
  in the script. If no size is given, ask, or stop and report it when unattended.
- **No anti-aliasing.** Each pixel is one flat colour or fully transparent. No blur or
  smoothing filter, no resampled rotation; set `pen.fontmode = "1"` before drawing text.
- **Palette colours only.** Shades, lights and dithering are palette entries placed pixel by
  pixel. Do not blend (`alpha_composite`, `Image.blend`), which makes new colours.

A text grid, one character per pixel, shows the shape in the script:

```python
from PIL import Image, ImageDraw

COLOURS = {"o": "outline", "g": "gold"}  # "." stays transparent
GRID = (
    ".oo.",
    "oggo",
    "oggo",
    ".oo.",
)

def draw(palette):
    image = Image.new("RGBA", (len(GRID[0]), len(GRID)))
    pen = ImageDraw.Draw(image)
    for y, row in enumerate(GRID):
        for x, key in enumerate(row):
            if key != ".":
                pen.point((x, y), fill=palette[COLOURS[key]])
    return image
```

A complete 16x16 sprite is in
`${CLAUDE_PLUGIN_ROOT}/examples/pixel-potion/pixel-potion.py`.

Look at the result with the nearest-neighbour preview of the next section; any other
resampling blurs the pixels. Add `--palette-only` to its draw command: it writes nothing and
lists the off-palette colours if a pixel is not a palette colour. Add `palette-only` to its
`draw:` line too, so that the batch command checks it.

Check that a ground tile repeats: `python3 "${CLAUDE_PLUGIN_ROOT}/processes/agy-tiles/scripts/tiles.py" check <tile.png> --preview-folder <temporary folder>`

## Animation

A script that defines `FRAMES` (2 or more) and `draw(palette, frame)`, with `frame` from 0,
is an animation. Without `FRAMES`, a script draws one image.

```python
FRAMES = 4
FRAME_MS = 120   # duration of one frame, 100 when absent
GROUNDED = True  # for a walking character: the lowest opaque row must not move

def draw(palette, frame):
    ...
```

`draw.py` writes the frames side by side in `<output.png>` and their frame data in
`<output>.json` (`image`, `frames`, `frameWidth`, `frameHeight`, `frameMs`): commit both. A
redraw keeps the keys `asset_data.py` added there: run it again when the drawing changes. It
writes nothing, and exits 1, unless every frame has the size of frame 0, no frame but the last
one (an effect that disappears) is fully transparent and, with `GROUNDED`, the lowest opaque
row is the same in every frame (only fully opaque pixels, alpha 255, count).

The same goes for a defect found by `check_frames.py`, printed as
`FAIL integrity: frame 2: hole of 1 pixel at (12, 30)` (frames from 0, position within the frame,
opaque from alpha 128):
- `hole`: 1 to 4 transparent pixels enclosed by opaque ones.
- `detached island`: fewer than 8 pixels that do not touch the largest opaque group.
- `jumps`: the opaque pixel count, or the box around them, changes from the previous frame by
  more than a quarter (of the larger count, or of the frame's side) and by more than 4 pixels.

Fix the drawing, not the check. Only when the defect is meant (an effect), set in the script
`HOLE_PIXELS = 0` (no hole check), `ISLAND_SIZE = 1` (no island check) or `MAX_JUMP = 1` (no
jump check); they go to the `.json` as `holePixels`, `islandSize` and `maxJump`. Colours are
checked by `palette-only`. A strip made another way is checked the same, off-palette colours
included (exit 0 clean, 1 defects, 2 usage error; `--json`, `--island-size N`):

```
python3 "${CLAUDE_PLUGIN_ROOT}/processes/setup/scripts/check_frames.py" <strip.png> <strip.json> <palette.json>
```

A looping GIF to watch, on the ground colour of the style document (do not commit it):

```
python3 "${CLAUDE_PLUGIN_ROOT}/processes/code-drawn/scripts/draw.py" <script.py> <palette.json> <output.png> --preview <temporary>.gif --ground "#rrggbb"
```

### Review the motion

Once `draw.py` exits 0 (the frame checks pass), render the review sheet and look at it (`python`
on Windows; do not commit it):

```
python3 "${CLAUDE_PLUGIN_ROOT}/processes/setup/scripts/motion_sheet.py" <output.png> <output.json> <temporary>.png --ground "#rrggbb" [--track x,y]
```

Answer each item of the [motion checklist](motion-checklist.md) in your report. Fix the script,
draw and render again until each item holds; report any item that still does not hold, and why.
An animation is not done before that.

## Variants

A script that defines `VARIANTS`, axis names to lists of values, draws every version of an
object; `draw` receives the values as keyword arguments (and `frame` with `FRAMES`).

```python
VARIANTS = {"direction": ["down", "left", "up"], "sail": ["none", "half", "full"]}

def draw(palette, direction, sail):
    ...
```

`draw.py` writes one sheet, one row per combination (the last axis changes fastest), and
`<output>.json` with the keys of an animation (`frames` is 1 without `FRAMES`) and `rows`
(`variant` and `y` of each row). Every image must have the size of the first one. To look at
one version, add `--preview <temporary>.png --only direction=left` (repeatable).

## Run and re-run

On Windows, use `python` instead of `python3`.

```
python3 "${CLAUDE_PLUGIN_ROOT}/processes/code-drawn/scripts/draw.py" <script.py> <palette.json> <output.png>
```

After each run, look at the PNG enlarged with nearest-neighbour, so that every pixel shows.
`--preview` writes that copy in the same run (8x, or `--scale N`):

```
python3 "${CLAUDE_PLUGIN_ROOT}/processes/code-drawn/scripts/draw.py" <script.py> <palette.json> <output.png> --preview <temporary>.png
```

List what is wrong (silhouette, proportions, lines, shading, colours, differences from the
style document), fix the script and run again. Do at least two such rounds, and go on until
it matches, before committing the script and the PNG together. Do not commit the enlarged
copy.

When the project has a style contract, check the asset after the last fix round, before
committing (`python` on Windows):

```
python3 "${CLAUDE_PLUGIN_ROOT}/processes/setup/scripts/check_asset.py" <contract.json> <asset.png> --kind <kind>
```

`<kind>` is the kind of the kit plan entry being made; without one, ask the user. With no user
to ask, skip the check and say so in your report: do not guess a kind.
On exit 1, fix the script, run it again and check again: commit only once the check exits 0.
On exit 2 (usage error), commit nothing and report the message. An animation strip and a
`VARIANTS` sheet are checked the same way: the script writes `<asset>.json` with `frames`, so
`check_asset.py` measures each frame, and each `fail` line names its row and frame (the frame
checks above still apply). `<kind>` is then the kind of one frame. Without a contract,
`check_asset.py` is not run.

To redo an asset (palette or script changed), run the command of its docstring again, with
`<plugin>` replaced by the plugin's folder. The same Pillow version and unchanged inputs
give the same file; another version or OS may encode it differently.

To redo every asset at once (after a palette change, say), run the batch command:

```
python3 "${CLAUDE_PLUGIN_ROOT}/processes/code-drawn/scripts/redraw.py" <project root> [--check]
```

It draws each script that has a `draw:` line, rewrites only the PNGs whose pixels differ, and
prints `changed`, `unchanged` or `failed` for each, then a count. It does not look into hidden
folders, `node_modules`, `vendor` or virtual environments: a script there is neither run nor
listed. A drawing script without
the line is listed as `skipped` and not run: add the line. An asset is `changed` when its PNG
or its `preview` differs. `--check` writes nothing and exits with 1 when an asset would change,
so a project can use it as a test that its committed assets match their scripts; it still runs
the drawing scripts it finds. An asset whose
line has `palette-only` and whose image has an off-palette pixel is `failed`, and neither its PNG
nor its `preview` is written. For an animation it rewrites the strip and its `.json`, and a
failed frame check is `failed` too; it writes no GIF (a `preview=<file>.gif` is `failed`): use
`draw.py --preview`.
