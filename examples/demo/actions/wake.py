"""Wake: from the sleep pose the lids open slowly, a stretch lifts the shoulders and the head 1 px, a blink, then idle."""

from pixme.sdk import Action, Frame, lag


def face(s, lids):
    skin = s.color(30, 33, expect="#F0E6DD")
    f = s.base.copy()
    for x0, lash in ((19, 20), (34, 34)):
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
    # The shoulders up 1 px. The hoodie below the Touch Bar crop (row 48 on) stays, so no pixel leaves the visible box.
    chest, _ = body.split(s.rows(0, 49))
    risen = Frame.stack(body, chest.shift(0, -1))

    def pose(lids, dy, hair_dy, shoulders_up):
        head, _ = face(s, lids).split((0, 0, 61, 40), (26, 40, 11, 1), (28, 41, 6, 1))
        crown, rest = head.split(s.rows(0, 9))
        hair = crown.shift(0, hair_dy - dy, fill=hair_dy < dy).shift(0, dy)
        return Frame.stack(risen if shoulders_up else body, rest.shift(0, dy), hair)

    #       lids, head dy, shoulders up, ms
    keys = [
        ("closed", 1, False, 400),  # the sleep pose
        ("half", 1, False, 160),  # heavy lids
        ("closed", 1, False, 120),
        ("half", 1, False, 200),
        ("open", 1, False, 200),
        ("closed", 0, True, 120),  # stretch: the shoulders, then the head, go up
        ("closed", -1, True, 450),
        ("half", 0, False, 120),
        ("open", 0, False, 250),
        ("half", 0, False, 50),  # blink
        ("closed", 0, False, 70),
        ("half", 0, False, 50),
        ("open", 0, False, 200),
    ]
    a = Action("wake", notes="Wake: lids open slowly, a stretch lifts the shoulders and head 1 px, a blink, then the idle pose.")
    # A one-shot must start on the base; the shortest frame keeps the flash of open eyes after sleep brief.
    a.hold(s.base, 40)
    hair = lag([(0, dy) for _, dy, _, _ in keys], start=(0, 1))  # the crown starts where sleep left it
    for (lids, dy, up, ms), (_, hair_dy) in zip(keys, hair, strict=True):
        a.hold(pose(lids, dy, hair_dy, up), ms)
    return a
