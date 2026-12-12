import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def manifest(name):
    return json.loads((ROOT / ".claude-plugin" / name).read_text(encoding="utf-8"))


class TestPlugin(unittest.TestCase):
    def test_manifests_name_the_same_plugin(self):
        names = [entry["name"] for entry in manifest("marketplace.json")["plugins"]]
        self.assertEqual(manifest("plugin.json")["name"], "tgma-art")
        self.assertEqual(names, ["tgma-art"])

    def test_processes_are_loaded_as_skills(self):
        self.assertIn("./processes/", manifest("plugin.json")["skills"])


if __name__ == "__main__":
    unittest.main()
