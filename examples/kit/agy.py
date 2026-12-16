"""What is specific to this kit in reading its agy images, for its drawing scripts.

processes/agy-sprite/scripts/pixel_grid.py reads an image at its own grid, one pixel per drawn
block. Here are the grids and sizes of the kit's images, its colour groups, the shadow of the
buildings and the layout of the ground tiles. It draws nothing itself: it has no draw().
"""
import sys
from pathlib import Path

from PIL import Image, ImageColor, ImageStat

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "processes" / "agy-sprite" / "scripts"))
from pixel_grid import head_centre, read_blocks, read_frames, stand, with_colours
from sheet import cut_out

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


def with_palette(image, palette, group):
    """Every pixel takes the nearest colour among `ink` and the palette's `<group>-...` ones."""
    return with_colours(image, [ImageColor.getrgb(value) for name, value in palette.items()
                                if name == "ink" or name.startswith(f"{group}-")])


def walk(path):
    """The frames of a walk sheet, each standing in an image of the size of a character."""
    return [stand(frame, FRAME, head_centre(frame, HEAD))
            for frame in read_frames(read(path), FRAMES, block=BLOCK)]


def facade(name):
    """The building of an agy image next to this file."""
    image = read_blocks(read(HERE / name), grid=GRID)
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
    with Image.open(HERE / "grounds.jpg") as opened:
        image = read_blocks(opened.convert("RGBA"), grid=GRID)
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
