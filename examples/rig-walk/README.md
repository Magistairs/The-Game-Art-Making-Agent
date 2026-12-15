# A rigged walk

A courier seen from the right side, walking in place in 6 frames of 32x38, made by the
[rig process](../../processes/rig/SKILL.md).

| File | What it is |
|---|---|
| `base.py` | Draws the base drawing `base.png`: the parts side by side, without outline. |
| `palette.json` | The colours. |
| `rig.json` | The parts, their pivots, parents, draw order, the two legs' ends and the 4 drawings of each foot. |
| `poses.json` | The 6 poses: arm angles, ankle targets, the drawing of each foot and the bob. |

## Make the strip and the GIF

`render.json` declares the first two commands below, so `./tools/render-examples.ps1` writes
`base.png`, `walk.png` and `walk.json`. By hand, from this folder (`python3` instead of
`python` on Linux):

```
python ../../processes/code-drawn/scripts/draw.py base.py palette.json base.png --palette-only
python ../../processes/rig/scripts/rig.py base.png rig.json poses.json palette.json walk.png --preview walk.gif --ground "#88a868"
```

The first writes `base.png`; the second writes the strip `walk.png`, its frame data
`walk.json` and `walk.gif`, the walk enlarged 8 times on a grass green.

Review sheet (frames, silhouettes and onion skin; `--track` follows a pixel):

```
python ../../processes/setup/scripts/motion_sheet.py walk.png walk.json walk-motion.png --ground "#88a868"
```
