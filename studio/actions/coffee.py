"""Coffee: a steaming red mug rises at the side, eyes drop to it, it arcs up to the mouth, eyes close and the head tips back 1 px to sip, then a content ahh as it lowers and the steam curls away."""

from _hands import MUGHAND, F, play


def mug(cx, cy):
    return (MUGHAND, 0.0, cx, cy, (14, 74))


# steam: 1 px wisps that sway as they rise, from the mug's rim centre (rim = cuff top - 15, centre = cuff x + 5);
# '1' brightest .. '3' faintest grey
WISPS = [
    [(0, -1, "3"), (1, -2, "3")],
    [(0, -2, "3"), (1, -3, "3"), (0, -4, "2"), (-2, -1, "3")],
    [(1, -4, "2"), (0, -5, "2"), (1, -6, "1"), (-2, -2, "3"), (-1, -3, "3")],
    [(0, -7, "1"), (1, -8, "1"), (-2, -4, "2"), (-1, -5, "2"), (2, -1, "3")],
    [(-2, -6, "1"), (-1, -7, "1"), (2, -2, "3"), (3, -3, "2")],
    [(2, -4, "2"), (3, -5, "1")],
    [(3, -6, "1")],
]


def steam(cx, cy, phase):
    return [(cx + 5 + dx, cy - 16 + dy, c) for dx, dy, c in WISPS[phase]]


def build(s):
    return play(s, "coffee", __doc__.strip(), [
        F(150),
        F(90, arm=mug(10, 61)),
        F(100, eyes="half", arm=mug(12, 57)),  # held low at the side: steam over the hair
        F(170, eyes="half", arm=mug(12, 56), fx=steam(12, 56, 0)),
        F(170, eyes="half", mouth="smile", arm=mug(12, 56), fx=steam(12, 56, 1)),
        F(170, eyes="half", mouth="smile", arm=mug(12, 56), fx=steam(12, 56, 2)),
        F(70, eyes="half", arm=mug(17, 53)),  # lifts on an arc to the mouth
        F(70, eyes="closed", arm=mug(23, 49)),
        F(90, eyes="closed", arm=mug(26, 47)),
        F(520, eyes="closed", hy=-1, arm=mug(26, 46)),  # sip: head tips back, the mug with it
        F(260, eyes="closed", hy=-1, arm=mug(26, 45)),  # last of it
        F(100, eyes="closed", arm=mug(25, 48)),
        F(90, eyes="happy", mouth="ahh", blush=True, arm=mug(19, 52)),
        F(160, eyes="happy", mouth="ahh", blush=True, arm=mug(13, 56), fx=steam(13, 56, 0)),
        F(170, eyes="happy", mouth="ahh", blush=True, arm=mug(13, 56), fx=steam(13, 56, 2)),
        F(170, eyes="happy", mouth="smile", blush=True, arm=mug(13, 57), fx=steam(13, 57, 3)),
        F(140, eyes="happy", mouth="smile", blush=True, arm=mug(11, 60), fx=steam(11, 60, 4)),
        F(130, eyes="happy", mouth="smile", blush=True, fx=steam(11, 60, 5)),
        F(120, mouth="smile", fx=steam(11, 60, 6)),
        F(200, mouth="smile"),
        F(150),
    ])
