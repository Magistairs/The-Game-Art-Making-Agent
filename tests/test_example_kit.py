import importlib.util
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "examples" / "kit"

spec = importlib.util.spec_from_file_location(
    "check_asset_kit", ROOT / "processes" / "setup" / "scripts" / "check_asset.py")
check_asset = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_asset)


def readme_commands():
    """The arguments of each "python ..." line of the kit's README."""
    lines = (KIT / "README.md").read_text(encoding="utf-8").splitlines()
    return [shlex.split(line)[1:] for line in lines if line.startswith("python ")]


def pixels(path):
    with Image.open(path) as image:
        return image.size, image.convert("RGBA").tobytes()


class TestExampleKit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """Replays the README on a copy of the kit without its pictures."""
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        root = Path(folder.name)
        shutil.copytree(ROOT / "processes", root / "processes")
        cls.kit = root / "examples" / "kit"
        shutil.copytree(KIT, cls.kit, ignore=shutil.ignore_patterns("*.png", "*.gif"))
        cls.results = [
            (command, subprocess.run([sys.executable, *command], cwd=cls.kit,
                                     capture_output=True, text=True))
            for command in readme_commands()
        ]

    def test_readme_commands_draw_and_pass_every_check(self):
        for command, result in self.results:
            self.assertEqual(result.returncode, 0, f"{command}\n{result.stdout}{result.stderr}")
        # Every frame of the walk is a character too.
        contract, palette = check_asset.read_contract(self.kit / "contract.json")
        kind = contract["kinds"]["character"]
        with Image.open(self.kit / "hero-walk.png") as sheet:
            self.assertEqual(sheet.size, (4 * 16, 4 * 24))
            for top in range(0, sheet.height, 24):
                for left in range(0, sheet.width, 16):
                    frame = sheet.crop((left, top, left + 16, top + 24))
                    failed = [c for c in check_asset.check(contract, palette, kind, frame) if not c[0]]
                    self.assertEqual(failed, [], (left, top))
        self.assertTrue((self.kit / "hero-walk.gif").exists())

    def test_committed_pictures_are_what_the_scripts_draw(self):
        # Pixel bytes, not file bytes: the PNG compression may differ between OSes.
        drawn = sorted(path.name for path in self.kit.glob("*.png"))
        self.assertIn("scene.png", drawn)
        for name in drawn:
            with self.subTest(name=name):
                self.assertTrue((KIT / name).exists(), f"{name} is not committed")
                self.assertEqual(pixels(KIT / name), pixels(self.kit / name))


if __name__ == "__main__":
    unittest.main()
