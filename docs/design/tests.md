# Tests

| Kind | Used | Why | Command |
|---|---|---|---|
| Unit | yes | declaration lint; the code-drawn fixtures (coin, shaded character) are re-drawn and compared to their reference pixel hashes; the pixel-art example (`examples/pixel-potion/`) re-draws byte-identical and uses only palette colours or full transparency; `draw.py --preview` enlarges every pixel and leaves the PNG unchanged, `--version` names Python and Pillow, output folders are created, and a bad palette, a missing colour, a missing `draw()` or a non-image result each give one line and exit code 2; `draw.py --palette-only` accepts palette colours and full transparency, and writes nothing on an off-palette pixel; an animation writes its strip, frame data (byte-identical on re-run) and looping GIF, each failing frame check and the palette check of the strip write nothing, and a bad `FRAMES`, `FRAME_MS` or a GIF without `--ground` gives one line; `redraw.py` reports changed, unchanged, failed and skipped assets on a temporary project, writes nothing with `--check` or for a `palette-only` asset with an off-palette pixel, writes an animation's strip and frame data (failing a failed frame check or a GIF preview), and the committed `examples/` PNGs and frame data match their scripts; the `plugin install` lines of every doc match the plugin manifests; every local link and image of the docs exists; the `setup` skill and declaration are found; `setup`'s `check.py` reports present, missing and too old prerequisites and which processes can run, from faked lookups, and runs without Pillow; `setup`'s shade script builds known colours, adds them to a palette without replacing any, and checks that each set of shades rises in relative luminance with enough contrast; the `agy-sprite` skill asks agy for one image and no shell command; the declarations alone, skipping those with an empty `assetKinds`, select `code-drawn` and `transition-tiles` for "no external tool"; `fetch_image.py` copies the one image written since a given time from a fake agy folder and fails on none or several; the sprite sheet script cuts, aligns and checks sheets drawn in the test, removes an earlier run's files and anchors a frame with an empty top third, and writes a `<name>-strip.json` that matches the strip, byte-identical on re-run; the pose guide script draws one walking figure per cell on a shared baseline, in proportions that follow its height in heads, byte-identical on re-run, front and back views and side-view arms are drawn (front and back refuse other than 4 frames), and the skill gives the guide to agy for layout and poses only; and `agy-tiles`' script cuts a generated grid into tiles, a gradient square fails its seam score before and passes after but still fails on evenness, a brightness ramp passes the seam score but fails on evenness, bad arguments are refused before anything is written, and a too-small cell fails (no agy call), and `tiles.py check` passes a checkerboard tile, fails a hard edge, writes sharp 3x3 previews without changing the tiles, and refuses a tile that is not square or not readable with exit 2 and nothing written; `transition-tiles`' script puts the upper ground in the corners of each tile's bits, keeps the two inputs as tiles 0 and 15, matches every pair of edges, repeats byte for byte from its seed, adds no colour with `--pixel-art`, and refuses tiles of different sizes or not square; `contract.py` accepts the fixture contract with one line per kind, and reports a missing field (every one but `heightUnits`), a wrong value, an unknown field, a palette not in the setup form and a file that is not a JSON object, each as one line starting with its field (or the path), exit 1; `setup`'s `plan.py` reports each fault of a kit plan and prints its next entry; `check_asset.py` passes and fails each of its checks on small images drawn in the test, and exits 2 on a usage error; `kit_check.py` passes a coherent kit, fails a building at half scale, an asset without the outline of its kind and one off the palette, and gives one error line for a missing file or an unknown kind; `asset_data.py` writes the data file of a character, a building with a footprint and a strip, byte-identical on re-run, and writes nothing on an error; `scene.py` gives a picture of the map's size times the scale, byte-identical on re-run, places bottom-centre, centre, data-file and strip anchors on their cell, draws the lower object in front, and writes nothing on an error; `contact_sheet.py` lays out a grid of equal cells on the ground colour, skips previews and intermediate outputs, gives the same bytes for the same folder, fails on an empty one, and prints size, opaque colours and palette share; the plugin icon matches what `tools/icon.py` draws; both manifests name the author, the marketplace has a description, and no `CLAUDE.md` sits at the plugin root; the functional run compares outputs by pixel content and reports a missing or damaged one; the newest version section in `CHANGELOG.md` matches the version in `.claude-plugin/plugin.json`; `CONTRIBUTING.md` and `SECURITY.md` stay under their line limits, the README links `CONTRIBUTING.md`, and its licence quote is the `LICENSE`'s own text | `./tools/test.ps1` (the only form agents may run) |
| Integration | no | the processes are independent scripts; nothing to integrate yet | |
| Real play tests | yes, as functional tests | a test project re-runs each unattended process with `backend: none` (never one that calls agy) and compares the output to a reference | `.venv/bin/python tests/functional/run.py` (`.venv/Scripts/python.exe` on Windows), playtester only |
| Screenshots or captures | no | outputs are images already, compared directly | |
| UI tests | no | no UI | |

## When the full suite runs

Unit tests run on every PR (`toolchain.test`). GitHub Actions also runs them on every PR and
push to `main`, on Linux and Windows with Python 3.10 and 3.14
(`.github/workflows/test.yml`); a separate CI-only job (agents never run it) runs `claude plugin
validate .` on Linux, with a pinned Claude Code version, to check the plugin and marketplace manifests.
Functional runs belong to the playtester (table above).
Processes with a human step or a backend (agy) are checked by the human, never in a PR: no
test or CI job calls agy.

## Image outputs in unit tests

No unit test compares against a committed PNG (two exceptions below). A test renders its
fixture into a temporary folder and compares the SHA-256 of the raw pixels (`image.tobytes()`,
plus size and mode) with a hash kept as text in the repository. A missing reference fails the
test: a test never skips. Every script takes an explicit seed when it uses randomness.

The exceptions are `tests/test_icon.py` (the plugin icon, `.claude-plugin/icon.png`, is the
file under test, so its pixels are compared with what `tools/icon.py` draws) and
`redraw.py --check` on `examples/`, which fails when an example no longer matches its script
(pixels, not bytes).

The functional run is not a unit test: it compares pixels with the images committed in
`tests/functional/project/`.

An image a doc shows (the README examples) is committed with its script and palette, or, for
an agy example, with its prompt file: `tests/test_plugin.py` fails on a local link or image
that does not exist, and on a `plugin install` line that does not match the manifests.
Unattended runs cannot render
any committed image, doc images and the plugin icon included (`toolchain.allow` has only
`./tools/test.ps1`): a ticket that adds or changes one is done in an interactive session, or
split so that its runner part commits no rendered image.
