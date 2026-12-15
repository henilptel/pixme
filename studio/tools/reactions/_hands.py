"""Arms and hands for thumbs-up and shush, drawn like hello, bye and yawn-hand.

The arm is wave2.py's bent arm (tools/redraws/wave2.py): a sleeve from an elbow below the frame to the wrist, with a
ribbed cuff, in the same colours. The hand is a template the size of hello's palm, in its
colours: 'a' outline, 'f'/'b' lit, 'c' skin, 'e'/'g' shade, 'd' the line between fingers.
A hand is {(i, j): colour} with its wrist's bottom centre at (5.5, 13), as wave2.py's palm.
Hands always enter and leave as hello does: the forearm swings up from the bottom edge with the sleeve on.
"""

import math

from _px import N, pal

LINE = (0x28, 0x25, 0x1F, 255)
SLEEVE = (0x6C, 0x6C, 0x6C, 255)
LIGHT = (0x7A, 0x7A, 0x7A, 255)
DARK = (0x4F, 0x4F, 0x4F, 255)
CUFF = (0x5B, 0x59, 0x5A, 255)
R = 3.7  # sleeve half-width
WRIST = (5.5, 13)
INK = {
    "a": pal(0x101B1C),
    "b": pal(0xF3EAE4),
    "c": pal(0xF0E6DD),
    "d": pal(0xC7AB9D),
    "e": pal(0xDFCEC7),
    "f": pal(0xF9F4EE),
    "g": pal(0xD9C7BF),
}


def template(rows):
    """ASCII rows (14 tall, wrist at the bottom, columns 3-8) -> hand dict, bottom row = row 13."""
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


# Shush: a long index finger (2 px inside its outline, rows 34-42 when placed, a light nail pixel near the tip)
# rising from the top right corner of a small fist (6 px inside, 2 curled-finger knuckle lines). The two blank columns
# on the left keep the wrist under the sleeve's centre.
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


def arm(img, w, elbow=(1.0, 61.0)):
    """The sleeve from elbow to the wrist w (as wave2.py)."""
    p = img.load()
    m = _mask(elbow, w)
    wx, wy = w
    ux, uy = wx - elbow[0], wy - elbow[1]
    ln = math.hypot(ux, uy) or 1
    nx, ny = -uy / ln, ux / ln
    for x, y in m:
        if not (0 <= x < N and 0 <= y < N):
            continue
        if any((x + dx, y + dy) not in m for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            c = LINE
        else:
            side = (x - elbow[0]) * nx + (y - elbow[1]) * ny
            c = LIGHT if side < -0.8 else DARK if side > 1.2 else SLEEVE
            if math.hypot(x - wx, y - wy) < 2.2:
                c = CUFF
        p[x, y] = c


def arm_hand(img, h, w, elbow=(1.0, 61.0)):
    """The sleeve, then hand h with its wrist at w (as wave2.py's draw_arm)."""
    arm(img, w, elbow)
    p = img.load()
    x0, y0 = round(w[0] - WRIST[0]), round(w[1] - WRIST[1])
    for (i, j), c in h.items():
        x, y = x0 + i, y0 + j
        if 0 <= x < N and 0 <= y < N:
            p[x, y] = c
    return img


if __name__ == "__main__":  # every template is in the palm's colours and has its wrist on the bottom row
    for h in (THUMB,):
        assert max(j for _, j in h) == 13, len(h)
        assert {c for c in h.values()} <= set(INK.values()), {c for c in h.values()} - set(INK.values())
    print("ok")
