"""The sailor of the kit walking in four directions, 32x32, 4 frames each. Drawn with Pillow 13.0.0.

One row per direction: down, left, right, up. It starts from the sailor of
examples/pixel-meadow/meadow.py, redrawn with an outline all round and seen from the side and
from behind. Left is right mirrored with the light kept on the upper left.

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
SIZE = (32, 32)

DETAILS = {"k": "ink", "w": "glint", "c": "jacket-4", "m": "skin-1", "e": "skin-2",
           "h": "straw-5", "l": "leather-5"}
# Side view, per frame: the near leg's foot and lift, then the far leg's. The body drops by one
# pixel on the frames that step (odd frames).
SIDE_LEGS = ((0, 0, -2, 0), (3, 0, -3, 2), (0, 0, 2, 0), (-3, 2, 3, 0))
SWING = (0, 1, 0, -1)  # the arms: one goes down while the other goes up


def leg_front(c, left, raised):
    """A leg seen from the front or the back: the foot comes up when it steps."""
    c.add(c.part("rectangle", (left, 22, left + 3, 27 - raised)), "trousers", 1)
    c.add(c.part("rounded_rectangle", (left - 1, 28 - raised, left + 4, 30 - raised), radius=1),
          "leather", 1)
    c.paint(c.part("rectangle", (left, 27 - raised, left + 3, 27 - raised)), "trousers-5")  # rolled up


def leg_side(c, foot, lift, far):
    """A leg seen from the side: the hip stays under the body, the foot moves."""
    bottom = 27 - lift
    trousers = c.part("polygon", [(13, 22), (16, 22), (16 + foot, bottom), (13 + foot, bottom)])
    c.add(trousers, "trousers", 1)
    boot = c.part("rounded_rectangle", (12 + foot, 28 - lift, 19 + foot, 30 - lift), radius=1)
    c.add(boot, "leather", 1)
    cuff = c.part("line", (13 + foot, bottom, 16 + foot, bottom))
    if far:  # the far leg is in the shade of the body: one flat dark shade
        c.paint(trousers, "trousers-2")
        c.paint(boot, "leather-2")
    c.paint(cuff, "trousers-3" if far else "trousers-5")  # rolled up


def arms_front(c, swing):
    for arm, hand, sign in (((7, 17, 10, 22), (7, 21, 10, 24), 1),
                            ((21, 17, 24, 22), (21, 21, 24, 24), -1)):
        s = swing * sign
        c.add(c.part("rounded_rectangle", (arm[0], arm[1] + s, arm[2], arm[3] + s), radius=2), "jacket", 1)
        c.add(c.part("ellipse", (hand[0], hand[1] + s, hand[2], hand[3] + s)), "skin", 1)


def hat(c, head, shade, brim_box, crown_left):
    """The straw hat with its blue band, the same from every side."""
    brim = c.part("ellipse", brim_box)
    c.cast(brim, head, shade)
    c.add(brim, "straw", 1)
    crown = c.part("rounded_rectangle", (crown_left, 2, crown_left + 11, 7), radius=3)
    c.add(crown, "straw", 2)
    band = c.part("rectangle", (crown_left, 5, crown_left + 11, 6))
    c.add(band, "band", 1)
    c.cast(band, brim, "straw")
    c.stamp((".hhh", "hh.."), crown_left + 2, 3, DETAILS)
    c.stamp(("hhhh",), brim_box[0] + 3, 7, DETAILS)


def front(c, frame):
    for number, left in enumerate((11, 17)):
        leg_front(c, left, 2 if frame == (1, 3)[number] else 0)
    c.dy = frame % 2
    arms_front(c, SWING[frame])
    c.add(c.part("rounded_rectangle", (10, 16, 21, 23), radius=1), "jacket", 2)
    shirt = c.part("rectangle", (14, 16, 17, 22))
    c.add(shirt, "shirt", 1)
    c.paint(c.part("line", (18, 17, 18, 23)), "jacket-1")  # the open edge, in shadow
    face = c.part("rounded_rectangle", (9, 5, 22, 16), radius=4)
    c.add(face, "skin", 1)
    c.cast(face, shirt, "shirt")
    hat(c, face, "skin", (4, 4, 27, 10), 10)
    c.paint(c.part("line", (19, 17, 11, 21)) & c.part("rounded_rectangle", (10, 16, 21, 23), radius=1),
            "leather-1")  # the strap
    satchel = c.part("rounded_rectangle", (8, 20, 12, 24), radius=1)
    c.add(satchel, "leather", 1)
    c.cast(satchel, c.part("rectangle", (11, 22, 14, 25)), "trousers")
    for left in (12, 18):
        c.stamp(("wk", "kk"), left, 12, DETAILS)
    for left in (10, 20):
        c.stamp(("cc",), left, 14, DETAILS)
    c.stamp(("m..m", ".mm."), 14, 14, DETAILS)
    c.stamp(("ll",), 10, 22, DETAILS)


def back(c, frame):
    for number, left in enumerate((11, 17)):
        leg_front(c, left, 2 if frame == (1, 3)[number] else 0)
    c.dy = frame % 2
    arms_front(c, SWING[frame])
    torso = c.part("rounded_rectangle", (10, 16, 21, 23), radius=1)
    c.add(torso, "jacket", 2)
    c.paint(c.part("line", (12, 17, 19, 17)), "jacket-4")  # the collar's edge
    head = c.part("rounded_rectangle", (9, 5, 22, 16), radius=4)
    c.add(head, "hair", 1)
    hat(c, head, "hair", (4, 4, 27, 10), 10)
    c.add(c.part("rectangle", (13, 15, 18, 16)), "skin", 1)  # the neck
    c.paint(c.part("line", (19, 17, 11, 21), flip=True) & torso, "leather-1")  # the strap
    satchel = c.part("rounded_rectangle", (8, 20, 12, 24), radius=1, flip=True)
    c.add(satchel, "leather", 1)
    c.cast(satchel, c.part("rectangle", (11, 22, 14, 25), flip=True), "trousers")
    c.stamp(("ll",), 10, 22, DETAILS, flip=True)


def side(c, frame):
    """Facing right; the canvas mirrors it to face left."""
    near_foot, near_lift, far_foot, far_lift = SIDE_LEGS[frame]
    leg_side(c, far_foot, far_lift, far=True)
    leg_side(c, near_foot, near_lift, far=False)
    c.dy = frame % 2
    swing = (0, 2, 0, -2)[frame]
    far_arm = c.part("rounded_rectangle", (14 - swing, 17, 17 - swing, 22), radius=2)
    far_hand = c.part("ellipse", (14 - swing, 21, 17 - swing, 24))
    c.add(far_arm, "jacket", 1)
    c.add(far_hand, "skin", 1)
    c.paint(far_arm, "jacket-2")
    c.paint(far_hand, "skin-2")
    torso = c.part("rounded_rectangle", (11, 16, 20, 23), radius=1)
    c.add(torso, "jacket", 2)
    c.add(c.part("rectangle", (18, 17, 19, 22)), "shirt", 1)
    c.paint(c.part("line", (17, 17, 11, 21)) & torso, "leather-1")  # the strap
    satchel = c.part("rounded_rectangle", (9, 20, 13, 25), radius=1)
    c.add(satchel, "leather", 1)
    c.add(c.part("rounded_rectangle", (14 + swing, 17, 17 + swing, 22), radius=2), "jacket", 1)
    c.add(c.part("ellipse", (14 + swing, 21, 17 + swing, 24)), "skin", 1)
    face = c.part("rounded_rectangle", (11, 5, 22, 16), radius=4)
    c.add(face, "skin", 1)
    c.add(c.part("rectangle", (23, 11, 23, 12)), "skin", 1)  # the nose
    hat(c, face, "skin", (6, 4, 27, 10), 11)
    c.stamp(("wk", "kk"), 18, 12, DETAILS)
    c.stamp(("e", "e"), 13, 12, DETAILS)  # the ear
    c.stamp(("cc",), 16, 14, DETAILS)
    c.stamp(("m",), 21, 15, DETAILS)


def draw(palette, direction, frame):
    canvas = Canvas(palette, SIZE, flip=direction == "left")
    {"down": front, "up": back, "left": side, "right": side}[direction](canvas, frame)
    return canvas.finish()
