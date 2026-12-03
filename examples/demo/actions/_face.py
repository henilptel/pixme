"""Face parts the demo actions share: template colours, the eye templates and two ways to move the head.

Coordinates are for the demo base. An action imports them with `from _face import ...`.
"""

from pixme.sdk import Frame

# Template letters: the base colour at (x, y), checked against the hex so a changed base fails loudly.
# '.' (and any letter not here) keeps the pixel.
KEY = {
    "s": (30, 33, "#F0E6DD"),  # skin
    "p": (16, 28, "#D9C7BF"),  # skin shade
    "b": (21, 30, "#EECECA"),  # blush
    "m": (30, 35, "#988174"),  # lip
    "l": (28, 35, "#9E8679"),  # light lip
    "k": (23, 27, "#472D29"),  # dark brown: the edge of an open mouth
    "e": (18, 36, "#583A40"),  # inside the mouth
    "D": (20, 24, "#030304"),  # the darkest lash
    "d": (21, 24, "#0B0B0B"),  # dark lash
    "z": (29, 25, "#E1D3CD"),  # lid shade
    "W": (20, 26, "#F5F8F8"),  # eye white
    "y": (21, 25, "#D1D2D1"),  # shaded white
    "x": (20, 25, "#D6D6D6"),  # white at the outer corner
    "h": (22, 25, "#FBFCFD"),  # catch-light
    "1": (23, 25, "#352218"),  # iris, dark ...
    "2": (23, 26, "#513423"),
    "3": (25, 26, "#756250"),
    "4": (22, 26, "#83664D"),  # ... to light
}
BLUSH = "#E5B6B0"  # the deep blush accent

# Eye templates, rows 24-27, from the left eye's outer corner (x 19); eyes() mirrors them onto the right eye.
HALF = [".ssssssss", ".LLLLLLLL"]  # upper lid down 1 row
HALF_WIDE = ["sssssssss", ".LLLLLLLL"]  # the same, and the right eye's outer corner pixel turns skin too
SHUT = ["sssssssss", ".ssssssss", ".LLLLLLLL", "sssssssss"]  # lids shut, a straight lash line on row 26
ASLEEP = ["sssssssss", "sssssssss", "ddzzzzzdd", "ssDDDDDss"]  # the lash curves down onto the lower lid


def colors(s) -> dict:
    """The colour map for templates: KEY, plus 'L' (the lash of that column), 'r' (the brow of that column), 'B'."""
    c = {ch: s.color(x, y, expect=hexcode) for ch, (x, y, hexcode) in KEY.items()}
    c["L"] = lambda x, y: s.base[min(max(x, 20), 27) if x < 31 else min(max(x, 34), 41), 24]
    c["r"] = lambda x, y: s.base[x, 22]
    c["B"] = BLUSH
    return c


def paint(s, f, x, y, art, mirror=False):
    """Stamp a template; mirror=True flips it about the face's centre line (x 30.5)."""
    return f.stamp(x, y, art, colors(s), mirror=30.5 if mirror else None)


def eyes(s, f, art, y=24):
    """The same template on both eyes."""
    return paint(s, paint(s, f, 19, y, art), 19, y, art, mirror=True)


def face(s, eye=None, mouth=None, y=33):
    """A fresh copy of the base with an eye template on both eyes and a mouth template at (27, y)."""
    f = s.base.copy()
    if eye:
        eyes(s, f, eye)
    if mouth:
        paint(s, f, 27, y, mouth)
    return f


def pose(s, f, dx=0, dy=0, hair=(0, 0), breathe=False):
    """f's head moved by (dx, dy) over the body. The crown (rows 0-8) sits at the ``hair`` offset, so it lands a frame
    late: a crown left above the head stretches its last row into the gap, one left below simply covers.
    breathe=True: the shoulders rise 1 px under the head."""
    head, body, crown = s.layers(f, crown=9)
    if breathe:
        body = body.shift(0, -1, fill="y")  # the bottom row repeats
    hx, hy = hair
    crown = crown.shift(0, hy - dy, fill="y" if hy < dy else False).shift(hx, dy)
    return Frame.stack(body, head.shift(dx, dy), crown)


def breathe(s, f):
    """idle: the shoulders and the jaw rise 1 px under the head (rows 0-39), so the neck shortens."""
    head, body = f.split(s.rows(0, 40))
    return Frame.stack(body.shift(0, -1, fill="y"), head)  # the bottom row repeats


def bob(s, f, dx=0, dy=0, hair=(0, 0)):
    """camera, celebrate, surprised: the head moved by (dx, dy), its hair cap (rows 0-12) ``hair`` px more.

    A cap that lags down squashes 1 px, one that lags up stretches 1 px. The jaw and the neck fill differ from
    s.layers(): this head keeps the jaw's corner pixels on the body.
    """
    head, body = f.split((0, 0, 61, 40), (27, 40, 9, 1), (28, 41, 6, 1))
    # where the head leaves a gap, the neck and collar right below show through
    for box, row in [((20, 39, 7, 1), 40), ((36, 39, 6, 1), 40), ((27, 40, 1, 1), 41), ((34, 40, 2, 1), 41), ((28, 41, 6, 1), 42)]:
        body.backfill(box, from_row=row)
    hx, hy = hair
    _, rest = head.split(s.rows(0, 13))
    cap, _ = head.split(s.rows(0, 13 - hy))
    return Frame.stack(body, Frame.stack(rest, cap.shift(hx, hy)).shift(dx, dy))
