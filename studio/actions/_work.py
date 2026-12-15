"""The working loops (working-building, working-reviewing), from tools/anim-work.swift: the head-family rig (_rig.py)
with eyes that follow the work, the lids and mouths of _face.py, and the thing being worked on as a prop."""

from _face import draw_eyes, draw_mouth
from _rig import body_layer, compose, lagged

from pixme.sdk import Action

IRIS_X = (22, 36)  # the 4 x 3 iris block of each eye, rows 25-27


def face(s, eye="open", dx=0, mouth=""):
    """The base with the irises moved by ``dx``, the eye "open", "up" (white under the iris), "down" (half lid) or
    "closed", and the mouth ("press", "smile" or flat)."""
    f = s.base.copy()
    skin, white25, white26 = s.color(25, 29, "#F0E6DD"), s.color(21, 25, "#D1D2D1"), s.color(20, 26, "#F5F8F8")
    if dx or eye == "up":
        for side, ix in enumerate(IRIS_X):
            for y in range(25, 28):
                for x in range(ix, ix + 4):
                    f.put(x, y, white25 if y == 25 else white26 if y == 26 else skin, "eye", extra=side)
            # looking up: the iris keeps its top two rows and white shows under it (row 27)
            for i in range(4):
                for k in range(2 if eye == "up" else 3):
                    f.put(ix + i + dx, 25 + k, s.base[ix + i, 25 + k], "eye", extra=side)
            if eye == "up":
                for x in range(ix - 1 + dx, ix + 5 + dx):
                    f.put(x, 27, white26, "eye", extra=side)
    draw_eyes(s, f, {"down": "half", "closed": "closed"}.get(eye, ""))
    draw_mouth(s, f, mouth)
    return f


def loop(s, name, notes, poses):
    """The looping action: ``poses`` = [(ms, hx, hy, eye, dx, mouth, prop), ...], ``prop(s, f)`` drawing the work in
    front; the crown of the hair lands a frame late."""
    a = Action(name, loop=True, notes=notes)
    body = body_layer(s)
    hair = lagged([(hx, hy) for _, hx, hy, *_ in poses], loop=True)
    for (ms, hx, hy, eye, dx, mouth, prop), h in zip(poses, hair):
        f = compose(face(s, eye, dx, mouth), body, hx, hy, h)
        prop(s, f)
        a.hold(f, ms)
    return a
