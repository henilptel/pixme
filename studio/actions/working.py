"""Busy working on a MacBook seen from behind: eyes down on the screen and lips pressed, the hands tap keys in turn as
the eyes run along the line, a 1 px nod, one glance up with a blink, and a small loading ring spins at the top
right."""

from _laptop import GLOW, SILVER, SILVER_HI, heads, scene

from pixme.sdk import Action

RING = [(1, 0), (2, 0), (3, 1), (3, 2), (2, 3), (1, 3), (0, 2), (0, 1)]


def spinner(step):
    """The loading ring at the top right (the accent): its head at ``step``, a fading tail behind."""

    def draw(f):
        for k, (x, y) in enumerate(RING):
            age = (step - k) % 8
            c = GLOW if age == 0 else SILVER_HI if age == 1 else SILVER if age == 2 else "#5B595A"
            f.put(49 + x, 1 + y, c, "effect")

    return draw


# (ms, head, left / right hand: "tap" (that shoulder dips) | "up" | "rest")
SEQ = [
    (100, dict(eye="down", dx=-1, mouth="press"), "tap", "up"),
    (90, dict(eye="down", dx=-1, mouth="press"), "up", "tap"),
    (100, dict(eye="down", dx=0, mouth="press"), "tap", "up"),
    (90, dict(eye="down", dx=0, mouth="press", hy=1), "up", "tap"),
    (100, dict(eye="down", dx=0, mouth="press", hy=1), "tap", "up"),
    (90, dict(eye="down", dx=1, mouth="press"), "up", "tap"),
    (100, dict(eye="down", dx=1, mouth="press"), "tap", "up"),
    (320, dict(eye="down", dx=1, mouth="press"), "rest", "rest"),  # a pause: read the line back
    (90, dict(eye="open", mouth="flat", hy=-1), "rest", "rest"),  # glance up at the viewer
    (380, dict(eye="open", mouth="flat", hy=-1), "rest", "rest"),
    (80, dict(eye="closed", mouth="flat", hy=-1), "rest", "rest"),  # blink
    (140, dict(eye="down", dx=-1, mouth="press"), "rest", "rest"),  # back down to the line start
    (100, dict(eye="down", dx=-1, mouth="press"), "tap", "up"),
    (90, dict(eye="down", dx=-1, mouth="press"), "up", "tap"),
    (100, dict(eye="down", dx=0, mouth="press"), "tap", "up"),
    (90, dict(eye="down", dx=0, mouth="press"), "up", "tap"),
]


def build(s):
    a = Action("working", loop=True, notes=" ".join(__doc__.split()))
    for i, (f, (ms, _, lh, rh)) in enumerate(zip(heads(s, [q[1] for q in SEQ]), SEQ, strict=True)):
        a.hold(scene(f, lh == "tap", rh == "tap", spinner(i % 8)), ms)
    return a
