"""hello and bye, v3: a bent arm. The elbow stays low at the side, the forearm pivots on it,
the open palm (from facepalm) sits at cheek height and swings on an arc."""
import json
import math
import sys
from pathlib import Path

from PIL import Image

D = Path(__file__).resolve().parents[2]  # the studio folder
OUT = Path(sys.argv[1])
H = D / 'anim/happy'
NEUTRAL, GRIN, SMILE_CLOSED, SMILE_OPEN = (Image.open(H / f'frame-{n:02}.png').convert('RGBA') for n in (0, 2, 3, 5))

LINE = (0x28, 0x25, 0x1F, 255)
SLEEVE = (0x6C, 0x6C, 0x6C, 255)
LIGHT = (0x7A, 0x7A, 0x7A, 255)
DARK = (0x4F, 0x4F, 0x4F, 255)
CUFF = (0x5B, 0x59, 0x5A, 255)

_fa = Image.open(D / 'anim/facepalm/frame-04.png').convert('RGBA').load()
_fb = Image.open(D / 'anim/facepalm/frame-03.png').convert('RGBA').load()
PALM = {(x - 11, y - 43): _fa[x, y] for y in range(43, 57) for x in range(11, 23) if _fa[x, y] != _fb[x, y]}
WRIST = (5.5, 13)  # bottom centre of the palm patch

ELBOW = (1.0, 61.0)
R = 3.7  # sleeve half-width


def sleeve_mask(w):
    ex, ey = ELBOW
    wx, wy = w
    m = set()
    n = int(math.hypot(wx - ex, wy - ey) * 3) + 1
    for k in range(n + 1):
        t = k / n
        cx, cy = ex + (wx - ex) * t, ey + (wy - ey) * t
        for y in range(int(cy - R) - 1, int(cy + R) + 2):
            for x in range(int(cx - R) - 1, int(cx + R) + 2):
                if (x - cx) ** 2 + (y - cy) ** 2 <= R * R:
                    m.add((x, y))
    # extend below the elbow off the canvas so the upper arm reads as going out of frame
    for y in range(int(ey), 61):
        for x in range(int(ex - R), int(ex + R) + 1):
            m.add((x, y))
    return m


def draw_arm(img, w, lean):
    p = img.load()
    m = sleeve_mask(w)
    wx, wy = w
    ux, uy = (wx - ELBOW[0]), (wy - ELBOW[1])
    ln = math.hypot(ux, uy)
    nx, ny = -uy / ln, ux / ln  # normal: + side is the arm's right edge
    for (x, y) in m:
        if not (0 <= x < 61 and 0 <= y < 61):
            continue
        edge = any((x + dx, y + dy) not in m for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if edge:
            c = LINE
        else:
            side = (x - ELBOW[0]) * nx + (y - ELBOW[1]) * ny
            c = LIGHT if side < -0.8 else DARK if side > 1.2 else SLEEVE
            if math.hypot(x - wx, y - wy) < 2.2:
                c = CUFF  # cuff at the wrist
        p[x, y] = c
    x0, y0 = round(wx - WRIST[0]), round(wy - WRIST[1])
    for (i, j), c in PALM.items():
        dx = lean if j < 7 else 0
        x, y = x0 + i + dx, y0 + j
        if 0 <= x < 61 and 0 <= y < 61:
            p[x, y] = c


def frame(face, w, lean):
    img = face.copy()
    if w:
        draw_arm(img, w, lean)
    return img


UP, LEFT, RIGHT = (9, 39), (6, 40), (11, 39)
HELLO = [
    (NEUTRAL, None, 0, 120),
    (SMILE_OPEN, (5, 52), 0, 70),   # the forearm swings up from the elbow
    (GRIN, (7, 45), 0, 60),
    (GRIN, (9, 38), 0, 70),         # a touch past the top
    (GRIN, UP, 0, 110),
    (GRIN, LEFT, -1, 120),          # wave: the forearm pivots, the palm tips with it
    (GRIN, UP, 0, 60),
    (GRIN, RIGHT, 1, 120),
    (GRIN, UP, 0, 60),
    (GRIN, LEFT, -1, 120),
    (GRIN, UP, 0, 60),
    (GRIN, RIGHT, 1, 120),
    (GRIN, UP, 0, 150),
    (SMILE_OPEN, (7, 45), 0, 70),   # drops
    (SMILE_OPEN, (5, 52), 0, 70),
    (SMILE_OPEN, None, 0, 260),
    (NEUTRAL, None, 0, 120),
]
LOW_UP, LOW_LEFT, LOW_RIGHT = (8, 43), (6, 44), (10, 43)
BYE = [
    (NEUTRAL, None, 0, 120),
    (SMILE_OPEN, (5, 52), 0, 110),  # slower and lower: the hand stops at chin height
    (SMILE_OPEN, (7, 46), 0, 110),
    (SMILE_CLOSED, LOW_UP, 0, 220),
    (SMILE_CLOSED, LOW_LEFT, -1, 220),
    (SMILE_CLOSED, LOW_UP, 0, 100),
    (SMILE_CLOSED, LOW_RIGHT, 1, 220),
    (SMILE_CLOSED, LOW_UP, 0, 100),
    (SMILE_CLOSED, LOW_LEFT, -1, 240),
    (SMILE_CLOSED, LOW_UP, 0, 280),
    (SMILE_CLOSED, (7, 47), 0, 130),  # sinks away
    (SMILE_CLOSED, (5, 52), 0, 130),
    (SMILE_CLOSED, None, 0, 500),
    (NEUTRAL, None, 0, 120),
]

for name, spec, note in (
    ('hello', HELLO, 'Hello: the forearm swings up from a low elbow, the open palm waves on an arc beside the cheek with a grin, then drops.'),
    ('bye', BYE, 'Bye: a slower, lower wave at chin height with a closed smile, then the hand sinks away.'),
):
    frames = [frame(f, w, lean) for f, w, lean, _ in spec]
    d = OUT / name
    d.mkdir(parents=True, exist_ok=True)
    for f in d.glob('frame-*.png'):
        f.unlink()
    for i, im in enumerate(frames):
        im.save(d / f'frame-{i:02}.png')
    json.dump({'action': name, 'loop': False, 'frames': [{'file': f'frame-{i:02}.png', 'ms': s[3]} for i, s in enumerate(spec)], 'notes': note},
              open(d / 'anim.json', 'w'), indent=2)
    W = 61 * 5
    sheet = Image.new('RGBA', (W * 7 + 48, (W + 8) * ((len(frames) + 6) // 7)), (30, 30, 34, 255))
    for i, im in enumerate(frames):
        bg = Image.new('RGBA', (W, W), (24, 24, 28, 255))
        bg.alpha_composite(im.resize((W, W), Image.NEAREST))
        sheet.paste(bg, ((i % 7) * (W + 8), (i // 7) * (W + 8)))
    sheet.save(OUT / f'{name}-sheet.png')
print('ok')
