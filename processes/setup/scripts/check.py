"""Prints which prerequisites are present and which processes can run.

Usage: python check.py

Exit code 0 when Python and Pillow are fine, 1 otherwise; agy is optional. It installs
nothing and runs no other program. Standard library only at import time, and no syntax newer
than the oldest Python it may have to call too old.
"""
import json
import os
import shutil
import sys
from pathlib import Path

PROCESSES = Path(__file__).resolve().parents[2]
NEEDS = (3, 10)
# The commands of the README; index 0 is Linux, 1 is Windows.
INSTALL_PYTHON = ("sudo apt install python3 python3-venv",
                  "Python from https://www.python.org/downloads/")
INSTALL_PILLOW = (INSTALL_PYTHON[0] + " && python3 -m venv .venv && . .venv/bin/activate && pip install pillow",
                  r"py -m venv .venv; .venv\Scripts\Activate.ps1; pip install pillow")
INSTALL_AGY = "see https://antigravity.google"


def pillow_version():
    try:
        from PIL import Image  # fails when the native part is broken
    except ImportError:
        return None
    return Image.__version__


def report(python_version, pillow, which, windows):
    """The lines to print and the exit code. `which` is a PATH search, such as shutil.which."""
    lines = []

    def item(name, state, install=None):
        lines.append("{}: {}".format(name, state))
        if install:
            lines.append("  install: " + install)

    python_ok = python_version >= NEEDS
    found = ".".join(map(str, python_version))
    needs = ".".join(map(str, NEEDS))
    if python_ok:
        item("python", "ok ({})".format(found))
    else:
        item("python", "too old ({}, needs {})".format(found, needs), INSTALL_PYTHON[windows])
    if pillow:
        item("pillow", "ok ({})".format(pillow))
    else:
        item("pillow", "missing", INSTALL_PILLOW[windows])
    if which("agy"):
        item("agy", "ok")
    else:
        item("agy", "missing (optional)", INSTALL_AGY)

    for path in sorted(PROCESSES.glob("*/process.json")):
        declaration = json.loads(path.read_text(encoding="utf-8"))
        missing = []
        if (path.parent / "scripts").is_dir():
            if not python_ok:
                missing.append("python {}+".format(needs))
            if not pillow and declaration["assetKinds"]:  # setup is never blocked on Pillow
                missing.append("pillow")
        backend = declaration["backend"]
        if backend != "none" and not which(backend):
            missing.append(backend)
        item(declaration["id"],
             "cannot run ({})".format(", ".join(missing)) if missing else "can run")
    return lines, 0 if python_ok and pillow else 1


if __name__ == "__main__":
    lines, code = report(tuple(sys.version_info[:3]), pillow_version(), shutil.which,
                         windows=os.name == "nt")
    print("\n".join(lines))
    sys.exit(code)
