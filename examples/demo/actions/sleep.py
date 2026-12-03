"""Sleep: eyes shut, head drooped 1 px; a slow breath lifts the shoulders, then the head; a small z floats up and fades."""

from _face import ASLEEP, colors, face, pose
from pixme.sdk import Action, lag

NOTES = "Asleep: eyes shut, head drooped 1 px, slow breath lifts the shoulders then the head, a small z floats up and fades."
Z = ["####", "...#", "..#.", ".#..", "####"]
Z_PATH = [(49, 6, 0), (49, 5, 0), (50, 4, 0), (50, 3, 1), (50, 2, 1), (50, 1, 2), (50, 0, 2)]  # frames 1-7: top-left, fade step
BREATH = [0, 0, -1, -1, -1, -1, 0, 0, 0]  # shoulders per frame: rest, rise, hold, fall


def build(s):
    shut = face(s, ASLEEP)
    z_colors = [colors(s)["W"], s.color(33, 56, expect="#C2C2C2"), s.color(11, 56, expect="#727272")]  # the z fades
    heads = [1 + BREATH[i - 1] for i in range(len(BREATH))]  # the head droops 1 px and rides the breath a frame late
    a = Action("sleep", loop=True, notes=NOTES)
    for i, (dy, hair) in enumerate(zip(heads, lag([(0, dy) for dy in heads], loop=True), strict=True)):
        f = pose(s, shut, dy=dy, hair=hair, breathe=BREATH[i] < 0)
        if 1 <= i <= 7:
            x, y, fade = Z_PATH[i - 1]
            f.stamp(x, y, Z, {"#": z_colors[fade]})
        a.hold(f, 500 if i in (0, 8) else 300)
    return a
