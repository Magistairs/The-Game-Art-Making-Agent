"""Makes explosion.gif, a 4x enlarged animated preview of explosion.png on a dark background.

Re-run from this folder, after explosion.png: python preview.py
"""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
FRAME = 64
ZOOM = 4
BACKGROUND = (40, 44, 60, 255)  # preview only, not part of the asset

strip = Image.open(HERE / "explosion.png")
frames = []
for i in range(strip.width // FRAME):
    frame = Image.new("RGBA", (FRAME, FRAME), BACKGROUND)
    frame.alpha_composite(strip.crop((i * FRAME, 0, (i + 1) * FRAME, FRAME)))
    frame = frame.resize((FRAME * ZOOM, FRAME * ZOOM), Image.NEAREST)
    frames.append(frame.convert("P", palette=Image.ADAPTIVE))
frames[0].save(HERE / "explosion.gif", save_all=True, append_images=frames[1:], duration=80, loop=0)
