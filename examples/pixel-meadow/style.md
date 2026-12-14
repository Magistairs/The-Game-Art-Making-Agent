# Mossmill: style

An invented project: a calm top-down game about keeping a water meadow. It is the style
document of this example only, not a default: every project writes its own.

- **View:** top-down, three-quarter: characters face the viewer and stand on the ground.
- **Pixel art:** yes. "Modern, not 8-bit: soft volumes, many shades, a face I can read."
- **Sizes:** 32x32 for a character and for a ground tile.
- **Shades:** "five per material, the dark ones cooler or redder, the light ones warmer."
- **Light:** "from the upper left."
- **Outline:** "a dark plum line on the dark side only; the lit side has none."
- **Dithering:** "none, I like clean clusters."
- **Ground:** "quiet: it must never pull the eye from the character, and I must not see the
  squares."

Palette: [palette.json](palette.json). `ink` draws the outline and the eyes, `glint` their
glints. The shades `<material>-1` (darkest) to `<material>-5` (lightest) were built with
`ramp.py` (`processes/setup/scripts/`), one command per material:

```
python ramp.py make skin --from "#e0a47c" --steps 5 --light 0.42 0.88 --hue-shift 24 --write palette.json
python ramp.py make hair --from "#9a4f30" --steps 5 --light 0.20 0.66 --hue-shift 36 --write palette.json
python ramp.py make tunic --from "#3a8fa0" --steps 5 --light 0.22 0.68 --hue-shift -40 --write palette.json
python ramp.py make scarf --from "#d9523c" --steps 5 --light 0.28 0.74 --hue-shift 30 --write palette.json
python ramp.py make trousers --from "#57517c" --steps 5 --light 0.20 0.62 --hue-shift 30 --write palette.json
python ramp.py make leather --from "#80542f" --steps 5 --light 0.18 0.68 --hue-shift 24 --write palette.json
python ramp.py make grass --from "#69a444" --steps 5 --light 0.35 0.53 --hue-shift -26 --write palette.json
```

The grass shades are close together on purpose: the ground stays quiet.

[meadow.py](meadow.py) draws both assets as one atlas, `meadow.png`, one row each
(`meadow.json` gives their `y`), so that one command replays the example. In a game, write one
drawing script per asset.
