# The Game Art Making Agent

[![test](https://github.com/Magistairs/The-Game-Art-Making-Agent/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/Magistairs/The-Game-Art-Making-Agent/actions/workflows/test.yml)

A Claude Code plugin of processes to make the art of a game: sprites, icons, code-drawn
art, effects and other visuals.

Each process declares how it meets the criteria of [The Game Making Agent](https://github.com/Magistairs/The-Game-Making-Agent)
(unattended-safe or human step, cost and API keys, licence of the output, styles covered,
how the output is verified), so that a tgma project can choose it. It works without tgma too.

Status: started; the first processes come from the Greenwood game, and Breakthru and
Greenwood are their first users.

## What each process needs

Both read your project's style document and palette file.

**`code-drawn`**: Python and Pillow (see the install section above). Nothing else: it is free and uses no external tool.

**`agy-sprite`** (optional): `agy`, the Antigravity CLI, on your PATH. It uses agy's own quota. To add it:

1. Install agy and sign in, as [antigravity.google](https://antigravity.google) explains.
2. In a new terminal, check that it is found: `command -v agy` on Linux, `Get-Command agy` on Windows.

Without agy, tgma uses `code-drawn`, and nothing else changes.
