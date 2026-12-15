"""Hello: the forearm swings up from a low elbow, the open palm waves on an arc beside the cheek with a grin, then
drops."""

from _arm import capsule_arm, palm

from pixme.sdk import Action

NEUTRAL, GRIN, SMILE_CLOSED, SMILE_OPEN = 0, 2, 3, 5  # happy's frames
UP, LEFT, RIGHT = (9, 39), (6, 40), (11, 39)  # where the wrist is
# (face, wrist or None, palm lean, ms)
HELLO = [
    (NEUTRAL, None, 0, 120),
    (SMILE_OPEN, (5, 52), 0, 70),   # the forearm swings up from the elbow
    (GRIN, (7, 45), 0, 60),
    (GRIN, (9, 38), 0, 70),         # a touch past the top
    (GRIN, UP, 0, 110),
    (GRIN, LEFT, -1, 120),          # wave: the forearm pivots, the palm tips with it
    (GRIN, UP, 0, 60),
    (GRIN, RIGHT, 1, 120),
    (GRIN, UP, 0, 60),
    (GRIN, LEFT, -1, 120),
    (GRIN, UP, 0, 60),
    (GRIN, RIGHT, 1, 120),
    (GRIN, UP, 0, 150),
    (SMILE_OPEN, (7, 45), 0, 70),   # drops
    (SMILE_OPEN, (5, 52), 0, 70),
    (SMILE_OPEN, None, 0, 260),
    (NEUTRAL, None, 0, 120),
]


def build(s):
    a = Action("hello", loop=False, notes=" ".join(__doc__.split()))
    hand = palm(s)
    for face, w, lean, ms in HELLO:
        f = s.pose("happy", face)
        if w:
            capsule_arm(f, hand, w, lean)
        a.hold(f, ms)
    return a
