"""Eyes snap wide with small pupils and white above them and a 1 px startle, a sweat drop forms at the right temple and slides down beside the face on an arc, then the face settles."""

from _expr import compose

from pixme.sdk import Action

EYES = [(20, 0), (34, 1)]  # each eye's interior x ex-ex+7 (rel 0-7), side
BLUE = "#7CC8F5"  # accent: the sweat drop


def white_at(s, ex, rel, y):
    """The eye's own white at that spot (rows 25-26 at the corners), else a plain white."""
    if (rel <= 1 or rel >= 6) and y in (25, 26):
        return s.base[ex + rel, y]
    return s.color(21, 25, "#D1D2D1") if y == 25 else s.color(20, 26, "#F5F8F8")


def eyes_wide(s, f):
    """Wide, alarmed: whites open down to row 27, the iris shrinks to a 2 x 2 pupil in the middle."""
    dark, mid = s.color(23, 25, "#352218"), s.color(23, 26, "#513423")
    for ex, side in EYES:
        for rel in range(8):
            f.put(ex + rel, 25, white_at(s, ex, rel, 25), "eye", extra=side)
            f.put(ex + rel, 26, white_at(s, ex, rel, 26), "eye", extra=side)
            f.put(ex + rel, 27, s.color(20, 26) if 1 <= rel <= 6 else s.color(30, 33), "eye", extra=side)
        for x, y, c in ((3, 26, dark), (4, 26, dark), (3, 27, mid), (4, 27, dark)):
            f.put(ex + x, y, c, "eye", extra=side)


def eyes_down(s, f):
    """Lid lowered one row: lash at 25, the iris's bottom half at 26-27."""
    for ex, side in EYES:
        for rel in range(8):
            f.put(ex + rel, 25, s.base[ex + rel, 24], "eye", extra=side)
            f.put(ex + rel, 24, s.color(30, 33), "eye", extra=side)
            f.put(ex + rel, 26, white_at(s, ex, rel, 26), "eye", extra=side)
            f.put(ex + rel, 27, s.color(30, 33), "eye", extra=side)
        for j in range(4):
            f.put(ex + 2 + j, 26, s.base[ex + 2 + j, 26], "eye", extra=side)
            f.put(ex + 2 + j, 27, s.base[ex + 2 + j, 27], "eye", extra=side)


def worry(s, f):
    """A small worried mouth (base: row 35, x 28-33)."""
    f.fill((27, 34, 8, 3), s.color(30, 33), "mouth")
    lip, light = s.color(29, 35, "#988174"), s.color(28, 35, "#9E8679")
    for x, y, c in ((29, 36, light), (30, 35, lip), (31, 35, lip), (32, 36, light)):
        f.put(x, y, c, "mouth")


def drop(s, f, x, y, size):
    """The sweat drop (3 x 3, point up, catch-light top left); size 1: thinning out."""
    if size == 1:
        f.stamp(x, y, ["...", ".#.", ".#."], {"#": BLUE}, part="effect")
    else:
        f.stamp(x, y, [".#.", "h##", "###"], {"#": BLUE, "h": s.color(22, 25, "#FBFCFD")}, part="effect")


def build(s):
    a = Action("alert", loop=False, notes=__doc__.strip())
    wide_flat = s.base.copy()
    eyes_wide(s, wide_flat)
    wide = wide_flat.copy()
    worry(s, wide)
    down = s.base.copy()
    eyes_down(s, down)
    a.hold(s.base, 80)  # a beat of rest before the move
    a.hold(compose(wide, head=(0, -1), hair=(0, 1), chin=False), 70)  # startle: head up, hair lags
    a.hold(compose(wide, hair=(0, -1), chin=False), 80)  # head back, hair follows through
    # the drop forms at the temple, holds, then slides down beside the face on an arc, speeding up, and thins out
    for x, y, size, ms in [(45, 16, 1, 140), (45, 16, 3, 300), (46, 18, 3, 120), (47, 21, 3, 100), (48, 25, 3, 90),
                           (48, 30, 3, 80), (47, 34, 1, 80)]:
        f = compose(wide, chin=False)
        drop(s, f, x, y, size)
        a.hold(f, ms)
    a.hold(compose(wide_flat, chin=False), 260)
    a.hold(compose(down, chin=False), 80)  # settle through a half lid
    a.hold(s.base, 220)
    return a
