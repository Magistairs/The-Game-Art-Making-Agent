"""The grass tile of the kit, 32x32, seamless. Drawn with Pillow 13.0.0.

Re-run from this folder:
    python ../../processes/code-drawn/scripts/draw.py grass.py palette.json grass.png --palette-only

Batch re-run, paths relative to examples/:
draw: palette=kit/palette.json output=kit/grass.png palette-only
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shapes import ground

SEED = 14
# Details, typed as small grids: the digit is the shade, one step from the base (3).
CLUMPS = ((".22..", "22222", ".222."), ("222.", ".222", "..22"), (".22", "222", "22."))  # dark ground
BLADES = (("4..4", "44.4", ".444", ".22."), (".4.", ".44", "44.", "22."), ("4.", "44", "22"),
          ("..4", "4.4", "444", ".22"))  # blades with their shadow


def draw(palette):
    return ground(palette, "grass", (CLUMPS, BLADES), SEED)
