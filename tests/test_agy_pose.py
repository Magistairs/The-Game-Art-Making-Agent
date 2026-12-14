import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "processes" / "agy-sprite" / "scripts" / "pose.py"
RIGHT_LEG, LEFT_LEG = (0, 0, 255), (255, 165, 0)  # blue, orange
BLACK = (0, 0, 0)


def rows_and_columns(image, colours, left, right):
    """(x, y) of every pixel of these colours between the columns left and right."""
    pixels = image.load()
    return [(x, y) for x in range(left, right) for y in range(image.height) if pixels[x, y] in colours]


class TestAgyPose(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def draw(self, name, heads=6):
        path = self.folder / name
        result = subprocess.run(
            [sys.executable, str(SCRIPT), str(path), "--size", "800", "400", "--frames", "4",
             "--heads", str(heads)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return path

    def test_one_walking_figure_per_cell_on_a_shared_baseline(self):
        with Image.open(self.draw("guide.png")) as image:
            image = image.convert("RGB")
        self.assertEqual(image.size, (800, 400))
        baselines, widths, leading = set(), [], []
        for cell in range(4):
            left, right = cell * 200, (cell + 1) * 200
            legs = rows_and_columns(image, (RIGHT_LEG, LEFT_LEG), left, right)
            colours = {image.getpixel(point) for point in legs}
            self.assertEqual(colours, {RIGHT_LEG, LEFT_LEG})
            self.assertTrue(rows_and_columns(image, (BLACK,), left, right))  # head and torso
            ground = max(y for _, y in legs)
            baselines.add(ground)
            feet = [(x, y) for x, y in legs if y > ground - 5]
            widths.append(max(x for x, _ in feet) - min(x for x, _ in feet))
            leading.append(image.getpixel(max(feet)))
        self.assertEqual(len(baselines), 1)
        # Contact, passing, contact, passing, with the other leg in front at the second contact.
        self.assertGreater(min(widths[0::2]), max(widths[1::2]))
        self.assertEqual(leading[0::2], [RIGHT_LEG, LEFT_LEG])
        line = baselines.pop() + 1
        self.assertEqual(len({image.getpixel((x, line)) for x in range(800)}), 1)
        self.assertNotEqual(image.getpixel((0, line)), image.getpixel((0, 0)))

    def test_height_in_heads_changes_the_proportions(self):
        def legs_part(heads):
            with Image.open(self.draw("{}.png".format(heads), heads)) as image:
                image = image.convert("RGB")
            legs = [y for _, y in rows_and_columns(image, (RIGHT_LEG, LEFT_LEG), 0, 200)]
            top = min(y for _, y in rows_and_columns(image, (BLACK,), 0, 200))
            return (max(legs) - min(legs)) / (max(legs) - top)

        self.assertGreater(legs_part(7), legs_part(2) + 0.1)

    def test_same_inputs_give_identical_bytes(self):
        self.assertEqual(self.draw("a.png").read_bytes(), self.draw("b.png").read_bytes())

    def test_skill_gives_the_guide_to_agy_for_layout_and_poses_only(self):
        skill = (ROOT / "processes/agy-sprite/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("scripts/pose.py", skill)
        prompt = " ".join(skill.split("```text\nPose guide")[1].split("```")[0].split())
        self.assertIn("Copy its layout and poses only", prompt)
        self.assertIn("Draw nothing of the guide", prompt)


if __name__ == "__main__":
    unittest.main()
