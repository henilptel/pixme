"""Idle: the shoulders rise 1 px every 2.6 s and the eyes blink every 2.4-2.8 s.

The second blink lands mid-breath, so the loop does not feel mechanical.
"""

from pixme.sdk import Action, Frame

EYES = [(19, 20), (34, 34)]  # per eye: x of the 9 px lid, x of the 8 px lash line (row 24)


def half(s, f):
    """Upper lids down 1 row: the lash line moves to row 25."""
    for lid, lash in EYES:
        f.paste(s.base, (lash, 24, 8, 1), dy=1).fill((lid, 24, 9, 1), s.color(30, 33))
    return f


def closed(s, f):
    """Lids shut: skin over the eye, the lash line on row 26."""
    skin = s.color(30, 33)
    for lid, lash in EYES:
        f.fill((lid, 24, 9, 1), skin).fill((lash, 25, 8, 1), skin).fill((lid, 27, 9, 1), skin)
        f.paste(s.base, (lash, 24, 8, 1), dy=2)
    return f


def breathe(s, f):
    """The shoulders (rows 40-48) rise 1 px under the head, so the neck shortens.

    The hoodie below the Touch Bar crop (row 48 on) stays put: moving it would put new pixels outside the visible box.
    """
    head, body = f.split(s.rows(0, 40))
    chest, _ = f.split(s.rows(40, 49))
    return Frame.stack(body, chest.shift(0, -1), head)


def build(s):
    s.color(30, 33, expect="#F0E6DD")  # skin
    rest, up = s.base, breathe(s, s.base.copy())
    a = Action("idle", loop=True, notes="Neutral face: shoulders rise 1 px every 2.6 s, eyes blink every 2.4-2.8 s.")
    a.hold(rest, 900)
    a.hold(half(s, rest.copy()), 50).hold(closed(s, rest.copy()), 90).hold(half(s, rest.copy()), 60)
    a.hold(rest, 300).hold(up, 1300).hold(rest, 1300).hold(up, 100)
    a.hold(breathe(s, half(s, rest.copy())), 50).hold(breathe(s, closed(s, rest.copy())), 90).hold(breathe(s, half(s, rest.copy())), 60)
    a.hold(up, 1000)
    return a
