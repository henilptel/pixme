"""Shared helpers for the reaction animations (failed, laugh, thumbs-up, ...). Rules: tools/SPEC.md.

Every new face is put together from pixels the sprite already has: the base (base.png) and the
parts of finished animations (celebrate's laugh, poke's squeeze, thinking's brow...). New pixels only for props
and effects, in the sprite's own colours plus at most one accent per animation.

    ../.venv/bin/python tools/reactions/<name>.py      (from studio/)

writes anim/<name>/ (frames + anim.json) and, for review, export/review/<name>.gif (8x, real timing) and
export/review/<name>-sheet.png.
"""

import json
import sys
from pathlib import Path

from PIL import Image

D = Path(__file__).resolve().parents[2]  # studio/
N = 61
T = (0, 0, 0, 0)
sys.path.insert(0, str(D / "tools"))
from pose import BASE as _BASE  # noqa: E402,I001  (the finished poses come from the sprite: tools/pose.py)
from pose import pose as finished  # noqa: E402

BASE = _BASE.copy()
_used = {p[:3] for p in BASE.getdata() if p[3]}


def pal(h):
    """A colour the base sprite already uses (fails loudly if not)."""
    c = (h >> 16 & 255, h >> 8 & 255, h & 255)
    assert c in _used, hex(h)
    return c + (255,)


def rgb(h):
    return (h >> 16 & 255, h >> 8 & 255, h & 255, 255)


SKIN, LIGHT, HI, LID_SH, CREASE, SHADE = pal(0xF0E6DD), pal(0xF3EAE4), pal(0xF9F4EE), pal(0xE1D3CD), pal(0xD9C7BF), pal(0xC7AB9D)
OUTL, LINE = pal(0x101B1C), pal(0x28251F)
LASH, WHITE, WHITE_SH = pal(0x030304), pal(0xF5F8F8), pal(0xD1D2D1)
LIP, LIP_LIGHT, MOUTH_IN, BLUSH = pal(0x988174), pal(0x9E8679), pal(0x472D29), pal(0xEECECA)
HAIR, HAIR_DARK, HAIR_LIGHT = pal(0x584D42), pal(0x41382E), pal(0x756250)
G_LIGHT, G_MID, G_WARM, G_SH, G_DEEP, G_SEAM = pal(0x727272), pal(0x6C6C6C), pal(0x666162), pal(0x5B595A), pal(0x4F4F4F), pal(0x4A4748)
BLUSH2 = rgb(0xE5B6B0)  # the spec's stronger blush (poke uses it)
TEAR = rgb(0x9CD3F0)  # yawn's tear
RED = rgb(0xD9452B)  # close to the coffee mug

INK = {
    "#": OUTL,
    "D": LINE,
    "k": HI,
    "m": LIGHT,
    "s": SKIN,
    "r": LID_SH,
    "q": CREASE,
    "Q": SHADE,
    "L": LASH,
    "w": WHITE,
    "z": WHITE_SH,
    "S": LIP,
    "d": MOUTH_IN,
    "b": BLUSH,
    "B": BLUSH2,
    "h": HAIR,
    "H": HAIR_DARK,
    "6": G_LIGHT,
    "Y": G_MID,
    "V": G_WARM,
    "X": G_SH,
    "0": G_DEEP,
    "Z": G_SEAM,
}

# ---- reading what exists --------------------------------------------------------------------------------------
_cache = {}


def src(anim, i):
    """frame-<i>.png of a finished animation, as an RGBA image (a copy)."""
    k = (anim, i)
    if k not in _cache:
        _cache[k] = finished(anim, i)
    return _cache[k].copy()


# Boxes (x0, y0, x1, y1), x1/y1 exclusive, on the unmoved face.
EYES = (18, 21, 44, 29)  # brows (row 22) to the lower lids (row 27), both eyes
EYE_L = (18, 21, 30, 29)  # x 28 is a hair strand: both halves keep it
EYE_R = (29, 21, 44, 29)
MOUTH = (24, 32, 38, 39)
CHEEKS = (14, 28, 48, 32)
FACE = (14, 20, 48, 42)


def aligned(anim, i):
    """frame i of anim moved back so its head sits where the base's does (many key poses move the head 1-2 px).
    Matches the hair and forehead (rows 10-20, x 12-50); a tilted head only lines up roughly."""
    im = src(anim, i)
    b, p = BASE.load(), im.load()
    best = min(
        (sum(p[x + dx, y + dy] != b[x, y] for y in range(10, 21) for x in range(12, 50)), dx, dy)
        for dx in range(-3, 4)
        for dy in range(-3, 4)
    )
    return shift(im, -best[1], -best[2])


def part(img, frm, box):
    """Copy box from another frame onto img (in place) and return img."""
    img.paste(frm.crop(box), box[:2])
    return img


def face(eyes=None, mouth=None, cheeks=None, start=None):
    """A face on the unmoved base: each argument is (anim, frame) to borrow that part from, or None for the base's."""
    img = aligned(*start) if start else BASE.copy()
    for spec, box in ((cheeks, CHEEKS), (eyes, EYES), (mouth, MOUTH)):
        if spec:
            part(img, aligned(*spec), box)
    return img


def put(img, pts, c):
    p = img.load()
    for x, y in pts:
        if 0 <= x < N and 0 <= y < N:
            p[x, y] = c
    return img


def stamp(img, rows, x0, y0, ink=None):
    """Draw an ASCII picture; '.' is see-through. ink maps characters to colours (INK by default)."""
    ink = {**INK, **(ink or {})}
    p = img.load()
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            x, y = x0 + i, y0 + j
            if ch != "." and 0 <= x < N and 0 <= y < N:
                p[x, y] = ink[ch]
    return img


# ---- layers: head moves, body stays ---------------------------------------------------------------------------
def is_head(x, y):
    return y <= 39 or (y == 40 and 26 <= x <= 36) or (y == 41 and 28 <= x <= 33)


def _body(img):
    """img with the head taken away and the neck repeated up behind it, so a moved head never leaves a hole."""
    b = img.copy()
    p = b.load()
    for y in range(42):
        for x in range(N):
            if is_head(x, y):
                p[x, y] = T
    for y in range(36, 42):
        for x in range(25, 37):
            if p[x, y][3] == 0:
                p[x, y] = p[x, 42]
    return b


def pose(f, hx=0, hy=0, hair=None, bx=0, by=0, body=None):
    """The face image f with its head moved (hx, hy), the crown of the hair (rows 0-8) at `hair` (default: with
    the head; give the head's previous offset for the 1-frame lag), and the body moved (bx, by).
    body: another image to take the body from (props drawn on the body)."""
    hair = (hx, hy) if hair is None else hair
    out = Image.new("RGBA", (N, N), T)
    bod = _body(body or f)
    out.alpha_composite(bod.crop((max(0, -bx), max(0, -by), N - max(0, bx), N - max(0, by))), (max(0, bx), max(0, by)))
    o, s = out.load(), f.load()
    for ty in range(N + by, N):  # shoulders up: the hoodie continues below the frame, repeat its last row
        for x in range(N):
            o[x, ty] = o[x, N + by - 1]

    def row(sy, dx, ty):
        for x in range(N):
            if is_head(x, sy) and s[x, sy][3]:
                tx = x + dx
                if 0 <= tx < N and 0 <= ty < N:
                    o[tx, ty] = s[x, sy]

    for sy in range(9, 42):
        row(sy, hx, sy + hy)
    for sy in range(0, 9):
        row(sy, hair[0], sy + hair[1])
    for ty in range(9 + hair[1], 9 + hy):  # crown left behind above a dropped head? no: crown higher -> stretch
        row(8, hair[0], ty)
    return out


def lagged(poses, loop=False):
    """[(face, hx, hy, ms), ...] -> [(image, ms)] with the crown one frame late (at most 1 px off)."""
    prev = (poses[-1][1], poses[-1][2]) if loop else (poses[0][1], poses[0][2])
    out = []
    for f, hx, hy, ms in poses:
        hair = (max(hx - 1, min(hx + 1, prev[0])), max(hy - 1, min(hy + 1, prev[1])))
        out.append((pose(f, hx, hy, hair), ms))
        prev = (hx, hy)
    return out


def shift(img, dx, dy):
    """The whole sprite moved; what leaves the canvas is cut off."""
    out = Image.new("RGBA", (N, N), T)
    out.alpha_composite(img.crop((max(0, -dx), max(0, -dy), N - max(0, dx), N - max(0, dy))), (max(0, dx), max(0, dy)))
    return out


# ---- writing ----------------------------------------------------------------------------------------------------
def write(name, frames, notes, loop=False, outfits=None):
    """frames: [(image, ms)]. Identical frames share one file. Also writes the review GIF and sheet. outfits: the
    outfits this animation is made for (it is drawn wearing them), if it belongs only to those."""
    a = D / "anim" / name
    a.mkdir(parents=True, exist_ok=True)
    for f in a.glob("frame-*.png"):
        f.unlink()
    keys, files, lst = [], [], []
    for im, ms in frames:
        assert im.size == (N, N) and 40 <= ms <= 10000, (name, ms)
        k = im.tobytes()
        if k not in keys:
            keys.append(k)
            files.append(im)
            im.save(a / f"frame-{len(files) - 1:02}.png")
        lst.append({"file": f"frame-{keys.index(k):02}.png", "ms": ms})
    meta = {"action": name, "loop": loop, "frames": lst, "notes": notes, **({"outfits": outfits} if outfits else {})}
    (a / "anim.json").write_text(json.dumps(meta, indent=2) + "\n")

    r = D / "export" / "review"
    r.mkdir(parents=True, exist_ok=True)
    Z = 8
    big = []
    for im, _ in frames:
        bg = Image.new("RGBA", (N, N), (205, 200, 192, 255))
        bg.alpha_composite(im)
        big.append(bg.convert("RGB").resize((N * Z, N * Z), Image.NEAREST))
    big[0].save(r / f"{name}.gif", save_all=True, append_images=big[1:], duration=[m for _, m in frames], loop=0)
    s, pad, cols = 5, 6, min(8, len(frames))
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * (N * s + pad) + pad, rows * (N * s + pad) + pad), (150, 150, 155, 255))
    for k, (im, _) in enumerate(frames):
        bg = Image.new("RGBA", (N, N), (205, 200, 192, 255))
        bg.alpha_composite(im)
        sheet.paste(bg.resize((N * s, N * s), Image.NEAREST), (pad + k % cols * (N * s + pad), pad + k // cols * (N * s + pad)))
    sheet.save(r / f"{name}-sheet.png")
    print(f"{name}: {len(frames)} frames, {len(files)} files, {sum(m for _, m in frames)} ms -> export/review/{name}-sheet.png")
