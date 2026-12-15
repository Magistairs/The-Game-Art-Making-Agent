"""The cottage of the kit, the small building: 128x112, three and a half game units high.
Drawn with Pillow 13.0.0.

Three-quarter view from above, in oblique projection: the front wall faces the viewer and is lit,
the right wall recedes up and to the right and is in shade, and the hip roof shows its lit front
slope, its shaded right hip and a ridge cap on top. The eaves cast a shadow on both walls, the
chimney is a volume of its own, doors and windows sink into the wall, and the cottage drops a shadow
on the ground to its right.

Re-run from this folder:
    python ../../processes/code-drawn/scripts/draw.py cottage.py palette.json cottage.png --palette-only

Batch re-run, paths relative to examples/:
draw: palette=kit/palette.json output=kit/cottage.png palette-only
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shapes import Canvas

SIZE = (128, 112)
DETAILS = {"w": "glint", "g": "straw-3"}
SHADOW = "grass-2"  # the cast shadow on the ground


def window(c, left, top, side=False):
    """A shuttered window sunk into the wall, with a stone sill that stands out under it."""
    for x in (left - 4, left + 11):
        c.add(c.part("rectangle", (x, top, x + 3, top + 11)), "leather", 1)  # the shutters
    c.add(c.part("rectangle", (left - 1, top - 1, left + 11, top + 12)), "leather", 1, tone=2)  # the recess
    c.add(c.part("rectangle", (left + 1, top + 1, left + 9, top + 10)), "band", 1)  # the glass
    c.paint(c.part("rectangle", (left + 1, top + 1, left + 9, top + 2)), "band-1")  # the lintel's shadow
    c.paint(c.part("line", (left + 5, top + 3, left + 5, top + 10)), "leather-1")
    c.paint(c.part("line", (left + 1, top + 6, left + 9, top + 6)), "leather-1")
    c.stamp(("ww", "w."), left + 2, top + 3, DETAILS)
    c.add(c.part("rectangle", (left - 3, top + 13, left + 13, top + 15)), "stone", 4)  # the sill
    c.paint(c.part("rectangle", (left - 3, top + 16, left + 13, top + 16)), "wall-1")  # its shadow


def draw(palette):
    c = Canvas(palette, SIZE, dy=3)  # the cottage stands on the bottom row of its canvas
    # The chimney first: the roof covers its foot. A front face, a right face in shade, a top.
    c.add(c.part("rectangle", (74, 18, 87, 44)), "stone", 3)
    c.add(c.part("polygon", [(88, 18), (95, 14), (95, 40), (88, 44)]), "stone", 3, tone=1)
    c.add(c.part("polygon", [(72, 18), (79, 13), (96, 13), (89, 18)]), "stone", 4)
    c.courses(c.part("rectangle", (74, 19, 87, 44)), 18, "stone", 4, 7)
    c.paint(c.part("rectangle", (76, 15, 92, 16)), "ink")  # the flue
    # The walls: the front one in light, the right one receding in shade.
    front = c.part("rectangle", (10, 58, 82, 104))
    c.add(front, "wall", 3, tone=4)
    right = c.part("polygon", [(83, 58), (106, 48), (106, 92), (83, 104)])
    c.add(right, "wall", 3, tone=3)
    base = c.part("rectangle", (10, 96, 82, 104))
    c.add(base, "stone", 3)
    c.courses(base, 96, "stone", 4, 9)
    base_side = c.part("polygon", [(83, 96), (106, 85), (106, 92), (83, 104)])
    c.add(base_side, "stone", 3, tone=1)
    c.add(c.part("rectangle", (10, 58, 82, 60)), "leather", 1)  # the beam under the eaves
    c.paint(c.part("line", (83, 58, 106, 48)), "leather-1")
    # The door, sunk into a stone frame, with a step that stands out.
    c.add(c.part("rounded_rectangle", (33, 66, 54, 104), radius=9), "stone", 4)
    c.add(c.part("rounded_rectangle", (36, 69, 51, 104), radius=7), "leather", 2, tone=2)
    c.paint(c.part("rectangle", (36, 69, 38, 100)), "leather-1")  # the shade inside the frame
    for x in (43, 44):
        c.paint(c.part("line", (x, 72, x, 102)), "leather-2")  # the planks
    c.stamp(("g", "g"), 48, 86, DETAILS)  # the handle
    c.add(c.part("rectangle", (30, 102, 57, 106)), "stone", 4)  # the step
    window(c, 17, 70)
    window(c, 63, 70)
    # The roof: a lit front slope, a shaded right hip and a ridge cap along the top.
    slope = c.part("polygon", [(2, 62), (87, 62), (79, 30), (22, 30)])
    hip = c.part("polygon", [(88, 62), (112, 50), (80, 30)])
    c.add(slope, "roof", 3, tone=4)
    c.courses(slope, 30, "roof", 4, 7)
    c.add(hip, "roof", 3, tone=3)
    c.courses(hip, 30, "roof", 4, 7)
    c.paint(c.part("line", (3, 62, 87, 62)), "roof-5")
    c.paint(c.part("rectangle", (2, 63, 87, 64)), "roof-1")  # the fascia's edge, in shade
    ridge = c.part("rectangle", (20, 28, 82, 31))
    c.add(ridge, "roof", 5)
    c.paint(c.part("line", (88, 62, 80, 30)), "roof-1")  # the hip line
    # The eaves cast a shadow on the walls.
    c.cast(slope | c.part("rectangle", (2, 62, 87, 64)), front, "wall", 5, 1)
    c.cast(slope | hip | c.part("rectangle", (2, 62, 112, 64)), right, "wall", 5, 1)
    # The attic window in the roof: a small dormer with its own roof.
    c.add(c.part("rectangle", (42, 40, 60, 58)), "wall", 3)
    c.add(c.part("polygon", [(39, 41), (51, 31), (63, 41)]), "roof", 3)
    c.add(c.part("rectangle", (45, 44, 57, 56)), "leather", 1, tone=2)
    c.add(c.part("rectangle", (47, 46, 55, 55)), "band", 1)
    c.paint(c.part("line", (51, 46, 51, 55)), "leather-1")
    c.stamp(("ww", "w."), 48, 47, DETAILS)
    shadow = c.part("polygon", [(106, 92), (122, 98), (122, 105), (83, 105), (83, 104)])
    return c.finish(tidy_lone=False, shadow=shadow, shadow_colour=SHADOW)
