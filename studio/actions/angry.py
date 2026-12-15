"""angry: the brows slant into a V and the lids glare, the lips turn down, the cheeks go red, a red anger mark
(the cross-vein) pops beside the upper right of the head and pulses, one small jolt on a huff, then he lets it out
with a slow blink."""

from _react_px import BLUSH2, DARK_RED, LASH, MOUTH_IN, RED, SKIN, face, pose, put

from pixme.sdk import Action

NOTES = (
    "Angry: the brows slant into a V and the lids glare, the lips turn down and the cheeks go red, a red anger mark "
    "pops on the upper right of the head and pulses, the head gives one small jolt on a huff, then a slow blink."
)


def glare(f, lid=True):
    f = f.copy()
    put(f, [(25, 23), (26, 23), (27, 23), (34, 23), (35, 23), (36, 23)], MOUTH_IN, "brow")  # inner brow ends drop: a V
    put(f, [(20, 22), (21, 22), (40, 22), (41, 22)], SKIN, "brow")  # ...and the outer ends lift
    if lid:
        put(f, [(26, 25), (27, 25), (34, 25), (35, 25)], LASH, "eye")  # the upper lids slant in with them
    return f


def red(f):
    f = f.copy()
    return put(f, [(x, y) for y in (29, 30) for x in (19, 20, 21, 22, 23, 38, 39, 40, 41, 42)], BLUSH2, "overlay")


# The anger mark: four curved corner strokes (each a rounded L) around an open centre, outlined in dark red.
# It sits beside the upper right of the head, off the dark hair, so it reads on light and dark grounds.
_Q = {9: ["..R", "..R", "RR."], 11: ["...R", "...R", "..RR", "RRR."]}
CX, CY = 50, 9


def mark(f, size):
    f = f.copy()
    if not size:
        return f
    q, w = _Q[size], 2 * len(_Q[size]) + 3
    x0, y0 = CX - size // 2, CY - size // 2
    pts = {(x0 + x, y0 + y) for j, r in enumerate(q) for i, c in enumerate(r) if c == "R"
           for x, y in ((i, j), (w - 1 - i, j), (i, w - 1 - j), (w - 1 - i, w - 1 - j))}
    edge = {(x + dx, y + dy) for x, y in pts for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))} - pts
    put(f, edge, DARK_RED, "effect")
    return put(f, pts, RED, "effect")


def build(s):
    a = Action("angry", loop=False, notes=NOTES)
    base = s.base
    mad = glare(face(s, mouth=("sad", 2)))
    hot = red(mad)
    calm = face(s, eyes=("yawn", 2))
    # (face, mark size, head x, crown x, ms): the huff shakes the head 1 px, the crown a frame behind
    seq = [
        (base, 0, 0, 0, 120),
        (glare(base, lid=False), 0, 0, 0, 70),
        (mad, 0, 0, 0, 220),
        (hot, 9, 0, 0, 70),  # the mark pops: small, big, small
        (hot, 11, 0, 0, 90),
        (hot, 9, 0, 0, 160),
        (hot, 11, 1, 0, 60),  # the huff: one small 1 px jolt, the crown a frame behind
        (hot, 11, 0, 1, 70),
        (hot, 9, 0, 0, 220),
        (hot, 11, 0, 0, 160),  # the mark keeps pulsing; the head stays still
        (hot, 9, 0, 0, 160),
        (hot, 11, 0, 0, 260),
        (mad, 9, 0, 0, 90),  # it shrinks away
        (calm, 0, 0, 0, 300),  # he lets it out: a slow blink
        (base, 0, 0, 0, 240),
    ]
    for f, m, hx, cx, ms in seq:
        a.hold(mark(pose(f, hx, 0, (cx, 0)), m), ms)
    return a
