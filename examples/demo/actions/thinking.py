"""Thinking: the eyes glance up and to the right with one brow raised and a short "hmm" mouth; the head cocks 1 px
up-right with the hair a frame late. A thought trail rises bubble by bubble, the cloud fills with three dots, one slow
blink, then the trail drifts away and the face eases back."""

from pixme.sdk import Action, Frame, lag

NOTES = (
    "Eyes glance up and to the right with one brow raised and a short hmm mouth, the head cocks 1 px up-right with the "
    "hair a frame late; a thought trail rises bubble by bubble, the cloud fills with three dots, one slow blink, then it "
    "drifts away and the face eases back."
)

EYES = [(19, 20, 22), (34, 34, 36)]  # per eye: x of the 9 px eye box, of the 8 px white (rows 25-26), of the 4 x 3 iris

# Mouth, rows 34-36 from x 27: 's' skin, 'm' lip, 'l' light lip.
HMM_START = ["", ".slmmmm.."]  # the lips press in from the left
HMM = ["", ".sslmmml."]  # a short line pushed right, 1 px past the old right corner

# Thought bubbles, bottom to top. 'o' outline, 'w' white, 's' shaded white (light from the top left),
# 'A' 'B' 'C' the three dots in the cloud (white until that dot is on).
SMALL = [".oo.", "owwo", "owso", ".oo."]
MEDIUM = [".ooo.", "owwwo", "owwso", "owsso", ".ooo."]
CLOUD = ["..ooooo..", ".owwwwwo.", "owwwwwwwo", "owAwBwCwo", "owwwwwwso", ".owwwssso", "..ooooo.."]
BUBBLES = [(SMALL, 50, 12), (MEDIUM, 48, 7), (CLOUD, 44, 0)]  # (shape, x, y)


def face(s, glance=False, up=False, lids="open", brow=False, mouth=None):
    """glance: the irises 1 px right. up: they rise 1 row, so the eyes look up (the right eye's lid lifts too)."""
    skin = s.color(30, 33, expect="#F0E6DD")
    white_shade, white = (s.color(21, 25, expect="#D1D2D1"), s.color(20, 26, expect="#F5F8F8"))
    dx = 1 if glance else 0
    f = s.base.copy()
    if brow:  # the right brow up 1 px
        f.paste(s.base, (33, 22, 9, 1), dy=-1).fill((33, 22, 9, 1), skin)
    for x0, w0, ix in EYES:
        if glance or up:  # empty the iris cell, then put the iris back moved
            f.fill((ix, 25, 4, 1), white_shade).fill((ix, 26, 4, 1), white).fill((ix, 27, 4, 1), s.base[ix - 1, 27])
            if up:  # the top row keeps its catch-light, the middle row moves up to 26, bright white below
                f.paste(s.base, (ix, 25, 4, 2), dx=dx).fill((ix + dx, 27, 4, 1), white)
            else:
                f.paste(s.base, (ix, 25, 4, 3), dx=dx)
        if up and x0 == 34 and lids == "open":
            # The raised-brow eye: its upper lid lifts 1 px with the gaze (the other eye is the narrowed side of "hmm").
            f.paste(s.base, (34, 24, 8, 1), dy=-1).fill((34, 24, 8, 1), white_shade).fill((34, 25, 8, 2), white)
            f.paste(s.base, (34, 27, 8, 1))
            f[42, 24] = s.base[42, 25]  # the outer corner follows the lid up
            f.fill((ix, 27, 4, 1), s.base[ix - 1, 27]).paste(s.base, (ix, 25, 4, 2), dx=dx, dy=-1)
        if lids == "half":  # upper lid down 1 row
            f.paste(s.base, (w0, 24, 8, 1), dy=1).fill((w0, 24, 8, 1), skin)
        if lids == "closed":  # skin, the lash line curved down onto the lower lid, a lid shade above its middle
            m = x0 + 4
            f.fill((x0, 24, 9, 4), skin).fill((m - 2, 27, 5, 1), s.color(20, 24)).fill((m - 2, 26, 5, 1), s.color(29, 25))
            f.fill((m - 4, 26, 2, 1), s.color(21, 24)).fill((m + 3, 26, 2, 1), s.color(21, 24))
    if mouth:
        f.stamp(27, 34, mouth, {"s": skin, "m": s.color(29, 35, expect="#988174"), "l": s.color(28, 35, expect="#9E8679")})
    return f


def bubbles(s, f, shown, dots, faded):
    """The lowest `shown` bubbles; `faded` counts fade steps from the bottom: each bubble cools for a step, then goes."""
    bright, shade = s.color(22, 25, expect="#FBFCFD"), s.color(21, 25)
    for i, (shape, x, y) in enumerate(BUBBLES[:shown]):
        step = faded - 2 * i  # 0 full, 1 cooling, 2 or more gone
        if step >= 2:
            continue
        white = shade if step == 1 else bright
        colors = {"o": s.color(21, 24, expect="#0B0B0B"), "w": white, "s": shade}
        for n, dot in enumerate("ABC"):
            colors[dot] = s.color(20, 24) if n < dots else white
        f.stamp(x, y, shape, colors)
    return f


def build(s):
    _, body = s.base.split((0, 0, 61, 40), (26, 40, 11, 1), (28, 41, 6, 1))
    body.backfill(s.hints["neck"], from_row=42)  # the neck behind the head, so a moved head leaves no hole

    def pose(f, dx, dy, hair_dx, hair_dy):
        head, _ = f.split((0, 0, 61, 40), (26, 40, 11, 1), (28, 41, 6, 1))
        crown, rest = head.split(s.rows(0, 9))
        # a crown left above the head stretches its last row into the gap; one left below simply covers
        hair = crown.shift(0, hair_dy - dy, fill=hair_dy < dy).shift(hair_dx, dy)
        return Frame.stack(body, rest.shift(dx, dy), hair)

    def think(lids="open"):
        return face(s, glance=True, up=True, lids=lids, brow=True, mouth=HMM)

    easing = face(s, glance=True, mouth=HMM_START)
    #        face           head (dx, dy), bubbles shown, dots, faded, ms
    keys = [
        (s.base, (0, 0), 0, 0, 0, 260),  # rest
        (easing, (0, 0), 0, 0, 0, 110),  # the eyes start to slide, the lips press
        (think(), (1, -1), 0, 0, 0, 90),  # the head goes up-right, the crown still low
        (think(), (1, -1), 0, 0, 0, 150),  # the crown settles
        (think(), (1, -1), 1, 0, 0, 260),  # small bubble
        (think(), (1, -1), 2, 0, 0, 240),  # medium
        (think(), (1, -1), 3, 0, 0, 220),  # cloud
        (think(), (1, -1), 3, 1, 0, 200),  # .
        (think(), (1, -1), 3, 2, 0, 200),  # ..
        (think(), (1, -1), 3, 3, 0, 380),  # ... hold
        (think("half"), (1, -1), 3, 3, 0, 80),  # a slow blink
        (think("closed"), (1, -1), 3, 3, 0, 120),
        (think("half"), (1, -1), 3, 3, 0, 80),
        (think(), (1, -1), 3, 3, 0, 320),
        (think(), (1, -1), 3, 3, 1, 90),  # the small bubble cools
        (think(), (1, -1), 3, 3, 3, 90),  # small gone, medium cools
        (easing, (0, 0), 3, 3, 5, 100),  # the head comes back, the cloud cools, the crown still up
        (s.base, (0, 0), 0, 0, 0, 130),  # the crown settles; loops to the rest pose
    ]
    a = Action("thinking", loop=True, notes=NOTES)
    hair = lag([k[1] for k in keys], loop=True)
    for (f, (dx, dy), shown, dots, faded, ms), (hair_dx, hair_dy) in zip(keys, hair, strict=True):
        a.hold(bubbles(s, pose(f, dx, dy, hair_dx, hair_dy), shown, dots, faded), ms)
    return a
