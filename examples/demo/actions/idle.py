"""Idle: the shoulders rise 1 px every 2.6 s and the eyes blink every 2.4-2.8 s.

The second blink lands mid-breath, so the loop does not feel mechanical.
"""

from _face import HALF_WIDE, SHUT, breathe, face
from pixme.sdk import Action


def build(s):
    rest, half, shut = s.base, face(s, HALF_WIDE), face(s, SHUT)
    up = breathe(s, rest)
    a = Action("idle", loop=True, notes="Neutral face: shoulders rise 1 px every 2.6 s, eyes blink every 2.4-2.8 s.")
    a.hold(rest, 900).hold(half, 50).hold(shut, 90).hold(half, 60)
    a.hold(rest, 300).hold(up, 1300).hold(rest, 1300).hold(up, 100)
    a.hold(breathe(s, half), 50).hold(breathe(s, shut), 90).hold(breathe(s, half), 60)
    a.hold(up, 1000)
    return a
