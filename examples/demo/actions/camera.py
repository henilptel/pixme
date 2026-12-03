"""Camera: a wink. The right eye snaps shut into a curved line, the cheek lifts, a smirk and a 1 px lean toward the
wink; a flash fires from the top-left corner while the eye is closed, then the eye opens and the face settles."""

import math

from _face import BLUSH, bob, colors, paint
from pixme.sdk import Action

NOTES = (
    "Wink at the camera: the right eye snaps shut into a curved line, the cheek lifts, a smirk and a 1 px lean toward "
    "the wink; the flash fires from the top-left corner while the eye is closed, then the eye opens and the face settles."
)

# The right eye, rows 24-27 from x 33. The closed eye curves down; its outer end is thicker (the lash tail).
WINK_HALF = [".ssssssss.", ".LLLLLLLLL"]
WINK = [".ssssssss.", ".LsssssLLL", ".sLsssLLss", "..sLLLss.."]
# Mouths: rows 33-35, x 27-34.
SMIRK = ["", "......ml", ".lmmmms."]  # the right corner up
SMIRK_START = ["", "", ".lmmmml."]

# The flash: a quarter disc in the top-left corner of the Touch Bar crop (6, 0) and rays at 0, 45 and 90 degrees.
#         core radius, rays (degrees, from radius, to radius), colour (x, y in the base)
FLASH = [
    (2, [(0, 4, 5), (45, 4, 4), (90, 4, 5)], (22, 25)),  # white catch-light
    (3, [(0, 5, 11), (90, 5, 11), (45, 5, 9)], (22, 25)),
    (1, [(0, 9, 13), (90, 9, 13), (45, 8, 10)], (21, 25)),  # cooling: eye-white grey
    (0, [(0, 14, 14), (90, 14, 14), (45, 11, 11)], (29, 57)),  # then the hoodie-zip grey
]
FLASH_MS = [60, 90, 90, 80]


def face(s, eye, mouth, cheek):
    f = s.base.copy()
    if eye:
        paint(s, f, 33, 24, eye)
    paint(s, f, 27, 33, mouth)
    if cheek:  # the right cheek lifts: the blush moves up a row and deepens
        f.fill((39, 29, 3, 1), BLUSH).fill((39, 30, 3, 1), colors(s)["b"])
    return f


def flash(s, f, core, rays, at):
    f = f.copy()
    color = s.color(*at)
    if core:
        for y in range(core + 1):
            for x in range(core + 1):
                if x * x + y * y <= core * core + 1:
                    f[6 + x, y] = color
    for degrees, r0, r1 in rays:
        a = math.radians(degrees)
        for r in range(r0, r1 + 1):
            f[6 + round(math.cos(a) * r), round(math.sin(a) * r)] = color
    return f


def build(s):
    half = face(s, WINK_HALF, SMIRK_START, cheek=False)
    shut = face(s, WINK, SMIRK, cheek=True)
    opening = face(s, WINK_HALF, SMIRK, cheek=True)
    lean = bob(s, shut, dx=1)
    a = Action("camera", notes=NOTES)
    a.hold(s.base, 100)
    a.hold(bob(s, half, dx=1, hair=(-1, 0)), 50)  # a quick close; the head leans, the hair lags
    a.hold(lean, 70)
    for (core, rays, at), ms in zip(FLASH, FLASH_MS, strict=True):
        a.hold(flash(s, lean, core, rays, at), ms)
    a.hold(bob(s, opening, hair=(1, 0)), 70)  # the eye opens, the head goes back, the hair lags
    a.hold(face(s, None, SMIRK_START, cheek=False), 160)
    a.hold(s.base, 200)
    return a
