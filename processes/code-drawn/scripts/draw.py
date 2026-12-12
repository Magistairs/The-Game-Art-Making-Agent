"""Runs a drawing script with a palette and writes its image as a PNG.

Usage: python draw.py <drawing-script.py> <palette.json> <output.png>

The drawing script defines draw(palette), which returns a PIL image. The palette file is a
JSON object of colour names to "#rrggbb" or "#rrggbbaa" strings.
"""
import json
import runpy
import sys
from pathlib import Path


def main(script, palette, output):
    colours = json.loads(Path(palette).read_text(encoding="utf-8"))
    runpy.run_path(script)["draw"](colours).save(output, "PNG")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
