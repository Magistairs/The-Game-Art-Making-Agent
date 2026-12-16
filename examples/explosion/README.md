# Explosion

An 8-frame effect drawn by the [code-drawn process](../../processes/code-drawn/SKILL.md):
[script](explosion.py), [palette](palette.json), [sprite strip](explosion.png),
[frame data](explosion.json) and a [preview](explosion.gif) at 4x. With the same Pillow version
(13.0.0 here), the script gives the same strip on every run.

Draw the strip, its frame data and its GIF again, from this folder:

```
python ../../processes/code-drawn/scripts/draw.py explosion.py palette.json explosion.png --preview explosion.gif --scale 4 --ground "#282c3c"
```
