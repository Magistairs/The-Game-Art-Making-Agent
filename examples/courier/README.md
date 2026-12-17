# A walk cycle drawn by code: the courier

Made by the [code-drawn process](../../processes/code-drawn/SKILL.md), with no generator: Claude
wrote a Python script.

<img src="courier-walk.gif" alt="An animated pixel-art courier with a red cap and a blue tunic, walking in four directions: down, left, right and up" height="384">

1. [The script](courier-walk.py) holds the character as small grids of letters, one letter per pixel
   and one colour of the [palette](palette.json) per letter: one head and body per view (front, back,
   side) and a few leg poses.
2. Each frame is assembled from them: the legs change, the body drops by one pixel on each step, and
   the left side is the right one mirrored.
3. [`draw.py`](../../processes/code-drawn/scripts/draw.py) runs the script, checks the frames and
   writes the [sprite sheet](courier-walk.png), its [frame data](courier-walk.json) and the GIF.

Draw it again, from this folder:

```
python ../../processes/code-drawn/scripts/draw.py courier-walk.py palette.json courier-walk.png --palette-only --preview courier-walk.gif --scale 8 --ground "#8fc15c"
```
