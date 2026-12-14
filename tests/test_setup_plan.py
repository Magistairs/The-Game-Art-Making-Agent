import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "processes" / "setup" / "scripts" / "plan.py"

HERO = "| yes | hero | sprite | 32x32 | code-drawn | skin, ink | The hero, side view. |"
COIN = "| no | coin | icon | 16x16 | none | gold | A coin. |"


class TestSetupPlan(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        (self.folder / "palette.json").write_text(
            '{"skin": "#ffccaa", "ink": "#000000", "gold": "#ffcc00"}', encoding="utf-8")

    def run_script(self, command, *rows):
        self.text = "\n".join([
            "# Asset kit plan", "",
            "Style document: style.md. Palette: palette.json.", "",
            "| Done | Name | Kind | Size | Process | Colours | Description |",
            "|---|---|---|---|---|---|---|",
            *rows, "",
            "Notes | after the table.", ""])
        self.plan = self.folder / "plan.md"
        self.plan.write_text(self.text, encoding="utf-8")
        return subprocess.run([sys.executable, str(SCRIPT), command, str(self.plan)],
                              capture_output=True, text=True, encoding="utf-8")

    def assert_reported(self, row, name, fault):
        result = self.run_script("check", HERO, row)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        lines = result.stdout.splitlines()
        self.assertEqual(len(lines), 1, result.stdout)
        self.assertTrue(lines[0].startswith(f"{name}: "), lines[0])
        self.assertIn(fault, lines[0])

    def test_valid_plan_passes_and_is_not_rewritten(self):
        # A second table after the kit table is not part of it.
        result = self.run_script("check", HERO, COIN, "", "| Term | Meaning |", "|---|---|")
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
        missing = subprocess.run([sys.executable, str(SCRIPT), "next", str(self.folder / "no.md")],
                                 capture_output=True, text=True)
        self.assertEqual(missing.returncode, 2, missing.stderr)

    def test_next_prints_the_first_row_not_done(self):
        # The blank line a hand edit left between two rows does not end the table.
        result = self.run_script("next", HERO, "", COIN, COIN.replace("coin", "gem"))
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
