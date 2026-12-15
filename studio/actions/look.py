"""Waiting: eyes look left, the head leans 1 px after them, then right, back to centre and a blink."""

from _head import face
from _rig import body_layer, compose, lagged

from pixme.sdk import Action

# (ms, head dx, iris dx, lids)
POSES = [
    (700, 0, 0, "open"),
    (60, 0, -1, "open"),
    (80, 0, -2, "open"),
    (110, -1, -2, "open"),
    (700, -1, -2, "open"),  # head leans after the eyes
    (70, 0, 0, "open"),
    (70, 0, 2, "open"),
    (110, 1, 2, "open"),
    (700, 1, 2, "open"),
    (60, 1, 1, "open"),
    (100, 0, 0, "open"),
    (400, 0, 0, "open"),
    (50, 0, 0, "half"),
    (70, 0, 0, "closed"),
    (50, 0, 0, "half"),
]


def build(s):
    a = Action("look", loop=True, notes=__doc__.strip())
    body = body_layer(s)
    hair = lagged([(hx, 0) for _, hx, _, _ in POSES], loop=True)
    for (ms, hx, iris, lids), h in zip(POSES, hair):
        a.hold(compose(face(s, iris, lids), body, hx, 0, h), ms)
    return a
