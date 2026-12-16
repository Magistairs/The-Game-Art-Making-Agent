"""Run a script of the repository like `python script args`, without starting an interpreter."""
import contextlib
import io
import runpy
import subprocess
import sys
from pathlib import Path
from unittest import mock


def run_script(script, *arguments, real=False, cwd=None):
    """Return a CompletedProcess. In process, the `__main__` block of the script runs, so the
    script's own argument parsing and error handling are under test. `real=True` starts an
    interpreter, for the cases where the process itself is under test."""
    script = Path(script)
    arguments = [str(argument) for argument in arguments]
    if real:
        return subprocess.run([sys.executable, str(script), *arguments], cwd=cwd,
                              capture_output=True, text=True, encoding="utf-8")
    # Scripts reconfigure stdout, which a StringIO cannot do.
    out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
    err = io.StringIO()
    code = 0
    with mock.patch.object(sys, "argv", [str(script), *arguments]), \
            mock.patch.object(sys, "path", [str(script.parent), *sys.path]), \
            contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            runpy.run_path(str(script), run_name="__main__")
        except SystemExit as exit:
            code = exit.code
            if code is not None and not isinstance(code, int):
                print(code, file=sys.stderr)
                code = 1
    out.seek(0)
    return subprocess.CompletedProcess([str(script), *arguments], code or 0, out.read(), err.getvalue())
