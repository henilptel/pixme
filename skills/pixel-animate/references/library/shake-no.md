# shake-no

**Intent:** "no". A short sideways head shake. **Type:** one-shot, about 1 s.

## Key poses
1. Base.
2. Anticipation: the eyes glance to one side (iris 1 px).
3. Head left 1 px, then right 1 px, then left 1 px (smaller and faster each time).
4. Settle on the base; the hair swings one frame late.

## Timing
| # | Pose | ms |
| --- | --- | --- |
| 0 | base | 100 |
| 1 | eyes glance | 80 |
| 2 | head left 1 | 90 |
| 3 | head right 1 | 90 |
| 4 | head left 1 | 80 |
| 5 | head right 1 | 80 |
| 6 | centre, hair late | 100 |
| 7 | base | 200 |

## What moves
- **head** box moves sideways; the body stays.
- **neck** backfill covers the side the head leaves.
- Hair follows with `lag()`.
- Optional: the **mouth** goes flat or turns down 1 px at the corners.

## Props / accent
None.

## Check
- The ears and the jaw line never break when the head moves.
- Each side step is 1 px only; 2 px reads as a jump.
- At small size the shake reads (if not, add one more swing, not a bigger one).
