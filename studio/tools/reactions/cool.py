"""cool: "deal with it". The hand from sending (its pinch grip, sleeve from the bottom right) brings folded shades up
along sending's own path, lifts them to the right temple (viewer's right), opens them onto the eyes (1 px bounce) and
goes back down the same path; a smirk and a 1 px chin lift with the hair a frame late, a long hold; then the hand
comes back, takes them off by the arm, folds them and goes down again.

Also writes export/review/cool-shades-options.png: the shades on the face at 8x and 1x."""

from _px import BASE, LIP, SKIN, D, N, lagged, pal, put, src, write
from PIL import Image, ImageDraw

# ---- the hand: sending's frames 1-3, the paper plane taken out ------------------------------------------------
_OUTL = pal(0x101B1C)
_PLANE = {pal(0xF5F8F8), pal(0xD6D6D6), pal(0xBBBBBB), pal(0xD1D2D1)}


def sending_hand(i):
    """The arm and hand of sending frame i as {(x, y): colour}: the pixels that differ from the base, grown from the
    sleeve at the bottom edge, without the plane's fill or the outline that only the plane touched."""
    p, b = src("sending", i).load(), BASE.load()
    diff = {(x, y) for y in range(N) for x in range(N) if p[x, y] != b[x, y] and p[x, y] not in _PLANE}
    keep, todo = set(), [(x, N - 1) for x in range(N)]
    while todo:
        q = todo.pop()
        if q in diff and q not in keep:
            keep.add(q)
            x, y = q
            todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    solid = {q for q in keep if p[q] != _OUTL}
    return {q: p[q] for q in keep if q in solid or any((q[0] + a, q[1] + c) in solid for a in (-1, 0, 1) for c in (-1, 0, 1))}


def tip(h):
    """the pinch: the top of the hand (the fingertips meet there)."""
    y = min(y for _, y in h)
    return min(x for x, yy in h if yy == y), y


def moved(h, dx, dy):
    """the hand moved up by -dy; the sleeve grows back down to where it left the frame, slanting from the moved
    cuff to its old place at the bottom edge (its lowest row repeated, shifted a little each row)."""
    out = {(x + dx, y + dy): c for (x, y), c in h.items()}
    low = [(x, y) for (x, y) in h if y == N - 1]
    for k in range(1, -dy + 1):  # k rows below the moved sleeve's end
        sx = dx - round(dx * k / -dy)  # back to dx 0 at the bottom edge
        for x, y in low:
            out[(x + sx, N - 1 + dy + k)] = h[(x, y)]
    return out


def draw(img, h):
    img = img.copy()
    p = img.load()
    for (x, y), c in h.items():
        if 0 <= x < N and 0 <= y < N:
            p[x, y] = c
    return img


HAND = {i: sending_hand(i) for i in (1, 2, 3)}

# ---- the shades -----------------------------------------------------------------------------------------------
# The meme's "deal with it" shades: pure black, a 2 px bar straight across (x 18-43, rows 24-25, on the lash line),
# and under it two lenses whose outer bottom corners step in 1 px a row while the inner edges stay square, a 2 px
# gap at the nose, and in each lens a white glint of two blocks stepping down to the right. No arms.
INK = {"B": pal(0x030304), "w": pal(0xF5F8F8)}
SHADES = [  # 26 wide, 6 tall: chunky, not long and thin
    "BBBBBBBBBBBBBBBBBBBBBBBBBB",  # row 24
    "BBBBBBBBBBBBBBBBBBBBBBBBBB",  # row 25
    "BBwwBBBBBBBB..BBwwBBBBBBBB",  # row 26
    "BBBwwBBBBBBB..BBBwwBBBBBBB",  # row 27
    ".BBBBBBBBBBB..BBBBBBBBBBB.",  # row 28
    "..BBBBBBBBBB..BBBBBBBBBB..",  # row 29
]
SX, SY = 18, 24  # top left when worn: x 18-43 just covers both eyes, the bar on the lash line
FOLDED = [  # folded: one lens in front of the other
    "BBBBBBBBBBBB",
    "BBBBBBBBBBBB",
    "BBwwBBBBBBBB",
    "BBBwwBBBBBBB",
    ".BBBBBBBBBBB",
    "..BBBBBBBBBB",
]


def stamp(img, rows, x0, y0):
    img = img.copy()
    p = img.load()
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != "." and 0 <= x0 + i < N and 0 <= y0 + j < N:
                p[x0 + i, y0 + j] = INK[ch]
    return img


def worn(img, dy=0):
    return stamp(img, SHADES, SX, SY + dy)


def held_folded(img, h):
    """the folded shades pinched by their arm at the hand's tip, hanging up and to the left as the plane did."""
    x, y = tip(h)
    return stamp(draw(img, h), FOLDED, x - 11, y - 5)


# the hand at the temple: its tip pinches the right end of the bar (x 46-47 on row 25 while held)
GRIP = (47, 25)
_t = tip(HAND[3])
HALF = moved(HAND[3], (GRIP[0] - _t[0]) // 2, (GRIP[1] - _t[1]) // 2)


def at_temple(img, dy):
    """shades dy rows off their place, the hand at the temple pinching the bar's right end."""
    hand = moved(HAND[3], GRIP[0] - _t[0], GRIP[1] + dy - _t[1])
    img = worn(img, dy)
    put(img, [(x, GRIP[1] + dy) for x in range(SX + len(SHADES[0]), GRIP[0] + 1)], INK["B"])
    return draw(img, hand)


def smirk(f):
    f = f.copy()
    put(f, [(33, 35)], SKIN)
    put(f, [(33, 34), (34, 34)], LIP)  # the right corner turns up 1 px
    return f


SMIRK = smirk(BASE)

# ---- the animation --------------------------------------------------------------------------------------------
# Steps before the head moves: (image, ms). sending's rise is frames 1 -> 2 -> 3.
bring = [
    (BASE, 200),
    (held_folded(BASE, HAND[1]), 90),
    (held_folded(BASE, HAND[2]), 100),
    (held_folded(BASE, HAND[3]), 160),
    (held_folded(BASE, HALF), 90),  # up to the temple
    (at_temple(BASE, -3), 100),  # they open in front of the eyes
    (at_temple(BASE, -1), 70),
    (at_temple(BASE, 1), 80),  # on, 1 px past...
    (at_temple(BASE, 0), 120),  # ...and settle
    (worn(draw(BASE, HALF)), 70),  # the hand goes back down sending's path
    (worn(draw(BASE, HAND[3])), 70),
    (worn(draw(BASE, HAND[2])), 70),
    (worn(draw(BASE, HAND[1])), 70),
    (worn(BASE), 120),
]
# The smirk and chin lift: the shades ride on the head.
pose_ = lagged([(SMIRK, 0, -1, 100), (SMIRK, 0, -1, 1000), (SMIRK, 0, 0, 140)])
lift = [(worn(img, hy), ms) for (img, ms), hy in zip(pose_, (-1, -1, 0), strict=True)]
# Taking them off: the same path up, grab, lift, fold, down.
remove = [
    (worn(draw(SMIRK, HAND[1])), 70),
    (worn(draw(SMIRK, HAND[2])), 70),
    (worn(draw(SMIRK, HAND[3])), 70),
    (worn(draw(SMIRK, HALF)), 70),
    (at_temple(BASE, 0), 120),  # takes them by the arm
    (at_temple(BASE, -3), 90),  # lifts them off
    (held_folded(BASE, HALF), 90),  # folds them
    (held_folded(BASE, HAND[3]), 70),
    (held_folded(BASE, HAND[2]), 70),
    (held_folded(BASE, HAND[1]), 70),
    (BASE, 260),
]

write(
    "cool",
    bring + lift + remove,
    'Cool: his hand brings folded black "deal with it" shades up (sending\'s pinch), opens them onto his eyes at '
    "the temple with a 1 px bounce and goes back down; a smirk and a 1 px chin lift, a long hold, then the hand "
    "takes them off, folds them and goes down again.",
)

# ---- a still of the shades on the face, 8x and 1x --------------------------------------------------------------
Z, box = 8, (10, 12, 52, 40)
still = Image.new("RGBA", (N, N), (205, 200, 192, 255))
still.alpha_composite(worn(SMIRK))
big = still.crop(box).resize(((box[2] - box[0]) * Z, (box[3] - box[1]) * Z), Image.NEAREST)
sheet = Image.new("RGBA", (big.width + N + 36, big.height + 30), (150, 150, 155, 255))
sheet.paste(big, (12, 24))
sheet.paste(still, (big.width + 24, 24))
ImageDraw.Draw(sheet).text((12, 6), '"deal with it" shades, 8x and 1x', fill=(0, 0, 0))
sheet.save(D / "export/review/cool-shades-options.png")
