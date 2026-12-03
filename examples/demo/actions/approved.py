"""Approved: chin up, one firm 2 px nod with happy eyes and a closed smile; a green check pops at the top right,
overshoots and dissolves; back to idle."""

from _face import colors, face, pose
from pixme.sdk import Action, lag

NOTES = (
    "Chin up, one firm 2 px nod with happy eyes and a closed smile; a green check pops at the top right, overshoots, "
    "dissolves; back to idle."
)
GREEN = "#3FB950"

SQUINT = ["", "", "", ".szzzzzzs"]  # smiling eyes: the cheek pushes the lower lid up over the iris bottom (row 27)
HAPPY = ["sssDDDDss", "ssDssssDs", "sDssssssD", "sssssssss"]  # a closed happy arc
# Mouths, rows 34-36.
SMILE = ["lssssssm", "slmmmmms", "ssssssss"]  # the base line with both corners up 1 px
GRIN = ["lssssssm", "slssssms", "ssmmmmss"]  # a deeper closed smile

CHECK = [".....##", "....##.", "##.##..", ".###...", "..#...."]  # 7 x 5, 2 px strokes
SPARK = [".#.", "###", ".#."]
POP_NEAR = [(44, 3), (49, 7), (53, 4)]  # three white dots fly out from the check, near then far
POP_FAR = [(43, 2), (50, 9), (53, 7)]


def check(f, y, every=1):
    """The check mark with its top-left at (46, y); every=2 keeps every other pixel as it dissolves."""
    art = ["".join(ch if (i + j) % every == 0 else "." for i, ch in enumerate(row)) for j, row in enumerate(CHECK)]
    return f.stamp(46, y, art, {"#": GREEN})


def build(s):
    white = colors(s)["W"]

    def pop(f, dots):
        for x, y in dots:
            f[x, y] = white
        return f

    smile, grin = face(s, mouth=SMILE, y=34), face(s, HAPPY, GRIN, y=34)
    squint, happy = face(s, SQUINT, SMILE, y=34), face(s, HAPPY, SMILE, y=34)
    keys = [  # face, head dy, effects, ms
        (s.base, 0, None, 60),
        (smile, -1, None, 110),  # anticipation: chin up, the smile starts
        (squint, 0, lambda f: f.stamp(48, 3, SPARK, {"#": GREEN}), 50),  # a spark as the nod starts
        (grin, 1, lambda f: pop(check(f, 1), POP_NEAR), 50),  # the check pops and overshoots up
        (grin, 2, lambda f: pop(check(f, 2), POP_FAR), 240),  # the bottom of the nod: hold
        (grin, 1, lambda f: check(f, 2), 80),
        (happy, 0, lambda f: check(f, 2), 100),  # back up, the crown lands a frame late
        (squint, 0, lambda f: check(f, 2), 220),
        (smile, 0, lambda f: check(f, 1, every=2), 90),  # the check dissolves and drifts up
        (smile, 0, lambda f: check(f, 1, every=4), 90),
        (smile, 0, None, 140),
        (s.base, 0, None, 160),
    ]
    a = Action("approved", notes=NOTES)
    for (f, dy, effects, ms), hair in zip(keys, lag([(0, k[1]) for k in keys]), strict=True):
        frame = pose(s, f, dy=dy, hair=hair)
        a.hold(effects(frame) if effects else frame, ms)
    return a
