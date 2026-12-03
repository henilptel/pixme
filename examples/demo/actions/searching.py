"""Searching: a magnifier with a blue lens swings on an arc along the left side of the head, from the shoulder to the
temple and back. The eyes track it (down-left, left, up-left), the head tips 1 px after the eyes and the crown a
frame after that; the glint flares at the top, one blink per loop."""

import math

from _face import colors, pose
from pixme.sdk import Action, lag

NOTES = (
    "A magnifier with a blue lens swings on an arc along the left side of the head from the shoulder to the temple "
    "and back; the eyes and then the head track it, the glint flares at the top, one blink per loop."
)

LENS = "#7CC8F5"  # the accent: lens glass
EYES = [(20, 27, 22), (34, 41, 36)]  # white span x0..x1 and the iris's first column, per eye

# 7 px ring lit from the top left (L light, S mid, D dark), lens B with a W glint, the handle (H, h shadow) down-right.
GLASS = [
    "..LLL....",
    ".LWBBS...",
    "LWBBBBD..",
    "LBBBBBD..",
    "LBBBBBD..",
    ".SBBBD...",
    "..DDDhS..",
    "......hH.",
    ".......hH",
]
LOW, HIGH, CTRL = (13, 38), (12, 10), (7.5, 28)  # the arc: a Bezier from LOW to HIGH through (10, 26) at t = 0.5


def at(t):
    """The lens centre at t on the arc, rounded half up."""
    a, b, c = (1 - t) ** 2, 2 * t * (1 - t), t * t
    return tuple(math.floor(a * p + b * q + c * r + 0.5) for p, q, r in zip(LOW, CTRL, HIGH, strict=True))


def face(s, dx=-2, v=0, lids="open"):
    """The irises dx px aside; v < 0 looks up (white under the iris, brows up), v > 0 down (lid down 1 row)."""
    c, b = colors(s), s.base
    f = b.copy()
    for w0, w1, ix in EYES:
        if lids == "closed":  # the lash line on row 26
            for x in range(w0, w1 + 1):
                f[x, 24], f[x, 25], f[x, 26], f[x, 27] = c["s"], c["s"], b[x, 24], c["s"]
            continue
        f.fill((ix, 25, 4, 1), c["y"]).fill((ix, 26, 4, 1), c["W"]).fill((ix - 1, 27, 6, 1), c["s"])
        f.paste(b, (ix, 25, 4, 2), dx=dx).paste(b, (ix - 1, 27, 6, 1), dx=dx)
        if v < 0:
            f.fill((w0 + 1, 27, w1 - w0 - 1, 1), c["W"])
        if v > 0 or lids == "half":
            f.paste(b, (w0, 24, w1 - w0 + 1, 1), dy=1).fill((w0, 24, w1 - w0 + 1, 1), c["s"])
    if v < 0 and lids == "open":  # brows up 1 row
        for x0 in (20, 33):
            f.paste(b, (x0, 22, 8, 1), dy=-1).fill((x0, 22, 8, 1), c["s"])
    return f


def magnifier(s, f, t, flare=False):
    """The glass at t with a 1 px dark outline, clipped to hints.visible; flare: a twinkle off the ring's top left."""
    c = colors(s)
    vx, vy, vw, vh = s.hints["visible"]
    x0, y0 = at(t)
    x0, y0 = x0 - 3, y0 - 3  # the art's anchor is the lens centre, cell (3, 3)
    key = {
        "L": c["W"],
        "S": s.color(33, 56, expect="#C2C2C2"),
        "D": s.color(11, 56, expect="#727272"),
        "B": LENS,
        "W": c["h"],
        "H": s.color(29, 32, expect="#C7AB9D"),
        "h": c["4"],
    }
    cells = {(x0 + i, y0 + j): key[ch] for j, row in enumerate(GLASS) for i, ch in enumerate(row) if ch != "."}
    pts = [(x + ox, y + oy) for x, y in cells for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    pts = [(p, c["D"]) for p in pts if p not in cells] + list(cells.items())
    if flare:
        gx, gy = x0 - 1, y0 - 2
        pts += [((gx + ox, gy + oy), c["h"]) for ox, oy in ((0, 0), (0, 1), (0, -1), (-1, 0), (1, 0))]
    for (x, y), col in pts:
        if vx <= x < vx + vw and vy <= y < vy + vh:
            f[x, y] = col
    return f


def build(s):
    #       t, ms, lids, flare
    keys = [(0, 300, "open", False)]
    keys += [(t, ms, "open", False) for t, ms in [(0.06, 80), (0.22, 70), (0.45, 60), (0.68, 60), (0.86, 70), (0.96, 90)]]
    keys += [(1, 120, "open", False), (1, 140, "open", True), (1, 160, "open", False)]  # high: the glint flares
    keys += [(1, 50, "half", False), (1, 80, "closed", False), (1, 50, "half", False), (1, 140, "open", False)]  # blink
    keys += [(t, ms, "open", False) for t, ms in [(0.94, 90), (0.82, 70), (0.6, 60), (0.38, 60), (0.17, 70), (0.05, 90)]]
    keys += [(0, 200, "open", False)]
    looks = [1 if at(t)[1] >= 33 else -1 if at(t)[1] <= 19 else 0 for t, *_ in keys]  # down at the shoulder, up high
    heads = [(0, v) for v in looks[-1:] + looks[:-1]]  # the head tips a frame after the eyes
    a = Action("searching", loop=True, notes=NOTES)
    for (t, ms, lids, flare), v, (_, dy), hair in zip(keys, looks, heads, lag(heads, loop=True), strict=True):
        a.hold(magnifier(s, pose(s, face(s, v=v, lids=lids), dy=dy, hair=hair), t, flare), ms)
    return a
