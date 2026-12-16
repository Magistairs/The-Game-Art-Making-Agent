import contextlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
RIG = ROOT / "processes" / "rig" / "scripts" / "rig.py"
DRAW = ROOT / "processes" / "code-drawn" / "scripts" / "draw.py"
EXAMPLE = ROOT / "examples" / "rig-walk"
INK, RED, BLUE, CLEAR = (0x11, 0x11, 0x11, 255), (255, 0, 0, 255), (0, 0, 255, 255), (0, 0, 0, 0)
PALETTE = {"ink": "#111111", "red": "#ff0000", "blue": "#0000ff"}


def part(name, rect, at, parent=None, order=0, pivot=None, **limb):
    return {"name": name, "rect": rect, "pivot": pivot or rect[:2], "at": at, "parent": parent,
            "order": order, **limb}


class TestRig(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def rig(self, boxes, parts, frames, size=16, outline=None, output="out.png"):
        """Runs rig.py on a 32x32 base drawing with the (box, colour) filled."""
        base = Image.new("RGBA", (32, 32))
        for box, colour in boxes:
            base.paste(colour, box)
        base.save(self.folder / "base.png")
        files = {"rig.json": {"size": [size, size], "outline": outline, "parts": parts},
                 "poses.json": {"frames": frames}, "palette.json": PALETTE}
        for name, data in files.items():
            (self.folder / name).write_text(json.dumps(data), encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(RIG), *(str(self.folder / name) for name in
                                         ("base.png", "rig.json", "poses.json", "palette.json", output))],
            capture_output=True, text=True)

    def frames(self, result, size=16):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        with Image.open(self.folder / "out.png") as image:
            strip = image.convert("RGBA")
        return [strip.crop((i, 0, i + size, size)) for i in range(0, strip.width, size)]

    def cells(self, frame, colour):
        pixels = frame.load()
        return {(x, y) for y in range(frame.height) for x in range(frame.width)
                if pixels[x, y] == colour}

    def test_one_part_rotates_around_its_pivot(self):
        # A bar of 8 pixels, red with a blue end, turned clockwise from pointing right to down.
        result = self.rig([((0, 0, 7, 1), RED), ((7, 0, 8, 1), BLUE)],
                          [part("bar", [0, 0, 8, 1], [8, 4])],
                          [{}, {"angles": {"bar": 90}}], size=32)
        still, turned = self.frames(result, size=32)
        self.assertEqual(self.cells(still, RED), {(x, 4) for x in range(8, 15)})
        self.assertEqual(self.cells(turned, RED), {(8, y) for y in range(4, 11)})
        self.assertEqual(self.cells(turned, BLUE), {(8, 11)})

    def test_two_bone_limb_reaches_its_target(self):
        # Two bars of 5 pixels pointing down; the blue pixel is the end of the lower one.
        parts = [part("upper", [0, 0, 1, 6], [8, 2]),
                 part("lower", [2, 0, 1, 6], [8, 7], "upper", 1, end=[2, 5], bend=1)]
        boxes = [((0, 0, 1, 6), RED), ((2, 0, 3, 5), RED), ((2, 5, 3, 6), BLUE)]
        targets = [[8, 12], [13, 7], [5, 9]]
        poses = [{"targets": {"lower": t}} for t in targets]
        frames = self.frames(self.rig(boxes, parts, poses, size=32), size=32)
        for (x, y), frame in zip(targets, frames):
            with self.subTest(target=(x, y)):
                ((end_x, end_y),) = self.cells(frame, BLUE)
                self.assertLessEqual(max(abs(end_x - x), abs(end_y - y)), 1)
        # The knee bends to the right: clockwise from the upper bone.
        self.assertGreater(max(x for x, _ in self.cells(frames[2], RED)), 8)
        result = self.rig(boxes, parts, [{}, {"targets": {"lower": [8, 15]}}], size=32)
        self.assertEqual(result.returncode, 2)
        self.assertIn("frame 1: part 'lower' cannot reach", result.stderr)

    def test_parts_are_drawn_in_their_order(self):
        boxes = [((0, 0, 4, 4), RED), ((8, 0, 12, 4), BLUE)]
        for red, blue, shown in ((0, 1, BLUE), (1, 0, RED)):
            with self.subTest(red=red, blue=blue):
                parts = [part("red", [0, 0, 4, 4], [4, 4], order=red),
                         part("blue", [8, 0, 4, 4], [4, 4], order=blue)]
                self.assertEqual(self.frames(self.rig(boxes, parts, [{}, {}]))[0].getpixel((5, 5)), shown)

    def test_a_look_replaces_the_rotation(self):
        # A red bar with a blue look drawn beside it: the look is drawn upright, not turned.
        boxes = [((0, 0, 4, 1), RED), ((8, 0, 12, 1), BLUE)]
        parts = [part("bar", [0, 0, 4, 1], [4, 4], looks=[{"rect": [8, 0, 4, 1], "pivot": [8, 0]}])]
        poses = [{"looks": {"bar": 0}}, {"looks": {"bar": 1}}, {"angles": {"bar": 90}}]
        flat, blue, turned = self.frames(self.rig(boxes, parts, poses))
        self.assertEqual(self.cells(flat, RED), {(x, 4) for x in range(4, 8)})
        self.assertEqual(self.cells(blue, BLUE), {(x, 4) for x in range(4, 8)})
        self.assertEqual(self.cells(turned, RED), {(4, y) for y in range(4, 8)})
        result = self.rig(boxes, parts, [{}, {"looks": {"bar": 2}}])
        self.assertEqual(result.returncode, 2)
        self.assertIn("look of 'bar' must be", result.stderr)

    def test_joint_holes_outline_and_strip_data(self):
        # A blue frame-shaped child leaves one enclosed pixel; its parent is red.
        boxes = [((0, 0, 3, 3), RED), ((8, 0, 11, 3), BLUE), ((9, 1, 10, 2), CLEAR)]
        parts = [part("body", [0, 0, 3, 3], [3, 6]),
                 part("ring", [8, 0, 3, 3], [6, 6], "body", 1)]
        outline = {"colour": "ink", "width": 1}
        result = self.rig(boxes, parts, [{}, {}], outline=outline)
        frame = self.frames(result)[0]
        self.assertEqual(frame.getpixel((7, 7)), RED)  # the parent's edge colour, not a hole
        self.assertEqual(self.cells(frame, INK),
                         {(x, y) for x in range(3, 9) for y in (5, 9)}
                         | {(x, y) for x in (2, 9) for y in range(6, 9)})
        data = json.loads((self.folder / "out.json").read_text(encoding="utf-8"))
        self.assertEqual(data, {"image": "out.png", "frames": 2, "frameWidth": 16,
                                "frameHeight": 16, "frameMs": 100,
                                "recipe": {"base": "base.png", "rig": "rig.json",
                                           "poses": "poses.json", "palette": "palette.json"}})
        first = [(self.folder / name).read_bytes() for name in ("out.png", "out.json")]
        self.rig(boxes, parts, [{}, {}], outline=outline)
        self.assertEqual([(self.folder / name).read_bytes() for name in ("out.png", "out.json")], first)

    def test_bad_input_writes_nothing(self):
        boxes = [((0, 0, 2, 2), RED)]
        whole = part("body", [0, 0, 2, 2], [4, 4])
        for case, parts, frames, message in (
            ("loop", [dict(whole, parent="body")], [{}, {}], "without a loop"),
            ("typo", [whole], [{}, {"angle": {}}], "unknown field 'angle'"),
            ("outside", [dict(whole, at=[15, 4])], [{}, {}], "leaves the 16x16 frame"),
        ):
            with self.subTest(case=case):
                result = self.rig(boxes, parts, frames)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn(message, result.stderr)
                self.assertFalse((self.folder / "out.png").exists())

    def test_inputs_and_output_on_different_drives_are_refused(self):
        # Only Windows raises ValueError from relpath, so it is simulated.
        sys.path.insert(0, str(RIG.parent))
        self.addCleanup(sys.path.remove, str(RIG.parent))
        import rig
        paths = [str(self.folder / name) for name in ("base.png", "rig.json", "poses.json",
                                                      "palette.json", "out.png")]
        with mock.patch("os.path.relpath", side_effect=ValueError), \
                contextlib.redirect_stderr(io.StringIO()) as error:
            self.assertEqual(rig.main(paths), 2)
        self.assertIn("different drives", error.getvalue())
        self.assertFalse((self.folder / "out.png").exists())

    def test_example_walk_passes_the_frame_checks(self):
        # A copy: rig.py refuses inputs and output on two Windows drives.
        example = self.folder / "example"
        shutil.copytree(EXAMPLE, example)
        base, strip = example / "base.png", example / "walk.png"
        for command in (
            [DRAW, example / "base.py", example / "palette.json", base, "--palette-only"],
            [RIG, base, example / "rig.json", example / "poses.json", example / "palette.json",
             strip, "--preview", example / "walk.gif", "--ground", "#88a868"],
        ):
            result = subprocess.run([sys.executable, *map(str, command)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        with Image.open(example / "walk.gif") as gif:
            self.assertEqual(gif.n_frames, 6)


if __name__ == "__main__":
    unittest.main()
