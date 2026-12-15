"""Writes a lit variant of a pixel-art asset by moving its pixels along the ramps of a palette.

Usage: python light.py <in.png> <palette.json> <out.png> [--shift N] [--light x,y,radius]
                       [--emissive <ramp name>...]

A ramp is the set of names <name>-<number> of the palette, 1 the darkest (ramp.py). --shift moves
every pixel N steps up its ramp (down when N is negative), stopping at its ends. --light moves the
pixels inside the circle (in pixels of the image) one step up and those outside one step down,
with an ordered dither at the edge; it adds to --shift. Write --light=x,y,radius when x is
negative. --emissive ramps never get darker. A colour that is in no ramp is left as is.

Exit codes:
  0  written
  1  a pixel of the image is not a palette colour (listed on stdout), nothing is written
  2  bad arguments, bad palette or unreadable file
"""
import argparse
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # the imports below would otherwise write __pycache__

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_asset  # also makes draw.py importable
from draw import DrawError, load_palette, off_palette, report_off_palette
from ramp import ramps_of

LIGHT_STEPS = 1  # steps up inside the light and down outside it
EDGE_WIDTH = 4  # width in pixels of the dithered band, centred on the radius
BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))


def lit(x, y, light):
    """Whether the pixel at (x, y) is in the light (centre x, centre y, radius)."""
    centre_x, centre_y, radius = light
    level = (radius + EDGE_WIDTH / 2 - math.hypot(x - centre_x, y - centre_y)) / EDGE_WIDTH
    return level > (BAYER[y % 4][x % 4] + 0.5) / 16


def relight(image, palette, shift, light, emissive):
    """Moves the pixels of an RGBA image of palette colours along their ramps, in place."""
    ramps = ramps_of(palette)
    places = {}  # RGB or RGBA of a shade -> (shades of its ramp, index, emissive)
    # A colour of several ramps belongs to an emissive one first, then to the first of the file.
    for name in sorted(ramps, key=lambda name: name not in emissive):
        shades = [tuple(bytes.fromhex(palette[shade][1:])) for shade in ramps[name]]
        for index, colour in enumerate(shades):
            places.setdefault(colour, (shades, index, name in emissive))
    pixels = image.load()
    for y in range(image.height):
        for x in range(image.width):
            pixel = pixels[x, y]
            place = places.get(pixel) or places.get(pixel[:3])
            if not (pixel[3] and place):
                continue
            shades, index, glows = place
            steps = shift
            if light:
                steps += LIGHT_STEPS if lit(x, y, light) else -LIGHT_STEPS
            if glows:
                steps = max(steps, 0)
            if steps:
                target = shades[min(max(index + steps, 0), len(shades) - 1)]
                pixels[x, y] = target if len(target) == 4 else (*target, pixel[3])


def circle(text):
    try:
        x, y, radius = map(float, text.split(","))
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not x,y,radius") from None
    if not (all(map(math.isfinite, (x, y, radius))) and radius > 0):
        raise argparse.ArgumentTypeError(f"{text!r}: numbers, with a radius above 0")
    return x, y, radius


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("image", metavar="in.png", type=Path)
    parser.add_argument("palette", metavar="palette.json")
    parser.add_argument("output", metavar="out.png", type=Path)
    parser.add_argument("--shift", type=int, metavar="N", help="steps up every ramp")
    parser.add_argument("--light", type=circle, metavar="x,y,radius", help="a circle of light")
    parser.add_argument("--emissive", nargs="+", default=[], metavar="RAMP",
                        help="ramps that never get darker")
    arguments = parser.parse_args()
    if arguments.shift is None and not arguments.light:
        parser.error("give --shift, --light or both")
    palette = load_palette(arguments.palette)
    unknown = [name for name in arguments.emissive if name not in ramps_of(palette)]
    if unknown:
        parser.error(f"--emissive: the palette has no ramp {', '.join(map(ascii, unknown))}")
    image = check_asset.read_asset(arguments.image).convert("RGBA")
    found = off_palette(image, palette)
    if found:
        report_off_palette(found)
        return 1
    relight(image, palette, arguments.shift or 0, arguments.light, set(arguments.emissive))
    try:
        arguments.output.parent.mkdir(parents=True, exist_ok=True)
        image.save(arguments.output, "PNG")
    except OSError as error:
        raise check_asset.UsageError(f"{arguments.output}: cannot write ({error})") from None
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (check_asset.UsageError, DrawError) as error:
        print(error, file=sys.stderr)
        sys.exit(2)
