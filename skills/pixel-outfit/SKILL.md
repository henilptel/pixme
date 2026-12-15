---
name: pixel-outfit
description: Writes an outfit for a pixme sprite (outfits/<name>.py: a hat or head piece, and new clothes such as a coat, a t-shirt, a sweater, a suit or a shirt) that pixme puts on every frame of every action without redrawing them, then renders, checks and looks at it. Use when the user wants their avatar dressed differently in all animations (Santa, a suit, a uniform, a party hat, winter clothes), or wants to change or fix an outfit.
license: MIT
---

# pixel-outfit: one outfit, every action

An outfit is `outfits/<name>.py` in the sprite folder with one function, `build(s)`, that returns an `Outfit` drawn
**once, on the rest pose**. `pixme outfit` puts it on every frame of every action. It does not guess: every rendered
frame has a parts map beside it (`frames/<action>/NN.map.png`) that says, for each pixel, what it is (skin, hair,
garment, sleeve, hand, prop, effect, ...) and which pixel of the rest pose it shows. So a garment pixel of any frame
takes your garment's colour at that rest pixel; a sleeve pixel takes your sleeve colour for its shade; the hat moves
with the hair under it and goes behind hands, props and effects. The same outfit always gives the same pixels.

## Run pixme

Run `pixme --version` first. If `command not found`, install pixme as [docs/install.md](../../docs/install.md) says
(with the user's OK). Run the commands below inside the sprite folder (the one with `sprite.json`), or add
`--dir <folder>`.

## Before you write

0. Outfits dress animations drawn by code (actions/<name>.py, written with the pixel-animate skill): that is where
   each pixel's part is recorded. An animation imported as finished pictures (baked pixel data) has its changed
   pixels tagged "prop", and an outfit leaves them as they are: tell the user, and redraw it as code if it matters.

1. The sprite has parts. `pixme parts` proposes `base.parts.png` (what each pixel of the rest pose is) and
   `base.under.png` (what is under the clothes: the neck and bare shoulders) if they are missing, draws
   `sheets/_base.parts.png`, and lists the colours of the parts an outfit replaces. If it wrote either file, show
   the user `sheets/_base.parts.png` and the under-layer once, then `pixme render` (every frame gets its map).
   `pixme check` must pass: its `parts` row proves every frame's map is true.
2. Look at the rest pose (`pixme sheet --base`, `pixme map`) and get the brief. **The new garment must change the
   garment, not its colour**: a recoloured hoodie is still a hoodie. Draw what makes it that garment: a t-shirt's
   round neck, a coat's collar, a shirt's collar and placket, a suit's lapels and a tie with a knot, a sweater's
   knit and ribbed neck.
3. **Give the garment its own silhouette.** The base's outline belongs to its old garment: a hood behind the neck
   makes wide, stepped, bulky shoulders. Unless the new garment has a hood or a big collar too, start from
   `s.torso()`: the shoulders sloping out from the neck to the arms. It starts at the neck's foot (row
   `hints.neck` y + 2 * height - 1; print `min(y for _, y in s.torso())`), as wide as the neck; `s.torso(top=row)`
   starts it elsewhere. Where your garment is clear, the under-layer shows (bare neck and shoulders), and outside it
   the background.
   **What a garment can paint:** the body (the pixels `pixme map --parts` marks `g` garment and `n` neck) and
   anything beyond the base, which moves with the body. It never paints the head: the jaw, the chin and the face
   (`o`, `s`) stay as they are, so a collar drawn over them is lost. Draw collars on body rows; a standing collar
   goes up the neck, not over the chin.
4. **Keep the neck.** Where the neckline shows neck, copy the base's own neck pixels
   (`garment.paste(s.base, (x, y, 1, 1))`): its outline and skin then meet the jaw cleanly, with its curve out at
   its foot. Colours of your own there show a seam.
5. **Hats sit on the hair.** A hat must cover the hair it should hide at rest; hair under it stays under it in every
   frame, however the hair moves. A hat cannot go above the canvas: for a tall cone on a sprite whose hair nearly
   touches the top, make it narrower and set `hide_hair` to its brim's row.

Tools to look before and while you draw:
- `pixme map --parts [Y0 Y1]`: the rest pose as text, one letter per part (key at the end); `--action A --frame N`
  shows a frame of an action instead. `pixme map` gives the colours.
- `print(...)` inside `build(s)` prints while `pixme outfit` runs: print `s.torso()`'s rows, `s.base.tag(x, y)`,
  `s.hints` (the head, neck and crown boxes).
- The parts maps beside frames are PNGs: R the part id (`pixme.parts.PARTS`), G and B the rest pixel's x + 1 and
  y + 1 (0: drawn by the action), A 255 - extra (a sleeve's shade, a side).

## Write it

```python
# outfits/tee.py
from pixme.sdk import Frame, Outfit

WHITE, SHADE, LINE = "#F2F2EE", "#C9CBD1", "#5A5F6B"
RIB = "#DADCE2"


def build(s):
    body = s.torso()  # the tee's own shape: shoulders sloping from the neck, not the old hood's bulk
    nx, ny, nw, nh = s.hints["neck"]
    right = max(x for x, _ in body)
    tee = Frame(s.width, s.height)
    for x, y in body:
        edge = any((x + i, y + j) not in body for i, j in ((1, 0), (-1, 0), (0, -1), (0, 1)) if 0 <= y + j < s.height)
        tee[x, y] = LINE if edge else SHADE if x > right - 12 else WHITE
    top = min(y for _, y in body)
    for x in range(nx - 1, nx + nw + 1):  # a ribbed crew neck along the top
        tee[x, top] = LINE if x in (nx - 1, nx + nw) else RIB
    for y in range(ny, top):  # above it, the neck as the base has it
        for x in range(nx, nx + nw):
            if s.base.tag(x, y)[0] == "neck":  # only neck: the old garment's pixels here would show
                tee.paste(s.base, (x, y, 1, 1))
    return Outfit(
        "tee",  # the name must equal the file name
        notes="A white crew-neck t-shirt.",
        garment=tee,
        sleeves=[WHITE, WHITE, SHADE, LINE],  # light, mid, dark, outline
    )
```

`Frame` drawing: `f[x, y] = colour`, `fill(box, colour)`, `line(...)`, `stamp(x, y, art, colours, mirror=None)`
(ASCII art; `mirror=30.5` also draws it flipped around that x), `paste(src, box, dx, dy)`. `s.base.tag(x, y)` is
(part, source, extra) of a rest pixel. The full SDK is in the `pixel-animate` skill, `references/sdk.md`.

| `Outfit(...)` | What it is |
| --- | --- |
| `garment` | A Frame on the rest pose: the new clothes in their own shape, with any neck their neckline shows. Every frame's garment and neck pixels take its colour at the rest pixel they show (a screen's glow on them carries over). Where it is clear, the under-layer shows. Pixels beyond the base's body (a wider coat, a collar over the hair's ends) move with the body. |
| `sleeves` | An arm's clothes, which actions draw and tag with a shade (0 light, 1 mid, 2 dark, 3 outline or cuff). Simplest: `[light, mid, dark, outline]`. A pattern: a function `(x, y, shade) -> colour` (stripes follow the frame's rows: `lambda x, y, shade: LINE if shade == 3 else NAVY if y % 3 == 0 else WHITE`). Or `{old colour: new colour or such a function}` to map the colours the actions drew (`pixme parts` lists them by shade); colours not in it stay. Actions draw arms long: short sleeves are a function that gives skin colours away from where the arm enters the canvas (arms come in from the bottom edge, so: sleeve near the bottom, skin above). |
| `hat` | A Frame on the rest pose. It moves with the hair just under its lower edge, so it follows a tilt and not a lagging crown; it goes over hair, skin and the garment, behind hands, props, effects and face wear. |
| `swing` | `{offset: Frame}` for -2..2: the hat as it swings for one frame after the head moves (a pompom, a tassel). The offset is `2 * dx + dy` of the head's move since the last frame, where dx > 0 is a move to the left and dy > 0 a move up, clamped to -2..2: +2 or +1 after a move left or up, -2 or -1 after a move right or down. Draw the swinging part lagging behind the move (after a move left, the pompom hangs to the right of its rest place). Keep every variant on the canvas. Missing offsets use `hat`. |
| `hide_hair` | A rest-pose row: hair above it is hidden too where the hat does not cover it (a narrow hat). |
| `worn` | `"under"` (default): things worn on the head (headphones) go under the hat; `"over"`: over it. |
| `leave_out` | `{action: why}`: actions not shown with this outfit. |

An outfit file may import only `pixme.sdk`, the stdlib modules actions may, and `outfits/_name.py` helpers.
A worked example on a real sprite: the studio's Santa, `studio/outfits/santa.py` and `_santa.py` in the pixme repo
(a coat that keeps the hood's shape, a fur collar, a hat with a swinging pompom).

An action drawn already wearing an outfit says `Action("ho-ho", outfits=["santa"])`: shown only with that outfit.

## The loop

1. **Write** `outfits/<name>.py`.
2. **Render**: `pixme outfit <name>` writes `outfits/<name>/frames/` and `outfits/<name>/outfit.json`.
3. **Check**: `pixme check` re-dresses every frame and compares; it must pass. Its NOTE lines about seams or a
   floating hand are about the animations, not your outfit: leave them.
4. **Look**, every action, before you show anything:
   - `pixme sheet --all --outfit <name>`: every action, a row each (`sheets/_all.<name>.N.png`, 11 to an image).
   - `pixme sheet <action> --outfit <name>`: each frame plain and dressed side by side, big. Open it for every
     action with an arm, a prop, a tilt or a lifted head.
   - `pixme sheet <action> --outfit <name> --frame N --scale 10` (one frame, big, plain beside dressed; add
     `--crop x,y,w,h` to see single pixels). These get their own file names.
5. **Judge** with the checklist. Fix the outfit (or `leave_out` an action, with why) and go round again, up to 5
   rounds. Judge it yourself first: would someone name the garment at a glance?

## Look checklist

| Question | What a "no" looks like |
| --- | --- |
| Is it the garment asked for? | It reads as the old top in a new colour; a tie with no knot; lapels you cannot see |
| Is the silhouette the garment's? | Wide, stepped, bulky shoulders from the old hood on a garment that has none |
| Does the neck meet the jaw? | A seam of other colours; a straight tube with no curve out at its foot; a gap |
| Does the hat stay on? | It slides off the hair in a tilt; hair poking out; background showing beside it |
| Is everything in front still in front? | A hand, a prop or an effect covered by the hat or the garment |
| Does every action still read? | An effect lost against the new colours (a red mark on a red hat): tell the user |

## Done when

- `pixme check` passes for the actions and the outfit.
- You looked at the overview and at every action with an arm, a prop, a tilt or a lifted head, plain and dressed,
  and the checklist is a yes, or the action is in `leave_out` with why.
- Tell the user what each left-out action is and why, and which actions you are less sure about.
