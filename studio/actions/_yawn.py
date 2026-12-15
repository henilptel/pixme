"""The yawn's face (tools/redraws/yawn.py): clean closed and squeezed eyes, a mouth that grows into a real yawn, a
tear. Shared by yawn and yawn-hand. Every edit is tagged: "eye" (extra = side), "mouth", the tear "overlay"."""

SKIN, CREASE, LID, LIP, TEAR = "#F0E6DD", "#D9C7BF", "#0B0B0B", "#988174", "#9CD3F0"
# A soft yawn, never a dark hole: a warm brown inside, a pink tongue at the bottom.
IN, DEEP, TONGUE = "#6E3B36", "#522C28", "#D99A93"
EYES = [(19, 27), (34, 42)]  # x ranges incl. the outline corner; x 28 is a hair strand, never touched
MOUTHS = {  # colour: pixels, drawn in order over the mouth row cleared to skin
    "small": [(LIP, [(29, 35), (32, 35)]), (IN, [(30, 35), (31, 35)])],  # lips part
    "mid": [(LIP, [(30, 34), (31, 34), (29, 35), (32, 35), (29, 36), (32, 36), (30, 37), (31, 37)]),  # a soft oval
            (DEEP, [(30, 35), (31, 35)]), (TONGUE, [(30, 36), (31, 36)])],
    # the yawn: 6 wide, 4 tall, wider than it is tall, with a flat top lip
    "big": [(LIP, [(29, 34), (30, 34), (31, 34), (32, 34), (28, 35), (33, 35), (28, 36), (33, 36),
                   (29, 37), (30, 37), (31, 37), (32, 37)]),
            (DEEP, [(29, 35), (30, 35), (31, 35), (32, 35)]), (IN, [(29, 36), (32, 36)]),
            (TONGUE, [(30, 36), (31, 36)])],
}
MOUTHS["big2"] = MOUTHS["mid"]


def face(s, eye, mouth, tear=False):
    """The base with the eyes "open", "half", "closed" or "squeeze", the mouth "line", "small", "mid", "big" or
    "big2" (the jaw easing: the mid oval), and a tear on the right eye's corner. (yawn.py drew on happy's
    pose 0, which is the base.)"""
    f = s.base.copy()
    if eye == "half":  # heavy upper lid: lash line drops a row, lid skin shaded above it
        for side, (a, b) in enumerate(EYES):
            for x in range(a + 1, b):
                f.put(x, 25, s.base[x, 24], "eye", extra=side)
                f.put(x, 24, CREASE, "eye", extra=side)
    elif eye in ("closed", "squeeze"):
        for side, (a, b) in enumerate(EYES):
            for y in range(24, 28):
                for x in range(a, b + 1):
                    f.put(x, y, SKIN, "eye", extra=side)
        for side, (a, b) in enumerate(EYES):
            lo, hi = a + 1, b - 1  # lid spans the old lash line
            if eye == "closed":  # relaxed: a soft downward curve
                pts = [(x, 26) for x in range(lo + 1, hi)] + [(lo, 25), (hi, 25)]
            else:  # squeezed: an upward arch, a crease under it
                pts = [(x, 25) for x in range(lo + 1, hi)] + [(lo, 26), (hi, 26)]
                for x in range(lo + 2, hi - 1):
                    f.put(x, 27, CREASE, "eye", extra=side)
            pts.append((a if side == 0 else b, 25))  # tiny lash flick at the outer corner
            for x, y in pts:
                f.put(x, y, LID, "eye", extra=side)
    if mouth != "line":
        for x in range(27, 35):
            f.put(x, 35, SKIN, "mouth")
        for c, pts in MOUTHS[mouth]:
            for x, y in pts:
                f.put(x, y, c, "mouth")
    if tear:
        f.put(42, 27, TEAR, "overlay")
        f.put(42, 28, TEAR, "overlay")
    return f
