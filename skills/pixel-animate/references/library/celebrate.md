# celebrate

**Intent:** a win. The biggest action in the set. **Type:** one-shot, about 1.7 s.

## Key poses
1. Base.
2. Anticipation: happy arcs, a 1 px dip (squash: the head 1 px lower).
3. Hop: the head up 1 px (stretch); a wide open smile; stronger blush.
4. The hair lands a frame late.
5. Confetti bursts from above and flutters down (4-8 bits, 1-2 px each).
6. Land, settle, back to the base.

## Timing
| # | Pose | ms |
| --- | --- | --- |
| 0 | base | 100 |
| 1 | arcs + dip | 120 |
| 2 | hop | 60 |
| 3 | hair lands, confetti burst | 100 |
| 4-7 | confetti falls (one step per frame) | 110, 70, 90, 90 |
| 8 | land: dip 1 | 110 |
| 9 | settle | 110 |
| 10-11 | confetti fades | 120, 140 |
| 12 | smile softens | 260 |
| 13 | base | 200 |

## What moves
- **head** box: down 1, up 1, back (with `lag()` for the hair).
- **eyes** boxes: happy arcs. **mouth** box: wide open smile. **cheeks**: stronger blush.
- Confetti positions from `s.random(seed)`, so every render is identical.

## Props / accent
Confetti in the accent colour, plus one light palette colour. Inside **visible**.

## Check
- At most one accent colour.
- Confetti never covers the eyes or the mouth.
- Starts and ends on the base: the confetti is gone by the last frame.
