# working: the general "busy working" loop on the MacBook (see laptop.py): eyes down on the screen, lips pressed,
# both hands tap keys in turn, the eyes run along the line, a 1 px nod,
# one glance up at the viewer with a blink, back down. A small loading ring spins at the top right (the accent).
from laptop2 import *

RING = [(1, 0), (2, 0), (3, 1), (3, 2), (2, 3), (1, 3), (0, 2), (0, 1)]


def spinner(step):
    def f(o):
        for k, (x, y) in enumerate(RING):
            age = (step - k) % 8
            o[1 + y][49 + x] = GLOW if age == 0 else SILVER_HI if age == 1 else SILVER if age == 2 else G_SH
    return f


L_TAP, R_TAP = (5, 7), (1, 3)      # index + middle (the inner fingers) press
# (ms, head, left/right: 'tap' | 'up' | 'rest', glow)
seq = [
    (100, dict(eye='down', dx=-1, mouth='press'), 'tap', 'up', 1),
    (90,  dict(eye='down', dx=-1, mouth='press'), 'up', 'tap', 1),
    (100, dict(eye='down', dx=0, mouth='press'), 'tap', 'up', 1),
    (90,  dict(eye='down', dx=0, mouth='press', hy=1), 'up', 'tap', 1),
    (100, dict(eye='down', dx=0, mouth='press', hy=1), 'tap', 'up', 1),
    (90,  dict(eye='down', dx=1, mouth='press'), 'up', 'tap', 1),
    (100, dict(eye='down', dx=1, mouth='press'), 'tap', 'up', 1),
    (320, dict(eye='down', dx=1, mouth='press'), 'rest', 'rest', 1),     # a pause: read the line back
    (90,  dict(eye='open', mouth='flat', hy=-1), 'rest', 'rest', 1),       # glance up at the viewer
    (380, dict(eye='open', mouth='flat', hy=-1), 'rest', 'rest', 1),
    (80,  dict(eye='closed', mouth='flat', hy=-1), 'rest', 'rest', 1),     # blink
    (140, dict(eye='down', dx=-1, mouth='press'), 'rest', 'rest', 1),       # back down to the line start
    (100, dict(eye='down', dx=-1, mouth='press'), 'tap', 'up', 1),
    (90,  dict(eye='down', dx=-1, mouth='press'), 'up', 'tap', 1),
    (100, dict(eye='down', dx=0, mouth='press'), 'tap', 'up', 1),
    (90,  dict(eye='down', dx=0, mouth='press'), 'up', 'tap', 1),
]
heads = with_hair([s[1] for s in seq])
frames = []
for i, ((ms, _, lh, rh, glow), head) in enumerate(zip(seq, heads)):
    g = scene(head, lh=1 if lh == 'up' else 0, rh=1 if rh == 'up' else 0,
              lp=L_TAP if lh == 'tap' else (), rp=R_TAP if rh == 'tap' else (), glow_on=glow, over=spinner(i % 8))
    frames.append((g, ms))
write('working', frames, "Busy working on a MacBook seen from behind: eyes down on the screen and lips pressed, the hands tap keys in turn as the eyes run along the line, a 1 px nod, one glance up with a blink, and a small loading ring spins at the top right.")
