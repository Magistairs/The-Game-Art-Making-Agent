"""Recolours a pixel art PNG after a palette change: each old colour becomes the new one of its entry.

Usage: python recolour.py <in.png> <old-palette.json> <new-palette.json> <out.png>

The image is a sprite or a strip whose pixels all have a colour of the old palette, as pixel_grid.py
writes it. Entries are matched by name. Only colours change, never the alpha or the shape, and
fully transparent pixels stay as they are. <out.png> may be <in.png>.

Exit codes:
  0  PNG written
  1  nothing written, with one FAIL line: a pixel that is not a colour of the old palette, an entry
     in use that the new palette lacks or gives another alpha, or entries that share one old colour
     and have different new ones
  2  usage error: bad arguments, invalid palette, unreadable image or unwritable output
"""
import argparse
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # the imports below would otherwise write __pycache__

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "setup" / "scripts"))
import check_asset  # also makes draw.py importable
from draw import DrawError, load_palette


class Refused(Exception):
    """The image cannot be recoloured exactly: reported as one line with exit code 1."""


def rgba(value):
    return tuple(bytes.fromhex(value[1:].ljust(8, "f")))


def text(colour):
    return f"#{bytes(colour).hex()}"


def entries_by_colour(old, new):
    """{old RGBA: names of its entries}, when no colour has two different new ones."""
    entries = {}
    for name, value in old.items():
        entries.setdefault(rgba(value), []).append(name)
    for colour, names in entries.items():
        if len({rgba(new[name]) for name in names if name in new}) > 1:
            raise Refused(f"ambiguous: {text(colour)} has different new colours in the entries "
                          f"{', '.join(map(ascii, names))}")
    return entries


def recolour(image, old, new):
    """Replaces the colours of an RGBA image, in place."""
    entries = entries_by_colour(old, new)
    pixels = image.load()
    for y in range(image.height):
        for x in range(image.width):
            pixel = pixels[x, y]
            if not pixel[3]:
                continue
            # As for --palette-only, a "#rrggbb" entry also allows its colour at a lower alpha.
            colour = pixel if pixel in entries else (*pixel[:3], 255)
            if colour not in entries:
                raise Refused(f"palette: {text(pixel)} at ({x}, {y}) is not a colour of the old palette")
            for name in entries[colour]:
                if name not in new:
                    raise Refused(f"missing: the new palette has no entry {name!a}, used at ({x}, {y})")
            target = rgba(new[entries[colour][0]])
            if target[3] != colour[3]:
                raise Refused(f"alpha: the entry {entries[colour][0]!a}, used at ({x}, {y}), changes "
                              f"its alpha from {colour[3]} to {target[3]}")
            pixels[x, y] = (*target[:3], pixel[3])


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("image", metavar="in.png", type=Path)
    parser.add_argument("old", metavar="old-palette.json")
    parser.add_argument("new", metavar="new-palette.json")
    parser.add_argument("output", metavar="out.png", type=Path)
    arguments = parser.parse_args()
    old, new = load_palette(arguments.old), load_palette(arguments.new)
    image = check_asset.read_asset(arguments.image).convert("RGBA")
    try:
        recolour(image, old, new)
    except Refused as error:
        print(f"FAIL {error}")
        return 1
    try:
        image.save(arguments.output, "PNG")
    except OSError as error:
        raise check_asset.UsageError(f"{arguments.output}: cannot write ({error})") from None
    print(f"{arguments.output} ({image.width}x{image.height})")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (check_asset.UsageError, DrawError) as error:
        print(error, file=sys.stderr)
        sys.exit(2)
