# Writing animations

Each animation is an *action*: a small Python file in `actions/`, `actions/<name>.py`, with one function:
`build(s)`. It gets the sprite and returns the frames. pixme renders it, checks it and shows it. This guide
builds a blink step by step.

You need: a sprite folder (`pixme init`, see [install.md](install.md#cli-only)), and the rules in
[SPEC.md](../skills/pixel-animate/references/SPEC.md). The API is in
[sdk.md](../skills/pixel-animate/references/sdk.md).

## 1. Plan the poses

A blink has three poses: open (the base), half closed, closed. It opens a little slower than it closes:

| Frame | Pose | ms |
| --- | --- | --- |
| 0 | open | 120 |
| 1 | half | 50 |
| 2 | closed | 90 |
| 3 | half | 60 |
| 4 | open | 200 |

The [blink brief](../skills/pixel-animate/references/library/blink.md) has the same table.

## 2. Find the pixels

Open the base big and find the eyes. On the demo sprite each eye has its lash line on row 24, the left one
at x 20-27 and the right one at x 34-41, with the lower lid on row 27. The skin colour is at (30, 33).
(`pixme map` prints the base as a character map with row and column numbers, which makes this easy.)

## 3. Write it

This is the sample action in the engine's tests, `packages/pixme/tests/fixtures/actions/blink.py`:

```python
"""Blink: lids drop to half, close, half, open. Coordinates are for the demo base (me-raised.png)."""

from pixme.sdk import Action

EYES = [(20, 8), (34, 8)]  # (x, width) of each eye's lash line, row 24


def build(s):
    skin = s.color(30, 33, expect="#F0E6DD")
    half, closed = s.base.copy(), s.base.copy()
    for x, w in EYES:
        half.paste(s.base, (x, 24, w, 1), dy=1).fill((x, 24, w, 1), skin)  # lash line down 1 row
        closed.fill((x, 24, w, 4), skin).paste(s.base, (x, 24, w, 1), dy=2)  # lids shut: lash on row 26
    a = Action("blink", loop=False, notes="Lids drop, close and open again.")
    a.hold(s.base, 120)
    a.hold(half, 50)
    a.hold(closed, 90)
    a.hold(half, 60)
    a.hold(s.base, 200)
    return a
```

Line by line:

| Code | Why |
| --- | --- |
| `s.color(30, 33, expect="#F0E6DD")` | Copy the skin colour from the base. `expect` makes the action fail loudly if the base ever changes, instead of drawing with a wrong colour. |
| `s.base.copy()` | Each pose starts from the base. Never edit `s.base` itself. |
| `half.paste(s.base, box, dy=1)` | Copy the lash line one row down: the lid drops. Moving pixels keeps them theirs. |
| `.fill((x, 24, w, 1), skin)` | The row the lash left becomes skin. |
| `closed.fill((x, 24, w, 4), skin)` | The whole eye becomes skin... |
| `.paste(s.base, (x, 24, w, 1), dy=2)` | ...then the lash line goes back on row 26: a closed lid. |
| `Action("blink", loop=False, notes=...)` | The name must equal the file name. One-shots start and end on the base. |
| `a.hold(frame, ms)` | Append a frame and how long it shows. `hold` copies the frame, so you can keep editing. |

## 4. Render and check

```sh
pixme render blink
pixme check blink
```

```
PASS  blink            imports      only pixme.sdk, allowed stdlib and actions/_*.py helpers
PASS  blink            timing       5 frames, 520 ms
PASS  blink            canvas       inside the canvas
PASS  blink            palette      61 allowed colours
PASS  blink            ends         starts on the base and ends on the base
PASS  blink            determinism  two renders give identical bytes
PASS  blink            built        frames on disk match the source

1 action(s), 0 failure(s)
```

`frames/blink/` holds three files (00, 01, 02): the two half frames and the two open frames are the same
picture, so they share a file. `sprite.json` now has the `blink` entry.

## 5. Look

```sh
pixme sheet blink        # writes sheets/blink.png
pixme preview            # writes preview.html; open it in a browser
```

The sheet shows every frame six times bigger with its number and ms, and a strip at 32 px. Ask:
is it still the same face? Does the blink read at 32 px? Is any pixel left behind?

## 6. When it goes wrong

The checks name the problem. For example, a frame of 30 ms and a colour that is not in the sprite:

```
FAIL  glow             timing       frame 0: 30 ms is outside 40..10000
FAIL  glow             palette      2 colour(s) not in the palette or accents: #3FB950 (frame 1 at 1,1), #00FF00 (frame 1 at 30,35)
```

Fix the source, then render and check again. The [pixel-check skill](../skills/pixel-check/SKILL.md) lists
every check with its fix. Some problems only show on the sheet: when a nod moved the hair and the face as two
layers, a dark line opened between them for one frame. The fix was to draw the whole head at the late offset
underneath and the face on top (the recipe is in [sdk.md](../skills/pixel-animate/references/sdk.md)).

## 7. Make it work for any sprite

The sample hard-codes the demo sprite's coordinates. Put them in `sprite.json` instead, and read them:

```json
"hints": { "eyes": [[20, 24, 8, 4], [34, 24, 8, 4]] }
```

```python
from pixme.sdk import Action


def build(s):
    half, closed = s.base.copy(), s.base.copy()
    for x, y, w, h in s.hints["eyes"]:
        skin = s.color(x + w // 2, y + h + 1)  # the cheek just below the eye
        half.paste(s.base, (x, y, w, 1), dy=1).fill((x, y, w, 1), skin)
        closed.fill((x, y, w, h), skin).paste(s.base, (x, y, w, 1), dy=h - 2)
    a = Action("blink", notes="Lids drop, close and open again.")
    for frame, ms in ((s.base, 120), (half, 50), (closed, 90), (half, 60), (s.base, 200)):
        a.hold(frame, ms)
    return a
```

Now the same file works on any sprite whose hints name its eyes.

## 8. Share code between actions

When two actions draw the same pose, put it in a helper file whose name starts with `_`, and import it:

```python
# actions/_face.py
def shut(s):
    return s.base.copy().fill((20, 24, 8, 4), s.color(30, 33))
```

```python
# actions/blink.py
from _face import shut
from pixme.sdk import Action


def build(s):
    return Action("blink").hold(s.base, 120).hold(shut(s), 90).hold(s.base, 200)
```

pixme never renders `_face.py` on its own. It lints the helper like an action, and runs nothing if either
fails. The demo's `examples/demo/actions/_face.py` holds its eye templates and two ways to move the head.

## 9. Start from another action

A one-shot starts on the base. One that always follows another action, like waking after sleep, starts where
that action ends instead: `Action("wake", after="sleep")`. `pixme check` then wants the first frame to equal
sleep's last frame, and the last frame to be the base. `sprite.json` records `"after": "sleep"`, so a player
knows to play it from there.

## Rules of thumb

- Move and copy pixels that exist; do not draw features from scratch.
- Key poses first, then in-betweens. Hold the key poses longer.
- 1 px steps. 1 px squash. The hair lands a frame late (`lag`). `s.layers()` gives the head, body and crown.
- The body may move below the visible box; effects (accents, new colours) may not.
- Only sprite colours, plus at most one declared accent.
- An action may import only `pixme.sdk`, a few pure stdlib modules and `actions/_*.py` helpers. Use `s.random(seed)` for randomness.
