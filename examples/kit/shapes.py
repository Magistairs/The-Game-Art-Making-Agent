"""Helpers that the drawing scripts of the kit share, so that the sailor, the buildings and the
ground are shaded and outlined the same way. It draws nothing itself: it has no draw().

The light comes from the upper left for the whole kit (style.md). A part is a set of pixels drawn
at the final size, never resampled; the Canvas paints it from the palette's shades of a material.
"""
import random

from PIL import Image, ImageColor, ImageDraw

LIGHT = (-1, -1)  # towards the light: the upper left
NEIGHBOURS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def shape_pixels(size, shape, box, **options):
    """The pixels of a shape at the final size: a "1" image is never anti-aliased."""
    mask = Image.new("1", size)
    getattr(ImageDraw.Draw(mask), shape)(box, fill=1, **options)
    pixels = mask.load()
    return {(x, y) for y in range(size[1]) for x in range(size[0]) if pixels[x, y]}


def rim(pixels, dx, dy):
    """The pixels whose neighbour (dx, dy) away is not one of them."""
    return {(x, y) for x, y in pixels if (x + dx, y + dy) not in pixels}


class Canvas:
    """An image under construction. flip draws the view mirrored (the light does not move);
    dy moves every part and detail down, the bob of a walking character."""

    def __init__(self, palette, size, flip=False, dy=0):
        self.palette, self.size, self.flip, self.dy = palette, size, flip, dy
        self.image = Image.new("RGBA", size)
        self.pen = ImageDraw.Draw(self.image)
        self.silhouette = set()

    def column(self, x, flip=None):
        return self.size[0] - 1 - x if (self.flip if flip is None else flip) else x

    def put(self, pixels, flip=None):
        """Pixels moved and mirrored as the canvas says."""
        return {(self.column(x, flip), y + self.dy) for x, y in pixels}

    def part(self, shape, box, flip=None, **options):
        """A shape as pixels, put on the canvas."""
        return self.put(shape_pixels(self.size, shape, box, **options), flip)

    def paint(self, pixels, colour):
        for xy in pixels:
            self.pen.point(xy, fill=self.palette[colour])

    def add(self, pixels, material, depth=2, tone=3):
        """Base shade `tone`, a lit rim towards the light, a shaded band away from it. A face that
        the light does not reach takes a lower tone, so that two faces of a volume read apart."""
        self.paint(pixels, f"{material}-{tone}")
        self.paint(rim(pixels, *LIGHT), f"{material}-{min(tone + 1, 5)}")
        self.paint(rim(pixels, -LIGHT[0] * depth, -LIGHT[1] * depth), f"{material}-{max(tone - 1, 1)}")
        self.silhouette |= pixels

    def cast(self, over, under, material, depth=1, tone=2):
        """The shadow a part drops on what lies under it."""
        self.paint({(x, y) for x, y in under - over
                    if any((x, y - i) in over for i in range(1, depth + 1))}, f"{material}-{tone}")

    def courses(self, pixels, top, material, height, width):
        """Rows of tiles or stones: a shadow line under each row, and a joint every `width`
        pixels, half a tile further on every other row."""
        for x, y in pixels:
            row, step = divmod(y - top, height)
            if step == height - 1 or (x + width // 2 * (row % 2)) % width == 0:
                self.pen.point((x, y), fill=self.palette[f"{material}-2"])

    def weave(self, pixels, light, dark=None, split=0):
        """A woven texture inside a part, away from its edge: dashes of two pixels, a row's dashes
        half a period from the one above. Rows from `split` down take the colour `dark`."""
        for x, y in pixels:
            if all((x + i, y + j) in pixels for i, j in NEIGHBOURS) and (x + 3 * (y % 2)) % 6 < 2:
                self.pen.point((x, y), fill=self.palette[dark if dark and y >= split else light])

    def stamp(self, grid, left, top, colours, flip=None):
        """A detail typed as a small grid of palette names; "." leaves what is under it."""
        for y, row in enumerate(grid):
            for x, key in enumerate(row):
                if key != ".":
                    self.pen.point((self.column(left + x, flip), top + y + self.dy),
                                   fill=self.palette[colours[key]])

    def finish(self, tidy_lone=True, shadow=None, shadow_colour=None):
        """The ink outline all round the silhouette, then the image. `shadow`, the pixels of the
        ground in the building's shade, is painted last, on what is still empty and without outline."""
        around = {(x + i, y + j) for x, y in self.silhouette for i, j in NEIGHBOURS} - self.silhouette
        self.paint(around, "ink")
        if tidy_lone:
            tidy(self.image, keep=ImageColor.getcolor(self.palette["glint"], "RGBA"))
        if shadow:
            empty = {xy for xy in shadow - self.silhouette - around
                     if 0 <= xy[0] < self.size[0] and 0 <= xy[1] < self.size[1]}
            self.paint(empty, shadow_colour)
        return self.image


def tidy(image, keep):
    """Removes the lone pixels the shapes left (no neighbour of their colour), but not the glints.

    A stray of the shading takes the colour most of its neighbours have; one of the outline, at
    the edge of the sprite, goes away.
    """
    pixels, (width, height) = image.load(), image.size
    for y in range(height):
        for x in range(width):
            colour = pixels[x, y]
            around = [pixels[i, j] for i in range(max(x - 1, 0), min(x + 2, width))
                      for j in range(max(y - 1, 0), min(y + 2, height)) if (i, j) != (x, y)]
            if not colour[3] or colour == keep or colour in around:
                continue
            sides = [pixels[x + i, y + j] for i, j in NEIGHBOURS
                     if 0 <= x + i < width and 0 <= y + j < height]
            opaque = [side for side in sides if side[3]]
            on_edge = len(opaque) < len(NEIGHBOURS) - 1
            pixels[x, y] = (0, 0, 0, 0) if on_edge else max(opaque, key=opaque.count)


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
