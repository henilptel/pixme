"""santa-beard: the full Santa: hat, red coat, white beard and
handlebar moustache: he smiles, blinks, then laughs ho ho ho in
three bounces (the beard bounces with the head, the pompom a beat late) and settles. A loop."""

from _px import face, pose, write
from _xmas import beard, santa_coat, santa_hat

EYES = face()
BLINK = face(eyes=("idle", 2))
HO = face(eyes=("celebrate", 3), cheeks=("celebrate", 3))  # happy arcs; the mouth is under the beard

# (face, head y, body y, crown y, sway, mouth open, ms)
SEQ = [
    (EYES, 0, 0, 0, 0, False, 700),
    (BLINK, 0, 0, 0, 0, False, 90),
    (EYES, 0, 0, 0, 0, False, 500),
    (HO, 0, -1, 0, 0, True, 80),  # ho
    (HO, -1, -1, 0, -1, True, 110),
    (HO, 0, 0, -1, 1, False, 90),
    (HO, -1, -1, 0, -1, True, 110),  # ho
    (HO, 0, 0, -1, 1, False, 90),
    (HO, -1, -1, 0, -1, True, 130),  # ho
    (HO, 0, 0, -1, 1, False, 200),
    (HO, 0, 0, 0, 0, False, 400),
    (EYES, 0, 0, 0, 1, False, 160),
    (EYES, 0, 0, 0, 0, False, 400),
]

write(
    "santa-beard",
    [(santa_hat(beard(santa_coat(pose(f, 0, hy, (0, cy), 0, by), by), hy, m), sway, cy), ms) for f, hy, by, cy, sway, m, ms in SEQ],
    "Santa beard: the full Santa, hat, red coat, white beard and handlebar moustache; he smiles and blinks, "
    "then laughs ho ho ho in three "
    "bounces with the beard bouncing and the pompom swinging a beat behind.",
    loop=True,
    outfits=["santa"],
)
