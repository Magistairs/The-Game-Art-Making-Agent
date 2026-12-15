"""The cottage of the kit, seen from the front.

208x160. The image is cottage.jpg, with its prompt; agy.py reads it at its own pixel grid and
nothing is redrawn. Only its shadow on the grass is added.

Re-run from this folder:
    python ../../processes/code-drawn/scripts/draw.py cottage.py palette.json cottage.png --palette-only

Batch re-run, paths relative to examples/:
draw: palette=kit/palette.json output=kit/cottage.png palette-only
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agy

SIZE = (208, 160)


def draw(palette):
    return agy.building(palette, "cottage.jpg", SIZE, foot=6)
