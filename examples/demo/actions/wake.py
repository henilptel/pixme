"""Wake: from the sleep pose the lids open slowly, a stretch lifts the shoulders and the head 1 px, a blink, then idle."""

from _face import ASLEEP, HALF, face, pose
from pixme.sdk import Action, lag

NOTES = "Wake: lids open slowly, a stretch lifts the shoulders and head 1 px, a blink, then the idle pose."


def build(s):
    shut, half, open_ = face(s, ASLEEP), face(s, HALF), s.base
    #       face, head dy, shoulders up, ms
    keys = [
        (shut, 1, False, 400),  # the sleep pose, where sleep ends
        (half, 1, False, 160),  # heavy lids
        (shut, 1, False, 120),
        (half, 1, False, 200),
        (open_, 1, False, 200),
        (shut, 0, True, 120),  # stretch: the shoulders, then the head, go up
        (shut, -1, True, 450),
        (half, 0, False, 120),
        (open_, 0, False, 250),
        (half, 0, False, 50),  # blink
        (shut, 0, False, 70),
        (half, 0, False, 50),
        (open_, 0, False, 200),
    ]
    a = Action("wake", after="sleep", notes=NOTES)
    hair = lag([(0, dy) for _, dy, _, _ in keys], start=(0, 1))  # the crown starts where sleep left it
    for (f, dy, up, ms), lagged in zip(keys, hair, strict=True):
        a.hold(pose(s, f, dy=dy, hair=lagged, breathe=up), ms)
    return a
