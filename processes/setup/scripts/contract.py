"""Checks a style contract, the format of docs/style-contract.md.

Usage: python contract.py <contract.json>

Exit codes:
  0  valid: one summary line per kind
  1  invalid: one line per problem, naming the field
  2  bad arguments
"""
import argparse
import json
import math
import sys
from pathlib import Path

# draw.py holds the one reader of the palette form (setup step 3).
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "code-drawn" / "scripts"))
from draw import DrawError, load_palette

FIELDS = ("palette", "view", "pixelArt", "unit", "ground", "outline", "kinds")
VIEWS = ("side", "top-down", "three-quarter")
ANCHORS = ("bottom-centre", "centre")


def shown(text):
    """The text, escaped when it would break its line."""
    return text if text.isprintable() else ascii(text)


def whole(value, minimum):
    return type(value) is int and value >= minimum  # not isinstance: true is not a number


def check(contract, folder):
    """One line per problem of a contract whose palette path starts from folder."""
    problems = []
    colours = None

    def has_fields(value, where, required, optional=()):
        if not isinstance(value, dict):
            problems.append(f"{where}: must be an object")
            return False
        prefix = f"{where}." if where else ""
        problems.extend(f"{prefix}{key}: missing field" for key in required if key not in value)
        problems.extend(f"{prefix}{shown(key)}: unknown field"
                        for key in value if key not in required + optional)
        return True

    def check_colour(name, where):
        if not isinstance(name, str):
            problems.append(f"{where}: must be a palette colour name")
        elif colours is not None and name not in colours:
            problems.append(f"{where}: {name!a} is not a colour of the palette")

    has_fields(contract, "", FIELDS)
    if "palette" in contract:
        palette = contract["palette"]
        if not isinstance(palette, str) or Path(palette).is_absolute():
            problems.append("palette: must be a path relative to the contract")
        else:
            try:
                colours = load_palette(folder / palette)
            except (DrawError, ValueError) as error:
                problems.append(f"palette: {shown(str(error))}")
    if "view" in contract and contract["view"] not in VIEWS:
        problems.append(f"view: {contract['view']!a} is not one of {', '.join(VIEWS)}")
    if "pixelArt" in contract and type(contract["pixelArt"]) is not bool:
        problems.append("pixelArt: must be true or false")
    if "unit" in contract and not whole(contract["unit"], 1):
        problems.append("unit: must be a positive whole number of pixels")
    if "ground" in contract:
        check_colour(contract["ground"], "ground")

    if "outline" in contract:
        outline = contract["outline"]
        if has_fields(outline, "outline", ("colour", "width")):
            if outline.get("colour") is not None:
                check_colour(outline["colour"], "outline.colour")
            if "width" in outline and not whole(outline["width"], 0):
                problems.append("outline.width: must be a whole number of pixels, 0 or more")

    kinds = contract.get("kinds", {})
    if not isinstance(kinds, dict):
        problems.append("kinds: must be an object")
        return problems
    for name, kind in kinds.items():
        where = f"kinds.{shown(name)}"
        if not has_fields(kind, where, ("size", "anchor"), ("heightUnits", "groundTile")):
            continue
        if "size" in kind:
            size = kind["size"]
            if not (isinstance(size, list) and len(size) == 2 and all(whole(n, 1) for n in size)):
                problems.append(f"{where}.size: must be two positive whole numbers [width, height]")
        if "anchor" in kind and kind["anchor"] not in ANCHORS:
            problems.append(f"{where}.anchor: {kind['anchor']!a} is not one of {', '.join(ANCHORS)}")
        if "heightUnits" in kind:
            height = kind["heightUnits"]
            if type(height) not in (int, float) or not 0 < height < math.inf:
                problems.append(f"{where}.heightUnits: must be a positive number")
        if "groundTile" in kind and type(kind["groundTile"]) is not bool:
            problems.append(f"{where}.groundTile: must be true or false")
        elif kind.get("groundTile") and "size" in kind and whole(contract.get("unit"), 1) \
                and kind["size"] != [contract["unit"]] * 2 and not any(
                    p.startswith(f"{where}.size") for p in problems):
            problems.append(f"{where}.size: a ground tile must be unit x unit, "
                            f"{contract['unit']}x{contract['unit']} pixels")
    return problems


def summary(name, kind):
    width, height = kind["size"]
    line = f"{shown(name)}: {width}x{height} px, anchor {kind['anchor']}"
    if "heightUnits" in kind:
        line += f", height {kind['heightUnits']} units"
    if kind.get("groundTile"):
        line += ", ground tile"
    return line


def main(path):
    # A Windows pipe may not encode every kind name: escape it rather than crash.
    sys.stdout.reconfigure(errors="backslashreplace")
    try:
        contract = json.loads(path.read_text(encoding="utf-8"))
    except OSError as error:
        print(f"{path}: cannot read the contract ({error.strerror or error})")
        return 1
    except ValueError as error:  # invalid JSON or not UTF-8
        print(f"{path}: invalid JSON ({error})")
        return 1
    if not isinstance(contract, dict):
        print(f"{path}: the contract must be a JSON object")
        return 1
    problems = check(contract, path.parent)
    for line in problems or [summary(name, kind) for name, kind in contract["kinds"].items()]:
        print(line)
    return 1 if problems else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("contract", type=Path)
    sys.exit(main(parser.parse_args().contract))
