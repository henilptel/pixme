"""Sad: the lids drop and the eyes look down, the inner brows lift and the mouth turns down; one slow blink, then back."""

from pixme.sdk import Action

# Eye templates, rows 23-27, from the outer corner (left x 19, right x 42) to the inner one; the right eye is mirrored.
# 's' skin, 'L' the lash pixel of that column, '.' keep.
HALF = [".........", "sssssssss", ".LLLLLLLL", ".........", "........."]  # lid down 1 row
HEAVY = [".........", "sssssssss", ".LLLLLLLL", ".L.......", "........."]  # heavy lid, the outer end droops
CLOSED = [".........", "sssssssss", ".ssssssss", ".LLLLLLLL", "sssssssss"]

FROWN = ["........", "........", ".smmmms.", ".m....m."]  # mouth rows 33-36, x 27-34: corners down 1


def eyes(s, f, rows):
    for r, row in enumerate(rows):
        for i, ch in enumerate(row):
            for x in (19 + i, 42 - i):
                if ch == "s":
                    f[x, 23 + r] = s.color(30, 33)
                elif ch == "L":
                    f[x, 23 + r] = s.base[min(max(x, 20), 41), 24]
    return f


def face(s, eye, brows=False, frown=False):
    f = s.base.copy()
    if brows:
        for x in (26, 33):  # the inner 2 px of each brow (row 22) lift 1 row
            f.paste(s.base, (x, 22, 2, 1), dy=-1).fill((x, 22, 2, 1), s.color(30, 33))
    eyes(s, f, eye)
    if frown:
        f.stamp(27, 33, FROWN, {"s": s.color(30, 33), "m": s.color(30, 35, expect="#988174")})
    return f


def build(s):
    s.color(30, 33, expect="#F0E6DD")  # skin
    a = Action("sad", notes="Lids drop and the eyes look down, inner brows lift and the mouth turns down; slow, then back to neutral.")
    a.hold(s.base, 200)
    a.hold(face(s, HALF), 220)
    a.hold(face(s, HEAVY, brows=True, frown=True), 1300)
    a.hold(face(s, CLOSED, brows=True, frown=True), 220)  # slow blink
    a.hold(face(s, HEAVY, brows=True, frown=True), 1000)
    a.hold(face(s, HALF, frown=True), 260)  # the brows relax first
    a.hold(face(s, HALF), 220)
    a.hold(s.base, 300)
    return a
