"""A cottage with a tiled roof, 48x48. Drawn with Pillow 13.0.0.

Batch re-run, paths relative to examples/:
draw: palette=kit/palette.json output=kit/cottage.png palette-only
"""
from PIL import Image, ImageDraw


def draw(palette):
    image = Image.new("RGBA", (48, 48))
    pen = ImageDraw.Draw(image)
    ink = palette["ink"]

    def box(area, colour):
        pen.rectangle(area, fill=palette[colour], outline=ink)

    # Chimney, behind the roof.
    box((30, 1, 36, 12), "stone")
    pen.rectangle((34, 2, 35, 11), fill=palette["stone_shade"])
    box((29, 1, 37, 4), "stone_light")

    # Walls, the shadow of the eaves and a stone base.
    box((4, 25, 43, 46), "wall")
    pen.rectangle((5, 26, 42, 28), fill=palette["wall_shade"])
    pen.rectangle((39, 29, 42, 45), fill=palette["wall_shade"])
    box((4, 42, 43, 46), "stone")
    for x in range(10, 40, 7):
        pen.line((x, 43, x, 45), fill=palette["stone_shade"])

    # Roof: rows of tiles with shifted joints.
    pen.polygon([(1, 25), (10, 7), (37, 7), (46, 25)], fill=palette["roof"])
    mask = Image.new("1", image.size)
    ImageDraw.Draw(mask).polygon([(1, 25), (10, 7), (37, 7), (46, 25)], fill=1)
    tiles = Image.new("RGBA", image.size)
    joints = ImageDraw.Draw(tiles)
    for row, y in enumerate(range(11, 25, 4)):
        joints.line((0, y, 47, y), fill=palette["roof_shade"])
        for x in range(3 + 3 * (row % 2), 48, 6):
            joints.line((x, y - 3, x, y - 1), fill=palette["roof_shade"])
    image.paste(tiles, mask=Image.composite(tiles.getchannel("A"), Image.new("L", image.size), mask))
    pen.line((11, 8, 36, 8), fill=palette["roof_light"])
    pen.polygon([(1, 25), (10, 7), (37, 7), (46, 25)], outline=ink)
    box((1, 24, 46, 26), "roof_shade")

    # Door.
    box((20, 31, 28, 46), "wood")
    pen.line((24, 32, 24, 45), fill=palette["wood_shade"])
    pen.point([(20, 31), (28, 31)], fill=palette["wall_shade"])
    pen.point([(21, 32), (27, 32)], fill=ink)
    pen.point((26, 39), fill=palette["gold"])

    # Two windows with their flower boxes.
    for left in (8, 32):
        box((left, 31, left + 7, 37), "glass")
        pen.line((left + 4, 32, left + 4, 36), fill=ink)
        box((left - 1, 38, left + 8, 40), "wood")
        for x in range(left + 1, left + 8, 3):
            pen.point((x, 38), fill=palette["cap"])
    return image
