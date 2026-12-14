"""The plugin's icon: a pencil drawing a half-finished tile on a pixel grid, 1024x1024.
Drawn with Pillow 12.3.0.

Re-run from the repository root:
    python processes/code-drawn/scripts/draw.py tools/icon.py tools/icon-palette.json .claude-plugin/icon.png
"""
from PIL import Image, ImageDraw

CELL = 64  # one grid cell, drawn as a flat square: no resampling

# One character per cell; "." stays transparent (the rounded corners of the background).
COLOURS = {
    "b": "background",
    "o": "outline",
    "-": "empty",  # the grid not drawn yet: a checker of 2x2 blocks
    "=": "empty_shade",
    "G": "grass_light",
    "g": "grass",
    "d": "dirt",
    "D": "dirt_shade",
    "k": "graphite",
    "w": "wood",
    "y": "pencil",
    "Y": "pencil_shade",
    "m": "metal",
    "e": "eraser",
    "E": "eraser_shade",
}
# A side-view grass tile filled from the left; the pencil tip is where the drawing stops.
GRID = (
    "..bbbbbbbbbbbb..",
    ".bbbbbbbbbbboob.",
    "bbbbbbbbbbboeeob",
    "bbbbbbbbbbommEob",
    "bGGGG--==oyymobb",
    "bgggg--=oyyYobbb",
    "bgggg==oyyYobbbb",
    "bgddg=owyYobbbbb",
    "bddDdokwwo-bbbbb",
    "bDdddokko--bbbbb",
    "bddddDoo-==bbbbb",
    "bdDdddd--==bbbbb",
    "bddddDd==--bbbbb",
    "bdddddd==--bbbbb",
    ".bbbbbbbbbbbbbb.",
    "..bbbbbbbbbbbb..",
)


def draw(palette):
    image = Image.new("RGBA", (len(GRID[0]) * CELL, len(GRID) * CELL))
    pen = ImageDraw.Draw(image)
    for y, row in enumerate(GRID):
        for x, key in enumerate(row):
            if key != ".":
                box = (x * CELL, y * CELL, (x + 1) * CELL - 1, (y + 1) * CELL - 1)
                pen.rectangle(box, fill=palette[COLOURS[key]])
    return image
