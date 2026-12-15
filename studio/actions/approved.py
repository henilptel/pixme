"""Chin up, one firm 2 px nod with happy eyes and a closed smile; a green check pops at the top right, overshoots, dissolves; back to idle."""

from _react import SPARK, P, check, palette, play, pop


def build(s):
    k = palette(s)
    return play(s, "approved", __doc__.strip(), [
        P(60),
        P(110, hy=-1, mouth="smile"),  # anticipation: chin up, smile starts
        P(50, lids="squint", mouth="smile", fx=SPARK),  # spark appears as the nod starts
        P(50, hy=1, lids="happy", mouth="grin", fx=check(46, 1) + pop(k, far=False)),  # check pops, overshoots up
        P(240, hy=2, lids="happy", mouth="grin", fx=check(46, 2) + pop(k, far=True)),  # nod bottom: hold
        P(80, hy=1, lids="happy", mouth="grin", fx=check(46, 2)),
        P(100, lids="happy", mouth="smile", fx=check(46, 2)),  # back up, crown lands a frame late
        P(220, lids="squint", mouth="smile", fx=check(46, 2)),
        P(90, mouth="smile", fx=check(46, 1, lambda i, j: (i + j) % 2 == 0)),  # check dissolves and drifts up
        P(90, mouth="smile", fx=check(46, 1, lambda i, j: (i + j) % 4 == 0)),
        P(140, mouth="smile"),
        P(160),
    ])
