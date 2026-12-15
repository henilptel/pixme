"""santa-wink: in a Santa hat with a long tip hanging beside his ear, he smiles, then gives a wink with a flick of the
head that swings the pompom out and back; a blink, and the smile again. A loop: the hat stays on."""

from _react_px import face, pose
from _xmas import santa_coat, santa_hat
from pixme.sdk import Action

NOTES = (
    "Santa wink: in a Santa hat with a long tip hanging by his ear, he smiles, winks with a tip of the head that swings "
    "the pompom out and back, and smiles again."
)


def build(s):
    a = Action("santa-wink", loop=True, notes=NOTES, outfits=["santa"])
    smile = face(s, mouth=("celebrate", 12))
    blink = face(s, eyes=("idle", 2), mouth=("celebrate", 12))
    wink = face(s, eyes=("camera", 3), mouth=("camera", 3), cheeks=("camera", 3))  # camera's wink and smirk
    # (face, head x, crown x, pompom sway, ms): the head tips 1 px with the wink, the crown and pompom follow late.
    for f, hx, cx, sway, ms in [
        (smile, 0, 0, 0, 800),
        (blink, 0, 0, 0, 90),
        (smile, 0, 0, 0, 600),
        (wink, 1, 0, 0, 80),  # the wink: the head tips
        (wink, 1, 1, -2, 90),  # the pompom swings out...
        (wink, 1, 1, -3, 380),
        (wink, 1, 1, -1, 90),  # ...and back
        (smile, 0, 1, 1, 90),
        (smile, 0, 0, 2, 100),
        (smile, 0, 0, 1, 110),
        (smile, 0, 0, 0, 500),
    ]:
        a.hold(santa_hat(santa_coat(pose(f, hx, 0, (cx, 0))), sway, 0, 19), ms)
    return a
