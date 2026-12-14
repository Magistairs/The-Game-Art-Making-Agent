"""Draws the pose guide of a sprite sheet: one stick figure per cell, free and repeatable.

Usage: python pose.py <guide.png> --size WIDTH HEIGHT --frames N --heads H
           [--view side|front|back] [--arms]

The canvas is cut into N equal cells. The figures stand on one baseline, H heads tall (2 for a
chibi, 7 or so for a realistic character). The right leg is blue, the left leg orange.

In the side view (the default) the figures walk to the right, the right leg nearer the camera;
--arms adds the two arms, swinging opposite to the legs. The front and back views (4 frames,
arms always drawn) show the walk towards and away from the viewer: in the contact frames the
foot and the hand coming towards the viewer are lower and larger, the other ones higher and
smaller. The back view differs from the front one by its head, filled black (and the right
side of the character is on the viewer's right instead of the left).
"""
import argparse
import math

from PIL import Image, ImageDraw

RIGHT_LEG, LEFT_LEG = "blue", "orange"
STRIDE = 0.35  # distance of a contact foot from under the hip, in leg lengths
# Key poses of each cycle: the hip height, then (x from under the hip, height above the
# ground) of the right foot and of the left foot, all in leg lengths.
POSES = {
    "walk": (
        (0.92, (STRIDE, 0), (-STRIDE, 0)),  # contact, right foot forward
        (0.99, (0, 0), (-0.1, 0.2)),  # passing, on the right leg
        (0.92, (-STRIDE, 0), (STRIDE, 0)),  # contact, left foot forward
        (0.99, (-0.1, 0.2), (0, 0)),  # passing, on the left leg
    ),
}
LEGS = 0.55  # part of the height under the head that the legs take, the torso has the rest
FILL = 0.75  # height of a figure at most, as a part of the canvas height
ROOM = 0.7  # width of a figure at most, as a part of its cell
ARM = 0.8  # height of a hand under the neck, in leg lengths
ARM_SWING = 0.3  # side view: distance of a hand from the body in a contact pose, in leg lengths
ARM_REST = 0.09  # side view: how far back a passing hand hangs, so that it does not hide the torso
# Front and back views. Distances are in leg lengths.
LEAD = (1, 0, -1, 0)  # leg that is forward in each frame: 1 the right one, -1 the left one
HALF_WIDTH = 0.14  # from the spine to a hip or a shoulder
HAND_OUT = 0.3  # from the spine to a hand
FAR_LIFT = 0.15  # how high the foot away from the viewer is drawn
HAND_DEPTH = 0.1  # how much lower the near hand and higher the far hand are drawn
NEAR_DOT = 2  # radius of a near foot or hand, in line widths (1 for the others)


def knee(hip, foot, leg):
    """Where two bones of half a leg each meet between hip and foot, bent forward (right)."""
    dx, dy = foot[0] - hip[0], foot[1] - hip[1]
    distance = math.hypot(dx, dy)
    bend = math.sqrt(max(0.0, (leg / 2) ** 2 - (distance / 2) ** 2)) / distance
    return hip[0] + dx / 2 + bend * dy, hip[1] + dy / 2 - bend * dx


def draw(width, height, frames, heads, view="side", arms=False):
    cell = width / frames
    # The widest part of a figure, head or stride, per pixel of its height.
    widest = max(1 / heads, 2 * STRIDE * LEGS * (1 - 1 / heads))
    tall = min(FILL * height, ROOM * cell / widest)
    head = tall / heads
    leg = LEGS * (tall - head)
    torso = tall - head - leg
    line = max(1, round(tall / 60))
    ground = round((height + tall) / 2)

    image = Image.new("RGB", (width, height), "white")
    pen = ImageDraw.Draw(image)
    for i in range(1, frames):
        pen.line((round(i * cell), 0, round(i * cell), height), fill="lightgray")
    pen.line((0, ground + 1, width, ground + 1), fill="gray")

    def point(x, y):
        return round(x), round(y)

    def limb(colour, *joints):
        pen.line([point(*joint) for joint in joints], fill=colour, width=line, joint="curve")

    def dot(colour, centre, radius):
        x, y = point(*centre)
        pen.ellipse((x - radius, y - radius, x + radius, y + radius), fill=colour)

    def side_arm(colour, shoulder, forward):
        """The arm of the side view, opposite to the leg whose foot is forward of the hip."""
        swing = forward / STRIDE * ARM_SWING if forward else ARM_REST
        limb(colour, shoulder, (shoulder[0] - swing * leg, shoulder[1] + ARM * leg))

    poses = POSES["walk"]
    for i in range(frames):
        hip_height, right, left = poses[i % len(poses)]
        x = (i + 0.5) * cell
        sole = ground - line  # centre of a foot: its dot ends on the baseline
        hip = (x, sole - hip_height * leg)
        neck = hip[1] - torso
        pen.ellipse((point(x - head / 2, neck - head), point(x + head / 2, neck)),
                    outline="black", width=line, fill="black" if view == "back" else None)
        if arms and view == "side":
            side_arm(LEFT_LEG, (x, neck), left[0])  # the far arm, behind the torso
        limb("black", (x, neck), hip)
        if view == "side":
            # The far leg first, so that the near one passes in front of it.
            for (forward, lift), colour in ((left, LEFT_LEG), (right, RIGHT_LEG)):
                foot = (x + forward * leg, sole - lift * leg)
                limb(colour, hip, knee(hip, foot, leg), foot)
                dot(colour, foot, line)
            if arms:
                side_arm(RIGHT_LEG, (x, neck), right[0])
        else:
            # 1 when the right leg comes towards the viewer, -1 when the left one does.
            towards = LEAD[i] if view == "front" else -LEAD[i]
            # The side of the image the character's right side is on.
            right_side = -1 if view == "front" else 1
            half = HALF_WIDTH * leg
            for y in (neck, hip[1]):
                limb("black", (x - half, y), (x + half, y))
            for side, near, colour in ((right_side, towards, RIGHT_LEG), (-right_side, -towards, LEFT_LEG)):
                if near > 0:
                    foot_y, radius = ground - NEAR_DOT * line, NEAR_DOT * line
                else:
                    foot_y, radius = sole + near * FAR_LIFT * leg, line
                foot = (x + side * half, foot_y)
                limb(colour, (x + side * half, hip[1]), foot)
                dot(colour, foot, radius)
                # The arm swings opposite to the leg of its side.
                hand = (x + side * HAND_OUT * leg, neck + (ARM - near * HAND_DEPTH) * leg)
                limb(colour, (x + side * half, neck), hand)
                dot(colour, hand, NEAR_DOT * line if near < 0 else line)
    return image


def positive(text):
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return value


def heads_tall(text):
    value = float(text)
    if not value > 1:
        raise argparse.ArgumentTypeError("must be more than 1")
    return value


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("guide", help="PNG file to write")
    parser.add_argument("--size", type=positive, nargs=2, required=True, metavar=("WIDTH", "HEIGHT"),
                        help="canvas size in pixels")
    parser.add_argument("--frames", type=positive, required=True, help="number of cells")
    parser.add_argument("--heads", type=heads_tall, required=True, help="height of the character in heads")
    parser.add_argument("--view", choices=("side", "front", "back"), default="side",
                        help="where the character is seen from (default: side)")
    parser.add_argument("--arms", action="store_true",
                        help="draw the arms in the side view too (front and back always do)")
    arguments = parser.parse_args()
    if arguments.view != "side" and arguments.frames != len(LEAD):
        parser.error("--view {} needs --frames {}".format(arguments.view, len(LEAD)))
    draw(*arguments.size, arguments.frames, arguments.heads, arguments.view,
         arguments.arms).save(arguments.guide)
