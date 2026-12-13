---
name: setup
description: Set up a project for the art processes - write its own style document and palette file with the user, and check the prerequisites (Python, Pillow, agy). Use for a new project, or when a process fails on a missing style document, palette or tool.
---

# Project setup

Writes the project's style document and palette file, and says which processes can run. It
makes no asset and installs nothing: tell the user what is missing, never install it. Never
ask for, read or write a key, a token or an account detail.

## 1. Look for existing files

Search the project (its design docs, asset folders and `CLAUDE.md`) for a style document
(art direction) and a palette file, and ask the user when you are not sure which files they
are.

- **Both exist:** give their paths and a short summary, say if the palette file does not have
  the form of step 3, change nothing, and go to step 4. Change them only when the user asks,
  and then only what they ask.
- **One exists:** keep it as it is and write only the other, from it and the user's answers.
- **With no user to ask:** write nothing; report which files are missing, then do step 4.

## 2. Ask about the style

The style is the user's own. Offer no preset style, grid or palette, and no list of them to
pick from: ask open questions, a few at a time, and skip what the project already answers.

- What the game is, and the references (images, games, drawings) with what to take from each.
- View angle, shapes, outline (weight and colour), shading and lighting direction.
- Size of each kind of asset on screen; for pixel art, the grid size of each.
- What must stand out from what (player, dangers, pickups, background).
- The colours and the role of each. With shading, include the shade and light colours.

When the user describes a colour in words, propose a hex value from their words and let
them correct it. Leave open what they have not decided, and say so in the document.

## 3. Write the two files

Propose a path for each file, next to the project's design docs or assets, and wait for the
user to confirm or change them. Show the content, then write after they agree.

- **Style document** (Markdown): only the user's answers, in their words, and the path of
  the palette file.
- **Palette file**: one JSON object of colour names to `#rrggbb` or `#rrggbbaa` strings,
  nothing else (no comment, no nesting). The names say the role; the drawing scripts use
  them.

```
{ "<name>": "#rrggbb", "<name>": "#rrggbbaa" }
```

Read the palette file back and check that it has this form.

## 4. Check the processes

Run, on Linux (on Windows, `python` and `Get-Command agy`):

```
python3 --version
python3 "${CLAUDE_PLUGIN_ROOT}/processes/code-drawn/scripts/draw.py" --version
command -v agy
```

The first needs Python 3.10 or newer; the second fails when Pillow is missing.

Then read every `${CLAUDE_PLUGIN_ROOT}/processes/*/process.json` whose `assetKinds` is not
empty, and for each process say whether it can run now and what is missing:

- every one of them needs the style document and the palette file, in the form of step 3;
- a process folder with `scripts/` needs Python 3.10+ and Pillow;
- a `backend` other than `none` needs the command of that name on PATH (`agy`). Finding it
  does not show that it is signed in: say so;
- `keys` are names of environment variables the user must set: list them, do not read them.

The [README](../../README.md#prerequisites) says how the user installs what is missing.
