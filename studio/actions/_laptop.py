"""The MacBook scene (tools/redraws/laptop/common.py + laptop2.py) for working, working-typing, working-coding, and
the faces sending shares with it.

What a camera in front of him really sees: the laptop is close to the camera, so its lid back is big and fills the
bottom of the frame; his hands are on the keyboard behind the lid, out of sight. Typing shows as the shoulders: the
side that presses a key dips 1 px. The screen lights his chin and the hoodie just above the lid.

A frame: the face edited (eyes, mouth, blush; tagged), the head composed on the body by _rig.compose (the crown
lands a frame late, looping), then a shoulder dip (pixels moved with copies), the lid (a prop), the glow (colour
only: every lit pixel keeps its part and source), then the action's own effects on top.
"""

from _rig import body_layer, compose, lagged

from pixme.sdk import CLEAR, rgba

SKIN, WHITE, WHITE_SH = rgba("#F0E6DD"), rgba("#F5F8F8"), rgba("#D1D2D1")
LIP, BLUSH = "#988174", "#EECECA"
SILVER_HI, SILVER, SILVER_MID, SEAM = "#D6D6D6", "#BBBBBB", rgba("#C2C2C2"), "#4A4748"
GLOW, GLOW_SKIN = rgba("#8FD3FF"), "#E6EEF4"  # the screen's light; skin in its cool light

# ---- face ----
LIDS = {
    "half": [".........", "sssssssss", ".LLLLLLLL", ".........", "........."],  # lid down 1 row: looking down
    "closed": [".........", "sssssssss", ".ssssssss", ".LLLLLLLL", "sssssssss"],
}
IRIS_X = [22, 36]
MOUTHS = {
    "flat": [],
    "press": ["........", "........", ".sSSSSs.", "........"],
    "smile": ["........", ".S....S.", ".sSSSSs.", "........"],
}


def face(s, eye="open", dx=0, mouth="flat", blush=False):
    """The base with the eyes open | down (half lids) | up | closed, the iris moved ``dx`` sideways, a mouth,
    a blush."""
    b = s.base
    f = b.copy()
    if dx or eye == "up":
        for side, ix in enumerate(IRIS_X):
            for y in (25, 26, 27):
                for x in range(ix, ix + 4):
                    f.put(x, y, WHITE_SH if y == 25 else WHITE if y == 26 else SKIN, "eye", extra=side)
            for i in range(4):
                for k in range(2 if eye == "up" else 3):
                    f.put(ix + i + dx, 25 + k, b[ix + i, 25 + k], "eye", extra=side)
            if eye == "up":
                for x in range(ix - 1 + dx, ix + 5 + dx):
                    f.put(x, 27, WHITE, "eye", extra=side)
    for r, row in enumerate(LIDS.get({"down": "half"}.get(eye, eye), [])):
        y = 23 + r
        for i, ch in enumerate(row):
            for side, x in enumerate((19 + i, 42 - i)):
                if ch == "s":
                    f.put(x, y, SKIN, "eye", extra=side)
                elif ch == "L":  # the lash line, each column's own colour
                    f.put(x, y, b[max(x, 20) if x < 31 else min(x, 41), 24], "eye", extra=side)
    for r, row in enumerate(MOUTHS[mouth]):
        for i, ch in enumerate(row):
            if ch != ".":
                f.put(27 + i, 33 + r, SKIN if ch == "s" else LIP, "mouth")
    if blush:
        for x in (20, 21, 22, 39, 40, 41):
            f.put(x, 29, BLUSH, "overlay")
    return f


def heads(s, specs):
    """A frame per head spec (face() arguments plus hx, hy): the head moved, the crown a frame late (looping)."""
    body = body_layer(s)
    moves = [(h.get("hx", 0), h.get("hy", 0)) for h in specs]
    out = []
    for h, (hx, hy), hair in zip(specs, moves, lagged(moves, loop=True), strict=True):
        look = {k: v for k, v in h.items() if k not in ("hx", "hy")}
        out.append(compose(face(s, **look), body, hx, hy, hair))
    return out


# ---- the laptop ----
TOP, X0, X1 = 45, 7, 54  # the lid's top row and its left and right columns
APPLE = [  # the user's reference apple, 7 x 9, soft edges: 1..3 = share of white over the silver
    "....11.",
    "...02..",
    ".221231",
    "2333331",
    "333332.",
    "333332.",
    "2333333",
    "1333332",
    ".23232.",
]


def tint(f, x, y, c):
    """Change a pixel's colour by the screen's light: it keeps its part and source, and is marked lit."""
    f.light(x, y, c)


def dip(f, x0, x1):
    """The shoulder in columns x0..x1 drops 1 px (the arm presses a key behind the lid)."""
    g = f.copy()
    f.paste(g, (x0, 40, x1 - x0 + 1, 20), 0, 1)
    f.fill((x0, 40, x1 - x0 + 1, 1), CLEAR)


def lid(f):
    for y in range(TOP, f.height):
        for x in range(X0, X1 + 1):
            if y == TOP and x in (X0, X1):
                continue  # round corners
            if y == TOP or x in (X0, X1):
                c = SEAM
            elif y == TOP + 1 or x == X0 + 1:
                c = SILVER_HI  # light from the top left catches the rim
            elif x >= X1 - 8:
                c = SILVER_MID if x < X1 - 2 else SILVER
            else:
                c = SILVER_MID
            f.put(x, y, c, "prop")
    ax = (X0 + X1 + 1) // 2 - len(APPLE[0]) // 2
    for j, r in enumerate(APPLE):
        for i, ch in enumerate(r):
            if ch != ".":
                v = int(ch) / 3
                c = tuple(round(SILVER_MID[k] + (WHITE[k] - SILVER_MID[k]) * v) for k in range(3)) + (255,)
                f.put(ax + i, TOP + 5 + j, c, "prop")


def glow(f):
    """Screen light spilling over the lid onto him: strongest right above the lid's middle, fading upward and to
    the sides, blended into what is there (no flat stripe). Plus cool light under the chin."""
    cx, half = (X0 + X1) / 2, (X1 - X0) / 2
    for dy, k in ((1, 0.55), (2, 0.28), (3, 0.12)):
        y = TOP - dy
        for x in range(X0, X1 + 1):
            if f[x, y][3] == 0:
                continue
            t = k * max(0.0, 1 - abs(x - cx) / half) ** 0.6
            if t < 0.04:
                continue
            c = f[x, y]
            tint(f, x, y, tuple(round(c[i] + (GLOW[i] - c[i]) * t) for i in range(3)) + (255,))
    for y in range(36, TOP - 3):
        for x in range(24, 38):
            if f[x, y] == SKIN and f[x, y + 1] != SKIN:
                tint(f, x, y, GLOW_SKIN)


def scene(f, left=False, right=False, over=None):
    """The laptop in front of the composed frame ``f`` (in place): ``left`` / ``right`` press a key (that shoulder
    dips), then the lid, the glow, and ``over(f)``: the action's effects."""
    if left:
        dip(f, 0, X0 - 1)
    if right:
        dip(f, X1 + 1, f.width - 1)
    lid(f)
    glow(f)
    if over:
        over(f)
    return f
