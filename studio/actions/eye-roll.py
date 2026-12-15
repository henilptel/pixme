"""eye-roll: lids drop to half (unimpressed), the irises sweep up and across in an arc (left, up, right), a small
sigh drops the shoulders 1 px, then the eyes come back."""

from _react_px import CREASE, SKIN, WHITE, WHITE_SH, pose, put

from pixme.sdk import Action

NOTES = (
    "Eye roll: the lids drop to half, the irises sweep up and over from left to right, a small sigh drops the "
    "shoulders 1 px, then the eyes open again."
)
IRIS = (22, 36)  # left x of each 4 px iris on the base
WHITES = ((20, 27), (34, 41))


def eyes(s, dx=0, up=0, half=False):
    """Irises moved dx px sideways; up 1 or 2: the iris slides under the upper lid and white shows under it;
    half: the lash line drops a row. The eyes are redrawn in the base's own colours."""
    b = s.base
    f = b.copy()
    for ix, (w0, w1) in zip(IRIS, WHITES, strict=True):

        def eye(x, y, c):
            put(f, [(x, y)], c, "eye")

        for x in range(max(w0, ix), min(w1 + 1, ix + 4)):  # clear the iris to plain whites
            eye(x, 25, WHITE_SH)
            eye(x, 26, WHITE)
            eye(x, 27, SKIN)
        for i in range(4):
            x = ix + i + dx
            if up == 1:
                eye(x, 25, b[ix + i, 26])
                eye(x, 26, b[ix + i, 27])
                eye(x, 27, WHITE)
            elif up == 2:
                eye(x, 25, b[ix + i, 27])
                eye(x, 26, WHITE)
                eye(x, 27, WHITE)
            else:
                for y in (25, 26, 27):
                    eye(x, y, b[ix + i, y])
        if up:  # white under the iris runs a little wider than it
            for x in (ix - 1 + dx, ix + 4 + dx):
                if w0 <= x <= w1:
                    eye(x, 27, WHITE)
        if half:  # heavy upper lid: the lash line one row lower, lid skin above it
            for x in range(w0, w1 + 1):
                eye(x, 25, b[x, 24])
                eye(x, 24, CREASE)
    return f


def build(s):
    a = Action("eye-roll", loop=False, notes=NOTES)
    half = eyes(s, half=True)
    seq = [  # (face, body y, ms)
        (s.base, 0, 140),
        (half, 0, 260),  # unimpressed
        (eyes(s, -2), 0, 80),  # the roll: left...
        (eyes(s, -1, up=1), 0, 70),
        (eyes(s, 0, up=2), 0, 300),  # ...all the way up, held
        (eyes(s, 1, up=1), 0, 70),
        (eyes(s, 2), 0, 90),  # ...and right
        (eyes(s, 2, half=True), 0, 120),
        (half, 1, 200),  # sigh: the shoulders drop
        (half, 1, 220),
        (half, 0, 160),
        (s.base, 0, 220),
    ]
    for f, by, ms in seq:
        a.hold(pose(f, by=by), ms)
    return a
