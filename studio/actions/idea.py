"""idea: a straight face (no tilt) looks up with a hmm mouth; a light bulb appears above and right of the head, unlit,
flickers on (yellow glass, rays), the eyes pop wide with a smile; the bulb goes out and he settles."""

from _react_px import G_LIGHT, HI, OUTL, WHITE, WHITE_SH, face, put, stamp

from pixme.sdk import Action

NOTES = (
    "Idea: he looks up with a hmm, a light bulb appears above his head and flickers on with rays, his eyes pop wide "
    "with a smile; the bulb goes out and he settles."
)
YEL = "#F2C94C"  # the one accent: the lit glass
X0, Y0 = 44, 0  # the bulb spans x 44-52, y 0-11 (inside the Touch Bar's x 6-53)

BULB = [  # g glass, w highlight, f filament, s screw, t thread
    "..#####..",
    ".#ggggg#.",
    "#gwwgggg#",
    "#gwfffgg#",
    "#ggfgfgg#",
    "#ggfgfgg#",
    ".#gfgfg#.",
    "..#fgf#..",
    "..#sss#..",
    "..#ttt#..",
    "..#sss#..",
    "...#t#...",
]
RAYS = [(41, 4), (42, 4), (42, 1), (43, 0), (54, 4), (55, 4), (54, 1), (55, 0), (54, 8), (55, 9)]


def bulb(f, lit, rays=False):
    f = f.copy()
    ink = {"#": OUTL, "w": WHITE, "s": "#BBBBBB", "t": G_LIGHT}
    ink |= {"g": YEL, "f": HI} if lit else {"g": WHITE_SH, "f": G_LIGHT}
    stamp(f, BULB, X0, Y0, ink, "prop")
    if rays:
        put(f, RAYS, YEL, "effect")
    return f


def look_up(f):
    """irises up: their bottom row turns to eye white, so white shows under them (both eyes, head straight)."""
    f = f.copy()
    for ix in (22, 36):
        put(f, [(x, 27) for x in range(ix - 1, ix + 5)], WHITE, "eye")
    return f


def build(s):
    a = Action("idea", loop=False, notes=NOTES)
    up = look_up(face(s, mouth=("thinking", 4)))  # eyes up, a short hmm; the head stays straight
    wide = face(s, eyes=("surprised", 3), mouth=("celebrate", 12))  # eyes pop wide, a smile
    smile = face(s, eyes=("celebrate", 12), mouth=("celebrate", 12))
    for f, ms in [
        (s.base, 200),
        (up, 150),
        (up, 350),  # thinking
        (bulb(up, False), 140),  # the bulb appears, off
        (bulb(up, True), 70),  # flicker
        (bulb(up, False), 60),
        (bulb(up, True, True), 90),  # on
        (bulb(wide, True, True), 520),  # got it
        (bulb(smile, True), 300),
        (bulb(smile, False), 120),  # out
        (smile, 150),
        (s.base, 260),
    ]:
        a.hold(f, ms)
    return a
