"""Lays out an animation strip as a motion review sheet (processes/code-drawn/motion-checklist.md).

Usage: python motion_sheet.py <strip.png> <strip.json> <out.png> [--ground "#rrggbb"] [--track x,y]

One column per frame, and from top to bottom: the frames at 1x, their silhouettes at 1x, the
frames enlarged, their silhouettes enlarged, then the onion skin (all frames over each other,
faded), enlarged. A sheet of variants gives one such block per row. --track takes a pixel of the
frame: the onion skin gets the path of its nearest opaque pixel across the frames (the first
point cyan, the path magenta). It judges nothing.

Exit codes:
  0  sheet written
  2  usage error: bad arguments, unreadable file, invalid strip data, or output that cannot be
     written
"""
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # the imports below would otherwise write __pycache__

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import asset_data
import check_asset
from check_asset import UsageError, style
from contact_sheet import GAP, hex_colour, ink

GROUND = (128, 128, 128)  # without --ground
# The enlargement brings the frame's longer side close to ZOOMED pixels, within these limits.
ZOOMED, MIN_ZOOM, MAX_ZOOM = 256, 2, 8
ONION_OPACITY = 0.35
TRACK = (255, 0, 255)
TRACK_START = (0, 255, 255)


def read_frames(image_path, data_path):
    """The rows of frames of a strip or a sheet of variants, and its frame duration in ms."""
    image = check_asset.read_asset(image_path).convert("RGBA")
    data = check_asset.read_json(data_path, "the strip data")
    if not isinstance(data, dict):
        raise UsageError(f"{data_path}: the strip data must be a JSON object")
    for key in ("frames", "frameWidth", "frameHeight", "frameMs"):
        if not style.whole(data.get(key), 1):
            raise UsageError(f"{data_path}: {key} must be a whole number, 1 or more")
    count, width, height = data["frames"], data["frameWidth"], data["frameHeight"]
    rows = data.get("rows", [{"y": 0}])
    if not (count * width <= image.width and isinstance(rows, list) and rows and all(
            isinstance(row, dict) and style.whole(row.get("y"), 0)
            and row["y"] + height <= image.height for row in rows)):
        raise UsageError(f"{data_path}: the frames do not fit in {image.width}x{image.height}")
    return [[image.crop((i * width, row["y"], (i + 1) * width, row["y"] + height))
             for i in range(count)] for row in rows], data["frameMs"]


def read_point(text):
    match = re.fullmatch("([0-9]{1,5}),([0-9]{1,5})", text)
    if not match:
        raise UsageError(f"--track {text!a}: expected x,y, such as 8,2")
    return int(match[1]), int(match[2])


def nearest(frame, point):
    """The opaque pixel of the frame nearest to the point, or None. Ties go to the top left."""
    x, y = point
    return min(check_asset.opaque_pixels(frame),
               key=lambda p: ((p[0] - x) ** 2 + (p[1] - y) ** 2, p[1], p[0]), default=None)


def silhouette(frame, colour):
    shape = Image.new("RGBA", frame.size)
    shape.paste(colour, mask=frame.getchannel("A").point(
        lambda alpha: 255 if alpha >= check_asset.OPAQUE_ALPHA else 0))
    return shape


def onion_skin(frames):
    skin = Image.new("RGBA", frames[0].size)
    for frame in frames:
        faded = frame.copy()
        faded.putalpha(frame.getchannel("A").point(lambda alpha: round(alpha * ONION_OPACITY)))
        skin.alpha_composite(faded)
    return skin


def draw_track(pen, frames, point, left, top, zoom):
    """The path on the enlarged onion skin whose top left corner is (left, top)."""
    path = [(left + x * zoom + zoom // 2, top + y * zoom + zoom // 2)
            for x, y in filter(None, (nearest(frame, point) for frame in frames))]
    if not path:
        return
    pen.line(path, fill=TRACK, width=max(1, zoom // 4))
    radius = max(1, zoom // 3)
    for index, (x, y) in reversed(list(enumerate(path))):  # the first point on top
        pen.ellipse((x - radius, y - radius, x + radius, y + radius),
                    fill=TRACK if index else TRACK_START)


def lay_out(rows, ground, track=None):
    """The review sheet and its zoom."""
    width, height = rows[0][0].size
    zoom = max(MIN_ZOOM, min(MAX_ZOOM, ZOOMED // max(width, height)))
    pitch = width * zoom + GAP  # the same columns on every line, so that a frame is one column
    block = 2 * (height + GAP) + 3 * (height * zoom + GAP)
    sheet = Image.new("RGB", (GAP + len(rows[0]) * pitch, GAP + len(rows) * block), ground)
    pen = ImageDraw.Draw(sheet)
    y = GAP
    for frames in rows:
        shapes = [silhouette(frame, ink(ground)) for frame in frames]
        for images, scale in ((frames, 1), (shapes, 1), (frames, zoom), (shapes, zoom),
                              ([onion_skin(frames)], zoom)):
            for column, image in enumerate(images):
                shown = image.resize((width * scale, height * scale), Image.Resampling.NEAREST)
                sheet.paste(shown, (GAP + column * pitch, y), shown)
            y += height * scale + GAP
        if track is not None:
            draw_track(pen, frames, track, GAP, y - height * zoom - GAP, zoom)
    return sheet, zoom


def main(argv=None):
    parser = asset_data.Parser(description=__doc__.splitlines()[0])
    parser.add_argument("strip", type=Path)
    parser.add_argument("data", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--ground", type=hex_colour, default=GROUND,
                        help="the game's ground colour, #rrggbb")
    parser.add_argument("--track", help="a pixel x,y of the frame whose path is drawn")
    arguments = parser.parse_args(argv)
    try:
        track = None if arguments.track is None else read_point(arguments.track)
        rows, frame_ms = read_frames(arguments.strip, arguments.data)
        width, height = rows[0][0].size
        if track and not (track[0] < width and track[1] < height):
            raise UsageError(f"--track {arguments.track}: outside the {width}x{height} frame")
        sheet, zoom = lay_out(rows, arguments.ground, track)
        try:
            arguments.output.parent.mkdir(parents=True, exist_ok=True)
            sheet.save(arguments.output, "PNG")
        except OSError as error:
            raise UsageError(
                f"{arguments.output}: cannot write ({error.strerror or error})") from None
    except UsageError as error:
        print(style.shown(str(error)), file=sys.stderr)
        return 2
    print(f"{len(rows[0])} frames of {width}x{height}, {frame_ms} ms each, zoom {zoom}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
