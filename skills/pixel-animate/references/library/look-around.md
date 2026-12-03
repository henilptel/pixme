# look-around

**Intent:** curious or waiting: the eyes look left, then right, then back. **Type:** loop, about 3.3 s.

## Key poses
1. Base, eyes centre (hold).
2. Eyes left: the iris moves 1-2 px inside the eye box.
3. The head leans 1 px after the eyes (follow, one frame late).
4. Hold looking left.
5. Back through centre to the right, the same way.
6. Back to centre, then a blink to close the loop.

## Timing
| # | Pose | ms |
| --- | --- | --- |
| 0 | centre | 700 |
| 1 | eyes left 1 | 60 |
| 2 | eyes left 2 | 80 |
| 3 | head left 1 | 110 |
| 4 | hold left | 700 |
| 5 | eyes centre, head centre | 70 |
| 6 | eyes right 1 | 70 |
| 7 | eyes right 2, head right 1 | 110 |
| 8 | hold right | 700 |
| 9 | centre | 100 |
| 10 | hold centre | 400 |
| 11-13 | blink (half, closed, half) | 50, 70, 50 |

## What moves
- **eyes** boxes: only the iris pixels move; the whites and lids stay.
- **head** box: 1 px lean, after the eyes.

## Props / accent
None.

## Check
- The iris never leaves the eye white; the eye outline is unchanged.
- The loop seam (last frame to first) is smooth: end on the centre pose.
- Both eyes look the same way on every frame.
