"""Re-runs every unattended, backend-free process in a copy of project/ and checks its outputs.

Usage, with a Python that has Pillow (from the repository root):
    .venv/bin/python tests/functional/run.py

The reference of an output is the file of the same path in project/. Prints one line per
output and exits with 1 when an output fails or a script exits with an error.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageSequence

PROJECT = Path(__file__).resolve().parent / "project"
PROCESSES = Path(__file__).resolve().parents[2] / "processes"
DRAW = PROCESSES / "code-drawn" / "scripts" / "draw.py"
POSE = PROCESSES / "agy-sprite" / "scripts" / "pose.py"
SHEET = PROCESSES / "agy-sprite" / "scripts" / "sheet.py"
TILES = PROCESSES / "agy-tiles" / "scripts" / "tiles.py"
TRANSITIONS = PROCESSES / "transition-tiles" / "scripts" / "transitions.py"
RIG = PROCESSES / "rig" / "scripts" / "rig.py"
RIG_WALK = PROCESSES.parent / "examples" / "rig-walk"

# (script, arguments, outputs to compare), in order, run from the project's folder.
RUNS = (
    (DRAW, ("art/coin.py", "palette.json", "art/coin.png"), ("art/coin.png",)),
    (DRAW, ("art/heart.py", "palette.json", "art/heart.png"), ("art/heart.png",)),
    (POSE, ("art/walk.guide.png", "--size", "640", "360", "--frames", "4", "--heads", "3"),
     ("art/walk.guide.png",)),
    # The stand-in for agy's sprite sheet: an input, not compared.
    (DRAW, ("art/walk_sheet.py", "palette.json", "art/walk.png"), ()),
    (SHEET, ("art/walk.png", "art/walk", "--frames", "4", "--height", "48",
             "--ground", "#5a8a46", "--walk"),
     tuple("art/walk/walk-" + end for end in (
         "frame1.png", "frame2.png", "frame3.png", "frame4.png", "strip.png",
         "x1.png", "x1.gif", "x2.png", "x2.gif"))),
    # The stand-in for agy's image of materials.
    (DRAW, ("art/ground_sheet.py", "palette.json", "art/ground.png"), ()),
    (TILES, ("art/ground.png", "1", "2", "64", "art", "grass", "sand"),
     ("art/grass.png", "art/grass.preview.png", "art/sand.png", "art/sand.preview.png")),
    # No reference images yet: only the exit code is checked.
    (TRANSITIONS, ("art/sand.png", "art/grass.png", "art", "--name", "sand-grass"), ()),
    # The example is copied into the project: rig.py refuses paths on two Windows drives.
    (DRAW, ("rig-walk/base.py", "rig-walk/palette.json", "art/rig-base.png"), ()),
    (RIG, ("art/rig-base.png", "rig-walk/rig.json", "rig-walk/poses.json",
           "rig-walk/palette.json", "art/rig-walk.png"), ()),
)


def pixels(path):
    """Mode, size and pixels of every frame: the encoding of the file does not count."""
    with Image.open(path) as image:
        return [(frame.mode, frame.size, frame.convert("RGBA").tobytes())
                for frame in ImageSequence.Iterator(image)]


def compare(output, reference):
    """None when both files hold the same pixels, else what is wrong."""
    if not reference.is_file():
        return "no reference"
    if not output.is_file():
        return "not written"
    try:
        same = pixels(output) == pixels(reference)
    except OSError:  # a damaged file must not stop the other comparisons
        return "unreadable"
    return None if same else "pixels differ"


def main():
    failed = False
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / "project"
        shutil.copytree(PROJECT, copy)
        shutil.copytree(RIG_WALK, copy / "rig-walk")
        # Without the references, a script that writes nothing cannot pass.
        for _, _, outputs in RUNS:
            for output in outputs:
                (copy / output).unlink(missing_ok=True)
        for script, arguments, outputs in RUNS:
            result = subprocess.run([sys.executable, str(script), *arguments], cwd=copy,
                                    capture_output=True, text=True)
            error = "{} exited with {}".format(script.name, result.returncode)
            if result.returncode:
                failed = True
                print(error, result.stdout, result.stderr, sep="\n", file=sys.stderr)
            for output in outputs:
                problem = error if result.returncode else compare(copy / output, PROJECT / output)
                failed = failed or problem is not None
                print("FAIL {}: {}".format(output, problem) if problem else "ok   " + output)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
