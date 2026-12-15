"""Arms and hands for thumbs-up and shush, drawn like hello, bye and yawn-hand.

The arm is wave2's bent arm: a sleeve from an elbow below the frame to the wrist, with a ribbed cuff, in the same
colours. The hand is a template the size of hello's palm, in its colours: 'a' outline, 'f'/'b' lit, 'c' skin, 'e'/'g'
shade, 'd' the line between fingers. A hand is {(i, j): colour} with its wrist's bottom centre at (5.5, 13).
Hands always enter and leave as hello does: the forearm swings up from the bottom edge with the sleeve on.
Tags: the sleeve is "sleeve" with its shade role as extra (0 light, 1 mid, 2 dark, 3 outline or cuff); the hand is
"hand" (these arms come in from the bottom left: extra 0).
"""

import math

from _react_px import N

LINE, SLEEVE, LIGHT, DARK, CUFF = "#28251F", "#6C6C6C", "#7A7A7A", "#4F4F4F", "#5B595A"
R = 3.7  # sleeve half-width
WRIST = (5.5, 13)
INK = {"a": "#101B1C", "b": "#F3EAE4", "c": "#F0E6DD", "d": "#C7AB9D", "e": "#DFCEC7", "f": "#F9F4EE", "g": "#D9C7BF"}


def template(rows):
    """ASCII rows (wrist at the bottom) -> hand dict, bottom row = row 13."""
    off = 13 - (len(rows) - 1)
    return {(i, j + off): INK[ch] for j, r in enumerate(rows) for i, ch in enumerate(r) if ch != "."}


# Thumbs up: four curled fingers stacked as knuckle rows facing the viewer, the thumb a 2 px digit straight up.
THUMB = template(
    [
        "...aa.......",
        "..abfa......",
        "..abca......",
        "..abca......",
        "..abca......",
        ".aabcaaaaa..",
        "abbccbbbbba.",
        "abcccccccea.",
        "abcdddddddga",
        "abcccccccea.",
        "abcdddddddga",
        "abcccccccea.",
        ".abdddddga..",
        "..abcccea...",
        "...aceega...",
        "...aceega...",
    ]
)


def _mask(elbow, w):
    ex, ey = elbow
    wx, wy = w
    m = set()
    n = int(math.hypot(wx - ex, wy - ey) * 3) + 1
    for k in range(n + 1):
        t = k / n
        cx, cy = ex + (wx - ex) * t, ey + (wy - ey) * t
        for y in range(int(cy - R) - 1, int(cy + R) + 2):
            for x in range(int(cx - R) - 1, int(cx + R) + 2):
                if (x - cx) ** 2 + (y - cy) ** 2 <= R * R:
                    m.add((x, y))
    for y in range(int(ey), N):  # the upper arm goes on out of the frame
        for x in range(int(ex - R), int(ex + R) + 1):
            m.add((x, y))
    return m


def arm(f, w, elbow=(1.0, 61.0)):
    """The sleeve from elbow to the wrist w: outline on the mask's edge, light / dark by the side of the axis,
    the cuff within 2.2 px of the wrist."""
    m = _mask(elbow, w)
    wx, wy = w
    ux, uy = wx - elbow[0], wy - elbow[1]
    ln = math.hypot(ux, uy) or 1
    nx, ny = -uy / ln, ux / ln
    for x, y in m:
        if not (0 <= x < N and 0 <= y < N):
            continue
        if any((x + dx, y + dy) not in m for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            c, role = LINE, 3
        elif math.hypot(x - wx, y - wy) < 2.2:
            c, role = CUFF, 3
        else:
            side = (x - elbow[0]) * nx + (y - elbow[1]) * ny
            c, role = (LIGHT, 0) if side < -0.8 else (DARK, 2) if side > 1.2 else (SLEEVE, 1)
        f.put(x, y, c, "sleeve", extra=role)
    return f


def arm_hand(f, h, w, elbow=(1.0, 61.0)):
    """The sleeve, then hand h with its wrist at w (as wave2's draw_arm)."""
    arm(f, w, elbow)
    x0, y0 = round(w[0] - WRIST[0]), round(w[1] - WRIST[1])
    for (i, j), c in h.items():
        if 0 <= x0 + i < N and 0 <= y0 + j < N:
            f.put(x0 + i, y0 + j, c, "hand", extra=0)
    return f
