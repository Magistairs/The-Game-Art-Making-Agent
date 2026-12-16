import contextlib
import copy
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "processes" / "setup" / "scripts" / "contract.py"
FIXTURE = ROOT / "tests" / "fixtures" / "contract"

# Cases call main() in-process: only the command line contract needs a new interpreter.
spec = importlib.util.spec_from_file_location("contract", SCRIPT)
contract_script = importlib.util.module_from_spec(spec)
spec.loader.exec_module(contract_script)


def run_contract(path, real=True):
    if real:
        return subprocess.run([sys.executable, str(SCRIPT), str(path)], capture_output=True, text=True)
    # main() reconfigures stdout, which a StringIO cannot do.
    out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
    err = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = contract_script.main(Path(path))
    out.seek(0)
    return subprocess.CompletedProcess([], code, out.read(), err.getvalue())


class TestContract(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        shutil.copy(FIXTURE / "palette.json", self.folder)
        self.valid = json.loads((FIXTURE / "contract.json").read_text(encoding="utf-8"))

    def run_text(self, text, real=False):
        path = self.folder / "contract.json"
        path.write_text(text, encoding="utf-8")
        return run_contract(path, real)

    def assert_problems(self, result, *fields):
        """One line per problem, each starting with the name of its field."""
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(result.stderr, "")
        lines = result.stdout.splitlines()
        self.assertEqual([line.split(": ")[0] for line in lines], list(fields), result.stdout)

    def test_valid_contract_prints_one_line_per_kind(self):
        result = run_contract(FIXTURE / "contract.json")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual([line.split(": ")[0] for line in result.stdout.splitlines()],
                         ["character", "building", "icon"])
        # No outline, and a kind name the output encoding lacks (a Windows pipe).
        self.valid["outline"] = {"colour": None, "width": 0}
        self.valid["kinds"] = {"木": self.valid["kinds"]["icon"]}
        with mock.patch.dict(os.environ, {"PYTHONIOENCODING": "cp1252"}):
            result = self.run_text(json.dumps(self.valid), real=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.split(": ")[0], "\\u6728")

    def test_every_field_but_height_units_is_required(self):
        places = [((), name) for name in self.valid]
        places += [(("outline",), name) for name in ("colour", "width")]
        places += [(("kinds", "icon"), name) for name in ("size", "anchor")]
        for parents, name in places:
            field = ".".join((*parents, name))
            with self.subTest(field=field):
                contract = copy.deepcopy(self.valid)
                target = contract
                for parent in parents:
                    target = target[parent]
                del target[name]
                self.assert_problems(self.run_text(json.dumps(contract)), field)

    def test_each_wrong_value_names_its_field(self):
        icon = ("kinds", "icon")
        cases = [
            (("view",), "isometric"),
            ((*icon, "anchor"), "top-left"),
            ((*icon, "size"), [16]),
            ((*icon, "size"), [16, 0]),
            ((*icon, "size"), [16, 1.5]),
            ((*icon, "size"), [True, 16]),
            (("ground",), "sand"),
            (("outline", "colour"), "sand"),
            (("outline", "width"), -1),
            (("pixelArt",), "yes"),
            (("unit",), 0),
            ((*icon, "heightUnits"), 0),
            (("palette",), "absent.json"),
            (("palette",), str(FIXTURE / "palette.json")),
        ]
        for keys, value in cases:
            field = ".".join(keys)
            with self.subTest(field=field, value=value):
                contract = copy.deepcopy(self.valid)
                target = contract
                for key in keys[:-1]:
                    target = target[key]
                target[keys[-1]] = value
                self.assert_problems(self.run_text(json.dumps(contract)), field)

    def test_ground_tile_field(self):
        icon = self.valid["kinds"]["icon"]  # 16x16 with unit 16
        for value in (True, False):
            icon["groundTile"] = value
            result = self.run_text(json.dumps(self.valid))
            self.assertEqual(result.returncode, 0, result.stdout)
        icon["groundTile"] = "yes"
        self.assert_problems(self.run_text(json.dumps(self.valid)), "kinds.icon.groundTile")
        icon["groundTile"] = True
        self.valid["kinds"]["character"]["groundTile"] = True  # 16x24
        self.assert_problems(self.run_text(json.dumps(self.valid)), "kinds.character.size")

    def test_several_problems_give_one_line_each(self):
        self.valid["view"] = "isometric"
        self.valid["ground"] = "sand"
        self.assert_problems(self.run_text(json.dumps(self.valid), real=True), "view", "ground")

    def test_unknown_field_is_an_error(self):
        self.valid["grond"] = "grass"
        self.valid["kinds"]["icon"]["heightUnit"] = 1
        self.assert_problems(self.run_text(json.dumps(self.valid)), "grond", "kinds.icon.heightUnit")

    def test_palette_not_in_the_setup_form_is_an_error(self):
        for text in ("{not json", '["#112233"]', '{"grass": "green"}'):
            with self.subTest(palette=text):
                (self.folder / "palette.json").write_text(text, encoding="utf-8")
                self.assert_problems(self.run_text(json.dumps(self.valid)), "palette")

    def test_invalid_json_is_one_line(self):
        for text in ("{not json", "[]"):
            with self.subTest(text=text):
                result = self.run_text(text)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertEqual(result.stderr, "")
                self.assertEqual(len(result.stdout.splitlines()), 1, result.stdout)
                self.assertIn("contract.json", result.stdout)


if __name__ == "__main__":
    unittest.main()
