import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "processes" / "setup" / "scripts" / "contact_sheet.py"
GROUND = (32, 96, 48)


class TestContactSheet(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.assets = self.folder / "art"
        (self.assets / "sub").mkdir(parents=True)

    def make(self, name, size, colour):
        Image.new("RGBA", size, colour).save(self.assets / name)

    def make_three(self):
        self.make("a.png", (40, 20), (255, 0, 0, 255))
        self.make("b.png", (10, 30), (0, 0, 255, 255))
        # Half red, a quarter off the palette, a quarter transparent.
        image = Image.new("RGBA", (40, 20), (255, 0, 0, 255))
        ImageDraw.Draw(image).rectangle((20, 0, 29, 19), fill=(1, 2, 3, 255))
        ImageDraw.Draw(image).rectangle((30, 0, 39, 19), fill=(9, 9, 9, 0))
        image.save(self.assets / "sub" / "c.png")

    def run_script(self, *options, output="sheet.png"):
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(self.assets), str(self.folder / output),
             "--ground", "#206030", *options],
            capture_output=True, text=True)

    def files(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return [line.split()[0] for line in result.stdout.splitlines()[1:]]

    def test_layout_is_a_grid_of_equal_cells_on_the_ground_colour(self):
        self.make_three()
        self.assertEqual(self.files(self.run_script("--scale", "2")), ["a.png", "b.png", "sub/c.png"])
        boxes = [ImageFont.load_default().getbbox(name) for name in ("a.png", "b.png", "c.png")]
        cell = (80, 60 + 8 + max(box[3] for box in boxes))  # widest and tallest asset at 2x
        with Image.open(self.folder / "sheet.png") as sheet:
            self.assertEqual(sheet.size, (8 + 2 * (cell[0] + 8), 8 + 2 * (cell[1] + 8)))
            self.assertEqual(sheet.getpixel((0, 0)), GROUND)
            # a.png, 80x40 at 2x, stands on the bottom line of its 60 pixel high art area.
            self.assertEqual(sheet.getpixel((8, 27)), GROUND)
            self.assertEqual(sheet.getpixel((8, 28)), (255, 0, 0))
            self.assertEqual(sheet.getpixel((87, 67)), (255, 0, 0))

    def test_previews_and_intermediate_outputs_are_skipped(self):
        self.make_three()
        for name in ("a-preview.png", "a.preview.png", "a-x1.png", "a-x2.png", "a-strip.png",
                     "a-frame1.png", "a-frame12.png", "a.agy.png"):
            self.make(name, (500, 500), (0, 0, 0, 255))
        self.make("walk.guide.png", (5, 5), (0, 0, 0, 255))
        self.assertEqual(self.files(self.run_script()), ["a.png", "b.png", "sub/c.png", "walk.guide.png"])

    def test_same_folder_gives_the_same_bytes_and_an_empty_one_fails(self):
        empty = self.run_script()
        self.assertEqual(empty.returncode, 1)
        self.assertEqual(len((empty.stdout + empty.stderr).splitlines()), 1)
        self.make_three()
        # A sheet written inside the asset folder is not one of its assets.
        self.files(self.run_script(output="art/sheet.png"))
        first = (self.assets / "sheet.png").read_bytes()
        self.files(self.run_script(output="art/sheet.png"))
        self.assertEqual((self.assets / "sheet.png").read_bytes(), first)

    def test_asset_that_is_not_a_png_inside_is_a_one_line_error(self):
        # The content picks the parser, not the name.
        Image.new("RGB", (16, 16)).save(self.assets / "a.png", "JPEG")
        result = self.run_script()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(len(result.stderr.splitlines()), 1, result.stderr)
        self.assertIn("a.png: cannot read image", result.stderr)

    def test_table_gives_size_opaque_colours_and_palette_share(self):
        self.make_three()
        palette = self.folder / "palette.json"
        palette.write_text(json.dumps({"red": "#ff0000", "sea": "#0000ff80"}), encoding="utf-8")
        result = self.run_script("--palette", str(palette))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        rows = [line.split() for line in result.stdout.splitlines()[1:]]
        self.assertEqual(rows, [["a.png", "40x20", "1", "0.0%"], ["b.png", "10x30", "1", "0.0%"],
                                ["sub/c.png", "40x20", "2", "33.3%"]])


if __name__ == "__main__":
    unittest.main()
