# A pixel-art scene drawn by code: the meadow

Made by the [code-drawn process](../../processes/code-drawn/SKILL.md), with no generator: Claude
wrote a Python script. The scene is 120x84 pixels, shown here at 5x.

![A pixel-art herb gatherer with a straw hat, an auburn braid and a purple jacket holds flowers on a dirt path across a meadow, between bushes, stones and flowers](meadow-preview.png)

1. **Ground.** [The script](meadow.py) lays 32x32 tiles in four variants, never the same one twice
   side by side, then cuts a winding path into the grass: the bank near the light is in shadow.
2. **Parts.** The character, 37 pixels wide and 59 high with her outline, is built from parts, each
   one a set of pixels at the final size: typed grids of letters for the face, the jacket and the
   boots, computed shapes for the limbs and the hat.
3. **Shading from one light.** The script knows which way each pixel of a part faces, and picks one
   of the five shades of its material in the [palette](palette.json) from the angle to the light, at
   the upper left. Bushes and stones are shaded the same way, and everything that stands up casts a
   slanted shadow.
4. **Details and outline.** Eyes, buckles and flowers are typed over the parts. The outline takes
   the dark shades of the material it borders, and is lighter on the lit side.

The look was decided first, in the [style document](style.md). All the PNG files are drawn again by
this command, from this folder:

```
python ../../processes/code-drawn/scripts/draw.py meadow.py palette.json meadow.png --preview meadow-preview.png --scale 5 --palette-only
```
