"""Look (waiting): the eyes look left and the head leans 1 px after them, then right, back to centre, and a blink."""

from pixme.sdk import Action, Frame, lag

EYES = [(19, 20, 22), (34, 34, 36)]  # per eye: x of the 9 px eye box, of the 8 px lash line (row 24), of the 4 x 3 iris


def face(s, iris=0, lids="open"):
    skin = s.color(30, 33, expect="#F0E6DD")
    f = s.base.copy()
    for x0, lash, ix in EYES:
        if iris:  # move the iris; the cells it leaves become eye white (rows 25, 26) or skin (row 27)
            f.fill((ix, 25, 4, 1), s.color(21, 25, expect="#D1D2D1")).fill((ix, 26, 4, 1), s.color(20, 26, expect="#F5F8F8"))
            f.fill((ix, 27, 4, 1), skin).paste(s.base, (ix, 25, 4, 3), dx=iris)
        if lids == "half":  # upper lid down 1 row
            f.paste(s.base, (lash, 24, 8, 1), dy=1).fill((lash, 24, 8, 1), skin)
        if lids == "closed":  # skin, the lash line curved down onto the lower lid, a lid shade above its middle
            m = x0 + 4
            f.fill((x0, 24, 9, 4), skin).fill((m - 2, 27, 5, 1), s.color(20, 24)).fill((m - 2, 26, 5, 1), s.color(29, 25))
            f.fill((m - 4, 26, 2, 1), s.color(21, 24)).fill((m + 3, 26, 2, 1), s.color(21, 24))
    return f


def build(s):
    _, body = s.base.split((0, 0, 61, 40), (26, 40, 11, 1), (28, 41, 6, 1))
    body.backfill(s.hints["neck"], from_row=42)  # the neck behind the head, so a moved head leaves no hole

    def pose(f, dx, hair_dx):
        head, _ = f.split((0, 0, 61, 40), (26, 40, 11, 1), (28, 41, 6, 1))
        crown, rest = head.split(s.rows(0, 9))
        return Frame.stack(body, rest.shift(dx, 0), crown.shift(hair_dx, 0))

    #       head dx, iris, lids, ms
    keys = [
        (0, 0, "open", 700),
        (0, -1, "open", 60),  # the eyes go first
        (0, -2, "open", 80),
        (-1, -2, "open", 110),  # the head leans after them
        (-1, -2, "open", 700),
        (0, 0, "open", 70),
        (0, 2, "open", 70),
        (1, 2, "open", 110),
        (1, 2, "open", 700),
        (1, 1, "open", 60),
        (0, 0, "open", 100),
        (0, 0, "open", 400),
        (0, 0, "half", 50),  # blink
        (0, 0, "closed", 70),
        (0, 0, "half", 50),
    ]
    a = Action("look", loop=True, notes="Waiting: eyes look left, the head leans 1 px after them, then right, back to centre and a blink.")
    for (dx, iris, lids, ms), (hair_dx, _) in zip(keys, lag([(dx, 0) for dx, *_ in keys], loop=True), strict=True):
        a.hold(pose(face(s, iris, lids), dx, hair_dx), ms)
    return a
