"""Nod (yes): chin up 1 px, down 2 px, back, a smaller 1 px nod, settle. The crown of the hair lands a frame late."""

from _face import HALF, face, pose
from pixme.sdk import Action, lag

NOTES = "Yes nod: chin up 1 px, down 2 px, back, a smaller 1 px nod, settle; the crown of the hair lands a frame late."


def build(s):
    open_, half = s.base, face(s, HALF)  # half lids: the eyes follow the nod down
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
    a = Action("nod", notes=NOTES)
    a.hold(s.base, 60)
    for (f, dy, ms), hair in zip(keys, lag([(0, dy) for _, dy, _ in keys]), strict=True):
        a.hold(pose(s, f, dy=dy, hair=hair), ms)
    return a
