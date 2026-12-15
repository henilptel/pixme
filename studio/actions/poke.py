"""Poked: the head squashes 1 px, eyes squeeze shut >< with a small o, then a giggle with a 1 px bounce, hair follow-through and blush; back to idle."""

from _react import P, play


def build(s):
    return play(s, "poke", __doc__.strip(), [
        P(40),
        P(60, crown=(0, 1), lids="squeeze", mouth="o", blush=1),  # impact: squash
        P(90, hy=1, crown=(0, 1), lids="squeeze", mouth="o", blush=2),
        P(70, hy=-1, crown=(0, 0), lids="squeeze", mouth="laugh", blush=2),  # rebound, hair drags
        P(80, crown=(0, -1), lids="squeeze", mouth="laugh", blush=2),  # hair overshoots up
        P(90, lids="squeeze", mouth="laugh2", blush=2),  # giggle
        P(80, hy=1, lids="squeeze", mouth="laugh", blush=2),
        P(90, lids="squeeze", mouth="laugh2", blush=2),
        P(140, lids="happy", mouth="smile", blush=1),
        P(120, mouth="smile"),
        P(150),
    ])
