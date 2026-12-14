"""An 8-frame explosion, 64x64 per frame: a draw.py animation. Drawn with Pillow 12.3.0.

The fireball is a cluster of blobs; glow is a blurred halo under it; sparks and blob offsets
come from random.Random(7), so the strip is the same on every run.

Re-run from this folder (the strip explosion.png, explosion.json and the GIF):
    python ../../processes/code-drawn/scripts/draw.py explosion.py palette.json explosion.png --preview explosion.gif --scale 4 --ground "#282c3c"

Batch re-run, paths relative to examples/ (explosion.gif still needs the command above):
draw: palette=explosion/palette.json output=explosion/explosion.png
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

SIZE = 64
FRAMES = 8
FRAME_MS = 80
HOLE_PIXELS = 0  # an effect: gaps between puffs,
ISLAND_SIZE = 1  # loose sparks
MAX_JUMP = 1  # and a fast burst are meant
SCALE = 4  # drawn this many times larger, then reduced


def rgba(hex_colour, alpha):
    return tuple(int(hex_colour[i:i + 2], 16) for i in (1, 3, 5)) + (max(0, min(255, alpha)),)


def disc(pen, x, y, r, colour):
    pen.ellipse((x - r, y - r, x + r, y + r), fill=colour)


def draw(palette, frame):
    # The same seed for every frame: blobs, puffs and sparks keep their place along the animation.
    rng = random.Random(7)
    blobs = [(0, 0, 1.0)] + [(rng.uniform(-9, 9), rng.uniform(-9, 9), rng.uniform(0.5, 0.8))
                             for _ in range(6)]
    puffs = [(n * math.tau / 7 + rng.uniform(-0.3, 0.3), rng.uniform(12, 20), rng.uniform(6, 9))
             for n in range(7)]
    sparks = [(rng.uniform(0, math.tau), rng.uniform(22, 30)) for _ in range(12)]

    size = SIZE * SCALE
    c = size / 2
    u = SCALE  # one final pixel
    t = frame / (FRAMES - 1)
    out = Image.new("RGBA", (size, size))

    # Halo: soft glow of the fire colour, strongest early.
    if t < 0.6:
        halo = Image.new("RGBA", (size, size))
        disc(ImageDraw.Draw(halo), c, c, (14 + 20 * t) * u, rgba(palette["fire"], int(200 * (1 - t / 0.6))))
        out = Image.alpha_composite(out, halo.filter(ImageFilter.GaussianBlur(7 * u)))

    pen = ImageDraw.Draw(out)

    # Smoke: puffs drift out and up, fading; they appear as the fire peaks.
    if t >= 0.28:
        k = (t - 0.28) / 0.72
        for angle, dist, rad in puffs:
            x = c + math.cos(angle) * dist * (0.5 + k) * u
            y = c + math.sin(angle) * dist * (0.5 + k) * 0.8 * u - 10 * k * u
            r = rad * (0.8 + 0.6 * k) * (1 - 0.5 * k) * u
            alpha = int(255 * (1 - k ** 1.5))
            disc(pen, x, y, r, rgba(palette["smoke"], alpha))
            disc(pen, x - r * 0.25, y - r * 0.3, r * 0.55, rgba(palette["smoke_light"], alpha))

    # Fireball: blobs grow fast then shrink; colour cools from the core outwards.
    grow = math.sin(t / 0.7 * math.pi) if t < 0.7 else 0
    if grow > 0:
        layers = [("ember", 1.0), ("fire", 0.78), ("hot", 0.55)]
        if t < 0.45:
            layers.append(("core", 0.32))
        for colour, part in layers:
            for dx, dy, size_k in blobs:
                r = 15 * size_k * part * grow * u
                disc(pen, c + dx * grow * u, c + dy * grow * u, r, rgba(palette[colour], 255))

    # Sparks: streaks flying out, on top.
    for angle, speed in sparks:
        d = (4 + speed * t ** 0.7) * u
        x, y = c + math.cos(angle) * d, c + math.sin(angle) * d
        tail = (3 + 8 * (1 - t)) * u
        alpha = int(255 * (1 - t ** 2))
        if t > 0.05 and alpha > 0:
            pen.line((x, y, x - math.cos(angle) * tail, y - math.sin(angle) * tail),
                     fill=rgba(palette["spark"], alpha), width=int(1.5 * u))
    return out.reduce(SCALE)
