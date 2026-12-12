---
name: agy-sprite
description: Generate or redo a 2D game sprite (not pixel art) with agy, the Antigravity CLI, from the project's own style document and palette. The human runs the prompt in agy; the prompt is committed next to the sprite.
---

# Sprite generation through agy

You prepare the prompt, the human runs it in agy, you commit the result. It uses the quota
of the human's Antigravity subscription and needs no API key. Never ask for, read or write
a key, a token or an account detail.

Needs: agy installed and signed in by the human (see
[antigravity.google](https://antigravity.google)). If they do not have it, say so and stop:
choose another process.

## 1. Read the project's style

Find the project's style document (art direction) and its palette file. Look in its design
docs, or ask the user where they are. If either is missing, ask the user to write it first:
never invent a style or a palette.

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

## 4. Human step: run it in agy

Ask the human to start `agy` in the project's root folder and to enter:

```
Follow the prompt in <asset folder>/<name>.prompt.md
```

If agy saves the image elsewhere, they copy it to `<asset folder>/<name>.png`. Wait for
them: do not draw a substitute yourself.

## 5. Commit and check

Commit `<name>.png` and `<name>.prompt.md` together. If the human asked agy for changes
before accepting the image, add those changes to the prompt file first, so that the file
alone describes the sprite.

The human or the playtester then checks the sprite; no PR check does. They compare it with
the style document, the palette and the other sprites, at its display size. Generated
colours and backgrounds are often approximate: say what differs, do not edit the image here.

## Redo an asset in the same style

1. Open the committed `<name>.prompt.md`.
2. Change only what must change, usually `Subject`. If the style document or the palette
   changed, copy the new rules and colours in.
3. Add the current `<name>.png`, or another accepted sprite, under `Reference images`.
4. Run step 4 again and commit both files over the old ones.

For a new sprite of the same set, start from the prompt of an accepted one and give that
sprite as a reference. A new run gives the same style, not the same pixels.
