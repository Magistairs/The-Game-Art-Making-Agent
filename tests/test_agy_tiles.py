import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "processes" / "agy-tiles"
SCRIPT = FOLDER / "scripts" / "tiles.py"

spec = importlib.util.spec_from_file_location("tiles", SCRIPT)
tiles = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tiles)


class TestAgyTiles(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def run_script(self, sheet, rows, columns, size, *names):
        sheet.save(self.folder / "sheet.png")
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(self.folder / "sheet.png"), str(rows), str(columns),
             str(size), str(self.folder), *names],
            capture_output=True, text=True)

    def test_prompt_asks_for_a_grid_of_flat_lit_materials(self):
        skill = (FOLDER / "SKILL.md").read_text(encoding="utf-8")
        template = skill.split("```markdown")[1].split("```")[0]
        for wanted in ("{R} rows by {C} columns", "filling its cell", "no light spot",
                       "no gradient", "no large feature", "same scale"):
            self.assertIn(wanted, template)

    def test_grid_is_split_into_tiles_with_previews(self):
        colours = [(200, 0, 0), (0, 200, 0), (0, 0, 200), (200, 200, 0), (0, 200, 200), (90, 90, 90)]
        names = ["a", "b", "c", "d", "e", "f"]
        sheet = Image.new("RGB", (600, 400), (0, 0, 0))  # black cell borders, trimmed away
        for index, colour in enumerate(colours):
            x, y = 200 * (index % 3), 200 * (index // 3)
            ImageDraw.Draw(sheet).rectangle((x + 4, y + 4, x + 195, y + 195), fill=colour)
        result = self.run_script(sheet, 2, 3, 64, *names)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for name, colour in zip(names, colours):
            with Image.open(self.folder / f"{name}.png") as tile:
                self.assertEqual((tile.size, tile.getcolors()), ((64, 64), [(64 * 64, colour)]))
                with Image.open(self.folder / f"{name}.preview.png") as preview:
                    self.assertEqual(preview.size, (192, 192))
                    self.assertEqual(preview.crop((64, 128, 128, 192)).tobytes(), tile.tobytes())

    def test_gradient_square_fails_before_and_passes_after(self):
        gradient = Image.linear_gradient("L").transpose(Image.Transpose.ROTATE_90).convert("RGB")
        self.assertGreater(tiles.seam_score(gradient), tiles.MAX_SCORE)
        passed = self.run_script(gradient, 1, 1, 64, "gradient")
        self.assertEqual(passed.returncode, 0, passed.stdout + passed.stderr)
        with Image.open(self.folder / "gradient.png") as tile:
            self.assertLessEqual(tiles.seam_score(tile), tiles.MAX_SCORE)
        # A hard edge just where the cross-fade cuts the square stays on the seam.
        step = Image.new("RGB", (200, 200), (0, 0, 0))
        ImageDraw.Draw(step).rectangle((145, 0, 199, 199), fill=(255, 255, 255))
        failed = self.run_script(step, 1, 1, 135, "step")
        self.assertEqual(failed.returncode, 1, failed.stdout + failed.stderr)
        self.assertRegex(failed.stdout, r"step: seam score \d+\.\d\d, FAIL")

    def test_declaration_says_textures_not_pixel_art_nor_transitions(self):
        declaration = json.loads((FOLDER / "process.json").read_text(encoding="utf-8"))
        text = " ".join(declaration["styles"])
        for wanted in ("textures for tiles", "not pixel art", "not transition tiles"):
            self.assertIn(wanted, text)


if __name__ == "__main__":
    unittest.main()
