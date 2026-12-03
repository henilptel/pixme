"""Surprised: a quick squint and 1 px dip, then the head pops up 1 px (hair a frame late), the eyes open round with
small irises, the brows arch up and the mouth makes an O; a hold, then it eases back to idle."""

from pixme.sdk import Action, Frame

NOTES = (
    "A quick squint and 1 px dip, then the head pops up 1 px (hair a frame late), the eyes open round with small irises, "
    "the brows arch up and the mouth makes an O; a hold, then it eases back to idle."
)

# Templates, one character per pixel. 's' skin, 'L' the lash pixel of that column (row 24), 'r' the brow pixel of that
# column (row 22), 'p' skin shade, 'y' shaded white, 'x' white at the outer corner, 'W' white, 'h' catch-light,
# '1'-'4' iris dark to light, 'k' dark brown, 'e' mouth inside, 'm' lip, 'B' deep blush. '.' keeps the pixel.
BASE_COLORS = {
    "s": (30, 33),
    "p": (16, 28),
    "y": (21, 25),
    "x": (20, 25),
    "W": (20, 26),
    "h": (22, 25),
    "1": (23, 25),
    "2": (23, 26),
    "3": (25, 26),
    "4": (22, 26),
    "k": (23, 27),
    "e": (18, 36),
    "m": (30, 35),
}

# Eyes: rows 21-28, the left eye from x 19, the right eye from x 33.
HALF = ["", "", "", ".ssssssss.", ".LLLLLLLL."]  # lid down one row; the right eye is its mirror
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

# Mouths: rows 33-37, x 27-34.
PRESS = ["", "", ".smmmms."]  # lips pressed, 2 px narrower
BIG_O = ["", "..kkkk..", ".keeeek.", ".keBBek.", "..kkkk.."]  # the pop: overshoot
SMALL_O = ["", "...kk...", ".skeeks.", "..kBBk..", "...kk..."]  # the hold
CLOSING_O = ["", "...kk...", ".skeeks.", "...kk..."]


def paint(s, f, x0, y0, rows, mirror=False):
    """Draw a template; mirror=True flips it about the face's centre line (x 30.5), so a left-eye shape draws the right eye."""
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            x, y = (61 - x0 - i if mirror else x0 + i), y0 + j
            if ch == "L":
                f[x, y] = s.base[min(max(x, 20), 27) if x < 31 else min(max(x, 34), 41), 24]
            elif ch == "r":
                f[x, y] = s.base[x, 22]
            elif ch == "B":
                f[x, y] = "#E5B6B0"
            elif ch in BASE_COLORS:
                f[x, y] = s.color(*BASE_COLORS[ch])
    return f


def face(s, eyes=None, mouth=None):
    f = s.base.copy()
    if eyes == "half":
        paint(s, f, 19, 21, HALF)
        paint(s, f, 19, 21, HALF, mirror=True)
    if eyes == "wide":
        paint(s, f, 19, 21, WIDE_LEFT)
        paint(s, f, 33, 21, WIDE_RIGHT)
    if mouth:
        paint(s, f, 27, 33, mouth)
    return f


def compose(s, f, head_dy=0, hair_dy=0):
    """Move the head over the body; the hair cap (rows 0-12) moves hair_dy more, so it settles a frame late."""
    head, body = f.split((0, 0, 61, 40), (27, 40, 9, 1), (28, 41, 6, 1))
    # where the head leaves a gap, the neck and collar right below show through
    for box, row in [((20, 39, 7, 1), 40), ((36, 39, 6, 1), 40), ((27, 40, 1, 1), 41), ((34, 40, 2, 1), 41), ((28, 41, 6, 1), 42)]:
        body.backfill(box, from_row=row)
    _, rest = head.split(s.rows(0, 13))
    cap, _ = head.split(s.rows(0, 13 - hair_dy))  # hair_dy -1: the cap stretches up 1 px; +1: it squashes down 1 px
    return Frame.stack(body, Frame.stack(rest, cap.shift(0, hair_dy)).shift(0, head_dy))


def build(s):
    s.color(30, 33, expect="#F0E6DD")  # skin
    pop = face(s, "wide", BIG_O)
    a = Action("surprised", notes=NOTES)
    a.hold(s.base, 100)
    a.hold(compose(s, face(s, "half", PRESS), head_dy=1, hair_dy=-1), 90)  # anticipation: dip, the hair stays up
    a.hold(compose(s, pop, head_dy=-1, hair_dy=1), 60)  # pop: head up, hair still down
    a.hold(compose(s, pop, head_dy=-1), 80)  # the hair catches up
    a.hold(compose(s, face(s, "wide", SMALL_O), head_dy=-1), 650)
    a.hold(compose(s, face(s, None, CLOSING_O), hair_dy=-1), 90)  # head back down, hair a frame late
    a.hold(face(s, "half"), 70)  # a relaxed half blink as it settles
    a.hold(s.base, 200)
    return a
