"""The fishing shop of the kit, seen from the front.

208x160. The image is shop.jpg, with its prompt; agy.py reads it at its own pixel grid and
nothing is redrawn. Only its shadow on the grass is added.

Re-run from this folder:
    python ../../processes/code-drawn/scripts/draw.py shop.py palette.json shop.png --palette-only

Batch re-run, paths relative to examples/:
draw: palette=kit/palette.json output=kit/shop.png palette-only
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agy

SIZE = (208, 160)


def draw(palette):
    return agy.building(palette, "shop.jpg", SIZE)
