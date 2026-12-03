"""Nod (yes): chin up 1 px, down 2 px, back, a smaller 1 px nod, settle. The crown of the hair lands a frame late."""

from pixme.sdk import Action, Frame, lag


def half_lids(s):
    """Upper lids down 1 row: the eyes follow the nod down."""
    f = s.base.copy()
    for x in (20, 34):
        f.paste(s.base, (x, 24, 8, 1), dy=1).fill((x, 24, 8, 1), s.color(30, 33, expect="#F0E6DD"))
    return f


def build(s):
    _, body = s.base.split((0, 0, 61, 40), (26, 40, 11, 1), (28, 41, 6, 1))
    body.backfill(s.hints["neck"], from_row=42)  # the neck behind the head, so a moved head leaves no hole

    def pose(face, dy, hair_dy):
        head, _ = face.split((0, 0, 61, 40), (26, 40, 11, 1), (28, 41, 6, 1))
        crown, rest = head.split(s.rows(0, 9))
        # a crown left above the head stretches its last row into the gap; one left below simply covers
        hair = crown.shift(0, hair_dy - dy, fill=hair_dy < dy).shift(0, dy)
        return Frame.stack(body, rest.shift(0, dy), hair)

    open_, half = s.base, half_lids(s)
    #        face   head dy  ms
    keys = [
        (open_, -1, 100),  # anticipation: chin up
        (open_, 0, 60),
        (open_, 1, 60),
        (half, 2, 200),  # down, the eyes follow
        (open_, 1, 80),
        (open_, 0, 90),
        (open_, 1, 100),
        (half, 1, 110),  # a smaller second nod
        (open_, 0, 100),
        (open_, 0, 160),  # settle; the crown lands
    ]
    a = Action("nod", notes="Yes nod: chin up 1 px, down 2 px, back, a smaller 1 px nod, settle; the crown of the hair lands a frame late.")
    a.hold(s.base, 60)
    for (face, dy, ms), (_, hair_dy) in zip(keys, lag([(0, dy) for _, dy, _ in keys]), strict=True):
        a.hold(pose(face, dy, hair_dy), ms)
    return a
