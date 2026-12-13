"""A 16x16 pixel-art health potion. Drawn with Pillow 12.1.1.

Re-run from this folder:
    python ../../processes/code-drawn/scripts/draw.py pixel-potion.py palette.json pixel-potion.png

`python pixel-potion.py` writes the same PNG and its enlarged preview, shown in the README.
"""
import json
from pathlib import Path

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


if __name__ == "__main__":
    folder = Path(__file__).parent
    asset = draw(json.loads((folder / "palette.json").read_text(encoding="utf-8")))
    asset.save(folder / "pixel-potion.png", "PNG")
    enlarged = (asset.width * 8, asset.height * 8)
    asset.resize(enlarged, Image.Resampling.NEAREST).save(folder / "pixel-potion-preview.png", "PNG")
