"""eye-roll: lids drop to half (unimpressed), the irises sweep up and across in an arc (left, up, right), a small
sigh drops the shoulders 1 px, then the eyes come back."""

from _px import BASE, CREASE, SKIN, WHITE, WHITE_SH, pose, write

IRIS = (22, 36)  # left x of each 4 px iris on the base
WHITES = ((20, 27), (34, 41))
B = BASE.load()


def eyes(dx=0, up=0, half=False):
    """Irises moved dx px sideways; up 1 or 2: the iris slides under the upper lid and white shows under it;
    half: the lash line drops a row."""
    f = BASE.copy()
    p = f.load()
    for ix, (w0, w1) in zip(IRIS, WHITES, strict=True):
        for x in range(w0, w1 + 1):  # clear the iris to plain whites
            if ix <= x < ix + 4:
                p[x, 25], p[x, 26], p[x, 27] = WHITE_SH, WHITE, SKIN
        for i in range(4):
            x = ix + i + dx
            if up == 1:
                p[x, 25], p[x, 26], p[x, 27] = B[ix + i, 26], B[ix + i, 27], WHITE
            elif up == 2:
                p[x, 25], p[x, 26], p[x, 27] = B[ix + i, 27], WHITE, WHITE
            else:
                for y in (25, 26, 27):
                    p[x, y] = B[ix + i, y]
        if up:  # white under the iris runs a little wider than it
            for x in (ix - 1 + dx, ix + 4 + dx):
                if w0 <= x <= w1:
                    p[x, 27] = WHITE
        if half:  # heavy upper lid: the lash line one row lower, lid skin above it
            for x in range(w0, w1 + 1):
                p[x, 25] = B[x, 24]
                p[x, 24] = CREASE
    return f


HALF = eyes(half=True)
SEQ = [  # (face, body y, ms)
    (BASE, 0, 140),
    (HALF, 0, 260),  # unimpressed
    (eyes(-2), 0, 80),  # the roll: left...
    (eyes(-1, up=1), 0, 70),
    (eyes(0, up=2), 0, 300),  # ...all the way up, held
    (eyes(1, up=1), 0, 70),
    (eyes(2), 0, 90),  # ...and right
    (eyes(2, half=True), 0, 120),
    (HALF, 1, 200),  # sigh: the shoulders drop
    (HALF, 1, 220),
    (HALF, 0, 160),
    (BASE, 0, 220),
]

write(
    "eye-roll",
    [(pose(f, by=by), ms) for f, by, ms in SEQ],
    "Eye roll: the lids drop to half, the irises sweep up and over from left to right, a small sigh drops the "
    "shoulders 1 px, then the eyes open again.",
)
