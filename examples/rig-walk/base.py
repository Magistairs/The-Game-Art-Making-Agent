"""The parts of a courier seen from the right side, drawn without outline for rig.py. Drawn with
Pillow 13.0.0.

draw: palette=rig-walk/palette.json output=rig-walk/base.png palette-only

Re-run from this folder:
    python ../../processes/code-drawn/scripts/draw.py base.py palette.json base.png --palette-only
"""
from PIL import Image

# "." stays transparent; a capital letter is the shade.
COLOURS = {"c": "cap", "C": "cap_shade", "s": "skin", "S": "skin_shade", "i": "ink",
           "t": "tunic", "T": "tunic_shade", "y": "belt", "r": "trousers", "R": "trousers_shade",
           "b": "boot", "B": "boot_shade"}

# The rectangles of rig.json: (x, y) of each part on the sheet, then its rows.
PARTS = (
    ((0, 0), ("..cccc...",  # head
              ".cccccc..",
              "CccccccC.",
              "CCCCCCCcc",
              ".Ssssiss.",
              ".Ssssssss",
              ".SSssss..",
              "...SSS...")),
    ((10, 0), ("..tttt..",  # torso
               ".tttttt.",
               "Tttttttt",
               "Tttttttt",
               "Tttttttt",
               "TTtttttt",
               "TTtttttt",
               "Tttttttt",
               "yyyyyyyy",
               "TTtttttt",
               ".TTtttt.")),
    ((19, 0), (".tt.",  # near upper arm: shade down both sides, to read against the torso
               "TttT",
               "TttT",
               "TttT",
               "TttT",
               ".TT.")),
    ((24, 0), (".tt.",  # near forearm and hand
               "TttT",
               "TttT",
               "TttT",
               ".ss.",
               "Ssss",
               ".SS.")),
    ((29, 0), (".TT.",  # far upper arm
               "TTTT",
               "TTTT",
               "TTTT",
               "TTTT",
               ".TT.")),
    ((34, 0), (".TT.",  # far forearm and hand
               "TTTT",
               "TTTT",
               "TTTT",
               ".SS.",
               "SSSS",
               ".SS.")),
    ((0, 12), (".rr.",  # near thigh
               "rrrr",
               "rrrr",
               "rrrr",
               "rrrr",
               "rrrr",
               "rrrr",
               ".rr.")),
    ((5, 12), (".rr.",  # near shin, down to the top of the boot
               "rrrr",
               "rrrr",
               "rrrr",
               "bbbb",
               "bbbb")),
    ((12, 12), (".RR.",  # far thigh
                "RRRR",
                "RRRR",
                "RRRR",
                "RRRR",
                "RRRR",
                "RRRR",
                ".RR.")),
    ((17, 12), (".RR.",  # far shin
                "RRRR",
                "RRRR",
                "RRRR",
                "BBBB",
                "BBBB")),
)

# The feet are drawn, not rotated: one drawing per pose, each with its ankle (4 pixels wide, on
# top) at the top left. The near foot is at y 20, the far one at y 27; same x for both.
FEET = (
    (0, ("bbbb...",  # flat on the ground
         "bbbbbb.",
         "OOOOOOO")),
    (8, ("bbbb.",  # heel up, the toe pushing off
         ".bbbb",
         "..bbO",
         "...OO")),
    (14, ("bbbb..",  # swinging, the toe dropping
          ".bbbbb",
          "..OOOO")),
    (21, ("bbbb.",  # heel first, the toe up
          "bbbbb",
          "OOOO.")),
)
FOOT_SHADES = ((20, {"b": "b", "O": "B"}), (27, {"b": "B", "O": "B"}))


def draw(palette):
    image = Image.new("RGBA", (40, 32))

    def paint(left, top, rows, shades=None):
        for y, row in enumerate(rows):
            for x, key in enumerate(row):
                if key != ".":
                    colour = palette[COLOURS[shades[key] if shades else key]]
                    image.putpixel((left + x, top + y), (*bytes.fromhex(colour[1:]), 255))

    for (left, top), rows in PARTS:
        paint(left, top, rows)
    for top, shades in FOOT_SHADES:
        for left, rows in FEET:
            paint(left, top, rows, shades)
    return image
