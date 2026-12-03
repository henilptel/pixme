# sad

**Intent:** quiet disappointment. Slow. **Type:** one-shot, about 3-4 s.

## Key poses
1. Base.
2. Lids drop 1 row; the eyes look down (iris 1 px down).
3. Brows: the inner ends lift 1 px.
4. Mouth: the corners turn down 1 px.
5. Long hold; the head droops 1 px.
6. A slow return to the base.

## Timing
| # | Pose | ms |
| --- | --- | --- |
| 0 | base | 200 |
| 1 | lids down | 220 |
| 2 | full sad (hold) | 1300 |
| 3 | head droops 1 | 220 |
| 4 | hold | 1000 |
| 5 | head back | 260 |
| 6 | lids half | 220 |
| 7 | base | 300 |

## What moves
- **eyes** boxes: the top row becomes skin (the lid drops); the iris moves down 1.
- **brows** boxes: the inner end up 1 px.
- **mouth** box: corners down 1 px.
- **head** box: 1 px down, then back.

## Props / accent
Optional: one tear (2-3 px) in the accent colour, below one eye, on the long hold.

## Check
- Slow timing: no frame under 200 ms; sad never snaps.
- The brows tilt the right way (inner ends up).
- Starts and ends on the base.
