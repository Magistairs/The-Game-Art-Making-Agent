---
name: agy-sprite
description: Generate or redo a 2D game sprite (not pixel art) with agy, the Antigravity CLI, from the project's own style document and palette. The agent runs agy headless; the prompt is committed next to the sprite.
---

# Sprite generation through agy

You write the prompt, run agy headless and commit the result, with no human step. It uses
the quota of the user's Antigravity subscription and needs no API key. Never ask for, read
or write a key, a token or an account detail.

Needs: agy installed and signed in by the user (see the
[process requirements](../../README.md#what-each-process-needs)). agy is optional: check that `agy` is on
PATH before anything else. If it is not, stop (see **When to stop**).

**Not verified yet:** that a headless `agy -p` run can write an image file has not been
checked. Always check that the file is there.

## 1. Read the project's style

Find the project's style document (art direction) and its palette file. Look in its design
docs, or ask the user where they are. If either is missing, ask the user to write it first:
never invent a style or a palette. With no user to ask, stop and report what is missing.

## 2. Choose the paths

Both files live in the project's own asset folder, with the same base name:

- `<asset folder>/<name>.png`: the sprite;
- `<asset folder>/<name>.prompt.md`: the exact prompt that made it.

## 3. Write the prompt

Fill this template and save it as `<name>.prompt.md`. Replace every `{...}`. Copy the
style rules and colours word for word from the project's files: agy must not have to guess
them.

```markdown
Generate one 2D game sprite as a PNG image and save it as {path of the .png}.

Subject: {what it is, its pose or state, the direction it faces}
Use in the game: {role}, shown about {width}x{height} pixels, so keep the shapes readable at that size.

Style (from {path of the style document}):
{the rules that apply to this sprite: view angle, shapes, outline weight and colour, shading, lighting}

Palette (from {path of the palette file}), use only these colours:
{one "#RRGGBB - use" line per colour}

Reference images, match their style and proportions: {paths of accepted sprites, or "none"}

Composition: the whole subject, centred, one object only, no text, no frame, no ground or
cast shadow unless the style rules ask for one. Transparent background; if that is not
possible, one flat background colour that is not in the palette.
Not pixel art.
```

## 4. Run agy headless

From the project's root folder, run agy yourself:

```
agy -p "Follow the prompt in <asset folder>/<name>.prompt.md"
```

Then check that this run wrote the image at `<asset folder>/<name>.png`. On a redo the old
sprite is already there: a file that did not change means no image was written. Never draw
a substitute yourself.

## When to stop

Stop, with no retry and no fallback, when:

- `agy` is not on PATH;
- the run fails, for quota or any other reason;
- the run ends and there is no new image file at `<asset folder>/<name>.png`.

Report which of these happened, with agy's error message but no account detail, and say
that tgma (or the user) should pick another process, such as the code-drawn one. Do not
commit a sprite.

## 5. Commit and check

Commit `<name>.png` and `<name>.prompt.md` together. If you changed what you asked of agy
before accepting the image, add those changes to the prompt file first, so that the file
alone describes the sprite.

The human or the playtester then checks the sprite; no PR check does. They compare it with
the style document, the palette and the other sprites, at its display size. Generated
colours and backgrounds are often approximate: say what differs, do not edit the image here.

## Redo an asset in the same style

1. Open the committed `<name>.prompt.md`.
2. Change only what must change, usually `Subject`. If the style document or the palette
   changed, copy the new rules and colours in.
3. Never give `<name>.png` as a reference: the run overwrites it. Before the first run of
   this redo, copy it once to `<asset folder>/<name>.previous.png` (replacing an older copy)
   and put that path under `Reference images`, or give another accepted sprite there.
4. Run step 4, then commit the sprite, the prompt and every reference image it names.

For a new sprite of the same set, start from the prompt of an accepted one and give that
sprite as a reference. A new run gives the same style, not the same pixels.
