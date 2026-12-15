"""The expression actions' own composer and faces (surprised, celebrate, camera from tools/anim-expr.swift; alert from
tools/anim-fx.swift uses the composer).

The composer differs from _rig.py: the hair cap (rows 0-12) is resampled 1 row up or down, so it stretches or
squashes as it lands a frame late, and the whole frame moves for a hop. Every pixel is moved by a 1 x 1 paste, so it
keeps its part and source.
"""

from pixme.sdk import CLEAR, Frame

CAP = 12  # the last row of the hair cap


def is_head(x, y, chin=True):
    """The head: rows 0-39, with ``chin`` also the chin (row 40, x 27-35) and the chin line (row 41, x 28-33)."""
    return y <= 39 or chin and ((y == 40 and 27 <= x <= 35) or (y == 41 and 28 <= x <= 33))


def compose(face, head=(0, 0), hair=(0, 0), by=0, chin=True):
    """``face`` with its head moved by ``head``, the hair cap shifted by ``hair[0]`` and resampled by ``hair[1]`` on top
    of that (-1: the cap samples the row below, stretching up; +1: the row above, squashing down), and the whole
    frame moved down by ``by`` (the hoodie's bottom row repeats when it rises; rows 57-60 are identical)."""
    n = face.width
    out = face.copy()
    for y in range(42):  # the uncovered head area: the neck or collar below it shows through, else empty
        for x in range(n):
            if is_head(x, y, chin):
                if face[x, y][3] and y >= 39 and not is_head(x, y + 1, chin):
                    out.paste(face, (x, y + 1, 1, 1), 0, -1)
                else:
                    out.put(x, y, CLEAR)
    for y in range(42):
        for x in range(n):
            if not is_head(x, y, chin):
                continue
            sx, sy = (x - hair[0], y + (hair[1] < 0) - (hair[1] > 0)) if y <= CAP else (x, y)
            tx, ty = x + head[0], y + head[1]
            if 0 <= sx < n and sy >= 0 and face[sx, sy][3] and 0 <= tx < n and 0 <= ty < n:
                out.paste(face, (sx, sy, 1, 1), tx - sx, ty - sy)
    if not by:
        return out
    moved = Frame(n, n)
    for y in range(n):
        sy = min(y - by, n - 1)
        if sy >= 0:
            moved.paste(out, (0, sy, n, 1), 0, y - sy)
    return moved


# ---- templates: one char per pixel (anim-expr.swift) ------------------------------------------------------------
# '.' keep   's' skin   'L' the lash pixel of this column (row 24, clamped to the lash)   'K' lash black
# 'r' the brow pixel of this column (row 22)   'W' white  'y' white under the lid  'x' white, outer corner  'h' catch-light
# '1'...'4' iris dark...light   'k' dark brown   'd' deepest brown   'e' mouth inside (mauve)   'm' lip   'q' lip, light end
# 'b' blush   'B' deep blush   'p' skin shade
def colours(s):
    c = {ch: s.color(x, y, e) for ch, x, y, e in [
        ("s", 25, 29, "#F0E6DD"), ("K", 22, 24, "#030304"), ("W", 20, 26, "#F5F8F8"), ("y", 21, 25, "#D1D2D1"),
        ("x", 20, 25, None), ("h", 22, 25, "#FBFCFD"), ("1", 23, 25, "#352218"), ("2", 23, 26, "#513423"),
        ("3", 25, 26, "#756250"), ("4", 22, 26, "#83664D"), ("k", 23, 27, "#472D29"), ("d", 39, 25, "#291813"),
        ("e", 18, 36, "#583A40"), ("m", 30, 35, "#988174"), ("q", 28, 35, "#9E8679"), ("b", 21, 30, "#EECECA"),
        ("p", 16, 28, "#D9C7BF")]}
    c["B"] = "#E5B6B0"  # accent: a deeper step of the sprite's own blush
    c["L"] = lambda x, y: s.base[min(max(x, 20), 27) if x < 31 else min(max(x, 34), 41), 24]
    c["r"] = lambda x, y: s.base[x, 22]
    return c


def paint(s, f, x0, y0, rows, part, extra=0, mirror=False):
    """Paint ``rows`` at (x0, y0); ``mirror``: column i lands at x = 61 - (x0 + i), so a left-eye template draws the
    right eye as its mirror image (the eyes mirror exactly about x = 30.5)."""
    c = colours(s)
    for r, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in c:
                x, y = (61 - (x0 + i) if mirror else x0 + i), y0 + r
                f.put(x, y, c[ch](x, y) if callable(c[ch]) else c[ch], part, extra=extra)


# ---- eyes: rows 21-28. Left eye columns x 19-28 (19 = outer lash tail, 20-27 = eye, 28 = hair strand, kept).
# A shape with an iris has its own right-eye template (x 33-42) so the catch-light stays top-left on both eyes;
# a shape without one is mirrored. Rows 21-22 are the brow (it follows a wide eye up).
EYES = {
    # lid down one row (squint / half blink)
    "half": ([".........."] * 3 + [".ssssssss.", ".LLLLLLLL."] + [".........."] * 3, None),
    # surprised: the lash arches up 1 and the brow follows (the gap under it is the hair's shadow, so no light
    # stripe); the iris shrinks to 3 x 2 and floats in white, catch-light kept
    "wide": (["..rrrrrr..", "..pppppp..", "..LLLLLL..", ".LyyyyyyL.", ".xWh11WW..", ".WW423WWW.", "s.WWWWWW..", ".........."],
             ["..rrrrrr..", "..pppppp..", "..LLLLLL..", ".LyyyyyyL.", "..WWh11Wx.", ".WWW423WW.", "..WWWWWW.s", ".........."]),
    # happy closed eye: an upward arc, 2 px thick on the slopes, over the full eye width (x 19-27); it sits one row
    # lower than the lash so two rows of lid skin separate it from the brow (no thin light line between dark lines)
    "happy": ([".........."] * 3 + ["sssssssss.", "ssLLLLLss.", "sLLsssLLs.", "LLsssssLL."] + [".........."], None),
}
# Wink: the right eye closes into a downward-curved line; the outer end is thicker (the lash tail).
WINK_HALF = [".........."] * 3 + [".ssssssss.", ".LLLLLLLLL"] + [".........."] * 3
WINK = [".........."] * 3 + [".ssssssss.", ".LsssssLLL", ".sLsssLLss", "..sLLLss..", ".........."]


def draw_eye(s, f, rows, side, mirror=False):
    """One eye from a template at rows 21-28 (x 19 for the left, 33 for the right unless mirrored)."""
    x0 = 33 if side and not mirror else 19
    paint(s, f, x0, 21, rows[:2], "brow", side, mirror)
    paint(s, f, x0, 23, rows[2:], "eye", side, mirror)


def draw_eyes(s, f, state):
    if state in EYES:
        left, right = EYES[state]
        draw_eye(s, f, left, 0)
        draw_eye(s, f, right or left, 1, mirror=right is None)


# ---- mouth: rows 33-37, x 27-34 (base: row 35, x 28-33)
MOUTHS = {
    "press": ["........", "........", ".smmmms.", "........", "........"],  # lips pressed, 2 px narrower
    "O": ["........", "..kkkk..", ".keeeek.", ".keBBek.", "..kkkk.."],  # the pop: round O, 6 x 4, overshoot
    "o": ["........", "...kk...", ".skeeks.", "..kBBk..", "...kk..."],  # the hold: round o, 4 x 4 (2 px opening)
    "oo": ["........", "...kk...", ".skeeks.", "...kk...", "........"],  # closing: 4 x 3
    "grin": ["........", "kkkkkkkk", ".keeeek.", "..kBBk..", "........"],  # open D smile, 8 x 3, tongue
    "grin0": ["........", ".kkkkkk.", ".skeeks.", "........", "........"],  # opening, 6 x 2
    "smile": ["........", ".m....m.", ".smmmms.", "........", "........"],  # closed smile, corners up
    "smirk": ["........", "......mq", ".qmmmms.", "........", "........"],  # right corner up
    "smirk0": ["........", "........", ".qmmmmq.", "........", "........"],
}


def draw_mouth(s, f, state):
    if state in MOUTHS:
        paint(s, f, 27, 33, MOUTHS[state], "mouth")


def draw_blush(s, f, level, side=None, lift=False):
    """The blush (base: row 30, x 20-22 and 39-41): level 1 a deeper core, 2 a 5 x 3 oval; ``lift``: the cheek
    raised a row (a wink); ``side`` 0 or 1 for one cheek only."""
    if not level:
        return
    blush, deep = s.color(21, 30, "#EECECA"), "#E5B6B0"
    for i, xs in enumerate([(20, 21, 22), (39, 40, 41)]):
        if side is not None and side != i:
            continue
        for x in xs:
            if lift:
                f.put(x, 29, deep, "overlay")
                f.put(x, 30, blush, "overlay")
            else:
                f.put(x, 30, deep, "overlay")
                if level > 1:
                    f.put(x, 29, blush, "overlay")
                    f.put(x, 31, blush, "overlay")
        if level > 1 and not lift:
            for x in (xs[0] - 1, xs[2] + 1):
                f.put(x, 30, deep, "overlay")


def face(s, eye="", mouth="", blush=0):
    f = s.base.copy()
    draw_eyes(s, f, eye)
    draw_mouth(s, f, mouth)
    draw_blush(s, f, blush)
    return f
