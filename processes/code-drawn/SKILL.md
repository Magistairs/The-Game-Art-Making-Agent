---
name: code-drawn
description: Draw a 2D game asset (sprite, icon, UI element, effect, background) as a PNG with a committed Pillow drawing script, from the project's style document and palette. Free, unattended, replayable. Not for pixel art or SVG.
---

# Code-drawn art

One asset = one drawing script + the project's palette file = one PNG. Running it again
gives the same file.

## Before drawing

1. Needs Python 3.10+ and Pillow (`python3 -c "import PIL"`, `python` on Windows). If one
   is missing, tell the user; do not install it.
2. Read the project's style document and its palette file. This process has no default
   style: if one of them is missing, ask the user, or stop and report it when unattended.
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
  script. If a colour is missing, ask before adding it to the palette file.
- Same inputs, same pixels: no clock, network or environment value. For randomness, use
  `random.Random(<constant>)`, never the unseeded `random` functions.
- Import only the standard library and Pillow. Use `pathlib` for paths and no shell call,
  so that the script runs on Linux and Windows.
- In the docstring, keep the re-run command and the Pillow version
  (`python3 -c "import PIL; print(PIL.__version__)"`).

## Run and re-run

On Windows, use `python` instead of `python3`.

```
python3 "${CLAUDE_PLUGIN_ROOT}/processes/code-drawn/scripts/draw.py" <script.py> <palette.json> <output.png>
```

Look at the PNG and compare it with the style document; fix the script and run again until
it matches. Commit the script and the PNG together.

To redo an asset (palette or script changed), run the command of its docstring again, with
`<plugin>` replaced by the plugin's folder. The same Pillow version and unchanged inputs
give the same file; another version or OS may encode it differently.
