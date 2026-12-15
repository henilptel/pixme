---
name: pixel-outfit
description: Writes an outfit for a pixme sprite (outfits/<name>.py: a hat or head piece, and new clothes such as a coat, a t-shirt, a sweater or a shirt) that pixme puts on every frame of every action without redrawing them, then renders, checks and looks at it. Use when the user wants their avatar dressed differently in all animations (Santa, a suit, a hoodie colour, a party hat, a uniform), or wants to change or fix an outfit.
license: MIT
---

# pixel-outfit: one outfit, every action

An outfit is `outfits/<name>.py` in the sprite folder with one function, `build(s)`, that returns an `Outfit`.
`pixme outfit` puts it on every frame of every action, using where each frame's head and body are (its anchors), so
nothing is redrawn and the result is the same on every run. The plain actions never change.

## Run pixme

Run `pixme --version` first. If `command not found`, install pixme as [docs/install.md](https://github.com/henilptel/pixme/blob/main/docs/install.md)
says (with the user's OK). Run the commands below inside the sprite folder (the one with `sprite.json`), or add
`--dir <folder>`.

## Before you write

1. `pixme check` passes, and `sprite.json` has `hints.head`, `hints.neck` and `hints.crown` (the rows of hair above
   the forehead; see the `pixel-init` skill, "Hints"). Without them there are no anchors and no outfits.
2. Run `pixme map` and find: the clothes' colours (every shade of the current top), the skin colours, the hair rows
   a hat covers, and the neckline.
3. Get the brief: what the head piece is, and what the clothes are. **New clothes must change the garment, not just
   its colour**: a coat gets a collar and buttons or a fur strip, a t-shirt a round neck and short sleeves, a shirt a
   collar and a placket. A hood that stays is a hoodie in another colour; take it away where the brief says so.

## Write it

```python
# outfits/cap.py
from pixme.sdk import Frame, Outfit

NAVY, NAVY_DARK = "#2F3F6F", "#1E2A4A"
HOODIE = {"#6C6C6C": NAVY, "#5B595A": NAVY_DARK}  # the old top's colours -> the new ones (every shade)


def build(s):
    cap = Frame(s.width, s.height).fill((16, 2, 30, 6), NAVY).fill((16, 7, 30, 1), NAVY_DARK)
    shirt = Frame(s.width, s.height)  # the new clothes, drawn on the base at rest, over the whole body
    for y in range(s.height):
        for x in range(s.width):
            c = s.base[x, y]
            if c[3] and y >= 42:  # read the real body rows from pixme map
                shirt[x, y] = HOODIE.get("#{:02X}{:02X}{:02X}".format(*c[:3]), c)
    # ...then draw what makes it a different garment: a collar, a neckline, buttons, a strip down the front
    return Outfit(
        "cap",  # the name must equal the file name
        notes="A navy cap and a navy shirt with a collar.",
        hat=cap,
        clothes=shirt,
        recolor=HOODIE,  # raised sleeves and other old-top pixels outside the body get the new colours
        skin=["#F0E6DD"],  # every skin colour: a hand in front is never painted over
    )
```

| `Outfit(...)` | What it is |
| --- | --- |
| `hat` | A Frame: the head piece drawn on the base at rest, clear elsewhere. It moves with the head in every frame. |
| `swing` | `{offset: Frame}` for -2..2: the hat as it swings after the head moves (a pompom, a tassel). Optional. |
| `clothes` | A Frame: the new clothes drawn on the base at rest, over the whole body. They replace the base's body wherever a frame still shows it; hands and props in front stay in front. |
| `recolor` | `{old: new}`: the old top's colours where they show outside the base's body (a raised sleeve). List every shade. |
| `props` | Colours that are props, not clothes (a laptop's metal). An old-top pixel touching them is the prop's edge. |
| `tinted` | Colours of the body under a tint (a screen's glow); the clothes get the same tint there. |
| `skin` | The skin colours. |
| `behind_hat` | `{action: colours}`: something an action puts on the head that the hat goes over (headphones' band). |
| `leave_out` | `{action: why}`: actions not shown with this outfit (a peek from the bottom edge shows only a hat). |

An outfit file may import only `pixme.sdk`, the stdlib modules actions may, and `outfits/_name.py` helpers.

An action drawn already wearing an outfit (a Santa action) says `Action("ho-ho", outfits=["santa"])`: it is shown
only with that outfit.

## The loop

1. **Write** `outfits/<name>.py`.
2. **Render**: `pixme outfit <name>`. It writes `outfits/<name>/frames/` and `outfits/<name>/outfit.json`.
3. **Check**: `pixme check` (it checks every outfit too). Every `FAIL` must go.
4. **Look** at every action, plain and dressed side by side: `pixme sheet <action>` and
   `pixme sheet <action> --outfit <name>` (`sheets/<action>.png`, `sheets/<action>.<name>.png`). Leave out
   `ACTION` to make every sheet.
5. **Judge** each action with the checklist below. Fix the outfit (or `leave_out` an action, with why) and go round
   again, up to 5 rounds.

## Look checklist

| Question | What a "no" looks like |
| --- | --- |
| Does the hat stay on the head? | It lags, floats, or slides as the head moves |
| Is anything in front still in front? | A hand, a prop or an effect covered by the hat or the clothes |
| Is it a different garment? | It reads as the old top in a new colour (the hood still there) |
| Any leftovers? | Old-top colours left on a sleeve or at an edge; a stray pixel of the new clothes on a hand or a prop |
| Does every action still read? | An effect now lost against the new colours (a red mark on a red hat): note it, or move it in the action |

## Done when

- `pixme check` passes for the actions and the outfit.
- You looked at every action dressed and plain, and the checklist is a yes, or the action is in `leave_out` with why.
- Tell the user what each left-out action is and why, and which actions you are less sure about.
