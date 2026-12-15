from pixme.sdk import Frame, Outfit

# navy jacket, light to dark
HI, MID, SH, DEEP, LINE = "#4A5578", "#333B57", "#272D44", "#1E2336", "#10131D"
SHIRT, SHIRT_SH = "#F3F3EF", "#C9CDD6"
TIE, TIE_DK = "#A3263A", "#701827"
CX = 30.5


def build(s):
    head = {(x, y) for bx, by, bw, bh in s.hints["head"] for y in range(by, by + bh) for x in range(bx, bx + bw)}
    W, H = s.width, s.height

    # the jacket's own silhouette: shoulders sloping from the neck in an even curve, both sides alike (not the
    # hood's bulk, not the base's lopsided edge)
    body = s.torso()
    rows = {}
    for x, y in body:
        lo, hi = rows.get(y, (x, x))
        rows[y] = (min(lo, x), max(hi, x))

    nx, ny, nw, nh = s.hints["neck"]
    neck = {(x, y) for y in range(ny + 2, ny + 2 * nh - 1) for x in range(nx, nx + nw) if (x, y) not in head}

    def out(q):
        return q not in body and q not in neck and q not in head

    jacket = Frame(W, H)
    for x, y in body:
        hi = rows[y][1]
        if any(out((x + i, y + j)) for i, j in ((1, 0), (-1, 0), (0, -1)) if 0 <= y + j < H):
            jacket[x, y] = LINE
        elif out((x, y - 1)) and x < CX:
            jacket[x, y] = HI  # one row of light along the near shoulder (light from the top left)
        elif x >= hi - 3:
            jacket[x, y] = SH  # the far side in shade, in step with the outline
        else:
            jacket[x, y] = MID
    for y in range(52, H):  # where the sleeves meet the body: a seam down from each armpit, mirrored
        x = 12 + (y - 52) // 4
        for q in ((x, y), (61 - x, y)):
            if q in body and jacket[q] != LINE:
                jacket[q] = DEEP

    # the opening: shirt in a V from the neck down to the button; wide lapels either side, with a notch
    LAPEL = "#46507A"
    shirt = set()
    for y in range(45, H):
        half = 5.5 - (y - 45) * 0.5  # the V narrows to a point at about row 56
        for x in range(W):
            if (x, y) not in body:
                continue
            d = abs(x - CX)
            if d <= half:
                jacket[x, y] = SHIRT_SH if d > half - 1 else SHIRT
                shirt.add((x, y))
            elif d <= half + 1:
                jacket[x, y] = LINE  # the lapel's inner edge
            elif y < 55 and d <= half + 4 - (1 if y == 48 else 0):
                jacket[x, y] = LAPEL if d <= half + 3 - (1 if y == 48 else 0) else LINE  # the lapel, its outer edge
    # the neck: the base's own pixels, so it meets the jaw cleanly; the collar points over it
    for x, y in neck:
        jacket[x, y] = s.base[x, y]
    for x, y in [(25, 44), (36, 44), (26, 44), (35, 44), (25, 45), (36, 45), (26, 45), (35, 45), (27, 46), (34, 46)]:
        jacket[x, y] = SHIRT
    for x, y in [(24, 45), (37, 45), (25, 46), (36, 46), (26, 47), (35, 47)]:
        jacket[x, y] = SHIRT_SH
    # the jacket's collar: it stands up round the back of the neck, outside the shirt's collar, and folds down into
    # the lapels with a notch. Drawn for the left side, mirrored for the right.
    COLLAR = [
        (24, 42, LINE),
        (23, 43, LINE),
        (24, 43, LAPEL),
        (22, 44, LINE),
        (23, 44, LAPEL),
        (24, 44, LAPEL),
        (21, 45, LINE),
        (22, 45, LAPEL),
        (23, 45, LAPEL),
        (24, 45, LINE),
        (21, 46, LINE),
        (22, 46, LAPEL),
        (23, 46, LINE),
        (22, 47, LINE),  # the notch where the collar meets the lapel
    ]
    for x, y, c in COLLAR:
        jacket[x, y] = c
        jacket[61 - x, y] = c
    # the tie: a wide knot under the collar, a narrow neck, then the blade widening down into the jacket, lit on
    # the left, shaded on the right; the jacket's V closes over it
    TIE_HI = "#C8384E"
    tie = [
        "  ..  ",  # row 45: the knot's top, tucked under the collar points
        " .HM. ",
        " .HM. ",
        "  .M  ",  # the knot narrows into the blade
        "  HM  ",
        " .HMd ",
        " .HMd ",
        " .HMd ",
        " .HMd ",
        " .HMd ",
        "  Md  ",  # the tip, filling the V's point
    ]
    for j, row in enumerate(tie):
        for i, ch in enumerate(row):
            if ch != " ":
                x, y = 28 + i, 45 + j
                if (x, y) in shirt:  # only where the shirt shows: the jacket covers the rest
                    jacket[x, y] = {".": TIE_DK, "H": TIE_HI, "M": TIE, "d": TIE_DK}[ch]
    jacket[30, 57] = jacket[31, 57] = LINE  # where the jacket closes
    jacket[30, 59] = jacket[31, 59] = LINE

    return Outfit(
        "suit",
        notes="A navy suit jacket with lapels, a white shirt and a red tie.",
        garment=jacket,
        sleeves=[HI, MID, SH, LINE],
    )
