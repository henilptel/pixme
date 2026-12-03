"""Approved: chin up, one firm 2 px nod with happy eyes and a closed smile; a green check pops at the top right,
overshoots and dissolves; back to idle."""

from pixme.sdk import Action, Frame, lag

NOTES = (
    "Chin up, one firm 2 px nod with happy eyes and a closed smile; a green check pops at the top right, overshoots, "
    "dissolves; back to idle."
)
GREEN = "#3FB950"

# Mouths, rows 34-36 from x 27: '.' skin, 'm' lip, 'l' light lip.
SMILE = ["l......m", ".lmmmmm.", "........"]  # the base line with both corners up 1 px
GRIN = ["l......m", ".l....m.", "..mmmm.."]  # a deeper closed smile

CHECK = [".....##", "....##.", "##.##..", ".###...", "..#...."]  # 7 x 5, 2 px strokes
SPARK = [".#.", "###", ".#."]
POP_NEAR = [(44, 3), (49, 7), (53, 4)]  # three white dots fly out from the check, near then far
POP_FAR = [(43, 2), (50, 9), (53, 7)]


def face(s, eyes="open", mouth=None):
    skin = s.color(30, 33, expect="#F0E6DD")
    f = s.base.copy()
    for outer, w0 in ((19, 20), (42, 34)):  # per eye: the outer corner, the first of the 8 px white
        if eyes == "squint":  # smiling eyes: the cheek pushes the lower lid up over the iris bottom
            f.fill((w0, 27, 8, 1), skin).fill((w0 + 1, 27, 6, 1), s.color(29, 25, expect="#E1D3CD"))
        if eyes == "happy":  # closed happy arc ^
            f.fill((w0, 24, 8, 4), skin).fill((outer, 24, 1, 4), skin)
            f.stamp(w0, 24, ["..####..", ".#....#.", "#......#"], {"#": s.color(20, 24, expect="#030304")})
    if mouth:
        f.stamp(27, 34, mouth, {".": skin, "m": s.color(30, 35, expect="#988174"), "l": s.color(28, 35, expect="#9E8679")})
    return f


def check(f, y, keep=lambda x, y: True):
    """The check mark with its top-left at (46, y); keep(x, y) picks the pixels that are left as it dissolves."""
    for j, row in enumerate(CHECK):
        for i, ch in enumerate(row):
            if ch == "#" and keep(i, j):
                f[46 + i, y + j] = GREEN
    return f


def build(s):
    _, body = s.base.split((0, 0, 61, 40), (26, 40, 11, 1), (28, 41, 6, 1))
    body.backfill(s.hints["neck"], from_row=42)  # the neck behind the head, so a moved head leaves no hole

    def pose(f, dy, hair_dy):
        head, _ = f.split((0, 0, 61, 40), (26, 40, 11, 1), (28, 41, 6, 1))
        crown, rest = head.split(s.rows(0, 9))
        # a crown left above the head stretches its last row into the gap; one left below simply covers
        hair = crown.shift(0, hair_dy - dy, fill=hair_dy < dy).shift(0, dy)
        return Frame.stack(body, rest.shift(0, dy), hair)

    def pop(f, dots):
        for x, y in dots:
            f[x, y] = s.color(20, 26, expect="#F5F8F8")
        return f

    smile, grin = face(s, mouth=SMILE), face(s, "happy", GRIN)
    keys = [  # face, head dy, effects, ms
        (s.base, 0, None, 60),
        (smile, -1, None, 110),  # anticipation: chin up, the smile starts
        (face(s, "squint", SMILE), 0, lambda f: f.stamp(48, 3, SPARK, {"#": GREEN}), 50),  # a spark as the nod starts
        (grin, 1, lambda f: pop(check(f, 1), POP_NEAR), 50),  # the check pops and overshoots up
        (grin, 2, lambda f: pop(check(f, 2), POP_FAR), 240),  # the bottom of the nod: hold
        (grin, 1, lambda f: check(f, 2), 80),
        (face(s, "happy", SMILE), 0, lambda f: check(f, 2), 100),  # back up, the crown lands a frame late
        (face(s, "squint", SMILE), 0, lambda f: check(f, 2), 220),
        (smile, 0, lambda f: check(f, 1, lambda x, y: (x + y) % 2 == 0), 90),  # the check dissolves and drifts up
        (smile, 0, lambda f: check(f, 1, lambda x, y: (x + y) % 4 == 0), 90),
        (smile, 0, None, 140),
        (s.base, 0, None, 160),
    ]
    a = Action("approved", notes=NOTES)
    for (f, dy, effects, ms), (_, hair_dy) in zip(keys, lag([(0, k[1]) for k in keys]), strict=True):
        frame = pose(f, dy, hair_dy)
        a.hold(effects(frame) if effects else frame, ms)
    return a
