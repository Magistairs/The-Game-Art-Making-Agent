import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "processes" / "code-drawn" / "scripts" / "draw.py"
EXAMPLE = ROOT / "tests" / "fixtures" / "code-drawn"
# The reference of the example: update it only when coin.py, palette.json or Pillow changes.
COIN_PIXELS_SHA256 = "0ba8f7deaac124a00ef197071e1a49e11459df8d19c816865c01ba28d3b289f6"


def draw_example(output):
    subprocess.run(
        [sys.executable, str(RUNNER), str(EXAMPLE / "coin.py"), str(EXAMPLE / "palette.json"),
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

    def test_example_matches_the_reference(self):
        draw_example(self.folder / "coin.png")
        # Pixels, not bytes: the PNG compression may differ between OSes.
        with Image.open(self.folder / "coin.png") as drawn:
            self.assertEqual(
                (drawn.format, drawn.mode, drawn.size,
                 hashlib.sha256(drawn.tobytes()).hexdigest()),
                ("PNG", "RGBA", (64, 64), COIN_PIXELS_SHA256))


if __name__ == "__main__":
    unittest.main()
