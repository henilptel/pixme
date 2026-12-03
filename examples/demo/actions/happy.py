"""Happy: a small squint with pressed lips, then the eyes curve into arcs and the mouth grins; settles back to neutral."""

from pixme.sdk import Action

# Eye templates, rows 23-27, from the outer corner (left x 19, right x 42) to the inner one; the right eye is mirrored.
# 's' skin, 'L' the lash pixel of that column, '.' keep.
HALF = [".........", "sssssssss", ".LLLLLLLL", ".........", "........."]  # lid down 1 row
ARC = [".........", "ssLLLLLss", "sLsssssLs", "LsssssssL", "sssssssss"]  # closed happy arc

# Mouth templates, rows 33-36, x 27-34. 's' skin, 'm' lip.
PRESS = ["........", "........", ".smmmms.", "........"]  # lips pressed, 2 px narrower
GRIN = ["........", "m......m", ".mmmmmm.", "..mmmm.."]  # overshoot: wider, fuller
SMILE = ["........", ".m....m.", ".smmmms.", "........"]  # corners up 1


def eyes(s, f, rows):
    for r, row in enumerate(rows):
        for i, ch in enumerate(row):
            for x in (19 + i, 42 - i):
                if ch == "s":
                    f[x, 23 + r] = s.color(30, 33)
                elif ch == "L":
                    f[x, 23 + r] = s.base[min(max(x, 20), 41), 24]
    return f


def face(s, eye=None, mouth=None, blush=False):
    f = s.base.copy()
    if eye:
        eyes(s, f, eye)
    if mouth:
        f.stamp(27, 33, mouth, {"s": s.color(30, 33), "m": s.color(30, 35, expect="#988174")})
    if blush:  # a stronger blush: a row above the base blush and a deeper core
        for x in (20, 39):
            f.fill((x, 29, 3, 1), s.color(21, 30, expect="#EECECA")).fill((x, 30, 3, 1), "#E5B6B0")
    return f


def build(s):
    s.color(30, 33, expect="#F0E6DD")  # skin
    a = Action("happy", notes="Eyes curve into happy arcs and the mouth smiles after a small squint; settles back to neutral.")
    a.hold(s.base, 120)
    a.hold(face(s, HALF, PRESS), 100)  # anticipation
    a.hold(face(s, ARC, GRIN, blush=True), 110)
    a.hold(face(s, ARC, SMILE, blush=True), 900)
    a.hold(face(s, HALF, SMILE, blush=True), 90)
    a.hold(face(s, None, SMILE, blush=True), 450)
    a.hold(face(s, None, SMILE), 150)
    a.hold(s.base, 200)
    return a
