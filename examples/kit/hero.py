"""The courier standing, facing the player, 16x24. Drawn with Pillow 13.0.0.

It is the first "down" frame of hero-walk.py.

Batch re-run, paths relative to examples/:
draw: palette=kit/palette.json output=kit/hero.png palette-only
"""
import runpy
from pathlib import Path


def draw(palette):
    walk = runpy.run_path(str(Path(__file__).with_name("hero-walk.py")))
    return walk["draw"](palette, "down", 0)
