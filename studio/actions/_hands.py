"""The hand actions (coffee, facepalm; port of tools/anim-hands.swift): face edits, then the rig's head and body
(_rig.compose), then an arm and a hand in front, then effects.

One hand style: the character's right hand (the picture's left), a 1 px outline in the jaw's outline colour, skin and
shade from the face, a grey hoodie sleeve with a ribbed cuff that runs down out of frame. Hand poses are drawn by
hand (templates below); a tilt shears a pose about the wrist, 1 px per step. Every colour is the base's, except one
accent (coffee: the mug).
"""

import math

from _rig import N, body_layer, compose, lagged

from pixme.sdk import Action, rgba


def rnd(v):
    """Swift's .rounded(): halves away from zero (Python's round() goes to even)."""
    return int(math.copysign(math.floor(abs(v) + 0.5), v))


# template characters -> base colour
HEX = {
    "#": "101B1C", "%": "101B1C", "k": "F9F4EE", "h": "F9F4EE", "m": "F3EAE4", "s": "F0E6DD",  # outline, skin, light
    "r": "E1D3CD", "o": "DFCEC7", "q": "D9C7BF", "Q": "C7AB9D",  # face shades (nose, jaw)
    "6": "727272", "Y": "6C6C6C", "V": "666162", "X": "5B595A", "0": "4F4F4F", "Z": "4A4748", "D": "28251F",  # greys
    "w": "F5F8F8", "z": "D1D2D1", "c": "352218", "S": "988174", "d": "472D29", "b": "EECECA",  # whites, coffee, mouth, blush
    "1": "D6D6D6", "2": "C2C2C2", "3": "BBBBBB",  # steam: light greys (eye white, zip)
}
MUG = "#D9603B"  # coffee's one accent
PROP = set("%zchA")  # template characters of the mug: its outline, rim, coffee, highlight and body
ROLE = {"6": 0, "Y": 1, "V": 1, "X": 2, "Z": 3}  # sleeve shade role: 0 light, 1 mid, 2 dark, 3 outline / cuff edge


def palette(s):
    """Template character -> colour, each checked to be in the base (fails loudly if the base changes)."""
    have = s.base.colors()
    ink = {}
    for ch, h in HEX.items():
        ink[ch] = rgba("#" + h)
        if ink[ch] not in have:
            raise ValueError(f"colour #{h} is not in the base sprite")
    ink["A"] = rgba(MUG)
    return ink


# ---- face edits (the expression vocabulary of anim-face.swift, redrawn here) ----
# Eyes: 9 columns from the outer corner (i = 0) to the inner corner (i = 8), rows 23-27; left eye x = 19 + i, right
# eye x = 42 - i. '.' keep  's' skin  'L' that column's lash pixel
EYES = {
    "open": [],
    "half": [".........", "sssssssss", ".LLLLLLLL"],  # lid down 1 row
    "closed": [".........", "sssssssss", ".ssssssss", ".LLLLLLLL", "sssssssss"],  # line on row 26
    "happy": [".........", "ssLLLLLss", "sLsssssLs", "LsssssssL", "sssssssss"],  # arcs
}
# Mouth: rows 33-36, x 27-34. '.' keep  's' skin  'S' lip  'd' inside
MOUTHS = {
    "flat": [],
    "press": ["........", "........", ".sSSSSs."],  # 2 px narrower: deadpan / anticipation
    "smile": ["........", ".S....S.", ".sSSSSs."],  # corners up 1
    "ahh": ["........", ".S....S.", ".sSddSs.", "...SS..."],  # small open, content
}


def face(s, ink, eyes="open", mouth="flat", blush=False, up=0):
    """The base with the eyes, mouth and blush redrawn; ``up``: eyes rolled up, irises moved ``up`` px sideways."""
    b = s.base
    f = b.copy()
    for r, row in enumerate(EYES[eyes]):
        for i, ch in enumerate(row):
            for x in (19 + i, 42 - i):
                side = int(x > 30)
                if ch == "s":
                    f.put(x, 23 + r, ink["s"], "eye", extra=side)
                elif ch == "L":
                    f.put(x, 23 + r, b[max(x, 20) if x < 31 else min(x, 41), 24], "eye", extra=side)
    if up:  # the iris moves up 1 row (its top hides under the lash line), white shows below it (open eyes only)
        for side, ex in enumerate((20, 34)):
            for rel in range(2, 6):
                f.put(ex + rel, 25, ink["z"], "eye", extra=side)
                f.put(ex + rel, 26, ink["w"], "eye", extra=side)
            for rel in range(1, 7):
                f.put(ex + rel, 27, ink["w"], "eye", extra=side)
            for j in range(4):
                f.put(ex + 2 + up + j, 25, b[ex + 2 + j, 26], "eye", extra=side)
                f.put(ex + 2 + up + j, 26, b[ex + 2 + j, 27], "eye", extra=side)
    for r, row in enumerate(MOUTHS[mouth]):
        for i, ch in enumerate(row):
            if ch != ".":
                f.put(27 + i, 33 + r, ink[ch], "mouth")
    if blush:
        for x in (20, 21, 22, 39, 40, 41):
            f.put(x, 29, ink["b"], "overlay")
    return f


# ---- hand poses: drawn with their outline; (ax, ay) = the wrist's bottom-centre pixel, 2 rows above the cuff top ----
MUGHAND = (  # fingers wrapped round the mug's front, thumb up its side; '%' is the mug's outline, 'A' the mug
    [
        ".....%%%%%%%....",
        "...##zcccccz%...",
        "..#m#hAAAAAA%%%.",
        ".#ms#hAAAAAA%AA%",
        "#mss####AAAA%.A%",
        "#msssskm#AAA%.A%",
        "#sssQQQQ##AA%AA%",
        "#mssssskm#AA%%%.",
        "#ssoQQQ##AAA%...",
        "#msssskm#AAA%...",
        "#ssoo###%%%%....",
        ".#sooq#.........",
        ".#soqq#.........",
        ".#sooq#.........",
    ],
    3,
    13,
)
PALM_ON = (  # facepalm: back of the hand pressed on the face, thumb hidden behind it
    [
        ".....#.....",
        "...##m##...",
        "..#m#s#m#..",
        "..#sQsQs##.",
        "..#sQsQs#m#",
        "..#sQsQsQs#",
        "..#sQsQsQo#",
        "..#kskskmo#",
        "..#msssooq#",
        "..#mssssoq#",
        "..#msssooq#",
        "..#mssooq#.",
        "...#sooq#..",
        "...#sooq#..",
    ],
    5,
    13,
)


def draw_arm(o, ink, cx, cy, elbow):
    """A sleeve from the cuff (top row cy, centre cx) down to the elbow below the frame, outlined."""
    mask = {}
    for y in range(max(0, cy), N):
        t = (y - cy) / (elbow[1] - cy)
        c = rnd(cx + (elbow[0] - cx) * t)
        cuff, hw = y - cy < 3, 3 if y - cy < 3 else 4  # snug ribbed cuff, the sleeve puffs out below it
        lo, hi = c - hw, c + hw
        for x in range(max(0, lo), min(N, hi + 1)):
            if cuff:  # ribs
                k = "Z" if y - cy == 2 else "6" if x == lo else "X" if x == hi else "V" if (x - lo) % 2 else "Y"
            elif y - cy == 3:  # fold under the cuff
                k = "Y" if x == lo else "X" if x >= hi - 1 else "V"
            else:  # sleeve: lit left
                k = "6" if x == lo else "X" if x == hi else "V" if x == hi - 1 else "Y"
            mask[x, y] = k
    for y in range(N):
        for x in range(N):
            if (x, y) not in mask and any((x + u, y + v) in mask for u, v in ((0, 1), (0, -1), (1, 0), (-1, 0))):
                o.put(x, y, ink["D"], "sleeve", extra=3)
    for (x, y), k in mask.items():
        o.put(x, y, ink[k], "sleeve", extra=ROLE[k])


def draw_hand(o, ink, hand, x, y, tilt=0.0):
    """``hand`` with its wrist at (x, y), tilted about the wrist: a row j moves sideways by round((ay - j) * tilt)."""
    rows, ax, ay = hand
    for j, row in enumerate(rows):
        dx = rnd((ay - j) * tilt)
        for i, ch in enumerate(row):
            u, v = x - ax + i + dx, y - ay + j
            if ch != "." and 0 <= u < N and 0 <= v < N:
                o.put(u, v, ink[ch], "prop" if ch in PROP else "hand")


def F(ms, eyes="open", mouth="flat", blush=False, up=0, hy=0, arm=None, fx=()):
    """One frame. ``arm``: (hand, tilt, cuff x, cuff top y, elbow); ``fx``: [(x, y, template character)]."""
    return dict(ms=ms, eyes=eyes, mouth=mouth, blush=blush, up=up, hy=hy, arm=arm, fx=fx)


def play(s, name, notes, frames):
    """The action: each frame's face on the rig (the crown a frame late), its arm and hand in front, then effects."""
    ink, body = palette(s), body_layer(s)
    a = Action(name, loop=False, notes=notes)
    for p, hair in zip(frames, lagged([(0, p["hy"]) for p in frames], loop=False)):
        o = compose(face(s, ink, p["eyes"], p["mouth"], p["blush"], p["up"]), body, 0, p["hy"], hair)
        if p["arm"]:
            hand, tilt, cx, cy, elbow = p["arm"]
            draw_arm(o, ink, cx, cy, elbow)
            draw_hand(o, ink, hand, cx, cy - 2, tilt)
        for x, y, ch in p["fx"]:
            o.put(x, y, ink[ch], "effect")
        a.hold(o, p["ms"], head=(0, p["hy"]), crown=hair)
    return a
