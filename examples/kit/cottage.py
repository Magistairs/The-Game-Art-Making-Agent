"""The cottage of the kit, the small building: 64x64, two game units high. Drawn with Pillow 13.0.0.

Re-run from this folder:
    python ../../processes/code-drawn/scripts/draw.py cottage.py palette.json cottage.png --palette-only

Batch re-run, paths relative to examples/:
draw: palette=kit/palette.json output=kit/cottage.png palette-only
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shapes import Canvas

SIZE = (64, 64)
DETAILS = {"w": "glint", "g": "straw-3", "k": "leather-1"}


def window(c, left, top):
    """A shuttered window with a stone sill; `left` is the glass frame's."""
    for x in (left - 3, left + 10):
        c.add(c.part("rectangle", (x, top, x + 2, top + 9)), "leather", 1)  # the shutters
    c.add(c.part("rectangle", (left, top, left + 9, top + 9)), "leather", 1)
    c.add(c.part("rectangle", (left + 2, top + 2, left + 7, top + 7)), "band", 1)  # the glass
    c.paint(c.part("line", (left + 4, top + 2, left + 4, top + 7)), "leather-1")
    c.paint(c.part("line", (left + 2, top + 4, left + 7, top + 4)), "leather-1")
    c.stamp(("w",), left + 2, top + 2, DETAILS)
    c.add(c.part("rectangle", (left - 1, top + 10, left + 10, top + 11)), "stone", 1)


def draw(palette):
    c = Canvas(palette, SIZE)
    chimney = c.part("rectangle", (44, 3, 51, 18))
    c.add(chimney, "stone", 2)
    c.add(c.part("rectangle", (43, 3, 52, 5)), "stone", 1)  # the cap
    wall = c.part("rectangle", (7, 30, 56, 62))
    c.add(wall, "wall", 3)
    c.add(c.part("rectangle", (7, 30, 56, 32)), "leather", 1)  # the beam under the eaves
    base = c.part("rectangle", (7, 56, 56, 62))
    c.add(base, "stone", 2)
    c.courses(base, 56, "stone", 3, 8)
    c.add(c.part("rounded_rectangle", (26, 38, 37, 62), radius=5), "stone", 1)  # the door frame
    c.add(c.part("rounded_rectangle", (28, 40, 35, 62), radius=3), "leather", 2)
    for x in (31, 32):
        c.paint(c.part("line", (x, 43, x, 61)), "leather-2")  # the planks
    c.stamp(("g",), 34, 52, DETAILS)  # the handle
    window(c, 12, 38)
    window(c, 42, 38)
    roof = c.part("polygon", [(2, 34), (14, 9), (49, 9), (61, 34)])
    c.add(roof, "roof", 3)
    c.courses(roof, 9, "roof", 4, 6)
    c.paint(c.part("line", (15, 9, 48, 9)), "roof-4")  # the ridge
    c.cast(roof, wall, "wall", 2)
    c.add(c.part("rounded_rectangle", (27, 15, 36, 26), radius=3), "leather", 1)  # the attic window
    c.add(c.part("rounded_rectangle", (29, 17, 34, 24), radius=2), "band", 1)
    c.paint(c.part("line", (31, 17, 31, 24)), "leather-1")
    c.stamp(("w",), 29, 18, DETAILS)
    return c.finish(tidy_lone=False)
