"""cry: the lip wobbles under lifted brows, the eyes squeeze shut and the closed mouth trembles, two pixel tear
streams flow down the cheeks with drops gathering and falling off at the jaw, the shoulders sob, then a sniff and he
recovers."""

import sys

from _px import BASE, LIP, SKIN, face, pose, put, rgb, write

TEAR, LIGHT, DEEP = rgb(0x9CD3F0), rgb(0xD2EEFB), rgb(0x4F93C9)  # the accent family: one blue, its light and dark

SAD = face(eyes=("sad", 2), mouth=("sad", 2))  # brows up in the middle, lids low, mouth down
SQUEEZE = sys.argv[1] if len(sys.argv) > 1 else "poke"
SHUT = face(eyes=("poke", 2) if SQUEEZE == "poke" else ("yawn", 3), mouth=("sad", 2))


def wobble(f):
    f = f.copy()
    put(f, [(x, y) for y in (35, 36) for x in range(28, 34)], SKIN)
    put(f, [(28, 36), (29, 35), (30, 35), (31, 36), (32, 36), (33, 35)], LIP)  # the lip trembles
    return f


def tremble(f):
    """A closed crying mouth that shakes: a 1 px zigzag line, no dark inside."""
    f = f.copy()
    put(f, [(x, y) for y in (34, 35, 36, 37) for x in range(27, 35)], SKIN)
    put(f, [(28, 36), (29, 35), (30, 36), (31, 35), (32, 36), (33, 35)], LIP)
    return f


# Streams: 2 px wide, from the outer half of each lower lid (row 28) down the cheek to the jaw (row 33).
STREAMS = (20, 40)  # left x of each stream (the left column is the light highlight)
TOP, JAW = 28, 34


def tears(f, length, t=0, drop=None):
    """length: rows of stream below the lid; t: flow phase (a light gap moves down 1 px a frame);
    drop: None, or the y of a falling drop under the jaw (it detaches at JAW and falls past the neck)."""
    f = f.copy()
    for x in STREAMS:
        for k in range(length):
            y = TOP + k
            gap = (k - t) % 3 == 0 and k > 0
            put(f, [(x, y)], TEAR if gap else LIGHT)
            put(f, [(x + 1, y)], TEAR)
        if length >= JAW - TOP:  # a drop gathers at the jaw line
            put(f, [(x, JAW), (x + 1, JAW)], TEAR)
            put(f, [(x + 1, JAW + 1)], DEEP)
        if drop is not None:
            put(f, [(x, drop)], LIGHT)
            put(f, [(x + 1, drop)], TEAR)
            put(f, [(x, drop + 1), (x + 1, drop + 1)], DEEP)
    return f


L = JAW - TOP
SHUT_T = tremble(SHUT)
SEQ = [  # (face, head y, body y, crown y, ms)
    (BASE, 0, 0, 0, 120),
    (SAD, 0, 0, 0, 200),
    (wobble(SAD), 0, 0, 0, 120),
    (SAD, 0, 0, 0, 100),
    (wobble(SAD), 0, 0, 0, 140),
    (tears(SHUT, 2), 0, 0, 0, 90),  # the eyes squeeze, the first tears
    (tears(SHUT_T, 4, 0), 0, -1, 0, 90),  # sobs: the shoulders jump, the head a frame later;
    (tears(SHUT, L, 1), -1, -1, 0, 100),  # the mouth trembles between a zigzag and a frown
    (tears(SHUT_T, L, 2, JAW + 3), 0, 0, -1, 100),  # a drop falls off the jaw
    (tears(SHUT, L, 0, JAW + 6), 0, -1, 0, 90),
    (tears(SHUT_T, L, 1), -1, -1, 0, 100),
    (tears(SHUT, L, 2, JAW + 3), 0, 0, -1, 100),
    (tears(SHUT_T, L, 0, JAW + 6), 0, -1, 0, 90),
    (tears(SHUT, L, 1), -1, -1, 0, 110),
    (tears(SHUT_T, L, 2, JAW + 3), 0, 0, -1, 140),
    (tears(SHUT, 3, 0), -1, 0, 0, 220),  # a sniff: the head lifts, the streams dry up
    (tears(SAD, 1), 0, 0, -1, 300),
    (SAD, 0, 0, 0, 220),
    (BASE, 0, 0, 0, 220),
]

write(
    "cry",
    [(pose(f, 0, hy, (0, cy), 0, by), ms) for f, hy, by, cy, ms in SEQ],
    "Cry: the lip wobbles under lifted brows, the eyes squeeze shut and the closed mouth trembles, two tear streams "
    "flow down the cheeks and drops fall off the jaw while the shoulders sob, then a sniff and he recovers.",
)
