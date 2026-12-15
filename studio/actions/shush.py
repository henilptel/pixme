"""shush: a fist seen from the side comes up on the chin, its index finger straight up in front of pursed lips,
the tip at the top lip; the other three fingers curl as stacked bands on the left of the fist, the thumb tucked out
of sight. He leans in 1 px and glances to each side, then the arm goes back down the way it came."""

from _hands_px import INK, arm
from _react_px import LIP, LIP_LIGHT, SKIN, face, pose, put, stamp

from pixme.sdk import Action

NOTES = (
    "Shush: a fist comes up on the chin with the index finger straight up in front of pursed lips; he "
    "leans in 1 px and glances to each side, then the arm goes back down."
)
# 'a' outline, 'f' light (the nail), 'b' lit edge, 'c' skin, 'd' crease, 'e'/'g' shade: the approved hands' palette.
# Columns are x 28-38, rows from y 34. The index finger is 2 px wide inside its outline (x 30-31) and longer than
# the fist is tall; the compact fist below shows the three curled fingers as rounded bumps on its right, a notch and
# a crease between them. No thumb sticks out: it is tucked across the front.
HAND = [
    "..aa.......",  # 34  the fingertip, on the top lip
    ".afca......",  # 35  a nail hint
    ".abea......",  # 36  a long, straight index finger, lit left, shaded right
    ".abea......",  # 37
    ".abea......",  # 38
    ".abea......",  # 39
    ".abea......",  # 40
    ".abcaaaa...",  # 41  the top of the fist, under the chin
    ".abccccea..",  # 42  first curled finger: a rounded bump on the right
    ".abcccccea.",  # 43
    ".abccdddaa.",  # 44  crease; the outline steps in
    ".abcccccea.",  # 45  second
    ".abcddddaa.",  # 46  crease; the thumb's edge crosses the front
    ".abcccccea.",  # 47  third
    "..abcccea..",  # 48  the heel of the hand
    "...abeea...",  # 49  the wrist
    "...aceea...",  # 50
]
X0, Y0 = 28, 34
WRIST = (33.0, 51)
ELBOW = (14, 68)


def hand(f, dy):
    """The forearm with its sleeve, then the hand, moved back along the forearm by dy px down (0 = in place)."""
    f = f.copy()
    dx = -round(dy * 0.8)  # slides along the forearm's line, so it comes from and goes to the bottom left
    arm(f, (WRIST[0] + dx, WRIST[1] + dy), ELBOW)
    return stamp(f, HAND, X0 + dx, Y0 + dy, INK, "hand", extra=0)


def pursed(f):
    """Lips pushed into a small round shape, centred on the mouth so they show on both sides of the finger."""
    f = f.copy()
    put(f, [(x, 35) for x in range(27, 35)], SKIN, "mouth")
    return stamp(f, ["..SSSS..", "SmmmmmmS", "..SSSS.."], 27, 34, {"S": LIP, "m": LIP_LIGHT}, "mouth")


def build(s):
    a = Action("shush", loop=False, notes=NOTES)
    base = s.base
    sh = pursed(base)
    sh_l = pursed(face(s, eyes=("glance-left", 4)))
    sh_r = pursed(face(s, eyes=("glance-right", 4)))
    seq = [  # (face, head y, crown y, hand dy or None, ms)
        (base, 0, 0, None, 120),
        (base, 0, 0, 13, 80),  # the arm rises from below the frame
        (base, 0, 0, 5, 80),
        (sh, 0, 0, -1, 70),  # a touch past...
        (sh, 0, 0, 0, 200),  # ...and it settles on the chin
        (sh_l, 1, 0, 1, 120),  # leans in 1 px, the hair a frame late, eyes to one side
        (sh_l, 1, 1, 1, 420),
        (sh_r, 1, 1, 1, 420),  # and the other
        (sh, 0, 1, 0, 160),
        (base, 0, 0, 5, 80),  # the arm goes back down
        (base, 0, 0, 13, 80),
        (base, 0, 0, None, 220),
    ]
    for f, hy, cy, dy, ms in seq:
        img = pose(f, 0, hy, (0, cy))
        a.hold(img if dy is None else hand(img, dy), ms)
    return a
