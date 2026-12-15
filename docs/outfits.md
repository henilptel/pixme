# Outfits

An outfit dresses every animation of a sprite without redrawing it: a hat or head piece, and new clothes. Write one
with your agent (the `pixel-outfit` skill), or by hand:

```sh
pixme outfit santa          # writes outfits/santa/frames/ and outfits/santa/outfit.json
pixme check                 # checks the actions and every outfit
pixme sheet nod --outfit santa
```

`outfits/<name>.py` has one function, `build(s)`, that returns an `Outfit` (`from pixme.sdk import Outfit`). The
fields are in the [pixel-outfit skill](../skills/pixel-outfit/SKILL.md).

How it works: every rendered frame has anchors in `sprite.json`, the offsets of its head, the top of its hair and its
body from the base. An action gives them (`s.move`, or `a.hold(frame, ms, head=...)`) or `pixme render` finds them
by matching the base's parts, pixel by pixel. The hat moves with the head's anchor; the clothes replace the base's
body wherever a frame still shows it, moved with the body's anchor; anything in front (a hand, a prop, an effect)
stays in front. The same frames and outfit always give the same pixels, and `pixme check` fails when an outfit's
frames are stale.

The sprite needs `hints.head`, `hints.neck` and `hints.crown` (the rows of hair a hat covers) in `sprite.json`.
