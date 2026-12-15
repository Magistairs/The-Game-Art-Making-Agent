"""The hall of the kit, the large building: 96x96, three game units high. Drawn with Pillow 13.0.0.

Re-run from this folder:
    python ../../processes/code-drawn/scripts/draw.py hall.py palette.json hall.png --palette-only

Batch re-run, paths relative to examples/:
draw: palette=kit/palette.json output=kit/hall.png palette-only
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shapes import Canvas

SIZE = (96, 96)
DETAILS = {"w": "glint", "g": "straw-3"}


def mirrored(left, top, right, bottom):
    """The same box on the other side of the building, whose middle is between columns 47 and 48."""
    return 95 - right, top, 95 - left, bottom


def casement(c, box, frame_material):
    """A window: a frame, glass with a cross of bars, and a glint."""
    left, top, right, bottom = box
    c.add(c.part("rectangle", box), frame_material, 1)
    c.add(c.part("rectangle", (left + 2, top + 2, right - 2, bottom - 2)), "band", 1)
    middle_x, middle_y = (left + right) // 2, (top + bottom) // 2
    c.paint(c.part("line", (middle_x, top + 2, middle_x, bottom - 2)), "leather-1")
    c.paint(c.part("line", (left + 2, middle_y, right - 2, middle_y)), "leather-1")
    c.stamp(("w",), left + 2, top + 2, DETAILS)


def draw(palette):
    c = Canvas(palette, SIZE)
    tower = c.part("rectangle", (37, 17, 58, 58))
    c.add(tower, "wall", 3)
    wall = c.part("rectangle", (12, 56, 83, 94))
    c.add(wall, "wall", 3)
    base = c.part("rectangle", (12, 86, 83, 94))
    c.add(base, "stone", 2)
    c.courses(base, 86, "stone", 4, 10)
    for box in ((12, 56, 83, 58), (12, 56, 14, 85), (81, 56, 83, 85)):  # the timber frame
        c.add(c.part("rectangle", box), "leather", 1)
    c.add(c.part("rounded_rectangle", (38, 68, 57, 94), radius=8), "stone", 1)  # the door frame
    c.add(c.part("rounded_rectangle", (41, 71, 54, 94), radius=6), "leather", 2)
    c.paint(c.part("line", (47, 74, 47, 93)), "leather-1")  # the two leaves meet
    c.stamp(("g", "g"), 45, 83, DETAILS)
    c.stamp(("g", "g"), 49, 83, DETAILS)
    for box in ((20, 66, 31, 79), mirrored(20, 66, 31, 79)):
        casement(c, box, "stone")
    roof = c.part("polygon", [(4, 60), (20, 36), (75, 36), (91, 60)])
    c.add(roof, "slate", 3)
    c.courses(roof, 36, "slate", 4, 8)
    c.paint(c.part("line", (21, 36, 74, 36)), "slate-4")  # the ridge
    c.cast(roof, wall, "wall", 2)
    for box in ((24, 46, 33, 56), mirrored(24, 46, 33, 56)):  # the dormers
        casement(c, box, "wall")
    clock = c.part("ellipse", (41, 22, 54, 35))
    c.add(clock, "stone", 1)
    face = c.part("ellipse", (43, 24, 52, 33))
    c.add(face, "shirt", 1)
    c.paint(c.part("line", (47, 28, 47, 25)), "ink")  # the hands
    c.paint(c.part("line", (47, 28, 50, 28)), "ink")
    c.cast(roof, tower, "wall", 1)
    spire = c.part("polygon", [(33, 19), (47, 7), (48, 7), (62, 19)])
    c.add(spire, "slate", 2)
    c.courses(spire, 7, "slate", 3, 6)
    c.add(c.part("rectangle", (35, 18, 60, 19)), "stone", 1)  # the cornice
    return c.finish(tidy_lone=False)
