import contextlib
import importlib.util
import io
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "processes" / "setup" / "scripts"
SCRIPT = SCRIPTS / "plan.py"
CONTRACT = ROOT / "tests" / "fixtures" / "contract"

# Cases call main() in-process: only the command line contract needs a new interpreter.
# contract_sizes imports check_asset by name.
sys.path.insert(0, str(SCRIPTS))
spec = importlib.util.spec_from_file_location("plan", SCRIPT)
plan_script = importlib.util.module_from_spec(spec)
spec.loader.exec_module(plan_script)


def run_plan(command, path, real=False):
    if real:
        return subprocess.run([sys.executable, str(SCRIPT), command, str(path)],
                              capture_output=True, text=True, encoding="utf-8")
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = plan_script.main(command, path)
    return subprocess.CompletedProcess([], code, out.getvalue(), err.getvalue())

HERO = "| yes | hero | sprite | 32x32 | code-drawn | skin, ink | The hero, side view. |"
COIN = "| no | coin | icon | 16x16 | none | gold | A coin. |"


class TestSetupPlan(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        (self.folder / "palette.json").write_text(
            '{"skin": "#ffccaa", "ink": "#000000", "gold": "#ffcc00"}', encoding="utf-8")

    def run_script(self, command, *rows, header="", real=False):
        self.text = "\n".join([
            "# Asset kit plan", "",
            "Style document: style.md. Palette: palette.json.", header, "",
            "| Done | Name | Kind | Size | Process | Colours | Description |",
            "|---|---|---|---|---|---|---|",
            *rows, "",
            "Notes | after the table.", ""])
        self.plan = self.folder / "plan.md"
        self.plan.write_text(self.text, encoding="utf-8")
        return run_plan(command, self.plan, real)

    def assert_reported(self, row, name, fault):
        result = self.run_script("check", HERO, row)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        lines = result.stdout.splitlines()
        self.assertEqual(len(lines), 1, result.stdout)
        self.assertTrue(lines[0].startswith(f"{name}: "), lines[0])
        self.assertIn(fault, lines[0])

    def test_valid_plan_passes_and_is_not_rewritten(self):
        # A second table after the kit table is not part of it.
        result = self.run_script("check", HERO, COIN, "", "| Term | Meaning |", "|---|---|",
                                 real=True)
        self.assertEqual((result.returncode, result.stdout), (0, ""), result.stderr)
        self.assertEqual(self.plan.read_text(encoding="utf-8"), self.text)

    def test_row_without_seven_cells(self):
        self.assert_reported("| no | gem | icon | 16x16 | none | gold |", "gem", "7 cells")

    def test_empty_name(self):
        row = "| no |  | icon | 16x16 | none | gold | A gem. |"
        self.assert_reported(row, "row 2", "Name is empty")
        result = self.run_script("next", HERO, row, COIN)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertNotIn("kind:", result.stdout)

    def test_name_that_is_not_a_plain_base_name(self):
        for name in ("../x", "a b", "x$(id)", "-x"):
            with self.subTest(name=name):
                row = f"| no | {name} | icon | 16x16 | none | gold | A gem. |"
                self.assert_reported(row, name, "not a plain file name")
                result = self.run_script("next", HERO, row)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertNotIn("kind:", result.stdout)

    def test_done_other_than_yes_or_no(self):
        self.assert_reported("| done | gem | icon | 16x16 | none | gold | A gem. |", "gem", "Done")

    def test_kind_outside_the_five(self):
        self.assert_reported("| no | gem | tile | 16x16 | none | gold | A gem. |", "gem", "kind")

    def test_size_not_two_positive_integers(self):
        self.assert_reported("| no | gem | icon | 16x0 | none | gold | A gem. |", "gem", "size")

    def test_unknown_process(self):
        self.assert_reported("| no | gem | icon | 16x16 | code-drawm | gold | A gem. |", "gem",
                             "unknown process")

    def test_process_without_the_kind(self):
        self.assert_reported("| no | gem | icon | 16x16 | agy-sprite | gold | A gem. |", "gem",
                             "does not make icons")

    def test_colour_missing_from_the_palette(self):
        self.assert_reported("| no | gem | icon | 16x16 | none | gold, #ff0000 | A gem. |", "gem",
                             "#ff0000")

    def test_two_rows_with_the_same_name(self):
        self.assert_reported("| no | hero | sprite | 32x32 | none | ink | Again. |", "hero",
                             "same name")

    def test_unreadable_plan_or_palette_exits_2(self):
        (self.folder / "palette.json").unlink()
        self.assertEqual(self.run_script("check", HERO).returncode, 2)
        missing = run_plan("next", self.folder / "no.md")
        self.assertEqual(missing.returncode, 2, missing.stderr)

    def check_with_contract(self, *rows):
        """check on a plan that names a copy of the fixture contract."""
        for name in ("contract.json", "palette.json"):
            shutil.copy(CONTRACT / name, self.folder)
        return self.run_script("check", *rows, header="Contract: contract.json")

    def test_contract_kinds_are_accepted(self):
        # agy-tiles does not make characters: with a contract only the process's name is checked.
        result = self.check_with_contract(
            "| no | hero | character | 16x24 | agy-tiles | ink | The hero. |",
            "| no | inn | building | 48x64 | none | stone | An inn. |")
        self.assertEqual((result.returncode, result.stdout), (0, ""), result.stderr)

    def test_kind_not_in_the_contract(self):
        result = self.check_with_contract("| no | gem | sprite | 16x16 | none | ink | A gem. |")
        self.assertEqual((result.returncode, result.stdout), (
            1, "gem: kind 'sprite' is not a kind of the contract (character, building, icon)\n"),
            result.stderr)

    def test_size_other_than_the_contract_one(self):
        result = self.check_with_contract("| no | inn | building | 48x48 | none | ink | An inn. |")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        [line] = result.stdout.splitlines()
        self.assertTrue(line.startswith("inn: "), line)
        self.assertIn("48x48", line)
        self.assertIn("48x64", line)

    def test_bad_contract_exits_2(self):
        for text in (None, "{not json", '{"kinds": {}}'):
            with self.subTest(contract=text):
                if text is not None:
                    (self.folder / "contract.json").write_text(text, encoding="utf-8")
                result = self.run_script("check", HERO, header="Contract: contract.json")
                self.assertEqual(result.returncode, 2, result.stdout)
                self.assertEqual(len(result.stderr.splitlines()), 1, result.stderr)

    def test_next_prints_the_first_row_not_done(self):
        # The blank line a hand edit left between two rows does not end the table.
        result = self.run_script("next", HERO, "", COIN, COIN.replace("coin", "gem"), real=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "name: coin", "kind: icon", "size: 16x16", "process: none", "colours: gold",
            "description: A coin."])
        # A broken row before it is not skipped over.
        result = self.run_script("next", "| no | gem |", COIN)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("gem: 2 cells", result.stdout)

    def test_next_on_a_finished_plan(self):
        result = self.run_script("next", HERO)
        self.assertEqual((result.returncode, result.stdout), (0, "all done\n"), result.stderr)


if __name__ == "__main__":
    unittest.main()
