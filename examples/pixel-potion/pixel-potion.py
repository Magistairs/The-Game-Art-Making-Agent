"""A 16x16 pixel-art health potion. Drawn with Pillow 12.3.0.

Re-run from this folder, with the 8x nearest-neighbour preview shown in the README:
    python ../../processes/code-drawn/scripts/draw.py pixel-potion.py palette.json pixel-potion.png --preview pixel-potion-preview.png

Batch re-run, paths relative to examples/:
draw: palette=pixel-potion/palette.json output=pixel-potion/pixel-potion.png preview=pixel-potion/pixel-potion-preview.png palette-only
"""
from PIL import Image, ImageDraw

# One character per pixel; "." stays transparent.
COLOURS = {
    "o": "outline",
    "c": "cork",
    "C": "cork_shade",
    "g": "glass",
    "G": "glass_shade",
    "p": "potion",
    "P": "potion_shade",
    "w": "shine",
}
GRID = (
    "................",
    ".....oooooo.....",
    ".....occcCo.....",
    ".....oCCCCo.....",
    "......oggo......",
    "......oggo......",
    "....oogggGoo....",
    "...oggggggGGo...",
    "..ogwggggggGGo..",
    "..opppppppppPo..",
    "..opwppppppPPo..",
    "..opwppppppPPo..",
    "..opppppppPPPo..",
    "...oPPPPPPPPo...",
    "....oooooooo....",
    "................",
)


def draw(palette):
    image = Image.new("RGBA", (len(GRID[0]), len(GRID)))  # the final grid, never resized
    pen = ImageDraw.Draw(image)
    for y, row in enumerate(GRID):
        for x, key in enumerate(row):
            if key != ".":
                pen.point((x, y), fill=palette[COLOURS[key]])
    return image
