"""Typing: a laptop seen from behind, its lid in front of the chest and a cool screen glow on the chin. The eyes look
down and follow the caret, the shoulders take turns with the keys, the head dips once; a pause, a blink, and a second,
shorter burst with the lips pressed."""

from _face import HALF_WIDE, SHUT, colors, eyes, paint
from pixme.sdk import Action, Frame, lag

NOTES = (
    "Typing on a laptop seen from behind: a silver lid with a small light, the screen glow on the chin, the eyes down "
    "following the caret, the shoulders alternate with the keys, the head dips once, a blink and a pause between two "
    "bursts."
)

GLOW = "#8FD3FF"  # the accent: cool screen light
IRIS = [22, 36]  # x of each 4 x 3 iris (rows 25-27)
PRESS = ["", "", ".smmmms."]  # mouth rows 33-35 from x 27: lips pressed, 2 px narrower

# The lid from behind, x 17-44 from row 41: 'x' bright top edge and left side, 'g' silver, 'G' the shaded right side
# and lower right corner, 'o' the dark hinge (row 47), then the back edge of the base (rows 48-50, the full view only).
LID = [".xxxxxxxxxxxxxxxxxxxxxxxxxx."]
LID += ["xggggggggggggggggggggggggggG"] * 4
LID += ["xggggggggggggggggggggGGGGGGG", "oooooooooooooooooooooooooooo"]
BASE_EDGE = ["gxxxxxxxxxxxxxxxxxxxxxxxxxxxxx", "gggggggggggggggggggggggggggggg", "oooooooooooooooooooooooooooooo"]
LIGHT = ["##", "##"]  # a small light in the middle of the lid


def face(s, look, lids=None, mouth=None):
    """look: the irises move this many px sideways (the cells they leave turn white, or skin on row 27)."""
    c = colors(s)
    f = s.base.copy()
    for ix in IRIS if look else []:
        f.fill((ix, 25, 4, 1), c["y"]).fill((ix, 26, 4, 1), c["W"]).fill((ix, 27, 4, 1), c["s"])
        f.paste(s.base, (ix, 25, 4, 3), dx=look)
    if lids:
        eyes(s, f, lids)
    return paint(s, f, 27, 33, mouth) if mouth else f


def laptop(s, f):
    key = {
        "x": s.color(20, 25, expect="#D6D6D6"),  # silver highlight
        "g": s.color(29, 56, expect="#BBBBBB"),  # silver
        "G": s.color(29, 54, expect="#727272"),  # shaded silver
        "o": s.color(19, 25, expect="#101B1C"),  # the darkest outline
        "W": s.color(20, 26, expect="#F5F8F8"),  # the light on the lid
    }
    f.stamp(17, 41, LID, key).stamp(16, 48, BASE_EDGE, key).stamp(30, 43, LIGHT, {"#": key["W"]})
    return f.line(20, 40, 41, 40, GLOW)  # the glow spills over the top edge onto the chin and collar


def build(s):
    #       ms, shoulder, iris, head dy, lids, mouth   (shoulder -1: the left one dips 1 px, +1 the right one)
    keys = [
        (110, -1, -1, 0, HALF_WIDE, None),  # burst 1: the caret runs right, the eyes follow it
        (90, 1, -1, 0, HALF_WIDE, None),
        (100, -1, 0, 0, HALF_WIDE, None),
        (90, 1, 0, 1, HALF_WIDE, None),  # the head dips on the busiest keys
        (100, -1, 0, 1, HALF_WIDE, None),
        (90, 1, 1, 0, HALF_WIDE, None),
        (100, -1, 1, 0, HALF_WIDE, None),
        (90, 1, 1, 0, HALF_WIDE, None),
        (360, 0, 1, 0, HALF_WIDE, None),  # pause: read the line back
        (80, 0, 0, 0, SHUT, None),  # blink, the eyes return to the line start
        (70, 0, 0, 0, HALF_WIDE, None),
        (200, 0, -1, 0, HALF_WIDE, PRESS),
        (100, 1, -1, 0, HALF_WIDE, PRESS),  # burst 2: shorter, lips pressed
        (90, -1, 0, 0, HALF_WIDE, PRESS),
        (100, 1, 0, 0, HALF_WIDE, PRESS),
        (90, -1, 1, 0, HALF_WIDE, PRESS),
        (420, 0, 1, 0, HALF_WIDE, PRESS),  # a longer think before the loop starts again
        (90, 0, 0, 0, HALF_WIDE, None),
    ]
    a = Action("typing", loop=True, notes=NOTES)
    hair = lag([(0, k[3]) for k in keys], loop=True)
    for (ms, shoulder, look, dy, lids, mouth), (hx, hy) in zip(keys, hair, strict=True):
        head, body, crown = s.layers(face(s, look, lids, mouth), crown=9)
        if shoulder:  # the shoulder strip outside the lid drops 1 px: an arm reaching for a key
            x0, w = (0, 18) if shoulder < 0 else (44, 17)
            body.paste(body.copy(), (x0, 40, w, 20), dy=1)
        crown = crown.shift(0, hy - dy, fill="y" if hy < dy else False).shift(hx, dy)
        a.hold(laptop(s, Frame.stack(body, head.shift(0, dy), crown)), ms)
    return a
