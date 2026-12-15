"""Typing on a MacBook seen from behind, low in front of the chest: the hands tap keys in fast alternating bursts while
the eyes follow the caret, a 1 px nod, a pause to read, a glance up with a blink, then a shorter burst with pressed
lips and a hover."""

from _laptop import heads, scene

from pixme.sdk import Action

# Sibling of working on the same laptop: fast typing bursts (hands alternate every 60-70 ms, the shoulders and eyes
# run along the line), a pause to read, a glance up at the screen top with a blink, then a second, shorter burst
# with pressed lips.
SEQ = []  # (ms, head, left presses, right presses)


def burst(dxs, mouth="flat", nod=()):
    for i, dx in enumerate(dxs):
        left = i % 2 == 0
        SEQ.append((70 if left else 60, dict(eye="down", dx=dx, mouth=mouth, hy=1 if i in nod else 0), left, not left))


burst([-1, -1, -1, 0, 0, 0, 1, 1], nod=(3, 4))  # burst 1: the eyes follow the caret, 1 px nod
SEQ += [
    (340, dict(eye="down", dx=1), False, False),  # pause: read the line back
    (90, dict(eye="open", dx=0, hy=-1), False, False),  # glance up the screen
    (260, dict(eye="open", dx=0, hy=-1), False, False),
    (80, dict(eye="closed", hy=-1), False, False),  # blink
    (110, dict(eye="down", dx=-1, mouth="press"), False, False),
]
burst([-1, -1, 0, 0, 1, 1], mouth="press")  # burst 2: shorter, lips pressed
SEQ.append((300, dict(eye="down", dx=1, mouth="press"), False, False))  # hands hover, think


def build(s):
    a = Action("working-typing", loop=True, notes=" ".join(__doc__.split()))
    for f, (ms, _, left, right) in zip(heads(s, [q[1] for q in SEQ]), SEQ, strict=True):
        a.hold(scene(f, left, right), ms)
    return a
