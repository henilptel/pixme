# nod

**Intent:** "yes". A small, friendly agreement. **Type:** one-shot, about 1 s.

## Key poses
1. Base.
2. Anticipation: chin up 1 px.
3. Down: chin down 1-2 px (the main beat).
4. Back up past the middle, then a smaller second nod (1 px).
5. Settle on the base; the hair crown lands one frame after the head.

## Timing
| # | Pose | ms |
| --- | --- | --- |
| 0 | base | 100 |
| 1 | up 1 | 60 |
| 2 | down 1 | 60 |
| 3 | down 2 (hold) | 200 |
| 4 | down 1 | 80 |
| 5 | base | 90 |
| 6 | down 1 (small nod) | 100 |
| 7 | base, hair late | 110 |
| 8 | base | 160 |

## What moves
- **head** box moves up and down; the body stays.
- **neck** box is backfilled so the chin never leaves a hole.
- The crown of the hair follows with `lag()`.
- Optional: lids drop 1 row on the down beat.

## Props / accent
None.

## Check
- No gap or seam line between the hair and the face on any frame.
- The neck never shows a clear (background) pixel.
- The face keeps its shape: the whole head moves as one.
