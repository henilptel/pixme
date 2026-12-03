"""Happy: a small squint with pressed lips, then the eyes curve into arcs and the mouth grins; settles back to neutral."""

from _face import BLUSH, HALF_WIDE, colors, face
from pixme.sdk import Action

NOTES = "Eyes curve into happy arcs and the mouth smiles after a small squint; settles back to neutral."
ARC = ["ssLLLLLss", "sLsssssLs", "LsssssssL", "sssssssss"]  # closed happy arc, rows 24-27
# Mouths, rows 33-36.
PRESS = ["", "", ".smmmms."]  # lips pressed, 2 px narrower
GRIN = ["", "m......m", ".mmmmmm.", "..mmmm.."]  # overshoot: wider, fuller
SMILE = ["", ".m....m.", ".smmmms."]  # corners up 1


def blush(s, f):
    """A stronger blush: a row above the base blush and a deeper core."""
    for x in (20, 39):
        f.fill((x, 29, 3, 1), colors(s)["b"]).fill((x, 30, 3, 1), BLUSH)
    return f


def build(s):
    a = Action("happy", notes=NOTES)
    a.hold(s.base, 120)
    a.hold(face(s, HALF_WIDE, PRESS), 100)  # anticipation
    a.hold(blush(s, face(s, ARC, GRIN)), 110)
    a.hold(blush(s, face(s, ARC, SMILE)), 900)
    a.hold(blush(s, face(s, HALF_WIDE, SMILE)), 90)
    a.hold(blush(s, face(s, None, SMILE)), 450)
    a.hold(face(s, None, SMILE), 150)
    a.hold(s.base, 200)
    return a
