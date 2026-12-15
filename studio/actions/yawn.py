"""Yawn: lids drop on the inhale, the mouth opens into a wide, soft yawn with the eyes squeezed shut, a tear, then a
sleepy slow blink back to idle."""

from _yawn import face

from pixme.sdk import Action

# (eyes, mouth, tear, ms)
SPEC = [
    ("open", "line", False, 300),
    ("half", "small", False, 160),   # inhale: lids drop, lips part
    ("closed", "mid", False, 140),
    ("squeeze", "big", False, 700),  # the yawn
    ("squeeze", "big2", True, 220),  # jaw eases, a tear
    ("closed", "mid", True, 150),
    ("closed", "small", True, 140),
    ("closed", "line", True, 320),   # content, eyes still shut
    ("half", "line", False, 260),    # sleepy
    ("closed", "line", False, 180),  # slow blink
    ("half", "line", False, 300),
    ("open", "line", False, 300),
]


def build(s):
    a = Action("yawn", loop=False, notes=" ".join(__doc__.split()))
    for eye, mouth, tear, ms in SPEC:
        a.hold(face(s, eye, mouth, tear), ms)
    return a
