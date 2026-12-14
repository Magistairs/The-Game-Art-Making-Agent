"""Turns agy's image of a still sprite into a PNG at the size of its kind in the style contract.

Usage: python still.py <image> <output.png> <contract.json> --kind <name>

The image is on a transparent or a flat magenta background. The subject is cut out and scaled,
keeping its proportions, to the kind's heightUnits x unit pixels of height (as much as the
kind's size allows without heightUnits, or when that is smaller). A bottom-centre kind stands on
the bottom edge, with MARGIN empty pixels on the left, right and top; a centre kind is centred
and may fill its size.

Exit codes:
  0  PNG written
  1  nothing written: no subject, or it reaches a corner (the background was not cut out)
  2  usage error: bad arguments, invalid contract, unknown kind, unreadable image or
     unwritable output
"""
import argparse
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # the imports below would otherwise write __pycache__

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "setup" / "scripts"))
import check_asset
from sheet import cut_out, solid

MARGIN = 1  # check_asset.py refuses a bottom-centre subject that touches the other edges


def scaled(subject, kind, unit):
    """The cut-out subject on a transparent image of the kind's size."""
    width, height = kind["size"]
    standing = kind["anchor"] == "bottom-centre"
    margin = MARGIN if standing else 0
    ratio = min(max(1, width - 2 * margin) / subject.width,
                max(1, height - margin) / subject.height)
    if "heightUnits" in kind:
        ratio = min(ratio, kind["heightUnits"] * unit / subject.height)
    size = (max(1, round(subject.width * ratio)), max(1, round(subject.height * ratio)))
    canvas = Image.new("RGBA", (width, height))
    top = height - size[1] if standing else (height - size[1]) // 2
    canvas.paste(subject.resize(size, Image.Resampling.LANCZOS), ((width - size[0]) // 2, top))
    return canvas


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("image", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("contract", type=Path)
    parser.add_argument("--kind", required=True, help="a kind name of the contract")
    arguments = parser.parse_args(argv)
    try:
        contract, _ = check_asset.read_contract(arguments.contract)
        kind = check_asset.kind_of(contract, arguments.kind)
        with Image.open(arguments.image, formats=["PNG", "JPEG"]) as image:
            keyed = cut_out(image)
    except check_asset.UsageError as error:
        print(error, file=sys.stderr)
        return 2
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError) as error:
        print(f"{arguments.image}: cannot read the image ({error})", file=sys.stderr)
        return 2
    mask = solid(keyed)
    right, bottom = mask.width - 1, mask.height - 1
    box = mask.getbbox()
    if not box or any(mask.getpixel(corner) for corner in ((0, 0), (right, 0), (0, bottom), (right, bottom))):
        print("FAIL background: no subject on a transparent or flat magenta background")
        return 1
    try:
        scaled(keyed.crop(box), kind, contract["unit"]).save(arguments.output, "PNG")
    except OSError as error:
        print(f"{arguments.output}: cannot write ({error})", file=sys.stderr)
        return 2
    print(arguments.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
