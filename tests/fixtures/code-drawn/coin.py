"""Example drawing script: a 64x64 coin icon. Drawn with Pillow 12.1.1.

Re-run from this folder, with the .venv Python:
    python ../../../processes/code-drawn/scripts/draw.py coin.py palette.json coin.png
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw

SIZE = 64
SCALE = 4  # drawn SCALE times bigger then reduced, since ImageDraw does not anti-alias


def draw(palette):
    image = Image.new("RGBA", (SIZE * SCALE, SIZE * SCALE))
    pen = ImageDraw.Draw(image)
    pen.ellipse((16, 16, 239, 239), fill=palette["gold"], outline=palette["outline"], width=12)
    pen.ellipse((52, 52, 203, 203), outline=palette["shine"], width=10)
    pen.rounded_rectangle((112, 80, 143, 175), radius=12, fill=palette["shine"],
                          outline=palette["outline"], width=6)
    return image.reduce(SCALE)


if __name__ == "__main__":
    # Only for this fixture: writes the reference PNG of the unit test without the runner.
    here = Path(__file__).parent
    colours = json.loads((here / "palette.json").read_text(encoding="utf-8"))
    draw(colours).save(here / "coin.png", "PNG")
