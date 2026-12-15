"""Yawn with a hand: lids drop on the inhale, the hand comes up and covers the mouth for the yawn, lifts with the
breath, drops, then a sleepy blink."""

from _arm import capsule_arm, palm
from _yawn import face

from pixme.sdk import Action

ELBOW = (12.0, 64.0)  # the elbow sits low in front of the body; the forearm crosses to the mouth
COVER = (29, 46)  # palm over the mouth, fingers stop under the nose
# (eyes, mouth, wrist or None, tear, ms)
SPEC = [
    ("open", "line", None, False, 300),
    ("half", "small", None, False, 160),       # inhale
    ("closed", "mid", (24, 58), False, 100),   # the hand starts up
    ("closed", "big", (27, 51), False, 90),
    ("squeeze", "big", (29, 47), False, 90),   # a touch high, then settle
    ("squeeze", "big", COVER, False, 600),     # the yawn, behind the hand
    ("squeeze", "big", (29, 45), True, 220),   # the hand lifts 1 px with the breath
    ("closed", "mid", COVER, True, 160),
    ("closed", "small", (27, 53), True, 110),  # the hand drops away
    ("closed", "line", None, True, 300),
    ("half", "line", None, False, 260),
    ("closed", "line", None, False, 180),      # slow blink
    ("half", "line", None, False, 300),
    ("open", "line", None, False, 300),
]


def build(s):
    a = Action("yawn-hand", loop=False, notes=" ".join(__doc__.split()))
    hand = palm(s)
    for eye, mouth, w, tear, ms in SPEC:
        f = face(s, eye, mouth, tear)
        if w:
            capsule_arm(f, hand, w, elbow=ELBOW)
        a.hold(f, ms)
    return a
