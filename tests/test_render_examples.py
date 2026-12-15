import json
import shutil
import subprocess
import sys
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
                "courier/courier-walk.png", "courier/courier-walk.json", "courier/courier-walk.gif",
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

    def test_rig_walk_renders_a_strip_that_passes_the_frame_checks(self):
        with tempfile.TemporaryDirectory() as folder:
            examples = Path(folder) / "examples"
            shutil.copytree(ROOT / "examples" / "rig-walk", examples / "rig-walk")
            outputs = [examples / "rig-walk" / name for name in ("base.png", "walk.png", "walk.json")]
            for output in outputs:
                output.unlink(missing_ok=True)
            run = subprocess.run(
                ["pwsh", "-NoProfile", "-File", str(ROOT / "tools" / "render-examples.ps1"),
                 "-Examples", str(examples)], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertEqual([output for output in outputs if not output.is_file()], [])
            walk = examples / "rig-walk"
            checked = subprocess.run(
                [sys.executable, str(ROOT / "processes" / "setup" / "scripts" / "check_frames.py"),
                 str(walk / "walk.png"), str(walk / "walk.json"), str(walk / "palette.json")],
                capture_output=True, text=True)
            self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)

    def test_refuses_an_agy_process_before_running_anything(self):
        with tempfile.TemporaryDirectory() as folder:
            examples = Path(folder) / "examples"
            # A valid folder sorts first: its output must not exist, as nothing ran.
            shutil.copytree(ROOT / "examples" / "potion", examples / "a-first")
            (examples / "a-first" / "potion.png").unlink()
            (examples / "b-agy").mkdir()
            (examples / "b-agy" / "render.json").write_text(json.dumps(
                {"commands": [["processes/agy-sprite/scripts/still.py"]]}), encoding="utf-8")
            run = subprocess.run(
                ["pwsh", "-NoProfile", "-File", str(ROOT / "tools" / "render-examples.ps1"),
                 "-Examples", str(examples)], capture_output=True, text=True)
            self.assertNotEqual(run.returncode, 0)
            self.assertIn("agy process refused", run.stdout + run.stderr)
            self.assertFalse((examples / "a-first" / "potion.png").exists())
