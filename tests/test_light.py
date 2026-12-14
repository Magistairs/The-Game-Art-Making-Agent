import json
import math
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
LIGHT = ROOT / "processes" / "setup" / "scripts" / "light.py"
# Numbers order the shades, not the file. "ink" is in no ramp.
PALETTE = {"stone-3": "#999999", "stone-1": "#111111", "stone-2": "#555555",
           "fire-1": "#661100", "fire-2": "#cc4400", "ink": "#000022"}
STONE = [(0x11, 0x11, 0x11, 255), (0x55, 0x55, 0x55, 255), (0x99, 0x99, 0x99, 255)]
FIRE = [(0x66, 0x11, 0x00, 255), (0xcc, 0x44, 0x00, 255)]
INK = (0x00, 0x00, 0x22, 255)
CLEAR = (1, 2, 3, 0)


class TestLight(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.palette = self.folder / "palette.json"
        self.palette.write_text(json.dumps(PALETTE), encoding="utf-8")

    def run_light(self, pixels, *options, width=None, output="out.png"):
        width = width or len(pixels)
        image = Image.new("RGBA", (width, len(pixels) // width))
        image.putdata(pixels)
        image.save(self.folder / "in.png")
        return subprocess.run([sys.executable, str(LIGHT), str(self.folder / "in.png"),
                               str(self.palette), str(self.folder / output), *options],
                              capture_output=True, text=True)

    def lit(self, pixels, *options, **keywords):
        result = self.run_light(pixels, *options, **keywords)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        with Image.open(self.folder / "out.png") as image:
            loaded = image.convert("RGBA").load()
            return [loaded[x, y] for y in range(image.height) for x in range(image.width)]

    def test_shift_moves_along_the_ramp_and_leaves_the_rest(self):
        self.assertEqual(self.lit([STONE[1], FIRE[1], INK, CLEAR], "--shift", "-1"),
                         [STONE[0], FIRE[0], INK, CLEAR])

    def test_shift_is_clamped_at_the_ends_of_the_ramp(self):
        pixels = [STONE[0], STONE[2], FIRE[0]]
        self.assertEqual(self.lit(pixels, "--shift", "9"), [STONE[2], STONE[2], FIRE[1]])
        self.assertEqual(self.lit(pixels, "--shift", "-9"), [STONE[0], STONE[0], FIRE[0]])

    def test_emissive_ramp_never_gets_darker(self):
        self.assertEqual(self.lit([STONE[1], FIRE[1]], "--shift", "-1", "--emissive", "fire"),
                         [STONE[0], FIRE[1]])

    def test_light_is_dithered_at_its_edge(self):
        size = 16
        pixels = self.lit([STONE[1]] * size * size, "--light", "0,0,8", width=size)
        rings = {"inside": set(), "near": set(), "far": set(), "outside": set()}
        for index, pixel in enumerate(pixels):
            distance = math.hypot(index % size, index // size)
            ring = ("inside" if distance <= 6 else "near" if distance < 8
                    else "far" if distance < 10 else "outside")
            rings[ring].add(pixel)
        self.assertEqual(rings, {"inside": {STONE[2]}, "near": {STONE[0], STONE[2]},
                                 "far": {STONE[0], STONE[2]}, "outside": {STONE[0]}})

    def test_output_is_deterministic_and_an_off_palette_input_is_refused(self):
        pixels = [STONE[1]] * 64
        outputs = []
        for name in ("first.png", "second.png"):
            result = self.run_light(pixels, "--light", "3,3,3", width=8, output=name)
            self.assertEqual(result.returncode, 0, result.stderr)
            outputs.append((self.folder / name).read_bytes())
        self.assertEqual(outputs[0], outputs[1])
        result = self.run_light([STONE[1], (9, 9, 9, 255)], "--shift", "1")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("#090909", result.stdout)
        self.assertFalse((self.folder / "out.png").exists())


if __name__ == "__main__":
    unittest.main()
