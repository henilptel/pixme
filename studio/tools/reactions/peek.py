"""peek: he ducks out of the bottom of the frame, then rises slowly until only his hair and eyes show over the
bottom edge, glances left and right, and rises calmly back into the normal avatar, where it rests.

The whole sprite moves (shift); the canvas edge is the "wall" he peeks over. At the peek his eyes sit on rows
54-57 (the hub sees them); the Touch Bar (rows 0-47) sees the hair rise and sink."""

from _px import BASE, face, shift, write

LEFT = face(eyes=("look", 2))
RIGHT = face(eyes=("look", 6))
BLINK = face(eyes=("idle", 2))
PEEK = 30  # eyes (rows 24-27) land on rows 54-57, the top of the cheeks under them

SEQ = [
    (BASE, 0, 200),
    (BASE, 2, 60),  # ducks: quick, accelerating
    (BASE, 8, 50),
    (BASE, 20, 50),
    (BASE, 40, 50),
    (BASE, 61, 420),  # gone
    (BASE, 52, 120),  # the hair tip rises, slowly
    (BASE, 46, 110),
    (BASE, 40, 110),
    (BASE, 35, 120),
    (BASE, 33, 130),
    (BASE, PEEK, 380),  # eyes over the edge: hold
    (LEFT, PEEK, 420),  # glance left
    (BASE, PEEK, 90),
    (RIGHT, PEEK, 420),  # glance right
    (BASE, PEEK, 160),
    (BLINK, PEEK, 100),
    (BASE, PEEK, 200),
    (BASE, 24, 90),  # a calm rise, easing in...
    (BASE, 15, 90),
    (BASE, 8, 100),
    (BASE, 3, 120),
    (BASE, 1, 150),
    (BASE, 0, 1400),  # ...and he rests as the normal avatar
]

write(
    "peek",
    [(shift(f, 0, dy), ms) for f, dy, ms in SEQ],
    "Peek: he ducks out of the bottom of the frame, rises slowly until only his hair and eyes show over the edge, "
    "glances left and right, blinks, then rises calmly back into the normal avatar and rests there.",
)
