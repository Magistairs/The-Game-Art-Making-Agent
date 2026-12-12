import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ["formatVersion", "id", "name", "assetKinds", "styles", "mode", "backend", "cost",
          "keys", "outputLicence", "verification", "replay"]
ENUMS = {
    "assetKinds": {"sprites", "icons", "ui", "effects", "backgrounds"},
    "mode": {"unattended", "human-step"},
    "cost": {"free", "subscription-quota"},
}
TYPES = {"integer": int, "string": str, "array": list, "object": dict}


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
    if "const" in rule:
        return value == rule["const"]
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
        self.assertTrue(valid(json.loads(examples[0]), schema()))


if __name__ == "__main__":
    unittest.main()
