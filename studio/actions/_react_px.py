"""The reactions' composer (angry, cool, cry, eye-roll, failed, idea, laugh, love, peek, shush, thumbs-up).

Every new face is put together from pixels the sprite already has: boxes of a finished pose's face (eyes, mouth,
cheeks) pasted onto the base, with the pose moved back first so its head lines up with the base's (``aligned``).
New pixels only for props and effects. Every pixel keeps or states its tag (see pixme.parts).

The frame is _rig.compose with this family's own body layer: the neck (row 42) repeated up behind the head from
row 36, not 38, and the body taken from the face picture itself (or from ``body``: props drawn on the body).
"""

from _rig import N, compose, is_head

from pixme.sdk import CLEAR

SKIN, LIGHT, HI, CREASE = "#F0E6DD", "#F3EAE4", "#F9F4EE", "#D9C7BF"
OUTL, LASH, WHITE, WHITE_SH = "#101B1C", "#030304", "#F5F8F8", "#D1D2D1"
LIP, LIP_LIGHT, MOUTH_IN = "#988174", "#9E8679", "#472D29"
BLUSH2, TEAR, RED, DARK_RED = "#E5B6B0", "#9CD3F0", "#D9452B", "#8E2418"
G_LIGHT = "#727272"

# Boxes (x, y, w, h) on the unmoved face.
EYES = (18, 21, 26, 8)  # brows (row 22) to the lower lids (row 27), both eyes
MOUTH = (24, 32, 14, 7)
CHEEKS = (14, 28, 34, 4)

# A lead-in hold shifts play order by one: these borrowed actions start with the base held 80 ms.
LEAD_IN = {"alert", "glance-left", "glance-right"}


def borrowed(s, action, i):
    """Pose ``i`` of a finished action, numbered as tools/pose.py numbers it (its unique poses). For the actions
    borrowed here the first frames play the poses in order, so pose i is play frame i (after any lead-in)."""
    return s.pose(action, i + (action in LEAD_IN))


def aligned(s, action, i):
    """Pose i of action moved back so its head sits where the base's does (many key poses move the head 1-2 px).
    Matches the hair and forehead (rows 10-20, x 12-50); the first best (dx, dy) wins ties."""
    f, b = borrowed(s, action, i), s.base
    best = min(
        (sum(f[x + dx, y + dy] != b[x, y] for y in range(10, 21) for x in range(12, 50)), dx, dy)
        for dx in range(-3, 4)
        for dy in range(-3, 4)
    )
    return f.shift(-best[1], -best[2])


def face(s, eyes=None, mouth=None, cheeks=None):
    """The base with parts borrowed from finished poses: each argument is (action, pose) or None for the base's."""
    f = s.base.copy()
    for spec, box in ((cheeks, CHEEKS), (eyes, EYES), (mouth, MOUTH)):
        if spec:
            f.paste(aligned(s, *spec), box)
    return f


def side(x):
    """0 for the picture's left half, 1 for the right (x 28 is the strand between the eyes)."""
    return 0 if x <= 30 else 1


def put(f, pts, c, part, extra=None):
    """Set the points (those on the canvas) to colour c as ``part``; extra defaults to the side for an eye or brow."""
    for x, y in pts:
        if 0 <= x < N and 0 <= y < N:
            f.put(x, y, c, part, extra=side(x) if extra is None and part in ("eye", "brow") else extra or 0)
    return f


def stamp(f, rows, x0, y0, ink, part, extra=None):
    """ASCII art at (x0, y0), clipped to the canvas; characters not in ink are see-through."""
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch in ink:
                put(f, [(x0 + i, y0 + j)], ink[ch], part, extra)
    return f


def body_of(img):
    """img without the head, the neck (row 42) repeated up behind it from row 36: a moved head leaves no hole."""
    b = img.copy()
    for y in range(42):
        for x in range(N):
            if is_head(x, y):
                b.put(x, y, CLEAR)
    return b.backfill((25, 36, 12, 6), 42)


def pose(f, hx=0, hy=0, hair=None, by=0, body=None):
    """The face picture f with its head moved (hx, hy), the crown at ``hair`` (default with the head) and the body
    (of ``body``, default f) moved down by ``by``."""
    return compose(f, body_of(body or f), hx, hy, hair, by)
