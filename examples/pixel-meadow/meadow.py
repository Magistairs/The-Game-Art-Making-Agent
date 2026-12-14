"""Mossmill: a 32x32 character and a 32x32 grass tile, one row each of an atlas. Drawn with Pillow 13.0.0.

Style: style.md. Two assets share this script so that one command replays the example: in a
game, write one drawing script per asset. Re-run from this folder; it writes meadow.png, its 8x preview and meadow-scene.png,
the character on a repeated ground, at 6x:
    python meadow.py
The atlas, its data file and its preview through the process's runner:
    python ../../processes/code-drawn/scripts/draw.py meadow.py palette.json meadow.png --preview meadow-preview.png --palette-only

Batch re-run, paths relative to examples/:
draw: palette=pixel-meadow/palette.json output=pixel-meadow/meadow.png preview=pixel-meadow/meadow-preview.png palette-only
"""
import json
import random
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw

SIZE = 32
LIGHT = (-1, -1)  # towards the light: the upper left
NEIGHBOURS = ((1, 0), (-1, 0), (0, 1), (0, -1))
VARIANTS = {"asset": ["keeper", "grass"]}

# Grass details, typed as small grids: the digit is the shade, one step away from the base (3).
CLUMPS = ((".22..", "22222", ".222."), ("222.", ".222", "..22"), (".22", "222", "22."))  # dark ground
TUFTS = (("4..4", "44.4", ".444", ".22."), (".4.", ".44", "44.", "22."), ("4.", "44", "22"),
         ("..4", "4.4", "444", ".22"))  # blades with their shadow
CELL = 8  # one clump and one tuft per cell of this side; SIZE is a multiple of it


def part(shape, box, **options):
    """The pixels of a shape at the final size: a "1" image is never anti-aliased."""
    mask = Image.new("1", (SIZE, SIZE))
    getattr(ImageDraw.Draw(mask), shape)(box, fill=1, **options)
    return {(x, y) for x in range(SIZE) for y in range(SIZE) if mask.getpixel((x, y))}


def rim(pixels, dx, dy):
    """The pixels whose neighbour (dx, dy) away is not one of them."""
    return {(x, y) for x, y in pixels if (x + dx, y + dy) not in pixels}


def paint(pen, pixels, colour):
    for xy in pixels:
        pen.point(xy, fill=colour)


def stamp(pen, grid, left, top, colours):
    """A detail typed as a small grid; "." leaves what is under it."""
    for y, row in enumerate(grid):
        for x, key in enumerate(row):
            if key != ".":
                pen.point((left + x, top + y), fill=colours[key])


def keeper(palette):
    image = Image.new("RGBA", (SIZE, SIZE))
    pen = ImageDraw.Draw(image)
    silhouette = set()

    def add(pixels, material, depth=2):
        """Base shade, a lit rim towards the light, a shaded band away from it."""
        paint(pen, pixels, palette[f"{material}-3"])
        paint(pen, rim(pixels, *LIGHT), palette[f"{material}-4"])
        paint(pen, rim(pixels, -LIGHT[0] * depth, -LIGHT[1] * depth), palette[f"{material}-2"])
        silhouette.update(pixels)

    def cast(over, under, material):
        """The shadow a part drops on what lies under it."""
        paint(pen, {(x, y) for x, y in under - over if (x, y - 1) in over},
              palette[f"{material}-2"])

    # Shapes, from back to front.
    for left in (11, 17):
        add(part("rectangle", (left, 23, left + 3, 28)), "trousers", 1)
        add(part("rounded_rectangle", (left - 1, 27, left + 4, 30), radius=1), "leather")
    for arm in ((7, 18, 10, 23), (21, 18, 24, 23)):
        add(part("rounded_rectangle", arm, radius=2), "tunic", 1)
    torso = part("rounded_rectangle", (10, 17, 21, 24), radius=1)
    add(torso, "tunic", 3)
    paint(pen, {(x, y) for x in (10, 21) for y in range(20, 24)}, palette["tunic-1"])
    for hand in ((7, 22, 10, 25), (21, 22, 24, 25)):
        add(part("ellipse", hand), "skin", 1)
    belt = part("rectangle", (11, 23, 20, 24))
    add(belt, "leather", 1)
    cast(belt, torso, "tunic")
    add(part("ellipse", (6, 1, 25, 18)), "hair", 3)
    face = part("ellipse", (9, 6, 22, 19))
    add(face, "skin", 2)
    fringe = part("polygon", [(8, 6), (12, 3), (20, 3), (24, 7), (23, 12), (21, 9), (18, 8),
                              (16, 10), (15, 8), (11, 9), (8, 13)])
    add(fringe, "hair", 1)
    cast(fringe, face, "skin")
    scarf = part("rounded_rectangle", (10, 18, 21, 20), radius=1)
    add(scarf, "scarf", 1)
    cast(scarf, torso, "tunic")
    add(part("polygon", [(17, 20), (20, 20), (19, 24), (17, 23)]), "scarf", 1)

    # Pixel passes: details typed by hand over the shapes.
    colours = {"k": palette["ink"], "w": palette["glint"], "c": palette["scarf-4"],
               "m": palette["skin-1"], "h": palette["hair-5"], "g": palette["leather-5"]}
    for left in (12, 18):
        stamp(pen, ("wk", "kk", "kk"), left, 12, colours)
    for left in (10, 20):
        stamp(pen, ("cc",), left, 15, colours)
    stamp(pen, ("mm",), 15, 16, colours)
    stamp(pen, ("...hh", ".hhh.", "hh..."), 10, 3, colours)
    stamp(pen, ("gg", "gg"), 15, 23, colours)

    # Outline on the side away from the light only.
    around = {(x + i, y + j) for x, y in silhouette for i, j in NEIGHBOURS} - silhouette
    paint(pen, {(x, y) for x, y in around
                if (x + LIGHT[0], y) in silhouette or (x, y + LIGHT[1]) in silhouette},
          palette["ink"])
    tidy(image, keep=ImageColor.getcolor(palette["glint"], "RGBA"))
    return image


def tidy(image, keep):
    """Removes the lone pixels the shapes left (no neighbour of their colour), but not the glints.

    A stray of the shading takes the colour most of its neighbours have; one of the outline, at
    the edge of the sprite, goes away.
    """
    pixels = image.load()
    for y in range(SIZE):
        for x in range(SIZE):
            colour = pixels[x, y]
            around = [pixels[i, j] for i in range(max(x - 1, 0), min(x + 2, SIZE))
                      for j in range(max(y - 1, 0), min(y + 2, SIZE)) if (i, j) != (x, y)]
            if not colour[3] or colour == keep or colour in around:
                continue
            sides = [pixels[x + i, y + j] for i, j in NEIGHBOURS
                     if 0 <= x + i < SIZE and 0 <= y + j < SIZE]
            opaque = [side for side in sides if side[3]]
            on_edge = len(opaque) < len(NEIGHBOURS) - 1
            pixels[x, y] = (0, 0, 0, 0) if on_edge else max(opaque, key=opaque.count)


def grass(palette):
    rng = random.Random(56)  # chosen by eye among many, on the 3x3 preview
    image = Image.new("RGBA", (SIZE, SIZE), palette["grass-3"])
    pen = ImageDraw.Draw(image)
    for details in (CLUMPS, TUFTS):  # the ground first, then the blades over it
        for top in range(0, SIZE, CELL):
            for left in range(0, SIZE, CELL):
                x, y = left + rng.randrange(CELL), top + rng.randrange(CELL)
                for dy, line in enumerate(rng.choice(details)):
                    for dx, key in enumerate(line):
                        if key != ".":  # % SIZE wraps what leaves a side onto the other
                            pen.point(((x + dx) % SIZE, (y + dy) % SIZE),
                                      fill=palette[f"grass-{key}"])
    # No lone pixel: one with no neighbour of its colour takes the colour on its left.
    pixels = image.load()
    for y in range(SIZE):
        for x in range(SIZE):
            if all(pixels[x, y] != pixels[(x + i) % SIZE, (y + j) % SIZE] for i, j in NEIGHBOURS):
                pixels[x, y] = pixels[(x - 1) % SIZE, y]
    return image


def draw(palette, asset):
    return {"keeper": keeper, "grass": grass}[asset](palette)


def enlarge(image, scale):
    return image.resize((image.width * scale, image.height * scale), Image.Resampling.NEAREST)


def main():
    folder = Path(__file__).resolve().parent
    palette = json.loads((folder / "palette.json").read_text(encoding="utf-8"))
    atlas = Image.new("RGBA", (SIZE, SIZE * len(VARIANTS["asset"])))
    for row, asset in enumerate(VARIANTS["asset"]):
        atlas.paste(draw(palette, asset), (0, row * SIZE))
    atlas.save(folder / "meadow.png", "PNG")
    enlarge(atlas, 8).save(folder / "meadow-preview.png", "PNG")
    scene = Image.new("RGBA", (SIZE * 5, SIZE * 3))
    for column in range(5):
        for row in range(3):
            scene.paste(grass(palette), (column * SIZE, row * SIZE))
    scene.alpha_composite(keeper(palette), (SIZE * 2, SIZE))
    enlarge(scene, 6).save(folder / "meadow-scene.png", "PNG")


if __name__ == "__main__":
    main()
