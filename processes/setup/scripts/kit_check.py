"""Checks that the assets of a project agree on scale, outline and palette, and that each passes
the checks of check_asset.py.

Usage: python kit_check.py <contract.json> <kit.json>

The kit list is a JSON array of {"file": ..., "kind": ...} objects, the paths relative to the
list (docs/style-contract.md). An animation sheet gives one table row per row of the sheet,
measured on its first frame; its frames are checked one by one. Reads the contract, its palette,
the list and the assets; writes nothing.

Exit codes:
  0  every asset was measured and none failed
  1  an asset failed a check, or could not be measured
  2  usage error: bad arguments, invalid contract or invalid kit list
"""
import argparse
import statistics
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # the imports below would otherwise write __pycache__

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_asset
from check_asset import UsageError, style

# Largest gap between an asset's pixels per game unit and the contract's unit, as a share of it.
SCALE_TOLERANCE = 0.10
# An outline share under this part of the median of its kind fails.
OUTLINE_MEDIAN_PART = 0.5
# Most percentage points a palette share may be under the median of the kit.
PALETTE_GAP_POINTS = 10

HEADER = ("file", "kind", "opaque box", "px per unit", "outline", "palette")


def read_kit(path):
    """The (file, kind name) entries of a kit list."""
    entries = check_asset.read_json(path, "the kit list")
    if not isinstance(entries, list) or not all(
            isinstance(entry, dict) and set(entry) == {"file", "kind"}
            and all(isinstance(value, str) for value in entry.values()) for entry in entries):
        raise UsageError(f'{path}: the kit list must be an array of {{"file": ..., "kind": ...}}')
    return [(entry["file"], entry["kind"]) for entry in entries]


def measure(contract, palette, folder, file, kind):
    """The measures of an asset, with check_asset.py's own definitions: a list of one dict, or
    of one per row of an animation sheet, measured on the first frame of the row."""
    if kind not in contract["kinds"]:
        raise UsageError(f"unknown kind {kind!a}")
    path = folder / file
    image = check_asset.read_asset(path).convert("RGBA")
    rows = check_asset.read_sheet(path)
    if rows is None:
        results = check_asset.check(contract, palette, contract["kinds"][kind], image)
        rows = [(None, [image])]
    else:
        results = check_asset.check_sheet(contract, palette, contract["kinds"][kind], rows)
    own = [(name, detail) for passed, name, detail in results if not passed]
    measures = []
    for index, (variant, frames) in enumerate(rows):
        name = check_asset.row_name(variant, index, len(rows))
        opaque = check_asset.opaque_pixels(frames[0])
        if not opaque:
            raise UsageError(f"{name}: no opaque pixel" if name else "no opaque pixel")
        left, top, right, bottom = check_asset.opaque_box(opaque)
        height_units = contract["kinds"][kind].get("heightUnits")
        outline = contract["outline"]["colour"]
        measures.append({
            "file": style.shown(f"{file} ({name})" if name else file),
            "kind": kind,
            "box": (right - left, bottom - top),
            "scale": None if height_units is None else (bottom - top) / height_units,
            "outline": (None if outline is None
                        else check_asset.outline_share(opaque, palette[outline])),
            "palette": check_asset.palette_share(opaque, palette),
        })
    return measures, own


def failures(unit, assets):
    """One (check name, asset, detail) per check that an asset fails."""
    if not assets:
        return []
    palette_median = statistics.median(asset["palette"] for asset in assets)
    outline_medians = {
        kind: statistics.median(a["outline"] for a in assets if a["kind"] == kind)
        for kind in {a["kind"] for a in assets if a["outline"] is not None}
    }
    found = []
    for asset in assets:
        scale, outline, palette = asset["scale"], asset["outline"], asset["palette"]
        # Both gaps are rounded: float noise must not fail an asset exactly at a limit.
        if scale is not None and round(abs(scale - unit), 6) > SCALE_TOLERANCE * unit:
            found.append(("scale", asset,
                          f"{scale:.1f} pixels per game unit, the contract's unit is {unit} "
                          f"(at most {SCALE_TOLERANCE:.0%} apart)"))
        if outline is not None:
            median = outline_medians[asset["kind"]]
            if outline < OUTLINE_MEDIAN_PART * median:
                found.append(("outline", asset,
                              f"{outline:.1%} of the edge pixels, under half the median "
                              f"of its kind ({median:.1%})"))
        if round((palette_median - palette) * 100, 6) > PALETTE_GAP_POINTS:
            found.append(("palette", asset,
                          f"{palette:.1%}, more than {PALETTE_GAP_POINTS} points under the "
                          f"median of the kit ({palette_median:.1%})"))
    return found


def row(asset):
    width, height = asset["box"]
    scale, outline = asset["scale"], asset["outline"]
    return (asset["file"], style.shown(asset["kind"]), f"{width}x{height}",
            "" if scale is None else f"{scale:.1f}",
            "" if outline is None else f"{outline:.1%}", f"{asset['palette']:.1%}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("contract", type=Path)
    parser.add_argument("kit", type=Path)
    arguments = parser.parse_args(argv)
    try:
        contract, palette = check_asset.read_contract(arguments.contract)
        entries = read_kit(arguments.kit)
    except UsageError as error:
        print(error, file=sys.stderr)
        return 2
    assets, errors, own = [], [], []
    for entry, (file, kind) in enumerate(entries):
        try:
            measures, failed_checks = measure(contract, palette, arguments.kit.parent, file, kind)
        except UsageError as error:
            errors.append(f"error {style.shown(file)}: {style.shown(str(error))}")
            continue
        for asset in measures:
            assets.append({**asset, "entry": entry})
        own += [(name, {"file": style.shown(file), "entry": entry}, detail)
                for name, detail in failed_checks]
    table = [HEADER] + [row(asset) for asset in assets]
    widths = [max(map(len, column)) for column in zip(*table)]
    for cells in table:
        print("  ".join(cell.ljust(width) for cell, width in zip(cells, widths)).rstrip())
    found = failures(contract["unit"], assets) + own
    for line in errors:
        print(line)
    for name, asset, detail in found:
        print(f"fail {name} {asset['file']}: {detail}")
    failed = len(errors) + len({asset["entry"] for _, asset, _ in found})
    print(f"{len(entries)} assets: {len(entries) - failed} ok, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    # A Windows pipe may not encode every file or kind name: escape it rather than crash.
    sys.stdout.reconfigure(errors="backslashreplace")
    sys.exit(main())
