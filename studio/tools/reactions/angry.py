"""angry: the brows slant into a V and the lids glare, the lips turn down, the cheeks go red, a red anger mark
(the 💢 cross-vein) pops beside the upper right of the head and pulses, one small jolt on a huff, then he
lets it out with a slow blink."""

from _px import BASE, BLUSH2, LASH, MOUTH_IN, SKIN, face, pose, put, rgb, write

BROW = MOUTH_IN  # the dark lower edge of the bangs (#472D29)
RED, DARK = rgb(0xD9452B), rgb(0x8E2418)  # the accent: one red, with a darker red for its outline


def glare(f, lid=True):
    f = f.copy()
    put(f, [(25, 23), (26, 23), (27, 23), (34, 23), (35, 23), (36, 23)], BROW)  # inner brow ends drop: a V
    put(f, [(20, 22), (21, 22), (40, 22), (41, 22)], SKIN)  # ...and the outer ends lift
    if lid:
        put(f, [(26, 25), (27, 25), (34, 25), (35, 25)], LASH)  # the upper lids slant in with them
    return f


def red(f):
    f = f.copy()
    put(f, [(x, y) for y in (29, 30) for x in (19, 20, 21, 22, 23)], BLUSH2)
    put(f, [(x, y) for y in (29, 30) for x in (38, 39, 40, 41, 42)], BLUSH2)
    return f


# The anger mark: four curved corner strokes (each a rounded L) around an open centre, outlined in DARK.
# It sits beside the upper right of the head, off the dark hair, so it reads on light and dark grounds.
_Q = {9: ["..R", "..R", "RR."], 11: ["...R", "...R", "..RR", "RRR."]}
CX, CY = 50, 9


def _quads(q):
    w = 2 * len(q) + 3
    rows = [["."] * w for _ in range(w)]
    for j, r in enumerate(q):
        for i, c in enumerate(r):
            if c == "R":
                for x, y in ((i, j), (w - 1 - i, j), (i, w - 1 - j), (w - 1 - i, w - 1 - j)):
                    rows[y][x] = "R"
    return rows


def mark(f, size):
    f = f.copy()
    if not size:
        return f
    rows = _quads(_Q[size])
    x0, y0 = CX - size // 2, CY - size // 2
    pts = {(x0 + i, y0 + j) for j, r in enumerate(rows) for i, c in enumerate(r) if c == "R"}
    p = f.load()
    for x, y in pts:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in pts and 0 <= q[0] < 61 and 0 <= q[1] < 61:
                p[q] = DARK
    for q in pts:
        p[q] = RED
    return f


MAD = glare(face(mouth=("sad", 2)))
HOT = red(MAD)
CALM = face(eyes=("yawn", 2))

# (face, mark size, head x, crown x, ms): the tremble shakes the head 1 px, the crown a frame behind
SEQ = [
    (BASE, 0, 0, 0, 120),
    (glare(BASE, lid=False), 0, 0, 0, 70),
    (MAD, 0, 0, 0, 220),
    (HOT, 9, 0, 0, 70),  # the mark pops: small, big, small
    (HOT, 11, 0, 0, 90),
    (HOT, 9, 0, 0, 160),
    (HOT, 11, 1, 0, 60),  # the huff: one small 1 px jolt, the crown a frame behind
    (HOT, 11, 0, 1, 70),
    (HOT, 9, 0, 0, 220),
    (HOT, 11, 0, 0, 160),  # the mark keeps pulsing; the head stays still
    (HOT, 9, 0, 0, 160),
    (HOT, 11, 0, 0, 260),
    (MAD, 9, 0, 0, 90),  # it shrinks away
    (CALM, 0, 0, 0, 300),  # he lets it out: a slow blink
    (BASE, 0, 0, 0, 240),
]

write(
    "angry",
    [(mark(pose(f, hx, 0, (cx, 0)), m), ms) for f, m, hx, cx, ms in SEQ],
    "Angry: the brows slant into a V and the lids glare, the lips turn down and the cheeks go red, a red anger mark "
    "pops on the upper right of the head and pulses, the head gives one small jolt on a huff, then a slow blink.",
)
