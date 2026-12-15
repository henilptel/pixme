"""santa-pompom: in a Santa hat with a long tip, the pompom swings wide; his eyes follow it out to the side and back,
it swings in and bops his cheek (poke's squeeze), and he giggles. A loop: the hat stays on."""

from _react_px import face
from _xmas import santa_coat, santa_hat
from pixme.sdk import Action

NOTES = (
    "Santa pompom: in a Santa hat with a long tip, the pompom swings out wide while his eyes follow it, swings back "
    "and bops his cheek, and he giggles."
)


def build(s):
    a = Action("santa-pompom", loop=True, notes=NOTES, outfits=["santa"])
    smile = face(s, mouth=("celebrate", 12))
    follow = face(s, eyes=("glance-right", 4), mouth=("celebrate", 12))  # eyes to his left, where the pompom hangs
    bop = face(s, eyes=("poke", 3), mouth=("poke", 3), cheeks=("poke", 3))  # squeezed shut, a small smile
    giggle = face(s, eyes=("celebrate", 3), mouth=("celebrate", 3), cheeks=("celebrate", 3))
    # (face, pompom sway, ms): + swings out away from the face, - swings in toward the cheek
    for f, sway, ms in [
        (smile, 0, 500),
        (follow, 1, 120),
        (follow, 3, 120),
        (follow, 4, 260),  # out wide
        (follow, 3, 100),
        (follow, 1, 90),
        (follow, -3, 70),
        (follow, -5, 60),
        (bop, -7, 90),  # bop! on the cheek
        (bop, -6, 240),
        (giggle, -3, 110),
        (giggle, 1, 110),
        (giggle, -1, 110),
        (smile, 1, 120),
        (smile, 0, 500),
    ]:
        a.hold(santa_hat(santa_coat(f.copy()), sway, 0, 19), ms)
    return a
