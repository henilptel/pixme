"""The Santa outfit: the Santa hat on the head, and in place of the hoodie a red Santa coat: a thick fur collar of
tufts round the neck where the hood was, and a fur strip down the front where
the zip was. The hat and the colours are the ones the Christmas animations use (tools/reactions/_xmas.py).

dress(frame, anchor, prev) is a pure function: the same frame and anchors always give the same pixels.
"""

from _px import is_head
from _xmas import _fluff, santa_hat
from outfit import BASE, N, T, shift
from PIL import Image

WHITE = (0xF5, 0xF8, 0xF8, 255)
LINE = (0x28, 0x25, 0x1F, 255)


def _rgb(h):
    return (h >> 16 & 255, h >> 8 & 255, h & 255, 255)


# Animations this outfit leaves out (not shown when it is picked), and why.
LEAVE_OUT = {"peek": "he rises from the bottom edge, so the hat shows before his face and looks like it floats there"}

# Things an animation puts on the head that the hat goes over (the music headphones' band; the ear cups below the
# hat still show): by animation, the colours that count as behind the hat.
BEHIND_HAT = {"music": {(0x32, 0x33, 0x2B, 255), (0x72, 0x72, 0x72, 255), (0x6C, 0x6C, 0x6C, 255), (0xBB, 0xBB, 0xBB, 255)}}

# The hoodie's greys (and the sleeves' light grey) onto the coat's reds, darkest to lightest. Outlines stay.
COAT = {
    0x7A7A7A: 0xE8604A,
    0x727272: 0xE0533C,
    0x6C6C6C: 0xD9452B,
    0x666162: 0xC23A24,
    0x5B595A: 0xA8301E,
    0x4F4F4F: 0x8E2618,
    0x4A4748: 0x7E2216,
    0x424242: 0x6A1C12,
    0x3C3036: 0x5E1A11,
    0x373C3B: 0x581810,
    0x32332B: 0x4E150E,
    0x2C2932: 0x43120C,
}
COAT = {_rgb(k): _rgb(v) for k, v in COAT.items()}
SKIN = {_rgb(h) for h in (0xF0E6DD, 0xF3EAE4, 0xDFCEC7, 0xD9C7BF, 0xF9F4EE, 0xE1D3CD, 0xE7DCD4, 0xEECECA, 0xC7AB9D)}

# The hoodie as the working animations' laptop screen lights it: these colours exist only there.
GLOW = {
    _rgb(h)
    for h in (
        0x423C44,
        0x696A6E,
        0x696A6F,
        0x545A5E,
        0x3A413E,
        0x3B423E,
        0x3B423F,
        0x495054,
        0x494F53,
        0x545A5D,
        0x384042,
        0x5F6267,
        0x69696D,
        0x2F312E,
    )
}

_b = BASE.load()
HAIR = {_b[x, y] for y in range(0, 22) for x in range(N) if _b[x, y][3]} - SKIN  # hair and its outline colours
_NECK = [(x, y) for y in range(41, 54) for x in range(N) if _b[x, y] in SKIN]
_HEAD_ROWS = Image.new("RGBA", (N, N), T)
_HEAD_ROWS.paste(BASE.crop((0, 9, N, 42)), (0, 9))
_CROWN_ROWS = Image.new("RGBA", (N, N), T)
_CROWN_ROWS.paste(BASE.crop((0, 0, N, 9)), (0, 0))
_HAT = santa_hat(Image.new("RGBA", (N, N), T))
_HATS = {}


def _hat(sway):
    if sway not in _HATS:
        _HATS[sway] = santa_hat(Image.new("RGBA", (N, N), T), sway)
    return _HATS[sway]


def _d(a, part, fallback=None):
    return tuple(a[part]["d"]) if a.get(part) else fallback


def dress(frame, a, prev, name=""):
    """(dressed frame, notes for the review)."""
    out = frame.copy()
    notes = {}
    body = _d(a, "body")
    if body:
        notes.update(_coat(out, frame, body))
    head = _d(a, "head", _d(a, "crown"))
    if head:
        crown = _d(a, "crown", head)
        ph = _d(prev, "head", _d(prev, "crown", head))
        sway = max(-2, min(2, 2 * (ph[0] - head[0]) + (ph[1] - head[1])))  # the pompom swings behind the move
        notes.update(_put_hat(out, frame, head, crown, sway, BEHIND_HAT.get(name, ())))
    return out, notes


def _put_hat(out, frame, head, crown, sway, behind=()):
    """The hat on the head, moving with it in the same frame (the hair's follow-through happens under the hat, and
    the pompom swings behind the move instead). Hair that would poke out above the hat (the hair's top lagging a frame)
    is under the hat, so it is not drawn. Anything in front of the head where the hat goes (a hand, the headphones,
    an effect) stays in front: a pixel counts as in front when it is not what the head would show there and is not
    hair (a tilted or squashed head only moves hair around)."""
    expected = shift(_HEAD_ROWS, *head)
    expected.alpha_composite(shift(_CROWN_ROWS, *crown))
    hat = shift(_hat(sway), *head)
    hp, fp, ep = hat.load(), frame.load(), expected.load()
    front = []
    for y in range(N):
        for x in range(N):
            if hp[x, y][3]:
                f = fp[x, y]
                if f[3] and f != ep[x, y] and f not in HAIR and f not in behind:
                    front.append((x, y))
    op = out.load()
    rigid = shift(_CROWN_ROWS, *head)  # where the hair would be if its top moved with the head
    rigid.alpha_composite(shift(_HEAD_ROWS, *head))
    rigid = rigid.load()
    for y in range(max(0, 10 + head[1])):  # above the hat's band
        for x in range(N):
            if not hp[x, y][3] and fp[x, y] in HAIR and not rigid[x, y][3]:
                op[x, y] = (0, 0, 0, 0)  # lagging hair that would poke out of the hat
    out.alpha_composite(hat)
    for q in front:
        op[q] = fp[q]
    lost = sum(1 for y in range(N) for x in range(N) if _HAT.load()[x, y][3]) - sum(1 for y in range(N) for x in range(N) if hp[x, y][3])
    return {"in_front": len(front), "hat_clipped": max(0, lost)}


# The coat, drawn once on the base sprite's body: the hoodie's shading in the coat's reds, then the fur collar (tufts
# round the neckline that stand up behind the neck and frame the V, covering the hood) and the fur strip down the front.
_BODY = {(x, y) for y in range(36, N) for x in range(N) if _b[x, y][3] and not is_head(x, y)}
_COLLAR = [(19.5, 40.8), (17.5, 43), (20, 45.5), (22.5, 47.5), (25, 49.5), (27.5, 51.5)]
_FUR = [(x, y, 2.7) for x, y in _COLLAR] + [(61 - x, y, 2.7) for x, y in _COLLAR] + [(30.5, 53, 2.6)]
_FUR += [(30.5, y, 2.2) for y in (56, 59, 62)]
GARMENT = Image.new("RGBA", (N, N), T)
_g = GARMENT.load()
for _q in _BODY:
    _g[_q] = COAT.get(_b[_q], _b[_q])
_fluff(_g, _FUR, 0)
_GARMENT_AT = {(x, y) for y in range(N) for x in range(N) if _g[x, y][3] or (x, y) in _BODY}


SILVER = {_rgb(h) for h in (0xD6D6D6, 0xC2C2C2, 0xBBBBBB)}  # the laptop's metal (and, on the base, the zip)


def _components(fp, colours, blocked=()):
    """4-connected areas of the given colours, as lists of pixels."""
    seen, comps = set(blocked), []
    for y in range(N):
        for x in range(N):
            if (x, y) in seen or fp[x, y] not in colours:
                continue
            comp, stack = [], [(x, y)]
            seen.add((x, y))
            while stack:
                q = stack.pop()
                comp.append(q)
                for r in ((q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)):
                    if 0 <= r[0] < N and 0 <= r[1] < N and r not in seen and fp[r] in colours:
                        seen.add(r)
                        stack.append(r)
            comps.append(comp)
    return comps


def _coat(out, frame, body):
    """Swap the hoodie for the coat, in two kinds of area:

    - Sleeves: a hoodie-grey area (outlines split them) that reaches the body but is mostly not where the base's
      hoodie is (a raised arm, an arm across the chest) is a sleeve: recoloured to the coat's reds, never given the
      coat's collar. A grey pixel touching the laptop's metal is the laptop's own edge, not a sleeve.
    - Everywhere else on the body (moved with the body's anchor): where the frame shows the base, the coat is drawn;
      where it shows the base lit by the laptop screen (the GLOW colours, only in the working animations), the coat
      gets the same tint; anything else (a hand, a laptop, a prop) stays. The collar's fur over the base's neck skin
      is not drawn within 2 px of a hand or prop, and a lone pixel inside a prop that happens to have the base's
      colour is left as it is.
    Greys that do not reach the body (headphones, a magnifier) are left."""
    fp, op = frame.load(), out.load()
    bx, by = body
    top = 40 + by

    def base_at(x, y):
        p = (x - bx, min(N - 1, y - by))  # a body moved up repeats its bottom row
        return p if 0 <= p[0] < N and 0 <= p[1] < N else None

    edge = {
        (x, y)
        for y in range(N)
        for x in range(N)
        if fp[x, y] in COAT
        and any(0 <= x + i < N and 0 <= y + j < N and fp[x + i, y + j] in SILVER for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    }
    sleeve = set()
    for comp in _components(fp, COAT, edge):
        if not any(q[1] >= top for q in comp):
            continue
        same = sum(1 for q in comp if base_at(*q) and fp[q] == _b[base_at(*q)])
        if same < 0.9 * len(comp):
            sleeve.update(comp)
    for q in sleeve:
        op[q] = COAT[fp[q]]
    # a sleeve's light seam dashes (a pixel or two of light grey inside a sleeve): the coat's lightest red
    for y in range(N):
        for x in range(N):
            if fp[x, y] in SILVER:
                near = [(x + i, y + j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))]
                if sum(q in sleeve for q in near) >= 2 and sum(0 <= q[0] < N and 0 <= q[1] < N and fp[q] in SILVER for q in near) <= 1:
                    op[x, y] = COAT[_rgb(0x7A7A7A)]
                    sleeve.add((x, y))

    differ, changed = set(), set()
    for y in range(N):
        for x in range(N):
            p = base_at(x, y)
            if p and p[1] >= 36 and (fp[x, y] != _b[p] or (x, y) in sleeve):
                differ.add((x, y))
                changed.update((x + i, y + j) for i in range(-2, 3) for j in range(-2, 3))

    def inside_prop(x, y):  # a pixel of a prop that happens to have the base's colour: most neighbours differ
        return sum((x + i, y + j) in differ for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j) >= 6

    done = set()
    for y in range(N):
        for x in range(N):
            p = base_at(x, y)
            if not p or p not in _GARMENT_AT or (x, y) in sleeve:
                continue
            f, b0, g = fp[x, y], _b[p], _g[p]
            if f == b0:
                if g[3] and not (b0 in SKIN and g != b0 and (x, y) in changed) and not inside_prop(x, y):
                    op[x, y] = g
                    done.add((x, y))
            elif f in GLOW and b0[3] and g[3]:
                op[x, y] = tuple(max(0, min(255, g[i] + f[i] - b0[i])) for i in range(3)) + (255,)
                done.add((x, y))
    left = sum(1 for y in range(N) for x in range(N) if fp[x, y] in COAT and (x, y) not in done and (x, y) not in sleeve)
    return {"grey_left": left, "sleeve_px": len(sleeve)}
