# wave

**Intent:** "hi!". A hand pops up beside the face and waves. **Type:** one-shot, 2 s.

## Key poses
1. Base.
2. Anticipation: a quick squint.
3. The hand rises into view beside the face (2 frames, on an arc), on an arm or sleeve that comes up from the
   bottom edge of the canvas.
4. Wave: the hand tilts left, right, left (2-3 swings); happy eyes and a smile.
5. The hand drops away; back to the base.

## Timing
| # | Pose | ms |
| --- | --- | --- |
| 0 | base | 120 |
| 1 | squint | 80 |
| 2 | hand low | 80 |
| 3 | hand up, happy eyes | 200 |
| 4 | tilt left | 260 |
| 5 | upright | 100 |
| 6 | tilt right | 260 |
| 7 | upright | 100 |
| 8 | tilt left | 260 |
| 9 | upright | 120 |
| 10 | hand low | 100 |
| 11 | base | 320 |

Total: 2000 ms.

## What moves
- A hand prop, drawn with `stamp()` from the skin and outline colours of the sprite:
  - the palm about 1/3 of the face width (a face 21 px wide gets a palm of about 7 px), with fingers on top;
  - an outline all round, in the sprite's own outline colour;
  - an arm or sleeve from the bottom edge of the canvas up to the hand (sleeve colour from the clothes), so
    the hand is not floating.
- **eyes** and **mouth**: happy arcs and a smile (the mouth corners up) while the hand is up.
- The hand stays inside **visible** and beside the face, never over it. If the hand cannot reach about 1/3
  of the face width inside `visible`, widen `hints.visible` in `sprite.json` (up to the canvas edge) first.
- The tilt is a pivot at the wrist: the fingertips move 2-3 px or more to each side while the wrist stays.
  A 1 px shear does not read at small size.

## Props / accent
The hand (sprite colours only). No accent needed.

## Check
- The hand has an outline like the rest of the sprite and reads as a hand at small size.
- The palm is about 1/3 of the face width, and an arm or sleeve joins it to the bottom edge.
- The mouth smiles while the hand is up.
- The tilt is a pivot at the wrist, not a slide, and the fingertips move at least 2-3 px each way.
- Starts and ends on the base.
