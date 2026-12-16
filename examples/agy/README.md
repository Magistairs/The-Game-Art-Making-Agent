# Illustrated mercenary

Made with Antigravity, by the [agy-sprite process](../../processes/agy-sprite/SKILL.md), on
2026-12-13, for a game. The style and palette in the prompts come from that game's own design docs.
A new run of the same prompt gives the same style, not the same image.

| Image | What it is |
|---|---|
| [realistic.png](realistic.png) | The detailed version, a transparent PNG from Antigravity ([prompt](realistic.prompt.md)). |
| [reference.png](reference.png) | The same mercenary asked for chunkier, side view ([prompt](reference.prompt.md)). |
| [walk-sheet.jpg](walk-sheet.jpg) | A 4-frame walk cycle drawn in one image, with `reference.png` as reference ([prompt](walk-sheet.prompt.md)). |
| [walk.gif](walk.gif) | The preview of that walk. |

Antigravity returned the sheet as a JPEG on a flat magenta background. The preview was made by a
one-off Pillow step; the process now does it with
[`sheet.py`](../../processes/agy-sprite/scripts/sheet.py), which keys out the magenta, cuts the
frames, aligns them on their feet and checks them.
