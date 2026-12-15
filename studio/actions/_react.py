"""The reaction actions (approved, shrug, poke; port of tools/anim-react.swift): face edits, a head layer that can
tilt, the rig's body (_rig.body_layer), then effects.

The composer differs from _rig.compose only in the tilt: the head layer is warped first, pulling each pixel from
``face[y - down][x + right]`` where ``down`` = 1 left of the tilt seam and ``right`` = 1 in the crown (rows 0-8), so
the left half of the head drops 1 px and the crown leans. The seam runs between the eyes (x 30) above the nose and
left of the nose and mouth (x 27) below, so it crosses only flat skin and hair: the eyes and the outline step, the
features stay whole. Every pixel is moved as a copy, so it keeps its part and source.
"""

from _rig import N, body_layer, compose, is_head, lagged

from pixme.sdk import Action, Frame

GREEN = "#3FB950"  # accent (approved): GitHub's green
BLUSH2 = "#E5B6B0"  # accent (poke): the spec's stronger blush

# Eyes: whites w0..w1, outer corner o (outline on row 25, lash tail on row 26), 4 x 3 iris from column `iris`, rows 25-27
EYES = [(19, 20, 27, 22, 0), (42, 34, 41, 36, 1)]  # o, w0, w1, iris, side

# Mouth: rows 34-36, x 27-34. '.' skin  'S' lip  'R' light lip  'd' open mouth
MOUTHS = {
    "smile": ["R......S", ".RSSSSS.", "........"],  # the base line with both corners up 1 px
    "grin": ["R......S", ".R....S.", "..SSSS.."],  # deeper closed smile, a curve
    "wavy": ["........", ".RSS..S.", "...SS..."],  # unsure: a small wave
    "flat": ["........", ".RSSSSS.", "........"],
    "o": ["..SddS..", "..SddS..", "...SS..."],  # small surprised o (row 33 adds its top)
    "laugh": [".RSSSSS.", "..dddd..", "...dd..."],  # open giggle
    "laugh2": ["..RSSS..", "...dd...", "........"],  # smaller giggle
}


def palette(s):
    c = s.color
    return {
        ".": c(30, 33, "#F0E6DD"), "light": c(21, 27, "#F3EAE4"), "lid": c(29, 25, "#E1D3CD"),
        "lash": c(20, 24, "#030304"), "white25": c(21, 25, "#D1D2D1"), "white26": c(20, 26, "#F5F8F8"),
        "S": c(30, 35, "#988174"), "R": c(28, 35, "#9E8679"), "d": c(23, 27, "#472D29"), "blush": c(20, 30, "#EECECA"),
    }


def face(s, k, lids="open", dx=0, brows=("", ""), mouth="", blush=0):
    """The base with brows, eyes, mouth and blush redrawn. Eye shapes are drawn for the left eye, mirrored right."""
    b = s.base
    f = b.copy()
    for mask, side in zip(brows, (0, 1)):  # mask[i] == "1": that brow pixel moves up to row 21, row 23 shows under it
        for i, ch in enumerate(mask):
            if ch == "1":
                x = 41 - i if side else 20 + i
                f.put(x, 21, b[x, 22], "brow", extra=side)
                f.put(x, 22, b[x, 23], "brow", extra=side)
    for o, w0, w1, ir, side in EYES:

        def eye(x, y, c):
            f.put(x, y, c, "eye", extra=side)

        def mirror(x):
            return 61 - x if side else x

        def clear():  # rows 24-27 to skin, the outer corner too
            for y in range(24, 28):
                for x in range(w0, w1 + 1):
                    eye(x, y, k["."])
                eye(o, y, k["."])

        if lids == "open" and dx:  # iris moved dx
            for x in range(ir, ir + 4):
                eye(x, 25, k["white25"])
                eye(x, 26, k["white26"])
            for x in range(w0, w1 + 1):
                eye(x, 27, k["."])
            at = ir + dx
            for r in range(3):
                for i in range(4):
                    eye(at + i, 25 + r, b[ir + i, 25 + r])
            for x in (at - 1, at + 4):  # lower-lid light beside the iris
                if w0 <= x <= w1:
                    eye(x, 27, k["light"])
        elif lids == "half":  # upper lid down 1 px: the lash line on row 25
            for x in range(w0, w1 + 1):
                eye(x, 25, b[x, 24])
                eye(x, 24, k["."])
        elif lids == "happy":  # closed happy arc "^"
            clear()
            for i, y in enumerate((26, 25, 24, 24, 24, 24, 25, 26)):
                eye(mirror(20 + i), y, k["lash"])
        elif lids == "squint":  # smiling eyes: the cheek pushes the lower lid up 1 px over the iris bottom
            for x in range(w0, w1 + 1):
                eye(x, 27, k["."])
            for i in range(1, 7):
                eye(mirror(20 + i), 27, k["lid"])
        elif lids == "squeeze":  # squeezed shut: ">" for the left eye, "<" for the right, in lash colour
            clear()
            for y, xs in ((24, (21, 22)), (25, (23, 24)), (26, (25, 26)), (27, (23, 24)), (28, (21, 22))):
                for x in xs:
                    eye(mirror(x), y, k["lash"])
    if mouth == "o":
        f.put(30, 33, k["S"], "mouth")
        f.put(31, 33, k["S"], "mouth")
    for r, row in enumerate(MOUTHS.get(mouth, [])):
        for i, ch in enumerate(row):
            f.put(27 + i, 34 + r, k[ch], "mouth")
    for x in (20, 21, 22, 39, 40, 41) if blush else ():
        f.put(x, 29, k["blush"], "overlay")
        if blush > 1:
            f.put(x, 30, BLUSH2, "overlay")
    return f


def tilt_down(x, y):
    return x <= (30 if y <= 28 else 27)


def compose_tilt(face, body, hx=0, hy=0, crown=None, by=0, tilt=False):
    """As _rig.compose (the body moved by ``by``, the head at (hx, hy), the crown at ``crown``, a stretch where the
    crown trails above the head), with the head layer tilted first when ``tilt``."""
    crown = (hx, hy) if crown is None else crown
    h = Frame(N, N)  # the head layer, tilted by pulling each pixel
    for y in range(N):
        for x in range(N):
            sx, sy = x + (tilt and y <= 8), y - (tilt and tilt_down(x, y))
            if 0 <= sy < N and sx < N and is_head(sx, sy) and face[sx, sy][3]:
                h.paste(face, (sx, sy, 1, 1), x - sx, y - sy)
    out = compose(Frame(N, N), body, by=by)  # the body alone

    def put(sy, dx, dy, ty=None):
        t = sy + dy if ty is None else ty
        for x in range(N):
            if h[x, sy][3] and 0 <= x + dx < N and 0 <= t < N:
                out.paste(h, (x, sy, 1, 1), dx, t - sy)

    for sy in range(9, N):
        put(sy, hx, hy)
    for sy in range(9):
        put(sy, *crown)
    for t in range(9 + crown[1], 9 + hy):
        put(8, crown[0], 0, ty=t)
    return out


# ---- effects (screen space) ----
CHECK = [(5, 0), (6, 0), (4, 1), (5, 1), (0, 2), (1, 2), (3, 2), (4, 2), (1, 3), (2, 3), (3, 3), (2, 4)]  # 7 x 5, 2 px strokes


def check(x, y, keep=lambda i, j: True):
    """A check mark at (x, y), top right of the head (clear of the hair by 2+ px); ``keep`` thins it as it dissolves."""
    return [(x + i, y + j, GREEN) for i, j in CHECK if keep(i, j)]


SPARK = [(x, y, GREEN) for x, y in ((49, 3), (48, 4), (49, 4), (50, 4), (49, 5))]


def pop(k, far):
    """Three white dots (the sprite's eye white) fly out from the check, near then far."""
    return [(x, y, k["white26"]) for x, y in ([(43, 2), (50, 9), (53, 7)] if far else [(44, 3), (49, 7), (53, 4)])]


def P(ms, hx=0, hy=0, by=0, tilt=False, crown=None, lids="open", dx=0, brows=("", ""), mouth="", blush=0, fx=()):
    """One pose: offsets (-1 = up), the tilt, a crown offset (default: the head's previous one), face edits, effects."""
    return dict(ms=ms, hx=hx, hy=hy, by=by, tilt=tilt, crown=crown, lids=lids, dx=dx, brows=brows, mouth=mouth,
                blush=blush, fx=fx)


def play(s, name, notes, poses):
    k, body = palette(s), body_layer(s)
    a = Action(name, loop=False, notes=notes)
    for p, lag in zip(poses, lagged([(p["hx"], p["hy"]) for p in poses], loop=False)):
        crown = p["crown"] or lag
        f = face(s, k, p["lids"], p["dx"], p["brows"], p["mouth"], p["blush"])
        o = compose_tilt(f, body, p["hx"], p["hy"], crown, p["by"], p["tilt"])
        for x, y, c in p["fx"]:
            o.put(x, y, c, "effect")
        a.hold(o, p["ms"], head=(p["hx"], p["hy"]), crown=crown, body=(0, p["by"]))
    return a
