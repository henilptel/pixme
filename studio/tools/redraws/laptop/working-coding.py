# Action working-coding. The laptop scene of working.py plus Clawd, the Claude Code mascot, standing on the lid's top
# right corner, off his face. It types along with its little arms, bobs, crouches, hops with a code sparkle,
# lands; he glances at it and smiles, it looks back; a blink each, then back to work.
from laptop2 import *

C, CD, CL = accent(0xD97757), accent(0xB85C3F), accent(0xE8957A)   # Clawd orange: body, shade, lit top
INKC = {'C': C, 'd': CD, 'l': CL, 'e': OUTL}


FACE = {SKIN, LIGHT, HI, SH1, SH2, SH3, SH4, BLUSH, LIP, OUTL, WHITE, WHITE_SH}


def put_c(o, x, y, c):
    assert not (y <= 41 and o[y][x] in FACE and 18 <= x <= 41), ('Clawd on the face', x, y)
    o[y][x] = c


def clawd(x, y, arms=0, eyes=0, blink=False, squash=False, tuck=False):
    """Clawd, the Claude Code mascot: a chunky orange block, two tall dark eyes, arm nubs, four short legs.
    Body 10 x 5 at x+1...x+10, rows y...y+4; arm nubs at x and x+11; legs on rows y+5...y+6."""
    def f(o):
        h = 4 if squash else 5
        top = y + 5 - h
        for j in range(h):
            for i in range(10):
                c = CL if j == 0 else CD if (j == h - 1 or i == 9) else C
                put_c(o, x + 1 + i, top + j, c)
        for ex in (x + 3 + eyes, x + 8 + eyes):
            put_c(o, ex, top + 1, OUTL)
            if not blink:
                put_c(o, ex, top + 2, OUTL)
        la, ra = arms if isinstance(arms, tuple) else (arms, arms)
        for ax, a in ((x, la), (x + 11, ra)):
            put_c(o, ax, top + 2 + a, C)
            put_c(o, ax, top + 3 + a, CD)
        if not tuck:
            for lx in (x + 2, x + 4, x + 7, x + 9):
                put_c(o, lx, y + 5, CD)
                put_c(o, lx, y + 6, CD)
    return f


def sparkle(x, y, size):
    def f(o):
        pts = {1: [(0, 0)], 2: [(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)],
               3: [(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (-2, 0), (2, 0), (0, -2), (0, 2)]}[size]
        for dx, dy in pts:
            o[y + dy][x + dx] = WHITE if (dx, dy) == (0, 0) else CL
    return f


def both(*fs):
    def f(o):
        for g in fs:
            g(o)
    return f


CX, CY = 43, 38          # Clawd stands on the lid top edge at the right, clear of the face
L_TAP, R_TAP = (5, 7), (1, 3)
D = dict(eye='down', mouth='press')
# (ms, head, left, right, clawd fx)
seq = [
    (110, dict(D, dx=-1), 'tap', 'up',   clawd(CX, CY, arms=1)),
    (90,  dict(D, dx=-1), 'up', 'tap',   clawd(CX, CY, arms=-1)),
    (110, dict(D, dx=0),  'tap', 'up',   clawd(CX, CY, arms=1)),
    (90,  dict(D, dx=0),  'up', 'tap',   clawd(CX, CY, arms=-1)),
    (110, dict(D, dx=1),  'tap', 'up',   clawd(CX, CY, arms=1)),
    (90,  dict(D, dx=1),  'up', 'tap',   clawd(CX, CY, arms=-1)),
    (160, dict(D, dx=1),  'rest', 'rest', clawd(CX, CY, squash=True, arms=1)),                 # crouch
    (80,  dict(D, dx=1),  'rest', 'rest', both(clawd(CX, CY - 1, arms=(0, -1), tuck=True), sparkle(57, 33, 1))),   # hop
    (110, dict(eye='open', dx=1, mouth='flat'), 'rest', 'rest',
          both(clawd(CX, CY - 2, arms=(0, -1), tuck=True), sparkle(57, 33, 3))),                    # top; he looks
    (80,  dict(eye='open', dx=1, mouth='smile'), 'rest', 'rest',
          both(clawd(CX, CY - 1, arms=-1), sparkle(57, 33, 2))),
    (90,  dict(eye='open', dx=1, mouth='smile'), 'rest', 'rest', clawd(CX, CY, squash=True)),  # land
    (420, dict(eye='open', dx=1, mouth='smile', blush=True), 'rest', 'rest', clawd(CX, CY, eyes=-1)),   # look at each other
    (80,  dict(eye='closed', mouth='smile', blush=True), 'rest', 'rest', clawd(CX, CY, eyes=-1)),       # his blink
    (140, dict(D, dx=-1), 'rest', 'rest', clawd(CX, CY)),                                     # back to work
    (110, dict(D, dx=-1), 'tap', 'up',   clawd(CX, CY, arms=1, blink=True)),                  # its blink
    (90,  dict(D, dx=-1), 'up', 'tap',   clawd(CX, CY, arms=-1)),
]
heads = with_hair([s[1] for s in seq])
frames = []
for (ms, _, lh, rh, fx), head in zip(seq, heads):
    g = scene(head, lh=1 if lh == 'up' else 0, rh=1 if rh == 'up' else 0,
              lp=L_TAP if lh == 'tap' else (), rp=R_TAP if rh == 'tap' else (), over=fx)
    frames.append((g, ms))
write('working-coding', frames, "Coding with Clawd: he types on the MacBook while the little orange Claude Code mascot sits on the lid's corner typing along; it crouches and hops with a code sparkle, he glances at it and smiles, they look at each other, a blink each, back to work.")
