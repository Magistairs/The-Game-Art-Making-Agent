import hashlib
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

    def run_script(self, name, *options, heads=6, frames=4):
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(self.folder / name), "--size", "800", "400",
             "--frames", str(frames), "--heads", str(heads), *options], capture_output=True, text=True)

    def draw(self, name, *options, heads=6):
        result = self.run_script(name, *options, heads=heads)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return self.folder / name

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
            with Image.open(self.draw("{}.png".format(heads), heads=heads)) as image:
                image = image.convert("RGB")
            legs = [y for _, y in rows_and_columns(image, (RIGHT_LEG, LEFT_LEG), 0, 200)]
            top = min(y for _, y in rows_and_columns(image, (BLACK,), 0, 200))
            return (max(legs) - min(legs)) / (max(legs) - top)

        self.assertGreater(legs_part(7), legs_part(2) + 0.1)

    def test_default_is_the_side_view_drawn_before_the_views_existed(self):
        with Image.open(self.draw("default.png")) as image:
            pixels = hashlib.sha256(image.convert("RGB").tobytes()).hexdigest()
        self.assertEqual(pixels, "dc4d3b8b3217190689c81200742f02e333aeebd79b644ec57599e58e89e7b486")
        self.assertEqual(self.draw("side.png", "--view", "side").read_bytes(),
                         (self.folder / "default.png").read_bytes())

    def test_front_and_back_walk_towards_and_away_from_the_viewer(self):
        def top_of_head(image, cell):
            return min(y for _, y in rows_and_columns(image, (BLACK,), cell * 200, (cell + 1) * 200))

        images = {}
        for view in ("side", "front", "back"):
            with Image.open(self.draw(view + ".png", "--view", view)) as image:
                images[view] = image.convert("RGB")
        self.assertNotEqual(images["front"].tobytes(), images["back"].tobytes())
        for view in ("front", "back"):
            image = images[view]
            self.assertEqual(image.size, (800, 400))
            for cell in range(4):
                left, right = cell * 200, (cell + 1) * 200
                self.assertEqual(top_of_head(image, cell), top_of_head(images["side"], cell))
                self.assertTrue(rows_and_columns(image, (BLACK,), left, right))
                feet, hands = {}, {}
                for colour in (RIGHT_LEG, LEFT_LEG):
                    points = rows_and_columns(image, (colour,), left, right)
                    # One side of the body per colour: its lowest row is the foot's dot.
                    feet[colour] = max(y for _, y in points)
                    outer = (min if (colour == RIGHT_LEG) == (view == "front") else max)(x for x, _ in points)
                    hands[colour] = max(y for x, y in points if x == outer)
                if cell % 2:
                    self.assertEqual(feet[RIGHT_LEG], feet[LEFT_LEG])
                    self.assertEqual(hands[RIGHT_LEG], hands[LEFT_LEG])
                    continue
                # Frame 1: the right leg leads, so it is the near one from the front only.
                near = RIGHT_LEG if (cell == 0) == (view == "front") else LEFT_LEG
                far = LEFT_LEG if near == RIGHT_LEG else RIGHT_LEG
                self.assertGreater(feet[near], feet[far])
                self.assertLess(hands[near], hands[far])  # the arms swing opposite to the legs
        # The character's right side is on the viewer's left from the front, on the right from behind.
        for view, order in (("front", 1), ("back", -1)):
            middle = {colour: sum(x for x, _ in rows_and_columns(images[view], (colour,), 0, 200))
                      / len(rows_and_columns(images[view], (colour,), 0, 200))
                      for colour in (RIGHT_LEG, LEFT_LEG)}
            self.assertGreater((middle[LEFT_LEG] - middle[RIGHT_LEG]) * order, 0)
        # The mark of the back view: the head is filled.
        head = (100, top_of_head(images["back"], 0) + 12)
        self.assertEqual(images["back"].getpixel(head), BLACK)
        self.assertNotEqual(images["front"].getpixel(head), BLACK)

    def test_arms_swing_opposite_to_the_legs_in_the_side_view(self):
        with Image.open(self.draw("arms.png", "--arms")) as image:
            arms = image.convert("RGB")
        with Image.open(self.draw("plain.png")) as image:
            plain = image.convert("RGB").load()
        pixels = arms.load()
        for cell in (0, 2):
            added = [(x, y) for x in range(cell * 200, (cell + 1) * 200) for y in range(400)
                     if pixels[x, y] != plain[x, y] and pixels[x, y] in (RIGHT_LEG, LEFT_LEG)]
            hands = {colour: max((y, x) for x, y in added if pixels[x, y] == colour)[1]
                     for colour in (RIGHT_LEG, LEFT_LEG)}
            # The hand of the leading leg's side is behind the other one.
            leading, other = (RIGHT_LEG, LEFT_LEG) if cell == 0 else (LEFT_LEG, RIGHT_LEG)
            self.assertLess(hands[leading], hands[other])
        for cell in (1, 3):  # passing: the arms hang along the torso without hiding it
            spine = cell * 200 + 100
            before = sum(plain[spine, y] == BLACK for y in range(400))
            self.assertGreater(sum(pixels[spine, y] == BLACK for y in range(400)), before / 2)

    def test_front_and_back_take_4_frames_only(self):
        for view in ("front", "back"):
            result = self.run_script("six.png", "--view", view, frames=6)
            self.assertEqual(result.returncode, 2)
            self.assertIn("--view {} needs --frames 4".format(view), result.stderr.splitlines()[-1])
            self.assertFalse((self.folder / "six.png").exists())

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
