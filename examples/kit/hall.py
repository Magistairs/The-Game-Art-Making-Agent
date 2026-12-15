"""The hall of the kit, the large building: 192x160, five game units high. Drawn with Pillow 13.0.0.

Same view as the cottage (three-quarter from above, oblique): a lit front wall, a right wall in
shade, a hip roof with a lit front slope and a shaded right hip, and a clock tower that stands out
of the front wall and the roof, with its own lit front, shaded side and pyramid spire. The eaves cast
a shadow on the walls, two dormers rise from the roof, doors and windows sink into the wall, and the
hall drops a shadow on the ground to its right.

Re-run from this folder:
    python ../../processes/code-drawn/scripts/draw.py hall.py palette.json hall.png --palette-only

Batch re-run, paths relative to examples/:
draw: palette=kit/palette.json output=kit/hall.png palette-only
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shapes import Canvas

SIZE = (192, 160)
DETAILS = {"w": "glint", "g": "straw-3"}
SHADOW = "grass-2"  # the cast shadow on the ground


def casement(c, left, top, frame="stone"):
    """A window with a cross of bars, sunk into its frame, and a sill that stands out under it."""
    c.add(c.part("rectangle", (left - 1, top - 1, left + 15, top + 21)), frame, 3)
    c.add(c.part("rectangle", (left + 1, top + 1, left + 13, top + 19)), "band", 1)
    c.paint(c.part("rectangle", (left + 1, top + 1, left + 13, top + 3)), "band-1")  # the lintel's shadow
    c.paint(c.part("line", (left + 7, top + 4, left + 7, top + 19)), "leather-1")
    c.paint(c.part("line", (left + 1, top + 11, left + 13, top + 11)), "leather-1")
    c.stamp(("www", "ww.", "w.."), left + 2, top + 4, DETAILS)
    c.add(c.part("rectangle", (left - 3, top + 22, left + 17, top + 24)), "stone", 4)
    c.paint(c.part("rectangle", (left - 3, top + 25, left + 17, top + 25)), "wall-1")


def dormer(c, left, top):
    """A small gabled window standing out of the roof's front slope."""
    c.add(c.part("rectangle", (left, top + 10, left + 20, top + 30)), "wall", 3)
    c.add(c.part("polygon", [(left + 21, top + 10), (left + 27, top + 6), (left + 27, top + 26),
                             (left + 21, top + 30)]), "wall", 3, tone=2)
    c.add(c.part("polygon", [(left - 3, top + 12), (left + 10, top), (left + 23, top + 12)]), "slate", 3)
    c.add(c.part("polygon", [(left + 23, top + 12), (left + 10, top), (left + 29, top + 7)]), "slate", 2, tone=2)
    c.add(c.part("rectangle", (left + 4, top + 15, left + 16, top + 29)), "leather", 1, tone=2)
    c.add(c.part("rectangle", (left + 6, top + 17, left + 14, top + 28)), "band", 1)
    c.paint(c.part("line", (left + 10, top + 17, left + 10, top + 28)), "leather-1")
    c.stamp(("ww", "w."), left + 7, top + 18, DETAILS)


def draw(palette):
    c = Canvas(palette, SIZE)
    # The walls: the front one in light, the right one receding in shade.
    front = c.part("rectangle", (14, 84, 138, 152))
    c.add(front, "wall", 3)
    right = c.part("polygon", [(139, 84), (170, 70), (170, 138), (139, 152)])
    c.add(right, "wall", 3, tone=2)
    base = c.part("rectangle", (14, 138, 138, 152))
    c.add(base, "stone", 3)
    c.courses(base, 138, "stone", 5, 12)
    base_side = c.part("polygon", [(139, 138), (170, 124), (170, 138), (139, 152)])
    c.add(base_side, "stone", 3, tone=1)
    for box in ((14, 84, 138, 87), (14, 84, 17, 137), (135, 84, 138, 137)):  # the timber frame
        c.add(c.part("rectangle", box), "leather", 1)
    c.add(c.part("polygon", [(139, 84), (170, 70), (170, 73), (139, 87)]), "leather", 1, tone=2)
    for left in (24, 108):
        casement(c, left, 98)
    casement(c, 148, 96)  # on the right wall, seen from an angle
    # The roof: a lit front slope, a shaded right hip and a ridge cap along the top.
    slope = c.part("polygon", [(4, 90), (142, 90), (130, 48), (28, 48)])
    hip = c.part("polygon", [(143, 90), (178, 74), (131, 48)])
    c.add(slope, "slate", 4)
    c.courses(slope, 48, "slate", 5, 10)
    c.add(hip, "slate", 3, tone=2)
    c.courses(hip, 48, "slate", 5, 10)
    c.paint(c.part("line", (5, 90, 141, 90)), "slate-5")
    c.paint(c.part("rectangle", (4, 91, 142, 92)), "slate-1")  # the fascia's edge, in shade
    c.paint(c.part("line", (143, 90, 131, 48)), "slate-1")  # the hip line
    c.add(c.part("rectangle", (26, 45, 132, 48)), "slate", 5)  # the ridge cap
    fascia = c.part("rectangle", (4, 90, 142, 92))
    c.cast(slope | fascia, front, "wall", 6, 1)
    c.cast(slope | hip | c.part("rectangle", (4, 90, 178, 92)), right, "wall", 6, 1)
    dormer(c, 32, 56)
    dormer(c, 94, 56)
    # The clock tower, standing out of the wall and the roof.
    c.add(c.part("rectangle", (62, 36, 98, 150)), "wall", 3)
    c.add(c.part("polygon", [(99, 36), (112, 30), (112, 144), (99, 150)]), "wall", 3, tone=2)
    tower_base = c.part("rectangle", (62, 138, 98, 150))
    c.add(tower_base, "stone", 3)
    c.courses(tower_base, 138, "stone", 5, 12)
    c.add(c.part("polygon", [(99, 138), (112, 132), (112, 144), (99, 150)]), "stone", 3, tone=1)
    c.add(c.part("rectangle", (59, 34, 101, 38)), "stone", 4)  # the cornice
    c.add(c.part("polygon", [(102, 34), (115, 28), (115, 32), (102, 38)]), "stone", 3, tone=2)
    c.cast(c.part("rectangle", (59, 34, 115, 40)), c.part("rectangle", (62, 36, 112, 150)), "wall", 3, 1)
    clock = c.part("ellipse", (68, 44, 92, 68))
    c.add(clock, "stone", 4)
    face = c.part("ellipse", (71, 47, 89, 65))
    c.add(face, "shirt", 3)
    c.paint(c.part("line", (80, 56, 80, 49)), "ink")  # the hands
    c.paint(c.part("line", (80, 56, 86, 56)), "ink")
    for x, y in ((80, 48), (80, 64), (72, 56), (88, 56)):
        c.paint({(x, y)}, "ink")  # the hours
    c.add(c.part("rounded_rectangle", (76, 78, 84, 98), radius=4), "stone", 3, tone=2)  # the belfry slit, sunk
    # The door at the foot of the tower, sunk into a stone frame, with a step.
    c.add(c.part("rounded_rectangle", (68, 104, 94, 150), radius=12), "stone", 4)
    c.add(c.part("rounded_rectangle", (71, 107, 91, 150), radius=10), "leather", 2, tone=2)
    c.paint(c.part("rectangle", (71, 107, 74, 146)), "leather-1")  # the shade inside the frame
    c.paint(c.part("line", (81, 112, 81, 148)), "leather-1")  # the two leaves meet
    c.stamp(("g", "g"), 77, 128, DETAILS)
    c.stamp(("g", "g"), 85, 128, DETAILS)
    c.add(c.part("rectangle", (64, 148, 98, 153)), "stone", 4)  # the step
    # The spire: a lit front, a shaded right side.
    c.add(c.part("polygon", [(58, 36), (80, 4), (102, 36)]), "slate", 4)
    c.add(c.part("polygon", [(102, 36), (80, 4), (115, 30)]), "slate", 3, tone=2)
    c.courses(c.part("polygon", [(58, 36), (80, 4), (102, 36)]), 4, "slate", 4, 8)
    shadow = c.part("polygon", [(170, 138), (188, 146), (188, 158), (139, 158), (139, 152)])
    return c.finish(tidy_lone=False, shadow=shadow, shadow_colour=SHADOW)
