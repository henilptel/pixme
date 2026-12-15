"""Eyes glance up and to the right with one brow raised and a short hmm mouth, the head cocks 1 px up-right with the hair a frame late; a thought trail rises bubble by bubble, the cloud fills with three dots, one slow blink, then it drifts away and the face eases back."""

from _rig import body_layer, compose, lagged
from _think import bubbles, face

from pixme.sdk import Action

# Key poses: rest (= idle) -> glance (iris 1 px over, head starts) -> THINK (up, head up-right, brow, hmm) held while
# the trail rises and the dots count in, one slow blink, then the trail drifts away and the face eases back.
REST = {}
EASE = {"dx": 1, "mouth": "hmm1"}
THINK = {"dx": 1, "up": True, "brow": True, "mouth": "hmm"}

# (ms, face, bubbles shown, dots, faded, lids)
POSES = [
    (260, REST, 0, 0, 0, "open"),  # 0 rest (idle face)
    (110, EASE, 0, 0, 0, "open"),  # 1 ease out: eyes start to slide, lips press
    (90, THINK, 0, 0, 0, "open"),  # 2 head up-right, crown still low
    (150, THINK, 0, 0, 0, "open"),  # 3 crown settles (follow-through)
    (260, THINK, 1, 0, 0, "open"),  # 4 small bubble
    (240, THINK, 2, 0, 0, "open"),  # 5 medium
    (220, THINK, 3, 0, 0, "open"),  # 6 cloud
    (200, THINK, 3, 1, 0, "open"),  # 7 .
    (200, THINK, 3, 2, 0, "open"),  # 8 ..
    (380, THINK, 3, 3, 0, "open"),  # 9 ... hold
    (80, THINK, 3, 3, 0, "half"),  # 10 slow blink
    (120, THINK, 3, 3, 0, "closed"),
    (80, THINK, 3, 3, 0, "half"),
    (320, THINK, 3, 3, 0, "open"),  # 13 hold after the blink
    (90, THINK, 3, 3, 1, "open"),  # 14 small bubble cools
    (90, THINK, 3, 3, 3, "open"),  # 15 small gone, medium cools
    (100, EASE, 3, 3, 5, "open"),  # 16 head back, cloud cools, crown still up
    (130, REST, 0, 0, 0, "open"),
]  # 17 crown settles; loops to 0


def build(s):
    a = Action("thinking", loop=True, notes=__doc__.strip())
    body = body_layer(s)
    heads = [(1, -1) if pose is THINK else (0, 0) for _, pose, *_ in POSES]  # THINK cocks the head 1 px up-right
    for (ms, pose, shown, dots, faded, lids), (hx, hy), h in zip(POSES, heads, lagged(heads, loop=True)):
        f = compose(face(s, lids=lids, **pose), body, hx, hy, h)
        bubbles(s, f, shown, dots, faded)
        a.hold(f, ms)
    return a
