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
