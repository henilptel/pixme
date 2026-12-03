"""Sleep: eyes shut, head drooped 1 px; a slow breath lifts the shoulders, then the head; a small z floats up and fades."""

from pixme.sdk import Action, Frame, lag

Z = ["####", "...#", "..#.", ".#..", "####"]
Z_PATH = [(49, 6, 0), (49, 5, 0), (50, 4, 0), (50, 3, 1), (50, 2, 1), (50, 1, 2), (50, 0, 2)]  # frames 1-7: top-left, fade step
BREATH = [0, 0, -1, -1, -1, -1, 0, 0, 0]  # shoulders per frame: rest, rise, hold, fall


def closed_eyes(s):
    """Lids shut: skin, the lash line curved down onto the lower lid, a lid shade above its middle."""
    f = s.base.copy()
    for x0 in (19, 34):
        m = x0 + 4
        f.fill((x0, 24, 9, 4), s.color(30, 33, expect="#F0E6DD"))
        f.fill((m - 2, 27, 5, 1), s.color(20, 24, expect="#030304")).fill((m - 2, 26, 5, 1), s.color(29, 25, expect="#E1D3CD"))
        f.fill((m - 4, 26, 2, 1), s.color(21, 24, expect="#0B0B0B")).fill((m + 3, 26, 2, 1), s.color(21, 24))
    return f


def build(s):
    head, body = closed_eyes(s).split((0, 0, 61, 40), (26, 40, 11, 1), (28, 41, 6, 1))
    body.backfill(s.hints["neck"], from_row=42)  # the neck behind the head, so a moved head leaves no hole
    crown, rest = head.split(s.rows(0, 9))
    # The shoulders up 1 px. The hoodie below the Touch Bar crop (row 48 on) stays, so no pixel leaves the visible box.
    chest, _ = body.split(s.rows(0, 49))
    risen = Frame.stack(body, chest.shift(0, -1))
    # the z fades: bright eye white, then light grey, then dark grey
    z_colors = [s.color(20, 26, expect="#F5F8F8"), s.color(33, 56, expect="#C2C2C2"), s.color(11, 56, expect="#727272")]

    # the head droops 1 px and rides the breath a frame late
    heads = [1 + BREATH[i - 1] for i in range(len(BREATH))]
    a = Action(
        "sleep",
        loop=True,
        notes="Asleep: eyes shut, head drooped 1 px, slow breath lifts the shoulders then the head, a small z floats up and fades.",
    )
    for i, (dy, (_, hair_dy)) in enumerate(zip(heads, lag([(0, dy) for dy in heads], loop=True), strict=True)):
        hair = crown.shift(0, hair_dy - dy, fill=hair_dy < dy).shift(0, dy)
        f = Frame.stack(risen if BREATH[i] else body, rest.shift(0, dy), hair)
        if 1 <= i <= 7:
            x, y, fade = Z_PATH[i - 1]
            f.stamp(x, y, Z, {"#": z_colors[fade]})
        a.hold(f, 500 if i in (0, 8) else 300)
    return a
