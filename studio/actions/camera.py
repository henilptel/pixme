"""Wink at the camera: the right eye snaps shut into a curved line, the cheek lifts, a smirk and a 1 px lean toward the wink; the flash fires from the top-left corner while the eye is closed, then the eye opens and the face settles."""

import math

from _expr import WINK, WINK_HALF, compose, draw_blush, draw_mouth, paint

from pixme.sdk import Action


def wink_face(s, eye, mouth, cheek):
    f = s.base.copy()
    if eye:
        paint(s, f, 33, 21, eye, "eye", 1)
    draw_mouth(s, f, mouth)
    if cheek:
        draw_blush(s, f, 1, side=1, lift=True)
    return f


def burst(frame, core, rays, col):
    """The flash from the top-left corner (6, 0): a quarter disc of radius ``core`` and rays (degrees, r0, r1)."""
    f = frame.copy()
    for y in range(core + 1):
        for x in range(core + 1):
            if core and x * x + y * y <= core * core + 1:
                f.put(6 + x, y, col, "effect")
    for deg, r0, r1 in rays:
        a = math.radians(deg)
        for r in range(r0, r1 + 1):  # rounded half up, like Swift's .rounded() for these non-negative values
            f.put(6 + int(math.cos(a) * r + 0.5), int(math.sin(a) * r + 0.5), col, "effect")
    return f


def build(s):
    # the flash fires while the eye is closed (white, cooling to grey) and the eye opens again
    a = Action("camera", loop=False, notes=__doc__.strip())
    shut = wink_face(s, WINK, "smirk", cheek=True)
    lean = compose(shut, head=(1, 0))
    hi, grey1, grey2 = s.color(22, 25, "#FBFCFD"), s.color(21, 25, "#D1D2D1"), s.color(29, 57, "#BBBBBB")
    a.hold(s.base, 100)
    half = wink_face(s, WINK_HALF, "smirk0", cheek=False)
    a.hold(compose(half, head=(1, 0), hair=(-1, 0)), 50)  # quick close, the head leans, the hair lags
    a.hold(lean, 70)  # shut
    a.hold(burst(lean, 2, [(0, 4, 5), (45, 4, 4), (90, 4, 5)], hi), 60)  # flash
    a.hold(burst(lean, 3, [(0, 5, 11), (90, 5, 11), (45, 5, 9)], hi), 90)
    a.hold(burst(lean, 1, [(0, 9, 13), (90, 9, 13), (45, 8, 10)], grey1), 90)
    a.hold(burst(lean, 0, [(0, 14, 14), (90, 14, 14), (45, 11, 11)], grey2), 80)
    a.hold(compose(wink_face(s, WINK_HALF, "smirk", cheek=True), hair=(1, 0)), 70)  # eye opening, head back, hair lags
    a.hold(compose(wink_face(s, None, "smirk0", cheek=False)), 160)
    a.hold(s.base, 200)
    return a
