"""santa: in a Santa hat and coat, a jolly "ho ho ho": a smile and a blink, then three laughing bounces (laugh's face and
bounce) with the pompom swinging a beat behind, then back to the smile. A loop: the hat stays on."""

from _px import face, pose, write
from _xmas import santa_coat, santa_hat

SMILE = face(mouth=("celebrate", 12))
BLINK = face(eyes=("idle", 2), mouth=("celebrate", 12))
HO = face(eyes=("celebrate", 3), mouth=("celebrate", 3), cheeks=("celebrate", 3))  # laugh's arcs and open mouth
HAPPY = face(eyes=("approved", 4), mouth=("approved", 4), cheeks=("celebrate", 3))

# (face, head y, body y, crown y, pompom sway, ms). The hat rides on the crown, so it lands with the hair, late.
SEQ = [
    (SMILE, 0, 0, 0, 0, 700),
    (BLINK, 0, 0, 0, 0, 90),
    (SMILE, 0, 0, 0, 0, 500),
    (HO, 0, -1, 0, 0, 80),  # ho: shoulders up first
    (HO, -1, -1, 0, -1, 110),
    (HO, 0, 0, -1, 1, 90),  # ho
    (HO, -1, -1, 0, -1, 110),
    (HO, 0, 0, -1, 1, 90),  # ho
    (HO, -1, -1, 0, -1, 130),
    (HAPPY, 0, 0, -1, 1, 160),
    (HAPPY, 0, 0, 0, 0, 420),
    (SMILE, 0, 0, 0, 1, 160),  # the pompom settles
    (SMILE, 0, 0, 0, 0, 400),
]

write(
    "santa",
    [(santa_hat(santa_coat(pose(f, 0, hy, (0, cy), 0, by), by), sway, cy), ms) for f, hy, by, cy, sway, ms in SEQ],
    "Santa: in a Santa hat and red coat with a fur collar he smiles and blinks, then laughs ho ho ho in three "
    "bounces with the pompom swinging a "
    "beat behind, and settles back to the smile.",
    loop=True,
    outfits=["santa"],
)
