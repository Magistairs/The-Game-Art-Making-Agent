"""The shopkeeper, the second character of the kit, walking toward the viewer: 4 frames.

48x64 per frame. The sheet is keeper.jpg, with its prompt; agy.py reads it at its own pixel grid
and nothing is redrawn.

Re-run from this folder:
    python ../../processes/code-drawn/scripts/draw.py keeper.py palette.json keeper.png --palette-only --preview keeper.gif --scale 6 --ground "#27552d"

Batch re-run, paths relative to examples/:
draw: palette=kit/palette.json output=kit/keeper.png palette-only
"""
import sys
from functools import cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import agy

FRAMES = agy.FRAMES
FRAME_MS = 150
GROUNDED = True
HOLE_PIXELS = 1  # the ground may show through small gaps between her arms and her apron


@cache
def frames():
    return agy.walk(HERE / "keeper.jpg")


def draw(palette, frame):
    return agy.with_palette(frames()[frame], palette, "keeper")
