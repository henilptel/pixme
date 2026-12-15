# Shared helpers for the 15 Dec redraws of sending, working, working-typing and working-coding (a Python port of
# tools/anim-hands.swift + anim-work.swift). Run from studio/: python tools/redraws/laptop/<name>.py OUTDIR
# Rules: anim/SPEC.md. Whole pixels; colours copied from the base sprite's bytes, plus one accent per action.
import json, os, copy, sys
from PIL import Image

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')  # studio/
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'  # writes OUT/<name>/: frames, anim.json, a sheet and a GIF
N = 61
T = (0, 0, 0, 0)


def load(p):
    im = Image.open(p).convert('RGBA')
    px = im.load()
    return [[px[x, y] if px[x, y][3] else T for x in range(N)] for y in range(N)]


base = load(D + '/anim/idle/frame-00.png')  # the base sprite (merch/me-raised.png in the old design folder)
_used = {p[:3] for row in base for p in row if p[3]}


def pal(h):  # a colour the base sprite already uses
    c = (h >> 16 & 255, h >> 8 & 255, h & 255)
    assert c in _used, hex(h)
    return c + (255,)


def accent(h):
    return (h >> 16 & 255, h >> 8 & 255, h & 255, 255)


SKIN, LIGHT, HI = pal(0xF0E6DD), pal(0xF3EAE4), pal(0xF9F4EE)
SH1, SH2, SH3, SH4 = pal(0xE1D3CD), pal(0xDFCEC7), pal(0xD9C7BF), pal(0xC7AB9D)
OUTL = pal(0x101B1C)
WHITE_SH, WHITE = pal(0xD1D2D1), pal(0xF5F8F8)
LIP, DARK, BLUSH = pal(0x988174), pal(0x472D29), pal(0xEECECA)
G_LIGHT, G_MID, G_WARM = pal(0x727272), pal(0x6C6C6C), pal(0x666162)
G_SH, G_DEEP, G_SEAM, G_OUT = pal(0x5B595A), pal(0x4F4F4F), pal(0x4A4748), pal(0x28251F)
SILVER_HI, SILVER, SILVER_MID = pal(0xD6D6D6), pal(0xBBBBBB), pal(0xC2C2C2)

INK = {'#': OUTL, 'k': HI, 'm': LIGHT, 's': SKIN, 'r': SH1, 'o': SH2, 'q': SH3, 'Q': SH4,
       '6': G_LIGHT, 'Y': G_MID, 'V': G_WARM, 'X': G_SH, '0': G_DEEP, 'Z': G_SEAM, 'D': G_OUT,
       'w': WHITE, 'z': WHITE_SH, 'g': SILVER_HI, 'b': SILVER, 'c': SILVER_MID}

# ---- face -------------------------------------------------------------------------------------------------------
LIDS = {
    'half':   [".........", "sssssssss", ".LLLLLLLL", ".........", "........."],   # lid down 1 row: looking down
    'closed': [".........", "sssssssss", ".ssssssss", ".LLLLLLLL", "sssssssss"],
    'happy':  [".........", "ssLLLLLss", "sLsssssLs", "LsssssssL", "sssssssss"],
}
IRIS_X = [22, 36]


def draw_eyes(f, eye, dx=0):
    """eye: open | down (half lids) | up | closed | happy; dx moves the iris sideways."""
    if dx or eye == 'up':
        for ix in IRIS_X:
            for y in (25, 26, 27):
                for x in range(ix, ix + 4):
                    f[y][x] = WHITE_SH if y == 25 else WHITE if y == 26 else SKIN
            for i in range(4):
                for k in range(2 if eye == 'up' else 3):
                    f[25 + k][ix + i + dx] = base[25 + k][ix + i]
            if eye == 'up':
                for x in range(ix - 1 + dx, ix + 5 + dx):
                    f[27][x] = WHITE
    p = LIDS.get({'down': 'half'}.get(eye, eye))
    if not p:
        return
    for r, row in enumerate(p):
        y = 23 + r
        for i, ch in enumerate(row):
            for x in (19 + i, 42 - i):
                if ch == 's':
                    f[y][x] = SKIN
                elif ch == 'L':
                    f[y][x] = base[24][max(x, 20) if x < 31 else min(x, 41)]


MOUTHS = {
    'flat':  ["........", "........", "........", "........"],
    'press': ["........", "........", ".sSSSSs.", "........"],
    'smile': ["........", ".S....S.", ".sSSSSs.", "........"],
    'grin':  ["........", "S......S", ".SddddS.", "..SSSS.."],
}


def draw_mouth(f, m):
    for r, row in enumerate(MOUTHS[m]):
        for i, ch in enumerate(row):
            c = {'s': SKIN, 'S': LIP, 'd': DARK}.get(ch)
            if c:
                f[33 + r][27 + i] = c


def draw_blush(f):
    for x in (20, 21, 22, 39, 40, 41):
        f[29][x] = BLUSH


# ---- layers -----------------------------------------------------------------------------------------------------
def is_head(x, y):
    return y <= 39 or (y == 40 and 26 <= x <= 36) or (y == 41 and 28 <= x <= 33)


body = copy.deepcopy(base)
for y in range(42):
    for x in range(N):
        if is_head(x, y):
            body[y][x] = T
for y in range(38, 42):
    for x in range(25, 37):
        if body[y][x] == T:
            body[y][x] = base[42][x]


def render_head(o, eye='open', dx=0, mouth='flat', blush=False, hx=0, hy=0, hair=(0, 0)):
    f = copy.deepcopy(base)
    draw_eyes(f, eye, dx)
    draw_mouth(f, mouth)
    if blush:
        draw_blush(f)

    def put(sy, ddx, ddy, ty=None):
        for x in range(N):
            if is_head(x, sy) and f[sy][x] != T:
                tx, t = x + ddx, (sy + ddy if ty is None else ty)
                if 0 <= tx < N and 0 <= t < N:
                    o[t][tx] = f[sy][x]
    for sy in range(9, 42):
        put(sy, hx, hy)
    for sy in range(0, 9):
        put(sy, hair[0], hair[1])
    if hair[1] < hy:
        for t in range(9 + hair[1], 9 + hy):
            put(8, hair[0], 0, t)


# ---- hands (templates from anim-hands.swift) --------------------------------------------------------------------
class Hand:
    def __init__(self, rows, ax, ay):
        self.rows, self.ax, self.ay = rows, ax, ay


OPEN = Hand([
    ".....#.......",
    "...##m##.....",
    "..#m#s#m#....",
    "..#s#s#s#....",
    ".##s#s#s#....",
    "#m#s#s#s#....",
    "#s#sqsqs#..#.",
    "#sqsssss#.#m#",
    "#mssssss##ms#",
    "#msssssso#so#",
    "#sssssssoso#.",
    "#sssrssssso#.",
    ".#ssrsssoo#..",
    "..#sssooo#...",
    "..#ssoooq#...",
], 5, 14)

RELAXED = Hand([
    "...###.......",
    "..#msm##.....",
    ".#mqsqss#....",
    ".#sqsqsq#....",
    "#msqsqsq#....",
    "#ssqsqsqo#...",
    "#msssssso#...",
    "#msssssso##..",
    "#mssssssoso#.",
    "#ssssssssoo#.",
    "#ssrsssssso#.",
    ".#ssrsssoo#..",
    "..#sssooo#...",
    "..#ssoooq#...",
], 5, 13)


def mirror(h):
    """Flip left-right; keep the light on the left (swap the lit and shaded edge tones)."""
    sw = {'m': 'o', 'o': 'm'}
    w = max(len(r) for r in h.rows)
    rows = [''.join(sw.get(c, c) for c in r.ljust(w, '.')[::-1]) for r in h.rows]
    return Hand(rows, w - 1 - h.ax, h.ay)


def tilt(h, t):
    shift = [round((h.ay - j) * t) for j in range(len(h.rows))]
    lo = min(0, min(shift))
    w = max(len(r) for r in h.rows) + max(shift) - lo
    rows = ['.' * (shift[j] - lo) + r + '.' * (w - len(r) - shift[j] + lo) for j, r in enumerate(h.rows)]
    return Hand(rows, h.ax - lo, h.ay)


def draw_arm(o, cx, cy, elbow, hw_sleeve=4):
    mask = {}
    for y in range(max(0, cy), max(N, cy)):
        t = (y - cy) / (elbow[1] - cy)
        c = round(cx + (elbow[0] - cx) * t)
        cuff = y - cy < 3
        hw = 3 if cuff else hw_sleeve
        l, r = c - hw, c + hw
        for x in range(max(0, l), min(N, r + 1)):
            if cuff:
                k = 'Z' if y - cy == 2 else '6' if x == l else 'X' if x == r else ('V' if (x - l) % 2 == 1 else 'Y')
            elif y - cy == 3:
                k = 'Y' if x == l else 'X' if x >= r - 1 else 'V'
            else:
                k = '6' if x == l else 'X' if x == r else 'V' if x == r - 1 else 'Y'
            mask[(x, y)] = k
    for y in range(N):
        for x in range(N):
            if (x, y) not in mask and any((x + a, y + b) in mask for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0))):
                o[y][x] = G_OUT
    for (x, y), k in mask.items():
        o[y][x] = INK[k]


def draw_hand(o, h, x, y):
    for j, r in enumerate(h.rows):
        for i, ch in enumerate(r):
            if ch != '.':
                u, v = x - h.ax + i, y - h.ay + j
                if 0 <= u < N and 0 <= v < N:
                    o[v][u] = INK[ch] if ch in INK else ch


def arm(o, hand, cx, cy, elbow):
    draw_arm(o, cx, cy, elbow)
    draw_hand(o, hand, cx, cy - 2)


def stamp(o, rows, x0, y0, ink):
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != '.' and 0 <= x0 + i < N and 0 <= y0 + j < N:
                o[y0 + j][x0 + i] = ink[ch]


# ---- output -------------------------------------------------------------------------------------------------------
def to_img(o):
    im = Image.new('RGBA', (N, N))
    im.putdata([p for row in o for p in row])
    return im


def write(name, frames, notes, loop=True):
    """frames: list of (grid, ms). Identical frames share one file, numbered by first use."""
    d = os.path.join(OUT, name)
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        os.remove(os.path.join(d, f))
    files, keys, lst, seq = [], [], [], []
    for g, ms in frames:
        key = tuple(p for row in g for p in row)
        if key in keys:
            i = keys.index(key)
        else:
            i = len(keys)
            keys.append(key)
            files.append(to_img(g))
            files[-1].save(os.path.join(d, 'frame-%02d.png' % i))
        lst.append({'file': 'frame-%02d.png' % i, 'ms': ms})
        seq.append((i, ms))
    with open(os.path.join(d, 'anim.json'), 'w') as fh:
        json.dump({'action': name, 'loop': loop, 'frames': lst, 'notes': notes}, fh, indent=2)
        fh.write('\n')
    # sheet: every unique frame at 5x on light grey
    s, pad, cols = 5, 6, min(6, len(files))
    rows = (len(files) + cols - 1) // cols
    sheet = Image.new('RGBA', (cols * (N * s + pad) + pad, rows * (N * s + pad) + pad), (200, 200, 200, 255))
    for k, im in enumerate(files):
        sheet.alpha_composite(im.resize((N * s, N * s), Image.NEAREST), (pad + k % cols * (N * s + pad), pad + k // cols * (N * s + pad)))
    sheet.save(os.path.join(OUT, name, name + '-sheet.png'))
    # gif: 4x, real timings, transparent, disposal 2, one shared palette (index 0 = transparent)
    colors = sorted({p[:3] for im in files for p in im.getdata() if p[3]})
    assert len(colors) < 256, len(colors)
    idx = {c: i + 1 for i, c in enumerate(colors)}
    palette = [0, 0, 0] + [v for c in colors for v in c]
    gframes = []
    for i, ms in seq:
        p = Image.new('P', (N, N))
        p.putdata([idx[px[:3]] if px[3] else 0 for px in files[i].getdata()])
        p.putpalette(palette)
        gframes.append(p.resize((N * 4, N * 4), Image.NEAREST))
    gframes[0].save(os.path.join(OUT, name, name + '.gif'), save_all=True, append_images=gframes[1:],
                    duration=[ms for _, ms in seq], loop=0, disposal=2, transparency=0, optimize=False)
    print(name, len(frames), 'frames,', len(files), 'files,', sum(ms for _, ms in seq), 'ms')


def with_hair(heads):
    """The crown follows the head a frame late (looping: the first frame follows the last)."""
    prev = (heads[-1].get('hx', 0), heads[-1].get('hy', 0))
    out = []
    for h in heads:
        hx, hy = h.get('hx', 0), h.get('hy', 0)
        hair = (max(hx - 1, min(hx + 1, prev[0])), max(hy - 1, min(hy + 1, prev[1])))
        out.append(dict(h, hair=hair))
        prev = (hx, hy)
    return out
