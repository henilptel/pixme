"""santa-pompom: in a Santa hat with a long tip, the pompom swings wide; his eyes follow it out to the side and back,
it swings in and bops his cheek (poke's squeeze), and he giggles. A loop: the hat stays on."""

from _px import face, write
from _xmas import santa_coat, santa_hat

SMILE = face(mouth=("celebrate", 12))
FOLLOW = face(eyes=("glance-right", 4), mouth=("celebrate", 12))  # eyes to his left, where the pompom hangs
BOP = face(eyes=("poke", 3), mouth=("poke", 3), cheeks=("poke", 3))  # squeezed shut, a small smile
GIGGLE = face(eyes=("celebrate", 3), mouth=("celebrate", 3), cheeks=("celebrate", 3))

# (face, pompom sway, ms): + swings out away from the face, - swings in toward the cheek
SEQ = [
    (SMILE, 0, 500),
    (FOLLOW, 1, 120),
    (FOLLOW, 3, 120),
    (FOLLOW, 4, 260),  # out wide
    (FOLLOW, 3, 100),
    (FOLLOW, 1, 90),
    (FOLLOW, -3, 70),
    (FOLLOW, -5, 60),
    (BOP, -7, 90),  # bop! on the cheek
    (BOP, -6, 240),
    (GIGGLE, -3, 110),
    (GIGGLE, 1, 110),
    (GIGGLE, -1, 110),
    (SMILE, 1, 120),
    (SMILE, 0, 500),
]

write(
    "santa-pompom",
    [(santa_hat(santa_coat(f.copy()), sway, 0, 19), ms) for f, sway, ms in SEQ],
    "Santa pompom: in a Santa hat with a long tip, the pompom swings out wide while his eyes follow it, swings back "
    "and bops his cheek, and he giggles.",
    loop=True,
    outfits=["santa"],
)
