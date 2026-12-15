"""gift: a wrapped present rises from below the frame in front of his chest, the way the laptop sits in working. Its
lid pops up with a burst of gold sparkles, his eyes go wide, then a big happy grin; the lid drops back and the present
sinks away. Starts and ends on the base."""

from _react_px import N, face
from _xmas import GOLD, GOLD_SH, GREEN, GREEN_SH, LINE, outline
from pixme.sdk import Action

NOTES = (
    "Gift: a wrapped green present with a gold bow rises in front of his chest, the lid jiggles and pops up in a burst "
    "of gold sparkles, his eyes go wide, then a big grin; the lid drops back and the present sinks away."
)
X0, X1 = 18, 43  # the box, left to right
MID = (X0 + X1) // 2
LID_H = 4
TOP = 50  # the lid's top row when the present is up


def _paint(f, mask, colour):
    """Fill the mask (on the canvas) as the prop, outlined first."""
    mask = {q for q in mask if 0 <= q[1] < N}
    outline(f, mask, "prop")
    for x, y in mask:
        f.put(x, y, colour(x, y), "prop")


def box(f, top, lid_up=0):
    """The present (a prop) with its lid's top edge at row ``top`` (the body runs on below the frame); the lid lifted
    lid_up px. The closed box is green with a gold ribbon down the middle; an open lid also gets its ribbon across
    and a shaded bottom edge, over a dark inside."""
    f = f.copy()
    open_ = lid_up > 0
    lt = top - lid_up  # the lid's top row
    body = {(x, y) for x in range(X0 + 1, X1) for y in range(top + (1 if open_ else LID_H), N)}
    lid = {(x, y) for x in range(X0, X1 + 1) for y in range(lt, lt + LID_H)}

    def plain(x, y):
        if MID - 1 <= x <= MID + 1:
            return GOLD_SH if x >= X1 - 2 or x == MID + 1 else GOLD
        return GREEN_SH if x >= X1 - 2 else GREEN

    _paint(f, body, plain)
    _paint(f, lid, plain)
    if open_:  # the open top: a dark inside behind the front rim, then the lid with its ribbon across
        for x in range(X0 + 2, X1 - 1):
            f.put(x, top + 1, LINE, "prop")
            f.put(x, top + 2, GREEN_SH, "prop")

        def lid_colour(x, y):
            shade = x >= X1 - 2 or y == lt + LID_H - 1
            if MID - 1 <= x <= MID + 1 or y == lt + 1:
                return GOLD_SH if shade or x == MID + 1 else GOLD
            return GREEN_SH if shade else GREEN

        _paint(f, lid, lid_colour)
    # the bow on the lid: two loops either side of a knot
    by = lt - 1
    bow = {(MID, by), (MID - 1, by), (MID + 1, by)}
    for s in (-1, 1):
        bow |= {(MID + s * dx, by - dy) for dx, dy in ((2, 1), (3, 1), (4, 2), (3, 2), (2, 2), (4, 1), (2, 0), (3, 0))}
    _paint(f, bow, lambda x, y: GOLD_SH if y == by else GOLD)
    return f


STAR = [".....", "..g..", ".gGg.", "..g..", "....."]
BIG = ["...g...", "...g...", "..gGg..", "ggGGGgg", "..gGg..", "...g...", "...g..."]


def sparkles(f, top, k):
    """Gold sparkles (effects) bursting up and out of the open box, over the shoulders: step k (1, 2, 3)."""
    ink = {"g": GOLD_SH, "G": GOLD}
    for dx, dy, big in ((-14, -8, True), (14, -8, True), (-8, -12, False), (8, -12, False), (-20, -2, False), (20, -2, False)):
        x, y = MID + dx * k // 3, top + 1 + dy * k // 3
        shape = ["G"] if k == 3 and not big else BIG if big and k >= 2 else STAR
        h = len(shape) // 2
        for j, r in enumerate(shape):
            for i, ch in enumerate(r):
                if ch != "." and 0 <= x - h + i < N and 0 <= y - h + j < N:
                    f.put(x - h + i, y - h + j, ink[ch], "effect")
    return f


def build(s):
    a = Action("gift", loop=False, notes=NOTES)
    wide = face(s, eyes=("surprised", 3), mouth=("surprised", 4))
    grin = face(s, eyes=("celebrate", 3), mouth=("celebrate", 3), cheeks=("celebrate", 3))
    smile = face(s, mouth=("celebrate", 12))

    def frame(f, top, lid_up=0, burst=0):
        f = box(f, top, lid_up)
        return sparkles(f, top - lid_up, burst) if burst else f

    for f, ms in [
        (frame(s.base, 70), 160),
        (frame(smile, 59), 70),  # rises from below
        (frame(smile, 53), 70),
        (frame(smile, 49), 80),  # a touch past...
        (frame(smile, TOP), 360),  # ...and settles
        (frame(smile, TOP, 1), 70),  # the lid jiggles
        (frame(smile, TOP), 90),
        (frame(wide, TOP, 5, 1), 70),  # pop! sparkles burst out
        (frame(wide, TOP, 6, 2), 110),
        (frame(wide, TOP, 6, 3), 300),
        (frame(grin, TOP, 6), 620),  # a big grin
        (frame(smile, TOP, 1), 90),  # the lid drops back
        (frame(smile, TOP), 300),
        (frame(smile, 55), 70),  # and the present sinks away
        (frame(s.base, 62), 70),
        (s.base, 300),
    ]:
        a.hold(f, ms)
    return a
