"""Face edits and the breath for the still-head actions (idle, happy, sad), from tools/anim-face.swift; the working
loops (_work.py) share the lids and mouths. Every edit is drawn on the base pixels it replaces and tagged."""

# ---- eyes: 9 columns from the outer corner (i = 0) to the inner corner (i = 8), rows 23-27.
# Left eye x = 19 + i, right eye x = 42 - i (mirrored shape, each eye keeps its own iris pixels).
# '.' keep   's' skin   'L' this column's lash pixel (row 24; the outer corner borrows its neighbour)
EYES = {
    "half": [".........", "sssssssss", ".LLLLLLLL", ".........", "........."],  # lid down 1 row: iris looks down
    "closed": [".........", "sssssssss", ".ssssssss", ".LLLLLLLL", "sssssssss"],  # line on row 26, outer end up
    "happy": [".........", "ssLLLLLss", "sLsssssLs", "LsssssssL", "sssssssss"],  # arc
    "sad": [".........", "sssssssss", ".LLLLLLLL", ".L.......", "........."],  # heavy lid, outer end droops
}

# ---- mouth: rows 33-36, x 27-34.  '.' keep  's' skin  'S' lip
MOUTHS = {
    "press": ["........", "........", ".sSSSSs.", "........"],  # anticipation: lips pressed, 2 px narrower
    "smile": ["........", ".S....S.", ".sSSSSs.", "........"],  # corners up 1
    "grin": ["........", "S......S", ".SSSSSS.", "..SSSS.."],  # overshoot: wider, fuller
    "frown": ["........", "........", ".sSSSSs.", ".S....S."],  # corners down 1
}


def draw_eyes(s, f, state):
    """Both eyes in ``state`` (a key of EYES; anything else keeps them open)."""
    skin = s.color(25, 29, "#F0E6DD")
    for r, row in enumerate(EYES.get(state, [])):
        for i, ch in enumerate(row):
            for x, side in ((19 + i, 0), (42 - i, 1)):
                if ch == "s":
                    f.put(x, 23 + r, skin, "eye", extra=side)
                elif ch == "L":  # corners borrow the nearest lash pixel
                    f.put(x, 23 + r, s.base[max(x, 20) if x < 31 else min(x, 41), 24], "eye", extra=side)


def draw_mouth(s, f, state):
    """The mouth in ``state`` (a key of MOUTHS; anything else keeps it flat)."""
    c = {"s": s.color(25, 29, "#F0E6DD"), "S": s.color(30, 35, "#988174")}
    f.stamp(27, 33, MOUTHS.get(state, []), c, part="mouth")


def draw_brows(s, f, state):
    """Row 22, left x 20-27, right x 33-40. "sad": the inner 2 pixels of each brow up 1 row."""
    if state == "sad":
        for x in (26, 27, 33, 34):
            side = int(x > 30)
            f.put(x, 21, s.base[x, 22], "brow", extra=side)
            f.put(x, 22, s.color(25, 29), "brow", extra=side)


def draw_blush(s, f):
    """Stronger blush: a row above the base's (row 30, x 20-22 and 39-41) and a deeper core (the one accent)."""
    for x in (20, 21, 22, 39, 40, 41):
        f.put(x, 29, s.color(21, 30, "#EECECA"), "overlay")
        f.put(x, 30, "#E5B6B0", "overlay")


def breathe(f):
    """The body (rows 40-57) rises 1 px. The head stays; the neck shortens by 1 row, like shoulders lifting.
    Row 57 repeats (rows 57-60 of the hoodie are identical). Body pixels go into row 39 only where the head is empty."""
    old = f.copy()
    for x in range(f.width):
        if old[x, 39][3] == 0:
            f.paste(old, (x, 40, 1, 1), 0, -1)
    f.paste(old, (0, 41, f.width, 17), 0, -1)


def face(s, eye="", mouth="", brow="", strong_blush=False, up=False):
    """The base with these edits; ``up``: mid-breath."""
    f = s.base.copy()
    draw_brows(s, f, brow)
    draw_eyes(s, f, eye)
    draw_mouth(s, f, mouth)
    if strong_blush:
        draw_blush(s, f)
    if up:
        breathe(f)
    return f
