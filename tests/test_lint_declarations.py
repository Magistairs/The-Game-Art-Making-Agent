import subprocess
import sys
import unittest
from pathlib import Path

from tools.lint_declarations import lint

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures" / "declarations"


class TestLintDeclarations(unittest.TestCase):
    def test_fixtures_give_one_line_per_error_and_a_failing_exit(self):
        run = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "lint_declarations.py"), str(FIXTURES)],
            capture_output=True, text=True)
        self.assertEqual(run.returncode, 1, run.stderr)
        self.assertEqual(run.stdout.splitlines(), [
            f"{FIXTURES / 'cost-per-use' / 'process.json'}: "
            "cost: 'per-use' is not one of free, subscription-quota",
            f"{FIXTURES / 'missing-field' / 'process.json'}: formatVersion: missing field",
            f"{FIXTURES / 'missing-field' / 'process.json'}: replay: missing field",
            f"{FIXTURES / 'wrong-version' / 'process.json'}: formatVersion: 2 is not 1",
        ])

    def test_real_processes_pass(self):
        self.assertEqual(lint(ROOT / "processes"), [])


if __name__ == "__main__":
    unittest.main()
