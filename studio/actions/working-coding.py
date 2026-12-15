"""Coding with Clawd: he types on the MacBook while the little orange Claude Code mascot sits on the lid's corner
typing along; it crouches and hops with a code sparkle, he glances at it and smiles, they look at each other, a
blink each, back to work."""

from _laptop import WHITE, heads, scene

from pixme.sdk import Action

# Clawd, the Claude Code mascot, stands on the lid's top right corner, off his face. It types along with its
# little arms, bobs, crouches, hops with a code sparkle, lands; he glances at it and smiles, it looks back; a blink
# each, then back to work.
C, CD, CL, EYE = "#D97757", "#B85C3F", "#E8957A", "#101B1C"  # Clawd orange: body, shade, lit top; its eyes


def clawd(x, y, arms=0, eyes=0, blink=False, squash=False, tuck=False):
    """A chunky orange block, two tall dark eyes, arm nubs, four short legs. Body 10 x 5 at x+1...x+10, rows
    y...y+4; arm nubs at x and x+11 (``arms``: their dy, or (left, right)); legs on rows y+5...y+6."""

    def draw(f):
        h = 4 if squash else 5
        top = y + 5 - h
        for j in range(h):
            for i in range(10):
                f.put(x + 1 + i, top + j, CL if j == 0 else CD if (j == h - 1 or i == 9) else C, "effect")
        for ex in (x + 3 + eyes, x + 8 + eyes):
            f.put(ex, top + 1, EYE, "effect")
            if not blink:
                f.put(ex, top + 2, EYE, "effect")
        la, ra = arms if isinstance(arms, tuple) else (arms, arms)
        for ax, a in ((x, la), (x + 11, ra)):
            f.put(ax, top + 2 + a, C, "effect")
            f.put(ax, top + 3 + a, CD, "effect")
        if not tuck:
            for lx in (x + 2, x + 4, x + 7, x + 9):
                f.put(lx, y + 5, CD, "effect")
                f.put(lx, y + 6, CD, "effect")

    return draw


def sparkle(x, y, size):
    """A code sparkle: a dot (1), a plus (2) or a long plus (3), white at the centre."""
    pts = {1: [(0, 0)], 2: [(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)],
           3: [(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (-2, 0), (2, 0), (0, -2), (0, 2)]}[size]

    def draw(f):
        for dx, dy in pts:
            f.put(x + dx, y + dy, WHITE if (dx, dy) == (0, 0) else CL, "effect")

    return draw


def both(*fs):
    def draw(f):
        for g in fs:
            g(f)

    return draw


CX, CY = 43, 38  # Clawd stands on the lid top edge at the right, clear of the face
D = dict(eye="down", mouth="press")
# (ms, head, left, right hand: "tap" (that shoulder dips) | "up" | "rest", Clawd)
SEQ = [
    (110, dict(D, dx=-1), "tap", "up", clawd(CX, CY, arms=1)),
    (90, dict(D, dx=-1), "up", "tap", clawd(CX, CY, arms=-1)),
    (110, dict(D, dx=0), "tap", "up", clawd(CX, CY, arms=1)),
    (90, dict(D, dx=0), "up", "tap", clawd(CX, CY, arms=-1)),
    (110, dict(D, dx=1), "tap", "up", clawd(CX, CY, arms=1)),
    (90, dict(D, dx=1), "up", "tap", clawd(CX, CY, arms=-1)),
    (160, dict(D, dx=1), "rest", "rest", clawd(CX, CY, squash=True, arms=1)),  # crouch
    (80, dict(D, dx=1), "rest", "rest", both(clawd(CX, CY - 1, arms=(0, -1), tuck=True), sparkle(57, 33, 1))),  # hop
    (110, dict(eye="open", dx=1, mouth="flat"), "rest", "rest",
     both(clawd(CX, CY - 2, arms=(0, -1), tuck=True), sparkle(57, 33, 3))),  # top; he looks
    (80, dict(eye="open", dx=1, mouth="smile"), "rest", "rest", both(clawd(CX, CY - 1, arms=-1), sparkle(57, 33, 2))),
    (90, dict(eye="open", dx=1, mouth="smile"), "rest", "rest", clawd(CX, CY, squash=True)),  # land
    # look at each other
    (420, dict(eye="open", dx=1, mouth="smile", blush=True), "rest", "rest", clawd(CX, CY, eyes=-1)),
    (80, dict(eye="closed", mouth="smile", blush=True), "rest", "rest", clawd(CX, CY, eyes=-1)),  # his blink
    (140, dict(D, dx=-1), "rest", "rest", clawd(CX, CY)),  # back to work
    (110, dict(D, dx=-1), "tap", "up", clawd(CX, CY, arms=1, blink=True)),  # its blink
    (90, dict(D, dx=-1), "up", "tap", clawd(CX, CY, arms=-1)),
]


def build(s):
    a = Action("working-coding", loop=True, notes=" ".join(__doc__.split()))
    for f, (ms, _, lh, rh, fx) in zip(heads(s, [q[1] for q in SEQ]), SEQ, strict=True):
        a.hold(scene(f, lh == "tap", rh == "tap", fx), ms)
    return a
