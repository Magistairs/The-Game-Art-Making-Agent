"""Redraws every code-drawn asset of a project and reports which files changed.

Usage: python redraw.py <project folder> [--check]

A drawing script is found by a line of its docstring, with paths relative to the project
folder (quote a path that holds spaces), of the form
`draw: palette=<path> output=<path> [preview=<path>] [scale=N] [palette-only]`.
palette-only means what draw.py --palette-only means: an asset with an off-palette pixel fails.

A script that defines draw() without that line is listed as skipped and is never run.
--check writes nothing and fails when an asset would change.
"""
import argparse
import ast
import io
import os
import re
import shlex
import sys
from pathlib import Path

from PIL import Image

import draw

KEYS = {"palette", "output", "preview", "scale"}
FORMAT = "draw: palette=<path> output=<path> [preview=<path>] [scale=N] [palette-only]"


def python_files(project):
    """The project's .py files, without hidden folders and virtual environments."""
    for folder, folders, files in os.walk(project):
        folders[:] = sorted(name for name in folders if not name.startswith(".")
                            and not Path(folder, name, "pyvenv.cfg").exists())
        for name in sorted(files):
            if name.endswith(".py"):
                yield Path(folder, name)


def inspect(script):
    """(its draw: lines, whether it is a drawing script), read without running it."""
    source = script.read_bytes()
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        if re.search(rb"^\s*draw:", source, re.MULTILINE):
            raise
        return [], False
    lines = re.findall(r"^\s*draw:(.*)$", ast.get_docstring(tree) or "", re.MULTILINE)
    defines_draw = any(isinstance(node, ast.FunctionDef) and node.name == "draw" for node in tree.body)
    return lines, defines_draw


def parse(line):
    values = {}
    for word in shlex.split(line):
        key, separator, value = word.partition("=")
        flag = word == "palette-only"
        if key in values or not (flag or (separator and value and key in KEYS)):
            raise ValueError("bad draw: line at '{}', expected {}".format(word, FORMAT))
        values[key] = value
    if "palette" not in values or "output" not in values:
        raise ValueError("the draw: line needs palette= and output=")
    return values


def update(image, path, check):
    """Whether the image's pixels differ from the file's; writes it if so, unless check."""
    encoded = io.BytesIO()
    image.save(encoded, "PNG")
    try:
        with Image.open(path) as old, Image.open(encoded) as new:
            old, new = old.convert("RGBA"), new.convert("RGBA")
            same = old.size == new.size and old.tobytes() == new.tobytes()
    except (OSError, SyntaxError):  # missing or unreadable: Pillow raises both
        same = False
    if not same and not check:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(encoded.getvalue())
    return not same


def redraw(project, script, line, check):
    """Draws one asset: (changed or unchanged, its output path)."""
    values = parse(line)
    scale = draw.positive(values.get("scale", "8"))
    image = draw.render(script, project / values["palette"])
    if "palette-only" in values:
        found = draw.off_palette(image, draw.load_palette(project / values["palette"]))
        if found:  # raised before anything is written
            rgb, (_, (x, y)) = max(found.items(), key=lambda item: item[1][0])
            total = sum(count for count, _ in found.values())
            raise draw.DrawError("{} off-palette {}, e.g. #{} at ({}, {})".format(
                total, "pixel" if total == 1 else "pixels", bytes(rgb).hex(), x, y))
    changed = update(image, project / values["output"], check)
    if "preview" in values:
        changed |= update(draw.enlarge(image, scale), project / values["preview"], check)
    return "changed" if changed else "unchanged", values["output"]


def main(project, check=False):
    count = dict.fromkeys(("changed", "unchanged", "failed", "skipped"), 0)
    for script in python_files(project):
        name = script.relative_to(project).as_posix()
        try:
            lines, defines_draw = inspect(script)
            if not lines and not defines_draw:
                continue
            if not lines:
                status, text = "skipped", "{}: no draw: line, add to its docstring: {}".format(name, FORMAT)
            elif len(lines) > 1:
                raise ValueError("more than one draw: line")
            else:
                status, text = redraw(project, script, lines[0], check)
        except (Exception, SystemExit) as error:  # one broken script must not stop the batch
            # A DrawError already reads as draw.py's own one-line message.
            reason = str(error) if isinstance(error, draw.DrawError) else "{}: {}".format(type(error).__name__, error)
            reason = " ".join(reason.split())
            status, text = "failed", "{}: {}".format(name, reason)
        count[status] += 1
        print(status, text, flush=True)
    print(", ".join("{} {}".format(number, status) for status, number in count.items()))
    return 1 if count["failed"] or (check and count["changed"]) else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("project", type=Path, help="the folder the paths of the draw: lines start from")
    parser.add_argument("--check", action="store_true", help="write nothing, fail when an asset would change")
    arguments = parser.parse_args()
    if not arguments.project.is_dir():
        parser.error("not a folder: {}".format(arguments.project))
    sys.exit(main(arguments.project, arguments.check))
