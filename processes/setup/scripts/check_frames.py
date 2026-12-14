"""Checks every frame of an animation strip for the defects that show in motion.

Usage: python check_frames.py <strip.png> <strip.json> <palette.json> [--island-size N] [--json]

The data file gives frames, frameWidth, frameHeight and, for a sheet of variants, rows. The
defects, per frame (numbered from 0, positions within the frame), a pixel being opaque from
alpha 128:

  hole     a transparent region of 1 to 4 pixels enclosed by opaque ones
  island   an opaque group smaller than the island size (8) that does not touch the main body,
           the largest group
  palette  a colour that is not in the palette
  jump     the number of opaque pixels, or a side of the box around them, changes from the
           previous frame by more than the max jump (0.25) of the larger number or of the
           frame's width or height, and by more than 4 pixels; an empty frame counts, unless it
           is the last one

The holePixels, islandSize and maxJump keys of the data file change the values above, and
--island-size wins over islandSize. For effects, holePixels 0 reports no hole, an island size
of 1 no island and a maxJump of 1 no jump. Writes nothing.

Exit codes:
  0  no defect
  1  at least one defect: one line each, or with --json the list of them ([] when clean)
  2  usage error: bad arguments, invalid data or palette, or unreadable file
"""
import argparse
import json
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # the imports below would otherwise write __pycache__

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_asset
import contract as style  # also makes draw.py importable
from check_asset import UsageError
from draw import DrawError, label, load_palette, off_palette, plural

HOLE_PIXELS = 4  # largest transparent region that is a hole
ISLAND_SIZE = 8  # a detached group with fewer pixels is a defect
MAX_JUMP = 0.25  # largest change between frames, as a share
JUMP_PIXELS = 4  # a change of at most this many pixels is never a jump
# The keys of the frame data that change a limit: (default, whether a value is valid).
LIMITS = {
    "holePixels": (HOLE_PIXELS, lambda value: style.whole(value, 0)),
    "islandSize": (ISLAND_SIZE, lambda value: style.whole(value, 1)),
    "maxJump": (MAX_JUMP,
                lambda value: type(value) in (int, float) and math.isfinite(value) and value > 0),
}
SIDES = ((-1, 0), (1, 0), (0, -1), (0, 1))
AROUND = SIDES + ((-1, -1), (1, -1), (-1, 1), (1, 1))


def groups(cells, steps):
    """The connected groups of the positions, each starting with its first in reading order."""
    left = set(cells)
    for start in sorted(cells, key=lambda cell: (cell[1], cell[0])):
        if start not in left:
            continue
        left.remove(start)
        group = [start]
        for x, y in group:  # the group grows while it is read
            for dx, dy in steps:
                near = (x + dx, y + dy)
                if near in left:
                    left.remove(near)
                    group.append(near)
        yield group


def holes(opaque, width, height, size):
    clear = {(x, y) for y in range(height) for x in range(width)} - opaque.keys()
    for group in groups(clear, SIDES):
        if len(group) <= size and not any(
                x in (0, width - 1) or y in (0, height - 1) for x, y in group):
            yield group


def islands(opaque, size):
    found = list(groups(opaque, AROUND))
    main = max(found, key=len, default=None)
    return [group for group in found if group is not main and len(group) < size]


def jumps(before, after, size, max_jump):
    """(what changed, from, to) between the opaque pixels of two frames."""
    count, new_count = len(before), len(after)
    if abs(new_count - count) > max(max_jump * max(count, new_count), JUMP_PIXELS):
        yield "opaque size", f"{count}", f"{new_count} pixels"
    if not (before and after):
        return  # an empty frame has no box
    box, new_box = check_asset.opaque_box(before), check_asset.opaque_box(after)
    if any(abs(new - old) > max(max_jump * size[side % 2], JUMP_PIXELS)
           for side, (old, new) in enumerate(zip(box, new_box))):
        yield "bounding box", f"{box}", f"{new_box}"


def frame_defects(frames, limits, palette=None):
    """One dict (check, frame, x, y, message) per defect of RGBA frames of one size.

    limits holds the keys of LIMITS that change. The colours are checked only with a palette.
    """
    hole_pixels, island_size, max_jump = (limits.get(key, default)
                                          for key, (default, _) in LIMITS.items())
    found = []

    def report(check, frame, position, text):
        x, y = position
        found.append({"check": check, "frame": frame, "x": x, "y": y,
                      "message": f"frame {frame}: {text} at ({x}, {y})"})

    previous = None
    for i, frame in enumerate(frames):
        opaque = check_asset.opaque_pixels(frame)
        for group in holes(opaque, *frame.size, hole_pixels):
            report("hole", i, group[0], f"hole of {plural(len(group))}")
        for group in islands(opaque, island_size):
            report("island", i, group[0], f"detached island of {plural(len(group))}")
        if palette is not None:
            for rgb, (count, position) in off_palette(frame, palette).items():
                report("palette", i, position,
                       f"off-palette colour #{bytes(rgb).hex()}, {plural(count)}, first")
        # An empty last frame is an effect that disappears.
        if previous is not None and (opaque or i < len(frames) - 1):
            for what, old, new in jumps(previous, opaque, frame.size, max_jump):
                report("jump", i, check_asset.opaque_box(opaque or previous)[:2],
                       f"{what} jumps from {old} to {new} since frame {i - 1}, box")
        previous = opaque
    return found


def read_strip(image_path, data_path):
    """The data and the (variant or None, frames) of each row of the strip."""
    image = check_asset.read_asset(image_path).convert("RGBA")
    data = check_asset.read_json(data_path, "the frame data")

    def require(passed, problem):
        if not passed:
            raise UsageError(f"{data_path}: {problem}")

    require(isinstance(data, dict), "the frame data must be a JSON object")
    for key in ("frames", "frameWidth", "frameHeight"):
        require(style.whole(data.get(key), 1), f"{key} must be a whole number of at least 1")
    for key, (_, valid) in LIMITS.items():
        require(key not in data or valid(data[key]), f"{key} is not a valid value")
    count, width, height = data["frames"], data["frameWidth"], data["frameHeight"]
    rows = data.get("rows", [{"y": 0}])
    require(isinstance(rows, list) and rows and all(
        isinstance(row, dict) and style.whole(row.get("y"), 0)
        and isinstance(row.get("variant", {}), dict) for row in rows),
        "rows must be a list of objects with a y and a variant")
    bottom = max(row["y"] for row in rows) + height
    require(image.size == (count * width, bottom),
            f"the frames need an image of {count * width}x{bottom}, "
            f"{image_path.name} is {image.width}x{image.height}")
    return data, [(row.get("variant"),
                   [image.crop((i * width, row["y"], (i + 1) * width, row["y"] + height))
                    for i in range(count)]) for row in rows]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("strip", type=Path)
    parser.add_argument("data", type=Path)
    parser.add_argument("palette", type=Path)
    parser.add_argument("--island-size", type=int, help="detached groups smaller than this (8)")
    parser.add_argument("--json", action="store_true", help="print the defects as JSON")
    arguments = parser.parse_args(argv)
    if arguments.island_size is not None and not LIMITS["islandSize"][1](arguments.island_size):
        parser.error("--island-size must be 1 or more")
    try:
        palette = load_palette(arguments.palette)
        data, rows = read_strip(arguments.strip, arguments.data)
    except (UsageError, DrawError) as error:
        print(error, file=sys.stderr)
        return 2
    if arguments.island_size is not None:
        data["islandSize"] = arguments.island_size
    found = []
    for variant, frames in rows:
        for defect in frame_defects(frames, data, palette):
            if variant:
                defect.update(variant=variant, message=f"{label(variant)}: {defect['message']}")
            found.append(defect)
    if arguments.json:
        print(json.dumps(found, indent=2))
    else:
        for defect in found:
            print(defect["message"])
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
