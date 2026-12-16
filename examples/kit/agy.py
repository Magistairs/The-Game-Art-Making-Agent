"""Reads the pixel art of an agy image at its own grid, for the drawing scripts of the kit.

agy answers with a large JPEG in which one drawn pixel covers a block of image pixels. Scaling
such an image down would blur it: here every block becomes exactly one pixel, so that nothing of
the drawing is lost or redrawn. It draws nothing itself: it has no draw().
"""
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageColor, ImageStat

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "processes" / "agy-sprite" / "scripts"))
from sheet import cut_out

OPAQUE = 128
GRID = (256, 192)  # drawn pixels of an image of a building or of the grounds: 4.5 image pixels each
TILE = 32
BUILDING = 195  # columns of that grid that hold the building; the sailor, there for scale, is after
SHADOW = (5, 2)  # how far a building's shadow comes out on the right and below
BLOCK = (8, 10)  # a drawn pixel covers 8 to 10 image pixels in the walk sheets
FRAMES = 4  # frames of a walk sheet, side by side
FRAME = (48, 64)
HEAD = 14  # rows of the top of the head, the same in every frame: it keeps the frames aligned


def read(path):
    """The sheet with its magenta background cut out."""
    with Image.open(path) as image:
        return cut_out(image)


def grid_lines(image, axis, low, high):
    """The grid lines along an axis (0: columns, 1: rows): the positions, `low` to `high` image
    pixels apart, that cross the most colour changes. agy's blocks are not all the same size."""
    flat = Image.new("RGB", image.size, "#ff00ff")
    flat.paste(image, mask=image.getchannel("A"))
    if axis:
        flat = flat.transpose(Image.Transpose.TRANSPOSE)
    change = ImageChops.difference(flat, ImageChops.offset(flat, 1, 0)).convert("L")
    length = change.width
    edge = [0.0] + [ImageStat.Stat(change.crop((x, 0, x + 1, change.height))).sum[0]
                    for x in range(1, length)]
    mean = sum(edge) / length
    best, before = [0.0] * length, [None] * length
    for x in range(low, length):
        before[x] = max(range(max(0, x - high), x - low + 1), key=best.__getitem__)
        best[x] = best[before[x]] + edge[x] - mean
    x = max(range(length - high, length), key=best.__getitem__)
    lines = []
    while x is not None:
        lines.append(x)
        x = before[x]
    return lines[::-1]


def even_lines(length, count):
    """The lines of a grid whose blocks all have the same size."""
    return [length * i / count for i in range(count + 1)]


def pixels(image, columns, rows):
    """One pixel per block: the median colour of its middle, away from the JPEG's soft edges."""
    result = Image.new("RGBA", (len(columns) - 1, len(rows) - 1))
    for y, (top, bottom) in enumerate(zip(rows, rows[1:])):
        for x, (left, right) in enumerate(zip(columns, columns[1:])):
            inset_x, inset_y = (right - left) / 4, (bottom - top) / 4
            box = [int(left + inset_x), int(top + inset_y), int(right - inset_x), int(bottom - inset_y)]
            box[2], box[3] = max(box[2], box[0] + 1), max(box[3], box[1] + 1)
            red, green, blue, alpha = ImageStat.Stat(image.crop(box)).median
            if alpha >= OPAQUE:
                result.putpixel((x, y), (red, green, blue, 255))
    return result


def with_palette(image, palette, group):
    """Every pixel takes the nearest colour among `ink` and the palette's `<group>-...` ones."""
    colours = [ImageColor.getrgb(value) for name, value in palette.items()
               if name == "ink" or name.startswith(f"{group}-")]
    nearest = {}
    result = image.copy()
    for y in range(image.height):
        for x in range(image.width):
            *colour, alpha = image.getpixel((x, y))
            if alpha:
                key = tuple(colour)
                if key not in nearest:
                    nearest[key] = min(colours, key=lambda c: sum((a - b) ** 2 for a, b in zip(c, key)))
                result.putpixel((x, y), (*nearest[key], 255))
    return result


def stand(image, size, centre=None):
    """The subject on the bottom edge of an image of this size, `centre` (a column of the
    subject's image) or else the middle of its box in the middle."""
    left, top, right, bottom = image.getbbox()
    centre = (left + right) / 2 if centre is None else centre
    canvas = Image.new("RGBA", size)
    canvas.paste(image.crop((left, top, right, bottom)),
                 (round(size[0] / 2 - centre) + left, size[1] - (bottom - top)))
    return canvas


def walk(path):
    """The frames of a walk sheet, each standing in an image of the size of a character."""
    sheet = read(path)
    width, found = sheet.width // FRAMES, []
    for frame in range(FRAMES):
        part = sheet.crop((width * frame, 0, width * (frame + 1), sheet.height))
        image = pixels(part, grid_lines(part, 0, *BLOCK), grid_lines(part, 1, *BLOCK))
        top = image.getbbox()[1]
        left, _, right, _ = image.crop((0, top, image.width, top + HEAD)).getbbox()
        found.append(stand(image, FRAME, (left + right) / 2))
    return found


def facade(name):
    """The building of an agy image next to this file."""
    sheet = read(Path(__file__).resolve().parent / name)
    image = pixels(sheet, even_lines(sheet.width, GRID[0]), even_lines(sheet.height, GRID[1]))
    image = image.crop((0, 0, BUILDING, image.height))
    return image.crop(image.getbbox())


def building(palette, name, size, foot=0):
    """A building in the palette's colours, standing on its shadow. `foot` is how many rows the
    foot of its wall is above its lowest pixel, when a step comes out in front of the wall."""
    image = with_palette(facade(name), palette, "building")
    right, below = SHADOW
    result = Image.new("RGBA", (image.width + right, image.height + below))
    ground = image.height - foot
    result.paste(ImageColor.getrgb(palette["grass-1"]), (right, ground - 3, result.width, ground + below))
    result.alpha_composite(image)
    return stand(result, size)


def ground(palette, material, half, details):
    """A seamless ground tile from one half (0: left, 1: right) of grounds.jpg, whose flat colour
    becomes the middle shade of the material.

    `details` gives, from back to front, the box of a drawn detail on the grid of the image and
    where its top left corner goes in the tile. What leaves the tile on one side comes back on the
    other, so that the tile repeats."""
    with Image.open(Path(__file__).resolve().parent / "grounds.jpg") as opened:
        sheet = opened.convert("RGBA")
    image = pixels(sheet, even_lines(sheet.width, GRID[0]), even_lines(sheet.height, GRID[1]))
    middle = ImageColor.getrgb(palette[f"{material}-3"])
    width = GRID[0] // 2
    flat = ImageStat.Stat(image.crop((width * half, 0, width * (half + 1), GRID[1]))).median
    tile = Image.new("RGBA", (TILE, TILE), middle)
    for box, (left, top) in details:
        detail = image.crop(box)
        bands = [band.point([min(max(level + new - old, 0), 255) for level in range(256)])
                 for band, new, old in zip(detail.split(), middle, flat)]
        detail = with_palette(Image.merge("RGBA", (*bands, detail.getchannel("A"))), palette, material)
        for y in range(detail.height):
            for x in range(detail.width):
                colour = detail.getpixel((x, y))
                if colour[:3] != middle:
                    tile.putpixel(((left + x) % TILE, (top + y) % TILE), colour)
    return tile
