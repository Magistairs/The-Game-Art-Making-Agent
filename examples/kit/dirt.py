"""A seamless dirt road ground tile, 16x16. Drawn with Pillow 13.0.0.

Batch re-run, paths relative to examples/:
draw: palette=kit/palette.json output=kit/dirt.png palette-only
"""
from PIL import Image, ImageDraw

PEBBLES = ((4, 3), (11, 11))  #off the edges


def draw(palette):
    image = Image.new("RGBA", (16, 16), palette["dirt"])
    pen = ImageDraw.Draw(image)
    for x, y in PEBBLES:
        pen.point([(x, y), (x + 1, y)], fill=palette["dirt_light"])
        pen.point([(x, y + 1), (x + 1, y + 1)], fill=palette["dirt_shade"])
    return image
