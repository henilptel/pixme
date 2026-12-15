"""New yawn: clean closed and squeezed eyes, a mouth that grows into a real yawn, a sleepy blink after."""
import json
import sys
from pathlib import Path

from PIL import Image

D = Path(__file__).resolve().parents[2]  # the studio folder
OUT = Path(sys.argv[1])
sys.path.insert(0, str(D / 'tools'))
from pose import pose  # noqa: E402

BASE = pose('happy', 0)

SKIN = (0xF0, 0xE6, 0xDD, 255)
CREASE = (0xD9, 0xC7, 0xBF, 255)
LID = (0x0B, 0x0B, 0x0B, 255)
LIP = (0x98, 0x81, 0x74, 255)
INSIDE = (0x29, 0x18, 0x13, 255)
TONGUE = (0xE5, 0xB6, 0xB0, 255)
TEAR = (0x9C, 0xD3, 0xF0, 255)

EYES = [(19, 27), (34, 42)]  # x ranges incl. the outline corner; x 28 is a hair strand, never touched


def put(p, pts, c):
    for x, y in pts:
        p[x, y] = c


def putm(p, pts, c):  # mouth shapes are drawn around x 28.5; the real mouth centre is x 30.5
    put(p, [(x + 2, y) for x, y in pts], c)


def clear_eyes(p):
    for a, b in EYES:
        for y in range(24, 28):
            for x in range(a, b + 1):
                p[x, y] = SKIN


def eyes(img, mode):
    p = img.load()
    if mode == 'open':
        return
    if mode == 'half':  # heavy upper lid: lash line drops a row, lid skin shaded above it
        src = BASE.load()
        for a, b in EYES:
            for x in range(a + 1, b):
                p[x, 25] = src[x, 24]
                p[x, 24] = CREASE
        return
    clear_eyes(p)
    for side, (a, b) in enumerate(EYES):
        l, r = a + 1, b - 1  # lid spans the old lash line
        if mode == 'closed':  # relaxed: a soft downward curve
            put(p, [(x, 26) for x in range(l + 1, r)], LID)
            put(p, [(l, 25), (r, 25)], LID)
        else:  # squeezed: an upward arch, a crease under it
            put(p, [(x, 25) for x in range(l + 1, r)], LID)
            put(p, [(l, 26), (r, 26)], LID)
            put(p, [(x, 27) for x in range(l + 2, r - 1)], CREASE)
        outer = a if side == 0 else b  # tiny lash flick at the outer corner
        put(p, [(outer, 25 if mode == 'closed' else 25)], LID)


def mouth(img, mode):
    p = img.load()
    if mode == 'line':
        return
    for x in range(27, 35):
        p[x, 35] = SKIN
    # A soft yawn, never a dark hole: a warm brown inside, a pink tongue at the bottom,
    # and at the peak it opens wider than it is tall, with a flat top lip.
    IN = (0x6E, 0x3B, 0x36, 255)
    DEEP = (0x52, 0x2C, 0x28, 255)
    TG = (0xD9, 0x9A, 0x93, 255)
    if mode == 'small':  # lips part
        put(p, [(29, 35), (32, 35)], LIP)
        put(p, [(30, 35), (31, 35)], IN)
    elif mode in ('mid', 'big2'):  # a small soft oval
        put(p, [(30, 34), (31, 34), (29, 35), (32, 35), (29, 36), (32, 36), (30, 37), (31, 37)], LIP)
        put(p, [(30, 35), (31, 35)], DEEP)
        put(p, [(30, 36), (31, 36)], TG)
    elif mode == 'big':  # the yawn: 6 wide, 4 tall
        put(p, [(29, 34), (30, 34), (31, 34), (32, 34), (28, 35), (33, 35), (28, 36), (33, 36),
                (29, 37), (30, 37), (31, 37), (32, 37)], LIP)
        put(p, [(29, 35), (30, 35), (31, 35), (32, 35)], DEEP)
        put(p, [(29, 36), (32, 36)], IN)
        put(p, [(30, 36), (31, 36)], TG)


def frame(eye, mo, tear=False):
    img = BASE.copy()
    eyes(img, eye)
    mouth(img, mo)
    if tear:
        img.load()[42, 27] = TEAR
        img.load()[42, 28] = TEAR
    return img


SPEC = [
    ('open', 'line', False, 300),
    ('half', 'small', False, 160),   # inhale: lids drop, lips part
    ('closed', 'mid', False, 140),
    ('squeeze', 'big', False, 700),  # the yawn
    ('squeeze', 'big2', True, 220),  # jaw eases, a tear
    ('closed', 'mid', True, 150),
    ('closed', 'small', True, 140),
    ('closed', 'line', True, 320),   # content, eyes still shut
    ('half', 'line', False, 260),    # sleepy
    ('closed', 'line', False, 180),  # slow blink
    ('half', 'line', False, 300),
    ('open', 'line', False, 300),
]

d = OUT / 'yawn'
d.mkdir(parents=True, exist_ok=True)
for f in d.glob('frame-*.png'):
    f.unlink()
frames = [frame(e, m, t) for e, m, t, _ in SPEC]
for i, im in enumerate(frames):
    im.save(d / f'frame-{i:02}.png')
json.dump({'action': 'yawn', 'loop': False, 'frames': [{'file': f'frame-{i:02}.png', 'ms': s[3]} for i, s in enumerate(SPEC)],
           'notes': 'Yawn: lids drop on the inhale, the mouth opens into a wide, soft yawn with the eyes squeezed shut, a tear, then a sleepy slow blink back to idle.'},
          open(d / 'anim.json', 'w'), indent=2)
k, W = 5, 61 * 5
sheet = Image.new('RGBA', (W * 6 + 8 * 5, (W + 8) * 2), (235, 235, 235, 255))
for i, im in enumerate(frames):
    bg = Image.new('RGBA', (W, W), (200, 200, 210, 255))
    bg.alpha_composite(im.resize((W, W), Image.NEAREST))
    sheet.paste(bg, ((i % 6) * (W + 8), (i // 6) * (W + 8)))
sheet.save(OUT / 'yawn-sheet.png')
zoom = Image.new('RGBA', (4 * 330, 330), 'white')
for i, k2 in enumerate((1, 3, 4, 8)):
    im = frames[k2].crop((14, 18, 47, 51)).resize((330, 330), Image.NEAREST)
    bg = Image.new('RGBA', im.size, (200, 200, 210, 255))
    bg.alpha_composite(im)
    zoom.paste(bg, (i * 330, 0))
zoom.save(OUT / 'yawn-zoom.png')
print('ok')
