# sleep

**Intent:** asleep and breathing. **Type:** loop, about 3 s.

## Key poses
1. Eyes shut (one line on the lower lid row); the head droops 1 px.
2. Breathe in: the shoulders rise 1 px, then the head follows 1 px.
3. Breathe out: back down, the head a frame after the shoulders.
4. A small `z` rises from beside the head and fades (fewer pixels each step).

## Timing
| # | Pose | ms |
| --- | --- | --- |
| 0 | asleep, out | 500 |
| 1 | shoulders up 1, z appears | 300 |
| 2 | head up 1, z up 1 | 300 |
| 3 | hold in, z up 2 | 300 |
| 4 | shoulders down | 300 |
| 5 | head down, z smaller | 300 |
| 6 | z fades (1-2 px) | 300 |
| 7 | no z | 300 |
| 8 | asleep, out | 500 |

## What moves
- **eyes** boxes: closed for the whole loop.
- **head** box: droop 1 px, plus 1 px breathing.
- The body (rows below the head): 1 px rise for breathing.
- **neck** backfill on every frame.

## Props / accent
A `z` of 3x3 to 4x5 px, in the accent colour or a light palette colour, inside **visible**.

## Check
- This loop does not start on the base: that is fine for a loop. Check the seam instead.
- The `z` never leaves the visible box.
- Breathing is 1 px; nothing jitters.
