---
name: agy-sprite
description: Generate or redo a 2D game sprite, sprite sheet or set of objects at one scale, pixel art included, with agy, the Antigravity CLI, from the project's own style document and palette. The agent runs agy headless; the prompt is committed next to the sprite. Also recolours, without agy, a pixel art sprite made with agy after a palette change.
---

# Sprite generation through agy

You write the prompt, run agy headless and commit the result, with no human step. It uses
the quota of the user's Antigravity subscription and needs no API key. Never ask for, read
or write a key, a token or an account detail.

Needs: agy, installed and signed in by the user ([process
requirements](../../README.md#what-each-process-needs)). Check that `agy` is on PATH first.

## 1. Read the project's style

Find the project's style document (art direction) and its palette file. Look in its design
docs, or ask the user where they are. If either is missing, ask the user to write it first:
never invent a style or a palette. With no user to ask, stop and report what is missing.
When the project has a style contract ([format](../../docs/style-contract.md)), take the
sprite's size on screen and the view from its kind there; without one, take them from the
style document as before.
The style document wins over a ticket or plan: when they disagree on the view angle or the
facing direction, report it before running agy.
When the style document or the contract (`pixelArt`) asks for pixel art, read [Pixel
art](#pixel-art) now: it changes steps 2, 3 and 5 and the sprite sheet.

## 2. Choose the paths

The files live in the project's own asset folder, with the same base name:

- `<asset folder>/<name>.png` or `<name>.jpg`: the sprite, with the extension of the file agy
  made (step 4);
- `<asset folder>/<name>.prompt.md`: the exact prompt that made it.

A still sprite of a project with a style contract has a kind: that of the kit plan entry being
made; without one, ask the user. With no user to ask, do not guess it: keep the files above,
skip the conversion and the check, and say so in your report. With a kind, the files are:

- `<asset folder>/<name>.agy.png` or `<name>.agy.jpg`: agy's image, at its own size. It is the
  one to give as a reference for later sprites and sheets;
- `<asset folder>/<name>.png`: the sprite the game uses, at the kind's size (step 5);
- `<asset folder>/<name>.prompt.md`.

Python 3.11+ and Pillow are needed then: check them before you run agy, and stop if one is
missing.

## 3. Write the prompt

Fill this template, replacing every `{...}`, and save it as `<name>.prompt.md`. Copy the
style rules and colours word for word from the project's files.

```markdown
Generate one 2D game sprite.

Subject: {what it is, its pose or state, the direction it faces}
Use in the game: {role}, shown about {width}x{height} pixels, so keep the shapes readable at that size.

Style (from {path of the style document}):
{the rules that apply to this sprite: view angle, shapes, outline weight and colour, shading, lighting}

Palette (from {path of the palette file}), use only these colours:
{one "#RRGGBB - use" line per colour}

Reference images, match their style and proportions: {paths from the project's root folder, never a bare file name: accepted sprites of the set, else of game images in its style (tiles, buildings, a capture), or "none"}

Composition: the whole subject, centred, one object only, no text, no frame, no ground or
cast shadow unless the style rules ask for one.
Background: one flat #ff00ff colour. A transparent PNG and an opaque JPEG on that colour
are both expected outcomes.
Not pixel art.
```

For pixel art, the lines of [Pixel art](#pixel-art) replace the last one, `Not pixel art.`; every
other style keeps it.

With `none`, agy draws a generic illustration that does not match the game: say so first. A
character must not resemble a famous one: change the clothes or colours of `Subject` that do.

## 4. Run agy headless

From the project's root folder, record the start time (`python` on Windows):

```
python3 "${CLAUDE_PLUGIN_ROOT}/processes/agy-sprite/scripts/fetch_image.py" --print-now
```

Then run agy yourself, with these instructions unchanged: each extra image uses the user's
quota.

```
agy -p "Follow the prompt in <asset folder>/<name>.prompt.md. Call your image generation tool exactly once: no variants, no edits, no retries. Run no shell command."
```

agy cannot save the image at a path you give it. Fetch the image written since `<time>` and
copy it to `<destination>` with its real extension (`python` on Windows). `<destination>` is
`<asset folder>/<name>`, or `<asset folder>/<name>.agy` for a still sprite with a kind (step 2):

```
python3 "${CLAUDE_PLUGIN_ROOT}/processes/agy-sprite/scripts/fetch_image.py" --since <time> <destination>
```

The script exits 1 if no image was written since `<time>`, or if more than one was written
(it lists the candidates with their times). Pass `--newest` only when the user states that
no other run was active. Otherwise, open each listed candidate and keep the one that matches
the prompt: rerun the script with `--brain <that candidate's folder>` if that folder holds
only that image, or copy the chosen file itself to `<destination>` with its
extension; if you cannot tell them apart, stop and report the list. An older file is
not the result of this run. Never draw a substitute yourself.

## When to stop

Stop, with no retry and no fallback, when:

- `agy` is not on PATH;
- the run fails, for quota or any other reason;
- the run ends and there is no new image file under `~/.gemini/antigravity-cli/brain/`.

Report which one, with agy's error message but no account detail, and that tgma (or the
user) should pick another process, such as code-drawn. Commit no sprite.

## 5. Convert, check and commit

For a still sprite with a kind (step 2), first turn agy's image into the sprite at the kind's
size, then check it (`python` on Windows):

```
python3 "${CLAUDE_PLUGIN_ROOT}/processes/agy-sprite/scripts/still.py" <asset folder>/<name>.agy.<png or jpg> <asset folder>/<name>.png <contract.json> --kind <kind>
python3 "${CLAUDE_PLUGIN_ROOT}/processes/setup/scripts/check_asset.py" <contract.json> <asset folder>/<name>.png --kind <kind>
```

`still.py` keys out the background, crops the subject and scales it as the sheet script does, to
the kind's `heightUnits` (else to its size). Commit only once both exit 0. When one does not,
commit nothing, and put the failing lines (exit 1) or the message (exit 2, usage error) in your
report. A `skip` line names a field the contract leaves undecided: report it too. Do not fill in
that field yourself, do not edit the image, and do not run agy again unless the user asks. Without a contract
or a kind, say in your report that there was no conversion and no check.

Commit the sprite, its `.agy` image if there is one and `<name>.prompt.md` together. If you
changed what you asked of agy before accepting the image, add those changes to the prompt file
first, so that the file alone describes the sprite.

The human or the playtester then compares it at display size with the style document, the
palette and the other sprites, which no script does. Say what differs, do not edit the image. The
only edit allowed is the one `steady.py` makes to a front or back walk ([Sprite sheet](#sprite-sheet)).

## Sprite sheet

An animation, such as a walk cycle, is one image holding all its frames, so that the
character stays the same from one frame to the next. Steps 1 to 5 apply, with what follows:
a sheet has no `.agy` image and `still.py` does not run on it. The script needs Python 3.11+
and Pillow: check them before you run agy, and stop if one is missing. For a standing character that
only breathes, ask for no sheet: see [Breathing loop](#breathing-loop-without-agy).

**Reference sprite.** Make and accept the character's still sprite first, and name it (its
`.agy` image when it has one) under `Reference images` in the sheet's prompt. agy changes the
proportions from one image to the next: when the still sprite's head is not as wide as the walk's
at game size, tell the user to use a passing frame of the strip as the idle image, one per
direction. The head-width item then holds once that frame replaces the idle image. In the front
and back views a passing frame has one foot lifted: say so when you propose it.

**Frame list.** In the step 3 template, ask for a sheet instead of one sprite, and replace
the `Composition` lines with these, one numbered entry per frame:

```text
One sprite sheet image: {N} frames of the same character in one horizontal row, evenly
spaced with a wide empty gap between them, same size, same scale, feet on the same baseline.
Exactly the character of the reference image, same view and facing direction in every frame.
Frames: {for a walk: 1 contact (right foot forward), 2 passing (legs together, body slightly
up), 3 contact (left foot forward), 4 passing}
No text, no frame borders, no ground, no shadow.
```

**Pose guide.** For a 4-frame side-view walk facing right, draw a free guide before you run
agy: one stick figure per cell, to fix the layout, the scale, the baseline and the poses. For
another animation, frame count or view, use none. `--heads` is the reference sprite's height
divided by the height of its head (about 2 for a chibi, 7 for a realistic character). Run it
with `python` on Windows:

```
python3 "${CLAUDE_PLUGIN_ROOT}/processes/agy-sprite/scripts/pose.py" <asset folder>/<name>.guide.png --size 1024 576 --frames 4 --heads <heads>
```

The script also takes `[--view side|front|back] [--arms]` (side and no arms by default).

Add these lines to the prompt, under the frame list. Do not name the guide under
`Reference images`: agy would copy its style.

```text
Pose guide, a second reference image: <asset folder>/<name>.guide.png. Copy its layout and
poses only: where each figure stands, its height, the shared baseline and how its legs are
placed (blue is the right leg, orange the left one). Draw nothing of the guide: no stick
figure and no line; its colours are only markers, the character keeps its own.
```

**Script.** After every sheet agy returns, run it before anything else (`python` on
Windows):

```
python3 "${CLAUDE_PLUGIN_ROOT}/processes/agy-sprite/scripts/sheet.py" <asset folder>/<name>.<png or jpg> <asset folder>/<name> --frames <N> --contract <contract.json> --kind <kind> --ground "#rrggbb" --walk
```

With a style contract and the sprite's kind (step 2), pass `--contract` and `--kind`: the strip,
its `.json` and the previews are then at the kind's size, with one ratio for all frames (the
tallest has the kind's height). Without a contract or a kind, pass `--height <pixels>` (the
character's height in the game) instead of both: nothing is converted and no check follows; say
so in your report. `--ground` is a ground colour of the
project's palette. Keep `--walk` for a 4-frame walk cycle only. The script keeps the alpha
of a transparent PNG or keys out flat magenta, cuts the frames on empty columns, aligns them
(same scale, feet on one baseline) and writes `<name>-frame1.png`..., `<name>-strip.png`,
`<name>-strip.json` and previews at x1 and x2 (`.gif` and `.png`). The game reads
`<name>-strip.json` instead of hard-coding the frame count and size. It prints one line per check and exits with 1 when
one fails; an invalid contract, an unknown kind or a field it needs that the contract leaves
undecided (`null`) is one line and exit 2, with nothing written: never fill in that field yourself.
It does not change the sheet. A long stride wider than the kind shrinks the whole strip: report
that the contract's kind is too narrow rather than editing anything.

**Steady a front or back walk.** agy redraws the head a little differently in each frame, so it
trembles in play. Once every check of `sheet.py` passes, give every frame the same head, before the
motion review (`python` on Windows):

```
python3 "${CLAUDE_PLUGIN_ROOT}/processes/agy-sprite/scripts/steady.py" <asset folder>/<name>-strip.png <asset folder>/<name>-strip.json <asset folder>/<name>-strip.png --head <rows> --idle <idle image at game size>.png
```

`--head` is the number of rows of the strip, from the top of the character, that hold the head and
that no arm or leg enters. The head of frame 1, or of `--frame <N>`, replaces the others and follows
the body of each frame by whole pixels, so the bob of the walk stays, and nothing changes below it.
Pass `--idle` only when the idle image and the strip are both at game size. The script prints both
head widths and exits 1 when they differ by more than 1 pixel, the strip being written all the same:
propose a passing frame of this strip as the idle image (*Reference sprite* above), never scale one.
After any other failure nothing is written: report the line.

Only the strip changes: the `-frame<N>.png` files and the previews of `sheet.py` keep the heads that
agy drew, so review the strip and tell the user not to use those. Leave a side view alone: the head
turns and leans with the stride, and the arms and legs cross the body, so there is no steady body to
place one head on, and a fixed head would look stuck on.

**Check the strip.** With a contract, once the motion review below holds, run on each strip
(`<name>-strip.png`, or `<name>-<row>-strip.png` for each row) (`python` on Windows):

```
python3 "${CLAUDE_PLUGIN_ROOT}/processes/setup/scripts/check_asset.py" <contract.json> <asset folder>/<name>-strip.png --kind <kind>
```

Commit only when every strip exits 0; else stop as below.

Keying takes purple and pink close to the silhouette for background colour, and no check
sees it: when the palette has such colours, compare the frames with the sheet before you
accept them.

**On a failed check, stop.** Run agy again only when the user asks, and commit nothing: each
run uses the user's quota. Look at the sheet and any previews, then report the printed line,
what you see and the change to the prompt you propose.

| Failed check | Meaning | Change to propose |
|---|---|---|
| `frames` | another number of frames, frames touching, a detached part, or a background that is neither transparent nor flat magenta (nothing is written) | ask again for `{N}` frames, one row, wider gaps, flat `#ff00ff` |
| `rows` | with `--rows`, something is drawn above or below the row, or a background as for `frames` (nothing is written) | ask again for one row and nothing else, flat `#ff00ff` |
| `height` | a frame is drawn at another scale (spread above 8%) | insist on the same size and scale in every frame |
| `colour` | a third of a frame (top, middle, bottom) no longer has the colours of frame 1 | name the part that changed and its colour, keep the reference image |
| `feet` | frames 1 and 3 are not wider at the feet than 2 and 4: wrong order or no stride | restate the frame list, contacts with legs apart, passings with legs together |

When the script cannot judge well (for example a jump that changes the height), say so and
let the user accept the sheet; do not edit the script or the frames to pass.

**Review the motion.** Once every check of `sheet.py` passes, render the review sheet from the
strip and look at it (`python` on Windows; do not commit it):

```
python3 "${CLAUDE_PLUGIN_ROOT}/processes/setup/scripts/motion_sheet.py" <asset folder>/<name>-strip.png <asset folder>/<name>-strip.json <temporary>.png --ground "#rrggbb"
```

Answer each item of the [motion checklist](../code-drawn/motion-checklist.md) in your report,
naming the item and the frames. With a contract the strip is at the game's size, as is
`<asset folder>/<name>-x1.png`; without one the strip is at the sheet's scale, so answer
"Silhouette readable at 1x" from `<name>-x1.png`, which is at game size.

An item that does not hold is a failed check (stop as above), but the user may accept the sheet;
with no user to answer, commit nothing. Never edit a frame: the only exception is `steady.py`, run as
above on a front or back walk. `check_frames.py` does not apply: an
anti-aliased image cannot pass it.

agy often draws a two-pose walk that passes `feet` (frame 3 with the legs of 1, frame 4 with
those of 2). It does not hold, and propose no rewording, pose guide or frame reference for it:
three runs failed.

When every item holds, commit the sheet, its prompt, the pose guide if there is one and the
`<asset folder>/<name>/` folder. If `steady.py` ran, commit its command with the project too (for
instance in its README): its `--head` and `--frame` values are written nowhere else.

### A walk in several directions

A character seen from above or at three-quarter often walks down, up, left and right. Make one
sheet per direction, each as described above, with what follows.

**Before the first run of agy:**

1. Take the directions from the user or the style document, never from a default. With no user to
   answer, make only those that the ticket or plan names; if it names none, stop and report it.
2. If both `left` and `right` are wanted, ask whether one may mirror the other. It saves one image,
   but everything on one side of the body changes side: a bag or a weapon, a parting, and the
   light when it comes from one side. With no user to answer, do not mirror, and say so in your
   report. To mirror, draw `right` (the pose guide exists only for it) and mirror `left`.
3. Tell the user how many images this needs: one per drawn direction (a mirrored one is free),
   plus the still sprite if it is not made yet.

**Files.** Each drawn direction has its own folder, so that all the strips share one `<name>`:
`<asset folder>/<direction>/<name>.<png or jpg>`, with its `<name>.prompt.md` and, for `right`, its
`<name>.guide.png` next to it. Use these paths in step 4.

**Then, one direction at a time**, starting with the one the still sprite faces if it is wanted:

1. Write the prompt. The first sheet has the still sprite as its reference image. Every later one
   has the still sprite and the first accepted sheet. Replace the line `Exactly the character of
   the reference image, ...` with these, keeping only the `View` line of this direction:

   ```text
   Exactly the character of the reference images: same height, proportions, clothes and colours.
   Only the side we see changes, and it is the same in every frame. The camera angle stays the one
   of the style rules.
   View: from the side, walking to the {right or left} of the image.
   View: from the front, walking toward the camera. The face and the front of the clothes are
   visible. The character's right side is on the LEFT of the image: {what is worn or carried on one
   side, and the side of the image it is on}. The legs do not spread sideways: on a contact, the
   foot that steps forward is nearer the camera, so slightly lower and larger, and the other one
   slightly higher and smaller. On a passing, the legs are together and one foot is lifted.
   View: from behind, walking away from the camera. The face is not visible: draw the back of the
   head and of the clothes. The character's right side is on the RIGHT of the image: {what is worn
   or carried on one side, and the side of the image it is on}. The legs do not spread sideways: on
   a contact, the foot that steps forward is farther from the camera, so slightly higher and
   smaller, and the other one slightly lower and larger. On a passing, the legs are together and
   one foot is lifted.
   ```

   For a front or back view, also write `the lowest foot of each frame on the same baseline` in
   place of `feet on the same baseline`.
2. Run agy (step 4), then the script, with `--height <pixels>` in place of `--contract` and `--kind`
   as above when there is no contract (`python` on Windows):

   ```
   python3 "${CLAUDE_PLUGIN_ROOT}/processes/agy-sprite/scripts/sheet.py" <asset folder>/<direction>/<name>.<png or jpg> <asset folder>/<name> --frames 4 --contract <contract.json> --kind <kind> --ground "#rrggbb" --walk --rows <direction>
   ```

   For `right`, add `--mirror left=right` only if the user accepted the mirror: it also writes the
   left walk. The files are named `<asset folder>/<name>/<name>-<direction>-strip.png` and so on.
   `--walk` checks the feet of `left` and `right` only, and prints `skipped` for the others.
3. Steady the front and back strips, then review the motion and check each new strip as above, the
   mirrored one included.
4. Compare the directions: open the `<asset folder>/<name>/<name>-<direction>-x1.png` of every
   direction made so far. No script does it, as each sheet has its own scale. A difference in
   height, head width, proportions, clothes or colours is a failed check. A side walk smaller than
   the others often means that its stride is wider than the kind: report the kind as too narrow.
5. Only when all this passes, commit the direction (its folder and its files in
   `<asset folder>/<name>/`), then go on to the next one. On a failed check, stop as above: the
   directions already accepted stay, and a bad one is redone alone. Report the directions that are
   still missing.

With a contract, all the strips have one frame size, the kind's. Without one, each strip keeps the
scale of its own sheet: say so, and that the game must read the size in each `-strip.json`.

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

For pixel art, the prompt also takes the lines of [Pixel art](#pixel-art), and the script refuses
`--height` with its contract: cut without it, then convert each `<object>.png` with `pixel_grid.py`,
as described there. Give `--grid`, not `--block`, which can lose the last column of so tight a cut:
its columns are the width of the PNG minus 2, divided by the size of a drawn block in the sheet (the
sheet's width divided by the columns of its canvas), rounded; the same with the height for its rows.

## Pixel art

agy draws each pixel of the art as a block of image pixels, and `pixel_grid.py` turns each block
into exactly one pixel, in the palette's colours. [code-drawn](../code-drawn/SKILL.md#pixel-art)
makes pixel art too. This way looks richer, but uses agy quota and keeps a committed image;
`code-drawn` is exact, free and replayed from a script. When the project has not chosen, give the
user both and let them choose; with no user to ask, go on here only if the ticket or plan names
this process.

**One pixel size.** Every asset of a project has the same pixel size: one drawn block is one
pixel of the game. Never scale an asset to fit, and do not use the output of `still.py` or
`sheet.py`, which scale: `pixel_grid.py` replaces them. An asset at another size is drawn again.

Python 3.11+ and Pillow are always needed, and a still sprite always has its `.agy` image (step 2),
with or without a contract. Its size, in drawn pixels, is the kind's, else the one the style
document gives; without either, ask, or stop and report it. The script stands the subject on the
bottom edge, so a `centre` kind (an icon) is for `code-drawn`.

**Prompt.** In place of `Not pixel art.`, write:

```text
True low-resolution pixel art: the whole image is a canvas of {columns} x {rows} pixels, enlarged
with hard square edges. Every drawn pixel is one square block of the same size. The subject is
{width} x {height} of these pixels. The finest details and the steps of a curve are ONE pixel:
never draw with blocks of 2 x 2 equal pixels. Flat clusters of colour, no blur, no
anti-aliasing, no half pixels, no gradients.
```

The subject must fit its kind with one empty pixel on the left, the right and the top. For a new
character, also give an accepted one (its `.agy` image or sheet) under `Reference images`, and ask
for its size of pixel, height and proportions.

**Guide image.** A prompt alone does not fix the size of a pixel. For a building or another large
object, first draw a free guide: an accepted character at its real size, beside a plain block
where the object goes, on the canvas of the prompt. Save this as `<asset folder>/<name>.guide.py`,
with your own canvas, boxes and character (the numbers are those of one example):

```python
"""Guide for agy: the place and size of the building, beside the character. Not a game asset."""
from pathlib import Path

from PIL import Image, ImageDraw

CANVAS = (256, 192)  # in drawn pixels, with the proportions of the image asked of agy
GROUND = 176  # the row under the feet of the character and the foot of the wall


def draw(palette):
    image = Image.new("RGBA", CANVAS, "#ff00ff")
    pen = ImageDraw.Draw(image)
    pen.rectangle((24, 48, 163, 112), fill="#8a8a8a")  # roof
    pen.rectangle((30, 113, 157, GROUND - 1), fill="#c8c8c8")  # front wall
    pen.rectangle((78, 124, 109, GROUND - 1), fill="#5a5a5a")  # door
    with Image.open(Path(__file__).with_name("hero.png")) as sheet:
        hero = sheet.convert("RGBA").crop((0, 0, 48, 64))  # the first frame, never resized
    image.alpha_composite(hero, (200, GROUND - hero.height))
    return image
```

`draw.py` writes it enlarged, each drawn pixel an exact 8x8 block (`python` on Windows):

```
python3 "${CLAUDE_PLUGIN_ROOT}/processes/code-drawn/scripts/draw.py" <asset folder>/<name>.guide.py <palette.json> <temporary>.png --preview <asset folder>/<name>.guide.png --scale 8
```

Look at the guide, then put these lines in the prompt in place of the `Composition` ones:

```text
Reference image <asset folder>/<name>.guide.png is the LAYOUT and the PIXEL GRID: a canvas of
{columns} x {rows} pixels enlarged with hard square edges. Repaint this same canvas. Keep the
character exactly as it is: same place, same size, same pixels. Replace the grey block by
{the object}, at exactly the same place and size: {what each grey part is}. Its pixels are exactly
as big as the character's. Do not enlarge it. Nothing else: no text, no ground, no shadow on the
ground.
```

agy keeps the grid, but may still draw the object larger than its block: leave room around it.

**Convert,** in place of `still.py` (`python` on Windows). With a guide, `--grid` is its canvas, and
`--columns` the number of columns to keep from the left, up to an empty one between the object and
the character, who is there for scale only:

```
python3 "${CLAUDE_PLUGIN_ROOT}/processes/agy-sprite/scripts/pixel_grid.py" <asset folder>/<name>.agy.<png or jpg> <asset folder>/<name>.png <palette.json> --size <width>x<height> --grid <columns>x<rows> --columns <N>
```

Without a guide, leave `--columns` out, and give `--block <LOW>-<HIGH>` in place of `--grid` when
agy did not keep the canvas you asked for: the size range of a drawn block in image pixels, read
on the image (one pixel of the outline), such as `8-10`. Then run `check_asset.py` as in step 5.

**Sprite sheet.** Run `sheet.py` as above, but to a temporary folder: only its checks count here.
Then write the strip from the sheet itself:

```
python3 "${CLAUDE_PLUGIN_ROOT}/processes/agy-sprite/scripts/pixel_grid.py" <asset folder>/<name>.<png or jpg> <asset folder>/<name>-strip.png <palette.json> --size <width>x<height> --block <LOW>-<HIGH> --frames <N> --head <rows>
```

`--size` is that of one frame, and `--head` the number of rows, from the top, that hold the head
and that no arm or leg enters: it keeps the frames aligned. Write `<asset folder>/<name>-strip.json`
next to it, with your numbers:

```json
{"image": "<name>-strip.png", "frames": 4, "frameWidth": 48, "frameHeight": 64, "frameMs": 150}
```

Steady a front or back walk as above. When its outline has one colour and changes thickness between
frames, add `--outline <palette.json> <entry>`, with the palette entry of that colour: it removes the
old outline, up to 2 pixels thick, and draws one of 1 pixel around every frame. An outline in several
shades would get a second line around it: leave the option out. Pass the same option for the front and
the back.

Check the strip and review its motion as above (the strip is at the game's size: there is no
`-x1.png`). Also run `check_frames.py`, which does apply here, and treat a defect as a failed
check:

```
python3 "${CLAUDE_PLUGIN_ROOT}/processes/setup/scripts/check_frames.py" <asset folder>/<name>-strip.png <asset folder>/<name>-strip.json <palette.json>
```

For several directions, name the strips `<name>-<direction>-strip.png`. No script writes a
mirrored one: when the user accepts a mirror, the game flips the strip as it draws it.

**When `pixel_grid.py` refuses** (exit 1, one `FAIL` line, nothing written), first correct its
options, which is free: the canvas, the block size, the column. If the image itself is at fault,
commit nothing, report the line and propose a change, but run agy again only when the user asks:

| Failed check | Change to propose |
|---|---|
| `grid` | no regular grid: give a guide, or an accepted asset as the reference of the pixel size |
| `coarse` | drawn in 2x2 blocks, twice too coarse: give an accepted asset as the reference, "drawn exactly as finely" |
| `background` | ask again for flat `#ff00ff` |
| `columns`, `frames` | the subject is missing or touches its neighbour: ask for wider gaps |
| `size` | the subject is larger than its kind: ask for its size again, or let the user enlarge the kind. Never scale it |

**Commit** agy's image, the prompt, the guide and its script if there is one, the result and, for a
strip, its `.json`. Commit the `pixel_grid.py` command, and the `steady.py` one if it ran, with the
project too (for instance in its README): run on the committed image with the same palette, they
rebuild the asset for free, to the same pixels. After a palette change, recolour the asset instead, as below.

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
any other animation, with `motion_sheet.py` and the checklist as in [Sprite sheet](#sprite-sheet). When
an item does not hold, change the rows or the depth and run the script again, which is free. Run
`check_frames.py` on pixel art only and, with a contract, `check_asset.py` on the strip. Commit the
strip, its `.json` and the command; run it again when the still sprite changes.

## Recolour pixel art after a palette change

When only colours of the palette changed, do not generate a pixel art sprite again: that spends
the user's quota and gives another drawing. Recolour it, without agy. It applies to a PNG, a sprite
or a strip, whose pixels are all colours of the old palette, as `scripts/pixel_grid.py` writes it.
It does not apply to images that are not pixel art, such as those `still.py` and `sheet.py` make:
their gradients are not palette colours, so redo them as below. Redo a pixel art sprite too when its
drawing must change.

Get the palette as it was when the sprite was made, for instance `git show <commit>:<palette.json>`
saved in a temporary file. Then, for each sprite (`python` on Windows):

```
python3 "${CLAUDE_PLUGIN_ROOT}/processes/agy-sprite/scripts/recolour.py" <sprite>.png <old palette.json> <new palette.json> <sprite>.png
```

Each colour becomes the new colour of the palette entry with the same name; the alpha and the shape
stay, so a strip's `.json` stays valid. On exit 1 nothing is written and one line says why: a pixel
off the old palette, an entry in use that the new palette lacks (renamed or removed) or gives another
alpha, or two entries that shared one old colour and no longer do. Report that line and do not edit
the image. Run it once per palette change: the result has the new colours, not the old ones.

With a style contract and a kind, run `check_asset.py` as in step 5 and commit only once it exits 0.
Copy the new colours into `<name>.prompt.md`, for a later redo. agy's own image keeps the old
colours: do not convert it again with the new palette, recolour the sprite.

## Redo an asset in the same style

1. Open the committed `<name>.prompt.md`.
2. Change only what must change, usually `Subject`. If the style document or the palette
   changed, copy the new rules and colours in.
3. Never give the current sprite as a reference: step 4 replaces it. Before the first run
   of this redo, copy it (its `.agy` image when it has one) once to
   `<asset folder>/<name>.previous.png` (or `.previous.jpg`, matching its extension; replace
   any older copy) and put that path under `Reference images`, or give another accepted
   sprite there.
4. Run step 4. If the new extension differs, delete the old image it replaces. Then run step 5
   and commit, with every reference image the prompt names.

For a new sprite of the same set, start from the prompt of an accepted one and give that
sprite as a reference: a new run gives the same style, not the same pixels.
