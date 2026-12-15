---
name: transition-tiles
description: Build by script the 16 transition tiles of a corner-based set (grass against sand...) from two existing seamless ground tiles of a top-down or 3/4 map, code-drawn pixel art included. Free, unattended, replayable, no agy. It makes no ground tile itself.
---

# Transition tiles

A script builds the tiles where two grounds meet from the two tiles themselves: same pixels,
so they match by construction. It needs Python 3.11+ and Pillow, and no other tool.

It takes two seamless square tiles of one size: drawn by code
([code-drawn](../code-drawn/SKILL.md)) or cut by [agy-tiles](../agy-tiles/SKILL.md).

From the project's root folder (`python` on Windows):

```
python3 "${CLAUDE_PLUGIN_ROOT}/processes/transition-tiles/scripts/transitions.py" <lower.png> <upper.png> <output folder> --name <name> [--pixel-art] [--seed N]
```

It writes `<name>-transitions.png` (tile `n` has the upper ground in the corners whose bit is
set: 1 top-left, 2 top-right, 4 bottom-left, 8 bottom-right), `<name>-transitions.json` and
`<name>-transitions-preview.png`. Use `--pixel-art` for pixel art: no colour is added.
Another `--seed` draws another border.

The JSON file also holds a `recipe` (the two tile paths relative to it, the seed, the pixel-art
option): after a palette change, the [code-drawn](../code-drawn/SKILL.md) batch command
(`redraw.py`) builds the set again from its new tiles, with no preview map. Build a set made
before this once more with this command to give it a recipe; until then the batch lists it as
`skipped`. Keep the tiles and the output folder on one drive (Windows): the recipe needs a
relative path.

Look at the preview map next to the project's style document. Commit the sheet and the JSON
file with the two tiles and the command, not the preview.
