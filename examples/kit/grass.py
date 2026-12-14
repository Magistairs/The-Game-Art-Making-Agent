"""A seamless grass ground tile, 16x16. Drawn with Pillow 13.0.0.

Batch re-run, paths relative to examples/:
draw: palette=kit/palette.json output=kit/grass.png palette-only
"""
from PIL import Image, ImageDraw

TUFTS = ((2, 3), (9, 10))  #top left of a 3x2 tuft, off the edges


def draw(palette):
    image = Image.new("RGBA", (16, 16), palette["grass"])
    pen = ImageDraw.Draw(image)
    for x, y in TUFTS:
        pen.point([(x, y), (x + 2, y)], fill=palette["grass_light"])
        pen.point((x + 1, y + 1), fill=palette["grass_shade"])
    return image
