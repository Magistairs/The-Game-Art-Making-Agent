import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class RenderExamplesTest(unittest.TestCase):
    def test_renders_declared_commands_and_fails_on_a_failure(self):
        def render(examples):
            return subprocess.run(
                ["pwsh", "-NoProfile", "-File", str(ROOT / "tools" / "render-examples.ps1"),
                 "-Examples", str(examples)], capture_output=True, text=True)

        with tempfile.TemporaryDirectory() as folder:
            examples = Path(folder) / "examples"
            shutil.copytree(ROOT / "examples", examples)
            output = examples / "explosion" / "explosion.gif"
            output.unlink()
            run = render(examples)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertTrue(output.is_file())
            (examples / "potion" / "palette.json").write_text("{}", encoding="utf-8")
            self.assertNotEqual(render(examples).returncode, 0)
