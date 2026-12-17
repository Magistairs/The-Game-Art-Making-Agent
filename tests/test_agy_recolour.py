import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from tests.script_runner import run_script

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "processes" / "agy-sprite" / "scripts" / "recolour.py"
KIT = ROOT / "examples" / "kit"
OLD = {"ink": "#141018", "red": "#d03038", "gold": "#f0c848", "glass": "#3060c080", "unused": "#ffffff"}
INK, RED, GOLD, GLASS = (20, 16, 24, 255), (208, 48, 56, 255), (240, 200, 72, 255), (48, 96, 192, 128)
# The last two pixels: a palette colour at a lower alpha, and a hidden colour under no alpha.
PIXELS = [INK, RED, GOLD, GLASS, (208, 48, 56, 90), (1, 2, 3, 0)]


def pixels_of(image):
    return [image.getpixel((x, y)) for y in range(image.height) for x in range(image.width)]


class TestAgyRecolour(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.output = self.folder / "out.png"
        self.sprite = self.folder / "sprite.png"
        image = Image.new("RGBA", (3, 2))
        for i, pixel in enumerate(PIXELS):
            image.putpixel((i % 3, i // 3), pixel)
        image.save(self.sprite)

    def recolour(self, new, old=OLD, image=None):
        paths = []
        for name, palette in (("old", old), ("new", new)):
            paths.append(self.folder / f"{name}.json")
            paths[-1].write_text(json.dumps(palette), encoding="utf-8")
        return run_script(SCRIPT, image or self.sprite, *paths, self.output)

    def test_each_colour_is_replaced_at_once_and_the_alpha_kept(self):
        # Red and gold are swapped; the entries are in another order.
        new = {"glass": "#10203080", "gold": OLD["red"], "red": OLD["gold"], "ink": "#000001"}
        result = self.recolour(new)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        with Image.open(self.output) as written:
            self.assertEqual(written.size, (3, 2))
            self.assertEqual(pixels_of(written), [
                (0, 0, 1, 255), GOLD, RED, (16, 32, 48, 128), (240, 200, 72, 90), (1, 2, 3, 0)])

    def test_committed_strip_keeps_its_drawing_on_every_run(self):
        old = json.loads((KIT / "palette.json").read_text(encoding="utf-8"))
        # Every entry takes a new colour, one that no other old colour takes.
        new = {name: f"#{0xffffff - int(value[1:7], 16):06x}{value[7:]}" for name, value in old.items()}
        runs = []
        for _ in range(2):
            result = self.recolour(new, old, KIT / "sailor.png")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            runs.append(self.output.read_bytes())
        self.assertEqual(*runs)
        with Image.open(KIT / "sailor.png") as before, Image.open(self.output) as after:
            before = before.convert("RGBA")
            self.assertEqual(after.size, before.size)
            self.assertEqual(after.getchannel("A").tobytes(), before.getchannel("A").tobytes())
            self.assertEqual(pixels_of(after), [
                (*(255 - channel for channel in pixel[:3]), pixel[3]) if pixel[3] else pixel
                for pixel in pixels_of(before)])

    def test_what_cannot_be_recoloured_exactly_is_refused(self):
        without_red = {name: value for name, value in OLD.items() if name != "red"}
        for old, new, reason in (
            (without_red, OLD, "palette: #d03038ff at (1, 0)"),
            (OLD, without_red, "missing: the new palette has no entry 'red'"),
            ({**OLD, "scarf": "#D03038"}, {**OLD, "scarf": "#00ff00"}, "ambiguous: #d03038ff"),
            (OLD, {**OLD, "glass": "#3060c0"}, "alpha: the entry 'glass'"),
        ):
            with self.subTest(reason):
                result = self.recolour(new, old)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertEqual(len(result.stdout.splitlines()), 1, result.stdout)
                self.assertIn("FAIL " + reason, result.stdout)
                self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
