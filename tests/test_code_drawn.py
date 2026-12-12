import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "processes" / "code-drawn" / "scripts" / "draw.py"
EXAMPLE = ROOT / "tests" / "fixtures" / "code-drawn"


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
        reference = EXAMPLE / "coin.png"
        if not reference.is_file():
            self.skipTest(f"{reference} not generated yet: run {EXAMPLE / 'coin.py'}")
        draw_example(self.folder / "coin.png")
        # Pixels, not bytes: the PNG compression may differ between OSes.
        with Image.open(self.folder / "coin.png") as drawn, Image.open(reference) as expected:
            self.assertEqual((drawn.format, drawn.mode, drawn.size),
                             (expected.format, expected.mode, expected.size))
            self.assertEqual(drawn.tobytes(), expected.tobytes())


if __name__ == "__main__":
    unittest.main()
