import importlib.util
import tempfile
import unittest
from pathlib import Path

from PIL import Image

SCRIPT = Path(__file__).resolve().parent / "functional" / "run.py"

spec = importlib.util.spec_from_file_location("functional_run", SCRIPT)
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)


class TestFunctionalRun(unittest.TestCase):
    def test_outputs_are_compared_by_pixel_content(self):
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            image = Image.new("RGBA", (64, 64), (10, 20, 30, 255))
            image.save(folder / "reference.png", compress_level=0)
            image.save(folder / "same.png", compress_level=9)
            image.putpixel((5, 5), (11, 20, 30, 255))
            image.save(folder / "other.png")
            self.assertIsNone(run.compare(folder / "same.png", folder / "reference.png"))
            self.assertEqual(run.compare(folder / "other.png", folder / "reference.png"),
                             "pixels differ")
            self.assertEqual(run.compare(folder / "none.png", folder / "reference.png"),
                             "not written")
            self.assertEqual(run.compare(folder / "same.png", folder / "none.png"), "no reference")
            (folder / "broken.png").write_bytes((folder / "same.png").read_bytes()[:40])
            self.assertEqual(run.compare(folder / "broken.png", folder / "reference.png"),
                             "unreadable")


if __name__ == "__main__":
    unittest.main()
