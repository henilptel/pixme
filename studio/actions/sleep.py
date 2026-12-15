"""Asleep: eyes shut, head drooped 1 px, slow breath lifts the shoulders then the head, a small z floats up and fades."""

from _head import face, z
from _rig import body_layer, compose, lagged

from pixme.sdk import Action

BREATH = [0, 0, -1, -1, -1, -1, 0, 0, 0]  # shoulders: rest, rise, hold, fall
Z_PATH = [(49, 6, 0), (49, 5, 0), (50, 4, 0), (50, 3, 1), (50, 2, 1), (50, 1, 2), (50, 0, 2)]  # frames 1-7


def build(s):
    a = Action("sleep", loop=True, notes=__doc__.strip())
    body, shut = body_layer(s), face(s, lids="closed")
    heads = [(0, 1 + BREATH[i - 1]) for i in range(len(BREATH))]  # head droops 1 px and rides the breath a frame late
    for i, (by, (hx, hy), h) in enumerate(zip(BREATH, heads, lagged(heads, loop=True))):
        f = compose(shut, body, hx, hy, h, by)
        if 1 <= i <= 7:
            z(s, f, *Z_PATH[i - 1])
        a.hold(f, 500 if i in (0, 8) else 300)
    return a
