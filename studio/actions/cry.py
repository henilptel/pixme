"""cry: the lip wobbles under lifted brows, the eyes squeeze shut (poke's squeeze) and the closed mouth trembles, two
pixel tear streams flow down the cheeks with drops gathering and falling off at the jaw, the shoulders sob, then a
sniff and he recovers. The tears are drawn on the face picture before it is posed, so a drop below row 39 lands in
the body layer and moves with the shoulders."""

from _react_px import LIP, SKIN, TEAR, face, pose, put

from pixme.sdk import Action

NOTES = (
    "Cry: the lip wobbles under lifted brows, the eyes squeeze shut and the closed mouth trembles, two tear streams "
    "flow down the cheeks and drops fall off the jaw while the shoulders sob, then a sniff and he recovers."
)
LIGHT, DEEP = "#D2EEFB", "#4F93C9"  # the accent family: one blue, its light and dark


def wobble(f):
    f = f.copy()
    put(f, [(x, y) for y in (35, 36) for x in range(28, 34)], SKIN, "mouth")
    return put(f, [(28, 36), (29, 35), (30, 35), (31, 36), (32, 36), (33, 35)], LIP, "mouth")  # the lip trembles


def tremble(f):
    """A closed crying mouth that shakes: a 1 px zigzag line, no dark inside."""
    f = f.copy()
    put(f, [(x, y) for y in (34, 35, 36, 37) for x in range(27, 35)], SKIN, "mouth")
    return put(f, [(28, 36), (29, 35), (30, 36), (31, 35), (32, 36), (33, 35)], LIP, "mouth")


# Streams: 2 px wide, from the outer half of each lower lid (row 28) down the cheek to the jaw (row 33).
STREAMS = (20, 40)  # left x of each stream (the left column is the light highlight)
TOP, JAW = 28, 34
L = JAW - TOP


def tears(f, length, t=0, drop=None):
    """length: rows of stream below the lid; t: flow phase (a light gap moves down 1 px a frame);
    drop: None, or the y of a falling drop under the jaw (it detaches at JAW and falls past the neck)."""
    f = f.copy()
    for x in STREAMS:
        for k in range(length):
            y = TOP + k
            gap = (k - t) % 3 == 0 and k > 0
            put(f, [(x, y)], TEAR if gap else LIGHT, "overlay")
            put(f, [(x + 1, y)], TEAR, "overlay")
        if length >= L:  # a drop gathers at the jaw line
            put(f, [(x, JAW), (x + 1, JAW)], TEAR, "overlay")
            put(f, [(x + 1, JAW + 1)], DEEP, "overlay")
        if drop is not None:  # a falling drop has left the face
            put(f, [(x, drop)], LIGHT, "effect")
            put(f, [(x + 1, drop)], TEAR, "effect")
            put(f, [(x, drop + 1), (x + 1, drop + 1)], DEEP, "effect")
    return f


def build(s):
    a = Action("cry", loop=False, notes=NOTES)
    base = s.base
    sad = face(s, eyes=("sad", 2), mouth=("sad", 2))  # brows up in the middle, lids low, mouth down
    shut = face(s, eyes=("poke", 2), mouth=("sad", 2))
    shut_t = tremble(shut)
    seq = [  # (face, head y, body y, crown y, ms)
        (base, 0, 0, 0, 120),
        (sad, 0, 0, 0, 200),
        (wobble(sad), 0, 0, 0, 120),
        (sad, 0, 0, 0, 100),
        (wobble(sad), 0, 0, 0, 140),
        (tears(shut, 2), 0, 0, 0, 90),  # the eyes squeeze, the first tears
        (tears(shut_t, 4, 0), 0, -1, 0, 90),  # sobs: the shoulders jump, the head a frame later;
        (tears(shut, L, 1), -1, -1, 0, 100),  # the mouth trembles between a zigzag and a frown
        (tears(shut_t, L, 2, JAW + 3), 0, 0, -1, 100),  # a drop falls off the jaw
        (tears(shut, L, 0, JAW + 6), 0, -1, 0, 90),
        (tears(shut_t, L, 1), -1, -1, 0, 100),
        (tears(shut, L, 2, JAW + 3), 0, 0, -1, 100),
        (tears(shut_t, L, 0, JAW + 6), 0, -1, 0, 90),
        (tears(shut, L, 1), -1, -1, 0, 110),
        (tears(shut_t, L, 2, JAW + 3), 0, 0, -1, 140),
        (tears(shut, 3, 0), -1, 0, 0, 220),  # a sniff: the head lifts, the streams dry up
        (tears(sad, 1), 0, 0, -1, 300),
        (sad, 0, 0, 0, 220),
        (base, 0, 0, 0, 220),
    ]
    for f, hy, by, cy, ms in seq:
        a.hold(pose(f, 0, hy, (0, cy), by), ms)
    return a
