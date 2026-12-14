"""The parts of a courier seen from the right side, drawn without outline for rig.py. Drawn with
Pillow 13.0.0.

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
    ((5, 12), (".rr..",  # near shin and boot
               "rrrr.",
               "rrrr.",
               "rrrr.",
               "bbbb.",
               "bbbb.",
               "bbbbb",
               "BBBBB")),
    ((12, 12), (".RR.",  # far thigh
                "RRRR",
                "RRRR",
                "RRRR",
                "RRRR",
                "RRRR",
                "RRRR",
                ".RR.")),
    ((17, 12), (".RR..",  # far shin and boot
                "RRRR.",
                "RRRR.",
                "RRRR.",
                "BBBB.",
                "BBBB.",
                "BBBBB",
                "BBBBB")),
)


def draw(palette):
    image = Image.new("RGBA", (40, 20))
    for (left, top), rows in PARTS:
        for y, row in enumerate(rows):
            for x, key in enumerate(row):
                if key != ".":
                    image.putpixel((left + x, top + y), (*bytes.fromhex(palette[COLOURS[key]][1:]), 255))
    return image
