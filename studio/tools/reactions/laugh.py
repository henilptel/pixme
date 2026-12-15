"""laugh: eyes shut into happy arcs, the mouth opens wide, the shoulders and head bounce 4 times (getting smaller),
a tear of joy at each eye, then it slows into a smile."""

from _px import BASE, TEAR, face, pose, put, write

OPEN = face(eyes=("celebrate", 3), mouth=("celebrate", 3), cheeks=("celebrate", 3))  # arcs, wide open laugh, blush
HALF = face(eyes=("celebrate", 3), mouth=("celebrate", 1), cheeks=("celebrate", 3))  # mouth smaller (start, end)
SMILE = face(eyes=("approved", 4), mouth=("approved", 4), cheeks=("celebrate", 3))  # arcs, closed smile


def tears(f, n):  # n = 0, 1, 2 rows of tear under each outer eye corner
    f = f.copy()
    for k in range(n):
        put(f, [(19, 27 + k), (42, 27 + k)], TEAR)
    return f


# (face, head y, body y, crown y, ms): up = -1. The crown lands a frame late; the body leads the head on the way up.
SEQ = [
    (BASE, 0, 0, 0, 120),
    (HALF, 0, 0, 0, 80),
    (OPEN, 0, -1, 0, 70),  # the laugh bursts: shoulders up first
    (OPEN, -1, -1, 0, 90),
    (OPEN, 0, 0, -1, 70),
    (tears(OPEN, 1), -1, -1, 0, 90),
    (tears(OPEN, 1), 0, 0, -1, 70),
    (tears(OPEN, 2), -1, -1, 0, 100),
    (tears(OPEN, 2), 0, 0, -1, 80),
    (tears(OPEN, 2), 0, -1, 0, 120),  # a smaller last bounce, the head stays
    (tears(HALF, 2), 0, 0, 0, 160),
    (tears(SMILE, 1), 0, 0, 0, 380),  # it slows into a smile
    (SMILE, 0, 0, 0, 200),
    (BASE, 0, 0, 0, 200),
]

write(
    "laugh",
    [(pose(f, 0, hy, (0, cy), 0, by), ms) for f, hy, by, cy, ms in SEQ],
    "Laugh: eyes shut into happy arcs and the mouth opens wide, the shoulders and head bounce in a burst that gets "
    "smaller, a tear of joy at each eye, then it slows into a closed smile.",
)
