import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "processes" / "setup" / "scripts" / "motion_sheet.py"
TRACK = (255, 0, 255)


class TestMotionSheet(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def make_strip(self, rows=1):
        """4 frames of 10x12 with a square that moves 2 pixels right per frame."""
        image = Image.new("RGBA", (40, 12 * rows))
        pen = ImageDraw.Draw(image)
        for row in range(rows):
            for i in range(4):
                left, top = i * 10 + 1 + 2 * i, row * 12 + 2
                pen.rectangle((left, top, left + 2, top + 2), fill=(200, 40, 40, 255))
        image.save(self.folder / "strip.png")
        data = {"image": "strip.png", "frames": 4, "frameWidth": 10, "frameHeight": 12, "frameMs": 100}
        if rows > 1:
            data["rows"] = [{"variant": {"row": row}, "y": 12 * row} for row in range(rows)]
        (self.folder / "strip.json").write_text(json.dumps(data), encoding="utf-8")

    def sheet(self, *options):
        output = self.folder / "sheet.png"
        result = subprocess.run(
            [sys.executable, str(SCRIPT), str(self.folder / "strip.png"),
             str(self.folder / "strip.json"), str(output), *options],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        with Image.open(output) as image:
            return image.convert("RGB"), output.read_bytes()

    def test_layout_size_of_a_known_strip_and_same_bytes(self):
        # Zoom 8: columns 80 + 8 wide; two rows 12 high and three rows 96 high, 8 apart.
        self.make_strip()
        image, first = self.sheet("--ground", "#206030")
        self.assertEqual(image.size, (8 + 4 * 88, 8 + 2 * 20 + 3 * 104))
        self.assertEqual(self.sheet("--ground", "#206030")[1], first)
        self.make_strip(rows=2)  # a sheet of variants: one such block per row
        self.assertEqual(self.sheet()[0].size, (360, 8 + 2 * 352))
        Image.new("RGBA", (41, 24)).save(self.folder / "strip.png")  # as check_frames.py refuses
        with self.assertRaisesRegex(AssertionError, "the frames need an image of 40x24"):
            self.sheet()

    def test_track_draws_the_path_of_the_nearest_opaque_point(self):
        self.make_strip()
        self.assertNotIn(TRACK, [colour for _, colour in self.sheet()[0].getcolors(1 << 16)])
        image, _ = self.sheet("--track", "0,0")
        # The square's top left corner is nearest: (1, 2), (3, 2)... drawn on the onion skin
        # view, which starts 256 pixels down, at 8x.
        for x in (28, 44, 60):  # halfway between the points of two frames
            self.assertEqual(image.getpixel((x, 256 + 2 * 8 + 4)), TRACK)


if __name__ == "__main__":
    unittest.main()
