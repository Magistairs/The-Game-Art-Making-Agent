"""Helper that the two ground scripts of the kit share. It draws nothing itself: it has no draw()."""
import random

from PIL import Image, ImageDraw

NEIGHBOURS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def ground(palette, material, details, seed, size=32, cell=8):
    """A seamless ground tile: one detail of each group at a random place of every cell.

    Every coordinate wraps, so that the tile repeats. A detail is a small grid whose digit is the
    shade, one step from the base (3); the groups are drawn in order, the later over the earlier.
    """
    rng = random.Random(seed)
    image = Image.new("RGBA", (size, size), palette[f"{material}-3"])
    pen = ImageDraw.Draw(image)
    for group in details:
        for top in range(0, size, cell):
            for left in range(0, size, cell):
                x, y = left + rng.randrange(cell), top + rng.randrange(cell)
                for dy, line in enumerate(rng.choice(group)):
                    for dx, key in enumerate(line):
                        if key != ".":
                            pen.point(((x + dx) % size, (y + dy) % size),
                                      fill=palette[f"{material}-{key}"])
    # No lone pixel: one with no neighbour of its colour takes the colour on its left.
    pixels = image.load()
    for y in range(size):
        for x in range(size):
            if all(pixels[x, y] != pixels[(x + i) % size, (y + j) % size] for i, j in NEIGHBOURS):
                pixels[x, y] = pixels[(x - 1) % size, y]
    return image
