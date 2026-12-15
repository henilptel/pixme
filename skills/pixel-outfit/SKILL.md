---
name: pixel-outfit
description: Writes an outfit for a pixme sprite (outfits/<name>.py: a hat or head piece, and new clothes such as a coat, a t-shirt, a sweater, a suit or a shirt) that pixme puts on every frame of every action without redrawing them, then renders, checks and looks at it. Use when the user wants their avatar dressed differently in all animations (Santa, a suit, a uniform, a party hat, winter clothes), or wants to change or fix an outfit.
license: MIT
---

# pixel-outfit: one outfit, every action

An outfit is `outfits/<name>.py` in the sprite folder with one function, `build(s)`, that returns an `Outfit`.
`pixme outfit` puts it on every frame of every action, using where each frame's head and body are (its anchors in
`sprite.json`), so nothing is redrawn and the result is the same on every run. The plain actions never change.

## Run pixme

Run `pixme --version` first. If `command not found`, install pixme as [docs/install.md](../../docs/install.md) says
(with the user's OK). Run the commands below inside the sprite folder (the one with `sprite.json`), or add
`--dir <folder>`.

## Before you write

1. `pixme check` passes, and `sprite.json` has `hints.head`, `hints.neck` and `hints.crown` (the row above which the
   hair is the top of the head; see the `pixel-init` skill, "Hints"). Without them there are no anchors.
2. Run `pixme colors`. It lists the body's colours (base pixels outside `hints.head`) and the colours the actions add
   that the base does not have, with the actions that use them. From it, pick:
   - **the old clothes' fill shades**: the body colours that are the current top (not skin, not the outlines the face
     and hands also use; `(also in the head)` marks those), **plus** any added colour that is a sleeve's own shade (a
     highlight that only raised arms use). These go in `recolor`.
   - **props**: added colours that belong to things, not clothes (a laptop's metal, a mug). A body colour marked
     `PROP?` is one an action draws far more of than the body has: a prop shares it. Keep it out of `recolor` (or the
     prop gets recoloured), and if an old-clothes colour is a prop's outline, list the prop's *own* colours in `props`:
     an old-clothes pixel touching one of them is then the prop's edge and is left alone. Only pixels that touch a
     prop colour are protected, and never list a colour the face or hands also use (`(also in the head)`): sleeves
     next to a hand would stop being dressed.
3. Run `pixme map` to see the body's shape: where the neck and neckline are, what the old clothes have that the new
   ones must lose (a hood, a zip, drawstrings). Read the skin colour and the neck's columns off it: the body is every
   base pixel outside `hints.head`, so it includes the neck and any skin in the neckline. Leave those clear in
   `clothes` unless the garment covers them. Where the new neckline shows more neck than the base did, copy the
   base's own neck pixels down (`s.base[x, y]`): its outline and skin then match the jaw's, where colours of your
   own would show a seam. Keep the neck's shape too: if the base's neck curves out at its foot into the shoulders,
   the new neck curves out the same way above the neckline, not straight down into it.
4. Check the headroom for a hat: `pixme map` shows how close the hair is to the top. A hat cannot go above the
   canvas. To make it narrower than the hair (a tall cone), set `hide_hair` to the brim's row: the hair above it that
   the hat does not cover is hidden.
5. **The base's outline is the old garment's, not the body's.** A hood behind the neck makes wide, stepped, bulky
   shoulders; a coat's fur collar does too. Unless the new garment has the same thing (a hood, a big collar), give it
   its own silhouette: `s.torso()` is one (the neck, then shoulders that slope out to the arms, worked out from
   `hints.neck` and the base), and put the old shape that sticks out in `remove`. Painting the new garment into the old outline gives a suit or a t-shirt with hoodie
   shoulders.
6. Get the brief. **New clothes must change the garment, not just its colour.** A recoloured hoodie is still a
   hoodie: paint the new garment from scratch over the body's outline (flat fill, an outline, a few shades), then
   add what makes it that garment: a t-shirt's round neck, a coat's fur collar, a shirt's collar and placket, a
   sweater's knit and ribbed neck.

## Write it

```python
# outfits/tee.py
from pixme.sdk import Frame, Outfit

WHITE, SHADE, LINE = "#F2F2EE", "#C9CBD1", "#5A5F6B"
SLEEVES = {"#7A7A7A": WHITE, "#6C6C6C": WHITE, "#727272": WHITE, "#666162": SHADE, "#5B595A": SHADE,  # the old
           "#4F4F4F": SHADE, "#424242": SHADE}  # top's fill shades, from pixme colors (this sprite's)


def build(s):
    head = {(x, y) for bx, by, bw, bh in s.hints["head"] for y in range(by, by + bh) for x in range(bx, bx + bw)}
    skin = s.color(30, 33)  # the skin colour: read a face pixel's place off pixme map
    nx, ny, nw, nh = s.hints["neck"]
    neck = {(x, y) for y in range(ny, ny + 2 * nh - 1) for x in range(nx, nx + nw) if (x, y) not in head}
    body = s.torso()  # the tee's own silhouette: shoulders sloping from the neck, not the hood's bulk
    right = max(x for x, _ in body)
    tee = Frame(s.width, s.height)
    for x, y in body:  # the new garment, painted in its own shape
        edge = any((x + i, y + j) not in body and (x + i, y + j) not in neck
                   for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= y + j < s.height)
        tee[x, y] = LINE if edge else SHADE if x > right - 12 else WHITE
    # ...then the details that make it a t-shirt: a round neck with a rib band, skin showing above it, a fold.
    # Where the neckline shows more neck than the base did, copy the base's own neck pixels (s.base[x, y]) down to
    # it, keeping the neck's curve out at its foot, so it meets the jaw cleanly.
    gone = Frame(s.width, s.height)  # the old garment's shape the tee does not have (the hood's bulk)
    for y in range(s.height):
        for x in range(s.width):
            q = (x, y)
            if s.base[q][3] and q not in head and q not in neck and not tee[q][3]:
                gone[q] = "#000000"
    return Outfit(
        "tee",  # the name must equal the file name
        notes="A white crew-neck t-shirt.",
        clothes=tee,
        remove=gone,
        recolor=SLEEVES,
        skin=[skin],
    )
```

`Frame` drawing: `fill(box, colour)`, `line(...)`, `stamp(x, y, art, colours, mirror=None)` (ASCII art; `mirror=30.5`
draws it flipped too), `f[x, y] = colour`. The full SDK is in the `pixel-animate` skill, `references/sdk.md`.

| `Outfit(...)` | What it is |
| --- | --- |
| `hat` | A Frame: the head piece drawn on the base at rest (in the base's coordinates), clear elsewhere. It moves with the head in every frame. It covers only its own pixels: hair outside it still shows, so draw it over every tuft it should hide, or set `hide_hair`. Hair that lags a frame and would poke out above `hints.crown` is hidden for you. |
| `swing` | `{offset: Frame}` for -2..2: the hat as it swings after the head moves (a pompom, a tassel). The offset is `2 * (head moved left) + (head moved up)` in px, clamped to -2..2: draw the swinging part shifted the other way, as if it lags. Optional; missing offsets use `hat`. |
| `clothes` | A Frame: the new garment drawn on the base at rest. Where it has a pixel, it replaces the base's body wherever a frame still shows the body (moved with the body's anchor); hands, props and effects in front stay in front. Where it is clear, the old clothes stay. Clothes may go a little outside the base's body, and into the bottom rows of `hints.head` (a collar). A pattern (stripes) drawn here is on the body only; give `recolor` functions to carry it onto a raised sleeve. |
| `remove` | A Frame in the base's coordinates: where it has a pixel (any opaque colour), the base's body is taken away (made clear) wherever a frame still shows it. Use it to drop the old shape the new garment does not have (a hood's bulk on the shoulders): `remove[x, y] = "#000000"` for each pixel the base has and the new clothes do not. |
| `recolor` | `{old: new}`: the old top's fill shades, wherever they show outside the base's body: a raised sleeve, an arm across the chest. A sleeve is found by itself: old-clothes pixels that are not where the base's body shows them. Inside `hints.head` nothing is recoloured. A new colour may be a function `(x, y) -> colour` of the frame pixel, so a raised sleeve gets the garment's pattern: `{"#6C6C6C": lambda x, y: NAVY if y % 3 == 0 else WHITE}`. Do not list outline colours that the face and hands also use, nor `PROP?` colours. |
| `props` | Colours that are props, not clothes. An old-clothes pixel touching one is the prop's edge and is left alone; a lone prop-colour pixel inside a sleeve is the sleeve's detail (recoloured if it is in `recolor`). |
| `tinted` | Leave it out: by default (`"auto"`) a colour the base does not have, close to the base's colour where it shows (a screen's glow on the clothes), carries the same tint onto the new clothes. Give a list only to name the tinted colours yourself. |
| `skin` | The skin colours. Clothes are not drawn over skin right next to something in front of the body (a hand at the chin). A trade-off: skin next to a prop in front of the neck stays skin too. Without `skin`, clothes cover the fingers of a hand at the chin, which is worse. |
| `behind_hat` | `{action: colours}`: something an action puts on the head that the hat goes over (headphones' band). By colour, inside the hat only: anything else of those colours under the hat goes behind it too. Find the colours with `pixme sheet music --crop x,y,w,h --scale 12`. |
| `hide_hair` | A row of the base, usually the hat's brim: the hair above it that the hat does not cover is hidden in every frame, as if the hat squashed it. Lets a hat be narrower than the hair. Default: all the hair shows. |
| `leave_out` | `{action: why}`: actions not shown with this outfit. Whole actions only. |

An outfit file may import only `pixme.sdk`, the stdlib modules actions may, and `outfits/_name.py` helpers.

An action drawn already wearing an outfit says `Action("ho-ho", outfits=["santa"])`: it is shown only with that
outfit, and copied as it is.

## The loop

1. **Write** `outfits/<name>.py`.
2. **Render**: `pixme outfit <name>`. It writes `outfits/<name>/frames/` and `outfits/<name>/outfit.json`, and prints
   a `note:` listing actions where the dressing missed old-clothes pixels (where the new clothes should be, or next to
   a sleeve): the plain frame with the most, and where (x,y). Old-clothes pixels showing between things in front
   (between a prop and the chin, through a mug handle) are dressed like the rest of the body. Dressed frame files are
   numbered on their own (equal frames are written once): pair them with the plain ones through `outfit.json`, or
   use the sheets below, which do it for you.
3. **Check**: `pixme check` checks the actions and every outfit. Every `FAIL` must go; the same `note` shows there.
4. **Look**, every action:
   - `pixme sheet --all --outfit <name>` makes `sheets/_all.<name>.1.png`, `.2.png`, ...: every action, a row each,
     every distinct frame, 11 actions to an image. Look at them first: a whole row that looks wrong is easy to spot.
   - `pixme sheet <action> --outfit <name>` makes `sheets/<action>.<name>.png`: each frame plain on the left and
     dressed on the right, big. Open it for every action the overview or the `note` points at, and for every action
     with a raised arm or a prop.
   - Zoom where it matters: `pixme sheet <action> --outfit <name> --crop x,y,w,h --scale 12` shows only that part of
     every frame, plain and dressed, so a 1 px leftover the note names is easy to see.
   - A frame whose clothes sit in the wrong place (a hood fragment, the garment off by a few rows) means pixme placed
     the body wrong there. Each frame's place is in `sprite.json`, `actions.<action>.anchors`: one row per frame,
     `[head dx, dy, crown dx, dy, body dx, dy]` from the base, `null` for a part out of the frame. An outfit cannot
     change them: `leave_out` the action with why, and tell the user which frame.
5. **Judge** with the checklist below. Fix the outfit (or `leave_out` an action, with why) and go round again, up to
   5 rounds.

## Look checklist

| Question | What a "no" looks like |
| --- | --- |
| Does the hat stay on the head? | It lags, floats, or slides as the head moves; hair tufts poke out past it |
| Is anything in front still in front? | A hand, a prop or an effect covered by the hat or the clothes |
| Is the silhouette the new garment's? | Wide, stepped, bulky shoulders from the old hood or collar on a garment that has none |
| Is it a different garment? | It reads as the old top in a new colour (the hood, the zip, the drawstrings still there) |
| Any holes? | The background showing through: a neck cut off from the jaw, a gap `remove` left (the `note` lists them) |
| Any leftovers? | Old-top colours on a sleeve, at the neck or at an edge (the `note` lists where); new clothes on a hand or a prop |
| Do the props keep their own look? | A laptop or a bar recoloured: list its colours in `props` |
| Does every action still read? | An effect lost against the new colours (a red mark on a red hat): note it to the user |

## Done when

- `pixme check` passes for the actions and the outfit, and its `note` names nothing you have not looked at.
- You looked at the overview and at every action with an arm or a prop, plain and dressed; the checklist is a yes, or
  the action is in `leave_out` with why.
- Tell the user what each left-out action is and why, and which actions you are less sure about.
