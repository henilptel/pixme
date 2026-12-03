"""Sad: the lids drop and the eyes look down, the inner brows lift and the mouth turns down; one slow blink, then back."""

from _face import HALF_WIDE, SHUT, colors, face
from pixme.sdk import Action

NOTES = "Lids drop and the eyes look down, inner brows lift and the mouth turns down; slow, then back to neutral."
HEAVY = HALF_WIDE + [".L......."]  # heavy lid, the outer end droops (rows 24-26)
FROWN = ["", "", ".smmmms.", ".m....m."]  # mouth rows 33-36: corners down 1


def sad(s, eye):
    """A frown, and the inner 2 px of each brow (row 22) lift 1 row."""
    f = face(s, eye, FROWN)
    for x in (26, 33):
        f.paste(s.base, (x, 22, 2, 1), dy=-1).fill((x, 22, 2, 1), colors(s)["s"])
    return f


def build(s):
    a = Action("sad", notes=NOTES)
    a.hold(s.base, 200)
    a.hold(face(s, HALF_WIDE), 220)
    a.hold(sad(s, HEAVY), 1300)
    a.hold(sad(s, SHUT), 220)  # slow blink
    a.hold(sad(s, HEAVY), 1000)
    a.hold(face(s, HALF_WIDE, FROWN), 260)  # the brows relax first
    a.hold(face(s, HALF_WIDE), 220)
    a.hold(s.base, 300)
    return a
