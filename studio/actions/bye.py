"""Bye: a slower, lower wave at chin height with a closed smile, then the hand sinks away."""

from _arm import capsule_arm, palm

from pixme.sdk import Action

NEUTRAL, SMILE_CLOSED, SMILE_OPEN = 0, 3, 5  # happy's frames
UP, LEFT, RIGHT = (8, 43), (6, 44), (10, 43)  # where the wrist is: lower than hello's
# (face, wrist or None, palm lean, ms)
BYE = [
    (NEUTRAL, None, 0, 120),
    (SMILE_OPEN, (5, 52), 0, 110),  # slower and lower: the hand stops at chin height
    (SMILE_OPEN, (7, 46), 0, 110),
    (SMILE_CLOSED, UP, 0, 220),
    (SMILE_CLOSED, LEFT, -1, 220),
    (SMILE_CLOSED, UP, 0, 100),
    (SMILE_CLOSED, RIGHT, 1, 220),
    (SMILE_CLOSED, UP, 0, 100),
    (SMILE_CLOSED, LEFT, -1, 240),
    (SMILE_CLOSED, UP, 0, 280),
    (SMILE_CLOSED, (7, 47), 0, 130),  # sinks away
    (SMILE_CLOSED, (5, 52), 0, 130),
    (SMILE_CLOSED, None, 0, 500),
    (NEUTRAL, None, 0, 120),
]


def build(s):
    a = Action("bye", loop=False, notes=__doc__.strip())
    hand = palm(s)
    for face, w, lean, ms in BYE:
        f = s.pose("happy", face)
        if w:
            capsule_arm(f, hand, w, lean)
        a.hold(f, ms)
    return a
