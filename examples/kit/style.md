# Kit: style

An invented project: a calm top-down game about a sailor on a coast. It is the style document
of this example only, not a default: every project writes its own.

- **View:** three-quarter, seen from slightly above: characters face the viewer, buildings show
  a lit front wall, a right wall in shade and a roof with its slopes, and everything stands on
  the ground and drops a shadow on it.
- **Pixel art:** yes. "Modern, not 8-bit: soft volumes, many shades, a face I can read."
- **Unit:** 32 pixels. A ground tile is one unit, the sailor is about 1.75 units high, the
  cottage 3, the hall 5: the same number of pixels per unit everywhere, which `kit_check.py`
  measures.
- **Sailor:** the sailor of `examples/sailor/walk-sheet.jpg` (a visual reference only), 48x64,
  about 36 x 57 pixels: woven straw hat with a blue band, face with cheeks and a smile, coral
  jacket open over a cream shirt, leather satchel and strap, rolled-up blue jeans, brown boots.
  He walks down, left, right and up, 4 frames each.
- **Buildings:** a cottage (128x112, hip roof in terracotta, cream plaster, timber shutters,
  stone base and chimney) and a hall (192x160, hip roof in slate with dormers and a clock tower,
  cream plaster, stone base). Oblique projection: the front wall is lit, the right wall is two
  shades darker, the roof's front slope is lit and its right hip is shaded, the eaves cast a
  shadow on the wall, doors and windows sink into the wall, sills and steps stand out. Same
  plaster, stone and timber for both, so that they read as one village.
- **Ground:** grass and sand, 32x32 each, seamless, with the 16 transition tiles between them
  (`shore-transitions.png`, grass over sand).
- **Shades:** five per material, the dark ones cooler or redder, the light ones warmer.
- **Light:** from the upper left, for every asset. A mirrored view (the sailor walking left) keeps
  the light where it is.
- **Outline:** one pixel of dark plum (`ink`) all round every character and building, so that
  they stand out from the ground; the ground has none.
- **Dithering:** none, clean clusters.
- **Ground:** deep and quiet: its shades are one step apart, it must never pull the eye from what
  stands on it, and the squares must not show.

Palette: [palette.json](palette.json). `ink` draws the outline and the eyes, `glint` their
glints. The shades `<material>-1` (darkest) to `<material>-5` (lightest) of the sailor's
materials (skin, straw, band, jacket, shirt, trousers, leather) are those of `pixel-meadow`,
built with `ramp.py`; the others (grass, sand, hair, wall, roof, slate, stone) were chosen by
hand with the same rule. The grass is darker than in `pixel-meadow`: `check_asset.py` asks for
a contrast of 1.5:1 between the mean colour of an asset and the ground colour of the contract
(`grass-3`).

The contract is [contract.json](contract.json): one kind for the character, one for each
building size and one ground tile kind. The drawing scripts share [shapes.py](shapes.py), which
holds the light, the shading of a part, the outline and the ground tile. [README.md](README.md)
gives the commands.
