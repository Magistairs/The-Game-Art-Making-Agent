"""Builds the 16 transition tiles between two seamless ground tiles.

Usage: python transitions.py <lower> <upper> <folder> --name <name> [--pixel-art] [--seed N]

Both tiles are square and of the same size. Writes to <folder>:
- <name>-transitions.png, 4 x 4 tiles: tile n (0 to 15, row by row) has the upper ground in
  the corners whose bit is set (1 top-left, 2 top-right, 4 bottom-left, 8 bottom-right);
- <name>-transitions.json, what a game needs to pick a tile, and under "recipe" the two tile
  paths (relative to that file), the seed and the pixel-art option: redraw.py builds the set
  again from them;
- <name>-transitions-preview.png, a small map built from the set, to look at.
The irregular border comes from the seed. It is blended over a few pixels, unless --pixel-art:
then every pixel is one of the two tiles'. Exits 2 when a tile cannot be used.
"""
import argparse
import json
import os
import random
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "agy-tiles" / "scripts"))
from tiles import enlarge, plain_name, square_tile

# How far noise moves the border, as a share of the tile. Under 0.5, so that a corner keeps its
# ground and an edge between two corners of the same ground holds no other.
ROUGHNESS = 0.2
NOISE = ((4, 2 / 3), (8, 1 / 3))  # (bumps across a tile, share of ROUGHNESS)
BLEND = 4  # pixels, less on a tile too small for it
BITS = {"topLeft": 1, "topRight": 2, "bottomLeft": 4, "bottomRight": 8}
PREVIEW_MAP = (  # the corners of 10 x 10 cells, # for the upper ground: islands and a hole
    "...........",
    ".###.......",
    ".###....#..",
    ".......#...",
    "...........",
    "..#######..",
    ".#########.",
    ".###...###.",
    ".###...###.",
    ".#########.",
    "...........",
)


def noise_field(side, seed):
    """side x side offsets within ROUGHNESS. The first and last column are equal, as are the
    first and last row, so that any two tiles meet."""
    rng = random.Random(seed)
    field = [[0.0] * side for _ in range(side)]
    for cells, share in NOISE:
        grid = [[rng.uniform(-1, 1) for _ in range(cells)] for _ in range(cells)]
        places = []  # of each pixel: the two grid lines around it and the weight of the second
        for pixel in range(side):
            place = pixel % (side - 1) / (side - 1) * cells
            first = int(place)
            part = place - first
            places.append((first, (first + 1) % cells, part * part * (3 - 2 * part)))
        for y, (top, bottom, down) in enumerate(places):
            for x, (left, right, across) in enumerate(places):
                above = grid[top][left] * (1 - across) + grid[top][right] * across
                below = grid[bottom][left] * (1 - across) + grid[bottom][right] * across
                field[y][x] += ROUGHNESS * share * (above * (1 - down) + below * down)
    return field


def mask(number, field, pixel_art):
    """Where tile `number` shows the upper ground, as an "L" image."""
    side = len(field)
    top_left, top_right, bottom_left, bottom_right = (bool(number & bit) for bit in BITS.values())
    width = min(BLEND / (side - 1), 1 - 2 * ROUGHNESS)  # keeps tiles 0 and 15 untouched
    image = Image.new("L", (side, side))
    pixels = image.load()
    for y in range(side):
        v = y / (side - 1)
        for x in range(side):
            u = x / (side - 1)
            top = top_left * (1 - u) + top_right * u
            bottom = bottom_left * (1 - u) + bottom_right * u
            over = top * (1 - v) + bottom * v + field[y][x] - 0.5
            if pixel_art:
                pixels[x, y] = 255 if over > 0 else 0
            else:
                pixels[x, y] = round(255 * min(max(over / width + 0.5, 0), 1))
    return image


def preview(tiles):
    side = tiles[0].width
    cells = len(PREVIEW_MAP) - 1
    image = Image.new("RGBA", (cells * side, cells * side))
    for row in range(cells):
        for column in range(cells):
            corners = (PREVIEW_MAP[row][column:column + 2]
                       + PREVIEW_MAP[row + 1][column:column + 2])
            number = sum(bit for bit, corner in zip(BITS.values(), corners) if corner == "#")
            image.paste(tiles[number], (column * side, row * side))
    return enlarge(image, side)


def make(lower, upper, pixel_art, seed):
    """(the 4 x 4 sheet, the 16 tiles) between two RGBA tiles of one size."""
    side = lower.width
    field = noise_field(side, seed)
    tiles = [Image.composite(upper, lower, mask(number, field, pixel_art)) for number in range(16)]
    sheet = Image.new("RGBA", (4 * side, 4 * side))
    for number, tile in enumerate(tiles):
        row, column = divmod(number, 4)
        sheet.paste(tile, (column * side, row * side))
    return sheet, tiles


def set_json(image, side, recipe):
    """The text of the set's JSON file. The recipe, with the tile paths relative to that file,
    is all that redraw.py needs to build the set again."""
    data = {"image": image, "tileSize": side, "columns": 4, "cornerBits": BITS, "recipe": recipe}
    return json.dumps(data, indent=2) + "\n"


def build(lower, upper, folder, name, pixel_art, seed, recipe):
    sheet, tiles = make(lower, upper, pixel_art, seed)
    folder.mkdir(parents=True, exist_ok=True)
    stem = f"{name}-transitions"
    sheet.save(folder / f"{stem}.png")
    (folder / f"{stem}.json").write_text(set_json(f"{stem}.png", lower.width, recipe),
                                         encoding="utf-8", newline="\n")
    preview(tiles).save(folder / f"{stem}-preview.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("lower")
    parser.add_argument("upper")
    parser.add_argument("folder", type=Path)
    parser.add_argument("--name", required=True)
    parser.add_argument("--pixel-art", action="store_true")
    parser.add_argument("--seed", type=int, default=0)
    options = parser.parse_args()

    def refuse(reason):
        parser.exit(2, f"{parser.prog}: error: {reason}\n")

    if not plain_name(options.name):
        refuse(f"not a plain file name: {options.name!r}")
    try:
        lower, upper = (square_tile(path, "RGBA") for path in (options.lower, options.upper))
    except ValueError as error:
        refuse(error)
    if lower.size != upper.size:
        refuse(f"tiles of different sizes: {lower.width}x{lower.height} and "
               f"{upper.width}x{upper.height}")
    try:  # relative to the JSON file, which is in the output folder
        paths = [Path(os.path.relpath(path, options.folder)).as_posix()
                 for path in (options.lower, options.upper)]
    except ValueError:  # another drive on Windows
        refuse("a tile and the output folder are on different drives: no relative path for the recipe")
    recipe = {"lower": paths[0], "upper": paths[1], "seed": options.seed,
              "pixelArt": options.pixel_art}
    build(lower, upper, options.folder, options.name, options.pixel_art, options.seed, recipe)


if __name__ == "__main__":
    main()
