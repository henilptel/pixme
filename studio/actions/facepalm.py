"""Facepalm: eyes roll and shut, the hand slaps up over the eye and forehead and the head dips 1 px, a hold, then a slow drag down the face; deadpan lids and a pressed mouth."""

from _hands import PALM_ON, F, play


def palm(cx, cy, tilt=0.34):
    return (PALM_ON, tilt, cx - 2, cy, (6, 72))


def build(s):
    # eyes roll up (anticipation) and shut, the hand slaps up over the left eye and forehead, the head dips 1 px
    # with it, a hold, then the hand drags slowly down the face and drops away
    return play(s, "facepalm", __doc__.strip(), [
        F(80),
        F(110, mouth="press", up=-1),
        F(130, mouth="press", up=1),
        F(70, eyes="closed", mouth="press"),
        F(50, eyes="closed", mouth="press", arm=palm(18, 58, 0.15)),
        F(50, eyes="closed", mouth="press", arm=palm(22, 44, 0.25)),
        F(60, eyes="closed", mouth="press", arm=palm(24, 34)),  # overshoot up
        F(420, eyes="closed", mouth="press", hy=1, arm=palm(24, 36)),  # contact: head dips with the hand
        F(160, eyes="closed", mouth="press", hy=1, arm=palm(24, 37)),  # slow drag down
        F(150, eyes="half", mouth="press", arm=palm(24, 38)),
        F(130, eyes="half", mouth="press", arm=palm(24, 40)),
        F(90, eyes="half", mouth="press", arm=palm(22, 45, 0.25)),  # and away
        F(80, eyes="half", mouth="press", arm=palm(18, 54, 0.15)),
        F(260, eyes="half", mouth="press"),
        F(80, eyes="closed"),
        F(120),
    ])
