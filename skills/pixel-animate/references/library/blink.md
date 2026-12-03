# blink

**Intent:** a natural blink. The smallest sign of life. **Type:** one-shot, about 0.5 s.

## Key poses
1. Base.
2. Half: the lash line drops 1 row; the row it left takes the skin colour.
3. Closed: the eye box is skin; the lash line sits on the lower lid row.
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
- The closed eye is one clean line, the width of the lash line; no iris pixels left.
- At small size the blink is visible (if not, the closed pose is too short or the line too faint).
- Starts and ends on the base.
