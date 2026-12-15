"""idea: a straight face (no tilt) looks up with a hmm mouth; a light bulb appears above and right of the head, unlit,
flickers on (yellow glass, rays), the eyes pop wide with a smile; the bulb goes out and he settles."""

from _px import BASE, G_LIGHT, HI, OUTL, WHITE, WHITE_SH, face, pal, put, rgb, stamp, write

YEL = rgb(0xF2C94C)  # the one accent: the lit glass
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


def bulb(img, lit, rays=False):
    img = img.copy()
    stamp(
        img,
        BULB,
        X0,
        Y0,
        {"#": OUTL, "w": WHITE, "s": pal(0xBBBBBB), "t": G_LIGHT, "g": YEL if lit else WHITE_SH, "f": HI if lit else G_LIGHT},
    )
    if rays:
        put(img, RAYS, YEL)
    return img


def look_up(f):
    """irises up: their bottom row turns to eye white, so white shows under them (both eyes, head straight)."""
    f = f.copy()
    for ix in (22, 36):
        put(f, [(x, 27) for x in range(ix - 1, ix + 5)], WHITE)
    return f


UP = look_up(face(mouth=("thinking", 4)))  # eyes up, a short hmm; the head stays straight
WIDE = face(eyes=("surprised", 3), mouth=("celebrate", 12))  # eyes pop wide, a smile
SMILE = face(eyes=("celebrate", 12), mouth=("celebrate", 12))

write(
    "idea",
    [
        (BASE, 200),
        (UP, 150),
        (UP, 350),  # thinking
        (bulb(UP, False), 140),  # the bulb appears, off
        (bulb(UP, True), 70),  # flicker
        (bulb(UP, False), 60),
        (bulb(UP, True, True), 90),  # on
        (bulb(WIDE, True, True), 520),  # got it
        (bulb(SMILE, True), 300),
        (bulb(SMILE, False), 120),  # out
        (SMILE, 150),
        (BASE, 260),
    ],
    "Idea: he looks up with a hmm, a light bulb appears above his head and flickers on with rays, his eyes pop wide "
    "with a smile; the bulb goes out and he settles.",
)
