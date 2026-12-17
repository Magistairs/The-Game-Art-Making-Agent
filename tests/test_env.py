import re
import unittest
from pathlib import Path

REQUIREMENTS = Path(__file__).resolve().parents[1] / "requirements.txt"


class TestEnvironment(unittest.TestCase):
    def test_the_installed_pillow_is_the_pinned_one(self):
        import PIL
        pinned = re.search(r"^pillow==(\S+)", REQUIREMENTS.read_text(encoding="utf-8"), re.MULTILINE)
        self.assertEqual(PIL.__version__, pinned[1],
                         ".venv is out of date, so redrawn images may differ: run tools/install.ps1")


if __name__ == "__main__":
    unittest.main()
