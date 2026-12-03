# wave

**Intent:** "hi!". A hand pops up beside the face and waves. **Type:** one-shot, about 2 s.

## Key poses
1. Base.
2. Anticipation: a quick squint.
3. The hand rises into view beside the face (2 frames, on an arc).
4. Wave: the hand tilts left, right, left (2-3 swings); happy eyes and a grin.
5. The hand drops away; back to the base.

## Timing
| # | Pose | ms |
| --- | --- | --- |
| 0 | base | 80 |
| 1 | squint | 70 |
| 2 | hand low | 60 |
| 3 | hand up, happy eyes | 70 |
| 4 | tilt left | 110 |
| 5 | upright | 50 |
| 6 | tilt right | 110 |
| 7 | upright | 50 |
| 8 | tilt left | 110 |
| 9 | upright | 60 |
| 10 | hand low | 70 |
| 11 | base | 150 |

## What moves
- A hand prop: drawn with `stamp()` from the skin and outline colours of the sprite (5-7 px wide).
- **eyes** and **mouth**: happy arcs and a grin while the hand is up.
- The hand stays inside **visible** and beside the face, never over it.

## Props / accent
The hand (sprite colours only). No accent needed.

## Check
- The hand has an outline like the rest of the sprite and reads as a hand at small size.
- The tilt is a pivot at the wrist, not a slide.
- Starts and ends on the base.
