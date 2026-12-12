"""Checks every processes/<id>/process.json against processes/declaration.schema.json.

Usage: python tools/lint_declarations.py [processes-folder]
Prints one line per error and exits 1 if there is any.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "processes" / "declaration.schema.json"
TYPES = {"integer": int, "string": str, "array": list, "object": dict}


def check(value, rule, where="declaration"):
    """Errors of value, for the JSON Schema keywords the declaration schema uses, and only those."""
    if type(value) is not TYPES[rule["type"]]:  # not isinstance: true is not an integer
        return [f"{where}: must be of type {rule['type']}"]
    if isinstance(value, dict):
        errors = [f"{key}: missing field" for key in rule["required"] if key not in value]
        for key, item in value.items():
            if key in rule["properties"]:
                errors += check(item, rule["properties"][key], key)
            else:
                errors.append(f"{key!a}: unknown field")
        return errors
    if isinstance(value, list):
        errors = []
        if len(value) < rule.get("minItems", 0):
            errors.append(f"{where}: needs at least {rule['minItems']} item(s)")
        if rule.get("uniqueItems") and any(item in value[:i] for i, item in enumerate(value)):
            errors.append(f"{where}: holds a duplicate")
        for i, item in enumerate(value):
            errors += check(item, rule["items"], f"{where}[{i}]")
        return errors
    if "const" in rule and value != rule["const"]:
        return [f"{where}: {value!a} is not {rule['const']!a}"]
    if "enum" in rule and value not in rule["enum"]:
        return [f"{where}: {value!a} is not one of {', '.join(rule['enum'])}"]
    if "pattern" in rule and not re.fullmatch(rule["pattern"], value):
        return [f"{where}: {value!a} does not match {rule['pattern']}"]
    if "minLength" in rule and len(value) < rule["minLength"]:
        return [f"{where}: must not be empty"]
    return []


def lint(folder):
    """One line per error in the process folders of folder."""
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    lines = []
    for process in sorted(path for path in Path(folder).iterdir() if path.is_dir()):
        path = process / "process.json"
        if not path.is_file():
            lines.append(f"{path}: missing declaration")
            continue
        try:
            declaration = json.loads(path.read_text(encoding="utf-8"))
        except ValueError as error:
            lines.append(f"{path}: not UTF-8 JSON: {error}")
            continue
        errors = check(declaration, schema)
        if isinstance(declaration, dict):
            identifier = declaration.get("id", process.name)
            if identifier != process.name:
                errors.append(f"id: {identifier!a} is not the folder name {process.name!a}")
        lines += [f"{path}: {error}" for error in errors]
    return lines


def main(arguments):
    lines = lint(arguments[0] if arguments else ROOT / "processes")
    for line in lines:
        print(line)
    return 1 if lines else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
