"""The courier walking in four directions, 16x24, 4 frames each. Drawn with Pillow 13.0.0.

One row per direction: down, left, right, up. Left is right mirrored.

Batch re-run, paths relative to examples/:
draw: palette=courier/palette.json output=courier/courier-walk.png palette-only
"""
from PIL import Image, ImageDraw

FRAMES = 4
FRAME_MS = 150
GROUNDED = True
VARIANTS = {"direction": ["down", "left", "right", "up"]}
SIZE = (16, 24)

# One character per pixel; "." stays transparent.
COLOURS = {
    "o": "ink",
    "r": "cap", "R": "cap_shade",
    "h": "hair", "H": "hair_shade",
    "s": "skin", "S": "skin_shade",
    "t": "tunic", "T": "tunic_shade",
    "p": "trousers", "P": "trousers_shade",
    "b": "leather", "d": "hair_shade", "g": "gold",
}

# The head and body, from row 1.
FRONT = (
    ".....oooooo.....",
    "...oorrrrrroo...",
    "..orrrrggrrrro..",
    "..oRRRRRRRRRRo..",
    "..ohhhhhhhhhho..",
    "..ohsssssssSho..",
    "..ohsosssSosho..",
    "..osSosssSoSSo..",
    "...osssssssSo...",
    "....oSSSSSSo....",
    "...oobttttToo...",
    "..otobttttToTo..",
    "..ototbtttToTo..",
    "..osottbttToSo..",
    "...oddddgdbbbo..",
    "...otttttTbbbo..",
    "...ottttTTToo...",
)
BACK = (
    ".....oooooo.....",
    "...oorrrrrroo...",
    "..orrrrrrrrrro..",
    "..oRRRRRRRRRRo..",
    "..ohhhhhhhhhHo..",
    "..ohhhhhhhhhHo..",
    "..ohhhhhhhhhHo..",
    "..ohhhhhhhhHHo..",
    "...ohhhhhHHHo...",
    "....oHHHHHHo....",
    "...oottttbToo...",
    "..ototttbtToTo..",
    "..ototbbbbboTo..",
    "..osobbbgbboSo..",
    "...odbbbbbbdo...",
    "...ottbbbbTTo...",
    "...ottttTTToo...",
)
SIDE = (
    ".....oooooo.....",
    "...oorrrrrro....",
    "...orrrrrrgro...",
    "...oRRRRRRRRRo..",
    "...ohhhhhhhoo...",
    "...ohhhhsssso...",
    "...ohhhSssoso...",
    "...ohhSsssosso..",
    "....oHssssssSo..",
    ".....oSSSSoo....",
    ".....obtttTo....",
    "....obbtttTo....",
    "...obbbtotTo....",
    "...obbbtotTo....",
    "...obbddsddo....",
    "....ottttTTo....",
    "....ottttTTo....",
)

# The legs, from row 18: standing, then the two steps.
FRONT_STAND = (
    "....oppooPPo....",
    "....oppooPPo....",
    "....obboobbo....",
    "....obboobbo....",
    "....oooooooo....",
)
FRONT_STEP = (
    "....oppooPPo....",
    "....oppooPPo....",
    "....oppoobbo....",
    "....obbooooo....",
    "....oooo........",
)
SIDE_STAND = (
    ".....oppPPo.....",
    ".....oppPPo.....",
    ".....obbbbo.....",
    ".....obbbbbo....",
    ".....ooooooo....",
)
SIDE_STEP = (
    ".....oppPPo.....",
    "....oPPooppo....",
    "...oPPo..oppo...",
    "...obbo..obbbo..",
    "...oooo..ooooo..",
)


def mirrored(rows):
    return tuple(row[::-1] for row in rows)


def swapped(rows):
    """The other leg in front: the near and far colours change places."""
    return tuple(row.translate(str.maketrans("pP", "Pp")) for row in rows)


def pose(direction, frame):
    """(body, legs) of a frame."""
    stepping = frame % 2
    if direction in ("down", "up"):
        body = FRONT if direction == "down" else BACK
        legs = FRONT_STAND if not stepping else FRONT_STEP if frame == 1 else mirrored(FRONT_STEP)
        return body, legs
    legs = SIDE_STAND if not stepping else SIDE_STEP if frame == 1 else swapped(SIDE_STEP)
    return SIDE, legs


def paint(pen, palette, rows, top):
    for y, row in enumerate(rows):
        for x, key in enumerate(row):
            if key != ".":
                pen.point((x, top + y), fill=palette[COLOURS[key]])


def draw(palette, direction, frame):
    image = Image.new("RGBA", SIZE)
    pen = ImageDraw.Draw(image)
    body, legs = pose(direction, frame)
    paint(pen, palette, legs, 18)
    paint(pen, palette, body, 1 + frame % 2)  # the body drops by one pixel on each step
    if direction == "left":
        image = image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return image
