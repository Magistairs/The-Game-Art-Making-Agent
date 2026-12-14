"""Runs a drawing script with a palette and writes its image as a PNG.

Usage: python draw.py <drawing-script.py> <palette.json> <output.png> [--preview <file.png>] [--scale N]
       python draw.py --version

The drawing script defines draw(palette), which returns a PIL image. The palette file is a
JSON object of colour names to "#rrggbb" or "#rrggbbaa" strings. --preview also writes the
image enlarged N times (8 by default) with nearest-neighbour, so that every pixel shows.
--version prints the Python and Pillow versions; it fails when Pillow is missing.
"""
import argparse
import json
import platform
import runpy
from pathlib import Path

import PIL
from PIL import Image


def render(script, palette):
    colours = json.loads(Path(palette).read_text(encoding="utf-8"))
    return runpy.run_path(str(script))["draw"](colours)


def enlarge(image, scale):
    return image.resize((image.width * scale, image.height * scale), Image.Resampling.NEAREST)


def main(script, palette, output, preview=None, scale=8):
    image = render(script, palette)
    image.save(output, "PNG")
    if preview:
        enlarge(image, scale).save(preview, "PNG")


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
    arguments = parser.parse_args()
    main(arguments.script, arguments.palette, arguments.output, arguments.preview, arguments.scale)
