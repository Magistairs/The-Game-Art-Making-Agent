## Sheet of several objects

Ask for one image of several different still objects (props, buildings, inhabitants) when they belong
to the same set and their sizes must agree: agy draws them at one scale, in one style, for the quota
of one image. Keep to about eight, as each one gets fewer pixels of the image. Make alone an object
that needs a guide image or the finest details. Steps 1 to 4 apply, with `<name>` the name of the
sheet, and no `.agy` image of the sheet. Check Python 3.11+ and Pillow before you run agy.

**Prompt.** In the step 3 template, ask for a sheet instead of one sprite, list the objects under
`Subject`, and replace the `Composition` lines with these:

```text
One image with {N} different objects, all drawn at the same scale, in {R} horizontal rows.
Row 1, from left to right: {object, with its size compared with the others}; {object}; ...
Row 2, from left to right: ...
A wide empty gap, at least a tenth of the image, between any two objects, between the rows and
around the edges of the image. No object overlaps, touches or stands behind another one. Every part
of an object (flag, smoke, sign) touches it or stays very close to it.
Draw each object once and nothing else: no text, no label, no frame, no ground, no shadow.
```

**Cut.** Give the names in the order of the prompt: row by row from the top, from left to right
(`python` on Windows):

```
python3 "${CLAUDE_PLUGIN_ROOT}/processes/agy-sprite/scripts/objects.py" <asset folder>/<name>.<png or jpg> <asset folder>/<name> --names <object> <object> ... --height <object>=<pixels> --contract <contract.json>
```

It removes the background as `sheet.py` does, finds the objects from the empty space between them and
writes `<object>.png` for each, cropped to it with one empty pixel on every side. `--height` is the
height in the game of one object, from the style document: all the others follow at the same ratio.
Without it nothing is scaled. Leave `--contract` out when the project has none.

When the objects have kinds in the style contract, leave `--height` out and name them
`<object>.agy`: each `<object>.agy.png` is then the image of a still sprite with a kind, so run both
commands of step 5 on each. The kinds' `heightUnits` then give their sizes, not the sheet.

Look at every PNG before you commit: the script counts the objects but cannot tell that two of them
changed places. Commit the sheet, its prompt and the objects together.

**On exit 1, stop** as for a sprite sheet: nothing is written, and one line gives the number of
objects found. First check your list of names against the sheet, which is free. Fewer found: two
objects are too close, so ask for wider gaps. More found: a part is drawn too far from its object, or
agy drew something else. One object that touches the edge: the background is neither transparent nor
flat `#ff00ff`, or an object is cut by the edge.

For pixel art, the prompt also takes the lines of [Pixel art](pixel.md), and the script refuses
`--height` with its contract: cut without it, then convert each `<object>.png` with `pixel_grid.py`,
as described there. Give `--grid`, not `--block`, which can lose the last column of so tight a cut:
its columns are the width of the PNG minus 2, divided by the size of a drawn block in the sheet (the
sheet's width divided by the columns of its canvas), rounded; the same with the height for its rows.
