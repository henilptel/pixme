"""love: happy arcs and a smile first, then the eyes become clean pixel hearts that pulse by 1 px, the cheeks
blush, two small hearts float up in an arc beside the head and fade, then the eyes come back."""

from _px import BASE, HI, SKIN, face, put, rgb, stamp, write

RED, DARK = rgb(0xD9452B), rgb(0x8E2418)  # the accent: one red, with a darker red outline
INK = {"R": RED, "D": DARK, "k": HI}

HEART = [  # 7 x 6, outlined, a white highlight at the upper left
    ".DD.DD.",
    "DkRDRRD",
    "DRRRRRD",
    ".DRRRD.",
    "..DRD..",
    "...D...",
]
HEART_BIG = HEART[:3] + ["DRRRRRD"] + HEART[3:]  # 1 px taller: the pulse
SMALL = [".D.D.", "DRDRD", ".DRD.", "..D.."]  # 5 x 4 floaters
FADED = ["R.R", ".R."]  # a floater thinning out


def heart_eyes(f, big=False):
    f = f.copy()
    put(f, [(x, y) for y in range(24, 28) for x in list(range(19, 28)) + list(range(34, 43))], SKIN)
    rows = HEART_BIG if big else HEART
    for x0 in (20, 34):  # x 28 is a hair strand and stays
        stamp(f, rows, x0, 29 - len(rows), INK)
    return f


ARCS = face(eyes=("approved", 4), mouth=("approved", 4), cheeks=("celebrate", 3))  # happy arcs, smile, blush
SMILE = face(mouth=("approved", 4), cheeks=("celebrate", 3))
H, HB = heart_eyes(SMILE), heart_eyes(SMILE, big=True)

# floaters: (rows, x, y) on an arc beside the head, the right one first, the left one a beat later
R_PATH = [(SMALL, 47, 30), (SMALL, 49, 25), (SMALL, 50, 20), (FADED, 51, 16)]
L_PATH = [(SMALL, 9, 31), (SMALL, 7, 26), (FADED, 7, 22)]


def fl(f, *items):
    f = f.copy()
    for rows, x, y in items:
        stamp(f, rows, x, y, INK)
    return f


SEQ = [
    (BASE, 120),
    (ARCS, 260),  # a soft start: happy arcs
    (H, 90),  # the eyes become hearts
    (HB, 120),
    (fl(H, R_PATH[0]), 140),
    (fl(HB, R_PATH[1]), 120),
    (fl(H, R_PATH[2], L_PATH[0]), 140),
    (fl(HB, R_PATH[3], L_PATH[1]), 120),
    (fl(H, L_PATH[2]), 160),
    (HB, 120),
    (H, 240),
    (ARCS, 240),
    (BASE, 220),
]

write(
    "love",
    SEQ,
    "Love: happy arcs and a smile, then the eyes become red pixel hearts that pulse with a blush, two small hearts "
    "float up beside the head and fade, then the eyes close happily and open again.",
)
