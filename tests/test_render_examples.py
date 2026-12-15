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
            outputs = [examples / name for name in (
                "explosion/explosion.png", "explosion/explosion.json", "explosion/explosion.gif",
                "potion/potion.png",
                "pixel-potion/pixel-potion.png", "pixel-potion/pixel-potion-preview.png")]
            for output in outputs:
                output.unlink()
            # A folder the script does not know is rendered from its render.json alone.
            shutil.copytree(examples / "potion", examples / "added")
            outputs.append(examples / "added" / "potion.png")
            run = render(examples)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertEqual([output for output in outputs if not output.is_file()], [])
            (examples / "potion" / "palette.json").write_text("{}", encoding="utf-8")
            self.assertNotEqual(render(examples).returncode, 0)
