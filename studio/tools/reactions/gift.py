"""gift: a wrapped present rises from below the frame in front of his chest, the way the laptop sits in working. Its
lid pops up with a burst of gold sparkles, his eyes go wide, then a big happy grin; the lid drops back and the present
sinks away. Starts and ends on the base."""

from _px import BASE, LINE, N, face, put, write
from _xmas import GOLD, GOLD_SH, GREEN, GREEN_SH, _outline

X0, X1 = 18, 43  # the box, left to right
LID_H = 4


def box(img, top, lid_up=0):
    """The present with its lid's top edge at row `top` (the body runs on below the frame); the lid lifted lid_up px."""
    p = img.load()
    open_ = lid_up > 0
    body = {(x, y) for x in range(X0 + 1, X1) for y in range(top + (1 if open_ else LID_H), N)}
    lid = {(x, y) for x in range(X0, X1 + 1) for y in range(top - lid_up, top - lid_up + LID_H)}
    mid = (X0 + X1) // 2
    for part in (body, lid):
        part = {q for q in part if 0 <= q[1] < N}
        _outline(p, part)
        for x, y in part:
            ribbon = mid - 1 <= x <= mid + 1 or (part is lid and y == top - lid_up + 1)
            if part is body and y == top + LID_H + 5:  # the ribbon round the body
                ribbon = True
            shade = x >= X1 - 2 or (part is lid and y == top - lid_up + LID_H - 1)
            if ribbon:
                p[x, y] = GOLD_SH if shade or x == mid + 1 else GOLD
            else:
                p[x, y] = GREEN_SH if shade else GREEN
    if open_:  # the open top: a dark inside behind the front rim
        for x in range(X0 + 2, X1 - 1):
            put(img, [(x, top + 1), (x, top + 2)], GREEN_SH)
            put(img, [(x, top + 1)], LINE)
        _outline(p, lid)
        for x, y in lid:
            if 0 <= y < N:
                ribbon = mid - 1 <= x <= mid + 1 or y == top - lid_up + 1
                shade = x >= X1 - 2 or y == top - lid_up + LID_H - 1
                p[x, y] = (GOLD_SH if shade or x == mid + 1 else GOLD) if ribbon else (GREEN_SH if shade else GREEN)
    # the bow on the lid: two loops either side of a knot
    by = top - lid_up - 1
    bow = {(mid, by), (mid - 1, by), (mid + 1, by)}
    for s in (-1, 1):
        bow |= {
            (mid + s * 2, by - 1),
            (mid + s * 3, by - 1),
            (mid + s * 4, by - 2),
            (mid + s * 3, by - 2),
            (mid + s * 2, by - 2),
            (mid + s * 4, by - 1),
            (mid + s * 2, by),
            (mid + s * 3, by),
        }
    bow = {q for q in bow if 0 <= q[1] < N}
    _outline(p, bow)
    for x, y in bow:
        p[x, y] = GOLD_SH if y == by else GOLD
    return img


STAR = [".....", "..g..", ".gGg.", "..g..", "....."]
BIG = ["...g...", "...g...", "..gGg..", "ggGGGgg", "..gGg..", "...g...", "...g..."]


def sparkles(img, top, k):
    """Gold sparkles bursting up and out of the open box, over the shoulders: step k (1, 2, 3) of the burst."""
    mid = (X0 + X1) // 2
    ink = {"g": GOLD_SH, "G": GOLD}
    for dx, dy, big in ((-14, -8, True), (14, -8, True), (-8, -12, False), (8, -12, False), (-20, -2, False), (20, -2, False)):
        x, y = mid + dx * k // 3, top + 1 + dy * k // 3
        shape = BIG if big and k >= 2 else STAR
        if k == 3 and not big:
            shape = ["G"]
        h = len(shape) // 2
        for j, r in enumerate(shape):
            for i, ch in enumerate(r):
                if ch != ".":
                    put(img, [(x - h + i, y - h + j)], ink[ch])
    return img


TOP = 50  # the lid's top row when the present is up
WIDE = face(eyes=("surprised", 3), mouth=("surprised", 4))
GRIN = face(eyes=("celebrate", 3), mouth=("celebrate", 3), cheeks=("celebrate", 3))
SMILE = face(mouth=("celebrate", 12))


def frame(f, top, lid_up=0, burst=0):
    img = box(f.copy(), top, lid_up)
    return sparkles(img, top - lid_up, burst) if burst else img


SEQ = [
    (frame(BASE, 70), 160),
    (frame(SMILE, 59), 70),  # rises from below
    (frame(SMILE, 53), 70),
    (frame(SMILE, 49), 80),  # a touch past...
    (frame(SMILE, TOP), 360),  # ...and settles
    (frame(SMILE, TOP, 1), 70),  # the lid jiggles
    (frame(SMILE, TOP), 90),
    (frame(WIDE, TOP, 5, 1), 70),  # pop! sparkles burst out
    (frame(WIDE, TOP, 6, 2), 110),
    (frame(WIDE, TOP, 6, 3), 300),
    (frame(GRIN, TOP, 6), 620),  # a big grin
    (frame(SMILE, TOP, 1), 90),  # the lid drops back
    (frame(SMILE, TOP), 300),
    (frame(SMILE, 55), 70),  # and the present sinks away
    (frame(BASE, 62), 70),
    (BASE, 300),
]

write(
    "gift",
    SEQ,
    "Gift: a wrapped green present with a gold bow rises in front of his chest, the lid jiggles and pops up in a burst "
    "of gold sparkles, his eyes go wide, then a big grin; the lid drops back and the present sinks away.",
)
