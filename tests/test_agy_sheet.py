import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "processes" / "agy-sprite" / "scripts" / "sheet.py"
MAGENTA = (255, 0, 255)
SKIN, SHIRT, BOOT = (224, 170, 130), (60, 90, 60), (40, 30, 30)
GROUND = (90, 110, 70)


def walker(pen, x, spread, scale=1.0, shirt=SHIRT, top=40):
    """A 40x100 (times scale) figure whose head is centred on x, standing on y = 140."""
    def box(left, upper, right, lower, colour):
        pen.rectangle((x + round(left * scale), 140 - round((140 - upper) * scale),
                       x + round(right * scale) - 1, 140 - round((140 - lower) * scale) - 1), fill=colour)
    box(-10, top, 10, 70, SKIN)
    box(-15, 70, 15, 110, shirt)
    box(-spread, 110, -spread + 12, 140, BOOT)
    box(spread - 12, 110, spread, 140, BOOT)


def sheet(path, figures):
    image = Image.new("RGB", (100 * len(figures), 160), MAGENTA)
    for i, figure in enumerate(figures):
        walker(ImageDraw.Draw(image), 50 + 100 * i, **figure)
    image.save(path)


GOOD = [{"spread": 24}, {"spread": 9, "top": 37}, {"spread": 24}, {"spread": 9, "top": 37}]


class TestAgySheet(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.out = self.folder / "out"

    def run_script(self, source, *options):
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(source), str(self.out), "--frames", "4",
             "--height", "50", "--ground", "#%02x%02x%02x" % GROUND, *options],
            capture_output=True, text=True)

    def run_sheet(self, figures):
        sheet(self.folder / "walk.png", figures)
        return self.run_script(self.folder / "walk.png", "--walk")

    def assert_fails(self, result, check):
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("FAIL " + check, result.stdout)

    def test_background_is_keyed_from_magenta_or_the_alpha_is_kept(self):
        image = Image.new("RGB", (40, 40), MAGENTA)
        pen = ImageDraw.Draw(image)
        pen.rectangle((10, 10, 29, 29), fill=(20, 20, 20))
        pen.line((9, 10, 9, 29), fill=(138, 10, 138))  # half outline, half magenta
        purple = (150, 40, 150)
        pen.rectangle((15, 15, 24, 24), fill=purple)  # inside the sprite: not an edge
        image.save(self.folder / "dot.png")
        self.run_script(self.folder / "dot.png", "--frames", "1")
        with Image.open(self.out / "dot-frame1.png") as frame:
            self.assertEqual(frame.size, (21, 20))
            r, g, b, a = frame.getpixel((0, 5))
            self.assertAlmostEqual(a, 127, delta=3)
            for channel in (r, g, b):
                self.assertAlmostEqual(channel, 20, delta=3)
            self.assertEqual(frame.getpixel((10, 10)), purple + (255,))

        image = Image.new("RGBA", (30, 30))
        ImageDraw.Draw(image).rectangle((5, 5, 14, 14), fill=(255, 0, 255, 90))
        image.save(self.folder / "glow.png")
        self.run_script(self.folder / "glow.png", "--frames", "1")
        with Image.open(self.out / "glow-frame1.png") as frame:
            self.assertEqual(frame.getpixel((3, 3)), (255, 0, 255, 90))

    def test_good_sheet_passes_and_is_aligned(self):
        result = self.run_sheet(GOOD)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        frames = [Image.open(self.out / "walk-frame{}.png".format(i)).copy() for i in range(1, 5)]
        self.assertEqual(len({frame.size for frame in frames}), 1)
        boxes = [frame.getbbox() for frame in frames]
        self.assertEqual({box[3] for box in boxes}, {frames[0].height})  # one baseline
        self.assertEqual([box[3] - box[1] for box in boxes], [100, 103, 100, 103])  # same scale
        # The head is at the same place in every frame, whatever the legs do.
        heads = {frame.crop((0, 0, frame.width, 20)).getbbox()[0::2] for frame in frames}
        self.assertEqual(len(heads), 1)
        with Image.open(self.out / "walk-strip.png") as strip:
            self.assertEqual(strip.size, (4 * frames[0].width, frames[0].height))

    def test_previews_are_on_the_ground_at_the_display_height(self):
        self.run_sheet(GOOD)
        for zoom in (1, 2):
            with Image.open(self.out / "walk-x{}.gif".format(zoom)) as gif:
                width, height = gif.size
                self.assertEqual(height, 50 * zoom)
                self.assertEqual(gif.n_frames, 4)
            with Image.open(self.out / "walk-x{}.png".format(zoom)) as strip:
                self.assertEqual(strip.size, (4 * width, height))
                self.assertEqual(strip.getpixel((0, 0)), GROUND)

    def test_three_frames_fail(self):
        self.assert_fails(self.run_sheet(GOOD[:3]), "frames: found 3, asked 4")
        self.assertFalse(self.out.exists())

    def test_rescaled_frame_fails(self):
        self.assert_fails(self.run_sheet(GOOD[:2] + [{"spread": 24, "scale": 0.85}] + GOOD[3:]), "height")

    def test_recoloured_frame_fails(self):
        self.assert_fails(self.run_sheet(GOOD[:2] + [{"spread": 24, "shirt": (60, 60, 160)}] + GOOD[3:]),
                          "colour")

    def test_walk_without_foot_rhythm_fails(self):
        self.assert_fails(self.run_sheet([GOOD[0]] * 4), "feet")


if __name__ == "__main__":
    unittest.main()
