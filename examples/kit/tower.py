"""A stone watchtower with a pointed roof and a flag, 32x64. Drawn with Pillow 13.0.0.

Batch re-run, paths relative to examples/:
draw: palette=kit/palette.json output=kit/tower.png palette-only
"""
from PIL import Image, ImageDraw


def draw(palette):
    image = Image.new("RGBA", (32, 64))
    pen = ImageDraw.Draw(image)
    ink = palette["ink"]

    def box(area, colour):
        pen.rectangle(area, fill=palette[colour], outline=ink)

    # Shaft: stone courses with shifted joints, lit from the left.
    box((6, 22, 25, 62), "stone")
    pen.rectangle((20, 23, 24, 61), fill=palette["stone_shade"])
    pen.line((7, 23, 7, 61), fill=palette["stone_light"])
    for row, y in enumerate(range(28, 58, 5)):
        pen.line((8, y, 24, y), fill=palette["stone_shade"])
        for x in range(10 + 4 * (row % 2), 20, 8):
            pen.line((x, y - 4, x, y - 1), fill=palette["stone_shade"])
    box((4, 57, 27, 62), "stone")
    pen.rectangle((20, 58, 26, 61), fill=palette["stone_shade"])

    # Pointed roof over a wooden ledge.
    pen.polygon([(3, 21), (15, 5), (16, 5), (28, 21)], fill=palette["roof"])
    pen.polygon([(16, 6), (27, 20), (19, 20)], fill=palette["roof_shade"])
    pen.line((14, 7, 6, 18), fill=palette["roof_light"])
    pen.polygon([(3, 21), (15, 5), (16, 5), (28, 21)], outline=ink)
    box((4, 20, 27, 24), "wood")
    pen.line((5, 23, 26, 23), fill=palette["wood_shade"])

    # Flag.
    pen.line((15, 1, 15, 5), fill=ink)
    box((16, 1, 22, 4), "gold")

    # Two windows and a door.
    for top, bottom in ((28, 35), (41, 47)):
        box((13, top, 18, bottom), "glass")
        pen.point([(13, top), (18, top)], fill=palette["stone"])
    box((12, 50, 19, 62), "wood")
    pen.line((16, 51, 16, 61), fill=palette["wood_shade"])
    pen.point([(12, 50), (19, 50)], fill=palette["stone"])
    pen.point([(13, 51), (18, 51)], fill=ink)
    pen.point((17, 56), fill=palette["gold"])
    return image
