"""Look (waiting): the eyes look left and the head leans 1 px after them, then right, back to centre, and a blink."""

from _face import ASLEEP, HALF, colors, eyes, pose
from pixme.sdk import Action, lag

NOTES = "Waiting: eyes look left, the head leans 1 px after them, then right, back to centre and a blink."
IRIS = [22, 36]  # x of each 4 x 3 iris (rows 25-27)


def face(s, iris=0, lids=None):
    c = colors(s)
    f = s.base.copy()
    for ix in IRIS:  # move the iris; the cells it leaves become eye white (rows 25, 26) or skin (row 27)
        if iris:
            f.fill((ix, 25, 4, 1), c["y"]).fill((ix, 26, 4, 1), c["W"]).fill((ix, 27, 4, 1), c["s"])
            f.paste(s.base, (ix, 25, 4, 3), dx=iris)
    return eyes(s, f, lids) if lids else f


def build(s):
    #       head dx, iris, lids, ms
    keys = [
        (0, 0, None, 700),
        (0, -1, None, 60),  # the eyes go first
        (0, -2, None, 80),
        (-1, -2, None, 110),  # the head leans after them
        (-1, -2, None, 700),
        (0, 0, None, 70),
        (0, 2, None, 70),
        (1, 2, None, 110),
        (1, 2, None, 700),
        (1, 1, None, 60),
        (0, 0, None, 100),
        (0, 0, None, 400),
        (0, 0, HALF, 50),  # blink
        (0, 0, ASLEEP, 70),
        (0, 0, HALF, 50),
    ]
    a = Action("look", loop=True, notes=NOTES)
    for (dx, iris, lids, ms), hair in zip(keys, lag([(dx, 0) for dx, *_ in keys], loop=True), strict=True):
        a.hold(pose(s, face(s, iris, lids), dx=dx, hair=hair), ms)
    return a
