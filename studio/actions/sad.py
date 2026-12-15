"""Lids drop and the eyes look down, inner brows lift and the mouth turns down; slow, then back to neutral."""

from _face import face

from pixme.sdk import Action

# slow lids down, brows lift inside, mouth turns down; one slow blink; back to neutral
# (eye, mouth, brow, ms)
POSES = [("", "", "", 200), ("half", "", "", 220), ("sad", "frown", "sad", 1300), ("closed", "frown", "sad", 220),
         ("sad", "frown", "sad", 1000), ("half", "frown", "", 260), ("half", "", "", 220), ("", "", "", 300)]


def build(s):
    a = Action("sad", loop=False, notes=__doc__.strip())
    for eye, mouth, brow, ms in POSES:
        a.hold(face(s, eye=eye, mouth=mouth, brow=brow), ms)
    return a
