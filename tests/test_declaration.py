import json
import re
import unittest
from pathlib import Path

from tools.lint_declarations import check

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ["formatVersion", "id", "name", "assetKinds", "styles", "mode", "backend", "cost",
          "keys", "outputLicence", "verification", "replay"]
ENUMS = {
    "assetKinds": {"sprites", "icons", "ui", "effects", "backgrounds"},
    "mode": {"unattended", "human-step"},
    "cost": {"free", "subscription-quota"},
}


def doc():
    return (ROOT / "docs" / "declaration.md").read_text(encoding="utf-8")


def schema():
    path = ROOT / "processes" / "declaration.schema.json"
    return json.loads(path.read_text(encoding="utf-8"))


def rows():
    """The field table of the doc: {field: (type, definition)}."""
    found = re.findall(r"^\| `(\w+)` \| ([^|]+) \| (.+) \|$", doc(), re.MULTILINE)
    return {field: (kind.strip(), text) for field, kind, text in found}


class TestDeclaration(unittest.TestCase):
    def test_doc_defines_each_field(self):
        self.assertEqual(list(rows()), FIELDS)
        for field, values in {**ENUMS, "backend": {"none", "agy"}}.items():
            for value in values:
                self.assertIn(f"`{value}`", rows()[field][1])

    def test_schema_matches_the_doc(self):
        self.assertEqual(list(schema()["properties"]), list(rows()))
        self.assertEqual(schema()["required"], list(rows()))
        self.assertIs(schema()["additionalProperties"], False)
        for field, rule in schema()["properties"].items():
            kind, text = rows()[field]
            names = {"integer": "integer", "string": "string", "array": "list of strings"}
            self.assertEqual(kind, names[rule["type"]], field)
            item = rule.get("items", rule)
            for value in item.get("enum", []):
                self.assertIn(f"`{value}`", text, field)
            if "const" in item:
                self.assertIn(f"`{item['const']}`", text, field)
            if "pattern" in item:
                self.assertIn(f"`{item['pattern']}`", text, field)

    def test_schema_enums_are_exact(self):
        items = {field: rule.get("items", rule) for field, rule in schema()["properties"].items()}
        found = {field: set(item["enum"]) for field, item in items.items() if "enum" in item}
        self.assertEqual(found, ENUMS)

    def test_doc_example_is_valid(self):
        examples = re.findall(r"^```json\n(.*?)^```", doc(), re.MULTILINE | re.DOTALL)
        self.assertEqual(len(examples), 1)
        self.assertEqual(check(json.loads(examples[0]), schema()), [])


if __name__ == "__main__":
    unittest.main()
