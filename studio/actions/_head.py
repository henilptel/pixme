"""Face edits for the head-move actions (nod, look, sleep, wake): the iris moved, half or closed lids, a "z".
The lids (lid) are shared with the thinking face (_think.py)."""

EYES = [(19, 27, 20, 27, 22, 0), (34, 42, 34, 41, 36, 1)]  # box x0, x1, white span w0, w1, iris start, side


def face(s, iris=0, lids="open"):
    """The base with the irises moved by ``iris`` and the lids "open", "half" or "closed"; every edit tagged."""
    b = s.base
    skin = s.color(30, 33, "#F0E6DD")
    white25, white26 = s.color(21, 25, "#D1D2D1"), s.color(20, 26, "#F5F8F8")
    f = b.copy()
    for x0, x1, w0, w1, ir, side in EYES:

        def eye(x, y, c):
            f.put(x, y, c, "eye", extra=side)

        if iris:  # move the 4 x 3 iris block (rows 25-27); what it leaves becomes eye white or, on row 27, skin
            for y in range(25, 28):
                for x in range(ir, ir + 4):
                    eye(x, y, white25 if y == 25 else white26 if y == 26 else skin)
            for y in range(25, 28):
                for i in range(4):
                    eye(ir + i + iris, y, b[ir + i, y])
        lid(s, f, x0, x1, w0, w1, side, lids)
    return f


def lid(s, f, x0, x1, w0, w1, side, lids):
    """Lids "half" (upper lid down 1 px: the lash line to row 25) or "closed" (skin, the lash line curved down onto
    the lower lid, a shade above it) on the eye in box x0-x1 with white w0-w1; "open" leaves it."""
    skin, lid_shade = s.color(30, 33, "#F0E6DD"), s.color(29, 25, "#E1D3CD")
    lash, lash2 = s.color(20, 24, "#030304"), s.color(21, 24, "#0B0B0B")

    def eye(x, y, c):
        f.put(x, y, c, "eye", extra=side)

    if lids == "half":
        for x in range(w0, w1 + 1):
            eye(x, 25, s.base[x, 24])
            eye(x, 24, skin)
    elif lids == "closed":
        for y in range(24, 28):
            for x in range(x0, x1 + 1):
                eye(x, y, skin)
        m = (x0 + x1) // 2
        for x in range(m - 2, m + 3):
            eye(x, 27, lash)
            eye(x, 26, lid_shade)
        for x in (m - 3, m + 3, m - 4, m + 4):
            eye(x, 26, lash2)


Z = ["####", "...#", "..#.", ".#..", "####"]


def z(s, f, x, y, shade):
    """A 4 x 5 "z" at (x, y): shade 0 bright, 1 fading, 2 almost gone."""
    c = [s.color(20, 26, "#F5F8F8"), s.color(33, 56, "#C2C2C2"), s.color(11, 56, "#727272")][shade]
    f.stamp(x, y, Z, {"#": c}, part="effect")
