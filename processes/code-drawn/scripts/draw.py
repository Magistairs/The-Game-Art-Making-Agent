"""Runs a drawing script with a palette and writes its image as a PNG.

Usage: python draw.py <drawing-script.py> <palette.json> <output.png> [--preview <file.png|gif>]
                      [--scale N] [--ground "#rrggbb"] [--palette-only]
       python draw.py --version

The drawing script defines draw(palette), which returns a PIL image. The palette file is a
JSON object of colour names to "#rrggbb" or "#rrggbbaa" strings. --preview also writes the
image enlarged N times (8 by default) with nearest-neighbour, so that every pixel shows.
--palette-only, for pixel art, writes nothing unless every pixel that is not fully transparent
has a palette colour: the RGB of a "#rrggbb" entry, or the RGBA of a "#rrggbbaa" one.
--version prints the Python and Pillow versions; it fails when Pillow is missing.

A script that defines FRAMES (2 or more) is an animation: it defines draw(palette, frame), with
frame from 0. The output is the strip of the frames side by side, with <output>.json next to it:
image, frames, frameWidth, frameHeight, frameMs (the script's FRAME_MS, 100 when absent).
--preview <file.gif> writes a looping GIF on the --ground colour; a .png preview shows the strip.
Nothing is written unless every frame has the size of frame 0, no frame but the last one is
fully transparent and, when the script sets GROUNDED = True, the lowest row holding a fully
opaque pixel (alpha 255) is the same in every frame.

Exit codes:
  0  image written
  1  unhandled error inside the drawing script (with traceback), or a frame check or
     --palette-only failed (listed on stdout)
  2  bad arguments, bad palette, missing colour, missing draw(), bad FRAMES or FRAME_MS, or
     non-Image return
"""
import argparse
import json
import platform
import re
import runpy
import sys
from pathlib import Path

import PIL
from PIL import Image

HEX_COLOUR = re.compile(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{8})")
FRAME_MS = 100
OPAQUE = 255  # alpha from which a pixel counts for the lowest row of a GROUNDED animation


class DrawError(Exception):
    """Expected input or contract error, reported as one line with exit code 2."""


class MissingColourError(KeyError):
    """Raised when a drawing script reads a colour name absent from the palette."""

    def __init__(self, colour, palette_path):
        super().__init__(colour)
        self.colour = colour
        self.palette_path = palette_path


class Palette(dict):
    def __init__(self, colours, path):
        super().__init__(colours)
        self._path = path

    def __missing__(self, key):
        raise MissingColourError(key, self._path)


def load_palette(palette):
    path = Path(palette)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        reason = error.strerror or str(error)
        raise DrawError(f"{palette}: cannot read palette file ({reason})") from None
    except UnicodeDecodeError as error:
        raise DrawError(f"{palette}: palette file is not UTF-8 ({error.reason})") from None
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise DrawError(
            f"{palette}: invalid JSON ({error.msg}, line {error.lineno} column {error.colno})"
        ) from None
    if not isinstance(data, dict):
        raise DrawError(f"{palette}: expected a JSON object of colour names to hex strings")
    for name, value in data.items():
        if not isinstance(value, str) or not HEX_COLOUR.fullmatch(value):
            raise DrawError(
                f"{palette}: colour {name!r} must be a \"#rrggbb\" or \"#rrggbbaa\" string, got {value!r}"
            )
    return Palette(data, palette)


def off_palette(image, colours):
    """Returns {rgb: [pixel count, first position]} of the pixels that are not in the palette."""
    allowed_rgb, allowed_rgba = set(), set()
    for value in colours.values():
        channels = tuple(bytes.fromhex(value[1:]))
        (allowed_rgb if len(channels) == 3 else allowed_rgba).add(channels)
    rgba = image.convert("RGBA")
    pixels = rgba.load()
    found = {}
    for y in range(rgba.height):
        for x in range(rgba.width):
            pixel = pixels[x, y]
            if pixel[3] and pixel[:3] not in allowed_rgb and pixel not in allowed_rgba:
                found.setdefault(pixel[:3], [0, (x, y)])[0] += 1
    return found


def plural(count):
    return f"{count} pixel" if count == 1 else f"{count} pixels"


def report_off_palette(found):
    # Most pixels first; sorted() keeps the reading order between equal counts.
    for rgb, (count, (x, y)) in sorted(found.items(), key=lambda item: -item[1][0])[:5]:
        print(f"#{bytes(rgb).hex()}: {plural(count)}, e.g. at ({x}, {y})")
    total = sum(count for count, _ in found.values())
    print(f"{total} off-palette {'pixel' if total == 1 else 'pixels'}, nothing written")


def call_draw(script, draw, signature, *arguments):
    try:
        image = draw(*arguments)
    except MissingColourError as error:
        raise DrawError(f"{error.palette_path}: missing colour {error.colour!r}") from None
    if not isinstance(image, Image.Image):
        raise DrawError(
            f"{script}: {signature} must return a PIL.Image.Image, got {type(image).__name__}"
        )
    return image


def whole_number(script, name, value, minimum):
    if type(value) is not int or value < minimum:
        raise DrawError(f"{script}: {name} must be a whole number of at least {minimum}, got {value!r}")
    return value


def lowest_opaque_row(frame):
    """The y of the lowest row holding an opaque pixel, None without one."""
    box = frame.getchannel("A").point(lambda a: 255 if a >= OPAQUE else 0).getbbox()
    return box[3] - 1 if box else None


def check_frames(frames, grounded):
    """(name, passed, detail) for each check on the RGBA frames of an animation."""
    width, height = frames[0].size
    sizes = [f"{i} is {frame.width}x{frame.height}" for i, frame in enumerate(frames)
             if frame.size != (width, height)]
    # The last frame may be empty: an effect that disappears.
    empty = [i for i, frame in enumerate(frames[:-1]) if not frame.getchannel("A").getbbox()]
    results = [
        ("size", not sizes, f"frame 0 is {width}x{height}" + "".join(f", frame {s}" for s in sizes)),
        ("visible", not empty,
         f"fully transparent frames {empty}" if empty else "no empty frame before the last one"),
    ]
    if grounded:
        rows = [lowest_opaque_row(frame) for frame in frames]
        results.append(("grounded", None not in rows and len(set(rows)) == 1,
                        f"lowest opaque row of each frame {rows}"))
    return results


def render(script, palette):
    """(image, frames, frame_ms, checks) of the drawing script with the palette file.

    An animation gives its strip, its frames and the (name, passed, detail) of each frame check;
    the strip is None when a check fails. A still image has no frames and no checks.
    Raises DrawError.
    """
    colours = load_palette(palette)
    namespace = runpy.run_path(str(script))
    draw = namespace.get("draw")
    if not callable(draw):
        raise DrawError(f"{script}: no draw(palette) function defined")
    if "FRAMES" not in namespace:
        return call_draw(script, draw, "draw(palette)", colours), None, None, []
    frame_ms = whole_number(script, "FRAME_MS", namespace.get("FRAME_MS", FRAME_MS), 1)
    count = whole_number(script, "FRAMES", namespace["FRAMES"], 2)
    frames = [call_draw(script, draw, "draw(palette, frame)", colours, i).convert("RGBA")
              for i in range(count)]
    checks = check_frames(frames, namespace.get("GROUNDED") is True)
    strip = None
    if all(passed for _, passed, _ in checks):
        width, height = frames[0].size
        strip = Image.new("RGBA", (width * count, height))
        for i, frame in enumerate(frames):
            strip.paste(frame, (i * width, 0))
    return strip, frames, frame_ms, checks


def frame_data(output_path, frames, frame_ms):
    """The text of the .json file written next to an animation's strip.

    The other keys of an existing strip data file, such as asset_data.py's, are kept.
    """
    try:
        old = json.loads(output_path.with_suffix(".json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        old = {}
    data = dict(old) if isinstance(old, dict) and "frames" in old else {}
    data.update(image=output_path.name, frames=len(frames), frameWidth=frames[0].width,
                frameHeight=frames[0].height, frameMs=frame_ms)
    return json.dumps(data, indent=2) + "\n"


def enlarge(image, scale):
    return image.resize((image.width * scale, image.height * scale), Image.Resampling.NEAREST)


def write_gif(frames, path, scale, ground, frame_ms):
    shown = []
    for frame in frames:
        canvas = Image.new("RGBA", frame.size, ground)
        canvas.alpha_composite(frame)
        shown.append(enlarge(canvas, scale).convert("RGB"))
    shown[0].save(path, "GIF", save_all=True, append_images=shown[1:], duration=frame_ms, loop=0)


def main(script, palette, output, preview=None, scale=8, palette_only=False, ground=None):
    image, frames, frame_ms, checks = render(script, palette)
    gif = frames is not None and preview is not None and Path(preview).suffix.lower() == ".gif"
    if gif and ground is None:
        raise DrawError('--ground "#rrggbb" is required with a GIF preview')
    for name, passed, detail in checks:
        print("{} {}: {}".format("ok  " if passed else "FAIL", name, detail))
    if image is None:
        sys.exit(1)
    if palette_only:
        found = off_palette(image, load_palette(palette))
        if found:
            report_off_palette(found)
            sys.exit(1)
    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(output_path, "PNG")
    if frames is not None:
        # "\n" on every system, so that the same script gives the same bytes.
        output_path.with_suffix(".json").write_text(
            frame_data(output_path, frames, frame_ms), encoding="utf-8", newline="\n")
    if preview:
        preview_path = Path(preview)
        preview_path.parent.mkdir(parents=True, exist_ok=True)
        if gif:
            write_gif(frames, preview_path, scale, ground, frame_ms)
        else:
            enlarge(image, scale).save(preview_path, "PNG")
    checked = ", palette check passed" if palette_only else ""
    print(f"{output_path.name} written ({image.width}x{image.height}){checked}")


def positive(text):
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("the scale must be 1 or more")
    return value


def ground_colour(text):
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", text):
        raise argparse.ArgumentTypeError('the ground colour must be "#rrggbb"')
    return text


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--version", action="version",
                        version="Python {} Pillow {}".format(platform.python_version(), PIL.__version__))
    parser.add_argument("script")
    parser.add_argument("palette")
    parser.add_argument("output")
    parser.add_argument("--preview", help="also write the image enlarged with nearest-neighbour; "
                                          "a .gif file animates the frames of an animation")
    parser.add_argument("--scale", type=positive, default=8, help="enlargement of the preview (8)")
    parser.add_argument("--ground", type=ground_colour,
                        help='background of a GIF preview, "#rrggbb"')
    parser.add_argument("--palette-only", action="store_true",
                        help="write nothing if a pixel is not a palette colour (pixel art)")
    arguments = parser.parse_args()
    try:
        main(arguments.script, arguments.palette, arguments.output, arguments.preview, arguments.scale,
             arguments.palette_only, arguments.ground)
    except DrawError as error:
        print(error, file=sys.stderr)
        sys.exit(2)
