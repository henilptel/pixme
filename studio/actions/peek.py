"""peek: he ducks out of the bottom of the frame, then rises slowly until only his hair and eyes show over the
bottom edge, glances left and right, and rises calmly back into the normal avatar, where it rests.

The whole sprite moves (shift); the canvas edge is the "wall" he peeks over. At the peek his eyes sit on rows
54-57 (the hub sees them); the Touch Bar (rows 0-47) sees the hair rise and sink."""

from _react_px import face

from pixme.sdk import Action

NOTES = (
    "Peek: he ducks out of the bottom of the frame, rises slowly until only his hair and eyes show over the edge, "
    "glances left and right, blinks, then rises calmly back into the normal avatar and rests there."
)
PEEK = 30  # eyes (rows 24-27) land on rows 54-57, the top of the cheeks under them


def build(s):
    a = Action("peek", loop=False, notes=NOTES)
    base = s.base
    left, right = face(s, eyes=("look", 2)), face(s, eyes=("look", 6))
    blink = face(s, eyes=("idle", 2))
    for f, dy, ms in [
        (base, 0, 200),
        (base, 2, 60),  # ducks: quick, accelerating
        (base, 8, 50),
        (base, 20, 50),
        (base, 40, 50),
        (base, 61, 420),  # gone
        (base, 52, 120),  # the hair tip rises, slowly
        (base, 46, 110),
        (base, 40, 110),
        (base, 35, 120),
        (base, 33, 130),
        (base, PEEK, 380),  # eyes over the edge: hold
        (left, PEEK, 420),  # glance left
        (base, PEEK, 90),
        (right, PEEK, 420),  # glance right
        (base, PEEK, 160),
        (blink, PEEK, 100),
        (base, PEEK, 200),
        (base, 24, 90),  # a calm rise, easing in...
        (base, 15, 90),
        (base, 8, 100),
        (base, 3, 120),
        (base, 1, 150),
        (base, 0, 1400),  # ...and he rests as the normal avatar
    ]:
        a.hold(f.shift(0, dy), ms)
    return a
