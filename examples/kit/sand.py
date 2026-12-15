"""The sand tile of the kit, 32x32, seamless. Drawn with Pillow 13.0.0.

Re-run from this folder:
    python ../../processes/code-drawn/scripts/draw.py sand.py palette.json sand.png --palette-only

Batch re-run, paths relative to examples/:
draw: palette=kit/palette.json output=kit/sand.png palette-only
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shapes import ground

SEED = 5
# Details, typed as small grids: the digit is the shade, one step from the base (3).
RIPPLES = (("..22.", ".2..2", "22..."), ("22..", "..22", "...2"), (".222.", "2...2"))  # wind marks
GRAINS = (("44", "4."), (".4", "44"), ("4.4", ".44"), ("44.", ".4."))  # light, clustered grains


def draw(palette):
    return ground(palette, "sand", (RIPPLES, GRAINS), SEED)
