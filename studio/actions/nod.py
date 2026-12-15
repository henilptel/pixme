"""Yes nod: chin up 1 px, down 2 px, back, a smaller 1 px nod, settle; the crown of the hair lands a frame late."""

from _head import face
from _rig import body_layer, compose, lagged

from pixme.sdk import Action

# (ms, head dy, lids)
POSES = [
    (100, -1, "open"),
    (60, 0, "open"),
    (60, 1, "open"),
    (200, 2, "half"),
    (80, 1, "open"),
    (90, 0, "open"),
    (100, 1, "open"),
    (110, 1, "half"),
    (100, 0, "open"),
    (160, 0, "open"),
]


def build(s):
    a = Action("nod", loop=False, notes=__doc__.strip())
    body = body_layer(s)
    hair = lagged([(0, hy) for _, hy, _ in POSES], loop=False)
    a.hold(s.base, 80)  # a beat of rest before the move
    for (ms, hy, lids), h in zip(POSES, hair):
        a.hold(compose(face(s, lids=lids), body, 0, hy, h), ms)
    return a
