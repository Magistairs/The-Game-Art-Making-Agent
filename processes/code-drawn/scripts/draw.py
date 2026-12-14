"""Runs a drawing script with a palette and writes its image as a PNG.

Usage: python draw.py <drawing-script.py> <palette.json> <output.png> [--preview <file.png>] [--scale N]
                      [--palette-only]
       python draw.py --version

The drawing script defines draw(palette), which returns a PIL image. The palette file is a
JSON object of colour names to "#rrggbb" or "#rrggbbaa" strings. --preview also writes the
image enlarged N times (8 by default) with nearest-neighbour, so that every pixel shows.
--palette-only, for pixel art, writes nothing unless every pixel that is not fully transparent
has a palette colour: the RGB of a "#rrggbb" entry, or the RGBA of a "#rrggbbaa" one.
--version prints the Python and Pillow versions; it fails when Pillow is missing.

Exit codes:
  0  image written
  1  unhandled error inside the drawing script (with traceback), or --palette-only failed
     (off-palette colours listed on stdout)
  2  bad arguments, bad palette, missing colour, missing draw(), or non-Image return
"""
import argparse
import json
import platform
import re
import runpy
import sys
from pathlib import Path

import PIL
from PIL import Image

HEX_COLOUR = re.compile(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{8})")


class DrawError(Exception):
    """Expected input or contract error, reported as one line with exit code 2."""


class MissingColourError(KeyError):
    """Raised when a drawing script reads a colour name absent from the palette."""

    def __init__(self, colour, palette_path):
        super().__init__(colour)
        self.colour = colour
        self.palette_path = palette_path


class Palette(dict):
    def __init__(self, colours, path):
        super().__init__(colours)
        self._path = path

    def __missing__(self, key):
        raise MissingColourError(key, self._path)


def load_palette(palette):
    path = Path(palette)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        reason = error.strerror or str(error)
        raise DrawError(f"{palette}: cannot read palette file ({reason})") from None
    except UnicodeDecodeError as error:
        raise DrawError(f"{palette}: palette file is not UTF-8 ({error.reason})") from None
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise DrawError(
            f"{palette}: invalid JSON ({error.msg}, line {error.lineno} column {error.colno})"
        ) from None
    if not isinstance(data, dict):
        raise DrawError(f"{palette}: expected a JSON object of colour names to hex strings")
    for name, value in data.items():
        if not isinstance(value, str) or not HEX_COLOUR.fullmatch(value):
            raise DrawError(
                f"{palette}: colour {name!r} must be a \"#rrggbb\" or \"#rrggbbaa\" string, got {value!r}"
            )
    return Palette(data, palette)


def off_palette(image, colours):
    """Returns {rgb: [pixel count, first position]} of the pixels that are not in the palette."""
    allowed_rgb, allowed_rgba = set(), set()
    for value in colours.values():
        channels = tuple(bytes.fromhex(value[1:]))
        (allowed_rgb if len(channels) == 3 else allowed_rgba).add(channels)
    rgba = image.convert("RGBA")
    pixels = rgba.load()
    found = {}
    for y in range(rgba.height):
        for x in range(rgba.width):
            pixel = pixels[x, y]
            if pixel[3] and pixel[:3] not in allowed_rgb and pixel not in allowed_rgba:
                found.setdefault(pixel[:3], [0, (x, y)])[0] += 1
    return found


def plural(count):
    return f"{count} pixel" if count == 1 else f"{count} pixels"


def report_off_palette(found):
    # Most pixels first; sorted() keeps the reading order between equal counts.
    for rgb, (count, (x, y)) in sorted(found.items(), key=lambda item: -item[1][0])[:5]:
        print(f"#{bytes(rgb).hex()}: {plural(count)}, e.g. at ({x}, {y})")
    total = sum(count for count, _ in found.values())
    print(f"{total} off-palette {'pixel' if total == 1 else 'pixels'}, nothing written")


def render(script, palette):
    """The image the drawing script draws with the palette file; raises DrawError."""
    colours = load_palette(palette)
    namespace = runpy.run_path(str(script))
    draw = namespace.get("draw")
    if not callable(draw):
        raise DrawError(f"{script}: no draw(palette) function defined")
    try:
        image = draw(colours)
    except MissingColourError as error:
        raise DrawError(f"{error.palette_path}: missing colour {error.colour!r}") from None
    if not isinstance(image, Image.Image):
        raise DrawError(
            f"{script}: draw(palette) must return a PIL.Image.Image, got {type(image).__name__}"
        )
    return image


def enlarge(image, scale):
    return image.resize((image.width * scale, image.height * scale), Image.Resampling.NEAREST)


def main(script, palette, output, preview=None, scale=8, palette_only=False):
    image = render(script, palette)
    if palette_only:
        found = off_palette(image, load_palette(palette))
        if found:
            report_off_palette(found)
            sys.exit(1)
    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(output_path, "PNG")
    if preview:
        preview_path = Path(preview)
        preview_path.parent.mkdir(parents=True, exist_ok=True)
        enlarge(image, scale).save(preview_path, "PNG")
    checked = ", palette check passed" if palette_only else ""
    print(f"{output_path.name} written ({image.width}x{image.height}){checked}")


def positive(text):
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("the scale must be 1 or more")
    return value


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--version", action="version",
                        version="Python {} Pillow {}".format(platform.python_version(), PIL.__version__))
    parser.add_argument("script")
    parser.add_argument("palette")
    parser.add_argument("output")
    parser.add_argument("--preview", help="also write the image enlarged with nearest-neighbour")
    parser.add_argument("--scale", type=positive, default=8, help="enlargement of the preview (8)")
    parser.add_argument("--palette-only", action="store_true",
                        help="write nothing if a pixel is not a palette colour (pixel art)")
    arguments = parser.parse_args()
    try:
        main(arguments.script, arguments.palette, arguments.output, arguments.preview, arguments.scale,
             arguments.palette_only)
    except DrawError as error:
        print(error, file=sys.stderr)
        sys.exit(2)
