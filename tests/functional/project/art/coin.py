"""A 32x32 coin, in flat shapes.

Re-run from the project's folder:
    python <plugin>/processes/code-drawn/scripts/draw.py art/coin.py palette.json art/coin.png
"""
from PIL import Image, ImageDraw

SIZE = 32
SCALE = 4  # drawn bigger then reduced, since ImageDraw does not anti-alias


def draw(palette):
    image = Image.new("RGBA", (SIZE * SCALE, SIZE * SCALE))
    pen = ImageDraw.Draw(image)
    pen.ellipse((8, 8, 119, 119), fill=palette["gold"], outline=palette["outline"], width=8)
    pen.ellipse((40, 32, 72, 72), fill=palette["gold_light"])
    return image.reduce(SCALE)
