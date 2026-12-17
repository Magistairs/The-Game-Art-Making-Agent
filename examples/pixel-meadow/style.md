# Mossmill: style

An invented project: a calm top-down game about gathering herbs, seen here on a meadow. It is the
style document of this example only, not a default: every project writes its own.

- **View:** top-down, three-quarter: characters face the viewer and stand on the ground.
- **Pixel art:** yes. "Modern, not 8-bit: soft volumes, many shades, a face I can read."
- **Character:** "a young herb gatherer: wide straw hat with a blue band, an auburn braid over one
  shoulder, purple jacket open over a cream shirt, leather bag, rolled-up blue trousers, brown
  boots, flowers in her hand."
- **Sizes:** 37x59 for the character, outline included, 32x32 for a ground tile, one pixel size everywhere.
- **Shades:** "five per material, the dark ones cooler or redder, the light ones warmer."
- **Light:** "from the upper left."
- **Outline:** "no black line: the dark shade of each material, lighter on the lit side."
- **Shadows:** "slanted, away from the light; never a disc under the feet."
- **Dithering:** "none, I like clean clusters."
- **Ground:** "quiet: it must never pull the eye from the character, and I must not see the
  squares." The grass and path shades are close together for that reason.

Palette: [palette.json](palette.json), chosen by hand. `ink` draws the eyes, `glint` their glints
and `blush` the cheeks; the shades of a material go from `<material>-1` (darkest) to
`<material>-5` (lightest).

[meadow.py](meadow.py) draws the whole scene, so that one command replays the example. In a game,
write one drawing script per asset and let the game place them.
