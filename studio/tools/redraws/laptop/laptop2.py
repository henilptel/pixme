# Laptop scene v2: what a camera in front of him really sees. The laptop is close to the camera, so its lid back is big
# and fills the bottom of the frame; his hands are on the keyboard behind the lid, out of sight. Typing shows as the
# shoulders: the side that presses a key dips 1 px. The screen lights his chin and the hoodie just above the lid.
import copy
from common import *

GLOW = accent(0x8FD3FF)
GLOW_SKIN = accent(0xE6EEF4)   # skin in the screen's cool light
APPLE = [            # the user's reference apple, 7 x 9, soft edges: 1..3 = share of white over the silver
    "....11.",
    "...02..",
    ".221231",
    "2333331",
    "333332.",
    "333332.",
    "2333333",
    "1333332",
    ".23232.",
]

TOP = 45
X0, X1 = 7, 54


def lid(o, shift=0):
    x0, x1 = X0 + shift, X1 + shift
    for y in range(TOP, N):
        for x in range(x0, x1 + 1):
            corner = y == TOP and x in (x0, x1)
            if corner:
                continue
            edge = y == TOP or x in (x0, x1) or (y == TOP + 1 and x in (x0 + 1, x1 - 1) and False)
            if edge:
                c = G_SEAM
            elif y == TOP + 1 or x == x0 + 1:
                c = SILVER_HI          # light from the top left catches the rim
            elif x >= x1 - 8:
                c = SILVER_MID if x < x1 - 2 else SILVER
            else:
                c = SILVER_MID
            o[y][x] = c
    ax = (x0 + x1 + 1) // 2 - len(APPLE[0]) // 2
    for j, r in enumerate(APPLE):
        for i, ch in enumerate(r):
            if ch != '.':
                v = int(ch) / 3
                o[TOP + 5 + j][ax + i] = tuple(round(SILVER_MID[k] + (WHITE[k] - SILVER_MID[k]) * v) for k in range(3)) + (255,)


def glow(o, shift=0):
    """Screen light spilling over the lid onto him: strongest right above the lid's middle, fading upward and to
    the sides, blended into what is there (no flat stripe). Plus cool light under the chin."""
    cx = (X0 + X1) / 2 + shift
    half = (X1 - X0) / 2
    for dy, k in ((1, 0.55), (2, 0.28), (3, 0.12)):
        y = TOP - dy
        for x in range(X0 + shift, X1 + shift + 1):
            if o[y][x] == T:
                continue
            f = k * max(0.0, 1 - abs(x - cx) / half) ** 0.6
            if f < 0.04:
                continue
            c = o[y][x]
            o[y][x] = tuple(round(c[i] + (GLOW[i] - c[i]) * f) for i in range(3)) + (255,)
    for y in range(36, TOP - 3):
        for x in range(24, 38):
            if o[y][x] == SKIN and o[y + 1][x] != SKIN:
                o[y][x] = GLOW_SKIN


def dip(o, side):
    """Shoulder on that side drops 1 px (the arm presses a key behind the lid)."""
    xs = range(0, X0) if side == 'L' else range(X1 + 1, N)
    for x in xs:
        col = [o[y][x] for y in range(40, N)]
        for k, y in enumerate(range(40, N)):
            o[y][x] = col[k - 1] if k else T


def scene(head, lh=0, rh=0, lp=(), rp=(), glow_on=1, under=None, over=None, shift=0, **_):
    """Same call shape as laptop.scene: lh/rh = 1 means that hand is up, so the other side presses."""
    o = copy.deepcopy(body)
    render_head(o, **head)
    if under:
        under(o)
    if lp:
        dip(o, 'L')
    if rp:
        dip(o, 'R')
    lid(o, shift)
    if glow_on:
        glow(o, shift)
    if over:
        over(o)
    return o
