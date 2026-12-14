import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ICON = ROOT / ".claude-plugin" / "icon.png"


class TestIcon(unittest.TestCase):
    def test_committed_icon_is_listable_and_drawn_by_its_script(self):
        with tempfile.TemporaryDirectory() as folder:
            drawn_path = Path(folder) / "icon.png"
            subprocess.run(
                [sys.executable, str(ROOT / "processes/code-drawn/scripts/draw.py"),
                 str(ROOT / "tools/icon.py"), str(ROOT / "tools/icon-palette.json"), str(drawn_path)],
                check=True, capture_output=True, text=True)
            self.assertLess(ICON.stat().st_size, 2_000_000)
            # Pixels, not bytes: the PNG compression may differ between OSes.
            with Image.open(ICON) as icon, Image.open(drawn_path) as drawn:
                self.assertEqual(icon.format, "PNG")
                self.assertEqual(icon.width, icon.height)
                self.assertTrue(512 <= icon.width <= 2048, icon.size)
                self.assertEqual((icon.mode, icon.size), (drawn.mode, drawn.size))
                self.assertEqual(icon.tobytes(), drawn.tobytes())


if __name__ == "__main__":
    unittest.main()
