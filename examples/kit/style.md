# Lantern Courier: style document

An invented game, made to show the plugin: a courier carries letters between the houses of a
small village.

- **View**: a top-down map of square tiles; characters and buildings are seen from a
  three-quarter angle (their front and the top of their head or roof).
- **Pixel art**: drawn at its grid size, no anti-aliasing, palette colours only.
- **Unit**: 16 pixels, the side of a ground tile.
- **Sizes**: the courier is 16x24 (about 1.4 units tall), the cottage 48x48, the watchtower
  32x64. Every door is lower than a house and about as high as the courier's body.
- **Outline**: 1 pixel of `ink` around characters and buildings and between their parts.
  Ground tiles have none.
- **Shading**: flat colours, one shade on the right side and under the eaves; light comes from
  the top left.
- **What stands out**: characters and buildings are darker than the ground (`grass`); the
  ground has few, low-contrast details.
- **Mood**: warm and calm; red roofs and cap, a blue tunic.

Palette: [palette.json](palette.json). Style contract: [contract.json](contract.json).
