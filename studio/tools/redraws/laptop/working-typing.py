# Action working-typing. Sibling of working.py on the same laptop: fast typing bursts (hands alternate every
# 60-70 ms, the shoulders and eyes run along the line), a pause to read, a glance up at the screen top with a blink,
# then a second, shorter burst with pressed lips.
from laptop2 import *

L1, L2, R1, R2 = (5, 7), (1, 3), (1, 3), (5, 7)     # two finger pairs per hand: index+middle, ring+little
D = dict(eye='down')
seq = []


def burst(dxs, mouth='flat', dip=None):
    for i, dx in enumerate(dxs):
        left = i % 2 == 0
        pair = (L1 if i % 4 < 2 else L2) if left else (R1 if i % 4 < 2 else R2)
        seq.append((70 if left else 60, dict(D, dx=dx, mouth=mouth, hy=1 if dip and i in dip else 0),
                    0 if left else 1, 1 if left else 0, pair if left else (), () if left else pair))


burst([-1, -1, -1, 0, 0, 0, 1, 1], dip=(3, 4))                     # burst 1: the eyes follow the caret, 1 px nod
seq.append((340, dict(D, dx=1), 0, 0, (), ()))                     # pause: read the line back
seq.append((90, dict(eye='open', dx=0, hy=-1), 0, 0, (), ()))      # glance up the screen
seq.append((260, dict(eye='open', dx=0, hy=-1), 0, 0, (), ()))
seq.append((80, dict(eye='closed', hy=-1), 0, 0, (), ()))          # blink
seq.append((110, dict(D, dx=-1, mouth='press'), 0, 0, (), ()))
burst([-1, -1, 0, 0, 1, 1], mouth='press')                         # burst 2: shorter, lips pressed
seq.append((300, dict(D, dx=1, mouth='press'), 1, 1, (), ()))      # hands hover, think
heads = with_hair([s[1] for s in seq])
frames = [(scene(h, lh=lh, rh=rh, lp=lp, rp=rp), ms) for (ms, _, lh, rh, lp, rp), h in zip(seq, heads)]
write('working-typing', frames, "Typing on a MacBook seen from behind, low in front of the chest: the hands tap keys in fast alternating bursts while the eyes follow the caret, a 1 px nod, a pause to read, a glance up with a blink, then a shorter burst with pressed lips and a hover.")
