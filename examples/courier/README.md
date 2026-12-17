# A walk cycle drawn by code: the courier

Made by the [code-drawn process](../../processes/code-drawn/SKILL.md), with no generator: Claude
wrote a Python script. Each frame is 32x48 pixels, with 8 frames per direction.

<img src="courier-walk.gif" alt="An animated pixel-art courier with a red cap, a blue tunic and a shoulder bag, walking in four directions: down, left, right and up" height="768">

1. **Parts.** [The script](courier-walk.py) builds the body from parts, each one a set of pixels at
   the final size. The heads, torsos, boots and bag are typed as grids of letters. The arms and legs
   are computed for each pose, from their joints.
2. **Shading from one light.** The script knows which way each pixel of a part faces, and picks one
   of the shades of the [palette](palette.json) from the angle to the light, at the upper left. The
   main materials have five shades. The left view is the right one mirrored before the shading, so
   the light does not change sides.
3. **Details and outline.** Eyes, mouth, badge, hair locks and buckles are typed over the shaded
   parts. The outline comes last, in the darkest shade of the material it borders.
4. **Walk.** Each leg follows the same 8 phases, half a cycle apart: contact, weight, passing, push.
   A foot on the ground slides back at a constant speed, the arms swing against the legs, the body
   drops by one pixel on the contacts, and the bag follows one frame later. The head is the same
   drawing in every frame of a direction.
5. [`draw.py`](../../processes/code-drawn/scripts/draw.py) runs the script, checks the frames and
   writes the [sprite sheet](courier-walk.png), its [frame data](courier-walk.json) and the GIF.

In a game, move the courier by 3 pixels per frame of the walk, so that the feet do not slide.

Draw it again, from this folder:

```
python ../../processes/code-drawn/scripts/draw.py courier-walk.py palette.json courier-walk.png --palette-only --preview courier-walk.gif --scale 4 --ground "#8fc15c"
```
