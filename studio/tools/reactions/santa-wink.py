"""santa-wink: in a Santa hat with a long tip hanging beside his ear, he smiles, then gives a wink with a flick of the
head that swings the pompom out and back; a blink, and the smile again. A loop: the hat stays on."""

from _px import face, pose, write
from _xmas import santa_coat, santa_hat

SMILE = face(mouth=("celebrate", 12))
BLINK = face(eyes=("idle", 2), mouth=("celebrate", 12))
WINK = face(eyes=("camera", 3), mouth=("camera", 3), cheeks=("camera", 3))  # camera's wink and smirk

# (face, head x, crown x, pompom sway, ms): the head tips 1 px with the wink, the crown and pompom follow late.
SEQ = [
    (SMILE, 0, 0, 0, 800),
    (BLINK, 0, 0, 0, 90),
    (SMILE, 0, 0, 0, 600),
    (WINK, 1, 0, 0, 80),  # the wink: the head tips
    (WINK, 1, 1, -2, 90),  # the pompom swings out...
    (WINK, 1, 1, -3, 380),
    (WINK, 1, 1, -1, 90),  # ...and back
    (SMILE, 0, 1, 1, 90),
    (SMILE, 0, 0, 2, 100),
    (SMILE, 0, 0, 1, 110),
    (SMILE, 0, 0, 0, 500),
]

write(
    "santa-wink",
    [(santa_hat(santa_coat(pose(f, hx, 0, (cx, 0))), sway, 0, 19), ms) for f, hx, cx, sway, ms in SEQ],
    "Santa wink: in a Santa hat with a long tip hanging by his ear, he smiles, winks with a tip of the head that swings "
    "the pompom out and back, and smiles again.",
    loop=True,
    outfits=["santa"],
)
