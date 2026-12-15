"""laugh: eyes shut into happy arcs, the mouth opens wide, the shoulders and head bounce 4 times (getting smaller),
a tear of joy at each eye, then it slows into a smile."""

from _react_px import TEAR, face, pose, put

from pixme.sdk import Action

NOTES = (
    "Laugh: eyes shut into happy arcs and the mouth opens wide, the shoulders and head bounce in a burst that gets "
    "smaller, a tear of joy at each eye, then it slows into a closed smile."
)


def tears(f, n):  # n = 0, 1, 2 rows of tear under each outer eye corner
    f = f.copy()
    for k in range(n):
        put(f, [(19, 27 + k), (42, 27 + k)], TEAR, "overlay")
    return f


def build(s):
    a = Action("laugh", loop=False, notes=NOTES)
    base = s.base
    cheeks = ("celebrate", 3)
    wide = face(s, eyes=("celebrate", 3), mouth=("celebrate", 3), cheeks=cheeks)  # arcs, wide open laugh, blush
    half = face(s, eyes=("celebrate", 3), mouth=("celebrate", 1), cheeks=cheeks)  # mouth smaller (start, end)
    smile = face(s, eyes=("approved", 4), mouth=("approved", 4), cheeks=cheeks)  # arcs, closed smile
    # (face, head y, body y, crown y, ms): up = -1. The crown lands a frame late; the body leads the head on the way up.
    seq = [
        (base, 0, 0, 0, 120),
        (half, 0, 0, 0, 80),
        (wide, 0, -1, 0, 70),  # the laugh bursts: shoulders up first
        (wide, -1, -1, 0, 90),
        (wide, 0, 0, -1, 70),
        (tears(wide, 1), -1, -1, 0, 90),
        (tears(wide, 1), 0, 0, -1, 70),
        (tears(wide, 2), -1, -1, 0, 100),
        (tears(wide, 2), 0, 0, -1, 80),
        (tears(wide, 2), 0, -1, 0, 120),  # a smaller last bounce, the head stays
        (tears(half, 2), 0, 0, 0, 160),
        (tears(smile, 1), 0, 0, 0, 380),  # it slows into a smile
        (smile, 0, 0, 0, 200),
        (base, 0, 0, 0, 200),
    ]
    for f, hy, by, cy, ms in seq:
        a.hold(pose(f, 0, hy, (0, cy), by), ms)
    return a
