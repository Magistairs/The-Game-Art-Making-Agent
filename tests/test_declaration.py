import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ["id", "name", "assetKinds", "styles", "mode", "backend", "cost", "keys",
          "outputLicence", "verification", "replay"]
TYPES = {"string": str, "array": list, "object": dict}


def doc():
    return (ROOT / "docs" / "declaration.md").read_text(encoding="utf-8")


def schema():
    path = ROOT / "processes" / "declaration.schema.json"
    return json.loads(path.read_text(encoding="utf-8"))


def rows():
    """The field table of the doc: {field: (type, definition)}."""
    found = re.findall(r"^\| `(\w+)` \| ([^|]+) \| (.+) \|$", doc(), re.MULTILINE)
    return {field: (kind.strip(), text) for field, kind, text in found}


def valid(value, rule):
    """Checks the JSON Schema keywords the declaration schema uses, and only those."""
    if not isinstance(value, TYPES[rule["type"]]):
        return False
    if isinstance(value, dict):
        return (set(rule["required"]) <= set(value) <= set(rule["properties"])
                and all(valid(item, rule["properties"][key]) for key, item in value.items()))
    if isinstance(value, list):
        return (len(value) >= rule.get("minItems", 0)
                and (not rule.get("uniqueItems") or len(set(value)) == len(value))
                and all(valid(item, rule["items"]) for item in value))
    return (value in rule.get("enum", [value])
            and re.search(rule.get("pattern", ""), value) is not None
            and len(value) >= rule.get("minLength", 0))


class TestDeclaration(unittest.TestCase):
    def test_doc_defines_each_field(self):
        self.assertEqual(list(rows()), FIELDS)
        for field, values in {
            "assetKinds": ["sprites", "icons", "ui", "effects", "backgrounds"],
            "mode": ["unattended", "human-step"],
            "backend": ["none", "agy"],
            "cost": ["free", "subscription-quota"],
        }.items():
            for value in values:
                self.assertIn(f"`{value}`", rows()[field][1])

    def test_schema_matches_the_doc(self):
        self.assertEqual(list(schema()["properties"]), list(rows()))
        self.assertEqual(schema()["required"], list(rows()))
        self.assertIs(schema()["additionalProperties"], False)
        for field, rule in schema()["properties"].items():
            kind, text = rows()[field]
            self.assertEqual(kind, {"string": "string", "array": "list of strings"}[rule["type"]], field)
            item = rule.get("items", rule)
            for value in item.get("enum", []):
                self.assertIn(f"`{value}`", text, field)
            if "pattern" in item:
                self.assertIn(f"`{item['pattern']}`", text, field)

    def test_doc_example_is_valid(self):
        examples = re.findall(r"^```json\n(.*?)^```", doc(), re.MULTILINE | re.DOTALL)
        self.assertEqual(len(examples), 1)
        self.assertTrue(valid(json.loads(examples[0]), schema()))


if __name__ == "__main__":
    unittest.main()
