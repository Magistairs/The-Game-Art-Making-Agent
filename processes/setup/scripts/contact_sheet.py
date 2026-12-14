"""Lays out a folder's PNG assets side by side on the game's ground colour, as a review aid.

Usage: python contact_sheet.py <asset folder> <output.png> --ground "#rrggbb" [--scale N] [--palette <palette.json>]

Every PNG under the folder (recursively, sorted by path) is drawn at the same scale
(nearest-neighbour) in rows, with its file name under it. Previews and intermediate outputs of
the processes are skipped: names ending in -preview.png, .preview.png, -x1.png, -x2.png,
-strip.png or -frame<number>.png (the SKIPPED constant). The output file itself is skipped too.
It prints each file's size and number of distinct opaque (alpha 255) colours and, with
--palette, the share of opaque pixels whose colour is not in the palette. It judges nothing.

Exit codes:
  0  contact sheet written
  1  no PNG to show, or an asset or the output cannot be read or written
  2  bad arguments or bad palette
"""
import argparse
import importlib.util
import math
import re
import sys
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont

SKIPPED = re.compile(r"(?:-preview|\.preview|-x1|-x2|-strip|-frame\d+)\.png$", re.IGNORECASE)
GAP = 8  # pixels around the sheet, between cells, and between an asset and its name
DRAW = Path(__file__).resolve().parents[2] / "code-drawn" / "scripts" / "draw.py"


def code_drawn():
    """The code-drawn runner, for its palette reader: one format, one set of errors."""
    spec = importlib.util.spec_from_file_location("draw", DRAW)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def find_assets(folder, output):
    output = output.resolve()
    found = [
        path for path in folder.rglob("*")
        if path.suffix.lower() == ".png" and path.is_file()
        and not SKIPPED.search(path.name) and path.resolve() != output
    ]
    return sorted(found, key=lambda path: path.relative_to(folder).as_posix())


def measure(image, palette):
    """(number of distinct opaque colours, share of opaque pixels off the palette or None)."""
    counts = {}
    for count, (red, green, blue, alpha) in image.getcolors(image.width * image.height):
        if alpha == 255:
            counts[(red, green, blue)] = count
    if palette is None:
        return len(counts), None
    off = sum(count for colour, count in counts.items() if colour not in palette)
    return len(counts), off / max(sum(counts.values()), 1)


def lay_out(assets, ground, scale):
    """The sheet of (name, RGBA image) pairs: equal cells, as close to a square grid as can be."""
    font = ImageFont.load_default()
    boxes = [font.getbbox(name) for name, _ in assets]
    label_height = math.ceil(max(box[3] for box in boxes))
    cell_width = max(math.ceil(max(box[2] for box in boxes)),
                     max(image.width * scale for _, image in assets))
    art_height = max(image.height * scale for _, image in assets)
    cell_height = art_height + GAP + label_height
    columns = math.ceil(math.sqrt(len(assets)))
    rows = math.ceil(len(assets) / columns)
    sheet = Image.new("RGB", (GAP + columns * (cell_width + GAP), GAP + rows * (cell_height + GAP)), ground)
    draw = ImageDraw.Draw(sheet)
    red, green, blue = ground
    ink = (0, 0, 0) if 299 * red + 587 * green + 114 * blue > 128000 else (255, 255, 255)
    for index, ((name, image), box) in enumerate(zip(assets, boxes)):
        x = GAP + (index % columns) * (cell_width + GAP)
        y = GAP + (index // columns) * (cell_height + GAP)
        shown = image.resize((image.width * scale, image.height * scale), Image.Resampling.NEAREST)
        # Centred, standing on one line per row so that heights compare.
        sheet.paste(shown, (x + (cell_width - shown.width) // 2, y + art_height - shown.height), shown)
        draw.text((x + (cell_width - math.ceil(box[2])) // 2, y + art_height + GAP), name, fill=ink, font=font)
    return sheet


def main(folder, output, ground, scale=1, palette=None):
    folder, output = Path(folder), Path(output)
    colours = None
    if palette is not None:
        runner = code_drawn()
        try:
            colours = {ImageColor.getrgb(value)[:3] for value in runner.load_palette(palette).values()}
        except runner.DrawError as error:
            print(error, file=sys.stderr)
            return 2
    paths = find_assets(folder, output)
    if not paths:
        print(f"{folder}: no PNG asset found", file=sys.stderr)
        return 1
    assets, table = [], []
    for path in paths:
        try:
            with Image.open(path) as source:
                image = source.convert("RGBA")
        except (OSError, ValueError, SyntaxError) as error:
            print(f"{path}: cannot read image ({error})", file=sys.stderr)
            return 1
        assets.append((path.name, image))
        distinct, off = measure(image, colours)
        row = [path.relative_to(folder).as_posix(), f"{image.width}x{image.height}", str(distinct)]
        table.append(row if off is None else row + [f"{off:.1%}"])
    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        lay_out(assets, ground, scale).save(output, "PNG")
    except OSError as error:
        print(f"{output}: cannot write ({error})", file=sys.stderr)
        return 1
    header = ["file", "size", "colours"] + ([] if colours is None else ["off palette"])
    widths = [max(len(row[column]) for row in [header] + table) for column in range(len(header))]
    for row in [header] + table:
        print("  ".join(cell.ljust(width) for cell, width in zip(row, widths)).rstrip())
    return 0


def positive(text):
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("the scale must be 1 or more")
    return value


def hex_colour(text):
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", text):
        raise argparse.ArgumentTypeError(f"expected \"#rrggbb\", got {text!r}")
    return ImageColor.getrgb(text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", metavar="asset-folder")
    parser.add_argument("output")
    parser.add_argument("--ground", required=True, type=hex_colour, help="the game's ground colour, #rrggbb")
    parser.add_argument("--scale", type=positive, default=1, help="enlargement of every asset (1)")
    parser.add_argument("--palette", help="also print the share of opaque pixels off this palette")
    sys.exit(main(**vars(parser.parse_args())))
