"""snow: snow falls around him (some flakes behind, some in front), he looks up at it with a small smile and blinks.
A loop: every flake falls one full lap of the frame per loop, so the seam never shows."""

import math

from _px import WHITE, N, T, face, put, rgb, write
from PIL import Image

FLAKE = rgb(0x9FBBD6)  # the pale blue-grey edge that keeps white flakes visible on a light page
FRAMES, MS = 24, 110
LAP = N + 8  # a flake falls this far in one loop
# (x, start y, size, wobble phase, behind?) size 1 = a dot, 2 = a small cross
FLAKES = [
    (5, 0, 3, 0.0, True),
    (14, 30, 2, 1.0, True),
    (52, 12, 3, 2.0, True),
    (57, 45, 2, 3.0, True),
    (24, 55, 2, 4.0, False),
    (46, 22, 2, 5.0, False),
    (9, 48, 3, 0.5, False),
    (36, 5, 3, 1.5, False),
    (55, 60, 3, 2.5, False),
    (30, 38, 1, 3.5, True),
    (2, 20, 2, 4.5, False),
    (19, 14, 1, 2.2, False),
    (42, 50, 1, 0.8, True),
    (49, 35, 1, 1.9, False),
]
# 1 = a dot, 2 = a small cross, 3 = a 5 x 5 snowflake (a cross with diagonal tips)
SHAPES = {
    1: ["w"],
    2: [".e.", "ewe", ".e."],
    3: ["e.e.e", ".ewe.", "ewwwe", ".ewe.", "e.e.e"],
}


def flakes(img, k, behind):
    for x, y0, size, ph, back in FLAKES:
        if back != behind:
            continue
        y = round((y0 + k * LAP / FRAMES) % LAP) - 4
        x = round(x + math.sin(2 * math.pi * k / FRAMES * 2 + ph))  # a gentle drift: two sways per lap
        rows = SHAPES[size]
        h = len(rows) // 2
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch != ".":
                    put(img, [(x - h + i, y - h + j)], WHITE if ch == "w" else FLAKE)
    return img


def look_up(f):
    """idea's upward look: the irises' bottom row turns to eye white."""
    f = f.copy()
    for ix in (22, 36):
        put(f, [(x, 27) for x in range(ix - 1, ix + 5)], WHITE)
    return f


UP = look_up(face(mouth=("celebrate", 12)))
BLINK = face(eyes=("idle", 2), mouth=("celebrate", 12))

frames = []
for k in range(FRAMES):
    f = BLINK if k in (9, 20) else UP
    img = flakes(Image.new("RGBA", (N, N), T), k, True)
    img.alpha_composite(f)
    frames.append((flakes(img, k, False), MS))

write(
    "snow",
    frames,
    "Snow: flakes drift down around him, some behind and some in front, while he looks up at them with a small smile and blinks.",
    loop=True,
)
