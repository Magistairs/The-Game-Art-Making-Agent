"""Cuts a sprite sheet into aligned frames and previews, and checks them for free.

Usage: python sheet.py <sheet> <output folder> --frames N --height H --ground "#rrggbb" [--walk]

The sheet holds the frames in one row, on a transparent or a flat magenta background. The
folder gets <name>-frame1.png..., <name>-strip.png (the frames at the sheet's scale),
<name>-strip.json (the data to play the strip) and, on the ground colour with a character H
pixels high, <name>-x1.gif, <name>-x1.png, <name>-x2.gif and <name>-x2.png. The files of an earlier run for <name> are removed first. --walk (4 frames)
also checks the rhythm of the feet. The exit code is 1 when a check fails; when the frame count
is wrong, nothing is written.
"""
import argparse
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageColor, ImageFilter, ImageStat

KEYED = 200  # min(red, blue) - green from which a pixel is magenta background
EDGE = 5  # size of the filter that finds the anti-aliased pixels around the background
SPILL = 11  # same, for the pixels whose colour alone is tinted by the key
SOLID = 32  # alpha above which a pixel counts as part of a frame
HEIGHT_LIMIT = 0.08  # (tallest - shortest) / tallest
COLOUR_LIMIT = 25  # RGB distance between the mean colour of a third and that of frame 1
FEET = 0.1  # height of the band measured for the foot spread, as a part of the frame
FRAME_MS = 150


def cut_out(image):
    """The sheet as RGBA: its own alpha if it has transparency, else keyed from magenta."""
    image = image.convert("RGBA")
    if image.getchannel("A").getextrema()[0] < 255:
        return image
    red, green, blue, _ = image.split()
    magenta = ImageChops.subtract(ImageChops.darker(red, blue), green)
    background = magenta.point(lambda m: 255 if m >= KEYED else 0)
    edge = background.filter(ImageFilter.MaxFilter(EDGE))
    spill = background.filter(ImageFilter.MaxFilter(SPILL))
    pixels, keys, edges, spills = image.load(), magenta.load(), edge.load(), spill.load()
    for y in range(image.height):
        for x in range(image.width):
            m = keys[x, y]
            if not m or not spills[x, y]:
                continue
            r, g, b, _ = pixels[x, y]
            if edges[x, y] and m < KEYED:
                # The pixel is a mix of its own colour and the key: take the key back out.
                alpha = 255 - m
                pixels[x, y] = (round((r - m) * 255 / alpha), round(g * 255 / alpha),
                                round((b - m) * 255 / alpha), alpha)
            else:
                # JPEG carries the key's colour further in: remove the tint, keep it opaque.
                pixels[x, y] = (r - m, g, b - m, 255)
    image.paste((0, 0, 0, 0), mask=background)
    return image


def solid(image):
    return image.getchannel("A").point(lambda a: 255 if a > SOLID else 0)


def split(image):
    """One cropped image per run of non-empty columns, from left to right."""
    mask = solid(image)
    filled = [mask.crop((x, 0, x + 1, mask.height)).getbbox() is not None for x in range(mask.width)]
    frames = []
    start = None
    for x, used in enumerate(filled + [False]):
        if used and start is None:
            start = x
        elif not used and start is not None:
            top, bottom = mask.crop((start, 0, x, mask.height)).getbbox()[1::2]
            frames.append(image.crop((start, top, x, bottom)))
            start = None
    return frames


def align(frames):
    """The frames on canvases of one size: feet at the bottom, upper bodies at the same x.

    The anchor is the centre of mass of the top third (the head), which the legs and what the
    character holds lower down do not move.
    """
    anchors = []
    for frame in frames:
        mask = solid(frame)
        top = mask.crop((0, 0, frame.width, max(1, frame.height // 3)))
        if not top.getbbox():
            top = mask
        columns = [ImageStat.Stat(top.crop((x, 0, x + 1, top.height))).sum[0] for x in range(top.width)]
        # Half up, not round(): its half to even would shift some frames by one pixel.
        anchors.append(int(sum(x * n for x, n in enumerate(columns)) / sum(columns) + 0.5))
    left = max(anchors)
    width = left + max(frame.width - anchor for frame, anchor in zip(frames, anchors))
    height = max(frame.height for frame in frames)
    canvases = []
    for frame, anchor in zip(frames, anchors):
        canvas = Image.new("RGBA", (width, height))
        canvas.paste(frame, (left - anchor, height - frame.height))
        canvases.append(canvas)
    return canvases


def third_colours(frame):
    """The mean colour of the top, middle and bottom thirds of a frame, None for an empty one."""
    mask = solid(frame)
    colours = []
    for i in range(3):
        box = (0, frame.height * i // 3, frame.width, frame.height * (i + 1) // 3)
        stat = ImageStat.Stat(frame.crop(box).convert("RGB"), mask.crop(box))
        colours.append(stat.mean if stat.count[0] else None)
    return colours


def foot_spread(frame):
    band = solid(frame).crop((0, frame.height - max(1, round(frame.height * FEET)), frame.width, frame.height))
    left, _, right, _ = band.getbbox()
    return right - left


def check(frames, walk):
    """(name, passed, detail) for each check on the cropped frames."""
    heights = [frame.height for frame in frames]
    spread = (max(heights) - min(heights)) / max(heights)
    results = [("height", spread <= HEIGHT_LIMIT,
                "spread {:.1%} (limit {:.0%}), heights {}".format(spread, HEIGHT_LIMIT, heights))]
    first = third_colours(frames[0])
    drifts = []
    for frame in frames[1:]:
        drifts.append([
            0 if a is None and b is None else
            255 if a is None or b is None else
            round(sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5)
            for a, b in zip(first, third_colours(frame))])
    worst = max((max(drift) for drift in drifts), default=0)
    results.append(("colour", worst <= COLOUR_LIMIT,
                    "drift {} (limit {}), top/middle/bottom of frames 2 on: {}".format(
                        worst, COLOUR_LIMIT, drifts)))
    if walk:
        widths = [foot_spread(frame) for frame in frames]
        results.append(("feet", min(widths[0::2]) > max(widths[1::2]),
                        "frames 1 and 3 must be wider than 2 and 4, widths {}".format(widths)))
    return results


def strip(frames):
    image = Image.new(frames[0].mode, (frames[0].width * len(frames), frames[0].height))
    for i, frame in enumerate(frames):
        image.paste(frame, (i * frames[0].width, 0))
    return image


def remove_earlier(folder, name):
    """Deletes the files an earlier run wrote for this sheet, and no other."""
    own = re.compile(re.escape(name) + r"-(frame[0-9]+\.png|strip\.(png|json)|x[12]\.(png|gif))")
    if folder.is_dir():
        for path in folder.iterdir():
            if own.fullmatch(path.name):
                path.unlink()


def write(canvases, folder, name, height, ground):
    folder.mkdir(parents=True, exist_ok=True)
    for i, canvas in enumerate(canvases, 1):
        canvas.save(folder / "{}-frame{}.png".format(name, i))
    strip(canvases).save(folder / "{}-strip.png".format(name))
    data = {"image": "{}-strip.png".format(name), "frames": len(canvases),
            "frameWidth": canvases[0].width, "frameHeight": canvases[0].height, "frameMs": FRAME_MS}
    # "\n" on every system, so that the same sheet gives the same bytes.
    (folder / "{}-strip.json".format(name)).write_text(
        json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")
    for zoom in (1, 2):
        ratio = height * zoom / canvases[0].height
        size = (max(1, round(canvases[0].width * ratio)), height * zoom)
        shown = []
        for canvas in canvases:
            frame = Image.new("RGBA", size, ground)
            frame.alpha_composite(canvas.resize(size, Image.Resampling.LANCZOS))
            shown.append(frame.convert("RGB"))
        strip(shown).save(folder / "{}-x{}.png".format(name, zoom))
        shown[0].save(folder / "{}-x{}.gif".format(name, zoom), save_all=True,
                      append_images=shown[1:], duration=FRAME_MS, loop=0)


def main(sheet, folder, count, height, ground, walk=False):
    with Image.open(sheet) as image:
        frames = split(cut_out(image))
    folder, name = Path(folder), Path(sheet).stem
    remove_earlier(folder, name)
    if len(frames) != count:
        print("FAIL frames: found {}, asked {}".format(len(frames), count))
        return 1
    for i, frame in enumerate(frames, 1):
        if not solid(frame).getbbox():
            print("FAIL frames: frame {} has no solid pixel".format(i))
            return 1
    print("ok   frames: {}".format(count))
    write(align(frames), folder, name, height, ground)
    results = check(frames, walk)
    for title, passed, detail in results:
        print("{} {}: {}".format("ok  " if passed else "FAIL", title, detail))
    return 0 if all(passed for _, passed, _ in results) else 1


def positive(text):
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return value


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("sheet")
    parser.add_argument("folder")
    parser.add_argument("--frames", type=positive, required=True, help="number of frames asked")
    parser.add_argument("--height", type=positive, required=True,
                        help="height of the character in the game, in pixels")
    parser.add_argument("--ground", type=ImageColor.getrgb, required=True,
                        help="ground colour of the previews, #rrggbb")
    parser.add_argument("--walk", action="store_true", help="check the foot rhythm of a 4-frame walk")
    arguments = parser.parse_args()
    if arguments.walk and arguments.frames != 4:
        parser.error("--walk needs --frames 4")
    sys.exit(main(arguments.sheet, arguments.folder, arguments.frames, arguments.height,
                  arguments.ground, arguments.walk))
