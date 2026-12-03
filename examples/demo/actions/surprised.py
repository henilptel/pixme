"""Surprised: a quick squint and 1 px dip, then the head pops up 1 px (hair a frame late), the eyes open round with
small irises, the brows arch up and the mouth makes an O; a hold, then it eases back to idle."""

from _face import HALF, bob, face, paint
from pixme.sdk import Action

NOTES = (
    "A quick squint and 1 px dip, then the head pops up 1 px (hair a frame late), the eyes open round with small irises, "
    "the brows arch up and the mouth makes an O; a hold, then it eases back to idle."
)

# Wide eyes, rows 21-27, the left eye from x 19, the right from x 33. 'r' the brow of that column, 'p' skin shade,
# 'y' shaded white, 'x' white at the outer corner, 'W' white, 'h' catch-light, '1'-'4' iris dark to light.
WIDE_LEFT = [
    "..rrrrrr..",  # the brow arches up 1 and the lash follows
    "..pppppp..",
    "..LLLLLL..",
    ".LyyyyyyL.",
    ".xWh11WW..",  # a small iris floats in white, the catch-light kept top-left
    ".WW423WWW.",
    "s.WWWWWW..",
]
WIDE_RIGHT = ["..rrrrrr..", "..pppppp..", "..LLLLLL..", ".LyyyyyyL.", "..WWh11Wx.", ".WWW423WW.", "..WWWWWW.s"]

# Mouths: rows 33-37, x 27-34. 'k' dark brown, 'e' inside, 'B' deep blush.
PRESS = ["", "", ".smmmms."]  # lips pressed, 2 px narrower
BIG_O = ["", "..kkkk..", ".keeeek.", ".keBBek.", "..kkkk.."]  # the pop: overshoot
SMALL_O = ["", "...kk...", ".skeeks.", "..kBBk..", "...kk..."]  # the hold
CLOSING_O = ["", "...kk...", ".skeeks.", "...kk..."]


def wide(s, mouth):
    f = face(s, None, mouth)
    return paint(s, paint(s, f, 19, 21, WIDE_LEFT), 33, 21, WIDE_RIGHT)


def build(s):
    pop = wide(s, BIG_O)
    a = Action("surprised", notes=NOTES)
    a.hold(s.base, 100)
    a.hold(bob(s, face(s, HALF, PRESS), dy=1, hair=(0, -1)), 90)  # anticipation: dip, the hair stays up
    a.hold(bob(s, pop, dy=-1, hair=(0, 1)), 60)  # pop: head up, hair still down
    a.hold(bob(s, pop, dy=-1), 80)  # the hair catches up
    a.hold(bob(s, wide(s, SMALL_O), dy=-1), 650)
    a.hold(bob(s, face(s, None, CLOSING_O), hair=(0, -1)), 90)  # head back down, hair a frame late
    a.hold(face(s, HALF), 70)  # a relaxed half blink as it settles
    a.hold(s.base, 200)
    return a
