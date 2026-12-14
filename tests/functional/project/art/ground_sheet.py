"""Stands in for agy's image of materials: grass and sand, one row. No agy call.

Re-run from the project's folder:
    python <plugin>/processes/code-drawn/scripts/draw.py art/ground_sheet.py palette.json art/ground.png
"""
import random

from PIL import Image, ImageDraw

CELL = 128
MATERIALS = ("grass", "sand")


def draw(palette):
    image = Image.new("RGB", (CELL * len(MATERIALS), CELL))
    pen = ImageDraw.Draw(image)
    rng = random.Random(1)
    for i, name in enumerate(MATERIALS):
        pen.rectangle((i * CELL, 0, (i + 1) * CELL - 1, CELL - 1), fill=palette[name])
        for _ in range(250):
            x, y = i * CELL + rng.randrange(CELL - 2), rng.randrange(CELL - 2)
            pen.rectangle((x, y, x + 1, y + 1), fill=palette[name + "_dark"])
    return image
