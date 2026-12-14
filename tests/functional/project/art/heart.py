"""A 16x16 heart, in pixel art.

Re-run from the project's folder:
    python <plugin>/processes/code-drawn/scripts/draw.py art/heart.py palette.json art/heart.png
"""
from PIL import Image, ImageDraw

COLOURS = {"o": "outline", "r": "red", "l": "red_light"}  # "." stays transparent
GRID = (
    "................",
    "................",
    "..oooo....oooo..",
    ".orrrro..orrrro.",
    "orllrrroorrrrrro",
    "orlrrrrrrrrrrrro",
    "orrrrrrrrrrrrrro",
    "orrrrrrrrrrrrrro",
    ".orrrrrrrrrrrro.",
    "..orrrrrrrrrro..",
    "...orrrrrrrro...",
    "....orrrrrro....",
    ".....orrrro.....",
    "......orro......",
    ".......oo.......",
    "................",
)


def draw(palette):
    image = Image.new("RGBA", (len(GRID[0]), len(GRID)))
    pen = ImageDraw.Draw(image)
    for y, row in enumerate(GRID):
        for x, key in enumerate(row):
            if key != ".":
                pen.point((x, y), fill=palette[COLOURS[key]])
    return image
