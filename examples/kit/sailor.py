"""The sailor of the kit walking in four directions, 48x64, 4 frames each. Drawn with Pillow 13.0.0.

One row per direction: down, left, right, up. The figure is about 36 x 57 pixels, drawn on the
pixel grid of examples/sailor/walk-sheet.jpg (a visual reference only: nothing here is traced or
resampled): woven straw hat with a blue band, face with cheeks and a smile, open coral jacket over
a cream shirt, leather satchel and strap, rolled-up jeans, boots. Left is right mirrored, with the
light kept on the upper left.

Re-run from this folder; the GIF shows the four rows at once, on the grass:
    python ../../processes/code-drawn/scripts/draw.py sailor.py palette.json sailor.png --palette-only --preview sailor.gif --scale 6 --ground "#2b5c31"

Batch re-run, paths relative to examples/:
draw: palette=kit/palette.json output=kit/sailor.png palette-only
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shapes import Canvas

FRAMES = 4
FRAME_MS = 150
GROUNDED = True
VARIANTS = {"direction": ["down", "left", "right", "up"]}
SIZE = (48, 64)

DETAILS = {"k": "ink", "w": "glint", "h": "straw-5", "b": "band-5", "a": "skin-2", "m": "skin-1",
           "l": "hair-2", "g": "straw-3"}
# Down and up: the height each foot is lifted, left then right, per frame.
LIFTS = ((0, 0), (2, 0), (0, 0), (0, 2))
SWING = (0, 1, 0, -1)  # the arms: one goes down while the other goes up
# Side view, per frame: the near leg's foot and lift, then the far leg's.
SIDE_LEGS = ((0, 0, -3, 0), (4, 0, -4, 3), (0, 0, 3, 0), (-4, 3, 4, 0))
SIDE_ARM = (0, -3, 0, 3)


def pair(c, shape, box, **options):
    """A part and its mirror image: the sailor seen from the front or the back is symmetrical."""
    return c.part(shape, box, **options) | c.part(shape, box, flip=True, **options)


def hat(c, face, shade):
    """The straw hat with its woven brim and crown and its blue band, the same from every side."""
    brim = c.part("ellipse", (6, 14, 41, 24))
    c.cast(brim, face, shade, 2)
    c.add(brim, "straw", 2)
    c.weave(brim, "straw-4", "straw-2", 19)
    crown = c.part("ellipse", (14, 8, 33, 24)) & c.part("rectangle", (0, 0, 47, 18))
    c.add(crown, "straw", 2)
    c.weave(crown, "straw-4")
    c.stamp(("hhh",), 18, 9, DETAILS)
    band = c.part("rectangle", (13, 15, 34, 18))
    c.add(band, "band", 1)
    c.cast(band, brim, "straw", 2)
    c.stamp(("bbb",), 16, 16, DETAILS)


def leg_front(c, flip, lift):
    """A leg seen from the front or the back, drawn as the left one; the foot comes up when it steps."""
    leg = c.part("rectangle", (15, 48, 22, 56 - lift), flip=flip)
    c.add(leg, "trousers", 2)
    c.paint(c.part("rectangle", (15, 55 - lift, 22, 56 - lift), flip=flip), "trousers-5")  # rolled up
    c.paint(c.part("line", (18, 49, 18, 53 - lift), flip=flip), "trousers-2")  # the seam
    boot = c.part("rounded_rectangle", (13, 57 - lift, 22, 62 - lift), radius=2, flip=flip)
    c.add(boot, "leather", 2)


def arms_front(c, swing):
    for flip, s in ((False, swing), (True, -swing)):
        arm = c.part("rounded_rectangle", (7, 37 + s, 11, 47 + s), radius=2, flip=flip)
        c.add(arm, "jacket", 1)
        c.paint(c.part("line", (7, 45 + s, 11, 45 + s), flip=flip), "jacket-2")  # the cuff
        hand = c.part("ellipse", (7, 46 + s, 11, 50 + s), flip=flip)
        c.add(hand, "skin", 1)


def ears(c):
    for flip in (False, True):
        c.add(c.part("ellipse", (13, 28, 16, 32), flip=flip), "skin", 1)
        c.paint(c.part("rectangle", (14, 30, 14, 31), flip=flip), "skin-2")


def front(c, frame):
    for flip, lift in zip((False, True), LIFTS[frame]):
        leg_front(c, flip, lift)
    c.dy = frame % 2
    jacket = c.part("rounded_rectangle", (11, 36, 36, 49), radius=3)
    c.add(jacket, "jacket", 2)
    shirt = c.part("rectangle", (20, 37, 27, 49))
    c.add(shirt, "shirt", 1)
    c.paint(c.part("line", (19, 38, 19, 48)), "jacket-2")  # the open edges of the jacket
    c.paint(c.part("line", (28, 38, 28, 48)), "jacket-4")
    c.paint(c.part("line", (17, 36, 20, 39)) | c.part("line", (30, 36, 27, 39)), "jacket-4")  # the collar
    c.paint(c.part("line", (13, 45, 17, 45)) | c.part("line", (30, 45, 34, 45)), "jacket-2")  # the pockets
    arms_front(c, SWING[frame])
    c.paint(c.part("line", (33, 37, 17, 45)) & jacket, "leather-1")  # the strap
    c.paint(c.part("line", (33, 38, 17, 46)) & shirt, "leather-2")
    satchel = c.part("rounded_rectangle", (10, 44, 18, 53), radius=1)
    c.add(satchel, "leather", 1)
    c.paint(c.part("line", (11, 48, 17, 48)), "leather-1")  # the flap
    c.stamp(("g", "g"), 14, 48, DETAILS)
    ears(c)
    face = c.part("rounded_rectangle", (15, 20, 32, 35), radius=5)
    c.add(face, "skin", 2)
    c.cast(face, shirt, "shirt", 1)
    hat(c, face, "skin")
    c.paint(c.part("rectangle", (16, 25, 31, 26)) & face, "hair-2")  # the fringe under the hat
    c.stamp(("lll..l.ll.l..lll",), 16, 27, DETAILS)
    for left in (19, 27):
        c.stamp(("wk", "kk", "kk"), left, 28, DETAILS)  # the eyes
    for left in (16, 29):
        c.stamp(("aaa", "aaa"), left, 31, DETAILS)  # the cheeks
    c.stamp(("aa",), 23, 32, DETAILS)  # the nose
    c.stamp(("m....m", ".mmmm."), 21, 33, DETAILS)  # the smile


def back(c, frame):
    for flip, lift in zip((False, True), LIFTS[frame]):
        leg_front(c, flip, lift)
    c.dy = frame % 2
    jacket = c.part("rounded_rectangle", (11, 36, 36, 49), radius=3)
    c.add(jacket, "jacket", 2)
    c.paint(c.part("line", (24, 39, 24, 48)), "jacket-2")  # the seam
    c.paint(c.part("line", (17, 36, 30, 36)), "jacket-4")  # the collar's edge
    c.paint(c.part("line", (13, 45, 17, 45), flip=True) | c.part("line", (30, 45, 34, 45), flip=True), "jacket-2")
    arms_front(c, SWING[frame])
    c.paint(c.part("line", (33, 37, 17, 45), flip=True) & jacket, "leather-1")  # the strap
    satchel = c.part("rounded_rectangle", (10, 44, 18, 53), radius=1, flip=True)
    c.add(satchel, "leather", 1)
    c.paint(c.part("line", (11, 48, 17, 48), flip=True), "leather-1")
    c.stamp(("g", "g"), 14, 48, DETAILS, flip=True)
    c.add(c.part("rectangle", (20, 34, 27, 37)), "skin", 1)  # the neck
    ears(c)
    head = c.part("rounded_rectangle", (15, 20, 32, 35), radius=5)
    c.add(head, "hair", 2)
    c.weave(head, "hair-4", "hair-2", 30)
    hat(c, head, "hair")


def leg_side(c, foot, lift, far):
    """A leg seen from the side: the hip stays under the body, the foot moves."""
    tone = 2 if far else 3
    leg = c.part("polygon", [(17, 48), (24, 48), (24 + foot, 56 - lift), (17 + foot, 56 - lift)])
    c.add(leg, "trousers", 2, tone=tone)
    c.paint(c.part("rectangle", (17 + foot, 55 - lift, 24 + foot, 56 - lift)),
            "trousers-3" if far else "trousers-5")  # rolled up
    boot = c.part("rounded_rectangle", (16 + foot, 57 - lift, 27 + foot, 62 - lift), radius=2)
    c.add(boot, "leather", 2, tone=tone)


def side(c, frame):
    """Facing right; the canvas mirrors it to face left."""
    near_foot, near_lift, far_foot, far_lift = SIDE_LEGS[frame]
    leg_side(c, far_foot, far_lift, far=True)
    leg_side(c, near_foot, near_lift, far=False)
    c.dy = frame % 2
    swing = SIDE_ARM[frame]
    far_arm = c.part("rounded_rectangle", (21 - swing, 37, 25 - swing, 47), radius=2)
    c.add(far_arm, "jacket", 1, tone=2)
    c.add(c.part("ellipse", (21 - swing, 46, 25 - swing, 50)), "skin", 1, tone=2)
    torso = c.part("rounded_rectangle", (16, 36, 31, 49), radius=3)
    c.add(torso, "jacket", 2)
    shirt = c.part("rectangle", (29, 37, 31, 48)) & torso
    c.add(shirt, "shirt", 1)
    c.paint(c.part("line", (28, 38, 28, 48)), "jacket-2")  # the jacket's edge
    c.paint(c.part("line", (28, 37, 17, 45)) & torso, "leather-1")  # the strap
    satchel = c.part("rounded_rectangle", (13, 44, 21, 53), radius=1)
    c.add(satchel, "leather", 1)
    c.paint(c.part("line", (14, 48, 20, 48)), "leather-1")
    c.stamp(("g", "g"), 17, 48, DETAILS)
    near_arm = c.part("rounded_rectangle", (21 + swing, 37, 25 + swing, 47), radius=2)
    c.add(near_arm, "jacket", 1)
    c.paint(c.part("line", (21 + swing, 45, 25 + swing, 45)), "jacket-2")
    c.add(c.part("ellipse", (21 + swing, 46, 25 + swing, 50)), "skin", 1)
    face = c.part("rounded_rectangle", (15, 20, 31, 35), radius=5)
    c.add(face, "skin", 2)
    c.add(c.part("rectangle", (32, 29, 32, 31)), "skin", 1)  # the nose
    c.add(c.part("rounded_rectangle", (15, 24, 22, 34), radius=3) & face, "hair", 1, tone=2)
    c.add(c.part("ellipse", (19, 28, 22, 32)), "skin", 1, tone=2)  # the ear, over the hair
    hat(c, face, "skin")
    c.paint(c.part("rectangle", (22, 25, 31, 26)) & face, "hair-2")  # the fringe under the hat
    c.stamp(("wk", "kk", "kk"), 27, 28, DETAILS)  # the eye
    c.stamp(("aaa", "aaa"), 25, 31, DETAILS)  # the cheek
    c.stamp(("mmm",), 28, 33, DETAILS)  # the smile


def draw(palette, direction, frame):
    canvas = Canvas(palette, SIZE, flip=direction == "left")
    {"down": front, "up": back, "left": side, "right": side}[direction](canvas, frame)
    return canvas.finish()
