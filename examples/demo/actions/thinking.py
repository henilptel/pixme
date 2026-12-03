"""Thinking: the eyes glance up and to the right with one brow raised and a short "hmm" mouth; the head cocks 1 px
up-right with the hair a frame late. A thought trail rises bubble by bubble, the cloud fills with three dots, one slow
blink, then the trail drifts away and the face eases back."""

from _face import ASLEEP, HALF, colors, eyes, paint, pose
from pixme.sdk import Action, lag

NOTES = (
    "Eyes glance up and to the right with one brow raised and a short hmm mouth, the head cocks 1 px up-right with the "
    "hair a frame late; a thought trail rises bubble by bubble, the cloud fills with three dots, one slow blink, then it "
    "drifts away and the face eases back."
)

IRIS = [22, 36]  # x of each 4 x 3 iris (rows 25-27)

# Mouth, rows 34-35 from x 27.
HMM_START = ["", ".slmmmm.."]  # the lips press in from the left
HMM = ["", ".sslmmml."]  # a short line pushed right, 1 px past the old right corner

# Thought bubbles, bottom to top. 'o' outline, 'w' white, 's' shaded white (light from the top left),
# 'A' 'B' 'C' the three dots in the cloud (white until that dot is on).
SMALL = [".oo.", "owwo", "owso", ".oo."]
MEDIUM = [".ooo.", "owwwo", "owwso", "owsso", ".ooo."]
CLOUD = ["..ooooo..", ".owwwwwo.", "owwwwwwwo", "owAwBwCwo", "owwwwwwso", ".owwwssso", "..ooooo.."]
BUBBLES = [(SMALL, 50, 12), (MEDIUM, 48, 7), (CLOUD, 44, 0)]  # (shape, x, y)


def face(s, glance=False, up=False, lids=None, brow=False, mouth=None):
    """glance: the irises 1 px right. up: they rise 1 row, so the eyes look up (the right eye's lid lifts too)."""
    c = colors(s)
    dx = 1 if glance else 0
    f = s.base.copy()
    if brow:  # the right brow up 1 px
        f.paste(s.base, (33, 22, 9, 1), dy=-1).fill((33, 22, 9, 1), c["s"])
    for ix in IRIS if glance or up else []:  # empty the iris cell, then put the iris back moved
        f.fill((ix, 25, 4, 1), c["y"]).fill((ix, 26, 4, 1), c["W"]).fill((ix, 27, 4, 1), s.base[ix - 1, 27])
        if up:  # the top row keeps its catch-light, the middle row moves up to 26, bright white below
            f.paste(s.base, (ix, 25, 4, 2), dx=dx).fill((ix + dx, 27, 4, 1), c["W"])
        else:
            f.paste(s.base, (ix, 25, 4, 3), dx=dx)
    if up and not lids:
        # The raised-brow eye: its upper lid lifts 1 px with the gaze (the other eye is the narrowed side of "hmm").
        f.paste(s.base, (34, 24, 8, 1), dy=-1).fill((34, 24, 8, 1), c["y"]).fill((34, 25, 8, 2), c["W"])
        f.paste(s.base, (34, 27, 8, 1))
        f[42, 24] = s.base[42, 25]  # the outer corner follows the lid up
        f.fill((36, 27, 4, 1), s.base[35, 27]).paste(s.base, (36, 25, 4, 2), dx=dx, dy=-1)
    if lids:
        eyes(s, f, lids)
    return paint(s, f, 27, 34, mouth) if mouth else f


def bubbles(s, f, shown, dots, faded):
    """The lowest `shown` bubbles; `faded` counts fade steps from the bottom: each bubble cools for a step, then goes."""
    c = colors(s)
    for i, (shape, x, y) in enumerate(BUBBLES[:shown]):
        step = faded - 2 * i  # 0 full, 1 cooling, 2 or more gone
        if step >= 2:
            continue
        white = c["y"] if step == 1 else c["h"]
        key = {"o": c["d"], "w": white, "s": c["y"]}
        for n, dot in enumerate("ABC"):
            key[dot] = c["D"] if n < dots else white
        f.stamp(x, y, shape, key)
    return f


def build(s):
    def think(lids=None):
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
        (think(HALF), (1, -1), 3, 3, 0, 80),  # a slow blink
        (think(ASLEEP), (1, -1), 3, 3, 0, 120),
        (think(HALF), (1, -1), 3, 3, 0, 80),
        (think(), (1, -1), 3, 3, 0, 320),
        (think(), (1, -1), 3, 3, 1, 90),  # the small bubble cools
        (think(), (1, -1), 3, 3, 3, 90),  # small gone, medium cools
        (easing, (0, 0), 3, 3, 5, 100),  # the head comes back, the cloud cools, the crown still up
        (s.base, (0, 0), 0, 0, 0, 130),  # the crown settles; loops to the rest pose
    ]
    a = Action("thinking", loop=True, notes=NOTES)
    hair = lag([k[1] for k in keys], loop=True)
    for (f, (dx, dy), shown, dots, faded, ms), lagged in zip(keys, hair, strict=True):
        a.hold(bubbles(s, pose(s, f, dx, dy, hair=lagged), shown, dots, faded), ms)
    return a
