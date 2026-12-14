"""Stands in for agy's sprite sheet: a 4-frame walk on flat magenta. No agy call.

Re-run from the project's folder:
    python <plugin>/processes/code-drawn/scripts/draw.py art/walk_sheet.py palette.json art/walk.png
"""
from PIL import Image, ImageDraw

KEY = (255, 0, 255)  # agy's background, not a colour of the game
GROUND = 140
# (half spread of the feet, top of the head): contact, passing, contact, passing.
POSES = ((24, 40), (9, 37), (24, 40), (9, 37))  # FRAMES would make it a draw.py animation


def draw(palette):
    image = Image.new("RGB", (100 * len(POSES), 160), KEY)
    pen = ImageDraw.Draw(image)
    for i, (spread, top) in enumerate(POSES):
        x = 50 + 100 * i
        pen.rectangle((x - 10, top, x + 9, 69), fill=palette["skin"])
        pen.rectangle((x - 15, 70, x + 14, 109), fill=palette["shirt"])
        pen.rectangle((x - spread, 110, x - spread + 11, GROUND - 1), fill=palette["boot"])
        pen.rectangle((x + spread - 12, 110, x + spread - 1, GROUND - 1), fill=palette["boot"])
    return image
