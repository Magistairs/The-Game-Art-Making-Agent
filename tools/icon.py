"""The plugin's icon: the pixel potion on a tile, 1024x1024. Drawn with Pillow 12.1.1.

Re-run from the repository root:
    python processes/code-drawn/scripts/draw.py tools/icon.py tools/icon-palette.json .claude-plugin/icon.png
"""
from PIL import Image, ImageDraw

CELL = 64  # one grid cell, drawn as a flat square: no resampling

# One character per cell; "." stays transparent (the rounded corners of the tile).
COLOURS = {
    "b": "background",
    "o": "outline",
    "c": "cork",
    "C": "cork_shade",
    "g": "glass",
    "G": "glass_shade",
    "p": "potion",
    "P": "potion_shade",
    "w": "shine",
}
# The potion of examples/pixel-potion, with a sparkle.
GRID = (
    "..bbbbbbbbbbbb..",
    ".bbbboooooobbbb.",
    "bbbbbocccCobbwbb",
    "bbbbboCCCCobwwwb",
    "bbbbbboggobbbwbb",
    "bbbbbboggobbbbbb",
    "bbbboogggGoobbbb",
    "bbboggggggGGobbb",
    "bbogwggggggGGobb",
    "bbopppppppppPobb",
    "bbopwppppppPPobb",
    "bbopwppppppPPobb",
    "bbopppppppPPPobb",
    "bbboPPPPPPPPobbb",
    ".bbboooooooobbb.",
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
