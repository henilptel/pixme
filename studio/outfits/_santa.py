"""Drawing the Santa outfit's pieces on pixme Frames: the hat (red crown that flops to the right, a puffy fur band,
a pompom on the tip) and fluffy fur made of round tufts (the coat's collar and front strip)."""

from pixme.sdk import rgba

RED_HI, RED, RED_SH = rgba("#E8604A"), rgba("#D9452B"), rgba("#A8301E")
WHITE, FUR_SH, FUR_DEEP = rgba("#F5F8F8"), rgba("#C9CCE6"), rgba("#9A9DC6")  # fur shades lavender, as pixel Santas do
LINE = rgba("#28251F")


def _inside(f, q):
    return 0 <= q[0] < f.width and 0 <= q[1] < f.height


def outline(f, mask, colour=LINE):
    for x, y in mask:
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q not in mask and _inside(f, q):
                f[q] = colour


def disc(cx, cy, r):
    return {
        (x, y)
        for y in range(int(cy - r) - 1, int(cy + r) + 2)
        for x in range(int(cx - r) - 1, int(cx + r) + 2)
        if (x - cx) ** 2 + (y - cy) ** 2 <= r * r
    }


def _red(f, part):
    """A part of the hat in red, outlined, lit on its top left edge and shaded on its bottom right."""
    outline(f, part)
    for x, y in part:
        edge_l = (x - 1, y) not in part or (x, y - 1) not in part
        edge_r = (x + 1, y) not in part or (x, y + 1) not in part
        f[x, y] = RED_HI if edge_l and not edge_r else RED_SH if edge_r and not edge_l else RED


def santa_hat(f, sway=0):
    """The hat on frame f (in place), at rest on the head; sway swings the tip and pompom sideways (px)."""
    n = f.height
    crown = set()
    for y in range(1, 11):  # a dome over the hair, leaning right
        t = (10 - y) / 10
        crown |= {(x, y) for x in range(round(13 + 10 * t), round(47 - 2 * t) + 1)}
    tipx, tipy = 52 + sway, 9  # the tip flops down beside the crown
    tip = set()
    for k in range(13):
        s = k / 12
        tip |= disc(44 + (tipx - 44) * s, 2 + (tipy - 2) * s**1.6, 2.6 - 1.4 * s)
    hat = {(x, y) for x, y in crown | tip if 0 <= y < n}
    _red(f, hat)
    for q in ((41, 2), (42, 3), (43, 3), (44, 4), (45, 4), (45, 5), (46, 5), (33, 6), (34, 6), (35, 7), (36, 7)):
        if q in hat:  # a fold shadow where the tip bends, and a crease across the crown
            f[q] = RED_SH
    band = set()  # a puffy fur roll that follows the head, scalloped underneath
    for x in range(11, 50):
        top = 10 + round(((x - 30) / 19) ** 2 * 1.5)
        bottom = top + 4 - (1 if x in (11, 49) else 0) + (1 if (x - 1) % 4 in (1, 2) else 0)
        band |= {(x, y) for y in range(top, bottom)}
    outline(f, band)
    for x, y in band:
        if (x, y + 1) not in band:
            f[x, y] = FUR_DEEP
        elif (x, y + 2) not in band or x >= 46:
            f[x, y] = FUR_SH
        elif (x, y - 1) not in band or (x * 7 + y * 3) % 11:
            f[x, y] = WHITE
        else:
            f[x, y] = FUR_SH
    pom = disc(tipx + 1.5, tipy + 3, 2.8)
    outline(f, pom)
    for x, y in pom:
        d = (x - tipx - 1.5) + (y - tipy - 3)
        f[x, y] = FUR_DEEP if d > 2.5 else FUR_SH if d > 0.5 else WHITE
    return f


def fluff(f, blobs):
    """Overlapping round tufts as one fluffy white mass: outlined round the whole mass (only a lavender crease against
    fur already there), each tuft lit top left and shaded lavender bottom right. Later tufts sit in front."""
    tufts = [disc(cx, cy, r) for cx, cy, r in blobs]
    mass = {q for t in tufts for q in t if 0 <= q[1] < f.height}
    fur = {WHITE, FUR_SH, FUR_DEEP}
    for x, y in mass:
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q not in mass and _inside(f, q):
                f[q] = FUR_DEEP if f[q] in fur else LINE
    for (cx, cy, r), t in zip(blobs, tufts, strict=True):
        for x, y in t:
            if not 0 <= y < f.height:
                continue
            d = ((x - cx) + (y - cy)) / r
            rim = (x + 1, y) not in t or (x, y + 1) not in t
            f[x, y] = FUR_DEEP if rim and d > 0.3 else FUR_SH if d > 0.55 else WHITE
    return mass
