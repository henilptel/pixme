"""The thinking face and its thought bubbles: eyes that glance up and over with the right lid lifted, a raised
right brow, a "hmm" mouth; a trail of bubbles rising to a cloud with "..." dots, in screen space."""

from _head import EYES, lid


def face(s, dx=0, up=False, lids="open", brow=False, mouth="flat"):
    """The base with the irises moved ``dx`` (and up 1 row if ``up``), the lids, the right brow raised, a mouth."""
    b, f = s.base, s.base.copy()
    skin, white25, white26 = s.color(30, 33, "#F0E6DD"), s.color(21, 25, "#D1D2D1"), s.color(20, 26, "#F5F8F8")
    if brow:  # right brow (the bang's dark lower edge, row 22, x 33-41) up 1 px: its hair colours to row 21, skin under
        for x in range(33, 42):
            f.put(x, 21, b[x, 22], "brow")
            f.put(x, 22, skin, "skin")
    for x0, x1, w0, w1, ir, side in EYES:

        def eye(x, y, c):
            f.put(x, y, c, "eye", extra=side)

        # Eye: white w0-w1 on rows 25-26, lash row 24, iris 4 x 3 at ir..ir+3, rows 25-27 (row 27 on the lower lid).
        # up: the iris rises 1 row; its lower ring (row 27) slides under the upper lid's shadow and a bright white
        # row shows under it, so the eye reads "looking up" without changing its size.
        if dx or up:
            for x in range(ir, ir + 4):
                eye(x, 25, white25)
                eye(x, 26, white26)
                eye(x, 27, b[ir - 1, 27])
            for i in range(4):
                x = ir + i + dx
                if up:  # top row keeps its catch-light and lid shadow; middle row moves up to 26; white below
                    eye(x, 25, b[ir + i, 25])
                    eye(x, 26, b[ir + i, 26])
                    eye(x, 27, white26)
                else:
                    for y in range(25, 28):
                        eye(x, y, b[ir + i, y])
        # The raised-brow eye (viewer's right): its upper lid lifts 1 px with the gaze. Lash to row 23, the shaded
        # white to row 24, the iris top (catch-light) and middle on rows 24-25, bright white below on row 26, lid on
        # 27. The other eye keeps its lid: it reads as the narrowed side of a "hmm" face.
        if up and side == 1 and lids == "open":
            for x in range(w0, w1 + 1):
                eye(x, 23, b[x, 24])
                eye(x, 24, white25)
                eye(x, 25, white26)
                eye(x, 26, white26)
                eye(x, 27, b[x, 27])
            eye(42, 24, b[42, 25])  # outer corner follows the lid up
            for x in range(ir, ir + 4):
                eye(x, 27, b[ir - 1, 27])
            for i in range(4):
                eye(ir + i + dx, 24, b[ir + i, 25])
                eye(ir + i + dx, 25, b[ir + i, 26])
        lid(s, f, x0, x1, w0, w1, side, lids)
    # Mouth, rows 34-36, x 27-35: 's' skin, 'S' lip, 'l' light lip, '.' keep
    pal = {"s": (skin, "skin"), "S": (s.color(29, 35, "#988174"), "mouth"), "l": (s.color(28, 35, "#9E8679"), "mouth")}
    for i, ch in enumerate(MOUTHS[mouth]):
        if ch in pal:
            f.put(27 + i, 35, *pal[ch])
    return f


MOUTHS = {"flat": "", "hmm1": ".slSSSS..", "hmm": ".sslSSSl."}  # row 35; hmm1: lips press in from the left;
# hmm: a short line pushed right, one px past the old right corner


# Thought bubbles (screen space, inside the Touch Bar crop x 6-53, y 0-47): 'o' outline (lash black, separates the
# bubble from the hair), 'w' white, 's' shaded white (bottom right, light from the top left), A-C the "..." dots.
SMALL = [".oo.", "owwo", "owso", ".oo."]
MEDIUM = [".ooo.", "owwwo", "owwso", "owsso", ".ooo."]
CLOUD = ["..ooooo..", ".owwwwwo.", "owwwwwwwo", "owAwBwCwo", "owwwwwwso", ".owwwssso", "..ooooo.."]
BUBBLES = [(SMALL, 50, 12), (MEDIUM, 48, 7), (CLOUD, 44, 0)]  # (shape, x, y), bottom -> top


def bubbles(s, f, shown, dots=0, faded=0):
    """The lowest ``shown`` bubbles, ``dots`` dots in the cloud. ``faded`` counts from the bottom in steps of 2: a
    bubble is cooling (white -> shaded white, the first step of vanishing) at 1 and gone from 2."""
    lash2, lash = s.color(21, 24, "#0B0B0B"), s.color(20, 24, "#030304")
    white25, white_hi = s.color(21, 25, "#D1D2D1"), s.color(22, 25, "#FBFCFD")
    for i, (shape, x, y) in enumerate(BUBBLES[:shown]):
        step = faded - 2 * i
        if step >= 2:
            continue
        w = white25 if step > 0 else white_hi
        on = dots if i == 2 else 0
        pal = {"o": lash2, "w": w, "s": white25, **{ch: lash if k < on else w for k, ch in enumerate("ABC")}}
        f.stamp(x, y, shape, pal, part="effect")
