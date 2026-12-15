"""Arms that come up from the bottom of the canvas: a sleeve, tagged "sleeve" with its shade role in ``extra``
(0 light, 1 mid, 2 dark, 3 outline or cuff), and a hand, tagged "hand" (extra 0 on the picture's left, 1 right).

Two arm shapes, from the studio's redraws:
- ``capsule_arm`` (tools/redraws/wave2.py): a bent forearm, a round-ended sleeve from a low elbow to the wrist, with
  facepalm's open palm at the wrist (hello, bye, yawn-hand);
- ``line_arm`` (tools/redraws/laptop/common.py draw_arm + draw_hand): a straight sleeve from the cuff down to an
  elbow off the canvas, with an ASCII hand on the cuff (sending).
"""

import math

# ---- the capsule arm (wave2) ----
LINE, MID, LIGHT, DARK, CUFF = "#28251F", "#6C6C6C", "#7A7A7A", "#4F4F4F", "#5B595A"
R = 3.7  # sleeve half-width
WRIST = (5.5, 13)  # bottom centre of the palm patch


def palm(s):
    """facepalm's open palm, {(dx, dy): colour}: what its pose 4 changes against pose 3 in x 11-22, y 43-56."""
    a, b = s.pose("facepalm", 4), s.pose("facepalm", 3)
    return {(x - 11, y - 43): a[x, y] for y in range(43, 57) for x in range(11, 23) if a[x, y] != b[x, y]}


def capsule_arm(f, hand, w, lean=0, elbow=(1.0, 61.0), side=0):
    """The forearm pivots on ``elbow``; the palm ``hand`` sits with its wrist at ``w``, its fingers (rows < 7)
    tipped ``lean`` px with the swing."""
    ex, ey = elbow
    wx, wy = w
    m = set()
    n = int(math.hypot(wx - ex, wy - ey) * 3) + 1
    for k in range(n + 1):
        cx, cy = ex + (wx - ex) * k / n, ey + (wy - ey) * k / n
        for y in range(int(cy - R) - 1, int(cy + R) + 2):
            for x in range(int(cx - R) - 1, int(cx + R) + 2):
                if (x - cx) ** 2 + (y - cy) ** 2 <= R * R:
                    m.add((x, y))
    # extend below the elbow off the canvas so the upper arm reads as going out of frame
    for y in range(int(ey), f.height):
        for x in range(int(ex - R), int(ex + R) + 1):
            m.add((x, y))
    ln = math.hypot(wx - ex, wy - ey)
    nx, ny = -(wy - ey) / ln, (wx - ex) / ln  # normal: + side is the arm's right edge
    for x, y in m:
        if not (0 <= x < f.width and 0 <= y < f.height):
            continue
        if any((x + dx, y + dy) not in m for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            c, role = LINE, 3
        elif math.hypot(x - wx, y - wy) < 2.2:
            c, role = CUFF, 3  # cuff at the wrist
        else:
            d = (x - ex) * nx + (y - ey) * ny
            c, role = (LIGHT, 0) if d < -0.8 else (DARK, 2) if d > 1.2 else (MID, 1)
        f.put(x, y, c, "sleeve", extra=role)
    x0, y0 = round(wx - WRIST[0]), round(wy - WRIST[1])
    for (i, j), c in hand.items():
        x, y = x0 + i + (lean if j < 7 else 0), y0 + j
        if 0 <= x < f.width and 0 <= y < f.height:
            f.put(x, y, c, "hand", extra=side)


# ---- the line arm and its hands (laptop/common.py, from anim-hands.swift) ----
# sleeve key -> (colour, shade role)
SLEEVE = {"6": ("#727272", 0), "Y": ("#6C6C6C", 1), "V": ("#666162", 1), "X": ("#5B595A", 2), "Z": ("#4A4748", 3)}
HAND_INK = {"#": "#101B1C", "k": "#F9F4EE", "m": "#F3EAE4", "s": "#F0E6DD", "r": "#E1D3CD", "o": "#DFCEC7",
            "q": "#D9C7BF", "Q": "#C7AB9D"}

# a hand: (rows, anchor x, anchor y); the anchor goes 2 px above the cuff's centre
OPEN = ([
    ".....#.......",
    "...##m##.....",
    "..#m#s#m#....",
    "..#s#s#s#....",
    ".##s#s#s#....",
    "#m#s#s#s#....",
    "#s#sqsqs#..#.",
    "#sqsssss#.#m#",
    "#mssssss##ms#",
    "#msssssso#so#",
    "#sssssssoso#.",
    "#sssrssssso#.",
    ".#ssrsssoo#..",
    "..#sssooo#...",
    "..#ssoooq#...",
], 5, 14)

RELAXED = ([
    "...###.......",
    "..#msm##.....",
    ".#mqsqss#....",
    ".#sqsqsq#....",
    "#msqsqsq#....",
    "#ssqsqsqo#...",
    "#msssssso#...",
    "#msssssso##..",
    "#mssssssoso#.",
    "#ssssssssoo#.",
    "#ssrsssssso#.",
    ".#ssrsssoo#..",
    "..#sssooo#...",
    "..#ssoooq#...",
], 5, 13)


def mirror(h):
    """Flip left-right; keep the light on the left (swap the lit and shaded edge tones)."""
    rows, ax, ay = h
    sw = {"m": "o", "o": "m"}
    w = max(len(r) for r in rows)
    return ([''.join(sw.get(c, c) for c in r.ljust(w, ".")[::-1]) for r in rows], w - 1 - ax, ay)


def tilt(h, t):
    """Shear the hand: each row moves (anchor row - row) * t px sideways."""
    rows, ax, ay = h
    shift = [round((ay - j) * t) for j in range(len(rows))]
    lo = min(0, min(shift))
    w = max(len(r) for r in rows) + max(shift) - lo
    return (["." * (shift[j] - lo) + r + "." * (w - len(r) - shift[j] + lo) for j, r in enumerate(rows)], ax - lo, ay)


def line_arm(f, hand, cx, cy, elbow, side):
    """A sleeve whose axis runs from the cuff top (cx, cy) to ``elbow`` (off the canvas): half-width 3 for the 3
    cuff rows (the last one the cuff's seam), 4 below; a dark outline round it; ``hand`` on the cuff."""
    mask = {}
    for y in range(max(0, cy), f.height):
        c = round(cx + (elbow[0] - cx) * (y - cy) / (elbow[1] - cy))
        cuff = y - cy < 3
        hw = 3 if cuff else 4
        lo, hi = c - hw, c + hw
        for x in range(max(0, lo), min(f.width, hi + 1)):
            if cuff:
                k = "Z" if y - cy == 2 else "6" if x == lo else "X" if x == hi else ("V" if (x - lo) % 2 == 1 else "Y")
            elif y - cy == 3:
                k = "Y" if x == lo else "X" if x >= hi - 1 else "V"
            else:
                k = "6" if x == lo else "X" if x == hi else "V" if x == hi - 1 else "Y"
            mask[(x, y)] = k
    for y in range(f.height):
        for x in range(f.width):
            if (x, y) not in mask and any((x + a, y + b) in mask for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0))):
                f.put(x, y, LINE, "sleeve", extra=3)
    for (x, y), k in mask.items():
        c, role = SLEEVE[k]
        f.put(x, y, c, "sleeve", extra=role)
    rows, ax, ay = hand
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            u, v = cx - ax + i, cy - 2 - ay + j
            if ch != "." and 0 <= u < f.width and 0 <= v < f.height:
                f.put(u, v, HAND_INK[ch], "hand", extra=side)
