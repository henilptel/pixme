"""Face edits and the magnifier of the gaze actions (glance-left, glance-right, searching): eyes that dart and look
up or down, a small head turn (nose and mouth 1 px further than the head), and a magnifier clipped to the crop."""

from _rig import body_layer, compose, lagged

from pixme.sdk import Action

EYES = [(20, 27, 22, 0), (34, 41, 36, 1)]  # white span w0, w1, iris start, side


def face(s, dx=0, v=0, lids="open", turn=0):
    """The base with the irises moved ``dx``, looking up (v < 0) or down (v > 0), lids "open", "half" or "closed",
    and the nose and mouth turned ``turn`` px; every edit tagged."""
    b, f = s.base, s.base.copy()
    skin, white25, white26 = s.color(30, 33, "#F0E6DD"), s.color(21, 25, "#D1D2D1"), s.color(20, 26, "#F5F8F8")
    for w0, w1, ir, side in EYES:

        def eye(x, y, c):
            f.put(x, y, c, "eye", extra=side)

        if lids == "closed":  # as anim-face "closed": lash line on row 26, outer end kept up; rows 24, 25, 27 skin
            for x in range(w0, w1 + 1):
                for y in (24, 25, 27):
                    eye(x, y, skin)
                eye(x, 26, b[x, 24])
            continue
        # iris rows 25, 26 move dx inside the white; row 27 (iris bottom and its light flank) moves with them
        for x in range(ir, ir + 4):
            eye(x, 25, white25)
            eye(x, 26, white26)
        for x in range(ir - 1, ir + 5):
            eye(x, 27, skin)
        for i in range(4):
            eye(ir + i + dx, 25, b[ir + i, 25])
            eye(ir + i + dx, 26, b[ir + i, 26])
        for x in range(ir - 1, ir + 5):
            eye(x + dx, 27, b[x, 27])
        if v < 0:  # looking up: white under the iris (row 27), the iris bottom row hidden
            for x in range(w0 + 1, w1):
                eye(x, 27, white26)
        if v > 0 or lids == "half":  # looking down / half blink: lid down 1 row, iris top hidden
            for x in range(w0, w1 + 1):
                eye(x, 25, b[x, 24])
                eye(x, 24, skin)
    if v < 0 and lids == "open":  # brows up 1 row with an upward look (as anim-face "up")
        for x in [*range(20, 28), *range(33, 41)]:
            f.put(x, 21, b[x, 22], "brow")
            f.put(x, 22, skin, "skin")
    if turn:  # head turn: nose and mouth move 1 px further than the head outline (3/4-turn parallax): redrawn
        # features, moved against the face, so they are drawn ("feature", "mouth"), not copies
        was = f.copy()
        for y in (29, 31, 32):
            f.put(29, y, skin, "skin")
        for y in (29, 31, 32):
            f.put(29 + turn, y, was[29, y], "feature")
        for x in range(27, 35):
            f.put(x, 35, skin, "skin")
        for x in range(27, 35):
            if was[x, 35] != skin:
                f.put(x + turn, 35, was[x, 35], "mouth")
    return f


def glance(s, name, d, notes):
    """Eyes dart first (1 px, then 2 px), the head follows 1 px a frame later with the nose and mouth 1 px further
    (a small turn), the crown drags a frame, overshoots 1 px and settles; hold; eyes lead back, the head follows,
    the crown lands."""
    # (ms, head dx, iris dx, turn, crown override)
    poses = [
        (50, 0, d, 0, None),
        (70, 0, 2 * d, 0, None),
        (90, d, 2 * d, d, None),  # head follows, crown drags behind
        (70, d, 2 * d, d, (2 * d, 0)),  # crown overshoots 1 px
        (420, d, 2 * d, d, (d, 0)),  # and settles; hold
        (60, d, d, d, None),  # eyes lead back
        (80, d, 0, d, None),
        (90, 0, 0, 0, None),  # head back, crown drags
        (180, 0, 0, 0, None),
    ]  # crown lands: idle
    a = Action(name, loop=False, notes=notes)
    body = body_layer(s)
    hair = lagged([(hx, 0) for _, hx, _, _, _ in poses], loop=False)
    a.hold(s.base, 80)  # a beat of rest before the move
    for (ms, hx, dx, turn, over), h in zip(poses, hair):
        a.hold(compose(face(s, dx, turn=turn), body, hx, 0, over or h), ms)
    return a


def in_crop(x, y):
    """Inside the Touch Bar crop (x 6-53, y 0-47): props and effects are clipped to it."""
    return 6 <= x <= 53 and 0 <= y <= 47


# Magnifier: 7 px ring lit from the top left (L light, S mid, D dark), lens glass B with a W glint, a short
# handle (H, h shadow) down-right toward the body, a silver ferrule. Anchor = lens centre (3, 3).
GLASS = ["..LLL....", ".LWBBS...", "LWBBBBD..", "LBBBBBD..", "LBBBBBD..", ".SBBBD...", "..DDDhS..", "......hH.", ".......hH"]
LENS_BLUE = "#7CC8F5"  # the one accent of "searching": lens glass (the same blue as the alert sweat drop)


def magnifier(s, f, x, y):
    """The magnifier with its lens centre at (x, y), a 1 px dark outline round it (4-neighbour), clipped to the crop."""
    pal = {
        "L": s.color(20, 26, "#F5F8F8"),
        "S": s.color(33, 56, "#C2C2C2"),
        "D": s.color(11, 56, "#727272"),
        "B": LENS_BLUE,
        "W": s.color(22, 25, "#FBFCFD"),
        "H": s.color(29, 32, "#C7AB9D"),
        "h": s.color(22, 26, "#83664D"),
    }  # light handle: it must read on black
    cells = {(x + i - 3, y + j - 3): pal[ch] for j, row in enumerate(GLASS) for i, ch in enumerate(row) if ch != "."}
    outline = s.color(20, 24, "#030304")
    for px, py in cells:
        for qx, qy in ((px + 1, py), (px - 1, py), (px, py + 1), (px, py - 1)):
            if (qx, qy) not in cells and in_crop(qx, qy):
                f.put(qx, qy, outline, "prop")
    for (px, py), c in cells.items():
        if in_crop(px, py):
            f.put(px, py, c, "prop")


def gleam(s, f, x, y):
    """A 4-point twinkle off the ring's top-left, lit side of a magnifier at (x, y)."""
    for gx, gy in ((x - 4, y - 5), (x - 4, y - 4), (x - 4, y - 6), (x - 5, y - 5), (x - 3, y - 5)):
        if in_crop(gx, gy):
            f.put(gx, gy, s.color(22, 25, "#FBFCFD"), "effect")
