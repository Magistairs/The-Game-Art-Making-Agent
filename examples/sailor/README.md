# A generated walk cycle: the sailor

Made with Antigravity, by the [agy-sprite process](../../processes/agy-sprite/SKILL.md): an image
generator draws, a script cuts and checks.

<img src="walk.gif" alt="An animated young sailor with a wide straw hat and a red jacket, walking toward the viewer" height="256">

1. Antigravity draws the character once, standing: [frame1.jpg](frame1.jpg), from its
   [prompt](frame1.prompt.md). That drawing is the reference.
2. Antigravity gets the reference and a prompt that describes every frame (which leg steps, how the
   arms swing, when the body rises), and returns the four frames in one image, so the character
   stays the same from one frame to the next: [walk-sheet.jpg](walk-sheet.jpg), from its
   [prompt](walk-sheet.prompt.md).
3. [`sheet.py`](../../processes/agy-sprite/scripts/sheet.py) removes the magenta background, cuts
   the frames, aligns them on their feet, scales them to the game's size and checks them.

The walks to the right ([sheet](walk-side.jpg), [prompt](walk-side.prompt.md)) and up
([sheet](walk-up.jpg), [prompt](walk-up.prompt.md)) were asked with the first sheet as a second
reference, and for the right one a [pose guide](walk-side.guide.png). The
[example kit](../kit/README.md) uses all three.

Cut the sheet again, from the repository root (Antigravity is not needed); the frames and previews
go to a new `sailor-walk/` folder there:

```
python processes/agy-sprite/scripts/sheet.py examples/sailor/walk-sheet.jpg sailor-walk --frames 4 --height 96 --ground "#8fc15c" --walk
```
