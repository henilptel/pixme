"""Neutral face: shoulders rise 1 px every 2.6 s, eyes blink every 2.4-2.8 s."""

from _face import face

from pixme.sdk import Action


def blink(up):
    return [("half", up, 50), ("closed", up, 90), ("half", up, 60)]


# two 2.6 s breaths, blinks 2.8 s and 2.4 s apart (the second lands mid-inhale so the loop does not feel mechanical)
# (eye, up, ms)
POSES = ([("", False, 900)] + blink(False) + [("", False, 300), ("", True, 1300), ("", False, 1300), ("", True, 100)]
         + blink(True) + [("", True, 1000)])


def build(s):
    a = Action("idle", loop=True, notes=__doc__.strip())
    for eye, up, ms in POSES:
        a.hold(face(s, eye=eye, up=up), ms)
    return a
