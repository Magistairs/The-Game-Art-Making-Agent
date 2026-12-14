"""Builds and checks the shades of a material in a palette file.

Usage: python ramp.py make <name> --from "#rrggbb" --steps N --light MIN MAX --hue-shift DEGREES
                      [--write <palette.json>]
       python ramp.py check <palette.json> --min-contrast RATIO

make prints a JSON object of N colours, <name>-1 (darkest) to <name>-N (lightest): their HLS
lightness is evenly spread from MIN to MAX (0 to 1), their hue turns by DEGREES from the
darkest to the lightest, centred on the base colour, and they keep its saturation. A hue
turning towards a darker one can outweigh the HLS lightness: when the WCAG relative luminance
of the shades does not rise, that is an error. --write also adds them to the palette file; a
name it already has is an error.

check finds the sets of names <name>-<number> and prints one line per set. The WCAG relative
luminance must rise with the number, and the WCAG contrast ratio of two neighbours must be
RATIO or more (the alpha of a colour is ignored).

Exit codes:
  0  done, every set passes
  1  check: a set fails
  2  bad arguments or bad palette
"""
import argparse
import colorsys
import json
import math
import re
import shutil
import sys
import tempfile
from itertools import pairwise
from pathlib import Path

BASE_COLOUR = re.compile(r"#[0-9a-fA-F]{6}")
HEX_COLOUR = re.compile(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{8})")
SHADE_NAME = re.compile(r"(.+)-([0-9]+)")


class RampError(Exception):
    """Expected input error, reported as one line with exit code 2."""


def channels(colour):
    """The red, green and blue of a "#rrggbb" or "#rrggbbaa" string, 0 to 1."""
    return [int(colour[start:start + 2], 16) / 255 for start in (1, 3, 5)]


def load_palette(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except OSError as error:
        raise RampError(f"{path}: cannot read palette file ({error.strerror})") from None
    except ValueError as error:
        raise RampError(f"{path}: not a UTF-8 JSON file ({error})") from None
    if not isinstance(data, dict) or not all(
            isinstance(value, str) and HEX_COLOUR.fullmatch(value) for value in data.values()):
        raise RampError(f"{path}: expected a JSON object of colour names to "
                        "\"#rrggbb\" or \"#rrggbbaa\" strings")
    return data


def make_shades(name, base, steps, darkest, lightest, hue_shift):
    hue, _, saturation = colorsys.rgb_to_hls(*channels(base))
    shades = {}
    for index in range(steps):
        position = index / (steps - 1)
        rgb = colorsys.hls_to_rgb((hue + (position - 0.5) * hue_shift / 360) % 1,
                                  darkest + position * (lightest - darkest), saturation)
        shades[f"{name}-{index + 1}"] = "#" + "".join(f"{round(value * 255):02x}" for value in rgb)
    for darker, lighter in pairwise(shades):
        if luminance(shades[lighter]) <= luminance(shades[darker]):
            raise RampError(f"{name}: luminance does not rise from {darker} to {lighter}; "
                            "change --hue-shift, --light or --steps")
    return shades


def add_to_palette(path, shades):
    palette = load_palette(path)
    existing = [name for name in shades if name in palette]
    if existing:
        raise RampError(f"{path}: already has {', '.join(existing)}; nothing written")
    palette.update(shades)
    text = json.dumps(palette, indent=2, ensure_ascii=False) + "\n"
    target = Path(path).resolve()  # a linked palette stays linked
    temporary = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="\n", dir=target.parent,
                                         suffix=".tmp", delete=False) as file:
            temporary = Path(file.name)
            file.write(text)
        shutil.copymode(target, temporary)
        temporary.replace(target)
    except (OSError, ValueError) as error:
        raise RampError(f"{path}: cannot write palette file ({error})") from None
    finally:
        if temporary:
            temporary.unlink(missing_ok=True)


def luminance(colour):
    """WCAG relative luminance."""
    linear = [value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
              for value in channels(colour)]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(first, second):
    """WCAG contrast ratio, 1 to 21."""
    low, high = sorted((luminance(first), luminance(second)))
    return (high + 0.05) / (low + 0.05)


def check(path, minimum):
    """Prints one line per set of shades; returns whether all of them pass."""
    palette = load_palette(path)
    sets = {}
    for name in palette:
        match = SHADE_NAME.fullmatch(name)
        if match:
            sets.setdefault(match[1], []).append((int(match[2]), name))
    if not sets:
        print(f"{path}: no set of shades (names <name>-<number>) to check")
    passed = True
    for material, shades in sets.items():
        names = [name for _, name in sorted(shades)]
        ratios = []
        failures = []
        for darker, lighter in pairwise(names):
            ratios.append(contrast(palette[darker], palette[lighter]))
            if luminance(palette[lighter]) <= luminance(palette[darker]):
                failures.append(f"luminance does not rise from {darker} to {lighter}")
            if ratios[-1] < minimum:
                failures.append(f"contrast of {darker} and {lighter} is below {minimum:g}")
        # Rounded down, so that a ratio under the minimum never shows as reaching it.
        lowest = f"{math.floor(min(ratios) * 100) / 100:.2f}" if ratios else "none"
        line = f"{material}: {len(names)} steps, lowest contrast {lowest}"
        if failures:
            passed = False
            line += " - FAIL: " + "; ".join(failures)
        print(line)
    return passed


def base_colour(text):
    if not BASE_COLOUR.fullmatch(text):
        raise argparse.ArgumentTypeError(f"{text!r} is not a \"#rrggbb\" colour")
    return text


def step_count(text):
    value = int(text)
    if value < 2:
        raise argparse.ArgumentTypeError("2 steps or more")
    return value


def number_in(low, high):
    def parse(text):
        value = float(text)
        if not (math.isfinite(value) and low <= value <= high):
            raise argparse.ArgumentTypeError(f"{text} is not a number from {low:g} to {high:g}")
        return value
    return parse


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    make = commands.add_parser("make", help="build the shades of one material")
    make.add_argument("name")
    make.add_argument("--from", dest="base", required=True, type=base_colour, help="base colour")
    make.add_argument("--steps", required=True, type=step_count)
    make.add_argument("--light", required=True, nargs=2, type=number_in(0, 1),
                      metavar=("MIN", "MAX"))
    make.add_argument("--hue-shift", required=True, type=number_in(-360, 360), metavar="DEGREES")
    make.add_argument("--write", metavar="PALETTE", help="also add the shades to this palette file")
    checker = commands.add_parser("check", help="check the sets of shades of a palette")
    checker.add_argument("palette")
    checker.add_argument("--min-contrast", required=True, type=number_in(1, 21), metavar="RATIO")
    arguments = parser.parse_args()

    if arguments.command == "check":
        return 0 if check(arguments.palette, arguments.min_contrast) else 1
    darkest, lightest = arguments.light
    if darkest >= lightest:
        parser.error("--light: MIN must be lower than MAX")
    shades = make_shades(arguments.name, arguments.base, arguments.steps, darkest, lightest,
                         arguments.hue_shift)
    if arguments.write:
        add_to_palette(arguments.write, shades)
    print(json.dumps(shades, indent=2))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except RampError as error:
        print(error, file=sys.stderr)
        sys.exit(2)
