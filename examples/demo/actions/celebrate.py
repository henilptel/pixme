"""Celebrate: happy arc eyes, a wide open smile and a stronger blush; a 1 px dip and a hop with squash and stretch
(hair a frame late) while gold and white confetti bursts and flutters down; back to idle."""

from pixme.sdk import Action, Frame

NOTES = (
    "Eyes close into happy arcs with a wide open smile and stronger blush, a 1 px dip and hop with squash and stretch "
    "and the hair a frame late, gold and white confetti bursts and flutters down; back to idle."
)
GOLD = "#FFC83D"

# Templates, one character per pixel. 's' skin, 'L' the lash pixel of that column (row 24), 'k' dark brown,
# 'e' mouth inside, 'm' lip, 'B' deep blush. '.' keeps the pixel.
BASE_COLORS = {"s": (30, 33), "k": (23, 27), "e": (18, 36), "m": (30, 35)}
# Happy closed eye, rows 21-28 from x 19: an upward arc, 2 px thick on the slopes; the right eye is its mirror.
ARC = ["", "", "", "sssssssss.", "ssLLLLLss.", "sLLsssLLs.", "LLsssssLL."]
# Mouths: rows 33-37, x 27-34.
GRIN = ["", "kkkkkkkk", ".keeeek.", "..kBBk.."]  # open D smile with a tongue
GRIN_OPENING = ["", ".kkkkkk.", ".skeeks."]
SMILE = ["", ".m....m.", ".smmmms."]  # closed smile, corners up

# Confetti: 2 px pieces that flip (wide, tall) every frame; they burst at the apex, arc out and flutter down.
CONFETTI = [
    ("gold", [(24, 3), (20, 1), (16, 0), (13, 1), (11, 3), (10, 6), (9, 10), (8, 14), (9, 18)]),
    ("white", [(21, 6), (17, 5), (13, 5), (10, 7), (8, 10), (7, 13), (8, 17), (7, 21), (6, 25)]),
    ("white", [(36, 2), (40, 0), (44, 0), (47, 1), (49, 3), (50, 6), (51, 10), (50, 14), (51, 18)]),
    ("gold", [(39, 5), (43, 4), (47, 5), (49, 7), (51, 10), (52, 14), (51, 18), (52, 22), (51, 26)]),
    ("gold", [(30, 1), (28, 0), (26, 0), (24, 1)]),
]


def paint(s, f, x0, y0, rows, mirror=False):
    """Draw a template; mirror=True flips it about the face's centre line (x 30.5), so a left-eye shape draws the right eye."""
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            x, y = (61 - x0 - i if mirror else x0 + i), y0 + j
            if ch == "L":
                f[x, y] = s.base[min(max(x, 20), 27) if x < 31 else min(max(x, 34), 41), 24]
            elif ch == "B":
                f[x, y] = "#E5B6B0"
            elif ch in BASE_COLORS:
                f[x, y] = s.color(*BASE_COLORS[ch])
    return f


def face(s, mouth, joy):
    """joy: arc eyes and a strong blush (a 5 x 3 oval with a deep core); otherwise only the blush deepens."""
    f = paint(s, s.base.copy(), 27, 33, mouth)
    blush, deep = s.color(21, 30, expect="#EECECA"), "#E5B6B0"
    if joy:
        paint(s, f, 19, 21, ARC)
        paint(s, f, 19, 21, ARC, mirror=True)
    for x in (20, 39):  # x of each 3 px base blush, row 30
        if joy:
            f.fill((x, 29, 3, 1), blush).fill((x, 31, 3, 1), blush).fill((x - 1, 30, 5, 1), deep)
        else:
            f.fill((x, 30, 3, 1), deep)
    return f


def compose(s, f, body_dy=0, head_dy=0, hair_dy=0):
    """Move the head over the body (the hair cap, rows 0-12, moves hair_dy more), then everything by body_dy."""
    head, body = f.split((0, 0, 61, 40), (27, 40, 9, 1), (28, 41, 6, 1))
    # where the head leaves a gap, the neck and collar right below show through
    for box, row in [((20, 39, 7, 1), 40), ((36, 39, 6, 1), 40), ((27, 40, 1, 1), 41), ((34, 40, 2, 1), 41), ((28, 41, 6, 1), 42)]:
        body.backfill(box, from_row=row)
    _, rest = head.split(s.rows(0, 13))
    cap, _ = head.split(s.rows(0, 13 - hair_dy))  # hair_dy -1: the cap stretches up 1 px; +1: it squashes down 1 px
    out = Frame.stack(body, Frame.stack(rest, cap.shift(0, hair_dy)).shift(0, head_dy))
    if body_dy > 0:
        return out.shift(0, body_dy)
    if body_dy < 0:  # the hop. The hoodie below the Touch Bar crop (row 48 on) stays, so no pixel leaves the visible box.
        top, _ = out.split(s.rows(0, 49))
        _, bottom = out.split(s.rows(0, 48))
        return Frame.stack(bottom, top.shift(0, body_dy))
    return out


def confetti(s, step):
    layer = Frame(s.width, s.height)
    for color, path in CONFETTI:
        if 0 <= step < len(path):
            x, y = path[step]
            c = GOLD if color == "gold" else s.color(20, 26, expect="#F5F8F8")
            layer[x, y] = c
            if step % 2 == 0:
                layer[x + 1, y] = c
            else:
                layer[x, y + 1] = c
    return layer


def build(s):
    s.color(30, 33, expect="#F0E6DD")  # skin
    joy, opening, smile = face(s, GRIN, joy=True), face(s, GRIN_OPENING, joy=True), face(s, SMILE, joy=False)
    #        face     body dy, head dy, hair dy, ms, confetti step
    keys = [
        (s.base, 0, 0, 0, 100, None),
        (opening, 1, 0, 1, 120, None),  # anticipation: dip 1 px, the hair squashes, the eyes squeeze shut
        (joy, 0, -1, 1, 60, None),  # launch: the neck stretches 1 px, the hair drags
        (joy, -1, 0, 0, 100, 0),  # apex (the crown on row 0, never above); the confetti bursts
        (joy, -1, 0, 0, 110, 1),  # hang
        (joy, 0, 0, -1, 70, 2),  # fall: the hair trails up
        (joy, 0, 1, 1, 90, 3),  # land: the head squashes 1 px into the collar, the hair keeps going
        (joy, 0, 0, -1, 90, 4),  # rebound: the hair springs back
        (joy, 0, 0, 0, 110, 5),
        (joy, 0, 0, 0, 110, 6),
        (joy, 0, 0, 0, 120, 7),
        (joy, 0, 0, 0, 140, 8),
        (smile, 0, 0, 0, 260, None),  # the eyes open on a closed smile
        (s.base, 0, 0, 0, 200, None),
    ]
    a = Action("celebrate", notes=NOTES)
    for f, body_dy, head_dy, hair_dy, ms, step in keys:
        sprite = compose(s, f, body_dy, head_dy, hair_dy)
        a.hold(sprite if step is None else Frame.stack(confetti(s, step), sprite), ms)  # the confetti flies behind the sprite
    return a
