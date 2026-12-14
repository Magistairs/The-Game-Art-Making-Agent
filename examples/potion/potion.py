"""A 128x128 health potion sprite. Drawn with Pillow 12.3.0.

Re-run from this folder:
    python ../../processes/code-drawn/scripts/draw.py potion.py palette.json potion.png

Batch re-run, paths relative to examples/:
draw: palette=potion/palette.json output=potion/potion.png
"""
from PIL import Image, ImageDraw

SIZE = 128
SCALE = 4  # drawn bigger then reduced, since ImageDraw does not anti-alias
OUT = 14   # outline width at the drawing scale


def s(*values):
    """Coordinates on a 128 grid, scaled to the drawing size."""
    return tuple(v * SCALE for v in values)


def draw(palette):
    image = Image.new("RGBA", (SIZE * SCALE, SIZE * SCALE))
    pen = ImageDraw.Draw(image)

    # Neck, then the round body over it.
    pen.rounded_rectangle(s(50, 22, 78, 52), radius=4 * SCALE, fill=palette["glass"],
                          outline=palette["outline"], width=OUT)
    pen.ellipse(s(22, 40, 106, 120), fill=palette["glass"], outline=palette["outline"], width=OUT)
    # Hide the outline seam between neck and body.
    pen.rectangle(s(54, 40, 74, 50), fill=palette["glass"])

    # Liquid: a lower chord of the body, with a darker band at the bottom.
    inner = s(29, 47, 99, 113)
    pen.chord(inner, start=-10, end=190, fill=palette["potion"])
    pen.chord(inner, start=30, end=150, fill=palette["potion_shade"])
    pen.line(s(31, 75, 97, 75), fill=palette["outline"], width=SCALE * 2)

    # Glass shading on the right, shine on the left.
    pen.arc(s(30, 48, 98, 112), start=-60, end=40, fill=palette["glass_shade"], width=5 * SCALE)
    pen.ellipse(s(36, 58, 46, 72), fill=palette["shine"])
    pen.ellipse(s(38, 78, 43, 84), fill=palette["shine"])

    # Cork.
    pen.rounded_rectangle(s(46, 8, 82, 26), radius=4 * SCALE, fill=palette["cork"],
                          outline=palette["outline"], width=OUT)
    pen.rectangle(s(50, 19, 78, 23), fill=palette["cork_shade"])
    return image.reduce(SCALE)
