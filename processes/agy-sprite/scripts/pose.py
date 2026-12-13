"""Draws the pose guide of a sprite sheet: one stick figure per cell, free and repeatable.

Usage: python pose.py <guide.png> --size WIDTH HEIGHT --frames N --heads H

The canvas is cut into N equal cells. The figures walk to the right on one baseline, H heads
tall (2 for a chibi, 7 or so for a realistic character). The right leg, near the camera, is
blue; the left leg, far from it, is orange.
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


def knee(hip, foot, leg):
    """Where two bones of half a leg each meet between hip and foot, bent forward (right)."""
    dx, dy = foot[0] - hip[0], foot[1] - hip[1]
    distance = math.hypot(dx, dy)
    bend = math.sqrt(max(0.0, (leg / 2) ** 2 - (distance / 2) ** 2)) / distance
    return hip[0] + dx / 2 + bend * dy, hip[1] + dy / 2 - bend * dx


def draw(width, height, frames, heads):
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

    poses = POSES["walk"]
    for i in range(frames):
        hip_height, right, left = poses[i % len(poses)]
        x = (i + 0.5) * cell
        sole = ground - line  # centre of a foot: its dot ends on the baseline
        hip = (x, sole - hip_height * leg)
        neck = hip[1] - torso
        pen.ellipse((point(x - head / 2, neck - head), point(x + head / 2, neck)),
                    outline="black", width=line)
        pen.line((point(x, neck), point(*hip)), fill="black", width=line)
        # The far leg first, so that the near one passes in front of it.
        for (forward, lift), colour in ((left, LEFT_LEG), (right, RIGHT_LEG)):
            foot = (x + forward * leg, sole - lift * leg)
            pen.line((point(*hip), point(*knee(hip, foot, leg)), point(*foot)),
                     fill=colour, width=line, joint="curve")
            fx, fy = point(*foot)
            pen.ellipse((fx - line, fy - line, fx + line, fy + line), fill=colour)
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
    arguments = parser.parse_args()
    draw(*arguments.size, arguments.frames, arguments.heads).save(arguments.guide)
