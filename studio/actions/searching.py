"""A magnifier with a blue lens swings on an arc along the left side of the head from the shoulder to the temple and back; the eyes and then the head track it, the glint flares at the top, one blink per loop."""

import math

from _gaze import face, gleam, magnifier
from _rig import body_layer, compose, lagged

from pixme.sdk import Action

# The magnifier swings on an arc along the left side of the head: shoulder (low) -> cheek -> temple (high) and
# back, easing in and out; the eyes track it (down-left, left, up-left), the head tips 1 px after the eyes and the
# crown a frame after that. The glint flares at the top, one blink per loop.
LOW, MID, HIGH = (13.0, 38.0), (10.0, 26.0), (12.0, 10.0)
CTRL = tuple(2 * m - (lo + hi) / 2 for m, lo, hi in zip(MID, LOW, HIGH))  # Bezier through MID at t = 0.5

# (t on the arc, ms, lids, glint)
STEPS = (
    [(0, 300, "open", False)]  # low: eyes down-left
    + [(t, ms, "open", False) for t, ms in [(0.06, 80), (0.22, 70), (0.45, 60), (0.68, 60), (0.86, 70), (0.96, 90)]]
    + [(1, 120, "open", False), (1, 140, "open", True), (1, 160, "open", False)]  # high: the glint flares
    + [(1, 50, "half", False), (1, 80, "closed", False), (1, 50, "half", False), (1, 140, "open", False)]  # blink
    + [(t, ms, "open", False) for t, ms in [(0.94, 90), (0.82, 70), (0.6, 60), (0.38, 60), (0.17, 70), (0.05, 90)]]
    + [(0, 200, "open", False)]
)


def at(t):
    """The lens centre at ``t`` (rounded half away from zero, as the original)."""
    a, b, c = (1 - t) ** 2, 2 * t * (1 - t), t * t
    return tuple(math.floor(a * lo + b * ct + c * hi + 0.5) for lo, ct, hi in zip(LOW, CTRL, HIGH))


def build(s):
    a = Action("searching", loop=True, notes=__doc__.strip())
    body = body_layer(s)
    frames, v_prev = [], 1
    for t, ms, lids, glint in STEPS:
        x, y = at(t)
        v = 1 if y >= 33 else -1 if y <= 19 else 0  # the lens is always left of the eyes
        frames.append((ms, v, v_prev, lids, x, y, glint))  # the head tips a frame after the eyes
        v_prev = v
    hair = lagged([(0, hy) for _, _, hy, *_ in frames], loop=True)
    for (ms, v, hy, lids, x, y, glint), h in zip(frames, hair):
        f = compose(face(s, -2, v, lids), body, 0, hy, h)
        magnifier(s, f, x, y)
        if glint:
            gleam(s, f, x, y)
        a.hold(f, ms)
    return a
