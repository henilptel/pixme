# pixme.sdk reference

An action is `actions/<name>.py` with one function, `build(s)`. It gets a `Sprite` and returns an `Action`.
It may import only `pixme.sdk` and `math`, `itertools`, `functools`, `collections`, `dataclasses`, `enum`,
`typing`, `operator`, `__future__`, and shared helpers (below). No `random` (use `s.random()`), no files, no
`getattr`/`eval`/`open`.

```python
from pixme.sdk import Action


def build(s):
    a = Action("blink")  # the name must match the file name
    a.hold(s.base, 120)  # frame, ms
    ...
    return a
```

Coordinates are whole pixels, x from the left, y from the top. A box is `(x, y, w, h)`; a list `[x, y, w, h]`
from the hints works too. Colours are `(r, g, b, a)` tuples.

## Sprite (`s`)

| Name | What it is |
| --- | --- |
| `s.base` | A fresh copy of `base.png` for this action. Copy it before you edit a frame you keep. |
| `s.width`, `s.height` | Canvas size. |
| `s.palette` | The allowed colours. |
| `s.accents` | The extra colours `sprite.json` declares. |
| `s.hints` | The `hints` dict from `sprite.json` (may be empty). |
| `s.color(x, y, expect=None)` | The base colour at (x, y). With `expect="#F0E6DD"` it raises if the base changed. |
| `s.rows(y0, y1)` | The full-width box for rows y0 .. y1-1. |
| `s.random(seed=0)` | A seeded `random.Random`: same action and seed, same numbers. |
| `s.pose(action, i)` | Frame `i` (play order, `-1` the last) of another action of this sprite. Borrow finished parts: `f.paste(s.pose("happy", 3), box)` gives the same smile everywhere. The other action is built fresh; borrowing in a loop is an error. |
| `s.torso(top=None)` | For outfits: the pixels of a plain top's silhouette, from the neck's foot down: shoulders sloping out from `hints.neck` to the arms, then as wide as the base. The base's own outline is the old garment's (a hood makes bulky shoulders). |
| `s.move(face=None, head=(0, 0), crown=None, body=(0, 0))` | A frame with the head of `face` (default the base) moved by `head`, the hair above `hints.crown` by `crown` (default: with the head; the head's previous offset for hair that lands late) and the body by `body`. The frame remembers the offsets as its anchors. Needs hints.head and hints.neck. |
| `s.layers(frame=None, crown=0)` | `(head, body, crown)`: the frame (default the base) cut by `hints.head` (a box or a list of boxes), the neck backfilled from the row below `hints.neck`. `crown=9` moves rows 0-8 of the head into `crown`, for hair that lands late. Stack as `Frame.stack(body, head, crown)`. |

## Action

| Name | What it does |
| --- | --- |
| `Action(name, loop=False, notes="", after="", outfits=None)` | A new action. `outfits=["santa"]`: drawn already wearing those outfits, so it is shown only with them. `notes` is one sentence; it shows in the preview. `after="sleep"`: a one-shot that starts on sleep's last frame instead of the base (it still ends on the base). |
| `a.hold(frame, ms, head=None, crown=None, body=None)` | Appends a snapshot of `frame`, shown for `ms` (an int, 40..10000). Returns `a`. `head`, `crown`, `body`: where those parts are in this frame, as `(dx, dy)` from the base (its anchors). A frame from `s.move` knows them; leave them out and `pixme render` finds them by matching. Outfits use anchors to dress every frame. |
| `a.frames` | The list of `(Frame, ms)`. |

## Frame

Mutating methods change the frame in place and return it, so calls chain.

| Name | What it does |
| --- | --- |
| `Frame(w, h)` | An empty (clear) frame. |
| `f[x, y]` | Read a colour. Outside the canvas reads `CLEAR`. |
| `f[x, y] = c` | Write a colour (tuple or `"#RRGGBB"`). Outside the canvas raises `OutsideCanvas`. |
| `f.copy()` | A copy. |
| `f.colors()` | The set of colours with alpha > 0. |
| `f.fill(box, c)` | Fill a box with one colour. |
| `f.line(x0, y0, x1, y1, c)` | A 1 px line, both ends included. |
| `f.stamp(x, y, art, colors, mirror=None)` | Draw ASCII art (list of strings) with its top left at (x, y). Characters not in `colors` are skipped. A `colors` value may be a function `(x, y) -> colour` of the pixel it lands on. `mirror=30.5` also draws it flipped around that x (both copies). |
| `f.paste(src, box=None, dx=0, dy=0)` | Copy `src`'s pixels in `box` here, moved by (dx, dy). Copies clear pixels too. |
| `f.backfill(box, from_row)` | In `box`, each clear pixel takes the colour at (x, from_row). Use it behind the chin. |
| `f.split(*boxes)` | `(inside, outside)`: two layers, the pixels inside the boxes and the rest. |
| `f.shift(dx=0, dy=0, fill=False)` | A new frame moved by (dx, dy); content past the edge is cut. `fill=True` repeats the layer's edge row and column into the gap it leaves; `fill="y"` only rows, `fill="x"` only columns. |
| `Frame.stack(*layers)` | Composite bottom to top. A pixel with alpha > 0 replaces the one below; no blending. |

## Helpers

| Name | What it does |
| --- | --- |
| `rgba("#RRGGBB")` | A hex string to a colour tuple. |
| `hexstr(c)` | A colour tuple to `"#RRGGBB"`. |
| `CLEAR` | `(0, 0, 0, 0)`. |
| `tween(a, b, n, ease=ease_in_out)` | n whole-pixel values from a to b, both included. `tween(0, 3, 4)` is `[0, 1, 2, 3]`. |
| `linear`, `ease_in`, `ease_out`, `ease_in_out` | Easing curves for `tween`. |
| `lag(offsets, loop=False, start=(0, 0), max_step=1)` | Follow-through: each frame gets the previous frame's offset, at most `max_step` px from its own. Give it the head's `(dx, dy)` per frame; use the result for the hair. |
| `OutsideCanvas` | Raised by a write outside the canvas. |

## Recipes

### Close an eye (from `hints.eyes`)

Look at the eye in `pixme map` first. When the top row of the eye box is a lash line (one dark colour across
the eye), move that line down:

```python
x, y, w, h = s.hints["eyes"][0]
skin = s.color(x + w // 2, y + h + 1)  # the cheek just below the eye
half = s.base.copy().paste(s.base, (x, y, w, 1), dy=1).fill((x, y, w, 1), skin)
closed = s.base.copy().fill((x, y, w, h), skin).paste(s.base, (x, y, w, 1), dy=h - 2)
```

When the eye has no lash line (the top row is the pupil, the iris or the white), close it to one line in the
darkest colour of the eye. The half frame keeps the lower half of the eye, so it differs from the closed one:

```python
x, y, w, h = s.hints["eyes"][0]
skin = s.color(x + w // 2, y + h + 1)  # the cheek just below the eye
dark = min((s.base[i, j] for j in range(y, y + h) for i in range(x, x + w) if s.base[i, j][3]), key=sum)
half = s.base.copy().fill((x, y, w, h // 2), skin)  # the lid covers the top half
closed = s.base.copy().fill((x, y, w, h), skin).line(x, y + h - 1, x + w - 1, y + h - 1, dark)
```

### Close both eyes with one template

The art is the left eye from its outer corner; `mirror` draws the right eye. `L` keeps each column's own lash
colour, so a lash with varying shades stays as it is.

```python
SHUT = ["sssssssss", ".ssssssss", ".LLLLLLLL", "sssssssss"]  # rows 24-27 from x 19: the lash moves to row 26
key = {"s": s.color(30, 33), "L": lambda x, y: s.base[min(max(x, 20), 41), 24]}
shut = s.base.copy().stamp(19, 24, SHUT, key).stamp(19, 24, SHUT, key, mirror=30.5)
```

### Move the head, hair a frame late

```python
from pixme.sdk import Action, Frame, lag


def build(s):
    head, body, _ = s.layers()
    face, _, _ = s.layers(crown=16)  # the head without its crown (pick the row from the sprite)
    offsets = [(0, 0), (0, -1), (0, 1), (0, 1), (0, 0), (0, 0)]
    a = Action("nod")
    for (dx, dy), (hx, hy), ms in zip(offsets, lag(offsets), [100, 80, 90, 160, 90, 200]):
        # whole head at the late offset underneath, the face on top: no gap opens between layers
        a.hold(Frame.stack(body, head.shift(hx, hy), face.shift(dx, dy)), ms)
    return a
```

### Breathe

The body moves up 1 px under the head and its bottom row repeats. Only effect pixels must stay inside
`hints.visible`, so the sprite's own colours may move below it.

```python
head, body, _ = s.layers()
breath = Frame.stack(body.shift(0, -1, fill="y"), head)
```

### Share code between actions

Put shared code in `actions/_name.py` and import it by that name. The file gets the same import lint as an
action, it is never rendered on its own, and nothing runs when it fails the lint.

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

### A small prop

```python
Z = ["###", "..#", ".#.", "#..", "###"]
ink = s.accents[0] if s.accents else min(s.palette, key=sum)  # the accent, or the darkest sprite colour
f = s.base.copy().stamp(48, 4, Z, {"#": ink})  # place it inside hints.visible
```

### Start from another action's pose

A one-shot named `after="sleep"` starts on sleep's last frame instead of the base. Here `sleep.py` ends on
`shut(s)`, so `wake` starts there:

```python
# actions/wake.py
from _face import shut
from pixme.sdk import Action


def build(s):
    return Action("wake", after="sleep").hold(shut(s), 400).hold(s.base, 200)
```
