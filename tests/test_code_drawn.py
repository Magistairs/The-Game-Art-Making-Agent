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


def run_draw(script, palette, output, *extra):
    return subprocess.run(
        [sys.executable, str(RUNNER), str(script), str(palette), str(output), *extra],
        capture_output=True, text=True)


def draw_example(output, script="coin.py", folder=EXAMPLE):
    return subprocess.run(
        [sys.executable, str(RUNNER), str(folder / script), str(folder / "palette.json"),
         str(output)],
        check=True, capture_output=True, text=True)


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

    def test_preview_enlarges_every_pixel(self):
        subprocess.run(
            [sys.executable, str(RUNNER), str(EXAMPLE / "coin.py"), str(EXAMPLE / "palette.json"),
             str(self.folder / "coin.png"), "--preview", str(self.folder / "preview.png"),
             "--scale", "3"],
            check=True, capture_output=True, text=True)
        with Image.open(self.folder / "coin.png") as drawn, Image.open(self.folder / "preview.png") as preview:
            self.assertEqual(preview.size, (drawn.width * 3, drawn.height * 3))
            for x, y in ((0, 0), (32, 32), (40, 20), (63, 63)):
                colour = drawn.getpixel((x, y))
                for dx in range(3):
                    for dy in range(3):
                        self.assertEqual(preview.getpixel((x * 3 + dx, y * 3 + dy)), colour)
        draw_example(self.folder / "plain.png")
        self.assertEqual((self.folder / "coin.png").read_bytes(), (self.folder / "plain.png").read_bytes())

    def test_version_names_python_and_pillow(self):
        result = subprocess.run([sys.executable, str(RUNNER), "--version"], check=True,
                                capture_output=True, text=True)
        self.assertRegex(result.stdout, r"^Python 3\.\d+\.\d+ Pillow \d+\.\d+")

    def test_example_matches_the_reference(self):
        self.assert_matches_the_reference("coin.py", COIN_PIXELS_SHA256)

    def test_character_matches_the_reference(self):
        self.assert_matches_the_reference("character.py", CHARACTER_PIXELS_SHA256)

    def test_pixel_example_is_replayable_with_palette_colours_only(self):
        example = ROOT / "examples" / "pixel-potion"
        draw_example(self.folder / "first.png", "pixel-potion.py", example)
        checked = run_draw(example / "pixel-potion.py", example / "palette.json",
                           self.folder / "second.png", "--palette-only")
        self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)
        self.assertEqual((self.folder / "first.png").read_bytes(),
                         (self.folder / "second.png").read_bytes())
        palette = json.loads((example / "palette.json").read_text(encoding="utf-8"))
        allowed = {ImageColor.getcolor(value, "RGBA") for value in palette.values()}
        with Image.open(self.folder / "first.png") as drawn:
            used = {colour for _, colour in drawn.convert("RGBA").getcolors()}
        self.assertLessEqual(used, allowed | {(0, 0, 0, 0)})

    def write_file(self, name, content):
        path = self.folder / name
        path.write_text(content, encoding="utf-8")
        return path

    def draw_pixels(self, pixels):
        """Runs --palette-only on an image of one row holding the given RGBA pixels."""
        palette = self.write_file("palette.json", '{"ink": "#112233", "glow": "#44556680"}')
        script = self.write_file(
            "row.py",
            "from PIL import Image\n"
            "def draw(palette):\n"
            f"    pixels = {pixels!r}\n"
            "    image = Image.new('RGBA', (len(pixels), 1))\n"
            "    for x, pixel in enumerate(pixels):\n"
            "        image.putpixel((x, 0), pixel)\n"
            "    return image\n",
        )
        return run_draw(script, palette, self.folder / "out" / "row.png", "--palette-only",
                        "--preview", str(self.folder / "out" / "preview.png"))

    def test_palette_only_passes_palette_colours_and_fully_transparent_pixels(self):
        result = self.draw_pixels([
            (0x11, 0x22, 0x33, 255), (0x11, 0x22, 0x33, 7),  # alpha ignored for "#rrggbb"
            (0x44, 0x55, 0x66, 0x80),
            (250, 1, 99, 0),
        ])
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout.splitlines(), ["row.png written (4x1), palette check passed"])
        self.assertTrue((self.folder / "out" / "row.png").is_file())
        self.assertTrue((self.folder / "out" / "preview.png").is_file())

    def test_palette_only_fails_on_off_palette_pixels_and_writes_nothing(self):
        result = self.draw_pixels([(0x11, 0x22, 0x33, 255), (1, 2, 3, 255)])
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(result.stdout.splitlines(),
                         ["#010203: 1 pixel, e.g. at (1, 0)", "1 off-palette pixel, nothing written"])
        self.assertFalse((self.folder / "out").exists())

        # A wrong alpha of an "#rrggbbaa" entry, then more colours than are listed.
        result = self.draw_pixels(
            [(0x44, 0x55, 0x66, 255)] + [(n, 0, 0, 255) for n in range(1, 6)] + [(5, 0, 0, 9)])
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "#050000: 2 pixels, e.g. at (5, 0)",
            "#445566: 1 pixel, e.g. at (0, 0)",
            "#010000: 1 pixel, e.g. at (1, 0)",
            "#020000: 1 pixel, e.g. at (2, 0)",
            "#030000: 1 pixel, e.g. at (3, 0)",
            "7 off-palette pixels, nothing written",
        ])
        self.assertFalse((self.folder / "out").exists())

    def assert_one_line_error(self, result, *expected_parts):
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        lines = result.stderr.splitlines()
        self.assertEqual(len(lines), 1, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        for part in expected_parts:
            self.assertIn(part, lines[0])

    def test_missing_palette_colour_reports_one_line_and_keeps_dict_behaviour(self):
        palette = self.write_file("palette.json", '{"ink": "#112233", "glow": "#11223380"}')
        dict_script = self.write_file(
            "dict_ops.py",
            "from PIL import Image\n"
            "def draw(palette):\n"
            "    assert palette['ink'] == '#112233'\n"
            "    assert 'ink' in palette and 'shadow' not in palette\n"
            "    assert palette.get('ink') == '#112233'\n"
            "    assert palette.get('shadow', '#000000') == '#000000'\n"
            "    assert set(palette) == {'ink', 'glow'}\n"
            "    return Image.new('RGBA', (4, 4), palette['ink'])\n",
        )
        ok = run_draw(dict_script, palette, self.folder / "ok.png")
        self.assertEqual(ok.returncode, 0, ok.stderr)

        missing_script = self.write_file(
            "missing_colour.py",
            "from PIL import Image\n"
            "def draw(palette):\n"
            "    return Image.new('RGBA', (4, 4), palette['shadow'])\n",
        )
        result = run_draw(missing_script, palette, self.folder / "out.png")
        self.assert_one_line_error(result, "shadow", str(palette))

    def test_missing_draw_function_reports_one_line(self):
        palette = self.write_file("palette.json", '{"ink": "#112233"}')
        script = self.write_file("no_draw.py", "VALUE = 1\n")
        result = run_draw(script, palette, self.folder / "out.png")
        self.assert_one_line_error(result, str(script))

    def test_non_image_return_reports_one_line(self):
        palette = self.write_file("palette.json", '{"ink": "#112233"}')
        script = self.write_file("bad_return.py", "def draw(palette):\n    return 'not an image'\n")
        result = run_draw(script, palette, self.folder / "out.png")
        self.assert_one_line_error(result, str(script))

    def test_invalid_palette_files_report_one_line(self):
        script = EXAMPLE / "coin.py"
        missing = self.folder / "absent.json"
        with self.subTest(case="missing"):
            result = run_draw(script, missing, self.folder / "out.png")
            self.assert_one_line_error(result, str(missing))

        cases = [
            ("invalid_json", "{not json", ()),
            ("not_object", '["#112233"]', ()),
            ("short_hex", '{"ink": "#fff"}', ("ink",)),
            ("named_colour", '{"ink": "red"}', ("ink",)),
            ("non_string", '{"ink": 123}', ("ink",)),
        ]
        for label, content, extra_parts in cases:
            with self.subTest(case=label):
                palette = self.write_file(f"{label}.json", content)
                result = run_draw(script, palette, self.folder / "out.png")
                self.assert_one_line_error(result, str(palette), *extra_parts)

    def test_script_exception_keeps_traceback(self):
        palette = self.write_file("palette.json", '{"ink": "#112233"}')
        for label, body, exc_name in (
            ("value_error", "raise ValueError('boom')", "ValueError"),
            ("local_key_error", "return {'a': 1}['missing']", "KeyError"),
        ):
            with self.subTest(case=label):
                script = self.write_file(f"{label}.py", f"def draw(palette):\n    {body}\n")
                result = run_draw(script, palette, self.folder / "out.png")
                self.assertNotEqual(result.returncode, 0)
                self.assertNotEqual(result.returncode, 2)
                self.assertIn("Traceback", result.stderr)
                self.assertIn(exc_name, result.stderr)

    def test_creates_missing_output_and_preview_folders(self):
        output = self.folder / "nested" / "out" / "coin.png"
        preview = self.folder / "deep" / "prev" / "coin-preview.png"
        result = run_draw(EXAMPLE / "coin.py", EXAMPLE / "palette.json", output,
                          "--preview", str(preview), "--scale", "2")
        self.assertEqual(result.returncode, 0, result.stderr)
        with Image.open(output) as drawn, Image.open(preview) as enlarged:
            self.assertEqual(drawn.size, (64, 64))
            self.assertEqual(enlarged.size, (128, 128))

    def test_success_prints_output_name_and_size(self):
        result = draw_example(self.folder / "coin.png")
        lines = result.stdout.splitlines()
        self.assertEqual(lines, ["coin.png written (64x64)"])


if __name__ == "__main__":
    unittest.main()
