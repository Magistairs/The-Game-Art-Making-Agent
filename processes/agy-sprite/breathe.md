## Breathing loop without agy

An idle animation where the character only breathes needs no sheet and no quota: make it from the
accepted still sprite, smooth or pixel art, at its size in the game and on a transparent background
(the `.png` of `still.py` or `pixel_grid.py`, not the `.agy` image). Ask agy for a sheet only when
something else must move. `python` on Windows:

```
python3 "${CLAUDE_PLUGIN_ROOT}/processes/setup/scripts/breathe.py" <asset folder>/<name>.png <asset folder>/<name>-idle.png --head <rows> --chest <rows> [--depth <pixels>]
```

Its options, and how to choose them, are in
[code-drawn](../code-drawn/SKILL.md#breathing-loop-from-a-still-character). Review the motion as for
any other animation, with `motion_sheet.py` and the checklist as in [Sprite sheet](sheet.md). When
an item does not hold, change the rows or the depth and run the script again, which is free. Run
`check_frames.py` on pixel art only and, with a contract, `check_asset.py` on the strip. Commit the
strip, its `.json` and the command; run it again when the still sprite changes.
