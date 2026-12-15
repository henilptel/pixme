"""The mood actions (fidget, music, tired; port of tools/anim-mood.swift): face edits, the rig's head and body
(_rig.compose), then headphones (worn on the head) and rising notes (effects).

With headphones on, the band holds the hair down: the crown moves with the head, no follow-through.
"""

import math

from _rig import body_layer, compose, lagged

from pixme.sdk import Action

# Each eye: lash line row 24 (w0..w1), whites + iris rows 25-26, iris bottom on the lower lid (row 27), outer lash
# tail at rows 25-26 (x 19 left, x 42 right). x 28 (rows 19-26) is a hair strand: never touched.
EYES = [(20, 27, 22, 19, 0), (34, 41, 36, 42, 1)]  # w0, w1, iris start, tail, side

# Mouth: rows 33-38, x 26-35. '.' keep, 's' skin, 'S' lip, 'R' lit lip, 'l' inside
MOUTHS = {
    "": [],
    "smile": ["..........", "..S....S..", "..sSSSSs.."],  # corners up 1
    "press": ["..........", "..........", "..sSSSSs.."],  # lips pressed, narrower
    "slack": ["..........", "..........", "..RSllSS.."],  # lips parted
    "puff": ["..........", "..........", ".RSSSssss."],  # pushed left
}


def palette(s):
    c = s.color
    return {
        "skin": c(30, 33, "#F0E6DD"), "lid": c(29, 24, "#E1D3CD"), "shade1": c(16, 26, "#DFCEC7"),
        "shade2": c(16, 27, "#D9C7BF"), "shadow": c(29, 32, "#C7AB9D"), "lash": c(20, 24, "#030304"),
        "lash2": c(21, 24, "#0B0B0B"), "white25": c(21, 25, "#D1D2D1"), "white26": c(20, 26, "#F5F8F8"),
        "S": c(30, 35, "#988174"), "R": c(28, 35, "#9E8679"), "l": c(19, 36, "#472D29"), "blush": c(21, 30, "#EECECA"),
        "D": c(19, 40, "#28251F"), "1": c(21, 42, "#32332B"), "2": c(20, 44, "#373C3B"), "0": c(20, 42, "#4F4F4F"),
        "light": c(21, 41, "#6C6C6C"), "6": c(12, 55, "#727272"), "spec": c(29, 57, "#BBBBBB"),
        "fade": [c(20, 26, "#F5F8F8"), c(33, 56, "#C2C2C2"), c(12, 55, "#727272")],  # bright, fading, almost gone
    }


def face(s, k, lids="open", iris=0, mouth="", puff=None, under=False):
    """The base with the eyes, mouth and cheek redrawn; ``puff``: the right cheek puffed, its blush this colour."""
    b = s.base
    f = b.copy()
    for w0, w1, ir, tail, side in EYES:
        lo, hi = min(tail, w0), max(tail, w1)

        def eye(x, y, c):
            f.put(x, y, c, "eye", extra=side)

        if iris:  # move the 4 x 3 iris block; vacated cells become eye white or, on row 27, skin
            for y in range(25, 28):
                for x in range(ir, ir + 4):
                    eye(x, y, k["white25"] if y == 25 else k["white26"] if y == 26 else k["skin"])
            for y in range(25, 28):
                for i in range(4):
                    eye(ir + i + iris, y, b[ir + i, y])
        if lids in ("half", "heavy"):  # upper lid down 1 row: hides the iris top and its catch-light
            for x in range(w0, w1 + 1):
                eye(x, 25, b[x, 24])
                eye(x, 24, k["skin"])
            if lids == "heavy":  # tired: the heavy lid itself shaded above the lash
                for x in range(w0 + 1, w1):
                    eye(x, 24, k["lid"])
        elif lids == "slit":  # nearly shut: lash on row 26 over a sliver of iris, shaded lid above
            for x in range(lo, hi + 1):
                eye(x, 24, k["skin"])
                eye(x, 25, k["skin"])
            for x in range(w0 + 1, w1):
                eye(x, 25, k["lid"])
            for x in range(w0, w1 + 1):
                eye(x, 26, b[x, 24])
        elif lids == "closed":  # relaxed shut: lash curves down onto the lower lid, lid shade above
            for y in range(24, 28):
                for x in range(lo, hi + 1):
                    eye(x, y, k["skin"])
            m = (lo + hi) // 2
            for x in range(m - 2, m + 3):
                eye(x, 27, k["lash"])
                eye(x, 26, k["lid"])
            for x in (m - 3, m + 3, m - 4, m + 4):
                eye(x, 26, k["lash2"])
    for r, row in enumerate(MOUTHS[mouth]):
        for i, ch in enumerate(row):
            if ch != ".":
                f.put(26 + i, 33 + r, k["skin"] if ch == "s" else k[ch], "mouth")
    if puff:  # the jaw outline bulges out (1 px, 2 px at the mouth line), shade on the lower round, the blush deepens
        for y, x0, x1 in ((32, 42, 43), (33, 42, 43), (34, 41, 43), (35, 41, 42), (36, 40, 41), (37, 39, 40)):
            for x in range(x0, x1):
                f.put(x, y, k["skin"], "skin")
            f.paste(b, (x0, y, 1, 1), x1 - x0, 0)  # the outline pixel, moved out
        for x, y in ((42, 34), (41, 35), (40, 36)):  # the round turns away from the light
            f.put(x, y, k["shade1"], "skin")
        for x in (39, 40, 41):
            f.put(x, 31, puff, "overlay")
        f.put(40, 32, k["blush"], "overlay")
        f.put(41, 32, k["blush"], "overlay")
    if under:  # tired shading under each eye: a soft arc, darkest under the iris
        for w0, _, _, _, _ in EYES:
            for i, c in enumerate(("shade1", "shade2", "shadow", "shadow", "shade2", "shade1")):
                f.put(w0 + 1 + i, 28, k[c], "overlay")
    return f


# ---- headphones: a 2 px band over the hair, cups over the ears ----
def _band():
    """An ellipse through the cup tops (x 16.5 / 44.5) and the crown (y 3.5); outer edge lit grey, inner edge dark,
    a specular fleck on the upper left (light from the top left). [(x, y, colour key)]."""
    cx, cy, a, b = 30.5, 23.5, 14.0, 20.0
    pts = [(cx - a * math.cos(i * math.pi / 720), cy - b * math.sin(i * math.pi / 720)) for i in range(721)]
    out = []
    for y in range(23):
        for x in range(10, 52):
            d = math.sqrt(min((px - x) * (px - x) + (py - y) * (py - y) for px, py in pts))
            if d >= 0.95:
                continue
            r = ((x - cx) / a) * ((x - cx) / a) + ((y - cy) / b) * ((y - cy) / b)
            ang = math.atan2(cy - y, x - cx) * 180 / math.pi  # 90 = top, 180 = left
            out.append((x, y, "1" if r < 1 else "spec" if 112 < ang < 142 else "6" if ang > 60 else "light"))
    return out


BAND = _band()
CUPS = [  # 5 x 9 at rows 23-31: pad toward the face, accent stripe 'a'
    (14, [".DDD.", "D660D", "D6a01", "D6a01", "D0a01", "D0001", "D0021", "D222D", ".DDD."]),
    (43, [".DDD.", "D660D", "16a0D", "10a0D", "10a2D", "1002D", "1022D", "D222D", ".DDD."]),
]


def phones(o, k, hx, hy, accent):
    for x, y, c in BAND:
        o.put(x + hx, y + hy, k[c], "worn")
    for x0, cup in CUPS:
        for r, row in enumerate(cup):
            for i, ch in enumerate(row):
                if ch != ".":
                    o.put(x0 + i + hx, 23 + r + hy, accent if ch == "a" else k[ch], "worn")


NOTE = [".##", ".#.", ".#.", "##.", "##."]  # eighth note, 3 x 5: flag, stem, head


def P(ms, hx=0, hy=0, by=0, lids="open", iris=0, mouth="", puff=False, under=False, phones=False, notes=()):
    """One pose: head and body offsets (-1 = up), face edits, headphones, notes [(x, y, fade step)]."""
    return dict(ms=ms, hx=hx, hy=hy, by=by, lids=lids, iris=iris, mouth=mouth, puff=puff, under=under, phones=phones,
                notes=notes)


def play(s, name, loop, notes, poses, accent=None):
    """The action: each pose's face on the rig, the crown a frame late (held by the band under headphones)."""
    k, body = palette(s), body_layer(s)
    a = Action(name, loop=loop, notes=notes)
    for p, hair in zip(poses, lagged([(p["hx"], p["hy"]) for p in poses], loop)):
        hair = (p["hx"], p["hy"]) if p["phones"] else hair
        f = face(s, k, p["lids"], p["iris"], p["mouth"], accent if p["puff"] else None, p["under"])
        o = compose(f, body, p["hx"], p["hy"], hair, p["by"])
        if p["phones"]:
            phones(o, k, p["hx"], p["hy"], accent)
        for x, y, fade in p["notes"]:
            o.stamp(x, y, NOTE, {"#": k["fade"][fade]}, part="effect")
        a.hold(o, p["ms"], head=(p["hx"], p["hy"]), crown=hair, body=(0, p["by"]))
    return a
