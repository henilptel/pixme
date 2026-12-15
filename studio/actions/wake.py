"""Wake: lids open slowly, a stretch lifts the shoulders and head 1 px, a blink, then the idle pose."""

from _head import face
from _rig import body_layer, compose, lagged

from pixme.sdk import Action

# (ms, head dy, body dy, lids); starts from the sleep pose (head drooped 1 px)
POSES = [
    (400, 1, 0, "closed"),
    (160, 1, 0, "half"),
    (120, 1, 0, "closed"),  # heavy lids
    (200, 1, 0, "half"),
    (200, 1, 0, "open"),
    (120, 0, -1, "closed"),  # stretch: shoulders, then head, up
    (450, -1, -1, "closed"),
    (120, 0, 0, "half"),
    (250, 0, 0, "open"),
    (50, 0, 0, "half"),
    (70, 0, 0, "closed"),
    (50, 0, 0, "half"),
    (200, 0, 0, "open"),
]


def build(s):
    a = Action("wake", loop=False, notes=__doc__.strip(), after="sleep")
    body = body_layer(s)
    hair = lagged([(0, hy) for _, hy, _, _ in POSES], loop=False, start=(0, 1))
    for (ms, hy, by, lids), h in zip(POSES, hair):
        a.hold(compose(face(s, lids=lids), body, 0, hy, h, by), ms)
    return a
