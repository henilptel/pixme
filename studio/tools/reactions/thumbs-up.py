"""thumbs-up: as hello does, the forearm swings up from a low elbow with a thumbs-up fist, stops beside the chin with a
1 px overshoot, a wink while it holds, then the arm swings back down out of the frame."""

from _hands import THUMB, arm_hand
from _px import BASE, face, write

SMILE = face(eyes=("approved", 4), mouth=("approved", 4), cheeks=("celebrate", 3))  # closed smile, happy arcs
OPEN_SMILE = face(mouth=("approved", 4), cheeks=("camera", 3))  # eyes open, smiling
WINK = face(eyes=("camera", 3), mouth=("camera", 3), cheeks=("camera", 3))  # right eye shut, cheek up
UP = (9, 46)  # wrist; the thumb's tip at row 30, beside the cheek

SEQ = [  # (face, wrist or None, ms)
    (BASE, None, 120),
    (OPEN_SMILE, (5, 53), 70),  # the forearm swings up from the low elbow (hello's path)
    (OPEN_SMILE, (7, 48), 60),
    (OPEN_SMILE, (9, 45), 80),  # a touch past
    (WINK, UP, 520),  # hold with a wink
    (SMILE, UP, 180),
    (OPEN_SMILE, (7, 48), 70),  # swings back down
    (OPEN_SMILE, (5, 53), 80),
    (OPEN_SMILE, None, 160),
    (BASE, None, 200),
]

frames = []
for f, w, ms in SEQ:
    img = f.copy()
    if w:
        arm_hand(img, THUMB, w)
    frames.append((img, ms))
write(
    "thumbs-up",
    frames,
    "Thumbs up: the forearm swings up from a low elbow with a thumbs-up fist, stops beside the chin "
    "with a 1 px overshoot, a wink and a smile while it holds, then swings back down.",
)
