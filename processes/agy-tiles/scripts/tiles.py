"""Cuts one image of a grid of materials into seamless ground tiles.

Usage: python tiles.py <sheet> <rows> <columns> <size> <folder> <name> [<name> ...]

One name per cell, left to right then top to bottom. Each cell, trimmed of a margin, is
squared, cross-faded so that it wraps, scaled to <size> x <size> and written as
<folder>/<name>.png, with a 3x3 repeat in <folder>/<name>.preview.png. Exits 1 when the seam
score of a tile is above 1.5: the colour jump across its edges over the jump between
neighbouring pixels inside it.
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

MARGIN = 0.05  # of the cell, cut from each side against cell borders
FADE = 0.25  # of the square, the band cross-faded with the opposite edge
MAX_SCORE = 1.5


def jump(first, second):
    """Mean colour difference between two images of the same size, in levels."""
    means = ImageStat.Stat(ImageChops.difference(first, second)).mean
    return sum(means) / len(means)


def seam_score(image):
    """The worse of both directions. 1 means the seam looks like any other pixel step."""
    image = image.convert("RGB")
    scores = []
    for side in (image, image.transpose(Image.Transpose.TRANSPOSE)):
        width, height = side.size
        edge = jump(side.crop((width - 1, 0, width, height)), side.crop((0, 0, 1, height)))
        inner = jump(side.crop((1, 0, width, height)), side.crop((0, 0, width - 1, height)))
        scores.append(edge / max(inner, 1))  # under one level, a step cannot be seen
    return max(scores)


def fade_sides(square):
    """Folds the right band of the image onto its left one, so that the result wraps."""
    width, height = square.size
    band = max(2, round(width * FADE))
    ramp = Image.new("L", (band, 1))
    ramp.putdata([round(255 * x / (band - 1)) for x in range(band)])
    result = square.crop((0, 0, width - band, height))
    left = Image.composite(square.crop((0, 0, band, height)),
                           square.crop((width - band, 0, width, height)),
                           ramp.resize((band, height), Image.Resampling.NEAREST))
    result.paste(left, (0, 0))
    return result


def repeat(tile):
    """The tile three times in each direction."""
    width, height = tile.size
    repeated = Image.new("RGB", (3 * width, 3 * height))
    for x in range(3):
        for y in range(3):
            repeated.paste(tile, (x * width, y * height))
    return repeated


def seamless(cell, size):
    """A size x size tile that wraps, from one cell of the sheet."""
    width, height = cell.size
    side = round(min(width, height) * (1 - 2 * MARGIN))
    left, top = (width - side) // 2, (height - side) // 2
    square = cell.crop((left, top, left + side, top + side))
    for _ in range(2):  # the sides, then top and bottom
        square = fade_sides(square).transpose(Image.Transpose.TRANSPOSE)
    # Scaled among its repeats, so that the filter reads across the edges as the game will.
    side = square.width
    return repeat(square).resize((size, size), Image.Resampling.LANCZOS,
                                 box=(side, side, 2 * side, 2 * side))


def main(sheet, rows, columns, size, folder, names):
    with Image.open(sheet) as opened:
        image = opened.convert("RGB")
    failed = False
    for index, name in enumerate(names):
        row, column = divmod(index, columns)
        tile = seamless(image.crop((column * image.width // columns, row * image.height // rows,
                                    (column + 1) * image.width // columns,
                                    (row + 1) * image.height // rows)), size)
        tile.save(Path(folder) / f"{name}.png")
        repeat(tile).save(Path(folder) / f"{name}.preview.png")
        score = seam_score(tile)
        failed = failed or score > MAX_SCORE
        verdict = f"FAIL, above {MAX_SCORE}" if score > MAX_SCORE else "ok"
        print(f"{name}: seam score {score:.2f}, {verdict}")
    return 1 if failed else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("sheet")
    parser.add_argument("rows", type=int)
    parser.add_argument("columns", type=int)
    parser.add_argument("size", type=int, help="side of a tile, in pixels")
    parser.add_argument("folder")
    parser.add_argument("names", nargs="+")
    arguments = parser.parse_args()
    if len(arguments.names) != arguments.rows * arguments.columns:
        parser.error("give one name per cell: {} x {}".format(arguments.rows, arguments.columns))
    sys.exit(main(**vars(arguments)))
