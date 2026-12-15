"""New hello and bye: a clean open hand beside the head (never over the face), on a raised sleeve."""
import json
import sys
from pathlib import Path

from PIL import Image

D = Path(__file__).resolve().parents[2]  # the studio folder
OUT = Path(sys.argv[1])
HAPPY = D / 'anim/happy'


def load(n):
    return Image.open(HAPPY / f'frame-{n:02}.png').convert('RGBA')


NEUTRAL, GRIN, SMILE_CLOSED, SMILE_OPEN = load(0), load(2), load(3), load(5)
base = NEUTRAL
px = base.load()
SKIN = px[30, 33]
SHADE = px[16, 28]
LINE = px[15, 30]
row = [x for x in range(61) if px[x, 57][3]]
SLEEVE_LINE = px[row[0], 57]
SLEEVE = (0x6C, 0x6C, 0x6C, 255)
SLEEVE_LIGHT = (0x72, 0x72, 0x72, 255)
SLEEVE_DARK = (0x4F, 0x4F, 0x4F, 255)
C = {'o': LINE, 's': SKIN, 'h': SHADE, 'L': SLEEVE_LINE, 'S': SLEEVE, 'l': SLEEVE_LIGHT, 'd': SLEEVE_DARK}

# Open right hand, palm to the viewer: three fingers and a thumb pointing to the face. 12 x 12.
HAND = [
    "....oo.......",
    ".ooossooo....",
    "ossossosso...",
    "ossossosso...",
    "osshsshssooo.",
    "osshsshssosso",
    "ossssssssssso",
    "osssssssssso.",
    "ossssssssso..",
    "osssssssso...",
    ".ohsssssho...",
    "..ohhhhho....",
    "..oooooo.....",
]

# Sleeve cuff and forearm, 8 wide, drawn below the wrist.
CUFF = ["LLLLLLLL", "LlSSSSdL"]
FOREARM = "LlSSSdL."


def stamp(img, rows, x0, y0, skew=0):
    """Paint a pattern; skew shifts the top rows sideways by up to `skew` px (a 1 px lean)."""
    p = img.load()
    n = len(rows)
    for j, r in enumerate(rows):
        dx = 2 * skew if j < 4 else skew if j < 8 else 0
        for i, ch in enumerate(r):
            if ch in C:
                x, y = x0 + i + dx, y0 + j
                if 0 <= x < 61 and 0 <= y < 61:
                    p[x, y] = C[ch]


# The hand the user likes: the open palm from facepalm frame 4 (rows 43-56, x 11-22), cut out by its difference
# from frame 3, so only the hand's own pixels come along.
_fa = Image.open(D / 'anim/facepalm/frame-04.png').convert('RGBA').load()
_fb = Image.open(D / 'anim/facepalm/frame-03.png').convert('RGBA').load()
PALM = {(x - 11, y - 43): _fa[x, y] for y in range(43, 57) for x in range(11, 23) if _fa[x, y] != _fb[x, y]}


def paste_palm(img, x0, y0, lean):
    p = img.load()
    for (i, j), c in PALM.items():
        dx = 2 * lean if j < 5 else lean if j < 9 else 0
        x, y = x0 + i + dx, y0 + j
        if 0 <= x < 61 and 0 <= y < 61:
            p[x, y] = c


def frame(face, hand_y, lean=0, dx=0):
    """face frame + a raised arm whose hand top sits at hand_y (None = no arm)."""
    img = face.copy()
    if hand_y is None:
        return img
    hx = 2 + dx
    top = hand_y + 14
    # the forearm leans in toward the shoulder and ends inside the hoodie
    y0, y1 = top + 2, 57
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0)
        stamp(img, [FOREARM], hx + 2 + round(t * 3), y)
    stamp(img, CUFF, hx + 2, top)
    if hand_y < 49:
        paste_palm(img, hx, hand_y, lean)
    return img


def build(spec):
    frames, timing = [], []
    for face, y, lean, dx, ms in spec:
        frames.append(frame(face, y, lean, dx))
        timing.append(ms)
    return frames, timing


# (face, wrist y, lean, shift, ms)
HELLO = [
    (NEUTRAL, None, 0, 0, 120),
    (SMILE_OPEN, 40, 0, 0, 70),   # hand rises: anticipation-free pop with ease out
    (GRIN, 25, 0, 0, 60),
    (GRIN, 15, 0, 0, 60),
    (GRIN, 13, 0, 0, 90),         # overshoot 1 px
    (GRIN, 14, 0, 0, 120),        # settle
    (GRIN, 14, -1, 0, 110),      # wave left
    (GRIN, 14, 0, 0, 60),
    (GRIN, 14, 1, 1, 110),        # wave right
    (GRIN, 14, 0, 0, 60),
    (GRIN, 14, -1, 0, 110),
    (GRIN, 14, 0, 0, 60),
    (GRIN, 14, 1, 1, 110),
    (GRIN, 14, 0, 0, 160),
    (SMILE_OPEN, 22, 0, 0, 70),   # hand drops
    (SMILE_OPEN, 34, 0, 0, 60),
    (SMILE_OPEN, None, 0, 0, 260),
    (NEUTRAL, None, 0, 0, 120),
]
BYE = [
    (NEUTRAL, None, 0, 0, 120),
    (SMILE_OPEN, 36, 0, 0, 110),  # slower, lower: cheek height
    (SMILE_OPEN, 24, 0, 0, 100),
    (SMILE_CLOSED, 20, 0, 0, 220),
    (SMILE_CLOSED, 20, -1, 0, 200),
    (SMILE_CLOSED, 20, 0, 0, 90),
    (SMILE_CLOSED, 20, 1, 1, 200),
    (SMILE_CLOSED, 20, 0, 0, 90),
    (SMILE_CLOSED, 20, -1, 0, 220),
    (SMILE_CLOSED, 20, 0, 0, 260),
    (SMILE_CLOSED, 28, 0, 0, 120),  # sinks away slowly
    (SMILE_CLOSED, 36, 0, 0, 120),
    (SMILE_CLOSED, None, 0, 0, 500),
    (NEUTRAL, None, 0, 0, 120),
]

OUT.mkdir(parents=True, exist_ok=True)
for name, spec, note in (
    ('hello', HELLO, 'Hello: the hand rises beside the face, overshoots 1 px, waves twice with a grin, then drops.'),
    ('bye', BYE, 'Bye: a slower, lower wave at cheek height with a closed smile, then the hand sinks away.'),
):
    frames, timing = build(spec)
    d = OUT / name
    d.mkdir(exist_ok=True)
    for f in d.glob('frame-*.png'):
        f.unlink()
    for i, im in enumerate(frames):
        im.save(d / f'frame-{i:02}.png')
    json.dump({'action': name, 'loop': False, 'frames': [{'file': f'frame-{i:02}.png', 'ms': ms} for i, ms in enumerate(timing)], 'notes': note},
              open(d / 'anim.json', 'w'), indent=2)
    k = 5
    W = 61 * k
    sheet = Image.new('RGBA', (W * 7 + 8 * 6, (W + 8) * ((len(frames) + 6) // 7)), (235, 235, 235, 255))
    for i, im in enumerate(frames):
        bg = Image.new('RGBA', (W, W), (200, 200, 210, 255))
        bg.alpha_composite(im.resize((W, W), Image.NEAREST))
        sheet.paste(bg, ((i % 7) * (W + 8), (i // 7) * (W + 8)))
    sheet.save(OUT / f'{name}-sheet.png')
    big = [im.resize((244, 244), Image.NEAREST) for im in frames]
    big[0].save(OUT / f'{name}.gif', save_all=True, append_images=big[1:], duration=timing, loop=0, disposal=2)
print('ok')
