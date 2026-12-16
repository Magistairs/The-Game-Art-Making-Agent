"""The sand tile of the kit, 32x32, seamless.

Its ripples come from the right half of grounds.jpg, with its prompt; agy.py reads them at their own
pixel grid and nothing is redrawn. This script only says which ripples, and where they lie.

Re-run from this folder:
    python ../../processes/code-drawn/scripts/draw.py sand.py palette.json sand.png --palette-only

Batch re-run, paths relative to examples/:
draw: palette=kit/palette.json output=kit/sand.png palette-only
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agy

# Each ripple: its box in the image, in drawn pixels, then its place in the tile. The short ones lie
# between the rows of the long ones, or the repeated tile would show bands.
RIPPLES = (
    ((163, 81, 185, 89), (17, 0)),
    ((155, 48, 166, 55), (7, 5)),
    ((155, 48, 166, 55), (24, 8)),
    ((131, 40, 153, 49), (1, 12)),
    ((155, 48, 166, 55), (20, 16)),
    ((167, 53, 190, 61), (8, 22)),
    ((155, 48, 166, 55), (30, 24)),
)
# The darkest and the lightest shade stay out: the sand is quieter than the characters on it.
LOUD = ("sand-1", "sand-5")


def draw(palette):
    quiet = {name: value for name, value in palette.items() if name not in LOUD}
    return agy.ground(quiet, "sand", 1, RIPPLES)
