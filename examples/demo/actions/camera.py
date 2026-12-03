"""Camera: a wink. The right eye snaps shut into a curved line, the cheek lifts, a smirk and a 1 px lean toward the
wink; a flash fires from the top-left corner while the eye is closed, then the eye opens and the face settles."""

import math

from pixme.sdk import Action, Frame

NOTES = (
    "Wink at the camera: the right eye snaps shut into a curved line, the cheek lifts, a smirk and a 1 px lean toward "
    "the wink; the flash fires from the top-left corner while the eye is closed, then the eye opens and the face settles."
)

# Templates, one character per pixel. 's' skin, 'L' the lash pixel of that column (row 24), 'm' lip, 'q' lip, light
# end. '.' keeps the pixel.
BASE_COLORS = {"s": (30, 33), "m": (30, 35), "q": (28, 35)}
# The right eye, rows 21-28 from x 33. The closed eye curves down; its outer end is thicker (the lash tail).
WINK_HALF = ["", "", "", ".ssssssss.", ".LLLLLLLLL"]
WINK = ["", "", "", ".ssssssss.", ".LsssssLLL", ".sLsssLLss", "..sLLLss.."]
# Mouths: rows 33-37, x 27-34.
SMIRK = ["", "......mq", ".qmmmms."]  # the right corner up
SMIRK_START = ["", "", ".qmmmmq."]

# The flash: a quarter disc in the top-left corner of the Touch Bar crop (6, 0) and rays at 0, 45 and 90 degrees.
#         core radius, rays (degrees, from radius, to radius), colour (x, y in the base)
FLASH = [
    (2, [(0, 4, 5), (45, 4, 4), (90, 4, 5)], (22, 25)),  # white catch-light
    (3, [(0, 5, 11), (90, 5, 11), (45, 5, 9)], (22, 25)),
    (1, [(0, 9, 13), (90, 9, 13), (45, 8, 10)], (21, 25)),  # cooling: eye-white grey
    (0, [(0, 14, 14), (90, 14, 14), (45, 11, 11)], (29, 57)),  # then the hoodie-zip grey
]
FLASH_MS = [60, 90, 90, 80]


def paint(s, f, x0, y0, rows):
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            x, y = x0 + i, y0 + j
            if ch == "L":
                f[x, y] = s.base[min(max(x, 34), 41), 24]
            elif ch in BASE_COLORS:
                f[x, y] = s.color(*BASE_COLORS[ch])
    return f


def face(s, eye, mouth, cheek):
    f = s.base.copy()
    if eye:
        paint(s, f, 33, 21, eye)
    paint(s, f, 27, 33, mouth)
    if cheek:  # the right cheek lifts: the blush moves up a row and deepens
        f.fill((39, 29, 3, 1), "#E5B6B0").fill((39, 30, 3, 1), s.color(21, 30, expect="#EECECA"))
    return f


def compose(s, f, head_dx=0, hair_dx=0):
    """Move the head over the body; the hair cap (rows 0-12) moves hair_dx more, so it settles a frame late."""
    head, body = f.split((0, 0, 61, 40), (27, 40, 9, 1), (28, 41, 6, 1))
    # where the head leaves a gap, the neck and collar right below show through
    for box, row in [((20, 39, 7, 1), 40), ((36, 39, 6, 1), 40), ((27, 40, 1, 1), 41), ((34, 40, 2, 1), 41), ((28, 41, 6, 1), 42)]:
        body.backfill(box, from_row=row)
    cap, rest = head.split(s.rows(0, 13))
    return Frame.stack(body, Frame.stack(rest, cap.shift(hair_dx, 0)).shift(head_dx, 0))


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
    s.color(30, 33, expect="#F0E6DD")  # skin
    half = face(s, WINK_HALF, SMIRK_START, cheek=False)
    shut = face(s, WINK, SMIRK, cheek=True)
    opening = face(s, WINK_HALF, SMIRK, cheek=True)
    lean = compose(s, shut, head_dx=1)
    a = Action("camera", notes=NOTES)
    a.hold(s.base, 100)
    a.hold(compose(s, half, head_dx=1, hair_dx=-1), 50)  # a quick close; the head leans, the hair lags
    a.hold(lean, 70)
    for (core, rays, at), ms in zip(FLASH, FLASH_MS, strict=True):
        a.hold(flash(s, lean, core, rays, at), ms)
    a.hold(compose(s, opening, hair_dx=1), 70)  # the eye opens, the head goes back, the hair lags
    a.hold(face(s, None, SMIRK_START, cheek=False), 160)
    a.hold(s.base, 200)
    return a
