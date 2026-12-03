# pixme.sdk reference

An action is `actions/<name>.py` with one function, `build(s)`. It gets a `Sprite` and returns an `Action`.
It may import only `pixme.sdk` and `math`, `itertools`, `functools`, `collections`, `dataclasses`, `enum`,
`typing`, `operator`, `__future__`. No `random` (use `s.random()`), no files, no `getattr`/`eval`/`open`.

```python
from pixme.sdk import Action

def build(s):
    a = Action("blink")            # the name must match the file name
    a.hold(s.base, 120)            # frame, ms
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

## Action

| Name | What it does |
| --- | --- |
| `Action(name, loop=False, notes="")` | A new action. `notes` is one sentence; it shows in the preview. |
| `a.hold(frame, ms)` | Appends a snapshot of `frame`, shown for `ms` (an int, 40..10000). Returns `a`. |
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
| `f.stamp(x, y, art, colors)` | Draw ASCII art (list of strings) with its top left at (x, y). Characters not in `colors` are skipped. |
| `f.paste(src, box=None, dx=0, dy=0)` | Copy `src`'s pixels in `box` here, moved by (dx, dy). Copies clear pixels too. |
| `f.backfill(box, from_row)` | In `box`, each clear pixel takes the colour at (x, from_row). Use it behind the chin. |
| `f.split(*boxes)` | `(inside, outside)`: two layers, the pixels inside the boxes and the rest. |
| `f.shift(dx=0, dy=0, fill=False)` | A new frame moved by (dx, dy); content past the edge is cut. `fill=True` repeats the layer's edge row or column into the gap it leaves. |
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

```python
x, y, w, h = s.hints["eyes"][0]
skin = s.color(x + w // 2, y + h + 1)                         # the cheek just below the eye
half = s.base.copy().paste(s.base, (x, y, w, 1), dy=1).fill((x, y, w, 1), skin)
closed = s.base.copy().fill((x, y, w, h), skin).paste(s.base, (x, y, w, 1), dy=h - 2)
```

### Move the head, hair a frame late

```python
from pixme.sdk import Action, Frame, lag

def build(s):
    head, body = s.base.split(s.hints["head"])
    nx, ny, nw, nh = s.hints["neck"]
    body.backfill((nx, ny, nw, nh), ny + nh)        # skin behind the chin
    _, face = head.split(s.rows(0, 16))              # the head without its crown (pick the row from the sprite)
    offsets = [(0, 0), (0, -1), (0, 1), (0, 1), (0, 0), (0, 0)]
    a = Action("nod")
    for (dx, dy), (hx, hy), ms in zip(offsets, lag(offsets), [100, 80, 90, 160, 90, 200]):
        # whole head at the late offset underneath, the face on top: no gap opens between layers
        a.hold(Frame.stack(body, head.shift(hx, hy), face.shift(dx, dy)), ms)
    return a
```

### A small prop

```python
Z = ["###", "..#", ".#.", "#..", "###"]
ink = s.accents[0] if s.accents else min(s.palette, key=sum)   # the accent, or the darkest sprite colour
f = s.base.copy().stamp(48, 4, Z, {"#": ink})                  # place it inside hints.visible
```
