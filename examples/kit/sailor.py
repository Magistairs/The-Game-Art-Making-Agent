"""The sailor of the kit: agy's three walk sheets, read at their own pixel grid.

Walking down, left, right and up, 4 frames each, 48x64. The sheets are in ../sailor/, each with
its prompt. Nothing is redrawn: agy.py turns each block of the image into one pixel. He walks
left as the mirror of right, so his satchel changes sides and the light comes from the right.

Re-run from this folder:
    python ../../processes/code-drawn/scripts/draw.py sailor.py palette.json sailor.png --palette-only --preview sailor.gif --scale 6 --ground "#27552d"

Batch re-run, paths relative to examples/:
draw: palette=kit/palette.json output=kit/sailor.png palette-only
"""
import sys
from functools import cache
from pathlib import Path

from PIL import ImageOps

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import agy

FRAMES = agy.FRAMES
FRAME_MS = 150
GROUNDED = True
HOLE_PIXELS = 1  # the ground shows through two gaps of 2 pixels between his arm and his satchel
VARIANTS = {"direction": ["down", "left", "right", "up"]}
SHEETS = {"down": "walk-sheet.jpg", "right": "walk-side.jpg", "up": "walk-up.jpg"}


@cache
def frames(direction):
    return agy.walk(HERE.parent / "sailor" / SHEETS[direction])


def draw(palette, direction, frame):
    image = frames("right" if direction == "left" else direction)[frame]
    image = agy.with_palette(image, palette, "sailor")
    return ImageOps.mirror(image) if direction == "left" else image
