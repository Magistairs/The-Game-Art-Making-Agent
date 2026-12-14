---
name: setup
description: Set up a project for the art processes - write its own style document and palette file with the user, check the prerequisites (Python, Pillow, agy), plan its asset kit from the game design and make the first asset. Use for a new project, to plan its assets, or when a process fails on a missing style document, palette or tool.
---

# Project setup

Writes the project's style document and palette file, says which processes can run, plans
the asset kit and has the planned process make the first asset. It installs nothing: tell
the user what is missing, never install it. Never ask for, read or write a key, a token or
an account detail.

## 1. Look for existing files

Search the project (its design docs, asset folders and `CLAUDE.md`) for a style document
(art direction), a palette file and an asset kit plan (step 5), and ask the user when you are
not sure which files they are.

- **Both exist:** give their paths and a short summary, say if the palette file does not have
  the form of step 3, change nothing, and go to step 4. Change them only when the user asks,
  and then only what they ask.
- **One exists:** keep it as it is and write only the other, from it and the user's answers.
- **With no user to ask:** write nothing; report which files are missing, then do step 4 and
  stop there.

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

Run:

```
python3 "${CLAUDE_PLUGIN_ROOT}/processes/setup/scripts/check.py"
```

It says whether Python, Pillow and agy are present, how to install what is not, and in its
`<id>:` lines which processes can run with them. On Windows, use `python` instead of
`python3`. If the command does not run, Python is missing.

Then read every `${CLAUDE_PLUGIN_ROOT}/processes/*/process.json` whose `assetKinds` is not
empty, and for each process say whether it can run now and what is missing:

- every one of them needs the style document and the palette file, in the form of step 3,
  except `transition-tiles`, which needs two ground tiles instead (plan its asset after them);
- a process folder with `scripts/` needs Python 3.10+ and Pillow;
- a `backend` other than `none` needs the command of that name on PATH (`agy`). Finding it
  does not show that it is signed in: say so;
- `keys` are names of environment variables the user must set: list them, do not read them.

The [README](../../README.md#prerequisites) says how the user installs what is missing.

With no user to ask, stop here: the plan's path needs their confirmation.

## 5. Plan the asset kit

If the project already has a kit plan, keep it, change only what the user asks, and go to
step 6.

Read the project's game design documents (its design docs, `CLAUDE.md`, README). List the
assets the game they describe needs, and no others. **With no game design document**, ask
the user for the list of assets: never invent it.

Write one entry per asset, what the game needs first at the top:

- **Name**: the base name of its files: letters, digits, `-` and `_` only, not starting with
  `-`.
- **Kind**: `sprite`, `icon`, `UI`, `effect` or `background`.
- **Size**: in pixels, from the style document (the grid size for pixel art); ask when it
  gives none.
- **Process**: only one that step 4 found able to run now on this machine, whose
  `assetKinds` has this kind (there in the plural: `sprites`, `icons`, `ui`, `effects`,
  `backgrounds`) and whose `styles` cover the project's style. When several do, ask the user
  which, giving each one's `cost`. When none does, write `none` and tell the user what is
  missing.
- **Colours**: palette colour names only, never a hex value. If an asset needs a colour the
  palette lacks, ask the user before adding it to the palette file.
- **Description**: what it shows, following the style document's rules (view angle, shapes,
  outline, shading, what must stand out).

```markdown
# Asset kit plan

Style document: <path>. Palette: <path>.

| Done | Name | Kind | Size | Process | Colours | Description |
|---|---|---|---|---|---|---|
| no | <name> | <kind> | <width>x<height> | <process id> | <name>, <name> | <description> |
```

Propose a path for the plan, next to the style document, and wait for the user to confirm or
change it. Show the content, then write after they agree.
Then run `python3 "${CLAUDE_PLUGIN_ROOT}/processes/setup/scripts/plan.py" check <plan path>`
(on Windows, `python`) and fix what it reports before going on.

## 6. Make the first asset

Before making any entry, the first one or one the user names later, run `plan.py check` as in
step 5, and never make an entry it reports.

Take the entry that `python3 "${CLAUDE_PLUGIN_ROOT}/processes/setup/scripts/plan.py" next <plan path>`
prints (on Windows, `python`). If it prints `all done`, or the entry's process is `none` or
cannot run now, say so, commit as at the end of this step and stop.

Call its process's skill, `tgma-art:<process id>`, and follow it to the
end, with the entry's name, size, colours and description. When the asset is made and
committed as that skill says, set `Done` to `yes` for this entry and change nothing else in
the plan. If the process stops without an asset, leave `no` and report why; do not switch to
another process unless the user changes the plan. In both cases, commit the plan, with the
style document and the palette file if they are not committed yet.

Make only this asset. The user asks for the others one at a time: make each the same way, as
step 6 does for the entry they name.
