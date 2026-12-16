# Motion checklist

Answer each item from the review sheet of `motion_sheet.py`: **holds** or **does not hold**,
with what you saw (frame numbers count from 0, left to right). From the top, the sheet shows the
frames at 1x, their silhouettes at 1x, both again enlarged, then the onion skin, with the path of
the `--track` pixel when given.

- **Arcs.** Track the tip of what swings (hand, foot, weapon, head): give `--track` its pixel in
  frame 0 and run once per part. The path, from the cyan point, follows a smooth curve. A
  zigzag, a kink or an unwanted straight line does not hold. Each point is the opaque pixel
  nearest to that one place, not a followed part: when the part moves far, read its positions
  on the onion skin and the enlarged frames instead.
- **Weight and squash.** In the enlarged silhouettes, the body drops and widens on contact or
  impact, then rises and stretches on push-off or anticipation, keeping about the same area. A
  shape that only slides, at one height, looks floaty; a part that grows or shrinks does not hold.
- **Planted feet.** A foot on the ground stays on the same pixel row in every frame where it
  bears weight, and on the onion skin it moves evenly against the walk, without a jump. A figure
  walking in place has its planted foot slide back at one speed.
- **Silhouette readable at 1x.** In the 1x silhouettes alone, without zooming the sheet, you can
  name the action and tell the frames apart. Limbs merged into the body in the key poses do not
  hold.
- **Timing per frame.** Every frame lasts the same (the script prints it in ms), so speed is the
  spacing: close poses are slow, far poses fast. An action has an anticipation and a recovery,
  and eases in and out. Two identical neighbours that are not a wanted hold, or one jump much
  larger than the others, do not hold.
- **Same head, same outline.** In the enlarged frames, the head keeps its width unless it turns,
  and the outline its colour and thickness: one that comes and goes flickers in play. Reducing a
  larger image often causes that: the fix is one outline drawn by script on every frame after the
  reduction, not a new image. Also compare the idle image with the walk in the same view, at game size: the same
  head width, not only the same height, or the character shrinks when it starts to walk.
- **Loop seam.** For a looping animation, compare the last column with the first: the step from
  the last frame to frame 0 is as large as the others, with no repeated pose and no jump. For a
  one-shot animation, say that it does not apply.
