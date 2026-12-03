# blink

**Intent:** a natural blink. The smallest sign of life. **Type:** one-shot, about 0.5 s.

## Key poses
First read the eye in `pixme map`. It has a **lash line** when the top row of the eye box is one dark colour
across the eye. If the top row holds the pupil, the iris or the white, it has **no lash line**.

1. Base.
2. Half:
   - with a lash line: the lash line drops 1 row; the row it left takes the skin colour.
   - with no lash line: the top half of the eye box takes the skin colour; the lower half stays as it is.
3. Closed:
   - with a lash line: the eye box is skin; the lash line sits on the lower lid row.
   - with no lash line: the eye box is skin, with one line in the darkest colour of the eye on its bottom row.
4. Half again (the eye opens a little slower than it closes).
5. Base.

## Timing
| # | Pose | ms |
| --- | --- | --- |
| 0 | base | 120 |
| 1 | half | 50 |
| 2 | closed | 90 |
| 3 | half | 60 |
| 4 | base | 200 |

## What moves
- **eyes** boxes only. Skin from the pixel just below each eye box.
- Nothing else. Both eyes on the same frames.

## Props / accent
None.

## Check
- The closed eye is one clean line, the width of the eye; no iris pixels left.
- The half frame looks visibly different from the closed frame on the sheet (some of the eye still shows).
  If the two look the same, the blink reads as a snap: fix the half pose.
- At small size the blink is visible (if not, the closed pose is too short or the line too faint).
- Starts and ends on the base.
