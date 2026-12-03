"""Celebrate: happy arc eyes, a wide open smile and a stronger blush; a 1 px dip and a hop with squash and stretch
(hair a frame late) while gold and white confetti bursts and flutters down; back to idle."""

from _face import BLUSH, bob, colors, eyes, paint
from pixme.sdk import Action, Frame

NOTES = (
    "Eyes close into happy arcs with a wide open smile and stronger blush, a 1 px dip and hop with squash and stretch "
    "and the hair a frame late, gold and white confetti bursts and flutters down; back to idle."
)
GOLD = "#FFC83D"

ARC = ["sssssssss", "ssLLLLLss", "sLLsssLLs", "LLsssssLL"]  # happy closed eye, rows 24-27: 2 px thick on the slopes
# Mouths: rows 33-36, x 27-34.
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


def face(s, mouth, joy):
    """joy: arc eyes and a strong blush (a 5 x 3 oval with a deep core); otherwise only the blush deepens."""
    f = paint(s, s.base.copy(), 27, 33, mouth)
    if joy:
        eyes(s, f, ARC)
    blush = colors(s)["b"]
    for x in (20, 39):  # x of each 3 px base blush, row 30
        if joy:
            f.fill((x, 29, 3, 1), blush).fill((x, 31, 3, 1), blush).fill((x - 1, 30, 5, 1), BLUSH)
        else:
            f.fill((x, 30, 3, 1), BLUSH)
    return f


def confetti(s, step):
    layer = Frame(s.width, s.height)
    for color, path in CONFETTI:
        if 0 <= step < len(path):
            x, y = path[step]
            piece = ["##"] if step % 2 == 0 else ["#", "#"]
            layer.stamp(x, y, piece, {"#": GOLD if color == "gold" else colors(s)["W"]})
    return layer


def build(s):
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
        # the whole sprite dips or hops; on the hop the hoodie's bottom row repeats
        sprite = bob(s, f, dy=head_dy, hair=(0, hair_dy)).shift(0, body_dy, fill="y" if body_dy < 0 else False)
        a.hold(sprite if step is None else Frame.stack(confetti(s, step), sprite), ms)  # the confetti flies behind the sprite
    return a
