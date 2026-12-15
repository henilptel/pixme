"""santa-beard: the full Santa: hat, red coat, white beard and handlebar moustache: he smiles, blinks, then laughs ho
ho ho in three bounces (the beard bounces with the head, the pompom a beat late) and settles. A loop."""

from _react_px import face, pose
from _xmas import beard, santa_coat, santa_hat
from pixme.sdk import Action

NOTES = (
    "Santa beard: the full Santa, hat, red coat, white beard and handlebar moustache; he smiles and blinks, "
    "then laughs ho ho ho in three bounces with the beard bouncing and the pompom swinging a beat behind."
)


def build(s):
    a = Action("santa-beard", loop=True, notes=NOTES, outfits=["santa"])
    eyes = face(s)
    blink = face(s, eyes=("idle", 2))
    ho = face(s, eyes=("celebrate", 3), cheeks=("celebrate", 3))  # happy arcs; the mouth is under the beard
    # (face, head y, body y, crown y, sway, mouth open, ms)
    for f, hy, by, cy, sway, m, ms in [
        (eyes, 0, 0, 0, 0, False, 700),
        (blink, 0, 0, 0, 0, False, 90),
        (eyes, 0, 0, 0, 0, False, 500),
        (ho, 0, -1, 0, 0, True, 80),  # ho
        (ho, -1, -1, 0, -1, True, 110),
        (ho, 0, 0, -1, 1, False, 90),
        (ho, -1, -1, 0, -1, True, 110),  # ho
        (ho, 0, 0, -1, 1, False, 90),
        (ho, -1, -1, 0, -1, True, 130),  # ho
        (ho, 0, 0, -1, 1, False, 200),
        (ho, 0, 0, 0, 0, False, 400),
        (eyes, 0, 0, 0, 1, False, 160),
        (eyes, 0, 0, 0, 0, False, 400),
    ]:
        a.hold(santa_hat(beard(santa_coat(pose(f, 0, hy, (0, cy), by), by), hy, m), sway, cy), ms)
    return a
