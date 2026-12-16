"""The grass tile of the kit, 32x32, seamless.

Its tufts come from the left half of grounds.jpg, with its prompt; agy.py reads them at their own
pixel grid and nothing is redrawn. This script only says which tufts, and where they grow.

Re-run from this folder:
    python ../../processes/code-drawn/scripts/draw.py grass.py palette.json grass.png --palette-only

Batch re-run, paths relative to examples/:
draw: palette=kit/palette.json output=kit/grass.png palette-only
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agy

# Each tuft: its box in the image, in drawn pixels, then its place in the tile, from back to front.
TUFTS = (
    ((32, 34, 46, 46), (1, 0)),
    ((27, 3, 37, 12), (17, 1)),
    ((53, 22, 63, 32), (25, 6)),
    ((15, 16, 29, 27), (9, 9)),
    ((2, 85, 13, 95), (0, 14)),
    ((21, 71, 31, 80), (20, 15)),
    ((50, 54, 63, 64), (9, 20)),
    ((34, 20, 45, 30), (25, 23)),
    ((44, 48, 53, 56), (2, 25)),
    ((22, 49, 32, 58), (17, 26)),
)


def draw(palette):
    return agy.ground(palette, "grass", 0, TUFTS)
