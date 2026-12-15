"""cool: "deal with it". The hand from sending (its pinch grip, sleeve from the bottom right) brings folded shades up
along sending's own path, lifts them to the right temple (viewer's right), opens them onto the eyes (1 px bounce) and
goes back down the same path; a smirk and a 1 px chin lift with the hair a frame late, a long hold; then the hand
comes back, takes them off by the arm, folds them and goes down again.

The arm and hand are sending's own pixels (copied, so they keep sending's tags); the shades on the face are
"face_wear", folded in the hand a "prop"."""

from _react_px import LASH, LIP, SKIN, WHITE, N, pose, put, stamp
from _rig import lagged, seal

from pixme.sdk import Action

NOTES = (
    'Cool: his hand brings folded black "deal with it" shades up (sending\'s pinch), opens them onto his eyes at '
    "the temple with a 1 px bounce and goes back down; a smirk and a 1 px chin lift, a long hold, then the hand "
    "takes them off, folds them and goes down again."
)

# ---- the hand: sending's frames 1-3, the paper plane taken out ------------------------------------------------
_PLANE = {(0xF5, 0xF8, 0xF8, 255), (0xD6, 0xD6, 0xD6, 255), (0xBB, 0xBB, 0xBB, 255), (0xD1, 0xD2, 0xD1, 255)}
_OUTL = (0x10, 0x1B, 0x1C, 255)


def sending_hand(s, i):
    """The arm and hand of sending frame i as (frame, {(x, y): the frame's pixel it shows}): the pixels that differ
    from the base, grown from the sleeve at the bottom edge, without the plane's fill or the outline that only the
    plane touched."""
    p, b = s.pose("sending", i), s.base
    diff = {(x, y) for y in range(N) for x in range(N) if p[x, y] != b[x, y] and p[x, y] not in _PLANE}
    keep, todo = set(), [(x, N - 1) for x in range(N)]
    while todo:
        q = todo.pop()
        if q in diff and q not in keep:
            keep.add(q)
            x, y = q
            todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    solid = {q for q in keep if p[q] != _OUTL}
    near = {(x + a, y + c) for x, y in solid for a in (-1, 0, 1) for c in (-1, 0, 1)}
    return p, {q: q for q in keep if q in near}


def tip(h):
    """the pinch: the top of the hand (the fingertips meet there)."""
    y = min(y for _, y in h[1])
    return min(x for x, yy in h[1] if yy == y), y


def moved(h, dx, dy):
    """the hand moved up by -dy; the sleeve grows back down to where it left the frame, slanting from the moved
    cuff to its old place at the bottom edge (its lowest row repeated, shifted a little each row)."""
    f, pts = h
    out = {(x + dx, y + dy): q for (x, y), q in pts.items()}
    low = [(x, y) for (x, y) in pts if y == N - 1]
    for k in range(1, -dy + 1):  # k rows below the moved sleeve's end
        sx = dx - round(dx * k / -dy)  # back to dx 0 at the bottom edge
        for x, y in low:
            out[(x + sx, N - 1 + dy + k)] = pts[(x, y)]
    return f, out


def draw(img, h):
    """The hand's pixels copied onto img (those on the canvas)."""
    img = img.copy()
    f, pts = h
    for (x, y), (sx, sy) in pts.items():
        if 0 <= x < N and 0 <= y < N:
            img.paste(f, (sx, sy, 1, 1), x - sx, y - sy)
    return img


# ---- the shades -----------------------------------------------------------------------------------------------
# The meme's "deal with it" shades: pure black, a 2 px bar straight across (x 18-43, rows 24-25, on the lash line),
# and under it two lenses whose outer bottom corners step in 1 px a row while the inner edges stay square, a 2 px
# gap at the nose, and in each lens a white glint of two blocks stepping down to the right. No arms.
INK = {"B": LASH, "w": WHITE}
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
GRIP = (47, 25)  # the hand at the temple: its tip pinches the right end of the bar (x 46-47 on row 25 while held)


def worn(img, dy=0):
    return stamp(img.copy(), SHADES, SX, SY + dy, INK, "face_wear")


def held_folded(img, h):
    """the folded shades pinched by their arm at the hand's tip, hanging up and to the left as the plane did."""
    x, y = tip(h)
    return stamp(draw(img, h), FOLDED, x - 11, y - 5, INK, "prop")


def smirk(f):
    f = f.copy()
    put(f, [(33, 35)], SKIN, "mouth")
    return put(f, [(33, 34), (34, 34)], LIP, "mouth")  # the right corner turns up 1 px


def build(s):
    a = Action("cool", loop=False, notes=NOTES)
    base = s.base
    hand = {i: sending_hand(s, i) for i in (1, 2, 3)}
    t = tip(hand[3])
    half = moved(hand[3], (GRIP[0] - t[0]) // 2, (GRIP[1] - t[1]) // 2)

    def at_temple(img, dy):
        """shades dy rows off their place, the hand at the temple pinching the bar's right end."""
        img = worn(img, dy)
        put(img, [(x, GRIP[1] + dy) for x in range(SX + len(SHADES[0]), GRIP[0] + 1)], LASH, "face_wear")
        return draw(img, moved(hand[3], GRIP[0] - t[0], GRIP[1] + dy - t[1]))

    sm = smirk(base)
    # Steps before the head moves. sending's rise is frames 1 -> 2 -> 3.
    bring = [
        (base, 200),
        (held_folded(base, hand[1]), 90),
        (held_folded(base, hand[2]), 100),
        (held_folded(base, hand[3]), 160),
        (held_folded(base, half), 90),  # up to the temple
        (at_temple(base, -3), 100),  # they open in front of the eyes
        (at_temple(base, -1), 70),
        (at_temple(base, 1), 80),  # on, 1 px past...
        (at_temple(base, 0), 120),  # ...and settle
        (worn(draw(base, half)), 70),  # the hand goes back down sending's path
        (worn(draw(base, hand[3])), 70),
        (worn(draw(base, hand[2])), 70),
        (worn(draw(base, hand[1])), 70),
        (worn(base), 120),
    ]
    # The smirk and chin lift (the crown a frame late): the shades ride on the head.
    heads = [(0, -1), (0, -1), (0, 0)]
    hairs = lagged(heads, False, heads[0])
    lift = [(worn(pose(sm, *hd, hair), hd[1]), ms) for hd, hair, ms in zip(heads, hairs, (100, 1000, 140), strict=True)]
    # Taking them off: the same path up, grab, lift, fold, down.
    remove = [
        (worn(draw(sm, hand[1])), 70),
        (worn(draw(sm, hand[2])), 70),
        (worn(draw(sm, hand[3])), 70),
        (worn(draw(sm, half)), 70),
        (at_temple(base, 0), 120),  # takes them by the arm
        (at_temple(base, -3), 90),  # lifts them off
        (held_folded(base, half), 90),  # folds them
        (held_folded(base, hand[3]), 70),
        (held_folded(base, hand[2]), 70),
        (held_folded(base, hand[1]), 70),
        (base, 260),
    ]
    for f, ms in bring + lift + remove:
        a.hold(seal(f.copy()), ms)  # holes the copied arm left in its sleeve are sleeve
    return a
