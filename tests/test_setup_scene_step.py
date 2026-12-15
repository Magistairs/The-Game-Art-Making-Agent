import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestSetupSceneStep(unittest.TestCase):
    def test_step_6_builds_the_scene_after_the_kit_check(self):
        skill = (ROOT / "processes/setup/SKILL.md").read_text(encoding="utf-8")
        step = skill.split("## 6.")[1].split("## Lit variants")[0]
        self.assertIn("kit_check.py", step)
        self.assertIn("scene.py", step)
        self.assertLess(step.index("kit_check.py"), step.index("scene.py"))

    def test_step_6_writes_the_game_data_before_the_kit_check(self):
        skill = (ROOT / "processes/setup/SKILL.md").read_text(encoding="utf-8")
        step = skill.split("## 6.")[1].split("## Lit variants")[0]
        self.assertIn("asset_data.py", step)
        self.assertLess(step.index("asset_data.py"), step.index("kit_check.py"))


if __name__ == "__main__":
    unittest.main()
