import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageColor

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "processes" / "code-drawn" / "scripts" / "draw.py"
EXAMPLE = ROOT / "tests" / "fixtures" / "code-drawn"
# The references of the examples: update one only when its script, palette.json or Pillow changes.
COIN_PIXELS_SHA256 = "0ba8f7deaac124a00ef197071e1a49e11459df8d19c816865c01ba28d3b289f6"
CHARACTER_PIXELS_SHA256 = "42c9e53b79112e81c48fad66824dbb945723492d6d1716c19adba24c9a531a03"


def draw_example(output, script="coin.py", folder=EXAMPLE):
    subprocess.run(
        [sys.executable, str(RUNNER), str(folder / script), str(folder / "palette.json"),
         str(output)],
        check=True)


class TestCodeDrawn(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def test_same_inputs_give_identical_bytes(self):
        draw_example(self.folder / "first.png")
        draw_example(self.folder / "second.png")
        self.assertEqual((self.folder / "first.png").read_bytes(),
                         (self.folder / "second.png").read_bytes())

    def assert_matches_the_reference(self, script, sha256):
        draw_example(self.folder / "drawn.png", script)
        # Pixels, not bytes: the PNG compression may differ between OSes.
        with Image.open(self.folder / "drawn.png") as drawn:
            self.assertEqual(
                (drawn.format, drawn.mode, drawn.size,
                 hashlib.sha256(drawn.tobytes()).hexdigest()),
                ("PNG", "RGBA", (64, 64), sha256))

    def test_example_matches_the_reference(self):
        self.assert_matches_the_reference("coin.py", COIN_PIXELS_SHA256)

    def test_character_matches_the_reference(self):
        self.assert_matches_the_reference("character.py", CHARACTER_PIXELS_SHA256)

    def test_pixel_example_is_replayable_with_palette_colours_only(self):
        example = ROOT / "examples" / "pixel-potion"
        for name in ("first.png", "second.png"):
            draw_example(self.folder / name, "pixel-potion.py", example)
        self.assertEqual((self.folder / "first.png").read_bytes(),
                         (self.folder / "second.png").read_bytes())
        palette = json.loads((example / "palette.json").read_text(encoding="utf-8"))
        allowed = {ImageColor.getcolor(value, "RGBA") for value in palette.values()}
        with Image.open(self.folder / "first.png") as drawn:
            used = {colour for _, colour in drawn.convert("RGBA").getcolors()}
        self.assertLessEqual(used, allowed | {(0, 0, 0, 0)})


if __name__ == "__main__":
    unittest.main()
