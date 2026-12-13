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

## 1. Read the project's style

Find the project's style document (art direction) and its palette file. Look in its design
docs, or ask the user where they are. If either is missing, ask the user to write it first:
never invent a style or a palette. With no user to ask, stop and report what is missing.

## 2. Choose the paths

Both files live in the project's own asset folder, with the same base name:

- `<asset folder>/<name>.png` or `<name>.jpg`: the sprite, with the extension of the file agy
  made (step 4);
- `<asset folder>/<name>.prompt.md`: the exact prompt that made it.

## 3. Write the prompt

Fill this template and save it as `<name>.prompt.md`. Replace every `{...}`. Copy the
style rules and colours word for word from the project's files: agy must not have to guess
them.

```markdown
Generate one 2D game sprite.

Subject: {what it is, its pose or state, the direction it faces}
Use in the game: {role}, shown about {width}x{height} pixels, so keep the shapes readable at that size.

Style (from {path of the style document}):
{the rules that apply to this sprite: view angle, shapes, outline weight and colour, shading, lighting}

Palette (from {path of the palette file}), use only these colours:
{one "#RRGGBB - use" line per colour}

Reference images, match their style and proportions: {paths of accepted sprites, or "none"}

Composition: the whole subject, centred, one object only, no text, no frame, no ground or
cast shadow unless the style rules ask for one.
Background: one flat #ff00ff colour. A transparent PNG and an opaque JPEG on that colour
are both expected outcomes.
Not pixel art.
```

## 4. Run agy headless

From the project's root folder, note the time, then run agy yourself, with these
instructions unchanged: each extra image uses the user's quota.

```
agy -p "Follow the prompt in <asset folder>/<name>.prompt.md. Call your image generation tool exactly once: no variants, no edits, no retries. Run no shell command."
```

agy cannot save the image at a path you give it. Find it as the newest `*.png` or `*.jpg`
under `~/.gemini/antigravity-cli/brain/` written after the run started, and copy it to
`<asset folder>/<name>.png` or `<name>.jpg`, keeping its real extension. An older file is
not the result of this run. Never draw a substitute yourself.

## When to stop

Stop, with no retry and no fallback, when:

- `agy` is not on PATH;
- the run fails, for quota or any other reason;
- the run ends and there is no new image file under `~/.gemini/antigravity-cli/brain/`.

Report which of these happened, with agy's error message but no account detail, and say
that tgma (or the user) should pick another process, such as the code-drawn one. Do not
commit a sprite.

## 5. Commit and check

Commit the sprite and `<name>.prompt.md` together. If you changed what you asked of agy
before accepting the image, add those changes to the prompt file first, so that the file
alone describes the sprite.

The human or the playtester then checks the sprite; no PR check does. They compare it with
the style document, the palette and the other sprites, at its display size. Generated
colours and backgrounds are often approximate: say what differs, do not edit the image here.

## Redo an asset in the same style

1. Open the committed `<name>.prompt.md`.
2. Change only what must change, usually `Subject`. If the style document or the palette
   changed, copy the new rules and colours in.
3. Never give the current sprite as a reference: step 4 replaces it. Before the first run
   of this redo, copy it once to `<asset folder>/<name>.previous.png` (or `.previous.jpg`,
   matching its extension; replace any older copy) and put that path under
   `Reference images`, or give another accepted sprite there.
4. Run step 4. If the new extension differs, delete the old sprite. Then commit the sprite,
   the prompt and every reference image it names.

For a new sprite of the same set, start from the prompt of an accepted one and give that
sprite as a reference. A new run gives the same style, not the same pixels.
