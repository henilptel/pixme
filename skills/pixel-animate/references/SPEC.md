# Animation spec

The rules every pixme action follows. They are generic: no coordinates for one sprite live here.
A sprite's own facts (eye boxes, head rows, the visible area) live in its `sprite.json` under `hints`.

## 1. Identity first

- The sprite is someone's face. After every action, it must still be them.
- Never redraw a feature from scratch. Move, copy or cover the pixels that are already there.
- Copy colours from the base (`s.color(x, y)`). Do not invent near-matches.

## 2. Whole pixels

- Work at native size. No sub-pixel motion, no blur, no anti-aliased in-betweens.
- Every offset is a whole number. `tween()` already rounds.
- Motion is small: the head moves 1-2 px, eyes change shape, the mouth changes by a few pixels.

## 3. Colours

- Use the sprite's palette (`s.palette`) only.
- At most one accent colour per action, and only one that `sprite.json` declares in `accents`.
- Keep the light where the base has it (usually the top left). Keep outlines as they are.
- No text in frames.

## 4. Poses and timing

- Key poses first, then the in-betweens. Hold the key poses.
- Variable frame times, never one fixed rate.

| Frame kind | Typical ms |
| --- | --- |
| Fast in-between (a lid half way, a snap) | 40-70 |
| Motion frame | 80-120 |
| Key pose hold | 150-600 |
| Expression hold (happy, sad, surprised) | 600-1300 |
| Idle gap in a loop | 700-2500 |

- Nothing faster than 40 ms (`pixme check` fails it). Nothing longer than 10 s.

## 5. The principles that work at this size

| Principle | At pixel size |
| --- | --- |
| Anticipation | A 1 px dip or a squint before the main motion |
| Ease in and out | More frames, or longer holds, near the ends of a motion |
| Follow-through | The hair (or a prop) lands one frame after the head (`lag()`) |
| Squash and stretch | 1 px only, never more |
| Arcs | Props and hands travel on a curve, not a straight line |
| Secondary motion | Breathing in the shoulders; a sway of hair |
| Staging | One idea per action; the face reads first |

## 6. Layers

- When the head moves, move the head layer and keep the body still.
- Fill the gap a moved head leaves at the neck from the neck pixels (`backfill`), never with a new colour.
- For follow-through, draw the whole head at the late offset underneath and the face on top at the head's
  offset. That way the layers never open a gap.

## 7. Start, end, loop

- A one-shot starts on the base and ends on the base (`pixme check` proves it).
- A one-shot that follows another action (wake after sleep) says so: `Action("wake", after="sleep")`. It
  starts on that action's last frame instead of the base, and still ends on the base.
- A loop's last frame must flow into its first: the seam changes no more pixels than the biggest step inside.
- If the last frame of a loop equals the first, the seam pose holds for both frame times. Plan for that.

## 8. Where pixels may go

- Inside the canvas always. Writing outside raises `OutsideCanvas`.
- When the sprite declares `hints.visible`, every effect pixel stays inside that box: a colour the base does
  not have (an accent, a new colour). The target crops the rest. The sprite's own colours may move out of the
  box, so the shoulders can breathe and the body can hop.
- Motion must read inside the visible box. Motion that only happens below it is not seen.

## 9. Effects and props

- Hands, arms and props come in from somewhere: an arm swings up from the bottom edge with its sleeve on in every
  frame, a prop rises from below the frame or is carried in by a hand. Nothing appears in mid-air or "from nowhere".
- A prop or hand never covers the nose or the eyes unless that is the point (a facepalm).
- Few pixels: a `z`, a tear, a sparkle, a sweat drop, confetti. 3-12 px each.
- Draw them from the palette, plus the one accent.
- Draw small shapes with `stamp()` (ASCII art), not pixel by pixel.

## 9b. Build from what is finished

- When a part already exists in a finished action (a smile, closed eyes, a raised hand), borrow it with
  `s.pose(action, i)` and `paste`, instead of drawing it again. The same smile everywhere keeps the character the
  same, and an approved part stays approved.
- Move the head with `s.move(...)`, or give `a.hold(frame, ms, head=..., crown=...)` for a frame you moved yourself:
  those offsets are the frame's anchors, and outfits use them to dress every frame.
- No movement the brief did not ask for (a head tilt, a sway). Each extra move is one more thing that can look wrong.

## 10. Determinism

- Same source, same bytes. Use `s.random(seed)` for any randomness, never time or global state.

## 11. Look before you finish

- Look at the sheet (`pixme sheet`): every frame big, plus a strip at small size.
- At the small size, the action must still read. If it does not, make the key pose stronger, not longer.
- Fix and retry when something looks wrong. The `pixel-animate` skill has the checklist and the retry limit.

## 12. Hint names

The library briefs name what moves by hint. Loading `sprite.json` checks the shape of the first three, and
`pixme check` enforces `visible`. The rest are a convention that actions read from `s.hints`. Add the ones a sprite needs to its `sprite.json`.

| Hint | Shape | Meaning |
| --- | --- | --- |
| `visible` | box | The area the target shows. Effect pixels stay inside it (checked). |
| `eyes` | list of boxes | Each eye: from its top row (the lash line, when the eye has one) to its bottom row (the lower lid). |
| `mouth` | list of boxes | The mouth line. |
| `head` | box or list of boxes | The head layer: hair, face, ears and jaw. Everything else is the body. `s.layers()` reads it. It must hold every opaque pixel above the top of `neck`; `pixme check` notes the ones it misses. |
| `neck` | box | The area behind the chin to backfill when the head moves. It fills from the row just below the box. |
| `brows` | list of boxes | The brow line (often the lower edge of the bangs). |
| `cheeks` | list of boxes | Where a blush goes. |
| `crown` | row | The head's rows above it are the hair that lands a frame late. `s.move` and anchors use it; outfits put a hat there. |
| `body` | box | The part of the body anchors match. Default: the rows below the neck, from one neck-height down. |

A box is `[x, y, w, h]`. Rows of the "body" are everything outside `head`.
