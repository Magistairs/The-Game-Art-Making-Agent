# Stack

## Choice

**Python 3.10+ with Pillow 12.1.1**, scripts run from the plugin's skills. Chosen by the
owner on 2026-12-12 over two Node options:

| Option | For | Against |
|---|---|---|
| Node 20+, `@resvg/resvg-wasm` + `pngjs` | no native module, same runtime as tgma | WASM slower than native in Node ([resvg-js](https://github.com/thx/resvg-js)) |
| Node + `sharp` | one library for everything | native binaries, Windows status unverified |
| **Python + Pillow** (chosen) | mature image operations (alpha, palette quantization, resize, drawing) | every user must install Python |

What it cannot do: Pillow does not rasterize SVG. Code-drawn processes draw with
`PIL.ImageDraw` directly; adding SVG would need a new dependency (through `/tgma:tech`).

Risk accepted: the plugin's audience is broad, and every user must install Python 3.10+
and Pillow. The README and the setup assistant check and say so.

## Toolchain

- **install**: `pwsh -File tools/install.ps1` creates `.venv/` and runs
  `pip install --require-hashes --no-deps --only-binary :all: -r requirements.txt`.
  `requirements.txt` pins each package with the hashes of its wheels (CPython 3.10-3.14,
  Linux, Windows, macOS): it downloads nothing that file does not declare and builds no
  source package. A fresh worktree runs it first.
- **test**: `./tools/test.ps1` (never `pwsh -File`, which agent permissions do not match)
  runs `unittest` with the `.venv` Python; a failed test exits non-zero.
- **build, headless, capture, serve, play**: `null` (a plugin has no build or game).
- Machine prerequisites: `python3` 3.10+ with `venv` (Debian/Ubuntu: `python3-venv`),
  and `pwsh` 7 for contributors only (users of the plugin need Python and Pillow, not
  `pwsh`; see the README).
- Distribution `claude-plugin`: the marketplace entry in this repository; nothing to build.

## Test strategy

- Unit: `unittest` in `tests/`, run by `toolchain.test` on every PR: the declaration lint
  and each post-processing script on small fixture images in `tests/fixtures/`.
- Functional: a test project re-runs only the unattended processes with `backend: none`
  (never one that calls agy) and compares each output to a committed reference (playtester
  only, never per PR).
- Determinism: every script takes an explicit seed when it uses randomness, and writes
  PNG without timestamps (Pillow's `save` adds none), so outputs compare byte for byte.

## Rules for the implementer

- Scripts live in `processes/<id>/scripts/`, run with the `.venv` Python, and use only
  the standard library and Pillow.
- A new dependency is never installed by an agent: list it under `## New dependencies`.
- Never edit `requirements.txt` hashes by hand.
- Paths with `pathlib`, no shell calls: scripts must run on Linux and Windows.

## Known pitfalls

- Debian/Ubuntu ship Python without `ensurepip`: `python3 -m venv` fails until
  `python3-venv` is installed.
- On Windows, Pillow's wheel contains native `.pyd` files; Smart App Control may flag them
  (unverified).
