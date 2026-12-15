"""thumbs-up: as hello does, the forearm swings up from a low elbow with a thumbs-up fist, stops beside the chin with a
1 px overshoot, a wink while it holds, then the arm swings back down out of the frame."""

from _hands_px import THUMB, arm_hand
from _react_px import face

from pixme.sdk import Action

NOTES = (
    "Thumbs up: the forearm swings up from a low elbow with a thumbs-up fist, stops beside the chin "
    "with a 1 px overshoot, a wink and a smile while it holds, then swings back down."
)
UP = (9, 46)  # wrist; the thumb's tip at row 30, beside the cheek


def build(s):
    a = Action("thumbs-up", loop=False, notes=NOTES)
    smile = face(s, eyes=("approved", 4), mouth=("approved", 4), cheeks=("celebrate", 3))  # closed smile, happy arcs
    open_smile = face(s, mouth=("approved", 4), cheeks=("camera", 3))  # eyes open, smiling
    wink = face(s, eyes=("camera", 3), mouth=("camera", 3), cheeks=("camera", 3))  # right eye shut, cheek up
    for f, w, ms in [  # (face, wrist or None, ms)
        (s.base, None, 120),
        (open_smile, (5, 53), 70),  # the forearm swings up from the low elbow (hello's path)
        (open_smile, (7, 48), 60),
        (open_smile, (9, 45), 80),  # a touch past
        (wink, UP, 520),  # hold with a wink
        (smile, UP, 180),
        (open_smile, (7, 48), 70),  # swings back down
        (open_smile, (5, 53), 80),
        (open_smile, None, 160),
        (s.base, None, 200),
    ]:
        a.hold(arm_hand(f.copy(), THUMB, w) if w else f, ms)
    return a
