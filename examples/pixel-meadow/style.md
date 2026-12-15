# Mossmill: style

An invented project: a calm top-down sailing game, seen here on the meadow of an
island. It is the style
document of this example only, not a default: every project writes its own.

- **View:** top-down, three-quarter: characters face the viewer and stand on the ground.
- **Pixel art:** yes. "Modern, not 8-bit: soft volumes, many shades, a face I can read."
- **Character:** "a young sailor: wide straw hat with a blue band, short coral jacket open over a
  cream shirt, small leather satchel, rolled-up blue trousers, brown boots."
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
python ramp.py make skin --from "#f0b384" --steps 5 --light 0.54 0.92 --hue-shift 18 --write palette.json
python ramp.py make straw --from "#e9b34f" --steps 5 --light 0.42 0.88 --hue-shift 26 --write palette.json
python ramp.py make band --from "#3a86c8" --steps 5 --light 0.26 0.66 --hue-shift -24 --write palette.json
python ramp.py make jacket --from "#ec6a58" --steps 5 --light 0.34 0.80 --hue-shift 22 --write palette.json
python ramp.py make shirt --from "#f0dcb0" --steps 5 --light 0.60 0.94 --hue-shift 20 --write palette.json
python ramp.py make trousers --from "#466f99" --steps 5 --light 0.22 0.66 --hue-shift -26 --write palette.json
python ramp.py make leather --from "#8f5630" --steps 5 --light 0.20 0.64 --hue-shift 24 --write palette.json
python ramp.py make grass --from "#69a444" --steps 5 --light 0.35 0.53 --hue-shift -26 --write palette.json
```

The grass shades are close together on purpose: the ground stays quiet.

[meadow.py](meadow.py) draws both assets as one atlas, `meadow.png`, one row each
(`meadow.json` gives their `y`), so that one command replays the example. In a game, write one
drawing script per asset.
