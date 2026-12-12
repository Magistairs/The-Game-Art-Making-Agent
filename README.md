# The Game Art Making Agent

[![test](https://github.com/Magistairs/The-Game-Art-Making-Agent/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/Magistairs/The-Game-Art-Making-Agent/actions/workflows/test.yml)

A Claude Code plugin of processes to make the art of a game: sprites, icons, code-drawn
art, effects and other visuals.

Each process declares how it meets the criteria of [The Game Making Agent](https://github.com/Magistairs/The-Game-Making-Agent)
(unattended-safe or human step, cost and API keys, licence of the output, styles covered,
how the output is verified), so that a tgma project can choose it. It works without tgma too.

## Examples

Drawn by the code-drawn process: with the same Pillow version (12.1.1 here), a Python script
and a palette file give the same PNG on every run, with no generator, account or key.

| Potion icon (128x128) | Explosion, 8 frames (preview 4x) |
|---|---|
| <img src="examples/potion/potion.png" alt="A red health potion in a round glass flask" width="128"> | <img src="examples/explosion/explosion.gif" alt="An animated explosion: flash, fireball, smoke and sparks" width="256"> |
| [script](examples/potion/potion.py), [palette](examples/potion/palette.json) | [script](examples/explosion/explosion.py), [palette](examples/explosion/palette.json), [sprite strip](examples/explosion/explosion.png), [preview script](examples/explosion/preview.py) |

Re-draw the potion from `examples/potion/`:

```
python ../../processes/code-drawn/scripts/draw.py potion.py palette.json potion.png
```

Re-draw the explosion strip, then its GIF, from `examples/explosion/`:

```
python ../../processes/code-drawn/scripts/draw.py explosion.py palette.json explosion.png
python preview.py
```

Status: started; the first processes come from the Greenwood game, and Breakthru and
Greenwood are their first users.
