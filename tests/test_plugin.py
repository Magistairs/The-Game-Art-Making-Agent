import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def manifest(name):
    return json.loads((ROOT / ".claude-plugin" / name).read_text(encoding="utf-8"))


class TestPlugin(unittest.TestCase):
    def test_manifests_name_the_same_plugin(self):
        names = [entry["name"] for entry in manifest("marketplace.json")["plugins"]]
        self.assertEqual(manifest("plugin.json")["name"], "the-game-making-agent-art")
        self.assertEqual(names, ["the-game-making-agent-art"])

    def test_processes_are_loaded_as_skills(self):
        self.assertIn("./processes/", manifest("plugin.json")["skills"])

    def test_agy_sprite_links_to_readme_process_requirements(self):
        skill = (ROOT / "processes/agy-sprite/SKILL.md").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("](../../README.md#what-each-process-needs)", skill)
        self.assertIn("\n## What each process needs\n", readme)

    def test_readme_install_commands_match_the_manifests(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        plugin = manifest("plugin.json")["name"]
        marketplace = manifest("marketplace.json")["name"]
        self.assertIn("claude plugin marketplace add Magistairs/The-Game-Making-Agent-Art", readme)
        self.assertIn(f"claude plugin install {plugin}@{marketplace}", readme)

    def test_readme_links_the_game_making_agent_once(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertEqual(readme.count("](https://github.com/Magistairs/The-Game-Making-Agent)"), 1)

    def test_no_external_tool_selects_the_code_drawn_process(self):
        # The README example: the declarations alone must lead to this choice.
        declarations = [
            json.loads(path.read_text(encoding="utf-8"))
            for path in (ROOT / "processes").glob("*/process.json")
        ]
        selected = [d["id"] for d in declarations if d["backend"] == "none"]
        self.assertEqual(selected, ["code-drawn"])


if __name__ == "__main__":
    unittest.main()
