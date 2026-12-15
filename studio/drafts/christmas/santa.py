"""santa: in a Santa hat and coat, a jolly "ho ho ho": a smile and a blink, then three laughing bounces (laugh's face and
bounce) with the pompom swinging a beat behind, then back to the smile. A loop: the hat stays on."""

from _react_px import face, pose
from _xmas import santa_coat, santa_hat
from pixme.sdk import Action

NOTES = (
    "Santa: in a Santa hat and red coat with a fur collar he smiles and blinks, then laughs ho ho ho in three "
    "bounces with the pompom swinging a beat behind, and settles back to the smile."
)


def build(s):
    a = Action("santa", loop=True, notes=NOTES, outfits=["santa"])
    smile = face(s, mouth=("celebrate", 12))
    blink = face(s, eyes=("idle", 2), mouth=("celebrate", 12))
    ho = face(s, eyes=("celebrate", 3), mouth=("celebrate", 3), cheeks=("celebrate", 3))  # laugh's arcs, open mouth
    happy = face(s, eyes=("approved", 4), mouth=("approved", 4), cheeks=("celebrate", 3))
    # (face, head y, body y, crown y, pompom sway, ms). The hat rides on the crown, so it lands with the hair, late.
    for f, hy, by, cy, sway, ms in [
        (smile, 0, 0, 0, 0, 700),
        (blink, 0, 0, 0, 0, 90),
        (smile, 0, 0, 0, 0, 500),
        (ho, 0, -1, 0, 0, 80),  # ho: shoulders up first
        (ho, -1, -1, 0, -1, 110),
        (ho, 0, 0, -1, 1, 90),  # ho
        (ho, -1, -1, 0, -1, 110),
        (ho, 0, 0, -1, 1, 90),  # ho
        (ho, -1, -1, 0, -1, 130),
        (happy, 0, 0, -1, 1, 160),
        (happy, 0, 0, 0, 0, 420),
        (smile, 0, 0, 0, 1, 160),  # the pompom settles
        (smile, 0, 0, 0, 0, 400),
    ]:
        a.hold(santa_hat(santa_coat(pose(f, 0, hy, (0, cy), by), by), sway, cy), ms)
    return a
