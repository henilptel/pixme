"""Eyes close into happy arcs with a wide open smile and stronger blush, a 1 px dip and hop with squash and stretch and the hair a frame late, gold and white confetti bursts and flutters down; back to idle."""

from _expr import compose, face

from pixme.sdk import Action

# Confetti: 2 px pieces that flip (wide / tall) each frame. Burst at the apex, arc out, flutter down.
GOLD = "#FFC83D"  # accent
PATHS = [
    (GOLD, [(24, 3), (20, 1), (16, 0), (13, 1), (11, 3), (10, 6), (9, 10), (8, 14), (9, 18)]),
    ("white", [(21, 6), (17, 5), (13, 5), (10, 7), (8, 10), (7, 13), (8, 17), (7, 21), (6, 25)]),
    ("white", [(36, 2), (40, 0), (44, 0), (47, 1), (49, 3), (50, 6), (51, 10), (50, 14), (51, 18)]),
    (GOLD, [(39, 5), (43, 4), (47, 5), (49, 7), (51, 10), (52, 14), (51, 18), (52, 22), (51, 26)]),
    (GOLD, [(30, 1), (28, 0), (26, 0), (24, 1)]),
]


def confetti(s, f, t):
    """Step ``t`` of the confetti, drawn behind the sprite: the pieces burst out from behind the head."""
    if t < 0:
        return
    for col, path in PATHS:
        if t < len(path):
            x, y = path[t]
            for px, py in ((x, y), (x + 1, y) if t % 2 == 0 else (x, y + 1)):
                if f[px, py][3] == 0:
                    f.put(px, py, s.color(20, 26, "#F5F8F8") if col == "white" else col, "behind")


def build(s):
    a = Action("celebrate", loop=False, notes=__doc__.strip())
    joy = face(s, "happy", "grin", 2)
    # (face, body dy, head dy, hair dy, ms, confetti step)
    keys = [
        (s.base, 0, 0, 0, 100, -1),
        (face(s, "happy", "grin0", 2), 1, 0, 1, 120, -1),  # anticipation: dip 1 px, hair squashes, eyes squeeze shut
        (joy, 0, -1, 1, 60, -1),  # launch: neck stretches 1 px, hair drags
        (joy, -1, 0, 0, 100, 0),  # apex (crown on row 0, never above), confetti bursts
        (joy, -1, 0, 0, 110, 1),  # hang
        (joy, 0, 0, -1, 70, 2),  # fall: hair trails up
        (joy, 0, 1, 1, 90, 3),  # land: head squashes 1 px into the collar, hair keeps going
        (joy, 0, 0, -1, 90, 4),  # rebound: hair springs back
        (joy, 0, 0, 0, 110, 5),
        (joy, 0, 0, 0, 110, 6),
        (joy, 0, 0, 0, 120, 7),
        (joy, 0, 0, 0, 140, 8),
        (face(s, mouth="smile", blush=1), 0, 0, 0, 260, -1),  # eyes open, closed smile
        (s.base, 0, 0, 0, 200, -1),
    ]
    for f, by, hy, hair, ms, t in keys:
        c = compose(f, head=(0, hy), hair=(0, hair), by=by)
        confetti(s, c, t)
        a.hold(c, ms)
    return a
