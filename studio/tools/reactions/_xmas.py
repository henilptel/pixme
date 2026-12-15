"""Christmas props for the festive animations: a Santa hat that sits on the hair (the red crown flops to the right and
ends in a white pompom beside the head, a fluffy white band across the forehead above the bangs), and the colours.
Drawn as pixel masks so every edge is outlined and shaded with the light from the top left, as the sprite is."""

from _px import LINE, WHITE, N, rgb

RED_HI, RED, RED_SH = rgb(0xE8604A), rgb(0xD9452B), rgb(0xA8301E)
FUR_SH, FUR_DEEP = rgb(0xC9CCE6), rgb(0x9A9DC6)  # fur and beard shade lavender, as pixel-art Santas do
GOLD, GOLD_SH = rgb(0xF2C94C), rgb(0xC9962B)
GREEN, GREEN_SH = rgb(0x3FA34D), rgb(0x2A7436)
BLUE = rgb(0x5DA9E9)


def _outline(p, mask, colour=LINE):
    for x, y in mask:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in mask and 0 <= q[0] < N and 0 <= q[1] < N:
                p[q] = colour


def _disc(cx, cy, r):
    return {
        (x, y)
        for y in range(int(cy - r) - 1, int(cy + r) + 2)
        for x in range(int(cx - r) - 1, int(cx + r) + 2)
        if (x - cx) ** 2 + (y - cy) ** 2 <= r * r
    }


def _red(p, part):
    """Fill a part of the hat in red, outlined, lit on its top left edge and shaded on its bottom right."""
    _outline(p, part)
    for x, y in part:
        edge_l = (x - 1, y) not in part or (x, y - 1) not in part
        edge_r = (x + 1, y) not in part or (x, y + 1) not in part
        p[x, y] = RED_HI if edge_l and not edge_r else RED_SH if edge_r and not edge_l else RED


def santa_hat(img, sway=0, dy=0, drop=9):
    """The hat on img (in place). sway swings the tip and pompom sideways (px); dy moves the whole hat (a bounce);
    drop is the row the tip hangs down to: 9 = a short flop beside the crown, about 19 = a long tip hanging down over
    the band to beside the ear (it is drawn in front of the band)."""
    p = img.load()
    # crown: a dome over the hair, rows 0-10, x 13-47, leaning right
    crown = set()
    for y in range(1, 11):
        t = (10 - y) / 10  # 0 at the band, 1 at the top
        x0 = round(13 + 10 * t)  # the left side curves in a lot (it leans right)
        x1 = round(47 - 2 * t)  # the right side stays wide: it flops over that way
        crown |= {(x, y) for x in range(x0, x1 + 1)}
    # the tip: from the crown's top right, flopping down beside the head
    tipx, tipy = 52 + sway, drop
    tip = set()
    for k in range(13):
        s = k / 12
        cx, cy = 44 + (tipx - 44) * s, 2 + (tipy - 2) * s**1.6
        tip |= _disc(cx, cy, 2.6 - 1.4 * s)
    long = drop > 12
    hat = {(x, y + dy) for x, y in (crown if long else crown | tip) if 0 <= y + dy < N}
    _red(p, hat)
    # a fold shadow where the tip bends over, and a soft crease across the crown
    for x, y in ((41, 2), (42, 3), (43, 3), (44, 4), (45, 4), (45, 5), (46, 5), (33, 6), (34, 6), (35, 7), (36, 7)):
        if (x, y + dy) in hat:
            p[x, y + dy] = RED_SH
    # the fur band: a puffy roll that follows the head (its ends sit a little lower), rows about 9-14
    band = set()
    for x in range(11, 50):
        top = 10 + round(((x - 30) / 19) ** 2 * 1.5)
        bottom = top + 4 - (1 if x in (11, 49) else 0) + (1 if (x - 1) % 4 in (1, 2) else 0)  # scallops underneath
        band |= {(x, y + dy) for y in range(top - (1 if x in (11, 49) else 0) + (1 if x in (11, 49) else 0), bottom)}
    _outline(p, band)
    for x, y in band:
        below = (x, y + 1) not in band
        above = (x, y - 1) not in band
        if below:
            p[x, y] = FUR_DEEP
        elif (x, y + 2) not in band or x >= 46:
            p[x, y] = FUR_SH
        elif above or (x * 7 + y * 3) % 11:
            p[x, y] = WHITE
        else:
            p[x, y] = FUR_SH  # a few clumps
    if long:  # the long tip hangs in front of the band
        _red(p, {(x, y + dy) for x, y in tip if 0 <= y + dy < N})
    # the pompom at the tip's end
    pom = {(x, y + dy) for x, y in _disc(tipx + 1.5, tipy + 3, 2.8)}
    _outline(p, pom)
    for x, y in pom:
        d = (x - tipx - 1.5) + (y - dy - tipy - 3)
        p[x, y] = FUR_DEEP if d > 2.5 else FUR_SH if d > 0.5 else WHITE
    return img


def _ellipse(cx, cy, rx, ry):
    return {
        (x, y)
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2)
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2)
        if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1
    }


def _fluff(p, blobs, dy):
    """Draw overlapping round tufts as one fluffy white mass: the outline goes round the whole mass, and each tuft is
    lit on its top left and shaded lavender on its bottom right, so the tufts read as curls. Later tufts sit in front."""
    tufts = [{(x, y + dy) for x, y in _disc(cx, cy, r)} for cx, cy, r in blobs]
    mass = {q for t in tufts for q in t if 0 <= q[1] < N}
    fur = {WHITE, FUR_SH, FUR_DEEP}
    for x, y in mass:  # the outline: dark against skin and coat, only a lavender crease against fur already there
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q not in mass and 0 <= q[0] < N and 0 <= q[1] < N:
                p[q] = FUR_DEEP if p[q] in fur else LINE
    for (cx, cy, r), t in zip(blobs, tufts, strict=True):
        for x, y in t:
            if not 0 <= y < N:
                continue
            d = ((x - cx) + (y - dy - cy)) / r  # -1.4 top left .. 1.4 bottom right
            rim = (x + 1, y) not in t or (x, y + 1) not in t
            p[x, y] = FUR_DEEP if rim and d > 0.3 else FUR_SH if d > 0.55 else WHITE
    return mass


def _mirror(blobs):
    return blobs + [(61 - cx, cy, r) for cx, cy, r in blobs]


# The beard: tufts down each side of the face from the ears, along the jaw, meeting in a full rounded chin that ends in
# a soft point on the chest. Listed back to front.
_BEARD = (
    [(30.5, 42, 6.5), (30.5, 46, 5.5)]  # the middle, behind
    + _mirror([(16.5, 28, 2.0), (17, 31.5, 2.4), (17.8, 35, 2.8), (19.5, 38.5, 3.2), (22, 42, 3.5), (25.5, 45.5, 3.6), (28, 49, 3.2)])
    + [(30.5, 51, 3.0)]  # the point
)
# The moustache: two puffs from under the nose that sweep out and curl up at the ends.
_MOUSTACHE = _mirror([(22.5, 33.5, 1.6), (24.5, 35, 2.2), (27.6, 35.4, 2.4)]) + [(30.5, 34.6, 1.7)]


def beard(img, dy=0, open_mouth=False):
    """A fluffy Santa beard and moustache made of tufts, white shaded lavender like pixel-art Santas. His cheeks,
    nose and eyes stay. dy moves it with the head; open_mouth shows a laughing mouth under the moustache."""
    from _px import MOUTH_IN

    p = img.load()
    _fluff(p, _BEARD, dy)
    _fluff(p, _MOUSTACHE, dy)
    if open_mouth:  # a laughing mouth in the beard, just under the moustache
        for x in range(28, 34):
            p[x, 38 + dy] = MOUTH_IN
        for x in range(29, 33):
            p[x, 39 + dy] = MOUTH_IN
    return img


# The hoodie's greys mapped, darkest to lightest, onto the Santa coat's reds (the outline and the hood's dark lining
# stay dark). Only pixels below the chin are touched, so hair and face never change.
_COAT = {
    0x727272: 0xE0533C,
    0x6C6C6C: 0xD9452B,
    0x666162: 0xC23A24,
    0x5B595A: 0xA8301E,
    0x4F4F4F: 0x8E2618,
    0x4A4748: 0x7E2216,
    0x424242: 0x6A1C12,
    0x373C3B: 0x581810,
    0x32332B: 0x4E150E,
    0x2C2932: 0x43120C,
}


def santa_coat(img, dy=0):
    """The hoodie (in place) as a red Santa coat with a white fur trim down the front (where the zip is) and along
    the hood's edge round the neck. dy: the body's offset if it was moved."""
    p = img.load()
    m = {k.to_bytes(3, "big"): rgb(v) for k, v in _COAT.items()}
    for y in range(max(0, 40 + dy), N):
        for x in range(N):
            c = p[x, y]
            if c[3] and bytes(c[:3]) in m:
                p[x, y] = m[bytes(c[:3])]
    # a thick fur collar hugging the neck: every coat pixel within 3 px of the neck's skin, below the chin
    skin = {(0xF0, 0xE6, 0xDD), (0xF3, 0xEA, 0xE4), (0xDF, 0xCE, 0xC7), (0xD9, 0xC7, 0xBF), (0xF9, 0xF4, 0xEE)}
    neck = {(x, y) for y in range(max(0, 41 + dy), min(N, 54 + dy)) for x in range(N) if p[x, y][:3] in skin}
    trim = set()
    for x, y in neck:
        for ddx in range(-3, 4):
            for ddy in range(-1, 4):
                q = (x + ddx, y + ddy)
                chin = 25 <= q[0] <= 37 and q[1] <= 42 + dy  # the chin line stays
                if 0 <= q[0] < N and 41 + dy <= q[1] < N and not chin and p[q][3] and p[q][:3] not in skin:
                    trim.add(q)
    # and a fur strip down the front, where the zip is
    trim |= {(x, y) for y in range(max(0, 52 + dy), N) for x in range(29, 33)}
    _outline(p, trim)
    for x, y in trim:
        below = (x, y + 1) not in trim
        p[x, y] = FUR_DEEP if below and y < N - 1 else FUR_SH if (x * 7 + y * 3) % 11 == 0 or x == 32 else WHITE
    return img
